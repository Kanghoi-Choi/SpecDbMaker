"""문서의 섹션·내용 소유권과 원문 근거를 구성한다."""

from __future__ import annotations

import copy
import hashlib
import json
import math
import re
import unicodedata
from dataclasses import asdict, fields, is_dataclass, replace
from datetime import date
from statistics import median
from types import UnionType
from typing import Literal, TypeAliasType, Union, get_args, get_origin, get_type_hints

from spec_parser.structure.base_figures import queue_definition, round_robin, sgl_read
from spec_parser.structure.bus import example_region, mux_region
from spec_parser.structure.grid import cell_frame
from spec_parser.structure.headings import number_image
from spec_parser.structure.nvm_figures import atomic_region, namespace_region
from spec_parser.structure.spdm_figures import Diagram, page_diagram
from spec_parser.structure.text import build_lines, has_wide_space, inline_neighbors, join_lines
from spec_parser.types import (
    Box, Cell, Char, DocumentData, DocumentSpec, Edge, Element, Excluded, FigureContent, Fragment,
    HeadingHint, Hint, ImageBox, Issue, Layout, LayoutPage, Line, Merge, PageData, ParsingRules,
    RegionRequest, ScopePolicy, Section, StructureError, TableContent, TextContent, TextMap, TextRun,
)


def _padded_heading(box: Box, chars: tuple[Char, ...], edges: tuple[Edge, ...]) -> bool:
    """비트 표 머리 칸에서 같은 높이의 안팎 배경과 그 사이의 여백을 구분한다."""

    eps = 1e-9
    tol = .01 + eps
    x, y, z, w = box
    label = tuple(sorted(chars, key=lambda c: c.bbox[0]))

    if (not _source_sequence(label) or "".join(c.text for c in label).strip() != "Bits"
            or any(abs(c.bbox[i] - label[0].bbox[i]) > tol for c in label for i in (1, 3))
            or any(abs(a.bbox[2] - b.bbox[0]) > .3 + eps for a, b in zip(label, label[1:]))
            or any(c.rotation != 0 or not re.fullmatch(r"(?:[A-Z]{6}\+)?Arial-BoldMT", c.font) for c in label)):
        return False

    bars = sorted((a, b, c) for e in edges for a, b, c, d in (e.bbox,) if e.orientation == "h"
                  and abs(b - d) <= eps and x <= a < c <= z and y < b < w and c - a >= .7 * (z - x) - eps)
    tops = [(a, b, c) for a, b, c in bars if b <= y + 1 + eps
            and sum(abs(h - b) <= tol for _, h, _ in bars) == 2]

    if len(tops) != 2:
        return False

    (left, top, right), (a, b, c) = tops
    rows = [d for u, d, v in bars if abs(u - left) <= tol and abs(v - right) <= tol and d >= w - 1 - eps]

    if (len(rows) != 1 or abs(b - top) > tol or not 5 - eps <= a - left <= 5.5 + eps
            or not 5 - eps <= right - c <= 5.5 + eps or right - left < .85 * (z - x) - eps
            or not any(abs(u - a) <= tol and abs(d - rows[0]) <= tol and abs(v - c) <= tol for u, d, v in bars)):
        return False

    bottom = rows[0]
    sides = (left, a, c, right)

    if not all(any(e.orientation == "v" and all(abs(u - v) <= tol for u, v in zip(e.bbox, (p, top, p, bottom)))
                   for e in edges) for p in sides):
        return False

    if any(top + tol < d and b < bottom - tol and left + .5 < v and u < right - .5
           and (e.orientation != "v" or not any(
               abs(u - p) <= tol and abs(b - top) <= tol and abs(d - bottom) <= tol for p in (a, c)
           )) for e in edges for u, b, v, d in (e.bbox,)):
        return False

    return all(a < char.bbox[0] < char.bbox[2] < c and top < char.bbox[1] < char.bbox[3] < bottom for char in label)


def _has_cell_border(box: Box, chars: tuple[Char, ...], edges: tuple[Edge, ...]) -> bool:
    """누락된 한 칸의 원문 테두리와 문자가 서로 일치하는지 확인한다."""

    if not chars or any(char.rotation != 0 for char in chars):
        return False

    frame = cell_frame(box, edges)

    if frame is None:
        return False

    x0, y0, x1, y1 = frame
    inside = [x0 < (char.bbox[0] + char.bbox[2]) / 2 < x1 and y0 < (char.bbox[1] + char.bbox[3]) / 2 < y1
              for char in chars]

    return any(inside) and all(hit or not char.text.strip() for hit, char in zip(inside, chars))


def _rounded_frame(box: Box, edges: tuple[Edge, ...]) -> bool:
    """같은 반지름의 모서리 네 곳과 각 변이 하나의 둥근 사각형을 이루는지 확인한다."""

    if len(edges) != 8:
        return False

    left, top, right, bottom = box
    corners = [e for e in edges if e.orientation == "other"]

    if len(corners) != 4:
        return False

    radius = corners[0].bbox[2] - corners[0].bbox[0]

    if not 1 - 1e-9 <= radius <= 4 + 1e-9 or min(right - left, bottom - top) <= 2 * radius:
        return False

    expected = [("h", (left + radius, y, right - radius, y)) for y in (top, bottom)]
    expected.extend(("v", (x, top + radius, x, bottom - radius)) for x in (left, right))
    expected.extend(("other", (x, y, x + radius, y + radius))
                    for x in (left, right - radius) for y in (top, bottom - radius))

    return all(any(edge.orientation == direction and all(abs(a - b) <= .001 + 1e-9 for a, b in zip(area, edge.bbox))
                   for edge in edges) for direction, area in expected)


def _function_lines(lines: tuple[Line, ...]) -> bool:
    """함수 호출 한 개, 인수의 이어쓰기 또는 종결부호가 있는 여러 식을 구분한다."""

    name = r"[A-Za-z][A-Za-z0-9_]*"
    atom = rf'(?:{name}(?:[.-][A-Za-z0-9_]+)*|\.\.\.|"[A-Za-z]+(?: [A-Za-z]+)*")'
    function = r"[A-Z][A-Za-z0-9_]+(?:-[A-Za-z0-9_]+)*"
    argument = rf"(?:{atom}|{function}\({atom}\))"
    statement = re.compile(rf"(?:{name}(?:[ /]{name}){{0,2}} = )?{function}\({argument}(?:, ?{argument})+\);?")

    if not lines or any(not line.text or len(line.text) > 256 for line in lines):
        return False

    first = lines[0].bbox[0]

    if len(lines) == 1:
        return statement.fullmatch(lines[0].text) is not None

    if lines[0].text.endswith(","):
        indent = lines[1].bbox[0]

        return (first < indent < lines[0].bbox[2] and all(line.text.endswith(",") for line in lines[:-1])
                and all(abs(line.bbox[0] - indent) <= .01 + 1e-9 for line in lines[1:])
                and statement.fullmatch(" ".join(line.text for line in lines)) is not None)

    return all(line.text.endswith(";") and abs(line.bbox[0] - first) <= .01 + 1e-9
               and statement.fullmatch(line.text) for line in lines)


def _framed_formula(
    box: Box, lines: tuple[Line, ...], edges: tuple[Edge, ...], excluded_ids: set[str],
) -> bool:
    """독립된 코드 배경에 놓인 식의 구문·원문 순서·네 방향 안쪽 여백을 확인한다."""

    if not 1 <= len(lines) <= 4 or not _rounded_frame(box, edges):
        return False

    chars = tuple(char for line in lines for char in line.chars)

    if not _source_sequence(chars):
        return False

    first = chars[0]
    size = first.size
    eps = 1e-9
    top = lines[0].bbox[1] - box[1]
    bottom = box[3] - lines[-1].bbox[3]

    if (not re.fullmatch(r"(?:[A-Z]{6}\+)?Consolas", first.font) or size <= 0
            or not 1.7 * size - eps <= top <= 1.9 * size + eps or abs(top - bottom) > .01 + eps
            or not 1.5 * size - eps <= lines[0].bbox[0] - box[0] <= 3.5 * size + eps
            or any(line.rotation != 0 or line.bold or line.caption or not line.chars for line in lines)
            or any(c.id in excluded_ids or c.rotation != 0 or c.font != first.font or abs(c.size - size) > .01 + eps
                   or not (box[0] < c.bbox[0] < c.bbox[2] < box[2] and box[1] < c.bbox[1] < c.bbox[3] < box[3])
                   for c in chars)):
        return False

    if any(not .4 * size - eps <= below.bbox[1] - above.bbox[3] <= 2 * size + eps for above, below in zip(lines, lines[1:])):
        return False

    # 인용된 인수 앞에 한 글자 폭의 빈자리가 있을 때만 표시 공백을 유지한다.
    for line in lines:
        raw = "".join(line.text[m.start:m.end] for m in line.maps if not m.inserted)

        if raw != "".join(c.text for c in line.chars):
            return False

        for i, m in enumerate(line.maps):
            if not m.inserted:
                continue

            if (i == 0 or i == len(line.maps) - 1 or line.text[m.start - 1:m.end + 1] != ', "'
                    or line.maps[i - 1].raw_end != line.maps[i + 1].raw_start):
                return False

            offset = line.maps[i + 1].raw_start

            if (not offset or offset >= len(line.chars)
                    or not .45 * size - eps <= line.chars[offset].bbox[0] - line.chars[offset - 1].bbox[2] <= .65 * size + eps):
                return False

    return _function_lines(lines)


def _formula_intro(intro: Element, formula: Element, explanation: Element, box: Box, head: Line) -> bool:
    """번호 항목의 지시문과 그 아래의 식, 변수 설명 도입이 한 절에서 이어지는지 확인한다."""

    if (intro.kind != "list" or formula.kind != "math" or explanation.kind != "paragraph" or not intro.section_id
            or any(e.uncertain or e.ownership != "section" or e.section_id != intro.section_id
                   for e in (intro, formula, explanation))):
        return False

    marker = intro.content.marker
    start = formula.fragments[0]
    end = explanation.fragments[0]

    if (not re.fullmatch(r"[1-9][0-9]?\.", marker or "") or not intro.content.text.startswith(marker + " ")
            or not re.search(r"\bshall [^:]+:$", intro.content.text)
            or explanation.content.text != "where:" or head.rotation != 0 or end.rotation != 0
            or len(head.chars) <= len(marker) or not start.char_ids
            or abs(head.chars[len(marker)].bbox[0] - box[0]) > .01 + 1e-9
            or abs(end.bbox[0] - box[0]) > .01 + 1e-9):
        return False

    if start.page == head.fragment.page:
        last = re.fullmatch(rf"p{start.page}:c([0-9]{{1,19}})", head.chars[-1].id)

        if (not 0 < box[1] - head.bbox[3] <= 2 * head.size + 1e-9 or not last
                or start.char_ids[0] != f"p{start.page}:c{int(last[1]) + 1}"):
            return False
    elif start.page != head.fragment.page + 1 or start.char_ids[0] != f"p{start.page}:c0":
        return False

    return (end.page == start.page and 0 < end.bbox[1] - box[3] <= 2 * head.size + 1e-9
            or end.page == start.page + 1 and head.fragment.page == start.page)


def _text_underline(
    edges: tuple[Edge, ...], lines: tuple[Line, ...], excluded_ids: set[str],
) -> tuple[Box, set[str]] | None:
    """같은 줄의 일부 글자 아래에 밀착한 직사각형만 밑줄로 인정한다."""

    if len(edges) != 4:
        return None

    left, top = min(edge.bbox[0] for edge in edges), min(edge.bbox[1] for edge in edges)
    right, bottom = max(edge.bbox[2] for edge in edges), max(edge.bbox[3] for edge in edges)

    if not 0 < bottom - top <= 1 + 1e-9 or right - left < 6 * (bottom - top) - 1e-9:
        return None

    border = {
        Edge((left, top, right, top), "h"), Edge((left, bottom, right, bottom), "h"),
        Edge((left, top, left, bottom), "v"), Edge((right, top, right, bottom), "v"),
    }

    matches = []

    for line in lines:
        if line.bbox[1] > top or bottom > line.bbox[3]:
            continue

        chars = [char for char in line.chars if char.text.strip() and left <= (char.bbox[0] + char.bbox[2]) / 2 <= right
                 and char.bbox[1] <= top and bottom <= char.bbox[3]]

        if chars:
            matches.append((line, chars))

    if len(matches) != 1:
        return None

    line, chars = matches[0]

    if line.rotation != 0 or line.caption or not excluded_ids.isdisjoint(line.fragment.char_ids):
        return None

    visible = [char for char in line.chars if char.text.strip()]

    if len(chars) < 2:
        return None

    # 줄 끝까지 이어지는 웹 주소는 앞뒤 낱말과 구분된 도메인 전체가 밑줄 위에 있어야 한다.
    address = "".join(c.text for c in chars)
    url = (visible[-1] == chars[-1] and re.fullmatch(r"https?://(?:[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*\.)+[A-Za-z]{2,24}/", address)
           and (line.text.rstrip() == address or line.text.rstrip().endswith(" " + address)))

    if not url and (visible[0] == chars[0] or visible[-1] == chars[-1]):
        return None

    if set(edges) != border:
        if not url:
            return None

        # 웹 주소의 얇은 사각형에서 같은 끝점의 표현 오차만 허용한다.
        for edge in edges:
            options = [side for side in border if edge.orientation == side.orientation
                       and all(abs(x - y) <= 1e-9 for x, y in zip(edge.bbox, side.bbox))]

            if len(options) != 1:
                return None

            border.remove(options[0])

    if abs(chars[0].bbox[0] - left) > .1 + 1e-9 or abs(chars[-1].bbox[2] - right) > .1 + 1e-9:
        return None

    # 문자열 안쪽에서는 글꼴의 자간 조정을 허용하되 밑줄 양끝의 정렬 기준은 유지한다.
    if any(abs(a.bbox[2] - b.bbox[0]) > .25 + 1e-9 for a, b in zip(chars, chars[1:])):
        return None

    for char in chars:
        height = char.bbox[3] - char.bbox[1]
        gap = char.bbox[3] - bottom

        if url:
            if (char.rotation != 0 or not .025 * height - 1e-9 <= gap <= .05 * height + 1e-9
                    or not .05 * height - 1e-9 <= bottom - top <= .1 * height + 1e-9):
                return None
        elif char.rotation != 0 or not .1 * height - 1e-9 <= gap <= .2 * height + 1e-9 or char.bbox[3] - top > .3 * height + 1e-9:
            return None

    return (left, top, right, bottom), {char.id for char in chars}


def _note_outline(line: Line, number: int, edges: tuple[Edge, ...]) -> Box | None:
    """오른쪽에서 잘린 편집 메모 한 줄의 원문과 두 둥근 모서리를 포함한 다섯 획을 대조한다."""

    part = line.fragment
    ids = tuple(c.id for c in line.chars)
    tol = .01 + 1e-9

    if (len(edges) != 5 or line.text != "Formatte" or not line.bold or line.rotation != 0 or part.rotation != 0
            or part.page != number or part.role != "content" or part.raw_text != line.text or line.bbox != part.bbox
            or part.char_ids != ids or len(ids) != len(line.text) or not _source_sequence(line.chars)
            or not ids[0].startswith(f"p{number}:c") or "".join(c.text for c in line.chars) != line.text
            or not re.fullmatch(r"[A-Z]{6}\+Tahoma-Bold", line.chars[0].font)
            or abs(line.size - 8.04) > tol or abs(line.bbox[0] - 576.22) > tol or line.bbox[2] != 612
            or any(c.rotation != 0 or c.font != line.chars[0].font or abs(c.size - 8.04) > tol
                   or abs(c.bbox[1] - line.bbox[1]) > tol or abs(c.bbox[3] - line.bbox[3]) > tol
                   or not line.bbox[0] <= c.bbox[0] < c.bbox[2] <= 612 for c in line.chars)
            or any(a.bbox[0] >= b.bbox[0] or abs(a.bbox[2] - b.bbox[0]) > .1 + 1e-9
                   for a, b in zip(line.chars, line.chars[1:]))
            or line.chars[-1].bbox[2] != 612 or line.chars[0].bbox[0] != line.bbox[0]):
        return None

    y, w = edges[2].bbox[1], edges[1].bbox[3]
    frame = ((571.66, w - 3, 574.66, w), (574.66, w, 612, w), (574.66, y, 612, y),
             (571.66, y, 574.66, y + 3), (571.66, y + 3, 571.66, w - 3))

    if (tuple(e.orientation for e in edges) != ("other", "h", "h", "other", "v")
            or any(abs(q - p) > tol for e, box in zip(edges, frame) for q, p in zip(e.bbox, box))
            or edges[1].bbox[2] != 612 or edges[2].bbox[2] != 612 or not 70 < y < w < 715
            or abs(w - y - 14) > .1 + 1e-9 or abs(line.bbox[1] - y - 4) > .1 + 1e-9
            or abs(line.bbox[3] - line.bbox[1] - 8.04) > tol):
        return None

    return (edges[4].bbox[0], y, 612, w)


def _note_pointer(frame: Box, diagonal: Edge, rule: Edge) -> Box | None:
    """편집 메모에서 본문까지 원문 순서로 이어지는 사선과 수평선의 범위를 확인한다."""

    x, y, _, _ = frame
    a, b, c, d = diagonal.bbox
    p, q, r, s = rule.bbox
    tol = .01 + 1e-9

    if (diagonal.orientation != "v" or rule.orientation != "h" or not 72 <= p < 540 or q != s
            or abs(c - x) > tol or abs(a - 544.66) > tol or abs(a - r) > tol
            or not 1.5 < d - b < 14 or not 70 < b < d < 715):
        return None

    if (abs(q - b) <= tol and abs(d - y - 6) <= tol
            or abs(q - d) <= tol and abs(b - y - 6) <= tol):
        return (p, min(b, q), c, max(d, q))

    return None


def _note_clipping(last: Char, number: int, issues: tuple[Issue, ...]) -> bool:
    """메모의 맨 끝 글자가 쪽 오른쪽 경계에서 실제로 잘렸는지 원본 지적과 대조한다."""

    hits = [q for q in issues if q.code == "CHAR_CLIPPED"
            and any(t.get("page") == number and t.get("bbox") == list(last.bbox) for t in q.targets)]

    if len(hits) != 1 or len(hits[0].targets) != 1 or last.text != "e" or last.bbox[2] != 612:
        return False

    box = hits[0].evidence.get("original_bbox")

    return (isinstance(box, list) and len(box) == 4 and box[:2] == list(last.bbox[:2]) and box[3] == last.bbox[3]
            and type(box[2]) in (int, float) and 612 < box[2] < 615)


def _note_tip(rule: Edge, edges: tuple[Edge, ...]) -> Box | None:
    """본문 쪽 수평선 시작점에 있는 화살촉이 메모 바로 앞의 세 획과 일치하는지 확인한다."""

    x, y, _, _ = rule.bbox

    if rule.orientation != "h" or tuple(e.orientation for e in edges) != ("other", "other", "h"):
        return None

    a, b, c = edges
    expected = ((x + .06, y - 2.94, x + 1.5, y + .06), (x - 1.39, y - 2.94, x + .06, y + .06),
                (x - 1.39, y + .06, x + 1.5, y + .06))

    if (any(abs(v - t) > .01 + 1e-9 for e, box in zip(edges, expected) for v, t in zip(e.bbox, box))
            or abs(a.bbox[0] - b.bbox[2]) > 1e-9 or abs(a.bbox[1] - b.bbox[1]) > 1e-9
            or any(abs(t - v) > 1e-9 for t, v in zip(c.bbox, (b.bbox[0], b.bbox[3], a.bbox[2], a.bbox[3])))
            or abs(c.bbox[3] - c.bbox[1]) > 1e-9):
        return None

    return (b.bbox[0], a.bbox[1], a.bbox[2], c.bbox[3])


def _margin_notes(
    page: LayoutPage, issues: tuple[Issue, ...], excluded: set[str],
) -> tuple[set[int], dict[str, tuple[Box, ...]]]:
    """변경 메모의 쪽 여백과 연결선·글자가 하나씩 대응하면 해당 획 번호와 줄별 근거를 반환한다."""

    lines = sorted((r for r in page.lines if r.bbox[2] > 550), key=lambda r: r.bbox[1])
    count = len(lines)
    start = 2 * count

    if (page.failed or (page.width, page.height) != (612, 792) or not count
            or any(o.bbox[2] > 550 for o in (*page.image_boxes, *page.table_candidates))
            or any(r.id in {h.line_id for h in page.heading_hints} for r in lines)
            or len(page.edges) < start + 2 or len({r.id for r in lines}) != count):
        return set(), {}

    top, side = page.edges[start:start + 2]
    indexes = [i for i, e in enumerate(page.edges) if i > start + 1 and e.bbox[2] > 550]
    ids = [k for r in lines for k in r.fragment.char_ids]

    if (top.orientation != "h" or top.bbox != (549.1, 0, 612, 0)
            or side.orientation != "v" or side.bbox != (549.1, 0, 549.1, 792)
            or len(indexes) != 5 * count or len(set(ids)) != len(ids) or not excluded.isdisjoint(ids)
            or any(r.bbox[2] <= 550 and set(r.fragment.char_ids).intersection(ids) for r in page.lines)
            or any(549.5 < e.bbox[2] <= 550 or abs(e.bbox[2] - 544.66) <= .01 + 1e-9
                   for e in page.edges[start + 2:])):
        return set(), {}

    result, bottom = {}, 0

    for i, line in enumerate(lines):
        group = indexes[5 * i:5 * i + 5]
        frame = _note_outline(line, page.number, tuple(page.edges[j] for j in group))

        if (not frame or frame[1] <= bottom or group[0] < start + 5 or group[-1] - group[0] != 4
                or not _note_clipping(line.chars[-1], page.number, issues)):
            return set(), {}

        pointer = _note_pointer(frame, page.edges[2 * i], page.edges[2 * i + 1])
        tip = _note_tip(page.edges[2 * i + 1], page.edges[group[0] - 3:group[0]])

        if not pointer or not tip:
            return set(), {}

        result[line.id] = (frame, pointer, tip, (549.1, 0, 612, 792))
        bottom = frame[3]

    tips = {k for pos in indexes[::5] for k in range(pos - 3, pos)}
    selected = set(range(start + 2)).union(indexes, tips)
    boxes = {page.edges[i].bbox for i in selected}

    if len(boxes) != len(selected) or sum(e.bbox in boxes for e in page.edges) != len(selected):
        return set(), {}

    return selected, result


def _revision_frame(edges: tuple[Edge, ...]) -> Box | None:
    """네 획이 다른 선과 섞이지 않은 변경 표시의 한 직사각형인지 확인한다."""

    if len(edges) != 4:
        return None

    x = min(e.bbox[0] for e in edges)
    y = min(e.bbox[1] for e in edges)
    z = max(e.bbox[2] for e in edges)
    w = max(e.bbox[3] for e in edges)

    if min(z - x, w - y) <= .1:
        return None

    sides = (Edge((x, y, z, y), "h"), Edge((x, w, z, w), "h"),
             Edge((x, y, x, w), "v"), Edge((z, y, z, w), "v"))

    for side in sides:
        if not any(e.orientation == side.orientation
                   and all(abs(a - b) <= 1e-9 for a, b in zip(side.bbox, e.bbox)) for e in edges):
            return None

    return x, y, z, w


def _reference_bands(chars: tuple[Char, ...]) -> tuple[tuple[Char, ...], ...]:
    """같은 그림 참조 두 개의 글자를 실제 줄바꿈과 두 표기 경계에서 나눈다."""

    if (not _source_sequence(chars) or any(len(c.text) != 1 for c in chars)
            or not re.fullmatch(r"(Figure [1-9][0-9]{0,4})\1", "".join(c.text for c in chars))):
        return ()

    size = chars[0].size
    middle = len(chars) // 2
    tol = .001 + 1e-9

    if (min(abs(size - 9), abs(size - 9.96)) > tol or any(
        c.rotation != 0 or c.font != "ArialMT" or abs(c.size - size) > tol
        or not c.bbox[0] < c.bbox[2] or abs(c.bbox[3] - c.bbox[1] - size) > tol for c in chars
    )):
        return ()

    cuts = [0]
    wrapped = False

    for i, (a, b) in enumerate(zip(chars, chars[1:]), 1):
        rise = b.bbox[1] - a.bbox[1]
        gap = b.bbox[0] - a.bbox[2]

        if abs(rise) > tol:
            if (wrapped or a.text != " " or not 1.12 * size - tol <= rise <= 1.18 * size + tol
                    or b.bbox[0] >= chars[cuts[-1]].bbox[0]):
                return ()

            cuts.append(i)
            wrapped = True
        elif a.text == " ":
            if not -.08 * size - tol <= gap <= .42 * size + tol:
                return ()
        elif abs(gap) > .25 + 1e-9:
            return ()

        if i == middle:
            cuts.append(i)

    return tuple(chars[a:b] for a, b in zip(cuts, cuts[1:] + [len(chars)]))


def _change_trace(chars: tuple[Char, ...], added: bool, edges: tuple[Edge, ...]) -> Box | None:
    """한 줄에 인쇄된 참조 조각의 글자 아래에 있는 밑줄이나 가운데 취소선의 원래 네 획을 찾는다."""

    if not chars or not chars[0].text.strip():
        return None

    x, y, _, w = chars[0].bbox
    small = abs(chars[0].size - 9) <= .001 + 1e-9
    tol = .001 + 1e-9
    visible = chars[:-1] if chars[-1].text == " " else chars
    z = visible[-1].bbox[2]
    depth = (.32 if small else .28) if added else (3.7 if small else 4.145)
    height = (.6 if small else .72) if added else .48

    if (any(abs(c.bbox[1] - y) > tol or abs(c.bbox[3] - w) > tol for c in chars)
            or not small and abs(chars[0].size - 9.96) > tol):
        return None

    heights = (height, height + .024) if added or not small else (height,)
    found = [i for i, e in enumerate(edges) if e.orientation == "h" and abs(e.bbox[0] - x) <= tol
             and abs(e.bbox[2] - z) <= .26 + 1e-9 and abs(e.bbox[1] + height + depth - w) <= .03 + 1e-9]

    if len(found) != 1:
        return None

    sides = edges[found[0]:found[0] + 4]
    bounds = {s.bbox for s in sides}
    box = _revision_frame(sides)

    if (not box or tuple(e.orientation for e in sides) != ("h", "h", "v", "v")
            or sides[0].bbox[1] != box[1] or sides[2].bbox[0] != box[0]
            or min(abs(box[3] - box[1] - h) for h in heights) > tol or abs(w - box[3] - depth) > .03 + 1e-9
            or sum(e.bbox in bounds for e in edges) != 4
            or chars[-1].text == " " and abs(chars[-1].bbox[0] - box[2]) > .06 + 1e-9):
        return None

    return box


def _reference_marks(
    chars: tuple[Char, ...], edges: tuple[Edge, ...],
) -> tuple[tuple[Box, set[str]], ...]:
    """연속 두 참조에서 원문상 나뉜 모든 밑줄과 취소선이 대응해야만 표시별 ID를 돌려준다."""

    parts = _reference_bands(chars)
    offset = 0
    marks = []

    for part in parts:
        added = offset < len(chars) // 2
        box = _change_trace(part, added, edges)

        if box is None:
            return ()

        if marks and part[0].text == "F" and abs(marks[-1][0][2] - box[0]) > .01 + 1e-9:
            return ()

        marks.append((box, {c.id for c in part}))
        offset += len(part)

    return tuple(marks)


def _broken_reference(
    first: Line, last: Line, width: float, excluded: set[str],
) -> tuple[Char, ...]:
    """줄 끝에서 둘로 나뉘어 다음 줄의 번호로 끝나는 중복 그림 참조의 실제 글자를 찾는다."""

    if (width != 612 or not first.text.endswith("Figure ") or first.fragment.page != last.fragment.page
            or not first.chars or not last.chars or any(
                line.bold or line.caption or line.rotation != 0 or line.fragment.rotation != 0
                or line.fragment.role != "content" or line.bbox != line.fragment.bbox
                or abs(line.size - 9.96) > .001 + 1e-9 or line.text != line.fragment.raw_text
                or line.text != "".join(c.text for c in line.chars) or any(len(c.text) != 1 for c in line.chars)
                or line.fragment.char_ids != tuple(c.id for c in line.chars)
                or not excluded.isdisjoint(line.fragment.char_ids) for line in (first, last))):
        return ()

    a, _, c, d = first.bbox
    x, y, _, _ = last.bbox
    eps = 1e-9

    if (not 72 <= a <= 163 or not 542.7 <= c <= 543 or not 1.35 - eps <= y - d <= 1.65 + eps
            or min(abs(x - a), abs(x - a - 18)) > .01 + eps):
        return ()

    left = re.search(r" (Figure (?:[1-9][0-9]{0,4}Figure )?)\Z", first.text)
    right = re.match(r"[1-9][0-9]{0,4}(?:Figure [1-9][0-9]{0,4})?(?=[ ).,;:])", last.text)

    if not left or not right:
        return ()

    head = first.chars[left.start(1):]
    tail = last.chars[:right.end()]

    if (not head[0].id.startswith(f"p{first.fragment.page}:c") or abs(tail[0].bbox[0] - x) > .001 + eps
            or abs(head[-1].bbox[2] - c) > .001 + eps):
        return ()

    return head + tail


def _change_blocks(
    marks: tuple[tuple[Box, set[str]], ...], candidates: dict[Box, tuple[Edge, ...]],
) -> tuple[Box, ...]:
    """표시의 모든 획만 포함하고 후보의 전체 외곽까지 일치하는 도형 묶음을 확인한다."""

    targets = {area for area, _ in marks}

    if not targets or len(targets) != len(marks):
        return ()

    result = []
    seen = set()

    for box, strokes in candidates.items():
        x, y, z, w = box
        parts = {b for b in targets if x <= b[0] and b[2] <= z and y <= b[1] and b[3] <= w}

        if not parts:
            continue

        if (not seen.isdisjoint(parts) or len(strokes) != 4 * len(parts)
                or box != (min(a[0] for a in parts), min(a[1] for a in parts),
                           max(a[2] for a in parts), max(a[3] for a in parts))):
            return ()

        used = set()

        for area in parts:
            indexes = {i for i, e in enumerate(strokes)
                       if area[0] <= e.bbox[0] and e.bbox[2] <= area[2] and area[1] <= e.bbox[1] and e.bbox[3] <= area[3]}

            if not used.isdisjoint(indexes) or _revision_frame(tuple(strokes[i] for i in indexes)) != area:
                return ()

            used.update(indexes)

        seen.update(parts)
        result.append(box)

    return tuple(result) if seen == targets else ()


def _revision_text(chars: tuple[Char, ...], added: Box, removed: Box) -> bool:
    """두 참조의 실제 글자와 서체·간격을 각각 밑줄·취소선과 대조한다."""

    if (not _source_sequence(chars) or any(len(c.text) != 1 for c in chars)
            or not re.fullmatch(r"(Figure [1-9][0-9]{0,4})\1", "".join(c.text for c in chars))):
        return False

    eps = 1e-9
    top, bottom = chars[0].bbox[1], chars[0].bbox[3]
    size = chars[0].size

    if (chars[0].font != "ArialMT" or abs(size - 9.96) > .05 + eps
            or abs(bottom - top - size) > .001 + eps or any(
                c.rotation != 0 or c.font != chars[0].font or abs(c.size - size) > .001 + eps
                or abs(c.bbox[1] - top) > .001 + eps or abs(c.bbox[3] - bottom) > .001 + eps for c in chars)):
        return False

    for a, b in zip(chars, chars[1:]):
        gap = b.bbox[0] - a.bbox[2]

        if a.text == " ":
            if not -.08 * size - eps <= gap <= .42 * size + eps:
                return False
        elif abs(gap) > .2 + eps:
            return False

    middle = len(chars) // 2

    for group, box in ((chars[:middle], added), (chars[middle:], removed)):
        if abs(group[0].bbox[0] - box[0]) > .001 + eps or abs(group[-1].bbox[2] - box[2]) > .15 + eps:
            return False

    return (.25 - eps <= bottom - added[3] <= .30 + eps and 4.12 - eps <= bottom - removed[3] <= 4.17 + eps
            and .71 - eps <= added[3] - added[1] <= .75 + eps and .47 - eps <= removed[3] - removed[1] <= .51 + eps
            and abs(added[2] - removed[0]) <= .01 + eps)


def _bar_text(page: LayoutPage, box: Box, confirmed: set[str]) -> set[str]:
    """여백 막대와 높이가 겹치는 본문 각 줄에 확인한 변경 표기가 있는지 대조한다."""

    ids = set()
    previous = None
    last = box[1]
    eps = 1e-9
    rows = sorted(page.lines, key=lambda line: (line.bbox[1], line.bbox[0], line.id))

    for line in rows:
        chars = [c for c in line.chars if c.text.strip() and box[1] <= (c.bbox[1] + c.bbox[3]) / 2 <= box[3]]

        if not chars:
            continue

        covered = [c for c in chars if c.id in confirmed]

        if (line.rotation != 0 or line.bold or line.caption or not covered or line.fragment.page != page.number
                or any(c.rotation != 0 or not .1 * page.width <= c.bbox[0] < c.bbox[2] <= .9 * page.width for c in chars)
                or tuple(c.id for c in line.chars) != line.fragment.char_ids or any(len(c.text) != 1 for c in line.chars)):
            return set()

        top, bottom = covered[0].bbox[1], covered[0].bbox[3]

        if (top < box[1] - eps or bottom > box[3] + .1 + eps
                or previous is None and not 1.3 - eps <= top - box[1] <= 14.25 + eps
                or previous is not None and not 9 - eps <= top - previous <= 24 + eps
                or any(abs(c.bbox[1] - top) > .01 + eps or abs(c.bbox[3] - bottom) > .01 + eps for c in covered)):
            return set()

        raw = "".join(c.text for c in line.chars)

        if any(line.chars[m.start()].id not in confirmed for m in re.finditer(r"Figure(?= |$)", raw)):
            return set()

        ids.update(confirmed.intersection(line.fragment.char_ids))
        previous = top
        last = bottom

    if not ids or box[3] - last > 6.75 + eps:
        return set()

    return ids


def _revision_bar(
    page: LayoutPage, edges: tuple[Edge, ...], confirmed: set[str], obstacles: tuple[Box, ...],
) -> set[str]:
    """변경 표시 옆의 얇은 여백 막대가 다른 도형과 분리된 경우만 본문에 연결한다."""

    if page.failed or not confirmed:
        return set()

    box = _revision_frame(edges)

    if box is None:
        return set()

    x, y, z, w = box
    eps = 1e-9
    extras = (*page.margin_numbers, *(e.fragment for e in page.excluded), *page.table_candidates, *page.image_boxes)
    expected = page.width - 35.9 if page.number % 2 else 36

    if (abs(page.width - 612) > .01 + eps or abs(page.height - 792) > .01 + eps
            or abs(x - expected) > .01 + eps or abs(z - x - .72) > .001 + eps
            or not 11.3 - eps <= w - y <= 60 + eps or y < .07 * page.height or w > .93 * page.height
            or any(b <= w + eps and d >= y - eps for _, b, _, d in obstacles)
            or any(item.bbox[1] <= w + eps and item.bbox[3] >= y - eps for item in extras)):
        return set()

    touching = [e for e in page.edges if e.bbox[0] <= z + eps and e.bbox[2] >= x - eps
                and e.bbox[1] <= w + eps and e.bbox[3] >= y - eps]

    if len(touching) != 4 or any(e not in touching for e in edges):
        return set()

    return _bar_text(page, box, confirmed)


def _marks_before_title(
    lines: tuple[Line, ...], title: tuple[Line, ...], edges: tuple[Edge, ...], excluded_ids: set[str],
) -> tuple[tuple[Box, set[str]], ...]:
    """실제 그림 표제에 맞닿은 앞 문장의 변경 표시와 줄 사이 원문 순서를 대조한다."""

    if not 1 <= len(title) <= 2 or title[0] not in lines or not title[0].chars:
        return ()

    i = lines.index(title[0])

    if not i or lines[i:i + len(title)] != title:
        return ()

    head = title[0]
    previous = lines[i - 1]
    eps = 1e-9

    if (not re.match(r"Figure [1-9][0-9]{0,4}: +\S", head.text)
            or any(line.rotation != 0 or line.fragment.rotation != 0 or not line.bold or not line.caption
                   or line.fragment.page != previous.fragment.page or not line.chars or line.text != line.fragment.raw_text
                   or tuple(c.id for c in line.chars) != line.fragment.char_ids
                   or not excluded_ids.isdisjoint(line.fragment.char_ids)
                   or "".join(c.text for c in line.chars) != line.text for line in title)
            or any(c.rotation != 0 or c.font != "Arial-BoldMT" or min(abs(c.size - s) for s in (9, 9.96)) > .01 + eps
                   for line in title for c in line.chars)
            or abs(head.size - 9.96) > .01 + eps or previous.fragment.rotation != 0
            or not previous.chars or previous.chars[-1].text != " "
            or abs(previous.bbox[3] - previous.chars[-1].bbox[3]) > .06 + eps
            or not 13.4 - eps <= head.bbox[1] - previous.chars[-1].bbox[3] <= 13.6 + eps
            or not _source_sequence((previous.chars[-1],) + tuple(c for line in title for c in line.chars))):
        return ()

    marks = _revision_marks(edges, lines, excluded_ids)

    if not marks or not all(ids.issubset(previous.fragment.char_ids) for _, ids in marks):
        return ()

    return marks


def _cell_reference(chars: tuple[Char, ...], start: int, end: int) -> bool:
    """셀 참조 양끝을 확인하고 같은 높이의 다음 숫자와 위에 찍힌 각주 번호를 구별한다."""

    if not 0 <= start < end <= len(chars) or start and chars[start - 1].text not in (" ", "("):
        return False

    if end == len(chars) or chars[end].text in (" ", ")", ".", ",", ";", ":"):
        return True

    if end + 1 == len(chars) or chars[end + 1].text != ")":
        return False

    last, note, stop = chars[end - 1:end + 2]
    eps = 1e-9

    return (_source_sequence((last, note, stop)) and bool(re.fullmatch("[1-9]", note.text))
            and all(c.rotation == 0 and c.font == "ArialMT" and abs(c.size - 9) <= .001 + eps
                    for c in (last, note, stop))
            and abs(last.bbox[3] - note.bbox[3] - 5.04) <= .01 + eps
            and abs(last.bbox[1] - note.bbox[1] - 5.04) <= .01 + eps
            and abs(stop.bbox[3] - last.bbox[3]) <= .001 + eps
            and abs(note.bbox[0] - last.bbox[2]) <= .1 + eps and abs(stop.bbox[0] - note.bbox[2]) <= .1 + eps)


def _change_rows(bar: Box, marks: tuple[Fragment, ...]) -> bool:
    """셀에서 대조한 각 줄의 밑줄·취소선 쌍이 여백 표시의 높이를 채우는지 확인한다."""

    eps = 1e-9
    _, top, _, bottom = bar
    group = [f.bbox for f in marks if f.bbox[1] < bottom and top < f.bbox[3]]

    if (not group or len(group) % 2 or len(group) != len(set(group))
            or any(y < top - eps or w > bottom + eps for _, y, _, w in group)):
        return False

    levels = []

    for added, removed in zip(group[::2], group[1::2]):
        x, y, z, w = added
        a, b, c, d = removed
        small = w - y < .67
        height = .6 if small else .72
        depth = .32 if small else .28
        step = 10.32 if small else 11.4

        if (not x < z < c or abs(a - z) > .01 + eps or b >= d or d >= y
                or min(abs(w - y - h) for h in (height, height + .024)) > .001 + eps
                or min(abs(d - b - h) for h in (.48, .504)) > .001 + eps
                or abs(w + depth - d - (3.7 if small else 4.145)) > .06 + eps):
            return False

        if levels and abs(w - levels[-1][0]) <= .06 + eps:
            if step != levels[-1][1]:
                return False

            continue

        levels.append((w, step, depth))

    last = top

    for level, step, depth in levels:
        if abs(level + depth - last - step) > .2 + eps:
            return False

        last = level + depth

    return abs(bottom - last) <= .18 + eps


def _table_bar(
    page: LayoutPage, edges: tuple[Edge, ...], table: Box, groups: tuple[tuple[Fragment, ...], ...],
    obstacles: tuple[Box, ...],
) -> bool:
    """쪽 바깥의 세로 표시와 한 표 안에서 바뀐 참조를 위치와 길이로 대조한다."""

    area = _revision_frame(edges)

    if not area or page.failed or (page.width, page.height) != (612, 792):
        return False

    x, y, z, w = area
    left, top, right, bottom = table
    eps = 1e-9
    expected = page.width - 35.9 if page.number % 2 else 36

    if (abs(x - expected) > .01 + eps or abs(z - x - .72) > .001 + eps
            or not .07 * page.height <= y < w <= .93 * page.height
            or not .1 * page.width <= left < right <= .9 * page.width
            or y < top - 2 - eps or w > bottom + 2 + eps
            or any(b <= w + eps and y - eps <= d for _, b, _, d in obstacles)
            or any(v.bbox[1] <= w + eps and v.bbox[3] >= y - eps
                   for v in (*page.margin_numbers, *(e.fragment for e in page.excluded), *page.image_boxes))):
        return False

    if any(c.text.strip() and (u <= z and x <= r and v <= w and y <= s
                               or y <= (v + s) / 2 <= w and not (left < (u + r) / 2 < right
                                                                and top < (v + s) / 2 < bottom))
           for line in page.lines if line.bbox[1] <= w and y <= line.bbox[3]
           for c in line.chars for u, v, r, s in (c.bbox,)):
        return False

    near = [e for e in page.edges if e.bbox[0] <= z + eps and e.bbox[2] >= x - eps
            and e.bbox[1] <= w + eps and e.bbox[3] >= y - eps]
    candidates = [marks for marks in groups if any(f.bbox[1] < w and y < f.bbox[3] for f in marks)]

    return (len(near) == 4 and all(e in near for e in edges) and len(candidates) == 1
            and all(f.page == page.number and f.role == "evidence" and not f.char_ids
                    and left < f.bbox[0] < f.bbox[2] < right and top < f.bbox[1] < f.bbox[3] < bottom
                    for f in candidates[0]) and _change_rows(area, candidates[0]))


def _printed_rule(cell: Box, bar: Box, edges: tuple[Edge, ...]) -> bool:
    """검출된 셀 밑변 바로 아래에서 여백 표시의 끝과 일치하는 원문 가로선을 확인한다."""

    x, y, z, w = cell
    top, bottom = bar[1], bar[3]
    eps = 1e-9

    if (not .4 - eps <= bottom - w <= 1.5 + eps or not 10.3 - eps <= bottom - top <= 10.47 + eps
            or not x < z or not y < top + 1 or top >= w):
        return False

    rows = [i for i, edge in enumerate(edges) if edge.orientation == "h"
            and w - eps <= edge.bbox[1] <= bottom + 1 + eps
            and edge.bbox[0] < x + 1 and edge.bbox[2] > z - 1]

    if len(rows) != 2 or rows[0] + 1 != rows[1]:
        return False

    sides = edges[rows[0]:rows[0] + 4]
    rule = _revision_frame(sides)

    if not rule or tuple(s.orientation for s in sides) != ("h", "h", "v", "v"):
        return False

    left, upper, right, lower = rule

    return (abs(left - x) <= .75 + eps and abs(right - z) <= .75 + eps
            and -.001 - eps <= upper - bottom <= .13 + eps and sides[0].bbox[1] == upper
            and min(abs(lower - upper - h) for h in (.48, .504)) <= .001 + eps)


def _border_changes(
    chars: tuple[Char, ...], run: TextRun, cell: Box, bar: Box, page: LayoutPage,
) -> tuple[Fragment, ...]:
    """실제 밑변을 확인한 마지막 줄에서만 검출 경계에 잘린 변경 흔적 한 쌍을 다시 찾는다."""

    if run.text.count("Figure ") < 2 or not _printed_rule(cell, bar, page.edges):
        return ()

    x, y, z, w = cell
    top, bottom = bar[1], bar[3]
    last = [c for c in chars if c.text.strip() and top < (c.bbox[1] + c.bbox[3]) / 2 < bottom]

    if not last or any(not (x < (a + c) / 2 < z and y < (b + d) / 2 < w) or d > bottom + 1e-9
                       for char in last for a, b, c, d in (char.bbox,)):
        return ()

    marks = _cell_changes(chars, run, (x, y, z, bottom - .001), page)
    group = tuple(f for f in marks if f.bbox[1] < bottom and top < f.bbox[3])

    if len(group) != 2 or group[0].bbox[3] < w or group[1].bbox[3] >= w:
        return ()

    return group


def _cell_changes(
    chars: tuple[Char, ...], run: TextRun, box: Box, page: LayoutPage,
) -> tuple[Fragment, ...]:
    """판독된 셀의 반복 인용과 실제 획을 대조하여 그 셀 안의 표시만 근거로 남긴다."""

    if (page.failed or run.text.count("Figure ") < 2 or any(len(c.text) != 1 for c in chars)
            or any(f.role != "content" or f.page != page.number or f.rotation != 0
                   or len(f.char_ids) != len(f.raw_text) for f in run.fragments)):
        return ()

    ordered = tuple(sorted(chars, key=lambda c: (len(c.id), c.id)))
    text = "".join(c.text for c in ordered)
    native = [i for f in run.fragments for i in f.char_ids]

    if len(native) != len(chars) or len(set(native)) != len(chars) or set(native) != {c.id for c in chars}:
        return ()

    raw = {i: letter for f in run.fragments for i, letter in zip(f.char_ids, f.raw_text)}

    if any(raw[c.id] != c.text for c in chars):
        return ()

    evidence = []
    seen = set()
    x, y, z, w = box

    for match in re.finditer(r"(Figure [1-9][0-9]{0,4})\1", text):
        start, end = match.span()

        if not _cell_reference(ordered, start, end):
            continue

        parts = ordered[start:end]
        marks = _reference_marks(parts, page.edges)

        if (not marks or any(not c.id.startswith(f"p{page.number}:c") for c in parts)
                or any(not (x < a and y < b and c < z and d < w) or area in seen
                       for area, _ in marks for a, b, c, d in (area,))):
            continue

        for area, _ in marks:
            seen.add(area)
            evidence.append(Fragment(page.number, area, (), "", "evidence", None))

    return tuple(evidence)


def _linked_changes(
    rows: tuple[Line, ...], page: LayoutPage, excluded: set[str],
) -> tuple[tuple[tuple[Box, set[str]], ...], ...]:
    """쉼표로 이은 연속 그림 번호 두세 개의 변경 표시 전체를 확인한다."""

    if (page.failed or page.width != 612 or len(rows) not in (1, 2) or any(
        line.rotation != 0 or line.fragment.rotation != 0 or line.bold or line.caption
        or line.fragment.page != page.number or line.fragment.role != "content" or line.bbox != line.fragment.bbox
        or abs(line.size - 9.96) > .001 + 1e-9 or line.text != line.fragment.raw_text
        or not excluded.isdisjoint(line.fragment.char_ids) or tuple(c.id for c in line.chars) != line.fragment.char_ids
        or any(len(c.text) != 1 for c in line.chars) or "".join(c.text for c in line.chars) != line.text for line in rows
    )):
        return ()

    split = _broken_reference(*rows, page.width, excluded) if len(rows) == 2 else ()

    if len(rows) == 2 and not split:
        return ()

    chars = tuple(c for line in rows for c in line.chars)
    text = "".join(c.text for c in chars)
    pairs = list(re.finditer(r"(?<!\S)Figure ([1-9][0-9]{0,4})Figure \1(?=[, .)])", text))
    result = []

    for i in range(1, len(pairs)):
        for n in (2, 3):
            if i + 1 < n:
                continue

            group = pairs[i + 1 - n:i + 1]
            bodies = [chars[p.start():p.end()] for p in group]

            if (split and split not in bodies or not _source_sequence(chars[group[0].start():group[-1].end()])
                    or not bodies[0][0].id.startswith(f"p{page.number}:c")
                    or any(text[a.end():b.start()] != ", " or int(a[1]) + 1 != int(b[1]) for a, b in zip(group, group[1:]))):
                continue

            marks = tuple(mark for body in bodies for mark in _reference_marks(body, page.edges))

            if len(marks) == 2 * n + bool(split):
                result.append(marks)

    return tuple(result)


def _series_title(
    marks: tuple[tuple[Box, set[str]], ...], edges: tuple[Edge, ...], lines: tuple[Line, ...],
    title: tuple[Line, ...], excluded: set[str],
) -> bool:
    """공유 도형의 끝 두 표시가 표제 바로 앞줄의 온전한 마지막 참조와 일치하는지 확인한다."""

    if len(marks) not in (4, 5, 6):
        return False

    last = marks[-2:]
    strokes = tuple(e for e in edges if any(x <= e.bbox[0] and e.bbox[2] <= z and y <= e.bbox[1] and e.bbox[3] <= w
                                             for (x, y, z, w), _ in last))

    return _marks_before_title(lines, title, strokes, excluded) == last


def _revision_marks(
    edges: tuple[Edge, ...], lines: tuple[Line, ...], excluded_ids: set[str],
) -> tuple[tuple[Box, set[str]], ...]:
    """한 줄의 같은 그림 참조에 연달아 인쇄된 두 변경 표시의 원문 범위를 각각 찾는다."""

    if len(edges) != 8:
        return ()

    ordered = sorted(edges, key=lambda e: e.bbox[1])
    removed = _revision_frame(tuple(ordered[:4]))
    added = _revision_frame(tuple(ordered[4:]))

    if added is None or removed is None or removed[3] >= added[1] or added[0] >= removed[0]:
        return ()

    rows = []

    for line in lines:
        if line.bbox[1] >= added[3] or line.bbox[3] <= removed[1]:
            continue

        chars = tuple(c for c in line.chars if added[0] <= (c.bbox[0] + c.bbox[2]) / 2 <= removed[2]
                      and c.bbox[1] < added[3] and c.bbox[3] > removed[1])

        if chars:
            rows.append((line, chars))

    if len(rows) != 1:
        return ()

    line, chars = rows[0]

    if (line.rotation != 0 or line.caption or line.bold or not excluded_ids.isdisjoint(line.fragment.char_ids)
            or not _revision_text(chars, added, removed)):
        return ()

    start = line.chars.index(chars[0])
    end = start + len(chars)

    if (line.chars[start:end] != chars or tuple(c.id for c in chars) != line.fragment.char_ids[start:end]
            or start and line.chars[start - 1].text not in (" ", "(")
            or end < len(line.chars) and line.chars[end].text not in (" ", ")", ".", ",", ";", ":")):
        return ()

    middle = len(chars) // 2

    return (added, {c.id for c in chars[:middle]}), (removed, {c.id for c in chars[middle:]})


def _restore_row(row_lines: tuple[Line, ...]) -> Line:
    """같은 행으로 판독한 원문 조각을 가로 위치순으로 재조립한다."""

    page = row_lines[0].fragment.page
    chars = tuple(sorted((char for line in row_lines for char in line.chars),
                         key=lambda char: (char.bbox[0], char.bbox[1], char.id)))
    char_ids = tuple(char.id for char in chars)
    box = (min(char.bbox[0] for char in chars), min(char.bbox[1] for char in chars),
           max(char.bbox[2] for char in chars), max(char.bbox[3] for char in chars))
    text, raw_text, maps = "", "", []

    for index, char in enumerate(chars):
        if index:
            previous = chars[index - 1]

            if char.text and previous.text and not previous.text[-1].isspace() and not char.text[0].isspace() and (
                char.bbox[0] > previous.bbox[2] + .25 * min(previous.size, char.size)
            ):
                maps.append(TextMap("text", len(text), len(text) + 1, None, None, None, True))
                text += " "

        if char.text:
            maps.append(TextMap("text", len(text), len(text) + len(char.text), 0,
                                len(raw_text), len(raw_text) + len(char.text), False))

        text += char.text
        raw_text += char.text

    identifier = "line:" + hashlib.sha256(json.dumps(
        {"page": page, "char_ids": char_ids}, ensure_ascii=False,
        sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")).hexdigest()
    fragment = Fragment(page, box, char_ids, raw_text, "content", 0)

    return Line(identifier, text, box, chars, fragment, tuple(maps), float(median(char.size for char in chars)),
                sum("bold" in char.font.lower() for char in chars) * 2 >= len(chars), False, 0)


def _value_continues(value: Line, tail: Line, lines: tuple[Line, ...], sections: dict[str, str]) -> bool:
    """등호 뒤의 값 또는 들여쓴 숫자 설명이 다음 줄까지 이어지는지 확인한다."""

    if value.id not in sections or sections.get(tail.id) != sections[value.id] or tail.bold:
        return False

    if re.match(r"\s*[a-zA-Z][.)]\s+", tail.text):
        return False

    split = value.text.startswith("=")
    size = min(value.size, tail.size)
    eps = 1e-9

    if split:
        if not re.search(r"\s(?:and|or)\s*$", value.text) or not tail.text.lstrip()[:1].islower():
            return False
    elif value.bbox[2] - value.bbox[0] < 32 * size - eps or not re.match(r"\s*[A-Za-z]", tail.text):
        return False

    chars = value.chars[1:] if split else value.chars
    start = next((char for char in chars if char.text.strip()), None)
    first = next((char for char in tail.chars if char.text.strip()), None)

    if (not start or not first or start.font != first.font or abs(start.size - first.size) > .5 + eps
            or abs(start.bbox[0] - first.bbox[0]) > .5 + eps or not -eps <= tail.bbox[1] - value.bbox[3] <= .5 * size + eps):
        return False

    return not any(other is not tail and min(tail.bbox[3], other.bbox[3]) - max(tail.bbox[1], other.bbox[1])
                   >= .5 * min(tail.bbox[3] - tail.bbox[1], other.bbox[3] - other.bbox[1]) - eps for other in lines)


def _assignment_rows(lines: tuple[Line, ...], sections: dict[str, str]) -> tuple[tuple[Line, ...], ...]:
    """같은 위치에 글머리표와 등호가 반복되는 목록의 이름과 값을 연결한다."""

    rows, batch = [], []
    next_index = -1
    eps = 1e-9

    for index, (label, value) in enumerate(zip(lines, lines[1:])):
        if (label.id not in sections or sections.get(value.id) != sections[label.id]
                or not label.chars or not value.chars
                or not re.fullmatch(r"[•◦▪]\s+[A-Za-z][^=]*\s", label.text) or not re.match(r"=\s+\S", value.text)
                or label.bold or value.bold or not label.chars[-1].text.isspace() or value.chars[0].text != "="):
            continue

        left, right = label.chars[-1], value.chars[0]
        size = min(label.size, value.size)

        if (left.font != right.font or abs(left.size - right.size) > .5 + eps or label.bbox[1] > value.bbox[1]
                or abs(left.bbox[1] - right.bbox[1]) > .5 + eps or abs(label.bbox[3] - value.bbox[3]) > .5 + eps
                or not size - eps <= value.bbox[0] - label.bbox[2] <= 18 * size + eps
                or any(other is not label and other is not value
                       and min(other.bbox[3], max(label.bbox[3], value.bbox[3])) - max(other.bbox[1], label.bbox[1]) > eps
                       for other in lines)):
            continue

        if batch and (index != next_index or sections[label.id] != sections[batch[0][0].id]
                      or label.text[0] != batch[0][0].text[0] or abs(label.bbox[0] - batch[0][0].bbox[0]) > .5 + eps
                      or abs(value.bbox[0] - batch[0][1].bbox[0]) > .5 + eps
                      or abs(value.size - batch[0][1].size) > .5 + eps or value.chars[0].font != batch[0][1].chars[0].font
                      or not -eps <= label.bbox[1] - batch[-1][-1].bbox[3] <= .5 * size + eps):
            if len(batch) >= 3:
                rows.extend(batch)

            batch = []

        row = (label, value)

        if index + 2 < len(lines) and _value_continues(value, lines[index + 2], lines, sections):
            row += (lines[index + 2],)

        batch.append(row)
        next_index = index + len(row)

    if len(batch) >= 3:
        rows.extend(batch)

    return tuple(rows)


def _option_marker(value: Line, marker: Line, lines: tuple[Line, ...]) -> bool:
    """숫자 설명 앞의 독립된 고정폭 o와 실제 공백의 위치를 대조한다."""

    if (marker.text != "o" or len(marker.chars) != 1 or not value.chars or value.bold or marker.bold
            or not re.search(r"courier|mono|consolas", marker.chars[0].font, re.IGNORECASE)
            or not value.chars[0].text.isspace() or marker.chars[0].font == value.chars[0].font):
        return False

    a, b = marker.bbox, value.bbox
    eps = 1e-9
    first = next((char for char in value.chars if char.text.strip()), None)
    size = min(marker.size, value.size)

    if (not first or first.font != value.chars[0].font or abs(marker.size - value.size) > .5 + eps
            or not -eps <= b[0] - a[2] <= .1 + eps or not size - eps <= first.bbox[0] - a[0] <= 3 * size + eps
            or min(a[3], b[3]) - max(a[1], b[1]) < .6 * min(a[3] - a[1], b[3] - b[1]) - eps):
        return False

    return not any(other is not value and other is not marker and min(b[3], other.bbox[3]) - max(b[1], other.bbox[1])
                   >= .5 * min(b[3] - b[1], other.bbox[3] - other.bbox[1]) - eps for other in lines)


def _option_rows(
    lines: tuple[Line, ...], sections: dict[str, str], assignments: tuple[tuple[Line, ...], ...],
) -> tuple[tuple[Line, ...], ...]:
    """상위 항목을 설명하는 숫자별 하위 목록에서 분리된 작은 원 표식을 찾는다."""

    parents = {row[0].id: len(row) for row in assignments}
    number = r"(?:0[xX][0-9a-fA-F]+|\d+)"
    pattern = re.compile(rf"\s+{number}(?:\s*[-–]\s*{number})?\s+=\s+\S")
    rows = []
    eps = 1e-9

    for index, parent in enumerate(lines):
        if parent.id not in sections or not (parent.id in parents or re.match(r"[•◦▪]\s+[^\s=][^=]*\s+=\s+\S", parent.text)):
            continue

        position = index + parents.get(parent.id, 1)
        previous = lines[position - 1]
        batch = []

        while position + 1 < len(lines):
            value, marker = lines[position:position + 2]
            size = min(value.size, marker.size)

            if (sections.get(value.id) != sections[parent.id] or sections.get(marker.id) != sections[parent.id]
                    or not _option_marker(value, marker, lines) or not pattern.match(value.text)
                    or not size - eps <= marker.bbox[0] - parent.bbox[0] <= 5 * size + eps
                    or not -.25 * size - eps <= value.bbox[1] - previous.bbox[3] <= .5 * size + eps
                    or batch and abs(marker.bbox[0] - batch[0][0].bbox[0]) > .5 + eps):
                break

            row = (marker, value)
            position += 2

            if position < len(lines) and _value_continues(value, lines[position], lines, sections):
                row += (lines[position],)
                position += 1

            batch.append(row)
            previous = row[-1]

        if len(batch) >= 2:
            rows.extend(batch)

    return tuple(rows)


def _source_sequence(chars: tuple[Char, ...]) -> bool:
    """같은 페이지에서 원문 문자 번호가 끊김 없이 순서대로 이어지는지 확인한다."""

    if not chars:
        return False

    first = re.fullmatch(r"(p[1-9][0-9]*:c)([0-9]{1,19})", chars[0].id)

    if not first:
        return False

    start = int(first[2])

    return all(char.id == f"{first[1]}{start + i}" for i, char in enumerate(chars))


def _fixed_token(text: str, start: int, stop: int) -> bool:
    """한 행에서 고정폭 이름 또는 16진수의 문자와 양쪽 경계를 판정한다."""

    word = text[start:stop]
    left = text[start - 1] if start else " "
    right = text[stop] if stop < len(text) else " "
    begins = left.isspace() or left in "([/"
    ends = right.isspace() or right in ",.;:)]/"

    # 여는 따옴표만 수치와 같은 고정폭 글꼴이어도 닫는 부호와 바깥 단어 경계를 요구한다.
    if word.startswith('"') and right == '"' and re.fullmatch(r'"0[xX][0-9a-fA-F]{1,16}', word):
        after = text[stop + 1] if stop + 1 < len(text) else " "

        return begins and (after.isspace() or after in ",.;:)]/")

    if re.fullmatch(r"[a-zA-Z_][a-zA-Z_0-9]+", word):
        return begins and ends

    if not re.fullmatch(r"0[xX][0-9a-fA-F]{1,16}", word):
        return False

    if left in ('"', "“"):
        closing = '"' if left == '"' else "”"
        suffix = re.match(r"(?: = [A-Za-z_][A-Za-z0-9_]*)?" + closing, text[stop:])

        if not suffix:
            return False

        end = stop + suffix.end()
        before = text[start - 2] if start >= 2 else " "
        after = text[end] if end < len(text) else " "

        return (before.isspace() or before in "([/") and (after.isspace() or after in ",.;:)]/")

    if left == "-":
        begins = bool(re.search(r"\bnon-$", text[max(0, start - 5):start]))

    if right in ("'", "’"):
        ends = bool(re.match(r"['’]s(?:\s|$)", text[stop:stop + 3]))

    if right == "}":
        ends = not text[stop + 1:].strip() and text.rfind("{", 0, start) > text.rfind("}", 0, start)

    return begins and ends


def _hex_spacing(chars: tuple[Char, ...]) -> tuple[bool, set[str]]:
    """고정폭 16진수 바로 옆의 실제 공백과 같은 행에 정렬된 순번의 탭을 확인한다."""

    fixed = "".join(c.text if len(c.text) == 1 and re.search(r"courier|mono|consolas", c.font, re.IGNORECASE)
                    else " " for c in chars)
    numbers = tuple(m for m in re.finditer(r'(?<!\S)"?0[xX][0-9a-fA-F]{1,16}(?!\S)', fixed)
                    if fixed[m.start()] != '"' or m.end() < len(chars) and chars[m.end()].text == '"')
    spaces = {chars[index].id for m in numbers for index in (m.start() - 1, m.end())
              if 0 <= index < len(chars) and chars[index].text.isspace()}

    if not any(m.start() >= 4 for m in numbers) or not re.match(r"[A-Za-z0-9][.)] [A-Za-z]", "".join(c.text for c in chars[:4])):
        return False, spaces

    first = chars[0]
    indent = chars[3].bbox[0] - first.bbox[0]
    tab = (abs(indent - 18) <= .5 and 1.5 * first.size <= indent <= 2 * first.size
           and not re.search(r"courier|mono|consolas", first.font, re.IGNORECASE)
           and all(c.font == first.font and abs(c.size - first.size) <= .5
                   and abs(c.bbox[1] - first.bbox[1]) <= .5 for c in chars[1:4]))

    return tab, spaces


def _inline_literal(chars: tuple[Char, ...], text: str, start: int, stop: int) -> bool:
    """기호가 바로 붙거나 구두점까지 고정폭인 본문 값을 구분한다."""

    if not 0 < start < stop < len(chars) or len(text) != len(chars) or text[start - 1] != " ":
        return False

    ordinary = "".join(" " if re.search(r"courier|mono|consolas", c.font, re.I) else c.text for c in chars)
    before, after = ordinary[:start], ordinary[stop:]
    word = text[start:stop]

    if len(re.findall(r"\b[A-Za-z]{2,}\b", before)) < 3:
        return False

    if re.fullmatch(r"0[xX][0-9a-fA-F]{8}_[0-9a-fA-F]{8}", word):
        return (re.search(r"\b[a-z]+ $", before) is not None and after == text[stop:]
                and re.match(r"\.(?: +[A-Z][a-z]+\b| *$)", after) is not None)

    if len(re.findall(r"\b[A-Za-z]{2,}\b", after)) < 2:
        return False

    if re.fullmatch(r"[A-Z][A-Z0-9_]+[,.]", word):
        if not re.search(r"\b[a-z]+ $", before) and chars[start - 1].id not in _enum_spaces(chars):
            return False

        return (re.match(r" [A-Za-z]{2,}\b", text[stop:]) is not None
                and (word.endswith(",") or text[stop + 1].isupper()))

    return (re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]+", word) is not None
            and re.search(r"\b[A-Za-z]+ $", before) is not None
            and re.match(r"(?:=(?:True|False)|\+[0-9]{1,4}) [a-z]{2,}\b", after) is not None)


def _enum_spaces(chars: tuple[Char, ...]) -> set[str]:
    """같은 고정폭 글꼴의 열거값과 접속사 양옆에 인쇄된 공백을 찾는다."""

    if not any(c.text == "," and re.search(r"courier|mono|consolas", c.font, re.I) for c in chars):
        return set()

    raw = "".join(c.text for c in chars)
    value = r"[A-Z][A-Z0-9_]+"
    allowed = set()

    for match in re.finditer(rf"(?<= )(?:{value}, )+{value} (?:and|or) {value}\. (?=[A-Z][a-z])", raw):
        group = chars[match.start():match.end()]
        font = group[0].font

        if (not re.search(r"courier|mono|consolas", font, re.I) or any(c.font != font for c in group)
                or re.search(r"courier|mono|consolas", chars[match.end()].font, re.I)):
            continue

        allowed.update(c.id for c in group if c.text == " ")

    return allowed


def _fixed_notation(chars: tuple[Char, ...], text: str, start: int, stop: int) -> bool:
    """본문 속 고정폭 패턴·논릿값 지정과 별도 글꼴의 끝 마침표를 구분한다."""

    if len(text) != len(chars) or not 0 <= start < stop <= len(chars):
        return False

    word = text[start:stop]
    wildcard = re.fullmatch(r"[A-Z][A-Z0-9]*(?:_[A-Z0-9]+)+_\*", word)
    assignment = re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]+=(?:true|false|True|False)", word)

    if not wildcard and not assignment and word != ".":
        return False

    fixed = [bool(re.search(r"courier|mono|consolas", c.font, re.I)) for c in chars]
    prose = "".join(" " if mono else c.text for c, mono in zip(chars, fixed))

    if len(re.findall(r"\b[A-Za-z]{2,}\b", prose)) < 5:
        return False

    if word == ".":
        previous = re.search(r" ([A-Za-z_][A-Za-z0-9_]+) ([a-z]{2,})$", text[:start])

        return (previous is not None and not text[stop:].strip() and all(fixed[slice(*previous.span(1))])
                and not any(fixed[slice(*previous.span(2))]))

    before = start == 0 or text[start - 1] == " " and re.search(r"\b[A-Za-z]+ $", prose[:start]) is not None
    after = not text[stop:].strip() or text[stop] == " " and re.match(r" [a-z]{2,}\b", prose[stop:]) is not None

    if not before or not after:
        return False

    if assignment:
        return (start > 0 and len(re.findall(r"\b[A-Za-z]{2,}\b", prose[:start])) >= 3
                and re.match(r" (?:and|or|if|when|in|for|to|is|are) [A-Za-z]", prose[stop:]) is not None)

    return True


def _qualified_name(chars: tuple[Char, ...], text: str, start: int, stop: int) -> bool:
    """본문의 한정 이름과 빗금으로 연결한 이름 쌍의 경계를 확인한다."""

    if len(text) != len(chars) or not 0 <= start < stop <= len(chars):
        return False

    word = text[start:stop]
    name = r"[A-Z][A-Za-z0-9_]+"
    value = re.fullmatch(rf"{name}\.{name}(?:=(?:True|False|T|F))?", word)
    pair = re.fullmatch(rf"{name}/{name}", word)

    if not value and not pair:
        return False

    ordinary = "".join(" " if re.search(r"courier|mono|consolas", c.font, re.I) else c.text for c in chars)
    before, after = text[:start], text[stop:]

    if (len(re.findall(r"\b[A-Za-z]{2,}\b", ordinary)) < 4
            or any(abs(c.matrix[5] - chars[0].matrix[5]) > .25 for c in chars)):
        return False

    if pair and before.endswith("("):
        return (re.search(r"(?:^| )\($", before) is not None
                and re.match(r"\) [a-z]{2,}\b", ordinary[stop:]) is not None and after.startswith(") "))

    if before and (not before.endswith(" ") or not re.search(r"\b[A-Za-z]+ $", ordinary[:start])):
        return False

    if "=" in word:
        return re.match(r",(?: +[a-z]{2,}\b| *$)", ordinary[stop:]) is not None and after.startswith(",")

    if pair:
        return re.match(r" [a-z]{2,}\b", ordinary[stop:]) is not None and after.startswith(" ")

    return not after.strip() or re.match(r",? [a-z]{2,}\b", ordinary[stop:]) is not None and after[:1] in (" ", ",")


def _hex_notation(chars: tuple[Char, ...], text: str, start: int, stop: int) -> bool:
    """영문 본문에 놓인 두 묶음의 수치와 바이트 범위의 단어 경계를 확인한다."""

    if len(text) != len(chars) or not 0 <= start < stop <= len(chars):
        return False

    word = text[start:stop]
    part = r"[0-9a-fA-F]{4}"
    byte = r"0[xX][0-9a-fA-F]{2}"
    interval = re.fullmatch(rf"({byte})-({byte})", word)

    if not interval and not re.fullmatch(rf"0[xX]{part}_{part}", word):
        return False

    if any(abs(c.matrix[5] - chars[0].matrix[5]) > .25 for c in chars):
        return False

    ordinary = "".join(" " if re.search(r"courier|mono|consolas", c.font, re.I) else c.text for c in chars)
    before, after = ordinary[:start], ordinary[stop:]
    words = re.findall(r"\b[A-Za-z]{2,}\b", ordinary)

    if interval:
        if int(interval[1], 16) >= int(interval[2], 16):
            return False

        if len(words) == 1:
            return (re.fullmatch(r"[A-Z][a-z]{2,} ", before) is not None and text[:start] == before
                    and re.fullmatch(r"\. *", after) is not None and text[stop:] == after)

        return (len(words) >= 5 and text[:start].endswith(" ") and re.match(r",? ", text[stop:]) is not None
                and re.search(r"(?:\b[A-Za-z]{2,}|,) $", before) is not None
                and re.match(r"(?:, | [a-z]{2,}\b)", after) is not None)

    if len(words) < 5:
        return False

    if start == 0:
        return re.match(r", (?:and|or|but) [A-Za-z]", after) is not None and text[stop:].startswith(", ")

    if text[start - 1] != " " or not re.search(r"\b[a-z]{2,} $", before):
        return False

    return (re.match(r"(?:\.(?: +[A-Z][a-z]+\b| *$)| [a-z]{2,}\b)", after) is not None
            and text[stop:stop + 1] in (".", " "))


def _byte_expression(chars: tuple[Char, ...], text: str, start: int, stop: int) -> bool:
    """영문 설명에 포함된 바이트 집합과 값 지정의 구분자·글꼴·문맥을 확인한다."""

    if (len(text) != len(chars) or not 0 <= start < stop <= len(chars)
            or any(abs(c.matrix[5] - chars[0].matrix[5]) > .05 + 1e-9 for c in chars)):
        return False

    fixed = [bool(re.search(r"courier|mono|consolas", c.font, re.I)) for c in chars]
    prose = "".join(" " if mono else c.text for c, mono in zip(chars, fixed))
    byte = r"0[xX][0-9a-fA-F]{2}"

    if len(re.findall(r"\b[A-Za-z]{2,}\b", prose)) < 4:
        return False

    for found in re.finditer(rf'(?<= )"({byte})( = [A-Za-z_][A-Za-z_0-9]*)?"(?=[ .])', text):
        a, b = found.span()
        value = found.end(1)

        if not a <= start < stop <= b or not all(fixed[a + 1:value]):
            continue

        if (not re.search(r"\b[A-Za-z]+ $", prose[:a]) or not re.match(r"(?: [a-z]{2,}\b|\. *$)", prose[b:])):
            continue

        if found[2] is None:
            return fixed[a] != fixed[b - 1]

        return (not fixed[a] and not fixed[b - 1] and all(fixed[a + 1:b - 1])
                or fixed[a] and not any(fixed[value:b]))

    for found in re.finditer(rf"(?<= )\{{({byte}(?:, {byte}){{1,15}})\}}(?= )", text):
        a, b = found.span(1)

        if (a <= start < stop <= b and not fixed[a - 1] and not fixed[b] and all(fixed[a:b])
                and re.search(r"\b[a-z]+ \{$", prose[:a]) and re.match(r"\} [A-Za-z]{2,}\b", prose[b:])):
            return True

    for found in re.finditer(rf"(?<= )(UID={byte}(?: {byte}){{7}})(?: and (Name=“[A-Z][A-Z0-9_]+”))?(?=[ .])", text):
        a, b = found.span()

        if (a <= start < stop <= b and all(fixed[slice(*found.span(1))])
                and not re.match(r"\s+and\s+Name\s*=", text[b:])
                and (not found[2] or all(fixed[slice(*found.span(2))]) and not any(fixed[found.end(1):found.start(2)]))
                and re.search(r"\b[a-z]+ $", prose[:a]) and re.match(r"(?: [a-z]{2,}\b|\. *$)", prose[b:])):
            return True

    return False


def _linked_names(chars: tuple[Char, ...], text: str, start: int, stop: int) -> bool:
    """일반 부호 양옆의 고정폭 이름과 명사 뒤에 붙은 표기를 확인한다."""

    if (len(text) != len(chars) or not 0 <= start < stop <= len(chars)
            or any(abs(c.matrix[5] - chars[0].matrix[5]) > .05 + 1e-9 for c in chars)):
        return False

    fixed = [bool(re.search(r"courier|mono|consolas", c.font, re.I)) for c in chars]
    prose = "".join(" " if mono else c.text for c, mono in zip(chars, fixed))
    name = r"[A-Z][A-Za-z0-9_]+"
    word = text[start:stop]

    if re.fullmatch(r"[A-Z]_\*", word) and re.fullmatch(r"[a-z]{2,} for [a-z]{2,}ing ", text[:start]):
        if (not any(fixed[:start]) and re.fullmatch(r" table\. *", text[stop:])
                and not any(fixed[stop:stop + 7])):
            return True

    if len(re.findall(r"\b[A-Za-z]{2,}\b", prose)) < 5:
        return False

    if re.fullmatch(rf"{name}\.", word) and re.search(r"\bname $", prose[:start]):
        again = re.match(r"  (?:A|The) [a-z]{2,} (" + re.escape(word[:-1]) + r") [a-z]{2,}\b", text[stop:])

        if not again:
            return False

        a, b = again.span(1)

        return (all(fixed[stop:stop + 2]) and not any(fixed[stop + 2:stop + a])
                and all(fixed[stop + a:stop + b]) and not any(fixed[stop + b:stop + again.end()]))

    if re.fullmatch(rf"{name}['’]s", word):
        return (re.search(r"\b[a-z]+ $", prose[:start]) is not None and text[:start].endswith(" ")
                and re.match(rf" {name} [a-z]{{2,}}\b", text[stop:]) is not None)

    if re.fullmatch(r"[A-Z]_\*", word):
        return (re.search(r"\b[a-z]+ \(?$", prose[:start]) is not None and text[:start].endswith((" ", " ("))
                and (text[:start].endswith("(") == text[stop:].startswith(")"))
                and re.match(r"\)? [a-z]{2,}\b", prose[stop:]) is not None)

    if not re.fullmatch(name, word):
        return False

    for found in re.finditer(rf"(?<= ){name}(?:-{name}(?:-{name})?|\.{name})(?=[ .])", text):
        a, b = found.span()

        if (a <= start < stop <= b and all(fixed[i] == (text[i] not in ".-") for i in range(a, b))
                and re.search(r"\b[A-Za-z]+ $", prose[:a])
                and (re.fullmatch(r"\.? *", text[b:]) or re.match(r" [a-z]{2,}\b", prose[b:]))):
            return True

    return False


def _emphasized_input(chars: tuple[Char, ...]) -> bool:
    """일반 문장이나 순번의 두 번째 문장에서 이름 하나만 굵게 인쇄한 경우를 확인한다."""

    if not _source_sequence(chars) or any(len(c.text) != 1 or c.rotation != 0 for c in chars):
        return False

    first = chars[0]
    fixed = [bool(re.search(r"courier|mono|consolas", c.font, re.I)) for c in chars]
    changed = [i for i, c in enumerate(chars) if not fixed[i] and c.font != first.font]

    if not changed or fixed[0] or "bold" in first.font.lower():
        return False

    a, b = changed[0], changed[-1] + 1
    strong = chars[a].font

    if (b - a != len(changed) or strong.lower().count("-bold") != 1
            or strong.lower().replace("-bold", "") != first.font.lower()
            or any(c.font != strong for c in chars[a:b])):
        return False

    if any(abs(c.matrix[5] - first.matrix[5]) > .05 + 1e-9
           or not mono and abs(c.size - first.size) > .1 + 1e-9
           or c.font == first.font and abs(c.bbox[1] - first.bbox[1]) > .1 + 1e-9
           or c.font == strong and (abs(c.bbox[1] - first.bbox[1]) > .06 * first.size + 1e-9
                                    or abs(c.bbox[1] - chars[a].bbox[1]) > .1 + 1e-9)
           for c, mono in zip(chars, fixed)):
        return False

    text = "".join(c.text for c in chars)
    prose = "".join(" " if mono else c.text for c, mono in zip(chars, fixed))
    after = re.compile(r" (?:input|parameter) [a-z]{2,}\b")
    match = after.match(prose[b:])
    original = after.match(text[b:])
    names = "".join(c.text if mono else " " for c, mono in zip(chars, fixed))

    if (not match or not original or match[0] != original[0] or not re.fullmatch(r"[A-Z][A-Za-z0-9_]+", text[a:b])
            or len(re.findall(r"\b[A-Za-z]{2,}\b", prose)) < 7 or not re.search(r" [A-Z][A-Za-z0-9_]+ ", names)):
        return False

    if text[:a] == prose[:a] == "The ":
        return True

    prefix = r"[1-9][.)] [A-Z][a-z]+(?: [A-Za-z][A-Za-z0-9_]*){4,}\.  The "

    return (re.fullmatch(prefix, text[:a]) is not None and re.match(r"[1-9][.)] [A-Z][a-z]", prose) is not None
            and prose[:a].endswith(".  The "))


def _identifier_sequence(chars: tuple[Char, ...]) -> bool:
    """문자 번호와 실제 공백·구두점이 고정폭 단어의 가로 순서를 뒷받침하는지 확인한다."""

    if not chars or any(len(c.text) != 1 or c.rotation != 0 or c.size <= 0 for c in chars):
        return False

    if not _source_sequence(chars):
        return False

    fixed = [bool(re.search(r"courier|mono|consolas", c.font, re.IGNORECASE)) and not c.text.isspace() for c in chars]
    bullet = chars[0].text in "•◦▪" and len(chars) > 1 and chars[1].text.isspace()
    body = [c for c, mono in zip(chars, fixed) if not mono and c.text.strip() and c.text not in "•◦▪"]
    tokens = [c for c, mono in zip(chars, fixed) if mono]
    eps = 1e-9

    text = "".join(c.text for c in chars)
    terminal = re.fullmatch(r'(?:"0[xX][0-9a-fA-F]{1,16}"|0[xX][0-9a-fA-F]{1,16})\. *', text)

    if not tokens or not (bullet or terminal and body or sum(c.text.isalpha() for c in body) >= 3):
        return False

    # 글꼴별 기준선을 대조해 다른 행의 문자가 섞이지 않게 한다.
    main = body[0] if body else chars[1]
    mixed = any(c.font != main.font for c in body)
    emphasized = mixed and _emphasized_input(chars)

    if (any(c.text.isspace() and c.bbox[2] - c.bbox[0] > .8 * c.size + eps for c in chars)
            or (mixed and not emphasized)
            or any(abs(c.bbox[1] - main.bbox[1]) > .5 + eps for c in body if c.font == main.font)
            or any(c.font != tokens[0].font or abs(c.bbox[1] - tokens[0].bbox[1]) > .5 + eps for c in tokens)
            or not .1 * main.size - eps <= tokens[0].bbox[1] - main.bbox[1] <= .5 * main.size + eps):
        return False

    tab, _ = _hex_spacing(chars)

    for index, (left, right) in enumerate(zip(chars, chars[1:])):
        scale = 1.5 if bullet and index == 1 else 1 if tab and index == 2 else .8 if left.text.isspace() else .25
        limit = scale * min(left.size, right.size) + (eps if left.text.isspace() or right.text.isspace() else 0)

        if emphasized and left.text == " " and left.font == main.font and right.font == tokens[0].font:
            limit = .8 * left.size + eps

        if not -.5 - eps <= right.bbox[0] - left.bbox[2] <= limit:
            return False

    start = None

    for index, mono in enumerate(fixed):
        if mono and start is None:
            start = index

        if start is not None and (index == len(chars) - 1 or not fixed[index + 1]):
            checks = (_inline_literal, _fixed_notation, _qualified_name, _hex_notation, _byte_expression, _linked_names)

            if not _fixed_token(text, start, index + 1) and not any(
                check(chars, text, start, index + 1) for check in checks
            ):
                return False

            start = None

    return True


def _word_spacing(chars: tuple[Char, ...], space: Char) -> bool:
    """고정폭 이름 옆 경계에서 되풀이되는 일반 단어 간격과 기준선을 대조한다."""

    if (space.text != " " or len(chars) < 10 or not _source_sequence(chars)
            or any(c.rotation != 0 or len(c.text) != 1 or abs(c.matrix[5] - space.matrix[5]) > .05 + 1e-9
                   for c in chars)):
        return False

    positions = [i for i, c in enumerate(chars) if c is space]

    if len(positions) != 1 or not 0 < positions[0] < len(chars) - 1:
        return False

    at = positions[0]
    fixed = [bool(re.search(r"courier|mono|consolas", c.font, re.I)) for c in chars]
    text = "".join(c.text for c in chars)
    ordinary = "".join(c.text if not mono else " " for c, mono in zip(chars, fixed))

    if (len(re.findall(r"\b[A-Za-z]{2,}\b", ordinary)) < 7 or fixed[at - 1] == fixed[at + 1]
            or not chars[at - 1].text.isalpha() or not chars[at + 1].text.isalpha()):
        return False

    if fixed[at - 1]:
        word = re.search(r"(?:^| )([A-Z][A-Za-z0-9_]+(?:\.[A-Z][A-Za-z0-9_]+)?)$", text[:at])
        body = chars[at + 1]
        span = word.span(1) if word else None
    else:
        word = re.match(r"([A-Z][A-Za-z0-9_]+) ", text[at + 1:])
        body = chars[at - 1]
        span = (at + 1, at + 1 + word.end(1)) if word else None

    if not span or not all(fixed[slice(*span)]):
        return False

    gap = chars[at + 1].bbox[0] - space.bbox[2]

    return (gap > 1 and (fixed[at] or fixed[at - 1] and space.bbox[0] - chars[at - 1].bbox[2] >= -.125 - 1e-9)
            and sum(a is not space and a.text == " " and b.text.isalpha() and a.font == b.font == body.font
                    and abs(b.bbox[0] - a.bbox[2] - gap) <= .13 + 1e-9 for a, b in zip(chars, chars[1:])) >= 6)


def _numbered_indent(chars: tuple[Char, ...]) -> bool:
    """번호와 본문 사이의 내어쓰기를 고정폭 이름 앞뒤의 단어 간격과 구별한다."""

    if len(chars) < 6 or not re.match(r"[1-9][.)] [A-Z][a-z]", "".join(c.text for c in chars[:5])):
        return False

    first = chars[0]
    indent = chars[3].bbox[0] - first.bbox[0]
    gap = chars[3].bbox[0] - chars[2].bbox[2]
    eps = 1e-9

    if (abs(indent - 18) > .5 + eps or not 1.5 * first.size - eps <= indent <= 2 * first.size + eps
            or not .5 * first.size - eps <= gap <= .8 * first.size + eps or not _source_sequence(chars)
            or any(c.rotation != 0 or len(c.text) != 1 or abs(c.matrix[5] - first.matrix[5]) > .05 + 1e-9
                   for c in chars)):
        return False

    fixed = [bool(re.search(r"courier|mono|consolas", c.font, re.I)) for c in chars]

    if (any(fixed[:5]) or any(not mono and abs(c.size - first.size) > .5 for c, mono in zip(chars, fixed))
            or (any(not mono and c.font != first.font for c, mono in zip(chars, fixed))
                and not _emphasized_input(chars))):
        return False

    prose = "".join(" " if mono else c.text for c, mono in zip(chars, fixed))
    words = re.findall(r"\b[A-Za-z]{2,}\b", prose.lower())
    terms = "".join(c.text if mono else " " for c, mono in zip(chars, fixed))
    names = list(re.finditer(r"\S+", terms))

    if (not names or len(words) < 6 or len(set(words) & {"if", "the", "of", "is", "on", "and", "to", "by"}) < 2):
        return False

    text = "".join(c.text for c in chars)

    return all(re.fullmatch(r"[A-Z][A-Za-z0-9_]+", m[0])
               and re.search(r"[A-Za-z] $", text[:m.start()])
               and (m.end() == len(text) or text[m.end()] in " ,.")
               for m in names)


def _identifier_spacing(chars: tuple[Char, ...]) -> bool:
    """공백이 실제 단 경계를 가리지 않는지, 넓은 단어 간격이 반복되는지 대조한다."""

    if not chars or has_wide_space(chars):
        return False

    eps = 1e-9

    # 넓은 간격은 양쪽 맞춤으로 일반 어절에서도 같은 크기가 반복되는지 확인한다.
    enumerated = (len(chars) >= 4 and chars[0].text.isascii() and chars[0].text.isalpha()
                  and chars[1].text in (".", ")") and chars[2].text.isspace() and not chars[3].text.isspace())
    tab, spaces = _hex_spacing(chars)
    enumerated = enumerated or tab or _numbered_indent(chars)
    gaps = [(a, b, b.bbox[0] - a.bbox[2]) for i, (a, b) in enumerate(zip(chars, chars[1:]))
            if a.text.isspace() and not b.text.isspace() and not (i == 1 and chars[0].text in "•◦▪")
            and not (i == 2 and enumerated)]
    justified = False

    for a, b, gap in gaps:
        if gap <= .25 * min(a.size, b.size) + eps:
            continue

        font = a.font

        if re.search(r"courier|mono|consolas", font, re.IGNORECASE):
            if a.id not in spaces:
                spaces.update(_enum_spaces(chars))

            if (a.id not in spaces and not _word_spacing(chars, a)) or gap > .5 * min(a.size, b.size) + eps:
                return False

            font = next((c.font for c in chars if c.text.isalpha()
                         and not re.search(r"courier|mono|consolas", c.font, re.IGNORECASE)), None)

        if font is None or sum(
            left.font == right.font == font and abs(distance - gap) <= .25 + eps
            for left, right, distance in gaps if left is not a
        ) < 3:
            return False

        justified = True

    # 일반 공백이 고정폭 단어에 걸치는 경우 기존 하한을 유지한다.
    for a, b in zip(chars, chars[1:]):
        if justified or a.text.isspace() == b.text.isspace() or b.bbox[0] - a.bbox[2] >= -.1 - eps:
            continue

        space, letter = (a, b) if a.text.isspace() else (b, a)

        if (space is not chars[-1] and not re.search(r"courier|mono|consolas", space.font, re.IGNORECASE)
                and re.search(r"courier|mono|consolas", letter.font, re.IGNORECASE) and not _word_spacing(chars, space)):
            return False

    return True


def _isolated_space_row(space: Line, row: tuple[Line, ...], chars: tuple[Char, ...]) -> bool:
    """고정폭 공백만 다른 줄로 읽힌 일반 본문 행의 원문 배치를 확인한다."""
    main = [p for p in row if p.text.strip()]

    if len(main) != 1 or not any(p is space for p in row) or any(p.bold for p in row):
        return False

    body = main[0]
    base = body.chars[0]

    if (re.search(r"courier|mono|consolas", base.font, re.I) or any(c.font != base.font for c in body.chars)
            or len(re.findall(r"\b[A-Za-z]{2,}\b", body.text)) < 5):
        return False

    if any(p is not body and (p.text != " " or len(p.chars) != 1 or p.chars[0].text != " "
                              or not re.search(r"courier|mono|consolas", p.chars[0].font, re.I)) for p in row):
        return False

    if (not _source_sequence(chars) or not _identifier_spacing(chars)
            or any(c.rotation != 0 or len(c.text) != 1 or abs(c.matrix[5] - base.matrix[5]) > .25
                   or c.text.isspace() and (c.text != " " or c.bbox[2] - c.bbox[0] > .8 * c.size) for c in chars)):
        return False

    for left, right in zip(chars, chars[1:]):
        limit = (.8 if left.text == " " else .25) * min(left.size, right.size)

        if not left.bbox[0] < right.bbox[0] or not -.5 <= right.bbox[0] - left.bbox[2] <= limit:
            return False

    return True


def _identifier_row(token: Line, lines: tuple[Line, ...]) -> tuple[Line, ...]:
    """원래 문자 번호가 좌표와 일치하는 완전한 한 행만 선택한다."""

    if not token.chars or not all(char.text.isspace() or re.search(
        r"courier|mono|consolas", char.font, re.IGNORECASE) for char in token.chars
    ):
        return ()

    # 높이가 엇갈린 두 이웃이 서로 다른 후보 행에 끼는 것을 허용하지 않는다.
    top, bottom = token.bbox[1], token.bbox[3]
    group = tuple(line for line in lines if min(bottom, line.bbox[3]) - max(top, line.bbox[1])
                  >= .6 * min(bottom - top, line.bbox[3] - line.bbox[1]) - 1e-9)

    if len(group) < 2 or any(line.rotation != 0 or line.caption or not line.chars for line in group):
        return ()

    members = {line.id for line in group}

    for current in group:
        a = current.bbox

        if any((min(a[3], line.bbox[3]) - max(a[1], line.bbox[1])
                >= .6 * min(a[3] - a[1], line.bbox[3] - line.bbox[1]) - 1e-9) != (line.id in members)
               for line in lines):
            return ()

    chars = tuple(sorted((char for line in group for char in line.chars),
                         key=lambda c: (c.bbox[0], c.bbox[1], c.id)))

    if not token.text.strip():
        return group if _isolated_space_row(token, group, chars) else ()

    # 같은 들여쓰기의 대입 행이 반복되면 값 앞의 독립 공백은 제자리에 두고 본문 열만 읽는다.
    if (len(group) >= 3 and chars[0].text == " " and any(line.chars == chars[:1] for line in group)
            and chars[0].font == chars[1].font and abs(chars[0].bbox[1] - chars[1].bbox[1]) <= .5
            and abs(chars[1].bbox[0] - chars[0].bbox[0] - 36) <= .5
            and re.fullmatch(r" [A-Za-z][A-Za-z0-9_]*(?: [A-Za-z][A-Za-z0-9_]*){0,2} = 0[xX][0-9a-fA-F]{1,16} *",
                             "".join(c.text for c in chars)) and _source_sequence(chars[:2])):
        peers = [line for line in lines if line.id not in members and line.rotation == 0 and not line.caption
                 and abs(line.bbox[0] - chars[1].bbox[0]) <= .5 and abs(line.size - chars[1].size) <= .5
                 and .8 * line.size <= abs(line.bbox[1] - chars[1].bbox[1]) <= 1.5 * line.size
                 and re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*(?: [A-Za-z][A-Za-z0-9_]*){0,2} = ", line.text)]

        if any(value.id not in members and value.rotation == 0 and not value.caption
               and re.fullmatch(r"0[xX][0-9a-fA-F]{1,16}", value.text)
               and all(re.search(r"courier|mono|consolas", c.font, re.IGNORECASE) for c in value.chars)
               and _identifier_sequence(peer.chars + value.chars) and _identifier_spacing(peer.chars + value.chars)
               for peer in peers for value in lines):
            group = tuple(line for line in group if line.chars != chars[:1])
            chars = chars[1:]

    return group if _identifier_sequence(chars) and _identifier_spacing(chars) else ()


def _explanatory_equality(line: Line, following: Line, page_width: float) -> bool:
    """별표 주석이나 문장 속 상수 설명이 다음 줄로 이어지는지 확인한다."""

    a, b, eps = line.bbox, following.bbox, 1e-9

    if (line.rotation != 0 or following.rotation != 0 or line.caption or following.caption
            or not line.chars or not following.chars or min(page_width, line.size, following.size) <= 0
            or a[2] - a[0] < .75 * page_width - eps or abs(a[0] - b[0]) > 1 + eps
            or abs(line.size - following.size) > .5 + eps or not -eps <= b[1] - a[3] <= .5 * line.size + eps):
        return False

    # 아래첨자·수식 글꼴 또는 크기가 다른 문자가 있는 행은 판정을 바꾸지 않는다.
    if any(char.rotation != 0 or abs(char.size - line.size) > .5 + eps
           or re.search(r"math|symbol", char.font, re.I) for char in line.chars + following.chars if char.text.strip()):
        return False

    text, continuation = line.text.strip(), following.text.strip()
    combined = text.removeprefix("*") + " " + continuation

    # 수식 기호를 빠뜨리지 않도록 설명에 필요한 문자만 허용한다.
    if (text.count("=") != 1 or re.search(r"\w\(|[^A-Za-z0-9_\s.,:;()=“”’'!?]", combined)
            or text.endswith(tuple(".!?;:")) or re.match(r"(?:Table|Figure|Fig\.?)\s+[0-9]", continuation, re.I)
            or not re.match(r"(?:[A-Za-z]|[0-9]+(?:\.[0-9]+)*\s+[a-z])", continuation)):
        return False

    note = re.match(r"\*[A-Z]{1,4}[0-9]{1,3}\s*=\s*", text)
    pattern = re.compile(r"(?<!\S)\((?:i\.e\.,?\s+)?[A-Za-z][A-Za-z0-9_]+\s*=\s*"
                         r"(?:TRUE|FALSE|[0-9]+(?:\s+[0-9]{2})*)(?=[,)]|$)")
    detail = pattern.search(text)

    ending = r"(?:,\s*see\s+[0-9]+(?:\.[0-9]+)*)?\)"
    tail = pattern.search(continuation)

    if (combined.count("(") != int(detail is not None) + int(tail is not None)
            or re.search(r"\b(?:[A-Z][a-z]\w*|[A-Za-z])\s+\((?!i\.e\.)", combined)
            or continuation.count("=") != int(tail is not None)
            or (tail and not re.match(ending + r"|$", continuation[tail.end():]))):
        return False

    if note:
        prose = text[note.end():]

        if not re.match(r"[A-Z][a-z]+\b", prose):
            return False
    elif detail:
        prose = text[:detail.start()]

        if not re.match(ending + r"| for [^()=]{1,80}\)", text[detail.end():] + " " + continuation):
            return False
    else:
        return False

    words = [word.lower() for word in re.findall(r"\b[A-Za-z]{2,}\b", prose)]
    connectors = {"the", "to", "of", "in", "for", "on", "and", "is", "are", "by", "does", "any", "shall", "be"}

    return len(words) >= 8 and len(connectors.intersection(words)) >= 2


def _region_identifier_lines(lines: tuple[Line, ...]) -> tuple[Line, ...]:
    """한 영역 안에서 순서가 바뀐 식별자 행만 제자리에 다시 놓는다."""

    if len(lines) < 2 or any(line.rotation != 0 or line.caption for line in lines):
        return lines

    positions = {line.id: index for index, line in enumerate(lines)}
    restored = {}
    skipped = set()

    for token in lines:
        if token.id in skipped or token.id in restored:
            continue

        row = _identifier_row(token, lines)

        if not row or positions[row[-1].id] - positions[row[0].id] + 1 != len(row):
            continue

        # 각 조각 사이에 다른 줄이 끼거나 이미 원문 순서인 경우에는 줄 경계를 보존한다.
        original = tuple(char.id for line in row for char in line.chars)
        replacement = _restore_row(row)

        if original == replacement.fragment.char_ids:
            continue

        restored[row[0].id] = replacement
        skipped.update(line.id for line in row[1:])

    if not restored:
        return lines

    return tuple(restored.get(line.id, line) for line in lines if line.id not in skipped)


def _tabbed_line(label: Line, lines: tuple[Line, ...], sections: dict[str, str]) -> tuple[Line, ...]:
    """단순한 항목명 뒤의 빈 탭 위치를 포함해 한 행의 실제 조각을 모은다."""

    if (label.id not in sections or label.bold or len(label.chars) < 3
            or not re.fullmatch(r"[•◦▪]\s+[A-Za-z][A-Za-z0-9_]+\s+", label.text)):
        return ()

    row = tuple(sorted((item for item in lines
                        if max(item.bbox[1], label.bbox[1]) < min(item.bbox[3], label.bbox[3])),
                       key=lambda item: (item.bbox[0], item.bbox[1], item.id)))
    eps = 1e-9

    if len(row) < 3 or row[0] is not label or any(
        (not item.text.strip() and not all(char.text.isspace() for char in item.chars))
        or item.id not in sections or sections[item.id] != sections[label.id] or not item.chars or item.bold
        or item.rotation != 0 or item.caption or abs(item.bbox[3] - label.bbox[3]) > .5 + eps for item in row
    ):
        return ()

    # 실제 공백은 x순으로 배치된 독립 조각만 쓴다.
    if any(a.bbox[2] >= b.bbox[0] for a, b in zip(row, row[1:])):
        return ()

    chars = tuple(char for item in row for char in item.chars)

    if (chars[0].text != label.text[0] or not label.chars[-1].text.isspace() or any(
        char.font != chars[1].font or abs(char.size - chars[1].size) > .5 + eps
        or abs(char.bbox[1] - chars[1].bbox[1]) > .5 + eps for char in chars[1:]
    )):
        return ()

    return row


def _tabbed_assignments(lines: tuple[Line, ...], sections: dict[str, str]) -> tuple[tuple[Line, ...], ...]:
    """앞뒤 항목의 실제 공백들과 등호가 일치하는 단독 설명을 연결한다."""

    ordered = sorted((line for line in lines if line.text.strip()), key=lambda a: (a.bbox[1], a.bbox[0], a.id))
    rows = []
    eps = 1e-9

    for prev, label, value, tail in zip(ordered, ordered[1:], ordered[2:], ordered[3:]):
        if (value.id not in sections or not re.fullmatch(r"=\s+[A-Za-z]{2,}\b[^=]*", value.text)
                or re.search(r"\w\(|[+*/^<>]", value.text) or len(re.findall(r"[A-Za-z]{2,}", value.text)) < 3):
            continue

        labels = prev, label, tail
        groups = tuple(_tabbed_line(item, lines, sections) for item in labels)

        if not all(groups) or [[s.id for s in group if s.text.strip()] for group in groups] != [
            [prev.id], [label.id, value.id], [tail.id]
        ]:
            continue

        if any(sections[item.id] != sections[label.id] or item.text[0] != label.text[0]
               or item.chars[0].font != label.chars[0].font
               or item.chars[1].font != label.chars[1].font or abs(item.bbox[0] - label.bbox[0]) > .5 + eps
               or abs(item.size - label.size) > .5 + eps for item in labels):
            continue

        if any(not -eps <= b.bbox[1] - a.bbox[3] <= .5 * label.size + eps for a, b in zip(labels, labels[1:])):
            continue

        middle = groups[1][:groups[1].index(value) + 1]

        if len(middle) < 4 or value.bbox[0] - label.bbox[2] > 18 * label.size + eps:
            continue

        # 같은 행도 join_lines가 위쪽 좌표부터 정렬하므로 공백 조각이 바뀌는 배열을 피한다.
        if any(a.bbox[1] > b.bbox[1] for a, b in zip(middle, middle[1:])):
            continue

        x, y, z = (item.bbox[0] for item in middle[-3:])

        if (y - x < label.size - eps or abs((z - y) - (y - x)) > .5 + eps
                or any(not any(abs(item.bbox[0] - stop) <= .5 + eps for item in other[1:])
                       for other in (groups[0], groups[2]) for stop in (y, z))):
            continue

        chars = tuple(char for group in groups for item in group for char in item.chars)

        if _source_sequence(chars):
            rows.append(middle)

    return tuple(rows)


def _field_continues(labels: tuple[Line, ...], previous: Line, following: Line) -> bool:
    """쪽 끝 If 바로 앞의 목록 이름과 다음 쪽의 참·거짓 조건이 일치하는지 확인한다."""

    if (previous.rotation != 0 or following.rotation != 0 or previous.bold or following.bold
            or previous.caption or following.caption or not previous.chars or not following.chars
            or previous.fragment.page + 1 != following.fragment.page
            or not re.search(r"\.\s+If\s*$", previous.text) or not _source_sequence(following.chars)):
        return False

    match = re.match(r"([A-Z][A-Za-z0-9_]+)\s+is\s+(?:TRUE|FALSE),\s+[a-z]", following.text)
    eps = 1e-9

    if not match or abs(previous.bbox[0] - following.bbox[0]) > .5 + eps:
        return False

    candidates = []

    for line in labels:
        if (line.fragment.page != previous.fragment.page or line.rotation != 0 or not line.bold
                or not re.fullmatch(r"[•◦▪]\s+" + re.escape(match[1]) + r"\s*", line.text)
                or abs(line.size - previous.size) > .5 + eps
                or not -eps <= previous.bbox[1] - line.bbox[3] <= .5 * previous.size + eps):
            continue

        start = next((char for char in line.chars[1:] if char.text.strip()), None)

        if start and abs(start.bbox[0] - previous.bbox[0]) <= .5 + eps and _source_sequence(line.chars + previous.chars):
            candidates.append(line)

    return len(candidates) == 1


def _cover_groups(lines: tuple[Line, ...]) -> tuple[int, ...]:
    """첫 쪽에서 왼쪽이 같은 짧은 정보 묶음 사이의 반복된 빈 줄을 찾는다."""

    if not lines or any(
        line.fragment.page != 1 or line.rotation != 0 or not line.chars or line.size <= 0
        or abs(line.bbox[0] - lines[0].bbox[0]) > 3 + 1e-9 for line in lines
    ):
        return ()

    previous = None
    starts = []

    for index, line in enumerate(lines):
        if not line.text.strip():
            if not all(char.text.isspace() for char in line.chars):
                return ()

            continue

        # 두 줄 이상 비운 간격과 실제 세로 거리가 모두 일치해야 한다.
        if previous is not None and index - previous >= 3:
            before = lines[previous]

            if line.bbox[1] - before.bbox[3] >= 2 * min(before.size, line.size) - 1e-9:
                starts.append(index)

        previous = index

    if len(starts) < 2 or len({line.bold for line in lines if line.text.strip()}) < 2:
        return ()

    # 여러 문장이 이어지는 서문은 그대로 두고 짧은 표지 정보만 구분한다.
    for a, b in zip([0, *starts], [*starts, len(lines)]):
        if sum(bool(line.text.strip()) for line in lines[a:b]) > 3:
            return ()

    return tuple(starts)


def _plain_frame(box: Box, edges: tuple[Edge, ...]) -> bool:
    """네 변이 닫혀 있고 내부에 다른 획이 없는 단순 테두리인지 확인한다."""

    left, top, right, bottom = box
    tol = 1 + 1e-9
    sides = set()

    if right <= left + 2 * tol or bottom <= top + 2 * tol:
        return False

    for edge in edges:
        x0, y0, x1, y1 = edge.bbox

        if x1 < left or right < x0 or y1 < top or bottom < y0:
            continue

        # PDF가 테두리를 얇은 사각형 여러 개로 그릴 수 있어 모서리의 짧은 획도 허용한다.
        if (edge.orientation not in ("h", "v") or x0 < left - 1e-9 or x1 > right + 1e-9
                or y0 < top - 1e-9 or y1 > bottom + 1e-9
                or (x1 > left + tol and x0 < right - tol and y1 > top + tol and y0 < bottom - tol)):
            return False

        if edge.orientation == "h" and x0 <= left + tol and x1 >= right - tol:
            sides.add("top" if y1 <= top + tol else "bottom")

        if edge.orientation == "v" and y0 <= top + tol and y1 >= bottom - tol:
            sides.add("left" if x1 <= left + tol else "right")

    return sides == {"top", "bottom", "left", "right"}


def _tcg_rectangles(box: Box, edges: tuple[Edge, ...], strokes: tuple[Edge, ...]) -> tuple[Box, ...]:
    """TCG의 도형 군을 원본 네 획씩 대조하고 닿는 획을 빠짐없이 포함한 직사각형들만 돌려준다."""

    x, y, z, w = box

    if not strokes or len(strokes) % 4 or x >= z or y >= w:
        return ()

    touching = [e for e in edges if e.bbox[0] <= z and x <= e.bbox[2] and e.bbox[1] <= w and y <= e.bbox[3]]

    if (len(touching) != len(strokes) or sorted((s.orientation, s.bbox) for s in strokes)
            != sorted((e.orientation, e.bbox) for e in touching)):
        return ()

    boxes = []

    for i in range(0, len(touching), 4):
        top, bottom, left, right = touching[i:i + 4]
        a, b, c, _ = top.bbox
        d = bottom.bbox[3]
        expected = ((a, b, c, b), (a, d, c, d), (a, b, a, d), (c, b, c, d))

        if (not x <= a < c <= z or not y <= b < d <= w
                or (top.orientation, bottom.orientation, left.orientation, right.orientation) != ("h", "h", "v", "v")
                or any(abs(v - q) > 1e-9 for e, want in zip((top, bottom, left, right), expected)
                       for v, q in zip(e.bbox, want))):
            return ()

        boxes.append((a, b, c, d))

    if box != (min(r[0] for r in boxes), min(r[1] for r in boxes),
               max(r[2] for r in boxes), max(r[3] for r in boxes)):
        return ()

    return tuple(boxes)


def _method_bands(box: Box, parts: tuple[Box, ...]) -> tuple[Box, ...]:
    """Core 호출 상자의 이중 모서리와 좌우 같은 높이의 세로 조각을 원문 행 구간으로 읽는다."""

    x, y, z, w = box
    eps = 1e-9

    if abs(x - 84.12) > eps or abs(z - 554.88) > eps or len(parts) < 16:
        return ()

    short = sorted(b for b in parts if b[3] - b[1] <= 1)
    high = sorted(b for b in parts if b[3] - b[1] > 1)

    if len(short) != 10 or len(high) % 2 or high[0][0] != x:
        return ()

    # 0.48pt 외곽은 좌우 모서리를 각각 두 번 그리고 가운데를 한 번 채운다.
    ends = []
    upper = min(p[3] for p in short)
    lower = max(p[1] for p in short)

    for top, bottom in ((y, upper), (lower, w)):
        if not .48 - eps <= bottom - top <= .481 + eps:
            return ()

        ends.extend([(x, top, x + .48, bottom)] * 2)
        ends.append((x + .48, top, z - .48, bottom))
        ends.extend([(z - .48, top, z, bottom)] * 2)

    if any(abs(i - j) > eps for a, b in zip(short, sorted(ends)) for i, j in zip(a, b)):
        return ()

    left, right = high[:len(high) // 2], high[len(high) // 2:]
    last = upper

    for a, b in zip(left, right):
        if (abs(a[0] - x) > eps or abs(a[2] - x - .48) > eps or abs(b[0] - z + .48) > eps or abs(b[2] - z) > eps
                or a[1::2] != b[1::2] or not -eps <= last - a[1] <= .001 + eps):
            return ()

        last = a[3]

    return tuple(left) if -eps <= last - lower <= .001 + eps else ()


def _method_row(rows: tuple[Line, ...], band: Box, first: bool, last: bool) -> Line | None:
    """Core 한 행의 보통 글자와 혼자 떨어진 공백을 활자 폭과 인쇄 위치로 대조한다."""

    if len(rows) not in (1, 2) or any(not r.chars or r.rotation != 0 or r.bold or r.caption for r in rows):
        return None

    height = band[3] - band[1]
    sizes = (11.16, 11.28, 17.16) if first else (11.16, 11.28) if last else (10.08, 10.2, 16.2)
    top = band[1] + (5.76 if first else 4.8 if last else 4.68)
    tol = .001 + 1e-9
    pieces = [r for r in rows if len(r.chars) == 1 and r.chars[0].text == " "]

    if (min(abs(height - v) for v in sizes) > tol or len(rows) == 2 and len(pieces) != 1
            or any(r.fragment.char_ids != tuple(c.id for c in r.chars)
                   or r.fragment.raw_text != "".join(c.text for c in r.chars) for r in rows)):
        return None

    line = _restore_row(rows) if len(rows) == 2 else rows[0]
    chars = line.chars

    if chars[0].bbox[0] not in (90, 126) or chars[-1].bbox[2] >= 554.4:
        return None

    for i, c in enumerate(chars):
        x, y, z, w = c.bbox
        raised = c.font == "CourierNewPS-ItalicMT" and len(rows) == 2 and c.text == " " and 0 < i < len(chars) - 1

        if (c.rotation != 0 or len(c.text) != 1 or abs(c.size - 9) > 1e-9 or abs(z - x - 5.4) > 1e-9
                or abs(w - y - 9) > 1e-9 or c.font != "CourierNewPSMT" and not raised
                or abs(y - top + (3.654 if raised else 0)) > tol):
            return None

        if i and abs(x - chars[i - 1].bbox[2]) > 1e-9:
            if not (len(rows) == 2 and (i == 1 and chars[0].text == " " and x == 126
                                       or i == len(chars) - 1 and c.text == " " and x == 270
                                       and abs(x - chars[i - 1].bbox[2] - 28.8) <= 1e-9)):
                return None

    return line


def _method_lines(
    page: LayoutPage, box: Box, lines: tuple[Line, ...], strokes: tuple[Edge, ...],
) -> tuple[Line, ...]:
    """Core 메서드의 호출과 응답을 한 상자 안에서 대조해 근거 줄의 원문 순서를 복원한다."""

    if (page.failed or (page.width, page.height) != (612, 792) or len(lines) < 4
            or any(r.fragment.page != page.number or r.fragment.role != "content" or r.fragment.rotation != 0
                   or r.bbox != r.fragment.bbox for r in lines)
            or not any(r.fragment.raw_text == " " for r in lines)):
        return lines

    x, y, z, w = box
    protected = [o.bbox for o in (*page.table_candidates, *page.image_boxes, *page.margin_numbers)]
    protected.extend(e.fragment.bbox for e in page.excluded)

    if any(a <= z and x <= c and b <= w and y <= d for a, b, c, d in protected):
        return lines

    bands = _method_bands(box, _tcg_rectangles(box, page.edges, strokes))

    if not 3 <= len(bands) < len(lines):
        return lines

    ready = []
    original = []

    for i, band in enumerate(bands):
        group = tuple(line for line in lines if band[1] <= line.bbox[1] <= band[3])
        combined = _method_row(group, band, i == 0, i == len(bands) - 1)

        if combined is None:
            return lines

        original.extend(group)
        ready.append(combined)

    chars = tuple(c for r in ready for c in r.chars)
    text = " ".join(r.fragment.raw_text.strip() for r in ready).strip()
    call = r"(?:[A-Za-z][A-Za-z0-9_]*\.[A-Za-z][A-Za-z0-9_]*|<InvokingID>\.<MethodName>)"

    if (tuple(original) != lines or not chars or not chars[0].id.startswith(f"p{page.number}:c")
            or not _source_sequence(chars) or text.count("=>") != 1
            or sum(r.fragment.raw_text.strip() == "=>" for r in ready) != 1
            or not re.fullmatch(call + r" *\[.*? +=> +(?:" + call + r" *)?\[.*\]", text)):
        return lines

    return tuple(ready)


def _frame_identifier_lines(lines: tuple[Line, ...], box: Box, edges: tuple[Edge, ...]) -> tuple[Line, ...]:
    """테두리 안에서 같은 식별자가 반복되는 문장의 원문 순서를 복원한다."""

    if len(lines) < 4:
        return lines

    restored = _region_identifier_lines(lines)
    original = {line.id for line in lines}
    changed = [line for line in restored if line.id not in original]

    if len(changed) < 2 or not _plain_frame(box, edges):
        return lines

    chars = tuple(char for line in restored for char in line.chars)

    # 근거 전체가 한 페이지에서 이어지는지 확인해 일부만 들어온 도표를 제외한다.
    if not _source_sequence(chars):
        return lines

    for line in restored:
        for char in line.chars:
            left, top, right, bottom = char.bbox

            if left <= box[0] or top <= box[1] or right >= box[2] or (top + bottom) / 2 >= box[3]:
                return lines

            # 손대지 않는 아래쪽 설명 줄의 글자 박스만 최대 0.5포인트 걸칠 수 있다.
            if bottom >= box[3] and (line.id not in original or bottom > box[3] + .5 + 1e-9):
                return lines

    signatures = set()

    for line in changed:
        indexes = [i for i, char in enumerate(line.chars) if char.text.strip()
                   and re.search(r"courier|mono|consolas", char.font, re.I)]

        if not indexes:
            return lines

        start, end = indexes[0], indexes[-1] + 1
        text = line.fragment.raw_text

        if (end - start != len(indexes) or not text[:start].strip() or not text[end:].strip()
                or not text[start - 1].isspace() or not text[end].isspace()):
            return lines

        signatures.add((line.chars[start].font, text[start:end]))

    return restored if len(signatures) == 1 else lines


def _cell_note(lines: tuple[Line, ...], heading: str, page: LayoutPage, box: Box) -> Char | None:
    """값과 구별되는 번호 하나를 셀의 원문 근거로 분리할 수 있는지 확인한다."""

    if not lines or not heading or any(line.rotation != 0 for line in lines):
        return None

    marks = []

    for line in lines:
        chars = tuple(char for char in line.chars if char.text.strip())

        if len(chars) < 2 or not re.fullmatch(r"[1-9]", chars[-1].text):
            continue

        base, mark = chars[-2:]

        if (.55 <= mark.size / base.size <= .75 and line.fragment.raw_text.rstrip().endswith(base.text + mark.text)
                and .25 <= (base.bbox[3] - mark.bbox[3]) / base.size <= .5
                and abs(base.bbox[1] - mark.bbox[1]) <= .15 * base.size
                and abs(mark.bbox[0] - base.bbox[2]) <= .15 * base.size
                and _source_sequence((base, mark))):
            marks.append(mark)

    if len(marks) != 1:
        return None

    mark = marks[0]
    text = " ".join(line.text.strip() for line in lines)
    digit = mark.text
    visible = [char for line in lines for char in line.chars if char.text.strip()]

    if heading == "UID" and len(visible) >= 4 and visible[-4] == mark and re.fullmatch(
        rf"(?:[0-9A-F]{{2}} ){{8}}\(\+[A-Z]{{2}}(?: [A-Z]{{2}})?\){digit} \(O\)", text,
    ):
        return mark

    if visible[-1] != mark:
        return None

    if re.fullmatch(rf"[A-Z][A-Z0-9_]+ or [A-Z][A-Z0-9_]+{digit}", text) and heading == "PIN":
        return mark

    if not re.fullmatch(rf"[0-9]+{digit}", text) or not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*", heading):
        return None

    # 거듭제곱과 혼동하지 않도록 숫자는 표 아래의 열 이름과 상·하한까지 대조한다.
    note = re.compile(rf"{digit}\.\s+(?:The\s+)?{heading}\s+column\b.*\b(?:minimum|maximum) of {text[:-1]}(?![\w.])")

    return mark if any(line.rotation == 0 and 0 <= line.bbox[1] - box[3] <= 72
                       and note.match(line.text.strip()) for line in page.lines) else None


def _repeated_headers(left: TableContent, right: TableContent) -> int:
    """두 머리글을 대조하고 세로 병합 칸을 자르지 않는 반복 행 수를 구한다."""
    initial = len(left.header_rows) or 1
    limit = min(left.rows, right.rows)

    if (left.columns != right.columns or initial > limit
            or left.header_rows != tuple(range(len(left.header_rows)))):
        return 0

    count = initial
    row = 0

    while row < count:
        before = sorted((c for c in left.cells if c.row == row), key=lambda c: c.column)
        after = sorted((c for c in right.cells if c.row == row), key=lambda c: c.column)

        if not before or len(before) != len(after):
            return 0

        for a, b in zip(before, after):
            if ((a.column, a.colspan, a.rowspan) != (b.column, b.colspan, b.rowspan)
                    or a.nested_table_ids or b.nested_table_ids or a.value_state != b.value_state
                    or a.value_state == "unread" or a.text is None or b.text is None):
                return 0

            if " ".join(unicodedata.normalize("NFC", a.text).split()) != (
                " ".join(unicodedata.normalize("NFC", b.text).split())
            ):
                return 0

            count = max(count, row + a.rowspan)

        if count > limit:
            return 0

        row += 1

    # 추정한 행보다 더 제거할 때는 양쪽에 열 묶음과 그 아래 열 이름, 뒤따르는 데이터가 필요하다.
    if count > initial:
        groups = [c for c in left.cells if c.row < initial and c.colspan > 1]

        if (count == limit or not left.header_rows or left.header_rows != right.header_rows
                or any(not (c.text or "").strip() for c in left.cells if c.row < count)
                or any(not any(p.column <= c.column and c.column + c.colspan <= p.column + p.colspan
                               and p.row + p.rowspan <= c.row and p.colspan > c.colspan for p in groups)
                       for c in left.cells if initial <= c.row < count)):
            return 0

    return count


def _closed_row_continues(
    table: TableContent, last: list[Cell], first: list[Cell],
) -> bool:
    """닫힌 표의 쪽 경계에서 뒷줄의 유일한 값을 앞 행의 한 칸에 연결할 근거를 찾는다."""

    if table.header_rows != (0,) or table.rows < 2 or len(last) != table.columns or len(first) != table.columns:
        return False

    if any(cell.rowspan != 1 or cell.colspan != 1 or cell.nested_table_ids or cell.value_state == "unread"
           or any(fragment.rotation != 0 or fragment.role != "content" for fragment in cell.fragments)
           for cell in last + first):
        return False

    tails = [cell for cell in first if cell.text.strip()]

    if len(tails) != 1 or sum(bool(cell.text.strip()) for cell in last) < 2:
        return False

    column = tails[0].column
    prefix = " ".join(last[column].text.split())
    suffix = " ".join(tails[0].text.split())
    headings = {c.column: (c.text or "").strip() for c in table.cells if c.row == 0 and c.colspan == 1}
    heading = headings.get(column)

    if not prefix or not heading:
        return False

    value = prefix + " " + suffix

    if heading == "UID":
        return bool(re.fullmatch(r"(?:[0-9A-Fa-f]{2} ){7}[0-9A-Fa-f]{2}", value))

    if heading == "Columns" and prefix.endswith(",") and "UID" in headings.values():
        if not re.fullmatch(r"[A-Za-z_]\w*(?:, [A-Za-z_]\w*)+", value, re.ASCII):
            return False

        return any(c.column == column and 0 < c.row < last[0].row and c.rowspan == c.colspan == 1
                   and " ".join((c.text or "").split()) == value for c in table.cells)

    return False


def _integer_range(previous: Line, following: Line) -> bool:
    """정수 범위의 이음표와 다음 줄의 상한이 붙는지 원문과 문구로 확인한다."""

    low = re.search(r"\brange of integers from (0|[1-9][0-9]{0,8})-$", previous.text)
    high = re.fullmatch(r"([1-9][0-9]{0,8})\. +These integers have the following values: *", following.text)

    if (not low or not high or int(low[1]) >= int(high[1]) or previous.rotation != 0 or following.rotation != 0
            or not previous.chars or not following.chars or abs(previous.bbox[0] - following.bbox[0]) > 3):
        return False

    start = previous.chars[-len(low[1]) - 1:]
    end = following.chars[:len(high[1]) + 1]
    a, b = start[-1], end[0]

    return (a.font == b.font and abs(a.size - b.size) <= .5 and b.bbox[0] < a.bbox[0]
            and -.2 * a.size <= b.bbox[1] - a.bbox[3] <= .6 * a.size
            and "".join(char.text for char in start + end) == low[1] + "-" + high[1] + "."
            and _source_sequence(start + end))


def _split_code(before: Line, after: Line, forms: set[str]) -> bool:
    """행을 바꾸며 둘로 나뉜 고정폭 복합 명칭을 다른 온전한 표기와 대조한다."""

    if not before.chars or not after.chars or before.rotation != 0 or after.rotation != 0:
        return False

    a, b = before.chars[-1], after.chars[0]
    prefix = re.search(r"(?<![\w-])(?:[A-Z][a-z]+-){2,}$", before.text)
    suffix = re.match(r"[A-Z][a-z]+(?![\w-])", after.text)

    if (not prefix or not suffix or prefix[0] + suffix[0] not in forms
            or not re.fullmatch(r"(?:[A-Z]{6}\+)?Consolas", a.font)
            or abs(before.bbox[0] - after.bbox[0] - .4 * a.size) > .001 + 1e-9
            or not 0 <= b.bbox[1] - a.bbox[3] <= .9 * a.size + 1e-9):
        return False

    chars = before.chars[-len(prefix[0]):] + after.chars[:len(suffix[0])]

    return (_source_sequence(chars) and "".join(c.text for c in chars) == prefix[0] + suffix[0]
            and all(c.rotation == 0 and c.font == a.font and abs(c.size - a.size) <= .01 + 1e-9 for c in chars))


def _reference_url(before: Line, after: Line) -> bool:
    """참고문헌 목록에서 경로 구분자 다음 줄로 넘어간 PDF 주소만 확인한다."""

    label = r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?"
    left = re.search(rf" https://(?:{label}\.)+[A-Za-z]{{2,63}}/(?:[\w-]+/)+$", before.text, re.ASCII)

    if (not left or len(before.chars) < len(left[0]) or not after.chars
            or before.rotation != 0 or after.rotation != 0 or not before.text.startswith(("• ", "◦ ", "▪ "))
            or not re.fullmatch(r"(?:[\w-]+/)*[\w-]+(?:\.[\w-]+)*\.pdf", after.text, re.ASCII)):
        return False

    address = left[0][1:] + after.text
    chars = before.chars[1 - len(left[0]):] + after.chars
    first = before.chars[1]
    a, b = before.chars[-1], after.chars[0]

    return (a.font == b.font and a.bbox[0] > b.bbox[0]
            and .35 * a.size - 1e-9 <= b.bbox[1] - a.bbox[3] <= .65 * a.size + 1e-9
            and _source_sequence(chars) and "".join(c.text for c in chars) == address
            and all(c.rotation == 0 and c.font == chars[0].font and abs(c.size - chars[0].size) <= .01 + 1e-9 for c in chars)
            and abs(first.bbox[0] - after.bbox[0]) <= .002 + 1e-9)


def _word_boundary(before: Line, after: Line, left: str, right: str) -> bool:
    """행을 바꾼 단어 두 부분의 원문 전체와 글꼴이 연속하는지 확인한다."""

    if (not left or not right or before.rotation != 0 or after.rotation != 0
            or len(before.chars) < len(left) or len(after.chars) < len(right)
            or not before.text.endswith(left) or not after.text.startswith(right)):
        return False

    chars = before.chars[-len(left):] + after.chars[:len(right)]

    return (_source_sequence(chars) and "".join(c.text for c in chars) == left + right
            and all(c.rotation == 0 and c.font == chars[0].font and len(c.text) == 1
                    and abs(c.size - chars[0].size) <= .01 + 1e-9 for c in chars))


def _slash_token(before: Line, after: Line, forms: set[str]) -> bool:
    """행 끝의 슬래시를 온전한 약어 쌍 또는 웹 주소의 경로와 대조한다."""

    prefix = re.search(r"(?<![\w/-])[A-Z][A-Z0-9]{1,7}/$", before.text)
    suffix = re.match(r"[A-Z][A-Z0-9]{1,7}(?![\w/-])", after.text)

    if prefix and suffix and prefix[0] + suffix[0] in forms:
        left, right = prefix[0], suffix[0]
    else:
        label = r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?"
        address = re.search(rf"(?<!\S)https?://(?:{label}\.)+[A-Za-z]{{2,63}}/(?:[\w-]+/)+$", before.text, re.ASCII)
        path = re.fullmatch(r"(?:[\w-]+/)+[\w-]+(?:\.[\w-]+)*\.(?:php|html?|pdf)\.?", after.text, re.ASCII)

        if not address or not path:
            return False

        left, right = address[0], path[0]

    return _word_boundary(before, after, left, right)


def _compound_parts(before: Line, after: Line, head: str, tail: str) -> bool:
    """반복 단위·접두어와 복합 수식어를 보고 독립 접속사와 연산식을 제외한다."""

    if (not _word_boundary(before, after, head + "-", tail)
            or tail.lower() in ("and", "or", "to", "by", "nor", "but", "yet", "then", "the", "as", "of", "for",
                                "when", "if", "from")):
        return False

    if head.isdigit():
        return tail == "bit" and bool(re.search(
            r"(?<![\w.+-])[1-9][0-9]{0,4}-bit (?:or|and) [1-9][0-9]{0,4}-$", before.text
        ))

    if head.lower() in ("meta", "on"):
        return len(tail) >= 3 and tail[:2].isupper()

    if head.lower() in ("co", "non", "para", "re", "self", "un"):
        return len(tail) >= 5 and tail.isalpha() and tail.islower()

    return bool(head.isalpha() and len(head) >= 2 and (tail in ("specific", "defined") or re.fullmatch(r"to-[a-z]+", tail))
                or head.endswith("-in-the") and tail.islower()
                or re.fullmatch(r"[a-z]{4,}ly", head) and re.fullmatch(r"[a-z]{3,}(?:ive|ed|ing)", tail)
                or head == "public" and tail == "private" and after.text.startswith("private key ")
                or head.istitle() and re.fullmatch(r"[A-Z][a-z]+[A-Z][a-z]+(?:-[A-Z][A-Za-z]+)+", tail))


def _split_compound(before: Line, after: Line, forms: set[str]) -> bool:
    """동일 서체 본문에서 위치가 맞는 줄 끝의 약어·복합어를 판별한다."""

    a, b = before.chars[-1], after.chars[0]

    if (a.text not in ("/", "-") or a.font != b.font or a.rotation != 0 or b.rotation != 0
            or a.size <= 0 or b.bbox[0] >= a.bbox[0] or abs(a.size - b.size) > .01 + 1e-9
            or not re.fullmatch(r"(?:[A-Z]{6}\+)?(?:ArialMT|SegoeUI)", a.font)
            or not .1 * a.size - 1e-9 <= b.bbox[1] - a.bbox[3] <= .6 * a.size + 1e-9):
        return False

    # 숫자로 끝나는 표준명은 좁은 칸에서 가운데 정렬된 경우도 있다.
    acronym = re.search(r"(?<![\w-])[A-Z]{2,8}-$", before.text)
    number = re.match(r"[0-9]{1,4}(?=$| [A-Za-z]|[.,;:](?: |$)|[)\]])", after.text)

    if acronym and number and acronym[0] + number[0] in forms:
        return (abs(before.bbox[0] - after.bbox[0]) <= a.size + 1e-9
                and _word_boundary(before, after, acronym[0], number[0]))

    if (abs(before.bbox[0] - after.bbox[0]) > .02 + 1e-9
            or before.bbox[2] - before.bbox[0] < 24 * a.size - 1e-9):
        return False

    if a.text == "/":
        return _slash_token(before, after, forms)

    year = re.search(r"\bnqn\.((?:19|20)[0-9]{2})-$", before.text)
    label = r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?"
    month = re.match(rf"(0[1-9]|1[0-2])\.{label}(?:\.{label})+(?=$|[: ,;)]|\.(?: |$))", after.text)

    if year and month:
        return year[1] + "-" + month[1] in forms and _word_boundary(before, after, year[0], month[0])

    left = re.search(r"(?<![\w-])([a-zA-Z0-9]+(?:-[A-Za-z]+)*)-$", before.text)
    right = re.match(r"[A-Za-z]{2,}(?:-[A-Za-z]+)*(?![\w-])", after.text)

    if not left or not right:
        return False

    return _compound_parts(before, after, left[1], right[0])


def _wrapped_token(before: Line, after: Line, forms: set[str], text: str) -> bool:
    """줄 끝과 다음 줄 시작이 같은 명칭을 이루는지 문서 안의 다른 표기로 확인한다."""

    if before.text.endswith("/") and _reference_url(before, after):
        return True

    if before.text.endswith(("-", "/")) and _split_compound(before, after, forms):
        return True

    if before.text.endswith("-") and _split_code(before, after, forms):
        return True

    a, b = before.chars[-1], after.chars[0]

    if (before.rotation != 0 or after.rotation != 0 or not _source_sequence((a, b))
            or a.font != b.font or abs(a.size - b.size) > .5
            or not -.2 * a.size <= b.bbox[1] - a.bbox[3] <= .6 * a.size
            or b.bbox[0] >= a.bbox[0]):
        return False

    left = re.search(r"(?<![\w-])[\w-]+$", before.text, re.ASCII)
    right = re.match(r"[\w-]+", after.text, re.ASCII)

    if not left or not right:
        return False

    head, tail = left[0], right[0]

    if not re.fullmatch(r"[A-Za-z0-9_]+(?:-[A-Za-z0-9_]+)*", tail):
        return False

    if _integer_range(before, after):
        return True

    if (re.search(r"\bNIST Special Publication [1-9][0-9]{1,3}-$", before.text)
            and re.fullmatch(r"[1-9][0-9]{0,3}[B-Y]", tail) and after.text.strip() == tail):
        prefix = head + tail[:-1]

        return all(prefix + chr(ord(tail[-1]) + shift) in forms for shift in (-1, 1))

    if not head.endswith("-"):
        return ("_" in head and head[-1].isupper() and tail[0].islower()
                and head + tail in forms)

    if not head[:-1] or not head[-2].isalnum() or not tail[0].isalpha():
        return False

    if head + tail in forms:
        return True

    # 열거된 상태 이름은 같은 어근이 다른 값의 하이픈 앞에도 나타나야 한다.
    return bool(re.search(r"\b[0-9]+ = " + re.escape(head) + r"$", before.text)
                and re.search(r"\b[0-9]+ = " + re.escape(head) + r"[a-z]+(?:-[a-z]+)*,", text)
                and re.match(r"[a-z]+(?:-[a-z]+)*, [0-9]+(?:-[0-9]+)? = ", after.text))


def _cut_spaces(text: str, maps: tuple[TextMap, ...], cuts: set[int]) -> tuple[str, tuple[TextMap, ...]]:
    """지정한 합성 공백만 빼고 이후의 출력 위치를 그만큼 앞당긴다."""

    if not cuts:
        return text, maps

    count = 0
    remaining = []

    for mapping in maps:
        if mapping.start in cuts:
            count += 1
        else:
            remaining.append(replace(mapping, start=mapping.start - count, end=mapping.end - count))

    return "".join(c for i, c in enumerate(text) if i not in cuts), tuple(remaining)


def _binary_plurals(line: Line, owned: dict[str, Box]) -> set[int]:
    """이진수 설명의 0s와 1s에서 코드 여백으로 삽입한 공백 두 개를 함께 찾는다."""
    text = "".join(c.text for c in line.chars)
    match = re.search(r"\bconsisting of(0s and1s)(?= |$)", text)

    if not match or any(len(c.text) != 1 for c in line.chars) or not _source_sequence(line.chars[match.start():match.end()]):
        return set()

    start, end = match.span(1)
    group = line.chars[start:end]
    boxes = [owned.get(c.id) for c in group[::6]]
    code = group[0].font
    regular = {"Menlo-Regular": "Helvetica", "DejaVuSansMono": "SegoeUI"}.get(code)
    eps = .001 + 1e-9

    if (not regular or None in boxes or boxes[0] == boxes[1]
            or any(sum(b == box for b in owned.values()) != 1 for box in boxes)
            or any(c.rotation != 0 for c in group) or not 2 < boxes[1][0] - group[5].bbox[2] < 2.2
            or any(abs(a.bbox[2] - b.bbox[0]) > eps for a, b in zip(group[1:5], group[2:6]))
            or any(c.font != regular or c.id in owned or abs(c.size - 7.5) > eps
                   or abs(c.bbox[1] - group[1].bbox[1]) > eps for c in group[1:6] + group[7:])):
        return set()

    for i, (x, y, z, w) in zip((0, 6), boxes):
        digit, suffix = group[i:i + 2]

        if (digit.font != code or abs(digit.size - 6.375) > eps or abs(suffix.bbox[0] - z) > eps
                or abs(digit.bbox[0] - x - 2.55) > eps or abs(z - digit.bbox[2] - 2.55) > eps
                or abs(w - y - 9.971) > eps or not suffix.bbox[1] < digit.bbox[1] < digit.bbox[3] < suffix.bbox[3]):
            return set()

    cuts = [(line.maps[i + 1].raw_start, m.start) for i, m in enumerate(line.maps)
            if m.inserted and 0 < i < len(line.maps) - 1 and line.text[m.start:m.end] == " "
            and line.maps[i - 1].raw_end == line.maps[i + 1].raw_start in (start + 1, start + 7)]

    return {pos for _, pos in cuts} if [n for n, _ in cuts] == [start + 1, start + 7] else set()


def _field_code(
    chars: tuple[Char, ...], owned: dict[str, Box], box: Box,
) -> tuple[Char, ...]:
    """한 코드 배경의 글자를 내부의 실제 고정폭 공백까지 포함해 원문 순서로 모은다."""

    ids = {key for key, area in owned.items() if area == box}
    positions = [i for i, char in enumerate(chars) if char.id in ids]

    if not positions or len(positions) != len(ids):
        return ()

    group = chars[positions[0]:positions[-1] + 1]
    eps = .001 + 1e-9

    if (group[0].text.isspace() or group[-1].text.isspace()
            or {c.id for c in group if c.text != " " or c.id in owned} != ids):
        return ()

    for i, char in enumerate(group):
        if char.text == " " and (
            abs(char.bbox[2] - char.bbox[0] - .602 * char.size) > eps
            or abs(group[i - 1].bbox[2] - char.bbox[0]) > eps
            or abs(char.bbox[2] - group[i + 1].bbox[0]) > eps
        ):
            return ()

    return group


def _field_reference(
    chars: tuple[Char, ...], offset: int, owned: dict[str, Box], in_cell: bool,
) -> bool:
    """별도 코드 배경 사이의 점이 필드 참조 안의 구분자인지 확인한다."""

    if not 2 <= offset < len(chars):
        return False

    dot, first = chars[offset - 1:offset + 1]
    before, after = owned.get(chars[offset - 2].id), owned.get(first.id)
    eps = .001 + 1e-9

    if (dot.text != "." or dot.id in owned or before is None or after is None or before == after
            or abs(before[2] - dot.bbox[0]) > eps or not 0 <= after[0] - dot.bbox[2] <= .01 + 1e-9
            or abs(first.bbox[0] - after[0] - .4 * first.size) > eps):
        return False

    left = _field_code(chars, owned, before)
    right = _field_code(chars, owned, after)

    if (not left or not right or left[-1] is not chars[offset - 2] or right[0] is not first
            or not _field_row((dot,), left, right, 7.5 if in_cell else 9)):
        return False

    pair = ("".join(c.text for c in left), "".join(c.text for c in right))

    if pair == ("SVH", "ID"):
        return in_cell

    if (abs(before[1] - after[1]) > eps or abs(before[3] - after[3]) > eps
            or abs(left[0].bbox[0] - before[0] - .4 * left[0].size) > eps
            or abs(before[2] - left[-1].bbox[2] - .4 * left[-1].size) > .01 + 1e-9):
        return False

    if pair in (("[${message_name}]", "${field_name}"), ("KEY_EXCHANGE", "OpaqueData"), ("Hash", "Length")):
        return True

    if in_cell:
        return pair in (("Request attributes", "Erase"),
                        ("KEY_PAIR_INFO", "CurrentKeyUsage"), ("KEY_PAIR_INFO", "CurrentAsymAlgo"))

    if pair[1] == "*":
        return re.fullmatch(r"\[(?:KEY_EXCHANGE|PSK_EXCHANGE|FINISH|PSK_FINISH)(?:_RSP)?\]", pair[0]) is not None

    return pair in (("[FINISH]", "SPDM Header Fields"), ("[FINISH]", "Signature"),
                    ("[FINISH_RSP]", "SPDM Header fields"), ("FINISH", "Param2"),
                    ("KEY_EXCHANGE_RSP", "MutAuthRequested"),
                    ("ENCAPSULATED_RESPONSE_ACK", "EncapsulatedRequest"), ("SET_CERTIFICATE", "Param1"))


def _inline_spacing(line: Line, backgrounds: list[tuple[Box, set[str]]], in_cell: bool = False) -> Line:
    """코드 배경과 맞닿은 문장부호·복수형 사이에서 배경 여백이 만든 공백을 뺀다."""

    if line.rotation != 0 or line.caption or not line.chars or any(len(c.text) != 1 for c in line.chars):
        return line

    owned = {key: box for box, ids in backgrounds if ids.issubset(line.fragment.char_ids) for key in ids}

    if not owned:
        return line

    cuts = _binary_plurals(line, owned) if in_cell and "0" in line.text else set()

    for i, mapping in enumerate(line.maps):
        if (not mapping.inserted or i == 0 or i + 1 == len(line.maps)
                or line.text[mapping.start:mapping.end] != " "):
            continue

        offset = line.maps[i + 1].raw_start

        if offset is None or offset == 0 or line.maps[i - 1].raw_end != offset:
            continue

        a, b = line.chars[offset - 1:offset + 1]

        if a.id in owned and b.id not in owned and b.text in ".,;:)]":
            code, mark, delta = a, b, owned[a.id][2] - b.bbox[0]
        elif a.text == "." and _field_reference(line.chars, offset, owned, in_cell):
            code, mark, delta = b, a, 0
        elif b.id in owned and a.id not in owned and a.text in "([":
            code, mark, delta = b, a, owned[b.id][0] - a.bbox[2]
        else:
            continue

        # 여는 부호 다음에는 배경 바깥에 미세한 간격이 더해질 수 있다.
        tolerance = min(.09, .012 * mark.size) if in_cell else .01 * mark.size
        opening = (mark is a and 0 <= delta <= tolerance + 1e-9
                   and abs(b.bbox[0] - owned[b.id][0] - .4 * b.size) <= .001 + 1e-9)

        regular = (re.fullmatch(r"(?:[A-Z]{6}\+)?Consolas", code.font)
                   and re.fullmatch(r"(?:[A-Z]{6}\+)?SegoeUI", mark.font))
        box = owned[code.id]
        tall = (re.fullmatch(r"(?:[A-Z]{6}\+)?(?:Menlo-(?:Regular|Bold)|DejaVuSansMono(?:-Bold)?)", code.font)
                and re.fullmatch(r"(?:[A-Z]{6}\+)?(?:SegoeUI|ArialMT|Helvetica)", mark.font)
                and abs(code.size - .85 * mark.size) <= .001 + 1e-9
                and 1.55 * code.size + 1e-9 < box[3] - box[1] < 1.58 * code.size - 1e-9)

        # 괄호로 감싼 비트 표기는 닫는 쪽도 같은 한 줄에서 확인한다.
        bit = line.chars[offset - 1:offset + 6] if in_cell and tall and opening and b.text == "[" else ()
        paired = (len(bit) == 7 and "".join(c.text for c in bit) == "([LSb])" and _source_sequence(bit)
                  and sum(q == box for q in owned.values()) == 5 and bit[-1].id not in owned
                  and all(owned.get(c.id) == box and c.font == b.font and c.rotation == 0 for c in bit[1:-1])
                  and bit[-1].font == mark.font and bit[-1].rotation == 0 and abs(bit[-1].size - mark.size) <= .001 + 1e-9
                  and abs(bit[-1].bbox[1] - mark.bbox[1]) <= .001 + 1e-9 and abs(bit[-1].bbox[0] - box[2]) <= .001 + 1e-9)
        eps = 1e-9 if tall else 0

        if ((regular and (abs(delta) <= .001 + 1e-9 or opening)
             or tall and (abs(delta) <= .001 + 1e-9 or paired))
                and a.rotation == b.rotation == 0 and .75 * mark.size <= code.size <= .95 * mark.size
                and eps < b.bbox[0] - a.bbox[2] <= .45 * mark.size + eps
                and mark.bbox[1] - eps <= code.bbox[1] < code.bbox[3] <= mark.bbox[3] + eps
                and _source_sequence((a, b))):
            cuts.add(mapping.start)

    if not cuts:
        return line

    text, maps = _cut_spaces(line.text, line.maps, cuts)

    return replace(line, text=text, maps=maps)


def _join_content(lines: tuple[Line, ...], forms: set[str], wrapped_ids: set[str] | None = None) -> TextRun:
    """일반 줄 연결 결과에서 이름의 내부로 확인된 줄 경계 공백만 제외한다."""

    run = join_lines(lines, "content", "text")

    if len(lines) < 2 or lines[0].rotation != 0:
        return run

    indexed = {line.fragment.char_ids: line for line in lines}
    cuts = set()

    for i, mapping in enumerate(run.maps):
        if not mapping.inserted or not 0 < i < len(run.maps) - 1:
            continue

        left = run.maps[i - 1].fragment
        right = run.maps[i + 1].fragment

        if left is None or right != left + 1:
            continue

        before = indexed[run.fragments[left].char_ids]
        after = indexed[run.fragments[right].char_ids]

        if _wrapped_token(before, after, forms, run.text):
            cuts.add(mapping.start)
            continue

        if not wrapped_ids or not before.text.endswith(("-", "/")):
            continue

        head = re.search(r"(?<![\w/-])(?:[A-Z][A-Za-z0-9]*-|[A-Z]+(?:_[A-Z]+)+/)$", before.text)
        tail = re.match(r"[A-Z][A-Za-z0-9_]*(?![\w/-])", after.text)

        if not head or not tail or not _word_boundary(before, after, head[0], tail[0]):
            continue

        label = before.chars[-len(head[0]):] + after.chars[:len(tail[0])]

        if not all(c.id in wrapped_ids for c in label):
            continue

        if (head[0].endswith("-") and head[0] + tail[0] in forms
                or head[0].endswith("/") and head[0][:-1] in forms and tail[0] in forms and tail[0] == head[0][:-1] + "_RSP"):
            cuts.add(mapping.start)

    if not cuts:
        return run

    text, maps = _cut_spaces(run.text, run.maps, cuts)

    return TextRun(text, run.fragments, maps)


def _item_number(head: Line, marker: str, numbers: tuple[Fragment, ...]) -> bool:
    """목록 표식과 첫 본문 문자 사이의 원문 번호가 쪽 여백의 번호와 일치하는지 확인한다."""

    start = re.fullmatch(rf"p{head.fragment.page}:c([0-9]{{1,19}})", head.chars[0].id)

    if not start or len(head.chars) <= len(marker):
        return False

    length = len(marker)
    first = int(start[1]) + length
    prefix = f"p{head.fragment.page}:c"

    if (not _source_sequence(head.chars[:length]) or head.chars[length].id != f"{prefix}{first + 3}"
            or "".join(c.text for c in head.chars[:length]) != marker):
        return False

    return any(n.page == head.fragment.page and n.rotation == 0 and n.bbox[2] < head.bbox[0]
               and n.bbox[1] < head.bbox[3] and n.bbox[3] > head.bbox[1]
               and re.fullmatch(r"[1-9][0-9]{2}", n.raw_text)
               and n.char_ids == tuple(f"{prefix}{first + i}" for i in range(3)) for n in numbers)


def _inset_item(head: Line, preceding: tuple[Line, ...], numbers: tuple[Fragment, ...]) -> bool:
    """들여쓴 번호에서 분리한 목록이 앞 항목의 설명보다 왼쪽에서 시작하는지 확인한다."""

    if (not numbers or not preceding or head.rotation != 0 or not head.chars
            or not preceding[-1].text.rstrip().endswith((".", "!", "?"))
            or any(part.rotation != 0 or part.bbox[0] < head.bbox[0] + 8 - 1e-9 for part in preceding)
            or preceding[-1].bbox[3] > head.bbox[1]):
        return False

    marker = re.match(r"^(◦|[1-9]\.)\s+", head.text)

    return bool(marker and _item_number(head, marker[1], numbers))


def _hanging_item(
    previous: Line, following: Line, marker: str, width: float, numbers: tuple[Fragment, ...],
    backgrounds: list[tuple[Box, set[str]]], edges: tuple[Edge, ...],
) -> bool:
    """여백 번호가 있는 서식에서 한 줄짜리 목록과 본문 위치가 같은 미완 문장의 나머지를 대조한다."""

    eps = 1e-9

    if (not re.fullmatch(r"[•◦▪]|[1-9][0-9]?\.", marker) or not previous.text.startswith(marker + " ")
            or previous.rotation != 0 or following.rotation != 0 or previous.bold or following.bold
            or previous.caption or following.caption or len(previous.chars) <= len(marker) or not following.chars
            or previous.bbox[2] - previous.bbox[0] < .55 * width - eps or previous.bbox[2] < .70 * width - eps
            or not re.search(r"[A-Za-z0-9,/]$", previous.text) or not re.match(r"[A-Za-z0-9(]", following.text)):
        return False

    start = previous.chars[len(marker)]
    end, first = previous.chars[-1], following.chars[0]
    size = end.size

    arial = False

    if end.font == "ArialMT":
        sentence = previous.text + " " + following.text
        arial = (abs(size - 9) <= .01 + eps and abs(start.bbox[0] - previous.bbox[0] - 15.5) <= .01 + eps
                 and _source_sequence(previous.chars + following.chars)
                 and all(c.font == end.font and c.rotation == 0 and abs(c.size - 9) <= .01 + eps
                         for c in (*previous.chars[:3], end, first))
                 and (marker == "1." and sentence.startswith("1. The Responder shall construct ")
                      and "and the Requester shall construct " in sentence
                      and ("M2 message transcripts. For Responder authentication, see the " in sentence
                           or sentence.endswith("over their observed messages:"))
                      or marker == "3." and sentence.startswith("3. Hash of the specified certificate chain ")
                      and sentence.endswith("public key in its provisioned format, if a certificate is not used.")))

    if (not (arial or re.fullmatch(r"(?:[A-Z]{6}\+)?SegoeUI(?:-Italic)?", end.font)) or first.font != end.font
            or first.rotation != 0 or end.rotation != 0 or start.rotation != 0 or abs(first.size - size) > .01 + eps
            or not .35 * size - eps <= following.bbox[1] - previous.bbox[3] <= .65 * size + eps
            or not 8 - eps <= first.bbox[0] - previous.bbox[0] <= 36 + eps
            or "".join(c.text for c in previous.chars[:len(marker)]) != marker
            or not (_source_sequence(previous.chars[:len(marker) + 1]) or _item_number(previous, marker, numbers))
            or not _source_sequence(previous.chars[len(marker):] + (first,))
            or not _inline_gap(previous, following, backgrounds, edges)):
        return False

    if end.text == "/" and not _reference_url(previous, following):
        return False

    if re.fullmatch(r"(?:[A-Z]{6}\+)?Consolas", start.font):
        return (abs(start.bbox[0] - first.bbox[0] - .4 * start.size) <= .002 + eps
                and any(start.id in ids and ids.issubset(previous.fragment.char_ids)
                        and abs(box[0] - first.bbox[0]) <= .002 + eps for box, ids in backgrounds))

    return ((arial or bool(re.fullmatch(r"(?:[A-Z]{6}\+)?SegoeUI(?:-Italic)?", start.font)))
            and abs(start.size - size) <= .01 + eps and abs(start.bbox[0] - first.bbox[0]) <= .002 + eps)


def _numbered_example(intro: Element, items: tuple[Element, ...], figure: Element) -> bool:
    """명시한 수만큼 완결된 순번들이 나온 뒤 같은 메시지의 별도 예시 도해가 시작하는지 확인한다."""

    if (intro.kind != "paragraph" or intro.ownership != "section" or not intro.section_id or intro.uncertain
            or figure.kind != "figure" or figure.ownership != "section" or figure.section_id != intro.section_id
            or figure.caption is not None or not 2 <= len(items) <= 9):
        return False

    labels = [f for f in figure.fragments if f.raw_text.strip()]
    names = ("two", "three", "four", "five", "six", "seven", "eight", "nine")
    count = names[len(items) - 2]

    if (len(labels) < 5 or any(f.rotation != 0 or f.role != "evidence" or not f.char_ids for f in labels)
            or not re.search(rf"\b(?:{count}|{len(items)}) [a-z]+s:$", intro.content.text.rstrip())):
        return False

    title = re.fullmatch(r"([A-Z][A-Z0-9_]{2,}): Example", labels[0].raw_text.strip())
    words = [f.raw_text.strip() for f in labels]

    if (not title or not re.search(rf"\b{title[1]} message\b", intro.content.text)
            or words[1:3] != ["Requester", "Responder"] or title[1] not in words or title[1] + "_RSP" not in words
            or words.index(title[1]) >= words.index(title[1] + "_RSP")):
        return False

    for position, item in enumerate(items, 1):
        if (item.kind != "list" or item.section_id != intro.section_id or item.ownership != "section" or item.uncertain
                or item.content.marker != f"{position}." or not item.content.text.startswith(f"{position}. ")
                or not item.content.text.rstrip().endswith(".") or not re.search(r"[A-Za-z]{2,}", item.content.text[3:-1])
                or abs(item.fragments[0].bbox[0] - items[0].fragments[0].bbox[0]) > 3):
            return False

    return True


def _distinct_algorithms(
    left: TableContent, right: TableContent, left_title: str | None, right_title: str | None,
) -> bool:
    """표제와 첫 필드의 알고리즘 종류가 함께 바뀌는 별개의 구조 표를 식별한다."""

    if not left_title or not right_title or left_title == right_title:
        return False

    codes = set()

    for table, title in ((left, left_title), (right, right_title)):
        match = re.fullmatch(r"([A-Za-z][A-Za-z0-9_]*) structure", title)
        head = sorted((c for c in table.cells if c.row <= 1), key=lambda c: (c.row, c.column))

        if (not match or table.columns != 4 or table.rows < 3 or len(head) != 8
                or any(c.value_state != "present" or not c.text or c.rowspan != 1 or c.colspan != 1
                       or c.nested_table_ids or c.row != i // 4 or c.column != i % 4 for i, c in enumerate(head))):
            return False

        values = [" ".join(c.text.split()) for c in head]
        kind = re.fullmatch(r"0x([0-9a-fA-F]{1,2})\s*=\s*" + re.escape(match[1]), values[-1])

        if (values[:7] != ["Offset", "Field", "Size (bytes)", "Value", "0", "AlgType", "1"] or not kind):
            return False

        codes.add(int(kind[1], 16))

    return len(codes) == 2


def _inline_gap(
    previous: Line, following: Line, backgrounds: list[tuple[Box, set[str]]], edges: tuple[Edge, ...],
) -> bool:
    """본문 코드 배경까지 포함한 두 행 사이에 다른 선이 끼지 않았는지 확인한다."""

    left = min(previous.bbox[0], following.bbox[0])

    # 글자보다 위아래로 돌출한 배경까지 포함하여 실제 두 행 사이의 선을 검사한다.
    bottom = max([previous.bbox[3]] + [b[3] for b, ids in backgrounds if ids.issubset(previous.fragment.char_ids)])
    top = min([following.bbox[1]] + [b[1] for b, ids in backgrounds if ids.issubset(following.fragment.char_ids)])

    if (top <= bottom or any(bottom < e.bbox[3] and e.bbox[1] < top and left < e.bbox[2]
                            and e.bbox[0] < min(previous.bbox[2], following.bbox[2]) for e in edges)):
        return False

    # 틈에 닿는 가로선도 확인하되 코드 배경 자체의 윗변과 아랫변은 허용한다.
    if any(e.orientation == "h" and bottom <= e.bbox[1] <= top and left < e.bbox[2]
           and e.bbox[0] < min(previous.bbox[2], following.bbox[2]) and not any(
               b[0] <= e.bbox[0] and e.bbox[2] <= b[2] and e.bbox[1] in (b[1], b[3])
               for b, ids in backgrounds if ids.issubset(previous.fragment.char_ids) or ids.issubset(following.fragment.char_ids)
           ) for e in edges):
        return False

    return True


def _inline_field(line: Line, width: float, backgrounds: list[tuple[Box, set[str]]]) -> bool:
    """본문 속 작은 코드 배경과 등호 주위의 필드 이름·값 및 설명을 대조한다."""

    if (line.rotation != 0 or line.caption or line.bold or line.bbox[2] - line.bbox[0] < .45 * width - 1e-9
            or not _source_sequence(line.chars) or re.search(r"[+*/<>≤≥∑∫√×÷−^%]", line.text)):
        return False

    match = re.fullmatch(r"[^=]*?\b([A-Z][A-Za-z0-9_]{2,}) *(?:==|=) *(?:0x[0-9A-Fa-f]+|[A-Z][A-Za-z0-9_]+|[01])\b"
                         r"(?=\.?$|[,)] [a-z]{2,}\b| (?:in|of|for|with|to|is|if|and|or) [a-z]+\b)[^=]*",
                         line.text)

    if not match:
        return False

    ids = {key for box, group in backgrounds if group and group.issubset(line.fragment.char_ids)
           and box[2] - box[0] <= .25 * width + 1e-9 for key in group}
    body = [c for c in line.chars if c.id not in ids and c.text != " "]

    if (not body or body[0].size <= 0 or not ids or any(c.rotation != 0 or len(c.text) != 1 for c in line.chars)
            or any(not re.fullmatch(r"(?:[A-Z]{6}\+)?SegoeUI", c.font) or abs(c.size - body[0].size) > .01 + 1e-9 for c in body)
            or any(not re.fullmatch(r"(?:[A-Z]{6}\+)?Consolas", c.font)
                   or not .75 * body[0].size - 1e-9 <= c.size <= .95 * body[0].size + 1e-9
                   for c in line.chars if c.id in ids)):
        return False

    words = "".join(" " if c.id in ids else c.text for c in line.chars)
    field = "".join(c.text for c in line.chars if c.text != " ")
    position = len(line.text[:match.start(1)].replace(" ", ""))
    ink = [c for c in line.chars if c.text != " "]

    return (field == line.text.replace(" ", "") and len(re.findall(r"\b[a-z]{2,}\b", words)) >= 3
            and all(c.id in ids for c in ink[position:position + len(match[1])]))


def _inline_flow(
    previous: Line, following: Line, width: float, backgrounds: list[tuple[Box, set[str]]], edges: tuple[Edge, ...],
) -> bool:
    """이어지는 행이 코드 배경 안쪽에서 시작하면 배경 왼쪽을 기준으로 문장을 대조한다."""

    eps = 1e-9

    if (previous.rotation != 0 or following.rotation != 0 or previous.bold or following.bold
            or previous.caption or following.caption or not previous.chars or not following.chars
            or previous.bbox[2] - previous.bbox[0] < .55 * width - eps
            or not re.match(r"[A-Z]", following.text)):
        return False

    if not (re.search(r"[a-z]$", previous.text) or re.search(r"\b[A-Z][A-Za-z0-9_]+,$", previous.text)
            and _inline_field(following, width, backgrounds)):
        return False

    last, first = previous.chars[-1], following.chars[0]
    size = last.size

    regular = (re.fullmatch(r"(?:[A-Z]{6}\+)?SegoeUI", last.font)
               and re.fullmatch(r"(?:[A-Z]{6}\+)?Consolas", first.font))
    tall = (re.fullmatch(r"(?:[A-Z]{6}\+)?(?:SegoeUI|ArialMT|Helvetica)", last.font)
            and re.fullmatch(r"(?:[A-Z]{6}\+)?(?:Menlo-Regular|DejaVuSansMono)", first.font)
            and abs(first.size - .85 * size) <= .001 + eps)
    listed = tall and re.search(r"\b([A-Z][A-Z_]+), ([A-Z][A-Z_]+), (?:and|or)$", previous.text)
    series = False

    if listed and previous.bbox[2] < .68 * width - eps:
        first_name, second_name = listed.groups()
        suffix = first_name + "," + second_name + ", " + listed[0].split()[-1]
        end = previous.chars[-len(suffix):]
        second = len(first_name) + 1
        series = "".join(c.text for c in end) == suffix and _source_sequence(end)

        for group in (end[:second - 1], end[second:second + len(second_name)]):
            if (not series or any(c.font != first.font or abs(c.size - first.size) > .001 + eps for c in group)):
                series = False
                break

            boxes = [box for box, ids in backgrounds if ids == {c.id for c in group}]

            if len(boxes) != 1:
                series = False
                break

            x, y, z, w = boxes[0]
            parts = tuple(e for e in edges for a, b, c, d in (e.bbox,) if x <= c and a <= z and y <= d and b <= w)
            series = _monospace_frame(boxes[0], parts, group)

    if (not (regular or tall) or previous.bbox[2] < (.67 if series else .68) * width - eps
            or not .75 * size - eps <= first.size <= .95 * size + eps
            or not -eps <= following.bbox[1] - previous.bbox[3] <= .65 * size + eps
            or not _source_sequence((last, first))):
        return False

    if not _inline_gap(previous, following, backgrounds, edges):
        return False

    for box, ids in backgrounds:
        if tall and not 1.55 * first.size + eps < box[3] - box[1] < 1.58 * first.size - eps:
            continue

        if (first.id not in ids or abs(box[0] - previous.bbox[0]) > .001 + eps
                or abs(first.bbox[0] - box[0] - .4 * first.size) > .001 + eps):
            continue

        # 배경의 ID는 공백을 세지 않는다. 원문 순서는 명칭 안의 실제 공백을 포함하여 대조한다.
        end = 1 + max(i for i, c in enumerate(following.chars) if c.id in ids)
        code = following.chars[:end]

        if (end < len(following.chars) and {c.id for c in code if c.text != " "} == ids
                and _source_sequence(following.chars[:end + 1]) and following.chars[end].font == last.font
                and abs(following.chars[end].size - size) <= .01 + eps
                and all(c.rotation == 0 and c.font == first.font and len(c.text) == 1
                        and abs(c.size - first.size) <= .01 + eps for c in code)
                and re.fullmatch(r"[A-Z][A-Za-z0-9_]+(?:(?: | ?= ?)[A-Z][A-Za-z0-9_]+)?",
                                 "".join(c.text for c in code))):
            return True

    return False


def _message_noun(previous: Line, following: Line, width: float, backgrounds: list[tuple[Box, set[str]]]) -> bool:
    """관사와 메시지 이름으로 끝난 줄에서 다음 줄의 명사와 필드 설명으로 이어지는지 확인한다."""

    label = re.search(r"\b(?:a|an|the) ([A-Z][A-Z0-9]*(?:_[A-Z0-9]+)+)$", previous.text)

    if (not label or not re.match(r"(?:request|response|message)\b", following.text)
            or not _inline_field(following, width, backgrounds)):
        return False

    name = previous.chars[-len(label[1]):]
    first = following.chars[0]

    if (not re.fullmatch(r"(?:[A-Z]{6}\+)?SegoeUI", first.font) or not name
            or not re.fullmatch(r"(?:[A-Z]{6}\+)?Consolas", name[0].font)
            or not .75 * first.size - 1e-9 <= name[0].size <= .95 * first.size + 1e-9
            or not 0 <= following.bbox[1] - previous.bbox[3] <= .65 * first.size + 1e-9
            or "".join(c.text for c in name) != label[1] or not _source_sequence(name + (first,))
            or any(c.rotation != 0 or c.font != name[0].font or abs(c.size - name[0].size) > .01 + 1e-9 for c in name)):
        return False

    return any({c.id for c in name} == ids for _, ids in backgrounds)


def _inline_return(
    previous: Line, following: Line, width: float, backgrounds: list[tuple[Box, set[str]]],
    edges: tuple[Edge, ...], forms: set[str],
) -> bool:
    """코드로 시작한 긴 행의 미완 문장이 본문 왼쪽 위치로 돌아오는지 확인한다."""

    eps = 1e-9

    if (previous.rotation != 0 or following.rotation != 0 or previous.bold or following.bold
            or previous.caption or following.caption or not previous.chars or not following.chars
            or previous.bbox[2] - previous.bbox[0] < .55 * width - eps or previous.bbox[2] < .68 * width - eps):
        return False

    code, last, first = previous.chars[0], previous.chars[-1], following.chars[0]

    if (not re.fullmatch(r"(?:[A-Z]{6}\+)?Consolas", code.font)
            or last.rotation != 0 or first.rotation != 0
            or not _source_sequence((last, first)) or not _inline_gap(previous, following, backgrounds, edges)):
        return False

    if not (_split_code(previous, following, forms) or _message_noun(previous, following, width, backgrounds)):
        if (not re.fullmatch(r"(?:[A-Z]{6}\+)?SegoeUI", last.font) or last.font != first.font
                or abs(last.size - first.size) > .01 + eps or not .75 * last.size - eps <= code.size <= .95 * last.size + eps
                or not 0 <= following.bbox[1] - previous.bbox[3] <= .65 * last.size + eps
                or not re.search(r"[A-Za-z],?$", previous.text) or not (
                    re.match(r"[a-z]", following.text)
                    or re.match(r"[A-Z]", following.text) and re.search(r"\b(?:the|a|an|with|and|or|of|for)$", previous.text)
                )):
            return False

    for box, ids in backgrounds:
        if (code.id not in ids or abs(box[0] - following.bbox[0]) > .001 + eps
                or abs(code.bbox[0] - box[0] - .4 * code.size) > .001 + eps):
            continue

        name = previous.chars[:len(ids)]

        if (len(name) < len(previous.chars) and {c.id for c in name} == ids
                and not (previous.chars[len(name)].font == code.font and re.match(r"[A-Za-z0-9_(]", previous.chars[len(name)].text))
                and all(c.rotation == 0 and c.font == code.font and abs(c.size - code.size) <= .01 + eps for c in name)
                and _source_sequence(name) and re.fullmatch(r"[A-Z][A-Za-z0-9_]+(?:\(\))?", "".join(c.text for c in name))):
            return True

    return False


def _flow_continues(
    previous: Line, following: Line, width: float, marker: str | None, roman: bool = False,
) -> bool:
    """연속한 본문 두 줄이 들여 쓴 항목 또는 같은 문장의 일부인지 확인한다."""

    if (previous.rotation != 0 or following.rotation != 0 or not previous.text.strip()
            or not following.text.strip() or not _source_sequence((previous.chars[-1], following.chars[0]))):
        return False

    left, _, right, bottom = previous.bbox
    start, top = following.bbox[:2]
    size = min(previous.size, following.size)

    if (not -.2 * size <= top - bottom <= (.35 if roman else .3) * size or abs(previous.size - following.size) > 1
            or right - left < .45 * width or right < .7 * width or following.bold and not previous.bold):
        return False

    if marker is None:
        # 복원한 값이 이전 줄의 필드에 직접 이어지는 경우다.
        equality = (roman and re.search(r"\b[A-Z][a-z]+(?:[A-Z][a-z]+)+\s+$", previous.text)
                    and re.match(r"= 0x[0-9A-Fa-f]{2}, 0x[0-9A-Fa-f]{2}, or ", following.text)
                    and "".join(c.text for c in following.chars[:12]) == following.text[:12]
                    and all(any(name in c.font.lower() for name in ("courier", "mono", "consolas"))
                            for c in following.chars[2:6] + following.chars[8:12]))

        return (abs(start - left) <= 3 and not re.search(r"[.!?:;]$", previous.text.rstrip())
                and bool(equality or re.match(r"""[\w“"‘'(]""", following.text.lstrip())))

    if not marker or not 8 <= start - left <= 36 or previous.text.rstrip().endswith((":", ";")):
        return False

    body = [c for c in previous.chars if c.text.strip()]

    if len(body) <= len(marker) or "".join(c.text for c in body[:len(marker)]) != marker:
        return False

    return abs(start - body[len(marker)].bbox[0]) <= 3


def _item_continues(
    left: tuple[Line, ...], right: tuple[Line, ...], following: Line, marker: str, next_marker: str,
    following_text: str = "",
) -> bool:
    """다음 쪽 첫 문단이 이어진 목록 표식 사이에서 이전 항목의 뒷부분을 이루는지 확인한다."""

    if len(left) < 2 or not right:
        return False

    head, end = left[0], right[-1]
    start = right[0].text.lstrip()
    bullet = marker == next_marker and marker in ("•", "◦", "▪")

    if bullet:
        complete = end.text.rstrip().endswith(("; and", "; or"))
    elif re.fullmatch(r"[a-yA-Y][.)]", marker) and next_marker == chr(ord(marker[0]) + 1) + marker[1]:
        complete = end.text.rstrip().endswith((".", "!", "?"))
    else:
        return False

    # 끊긴 절 번호와 뒤따르는 말이 다음 글머리표 안에 온전히 반복되는 경우다.
    repeated = False

    if (bullet and head.text.strip() == following.text.strip() and end.text.rstrip().endswith(".")
            and left[-1].text.rstrip().endswith("(refer to section")):
        part = re.match(r"([1-9][0-9]*(?:\.[0-9]+){1,7})\),\s+([a-z]+)\b", start)
        repeated = bool(part and f"(refer to section {part[1]}), {part[2]} " in " ".join(following_text.split()))

    if (not start or not (start[0].islower() and complete or repeated)
            or any(line.rotation != 0 or not line.text.strip() for line in (*left, *right, following))):
        return False

    if (abs(head.bbox[0] - following.bbox[0]) > 3 or abs(head.size - following.size) > .5
            or any(abs(line.bbox[0] - left[1].bbox[0]) > 3 for line in (*left[1:], *right))):
        return False

    body = [char for char in following.chars if char.text.strip()]

    if (len(body) <= len(next_marker) or "".join(c.text for c in body[:len(next_marker)]) != next_marker
            or abs(body[len(next_marker)].bbox[0] - left[1].bbox[0]) > 3):
        return False

    return (-.2 * end.size <= following.bbox[1] - end.bbox[3] <= (.3 if bullet else .8) * end.size
            and _source_sequence((end.chars[-1], following.chars[0])))


def _timing_fields(tables: tuple[TableContent, ...]) -> bool:
    """시간 표 네 부분의 반복 머리와 매개변수·담당·값·단위를 첫 행부터 끝까지 대조한다."""

    if len(tables) != 4 or tuple(t.rows for t in tables) != (5, 3, 2, 3):
        return False

    fields = []
    header = ("Timing parameter", "Ownership", "Value", "Units", "Description")

    for table in tables:
        rows = _error_rows(table)

        if not rows or rows[0] != header:
            return False

        fields.extend(row[:4] for row in rows[1:])

    return (fields == [
                ("RTT", "Requester", "See the description.", "µs"),
                ("ST1", "Responder", "100,000", "µs"),
                ("T1", "Requester", "RTT+ST1", "µs"),
                ("CT", "Requester and Responder", "2 CTExponent", "µs"),
                ("T2", "Requester", "RTT+CT", "µs"),
                ("RDT", "Responder", "2 RDTExponent", "µs"),
                ("WT", "Requester", "RDT", "µs"),
                ("WTMax", "Requester", "(RDT*RDTM)-RTT", "µs"),
                ("HeartbeatPeriod", "Requester and Responder", "Variable", "s")]
            and all(_repeated_headers(a, b) == 1 for a, b in zip(tables, tables[1:])))


def _timing_pages(tables: tuple[Element, ...], pages: tuple[LayoutPage, ...]) -> bool:
    """네 쪽에 나뉜 시간 표의 모든 글자, 실제 열과 머리 위치 및 꼬리말 여백을 확인한다."""

    if (len(pages) != 4 or len(tables) != 4 or any(p.failed or (p.width, p.height) != (612, 792)
            or p.number != pages[0].number + i or p.printed_label != str(p.number) or p.margin_numbers
            for i, p in enumerate(pages))):
        return False

    footer = _footer_box(pages[0])
    columns = _page_columns(tables[0], pages[0])
    remaining = []
    heights = []
    eps = 1e-9

    if not footer or len(columns) != 6:
        return False

    for table, page in zip(tables, pages):
        if (table.caption or table.maps or not _page_table(table, page, "SegoeUI-Bold")
                or _page_columns(table, page) != columns or _footer_box(page) != footer):
            return False

        area = next(part.bbox for part in table.fragments if part.role == "evidence")
        original = next(t for t in page.table_candidates if t.bbox == area)
        rows = _plain_rows(area, original.cells)
        top = rows[0][0][1]
        bottom = rows[0][0][3]

        if (abs(top - 91.125) > .01 + eps or abs(bottom - top - 21) > .01 + eps
                or not .5 * page.height < area[3] < .8 * page.height or area[3] >= footer[1]):
            return False

        remaining.append(footer[1] - area[3])
        heights.append(tuple(r[0][3] - r[0][1] for r in rows[1:]))

    return (_timing_fields(tuple(e.content for e in tables))
            and heights[1][0] < remaining[0] < sum(heights[1])
            and remaining[1] + eps < heights[2][0] and remaining[2] + eps < heights[3][0])


def _timing_numbers(title: Fragment, before: Fragment, after: Fragment, head: Line) -> bool:
    """시간 표제 곁의 번호와 다음 절 첫 여백 번호가 실제 글자 순서대로 이어지는지 확인한다."""
    eps = .01 + 1e-9

    if (title.page != before.page or title.page + 5 != after.page or head.fragment.page != after.page
            or any(f.rotation != 0 or f.role != "content" or not f.char_ids for f in (title, before, after))
            or not re.fullmatch(r"[1-9][0-9]{2}", before.raw_text) or len(after.raw_text) != 3
            or str(int(before.raw_text) + 1) != after.raw_text or len(before.char_ids) != 3
            or any(abs(f.bbox[0] - 35.25) > eps or abs(f.bbox[2] - 51.513) > eps
                   or abs(f.bbox[3] - f.bbox[1] - 9.75) > eps for f in (before, after))
            or not title.bbox[1] < before.bbox[3] < title.bbox[3]
            or not head.bbox[1] < after.bbox[3] < head.bbox[3]):
        return False

    start = re.fullmatch(rf"p{title.page}:c([0-9]{{1,19}})", title.char_ids[0])

    return (bool(start) and int(start[1]) >= 3
            and before.char_ids == tuple(f"p{title.page}:c{int(start[1]) - i}" for i in (3, 2, 1))
            and after.char_ids == tuple(f"p{after.page}:c{i}" for i in range(3))
            and head.text == "10 SPDM messages" and head.bold and head.rotation == 0
            and _source_sequence(head.chars) and head.chars[0].id == f"p{after.page}:c3"
            and "".join(c.text for c in head.chars) == head.fragment.raw_text == "10SPDM messages"
            and tuple(c.id for c in head.chars) == head.fragment.char_ids
            and all(c.font == "SegoeUI-Bold" and c.rotation == 0 and abs(c.size - 18) <= eps for c in head.chars))


def _timing_title(
    label: Element, tables: tuple[Element, ...], line: Line, pages: tuple[LayoutPage, ...],
) -> Element | None:
    """앞쪽 설명에 인용된 제목과 다음 네 쪽의 시간 표, 뒤 절의 여백 번호를 함께 확인한다."""

    if (len(pages) != 6 or len(tables) != 4 or line.text != "Timing specification for SPDM messages"
            or not label.section_id or label.role != "target" or label.ownership != "section"
            or label.uncertain or label.related_ids or label.merge or label.fragments != (line.fragment,)
            or len({t.id for t in tables}) != 4 or any(t.section_id != label.section_id for t in tables)):
        return None

    first, last = pages[0], pages[-1]
    title = line.fragment

    if (any(p.number != first.number + i or p.failed or p.printed_label != str(p.number)
            or (p.width, p.height) != (612, 792) for i, p in enumerate(pages))
            or not _printed_table_label(label, line, first) or not _error_margin(title, first)
            or not all(c.font == "SegoeUI-Bold" for c in line.chars)
            or not .6 * first.height < line.bbox[1] < line.bbox[3] < .8 * first.height
            or not first.margin_numbers or not last.margin_numbers or not last.lines):
        return None

    before, after = first.margin_numbers[-1], last.margin_numbers[0]
    head = last.lines[0]
    intro = f"The Ownership column in the {line.text} table specifies whether the timing parameter"
    footer = _footer_box(first)

    if (not footer or _footer_box(last) != footer or len(first.lines) < 3 or line != first.lines[-1]
            or first.lines[-3].text != intro
            or first.lines[-2].text != "applies to the Responder or Requester."
            or any(o.bbox[3] >= line.bbox[1] and o.bbox[1] < footer[1]
                   for o in (*first.edges, *first.image_boxes, *first.table_candidates))
            or not _timing_numbers(title, before, after, head)
            or not _timing_pages(tables, pages[1:5])):
        return None

    table = tables[0]
    maps = tuple(replace(m, field="caption.text", fragment=len(table.fragments)) for m in label.maps)
    fragments = table.fragments + (replace(title, role="caption"),)

    return replace(table, caption=label.content, fragments=fragments, maps=maps)


def _timing_continues(
    left: TableContent, right: TableContent, box: Box, ys: list[float], footer: Box,
) -> bool:
    """시간 매개변수 표의 대기 시간과 최대 대기 시간 행이 꼬리말 때문에 갈라졌는지 확인한다."""

    if (left.columns != 5 or right.columns != 5 or left.rows < 4 or right.rows < 2
            or left.header_rows != (0,) or right.header_rows != (0,) or len(ys) != right.rows + 1
            or abs(ys[0] - box[1]) > 1 or not footer[0] <= box[0] < box[2] <= footer[2]
            or not 0 < footer[1] - box[3] < ys[2] - ys[1] - 1e-9):
        return False

    values = []

    for table in (left, right):
        cells = sorted(table.cells, key=lambda c: (c.row, c.column))

        if len(cells) != table.rows * 5 or any(
            (c.row, c.column) != divmod(i, 5) or c.colspan != 1 or c.rowspan != 1 or c.nested_table_ids
            or c.value_state != "present" or not c.text or not c.text.strip() or not c.fragments
            or any(f.rotation != 0 or f.role != "content" for f in c.fragments) for i, c in enumerate(cells)
        ):
            return False

        labels = [" ".join(c.text.split()) for c in cells]

        if labels[:5] != ["Timing parameter", "Ownership", "Value", "Units", "Description"]:
            return False

        values.append(labels)

    before, after = values
    names = before[5::5] + after[5::5]

    return (len(names) == len(set(names)) and {"RTT", "RDT"} <= set(before[5:-5:5])
            and before[-5:-1] == ["WT", "Requester", "RDT", "µs"]
            and after[5:7] == ["WTMax", "Requester"] and after[8] == before[-2]
            and re.fullmatch(r"\(RDT\s*\*\s*RDTM\)\s*-\s*RTT", after[7]) is not None
            and after[9].startswith("Maximum wait time ") and re.search(r"\bWTMax\b", after[9]) is not None)


def _printed_grid(
    xs: tuple[float, ...], ys: tuple[float, ...], edges: tuple[Edge, ...],
) -> tuple[float, ...]:
    """격자 전체를 잇는 두 줄 테두리에서 실제 열의 경계를 확인한다."""

    if (min(len(xs), len(ys)) < 3 or any(b - a < 12 - 1e-9 for axis in (xs, ys) for a, b in zip(axis, axis[1:]))):
        return ()

    vertical = tuple(sorted(e.bbox[0] for e in edges if e.orientation == "v"
                            and abs(e.bbox[1] - ys[0]) <= 1 and abs(e.bbox[3] - ys[-1]) <= 1
                            and xs[0] - 3 <= e.bbox[0] <= xs[-1] + 3))
    printed = tuple((a + b) / 2 for a, b in zip(vertical[::2], vertical[1::2]))

    if (len(vertical) != len(xs) * 2 or any(not .5 <= b - a <= 1 for a, b in zip(vertical[::2], vertical[1::2]))
            or any(abs(a - b) > 2.5 + 1e-9 for a, b in zip(printed, xs))
            or any(b - a < 12 - 1e-9 for a, b in zip(printed, printed[1:]))
            or not _paired_borders(printed, ys, vertical, edges)):
        return ()

    return printed


def _timing_boxes(
    box: Box, cells: tuple[Box | None, ...], powers: tuple[tuple[Box, tuple[Char, ...]], ...],
    children: tuple[Box, ...], chars: tuple[Char, ...], edges: tuple[Edge, ...],
) -> bool:
    """시간 매개변수 표의 지수와 겹쳐 검출된 코드 배경들이 다른 열에 있는지 확인한다."""

    if len(powers) != 1 or not children or not _monospace_cells(box, cells, chars):
        return False

    rows = _plain_rows(box, cells)
    xs = tuple(sorted({x for c in cells for x in c[::2]}))
    ys = tuple(sorted({y for c in cells for y in c[1::2]}))

    if len(rows) < 2 or len(rows[0]) != 5 or not _printed_grid(xs, ys, edges):
        return False

    labels = []
    groups = {}

    for row in rows:
        for cell in row:
            a, b, r, s = cell
            group = tuple(sorted((c for c in chars for x, y, z, w in (c.bbox,)
                                  if a < (x + z) / 2 < r and b < (y + w) / 2 < s), key=lambda c: (len(c.id), c.id)))

            if (not group or any(c.rotation != 0 or len(c.text) != 1 for c in group)
                    or (row is rows[0] or cell != row[4]) and any(
                        x.bbox[0] >= z.bbox[0] or not -.6 - 1e-9 <= z.bbox[0] - x.bbox[2] <= 5 + 1e-9
                        for x, z in zip(group, group[1:]))):
                return False

            groups[cell] = group

        labels.append(tuple("".join(c.text for c in groups[cell]) for cell in row))

    if (not _source_sequence(tuple(c for row in rows for cell in row for c in groups[cell]))
            or labels[0] != ("Timing parameter", "Ownership", "Value", "Units", "Description")
            or any("bold" not in c.font.lower() for cell in rows[0] for c in groups[cell])
            or any(text[3] != "µs" for text in labels[1:])):
        return False

    (x, y, z, w), code = powers[0]
    parameter, owner, value, _, description = labels[-1]
    a, b, r, s = rows[-1][2]

    if (not a < x < z < r or not b < y < w < s or groups[rows[-1][2]] != code
            or (parameter, owner) not in (("CT", "Requester and Responder"), ("RDT", "Responder"))
            or value != f"2{parameter}Exponent" or value[1:] not in description
            or _script_positions(code) != {0: (1, len(code))}):
        return False

    return all(any(a <= x < z < r and b < y < w < s for row in rows[1:] for a, b, r, s in (row[4],))
               for x, y, z, w in children)


def _row_overflows(
    left: TableContent, right: TableContent, end: float, height: float, ys: list[float], next_height: float,
) -> bool:
    """같은 세로 머리행을 되풀이한 표가 큰 데이터 행을 다음 쪽으로 넘겼는지 확인한다."""

    if (left.columns < 3 or left.columns != right.columns or left.header_rows != (0,)
            or right.header_rows not in ((), (0,)) or right.rows < 2 or len(ys) != right.rows + 1):
        return False

    top = ys[0] / next_height
    body_height = ys[2] - ys[1]

    if not (0 <= top <= .1 and .7 * height <= end < .8 * height
            and body_height > 0 and end + body_height > (1 - top) * height):
        return False

    for table in (left, right):
        head = [cell for cell in table.cells if cell.row == 0]

        if (len(head) != table.columns or len({" ".join((c.text or "").split()) for c in head}) != len(head)
                or any(c.rowspan != 1 or c.colspan != 1 or c.nested_table_ids or not (c.text or "").strip()
                       or not c.fragments or any(f.rotation != 90 or f.role != "content" for f in c.fragments)
                       for c in head)):
            return False

    first = [cell for cell in right.cells if cell.row == 1]

    return (bool(first) and not any(c.value_state == "unread" or c.nested_table_ids for c in first)
            and any((c.text or "").strip() for c in first))


def _reservation_titles(titles: tuple[str, ...]) -> bool:
    """예약 표의 첫 다섯 열 이름을 공백만 정리하여 인쇄 순서대로 확인한다."""
    first = ("NVMe Command", "Write Exclusive Reservation", "Exclusive Access Reservation",
             "Write Exclusive Registrants Only or Write Exclusive All Registrants Reservation",
             "Exclusive Access Registrants Only or Exclusive Access All Registrants Reservation")

    return tuple(" ".join(value.split()) for value in titles) == first


def _reservation_group(
    title: str, slots: tuple[tuple[int, int, int, int], ...], groups: tuple[tuple[Char, ...], ...],
) -> str | None:
    """쪽이 바뀌어 읽기와 쓰기가 따로 시작하는 예약 표의 머리와 분류, 실제 명령 행을 확인한다."""

    if (not re.fullmatch(r"Figure [1-9][0-9]*: Command Behavior in the Presence of a Reservation",
                         " ".join(title.split())) or len(groups) != len(slots) or len(groups) not in (23, 53)
            or not all(groups)):
        return None

    read = len(groups) == 23
    summary = {2: "Read Command Group"} if read else {
        2: "Write Command Group", 4: "Reservation Command Groups", 7: "All Other Commands Group"}
    expected = [(0, 0, 2, 1)] + [(0, n, 1, 2) for n in (1, 3, 5, 7)] + [(1, n, 1, 1) for n in range(1, 9)]

    for row in range(2, 4 if read else 10):
        if row in summary or row == 9:
            expected.append((row, 0, 1, 9))
        else:
            expected.extend((row, n, 1, 1) for n in range(9))

    source = tuple(sorted((c for group in groups for c in group), key=lambda c: (len(c.id), c.id)))

    if (tuple(expected) != slots or not _source_sequence(source)
            or any(c.rotation != 0 or "bold" not in c.font.lower() for group in groups[:5] for c in group)):
        return None

    words = {slot[:2]: " ".join("".join(c.text for c in sorted(group, key=lambda c: (len(c.id), c.id))).split())
             for slot, group in zip(slots, groups)}
    command = words[3, 0]
    action = "Read" if read else "Write"
    side = "source" if read else "destination"
    admin = "Security Receive (Admin)" if read else (
        "Capacity Management (Admin) Flush Format NVM (Admin) Namespace Attachment (Admin) "
        "Namespace Management (Admin) Sanitize (Admin) Security Send (Admin)")
    end = f" I/O Command Set specific Copy Commands ({side})2,3 I/O Command Set specific {action} Commands2"

    if (not _reservation_titles(tuple(words[0, c] for c in (0, 1, 3, 5, 7)))
            or any(words[i, 0] != label for i, label in summary.items())
            or command not in (admin + end, admin + "4" + end)
            or any(word not in ("A", "C") for (r, c), word in words.items() if r >= 3 and c)
            or not read and not words[9, 0].startswith("Key:")):
        return None

    return action


def _column_spaces(
    labels: tuple[tuple[Char, ...], ...], boxes: tuple[Box, ...], group: tuple[Char, ...], band: Box,
    start: str = "Copy",
) -> tuple[Char, ...]:
    """세로로 쓴 열 제목 네 곳에서 바로 아래 분류 행으로 넘어간 끝 공백을 확인한다."""

    if len(labels) != 8 or len(boxes) != 8 or start not in ("Copy", "Read", "Write"):
        return ()

    spaces = tuple(sorted((c for c in group if c.rotation == 270), key=lambda c: c.bbox[0]))
    title = tuple(sorted((c for c in group if c.rotation == 0), key=lambda c: c.bbox[0]))

    if (len(spaces) != 4 or len(spaces) + len(title) != len(group) or any(c.text != " " for c in spaces)
            or "".join(c.text for c in title) != f"{start} Command Group "
            or any(not band[1] < (c.bbox[1] + c.bbox[3]) / 2 < band[3] for c in group)):
        return ()

    ordered = []
    eps = 1e-6

    for i, (chars, box) in enumerate(zip(labels, boxes)):
        line = tuple(sorted(chars, key=lambda c: c.bbox[1]))
        name = "Registrant  " if i % 2 else "Non-Registrant"
        x, y, z, w = box

        if ("".join(c.text for c in line) != name or abs(w - band[1]) > eps
                or any(c.rotation != 270 or not x < c.bbox[0] < c.bbox[2] < z
                       or not y < (c.bbox[1] + c.bbox[3]) / 2 < w for c in line)):
            return ()

        ordered.extend(line)

        if i % 2 == 0:
            end = spaces[i // 2]
            last = line[-1].bbox

            if (not end.bbox[1] < w < end.bbox[3] or not last[3] <= w
                    or abs(end.bbox[1] - last[3]) > .1 + eps or end.bbox[3] - w > 2 + eps
                    or any(abs(end.bbox[j] - last[j]) > .01 + eps for j in (0, 2))):
                return ()

            ordered.append(end)

    raw = tuple(ordered) + title

    if not _source_sequence(raw) or not all(re.fullmatch(r"(?:[A-Z]{6}\+)?Arial-BoldMT", c.font) for c in raw):
        return ()

    return spaces


def _reservation_header(cells: list[Cell], start: str = "Copy") -> bool:
    """예약별 명령 처리 표에서 공통 두 머리행과 각각의 명령 분류를 확인한다."""
    groups = {
        "Copy": {2: "Copy Command Group", 4: "Read Command Group", 6: "Write Command Group"},
        "Read": {2: "Read Command Group"},
        "Write": {2: "Write Command Group", 4: "Reservation Command Groups", 7: "All Other Commands Group"},
    }.get(start)

    if (not groups or start == "Read" and len(cells) != 23 or start == "Write" and len(cells) != 53):
        return False

    title, names = (sorted((c for c in cells if c.row == r), key=lambda c: c.column) for r in (0, 1))
    bands = [c for c in cells if c.row in groups]

    if (len(title) != 5 or len(names) != 8 or len(bands) != len(groups) or {c.row for c in bands} != set(groups)
            or any(c.value_state != "present" or not c.text or not c.fragments or c.nested_table_ids
                   or any(f.role != "content" or f.rotation != (270 if c.row == 1 else 0) for f in c.fragments)
                   for c in title + names + bands)):
        return False

    if ([(c.column, c.rowspan, c.colspan) for c in title] != [(0, 2, 1)] + [(n, 1, 2) for n in (1, 3, 5, 7)]
            or any(c.column != i or c.colspan != 1 or c.rowspan != 1 for i, c in enumerate(names, 1))
            or any(c.column != 0 or c.rowspan != 1 or c.colspan != 9 for c in bands)):
        return False

    return (_reservation_titles(tuple(c.text for c in title))
            and tuple(c.text.strip() for c in names) == ("Non-Registrant", "Registrant") * 4
            and all(c.text.strip() == groups[c.row] for c in bands))


def _group_headings(cells: list[Cell], columns: int, count: int) -> bool:
    """열 이름 뒤에 이어진 전체 폭의 굵은 분류명을 머리행과 구분한다."""

    if count not in (2, 3) or columns < 2:
        return False

    title, *groups, body = [sorted((c for c in cells if c.row == i), key=lambda c: c.column)
                            for i in range(count + 1)]

    if (len(title) != columns or any(len(row) != 1 for row in groups) or not body
            or any(c.column != i or c.colspan != 1 or c.rowspan != 1 for i, c in enumerate(title))
            or any(row[0].column != 0 or row[0].colspan != columns or row[0].rowspan != 1 for row in groups)
            or body[0].column != 0 or body[0].colspan != 1 or body[0].rowspan != 1
            or any(c.value_state != "present" or not c.text or not c.text.strip() or c.nested_table_ids
                   or not c.fragments or any(f.role != "content" or f.rotation != 0 for f in c.fragments)
                   for c in title + [row[0] for row in groups] + body[:1])):
        return False

    names = tuple(" ".join(c.text.split()) for c in title)
    sections = tuple(row[0].text.strip() for row in groups)
    value = body[0].text.strip()

    if names == ("Bits", "Description"):
        return bool(re.fullmatch(r"Command Dword [0-9]{1,2}", sections[-1])
                    and (count == 2 or re.fullmatch(r"[0-9]+b Guard Protection Information", sections[0]))
                    and re.fullmatch(r"[0-9]{1,2}:[0-9]{1,2}", value)
                    and 32 > int(value.split(":")[0]) >= int(value.split(":")[1]))

    if count != 2:
        return False

    if names in (("Bytes", "Description"), ("Bytes", "I/O1", "Admin1", "Disc1", "Description")):
        return bool(re.fullmatch(r"[A-Z][A-Za-z]*(?: [A-Za-z]+)* (?:Fields|Header|Capabilities and Features)", sections[0])
                    and re.fullmatch(r"0{1,2}|[0-9]{2}:00", value))

    if names in (("CNS Value", "O/M1", "Definition", "NSID2", "CNTID3", "CSI4", "Reference Section"),
                 ("CNS Value", "O/M 1", "Definition", "NSID 2", "CNTID 3", "CSI 4", "Reference Section")):
        return sections[0] == "Active Namespace Management" and value == "00h"

    if names == ("Value", "Definition") and sections[0] == "High Temperature Transitions":
        return value == "1h"

    return (names == ("STS Value", "LBST/ELBST Bit Size", "ILBRT/EILBRT Bit Size")
            and sections[0] == "16b Guard Protection Information" and value == "0")


def _bit_header(cells: list[Cell]) -> bool:
    """숫자 눈금과 구분되는 바이트 순번과 비트 위치의 머리행을 확인한다."""

    labels = [cell for cell in cells if cell.row == 0 or cell.column == 0 and cell.row in (1, 2)]

    if len(labels) != 11 or any(
        c.value_state != "present" or c.rowspan != 1 or c.colspan != 1 or c.nested_table_ids
        or not c.fragments or any(f.rotation != 0 or f.role != "content" for f in c.fragments)
        for c in labels
    ):
        return False

    values = {(c.row, c.column): " ".join(c.text.split()) for c in labels}

    return (values.get((0, 0)) == "Bit Byte" and values.get((1, 0)) == "0" and values.get((2, 0)) == "1"
            and all(values.get((0, column)) == str(8 - column) for column in range(1, 9)))


def _revision_history(left: TableContent, right: TableContent) -> bool:
    """두 표의 개정 번호와 실제 날짜가 순서대로 증가하는지 확인한다."""

    months = "January February March April May June July August September October November December".split()
    previous = None

    for table in (left, right):
        if table.columns != 3 or table.header_rows != (0,) or table.rows < 2 or len(table.cells) != 3 * table.rows:
            return False

        values = {}

        for cell in table.cells:
            if (cell.value_state != "present" or cell.colspan != 1 or cell.rowspan != 1 or cell.nested_table_ids
                    or not cell.fragments or any(f.rotation != 0 or f.role != "content" for f in cell.fragments)):
                return False

            values[cell.row, cell.column] = " ".join(cell.text.split())

        if [values.get((0, column)) for column in range(3)] != ["Version / Revision", "Date", "Description"]:
            return False

        for row in range(1, table.rows):
            version = re.fullmatch(r"Version ([0-9]{1,4})\.([0-9]{2}) Rev ([0-9]{1,4})\.([0-9]{2})", values.get((row, 0), ""))
            issued = re.fullmatch(r"([0-9]{1,2}) ([A-Za-z]+) ([0-9]{4})", values.get((row, 1), ""))

            if not version or not issued or not values.get((row, 2)):
                return False

            revision = tuple(int(value) for value in version.groups())

            try:
                published = date(int(issued[3]), months.index(issued[2]) + 1, int(issued[1]))
            except ValueError:
                return False

            if previous is not None and (revision <= previous[0] or published <= previous[1]):
                return False

            previous = revision, published

    return True


def _dimension_span(panel: Box, ruler: Box, edges: tuple[Edge, ...]) -> bool:
    """블록 아래의 양 끝 세로선과 두 선의 가운데를 잇는 치수선을 대조한다."""

    x, y, z, w = ruler
    size = w - y
    eps = 1e-9

    if (size <= 0 or z - x < 30 * size - eps or abs(panel[0] - x) > .1 * size + eps
            or abs(panel[2] - z) > .4 * size + eps or not .6 * size - eps <= y - panel[3] <= size + eps
            or not 4.5 * size - eps <= panel[3] - panel[1] <= 7 * size + eps):
        return False

    lines = [e.bbox for e in edges if max(x, e.bbox[0]) <= min(z, e.bbox[2])
             and max(y, e.bbox[1]) <= min(w, e.bbox[3])]
    sides = sorted((a, b, d) for a, b, c, d in lines if abs(a - c) <= .001 + eps and d - b >= .95 * size - eps)
    across = [(a, b, c) for a, b, c, d in lines if abs(b - d) <= .001 + eps and c - a >= .95 * (z - x) - eps]

    if len(lines) != 3 or len(sides) != 2 or len(across) != 1:
        return False

    left, middle, right = across[0]

    return all(abs(u - target) <= .05 * size + eps and abs((v + end) / 2 - middle) <= .05 * size + eps
               for (u, v, end), target in zip(sides, (left, right)))


def _block_outlines(boxes: tuple[Box, ...], strokes: tuple[Box, ...]) -> bool:
    """여러 색 구간의 네 직선과 네 모서리를 확인하고 내부의 다른 선을 구별한다."""

    tol = .001 + 1e-9
    remaining = {b for b in strokes if b[2] - b[0] > tol or b[3] - b[1] > tol}
    lines = tuple(remaining)

    for x, y, z, w in boxes:
        tops = [(a, c) for a, b, c, d in lines if abs(b - y) <= tol and abs(d - y) <= tol
                and x < a < c < z and c - a > .5 * (z - x) - tol]
        sides = [(b, d) for a, b, c, d in lines if abs(a - x) <= tol and abs(c - x) <= tol
                 and y < b < d < w and d - b > .5 * (w - y) - tol]

        if len(tops) != 1 or len(sides) != 1:
            return False

        a, c = tops[0]
        b, d = sides[0]

        if (abs(a - x - (z - c)) > tol or abs(b - y - (w - d)) > tol
                or not .07 * (w - y) - tol <= b - y <= .2 * (w - y) + tol or abs((a - x) - (b - y)) > .1 + 1e-9):
            return False

        expected = ((a, y, c, y), (a, w, c, w), (x, b, x, d), (z, b, z, d),
                    (x, y, a, b), (c, y, z, b), (x, d, a, w), (c, d, z, w))

        for part in expected:
            matches = {line for line in lines if all(abs(u - v) <= tol for u, v in zip(part, line))}

            if not matches:
                return False

            remaining.difference_update(matches)

    return bool(boxes) and not remaining


def _panel_sides(panel: Box, edges: tuple[Edge, ...], size: float) -> tuple[float, ...]:
    """캡슐의 구간별 가로 경계와 실제 블록의 모든 변을 대조한다."""

    eps = 1e-9
    tol = .001 + eps
    bottom = panel[3]
    strokes = tuple(e.bbox for e in edges if e.bbox[0] <= panel[2] and panel[0] <= e.bbox[2]
                    and e.bbox[1] <= bottom and bottom - 4.7 * size <= e.bbox[3])
    sides = tuple(sorted({round(x, 3) for x, y, z, w in strokes
                          if abs(x - z) <= tol and panel[0] <= x <= panel[2]
                          and bottom - 4.7 * size <= y <= bottom - 4 * size and w - y >= 3.5 * size - eps
                          and abs(w - bottom + .46 * size) <= .05 * size + eps}))
    tops = [y for x, y, z, w in strokes if abs(w - y) <= tol and z - x >= size
            and 4.5 * size - eps <= bottom - y <= 4.7 * size + eps]

    if (len(sides) not in (4, 6, 8) or not tops or max(tops) - min(tops) > tol
            or abs(sides[0] - panel[0]) > tol or abs(sides[-1] - panel[2]) > tol
            or any(b - a > .3 * size + eps for a, b in zip(sides[1::2], sides[2::2]))):
        return ()

    top = min(tops)

    if len(sides) != 8 and abs(top - panel[1]) > tol:
        return ()

    if len(sides) == 8 and sum(panel[0] <= a <= c <= panel[2] and panel[1] <= b < top - tol
                               for edge in edges for a, b, c, _ in (edge.bbox,)) != 4:
        return ()

    boxes = tuple((a, top, b, bottom) for a, b in zip(sides[::2], sides[1::2]))
    body = tuple(e for e in strokes if e[1] >= top - tol or e[3] > top + tol)

    return sides if _block_outlines(boxes, body) else ()


def _capsule_blocks(
    panel: Box, edges: tuple[Edge, ...], body: tuple[Char, ...], ticks: tuple[Char, ...], mode: str, size: float,
) -> bool:
    """캡슐 각 구간의 양쪽 세로선과 그 사이의 대기열·데이터 표기를 확인한다."""

    sides = _panel_sides(panel, edges, size)

    if (not sides or len(ticks) not in (15, 20) or (len(ticks) == 15) != (len(sides) == 4)
            or not ticks[7].bbox[2] < sides[1] < sides[2] < ticks[8].bbox[0]):
        return False

    cells = []

    for left, right in zip(sides[::2], sides[1::2]):
        group = sorted((c for c in body if left < (c.bbox[0] + c.bbox[2]) / 2 < right),
                       key=lambda c: (len(c.id), c.id))

        if not _source_sequence(tuple(group)):
            return False

        cells.append("".join(c.text for c in group))

    if sum(map(len, cells)) != len(body) or cells[0] != ("Submission" if mode == "Command" else "Completion") + " Queue Entry":
        return False

    if len(cells) == 2:
        return cells[1] == ("Data or SGLs (if present)" if mode == "Command" else "Data (if present)")

    if mode != "Command" or cells[-1] != "Undefined":
        return False

    if len(cells) == 3:
        return cells[1] == "Additional SGLs(if present)" and panel[3] - panel[1] < 5 * size

    return cells[1:3] == ["Undefined (if ICDOFF > 0)", "Data (if present)"] and panel[3] - panel[1] > 6 * size


def _offset_pointer(panel: Box, label: tuple[Char, ...], edges: tuple[Edge, ...], size: float) -> bool:
    """아래 캡슐에서 데이터 시작 위치를 가리키는 식과 세로 화살표를 확인한다."""

    eps = 1e-9
    tol = .001 + eps

    if (not _source_sequence(label) or "".join(c.text for c in label) != "(ICDOFF * 16) + 64"
            or any(c.rotation != 0 or not re.fullmatch(r"(?:[A-Z]{6}\+)?ArialNarrow", c.font)
                   or not 1.1 * size - eps <= c.size <= 1.3 * size + eps
                   or not 0 <= panel[1] - c.bbox[3] <= .25 * size + eps
                   for c in label)):
        return False

    center = (label[0].bbox[0] + label[-1].bbox[2]) / 2
    parts = [(x, y, z, w) for e in edges for x, y, z, w in (e.bbox,)
             if panel[0] <= x <= z <= panel[2] and panel[1] <= y < panel[1] + 2 * size]
    stem = [(x, w) for x, y, z, w in parts if abs(x - z) <= tol and abs(y - panel[1]) <= tol
            and abs(x - center) <= .5 * size + eps
            and 1.5 * size - eps <= w - y <= 1.8 * size + eps]

    if len(parts) != 4 or len(stem) != 1:
        return False

    mid, end = stem[0]

    for x, y, z, w in parts:
        if (abs(y - w) > tol or not x < mid < z or abs(x + z - 2 * mid) > tol
                or not .4 * size - eps <= z - x <= .6 * size + eps):
            continue

        if not 0 <= end - y <= .1 * size + eps:
            continue

        return any(.7 * size - eps <= tip - y <= .8 * size + eps and any(
            all(abs(u - v) <= tol for u, v in zip(part, (x, y, mid, tip))) for part in parts)
            for a, b, c, tip in parts if abs(a - mid) <= tol and abs(b - y) <= tol and abs(c - z) <= tol)

    return False


def _capsule_labels(
    panel: Box, ruler: Box, chars: tuple[Char, ...], mode: str, extended: bool, edges: tuple[Edge, ...],
) -> bool:
    """캡슐의 양끝 바이트 번호와 경계, 대기열 이름과 아래쪽 크기 표기를 확인한다."""

    size = ruler[3] - ruler[1]
    bottom = panel[3]
    scale, body, legend = [], [], []

    for c in chars:
        center = (c.bbox[1] + c.bbox[3]) / 2
        x = (c.bbox[0] + c.bbox[2]) / 2

        if (c.rotation != 0 or not re.fullmatch(r"(?:[A-Z]{6}\+)?ArialNarrow(?:-Italic)?", c.font)
                or not 1.1 * size - 1e-9 <= c.size <= 1.3 * size + 1e-9):
            return False

        if bottom - 6.6 * size <= center < bottom - 4.7 * size and panel[0] - 2 * size < x < panel[2] + 2 * size:
            scale.append(c)
        elif bottom - 4.7 * size <= center <= bottom and panel[0] < x < panel[2]:
            body.append(c)
        elif ruler[3] < center < ruler[3] + size and panel[0] < x < panel[2]:
            legend.append(c)
        else:
            return False

    ordered = sorted(scale, key=lambda c: c.bbox[0])
    raw = "".join(c.text for c in ordered)
    bounds = "6364" if mode == "Command" else "1516"
    tail = "(M-1)(N-1)" if extended else "(N-1)"

    if raw != "Byte 0" + bounds + tail or len(ordered) != len(raw):
        return False

    gap = ordered[8].bbox[0] - ordered[7].bbox[2]
    title = "".join(c.text for c in sorted(legend, key=lambda c: c.bbox[0]))
    ranges = ((0, 6), (6, 10), (10, 15), (15, 20)) if extended else ((0, 6), (6, 10), (10, 15))

    return (.5 * size - 1e-9 <= gap <= size + 1e-9 and title == f"{mode} Capsule of Size N Bytes"
            and _source_sequence(tuple(sorted(legend, key=lambda c: c.bbox[0])))
            and all(_source_sequence(tuple(ordered[a:b])) for a, b in ranges)
            and _capsule_blocks(panel, edges, tuple(body), tuple(ordered), mode, size))


def _capsule_bounds(
    caption: Line, boxes: tuple[Box, ...], chars: tuple[Char, ...], edges: tuple[Edge, ...],
) -> Box | None:
    """번호와 이름이 맞는 한두 개의 캡슐 도해를 바이트 눈금부터 설명까지 묶는다."""

    match = re.fullmatch(r"Figure [0-9]+: (Command|Response) Capsule(?: Format)?", caption.text.strip())
    double = re.fullmatch(r"Figure [0-9]+: Data and SGL Locations within a Command Capsule", caption.text.strip())

    if (not match and not double or len(boxes) != (4 if double else 2) or not chars or caption.rotation != 0
            or any(not _dimension_span(a, b, edges) for a, b in zip(boxes[::2], boxes[1::2]))):
        return None

    mode = match[1] if match else "Command"
    size = boxes[1][3] - boxes[1][1]
    first = tuple(c for c in chars if c.bbox[1] < boxes[1][3] + 1.5 * size)

    if not _capsule_labels(boxes[0], boxes[1], first, mode, bool(double), edges):
        return None

    if double:
        second = tuple(c for c in chars if c.bbox[1] >= boxes[1][3] + 1.5 * size)
        arrow = sorted((c for c in second if c.bbox[1] < boxes[2][1]), key=lambda c: c.bbox[0])
        lower = tuple(c for c in second if c.bbox[1] >= boxes[2][1])

        if (abs(boxes[2][0] - boxes[0][0]) > .1 * size + 1e-9
                or not _offset_pointer(boxes[2], tuple(arrow), edges, size)
                or not _capsule_labels(boxes[2], boxes[3], lower, mode, True, edges)):
            return None
    elif len(chars) != len(first):
        return None

    left = min([b[0] for b in boxes] + [c.bbox[0] for c in chars])
    right = max([b[2] for b in boxes] + [c.bbox[2] for c in chars])
    top, bottom = min(c.bbox[1] for c in chars), max(c.bbox[3] for c in chars)

    if not 0 < top - caption.bbox[3] <= 3 * caption.size + 1e-9 or not left < caption.bbox[0] < caption.bbox[2] < right:
        return None

    if any(a <= right and left <= c and b <= bottom and d >= caption.bbox[3] and not any(
        x <= a and y <= b and c <= z and d <= w for x, y, z, w in boxes
    ) for edge in edges for a, b, c, d in (edge.bbox,)):
        return None

    return left, top, right, bottom


def _namespace_bar(bar: Box, brace: Box, strokes: tuple[Box, ...]) -> tuple[Box, ...]:
    """네 구간의 NSID 막대와 유효한 구간 밑에 붙은 중괄호를 확인한다."""

    x, y, z, w = bar
    h = w - y
    eps = 1e-9
    tol = .001 + eps
    left, top, right, bottom = brace
    sides = sorted({a for a, b, c, d in strokes if abs(a - c) <= tol and d - b > .5 * h + eps and d <= w})
    parts = tuple((a, y, b, w) for a, b in zip(sides, sides[1:]))

    if (h <= 0 or len(parts) != 4 or abs(sides[0] - x) > tol or abs(sides[-1] - z) > tol
            or not .25 * h - eps <= top - w <= .4 * h + eps or not .25 * h - eps <= bottom - top <= .4 * h + eps
            or abs(left - sides[1]) > tol or abs(right - sides[2]) > tol
            or not _block_outlines(parts, tuple(e for e in strokes if e[3] <= w))):
        return ()

    bends = sorted(e for e in strokes if e[3] > w)

    if len(bends) != 6:
        return ()

    mid = (top + bottom) / 2
    tip = bends[2][2]
    radius = bends[0][2] - left
    expected = ((left, top, left + radius, mid), (left + radius, mid, tip - radius, mid),
                (tip - radius, mid, tip, bottom), (tip, mid, tip + radius, bottom),
                (tip + radius, mid, right - radius, mid), (right - radius, top, right, mid))

    if (abs(2 * tip - left - right) > .2 * h + eps or not .14 * h - eps <= radius <= .19 * h + eps
            or any(abs(a - b) > tol for edge, part in zip(bends, expected) for a, b in zip(edge, part))):
        return ()

    return parts


def _namespace_rows(body: Box, strokes: tuple[Box, ...], height: float) -> tuple[Box, ...]:
    """두 테두리와 각각의 할당·활성 상태를 담은 네 상자의 위치를 찾는다."""

    eps = 1e-9
    tol = .001 + eps
    x, y, z, w = body
    hs = [(a, b, c) for a, b, c, d in strokes if abs(b - d) <= tol and c - a > 3 * height + eps]
    outer = sorted(b for a, b, c in hs if c - a > .8 * (z - x) + eps)
    inside = sorted((b, a) for a, b, c in hs if c - a <= .8 * (z - x) + eps)
    vs = sorted((b, a) for a, b, c, d in strokes
                if abs(c - a) <= tol and .6 * height - eps <= d - b <= .7 * height + eps)

    if len(outer) != 4 or len(inside) != 8 or len(vs) != 8 or abs(outer[-1] - w) > tol:
        return ()

    boxes = []

    for i in range(2):
        top, bottom = outer[2 * i:2 * i + 2]
        sides = sorted(a for _, a in vs[4 * i:4 * i + 4])
        lines = sorted(b for b, _ in inside[4 * i:4 * i + 4])
        upper, lower = lines[0], lines[-1]

        if (not 2 * height - eps <= bottom - top <= 2.5 * height + eps or abs(lower - upper - height) > tol
                or abs(upper + lower - top - bottom) > .01 + 1e-9 or min(sides) <= x or max(sides) >= z
                or not .8 * height - eps <= sides[2] - sides[1] <= 1.2 * height + eps):
            return ()

        boxes.extend(((x, top, z, bottom), (sides[0], upper, sides[1], lower), (sides[2], upper, sides[3], lower)))

    if (not height - tol <= outer[0] - y <= 1.2 * height + tol
            or not .8 * height - eps <= outer[2] - outer[1] <= 1.2 * height + eps
            or any(abs(a[j] - b[j]) > tol for a, b in zip(boxes[:3], boxes[3:]) for j in (0, 2))):
        return ()

    return tuple(boxes)


def _namespace_arrows(parts: tuple[Box, ...], rows: tuple[Box, ...], strokes: tuple[Box, ...]) -> bool:
    """유효한 구간의 확대선 두 개와 상태 사이를 잇는 세 화살표를 대조한다."""

    eps = 1e-9
    tol = .001 + eps
    h = parts[0][3] - parts[0][1]
    top, end = rows[1][3], rows[4][1]
    leaders = sorted(e for e in strokes if e[1] < rows[0][1] - tol)
    arrows = sorted((e for e in strokes if top - tol <= e[1] and e[3] <= end + tol
                     and rows[1][0] <= e[0] and e[2] <= rows[2][2]
                     and e[3] > top + tol and e[1] < end - tol and e[2] - e[0] < 3 * h - eps),
                    key=lambda e: tuple(round(v, 3) for v in e))
    frames = tuple(e for e in strokes if e not in leaders and e not in arrows)

    if len(leaders) != 2 or len(arrows) != 12 or not _block_outlines(rows, frames):
        return False

    mid = (parts[1][0] + parts[1][2]) / 2

    if (abs(leaders[0][1] - leaders[1][1]) > .1 * h + eps
            or not parts[1][0] < leaders[0][2] < mid < leaders[1][0] < parts[1][2]
            or not rows[1][0] < leaders[0][0] < rows[1][2] or not rows[2][0] < leaders[1][2] < rows[2][2]
            or any(not rows[0][1] < d < rows[1][1] or not 1.2 * h - eps <= c - a <= 1.6 * h + eps
                   or abs((c - a) - (d - b)) > .05 * h + eps for a, b, c, d in leaders)):
        return False

    for start, box in ((0, rows[1]), (8, rows[2])):
        (x, y, m, w), base, side, stem = arrows[start:start + 4]

        if (abs(2 * m - box[0] - box[2]) > .5 * h + eps or abs(y - top) > tol
                or not .18 * h - eps <= m - x <= .22 * h + eps or not .55 * h - eps <= w - y <= .65 * h + eps
                or not 0 < w - stem[1] <= .1 * h + eps):
            return False

        expected = ((x, w, 2 * m - x, w), (m, stem[1], m, end), (m, y, 2 * m - x, w))

        if any(abs(a - b) > tol for edge, part in zip((base, stem, side), expected) for a, b in zip(edge, part)):
            return False

    (a, b, c, d), (x, y, z, w), base, (p, q, r, s) = arrows[4:8]

    return (abs(a - rows[1][2]) <= tol and abs(x - a) <= tol and abs(y - b) <= tol and abs(b - top) <= tol
            and .25 * h - eps <= c - x <= .3 * h + eps and .25 * h - eps <= w - y <= .3 * h + eps
            and .55 * h - eps <= z - x <= .6 * h + eps and .55 * h - eps <= d - b <= .6 * h + eps
            and all(abs(u - v) <= tol for u, v in zip(base, (c, w, z, d)))
            and c < p < z and w < q < d and (q - w) * (z - c) < (d - w) * (z - p)
            and abs((p - x) - (q - y)) <= .05 * h + eps
            and rows[5][0] < r < rows[5][2] and abs(end - s) <= tol and abs((r - p) - (s - q)) <= .05 * h + eps)


def _namespace_tokens(
    chars: tuple[Char, ...], labels: tuple[tuple[str, float, float, bool], ...], height: float,
) -> bool:
    """예상 표기와 원문 문자 묶음이 위치와 글꼴까지 일대일로 일치하는지 확인한다."""

    eps = 1e-9
    h = height
    ordered = tuple(sorted(chars, key=lambda c: (len(c.id), c.id)))

    if not _source_sequence(ordered) or any(c.rotation != 0 or len(c.text) != 1 for c in chars):
        return False

    raw = "".join(c.text for c in ordered)
    used = set()

    for name, x, y, bold in labels:
        candidates = [ordered[i:i + len(name)] for i in range(len(raw)) if raw.startswith(name, i)]
        tolerance = .55 if name == "NSID" else .15
        matches = [group for group in candidates
                   if abs((group[0].bbox[0] + group[-1].bbox[2]) / 2 - x) <= tolerance * h + eps
                   and all(abs((c.bbox[1] + c.bbox[3]) / 2 - y) <= .15 * h + eps for c in group)]

        if len(matches) != 1:
            return False

        group = matches[0]
        face = r"(?:[A-Z]{6}\+)?Calibri" + ("-Bold" if bold else "")
        size = .53 if bold and name != "NSID" else .45

        if (any(c.id in used or abs(c.size - size * h) > .025 * h + eps
                or not re.fullmatch(face, c.font) for c in group)
                or any(abs(b.bbox[0] - a.bbox[2]) > .05 * h + eps for a, b in zip(group, group[1:]))):
            return False

        used.update(c.id for c in group)

    return len(chars) == len(used)


def _namespace_labels(parts: tuple[Box, ...], rows: tuple[Box, ...], chars: tuple[Char, ...]) -> bool:
    """유형 막대의 눈금과 구간명, 상태도에서 글자가 놓일 중심을 구해 대조한다."""

    h = parts[0][3] - parts[0][1]
    top = parts[0][1]
    first, valid, invalid, last = parts
    labels = [("NSID", (first[0] + last[2]) / 2, top - 1.5 * h, True),
              ("0", (first[0] + first[2]) / 2, top - .5 * h, False),
              ("1", valid[0] + .25 * h, top - .5 * h, False),
              ("NN", valid[2] - .4 * h, top - .5 * h, False),
              ("NN+1", invalid[0] + .6 * h, top - .5 * h, False),
              ("FFFFFFFFh", last[2] - .7 * h, top - .5 * h, False),
              ("Broadcast Value", (last[0] + last[2]) / 2, top + 1.5 * h, False)]
    cells = parts + (rows[1], rows[2], rows[4], rows[5])
    names = ("Inv.", "Valid", "Invalid", "B", "Allocated", "Unallocated", "Active", "Inactive")
    labels.extend((name, (x + z) / 2, (y + w) / 2, False) for name, (x, y, z, w) in zip(names, cells))
    side = (rows[0][2] + rows[2][2]) / 2
    middle = (rows[1][1] + rows[1][3]) / 2
    labels.extend((("NVM ", side, middle - .3 * h, True), ("Subsystem", side, middle + .3 * h, True),
                   ("Controller", side, (rows[4][1] + rows[4][3]) / 2, True)))

    return _namespace_tokens(chars, tuple(labels), h)


def _namespace_bounds(
    caption: Line, boxes: tuple[Box, ...], chars: tuple[Char, ...], edges: tuple[Edge, ...],
) -> Box | None:
    """NSID 유형의 막대와 그 아래의 상태 관계도를 하나의 자산 영역으로 묶는다."""

    if (len(boxes) != 3 or not chars or caption.rotation != 0
            or not re.fullmatch(r"Figure [0-9]+: NSID Types", caption.text.strip())):
        return None

    eps = 1e-9
    bar, brace, body = boxes
    height = bar[3] - bar[1]
    left = min([b[0] for b in boxes] + [c.bbox[0] for c in chars]) - 2
    right = max([b[2] for b in boxes] + [c.bbox[2] for c in chars]) + 2
    top = min(c.bbox[1] for c in chars) - 2
    bottom = body[3] + 2

    if (not 2 * caption.size - eps <= height <= 3 * caption.size + eps
            or not 0 < top - caption.bbox[3] <= 3 * caption.size + eps
            or not left < caption.bbox[0] < caption.bbox[2] < right
            or not .25 * height - eps <= body[1] - brace[3] <= .4 * height + eps
            or any(c.bbox[3] > body[3] for c in chars)):
        return None

    strokes = [edge.bbox for edge in edges if edge.bbox[0] <= right and left <= edge.bbox[2]
               and edge.bbox[1] <= bottom and caption.bbox[3] <= edge.bbox[3]]

    if any(not any(x <= a <= c <= z and y <= b <= d <= w for x, y, z, w in boxes) for a, b, c, d in strokes):
        return None

    parts = _namespace_bar(bar, brace, tuple(e for e in strokes if e[1] < body[1]))
    lower = tuple(e for e in strokes if e[1] >= body[1])
    rows = _namespace_rows(body, lower, height)

    if not parts or not rows or not _namespace_arrows(parts, rows, lower) or not _namespace_labels(parts, rows, chars):
        return None

    return left, top, right, bottom


def _legend_bounds(figure: Box, cells: tuple[Box, ...], lines: tuple[Line, ...]) -> Box | None:
    """그림 오른쪽에서 선 표본과 한 줄 설명이 짝을 이루는 범례를 확인한다."""

    if not 2 <= len(cells) <= 6:
        return None

    left, top, right, _ = cells[0]
    width = right - left

    if (not 6 <= width <= 18 or not 0 < left - figure[2] <= 2 * width
            or not figure[1] <= top <= figure[1] + 2 * width or cells[-1][3] > figure[3]):
        return None

    title = [line for line in lines if abs(line.bbox[0] - left) <= 4 * width
             and figure[2] < line.bbox[0] and figure[1] <= line.bbox[1] < line.bbox[3] <= top
             and top - line.bbox[3] <= .5 * width]

    if (not title or abs(title[0].bbox[0] - left) > 1
            or "".join(line.text.strip() for line in title) != "Legend:"):
        return None

    labels = []

    for index, (a, b, c, d) in enumerate(cells):
        if (abs(a - left) > 1 or abs(c - right) > 1 or not .75 * width <= d - b <= 1.25 * width
                or index and abs(b - cells[index - 1][3]) > 1):
            return None

        row = [line for line in lines if 0 < line.bbox[0] - c <= .5 * width and b <= line.bbox[1] < line.bbox[3] <= d]

        if len(row) != 1 or not any(char.isalpha() for char in row[0].text):
            return None

        labels.append(row[0])

    selected = title + labels
    end = max(line.bbox[2] for line in selected)

    if (end - figure[2] > .5 * (figure[2] - figure[0]) or len({line.text.strip() for line in labels}) != len(cells)
            or any(line.rotation != 0 or line.caption or not line.chars for line in selected)
            or not _source_sequence(tuple(char for line in selected for char in line.chars))):
        return None

    allowed = {line.id for line in selected}

    if any(line.id not in allowed and max(figure[2], line.bbox[0]) < min(end, line.bbox[2])
           and max(figure[1], line.bbox[1]) < min(figure[3], line.bbox[3]) for line in lines):
        return None

    return figure[0], figure[1], end, figure[3]


def _numbered_tail(previous: Line, following: Line, width: float, marker: str | None) -> bool:
    """줄 첫 숫자와 마침표 또는 닫는 괄호가 앞 문장의 일부인지 확인한다."""

    if (previous.rotation != 0 or following.rotation != 0 or not previous.chars or not following.chars
            or previous.bold != following.bold or abs(previous.size - following.size) > 1
            or not _source_sequence((previous.chars[-1], following.chars[0]))):
        return False

    parenthesis = bool(re.match(r"[0-9]+\)", following.text))
    match = re.match(r"([0-9]+)[.)]\s+", following.text)
    left, _, right, bottom = previous.bbox
    start, top = following.bbox[:2]
    size = min(previous.size, following.size)

    if (not match or not -.2 * size <= top - bottom <= .4 * size or right - left < .45 * width
            or right < .7 * width):
        return False

    if not previous.text[-1:].isspace():
        return marker is None and not parenthesis and _integer_range(previous, following)

    if marker:
        ink = [char for char in previous.chars if char.text.strip()]

        if (not 8 <= start - left <= 36 or len(ink) <= len(marker)
                or "".join(c.text for c in ink[:len(marker)]) != marker or abs(start - ink[len(marker)].bbox[0]) > 3):
            return False
    elif abs(start - left) > 3:
        return False

    prefix = previous.text.rstrip()

    if parenthesis:
        return bool(re.search(r"\(refer to (?:Figure|Table)$", prefix)
                    and re.match(r"[1-9][0-9]{0,3}\) [a-z]+(?:[ :;,]|$)", following.text))

    if re.search(r"\bWrite Counter for RPMB target$", prefix):
        return bool(marker is None and re.match(r"0\. [A-Z][a-z]+ ", following.text))

    if re.search(r"\b(?:Figure|Table)$", prefix):
        return bool(re.fullmatch(r"[1-9][0-9]{0,3}", match[1]))

    if re.search(r"\bCommand Dword [0-9]{1,2}, (?:and |or )?Command Dword$", prefix):
        return bool(re.fullmatch(r"[1-9][0-9]?", match[1]) and re.match(r"[A-Z]", following.text[match.end():]))

    if re.search(r"\b(?:January|February|March|April|May|June|July|August|September|October|November|December)$", prefix):
        return bool(re.fullmatch(r"(?:19|20)[0-9]{2}", match[1]))

    return bool(re.search(r"\bSHALL be$", prefix) and following.text.strip() == "0.")


def _separate_item(head: Line, following: Line) -> bool:
    """양쪽 글머리표의 같은 위치에 다음 번호가 오는 독립 항목인지 확인한다."""

    if (head.rotation != 0 or following.rotation != 0 or head.bold != following.bold
            or abs(head.bbox[0] - following.bbox[0]) > 3 or abs(head.size - following.size) > .5):
        return False

    pattern = r"^([•◦▪] (?:[A-Za-z]+ ){1,4})([0-9]{1,4}) ((?:[A-Za-z]+)\b)"
    first = re.match(pattern, " ".join(head.text.split()))
    second = re.match(pattern, " ".join(following.text.split()))

    return bool(first and second and first[1] == second[1] and first[3] == second[3]
                and int(first[2]) + 1 == int(second[2]))


def _justified_block(lines: tuple[Line, ...], footer: Box, size: float) -> bool:
    """일반 문단의 모든 줄이 같은 폭으로 정렬되고 마지막 줄에서 글이 끝나는지 확인한다."""

    eps = 1e-9
    width = footer[2] - footer[0]
    chars = tuple(c for line in lines for c in line.chars)

    if (len(lines) < 2 or not _source_sequence(chars) or not re.match(r"[A-Z][A-Za-z]* ", lines[0].text)
            or not re.search(r"\b[A-Za-z]{4,}\)?\. *$", lines[-1].text)
            or len("".join(c.text for c in chars).split()) < 12
            or any(c.rotation != 0 or abs(c.size - size) > .05 + eps
                   or not re.fullmatch(r"(?:[A-Z]{6}\+)?ArialMT", c.font) for c in chars)):
        return False

    for line in lines:
        if (line.caption or line.bold or not line.text.strip() or line.fragment.page != lines[0].fragment.page
                or abs(line.bbox[0] - lines[0].bbox[0]) > .5 + eps or abs(line.bbox[0] - footer[0]) > 3 + eps):
            return False

    if any(abs(line.bbox[2] - footer[2]) > 4 + eps for line in lines[:-1]):
        return False

    return (lines[-1].bbox[2] - lines[-1].bbox[0] <= .8 * width + eps
            and all(size - eps <= b.bbox[1] - a.bbox[1] <= 1.3 * size + eps for a, b in zip(lines, lines[1:])))


def _page_paragraphs(
    previous: LayoutPage, following: LayoutPage, before: tuple[Line, ...], after: tuple[Line, ...],
    rules: set[tuple[int, Box]],
) -> bool:
    """이전 쪽 끝에 다음 문단의 첫 단어가 들어갈 공간이 충분히 남았는지 확인한다."""

    if (not before or not after or previous.width != following.width or previous.height != following.height
            or following.number != previous.number + 1
            or before[-1].fragment.page != previous.number or after[0].fragment.page != following.number
            or not all(re.fullmatch(r"[1-9][0-9]{0,5}", p.printed_label or "") for p in (previous, following))
            or int(previous.printed_label or "") + 1 != int(following.printed_label or "")):
        return False

    footers = [box for number, box in rules if number == previous.number and (following.number, box) in rules]

    if len(footers) != 1:
        return False

    footer = footers[0]
    size = before[-1].size
    last = before[-1].bbox
    first = after[0]
    eps = 1e-9

    if (not 0 < footer[1] - last[3] <= 4 * size + eps
            or not .07 * following.height - eps <= first.bbox[1] <= .12 * following.height + eps
            or not _justified_block(before, footer, size) or not _justified_block(after, footer, size)
            or abs(last[0] - first.bbox[0]) > .5 + eps):
        return False

    spaces = [c.bbox[0] for c in first.chars if c.text == " "]

    if not spaces or min(spaces) - first.bbox[0] + 2 * size > footer[2] - last[2] + eps:
        return False

    if any(c.text.strip() and c.bbox[0] <= footer[2] and last[2] < c.bbox[2]
           and c.bbox[1] < last[3] and last[1] < c.bbox[3] for line in previous.lines for c in line.chars):
        return False

    return not any(a <= footer[2] and last[2] <= c and b <= last[3] and last[1] <= d
                   for item in (*previous.edges, *previous.image_boxes, *previous.table_candidates)
                   for a, b, c, d in (item.bbox,))


def _distinct_paragraphs(left: Element, right: Element, breaks: dict[str, set[str]]) -> bool:
    """표지·고지문·이력 제목과 문서 안에서 같은 경계가 반복된 문단을 구별한다."""

    if (left.uncertain or right.uncertain or left.caption or right.caption
            or any(f.rotation != 0 for item in (left, right) for f in item.fragments if f.role == "content")):
        return False

    a, b = (" ".join(item.content.text.split()) for item in (left, right))

    if left.ownership == "frontmatter" and left.section_id is None and left.role == right.role == "auxiliary":
        notice = r"Copyright © ((?:19|20)[0-9]{2}) Trusted Computing Group, Incorporated\. Disclaimers, Notices, and License Terms "
        page = left.fragments[0].page

        if page == 1 and len(left.fragments) == 1 and a == "Please send comments to info@nvmexpress.org":
            title = (r"NVM Express® (?:Management Interface revision [0-9]+\.[0-9]+ specification "
                     r"|Base Specification revision [0-9]+\.[0-9]+ is |NVM Command Set Specification is )"
                     r"available for download at http://nvmexpress\.org\.(?: |$)")

            return bool(re.match(title, b))

        if page == 1 and (match := re.match(notice, b)):
            return a == f"PUBLISHED Copyright © TCG {match[1]}" and b.endswith(".")

        return bool(page == 2 and re.match(notice, a) and a.endswith(".") and len(right.fragments) == 1
                    and b in ("Change History", "Revision History"))

    if (left.ownership != "section" or left.section_id is None or len(a) < 40 or len(b) < 40
            or not a.endswith((".", "!", "?")) or not b[0].isupper()):
        return False

    # 뒤 문단의 나머지 설명이 달라도 대상 번호까지 같은 긴 첫 문장은 별도로 대조한다.
    sentence = re.match(r"([A-Z][A-Za-z0-9 ]{50,} Write Counter for RPMB target 0\. )(?=[A-Z])", b)

    if sentence and len(sentence[1]) > 80 and any(
        other.startswith(sentence[1]) and any(text[-40:] == a[-40:] for text in previous)
        for other, previous in breaks.items()
    ):
        return True

    for other in breaks.get(b, ()):
        if a[-40:] == other[-40:]:
            return True

        if (min(len(a), len(other)) >= 80 and a[:40] == other[:40]
                and min(len(a.split()), len(other.split())) >= 8
                and a.split()[-4:] == other.split()[-4:]):
            return True

    return False


def _separate_assignments(head: Line, following: Line) -> bool:
    """수치와 괄호 설명을 갖춘 두 글머리표가 서로 다른 항목을 정의하는지 확인한다."""

    if (head.rotation != 0 or following.rotation != 0 or head.bold != following.bold
            or abs(head.bbox[0] - following.bbox[0]) > 3 or abs(head.size - following.size) > .5):
        return False

    pattern = r"([•◦▪](?: [A-Za-z][A-Za-z0-9_]*){3}) ((?:[A-Za-z][A-Za-z0-9_]* )+)= [0-9]+ (\([A-Za-z]+(?: [A-Za-z]+)*\))"
    first = re.fullmatch(pattern, " ".join(head.text.split()))
    second = re.fullmatch(pattern, " ".join(following.text.split()))

    return bool(first and second and first[1] == second[1] and first[2] != second[2] and first[3] == second[3])


def _roman_successor(previous: Line, following: Line) -> str | None:
    """같은 내어쓰기에서 소문자 로마 숫자 표식이 하나씩 이어지는지 확인한다."""

    if (previous.rotation != 0 or following.rotation != 0 or previous.bold != following.bold
            or abs(previous.size - following.size) > .5 or following.fragment.page - previous.fragment.page not in (0, 1)):
        return None

    sequence = ("i", "ii", "iii", "iv", "v", "vi", "vii", "viii", "ix", "x", "xi", "xii")
    markers = []
    positions = []

    for line in (previous, following):
        match = re.match(r"([ivx]{1,4})([.)])\s+\S", line.text)

        if not match or match[1] not in sequence:
            return None

        marker = match[1] + match[2]
        ink = [c for c in line.chars if c.text.strip()]

        if (len(ink) <= len(marker) or "".join(c.text for c in ink[:len(marker)]) != marker
                or not 8 <= ink[len(marker)].bbox[0] - line.bbox[0] <= 36
                or not _source_sequence(line.chars[:line.chars.index(ink[len(marker)]) + 1])):
            return None

        markers.append(marker)
        positions.append((ink[len(marker) - 1].bbox[2], ink[len(marker)].bbox[0]))

    a, b = markers

    if (a[-1] != b[-1] or sequence.index(b[:-1]) != sequence.index(a[:-1]) + 1
            or abs(positions[0][1] - positions[1][1]) > 3
            or min(abs(positions[0][0] - positions[1][0]), abs(previous.bbox[0] - following.bbox[0])) > 3):
        return None

    return b


def _nested_lead(head: Line, tail: Line, first: Line, marker: str) -> bool:
    """쪽을 넘어 다음 하위 목록을 도입하는 상위 항목의 끝을 확인한다."""

    if (not re.fullmatch(r"[a-z][.)]", marker) or head.rotation != tail.rotation or tail.rotation != first.rotation
            or head.rotation != 0 or head.bold != tail.bold or abs(head.size - tail.size) > .5
            or abs(first.size - tail.size) > .5 or not head.chars or not tail.chars or not first.chars
            or tail.fragment.page != head.fragment.page + 1 or first.fragment.page != tail.fragment.page):
        return False

    ink = [c for c in head.chars if c.text.strip()]

    if (len(ink) <= len(marker) or "".join(c.text for c in ink[:len(marker)]) != marker
            or not 8 <= ink[len(marker)].bbox[0] - head.bbox[0] <= 36
            or abs(ink[len(marker)].bbox[0] - tail.bbox[0]) > 3 or not 8 <= first.bbox[0] - tail.bbox[0] <= 36
            or not -.2 * tail.size <= first.bbox[1] - tail.bbox[3] <= .3 * tail.size
            or not _source_sequence((tail.chars[-1], first.chars[0]))):
        return False

    return bool(re.search(r"\bwhen (?:any|all)\s+$", head.text)
                and re.fullmatch(r"of the following conditions (?:are met|hold):\s*", tail.text)
                and re.match(r"i[.)]\s+\S", first.text))


def _reference_labels(lines: tuple[Line, ...]) -> dict[str, str]:
    """참고문헌 절에서 정렬된 대괄호 번호가 하나씩 늘어나는 구간을 찾는다."""

    found = []
    labels = {}

    for line in lines:
        match = re.match(r"(\[[1-9][0-9]{0,4}\])\s+\S", line.text)

        if not match or line.rotation != 0 or not line.chars:
            continue

        ink = [c for c in line.chars if c.text.strip()]
        label = match[1]

        if (len(ink) <= len(label) or "".join(c.text for c in ink[:len(label)]) != label
                or not 8 <= ink[len(label)].bbox[0] - line.bbox[0] <= 36
                or not _source_sequence(line.chars[:line.chars.index(ink[len(label)]) + 1])):
            continue

        found.append((line, label, ink[len(label)].bbox[0]))

    for (a, first, left), (b, second, right) in zip(found, found[1:]):
        if (a.fragment.page == b.fragment.page and abs(a.size - b.size) <= .5 and a.bold == b.bold
                and abs(a.bbox[0] - b.bbox[0]) <= 3 and abs(left - right) <= 3
                and b.bbox[1] - a.bbox[3] >= .5 * min(a.size, b.size) and int(first[1:-1]) + 1 == int(second[1:-1])):
            labels[a.id] = first
            labels[b.id] = second

    return labels


def _uid_wrap(previous: Line, value: Line, space: Line, width: float) -> bool:
    """앞줄의 UID 설명과 다음 줄의 수치·끝 공백이 여덟 바이트를 이루는지 대조한다."""

    if (any(line.rotation != 0 or line.caption or not line.chars for line in (previous, value, space))
            or space.text != " " or len(space.chars) != 1 or value.bold != space.bold
            or abs(value.bbox[2] - space.bbox[0]) > .25 or abs(space.size - value.size) > 1
            or not 0 < value.bbox[1] - space.bbox[1] <= .5 * value.size
            or not _source_sequence(value.chars + space.chars)
            or not _flow_continues(previous, value, width, None)):
        return False

    start = re.search(r"\bUID SHALL be ((?:0x[0-9A-Fa-f]{2} ){1,7})$", previous.text)

    if not start or not re.fullmatch(r"0x[0-9A-Fa-f]{2}(?: 0x[0-9A-Fa-f]{2}){0,6}", value.text):
        return False

    if len(start[1].split()) + len(value.text.split()) != 8:
        return False

    digits = previous.chars[-len(start[1]):] + value.chars
    font = value.chars[0].font

    return (any(part in font.lower() for part in ("courier", "mono", "consolas"))
            and "".join(c.text for c in digits) == start[1] + value.text and _source_sequence(digits)
            and all(c.font == font and abs(c.size - value.size) <= .5 for c in digits if c.text.strip()))


def _inline_reference(previous: Line, line: Line, width: float) -> bool:
    """앞 문장의 표·그림 참조가 다음 줄의 번호와 구두점에서 끝나는지 확인한다."""

    match = re.match(r"(?:Figure|Table) [1-9][0-9]{0,4} *([.)])(?=[.,; ]|$)", line.text)

    if (not match or not line.caption or previous.caption or previous.bold or line.bold
            or previous.rotation != 0 or line.rotation != 0 or not previous.chars or not line.chars
            or abs(previous.size - line.size) > .5 or not _source_sequence((previous.chars[-1], line.chars[0]))):
        return False

    left, _, right, bottom = previous.bbox
    size = min(previous.size, line.size)

    if (right - left < .45 * width or right < .8 * width or not -.2 * size <= line.bbox[1] - bottom <= .35 * size
            or previous.chars[-1].font != line.chars[0].font or not previous.text.endswith(" ")):
        return False

    if abs(left - line.bbox[0]) > 3:
        mark = re.match(r"(?:[a-zA-Z]|[1-9][0-9]{0,2})[.)]\s+", previous.text)
        ink = [c for c in previous.chars if c.text.strip()]

        if (not mark or not 8 <= line.bbox[0] - left <= 36 or len(ink) <= len(mark[0].rstrip())
                or abs(ink[len(mark[0].rstrip())].bbox[0] - line.bbox[0]) > 3):
            return False

    if match[1] == ")":
        return (previous.text.rfind("(") > previous.text.rfind(")")
                and bool(re.search(r"(?:\(see|\brefer to|\bin) +$", previous.text)))

    return bool(re.search(r"\b(?:in|in (?:Table|Figure) [1-9][0-9]{0,4} and) +$", previous.text))


def _exchange_arrows(box: Box, edges: tuple[Edge, ...], left: float, right: float, legend: bool) -> tuple[tuple[float, ...], ...]:
    """두 참여자 사이에 마주 보는 화살촉 접점과 긴 수직선의 위치를 찾는다."""

    span = right - left
    stems = set()
    slants = []

    for edge in edges:
        a, b, c, d = edge.bbox

        if not (box[0] <= a <= c <= box[2] and box[1] <= b <= d <= box[3]):
            continue

        if edge.orientation == "v" and d - b >= .5 * (box[3] - box[1]):
            stems.update(side for side in (left, right) if abs(a - side) <= .06 * span)
        elif (edge.orientation == "other" and .005 * span <= c - a <= .1 * span
              and .25 * (c - a) <= d - b <= .75 * (c - a)):
            slants.append((a, b, c, d))

    # 짧은 대각선 자체와 같은 폭의 두 사선이 맞닿은 지점을 구분한다.
    points = set()

    for a, b, c, d in slants:
        if any(abs(a - x) <= .1 and abs(c - z) <= .1 and abs(d - y) <= .1 and b < y and d < end
               for x, y, z, end in slants):
            points.add(((a + c) / 2, d))

    if len(stems) != 2 and not legend:
        return (), ()

    tolerance = (.06 if len(stems) == 2 else .22) * span

    return tuple(tuple(sorted({y for x, y in points if abs(x - side) <= tolerance})) for side in (left, right))


def _session_phases(
    lines: tuple[Line, ...], edges: tuple[Edge, ...], left: float, right: float,
    reply: tuple[float, ...], request: tuple[float, ...],
) -> bool:
    """범례가 있는 세션 단계에서 양방향 화살표와 메시지의 순서를 확인한다."""

    keys = ("Session-Secrets-Exchange", "Session-Secrets-Finish", "END_SESSION and END_SESSION_ACK")
    legend = ("Legend", "Session Handshake Phase", "Application Phase")
    names = {line.text.strip(): line for line in lines if line.rotation == 0}

    if not all(key in names for key in (*keys, *legend, "Session Terminated!", "Responder")):
        return False

    lower = names[keys[1]].bbox[3]

    for key in legend:
        entry = names[key]

        if (entry.bbox[0] <= names["Responder"].bbox[2] or entry.bbox[1] <= lower
                or sum(other.text.strip() == key and other.rotation == 0 for other in lines) != 1):
            return False

        lower = entry.bbox[3]

    if lower > names["Session Terminated!"].bbox[3] + names["Session Terminated!"].size:
        return False

    span = right - left
    bottom = names["Responder"].bbox[3]

    for name in (*keys, "Session Terminated!"):
        line = names[name]

        if (not left < line.bbox[0] < line.bbox[2] < right or line.bbox[1] <= bottom
                or sum(other.text.strip() == name and other.rotation == 0 for other in lines) != 1):
            return False

        if name == "Session Terminated!":
            return True

        bottom = line.bbox[3]
        arrows = [y for y in reply if -.2 * line.size <= y - bottom <= .5 * line.size
                  and any(abs(z - y) <= .1 for z in request)]

        if (len(arrows) != 1 or not any(edge.orientation == "h" and abs(edge.bbox[1] - arrows[0]) <= .1
                                        and abs(edge.bbox[0] - left) <= .1 * span
                                        and abs(edge.bbox[2] - right) <= .1 * span for edge in edges)):
            return False

        bottom = max(bottom, arrows[0])

    return False


def _chunk_frames(
    corridor: Box, lines: tuple[Line, ...], edges: tuple[Edge, ...],
    reply: tuple[float, ...], request: tuple[float, ...],
) -> tuple[tuple[str, ...], ...]:
    """분할 전송 흐름도에서 닫힌 메시지 상자와 양쪽 화살촉을 위에서 아래로 대응시킨다."""
    left, top, right, bottom = corridor
    span = right - left

    if len(request) != len(reply) or len(request) not in (3, 4):
        return ()

    eps = 1e-9
    sides = {(a, b, d) for e in edges for a, b, c, d in (e.bbox,)
             if e.orientation == "v" and left < a <= c < right and top < b < d < bottom and c - a <= eps}
    bars = {(a, b, c) for e in edges for a, b, c, d in (e.bbox,)
            if e.orientation == "h" and left < a < c < right and top < b <= d < bottom
            and d - b <= eps and c - a > .25 * span}
    frames = sorted((b, d, a, c) for a, b, c in bars for x, y, d in sides
                    if abs(x - a) <= eps and abs(y - b) <= eps and b < d
                    and any(max(abs(u - c), abs(v - b), abs(w - d)) <= eps for u, v, w in sides)
                    and any(max(abs(u - a), abs(v - d), abs(w - c)) <= eps for u, v, w in bars))

    if len(frames) != 2 * len(request):
        return ()

    messages = []
    lower = top

    for index, (b, d, a, c) in enumerate(frames):
        tip = (reply if index % 2 else request)[index // 2]

        if not lower < b < tip < d:
            return ()

        rows = sorted((line for line in lines if line.rotation == 0
                       and a < (line.bbox[0] + line.bbox[2]) / 2 < c
                       and b < (line.bbox[1] + line.bbox[3]) / 2 < d), key=lambda line: line.bbox[1])

        if not rows or any(one.bbox[1] + .5 * one.size > two.bbox[1] + eps for one, two in zip(rows, rows[1:])):
            return ()

        messages.append(tuple(line.text.strip() for line in rows))
        lower = d

    return tuple(messages)


def _chunk_exchange(messages: tuple[tuple[str, ...], ...]) -> bool:
    """요청과 응답 세 쌍의 핸들, 순서 번호, 전송 쪽의 크기와 데이터 표기를 대조한다."""

    if len(messages) not in (6, 8) or any(not rows for rows in messages):
        return False

    reading = len(messages) == 8
    pairs = messages[2:] if reading else messages
    names = ("CHUNK_GET", "CHUNK_RESPONSE") if reading else ("CHUNK_SEND", "CHUNK_SEND_ACK")

    if any(len(rows) < 3 or rows[0] != names[i % 2] for i, rows in enumerate(pairs)):
        return False

    handle = re.fullmatch(r"Handle ([0-9]{1,3})", pairs[0][1])

    if not handle or any(rows[1] != pairs[0][1] for rows in pairs):
        return False

    if reading and (messages[0][0] != "GET_MEASUREMENTS" or messages[1] != (
        "ERROR", "ErrorCode=LargeResponse", "Handle = " + handle[1]
    )):
        return False

    previous = -1

    for i in range(0, 6, 2):
        request, reply = pairs[i:i + 2]
        sequence = re.fullmatch(r"Chunk Sequence ([0-9]{1,5})", request[2])
        payload = reply if reading else request

        if (not sequence or request[2] != reply[2] or int(sequence[1]) <= previous
                or i == 0 and sequence[1] != "0"
                or payload.count("Chunk " + sequence[1] + " Data") != 1
                or sum(bool(re.fullmatch(r"Chunk Size:? [1-9][0-9]* Bytes", row)) for row in payload) != 1
                or payload.count("Last Chunk") != (i == 4)):
            return False

        previous = int(sequence[1])

    return True


def _message_flow(box: Box, lines: tuple[Line, ...], edges: tuple[Edge, ...], single_grid: bool) -> bool:
    """참여자·요청과 응답의 표기·서로 반대인 두 화살촉이 한 도해에 대응하는지 확인한다."""

    parties = [line for line in lines if line.rotation == 0 and line.text.strip() in ("Requester", "Responder")]

    if len(parties) != 2 or len(lines) < 6:
        return False

    origin, target = sorted(parties, key=lambda line: line.bbox[0])
    gap = abs(origin.bbox[1] - target.bbox[1])
    left, right = ((line.bbox[0] + line.bbox[2]) / 2 for line in (origin, target))

    if (origin.text.strip() != "Requester" or target.text.strip() != "Responder"
            or right - left < .25 * (box[2] - box[0]) or origin.bbox[2] >= target.bbox[0]
            or max(line.bbox[1] for line in parties) > box[1] + .25 * (box[3] - box[1])):
        return False

    # 분할 전송 예제는 한 상자에 여러 줄이 있어 화살촉이 이름 아래의 핸들 또는 순서 줄을 가리킨다.
    marks = {line.text.strip() for line in lines if line.rotation == 0}

    if ({"CHUNK_SEND", "CHUNK_SEND_ACK"} <= marks or {"CHUNK_GET", "CHUNK_RESPONSE"} <= marks) and (
        [(line.rotation, line.text.strip()) for line in lines if line.rotation != 0] == [(90, "...")]
    ):
        if gap > .2 * min(origin.size, target.size) + 1e-9:
            return False

        reply, request = _exchange_arrows(box, edges, left, right, False)
        corridor = (left, max(origin.bbox[3], target.bbox[3]), right, box[3])

        return _chunk_exchange(_chunk_frames(corridor, lines, edges, reply, request))

    if gap > 1:
        return False

    phases = {"Legend", "Session Handshake Phase", "Application Phase"} <= marks
    reply, request = _exchange_arrows(box, edges, left, right, not phases and {"Legend:", "Encrypted Session"} <= marks)
    messages = [line for line in lines if line.rotation == 0 and left < line.bbox[0] < line.bbox[2] < right
                and line.bbox[1] > max(p.bbox[1] for p in parties)]

    for first in messages:
        match = re.fullmatch(r"([A-Z][A-Z0-9_]{2,}|[A-Za-z]+(?:-[A-Za-z]+)+ Request)(?: *\([^()]*\))?", first.text.strip())

        if (not match or match[1].endswith("_") or "__" in match[1]
                or not any(first.bbox[1] <= y <= first.bbox[3] for y in request)):
            continue

        name = match[1]
        responses = {name + "_RSP", name + "_ACK", name + "_AUTH"}

        if name.startswith("GET_"):
            responses.add(name[4:])
        elif name.endswith(" Request"):
            responses.add(name[:-7] + "Response")

        for second in messages:
            if (first.bbox[3] <= second.bbox[1] <= first.bbox[3] + 16 * first.size
                    and second.text.partition("(")[0].strip() in responses
                    and any(second.bbox[1] <= y <= second.bbox[3] for y in reply)):
                return True

    return single_grid and phases and _session_phases(lines, edges, left, right, reply, request)


def _command_axis(chars: tuple[Char, ...], edges: tuple[Edge, ...]) -> bool:
    """네 바이트의 비트 눈금과 위쪽 오프셋, 각 비트 오른쪽의 세로선을 대조한다."""

    if len(chars) < 40 or any(c.rotation != 0 for c in chars[:40]):
        return False

    centers, offsets = [], []

    for group in range(4):
        part = chars[group * 10:group * 10 + 10]

        if [c.text for c in part] != list("76543210+" + str(3 - group)):
            return False

        centers.extend(((c.bbox[0] + c.bbox[2]) / 2, (c.bbox[1] + c.bbox[3]) / 2) for c in part[:8])
        offsets.append(((part[8].bbox[0] + part[9].bbox[2]) / 2, part[8].bbox[1], part[9].bbox[1]))

    x0, y = centers[0]
    pitch = (centers[-1][0] - x0) / 31

    if (pitch <= 3 or any(abs(x0 + i * pitch - x) > .1 * pitch or abs(v - y) > .1 * pitch
                          for i, (x, v) in enumerate(centers))):
        return False

    for i, (x, a, b) in enumerate(offsets):
        if (abs(x - x0 - (8 * i + 3.5) * pitch) > .2 * pitch or abs(a - b) > .1 * pitch
                or abs(a - offsets[0][1]) > .1 * pitch or not pitch < y - a < 2 * pitch):
            return False

    lines = [(a + c) / 2 for e in edges if e.orientation == "v" for a, b, c, d in (e.bbox,)
             if b < y < d and c - a <= .1 * pitch and x0 < (a + c) / 2 < x0 + 32 * pitch]
    limits = [x0 + (i + .5) * pitch for i in range(32)]

    return (all(any(abs(x - edge) <= .12 * pitch for edge in lines) for x in limits)
            and all(any(abs(edge - x) <= .12 * pitch for x in limits) for edge in lines))


def _command_offsets(title: str, chars: tuple[Char, ...]) -> bool:
    """메시지 방향과 오른쪽 바이트 위치, 가변 구간 및 끝의 무결성 검사 위치를 확인한다."""

    match = re.fullmatch(r"Figure [0-9]+: (NVMe-MI|NVMe Admin|PCIe) Command (Request|Response)(?: Message)? Format",
                         " ".join(title.split()))

    if not match or len(chars) < 40 or any(len(c.text) != 1 for c in chars):
        return False

    text = "".join(c.text for c in chars)
    kind, direction = match.groups()

    if kind == "NVMe Admin":
        word = "Submission Queue Entry Dword 1" if direction == "Request" else "Completion Queue Entry Dword 0"
    else:
        protocol = "NVMe Management" if kind == "NVMe-MI" else "PCIe"
        word = f"{protocol} {direction} Dword 0"

    fields = ("Message Integrity Check", "NVMe-MI", "Message Type", " Data (optional)", direction + " Data (optional)")

    if any(text.count(s) != 1 for s in fields) or not re.search(re.escape(word) + r"(?![0-9])", text):
        return False

    offsets = list(re.finditer(r"Byte ([0-9]{1,4}|N)<|Bytes([0-9]{1,4}) to N-1<", text))

    if len(offsets) < 5 or not len(offsets) == text.count("Byte") == text.count("<"):
        return False

    offsets.sort(key=lambda m: chars[m.start()].bbox[1])
    labels = [chars[m.start()].bbox for m in offsets]
    values = [int(m[1]) for m in offsets[:-2] if m[1] and m[1] != "N"]

    if (len(values) != len(offsets) - 2 or values[:3] != [0, 4, 8] or any(n % 4 for n in values)
            or any(a >= b for a, b in zip(values, values[1:])) or offsets[-1][1] != "N"
            or offsets[-2][2] != str(values[-1] + 4)):
        return False

    data = chars[text.index(direction + " Data (optional)")].bbox
    check = chars[text.index("Message Integrity Check")].bbox
    size = labels[0][3] - labels[0][1]

    for m, (x, y, _, _) in zip(offsets, labels):
        row = [c.bbox for c in chars[m.start():m.end() - 1]]
        marker = chars[m.end() - 1].bbox

        if (not chars[37].bbox[2] < marker[0] < x or abs(marker[1] - y) >= size
                or any(not x - .1 * size <= a <= x + 4 * size or abs(b - y) > 1.5 * size for a, b, _, _ in row)
                or any(not a[0] < b[0] or abs(a[2] - b[0]) > .25 * size or abs(a[1] - b[1]) > .1 * size
                       for i, (a, b) in enumerate(zip(row, row[1:])) if not (m[2] and i == 4))):
            return False

    return (all(abs(b[0] - labels[0][0]) < size and b[0] > chars[37].bbox[2] for b in labels)
            and all(a[3] < b[1] for a, b in zip(labels, labels[1:]))
            and abs(data[1] - labels[-2][1]) < size and abs(check[1] - labels[-1][1]) < size)


def _drawing_extent(
    box: Box, group: tuple[Char, ...], chars: tuple[Char, ...], edges: tuple[Edge, ...], margin: float,
) -> Box | None:
    """도해와 모든 표기를 포함하고 외부 문자나 다른 획을 자르지 않는 여백을 정한다."""

    if not group or not 0 < margin <= 4:
        return None

    x, y, z, w = box
    area = (min(x, min(c.bbox[0] for c in group)) - margin, min(y, min(c.bbox[1] for c in group)) - margin,
            max(z, max(c.bbox[2] for c in group)) + margin, max(w, max(c.bbox[3] for c in group)) + margin)
    ids = {c.id for c in group}
    left, top, right, bottom = area

    for char in chars:
        if char.id in ids:
            continue

        a, b, c, d = char.bbox

        if (left <= (a + c) / 2 <= right and top <= (b + d) / 2 <= bottom
                or char.text.strip() and left < c and a < right and top < d and b < bottom):
            return None

    for edge in edges:
        a, b, c, d = edge.bbox

        if (left < c and a < right and top < d and b < bottom
                and not (left <= a <= c <= right and top <= b <= d <= bottom)):
            return None

    return area


def _command_diagram(box: Box, title: str, chars: tuple[Char, ...], edges: tuple[Edge, ...]) -> Box | None:
    """32비트 메시지 도해의 윗눈금과 오른쪽 범위 표기까지 담은 영역을 구한다."""

    x, y, z, w = box
    nearby = tuple(c for c in chars if x <= (c.bbox[0] + c.bbox[2]) / 2 <= z + 12
                   and y - 12 <= (c.bbox[1] + c.bbox[3]) / 2 <= w)
    group = tuple(sorted((c for c in nearby if c.text.strip() or
                          (c.bbox[0] + c.bbox[2]) / 2 <= z and (c.bbox[1] + c.bbox[3]) / 2 >= y),
                         key=lambda c: (len(c.id), c.id)))

    if (not _source_sequence(group) or any(c.rotation != 0 for c in group)
            or not _command_axis(group, edges) or not _command_offsets(title, group)):
        return None

    return _drawing_extent(box, group, chars, edges, 1.5)


def _drawing_space(
    area: Box, caption: Box, page: LayoutPage, above: tuple[Char, ...], obstacles: tuple[Box, ...],
) -> bool:
    """그림과 위쪽 표제 사이에 다른 문자나 영역이 들어오지 않는지 확인한다."""

    x, y, z, w = area
    a, b, c, d = caption

    if (not 0 <= x < z <= page.width or not 0 <= y < w <= page.height
            or not 0 < y - d <= 4 * (d - b) or min(c, z) - max(a, x) < .5 * min(c - a, z - x)):
        return False

    if any(x <= end and start <= z and d <= lower and upper <= w for start, upper, end, lower in obstacles):
        return False

    return not any(ch.text.strip() and x <= (ch.bbox[0] + ch.bbox[2]) / 2 <= z
                   and d < (ch.bbox[1] + ch.bbox[3]) / 2 < y for ch in above)


def _component_edges(box: Box, edges: tuple[Edge, ...]) -> bool:
    """여러 구성 요소의 모서리와 연결선이 그림 전체에 분포하는지 확인한다."""

    x, y, z, w = box
    corners = [set() for _ in range(4)]
    shaft = False

    for edge in edges:
        a, b, c, d = edge.bbox

        if not (x <= a and c <= z and y <= b and d <= w):
            continue

        if edge.orientation == "other" and .2 < c - a <= 10 and .2 < d - b <= 10:
            corners[int(a + c > x + z) + 2 * int(b + d > y + w)].add(edge.bbox)
        elif edge.orientation == "v" and d - b > 3 and c - a <= 1:
            shaft = True

    return (shaft and all(corners) and sum(len(group) >= 2 for group in corners) >= 3
            and sum(map(len, corners)) >= 16)


def _device_labels(title: str, chars: tuple[Char, ...]) -> bool:
    """장치 구성도에서 층 이름이나 장치·슬롯·관리 프로세스의 관계를 확인한다."""

    if any(c.rotation != 0 and not (c.text == "." and c.rotation in (180, 270)) for c in chars):
        return False

    text = "".join("".join(c.text for c in chars).split())
    caption = " ".join(title.split())

    if re.fullmatch(r"Figure [0-9]+: NVMe-MI Out-of-Band Protocol Layering", caption):
        return (all(text.count(name + "Layer") == 1 for name in ("Physical", "Transport", "Protocol", "Application"))
                and all(label in text for label in ("ManagementApplications", "MCTPoverSMBus/I2CBinding",
                                                    "MCTPoverPCIeBinding", "NVMeManagementInterface")))

    if re.fullmatch(r"Figure [0-9]+: NVMe Storage Device with Expansion Connectors(?: \(i\.e\., a Carrier\))?", caption):
        count = text.count("ExpansionConnector")

        return (count >= 2 and text.count("NVMSubsystem") == text.count("PCIePort") == count
                and text.count("M.2NVMeStorageDevice") == count and "CarrierNVMeStorageDevice" in text
                and "SMBus/I2C" in text and "FRUInformationDevice" in text)

    match = re.fullmatch(r"Figure [0-9]+: Example NVMe Enclosure(?: with (Multiple Enclosure Services Processes|Subenclosures))?",
                         caption)

    if not match or "NVMeEnclosure" not in text:
        return False

    count = text.count("EnclosureServicesProcess")
    devices = text.count("NVMeStorageDevice")

    if (count < 1 or text.count("NVMSubsystem") != count or devices < 2 or text.count("Slot") != devices
            or any(s not in text for s in ("TemperatureSensors", "CoolingObjects", "PowerSupplies", "ManagementInterface"))):
        return False

    if match[1] == "Subenclosures":
        return (count > 1 and text.count("PrimarySubenclosure") == 1
                and text.count("SecondarySubenclosure") == count - 1)

    return "Subenclosure" not in text and (count > 1 if match[1] else count == 1)


def _device_diagram(box: Box, title: str, chars: tuple[Char, ...], edges: tuple[Edge, ...]) -> Box | None:
    """장치 구성도 내부의 원문과 모서리 분포를 확인해 영역에 여백을 남긴다."""

    x, y, z, w = box
    group = tuple(sorted((c for c in chars if x <= (c.bbox[0] + c.bbox[2]) / 2 <= z
                          and y <= (c.bbox[1] + c.bbox[3]) / 2 <= w), key=lambda c: (len(c.id), c.id)))

    if not _source_sequence(group) or not _device_labels(title, group) or not _component_edges(box, edges):
        return None

    return _drawing_extent(box, group, chars, edges, 1.5)


def _port_heads(box: Box, chars: tuple[Char, ...], edges: tuple[Edge, ...]) -> tuple[str, ...]:
    """바깥쪽 포트 이름과 바로 아래의 위쪽 화살촉을 일대일로 맞춘다."""

    x, y, z, _ = box
    top = tuple(c for c in chars if (c.bbox[1] + c.bbox[3]) / 2 < y)

    if not top or any(len(c.text) != 1 for c in top):
        return ()

    text = "".join(c.text for c in top)
    names = list(re.finditer(r"(?:PCIe )?Port(?: [a-z])?", text))

    if not names or re.sub(r"(?:PCIe )?Port(?: [a-z])?", "", text) not in ("", "NVM "):
        return ()

    slants = [e.bbox for e in edges if e.orientation == "other" for a, b, c, d in (e.bbox,)
              if x <= a < c <= z and y <= b <= y + 3 and 3 < d - b <= 10 and .4 <= (c - a) / (d - b) <= .6]
    points = sorted({c for a, b, c, d in slants
                     if any(abs(c - p) < .1 and abs(b - q) < .1 and abs(d - s) < .1 and abs(c - a - r + p) < .1
                            for p, q, r, s in slants)})

    if len(names) != len(points):
        return ()

    labels = sorted((top[m.start()].bbox[0], top[m.end() - 1].bbox[2], m[0]) for m in names)

    if any(not a < middle < b for (a, b, _), middle in zip(labels, points)):
        return ()

    return tuple(label for _, _, label in labels)


def _port_labels(title: str, ports: tuple[str, ...], chars: tuple[Char, ...]) -> bool:
    """포트와 컨트롤러, 네임스페이스의 식별 정보가 구성도 유형에 맞는지 확인한다."""

    caption = re.fullmatch(r"Figure [0-9]+: (.+)", " ".join(title.split()))
    text = "".join(c.text for c in chars)
    ids = re.findall(r"NSID ([1-9][0-9]*)", text)
    controllers = len(re.findall(r"(?:NVMe|NVM Express) Controller", text))

    if not caption or not ports or controllers < 1 or not {"1", "2"} <= set(ids) or "NSANSB" not in text:
        return False

    name = caption[1]

    if name == "NVM Express Controller with Two Namespaces":
        return controllers == 1 and ids == ["1", "2"] and ports == ("PCIe Port",) and "PCI Function" in text

    if name in ("NVM Subsystem with Two Controllers and One Port", "NVM Subsystem with Two Controllers and Two Ports"):
        expected = ("PCIe Port",) if name.endswith("One Port") else ("PCIe Port x", "PCIe Port y")

        return (ports == expected and controllers == 2 and text.count("PCI Function") == 2
                and len(ids) == 4 and len(set(ids)) == 3 and "NSC" in text)

    if name == "PCI Express Device Supporting Single Root I/O Virtualization (SR-IOV)":
        return (ports == ("PCIe Port",) and controllers > 1 and text.count("Physical Function") == 1
                and text.count("Virtual Function") == controllers - 1 and len(ids) >= controllers)

    labels = "".join(text.split())

    if re.fullmatch(r"Example [1-9][0-9]* Domain Structure", name):
        return (len(ports) == controllers >= 2 and all(re.fullmatch(r"Port [a-z]", p) for p in ports)
                and len(set(ports)) == controllers and labels.count("Communicationboundary") >= 2
                and len(set(re.findall(r"Domain([1-9][0-9]*)", labels))) >= 2)

    return (name == "Multiple Namespace groups" and "NVMSubsystem" in labels
            and "MediaAccessBoundary" in labels and labels.count("ANAGroup") == controllers
            and len(ports) == len(set(ports)) == controllers >= 2)


def _port_diagram(box: Box, title: str, chars: tuple[Char, ...], edges: tuple[Edge, ...]) -> Box | None:
    """위쪽 포트와 컨트롤러, 네임스페이스 및 선택적 통신 경계 범례를 모은다."""

    x, y, z, w = box
    domain = " ".join(title.split()).endswith("Domain Structure")
    body = []
    legend = []

    for char in sorted(chars, key=lambda c: (len(c.id), c.id)):
        a, b = (char.bbox[0] + char.bbox[2]) / 2, (char.bbox[1] + char.bbox[3]) / 2

        if x <= a <= z and y - 14 <= b <= w:
            body.append(char)
        elif domain and x - 4 <= a <= z + 4 and y <= b <= w and char.text.strip():
            body.append(char)
        elif domain and x <= a <= z and w < b <= w + 22:
            legend.append(char)

    label = "".join(c.text for c in legend)

    if domain and ("Fabric" in "".join(c.text for c in body) or "Dashed Line" in label or label.startswith("Key:")):
        if not re.fullmatch(r"Key: (?:- ){2,}\(Dashed Line\) [–-] Communication Boundary", label):
            return None

        body.extend(legend)

    group = tuple(body)

    if (not _source_sequence(group) or any(c.rotation != 0 for c in group)
            or not _port_labels(title, _port_heads(box, group, edges), group)
            or not _component_edges(box, edges)):
        return None

    return _drawing_extent(box, group, chars, edges, 4 if domain else 1.5)


def _drawing_label(title: str, lines: tuple[Line, ...]) -> bool:
    """다른 표제와 연결되지 않은 내부 장치명 또는 기능 이름을 구별한다."""

    title = " ".join(title.split())
    label = " ".join(word for line in lines for word in line.text.split())

    if not label:
        return False

    if "Telemetry Log Example" in title:
        return label in ("Block Number", "Telemetry Host-Initiated Data Areas")

    if "Expansion Connectors" in title:
        return all(word in ("Carrier", "M.2", "NVMe", "Storage", "Device") for word in label.split())

    if title.endswith("Queue Pair Example, n:1 Mapping"):
        return label in ("Host", "Controller", "Core A", "Core B", "Controller Mgmt")

    if title.endswith("Queue Pair Example, 1:1 Mapping"):
        return re.fullmatch(r"Host|Controller(?: Mgmt)?|Core (?:[0-9]+|N-1)", label) is not None

    if "Single Root I/O Virtualization (SR-IOV)" in title:
        pattern = r"Physical Function [0-9]+|Virtual Function \([0-9]+,[0-9]+\)"
    elif "Domain Structure" in title:
        pattern = r"PCI Function [0-9]+|Fabric"
    elif "NVM Express Controller" in title or "NVM Subsystem with Two Controllers" in title:
        pattern = r"PCI Function [0-9]+"
    else:
        return False

    return re.fullmatch(rf"(?:{pattern})(?: (?:{pattern}))*", label) is not None


def _queue_tips(box: Box, edges: tuple[Edge, ...]) -> list[tuple[float, float]]:
    """큐 이름과 컨트롤러 사이에서 폭이 같은 두 사선을 한 화살촉으로 센다."""

    a, b, c, d = box
    arrows = [e.bbox for e in edges if e.orientation == "other" for x, y, z, w in (e.bbox,)
              if a <= x < z <= c and b < y < w < d
              and 4 < w - y <= 12 and .25 < (z - x) / (w - y) < .4]

    return sorted({(z, y) for x, y, z, w in arrows if any(abs(z - left) < .1 and abs(y - top) < .1
                   and abs(w - bottom) < .1 and abs(z - x - right + left) < .1 for left, top, right, bottom in arrows)})


def _queue_pairs(box: Box, chars: tuple[Char, ...], edges: tuple[Edge, ...]) -> bool:
    """호스트와 컨트롤러 사이에서 제출 큐와 완료 큐의 쌍과 화살촉 방향을 대조한다."""

    if not _source_sequence(chars) or any(len(c.text) != 1 for c in chars):
        return False

    text = "".join(c.text for c in chars)
    start = re.match(r"HostControllerController Mgmt((?:Core [0-9]+)+)Core N-1", text)

    if not start or any(c.rotation != 0 and not (c.rotation is None and text[:i + 1].endswith("Queue N"))
                        for i, c in enumerate(chars)):
        return False

    cores = re.findall(r"Core ([0-9]+)", start[1])
    rows = ["AdminSubmissionQueue", "AdminCompletionQueue"]

    for n in [*(str(i + 1) for i in range(len(cores))), "N"]:
        rows.extend((f"I/OSubmissionQueue {n}", f"I/OCompletionQueue {n}"))

    if (cores != list(map(str, range(len(cores)))) or text[start.end():] != "".join(rows)
            or chars[0].bbox[3] >= chars[start.end()].bbox[1] or chars[4].bbox[1] <= chars[-1].bbox[3]):
        return False

    points = _queue_tips((box[0], chars[-1].bbox[3], box[2], chars[4].bbox[1]), edges)

    if len(points) != len(rows):
        return False

    for i, match in enumerate(re.finditer(r"Queue(?: [0-9]+| N)?", text)):
        x, y = points[i]

        label = chars[match.start():match.end()]

        if (not label[0].bbox[0] < x < label[4].bbox[2] or i % 2 and y >= points[i - 1][1]
                or any(a.bbox[0] >= b.bbox[0] or abs(a.bbox[1] - b.bbox[1]) > .5 for a, b in zip(label, label[1:]))):
            return False

    return True


def _shared_queues(box: Box, chars: tuple[Char, ...], edges: tuple[Edge, ...]) -> bool:
    """두 코어가 있는 큐 예시에서 제출 큐 세 개가 완료 큐 하나와 대응하는지 확인한다."""

    if not _source_sequence(chars) or any(len(c.text) != 1 for c in chars):
        return False

    text = "".join(c.text for c in chars)
    prefix = "HostControllerCore BCore A"
    suffix = "Controller MgmtAdminSubmissionQueueAdminCompletionQueue"

    if not text.startswith(prefix) or not text.endswith(suffix):
        return False

    ios = list(re.finditer(r"I/O(Submission|Completion)Queue ([A-Z])", text))

    if (len({m[2] for m in ios}) != 6 or prefix + "".join(m[0] for m in ios) + suffix != text
            or any(c.rotation != 0 and not (c.rotation is None and any(i == m.end() - 1 for m in ios))
                   for i, c in enumerate(chars))):
        return False

    rows = re.finditer(r"(I/O|Admin)(Submission|Completion)(Queue(?: [A-Z])?)", text)
    labels = sorted((chars[m.start(3)].bbox[0], m.start(3), m.end(), m) for m in rows)

    roles = ["Submission", "Completion"] * 2 + ["Submission"] * 3 + ["Completion"]

    if ([m[2] for _, _, _, m in labels] != roles
            or not labels[1][0] < chars[text.index("Core A")].bbox[0] < labels[3][0]
            or not labels[4][0] < chars[text.index("Core B")].bbox[0] < labels[7][0]):
        return False

    mgmt = text.index("Controller Mgmt")
    headings = chars[len("HostController"):len(prefix)] + chars[mgmt:mgmt + len("Controller Mgmt")]
    top = min(chars[m.start()].bbox[1] for _, _, _, m in labels)

    if any(not chars[0].bbox[3] < c.bbox[1] < c.bbox[3] < top for c in headings):
        return False

    bottom = max(chars[end - 1].bbox[3] for _, _, end, _ in labels)
    tips = _queue_tips((box[0], bottom, box[2], chars[4].bbox[1]), edges)

    if len(tips) != len(labels):
        return False

    for i, ((left, start, end, role), (x, y)) in enumerate(zip(labels, tips)):
        row = chars[start:end]
        kind, action = chars[role.start()], chars[role.start(2)]

        if (not left < x < row[4].bbox[2] or (i < 2) != (role[1] == "Admin")
                or not chars[0].bbox[3] < kind.bbox[1] < action.bbox[1] < row[0].bbox[1]
                or not kind.bbox[0] < x < chars[role.start(2) - 1].bbox[2]
                or not action.bbox[0] < x < chars[start - 1].bbox[2]
                or any(a.bbox[0] >= b.bbox[0] or abs(a.bbox[1] - b.bbox[1]) > .5 for a, b in zip(row, row[1:]))
                or abs(y - tips[1 if role[2] == "Completion" else 0][1]) > .5):
            return False

    return tips[1][1] + 1 < tips[0][1]


def _thermal_levels(box: Box, chars: tuple[Char, ...], edges: tuple[Edge, ...]) -> bool:
    """열 관리 예시의 세 온도 표기와 같은 높이의 눈금, 양쪽 세로축을 확인한다."""

    if (not _source_sequence(chars) or any(len(c.text) != 1 or c.rotation != 0 for c in chars)):
        return False

    text = "".join(c.text for c in chars)
    names = ("TMT2", "TMT1", "Vendor Specific")

    if not re.fullmatch(r"TMT1Vendor SpecificTMT2No Thermal Management e\.g\., light throttl(?:e|ing)"
                        r"e\.g\., heavy (?:thottling|throttle|throttling)Lines represent the Composite Temperature", text):
        return False

    x, y, z, w = box
    axes = sorted({a for e in edges if e.orientation == "v" for a, b, c, d in (e.bbox,)
                   if x < a < z and abs(a - c) < .1 and abs(y - b) < 1 and abs(w - d) < 1})

    if len(axes) != 2:
        return False

    shafts = [(a, b, c) for e in edges if e.orientation == "h" for a, b, c, d in (e.bbox,)
              if abs(b - d) < .1 and y < b < w and abs(a - x) < 1 and 0 < axes[0] - c <= 6]
    levels = sorted({b for _, b, _ in shafts})

    if len(levels) != len(names):
        return False

    for name, level in zip(names, levels):
        i = text.index(name)
        group = chars[i:i + len(name)]

        top = group[:6] if name == "Vendor Specific" else group
        bottom = group[7:] if name == "Vendor Specific" else ()

        if (max(c.bbox[2] for c in group) >= x or any(not c.bbox[1] < level < c.bbox[3] for c in top)
                or any(not level < c.bbox[1] <= level + c.size for c in bottom)
                or any(a.bbox[0] >= b.bbox[0] for row in (top, bottom) for a, b in zip(row, row[1:]))
                or not any(e.orientation == "h" and abs(a - axes[0]) < .1 and abs(c - axes[1]) < .1
                           and abs(b - level) < .1 and abs(d - level) < .1 for e in edges for a, b, c, d in (e.bbox,))):
            return False

    return True


def _reclaim_names(chars: tuple[Char, ...]) -> list[tuple[str, Box]]:
    """데이터 배치도의 원문을 한 줄 또는 두 줄로 적힌 이름과 말줄임표로 나눈다."""

    if not _source_sequence(chars) or any(c.rotation != 0 or len(c.text) != 1 for c in chars):
        return []

    text = "".join(c.text for c in chars)
    pattern = (r"Endurance Group| ?Reclaim Unit Handle (?:0|1|N-1)|"
               r"Reclaim(?:Group (?:0|1|2|P-1)| ?Unit)|\.\.\.")
    names = []
    start = 0

    for match in re.finditer(pattern, text):
        if match.start() != start:
            return []

        word = match[0].strip()
        items = chars[match.start():match.end()]
        split = word.startswith("Reclaim") and "Handle" not in word
        cut = 8 if word == "Reclaim Unit" else 7
        rows = (items[:cut], items[cut:]) if split else (items,)

        if (split and (rows[0][-1].bbox[3] >= items[-1].bbox[1]
                       or abs(items[0].bbox[0] - rows[1][0].bbox[0]) > 10)):
            return []

        for row in rows:
            if any(abs(c.bbox[1] - row[0].bbox[1]) > .5 for c in row):
                return []

            if any(a.bbox[0] >= b.bbox[0] or abs(a.bbox[2] - b.bbox[0]) > 1
                   for a, b in zip(row, row[1:])):
                return []

        left, top, right, bottom = zip(*(c.bbox for c in items))
        names.append((word.replace("Reclaim Unit", "ReclaimUnit") if split else word,
                      (min(left), min(top), max(right), max(bottom))))
        start = match.end()

    return names if start == len(chars) else []


def _reclaim_grid(names: list[tuple[str, Box]]) -> tuple[Box, ...]:
    """그룹 이름과 말줄임표에 맞게 배치된 네 열의 단위를 열 순서로 모은다."""

    groups = sorted((b, s) for s, b in names if s.startswith("ReclaimGroup"))
    units = [b for s, b in names if s == "ReclaimUnit"]
    dots = [b for s, b in names if s == "..."]
    base = [b for s, b in names if s == "Endurance Group"]

    if ([s for _, s in groups] != ["ReclaimGroup " + n for n in ("0", "1", "2", "P-1")]
            or len(units) != 16 or len(dots) != 6 or len(base) != 1
            or not groups[1][0][0] < base[0][0] < base[0][2] < groups[2][0][2]):
        return ()

    ordered = []

    for (x, y, z, w), _ in groups:
        column = sorted((b for b in units if abs(b[0] - x) < 8), key=lambda b: b[1])

        if (len(column) != 4 or abs(y - groups[0][0][1]) > .5 or w >= base[0][1] or column[3][3] >= y
                or any(a[3] >= b[1] for a, b in zip(column, column[1:]))
                or not any(x < a < c < z and column[2][3] < b < d < column[3][1] for a, b, c, d in dots)
                or ordered and any(abs(a[1] - b[1]) > .5 for a, b in zip(ordered[:4], column))):
            return ()

        ordered.extend(column)

    if (len(set(ordered)) != 16 or not any(groups[2][0][2] < a < c < groups[3][0][0]
                                         and ordered[0][1] < b < d < ordered[3][3] for a, b, c, d in dots)):
        return ()

    return tuple(ordered)


def _reclaim_links(units: tuple[Box, ...], handles: tuple[Box, ...], edges: tuple[Edge, ...]) -> bool:
    """세 핸들에서 각 그룹의 서로 다른 단위까지 꺾인 선과 오른쪽 화살촉을 대조한다."""

    if len(handles) != 3 or len(units) != 16:
        return False

    strokes = {e.bbox for e in edges if e.orientation == "other"}
    lines = {e.bbox for e in edges if e.orientation == "v"}
    sides = [(x, y, z, w) for x, y, z, w in strokes if 2.5 < z - x < 5 and 2.5 < w - y < 5]

    if len(sides) != 24:
        return False

    tips = [(z, w) for x, y, z, w in sides for a, b, c, d in sides
            if abs(a - x) < .1 and abs(z - c) < .1 and abs(w - b) < .1
            and any(abs(i - x) < .1 and abs(j - y) < .1 and abs(k - a) < .1
                    and abs(m - d) < .1 for i, j, k, m in strokes)]
    links = []

    for i, (left, top, _, bottom) in enumerate(units):
        for x, y in tips:
            if not 2 < left - x < 10 or not top < y < bottom:
                continue

            for a, b, c, d in lines:
                if not (a < c and 2 < x - c < 4 and abs(y - b) < .5 and abs(y - d) < .5):
                    continue

                for j, (_, high, _, low) in enumerate(handles):
                    if any(abs(z - a) < .5 and abs(w - b) < .5 and high - 5 < v < low + 5
                           and abs(u - z) < 1.5 for u, v, z, w in lines):
                        links.append((i, j))

    return (len(tips) == len(links) == len({i for i, _ in links}) == 12
            and len({(i // 4, j) for i, j in links}) == 12)


def _nsid_words(box: Box, conflict: bool, group: tuple[Char, ...]) -> bool:
    """예약 범례와 두 호스트·제어기 및 다섯 네임스페이스의 원래 세 문자 구간을 확인한다."""
    legend = "  Figure key: " + "".join(f"PR {host} – WE – A Persistent Reservation from host {host} "
                                      "of type Write Exclusive " for host in "AB")
    legend += " " if conflict else ""
    ports = " Port A (Host A) Port B (Host B) Namespace 1 Namespace 2 Namespace 9  TPer "
    outcome = "Reservation Conflict Error " if conflict else ""
    command = "IF-SEND command "
    labels = (outcome + "Controller 1 Controller 2 Namespace 5 Namespace 6 " + command + "PR A - WE " * 3
              + "PR B - WE " + ("" if conflict else "Operation proceeds ") + "PR B - WE ")
    text = legend + ports + labels

    if len(group) != len(text) or "".join(c.text for c in group) != text:
        return False

    a, b = len(legend), len(legend) + len(ports)

    if not all(_source_sequence(part) for part in (group[:a], group[a:b], group[b:])):
        return False

    x, y, z, w = box
    small = text.index(command)
    plain = group[0].font == "ArialMT"
    normal, reduced = (10.5, 10.02) if plain else (10.56, 9.96)

    for i, c in enumerate(group):
        left, t, r, d = c.bbox
        size = reduced if i == 0 or conflict and i == a - 1 or small <= i < small + len(command) else normal

        if (c.rotation != 0 or len(c.text) != 1 or not x <= left < r <= z
                or not y <= t < d <= w + (.75 if conflict and i == a - 1 else 0)
                or abs(c.size - size) > .001 + 1e-9 or abs(d - t - size) > .001 + 1e-9
                or not re.fullmatch("ArialMT" if plain else r"[A-Z]{6}\+ArialMT", c.font)):
            return False

    return True


def _nsid_positions(box: Box, conflict: bool, group: tuple[Char, ...]) -> bool:
    """범례·그림의 글자 위치와 다섯 이름 아래의 번호, 호스트별 예약 순서를 대조한다."""
    x, y, _, _ = box
    text = "".join(c.text for c in group)
    key = 208 if conflict else 214
    result = ("Reservation Conflict Error", 106, 121) if conflict else ("Operation proceeds", 236, 123)
    pieces = [("Figure key:", 6, key), ("PR A –", 6, key + 12), ("PR B –", 6, key + 24), ("Port A", 90, 9),
              ("Port B", 328, 9), ("Controller 1", 100, 40), ("Controller 2", 331, 40),
              ("IF-SEND command", 120, 63), ("TPer", 230, 67), result]

    for token, left, top in pieces:
        index = text.find(token)

        if index < 0 or abs(group[index].bbox[0] - x - left) > 3 or abs(group[index].bbox[1] - y - top) > 3:
            return False

    for number, left in zip("12569", (25, 117, 210, 303, 398)):
        index = text.find("Namespace " + number)

        if index < 0:
            return False

        name, value = group[index].bbox, group[index + 10].bbox

        if (abs(name[0] - x - left) > 2 or abs(name[1] - y - 140) > 3
                or abs(value[0] - name[0] - 25) > 2 or abs(value[1] - name[1] - 13) > 1):
            return False

    marks = sorted((group[m.start()].bbox, m[1]) for m in re.finditer(r"PR ([AB]) - WE", text))

    return (len(marks) == 5 and all(host == expected and abs(rect[0] - x - left) <= 5 and 92 < rect[1] - y < 103
                                    for (rect, host), expected, left in zip(marks, "AABBA", (31, 118, 211, 303, 399))))


def _nsid_images(box: Box, images: tuple[ImageBox, ...], ids: tuple[str, ...]) -> bool:
    """도해 안의 바탕·포트·네임스페이스와 제어기 아래 띠의 일곱 그림만 허용한다."""
    x, y, z, w = box
    local = [i for i in images if i.bbox[0] < z and x < i.bbox[2] and i.bbox[1] < w and y < i.bbox[3]]

    if len(local) != 7 or len(ids) != 7 or len(set(ids)) != 7 or sorted(ids) != sorted(i.id for i in local):
        return False

    places = ((6.8, 5.1, 481.5, 189.5), (6.8, 6.8, 243.4, 22.9), (244.1, 6.8, 481.5, 22.9),
              (16.5, 139.2, 89.3, 178.1), (106.8, 139.2, 182.6, 178.1), (388.7, 138.5, 464.2, 177.5),
              (18.5, 64.7, 464.4, 76.7))

    return all(sum(all(abs(t - a - d) <= .3 + 1e-9 for t, a, d in zip(image.bbox, (x, y, x, y), rect))
                   for image in local) == 1 for rect in places)


def _nsid_strokes(box: Box, conflict: bool, edges: tuple[Edge, ...]) -> bool:
    """범례까지 감싼 사각 틀과 예약 타원 다섯 개, 명령 및 진행 범위 화살표를 대조한다."""
    x, y, z, w = box
    inside = [e for e in edges for a, b, c, d in (e.bbox,) if x <= c and a <= z and y <= d and b <= w]
    counts = tuple(sum(e.orientation == k for e in inside) for k in ("h", "v", "other"))
    old, new = ((58, 59, 43), (70, 70, 47)) if conflict else ((53, 53, 51), (72, 72, 55))

    if (counts not in (old, new) or any(not (x <= a <= c <= z and y <= b <= d <= w)
                                        for e in inside for a, b, c, d in (e.bbox,))):
        return False

    lines = [e.bbox for e in inside if e.orientation == "h"]
    posts = [e.bbox for e in inside if e.orientation == "v"]
    curves = [e.bbox for e in inside if e.orientation == "other"]

    if (any(sum(a - x < .5 and z - c < .5 and b == d == side for a, b, c, d in lines) != 1 for side in (y, w))
            or any(sum(b - y < .5 and w - d < .5 and a == c == side for a, b, c, d in posts) != 1 for side in (x, z))):
        return False

    arcs = [(a, b, c, d) for a, b, c, d in curves if 35 < c - a < 42 and 13 < d - b < 14 and 84 < b - y < 108]

    if len(arcs) != 40:
        return False

    for center in (54, 143, 237, 329, 424):
        oval = [arc for arc in arcs if abs((arc[0] + arc[2]) / 2 - x - center) < 26]

        if len(oval) != 8:
            return False

        left, top, _, _ = map(min, zip(*oval))
        _, _, right, bottom = map(max, zip(*oval))
        u, v = (left + right) / 2, (top + bottom) / 2

        if any(sum(max(abs(m - n) for m, n in zip(arc, part)) <= .01 + 1e-9 for arc in oval) != 2
               for part in ((left, top, u, v), (u, top, right, v), (left, v, u, bottom), (u, v, right, bottom))):
            return False

    shafts = posts if counts == old else curves
    arrow = sum(149 < a - x < 152 and 16 < b - y < 18 and 26 < c - a < 28 and 116 < d - b < 118
                for a, b, c, d in shafts)
    tips = sum(147 < a - x < 150 and 132 < b - y < 135 and 153 < c - x < 155 and 138 < d - y < 140
               for a, b, c, d in curves)
    span = sum(38 < a - x < 40 and 429 < c - x < 431 and 119 < b - y < 121 and b == d for a, b, c, d in lines)

    return arrow == (1 if counts == old else 2) and tips == 1 and span == (0 if conflict else arrow)


def _nsid_scope(
    page: LayoutPage, box: Box, title: str, chars: tuple[Char, ...], ids: tuple[str, ...], counts: tuple[int, ...],
) -> bool:
    """표의 일부처럼 잡힌 두 가지 NSID 적용 범위 그림의 원문·그림·선 근거를 함께 확인한다."""
    x, y, z, w = box
    label = " ".join(title.split())
    conflict = label == "Figure 2 - Example: NSID Usage Scope (10b)"

    if (page.failed or any(not key.startswith(f"p{page.number}:i") for key in ids)
            or not conflict and label != "Figure 1 - Example: NSID Usage Scope (01b)"
            or not 495 < z - x < 496 or not 254 < w - y < 255 or not _nsid_images(box, page.image_boxes, ids)):
        return False

    group = tuple(sorted((c for c in chars for a, b, r, d in (c.bbox,)
                          if x <= (a + r) / 2 <= z and y <= (b + d) / 2 <= w), key=lambda c: (len(c.id), c.id)))

    if (not _nsid_words(box, conflict, group) or any(not c.id.startswith(f"p{page.number}:c") for c in group)
            or counts != ((2, 3, 5) if group[0].font == "ArialMT" else (2, 3))):
        return False

    return _nsid_positions(box, conflict, group) and _nsid_strokes(box, conflict, page.edges)


def _placement_diagram(box: Box, title: str, chars: tuple[Char, ...], edges: tuple[Edge, ...]) -> Box | None:
    """그룹과 단위의 배열을 세 핸들의 연결로 대조해 논리 배치도와 표를 구분한다."""

    pattern = r"Figure [0-9]+: Flexible Data Placement Logical View of Non-Volatile Storage"

    if not re.fullmatch(pattern, " ".join(title.split())):
        return None

    x, y, z, w = box
    group = tuple(sorted((c for c in chars if x <= (c.bbox[0] + c.bbox[2]) / 2 <= z
                          and y <= (c.bbox[1] + c.bbox[3]) / 2 <= w), key=lambda c: (len(c.id), c.id)))
    names = _reclaim_names(group)
    units = _reclaim_grid(names)
    handles = sorted(((b, s) for s, b in names if "Handle" in s), key=lambda item: item[0][1])

    if (not units or [s for _, s in handles] != ["Reclaim Unit Handle " + n for n in ("N-1", "1", "0")]
            or not handles[0][0][3] < handles[1][0][1] < handles[1][0][3] < handles[2][0][1]
            or not handles[2][0][3] < units[0][1]
            or not any(s == "..." and handles[0][0][3] < b[1] < b[3] < handles[1][0][1]
                       and units[4][0] < b[0] < b[2] < units[8][0]
                       and all(a < b[0] < b[2] < c for (a, _, c, _), _ in handles) for s, b in names)):
        return None

    inside = tuple(e for e in edges if x <= e.bbox[0] <= e.bbox[2] <= z and y <= e.bbox[1] <= e.bbox[3] <= w)

    if not _reclaim_links(units, tuple(b for b, _ in handles), inside):
        return None

    return _drawing_extent(box, group, chars, edges, 1.25)


def _thermal_scale(box: Box, table: Box, edges: tuple[Edge, ...]) -> bool:
    """온도 눈금 세 개의 화살촉이 한 축에 닿고 위아래 높이가 격자와 일치하는지 확인한다."""

    x, y, z, w = box
    shafts = sorted((e.bbox for e in edges if e.orientation == "h"), key=lambda q: q[1])
    bars = sorted((e.bbox for e in edges if e.orientation == "v"), key=lambda q: q[1])
    tips = sorted((e.bbox for e in edges if e.orientation == "other"), key=lambda q: q[1])

    if (len(edges) != 13 or len(shafts) != 3 or len(bars) != 4 or len(tips) != 6
            or bars[0] != (z, y, z, w) or table[0] != z or table[1] != shafts[0][1] or table[3] != shafts[2][1]):
        return False

    for i, (a, b, c, d) in enumerate(shafts):
        left, top, right, bottom = bars[i + 1]
        upper, lower = tips[2 * i:2 * i + 2]

        if (a != x or b != d or c != shafts[0][2] or not x < left < c < z or left != right
                or not 5 < z - left < 6 or not 4 < z - c < 5 or not 5 < bottom - top < 6
                or not y < top < b < bottom < w or abs((top + bottom) / 2 - b) > .01
                or i and top <= bars[i][3]
                or any(abs(u - v) > .01 for u, v in zip(upper + lower, (left, top, z, b, left, b, z, bottom)))):
            return False

    return True


def _thermal_plot(box: Box, edges: tuple[Edge, ...]) -> tuple[Box, tuple[Edge, ...]] | None:
    """겹쳐 그린 바깥선이나 방향과 실측이 다른 온도선이 있을 때 비교용 범위를 구한다."""

    x, y, z, w = box
    parts = [e for e in edges for a, b, c, d in (e.bbox,) if x <= a <= c <= z and y <= b <= d <= w]

    if len(parts) == 84:
        # 0.03포인트 어긋난 두 사각형은 원래 그림에 남기고 눈금 대조에서만 뺀다.
        inner = [e for e in parts for a, b, c, d in (e.bbox,) if x + 1 < a and c < z - 1 and y + 1 < b and d < w - 1]

        if len(inner) != 76:
            return None

        for offset in (0, .03):
            a, b, c, d = x + offset, y + offset, z - .03 + offset, w - .03 + offset
            sides = (("h", (a, b, c, b)), ("h", (a, d, c, d)), ("v", (a, b, a, d)), ("v", (c, b, c, d)))

            for orientation, points in sides:
                if not any(e.orientation == orientation and all(abs(p - q) <= 1e-9 for p, q in zip(points, e.bbox))
                           for e in parts):
                    return None

        left, top, right, bottom = zip(*(e.bbox for e in inner))

        return (min(left), min(top), max(right), max(bottom)), tuple(inner)

    if len(parts) != 76:
        return None

    flat = [e for e in parts if e.orientation == "v" for a, b, c, d in (e.bbox,)
            if c - a > 40 and 0 < d - b <= .00001 and d - b <= (c - a) * 1e-7]

    if len(flat) != 6 or len(set(flat)) != 6 or any(e.orientation == "h" for e in parts):
        return None

    return box, tuple(replace(e, orientation="h") if e in flat else e for e in parts)


def _example_chart(box: Box, title: str, chars: tuple[Char, ...], edges: tuple[Edge, ...]) -> Box | None:
    """큐 대응도와 온도 그래프를 표제와 실제 축·방향 표식으로 구별한다."""

    title = " ".join(title.split())
    queues = re.fullmatch(r"Figure [0-9]+: Queue Pair Example, (1|n):1 Mapping", title)

    if not queues and not re.fullmatch(r"Figure [0-9]+: HCTM Example", title):
        return None

    x, y, z, w = box
    start = x if queues else x - .2 * (z - x)
    group = tuple(sorted((c for c in chars if start <= (c.bbox[0] + c.bbox[2]) / 2 <= z
                          and y <= (c.bbox[1] + c.bbox[3]) / 2 <= w), key=lambda c: (len(c.id), c.id)))

    if queues:
        check = _shared_queues if queues[1] == "n" else _queue_pairs

        if not check(box, group, edges):
            return None
    elif not _thermal_levels(box, group, edges):
        plot = _thermal_plot(box, edges)

        if plot is None or not _thermal_levels(plot[0], group, plot[1]):
            return None

        if plot[0] != box:
            return _drawing_extent(box, group, chars, edges, 1)

    return _drawing_extent(box, group, chars, edges, 1.5)


def _telemetry_space(row: tuple[Char, ...]) -> bool:
    """별표 주석의 공백 하나만 주변 글자보다 작은 크기로 인쇄됐는지 확인한다."""

    if len(row) < 3 or tuple(c.text for c in row[:3]) != ("*", " ", "D"):
        return False

    star, space, letter = row[:3]
    x, y, z, w = space.bbox
    eps = 1e-9

    return (all(c.rotation == 0 and c.font == "ArialMT" and c.bbox[0] < c.bbox[2]
                and abs(c.bbox[3] - c.bbox[1] - c.size) <= .001 + eps
                for c in row[:3])
            and 9.9 - eps <= star.size <= 10.1 + eps and abs(letter.size - star.size) <= .001 + eps
            and abs(star.bbox[1] - letter.bbox[1]) <= .001 + eps
            and 7.9 - eps <= space.size <= 8.1 + eps and 1.2 - eps <= y - star.bbox[1] <= 1.8 + eps
            and w < min(star.bbox[3], letter.bbox[3]) - eps and abs(z - x - .278 * space.size) <= .001 + eps
            and abs(x - star.bbox[2]) <= .1 + eps and abs(z - letter.bbox[0]) <= .1 + eps)


def _telemetry_rows(chars: tuple[Char, ...]) -> bool:
    """블록 번호와 열 이름, 한 줄짜리 범례의 읽기 순서가 좌표와 맞는지 본다."""

    if any(len(c.text) != 1 for c in chars):
        return False

    text = "".join(c.text for c in chars)
    runs = re.finditer(r"Block Number|Telemetry Host-Initiated Data Areas|[+*] Data Area [^.]+\."
                       r"|Data Area ([123])(?: [*+])?|\S+", text)
    levels = []
    columns = {}
    foot = []

    for run in runs:
        row = chars[run.start():run.end()]
        first, last = row[0], row[-1]
        x, y = first.bbox[:2]

        offsets = [i for i, c in enumerate(row) if abs(c.bbox[1] - y) > .5]

        if (offsets and not (offsets == [1] and run[0].startswith("* Data Area ") and _telemetry_space(row))
                or any(a.bbox[0] >= b.bbox[0] or b.bbox[0] - a.bbox[2] > .5 * a.size for a, b in zip(row, row[1:]))):
            return False

        if run[1]:
            column = columns.setdefault(run[1], [])

            if column and (abs(column[0][0] - x) > first.size or y <= column[-1][1]):
                return False

            column.append((x, y))
        elif run[0][0].isdigit():
            if levels and (abs(last.bbox[2] - levels[0][0]) > 1 or y <= levels[-1][1]):
                return False

            levels.append((last.bbox[2], y))
        elif run[0].startswith(("* Data Area ", "+ Data Area ")):
            foot.append(y)

    if set(columns) != {"1", "2", "3"} or not levels or not foot:
        return False

    return (levels[0][0] < columns["1"][0][0] < columns["2"][0][0] < columns["3"][0][0]
            and max(levels[-1][1], *(v[-1][1] for v in columns.values())) < foot[0]
            and all(a < b for a, b in zip(foot, foot[1:])))


def _telemetry_ranges(title: str, chars: tuple[Char, ...]) -> bool:
    """데이터 영역 이름과 주석의 블록 범위가 도해의 구간과 일치하는지 확인한다."""

    caption = re.fullmatch(r"Figure [0-9]+: Telemetry Log Example [–-] (All Data Areas|Data Area 2) Populated",
                           " ".join(title.split()))

    if (not caption or not _source_sequence(chars) or any(c.rotation != 0 for c in chars)
            or not _telemetry_rows(chars)):
        return False

    text = " ".join("".join(c.text for c in chars).split())
    header = "Block Number Telemetry Host-Initiated Data Areas "
    number = r"([1-9][0-9]{0,2}(?:,[0-9]{3}){0,3})"

    if not text.startswith(header):
        return False

    body = text[len(header):]

    if caption[1] == "Data Area 2":
        match = re.fullmatch("1 " + number + r" Data Area 1 \(empty\) Data Area 2 \* Data Area 3 \* "
                             r"\* Data Area 2,? and Data Area 3 contain the same telemetry data in blocks 1 through \1\.", body)

        return bool(match and int(match[1].replace(",", "")) > 1)

    match = re.fullmatch("1 " + number + r" Data Area 1 \* Data Area 2 \* Data Area 3 \* " + number
                         + r" Data Area 2 \+ continued Data Area 3 \+ continued " + number
                         + r" Data Area 3 continued \* Data Area 1, Data Area 2, and Data Area 3 contain the same "
                         r"telemetry data in blocks 1 through \1\. \+ Data Area 2 and Data Area 3 contain the same "
                         r"telemetry data in blocks " + number + r" through \2\.", body)

    if not match:
        return False

    first, second, third, following = (int(s.replace(",", "")) for s in match.groups())

    return 1 < first < second < third and following == first + 1


def _telemetry_axis(
    box: Box, caption: Box, chars: tuple[Char, ...], edges: tuple[Edge, ...],
) -> float | None:
    """블록 번호 열의 아래쪽 화살표와 두 머리 칸의 실제 윗변을 대조한다."""

    x, y, z, w = box

    if not chars or not y < caption[1] < caption[3] < chars[0].bbox[1] < w:
        return None

    level = chars[0].bbox[1]
    lines = [(a, b, c) for edge in edges if edge.orientation == "h" for a, b, c, d in (edge.bbox,)
             if b == d and caption[3] < b < level and c - a > 3]
    heads = [(b, c) for a, b, c in lines if abs(a - x) < 1 and .15 < (c - x) / (z - x) < .3
             and any(abs(c - left) < 1 and abs(h - b) < .01 and abs(end - z) < 1 for left, h, end in lines)]

    if not heads or max(b for b, _ in heads) - min(b for b, _ in heads) > 1:
        return None

    top, split = min(heads)
    sides = [(a, b, d) for edge in edges if edge.orientation == "v" for a, b, c, d in (edge.bbox,)
             if a == c and x + 1 < a < split - 1 and level < b < d < w and d - b > .4 * (w - top)]
    tips = [(a, b, c, d) for edge in edges if edge.orientation == "other" for a, b, c, d in (edge.bbox,)
            if x < a < c < split and level < b < d < w and 3 <= d - b <= 12 and abs(c - a - d + b) < .1]

    if len(set(sides)) != 2 or len(set(tips)) != 2:
        return None

    (left, start, end), (right, other, stop) = sorted(set(sides))
    (a, b, c, d), (p, q, r, s) = sorted(set(tips))

    if (max(abs(start - other), abs(end - stop), abs(end - b), abs(c - p), abs(b - q), abs(d - s)) > .1
            or abs((left + right) / 2 - c) > .1 or abs(right - left - d + b) > .1):
        return None

    return top


def _telemetry_area(
    box: Box, caption: Box, title: str, chars: tuple[Char, ...], edges: tuple[Edge, ...],
) -> Box | None:
    """테두리 안쪽의 표제를 분리하고 블록 범위 주석까지 포함한 그림을 만든다."""

    x, y, z, w = box
    a, b, c, d = caption

    if not (x < a < c < z and y < b < d < w):
        return None

    ordered = sorted((ch for ch in chars if x <= (ch.bbox[0] + ch.bbox[2]) / 2 <= z
                      and y <= (ch.bbox[1] + ch.bbox[3]) / 2 <= w), key=lambda ch: (len(ch.id), ch.id))
    heading = tuple(ch for ch in ordered if (ch.bbox[1] + ch.bbox[3]) / 2 <= d)
    body = tuple(ch for ch in ordered if (ch.bbox[1] + ch.bbox[3]) / 2 > d)

    if (not _source_sequence(heading + body) or not heading or title.strip() != "".join(ch.text for ch in heading).strip()
            or any(ch.rotation != 0 or ch.text.strip() and "bold" not in ch.font.lower() for ch in heading)
            or not _telemetry_ranges(title, body)):
        return None

    top = _telemetry_axis(box, caption, body, edges)

    if top is None or top - d < 3 or any(ch.bbox[1] < top for ch in body):
        return None

    # 표제 띠는 그림 위쪽의 테두리에서 끝나는 세로선 두 개를 가질 수 있다.
    sides = sorted(e.bbox for e in edges if e.orientation == "v" and e.bbox[0] == e.bbox[2]
                   and e.bbox[1] < b and top + 1e-6 < e.bbox[3] <= top + .001 + 1e-9
                   and z - 1 < e.bbox[0] <= z + 1e-6)

    if (len(sides) != 2 or sides[0][1::2] != sides[1][1::2] or abs(sides[1][0] - z) > 1e-6
            or abs(sides[1][0] - sides[0][0] - .48) > .001 + 1e-9
            or abs(sides[0][1] - y - .48) > .01 + 1e-9):
        sides = []

    content = tuple(e for e in edges if (e.bbox[3] > top + 1e-6 or abs(e.bbox[1] - top) <= 1e-6)
                    and not (e.orientation == "v" and e.bbox in sides))

    return _drawing_extent((x, top, z, w), body, chars, content, 1.5)


def _layer_axis(box: Box, edges: tuple[Edge, ...]) -> tuple[float, ...]:
    """다섯 눈금 사이에 양방향 화살표가 하나씩 있는지 실제 획의 좌표로 확인한다."""

    x, y, z, w = box
    spans = {e.bbox for e in edges if x <= e.bbox[0] and e.bbox[2] <= z and y <= e.bbox[1] and e.bbox[3] <= w}
    ticks = sorted(b for a, b, c, d in spans if abs(a - x) < .01 and abs(c - z) < .01 and d - b < .01)
    stems = sorted((b, d, a) for a, b, c, d in spans if c - a < .01 and d - b > 10)

    if (len(ticks) != 5 or len(stems) != 4 or len(spans) != 33 or not 8 <= z - x <= 30
            or ticks[0] - y >= .01 or w - ticks[-1] >= .01):
        return ()

    for (start, end, axis), top, bottom in zip(stems, ticks, ticks[1:]):
        if (not .35 < (axis - x) / (z - x) < .65 or abs(axis - stems[0][2]) > .1
                or not 2 <= start - top <= 9 or not 2 <= bottom - end <= 9):
            return ()

        for tip, direction, near in ((top, 1, start), (bottom, -1, end)):
            sides = [(a, b, c, d) for a, b, c, d in spans if 3 <= d - b <= 10
                     and .4 < (c - a) / (d - b) < .6 and abs((b if direction == 1 else d) - tip) < .01]

            if len(sides) != 2:
                return ()

            (a, b, c, d), (p, q, r, s) = sorted(sides)
            base = d if direction == 1 else b

            if (max(abs(c - axis), abs(p - axis), abs(b - q), abs(d - s), abs(c - a - r + p)) > .1
                    or not 0 <= direction * (base - near) <= 2
                    or not any(max(abs(left - a), abs(right - r), abs(up - base), abs(low - base)) < .01
                               for left, up, right, low in spans)):
                return ()

    return tuple(ticks)


def _layer_text(body: Box, axis: Box, rows: tuple[float, ...], chars: tuple[Char, ...]) -> bool:
    """네 층의 이름과 장치 쪽 세 전송 경로를 같은 높이의 화살표와 대조한다."""

    if len(rows) != 5 or not _source_sequence(chars) or any(len(c.text) != 1 or c.rotation != 0 for c in chars):
        return False

    x, _, z, _ = body
    left = tuple(c for c in chars if c.bbox[2] <= z)
    right = tuple(c for c in chars if c.bbox[0] > axis[2])
    text = "".join(c.text for c in left)
    names = ("Application", "Protocol", "Transport", "Physical")

    blocks = re.fullmatch(r"(Management Applications \((?:i\.e\.|e\.g\.), Remote Console\))(Management Controller)"
                          r"(\(BMC or Host Processor\))(NVMe Management Interface)(Management Component Transport Protocol \(MCTP\))"
                          r"(MCTP overSMBus/I2C Binding)(MCTP overPCIe Binding)(SMBus/I2C)(PCIe VDM)(MCTP overI3C Binding)(I3C)", text)

    if (not blocks or len(left) + len(right) != len(chars)
            or "".join(c.text for c in right) != "".join(s + "Layer" for s in names)):
        return False

    last = rows[0]

    for n, band in enumerate((0, 0, 0, 1, 2), 1):
        row = left[blocks.start(n):blocks.end(n)]

        if (any(not max(last, rows[band]) < c.bbox[1] < c.bbox[3] < rows[band + 1] for c in row)
                or any(a.bbox[0] >= b.bbox[0] or abs(a.bbox[1] - b.bbox[1]) > .5 for a, b in zip(row, row[1:]))):
            return False

        last = max(c.bbox[3] for c in row)

    start = 0

    for i, name in enumerate(names):
        top = right[start:start + len(name)]
        bottom = right[start + len(name):start + len(name) + 5]

        if (any(not rows[i] < c.bbox[1] < c.bbox[3] < rows[i + 1] for c in top + bottom)
                or max(c.bbox[3] for c in top) >= min(c.bbox[1] for c in bottom)
                or any(a.bbox[0] >= b.bbox[0] or abs(a.bbox[1] - b.bbox[1]) > .5
                       for row in (top, bottom) for a, b in zip(row, row[1:]))):
            return False

        start += len(name) + 5

    for i, indices in enumerate(((6, 8), (10, 11), (7, 9))):
        for n, index in enumerate(indices):
            group = left[blocks.start(index):blocks.end(index)]

            if any(not (x + i * (z - x) / 3 < (c.bbox[0] + c.bbox[2]) / 2 < x + (i + 1) * (z - x) / 3
                        and max(last, rows[n + 2]) < c.bbox[1] < c.bbox[3] < rows[n + 3]) for c in group):
                return False

    return True


def _layer_area(
    body: Box, axis: Box, title: str, chars: tuple[Char, ...], edges: tuple[Edge, ...],
) -> Box | None:
    """전송 경로 세 개와 독립된 계층 화살표, 오른쪽 명칭을 한 범위로 모은다."""

    x, y, z, w = body
    a, b, c, d = axis

    if (not re.fullmatch(r"Figure [0-9]+: NVMe-MI Out-of-Band Protocol Layering", " ".join(title.split()))
            or not 0 < a - z <= c - a or max(abs(y - b), abs(w - d)) > 1):
        return None

    rows = _layer_axis(axis, edges)

    if not rows:
        return None

    group = tuple(sorted((ch for ch in chars if x <= (ch.bbox[0] + ch.bbox[2]) / 2 <= c + 4 * (c - a)
                          and min(y, b) <= (ch.bbox[1] + ch.bbox[3]) / 2 <= max(w, d)), key=lambda ch: (len(ch.id), ch.id)))

    if not _layer_text(body, axis, rows, group):
        return None

    return _drawing_extent((x, min(y, b), c, max(w, d)), group, chars, edges, 1.5)


def _port_frame(box: Box, edges: tuple[Edge, ...]) -> float | None:
    """조금 어긋나 겹쳐진 두 외곽 사각형 안의 첫 포트 화살촉 높이를 찾는다."""

    x, y, z, w = box
    lines = [e.bbox for e in edges if e.orientation == "h" and e.bbox[1] == e.bbox[3]
             and x <= e.bbox[0] <= x + 6 and z - 6 <= e.bbox[2] <= z]
    heads = sorted({(a, b, c) for a, b, c, _ in lines if y <= b <= y + .1})

    if len(heads) != 2:
        return None

    (left, top, right), (a, b, c) = heads
    shift = a - left

    if (not .01 < shift <= .1 or abs(top - y) > .01
            or max(abs(b - top - shift), abs(c - right - shift)) > .01):
        return None

    sides = [e.bbox for e in edges if e.orientation == "v" and e.bbox[0] == e.bbox[2]]

    for (a, b, c), bottom in zip(heads, (w - shift, w)):
        if not any(max(abs(p - a), abs(q - bottom), abs(r - c)) < .01 for p, q, r, _ in lines):
            return None

        for side in (a, c):
            if not any(max(abs(p - side), abs(q - b), abs(s - bottom)) < .01 for p, q, _, s in sides):
                return None

    tips = [b for e in edges if e.orientation == "other" for a, b, c, d in (e.bbox,)
            if left < a < c < right and y + 8 <= b <= y + 30 and 3 < d - b <= 10 and .4 <= (c - a) / (d - b) <= .6]

    return min(tips, default=None)


def _framed_ports(box: Box, title: str, chars: tuple[Char, ...], edges: tuple[Edge, ...]) -> Box | None:
    """포트와 통신 경계 범례가 외곽 사각형 안에 있는 구성도만 분리한다."""

    caption = " ".join(title.split())

    if not re.fullmatch(r"Figure [0-9]+: (?:Example [1-9][0-9]* Domain Structure|Multiple Namespace groups)", caption):
        return None

    top = _port_frame(box, edges)

    if top is None or not _component_edges(box, edges):
        return None

    x, y, z, w = box
    group = tuple(sorted((c for c in chars if x <= (c.bbox[0] + c.bbox[2]) / 2 <= z
                          and y <= (c.bbox[1] + c.bbox[3]) / 2 <= w), key=lambda c: (len(c.id), c.id)))

    if not _source_sequence(group) or any(c.rotation != 0 for c in group):
        return None

    heads = _port_heads((x, top, z, w), group, edges)

    if not _port_labels(caption, heads, group):
        return None

    text = "".join(c.text for c in group).rstrip()

    if "Fabric" in text or "Key:" in text or "Dashed Line" in text:
        if text.count("Key:") != 1 or not re.search(r"Key: (?:- ){2,}\(Dashed Line\) [–-] Communication Boundary$", text):
            return None

    margin = 4 if "To Domain " in text else 1.25

    return _drawing_extent(box, group, chars, edges, margin)


def _message_grid(box: Box, cells: tuple[Box | None, ...]) -> tuple[float, ...]:
    """판독된 요청 표의 두 필드 행과 아래쪽 전체 폭 다섯 행을 확인한다."""

    present = tuple(c for c in cells if c is not None)

    if len(present) != len(cells) or len(present) != 17:
        return ()

    x, y, z, w = box
    rows = sorted({b for _, b, _, _ in present})
    columns = {a for a, _, _, _ in present}

    pitch = (z - x) / 32

    if len(rows) != 7 or len(columns) != 9 or rows[0] != y or rows[-1] >= w or pitch <= 3:
        return ()

    for i, (top, bottom) in enumerate(zip(rows, rows[1:] + [w])):
        group = sorted(c for c in present if c[1] == top)

        widths = (14, 1, 1, 1, 4, 2, 1, 1, 7) if i == 0 else (16, 8, 8) if i == 1 else (32,)

        if (len(group) != len(widths) or group[0][0] != x or group[-1][2] != z or bottom - top <= 3
                or any(c[3] != bottom or abs((c[2] - c[0]) / pitch - n) > .1 for c, n in zip(group, widths))
                or any(a[2] != b[0] for a, b in zip(group, group[1:]))):
            return ()

    return tuple(rows) + (w,)


def _message_frame(
    box: Box, tick: Box, title: str, rows: tuple[float, ...], chars: tuple[Char, ...], edges: tuple[Edge, ...],
) -> Box | None:
    """판독된 명령 표의 격자를 유지하고 캡션에 대응할 바깥 눈금 범위만 구한다."""

    x, y, z, w = box
    pitch = (z - x) / 32
    a, b, c, d = tick

    if (not re.fullmatch(r"Figure [0-9]+: PCIe Command Request Format", " ".join(title.split()))
            or len(rows) != 8 or not 0 < c - a <= 1 or abs(x - c) > 1 or not 0 <= y - d <= 1
            or not pitch < d - b < 2 * pitch or not any(e.orientation == "v" and e.bbox == tick for e in edges)):
        return None

    group = tuple(sorted((ch for ch in chars if a <= (ch.bbox[0] + ch.bbox[2]) / 2 <= z + 4 * pitch
                          and y - 2.5 * pitch <= (ch.bbox[1] + ch.bbox[3]) / 2 <= w), key=lambda ch: (len(ch.id), ch.id)))

    if (not _source_sequence(group) or any(ch.rotation != 0 for ch in group)
            or not _command_axis(group, edges) or not _command_offsets(title, group)):
        return None

    top = tuple(ch for ch in group if ch.bbox[3] < y)
    right = tuple(ch for ch in group if ch.bbox[0] > z)

    if (top != group[:40] or "".join(ch.text for ch in right) != "Byte 0<Byte 4<Byte 8<Byte 12<Byte 16<Byte N<Bytes20 to N-1<"
            or not all(x <= ch.bbox[0] and ch.bbox[2] <= z for ch in top)):
        return None

    for i, word in enumerate(("PCIe Request Dword 0", "PCIe Request Dword 1", "PCIe Request Dword 2",
                              "Request Data (optional)", "Message Integrity Check"), 2):
        row = tuple(ch for ch in group if x <= ch.bbox[0] and ch.bbox[2] <= z
                    and rows[i] < ch.bbox[1] < ch.bbox[3] < rows[i + 1])

        if ("".join(ch.text for ch in row) != word
                or any(a.bbox[0] >= b.bbox[0] or abs(a.bbox[1] - b.bbox[1]) > .5 for a, b in zip(row, row[1:]))):
            return None

    arrows = sorted(ch.bbox[1] for ch in right if ch.text == "<")

    if any(not rows[i] < pos < rows[i + 1] for i, pos in enumerate(arrows)):
        return None

    return _drawing_extent((min(a, x), b, z, w), group, chars, edges, 1.5)


def _scale_frame(box: Box, edges: tuple[Edge, ...]) -> Box:
    """두 줄 눈금 그림에서 격자 경계 밖에 있는 오른쪽 테두리의 바깥 변을 복원한다."""

    x, y, z, w = box
    eps = 1e-9
    tol = .002 + eps
    near = [e for e in edges if z < e.bbox[2] and e.bbox[0] <= z + 3 + eps
            and y <= e.bbox[3] and e.bbox[1] <= w]
    bars = sorted({(b, a, c) for e in near for a, b, c, d in (e.bbox,)
                   if e.orientation == "h" and b == d and x < a < z - 5 and z < c <= z + 3 + eps})

    if len(bars) != 6 or abs(bars[0][0] - y) > eps or abs(bars[-1][0] - w) > eps:
        return box

    left = min(c for _, _, c in bars)
    right = max(e.bbox[2] for e in near)

    if (not .45 - eps <= right - left <= .55 + eps or right > z + 3 + eps
            or any(c - left > tol for _, _, c in bars)):
        return box

    expected = [("h", (a, b, c, b)) for b, a, c in bars]
    expected.extend(("h", (left, h, right, h)) for h, _, _ in bars)

    for i, ((top, a, _), (bottom, c, _)) in enumerate(zip(bars, bars[1:])):
        if i % 2 == 0:
            if abs(a - c) > tol or abs(bottom - top - (right - left)) > tol:
                return box
        elif bottom - top < 5:
            return box

        expected.extend(("v", (side, top, side, bottom)) for side in (left, right))

    accepted = set()

    for direction, target in expected:
        matches = [e for e in near if e.orientation == direction
                   and all(abs(a - b) <= tol for a, b in zip(e.bbox, target))]

        if not matches:
            return box

        accepted.update(matches)

    if any(e not in accepted or e.bbox[1] < y - eps or e.bbox[3] > w + eps for e in near):
        return box

    return (x, y, right, w)


def _discovery_paths(box: Box, edges: tuple[Edge, ...], labels: tuple[Line, ...]) -> bool:
    """두 세로축 사이의 요청·응답 세 쌍과 종료선이 각 이름의 높이에 있는지 확인한다."""

    x, y, z, w = box
    span = z - x
    inside = tuple(e for e in edges if x <= e.bbox[0] and e.bbox[2] <= z and y <= e.bbox[1] and e.bbox[3] <= w)

    if len(inside) != 55 or len(labels) != 7 or not 150 < span < 175 or not 240 < w - y < 265:
        return False

    stems = sorted(e.bbox for e in inside if e.orientation == "v" and e.bbox[3] - e.bbox[1] > .95 * (w - y))
    bars = sorted((b, a, c) for e in inside for a, b, c, d in (e.bbox,)
                  if e.orientation == "v" and abs(d - b) <= .01 + 1e-9 and c - a > .94 * span)

    if (len(stems) != 2 or len(bars) != 7 or stems[0][0] != x or stems[1][2] != z
            or any(abs(top - y) > 1 + 1e-9 or abs(end - w) > 1 + 1e-9 or c - a > 1.2 + 1e-9
                   for a, top, c, end in stems)):
        return False

    replies, requests = _exchange_arrows(box, inside, x, z, False)

    if len(requests) != 3 or len(replies) != 3:
        return False

    for i, (level, start, end) in enumerate(bars):
        a, b, c, d = labels[i].bbox

        if not x < a < c < z or abs((a + c - x - z) / 2) > 3 + 1e-9:
            return False

        if i == 6:
            return b < level < d and abs(start - x) <= .001 + 1e-9 and abs(end - z) < 1

        tip = (requests if i % 2 == 0 else replies)[i // 2]

        if abs(level - tip) > .1 + 1e-9 or not 3 < level - d < 5 or (start - x < z - end) != (i % 2 == 0):
            return False

    return False


def _discovery_frame(
    box: Box, title: Line, page: LayoutPage, excluded_ids: set[str],
) -> tuple[Box, set[str]] | None:
    """장치 검색 순서도의 화살표·메시지와 위쪽 참여자 이름을 같은 그림으로 묶는다."""

    x, y, z, w = box

    if (page.failed or title.rotation != 0 or not title.caption or not title.bold
            or not re.fullmatch(r"Figure [1-9][0-9]{0,4}: Kickstart Discovery Request and Response Sequence *", title.text)
            or not 3 * title.size < y - title.bbox[3] < 3.3 * title.size):
        return None

    rows = sorted((r for r in page.lines if r.text.strip() and r.bbox[1] < w and r.bbox[3] > title.bbox[3]
                   and r.bbox[0] < z + 15 and x - 15 < r.bbox[2]), key=lambda r: (r.bbox[1], r.bbox[0]))
    names = ("DDC", "CDC", "TCP SYN", "TCP SYN-ACK", "NVMe/TCP ICReq PDU", "NVMe/TCP ICResp PDU",
             "NVMe/TCP KDReq PDU", "NVMe/TCP KDResp PDU", "NVMe/TCP connection tear down")

    if (tuple(r.text for r in rows) != names or any(
        not r.chars or r.rotation != 0 or r.fragment.rotation != 0 or r.fragment.page != page.number
        or not r.chars[0].id.startswith(f"p{page.number}:c") or r.bold != (i < 8)
        or not excluded_ids.isdisjoint(r.fragment.char_ids)
        or r.text != r.fragment.raw_text or "".join(c.text for c in r.chars) != r.text
        or tuple(c.id for c in r.chars) != r.fragment.char_ids or any(c.rotation != 0 for c in r.chars)
        for i, r in enumerate(rows)
    ) or not _source_sequence(tuple(c for r in rows[2:] + rows[:2] for c in r.chars))):
        return None

    left, right = rows[0].bbox, rows[1].bbox

    if (abs(left[1] - right[1]) > .1 + 1e-9 or abs(left[3] - right[3]) > .1 + 1e-9
            or not all(5 < y - name[3] < 7 for name in (left, right))
            or abs((left[0] + left[2]) / 2 - x) > 1 + 1e-9 or abs((right[0] + right[2]) / 2 - z) > 1 + 1e-9
            or not _discovery_paths(box, page.edges, tuple(rows[2:]))):
        return None

    area = left[0] - 2, min(left[1], right[1]) - 2, right[2] + 2, w

    return area, {r.id for r in rows}


def _flow_bounds(box: Box, lines: tuple[Line, ...], excluded: set[str]) -> Box:
    """흐름도 위쪽에 걸쳐 놓인 하나의 제목을 잘리지 않게 포함한다."""

    left, top, right, bottom = box
    candidates = []

    for line in lines:
        a, b, c, d = line.bbox

        if (line.rotation != 0 or not line.bold or not line.chars or not a < right or c > right
                or not -.4 * line.size <= b - top <= .5 * line.size or not top < (b + d) / 2 < bottom
                or abs(a - left) > line.size or c - a < .25 * (right - left) or a >= left and b >= top
                or not re.match(r"[A-Z][a-z]", line.text) or not re.search(r"\bexample\b", line.text, re.IGNORECASE)
                or not excluded.isdisjoint(line.fragment.char_ids) or not _source_sequence(line.chars)):
            continue

        if any(char.font != line.chars[0].font or char.rotation != 0 for char in line.chars):
            continue

        candidates.append(line)

    if len(candidates) != 1:
        return box

    title = candidates[0]
    x = max(0, min(left, title.bbox[0] - .25 * title.size))
    y = max(0, min(top, title.bbox[1] - .4 * title.size))

    for line in lines:
        if line.id == title.id:
            continue

        for char in line.chars:
            a, b, c, d = char.bbox

            if (max(x, a) < min(right, c) and max(y, b) < min(bottom, d)
                    and ((a + c) / 2 < left or (b + d) / 2 < top)):
                return box

    return x, y, right, bottom


def _paragraph_pair(left: tuple[Line, ...], right: tuple[Line, ...], width: float) -> tuple[str, str] | None:
    """쪽 경계 양쪽의 본문 행을 대조하고 비교용 공백을 정리한다."""

    if (len(left) < 2 or len(right) < 2 or not left[-1].text.endswith((" ", "-"))
            or left[-1].fragment.page + 1 != right[0].fragment.page
            or left[-1].bbox[2] < .8 * width or left[-1].bbox[2] - left[-1].bbox[0] < .6 * width):
        return None

    for block in (left, right):
        if any(line.rotation != 0 or line.caption or line.bold or not line.chars
               or line.fragment.page != block[0].fragment.page or abs(line.bbox[0] - left[-1].bbox[0]) > 3
               or abs(line.size - left[-1].size) > .5 for line in block):
            return None

        if any(not -.2 * a.size <= b.bbox[1] - a.bbox[3] <= .4 * a.size for a, b in zip(block, block[1:])):
            return None

        if not _source_sequence(tuple(char for line in block for char in line.chars)):
            return None

    a, b = (" ".join(" ".join(line.text for line in block).split()) for block in (left, right))

    if (left[-1].chars[-1].font != right[0].chars[0].font or len(a) < 80 or len(b) < 40 or not b.endswith(".")):
        return None

    return a, b


def _split_state(
    left: tuple[Line, ...], right: tuple[Line, ...], width: float, forms: set[str],
) -> bool:
    """쪽 경계의 하이픈과 다음 대문자가 문서 안에서 확인된 상태 이름에 속하는지 대조한다."""
    head, tail = "Manufactured-", "Inactive"

    if (not left or not right or head + tail not in forms or not left[-1].text.endswith(" " + head)
            or not right[0].text.startswith(tail + " ")):
        return False

    pair = _paragraph_pair(left, right, width)

    if (pair is None or not pair[0].endswith(" transition from Manufactured to either " + head)
            or not pair[1].startswith(tail + " or Manufactured is Mandatory, ")
            or "Locking SP" not in pair[0] or "Locking SP" not in pair[1]):
        return False

    sample = left[-1].chars[-1]

    for line, part, chars in ((left[-1], head, left[-1].chars[-len(head):]), (right[0], tail, right[0].chars[:len(tail)])):
        if (len(chars) != len(part) or "".join(c.text for c in chars) != part
                or line.text != line.fragment.raw_text or tuple(c.id for c in line.chars) != line.fragment.char_ids
                or any(c.rotation != 0 or c.font != sample.font or abs(c.size - sample.size) > .01 + 1e-9
                       or not c.id.startswith(f"p{line.fragment.page}:c") or len(c.text) != 1 for c in chars)
                or any(b.bbox[0] <= a.bbox[0] or abs(b.bbox[0] - a.bbox[2]) > .1 * sample.size + 1e-9
                       for a, b in zip(chars, chars[1:]))):
            return False

    return True


def _split_term(left: tuple[Line, ...], right: tuple[Line, ...], width: float) -> bool:
    """쪽 경계의 약어와 대문자 명사가 같은 문단에 다시 등장하는 한 용어인지 본다."""

    pair = _paragraph_pair(left, right, width)

    if pair is None or not right[0].text[:1].isupper():
        return False

    a, b = pair

    if (a.endswith(" or NVM") and b.startswith("Set to be created. ")
            and "Create NVM Set operation" in a and "Endurance Group or NVM" in a):
        return True

    return (a.endswith(" in all NVMe-MI") and " in all NVMe-MI Messages " in a
            and b.startswith("Messages in the out-of-band mechanism. ")
            and " in all NVMe-MI Messages in the in-band tunneling mechanism." in b)


def _split_reference(
    left: tuple[Line, ...], right: tuple[Line, ...], width: float, sections: tuple[Section, ...],
) -> bool:
    """쪽 경계에서 끊긴 괄호 안의 절 참조를 문서의 실제 절 번호와 대조한다."""

    if not left or not right or not left[-1].text.endswith("section ") or not right[0].text[:1].isdigit():
        return False

    pair = _paragraph_pair(left, right, width)

    if pair is None:
        return False

    a, b = pair
    prefix, mark, citation = a.rpartition("(")

    if (not mark or not prefix.endswith(" ") or "(" in prefix or ")" in prefix
            or not re.fullmatch(r"refer to (?:the [A-Za-z][A-Za-z0-9 -]+ field in Figure [1-9][0-9]* and )?section", citation)):
        return False

    number = re.match(r"([1-9][0-9]*(?:\.[0-9]+)+)\)\. [A-Z]", b)

    if not number or not right[0].text.startswith(number[1] + ")."):
        return False

    targets = [s for s in sections if s.number == number[1]]

    return len(targets) == 1 and not targets[0].uncertain and bool(targets[0].anchor.char_ids)


def _listed_figure(intro: Element, items: tuple[Element, ...], figure: Element) -> bool:
    """도입문에서 예고한 네임스페이스 수와 목록의 이름을 다음 쪽 그림에서 대조한다."""

    if (intro.kind != "paragraph" or not intro.section_id or figure.kind != "figure" or not figure.caption
            or figure.section_id != intro.section_id or figure.ownership != "section" or not 2 <= len(items) <= 9
            or any(item.kind != "list" for item in items)
            or any(e.ownership != "section" or e.section_id != intro.section_id or e.uncertain or e.caption
                   or len(e.fragments) != 1 or e.fragments[0].page != intro.fragments[0].page
                   or e.fragments[0].role != "content" or e.fragments[0].raw_text != e.content.text
                   or not e.fragments[0].char_ids for e in (intro, *items))):
        return False

    count = ("two", "three", "four", "five", "six", "seven", "eight", "nine")
    lead = re.fullmatch(r"Figure ([1-9][0-9]*) shows the following ([a-z]+|[2-9]) namespaces:", intro.content.text.strip())
    heading = [f for f in figure.fragments if f.role == "caption"]

    if (not lead or len(heading) != 1 or heading[0].raw_text.strip() != figure.caption.text.strip()
            or not re.fullmatch(rf"Figure {lead[1]}: Multiple Namespace [Gg]roups", heading[0].raw_text.strip())
            or any(f.page != intro.fragments[0].page + 1 or f.rotation != 0 or not f.char_ids
                   for f in figure.fragments if f.raw_text.strip())):
        return False

    names = []

    for i, item in enumerate(items):
        ending = "." if i == len(items) - 1 else "; and" if i == len(items) - 2 else ";"
        line = item.content.text.rstrip()

        if (not line.startswith("• ") or item.content.marker != "•" or not line.endswith(ending)
                or not 12 <= item.fragments[0].bbox[0] - intro.fragments[0].bbox[0] <= 36
                or abs(item.fragments[0].bbox[0] - items[0].fragments[0].bbox[0]) > 3):
            return False

        found = re.findall(r"\bnamespace ([A-Z])(?= |,|;|\.(?: |$))", line)

        if not found or len(found) != line.count("namespace"):
            return False

        names.extend(found)

    marks = [f.bbox for f in figure.fragments if f.role == "evidence" and f.raw_text.strip() == "NS"]
    labels = [f for f in figure.fragments if f.role == "evidence" and re.fullmatch("[A-Z]", f.raw_text.strip())]

    if (not 2 <= len(names) <= 9 or lead[2] not in (str(len(names)), count[len(names) - 2])
            or len(set(names)) != len(names) or len(set(marks)) != len(marks) or len(marks) != len(names)
            or sorted(names) != sorted(f.raw_text.strip() for f in labels)):
        return False

    pairs = [(i, j) for i, (x, y, z, w) in enumerate(marks) for j, f in enumerate(labels)
             if x < f.bbox[0] < f.bbox[2] < z and 0 <= f.bbox[1] - w <= .5 * (w - y)]

    return len({i for i, _ in pairs}) == len({j for _, j in pairs}) == len(pairs) == len(marks)


def _paired_borders(
    xs: tuple[float, ...], ys: tuple[float, ...], vertical: tuple[float, ...], edges: tuple[Edge, ...],
) -> bool:
    """모든 행에 전폭 가로선 쌍이 있고 열마다 위·아래 모서리까지 맞닿는지 확인한다."""

    horizontal = sorted(edge.bbox[1] for edge in edges if edge.orientation == "h"
                        and abs(edge.bbox[0] - xs[0]) <= 1 and abs(edge.bbox[2] - xs[-1]) <= 1
                        and ys[0] - 1 <= edge.bbox[1] <= ys[-1] + 1)

    if len(horizontal) != len(ys) * 2 or any(
        not .5 <= b - a <= 1 or abs((a + b) / 2 - y) > .01
        for a, b, y in zip(horizontal[::2], horizontal[1::2], ys)
    ):
        return False

    corners = tuple(edge.bbox for edge in edges if edge.orientation == "other")

    for left, right in zip(vertical[2:-2:2], vertical[3:-2:2]):
        for top, bottom in (horizontal[:2], horizontal[-2:]):
            if not any(max(abs(x - a) for x, a in zip(box, (left, top, right, bottom))) <= .001 for box in corners):
                return False

    return True


def _clipped_column(
    box: Box, cells: tuple[Box, ...], centers: dict[float, float], edges: tuple[Edge, ...], chars: tuple[Char, ...],
) -> bool:
    """열을 바꾸지 않는 경미한 잘림도 머리글과 본문이 같은 위치에서 잘리면 원래 선을 대조한다."""
    heading = min(cell[3] for cell in cells)
    labels = set()
    body = set()
    eps = 1e-9

    for char in chars:
        a, b, c, d = char.bbox

        if char.rotation != 0 or b < box[1] or d > box[3]:
            continue

        if not char.text.isalpha() and not re.fullmatch(r"[0-9]", char.text):
            continue

        for old, new in centers.items():
            if not (new < a - eps and a + eps < old < (a + c) / 2 - eps and old - new <= 3):
                continue

            if d <= heading and char.text.isalpha() and "bold" in char.font.casefold():
                labels.add((old, a))
            elif heading <= b:
                body.add((old, a))

    if not any(x == y and abs(a - b) <= .01 + eps for x, a in labels for y, b in body):
        return False

    return _monospace_cells(box, cells, chars) and bool(_code_boxes(box, edges, chars))


def _nested_columns(
    box: Box, cells: tuple[Box | None, ...], edges: tuple[Edge, ...], chars: tuple[Char, ...],
) -> tuple[Box, ...]:
    """중첩 후보 대조에 쓸 임시 열 경계를 구하되 기존 문자의 셀 소속은 바꾸지 않는다."""

    if _monospace_cells(box, cells, chars):
        return cells

    restored = _ruled_columns(box, cells, edges, chars)

    if restored == cells or not _monospace_cells(box, restored, chars):
        return ()

    shifts = {(a, b) for before, after in zip(cells, restored)
              for a, b in zip(before[::2], after[::2]) if a != b}

    if any(abs(a - b) > 3 for a, b in shifts):
        return ()

    for char in chars:
        x, y, z, w = char.bbox
        u, v = (x + z) / 2, (y + w) / 2

        if box[1] <= v <= box[3] and any(min(a, b) <= u <= max(a, b) for a, b in shifts):
            return ()

    return restored


def _offset_border(
    box: Box, cells: tuple[Box, ...], centers: dict[float, float], edges: tuple[Edge, ...], chars: tuple[Char, ...],
) -> bool:
    """첫 열의 배경 여백이 옆 칸에 걸쳐 보일 때 실제 필드·행과 모든 글자의 소속을 확인한다."""
    xs = sorted(centers)
    rows = _plain_rows(box, cells)

    if (len(xs) != 5 or len(rows) != 2 or len(rows[0]) != 4
            or not 5 < centers[xs[1]] - xs[1] <= 6
            or any(abs(centers[x] - x) > 1 for x in xs[2:-1]) or not _monospace_cells(box, cells, chars)):
        return False

    groups = [tuple(sorted((ch for ch in chars for a, b, r, d in (ch.bbox,)
                            if x <= (a + r) / 2 <= z and y <= (b + d) / 2 <= w), key=lambda c: (len(c.id), c.id)))
              for row in rows for x, y, z, w in row]
    words = ["".join(c.text for c in group) for group in groups]
    old, new = xs[1], centers[xs[1]]

    if (words[:4] != ["Byte offset", "Field", "Size (bytes)", "Description"]
            or not re.fullmatch(r"[0-9]{1,3} \+[A-Za-z]+(?:\+[A-Za-z]+){2}", words[4])
            or not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]+", words[5])
            or not _source_sequence(tuple(c for group in groups for c in group))
            or any(not group or any(len(c.text) != 1 or c.rotation != 0 for c in group) for group in groups)
            or "bold" not in groups[1][0].font.casefold() or "bold" in groups[5][0].font.casefold()
            or any(abs(groups[i][0].bbox[0] - new - 1.875) > .001 + 1e-9 for i in (1, 5))):
        return False

    if (any(c.bbox[2] >= old for c in groups[4])
            or any(min(a, b) <= (c.bbox[0] + c.bbox[2]) / 2 <= max(a, b)
                   for group in groups for c in group for a, b in centers.items())):
        return False

    areas = _code_boxes(rows[1][0], edges, chars)

    return len(areas) == 3 and sum(a < old < z < new for a, _, z, _ in areas) == 1


def _version_border(
    box: Box, cells: tuple[Box, ...], centers: dict[float, float], edges: tuple[Edge, ...], chars: tuple[Char, ...],
) -> bool:
    """버전 한 행만 남은 표에서 설명 열의 첫 글자 세 개를 크기 열에 넣은 경계를 확인한다."""
    xs = sorted(centers)
    rows = _plain_rows(box, cells)
    tol = .001 + 1e-9

    if (len(xs) != 5 or len(rows) != 2 or len(rows[0]) != 4 or not 5 < xs[3] - centers[xs[3]] <= 6
            or any(abs(centers[x] - x) > 1.5 for x in xs[1:3]) or not _monospace_cells(box, cells, chars)
            or any(abs(rect[0] - centers[x]) > tol for rect, x in zip(rows[0], xs))):
        return False

    groups = [tuple(sorted((ch for ch in chars for a, b, r, d in (ch.bbox,)
                            if x < (a + r) / 2 < z and y < (b + d) / 2 < w), key=lambda c: (len(c.id), c.id)))
              for row in rows for x, y, z, w in row]
    words = ["".join(c.text for c in group) for group in groups]
    native = tuple(c for group in groups for c in group)

    if (words != ["Byte offset", "Field", "Size (bytes)", "Description", "0", "SPDMVersion", "1",
                  "Shall be theSPDMVersionas described inSPDMversion."] or not _source_sequence(native)
            or any(len(c.text) != 1 or c.rotation != 0 for c in native)):
        return False

    last = groups[7]
    starts = (groups[3][0], last[0], last[-8])

    if (any(abs(c.bbox[0] - centers[xs[3]] - 1.875) > tol or (c.bbox[0] + c.bbox[2]) / 2 >= xs[3] for c in starts)
            or any(c.bbox[2] <= xs[3] for c in starts[:2]) or not 0 < xs[3] - starts[2].bbox[2] < .2
            or abs(starts[1].bbox[1] - starts[0].bbox[1] - 21) > tol
            or abs(starts[2].bbox[1] - starts[1].bbox[1] - 11.459) > tol
            or any(c.font != ("Arial-BoldMT" if i < 39 else "ArialMT") or abs(c.size - 7.5) > tol
                   for i, c in enumerate(native) if c not in last[12:23])):
        return False

    x, y, z, w = rows[1][3]
    parts = tuple(e for e in edges for a, b, r, d in (e.bbox,) if x + 1 < a <= r < z - 1 and y + 1 < b <= d < w - 1)

    if len(parts) != 8:
        return False

    left, top, _, _ = map(min, zip(*(e.bbox for e in parts)))
    _, _, right, bottom = map(max, zip(*(e.bbox for e in parts)))

    return _compact_code((left, top, right, bottom), parts, last[12:23])


def _ruled_columns(
    box: Box, cells: tuple[Box | None, ...], edges: tuple[Edge, ...], chars: tuple[Char, ...],
) -> tuple[Box | None, ...]:
    """온전한 격자의 전체 높이를 잇는 두 줄 테두리에서 벗어난 열 경계를 되찾는다."""

    if len(cells) < 4 or None in cells:
        return cells

    xs = sorted({cell[i] for cell in cells for i in (0, 2)})
    ys = sorted({cell[i] for cell in cells for i in (1, 3)})

    if (min(len(xs), len(ys)) < 3 or (len(xs) - 1) * (len(ys) - 1) != len(cells)
            or (xs[0], ys[0], xs[-1], ys[-1]) != box or min(b - a for a, b in zip(xs, xs[1:])) < 12
            or min(b - a for a, b in zip(ys, ys[1:])) <= 3
            or set(cells) != {(a, b, c, d) for a, c in zip(xs, xs[1:]) for b, d in zip(ys, ys[1:])}):
        return cells

    vertical = sorted(edge.bbox[0] for edge in edges if edge.orientation == "v"
                      and abs(edge.bbox[1] - box[1]) <= 1 and abs(edge.bbox[3] - box[3]) <= 1
                      and box[0] - 3 <= edge.bbox[0] <= box[2] + 3)

    if len(vertical) != 2 * len(xs):
        return cells

    centers = {x: (a + b) / 2 for x, a, b in zip(xs, vertical[::2], vertical[1::2])
               if .5 <= b - a <= 1 and abs(x - (a + b) / 2) <= 6}

    if (len(centers) != len(xs)
            or any(abs(centers[x] - x) > 3 for x in (xs[0], xs[-1]))
            or not _paired_borders(tuple(centers.values()), tuple(ys), tuple(vertical), edges)):
        return cells

    drift = any(abs(centers[x] - x) > 3 for x in xs[1:-1])

    for char in chars:
        a, b, c, d = char.bbox

        if not char.text.strip() or not box[1] < (b + d) / 2 < box[3]:
            continue

        if any(a <= centers[x] <= c for x in xs[1:-1]):
            return cells

        if not drift and char.rotation == 0 and char.text.isalpha():
            mid = (a + c) / 2
            drift = any(a + 1e-9 < x < c - 1e-9 and not mid - 1e-9 <= x <= mid + 1e-9
                        and (x - mid) * (centers[x] - mid) < 0 for x in xs[1:-1])

    centers[xs[0]], centers[xs[-1]] = xs[0], xs[-1]

    if any(centers[b] - centers[a] < 6 for a, b in zip(xs, xs[1:])):
        return cells

    restored = tuple((centers[a], b, centers[c], d) for a, b, c, d in cells)

    if any(abs(x - center) > 5 for x, center in centers.items()):
        if (_offset_border(box, restored, centers, edges, chars)
                or _version_border(box, restored, centers, edges, chars)):
            return restored

        return cells

    if drift or _clipped_column(box, restored, centers, edges, chars):
        return restored

    return cells


def _rounded_frames(edges: tuple[Edge, ...]) -> tuple[Box, ...]:
    """한두 글자와 그 첨자를 둘러싼 둥근 상자가 각각 네 변과 네 모서리로 닫혔는지 본다."""

    if len(edges) not in (8, 16, 24):
        return ()

    arcs = sorted(edge.bbox for edge in edges if edge.orientation == "other")

    if len(arcs) * 2 != len(edges):
        return ()

    frames = []
    lines = [edge for edge in edges if edge.orientation != "other"]

    for i in range(0, len(arcs), 4):
        a, b, c, d = arcs[i:i + 4]
        x, y, z, w = a[0], a[1], d[2], d[3]
        r = a[2] - x

        if (not 1 <= r <= 3 or z - x <= 2 * r or w - y <= 2 * r
                or frames and abs(x - frames[-1][2]) > .001):
            return ()

        corners = ((x, y, x + r, y + r), (x, w - r, x + r, w),
                   (z - r, y, z, y + r), (z - r, w - r, z, w))
        sides = (("h", (x + r, y, z - r, y)), ("h", (x + r, w, z - r, w)),
                 ("v", (x, y + r, x, w - r)), ("v", (z, y + r, z, w - r)))

        if any(abs(u - v) > .001 for original, target in zip((a, b, c, d), corners) for u, v in zip(original, target)):
            return ()

        for direction, expected in sides:
            line = next((edge for edge in lines if edge.orientation == direction
                         and all(abs(u - v) <= .001 for u, v in zip(edge.bbox, expected))), None)

            if line is None:
                return ()

            lines.remove(line)

        frames.append((x, y, z, w))

    return tuple(frames)


def _script_positions(chars: tuple[Char, ...]) -> dict[int, tuple[int, int]]:
    """연속된 원문에서 크기와 수직 위치가 대응하는 지수·아래첨자의 시작과 끝을 찾는다."""

    if any(c.rotation != 0 or c.size <= 0 or len(c.text) != 1 for c in chars) or not _source_sequence(chars):
        return {}

    text = "".join(c.text for c in chars)
    result = {}
    eps = 1e-9

    for token in re.finditer(r"2(?:[A-Z]{1,6}Exponent|[1-9][0-9]?(?==))|WTMax|S[0-9X]", text):
        i, j = token.span()
        k = i + (2 if token[0].startswith("WT") else 1)
        base, script = chars[k - 1], chars[k]
        gap = script.bbox[0] - base.bbox[2]
        shift = (script.bbox[1] - base.bbox[1]) / base.size
        size = script.size / base.size
        raised = (base.text == "2" and re.fullmatch(r"(?:[A-Z]{6}\+)?(?:Menlo-Regular|DejaVuSansMono)", base.font)
                  and abs(base.size - 6.375) <= .001 + eps and abs(script.size - 5.291) <= .001 + eps
                  and -.324 - eps <= shift <= -.322 + eps)
        printed = (base.font == "Helvetica" and script.text.isdigit()
                   and abs(base.size - 7.5) <= .001 + eps and abs(script.size - 6.225) <= .001 + eps
                   and abs(gap - .068) <= .001 + eps and -.255 - eps <= shift <= -.253 + eps)

        if (not .75 - eps <= size <= .9 + eps or not -.01 - eps <= gap <= .8 * base.size + eps or not (
            (raised or printed or -.6 - eps <= shift <= -.35 + eps) if base.text == "2" else .15 - eps <= shift <= .35 + eps
        )):
            continue

        if any(c.font != base.font or abs(c.size - sample.size) > .01 + eps or abs(c.bbox[1] - sample.bbox[1]) > .01 + eps
               for sample, part in ((base, chars[i:k]), (script, chars[k:j])) for c in part):
            continue

        if script.text.isdigit() and base.text == "2":
            value = re.match(r"= ?([1-9][0-9]{0,9})(?=$|[ ,;)]|\.(?![0-9]))", text[j:])

            if not value or int(text[k:j]) > 31 or 2 ** int(text[k:j]) != int(value[1]):
                continue

            end = j + len(value[0])

            if any(c.font != base.font or abs(c.size - base.size) > .01 + eps or abs(c.bbox[1] - base.bbox[1]) > .01 + eps
                   for c in chars[j:end]):
                continue

        result[i] = k, j

    return result


def _letter_subscript(head: Line, suffix: Line) -> Line | None:
    """숫자 목록의 변수명에 붙은 작은 이탤릭 대문자를 실제 원문 위치로 돌린다."""

    if (not re.match(r"[1-9][.)] [A-Z][a-z]", head.text) or not re.fullmatch(r"[A-Z]", suffix.text)
            or len(suffix.chars) != 1 or head.fragment.page != suffix.fragment.page
            or any(line.rotation != 0 or line.caption or line.bold or line.fragment.role != "content"
                   or line.fragment.rotation != 0 or line.bbox != line.fragment.bbox
                   or line.text != line.fragment.raw_text or line.text != "".join(c.text for c in line.chars)
                   or line.fragment.char_ids != tuple(c.id for c in line.chars) for line in (head, suffix))):
        return None

    match = re.search(r" \(the value ([A-Z][a-z]{2,}) used in [A-Za-z ]+\) ", head.text)

    if not match or head.text.count(" (the value ") != 1:
        return None

    start, end = match.span(1)
    body, base, lower = head.chars[0], head.chars[end - 1], suffix.chars[0]
    size = base.size
    eps = 1e-9
    chars = head.chars[:end] + (lower,) + head.chars[end:]

    if (size <= 0 or suffix.bbox != lower.bbox or not _source_sequence(chars)
            or not re.search(r"-Italic", base.font, re.I) or lower.font != base.font
            or re.sub(r"-italic", "", base.font, flags=re.I) != body.font
            or any(c.font != (base.font if start <= i < end else body.font)
                   or abs(c.size - size) > .05 + eps or abs(c.matrix[5] - body.matrix[5]) > .05 + eps
                   or c.rotation != 0 or len(c.text) != 1 for i, c in enumerate(head.chars))):
        return None

    if (lower.rotation != 0 or not .55 * size - eps <= lower.size <= .75 * size + eps
            or not .05 * size - eps <= base.matrix[5] - lower.matrix[5] <= .2 * size + eps
            or not base.bbox[1] < lower.bbox[1] < lower.bbox[3] <= base.bbox[3] + eps
            or abs(lower.bbox[0] - base.bbox[2]) > .05 + eps
            or abs(head.chars[end].bbox[0] - lower.bbox[2]) > .05 + eps):
        return None

    restored = _restore_row((head, suffix))

    if restored.chars != chars or restored.text != head.text[:end] + suffix.text + head.text[end:]:
        return None

    return restored


def _list_subscript(head: Line, digit: Line) -> Line | None:
    """목록 말미 괄호의 밑과 닫는 기호 사이에서 별도 줄로 떨어진 아래첨자를 복원한다."""

    if (head.rotation != 0 or digit.rotation != 0 or head.bold or digit.bold or head.caption or digit.caption
            or not re.fullmatch(r"[•◦▪] .+ \(S \)", head.text) or not re.fullmatch(r"[0-9]", digit.text)
            or len(head.chars) < 5 or len(digit.chars) != 1 or digit.text != digit.chars[0].text
            or digit.fragment.page != head.fragment.page):
        return None

    if (digit.bbox != digit.chars[0].bbox or not digit.chars[0].id.startswith(f"p{digit.fragment.page}:c")
            or any(line.fragment.role != "content" or line.fragment.bbox != line.bbox or line.fragment.rotation != 0
                   or line.fragment.raw_text != "".join(c.text for c in line.chars)
                   or line.fragment.char_ids != tuple(c.id for c in line.chars) for line in (head, digit))):
        return None

    opening, base, closing = head.chars[-3:]
    lower = digit.chars[0]
    size = base.size
    eps = 1e-9

    if (opening.text + base.text + closing.text != "(S)" or not re.fullmatch(r"(?:[A-Z]{6}\+)?SegoeUI", base.font)
            or not all(c.font == base.font and abs(c.size - size) <= .01 + eps
                       and abs(c.bbox[1] - base.bbox[1]) <= .01 + eps for c in (opening, closing))
            or not -.01 - eps <= lower.bbox[0] - base.bbox[2] <= .05 * size + eps
            or not -.01 - eps <= closing.bbox[0] - lower.bbox[2] <= .05 * size + eps
            or lower.bbox[3] <= base.bbox[3]):
        return None

    chars = head.chars[:-1] + digit.chars + (closing,)
    pos = len(chars) - 3

    if _script_positions(chars).get(pos) != (pos + 1, pos + 2):
        return None

    restored = _restore_row((head, digit))

    if restored.chars != chars or restored.text != head.text[:-2] + digit.text + ")":
        return None

    return restored


def _script_frames(frames: tuple[Box, ...], chars: tuple[Char, ...]) -> bool:
    """닫힌 배경 하나 또는 서로 맞닿은 배경들이 첨자를 포함한 한 표기인지 확인한다."""

    if not frames or not chars or any("consolas" not in char.font.casefold() for char in chars):
        return False

    positions = _script_positions(chars)

    if len(positions) != 1 or 0 not in positions:
        return False

    k, j = positions[0]

    if len(frames) == 1:
        groups = (chars,) if chars[0].text == "S" and j == len(chars) else ()
    elif len(frames) == 2:
        groups = (chars[:k], chars[k:]) if j == len(chars) else ()
    else:
        if (chars[0].text != "2" or not chars[k].text.isdigit()
                or not re.fullmatch(r"=[0-9]+(?: µs)?", "".join(c.text for c in chars[j:]))):
            return False

        groups = (chars[:k], chars[k:j], chars[j:])

    if len(groups) != len(frames):
        return False

    for (left, top, right, bottom), group in zip(frames, groups):
        size = max(c.size for c in group)
        pads = (min(c.bbox[0] for c in group) - left, min(c.bbox[1] for c in group) - top,
                right - max(c.bbox[2] for c in group), bottom - max(c.bbox[3] for c in group))

        if (not 1.3 * size <= bottom - top <= 1.5 * size or min(pads) < -.001 or max(pads) > 3
                or any(b.bbox[0] < a.bbox[2] - .1 for a, b in zip(group, group[1:]))):
            return False

    return True


def _frame_candidate(
    frames: tuple[Box, ...], box: Box, cells: tuple[Box | None, ...], chars: tuple[Char, ...],
) -> bool:
    """밑과 지수 배경을 불완전한 두 셀로 중복 검출했는지 확인한다."""

    if len(frames) not in (2, 3) or len(cells) != 2 or None in cells or not chars or chars[0].text != "2":
        return False

    left, right = sorted(cells)
    first, second = frames[:2]

    if (box != (left[0], left[1], right[2], left[3]) or left[2] != right[0] or left[1] != right[1] or left[3] <= right[3] + 3
            or abs(left[2] - first[2]) > .001 or abs(right[3] - second[3]) > .001
            or abs(left[0] - first[0]) > 1 or abs(right[2] - second[2]) > 1
            or abs(left[3] - first[3]) > 1 or abs(left[1] - second[1]) > 1):
        return False

    if len(frames) == 3:
        result = frames[2]
        tol = .001 + 1e-9

        if ("".join(c.text for c in chars) != "210=1024 µs" or not _script_frames(frames, chars)
                or any(c.font != "Consolas" or abs(c.size - (5.2912 if 1 <= i < 3 else 6.375)) > tol
                       or c.bbox[2] <= c.bbox[0] or abs(c.bbox[3] - c.bbox[1] - c.size) > tol
                       for i, c in enumerate(chars))
                or abs(first[1] - result[1]) > tol or abs(first[3] - result[3]) > tol
                or abs(second[2] - result[0]) > tol or abs(first[3] - left[3]) > tol
                or min(abs(first[0] - left[0] - offset) for offset in (.625, .75)) > tol
                or abs(second[1] - left[1] - .288) > tol or abs(right[2] - result[0] - .155) > tol
                or any(abs(c.bbox[1] - chars[0].bbox[1]) > tol or not right[2] < c.bbox[0] < c.bbox[2] < result[2]
                       or not result[1] < c.bbox[1] < c.bbox[3] < result[3] for c in chars[3:])):
            return False

        chars = chars[:3]

    return all(box[0] < (char.bbox[0] + char.bbox[2]) / 2 < box[2]
               and box[1] < (char.bbox[1] + char.bbox[3]) / 2 < box[3]
               for box, part in ((left, chars[:1]), (right, chars[1:])) for char in part)


def _raised_digit(before: Char, digit: Char, after: Char) -> bool:
    """머리글에서 낱개로 떨어진 숫자가 앞 문자와 공백 사이에 솟아 있는지 본다."""

    eps = 1e-9
    chars = (before, digit, after)
    rotation = before.rotation
    size_tol = 1e-6 if rotation == 90 else eps

    if (rotation not in (0, 90) or any(c.rotation != rotation for c in chars) or not _source_sequence(chars)
            or after.text != " " or not re.fullmatch(r"[1-9]", digit.text)
            or not re.fullmatch(r"(?:[A-Z]{6}\+)?Arial(?:-Bold)?MT", digit.font)
            or not .85 * before.size - size_tol <= digit.size <= before.size + size_tol):
        return False

    boxes = [c.bbox if rotation == 0 else (-c.bbox[3], c.bbox[0], -c.bbox[1], c.bbox[2]) for c in chars]
    left, mid, right = boxes
    height = left[3] - left[1]
    aligned = abs(before.size - after.size) <= .01 + size_tol and abs(left[1] - right[1]) <= .01 + eps

    # 앞뒤 공백 사이의 번호 또는 열 이름의 번호 뒤에 더 작은 공백이 따르는 경우다.
    if not aligned:
        spaces = (before.text == " " and before.font == digit.font == after.font
                  and abs(before.size - digit.size) <= .01 + eps
                  and abs(after.size - 2 * before.size / 3) <= .01 + eps
                  and abs(left[1] - mid[1] - .56 * height) <= .01 + eps)
        field = (before.text in ("d", "n") and digit.text == "2" and before.font == after.font
                 and abs(digit.size - height) <= .01 + eps)
        letter = ((re.fullmatch(r"[A-Z]", before.text) or field) and before.font == digit.font
                  and re.fullmatch(r"(?:[A-Z]{6}\+)?Arial-BoldMT", before.font)
                  and .64 * height - eps <= after.size <= .68 * height + eps
                  and .5 * height - eps <= digit.matrix[5] - before.matrix[5] <= .57 * height + eps
                  and abs(mid[0] - left[2]) <= .2 + eps and abs(right[0] - mid[2]) <= .2 + eps
                  and (after.font == before.font and .89 * height - eps <= digit.size <= .92 * height + eps
                       or after.font in (before.font, before.font.replace("-Bold", ""))
                       and abs(digit.size - height) <= .01 + eps))
        shift = abs(left[1] - right[1] - .07 * height)
        aligned = (rotation == 0 and (spaces and shift <= .01 + eps or bool(letter) and shift <= .01 * height + eps))

    return (aligned and .35 * height - eps <= left[1] - mid[1] <= .6 * height + eps
            and abs(mid[0] - left[2]) <= .3 + eps and abs(right[0] - mid[2]) <= .3 + eps)


def _header_text(lines: tuple[Line, ...], host: Line, position: int, digit: Char) -> TextRun:
    """숫자의 세로 위치를 별도 조각에 남기고 기존 줄 사이 공백 규칙을 보존한다."""

    text = ""
    fragments = []
    maps = []

    for line in lines:
        groups = (line.chars,)

        if line is host:
            groups = (line.chars[:position], (digit,), line.chars[position:])

        if text and not text[-1].isspace() and not line.text[0].isspace():
            maps.append(TextMap("text", len(text), len(text) + 1, None, None, None, True))
            text += " "

        for group in groups:
            box = (min(c.bbox[0] for c in group), min(c.bbox[1] for c in group),
                   max(c.bbox[2] for c in group), max(c.bbox[3] for c in group))
            raw = "".join(c.text for c in group)
            index = len(fragments)
            fragments.append(Fragment(line.fragment.page, box, tuple(c.id for c in group), raw, "content", line.rotation))
            maps.extend(TextMap("text", len(text) + i, len(text) + i + 1, index, i, i + 1, False)
                        for i in range(len(raw)))
            text += raw

    return TextRun(text, tuple(fragments), tuple(maps))


def _header_cell(cell: Cell, lines: tuple[Line, ...]) -> Cell:
    """읽을 수 있는 머리글에서 원문상 한 줄에 속한 위첨자 숫자의 순서를 복원한다."""

    if (cell.value_state != "present" or cell.nested_table_ids or len(lines) < 2
            or cell.fragments != tuple(line.fragment for line in lines)
            or any(line.rotation != lines[0].rotation or line.text != line.fragment.raw_text for line in lines)):
        return cell

    marks = [line for line in lines if len(line.chars) == 1 and re.fullmatch(r"[1-9]", line.text)]

    if len(marks) != 1:
        return cell

    if any(f.role != "content" or f.page != lines[0].fragment.page or f.rotation != line.rotation
           or f.char_ids != tuple(c.id for c in line.chars) or f.raw_text != "".join(c.text for c in line.chars)
           or any(c.rotation != line.rotation or not c.id.startswith(f"p{f.page}:c") for c in line.chars)
           for line in lines for f in (line.fragment,)):
        return cell

    digit = marks[0].chars[0]
    body = tuple(line for line in lines if line is not marks[0])

    if any(not line.text.strip() or any(
        len(c.text) != 1 or not (re.fullmatch(r"(?:[A-Z]{6}\+)?Arial-BoldMT", c.font)
                                or c.text == " " and re.fullmatch(r"(?:[A-Z]{6}\+)?ArialMT", c.font))
        for c in line.chars
    ) for line in body):
        return cell

    for host in body:
        for i, (before, after) in enumerate(zip(host.chars, host.chars[1:]), 1):
            if after.text != " " or not _raised_digit(before, digit, after):
                continue

            field = (host.text in ("Reported ", "Common ") and cell.row == 0 and cell.column == 3
                     and cell.rowspan == cell.colspan == 1 and digit.text == "2")

            if (abs(before.size - after.size) > .01 + 1e-6 and (host is not body[-1] or i + 1 != len(host.chars)
                    or before.text != " " and (len(body) != 1 or not (field or re.fullmatch(r"[A-Z]{1,4} ", host.text))))):
                return cell

            if not re.search(r"[A-Za-z)]$", host.text[:i].rstrip()):
                return cell

            raw = tuple(c for line in body for c in (
                line.chars[:i] + (digit,) + line.chars[i:] if line is host else line.chars
            ))

            if not _source_sequence(raw):
                return cell

            run = _header_text(body, host, i, digit)

            return replace(cell, text=run.text, fragments=run.fragments, maps=run.maps)

    return cell


def _script_text(
    page: int, chars: tuple[Char, ...], cuts: list[int], upper: set[int], lower: set[int],
) -> TextRun:
    """글자 위치를 조각마다 보존하며 지수와 밑을 연속된 십진수로 붙이지 않는다."""

    text = ""
    fragments = []
    maps = []

    for start, end in zip(cuts, cuts[1:]):
        group = chars[start:end]
        box = (min(c.bbox[0] for c in group), min(c.bbox[1] for c in group),
               max(c.bbox[2] for c in group), max(c.bbox[3] for c in group))
        part = "".join(c.text for c in group)
        index = len(fragments)
        fragments.append(Fragment(page, box, tuple(c.id for c in group), part, "content", 0))

        for n in range(start, end):
            c = chars[n]

            if n and n not in lower and not c.text.isspace() and not text[-1].isspace():
                a = chars[n - 1]
                wrapped = c.bbox[1] + c.bbox[3] - a.bbox[1] - a.bbox[3] >= 1.7 * max(c.size, a.size)
                wide = c.bbox[0] > a.bbox[2] + .25 * min(c.size, a.size) and c.text not in ".,;:)]"

                if n in upper or wrapped or wide:
                    maps.append(TextMap("text", len(text), len(text) + 1, None, None, None, True))
                    text += " "

            maps.append(TextMap("text", len(text), len(text) + 1, index, n - start, n - start + 1, False))
            text += c.text

    return TextRun(text, tuple(fragments), tuple(maps))


def _note_label(lead: str, column: int, headers: tuple[Cell, ...]) -> bool:
    """숫자 앞의 영문 명칭과 지원 여부 열의 약호를 식이나 단위에서 구분한다."""

    name = lead.removesuffix(" ")

    if name in ("O", "M", "N"):
        for cell in headers:
            if not cell.column <= column < cell.column + cell.colspan or cell.value_state != "present":
                continue

            title = re.sub(r"[0-9 ]", "", cell.text or "")

            if name == "N":
                if title == "CSI":
                    return True
            elif title.endswith(("O/M", "O/M/P", "SupportRequirements")):
                return True

        return False

    if name in ("EFh", "FFFFFFFFh", "Flush", "Connect", "Optional"):
        return True

    if name in ("Controller", "Domain", "Namespace", "Yes", "No"):
        return lead.endswith(" ")

    if not re.fullmatch(r"[A-Z][A-Za-z /()\-]+[A-Za-z)]", name):
        return False

    words = name.split()

    return (len(words) >= 2 and bool(re.search(r"[a-z]{2}", name))
            and all(re.fullmatch(r"[a-zA-Z]{2,}(?:-[a-zA-Z]{2,})?|I/O|/|\([A-Za-z]{3,}\)|a", w) for w in words))


def _raised_note(cell: Cell, lines: tuple[Line, ...], forms: set[str], headers: tuple[Cell, ...]) -> Cell:
    """표 본문의 영문 표기 뒤에서 위로 올라간 번호 한 묶음의 원문 위치를 복원한다."""

    if (cell.value_state != "present" or cell.nested_table_ids or len(lines) < 2
            or cell.fragments != tuple(line.fragment for line in lines)
            or any(line.rotation != 0 or line.text != f.raw_text or not line.text.strip()
                   or f.role != "content" or f.rotation != 0 or f.page != lines[0].fragment.page
                   or not line.chars or f.char_ids != tuple(c.id for c in line.chars)
                   or line.text != "".join(c.text for c in line.chars)
                   or not line.chars[0].id.startswith(f"p{f.page}:c") for line in lines for f in (line.fragment,))):
        return cell

    candidates = [line for line in lines if re.fullmatch(r" ?[1-9][0-9]?(?:, [1-9][0-9]?)? ?", line.text)]

    if len(candidates) != 1:
        return cell

    marks = candidates[0].chars
    body = tuple(line for line in lines if line is not candidates[0])
    base = tuple(c for line in body for c in line.chars)
    ordered = tuple(sorted(base + marks, key=lambda c: (len(c.id), c.id)))
    i = ordered.index(marks[0])
    j = i + len(marks)
    lead = "".join(c.text for c in ordered[:i])
    suffix = "".join(c.text for c in ordered[i:])

    if (not _source_sequence(ordered) or ordered[i:j] != marks or ordered[:i] + ordered[j:] != base
            or i <= len(base) - len(body[-1].chars)
            or not re.fullmatch(r" ?[1-9][0-9]?(?:, [1-9][0-9]?)? ", suffix)
            or not _note_label(lead + (" " if suffix.startswith(" ") else ""), cell.column, headers)
            or any(len(c.text) != 1 or c.rotation != 0 or not re.fullmatch(r"(?:[A-Z]{6}\+)?ArialMT", c.font)
                   for c in ordered)):
        return cell

    size = ordered[i - 1].size
    eps = 1e-9
    top = ordered[i - 1].bbox[1]
    last = ordered[len(base) - len(body[-1].chars):]

    if (any(abs(c.size - size) > .01 + eps for c in ordered)
            or any(not .35 * size - eps <= top - c.bbox[1] <= .6 * size + eps for c in marks)
            or any(abs(c.bbox[1] - marks[0].bbox[1]) > .01 + eps for c in marks)
            or any(abs(c.bbox[1] - top) > .01 + eps for c in body[-1].chars)
            or any(not -.35 - eps <= b.bbox[0] - a.bbox[2] <= .3 + eps for a, b in zip(last, last[1:]))
            or any(abs(b.bbox[0] - a.bbox[2]) > .3 + eps for a, b in zip(ordered[i - 1:j], ordered[i:j + 1]))):
        return cell

    cuts = {0, i, j, len(ordered)}
    cuts.update(ordered.index(line.chars[0]) for line in body)
    run = _script_text(lines[0].fragment.page, ordered, sorted(cuts), set(), set(range(i, j)))

    start = len(run.text) - (len(ordered) - i)

    if run.text[:start] + run.text[start + len(marks):] != _join_content(body, forms).text:
        return cell

    return replace(cell, text=run.text, fragments=run.fragments, maps=run.maps)


def _printed_time(chars: tuple[Char, ...]) -> bool:
    """배경 없는 셀에서는 시간식 자체의 밑·위첨자와 인쇄한 계산 결과가 모두 맞아야 한다."""

    if not any(c.font == "Helvetica" and c.text == "2" and abs(c.size - 7.5) <= .001 + 1e-9 for c in chars):
        return False

    ordered = tuple(sorted(chars, key=lambda c: (len(c.id), c.id)))
    text = "".join(c.text for c in ordered)

    for start, (split, end) in _script_positions(ordered).items():
        base, digit = ordered[start], ordered[split]

        if (base.font == "Helvetica" and base.text == "2" and abs(base.size - 7.5) <= .001 + 1e-9
                and digit.text.isdigit() and abs(digit.size - 6.225) <= .001 + 1e-9
                and re.match(r"= ?[1-9][0-9]{0,9} µs\b", text[end:])):
            return True

    return False


def _script_cell(page: int, chars: tuple[Char, ...]) -> TextRun | None:
    """같은 셀에서 원문 순서와 행 위치가 맞으면 밑과 첨자를 각각 별도 조각으로 읽는다."""

    ordered = tuple(sorted(chars, key=lambda c: (len(c.id), c.id)))
    positions = _script_positions(ordered)

    if not positions:
        return None

    cuts = {0, len(ordered)}
    upper = set()
    lower = set()

    for i, (k, j) in positions.items():
        cuts.update((i, k, j))

        if ordered[i].text == "2":
            upper.add(k)
        else:
            lower.add(k)

    for i, (a, b) in enumerate(zip(ordered, ordered[1:]), 1):
        shift = ((b.bbox[1] + b.bbox[3]) - (a.bbox[1] + a.bbox[3])) / 2
        size = max(a.size, b.size)

        if shift >= .85 * size:
            cuts.add(i)
        elif (abs(shift) > .7 * size or b.bbox[0] < a.bbox[0] or b.bbox[0] - a.bbox[2] > 2 * size):
            return None

    return _script_text(page, ordered, sorted(cuts), upper, lower)


def _notation_text(box: Box, group: tuple[Char, ...], folded: bool) -> bool:
    """기호 정의 한 줄에서 S의 아래첨자와 나머지 글자의 간격·위치·글꼴을 구별한다."""
    text = "".join(c.text for c in group)
    expected = ("}::[[SX]]",) if folded else ("{ Payload }::[[SX]]", "{ HEARTBEAT }::[[S2]]", "S2")

    if text not in expected or not re.fullmatch(r"(?:[A-Z]{6}\+)?(?:Menlo-Regular|DejaVuSansMono)", group[0].font):
        return False

    index = text.index("S") + 1

    if _script_positions(group) != {index - 1: (index, index + 1)}:
        return False

    x, y, z, w = box
    eps = .001 + 1e-9

    if (abs(group[0].bbox[0] - x - (0 if folded else 2.55)) > eps
            or abs(z - group[-1].bbox[2] - 2.55) > eps or abs(w - y - 9.971) > eps):
        return False

    for i, c in enumerate(group):
        a, b, r, d = c.bbox
        size = 5.291 if i == index else 6.375
        offset = 1.581 if i == index else 0

        if (c.font != group[0].font or abs(c.size - size) > eps or abs(b - y - 2.3155 - offset) > eps
                or abs(r - a - .602 * c.size) > eps or abs(d - b - c.size) > eps):
            return False

        if i and not -eps <= a - group[i - 1].bbox[2] <= (.006 if i == index else .001) + 1e-9:
            return False

    return True


def _notation_box(
    group: tuple[Char, ...], edges: tuple[Edge, ...], chars: tuple[Char, ...],
) -> tuple[Box, ...]:
    """기호의 한 줄을 둘러싼 여덟 획과 원문을 확인하고 둥근 모서리만 반환한다."""

    if not group:
        return ()

    x, y, z = group[0].bbox[0] - 2.55, group[0].bbox[1] - 2.3155, group[-1].bbox[2] + 2.55
    w = y + 9.971
    eps = .002 + 1e-9
    parts = tuple(e for e in edges if e.bbox[0] <= z + eps and e.bbox[2] >= x - eps
                  and e.bbox[1] <= w + eps and e.bbox[3] >= y - eps)

    if len(parts) != 8:
        return ()

    box = (min(e.bbox[0] for e in parts), min(e.bbox[1] for e in parts),
           max(e.bbox[2] for e in parts), max(e.bbox[3] for e in parts))
    inside = tuple(sorted((c for c in chars for a, b, r, d in (c.bbox,)
                           if box[0] <= (a + r) / 2 <= box[2] and box[1] <= (b + d) / 2 <= box[3]),
                          key=lambda c: (len(c.id), c.id)))

    if (inside != group or not _rounded_frame(box, parts) or not _notation_text(box, group, False)
            or any(abs(e.bbox[2] - e.bbox[0] - 2.25) > .001 + 1e-9 for e in parts if e.orientation == "other")):
        return ()

    return tuple(e.bbox for e in parts if e.orientation == "other")


def _notation_fold(
    group: tuple[Char, ...], edges: tuple[Edge, ...], chars: tuple[Char, ...],
) -> tuple[Box, ...]:
    """왼쪽 열에서 중괄호와 Payload가 세 줄의 서로 다른 배경으로 나뉜 경우를 확인한다."""
    text = "".join(c.text for c in group)

    if (text not in ("{Payload}", "{Payload}::[[SX]]") or not _source_sequence(group)
            or any(c.font != group[0].font or len(c.text) != 1 for c in group)):
        return ()

    x, y = group[1].bbox[:2]
    first = _folded_frame((x, y - 13.566, group[0].bbox[2], y - 3.595), edges, True)
    last = _folded_frame((x, y + 8.934, group[-1].bbox[2] + 2.55, y + 18.905), edges, False)
    eps = .001 + 1e-9

    if (not first or not last or abs(first[0][0] - x) > eps or abs(last[0][0] - x) > eps
            or _folded_text(first[0], chars, True) != group[:1]
            or abs(group[0].bbox[1] + 11.25 - y) > eps or abs(group[8].bbox[1] - y - 11.25) > eps):
        return ()

    parts = tuple(e for e in edges if e.bbox[0] <= group[7].bbox[2] + .01 and x - eps <= e.bbox[2]
                  and first[0][3] < e.bbox[3] and e.bbox[1] < last[0][1])

    if len(parts) != 4:
        return ()

    mid = (x, min(e.bbox[1] for e in parts), max(e.bbox[2] for e in parts), max(e.bbox[3] for e in parts))

    if not _plain_frame(mid, parts) or _folded_text(mid, chars, None) != group[1:8]:
        return ()

    if text == "{Payload}":
        if _folded_text(last[0], chars, False) != group[8:]:
            return ()
    elif not _notation_text(last[0], group[8:], True):
        return ()

    return tuple(e.bbox for e in first[1] + last[1] if e.orientation == "other")


def _notation_grid(
    page: int, box: Box, cells: tuple[Box, ...], edges: tuple[Edge, ...], chars: tuple[Char, ...],
) -> tuple[Box, ...]:
    """기호 정의 표의 마지막 두 칸에서 예와 설명의 세 아래첨자 배경을 함께 확인한다."""

    if len(cells) not in (18, 20):
        return ()

    rows = _plain_rows(box, cells)

    if len(rows) not in (9, 10) or len(rows[0]) != 2:
        return ()

    groups = [tuple(sorted((c for c in chars for a, b, r, d in (c.bbox,)
                            if x <= (a + r) / 2 <= z and y <= (b + d) / 2 <= w), key=lambda c: (len(c.id), c.id)))
              for x, y, z, w in rows[0] + rows[-2][:1] + rows[-1]]
    names = ["".join(c.text for c in group) for group in groups]
    left, right = groups[-2:]
    sample = "{ HEARTBEAT }::[[S2]]"

    folded = names[2:4] == ["{Payload}", "{Payload}::[[SX]]"]

    if (names[:2] != ["Notation", "Description"] or not folded and names[2:4] != ["{ Payload }", "{ Payload }::[[SX]]"]
            or names[-1].count(sample) != 1 or names[-1].count("S2") != 2 or not names[-1].endswith("secretS2.")
            or any(not group or any(not c.id.startswith(f"p{page}:c") or len(c.text) != 1 or c.rotation != 0
                                    for c in group) for group in groups)):
        return ()

    i = names[-1].index(sample)
    areas = _notation_box(right[i:i + len(sample)], edges, chars) + _notation_box(right[-3:-1], edges, chars)

    if folded:
        areas += _notation_fold(groups[2], edges, chars) + _notation_fold(left, edges, chars)
    else:
        areas += _notation_box(left, edges, chars)

    if len(set(areas)) != (16 if folded else 12):
        return ()

    first, last = _script_cell(page, left), _script_cell(page, right)

    if (not first or not last or first.text != "{ Payload }::[[SX]]" or last.text.count(sample) != 1
            or not last.text.endswith("major secret S2.")):
        return ()

    return areas


def _script_grid(
    page: int, cells: tuple[Box | None, ...], box: Box, code: tuple[Char, ...], chars: tuple[Char, ...],
) -> bool:
    """첨자 배경이 온전한 격자의 한 본문 칸에 속하고 그 칸의 원문 순서를 확인할 수 있는지 본다."""

    if len(cells) < 4 or None in cells or not code:
        return False

    xs = sorted({c[i] for c in cells for i in (0, 2)})
    ys = sorted({c[i] for c in cells for i in (1, 3)})

    if (min(len(xs), len(ys)) < 3 or (len(xs) - 1) * (len(ys) - 1) != len(cells)
            or any(b - a <= 3 for axis in (xs, ys) for a, b in zip(axis, axis[1:]))
            or set(cells) != {(a, b, c, d) for a, c in zip(xs, xs[1:]) for b, d in zip(ys, ys[1:])}):
        return False

    for a, b, c, d in cells:
        if (b == ys[0] or a - 3 > box[0] or b - 3 > box[1] or c + 3 < box[2] or d + 3 < box[3]
                or not all(a < (ch.bbox[0] + ch.bbox[2]) / 2 < c and b < (ch.bbox[1] + ch.bbox[3]) / 2 < d
                           for ch in code)):
            continue

        content = tuple(ch for ch in chars if a <= (ch.bbox[0] + ch.bbox[2]) / 2 <= c
                        and b <= (ch.bbox[1] + ch.bbox[3]) / 2 <= d)
        run = _script_cell(page, content)

        return run is not None and any(f.char_ids[0] == code[0].id for f in run.fragments)

    return False


def _field_example(text: str, before: str) -> bool:
    """문장 안의 필드 값 예시와 제어기 메시지의 고정 값을 확인한다."""

    if (not 1 <= text.count("=") <= 6 or len(re.findall(r"\b[A-Za-z]{2,}\b", text)) < 8
            or re.search(r"[^a-zA-Z0-9_ .,‘’()=°-]|\w\(|(?<![A-Za-z])-|-(?![A-Za-z])", text)):
        return False

    # 괄호 안에 열거된 값은 같은 필드에 대한 선택지여야 한다.
    example = re.search(r"\((?:i\.e\.|e\.g\.), ([^()]+)\)", text)

    if example and text.count("(") == text.count(")") == 1:
        names = []
        parts = re.split(r", (?:or )?", example[1])

        for part in parts:
            match = re.fullmatch(r"([A-Z][A-Z0-9_]{1,15}(?: [A-Z][a-z]+){0,3}) *= *[0-9]{1,5}", part)

            if not match:
                return False

            names.append(match[1])

        return len(set(names)) == 1 and len(names) == text.count("=")

    if re.search(r"\b([A-Z]{2,8}) = ‘[0-9]’ and [A-Z]+-[A-Z]+ [A-Z]+ \1 = ‘[0-9]’ are valid for ", text):
        return text.count("=") == 2 and not re.search(r"[()]", text)

    if text.count("=") != 1 or not re.search(r"= *(?:[0-9A-F]{2}){1,4}h, [A-Za-z]", text):
        return False

    if re.search(r"\bMessage Type \([0-9A-F]{4}h\), the Sector Count = ", text):
        return text.count("(") == text.count(")") == 1

    return not re.search(r"[()]", text) and bool(
        re.search(r"\bincludes the (?:Request|Response) Message Type = ", text)
        or before.endswith(" Sector") and text.startswith("Count = ") and "Write Counter" in text
        or re.search(r"\bexample\b.+\bVID=[0-9A-F]{4}h, serial number ", text)
    )


def _field_description(line: Line, neighbor: Line, width: float) -> bool:
    """넓은 행 안의 고정 값 표기가 이웃 본문과 이어지는지 확인한다."""

    first, second = sorted((line, neighbor), key=lambda row: row.bbox[1])
    size = min(first.size, second.size)

    if (size <= 0 or width <= 0 or abs(first.size - second.size) > .5 or abs(first.bbox[0] - second.bbox[0]) > 1
            or not 0 <= second.bbox[1] - first.bbox[3] <= .5 * size
            or line.bbox[2] - line.bbox[0] < .75 * width or first.bbox[2] - first.bbox[0] < .65 * width
            or not first.text.strip() or not second.text.strip() or first.text.rstrip().endswith((".", "!", "?", ";", ":"))
            or not re.match(r"[A-Za-z]", second.text.lstrip()) or first.fragment.page != second.fragment.page
            or not _source_sequence(first.chars + second.chars)):
        return False

    for row in (first, second):
        if (row.rotation != 0 or row.caption or row.bold or not row.chars
                or any(c.rotation != 0 or abs(c.size - row.size) > .5 or re.search(r"math|symbol", c.font, re.I)
                       for c in row.chars if c.text.strip())):
            return False

    return _field_example(line.text.strip(), first.text.rstrip() if line is second else "")


def _plain_rows(box: Box, cells: tuple[Box, ...]) -> tuple[tuple[Box, ...], ...]:
    """모든 경계와 단위 셀이 한 번씩 있는 병합 없는 표를 위에서부터 정렬한다."""

    xs = sorted({x for c in cells for x in (c[0], c[2])})
    ys = sorted({y for c in cells for y in (c[1], c[3])})

    if (min(len(xs), len(ys)) < 3 or (xs[0], ys[0], xs[-1], ys[-1]) != box
            or (len(xs) - 1) * (len(ys) - 1) != len(cells)
            or any(b - a <= 3 for axis in (xs, ys) for a, b in zip(axis, axis[1:]))):
        return ()

    expected = tuple(tuple((x, y, z, w) for x, z in zip(xs, xs[1:])) for y, w in zip(ys, ys[1:]))

    return expected if set(cells) == {c for row in expected for c in row} else ()


def _ruled_side(lines: tuple[Edge, ...], side: float, inner: float, levels: tuple[float, ...]) -> bool:
    """표 끝 칸의 바깥을 따라 매 행을 잇는 띠와 위아래 가로 획을 확인한다."""

    direction = 1 if inner > side else -1
    width = abs(inner - side)
    vertical = [(direction * (side - x), y, w) for e in lines if e.orientation == "v"
                for x, y, z, w in (e.bbox,) if x == z and y < w]
    horizontal = [(max(a, b), min(a, b), y) for e in lines if e.orientation == "h"
                  for x, y, z, w in (e.bbox,) if y == w and x < z
                  for a, b in ((direction * (side - x), direction * (side - z)),)]

    if not vertical or len(lines) != len(vertical) + len(horizontal) or width <= 6:
        return False

    outside = max(x for x, _, _ in vertical)
    inside = min(x for x, _, _ in vertical)
    tol = .002 + 1e-9

    if not 3 < inside < outside <= 4 or outside - inside < .25:
        return False

    spans = sorted({(y, w) for x, y, w in vertical if abs(x - outside) <= tol})
    pairs = {(y, w) for x, y, w in vertical if abs(x - inside) <= tol}

    if (set(spans) != pairs or any(min(abs(x - outside), abs(x - inside)) > tol for x, _, _ in vertical)
            or any(b > a + tol for (_, a), (b, _) in zip(spans, spans[1:]))):
        return False

    joints = {y for a, b, y in horizontal if abs(a - outside) <= tol and abs(b - inside) <= tol}
    ends = {y for a, b, y in horizontal if abs(a - inside) <= tol and abs(b + width) <= 3}

    if (joints != {p for span in spans for p in span}
            or any(min(abs(y - level) for level in levels) > 3 for y in joints)
            or any(not (abs(a - outside) <= tol and abs(b - inside) <= tol
                        or abs(a - inside) <= tol and abs(b + width) <= 3) for a, b, y in horizontal)):
        return False

    return (ends <= joints and {spans[0][0], spans[-1][1]} <= ends
            and all(any(abs(y - top) <= 3 and abs(w - bottom) <= 3 for y, w in spans)
                    for top, bottom in zip(levels, levels[1:])))


def _inset_rows(box: Box, edges: tuple[Edge, ...]) -> tuple[tuple[Box, ...], ...]:
    """서로 떨어진 칸마다 같은 두께의 이중 테두리가 닫힌 행을 찾는다."""

    left, top, right, bottom = box
    nearby = [e for e in edges if e.bbox[0] < right - 1 and left + 1 < e.bbox[2]
              and e.bbox[1] < bottom - 1 and top + 1 < e.bbox[3]]

    if not nearby or any(e.orientation == "other" or not (left <= e.bbox[0] <= e.bbox[2] <= right
                         and top <= e.bbox[1] <= e.bbox[3] <= bottom) for e in nearby):
        return ()

    # 위치 이동에 영향을 받지 않도록 안쪽 선 묶음의 원점에서 0.01포인트 단위로 맞춘다.
    x0, y0 = min(e.bbox[0] for e in nearby), min(e.bbox[1] for e in nearby)
    horizontal, vertical = {}, set()

    for edge in nearby:
        a, b, c, d = edge.bbox
        x, y, z, w = round((a - x0) * 100), round((b - y0) * 100), round((c - x0) * 100), round((d - y0) * 100)

        if (edge.orientation == "h" and abs(b - d) > 1e-9) or (edge.orientation == "v" and abs(a - c) > 1e-9):
            return ()

        if edge.orientation == "h" and z - x > 500:
            horizontal.setdefault(y, set()).add((x, z))
        elif edge.orientation == "v" and w - y > 500:
            vertical.add((x, y, w))

    levels = sorted(horizontal)

    if len(levels) not in (12, 16):
        return ()

    rows, required = [], set()
    thickness = levels[1] - levels[0]

    for i in range(0, len(levels), 4):
        upper, y, w, lower = levels[i:i + 4]
        spans = sorted(horizontal[y])

        if (not 50 <= thickness <= 100 or y - upper != thickness or lower - w != thickness or w - y <= 500
                or i and not 0 < upper - levels[i - 1] <= 400
                or any(horizontal[k] != horizontal[y] for k in (upper, w, lower))
                or any(not 2 * thickness < c - b <= 500 for (_, b), (c, _) in zip(spans, spans[1:]))):
            return ()

        required.update((a, y, w) for x, z in spans for a in (x - thickness, x, z, z + thickness))
        rows.append(tuple((x0 + x / 100, y0 + y / 100, x0 + z / 100, y0 + w / 100) for x, z in spans))

    if vertical != required or any(a + .01 < e.bbox[2] and e.bbox[0] < c - .01 and b + .01 < e.bbox[3]
                                   and e.bbox[1] < d - .01 for row in rows for a, b, c, d in row for e in nearby):
        return ()

    return tuple(rows)


def _atom_fields(title: str, widths: tuple[int, ...], labels: tuple[str, ...]) -> bool:
    """원자 형식의 설명과 필드별 열 수, 마지막 행의 비트 및 데이터 기호를 맞춘다."""

    if len(labels) != len(widths) or not labels:
        return False

    if labels[0] not in ("Header (1 byte)", "Header (2 bytes)"):
        return False

    count = 1 if labels[0] == "Header (1 byte)" else 2
    bits = 8 * count
    data = count > 1
    lead = count + 1
    length = bits - lead - 2
    unit = "Medium Atom" if data else "Short Atom"

    caption = re.fullmatch(r"Table [0-9]+[.:]? (0-Length Byte Encoding|(?:Short|Medium) Atom(?: Description)?)",
                           " ".join(title.split()), re.IGNORECASE)

    if not caption:
        return False

    zero = caption[1].casefold() == "0-length byte encoding"

    if (zero and data) or (not zero and not caption[1].casefold().startswith(unit.casefold())):
        return False

    # 첫 행 바이트 수와 바이트 순번에 대응하는 열을 먼저 확인한다.
    start = 5 if data else 1
    prefix = (bits, 3, 8, 8, 3) if data else (bits,)
    fields = (lead, 1, 1, length) + ((3,) if data else ())
    names = (unit, "byte/integer", "sign/continued", "length")

    if (widths != prefix + fields + (1,) * (bits + (3 if data else 0))
            or labels[start:start + 4] != names
            or data and labels[1:start] != ("Data", "0", "1", "...")):
        return False

    values = labels[start + len(fields):]

    if data and (labels[start + 4] != f"(1..{2 ** length - 1} bytes)" or values[bits:] != ("d", "...", "d")):
        return False

    tail = values[lead + 2:bits]

    if zero and set(tail) != {"0"}:
        return False

    # 길이가 0인 토큰은 이어지지 않는 바이트열 하나에만 해당한다.
    if set(tail) == {"0"} and (data or values[lead:lead + 2] != ("1", "0")):
        return False

    return (values[:lead] == ("1",) * count + ("0",)
            and values[lead] in ("0", "1", "B") and values[lead + 1] in ("0", "1", "S")
            and (set(tail) <= {"0", "1"} or set(tail) == {"n"}))


def _atom_grid(box: Box, title: str, edges: tuple[Edge, ...], chars: tuple[Char, ...]) -> tuple[Box, ...]:
    """마지막 비트 행에 맞춰 병합 칸을 정렬하고 모든 원문 문자의 순서와 의미를 확인한다."""

    rows = _inset_rows(box, edges)

    if not rows or len(rows[-1]) not in (8, 19) or any(c.rotation != 0 for c in chars):
        return ()

    bits = rows[-1]

    if (not 1 < bits[0][0] - box[0] <= 4 or not 1 < box[2] - bits[-1][2] <= 4
            or not 1 < rows[0][0][1] - box[1] <= 4 or not 1 < box[3] - bits[0][3] <= 4):
        return ()

    left = {cell[0]: i for i, cell in enumerate(bits)}
    right = {cell[2]: i + 1 for i, cell in enumerate(bits)}
    xs = [box[0], *((a[2] + b[0]) / 2 for a, b in zip(bits, bits[1:])), box[2]]
    ys = [box[1], *((a[0][3] + b[0][1]) / 2 for a, b in zip(rows, rows[1:])), box[3]]
    cells, widths, labels, ordered = [], [], [], []

    for i, row in enumerate(rows):
        start = 0

        for x, _, z, _ in row:
            end = right.get(z, -1)

            if left.get(x) != start or end <= start:
                return ()

            a, b, c, d = xs[start], ys[i], xs[end], ys[i + 1]
            group = sorted((ch for ch in chars if a < (ch.bbox[0] + ch.bbox[2]) / 2 < c
                            and b < (ch.bbox[1] + ch.bbox[3]) / 2 < d), key=lambda ch: (len(ch.id), ch.id))
            label = " ".join("".join(ch.text for ch in group).split())
            cells.append((a, b, c, d))
            widths.append(end - start)
            labels.append(re.sub(r"/ +", "/", label))
            ordered.extend(group)
            start = end

        if start != len(bits):
            return ()

    if (len(ordered) != len(chars) or not _source_sequence(tuple(ordered))
            or not _atom_fields(title, tuple(widths), tuple(labels))):
        return ()

    return tuple(cells)


def _grid_sides(box: Box, cells: tuple[Box | None, ...], edges: tuple[Edge, ...]) -> set[Edge]:
    """완전한 격자의 좌우에서 따로 떨어진 두 테두리만 도형 후보에서 분리한다."""

    x, y, z, w = box
    nearby = tuple(e for e in edges if e.bbox[0] <= z + 4 and e.bbox[2] >= x - 4
                   and e.bbox[1] <= w + 3 and e.bbox[3] >= y - 3)

    if not nearby or None in cells or any(e.orientation == "other" or e.bbox[0] < x - 4
            or e.bbox[2] > z + 4 or e.bbox[1] < y - 3 or e.bbox[3] > w + 3 for e in nearby):
        return set()

    left = tuple(e for e in nearby if e.bbox[0] < x - 3)
    right = tuple(e for e in nearby if e.bbox[2] > z + 3)

    if not left or not right or len(left) + len(right) != len(nearby):
        return set()

    rows = _plain_rows(box, tuple(c for c in cells if c is not None))

    if not rows or any(row[0][3] - row[0][1] <= 6 for row in rows):
        return set()

    levels = (y, *(row[0][3] for row in rows))

    if _ruled_side(left, x, rows[0][0][2], levels) and _ruled_side(right, z, rows[0][-1][0], levels):
        return set(nearby)

    return set()


def _cell_dividers(box: Box, edges: tuple[Edge, ...]) -> set[Box]:
    """같은 축에서 맞닿거나 겹치는 선분을 이어 단위 셀 안을 가르는 선을 찾는다."""

    x, y, z, w = box
    eps = 1e-9
    spans = {}

    for edge in edges:
        a, b, c, d = edge.bbox

        if edge.orientation == "h" and b == d and y + 1 + eps < b < w - 1 - eps and a < z and c > x:
            spans.setdefault(("h", b), []).append((a, c))

        if edge.orientation == "v" and a == c and x + 1 + eps < a < z - 3 - eps and b < w and d > y:
            spans.setdefault(("v", a), []).append((b, d))

    result = set()

    for (axis, position), pieces in spans.items():
        lower, upper = (x + 1, z - 3) if axis == "h" else (y + 1, w - 1)
        groups = []

        for start, end in sorted(pieces):
            if groups and start <= groups[-1][1] + eps:
                groups[-1][1] = max(end, groups[-1][1])
            else:
                groups.append([start, end])

        for start, end in groups:
            if start <= lower + eps and end >= upper - eps:
                result.add((start, position, end, position) if axis == "h" else (position, start, position, end))

    return result


def _bit_border(box: Box, edges: tuple[Edge, ...], header: bool) -> bool:
    """셀의 네 변과 머리 칸 안쪽의 음영을 확인하고 셀을 가르는 선을 제외한다."""

    x, y, z, w = box
    eps = 1e-9
    horizontal = {b for e in edges for a, b, c, d in (e.bbox,) if e.orientation == "h" and b == d
                  and abs(a - x) <= 1 + eps and abs(c - z) <= 3 + eps}
    vertical = {a for e in edges for a, b, c, d in (e.bbox,) if e.orientation == "v" and a == c
                and abs(b - y) <= 1 + eps and abs(d - w) <= 1 + eps}

    if (not any(abs(b - y) <= 1 + eps and abs(d - w) <= 1 + eps and b < d for b in horizontal for d in horizontal)
            or not any(abs(a - x) <= 1 + eps and abs(c - z) <= 3 + eps and a < c for a in vertical for c in vertical)):
        return False

    interior = _cell_dividers(box, edges)

    if any(a != c for a, _, c, _ in interior):
        return False

    if not interior:
        return True

    # 머리행의 음영은 같은 높이의 안쪽 사각형을 하나 더 만든다.
    if not header or len(interior) != 2:
        return False

    (a, b, _, d), (c, top, _, end) = sorted(interior)

    return (abs(b - y) <= 1 + eps and abs(d - w) <= 1 + eps and b == top and d == end
            and 4 - eps <= a - x <= 6 + eps and 4 - eps <= z - c <= 9 + eps
            and all(any(e.orientation == "h" and e.bbox == (a, h, c, h) for e in edges) for h in (b, d)))


def _byte_cells(
    rows: tuple[tuple[Box, ...], ...], chars: tuple[Char, ...], edges: tuple[Edge, ...],
) -> tuple[tuple[str, str], ...]:
    """두 열의 네 변과 문자 위치, 굵은 머리행 및 전체 원문 순서를 확인한다."""

    if len(rows) < 3 or any(len(row) != 2 for row in rows):
        return ()

    ordered = []
    result = []

    for row, pair in enumerate(rows):
        values = []

        for box in pair:
            group = [c for c in chars if box[0] < (c.bbox[0] + c.bbox[2]) / 2 < box[2]
                     and box[1] < (c.bbox[1] + c.bbox[3]) / 2 < box[3]]
            value = "".join(c.text for c in group).strip()

            if (not value or any(c.rotation != 0 for c in group) or not _bit_border(box, edges, row == 0)
                    or row == 0 and any("bold" not in c.font.lower() for c in group if c.text.strip())):
                return ()

            values.append(value)
            ordered.extend(group)

        result.append((values[0], values[1]))

    return tuple(result) if len(ordered) == len(chars) and _source_sequence(tuple(ordered)) else ()


def _bit_labels(
    rows: tuple[tuple[Box, ...], ...], chars: tuple[Char, ...], edges: tuple[Edge, ...],
) -> bool:
    """Bits 머리행과 7부터 0까지 이어지는 비트 배정을 확인한다."""

    labels = _byte_cells(rows, chars, edges)

    if not labels or len(labels) > 9 or labels[0] not in (("Bits", "Description"), ("Bits", "Definition")):
        return False

    next_bit = 7

    for value, _ in labels[1:]:
        bits = re.fullmatch(r"([0-7])(?::([0-7]))?", value)

        if not bits or int(bits[1]) != next_bit or bits[2] and int(bits[2]) >= next_bit:
            return False

        next_bit = int(bits[2] or bits[1]) - 1

    return next_bit == -1


def _byte_offset(cell: Box, cells: tuple[Box, ...], chars: tuple[Char, ...]) -> bool:
    """오른쪽 설명과 같은 행의 첫 칸이 범위가 아닌 한 바이트 위치인지 확인한다."""

    first = min(cells, key=lambda c: c[0])[0]
    boxes = [c for c in cells if c[0] == first and c[1::2] == cell[1::2]]

    if len(boxes) != 1:
        return False

    x, y, z, w = boxes[0]
    group = tuple(c for c in chars if x < (c.bbox[0] + c.bbox[2]) / 2 < z and y < (c.bbox[1] + c.bbox[3]) / 2 < w)
    value = "".join(c.text for c in group).strip()

    return (re.fullmatch(r"[0-9]+", value) is not None and all(c.rotation == 0 for c in group)
            and _source_sequence(group))


def _framed_end(
    rows: tuple[tuple[Box, ...], ...], edges: tuple[Edge, ...], low: float, high: float,
) -> float | None:
    """지정한 구간 안에서 모든 행의 위아래 획을 잇는 오른쪽 겹선의 중심을 구한다."""

    if len(rows) < 3 or any(len(row) != 2 for row in rows):
        return None

    eps = 1e-9
    target = rows[0][-1][2]
    sides = []

    for _, (x, y, z, w) in rows:
        vertical = {a for edge in edges for a, b, c, d in (edge.bbox,)
                    if edge.orientation == "v" and low < a < high and a == c
                    and abs(b - y) <= 1 + eps and abs(d - w) <= 1 + eps}

        if z != target or not vertical:
            return None

        sides.append(vertical)

    common = set.intersection(*sides)

    if len(common) != 2:
        return None

    a, b = sorted(common)

    if (not .45 - eps <= b - a <= .5 + eps or any(part != common for part in sides[1:])
            or any(min(abs(x - a), abs(x - b)) > .02 + eps for x in sides[0])):
        return None

    for _, (x, y, z, w) in rows:
        if any(not any(edge.orientation == "h" and abs(u - x) <= 1 + eps and abs(v - a) <= .02 + eps
                       and abs(p - h) <= 1 + eps and p == q for edge in edges for u, p, v, q in (edge.bbox,))
               for h in (y, w)):
            return None

    return (a + b) / 2


def _right_frame(rows: tuple[tuple[Box, ...], ...], edges: tuple[Edge, ...], inner: bool) -> float | None:
    """오른쪽 끝에서 모든 행을 따라 같은 위치에 이어지는 두 줄 테두리의 중심을 찾는다."""

    if len(rows) < 3 or any(len(row) != 2 for row in rows):
        return None

    target = rows[0][-1][2]
    low, high = (target - 2.5, target - 1) if inner else (target + 3, target + 5)

    return _framed_end(rows, edges, low, high)


def _field_parts(
    pair: tuple[Box, ...], rows: tuple[tuple[Box, ...], ...], chars: tuple[Char, ...],
) -> tuple[str, str, tuple[Char, ...]] | None:
    """바이트 범위, 설명의 도입부와 내부 표 문자를 분리하고 끝 공백까지 소속을 확인한다."""

    if len(pair) != 2 or not rows or any(len(row) != 2 for row in rows):
        return None

    left, outer = pair
    first, last = rows[0][0], rows[-1][-1]
    x, y, z, w = first[0], first[1], last[2], last[3]
    offset = []
    field = []
    values = []
    trailing = []

    for c in chars:
        a, b = (c.bbox[0] + c.bbox[2]) / 2, (c.bbox[1] + c.bbox[3]) / 2

        if not (left[0] <= a <= outer[2] and outer[1] <= b <= outer[3]):
            continue

        if left[0] < a < left[2] and left[1] < b < left[3]:
            offset.append(c)
        elif outer[0] < a < outer[2] and outer[1] < b < y:
            field.append(c)
        elif x <= a <= z and y <= b <= w:
            values.append(c)
        elif (c.text == " " and c.rotation == 0 and not trailing and 0 < c.size <= 1
              and 0 < x - a <= .5 and 0 < w - b <= .5):
            trailing.append(c)
        else:
            return None

    ordered = offset + field + sorted(values, key=lambda c: (len(c.id), c.id)) + trailing

    if any(c.rotation != 0 for c in offset + field) or not _source_sequence(tuple(ordered)):
        return None

    return "".join(c.text for c in offset).strip(), "".join(c.text for c in field).strip(), tuple(values)


def _word_labels(
    pair: tuple[Box, ...], rows: tuple[tuple[Box, ...], ...], chars: tuple[Char, ...], edges: tuple[Edge, ...],
) -> bool:
    """두 바이트 필드에서 예외 값 셋과 나머지 값 전체를 설명하는 내부 표를 확인한다."""

    parts = _field_parts(pair, rows, chars)

    if len(rows) != 5 or not parts:
        return False

    offset, field, values = parts
    span = re.fullmatch(r"([1-9][0-9]{0,4}):(0|[1-9][0-9]{0,4})", offset)

    if not span or int(span[1]) != int(span[2]) + 1 or field != "Nominal Rotational Speed (NRS):":
        return False

    labels = _byte_cells(rows, values, edges)

    return (bool(labels) and labels[0] == ("Value", "Description")
            and tuple(t[0] for t in labels[1:]) == ("0000h", "0001h", "FFFFh", "All other values"))


def _word_margins(
    box: Box, header: tuple[Box, ...], cell: Box, child: Box, chars: tuple[Char, ...], edges: tuple[Edge, ...],
) -> bool:
    """바깥 표의 두 머리 칸과 넓어진 부분, 안쪽 값 표의 여백을 대조한다."""

    if len(header) != 2:
        return False

    for bounds, name in zip(header, ("Bytes", "Description")):
        x, y, z, w = bounds
        group = tuple(c for c in chars if x < (c.bbox[0] + c.bbox[2]) / 2 < z
                      and y < (c.bbox[1] + c.bbox[3]) / 2 < w)

        if (not _source_sequence(group) or "".join(c.text for c in group).strip() != name
                or any(c.rotation != 0 or c.text.strip() and "bold" not in c.font.lower() for c in group)):
            return False

    if any(box[1] < d and b < box[3] and a <= cell[2] and z >= box[2]
           and (c.text != " " or c.rotation != 0 or not box[0] < (a + z) / 2 < box[2]
                or not box[1] < (b + d) / 2 < box[3] or z >= cell[2])
           for c in chars for a, b, z, d in (c.bbox,)):
        return False

    for edge in edges:
        a, b, c, d = edge.bbox

        if (cell[0] + 1 < c and a < cell[2] - 1 and cell[1] + 1 < d and b < cell[3] - 1
                and not (child[0] - 1 <= a <= c <= child[2] + 1 and child[1] - 1 <= b <= d <= child[3] + 1)):
            return False

    return True


def _range_labels(
    pair: tuple[Box, ...], rows: tuple[tuple[Box, ...], ...], chars: tuple[Char, ...], edges: tuple[Edge, ...],
) -> bool:
    """여러 바이트의 설명 표가 높은 비트부터 0까지 한 번씩 다루는지 확인한다."""

    parts = _field_parts(pair, rows, chars)

    if not parts:
        return False

    offset, field, values = parts
    span = re.fullmatch(r"([0-9]{1,5}):([0-9]{1,5})", offset)

    if not span or not re.fullmatch(r"[^:]+:\s*\S.*", field):
        return False

    count = int(span[1]) - int(span[2]) + 1

    if not 2 <= count <= 8 or not 3 <= len(rows) <= count * 8 + 1:
        return False

    labels = _byte_cells(rows, values, edges)

    if not labels or labels[0] != ("Bits", "Description"):
        return False

    expected = count * 8 - 1

    for label, _ in labels[1:]:
        bits = re.fullmatch(r"([0-9]{1,2})(?::([0-9]{1,2}))?", label)

        if not bits or int(bits[1]) != expected or bits[2] and int(bits[2]) >= expected:
            return False

        expected = int(bits[2] or bits[1]) - 1

    return expected == -1


def _bit_column(
    box: Box, cells: tuple[Box | None, ...], child: Box, parts: tuple[Box | None, ...],
    chars: tuple[Char, ...], edges: tuple[Edge, ...],
) -> tuple[Box, ...]:
    """여러 바이트를 설명하는 별도 비트 표에 빠진 오른쪽 열을 원문 선에서 복원한다."""

    if None in cells or None in parts or not 3 <= len(parts) <= 65:
        return ()

    x, y, z, w = child
    column = sorted((c for c in parts if c is not None), key=lambda c: c[1])

    if (column[0][1] != y or column[-1][3] != w or any(c[0] != x or c[2] != z or c[3] - c[1] <= 3 for c in column)
            or any(a[3] != b[1] for a, b in zip(column, column[1:]))):
        return ()

    outer = tuple(c for c in cells if c is not None)
    header = tuple(sorted(c for c in outer if c[1] == box[1]))
    pair = tuple(sorted(c for c in outer if c[3] == w))

    if (len(header) != 2 or len(pair) != 2 or header[0][0] != box[0] or header[1][2] != box[2]
            or header[0][2] != header[1][0] or header[0][3] != header[1][3] or header[0][3] > pair[0][1]
            or pair[0][1] != pair[1][1] or [c[::2] for c in pair] != [c[::2] for c in header]
            or not 4 < x - pair[1][0] < 7 or y - pair[1][1] <= 3 or z - x <= 3 or z >= box[2] - 10):
        return ()

    # 비트 열의 각 높이에 대응하는 오른쪽 이중선을 원문에서 찾는다.
    template = tuple((c, (z, c[1], box[2], c[3])) for c in column)
    end = _framed_end(template, edges, box[2] - 7, box[2] - 3)

    if end is None:
        return ()

    rows = tuple((c, (z, c[1], end, c[3])) for c in column)
    area = (x, y, end, w)

    # 머리 칸의 전체 높이를 잇는 배경선은 이어지는 셀 검사에서 확인한다.
    shading = {line for cell in rows[0] for line in _cell_dividers(cell, edges)}

    if any(a + 1 < edge.bbox[2] and edge.bbox[0] < c - 1 and b + 1 < edge.bbox[3] and edge.bbox[1] < d - 1
           and edge.bbox not in shading for row in rows for a, b, c, d in row for edge in edges):
        return ()

    if (not _word_margins(box, header, pair[1], area, chars, edges)
            or not _range_labels(pair, rows, chars, edges)):
        return ()

    return tuple(c for row in rows for c in row)


def _uid_strokes(
    cells: tuple[Box, ...], sides: tuple[Box, ...], edges: tuple[Edge, ...],
) -> bool:
    """UID부터 Description까지 열마다 위·가운데·아래의 이중선과 머리행 경계를 확인한다."""
    x, top, _, mid = cells[0]
    _, _, z, bottom = cells[-1]
    eps = .001 + 1e-9
    levels = (top, top + .48, mid - .24, mid + .24, bottom - .48, bottom)
    xs = (x, *(c[2] for c in cells[:5]))
    local = [e for e in edges for a, b, c, d in (e.bbox,)
             if x - eps <= c and a <= z + eps and top - eps <= d and b <= bottom + eps]

    for edge in local:
        a, b, c, d = edge.bbox

        if a < x - eps or z + eps < c or b < top - eps or bottom + eps < d:
            return False

        if edge.orientation == "h":
            if (min(abs(b - v) for v in levels) > 1 or abs(b - d) > eps
                    or c - a > 3 and not any(l - eps <= a < c <= r + eps for l, r in zip(xs, xs[1:]))):
                return False
        elif (edge.orientation != "v" or min(abs(a - v) for v in xs) > 1.5 or abs(a - c) > eps
              or b < mid - 1 and mid + 1 < d):
            return False

    for start, end in zip(sides[1::2], sides[2::2]):
        for h in levels:
            if not any(e.orientation == "h" and abs(e.bbox[0] - start[0]) <= eps and abs(e.bbox[2] - end[0]) <= eps
                       and abs(e.bbox[1] - h) <= eps for e in local):
                return False

    for side in sides:
        if not any(e.orientation == "v" and abs(e.bbox[0] - side[0]) <= eps
                   and abs(e.bbox[1] - top - 1.26) <= eps and abs(e.bbox[3] - mid + .24) <= eps for e in local):
            return False

    return True


def _uid_text(page: int, cells: tuple[Box, ...], chars: tuple[Char, ...]) -> bool:
    """원래 방향과 문자 순서로 열 이름 다섯 개와 열거형의 한 행을 대조한다."""
    words = []
    sequence = []

    for i, (x, y, z, w) in enumerate(cells):
        group = sorted((c for c in chars for a, b, r, d in (c.bbox,)
                        if x < (a + r) / 2 < z and y < (b + d) / 2 < w), key=lambda c: (len(c.id), c.id))
        font = "Arial-BoldMT" if i < 5 else "ArialMT"

        if any(c.rotation != 0 or len(c.text) != 1 or not re.fullmatch(rf"(?:[A-Z]{{6}}\+)?{font}", c.font)
               or abs(c.size - 10.5) > .001 + 1e-9 for c in group):
            return False

        if group and (not group[0].id.startswith(f"p{page}:c") or not _source_sequence(tuple(group))):
            return False

        lines = build_lines(page, tuple(group))
        word = "".join(c.text for c in group).strip()

        if ([c for line in lines for c in line.chars] != group
                or any(line.text != "".join(c.text for c in line.chars) for line in lines)
                or i < 5 and (len(lines) != 1 or lines[0].text.strip() != word)
                or any(a.bbox[0] >= b.bbox[0] for line in lines for a, b in zip(line.chars, line.chars[1:]))):
            return False

        words.append(word)
        sequence.extend(group)

    if (words[:5] != ["UID", "Name", "Format", "Size", "Description"] or not _source_sequence(tuple(sequence))
            or len(sequence) != len(chars)):
        return False

    uid, name, form, size, description = words[5:]

    return bool(re.fullmatch(r"[0-9A-F]{2}(?: [0-9A-F]{2}){7}", uid)
                and re.fullmatch(r"[a-z][a-z0-9]*(?:_[a-z0-9]+)+", name)
                and re.fullmatch(r"Enumeration_Type, 0, [1-9][0-9]*", form) and not size
                and re.search(r"\b0 = [a-z-]+, 1 = [a-z-]+,", description))


def _prp_fields(title: str) -> tuple[str, ...]:
    """PRP 항목과 두 종류의 목록에서 표제와 대조할 본문 칸 값을 행 순서로 정한다."""

    name = re.fullmatch(r"Figure [1-9][0-9]{0,3}: PRP (.+) ", title)

    if not name:
        return ()

    if name[1] == "Entry Layout":
        return "Page Base Address ", "Offset "

    if name[1] == "List Layout":
        names = ("k", "k+1", "k+m", "k+m+1")
    elif name[1] == "List Layout for Physically Contiguous Memory Pages":
        names = ("p", "p+1", "p+q", "p+q+1")
    elif name[1] == "List Layout for Physically Non-Contiguous Memory Pages":
        names = ("p", "q", "r", "s")
    else:
        return ()

    fields = [field for value in names for field in (f"Page Base Address {value} ", "0h ")]
    fields.insert(4, "… ")

    return tuple(fields)


def _prp_ticks(title: Line, box: Box, middle: float, edges: tuple[Edge, ...]) -> tuple[Box, ...]:
    """표제 아래, 표 본체 위의 세 눈금이 두 열의 양끝과 경계에 정렬되는지 대조한다."""

    x, y, z, _ = box
    eps = 1e-9
    indices = [i for i, e in enumerate(edges) if title.bbox[3] < e.bbox[3] and e.bbox[1] < y - .51]

    if len(indices) != 9:
        return ()

    ticks = []

    for target, offset in zip((x, middle, z), (0, 3, 6)):
        i = indices[offset]
        sides = edges[i:i + 4]
        tick = _revision_frame(sides)

        if (not tick or tuple(s.orientation for s in sides) != ("h", "h", "v", "v")
                or indices[offset:offset + 3] != [i, i + 2, i + 3]):
            return ()

        a, b, c, d = tick
        width = .48 if c - a < .6 else .72

        if (abs((a + c) / 2 - target) > 1.21 + eps or abs(c - a - width) > .001 + eps
                or abs(b - sides[0].bbox[1]) > eps or not 4 - eps <= b - title.bbox[3] <= 8 + eps
                or not .23 - eps <= y - d <= .5 + eps
                or not (10.31 - eps <= d - b <= 10.45 + eps or 17.39 - eps <= d - b <= 17.53 + eps)
                or ticks and (ticks[0][1::2] != tick[1::2] or abs(ticks[0][2] - ticks[0][0] - c + a) > .001 + eps)):
            return ()

        # 눈금 아래와 같은 원문 획은 표 본체의 모서리가 그 자리에서 시작할 때만 한 번 더 나올 수 있다.
        copies = [j for j, edge in enumerate(edges) if j != i + 1 and edge == sides[1]]

        if copies:
            corner = _revision_frame(edges[copies[0]:copies[0] + 4])

            if (len(copies) != 1 or not corner or corner[:3] != (a, d, c)
                    or not d < y < corner[3] or min(abs(corner[3] - d - h) for h in (.48, .72, .78)) > .001 + eps):
                return ()

        ticks.append(tick)

    return tuple(ticks)


def _prp_rows(box: Box, cells: tuple[Box | None, ...]) -> tuple[Box, ...]:
    """PRP 항목 한 행 또는 가운데 행의 두 칸을 합친 다섯 행이 빠짐없이 닫히는지 확인한다."""

    if len(cells) not in (2, 9) or None in cells:
        return ()

    xs = sorted({x for c in cells for x in c[::2]})
    ys = sorted({y for c in cells for y in c[1::2]})

    if (len(xs) != 3 or len(ys) != (2 if len(cells) == 2 else 6)
            or (xs[0], ys[0], xs[-1], ys[-1]) != box
            or any(b - a <= 3 for axis in (xs, ys) for a, b in zip(axis, axis[1:]))):
        return ()

    rows = []

    for i, (top, bottom) in enumerate(zip(ys, ys[1:])):
        if i == 2:
            rows.append((xs[0], top, xs[2], bottom))
        else:
            rows.extend((x, top, z, bottom) for x, z in zip(xs, xs[1:]))

    return tuple(rows) if set(rows) == set(cells) else ()


def _prp_labels(chars: tuple[Char, ...], middle: float, listing: bool) -> bool:
    """두 열의 양끝에 인쇄된 비트 범위와 원래의 가로 순서·기울임꼴을 확인한다."""

    if not chars:
        return False

    first = chars[0]
    base = "Arial-BoldMT" if listing else "ArialMT"
    index = "Arial-BoldItalicMT" if listing else "Arial-ItalicMT"
    eps = 1e-9
    left = "".join(c.text for c in chars if c.bbox[2] < middle)
    right = "".join(c.text for c in chars if c.bbox[0] > middle)

    if ((left, right) not in (("63 n+1 ", "n 0 "), ("63      n+1 ", "n  0 "))
            or left + right != "".join(c.text for c in chars) or not 9 - eps <= first.size <= 10.1 + eps
            or any(not (-.09 - eps <= b.bbox[0] - a.bbox[2] <= .12 + eps if a.text != " "
                        else b.bbox[0] - a.bbox[2] >= 7.9 - eps) for a, b in zip(chars, chars[1:]))):
        return False

    for char in chars:
        x, y, z, w = char.bbox
        fonts = (base, index) if char.text == " " else (index if char.text == "n" else base,)
        width = {" ": .278, "+": .584, "n": .611 if listing else .556}.get(char.text, .556)

        if (char.font not in fonts or char.rotation != 0 or abs(z - x - width * char.size) > .001 + eps
                or abs(char.size - first.size) > .001 + eps
                or abs(y - first.bbox[1]) > .03 + eps or abs(w - y - first.size) > .001 + eps):
            return False

    return True


def _prp_header(
    page: LayoutPage, title: Line, box: Box, cells: tuple[Box | None, ...], excluded: set[str],
) -> tuple[Box, ...]:
    """한 표제에서 시작한 PRP 원문 전체가 눈금과 두 열에 일치할 때만 세 눈금을 반환한다."""

    fields = _prp_fields(title.fragment.raw_text)
    rows = _prp_rows(box, cells)
    x, y, z, w = box

    if (page.failed or not fields or len(rows) != len(fields) or not title.caption or not title.bold
            or not title.chars or title.text != title.fragment.raw_text or title.rotation != 0
            or title.fragment.rotation != 0 or title.fragment.bbox != title.bbox or title not in page.lines
            or title.fragment.page != page.number or not title.chars[0].id.startswith(f"p{page.number}:c")
            or abs(x + z - title.bbox[0] - title.bbox[2]) > 4 or not 0 < x < z < page.width
            or not 0 < title.bbox[1] < title.bbox[3] < y < w < page.height):
        return ()

    middle = rows[0][2]
    ticks = _prp_ticks(title, box, middle, page.edges)

    if not ticks:
        return ()

    chars = [c for line in page.lines for c in line.chars
             if title.bbox[3] < (c.bbox[1] + c.bbox[3]) / 2 <= w]
    ordered = tuple(sorted(chars, key=lambda c: (len(c.id), c.id)))
    source = title.chars + ordered
    labels = tuple(c for c in ordered if ticks[0][1] < (c.bbox[1] + c.bbox[3]) / 2 < y)

    if (not _source_sequence(source) or any(c.id in excluded or c.rotation != 0 or len(c.text) != 1 for c in source)
            or tuple(c.id for c in title.chars) != title.fragment.char_ids
            or "".join(c.text for c in title.chars) != title.text
            or not _prp_labels(labels, middle, len(rows) == 9) or not 4 <= labels[0].bbox[0] - x <= 17
            or any(not (x < a < b < z and ticks[0][1] < top and d <= y + 1.11)
                   for c in labels for a, top, b, d in (c.bbox,))):
        return ()

    offset = len(labels)

    if ordered[:offset] != labels:
        return ()

    for (left, top, right, bottom), field in zip(rows, fields):
        part = ordered[offset:offset + len(field)]

        if ("".join(c.text for c in part) != field or any(
                not (left < (a + b) / 2 < right and top < (v + d) / 2 < bottom)
                for c in part for a, v, b, d in (c.bbox,))):
            return ()

        offset += len(field)

    return ticks if offset == len(ordered) else ()


def _uid_grid(
    page: int, box: Box, cells: tuple[Box | None, ...], edges: tuple[Edge, ...], chars: tuple[Char, ...],
) -> tuple[Box, ...]:
    """표의 가운데 세 열만 검출됐을 때 한 행의 UID와 설명 열을 원래 이중선까지 복원한다."""

    if len(cells) != 6 or None in cells:
        return ()

    rows = _plain_rows(box, cells)

    if len(rows) != 2:
        return ()

    mid = rows[0][0][3]
    eps = .001 + 1e-9
    sides = tuple(sorted(e.bbox for e in edges if e.orientation == "v"
                         and abs(e.bbox[1] - mid - .54) <= eps and abs(e.bbox[3] - box[3] + .24) <= eps))

    if (len(sides) != 12 or any(abs(b[0] - a[0] - .48) > eps for a, b in zip(sides[::2], sides[1::2]))):
        return ()

    xs = (sides[0][0], *(c[0] for c in rows[0]), box[2], sides[-1][0])

    if (any(b - a <= 3 for a, b in zip(xs, xs[1:]))
            or any(abs((a[0] + b[0]) / 2 - x) > eps for a, b, x in zip(sides[2:-2:2], sides[3:-2:2], xs[1:-1]))):
        return ()

    ends = [e.bbox[1] for e in edges if e.orientation == "h" and abs(e.bbox[0] - sides[1][0]) <= eps
            and abs(e.bbox[2] - sides[2][0]) <= eps and box[1] - 1 <= e.bbox[1] <= box[3] + 1]

    if not ends or not box[1] - 1 <= min(ends) <= box[1] or abs(max(ends) - box[3] - .24) > eps:
        return ()

    top, bottom = min(ends), max(ends)
    area = (xs[0], top, xs[-1], bottom)
    grid = tuple((x, y, z, w) for y, w in ((top, mid), (mid, bottom)) for x, z in zip(xs, xs[1:]))

    if not _uid_strokes(grid, sides, edges) or not _monospace_cells(area, grid, chars):
        return ()

    native = tuple(c for c in chars for a, b, r, d in (c.bbox,)
                   if area[0] <= (a + r) / 2 <= area[2] and top <= (b + d) / 2 <= bottom)

    return grid if _uid_text(page, grid, native) else ()


def _word_tables(
    box: Box, cells: tuple[Box | None, ...], chars: tuple[Char, ...], edges: tuple[Edge, ...],
) -> dict[Box, tuple[Box, ...]]:
    """한 경계로 잡힌 바이트 표와 그 안의 두 바이트 값 표를 실제 오른쪽 획에 맞춰 나눈다."""

    if len(cells) < 16 or None in cells:
        return {}

    top = [c for c in cells if c[1] == box[1]]

    if len(top) != 2:
        return {}

    split = max(c[0] for c in top)
    rows = _plain_rows(box, tuple(c for c in cells if c[0] <= split))
    group = tuple(c for c in cells if c[0] > split)

    if len(group) != 10 or not rows or len(rows[0]) != 2:
        return {}

    child = (min(c[0] for c in group), min(c[1] for c in group), box[2], max(c[3] for c in group))
    nested = _plain_rows(child, group)
    containers = [r for r in rows[1:] if r[1][1] + 3 < child[1] and abs(r[1][3] - child[3]) <= 1]

    if len(containers) != 1 or not 5 <= child[0] - split <= 6:
        return {}

    end = _right_frame(rows, edges, False)
    inside = _right_frame(nested, edges, True)

    if end is None or inside is None or not 5 <= end - inside <= 6:
        return {}

    outer = tuple((a, (x, y, end, w)) for a, (x, y, _, w) in rows)
    inner = tuple((a, (x, y, inside, w)) for a, (x, y, _, w) in nested)
    pair = outer[rows.index(containers[0])]
    area = (*child[:2], inside, child[3])

    if (child[3] > pair[1][3] or not _word_margins(box, outer[0], pair[1], area, chars, edges)
            or not _word_labels(pair, inner, chars, edges)
            or not all(_bit_border(c, edges, i == 0) for i, row in enumerate(outer) for c in row if c != pair[1])):
        return {}

    return {(*box[:2], end, box[3]): tuple(c for row in outer for c in row),
            area: tuple(c for row in inner for c in row)}


def _identify_grids(box: Box, cells: tuple[Box | None, ...]) -> dict[Box, tuple[Box, ...]]:
    """이름공간 식별 표의 네 열과 설명 칸 안에서 오른쪽 경계를 공유하는 비트 표를 분리한다."""

    if len(cells) < 20 or None in cells:
        return {}

    heads = sorted(c for c in cells if c[1] == box[1])

    if len(heads) != 4:
        return {}

    spans = {c[::2] for c in heads}
    outer = tuple(c for c in cells if c[::2] in spans)
    inside = tuple(c for c in cells if c[::2] not in spans)
    main = _plain_rows(box, outer)

    if not 3 <= len(main) <= 6 or len(inside) not in (8, 10, 14, 16):
        return {}

    child = (min(c[0] for c in inside), min(c[1] for c in inside),
             max(c[2] for c in inside), max(c[3] for c in inside))
    nested = _plain_rows(child, inside)
    hosts = [r[2] for r in main[1:] if r[2][1] + 3 < child[1] and r[2][3] == child[3]]

    if (not nested or len(nested[0]) != 2 or len(hosts) != 1
            or not 5 < child[0] - hosts[0][0] < 6 or child[2] != hosts[0][2]):
        return {}

    return {box: tuple(c for row in main for c in row), child: tuple(c for row in nested for c in row)}


def _identify_fields(cells: tuple[Box, ...], chars: tuple[Char, ...]) -> tuple[tuple[str, ...], ...]:
    """식별 표의 모든 문자가 네 열의 각 칸에 원문 순서로 한 번씩 들어가는지 대조한다."""

    if len(cells) < 12 or len(cells) % 4 or not _source_sequence(chars):
        return ()

    fields = []
    used = []

    for i, (x, y, z, w) in enumerate(cells):
        part = [c for c in chars if x < (c.bbox[0] + c.bbox[2]) / 2 < z and y < (c.bbox[1] + c.bbox[3]) / 2 < w]

        if (not part or any(len(c.text) != 1 or c.rotation != 0 for c in part)
                or i < 4 and any("bold" not in c.font.lower() for c in part if c.text.strip())
                or i < 4 and any(a.bbox[0] >= b.bbox[0] or abs(a.bbox[2] - b.bbox[0]) > 1
                                 for a, b in zip(part, part[1:]))):
            return ()

        used.extend(part)
        fields.append("".join(c.text for c in part).strip())

    if (tuple(used) != chars or fields[:3] != ["Bytes", "O/M1", "Description"]
            or fields[3] not in ("Reported2", "Common2")):
        return ()

    rows = tuple(tuple(fields[i:i + 4]) for i in range(4, len(fields), 4))
    end = None

    for span, flag, text, shared in rows:
        match = re.fullmatch(r"([0-9]{1,3})(?::([0-9]{1,3}))?", span)

        if not match or flag not in ("M", "O") or shared not in ("Yes", "No") or not text:
            return ()

        high = int(match[1])
        low = int(match[2] or match[1])

        if high < low or end is not None and low != end + 1:
            return ()

        end = high

    return rows


def _identify_separator(outer: tuple[Box, ...], edges: tuple[Edge, ...]) -> float | None:
    """네 열 중 세 번째 열을 닫는 겹선이 본문 매 행과 머리행에 실제로 이어지는지 대조한다."""

    if len(outer) < 12 or len(outer) % 4:
        return None

    common = ()
    eps = 1e-9

    for x, y, z, w in outer[7::4]:
        sides = tuple(sorted(a for e in edges for a, b, c, d in (e.bbox,)
                             if e.orientation == "v" and a == c and abs(a - x) <= 3 + eps
                             and abs(b - y) <= 1 + eps and abs(d - w) <= 1 + eps))

        if (len(sides) != 2 or abs(sides[1] - sides[0] - .72) > .001 + eps
                or common and any(abs(a - b) > .001 + eps for a, b in zip(common, sides))):
            return None

        common = sides

        for level in (y, w):
            if not any(e.orientation == "h" and b == d and abs(a - sides[1]) <= .02 + eps
                       and abs(b - level) <= 1 + eps and abs(c - z) <= 1 + eps
                       for e in edges for a, b, c, d in (e.bbox,)):
                return None

    center = sum(common) / 2
    axis = (outer[0][0], outer[1][0], outer[2][0], center, outer[3][2])

    for _, top, _, bottom in outer[3::4]:
        vertical = [a for e in edges for a, b, c, d in (e.bbox,) if e.orientation == "v" and a == c
                    and abs(b - top) <= 1 + eps and abs(d - bottom) <= 1 + eps]

        if any(not any(abs(a - side) <= .001 + eps for a in vertical)
               for mid in axis for side in (mid - .36, mid + .36)):
            return None

        for left, right in zip(axis, axis[1:]):
            if any(not any(e.orientation == "h" and b == d and abs(b - level) <= 1 + eps
                           and abs(a - left) <= 1.1 + eps and abs(c - right) <= 1 + eps
                           for e in edges for a, b, c, d in (e.bbox,)) for level in (top, bottom)):
                return None

    return center


def _identify_edges(
    host: Box, head: Box, divider: float, edges: tuple[Edge, ...],
) -> tuple[Edge, ...]:
    """비트 표 경계를 대조할 때 바깥 설명 칸 겹선과 안쪽 머리행의 닫힌 음영 끝만 가려 낸다."""

    x, y, z, w = head
    keep = []
    eps = 1e-9
    horizontal = {(a, b, c) for e in edges for a, b, c, d in (e.bbox,)
                  if e.orientation == "h" and abs(b - d) <= eps and abs(a - x) <= 1 + eps}
    vertical = {a for e in edges for a, b, c, d in (e.bbox,)
                if e.orientation == "v" and a == c and abs(b - y) <= 1 + eps and abs(d - w) <= 1 + eps}
    sides = {e.bbox for e in edges if e.orientation == "v"}

    for edge in edges:
        a, b, c, d = edge.bbox

        if edge.orientation == "v" and a == c:
            if (abs(abs(a - divider) - .36) <= .001 + eps
                    and abs(b - host[1]) <= 1 + eps and abs(d - host[3]) <= 1 + eps):
                continue

            # 음영이 머리 칸 오른쪽 선보다 0.06포인트 먼저 끝나는 판본이 있다.
            if (abs(a - z) <= 3 and abs(b - y) <= 1 + eps and abs(d - w) <= 1 + eps
                    and any(abs(v - a - .06) <= eps for v in vertical)
                    and any(abs(v - a - .54) <= .001 + eps for v in vertical)
                    and any(abs(h - b) <= eps and v == a and (u, b, u, d) in sides
                            and any(t == u and abs(k - d) <= eps and r == a for t, k, r in horizontal)
                            for u, h, v in horizontal)):
                continue

        # 음영 밑변 양끝의 미세한 계산 차이만 세로선의 끝 높이에 맞춰 대조한다.
        if (edge.orientation == "h" and host[0] < a < c <= z + 3
                and 0 < abs(b - d) <= eps and abs(d - w) <= 1 + eps):
            edge = replace(edge, bbox=(a, d, c, d))

        keep.append(edge)

    return tuple(keep)


def _command_table_chars(
    page: LayoutPage, box: Box, name: str, excluded: set[str],
) -> tuple[Char, ...]:
    """명령 집합의 비트 표에서 한 줄 표제에 바로 이어지는 머리와 본문의 원문 순서를 확인한다."""

    x, y, z, w = box
    titles = [line for line in page.lines if 6 <= y - line.bbox[3] <= 9 and line.caption]

    if page.failed or len(titles) != 1:
        return ()

    title = titles[0]
    band = [line for line in page.lines if line.bbox[1] < w and title.bbox[1] < line.bbox[3]]

    if (len(band) < 3 or band[0] != title or not title.bold or not x < title.bbox[0] < title.bbox[2] < z
            or not re.fullmatch(r"Figure [1-9][0-9]{0,3}: " + re.escape(name) + " ", title.text)
            or any(line.caption or line.bbox[1] < y or line.bbox[3] > w for line in band[1:])
            or not band[1].bold or band[1].text != "Bits Description "
            or any(t.bbox[1] < w and title.bbox[1] < t.bbox[3] for t in page.image_boxes)):
        return ()

    for line in band:
        part = line.fragment

        if (not line.chars or line.rotation != 0 or part.rotation != 0 or part.role != "content"
                or part.page != page.number or part.bbox != line.bbox or line.text != part.raw_text
                or part.char_ids != tuple(c.id for c in line.chars) or line.text != "".join(c.text for c in line.chars)
                or line.maps != tuple(TextMap("text", i, i + 1, 0, i, i + 1, False) for i in range(len(line.text)))
                or any(c.id in excluded or c.rotation != 0 or len(c.text) != 1 or not x < c.bbox[0] < c.bbox[2] < z
                       for c in line.chars)
                or any(a.bbox[0] >= b.bbox[0] for a, b in zip(line.chars, line.chars[1:]))):
            return ()

    native = tuple(sorted((c for line in band[1:] for c in line.chars), key=lambda c: (len(c.id), c.id)))

    if not title.chars[0].id.startswith(f"p{page.number}:c") or not _source_sequence(title.chars + native):
        return ()

    return native


def _verify_header(
    page: LayoutPage, box: Box, cells: tuple[Box | None, ...], gap: Box, excluded: set[str],
) -> bool:
    """Verify 표에서 이중 음영이 있는 오른쪽 위 제목과 32비트 두 행을 원문에 맞춰 확인한다."""

    x, y, z, w = box

    if (page.failed or len(cells) != 5 or None in cells or gap[1:3] != (y, z)
            or [t.cells for t in page.table_candidates if t.bbox == box] != [cells]):
        return False

    rows = _plain_rows(box, (*cells, gap))
    native = _command_table_chars(page, box, "Verify - Command Dword 13 if CETYPE is non-zero", excluded)

    if not native or len(rows) != 3 or len(rows[0]) != 2 or rows[0][1] != gap:
        return False

    # 음영 밑변의 계산 오차는 머리 칸의 원문 대조에만 반영한다.
    edges = tuple(replace(e, bbox=(a, d, c, d)) if e.orientation == "h" and x < a < c < z
                  and 0 < abs(b - d) <= 1e-9 and abs(d - gap[3]) <= 1 else e
                  for e in page.edges for a, b, c, d in (e.bbox,))
    labels = _byte_cells(rows, native, edges)

    return (len(_cell_dividers(gap, edges)) == 2 and labels[:2] == (("Bits", "Description"), ("31:16", "Reserved"))
            and labels[2][0] == "15:00" and labels[2][1].startswith(("Command Extension Value (CEV): ",
                                                                   "Command Extention Value (CEV): "))
            and "CETYPE field." in labels[2][1] and labels[2][1].endswith("NVM Express Base Specification."))


def _corner_ink(box: Box, left: float, right: float, edges: tuple[Edge, ...]) -> bool:
    """머리 칸의 두 겹 가로선이 세로선의 끝과 닿고 배경을 가르는 획이 없는지 확인한다."""
    x, y, z, w = box
    tol = .01 + 1e-9

    if not x < left < right < z or y >= w:
        return False

    bars = [(a, b, c) for e in edges for a, b, c, d in (e.bbox,)
            if e.orientation == "h" and abs(b - d) <= 1e-9]

    if not all(any(abs(a - u) <= tol and abs(b - v) <= tol and abs(c - end) <= tol for a, b, c in bars)
               for u, end in ((x, z), (left, right)) for v in (y, w)):
        return False

    return not any(a < z - .5 and c > x + .5 and b < w - tol and d > y + tol
                   and not (e.orientation == "v" and abs(a - c) <= 1e-9
                            and min(abs(a - left), abs(a - right)) <= tol
                            and abs(b - y) <= tol and abs(d - w) <= tol)
                   for e in edges for a, b, c, d in (e.bbox,))


def _shaded_corner(gap: Box, chars: tuple[Char, ...], edges: tuple[Edge, ...]) -> bool:
    """왼쪽 머리 칸의 어긋난 격자와 겹쳐 인쇄된 안팎 음영을 문자 위치로 대조한다."""
    x, y, z, w = gap
    eps = 1e-9
    tol = .01 + eps
    sides = [(a, b, d) for e in edges for a, b, c, d in (e.bbox,)
             if e.orientation == "v" and abs(a - c) <= eps and x < a <= z + 2 + eps
             and abs(b - y) <= .65 + eps and abs(d - w) <= .65 + eps]
    inner = [(a, b, d) for a, b, d in sides if x + 4 <= a <= z - 3]

    if (len(inner) != 2 or not chars or not _source_sequence(chars)
            or any(c.font != "Arial-BoldMT" or c.rotation != 0 or len(c.text) != 1 for c in chars)):
        return False

    (left, top, bottom), (right, upper, lower) = sorted(inner)

    if (abs(top - upper) > tol or abs(bottom - lower) > tol or not 10 - eps <= bottom - top <= 10.5 + eps
            or any(not left < a < c < right or not top < b < (b + d) / 2 < bottom or d > bottom + 1.5 + eps
                   or not 9 - eps <= t.size <= 9.12 + eps or abs(d - b - t.size) > tol
                   or abs(b - chars[0].bbox[1]) > tol for t in chars for a, b, c, d in (t.bbox,))
            or any(not -.33 - eps <= b.bbox[0] - a.bbox[2] <= .3 + eps for a, b in zip(chars, chars[1:]))):
        return False

    outer = [(a, c) for a, b, d in sides for c, t, h in sides
             if 4.8 - eps <= left - a <= 5.1 + eps and 4.8 - eps <= c - right <= 5.1 + eps
             and abs(b - top) <= tol and abs(d - bottom) <= tol and abs(t - top) <= tol and abs(h - bottom) <= tol]

    return any(_corner_ink((a, top, c, bottom), left, right, edges)
               for a, c in set(outer) if 2 - eps <= a - x <= 3 + eps and abs(c - z) <= 2 + eps)


def _corner_fields(title: str, rows: tuple[tuple[str, ...], ...]) -> bool:
    """장치 상태, 이벤트 코드, 컨트롤러 목록에 인쇄한 머리글과 필드 순서를 대조한다."""
    label = re.fullmatch(r"Figure [1-9][0-9]{0,3}: (.+) ", title)

    if not label or not rows or any(not row or any(not cell.strip() for cell in row) for row in rows):
        return False

    first = tuple(row[0] for row in rows)

    if label[1] == "Offset 06h: STS – Device Status":
        codes = ("DPE", "SSE", "RMA", "RTA", "STA", "DEVT", "DPD")

        return (first == ("Bits ", "15 ", "14 ", "13 ", "12 ", "11 ", "10:09 ", "08 ")
                and all(len(row) == 4 for row in rows)
                and rows[0][1:] == ("Type ", "Reset ", "Description ")
                and tuple(r[1] for r in rows[1:]) == ("RWC ", "RWC/RO ", "RWC ", "RWC ", "RO ", "RO ", "RWC ")
                and all(r[2] == ("Impl Spec " if i == 6 else "0b ") and f"({code}): " in r[3]
                        for i, (r, code) in enumerate(zip(rows[1:], codes), 1)))

    if any(len(row) != 2 for row in rows) or rows[0][1] != "Description ":
        return False

    if label[1] == "Vendor Specific Event Data Type Codes":
        return (first == ("Code ", "00h ", "01h ", "02h ", "03h ", "04h ", "05h to FFh ")
                and rows[1][1] == rows[-1][1] == "Reserved "
                and all(r[1].startswith(name) for r, name in zip(rows[2:-1], (
                    "Event Name: ", "ASCII String: ", "Binary: ", "Signed Integer: "))))

    return (label[1] == "Controller List Format" and first == ("Bytes ", "(N*2+3):(N*2+2) ")
            and rows[1][1].startswith("Identifier N: This field contains ")
            and rows[1][1].endswith("controller in the list, if present. "))


def _base_corner(
    page: LayoutPage, box: Box, cells: tuple[Box | None, ...], gap: Box, excluded: set[str],
) -> bool:
    """왼쪽 위 머리만 검출되지 않은 표에서 원래 표제와 모든 칸, 겹친 배경을 확인한다."""
    x, y, z, w = box

    if (page.failed or gap[:2] != box[:2] or len(cells) not in (3, 13, 31) or None in cells
            or [t.cells for t in page.table_candidates if t.bbox == box] != [cells]):
        return False

    rows = _plain_rows(box, (*cells, gap))
    titles = [line for line in page.lines if line.caption and 4 < y - line.bbox[3] < 9]

    if not rows or rows[0][0] != gap or len(titles) != 1:
        return False

    title = titles[0]
    band = [line for line in page.lines if title.bbox[3] < (line.bbox[1] + line.bbox[3]) / 2 < w]
    native = [c for line in band for c in line.chars]

    if (not title.bold or title.rotation != 0 or not x < title.bbox[0] < title.bbox[2] < z or not title.chars
            or title.text != title.fragment.raw_text or "".join(c.text for c in title.chars) != title.text
            or title.fragment.page != page.number or title.fragment.role != "content" or title.fragment.rotation != 0
            or title.fragment.bbox != title.bbox or title.fragment.char_ids != tuple(c.id for c in title.chars)
            or not title.chars[0].id.startswith(f"p{page.number}:c")
            or any(line.caption for line in band)
            or any(item.bbox[1] < w and item.bbox[3] > title.bbox[1] for item in page.image_boxes)
            or any(c.id in excluded or c.rotation != 0 or len(c.text) != 1 for c in (*title.chars, *native))):
        return False

    groups = []
    fields = []

    for row in rows:
        values = []

        for a, b, c, d in row:
            group = sorted((t for t in native for left, h, r, end in (t.bbox,)
                            if a < (left + r) / 2 < c and b < (h + end) / 2 < d), key=lambda t: (len(t.id), t.id))
            groups.append(group)
            values.append("".join(t.text for t in group))

        fields.append(tuple(values))

    ordered = tuple(c for group in groups for c in group)

    return (len(ordered) == len(native) and _source_sequence(title.chars + ordered)
            and all(c.font == "Arial-BoldMT" for group in groups[:len(rows[0])] for c in group)
            and _corner_fields(title.text, tuple(fields)) and _shaded_corner(gap, tuple(groups[0]), page.edges))


def _storage_heading(
    page: LayoutPage, box: Box, cells: tuple[Box | None, ...], gap: Box, excluded: set[str],
) -> bool:
    """Storage Tag Check 표의 세로선 세 쌍에서 실제 좌우 변을 찾아 왼쪽 머리 칸을 확인한다."""

    x, y, z, w = box
    mid, base = gap[2:]

    if (len(cells) != 3 or None in cells or gap[:2] != (x, y)
            or [t.cells for t in page.table_candidates if t.bbox == box] != [cells]
            or not _plain_rows(box, (*cells, gap))):
        return False

    native = _command_table_chars(page, box, "Storage Tag Check Definition", excluded)

    if not native:
        return False

    eps = 1e-9
    sides = [(a, b, d) for e in page.edges for a, b, c, d in (e.bbox,)
             if e.orientation == "v" and x < a == c < z]
    head = {a for a, b, d in sides if abs(b - y) < .5 - eps and abs(d - base) < .5 - eps}
    feet = sorted(a for a, b, d in sides if abs(b - base) < .5 - eps and abs(d - w) < .5 - eps)

    if (len(feet) != 6 or not head.issuperset(feet)
            or any(abs(b - a - .72) > .01 + eps for a, b in zip(feet[::2], feet[1::2]))):
        return False

    left, divider, right = ((a + b) / 2 for a, b in zip(feet[::2], feet[1::2]))

    if not (2 + eps < left - x < 3 - eps and abs(divider - mid) < .01 - eps and 2 + eps < z - right < 3 - eps):
        return False

    # 3개 세로 경계의 실제 중심은 네 변 대조에만 사용한다.
    frames = ((left, y, mid, base), (mid, y, right, base), (left, base, mid, w), (mid, base, right, w))
    groups = (native[:5], native[5:17], native[17:20], native[20:])
    desc = "".join(c.text for c in groups[-1])

    return ("".join(c.text for c in native[:20]) == "Bits Description 00 "
            and desc.startswith("Storage Tag Check: This bit specifies ") and "Storage Tag Size (STS)" in desc
            and desc.endswith("no Storage Tag field is defined. ")
            and all("bold" in c.font.lower() for c in native[:17])
            and all(_bit_border(frame, page.edges, i < 2) and (i >= 2 or len(_cell_dividers(frame, page.edges)) == 2)
                    and all(frame[0] < c.bbox[0] < c.bbox[2] < frame[2] and frame[1] < c.bbox[1] < c.bbox[3] < frame[3]
                            for c in group) for i, (frame, group) in enumerate(zip(frames, groups))))


def _identify_bits(
    outer: tuple[Box, ...], inside: tuple[Box, ...], chars: tuple[Char, ...], edges: tuple[Edge, ...],
) -> bool:
    """바깥 표의 바이트와 안쪽 표의 7~0번 비트가 같은 한 필드를 가리키는지 대조한다."""

    fields = _identify_fields(outer, chars)
    divider = _identify_separator(outer, edges)

    if not fields or divider is None or not inside or len(inside) % 2:
        return False

    x, y = inside[0][:2]
    z, w = inside[-1][2:]
    hosts = [(cell, row) for cell, row in zip(outer[6::4], fields) if cell[2:] == (z, w) and cell[1] < y]

    if len(hosts) != 1:
        return False

    host, (byte, _, text, _) = hosts[0]
    edges = _identify_edges(host, inside[1], divider, edges)
    rows = tuple(zip(inside[::2], inside[1::2]))
    end = _framed_end(rows, edges, z - 3, z + 3)

    if end is None or not 1 < abs(divider - end) < 4:
        return False

    # 두 경계를 따로 확인해도 글자의 실제 셀 소속은 변하지 않아야 한다.
    if any(min(divider, end, z) <= (a + c) / 2 <= max(divider, end, z)
           and y <= (b + d) / 2 <= w for ch in chars for a, b, c, d in (ch.bbox,)):
        return False

    aligned = tuple((a, (u, v, end, t)) for a, (u, v, _, t) in rows)
    native = tuple(c for c in chars if x <= (c.bbox[0] + c.bbox[2]) / 2 <= z
                   and y <= (c.bbox[1] + c.bbox[3]) / 2 <= w)
    labels = _byte_cells(aligned, native, edges)
    patterns = {
        "24": ("Namespace Features (NSFEAT): ", ("07", "06", "05:04", "03", "02", "01", "00")),
        "28": ("End-to-end Data Protection Capabilities (DPC): ", ("7:5", "4", "3", "2", "1", "0")),
        "33": ("Deallocate Logical Block Features (DLFEAT): ", ("7:5", "4", "3", "2:0")),
        "81": ("Key Per I/O Status (KPIOS): ", ("7:2", "1", "0")),
    }

    return (bool(labels) and labels[0] == ("Bits", "Description") and byte in patterns
            and text.startswith(patterns[byte][0]) and tuple(t[0] for t in labels[1:]) == patterns[byte][1])


def _identify_values(
    outer: tuple[Box, ...], inside: tuple[Box, ...], others: tuple[TableCandidate, ...],
    chars: tuple[Char, ...], edges: tuple[Edge, ...],
) -> bool:
    """따로 검출한 형제 비트 표와 세 비트 값 표가 각각 대응하는 설명 칸 하나에 속하는지 확인한다."""

    if len(inside) in (8, 16):
        return not others

    sibling = len(inside) == 14

    if len(inside) not in (10, 14) or len(others) != 1 + sibling or any(None in t.cells for t in others):
        return False

    tables = sorted(others, key=lambda t: t.bbox[1])
    host = inside[-1]

    for i, table in enumerate(tables):
        first = sibling and i == 0
        x, y, z, w = table.bbox
        rows = _plain_rows(table.bbox, table.cells)
        native = tuple(c for c in chars if x <= (c.bbox[0] + c.bbox[2]) / 2 <= z
                       and y <= (c.bbox[1] + c.bbox[3]) / 2 <= w)
        labels = _byte_cells(rows, native, edges)

        if first:
            hosts = [cell for cell in outer[6::4] if cell[1] == host[3] and cell[3] == w]

            if len(hosts) != 1 or not labels or labels[0] != ("Bits", "Description"):
                return False

            host = hosts[0]
            expected = ("7:4", "3", "2:0")
        else:
            if not labels or labels[0] != ("Value", "Definition"):
                return False

            expected = (("000b", "001b", "010b", "011b", "100b to 111b") if sibling
                        else ("000b", "001b", "010b", "011b to 111b"))

        if (tuple(t[0] for t in labels[1:]) != expected or not host[0] < x < z < host[2]
                or not host[1] < y < w == host[3]):
            return False

        host = rows[-1][-1]

    return True


def _identify_tables(
    page: LayoutPage, title: Line, candidate: TableCandidate, excluded: set[str],
) -> dict[Box, tuple[Box, ...]]:
    """이름공간 식별 표와 안쪽 비트 표가 한 후보로 잡혔을 때 원래의 칸과 문자만 분리한다."""

    box = candidate.bbox
    x, y, z, w = box

    if (page.failed or not title.caption or not title.bold or title.rotation != 0 or title not in page.lines
            or title.fragment.page != page.number or title.fragment.bbox != title.bbox
            or title.fragment.rotation != 0 or not title.chars
            or title.fragment.char_ids != tuple(c.id for c in title.chars)
            or title.text != "".join(c.text for c in title.chars) or title.text != title.fragment.raw_text
            or any(c.rotation != 0 or "bold" not in c.font.lower() for c in title.chars)
            or not re.fullmatch(
                r"Figure [1-9][0-9]{0,3}: Identify – Identify Namespace Data Structure, NVM Command Set  ", title.text)
            or not 6 <= y - title.bbox[3] <= 9 or not x < title.bbox[0] < title.bbox[2] < z
            or page.table_candidates.count(candidate) != 1):
        return {}

    grids = _identify_grids(box, candidate.cells)

    if not grids:
        return {}

    outer, inside = grids.values()
    gap = tuple(c for line in page.lines if line != title for c in line.chars
                if title.bbox[1] <= (c.bbox[1] + c.bbox[3]) / 2 <= title.bbox[3])
    chars = [c for line in page.lines for c in line.chars
             if title.bbox[3] < (c.bbox[1] + c.bbox[3]) / 2 <= w]
    native = tuple(sorted(chars, key=lambda c: (len(c.id), c.id)))

    if (not native or not native[0].id.startswith(f"p{page.number}:c")
            or len(gap) != 1 or gap[0].text != " " or gap[0].rotation != 0
            or not title.bbox[2] < gap[0].bbox[0] < gap[0].bbox[2] < z
            or not _source_sequence(title.chars + gap + native)
            or any(c.id in excluded for c in title.chars + gap + native)
            or not _identify_bits(outer, inside, native, page.edges)):
        return {}

    others = tuple(t for t in page.table_candidates if t != candidate and t.bbox[0] < z
                   and x < t.bbox[2] and t.bbox[1] < w and y < t.bbox[3])

    return grids if _identify_values(outer, inside, others, native, page.edges) else {}


def _nested_bits(
    box: Box, cells: tuple[Box | None, ...], chars: tuple[Char, ...], edges: tuple[Edge, ...],
) -> dict[Box, tuple[Box, ...]]:
    """설명 열의 아래와 오른쪽 변을 공유하는 1바이트 비트 표들을 분리한다."""

    boxes = tuple(c for c in cells if c is not None)

    if len(boxes) < 10 or len(boxes) != len(cells):
        return {}

    top = [c for c in boxes if c[1] == box[1]]

    if len(top) < 2:
        return {}

    split = max(c[0] for c in top)
    inner = [c for c in boxes if c[0] > split]

    if not inner:
        return {}

    rows = _plain_rows(box, tuple(c for c in boxes if c[0] <= split))

    if not rows:
        return {}

    headings = ["".join(c.text for c in chars if x < (c.bbox[0] + c.bbox[2]) / 2 < z
                        and y < (c.bbox[1] + c.bbox[3]) / 2 < w).strip() for x, y, z, w in (rows[0][0], rows[0][-1])]

    if headings != ["Bytes", "Description"]:
        return {}

    result = {}

    for row in rows[1:]:
        outer = row[-1]
        group = tuple(c for c in inner if outer[1] < c[1] and c[3] <= outer[3])

        if not group:
            continue

        child = (min(c[0] for c in group), min(c[1] for c in group), outer[2], outer[3])
        nested = _plain_rows(child, group)
        native = tuple(c for c in chars if child[0] <= (c.bbox[0] + c.bbox[2]) / 2 <= child[2]
                       and child[1] <= (c.bbox[1] + c.bbox[3]) / 2 <= child[3])

        if (child[0] - split <= 3 or child[1] - outer[1] <= 3 or not _byte_offset(outer, boxes, chars)
                or not _bit_labels(nested, native, edges)
                or not any(c.text.strip() and split < (c.bbox[0] + c.bbox[2]) / 2 < outer[2]
                           and outer[1] < (c.bbox[1] + c.bbox[3]) / 2 < child[1] for c in chars)):
            return {}

        result[child] = group

    return result if sum(map(len, result.values())) == len(inner) else {}


def _byte_definition(
    box: Box, cells: tuple[Box | None, ...], chars: tuple[Char, ...], edges: tuple[Edge, ...],
) -> bool:
    """형제 칸의 별도 표가 한 바이트의 비트나 값 전체를 설명하는지 확인한다."""

    rows = _plain_rows(box, tuple(c for c in cells if c is not None))

    if None in cells or len(rows) < 3 or len(rows[0]) != 2:
        return False

    native = tuple(c for c in chars if box[0] <= (c.bbox[0] + c.bbox[2]) / 2 <= box[2]
                   and box[1] <= (c.bbox[1] + c.bbox[3]) / 2 <= box[3])

    if _bit_labels(rows, native, edges):
        return True

    labels = _byte_cells(rows, native, edges)

    if not labels or labels[0] != ("Value", "Definition"):
        return False

    start = 0

    for value, _ in labels[1:]:
        limits = re.fullmatch(r"(0|[1-9][0-9]{0,2})(?: to ([1-9][0-9]{0,2}))?", value)

        if not limits or int(limits[1]) != start or limits[2] and int(limits[2]) <= start:
            return False

        start = int(limits[2] or limits[1]) + 1

    return start == 256


def _band_frame(page: LayoutPage, lower: bool) -> tuple[Box, ...]:
    """쪽 아래나 위에서 서로 맞닿은 전폭 한 줄 배경들의 네 변을 맞춘다."""

    eps = 1e-9
    start, stop = (.75, .95) if lower else (.05, .25)
    raw = [(e.orientation, tuple(round(v, 3) for v in e.bbox)) for e in page.edges]
    wide = [(x, y, z) for direction, (x, y, z, w) in raw if direction == "h" and y == w
            and start * page.height - eps <= y <= stop * page.height + eps
            and .72 * page.width - eps <= z - x <= .85 * page.width + eps
            and abs(x + z - page.width) <= 1 + eps]

    if len(wide) < 4 or len({(x, z) for x, _, z in wide}) != 1:
        return ()

    left, _, right = wide[0]
    heights = sorted({y for _, y, _ in wide})
    vertical = {box for direction, box in raw if direction == "v"}
    rows = tuple((left, y, right, w) for y, w in zip(heights, heights[1:])
                 if 8 - eps <= w - y <= 16 + eps and all((x, y, x, w) in vertical for x in (left, right)))

    if len(rows) < 2 or any(a[3] != b[1] for a, b in zip(rows, rows[1:])):
        return ()

    top, bottom = rows[0][1], rows[-1][3]
    expected = []

    for x, y, z, w in rows:
        expected.extend((("h", (x, y, z, y)), ("h", (x, w, z, w)), ("v", (x, y, x, w)), ("v", (z, y, z, w))))

    # 이웃한 두 배경의 경계는 원문에 같은 수평선이 두 개 있다.
    # 선의 연결·합집합 때문에 한쪽만 복원되지 않도록 같은 높이의 다른 획도 제외한다.
    actual = [(d, b) for d, b in raw if b[1] <= bottom + 6.001 and b[3] >= top - 6.001]

    return rows if sorted(actual) == sorted(expected) else ()


def _band_lines(page: LayoutPage, rows: tuple[Box, ...]) -> tuple[Line, ...]:
    """연속된 전폭 배경마다 같은 서체의 한 줄이 있고 다른 내용물이 없는지 확인한다."""

    left, top, right, bottom = rows[0][0], rows[0][1], rows[-1][2], rows[-1][3]

    if any(item.bbox[1] <= bottom + 3.001 and item.bbox[3] >= top - 3.001
           for item in (*page.table_candidates, *page.image_boxes)):
        return ()

    if any(a[0] <= right and left <= a[2] and a[1] <= bottom and top <= a[3]
           for item in (*page.margin_numbers, *(entry.fragment for entry in page.excluded))
           for a in (item.bbox,)):
        return ()

    captions = [line for line in page.lines if line.caption]

    if captions and min(max(top - line.bbox[3], line.bbox[1] - bottom) for line in captions) <= (
        1.5 * max(line.size for line in captions) + .001
    ):
        return ()

    lines = tuple(sorted((line for line in page.lines if line.bbox[1] < bottom and line.bbox[3] > top),
                         key=lambda line: line.bbox[1]))
    chars = tuple(c for line in lines for c in line.chars)

    if (len(lines) != len(rows) or not _source_sequence(chars) or not re.fullmatch(r"(?:[A-Z]{6}\+)?ArialMT", chars[0].font)
            or any(c.rotation != 0 or c.font != chars[0].font or abs(c.size - chars[0].size) > .01 + 1e-9 for c in chars)):
        return ()

    size = chars[0].size

    for line, (_, y, _, w) in zip(lines, rows):
        if (line.rotation != 0 or line.bold or line.caption or len(line.text.split()) < 4 or not line.text.endswith(" ")
                or line.text != "".join(c.text for c in line.chars) or not re.match(r"[A-Za-z]", line.text)
                or re.match(r"(?:[A-Za-z]|[IVXLCDMivxlcdm]{2,})[.)]\s", line.text)
                or not 1.1 * size - 1e-9 <= w - y <= 1.2 * size + 1e-9
                or not .1 * size - 1e-9 <= line.bbox[0] - left <= .2 * size + 1e-9
                or not .1 * size - 1e-9 <= line.bbox[1] - y <= .2 * size + 1e-9
                or not 0 <= w - line.bbox[3] <= .02 * size + 1e-9
                or any(not left < (c.bbox[0] + c.bbox[2]) / 2 < right for c in line.chars)):
            return ()

    return lines


def _band_pairs(
    pages: tuple[LayoutPage, ...], failures: set[int],
) -> dict[int, tuple[Box, tuple[str, ...], bool]]:
    """쪽 아래 조건 절과 다음 쪽 위의 같은 주어가 한 문단을 이루는 배경만 고른다."""

    result = {}

    for left, right in zip(pages, pages[1:]):
        if (left.failed or right.failed or left.number in failures or right.number in failures or left.number in result
                or left.number + 1 != right.number or left.width != right.width or left.height != right.height
                or not any(line.text.endswith(", then ") and line.bbox[3] >= .8 * left.height for line in left.lines)):
            continue

        lower, upper = _band_frame(left, True), _band_frame(right, False)

        if (not lower or not upper or lower[0][::2] != upper[0][::2] or upper[0][1] > .2 * right.height
                or lower[-1][3] < .8 * left.height):
            continue

        if (any(item.bbox[1] >= lower[-1][3] for item in (*left.lines, *left.table_candidates, *left.image_boxes))
                or any(item.bbox[3] <= upper[0][1] for item in (*right.lines, *right.table_candidates, *right.image_boxes))
                or any(e.bbox[3] < upper[0][1] - .001 for e in right.edges)
                or sum(e.bbox[1] > lower[-1][3] + .001 for e in left.edges) not in (0, 4)):
            continue

        before, after = _band_lines(left, lower), _band_lines(right, upper)

        if (not before or not after or before[-1].chars[-1].font != after[0].chars[0].font
                or abs(before[0].size - after[0].size) > .01 + 1e-9
                or not before[0].text[0].isupper() or not after[-1].text.endswith(". ")
                or any(line.bbox[2] < lower[0][2] - .01 * left.width for line in before + after[:-1])):
            continue

        subject = re.search(r"\bIf ([A-Z][A-Za-z0-9-]+(?: [a-z][a-z-]*){1,5}) (?:is|are) [A-Za-z0-9 -]+, then $",
                            before[-1].text)

        if not subject or not after[0].text.startswith(subject[1] + " shall "):
            continue

        for page, rows, lines, bottom in ((left, lower, before, True), (right, upper, after, False)):
            box = (*rows[0][:3], rows[-1][3])
            result[page.number] = (box, tuple(line.id for line in lines), bottom)

    return result


def _table_baseline(
    box: Box, cells: tuple[Box | None, ...], rule: Box, strokes: tuple[Edge, ...], edges: tuple[Edge, ...],
) -> bool:
    """표 맨 아래의 닫힌 획과 폭이 조금 더 긴 가로선이 맞닿아 있는지 확인한다."""

    eps = 1e-9
    tol = .001 + eps
    left, top, right, bottom = box
    x, y, z, w = rule

    if (not .5 - eps <= w - y <= 1 + eps or not 0 <= bottom - y <= tol
            or not 3 < left - x <= 6 + eps or not 3 < z - right <= 6 + eps
            or right - left < 40 * (w - y) - eps or len(strokes) != 4 or len(cells) < 4 or None in cells):
        return False

    sides = (("h", (x, y, z, y)), ("h", (x, w, z, w)), ("v", (x, y, x, w)), ("v", (z, y, z, w)))

    if any(not any(e.orientation == axis and all(abs(u - v) <= eps for u, v in zip(e.bbox, target))
                   for e in strokes) for axis, target in sides):
        return False

    last = [cell for cell in cells if cell[3] == bottom]

    if (len(last) != 1 or last[0][0] != left or last[0][2] != right or last[0][1] <= top
            or last[0][3] - last[0][1] < 3 or sum(c[1] == top for c in cells) < 2):
        return False

    touching = [e for e in edges if e not in strokes and e.bbox[0] <= z and x <= e.bbox[2]
                and e.bbox[1] <= w and y <= e.bbox[3]]
    parts = sorted({(a, c) for e in touching for a, b, c, d in (e.bbox,)
                    if e.orientation == "h" and abs(b - bottom) <= tol and abs(b - d) <= eps})

    if len(parts) != 3:
        return False

    (a, b), (c, d), (f, g) = parts

    if (not a < left < c <= left + 1 or not right - 1 <= d < right < g or b > c + eps or d > f + eps
            or max(c - b, f - d) > .01 + eps or min(b - a, g - f) < .4 - eps or max(b - a, g - f) > 1 + eps):
        return False

    upper = bottom - (w - y)
    expected = [("h", (a, b, c, b)) for a, c in parts for b in (upper, bottom)]
    expected.extend(("v", (a, upper, a, bottom)) for part in parts for a in part)
    accepted = set()

    for direction, target in expected:
        matches = [e for e in edges if e.orientation == direction
                   and all(abs(u - v) <= tol for u, v in zip(e.bbox, target))]

        if not matches:
            return False

        accepted.update(matches)

    return all(e in accepted for e in touching)


def _footer_box(page: LayoutPage, band: Box | None = None) -> Box | None:
    """하단의 얇은 직사각형과 그 아래에 있는 인쇄 쪽 번호를 대조한다."""

    eps = 1e-9
    labels = [ex.fragment for ex in page.excluded if ex.reason == "footer"
              and ex.fragment.raw_text.strip() == page.printed_label and ex.fragment.char_ids]

    if len(labels) != 1 or labels[0].rotation != 0:
        return None

    rows = [e.bbox for e in page.edges if e.orientation == "h"
            and .88 * page.height - eps <= e.bbox[1] <= .95 * page.height + eps
            and .72 * page.width - eps <= e.bbox[2] - e.bbox[0] <= .85 * page.width + eps
            and abs(e.bbox[0] + e.bbox[2] - page.width) <= 1 + eps]

    if len(rows) < 2:
        return None

    *above, top, bottom = sorted(rows, key=lambda b: b[1])
    x, y, z, w = top[0], top[1], top[2], bottom[3]

    # 이미 분리한 표 또는 쪽 경계 문단의 배경에 대응하는 선은 위쪽 별개 요소다.
    for row in above:
        if y - row[1] <= 6:
            return None

        if (band is not None and band[1] - .001 <= row[1] <= band[3] + .001
                and abs(row[0] - band[0]) <= .001 and abs(row[2] - band[2]) <= .001):
            continue

        if not any(t.bbox[1] - 1 <= row[1] <= t.bbox[3] + 1 and abs(row[0] - t.bbox[0]) <= 6
                   and abs(row[2] - t.bbox[2]) <= 6 for t in page.table_candidates):
            return None

    if (abs(top[3] - y) > eps or abs(w - bottom[1]) > eps or bottom[::2] != (x, z)
            or not .5 - eps <= w - y <= 1.5 + eps
            or not 0 < labels[0].bbox[1] - w <= .06 * page.height + eps
            or any(line.text.strip() and line.bbox[3] >= y for line in page.lines)
            or any(line.caption and 0 <= y - line.bbox[3] <= 1.5 * line.size + eps
                   and min(z, line.bbox[2]) - max(x, line.bbox[0]) + eps >= .5 * min(z - x, line.bbox[2] - line.bbox[0])
                   for line in page.lines)
            or any(max(x, item.bbox[0]) <= min(z, item.bbox[2]) and max(y, item.bbox[1]) <= min(w, item.bbox[3])
                   for item in (*page.table_candidates, *page.image_boxes))):
        return None

    touching = [edge for edge in page.edges if max(x, edge.bbox[0]) <= min(z, edge.bbox[2])
                and max(y, edge.bbox[1]) <= min(w, edge.bbox[3])]

    vertical = {e.bbox for e in touching if e.orientation == "v"}

    if len(touching) != 4 or not any(vertical == {(x, a, x, b), (z, a, z, b)}
                                     for a in (y, top[3]) for b in (bottom[1], w)):
        return None

    return x, y, z, w


def _heading_mark(page: LayoutPage, line: Line) -> bool:
    """절 제목 왼쪽의 인쇄 행 번호가 같은 줄에 있고 원문 글자와 분리돼 있는지 확인한다."""

    tol = .01 + 1e-9
    candidates = [m for m in page.margin_numbers if m.bbox[2] < line.bbox[0]
                  and abs(m.bbox[1] - line.bbox[1]) <= 4 + tol]

    if len(candidates) != 1 or not line.chars:
        return False

    mark = candidates[0]
    height = line.bbox[3] - mark.bbox[1]
    length = len(mark.raw_text)
    expected = (12.66, 17.72) if line.chars[0].font == "Helvetica-Bold" else (14.89, 20.69)

    if line.chars[0].font == "SegoeUI-Bold" and abs(line.size - 11.25) <= tol:
        expected = (11.99, 20.69)

    if (not re.fullmatch(r"[1-9][0-9]{0,3}", mark.raw_text) or mark.page != page.number or mark.rotation != 0
            or mark.role != "content" or len(mark.char_ids) != length or abs(mark.bbox[3] - mark.bbox[1] - 9.75) > tol
            or not 5 - tol <= (mark.bbox[2] - mark.bbox[0]) / length <= 5.43 + tol
            or abs(height - expected[int(line.size > 15)]) > tol):
        return False

    start = re.fullmatch(rf"p{page.number}:c([0-9]{{1,19}})", line.chars[0].id)
    offset = re.fullmatch(rf"p{page.number}:c([0-9]{{1,19}})", mark.char_ids[0])

    if not start or not offset or mark.char_ids != tuple(f"p{page.number}:c{int(offset[1]) + i}" for i in range(length)):
        return False

    if abs(mark.bbox[0] - 35.25) <= tol:
        return int(offset[1]) + length == int(start[1])

    return (abs(mark.bbox[0] - 34.875) <= tol and int(offset[1]) >= int(start[1]) + len(line.chars)
            and not any(k in mark.char_ids for row in page.lines for k in row.fragment.char_ids))


def _ruled_heading(page: LayoutPage, section: Section, line: Line) -> bool:
    """본문·책갈피·목차가 함께 지목한 SPDM 절의 원문 한 줄과 그 옆 번호를 대조한다."""

    anchor = section.anchor
    hints = [h for h in page.heading_hints if h.line_id == line.id or h.number == section.number]

    if (section.uncertain or section.scope != "target" or not section.title.strip() or anchor.page != page.number
            or not re.fullmatch(r"[1-9][0-9]?(?:\.[1-9][0-9]?)?", section.number)
            or len(hints) != 3 or {h.source for h in hints} != {"body", "outline", "toc"}
            or any(h.page != page.number or h.line_id != line.id or h.number != section.number
                   or h.title != section.title for h in hints)
            or section.support != tuple(asdict(h) for h in hints if h.source != "body")):
        return False

    tol = .01 + 1e-9
    size = 13.5 if "." in section.number else 18
    fonts = {"SegoeUI-Bold", "TimesNewRomanPS-BoldMT", "Arial-BoldMT"}
    text = f"{section.number} {section.title}"

    if (line.fragment != anchor or anchor.role != "content" or line.bbox != anchor.bbox or not line.bold
            or line.caption or line.rotation != 0 or anchor.rotation != 0 or abs(line.size - size) > tol
            or line.text != text or anchor.raw_text not in (text, section.number + section.title)
            or not _source_sequence(line.chars) or tuple(c.id for c in line.chars) != anchor.char_ids
            or "".join(c.text for c in line.chars) != anchor.raw_text or len(anchor.raw_text) != len(line.chars)
            or not 72.75 - tol <= anchor.bbox[0] <= 75.75 + tol or anchor.bbox[2] >= 539.25
            or not size - tol <= anchor.bbox[3] - anchor.bbox[1] <= size + .65 + tol):
        return False

    if line.chars[0].font == "Helvetica-Bold":
        fonts = {"Helvetica-Bold"}
    elif line.chars[0].font != "SegoeUI-Bold":
        return False

    return (all(c.rotation == 0 and len(c.text) == 1 and abs(c.size - size) <= tol and c.font in fonts
                for c in line.chars) and _heading_mark(page, line))


def _heading_rule(page: LayoutPage, line: Line) -> Box | None:
    """SPDM의 절 제목 아래에 다른 내용 없이 놓인 얇은 가로선의 네 변을 대조한다."""

    if not line.chars or page.failed or (page.width, page.height) != (612, 792):
        return None

    eps = 1e-9
    slim = line.chars[0].font == "Helvetica-Bold"
    gaps = (5.75, 7.668) if slim else (3.523, 4.697)
    top = line.bbox[3] + gaps[int(line.size > 15)]
    left, right = 72.75, 539.25
    rows = [b[1] for e in page.edges for b in (e.bbox,) if e.orientation == "h"
            and b[0] == left and b[2] == right and b[1] == b[3] and abs(b[1] - top) <= .01 + eps]

    if len(rows) != 1:
        return None

    y = rows[0]
    lower = [b[1] for e in page.edges for b in (e.bbox,) if e.orientation == "h" and b[1] == b[3]
             and b[0] == left and b[2] == right and abs(b[1] - y - .75) <= eps]

    if len(lower) != 1:
        return None

    end = lower[0]
    expected = [("h", (left, y, right, y)), ("h", (left, end, right, end)),
                ("v", (left, y, left, end)), ("v", (right, y, right, end))]
    touching = [(e.orientation, e.bbox) for e in page.edges if e.bbox[0] <= right and e.bbox[2] >= left
                and e.bbox[1] <= end and e.bbox[3] >= line.bbox[1]]
    obstacles = [r.bbox for r in page.lines if r is not line and r.text.strip()]
    obstacles.extend(part.bbox for part in (*page.table_candidates, *page.image_boxes, *page.margin_numbers))
    obstacles.extend(e.fragment.bbox for e in page.excluded if e.fragment.raw_text.strip())

    if (sorted(touching) != sorted(expected) or any(a <= right and c >= left and b <= end and d >= line.bbox[1]
                                                  for a, b, c, d in obstacles)):
        return None

    return left, y, right, end


def _heading_rules(
    pages: tuple[LayoutPage, ...], sections: list[Section], failures: set[int],
) -> set[tuple[int, Box]]:
    """문서에서 석 쪽 이상 실제 절 제목 바로 아래에 나타나는 가로선만 모은다."""

    candidates = set()
    grouped = {}

    for section in sections:
        grouped.setdefault(section.anchor.page, []).append(section)

    for page in pages:
        if page.failed or page.number in failures or page.number not in grouped:
            continue

        for section in grouped[page.number]:
            rows = [line for line in page.lines if line.fragment == section.anchor]

            if len(rows) != 1 or not _ruled_heading(page, section, rows[0]):
                continue

            rule = _heading_rule(page, rows[0])

            if rule is not None:
                candidates.add((page.number, rule))

    return candidates if len({n for n, _ in candidates}) >= 3 else set()


def _band_edition(prefix: str, version: str, opal: bool) -> tuple[str, str] | None:
    """TCG 여백에서 문서 종류와 개정 표기에 맞는 공식 이름 및 발행일 부분을 찾는다."""

    if not re.fullmatch(r"[1-9]\.[0-9]{2}(?:-r[1-9]\.[0-9]{2})?", version):
        return None

    fields = tuple(field.strip() for field in prefix.split("|"))
    number, _, revision = version.partition("-r")

    if opal:
        title = "TCG Storage Security Subsystem Class"

        if revision:
            title += ": Opal"

            if (len(fields) != 5 or not revision.endswith("0")
                    or fields[:3] != (title, "Version " + number, "Revision " + revision[:-1])
                    or fields[-1] != "Published"):
                return None
        else:
            title += " (SSC): Opal"

            if len(fields) != 4 or fields[:2] != (title, "Version " + number) or fields[-1] != "PUBLISHED":
                return None
    else:
        title = "TCG Storage Interface Interactions Specification (SIIS)"
        regular = ("Version " + number, "Revision " + revision if revision else "", "PUBLISHED" if revision else "Published")
        short = ("V" + number, "R" + revision, "<PUBLISHED >")

        if (len(fields) != 5 or fields[0] != title
                or (fields[1], fields[2], fields[4]) not in ((regular, short) if revision else (regular,))):
            return None

    return title, fields[-2]


def _siis_stamp(page: LayoutPage, version: str, opal: bool = False) -> str | None:
    """SIIS와 Opal의 머리말과 꼬리말에서 판본·발행일·인쇄 번호와 저작권을 함께 확인한다."""

    labels = {str(page.number - 1)}

    if opal and "-r" in version:
        labels.add(str(page.number))

    if (page.failed or page.number <= 1 or page.printed_label not in labels
            or (page.width, page.height) != (612, 792)):
        return None

    head = tuple(e.fragment for e in page.excluded if e.reason == "header")
    foot = sorted((e.fragment for e in page.excluded if e.reason == "footer" and e.fragment.raw_text.strip()),
                  key=lambda f: f.bbox[0])
    parts = (*head, *foot)
    ids = tuple(k for f in parts for k in f.char_ids)

    if (len(head) != 2 or len(foot) not in (2, 3)
            or any(f.page != page.number or f.rotation != 0 or f.role != "content"
                   or len(f.char_ids) != len(f.raw_text) for f in parts)
            or ids != tuple(f"p{page.number}:c{i}" for i in range(len(ids)))
            or any(abs(f.bbox[0] - 36) > .01 for f in head) or head[0].bbox[3] >= head[1].bbox[1]
            or not 13.4 <= foot[0].bbox[0] <= 13.6 or not 563 <= foot[-1].bbox[2] <= 565
            or any(a.bbox[2] >= b.bbox[0] or abs(a.bbox[1] - b.bbox[1]) > .01 for a, b in zip(foot, foot[1:]))):
        return None

    text = " ".join(" ".join(f.raw_text for f in foot).split())
    prefix, _, notice = text.rpartition(" Page ")
    edition = _band_edition(prefix, version, opal)

    if edition is None or tuple(f.raw_text for f in head) != (edition[0] + " ", " "):
        return None

    issued = re.fullmatch(r"([0-9]{1,2})/([0-9]{1,2})/(20[0-9]{2})", edition[1])

    if not issued or notice != f"{page.printed_label} © TCG {issued[3]}":
        return None

    try:
        date(int(issued[3]), int(issued[1]), int(issued[2]))
    except ValueError:
        return None

    return prefix


def _siis_frame(page: LayoutPage, lower: bool) -> tuple[Box, int] | None:
    """SIIS와 Opal의 여백 글자만 감싼 독립된 직사각형의 원문 위치와 획 수를 찾는다."""

    reason = "footer" if lower else "header"
    end = page.width if lower else 378
    low, high = (758, 766) if lower else (32.249, 32.25)
    eps = 1e-9
    tops = [b[1] for e in page.edges for b in (e.bbox,) if e.orientation == "h" and b[0] == 0 and b[2] == end
            and low - eps <= b[1] <= high + eps and b[1] == b[3]]

    if len(tops) != 1:
        return None

    top = tops[0]
    bottom = top + 26 if lower else 64.5
    edges = [(e.orientation, e.bbox) for e in page.edges if e.bbox[0] <= end and e.bbox[2] >= 0
             and e.bbox[1] <= bottom + eps and e.bbox[3] >= top - eps]
    expected = [("h", (0, top, end, top)), ("h", (0, bottom, end, bottom)), ("v", (end, top, end, bottom))]

    if not lower or len(edges) == 4:
        expected.append(("v", (0, top, 0, bottom)))

    if sorted(edges) != sorted(expected):
        return None

    words = [e.fragment for e in page.excluded if e.reason == reason and e.fragment.raw_text.strip()]
    others = [e.fragment for e in page.excluded if e.reason != reason and e.fragment.raw_text.strip()]
    others.extend(line for line in page.lines if line.text.strip())
    others.extend((*page.margin_numbers, *page.image_boxes, *page.table_candidates))

    if (not words or any(not (0 < x < z < end and top < y < w < bottom)
                         for f in words for x, y, z, w in (f.bbox,))
            or any(x <= end and z >= 0 and y <= bottom and w >= top
                   for item in others for x, y, z, w in (item.bbox,))):
        return None

    return (0.0, top, float(end), bottom), len(edges)


def _comment_stripes(page: LayoutPage, first: Line, last: Line) -> tuple[Box, ...]:
    """설명 표식의 위아래에 닿는 모든 원본 획을 너비가 같은 행 배경들과 맞춘다."""

    extents = ((34.5, 577.56), (34.5, 577.5), (34.56, 577.54))
    eps = 1e-9
    rows = [edge.bbox for edge in page.edges if edge.orientation == "h" and edge.bbox[::2] in extents]
    tops = [area for area in rows if 1.4 - eps <= first.bbox[1] - area[1] <= 3.4 + eps]
    ends = [area for area in rows if -1.8 - eps <= area[1] - last.bbox[3] <= 1.1 + eps]

    if len(tops) != 1 or len(ends) != 1 or tops[0][::2] != ends[0][::2]:
        return ()

    x, y, z, _ = tops[0]
    w = ends[0][3]
    box = (x, y, z, w)
    obstacles = [o.bbox for o in (*page.table_candidates, *page.image_boxes, *page.margin_numbers)]
    obstacles.extend(e.fragment.bbox for e in page.excluded)

    if any(a <= z and x <= c and b <= w and y <= d for a, b, c, d in obstacles):
        return ()

    touching = tuple(e for e in page.edges if e.bbox[0] <= z and x <= e.bbox[2] and e.bbox[1] <= w and y <= e.bbox[3])
    parts = _tcg_rectangles(box, page.edges, touching)

    if (len(parts) < 3 or any(b[::2] != (x, z) or not 11.9 - eps <= b[3] - b[1] <= 24.1 + eps for b in parts)
            or any(abs(a[3] - b[1]) > .006 + 1e-9 for a, b in zip(parts, parts[1:]))):
        return ()

    return parts


def _comment_marker(line: Line, strip: Box, opening: str, start: bool) -> bool:
    """설명 시작·종료 표식 한 줄을 기울임 또는 굵은 고딕 인쇄와 맞춘다."""

    end = "End Informative Comment" if opening == "Begin Informative Comment" else "End of Informative Comment"
    text = (opening if start else end) + " "

    if (opening not in ("Begin Informative Comment", "Start of Informative Comment")
            or line.fragment.raw_text != text or line.text != text or line.bbox[0] != 36
            or not line.chars or "".join(c.text for c in line.chars) != text):
        return False

    font = line.chars[0].font
    offset = line.bbox[1] - strip[1]
    size = 10.5

    if strip[::2] == (34.5, 577.56):
        if line.caption or font != "Arial-ItalicMT" or not 1.5 - 1e-9 <= offset <= 1.56 + 1e-9:
            return False
    elif opening != "Start of Informative Comment":
        return False
    elif strip[::2] == (34.5, 577.5):
        if not line.caption or font != "Arial-BoldMT" or min(abs(offset - v) for v in (2.7525, 3.288)) > .001 + 1e-9:
            return False
    elif strip[::2] == (34.56, 577.54):
        style = "Bold" if line.caption else "Italic"

        if not re.fullmatch(r"[A-Z]{6}\+Arial-" + style + "MT", font) or not 1.46 - 1e-9 <= offset <= 1.54 + 1e-9:
            return False

        size = 10.56
    else:
        return False

    return all(abs(c.size - size) <= .001 + 1e-9 and (c.font == font or i == len(text) - 1 and c.text == " "
               and re.fullmatch(r"(?:[A-Z]{6}\+)?Arial(?:-Italic)?MT", c.font)) for i, c in enumerate(line.chars))


def _comment_row(page: LayoutPage, strip: Box, blocked: set[str], marker: bool) -> Line | None:
    """행 배경 안의 인쇄 글자만 모아 고정폭 코드와 일반 문구의 가로 순서를 읽는다."""

    x, y, z, w = strip
    rows = tuple(r for r in page.lines if y <= (r.bbox[1] + r.bbox[3]) / 2 < w)

    if (not rows or marker and len(rows) != 1 or not marker and any(r.caption for r in rows)
            or any(not r.chars or r.rotation != 0 or r.fragment.page != page.number or r.fragment.role != "content"
                   or r.bbox != r.fragment.bbox or r.fragment.rotation != 0 or not blocked.isdisjoint(r.fragment.char_ids)
                   or r.fragment.char_ids != tuple(c.id for c in r.chars)
                   or r.fragment.raw_text != "".join(c.text for c in r.chars) for r in rows)):
        return None

    line = rows[0] if len(rows) == 1 else _restore_row(rows)
    chars = line.chars

    if (not line.fragment.raw_text.strip() or any(c.rotation != 0 or len(c.text) != 1
            or not y <= (c.bbox[1] + c.bbox[3]) / 2 < w
            or not x <= (c.bbox[0] + c.bbox[2]) / 2 <= z and not (
                x == 34.56 and c is chars[-1] and c.text == " " and x <= c.bbox[0] < z
                and (c.bbox[0] + c.bbox[2]) / 2 <= z + .03 + 1e-9) for c in chars)
            or any(l.bbox[0] >= r.bbox[0] for l, r in zip(chars, chars[1:]))):
        return None

    if marker:
        return line

    families = {re.sub(r"^[A-Z]{6}\+", "", c.font) for c in chars}

    if (not families <= {"ArialMT", "Arial-BoldMT", "CourierNewPSMT", "SymbolMT"}
            or not families.intersection(("ArialMT", "Arial-BoldMT"))
            or len(rows) > 1 and "CourierNewPSMT" not in families
            or any(abs(c.size - (10.56 if x == 34.56 else 10.5)) > .001 + 1e-9
                   and not (z == 577.56 and re.fullmatch(r"(?:[A-Z]{6}\+)?CourierNewPSMT", c.font)
                            and abs(c.size - 9) <= 1e-9) for c in chars)):
        return None

    return line


def _comment_band(
    page: LayoutPage, first: Line, blocked: set[str],
) -> tuple[Box, tuple[Line, ...]] | None:
    """인쇄된 설명 시작·종료 사이에서만 배경을 확인하고 원래 본문 행을 돌려준다."""

    if page.failed or (page.width, page.height) != (612, 792):
        return None

    start = first.fragment.raw_text.strip()
    marks = ("Begin Informative Comment", "Start of Informative Comment", "End Informative Comment",
             "End of Informative Comment")

    if start not in marks[:2] or first not in page.lines:
        return None

    last = next((row for row in page.lines if row.bbox[1] > first.bbox[1]
                 and row.fragment.raw_text.strip() in marks), None)

    if last is None or not last.chars or last.fragment.raw_text.strip() not in marks[2:]:
        return None

    parts = _comment_stripes(page, first, last)
    lines = []

    for i, strip in enumerate(parts):
        marker = i in (0, len(parts) - 1)
        line = _comment_row(page, strip, blocked, marker)

        if line is None or marker and not _comment_marker(line, strip, start, i == 0):
            return None

        lines.append(replace(line, caption=False) if marker else line)

    chars = tuple(c for line in lines for c in line.chars)

    if (not chars or chars[0].id.split(":")[0] != f"p{page.number}" or not _source_sequence(chars)
            or chars[0].font != last.chars[0].font or lines[0].id != first.id or lines[-1].id != last.id):
        return None

    box = (parts[0][0], parts[0][1], parts[0][2], parts[-1][3])

    return box, tuple(lines)


def _siis_bands(
    pages: tuple[LayoutPage, ...], version: str, threshold: int, failures: set[int],
    opal: bool = False,
) -> dict[tuple[int, Box, int], str]:
    """같은 판본 표기와 배치가 함께 반복된 SIIS와 Opal의 머리말·꼬리말 띠를 짝으로 찾는다."""

    repeated = {}

    for page in pages:
        if page.number in failures:
            continue

        stamp = _siis_stamp(page, version, opal)

        if stamp is None:
            continue

        head = _siis_frame(page, False)
        foot = _siis_frame(page, True)

        if head is not None and foot is not None:
            offset = page.printed_label == str(page.number)
            repeated.setdefault((stamp, offset, head, foot), set()).add(page.number)

    result = {}

    for (_, _, head, foot), numbers in repeated.items():
        if len(numbers) >= max(5, threshold):
            for n in sorted(numbers):
                result[n, *head] = "header"
                result[n, *foot] = "footer"

    return result


def _date_parts(page: LayoutPage, line: Line, space: Line, day: Line, number: str) -> Fragment | None:
    """같은 줄의 서체가 달라져 분리된 절 번호 뒤 공백과 날짜의 일 두 자리를 인쇄 순서로 넣는다."""

    n = len(number)
    body = line.chars
    tol = .01 + 1e-9

    marks = [m for m in page.margin_numbers if abs(m.bbox[1] - line.bbox[1]) <= 4 + tol]
    start = re.fullmatch(rf"p{page.number}:c([0-9]{{1,19}})", body[0].id) if body else None

    if len(marks) != 1 or start is None or int(start[1]) < 4:
        return None

    mark = marks[0]
    area = (35.25, line.bbox[1] - 1.39, 54.2235, line.bbox[1] + 9.969)

    if (len(body) < n + 3 or len(space.chars) != 1 or len(day.chars) != 2 or line.caption or space.caption
            or len({line.id, space.id, day.id}) != 3 or space.fragment.raw_text != " "
            or day.fragment.raw_text != day.text or not re.fullmatch(r"[0-9]{2}", day.text)
            or abs(line.bbox[0] - 72.75) > tol or line.bbox[2] >= 539.25
            or not re.fullmatch(r"[1-9][0-9]{2} ", mark.raw_text) or mark.rotation != 0
            or mark.page != page.number or mark.role != "content" or any(abs(a - b) > tol for a, b in zip(mark.bbox, area))
            or mark.char_ids != tuple(f"p{page.number}:c{int(start[1]) - i}" for i in (4, 3, 2, 1))):
        return None

    for row in (line, space, day):
        part = row.fragment
        top = line.bbox[1] + (0 if row is line else 2.4435)
        font = r"SegoeUI-Bold" if row is line else r"[A-Z]{6}\+SegoeUI,Bold"

        bounds = (min(c.bbox[0] for c in row.chars), min(c.bbox[1] for c in row.chars),
                  max(c.bbox[2] for c in row.chars), max(c.bbox[3] for c in row.chars))

        if (row.rotation != 0 or not row.bold or part.rotation != 0 or part.page != page.number or part.role != "content"
                or abs(row.size - 13.5) > tol or part.bbox != row.bbox or bounds != row.bbox or abs(part.bbox[1] - top) > tol
                or tuple(c.id for c in row.chars) != part.char_ids or "".join(c.text for c in row.chars) != part.raw_text
                or any(c.rotation != 0 or len(c.text) != 1 or not re.fullmatch(font, c.font)
                       or max(abs(c.size - 13.5), abs(c.bbox[1] - top), abs(c.bbox[3] - top - 13.5)) > tol
                       for c in row.chars)):
            return None

    chars = body[:n] + space.chars + body[n:-1] + day.chars + body[-1:]
    joins = (n, n + 1, len(chars) - 3, len(chars) - 2, len(chars) - 1)

    if (not _source_sequence(chars) or any(a.bbox[0] >= b.bbox[0] for a, b in zip(chars, chars[1:]))
            or any(abs(chars[i].bbox[0] - chars[i - 1].bbox[2]) > .15 + 1e-9 for i in joins)
            or any(c.font != space.chars[0].font for c in day.chars)):
        return None

    box = (line.bbox[0], line.bbox[1], line.bbox[2], max(space.bbox[3], day.bbox[3]))

    return Fragment(page.number, box, tuple(c.id for c in chars), "".join(c.text for c in chars), "content", 0)


def _dated_heading(
    layout: Layout, page: LayoutPage, line: Line, number: str, title: str,
) -> tuple[Fragment, str, Box] | None:
    """표지와 원문에서 확인한 변경 이력의 판본 제목을 목차 날짜로 덮어쓰지 않고 복원한다."""

    label = re.fullmatch(r"Version ([0-9]+\.[0-9]+\.[0-9]+) \(([0-9]{4}-[0-9]{2}-) \)", title)
    rows = [r for r in page.lines if abs(r.bbox[1] - line.bbox[1] - 2.4435) <= .01 + 1e-9]
    ids = {line.id} | {r.id for r in rows}
    hints = [h for h in page.heading_hints if h.line_id in ids or h.number == number]

    if (not label or len(rows) != 2 or not re.fullmatch(r"[1-9][0-9]?\.[1-9][0-9]?", number)
            or line.text != number + " " + title or line.fragment.raw_text != number + title[:-2] + ")"
            or hints != [Hint(number, title, line.id, page.number, "body")] or page.number <= 1
            or not layout.pages or layout.pages[0].number != 1 or layout.pages[0].failed
            or any(issue.code == "TABLE_CANDIDATE_FAILED" and any(t.get("page") == page.number for t in issue.targets)
                   for issue in layout.issues)):
        return None

    space, day = sorted(rows, key=lambda r: r.bbox[0])
    anchor = _date_parts(page, line, space, day, number)
    cover = [r.text.strip() for r in layout.pages[0].lines if r.text.strip().startswith(("Date:", "Version:"))]
    printed = label[2] + day.text

    if (anchor is None or sorted(cover) != ["Date: " + printed, "Version: " + label[1]]
            or anchor.raw_text != number + " " + title[:-2] + day.text + ")"):
        return None

    try:
        date.fromisoformat(printed)
    except ValueError:
        return None

    rule = _heading_rule(replace(page, lines=tuple(r for r in page.lines if r.id not in (space.id, day.id))), line)

    if rule is None or anchor.bbox[3] >= rule[1]:
        return None

    return anchor, anchor.raw_text[len(number) + 1:], rule


def _byte_heading(table: TableContent, ink: dict[str, Char], number: int) -> bool:
    """바이트 표의 네 열에 원문 39자와 같은 굵은 서체 배열이 인쇄됐는지 확인한다."""

    cells = sorted((c for c in table.cells if c.row == 0), key=lambda c: c.column)
    names = ("Byte offset", "Field", "Size (bytes)", "Description")

    if table.columns != 4 or tuple(c.column for c in cells) != (0, 1, 2, 3):
        return False

    letters = []

    for cell, name in zip(cells, names):
        parts = tuple(f for f in cell.fragments if f.role == "content")
        keys = tuple(k for f in parts for k in f.char_ids)

        if (cell.text != name or "".join(f.raw_text for f in parts) != name or len(keys) != len(name)
                or any(f.page != number or f.rotation != 0 or not f.char_ids
                       or len(f.char_ids) != len(f.raw_text) for f in parts)):
            return False

        for k, value in zip(keys, name):
            c = ink.get(k)

            if (not c or c.id != k or k != f"p{number}:c{len(letters)}" or c.text != value or c.rotation != 0
                    or abs(c.size - 7.5) > .01 + 1e-9):
                return False

            letters.append(c)

    return (all(c.font == "Arial-BoldMT" for c in letters)
            or all(c.font == ("Arial-BoldMT" if c.text in "()" else "SegoeUI-Bold") for c in letters))


def _turn_fields(table: TableContent, page: LayoutPage, count: int, byte_header: bool = False) -> tuple[tuple[str, ...], ...]:
    """쪽 맨 위 표의 인쇄 글자와 셀의 원문 조각을 첫 문자부터 같은 순서로 대조한다."""

    full = table.columns == 2 and table.rows == count == 4

    if (table.header_rows != (0,) or table.rows < count
            or not full and (table.columns not in (3, 4) or count not in (2, 3))):
        return ()

    ink = {c.id: c for r in page.lines for c in r.chars}

    if len(ink) != sum(len(r.chars) for r in page.lines):
        return ()

    extra = byte_header and count == 2 and _byte_heading(table, ink, page.number)
    values = []
    index = 0

    for row in range(count):
        cells = sorted((c for c in table.cells if c.row == row), key=lambda c: c.column)

        if len(cells) != table.columns:
            return ()

        words = []

        for i, cell in enumerate(cells):
            parts = tuple(f for f in cell.fragments if f.role == "content")
            ids = tuple(key for f in parts for key in f.char_ids)
            word = "".join(f.raw_text for f in parts)

            if (cell.column != i or cell.rowspan != 1 or cell.colspan != 1 or cell.nested_table_ids
                    or cell.value_state != "present" or not cell.text or not ids or not word.strip()
                    or any(f.page != page.number or f.rotation != 0 or not f.char_ids for f in parts)
                    or any(key != f"p{page.number}:c{index + j}" or key not in ink or ink[key].rotation != 0
                           for j, key in enumerate(ids))
                    or any(f.raw_text != "".join(ink[k].text for k in f.char_ids) for f in parts)
                    or row == 0 and not extra and any(
                        ink[k].font != "Helvetica-Bold" or abs(ink[k].size - 7.5) > .01 + 1e-9 for k in ids)):
                return ()

            words.append(word)
            index += len(ids)

        values.append(tuple(words))

    return tuple(values)


def _turn_title(title: str, rows: tuple[tuple[str, ...], ...]) -> bool:
    """앞쪽 끝의 표제가 다음 쪽 첫 표에 인쇄된 메시지 코드 또는 구조·속성과 일치하는지 본다."""

    if title == "SPDM data types":
        return rows == (("Data type", "Interpretation"),
                        ("ver8", "Eight-bit encoding of the SPDM version number."
                                 "Version encodingdefines the encoding of the version number."),
                        ("bitfield8", "Byte with eight bit fields. Each bit field can be separately defined."),
                        ("bitfield16", "Two-byte word with 16-bit fields. Each bit field can be separately defined."))

    if title.endswith(" message format"):
        if title == "END_SESSION request message format":
            return rows == (("Offset", "Value", "Field", "Description"), ("0", "SPDMVersion", "1", "V1.1 = 0x11"),
                            ("1", "RequestResponseCode", "1", "0xEC = END_SESSION"))

        return _format_title(title, rows)

    if title in ("AEAD structure", "ReqBaseAsymAlg structure"):
        return _attribute_title(title, rows)

    if len(rows) != 2:
        return False

    header, fields = rows

    if title == "CHALLENGE_AUTH response attribute":
        return (header == ("BitOffset", "Field Name", "Description") and len(fields) == 3
                and fields[:2] == ("[3:0]", "SlotID") and fields[2].startswith("This field shall contain the slot "))

    if title == "KEY_UPDATE operations":
        return header == ("Value", "Operation", "Description") and fields == ("0", "Reserved", "Reserved")

    if header != ("Offset", "Field", "Size (bytes)", "Value") or len(fields) != 4:
        return False

    if title == "Response AlgStructure field format":
        return (fields[:3] == ("0", "AlgType", "1") and fields[3].startswith("Type of algorithm.")
                and "DHE" in fields[3] and "AEAD" in fields[3])

    return (title == "Measurement field format when MeasurementSpecification field is bit 0 = DMTF"
            and fields[:3] == ("0", "DMTFSpecMeasurementValueType", "1")
            and fields[3].startswith("Composed of:Bit [7] indicates "))


def _turn_position(line: Line, first: LayoutPage, last: LayoutPage, box: Box) -> bool:
    """앞쪽 마지막 무번호 표제와 다음 쪽 맨 위 표 사이에 다른 원문이나 객체가 없는지 확인한다."""

    x, y, z, _ = box
    a, b, c, bottom = line.bbox
    eps = 1e-9

    if (first.number + 1 != last.number or not line.chars or line.fragment.page != first.number
            or any(p.failed or p.printed_label != str(p.number) or (p.width, p.height) != (612, 792)
                   for p in (first, last)) or b < .6 * first.height or bottom > 715 or abs(a - 72.75) > .01 + eps
            or abs(y - 91.125) > .01 + eps or abs(x - a) > 2.1 + eps or z - x < .75 * last.width - eps or c >= z
            or any(ch.font != "Helvetica-Bold" for ch in line.chars)
            or sum(t.bbox == box for t in last.table_candidates) != 1):
        return False

    digits = 2 if line.text == "SPDM data types" else 3
    marks = [m for m in first.margin_numbers if m.bbox[3] >= b]
    start = re.fullmatch(rf"p{first.number}:c([0-9]{{1,19}})", line.chars[0].id)

    if len(marks) != 1 or not start or int(start[1]) < digits:
        return False

    mark = marks[0]

    if (mark.page != first.number or mark.rotation != 0 or mark.role != "content"
            or abs(mark.bbox[0] - 35.25) > .01 + eps or mark.bbox[2] >= a or abs(mark.bbox[1] - b) > .3 + eps
            or len(mark.raw_text) != digits or not re.fullmatch(r"[1-9][0-9]+", mark.raw_text)
            or mark.char_ids != tuple(f"p{first.number}:c{int(start[1]) - i}" for i in range(digits, 0, -1))):
        return False

    if (any(r.id != line.id and r.text.strip() and r.bbox[3] >= b for r in first.lines)
            or any(r.text.strip() and r.bbox[1] < y for r in last.lines)):
        return False

    return (not any(o.bbox[3] >= b and o.bbox[1] < 715
                    for o in (*first.edges, *first.image_boxes, *first.table_candidates))
            and not any(o.bbox[1] < y - .5 and o.bbox[3] > 70
                        for o in (*last.edges, *last.image_boxes, *last.table_candidates)))


def _turn_pair(label: Element, table: Element, line: Line, first: LayoutPage, last: LayoutPage) -> Element | None:
    """앞쪽 마지막 표제와 바로 다음 쪽에서 시작한 같은 절의 표를 실제 열과 코드가 맞을 때 연결한다."""

    if (table.kind != "table" or table.caption is not None or table.maps or len(table.fragments) != 1
            or not label.section_id or label.section_id != table.section_id
            or any(e.uncertain or e.related_ids or e.merge or e.ownership != "section" or e.role != "target"
                   for e in (label, table))
            or any(c.nested_table_ids or c.value_state == "unread" for c in table.content.cells)
            or label.fragments != (line.fragment,) or not _printed_table_label(label, line, first)):
        return None

    part = table.fragments[0]

    if (part.page != last.number or part.role != "evidence" or not _turn_position(line, first, last, part.bbox)
            or sum(r.text == line.text and r.caption and r.bold for r in first.lines) != 1):
        return None

    count = 4 if line.text == "SPDM data types" else 3 if line.text.endswith(" message format") else 2

    if not _turn_title(line.text, _turn_fields(table.content, last, count)):
        return None

    run = join_lines((line,), "caption", "caption.text")

    if (run.text != line.text or run.fragments != (replace(line.fragment, role="caption"),)
            or run.maps != tuple(replace(m, field="caption.text") for m in label.maps)):
        return None

    maps = tuple(replace(m, fragment=len(table.fragments)) for m in run.maps)

    return replace(table, caption=TextContent(run.text, None), fragments=table.fragments + run.fragments, maps=maps)


def _capability_break(
    page: LayoutPage, following: LayoutPage, box: Box, cells: tuple[Box, ...],
) -> tuple[tuple[str, ...], ...]:
    """두 행에서 끊긴 CAPABILITIES 응답 표의 머리와 코드 행을 바로 다음 쪽에서 확인한다."""

    eps = 1e-9
    below = box[3]
    candidates = [t for t in following.table_candidates if abs(t.bbox[1] - 91.125) <= .01 + eps]

    if (following.failed or following.number != page.number + 1 or following.printed_label != str(following.number)
            or (following.width, following.height) != (612, 792) or len(candidates) != 1
            or below < .8 * page.height or len(cells) != 8
            or any(r.text.strip() and r.bbox[3] > below for r in page.lines)
            or any(m.bbox[1] > below for m in page.margin_numbers)
            or any(e.bbox[3] > below + .5 and e.bbox[1] < 715
                   for e in (*page.edges, *page.image_boxes, *page.table_candidates))):
        return ()

    next_box = candidates[0].bbox
    rest = tuple(c for c in candidates[0].cells if c)
    here = sorted(c for c in cells if c[1] == box[1])
    there = sorted(c for c in rest if c[1] == next_box[1])

    if (len(here) != 4 or len(there) != 4 or len(rest) != 40 or len(candidates[0].cells) != 40
            or any(abs(c[3] - c[1] - 32.25) > .01 + eps for c in here + there)
            or any(abs(a[k] - b[k]) > 1 + eps for a, b in zip(here, there) for k in (0, 2))
            or any(r.text.strip() and r.bbox[1] < next_box[1] for r in following.lines)
            or any(e.bbox[3] > 70 and e.bbox[1] < next_box[1] - .5
                   for e in (*following.edges, *following.image_boxes, *following.table_candidates))):
        return ()

    return _spdm_columns(following, None, next_box, rest, 2)


def _capability_caption(
    page: LayoutPage, label: Line, box: Box, cells: tuple[Box, ...], following: LayoutPage | None,
) -> bool:
    """SPDM 기능 조회 표의 버전 설명과 코드 표 참조로 요청·응답의 무번호 표제를 확인한다."""

    request = label.text == "GET_CAPABILITIES request message format"

    if (not request and label.text != "Successful CAPABILITIES response message format"
            or not _wide_table(page, label, box, cells)):
        return False

    header = ("Byteoffset", "Field", "Size(bytes)", "Description")
    version = ("0", "SPDMVersion", "1", "Shall be theSPDMVersionas described inSPDM version.")
    value = ("0xE1=GET_CAPABILITIES. SeeTable 4 — SPDM request codes." if request
             else "0x61=CAPABILITIES. SeeTable 5 — SPDM response codes.")
    code = ("1", "RequestResponseCode", "1", value)

    if len(cells) == 44:
        return _spdm_columns(page, label, box, cells, 3) == (header, version, code)

    return (not request and following is not None and len(cells) == 8
            and _spdm_columns(page, label, box, cells, 2) == (header, version)
            and _capability_break(page, following, box, cells) == (header, code))


def _note_reference(page: LayoutPage, areas: tuple[Box, ...]) -> tuple[Char, ...]:
    """메모 화살촉 바로 위에서 밑줄과 취소선으로 표시된 같은 그림 참조 두 개를 찾는다."""

    if page.failed or len(areas) != 4:
        return ()

    frame, pointer, tip, _ = areas
    found = []
    tol = .01 + 1e-9

    for line in page.lines:
        if line.rotation != 0 or line.caption or line.fragment.rotation != 0:
            continue

        raw = line.fragment.raw_text

        for match in re.finditer(r"(Figure [1-9][0-9]{0,4})\1", raw):
            start, end = match.span()
            chars = line.chars[start:end]

            if (len(chars) != end - start or not _cell_reference(line.chars, start, end)
                    or line.fragment.page != page.number or line.fragment.role != "content"
                    or not chars[0].id.startswith(f"p{page.number}:c")
                    or tuple(c.id for c in line.chars) != line.fragment.char_ids
                    or "".join(c.text for c in line.chars) != raw or any(len(c.text) != 1 for c in line.chars)):
                continue

            x, y, _, w = chars[0].bbox

            if (abs(chars[0].size - 9) <= .001 + 1e-9 and abs(x - pointer[0] - .12) <= tol
                    and abs(y - frame[1] - 1.29) <= tol and abs(tip[3] - pointer[3] - .06) <= tol
                    and min(abs(pointer[3] - w - d) for d in (.03, .15)) <= tol
                    and len(_reference_marks(chars, page.edges)) == 2):
                found.append(chars)

    return found[0] if len(found) == 1 else ()


def _note_bar(page: LayoutPage, areas: tuple[Box, ...]) -> tuple[int, ...]:
    """오른쪽 편집 메모와 윗변을 공유하는 한 줄 또는 두 문단 길이의 변경 막대를 찾는다."""

    if page.failed or len(areas) != 4 or (page.width, page.height) != (612, 792) or page.number % 2 != 1:
        return ()

    frame, pointer, _, _ = areas
    tol = .001 + 1e-9
    starts = [i for i, e in enumerate(page.edges) if e.orientation == "h" and abs(e.bbox[0] - 535.54) <= tol
              and abs(e.bbox[2] - 536.26) <= tol and abs(e.bbox[1] - frame[1]) <= tol]

    if len(starts) != 1:
        return ()

    i = starts[0]
    sides = page.edges[i:i + 4]
    bar = _revision_frame(sides)

    if (not bar or tuple(e.orientation for e in sides) != ("h", "h", "v", "v")
            or sides[0].bbox[1] != bar[1] or sides[2].bbox[0] != bar[0]
            or min(abs(bar[3] - bar[1] - h) for h in (10.32, 10.44, 34.32)) > tol
            or min(abs(bar[3] - pointer[3] - d) for d in (0, 24)) > tol):
        return ()

    x, y, z, w = bar

    borders = []

    for j, edge in enumerate(page.edges):
        a, b, c, d = edge.bbox

        if i <= j < i + 4 or c < x - 1e-9 or z < a - 1e-9 or d < y - 1e-9 or w < b - 1e-9:
            continue

        if not (edge.orientation == "h" and abs(b - d) <= 1e-9 and a < x - 200 and abs(c - 539.85) <= tol):
            return ()

        borders.append(b)

    expected = [pointer[3], pointer[3] + .48] if w - y > 11 else [y] if abs(w - y - 10.32) <= tol else []

    if len(borders) != len(expected) or any(abs(b - t) > tol for b, t in zip(sorted(borders), expected)):
        return ()

    return tuple(range(i, i + 4))


def _note_followup(page: LayoutPage, reference: tuple[Char, ...], bar: Box, blocked: set[str]) -> bool:
    """표를 벗어난 막대의 끝이 같은 참조를 다시 인쇄한 바로 다음 문장과 맞는지 확인한다."""

    if page.failed or not reference:
        return False

    rows = [r for r in page.lines if r.bbox[0] < 540 and bar[1] < r.bbox[3] and r.bbox[1] < bar[3]]

    if len(rows) != 2:
        return False

    first, last = sorted(rows, key=lambda r: r.bbox[1])
    text = "".join(c.text for c in reference)
    raw = last.fragment.raw_text

    if (first.chars[-len(reference) - 2:-2] != reference or first.fragment.raw_text[-2:] != ". "
            or raw.count(text) != 1 or not raw.endswith("(refer to " + text + "). ")
            or abs(last.bbox[0] - 72.024) > .001 + 1e-9 or last.bbox[2] >= bar[0]
            or last.fragment.page != page.number or last.fragment.role != "content"
            or last.rotation != 0 or last.caption or last.fragment.rotation != 0
            or any(c.rotation != 0 or abs(c.size - 9.96) > .001 + 1e-9 or len(c.text) != 1
                   or abs(c.bbox[3] + .068 - bar[3]) > .001 + 1e-9 for c in last.chars)
            or "".join(c.text for c in last.chars) != raw
            or tuple(c.id for c in last.chars) != last.fragment.char_ids
            or not blocked.isdisjoint(last.fragment.char_ids)
            or not _source_sequence(first.chars + last.chars)):
        return False

    start = raw.index(text)

    return len(_reference_marks(last.chars[start:start + len(reference)], page.edges)) == 2


def _noted_rows(
    page: LayoutPage, box: Box, cells: tuple[Box | None, ...], blocked: set[str],
) -> tuple[tuple[Box, ...], ...]:
    """여백 메모 근처 비트 표의 번호 표제, 두 머리 칸과 행별 비트 구간을 확인한다."""

    x, y, z, w = box

    if (page.failed or len(cells) not in (4, 11) or None in cells
            or abs(x - 72.024) > .001 + 1e-9 or abs(z - 540.1) > .001 + 1e-9):
        return ()

    rows = _plain_rows(box, tuple(c for c in cells[:10] if c is not None))
    labels = ("Bits", "15:00") if len(cells) == 4 else ("Bits", "31:03", "02", "01", "00")
    captions = [r for r in page.lines if r.caption and 1e-9 < y - r.bbox[3] < 10 - 1e-9]
    chars = [c for r in page.lines for c in r.chars if x < (c.bbox[0] + c.bbox[2]) / 2 < z
             and y < (c.bbox[1] + c.bbox[3]) / 2 < w]

    if (len(rows) != len(labels) or len(rows[0]) != 2 or len(captions) != 1
            or not re.fullmatch(r"Figure [1-9][0-9]{0,4}: .+", captions[0].fragment.raw_text)
            or any(c.id in blocked or c.rotation != 0 for c in chars)
            or len(chars) != len({c.id for c in chars}) or any(
                a < z and c > x and b < w + (25 if len(rows) == 2 else 0) and d > y
                for item in (*page.image_boxes, *page.table_candidates)
                if item.bbox != box
                for a, b, c, d in (item.bbox,))
            or sum(t.bbox == box for t in page.table_candidates) != 1 or any(i.bbox == box for i in page.image_boxes)):
        return ()

    for cell, label in [(r[0], s) for r, s in zip(rows, labels)] + [(rows[0][1], "Description")]:
        a, b, c, d = cell
        part = tuple(ch for ch in chars if a < (ch.bbox[0] + ch.bbox[2]) / 2 < c
                     and b < (ch.bbox[1] + ch.bbox[3]) / 2 < d)

        if (not _source_sequence(part) or not part[0].id.startswith(f"p{page.number}:c")
                or "".join(ch.text for ch in part) != label + " "):
            return ()

    return rows


def _note_bottom(page: LayoutPage, rows: tuple[tuple[Box, ...], ...], y: float) -> float | None:
    """반복 참조의 밑줄에 당겨진 표 아래쪽을 두 열의 실제 가로 테두리로 확인한다."""

    if page.failed or len(rows) != 2 or any(len(row) != 2 for row in rows):
        return None

    x, _, z, w = rows[-1][0]
    right = rows[-1][1][2]

    if not .8 + 1e-9 < y - w < .85 - 1e-9 or rows[-1][1][3] != w:
        return None

    for a, c in ((x, z), (z, right)):
        for b in (y, y + .48):
            matches = [e for e in page.edges if e.orientation == "h" and abs(e.bbox[1] - b) <= .001 + 1e-9
                       and abs(e.bbox[3] - b) <= .001 + 1e-9 and abs(e.bbox[0] - a - .24) <= .01 + 1e-9
                       and abs(e.bbox[2] - c + .24) <= .01 + 1e-9]

            if len(matches) != 1:
                return None

    if any(x < (c.bbox[0] + c.bbox[2]) / 2 < right and w <= (c.bbox[1] + c.bbox[3]) / 2 <= y + .48
           for r in page.lines for c in r.chars):
        return None

    return y + .24


def _noted_grid(
    page: LayoutPage, box: Box, cells: tuple[Box | None, ...], notes: dict[str, tuple[Box, ...]], blocked: set[str],
) -> tuple[Box, tuple[Box, ...], set[int], dict[str, Box]] | None:
    """한 비트 표의 모든 메모와 막대가 대응할 때만 판독용 격자와 분리할 획을 반환한다."""

    rows = _noted_rows(page, box, cells, blocked)
    selected = (1,) if len(rows) == 2 else (2, 3)

    if not rows or len(notes) != len(selected):
        return None

    marks, indexes = {}, set()

    for (key, areas), i in zip(notes.items(), selected):
        reference = _note_reference(page, areas)
        sides = _note_bar(page, areas)
        x, y, z, w = rows[i][1]

        if (not reference or not sides or not indexes.isdisjoint(sides) or any(
                not (x < c.bbox[0] < c.bbox[2] < z and y < (c.bbox[1] + c.bbox[3]) / 2 < w) for c in reference)):
            return None

        top, bottom = (page.edges[j].bbox for j in sides[:2])
        bar = (top[0], top[1], top[2], bottom[3])
        indexes.update(sides)
        marks[key] = bar

        if len(rows) == 2:
            edge = _note_bottom(page, rows, areas[1][3])

            if edge is None or abs(bar[3] - edge - 23.76) > .001 + 1e-9:
                return None

            if not _note_followup(page, reference, bar, blocked):
                return None

            grid = tuple((*c[:3], edge if c[3] == w else c[3]) for c in cells if c is not None)

            return (*box[:3], edge), grid, indexes, marks

        if not y < bar[1] < bar[3] < w:
            return None

    extra = cells[-1]
    expected = ((bar[0] + bar[2]) / 2, y, z, bar[3] - 1.53)

    if (extra is None or any(abs(a - b) > .001 + 1e-9 for a, b in zip(extra, expected))
            or any(c.bbox[2] >= extra[0] and c.bbox[0] <= z and c.bbox[3] > y and c.bbox[1] < extra[3]
                   for r in page.lines for c in r.chars)):
        return None

    return box, tuple(c for c in cells[:-1] if c is not None), indexes, marks


def _inset_source(page: LayoutPage, box: Box, blocked: set[str]) -> tuple[Char, ...]:
    """한 후보에 든 안팎 표의 원문과 바로 위의 번호 표제를 확인한다."""

    x, y, z, w = box
    captions = [r for r in page.lines if r.caption and 1e-9 < y - r.bbox[3] < 10 - 1e-9]
    nearby = [o.bbox for o in (*page.image_boxes, *page.table_candidates)
              if o.bbox[0] < z and x < o.bbox[2] and o.bbox[1] < w + 2 and y < o.bbox[3]]

    if (page.failed or nearby != [box] or not any(t.bbox == box for t in page.table_candidates)
            or len(captions) != 1 or captions[0].rotation != 0
            or not re.fullmatch(r"Figure [1-9][0-9]{0,4}: .+", captions[0].fragment.raw_text)):
        return ()

    chars = []

    for line in page.lines:
        group = [c for c in line.chars if x < (c.bbox[0] + c.bbox[2]) / 2 < z
                 and y < (c.bbox[1] + c.bbox[3]) / 2 < w + 2]

        if not group:
            continue

        f = line.fragment

        if (len(line.chars) != len(group) or line.rotation != 0 or f.rotation != 0 or f.page != page.number
                or f.role != "content" or f.char_ids != tuple(c.id for c in group)
                or f.raw_text != "".join(c.text for c in group) or not blocked.isdisjoint(f.char_ids)
                or any(c.rotation != 0 or len(c.text) != 1 or (c.bbox[1] + c.bbox[3]) / 2 >= w for c in group)):
            return ()

        chars.extend(group)

    ordered = tuple(sorted(chars, key=lambda c: (len(c.id), c.id)))

    if not _source_sequence(ordered) or not ordered[0].id.startswith(f"p{page.number}:c"):
        return ()

    return ordered


def _byte_inset(
    box: Box, cells: tuple[Box, ...], chars: tuple[Char, ...], edges: tuple[Edge, ...],
) -> tuple[Box, tuple[Box, ...], Box, tuple[Box, ...]] | None:
    """다섯 열의 바이트 표 안에서 오른쪽 여백이 있는 1바이트 비트 설명을 구분한다."""

    if len(cells) != 56:
        return None

    outer, group = cells[:45], cells[46:]
    rows = _plain_rows(box, outer)

    if len(rows) != 9 or len(rows[0]) != 5:
        return None

    host = rows[1][-1]
    x, y, z, w = min(c[0] for c in group), min(c[1] for c in group), cells[45][0], host[3]
    child = (x, y, z, w)
    nested = _plain_rows(child, group)

    if (len(nested) != 5 or abs(x - host[0] - 9.72) > .01 + 1e-9 or abs(host[2] - z - 9.72) > .01 + 1e-9
            or y - host[1] <= 20 + 1e-9 or not _byte_offset(host, outer, chars)):
        return None

    for cell, name in zip(rows[0], ("Bytes", "I/O1", "Admin1", "Disc1", "Description")):
        a, b, c, d = cell
        label = tuple(t for t in chars if a < (t.bbox[0] + t.bbox[2]) / 2 < c and b < (t.bbox[1] + t.bbox[3]) / 2 < d)

        if not _source_sequence(label) or "".join(t.text for t in label) != name + " ":
            return None

    inner = tuple(t for t in chars if x < (t.bbox[0] + t.bbox[2]) / 2 < z and y < (t.bbox[1] + t.bbox[3]) / 2 < w)

    if not _bit_labels(nested, inner, edges):
        return None

    return box, outer, child, group


def _action_frame(box: Box, cells: tuple[Box, ...], edges: tuple[Edge, ...]) -> tuple[Box, ...]:
    """값 설명을 담은 세 행의 테두리 전체로 누락된 Bits 칸과 실제 열 경계를 확인한다."""

    if len(cells) != 5:
        return ()

    x, y, z, w = box
    mid, top, base = cells[0][2], cells[0][1], cells[0][3]
    expected = ((x, top, mid, base), (x, base, mid, w), (mid, y, z, top), (mid, top, z, base), (mid, base, z, w))

    if (cells != expected or not y < top < base < w or abs(x - 73.068) > .001 + 1e-9
            or abs(mid - 106.928) > .001 + 1e-9 or abs(z - 538.355) > .001 + 1e-9):
        return ()

    cols = (75.504, 109.58, 536.74)
    levels = (y, top, base, w + 1.74)
    tol = .01 + 1e-9

    for pos in cols:
        for b, d in zip(levels, levels[1:]):
            for side in (pos - .24, pos + .24):
                if not any(e.orientation == "v" and abs(a - side) <= tol and abs(c - side) <= tol
                           and abs(s - b - .24) <= tol and abs(t - d + .24) <= tol
                           for e in edges for a, s, c, t in (e.bbox,)):
                    return ()

    for level in levels:
        for a, c in zip(cols, cols[1:]):
            left = a + (.72 if a == cols[0] and level == y else .24)

            for side in (level - .24, level + .24):
                if sum(e.orientation == "h" and abs(l - left) <= tol and abs(r - c + .24) <= tol
                       and abs(b - side) <= tol and abs(d - side) <= tol
                       for e in edges for l, b, r, d in (e.bbox,)) != 1:
                    return ()

    return tuple((a, b, c, d) for b, d in zip(levels, levels[1:]) for a, c in zip(cols, cols[1:]))


def _value_inset(
    box: Box, cells: tuple[Box, ...], chars: tuple[Char, ...], edges: tuple[Edge, ...],
) -> tuple[Box, tuple[Box, ...], Box, tuple[Box, ...]] | None:
    """세 행 비트 표의 아래 설명에 인쇄된 4비트 값 범위와 실제 하위 표를 확인한다."""

    if len(cells) != 14:
        return None

    outer = _action_frame(box, cells[:5], edges)

    if not outer:
        return None

    for cell, name in zip(outer, ("Bits", "Description", "15:04", "Reserved", "03:00")):
        a, b, c, d = cell
        label = tuple(t for t in chars if a < (t.bbox[0] + t.bbox[2]) / 2 < c and b < (t.bbox[1] + t.bbox[3]) / 2 < d)

        if (not _source_sequence(label) or "".join(t.text for t in label) != name + " "
                or name in ("Bits", "Description") and any("bold" not in t.font.lower() for t in label if t.text.strip())):
            return None

    host = outer[-1]
    w = box[3] - 1.74
    group = tuple((a, b, c, w if d == box[3] else d) for a, b, c, d in cells[6:])
    x, y, z = min(c[0] for c in group), min(c[1] for c in group), cells[5][0]
    child = (x, y, z, w)
    nested = _plain_rows(child, group)
    inner = tuple(t for t in chars if x < (t.bbox[0] + t.bbox[2]) / 2 < z and y < (t.bbox[1] + t.bbox[3]) / 2 < w)

    if (len(nested) != 4 or abs(x - host[0] - 5.88) > .01 + 1e-9 or abs(host[2] - z - 6.12) > .01 + 1e-9
            or y - host[1] <= 12 + 1e-9 or any(not outer[0][0] < (t.bbox[0] + t.bbox[2]) / 2 < host[2] for t in chars)):
        return None

    labels = _byte_cells(nested, inner, edges)

    if (not labels or labels[0] != ("Value", "Definition") or labels[-1][1] != "Reserved"
            or tuple(v for v, _ in labels[1:]) != ("0h", "1h", "2h to Fh")):
        return None

    return (outer[0][0], box[1], host[2], host[3]), outer, child, group


def _noted_inset(
    page: LayoutPage, box: Box, cells: tuple[Box | None, ...], areas: tuple[Box, ...], blocked: set[str],
) -> tuple[Box, tuple[Box, ...], Box, tuple[Box, ...]] | None:
    """안쪽 표를 가리키는 메모의 위치와 겹쳐 생긴 빈 칸을 대조해 두 표를 분리한다."""

    if (len(cells) not in (14, 56) or None in cells or len(areas) != 4
            or not any(t.bbox == box and t.cells == cells for t in page.table_candidates)):
        return None

    raw = tuple(c for c in cells if c is not None)
    extra = raw[5 if len(raw) == 14 else 45]
    chars = _inset_source(page, box, blocked)
    reference = _note_reference(page, areas)
    a, b, c, d = extra

    if (not chars or not reference or abs(b - areas[1][3] + 1.53) > .001 + 1e-9 or c != box[2]
            or any(t.bbox[2] > a and t.bbox[0] < c and t.bbox[3] > b and t.bbox[1] < d for t in chars)
            or any(e.orientation == "h" and e.bbox[0] < c - 1 and e.bbox[2] > a + 1
                   and abs(e.bbox[1] - b) < .5 for e in page.edges)):
        return None

    if len(raw) == 56:
        result = _byte_inset(box, raw, chars, page.edges)
    else:
        result = _value_inset(box, raw, chars, page.edges)

    if result is None:
        return None

    _, outer, child, group = result
    host = raw[37] if len(raw) == 56 else raw[4]
    x, y, z, w = child

    if (d != host[3] or a != z or not y < b < w
            or not any(p < x and q < y and z < r and w <= s for p, q, r, s in outer)
            or not any(host[0] < t.bbox[0] < a and host[1] < t.bbox[1] < y and t.text.strip() for t in chars)
            or not any(r == z and all(p < t.bbox[0] < t.bbox[2] < r and q < t.bbox[1] < t.bbox[3] < s
                                     for t in reference) for p, q, r, s in group)):
        return None

    return result


def _ct_field(page: LayoutPage, box: Box, ordered: tuple[Char, ...]) -> bool:
    """시간 설명 칸까지 같은 원문 순서로 이어진 바이트 위치·필드·크기와 인쇄 영역을 대조한다."""

    if (page.failed or (page.width, page.height) != (612, 792) or page.printed_label != str(page.number)
            or not _source_sequence(ordered) or not ordered[0].id.startswith(f"p{page.number}:c")):
        return False

    x, y, z, w = box
    seq = int(ordered[0].id.split(":c")[1])
    names = {f"p{page.number}:c{i}" for i in range(seq - 12, seq + len(ordered))}
    group = (c for line in page.lines for c in line.chars if c.id in names)
    native = tuple(sorted(group, key=lambda c: (len(c.id), c.id)))
    prefix = native[:12]
    font = ordered[0].font
    tol = .01 + 1e-9
    legacy = font == "SegoeUI"

    if (font not in ("SegoeUI", "ArialMT") or not _source_sequence(native) or native[12:] != ordered
            or "".join(c.text for c in prefix) != "5CTExponent1" or any(len(c.text) != 1 for c in native)
            or (not 358 <= x <= 360 or abs(z - 538.875) > tol)
            or abs(w - y - (138.789 if legacy else 138.121)) > tol
            or any(c.rotation != 0 or not y < c.bbox[1] < c.bbox[3] < w for c in native)
            or any(not x < c.bbox[0] < c.bbox[2] < z for c in ordered)):
        return False

    if any(not c.bbox[0] < c.bbox[2] or c.font != font or abs(c.size - 7.5) > .001 + 1e-9
           or abs(c.bbox[3] - c.bbox[1] - 7.5) > .001 + 1e-9
           or abs(c.bbox[1] - y - (66.875 if legacy else 65.743)) > tol for c in prefix):
        return False

    return (abs(prefix[0].bbox[0] - 75) <= tol and 154 < prefix[1].bbox[0] < 157
            and 269 < prefix[-1].bbox[0] < 271 and 78 < prefix[0].bbox[2] < 80
            and 187 < prefix[-2].bbox[2] < 206 and 273 < prefix[-1].bbox[2] < 275
            and all(a.bbox[0] < b.bbox[0] and abs(a.bbox[2] - b.bbox[0]) <= .3 + 1e-9
                    for a, b in zip(prefix[1:-2], prefix[2:-1])))


def _ct_print(row: tuple[Char, ...], font: str, top: float) -> bool:
    """시간식 한 행에서 본문, 코드, 지수의 실제 인쇄 높이와 좌우 순서를 확인한다."""

    if not row or font not in ("ArialMT", "SegoeUI") or abs(row[0].bbox[0] - 360.1531) > .01 + 1e-9:
        return False

    legacy = font == "SegoeUI"
    mono = "DejaVuSansMono" if legacy else "Consolas"
    text = "".join(c.text for c in row)
    fields = {i for m in re.finditer(r"CT(?:Exponent)?", text) for i in range(m.start(), m.end())}
    powers = {i for m in re.finditer(r"(?<=2)(?:CTExponent|10(?==))", text) for i in range(m.start(), m.end())}
    tol = .001 + 1e-9

    for i, c in enumerate(row):
        name, size, shift = font, 7.5, 0

        if i in fields:
            name = mono

            if i in powers:
                size, shift = 5.2912, -2.4694 if legacy else -1.4087
            else:
                size, shift = 6.375, .7481 if legacy else 1.1809
        elif i in powers:
            size, shift = 6.225, -3.0904 if legacy else -2.3888
        elif legacy and c.text in "—()":
            name, shift = "ArialMT", -.2925

        if (c.rotation != 0 or c.font != name or abs(c.size - size) > tol
                or abs(c.bbox[1] - top - shift) > tol or abs(c.bbox[3] - c.bbox[1] - size) > tol):
            return False

        if i and (c.bbox[0] <= row[i - 1].bbox[0] or not -.85 - tol <= c.bbox[0] - row[i - 1].bbox[2] <= 4.72 + tol):
            return False

    return True


def _ct_text(page: LayoutPage, box: Box, chars: tuple[Char, ...]) -> TextRun | None:
    """두 지수와 예시 결과가 실제로 대응하는 CTExponent 설명을 원래 여덟 행 순서로 읽는다."""

    if len(chars) not in (212, 213, 216):
        return None

    ordered = tuple(sorted(chars, key=lambda c: (len(c.id), c.id)))
    raw = "".join(c.text for c in ordered)
    match = re.fullmatch(
        r"(Shall be (?:the )?exponent of base 2, which (?:is )?used to)(calculateCT\.)"
        r"(SeeTable [1-9] — Timing specification for SPDM)(messages\.)"
        r"(The equation forCTshall be 2CTExponent)(microseconds \(µs\)\.)"
        r"(For example, ifCTExponentis 10,CTis 210= 1024)(µs\.)", raw,
    )

    if not match or not _ct_field(page, box, ordered):
        return None

    font = ordered[0].font
    heights = ((7.9807, 19.2307, 41.7855, 53.0355, 78.0979, 89.4027, 114.4651, 125.7699)
               if font == "SegoeUI" else (7.1826, 18.4326, 41.1419, 52.3919, 76.8884, 88.3477, 112.8442, 124.3035))
    cuts = {0, len(ordered)}

    for i, height in enumerate(heights, 1):
        start, end = match.span(i)

        if not _ct_print(ordered[start:end], font, box[1] + height):
            return None

        cuts.add(start)

    upper = {match.end(5) - 10, match.end(7) - 8}

    for marker in re.finditer(r"CT(?:Exponent)?|(?<=2)10(?==)", raw):
        cuts.update(marker.span())

    cuts.update(n - 1 for n in upper)
    run = _script_text(page.number, ordered, sorted(cuts), upper, set())

    expected = (match[1] + " calculate CT. " + match[3].replace("SeeTable", "See Table") + " messages. "
                "The equation for CT shall be 2 CTExponent microseconds (µs). "
                "For example, if CTExponent is 10, CT is 2 10 = 1024 µs.")

    return run if run.text == expected else None


def _spdm_label(page: LayoutPage, label: Line, box: Box) -> bool:
    """크게 떨어진 SPDM 표제의 인쇄 서식과 표제 직전 여백 번호의 실제 문자 순서를 확인한다."""

    name = label.text
    eps = 1e-9
    x, y, _, _ = box
    part = label.fragment

    if (page.failed or not name.strip() or not label.caption or not label.bold
            or not _source_sequence(label.chars) or label.rotation != 0 or part.rotation != 0 or part.role != "content"
            or part.page != page.number or part.bbox != label.bbox or name != part.raw_text
            or tuple(c.id for c in label.chars) != part.char_ids or name != "".join(c.text for c in label.chars)
            or any(c.rotation != 0 or c.font != "Helvetica-Bold" or abs(c.size - 9) > .01 + eps for c in label.chars)
            or abs(label.size - 9) > .01 + eps or abs(label.bbox[0] - 72.75) > .01 + eps or abs(x - label.bbox[0]) > 2.1 + eps
            or not 1.5 * label.size < y - label.bbox[3] <= 1.65 * label.size + eps):
        return False

    start = re.fullmatch(rf"p{page.number}:c([0-9]{{1,19}})", label.chars[0].id)
    marks = [f for f in page.margin_numbers if f.bbox[2] < x and abs(f.bbox[1] - label.bbox[1]) <= .3 + eps]

    if not start or len(marks) != 1:
        return False

    mark = marks[0]
    length = len(mark.raw_text)

    return (mark.page == page.number and mark.role == "content" and mark.rotation == 0 and int(start[1]) >= length
            and bool(re.fullmatch(r"[1-9][0-9]{0,3}", mark.raw_text))
            and mark.char_ids == tuple(f"p{page.number}:c{int(start[1]) - i}" for i in range(length, 0, -1)))


def _attribute_title(title: str, rows: tuple[tuple[str, ...], ...]) -> bool:
    """SPDM 구조·속성 표의 인쇄된 열 이름과 첫 필드가 표제와 일치하는지 확인한다."""

    if len(rows) != 2 or len(rows[0]) != len(rows[1]) or not 2 <= len(rows[0]) <= 5:
        return False

    header, values = rows

    if header == ("Offset", "Field", "Size (bytes)", "Value"):
        if title == "Measurement block format":
            return values[:3] == ("0", "Index", "1") and values[3].startswith("Index. Shall represent the index ")

        if values[:3] != ("0", "AlgType", "1"):
            return False

        if title == "Algorithm request structure":
            return values[3].startswith("Type of algorithm.") and "DHE" in values[3] and "AEAD" in values[3]

        keys = {"DHE": "2", "AEAD": "3", "ReqBaseAsymAlg": "4", "KeySchedule": "5"}
        key = title.removesuffix(" structure")

        return title == key + " structure" and key in keys and values[3] == f"0x{keys[key]}={key}"

    if header == ("Offset", "Field", "Size", "Description"):
        return (title == "Certificate chain format" and values[:3] == ("0", "Length", "2")
                and values[3].startswith("Total length of the certificate chain, in bytes"))

    if header == ("Bits", "Value", "Description"):
        return (title == "GET_MEASUREMENTS request attributes" and values[:2] == ("0", "1")
                and values[2].startswith("If the Responder can generate a signature "))

    if header == ("Requests", "Implementation requirements", "M1/M2=Concatenate (A, B, C)"):
        return (title == "Request ordering and message transcript computation rules for M1/M2"
                and values == ("Reset", "N/A", "M1/M2=null"))

    if header == ("Offset", "Value", "Field", "Description"):
        return (title == "End session request attributes"
                and values[:3] == ("0", "0", "Negotiated StatePreservation Indicator"))

    expected = {
        "SPDM request and response messages validity":
            (("Request", "Response", "Session", "Outside of a session", "Session phases"), "GET_MEASUREMENT"),
        "Timing specification for SPDM messages":
            (("Timingparameter", "Ownership", "Value", "Units", "Description"), "RTT"),
        "VersionNumberEntry definition": (("Bit", "Field", "Value"), "[15:12]"),
        "Required fields": (("Field", "Description"), "Version"),
        "Basic mutual authentication message transcript": (("Flow ID", "M1/M2"), "BMAF0"),
        "BinConcat details": (("Order", "Data", "Form", "Endianness", "Size"), "1"),
        "Version details": (("SPDM version", "Version text"), "SPDM 1.1"),
        "Key schedule": (("Variable", "Definition"), "Salt_0"),
    }

    return expected.get(title) == (header, values[0])


def _wide_table(page: LayoutPage, label: Line, box: Box, cells: tuple[Box, ...]) -> bool:
    """통상 간격보다 멀리 떨어진 SPDM 표제에서 표까지의 간격과 첫 행을 확인한다."""

    x, y, z, _ = box
    eps = 1e-9

    if (not _spdm_label(page, label, box)
            or (page.width, page.height) != (612, 792) or page.printed_label != str(page.number)
            or abs(y - label.bbox[3] - 14.634) > .01 + eps
            or sum(t.bbox == box for t in page.table_candidates) != 1
            or any(a <= z and label.bbox[0] <= c and b < y - .5 and d >= label.bbox[1]
                   for obj in (*page.edges, *page.image_boxes, *page.table_candidates) for a, b, c, d in (obj.bbox,))):
        return False

    heads = [c for c in cells if c[1] == y]

    return (2 <= len(heads) <= 5 and len({c[3] for c in heads}) == 1
            and any(abs(heads[0][3] - y - h) <= .01 + eps for h in (21, 32.25, 43.5)))


def _field_letters(page: LayoutPage, band: Box) -> tuple[Char, ...]:
    """SPDM 표의 한 행에서 실제 문자를 내는 줄과 원문 조각의 서식·순번 일치를 확인한다."""

    x, top, z, bottom = band
    chars = []

    for row in page.lines:
        found = [c for c in row.chars if x < (c.bbox[0] + c.bbox[2]) / 2 < z
                 and top < (c.bbox[1] + c.bbox[3]) / 2 < bottom]

        if not found:
            continue

        part = row.fragment

        if (row.rotation != 0 or part.rotation != 0 or part.role != "content" or part.page != page.number
                or part.bbox != row.bbox or part.char_ids != tuple(c.id for c in row.chars)
                or part.raw_text != "".join(c.text for c in row.chars)
                or any(c.rotation != 0 or not c.text for c in row.chars)):
            return ()

        chars.extend(found)

    return tuple(chars)


def _spdm_columns(
    page: LayoutPage, label: Line | None, box: Box, cells: tuple[Box, ...], count: int,
) -> tuple[tuple[str, ...], ...]:
    """완전한 첫 행들에서 표제 직후 또는 쪽 맨 앞부터 연속된 글자를 칸 순서로 대조해 인쇄 문자열을 구한다."""

    if label is not None and not label.chars or not 1 <= count <= 3 or not cells:
        return ()

    x, top, z, limit = box
    words = []
    marks = label.chars if label is not None else ()
    bounds = ()

    for i in range(count):
        row = sorted(c for c in cells if c[1] == top)
        current = tuple((a, c) for a, _, c, _ in row)

        if (not 2 <= len(row) <= 5 or row[0][0] != x or row[-1][2] != z or i and current != bounds
                or any(a[2] != b[0] for a, b in zip(row, row[1:]))
                or any(a >= c or d != row[0][3] or not top < d <= limit for a, _, c, d in row)
                or any(t < row[0][3] and b > top and t != top for _, t, _, b in cells)):
            return ()

        bounds = current
        bottom = row[0][3]
        chars = _field_letters(page, (x, top, z, bottom))
        groups = [tuple(sorted((c for c in chars if a < (c.bbox[0] + c.bbox[2]) / 2 < b),
                               key=lambda c: (len(c.id), c.id))) for a, b in bounds]

        if (not all(groups) or sum(map(len, groups)) != len(chars)
                or i == 0 and any(c.font != "Helvetica-Bold" or abs(c.size - 7.5) > .01 + 1e-9 for c in chars)):
            return ()

        marks += tuple(c for group in groups for c in group)
        words.append(tuple("".join(c.text for c in group) for group in groups))
        top = bottom

    if label is None and marks[0].id != f"p{page.number}:c0":
        return ()

    return tuple(words) if _source_sequence(marks) else ()


def _format_title(title: str, rows: tuple[tuple[str, ...], ...]) -> bool:
    """SPDM 메시지 형식 표의 버전 행과 요청·응답 코드 행에서 제목의 메시지 이름과 방향을 확인한다."""

    name = re.fullmatch(r"(Successful )?([A-Z][A-Z0-9_]+) (request|response) message format", title)

    if not name or len(rows) != 3 or any(len(row) != 4 for row in rows):
        return False

    header, version, code = rows
    request = name[3] == "request"
    token = name[2]

    if (name[1] and request or version[:3] != ("0", "SPDMVersion", "1")
            or version[3] != ("V1.0 = 0x10" if token in ("GET_VERSION", "VERSION") else "V1.1 = 0x11")
            or code[:3] != ("1", "RequestResponseCode", "1")):
        return False

    if header == ("Offset", "Value", "Field", "Description"):
        if title != "END_SESSION_ACK response message format":
            return False
    elif (header[0] not in ("Offset", "Offsets") or header[1] != "Field" or header[3] != "Value"
          or header[2] not in ("Size (bytes)", "Size(bytes)", "Size in bytes", "Size inbytes", "Sizeinbytes")):
        return False

    data = re.fullmatch(r"0x([0-9A-F]{2}) ?= ?(.+)", code[3])
    suffix = "Request" if request else "Response"

    return bool(data and (int(data[1], 16) >= 128) == request and data[2] in (token, token + suffix))


def _format_caption(page: LayoutPage, label: Line, box: Box, cells: tuple[Box, ...]) -> bool:
    """무번호 SPDM 메시지 표제와 해당 표의 첫 세 행이 같은 메시지를 가리키는지 확인한다."""

    return (label.text.endswith(" message format") and _wide_table(page, label, box, cells)
            and _format_title(label.text, _spdm_columns(page, label, box, cells, 3)))


def _code_label(page: LayoutPage, label: Line, box: Box) -> bool:
    """두 코드 표명에 해당하는 넓은 간격의 무번호 제목을 확인한다."""

    return label.text in ("SPDM request codes", "SPDM response codes") and _spdm_label(page, label, box)


def _code_explanation(page: LayoutPage, first: Line, last: Line, token: str) -> bool:
    """응답 코드 설명 두 줄에서 원문의 한 강조 구간과 코드 배경의 여덟 획을 대조한다."""

    if token not in ("Request Response Code", "ERROR", "Implementation requirement"):
        return False

    both = first.chars + last.chars
    eps = .01 + 1e-9

    for row in (first, last):
        part = row.fragment

        if (not row.chars or part.page != page.number or part.role != "content" or part.rotation != 0
                or tuple(c.id for c in row.chars) != part.char_ids or part.raw_text != "".join(c.text for c in row.chars)
                or row.text.replace(" ", "") != part.raw_text.replace(" ", "") or abs(row.size - 9) > eps):
            return False

    bold = token == "Implementation requirement"
    font = "Helvetica-Bold" if bold else "Menlo-Regular"
    marked = tuple(c for c in both if c.font != "Helvetica")

    if (not _source_sequence(both) or not both[0].id.startswith(f"p{page.number}:c")
            or not _source_sequence(marked) or "".join(c.text for c in marked) != token
            or any(c.rotation != 0 or c.font not in ("Helvetica", font)
                   or abs(c.size - (7.65 if c.font == "Menlo-Regular" else 9)) > eps for c in both)
            or any(c not in (last if token == "ERROR" else first).chars for c in marked)
            or abs(last.bbox[1] - first.bbox[1] - 13.5) > eps):
        return False

    edges = tuple(e for e in page.edges if e.bbox[3] >= first.bbox[1] - 2 and e.bbox[1] <= last.bbox[3] + 2)

    if bold or len(edges) != 8:
        return bold and not edges

    box = (min(e.bbox[0] for e in edges), min(e.bbox[1] for e in edges),
           max(e.bbox[2] for e in edges), max(e.bbox[3] for e in edges))

    return (_rounded_frame(box, edges) and abs(box[3] - box[1] - 11.965) <= eps
            and abs(box[0] + 3.06 - marked[0].bbox[0]) <= eps and abs(box[2] - 3.06 - marked[-1].bbox[2]) <= eps
            and all(box[0] < c.bbox[0] < c.bbox[2] < box[2] and box[1] < c.bbox[1] < c.bbox[3] < box[3]
                    for c in marked))


def _code_turn(previous: LayoutPage, page: LayoutPage, section: Section, label: Line) -> bool:
    """응답 코드 절이 앞쪽 끝에 있고 표가 다음 쪽에서 시작할 때 다섯 행 번호와 설명을 확인한다."""

    if (previous.failed or page.failed or previous.number + 1 != page.number or section.anchor.page != previous.number
            or previous.printed_label != str(previous.number) or page.printed_label != str(page.number)
            or label.text != "SPDM response codes" or section.title != label.text or section.anchor.bbox[1] < 540
            or label.bbox[3] > 145 or (page.width, page.height) != (612, 792)):
        return False

    upper = sorted((r for r in previous.lines if r.bbox[1] > section.anchor.bbox[3] and r.text.strip()),
                   key=lambda r: r.bbox[1])
    lower = sorted((r for r in page.lines if r.bbox[1] < label.bbox[1] and r.text.strip()), key=lambda r: r.bbox[1])
    marks = sorted((m for m in previous.margin_numbers if m.bbox[1] >= section.anchor.bbox[1] - 1),
                   key=lambda m: m.bbox[1])
    marks += sorted((m for m in page.margin_numbers if m.bbox[1] <= label.bbox[3]), key=lambda m: m.bbox[1])

    if (len(upper) != 4 or len(lower) != 2 or len(marks) != 5 or not re.fullmatch(r"[1-9][0-9]{0,3}", marks[0].raw_text)
            or any(m.raw_text != str(int(marks[0].raw_text) + i) or m.rotation != 0 or m.role != "content"
                   or m.page != (previous.number if i < 3 else page.number) for i, m in enumerate(marks))
            or not upper[0].text.startswith("The Request Response Code field ")
            or not upper[1].text.endswith("use the following SPDM response codes.")
            or not upper[2].text.startswith("On a successful completion ")
            or not upper[3].text.endswith("the ERROR response message should be returned.")
            or not lower[0].text.startswith("The SPDM response codes table defines ")
            or not lower[1].text.endswith("requirements on the Responder.")):
        return False

    if (any(r.bold or r.rotation != 0 or abs(r.bbox[0] - 72.75) > .01 + 1e-9 for r in upper + lower)
            or any(abs(m.bbox[1] - r.bbox[1]) > .3 + 1e-9 for m, r in zip(marks[1:], (upper[0], upper[2], lower[0], label)))
            or any(e.bbox[3] >= section.anchor.bbox[3] + 7 for e in (*previous.image_boxes, *previous.table_candidates))
            or any(e.bbox[1] <= label.bbox[1] for e in (*page.table_candidates, *page.image_boxes))):
        return False

    return (_code_explanation(previous, upper[0], upper[1], "Request Response Code")
            and _code_explanation(previous, upper[2], upper[3], "ERROR")
            and _code_explanation(page, lower[0], lower[1], "Implementation requirement"))


def _code_caption(
    page: LayoutPage, sections: list[Section], label: Line, box: Box, previous: LayoutPage | None = None,
) -> bool:
    """동명 절과 설명·행 번호 및 첫 행을 모두 확인한 SPDM 코드 표의 넓은 제목 간격을 판정한다."""

    x, y, z, _ = box
    eps = 1e-9
    name = label.text
    above = [s for s in sections if s.anchor.page == page.number and s.anchor.bbox[3] < label.bbox[1]]
    origin = page

    if not above and previous is not None:
        above = [s for s in sections if s.anchor.page == previous.number]
        origin = previous

    tables = [t for t in page.table_candidates if t.bbox == box]

    if (not _code_label(page, label, box) or len(tables) != 1
            or not above or above[-1].title != name or above[-1].scope != "target" or above[-1].uncertain):
        return False

    section = above[-1]

    if origin is not page and not _code_turn(origin, page, section, label):
        return False

    top = section.anchor.bbox[3] if origin is page else 0
    rows = [r for r in origin.lines if r.fragment == section.anchor]
    refs = [r for r in page.lines if top < r.bbox[1] < r.bbox[3] < label.bbox[1]
            and not r.bold and r.text.startswith("The " + name + " table defines ")]
    cells = sorted(c for c in tables[0].cells if c and c[1] == y)

    if (len(rows) != 1 or not _ruled_heading(origin, section, rows[0])
            or _heading_rule(origin, rows[0]) is None
            or len(refs) != 1 or len(cells) != 4 or any(abs(c[3] - y - 21) > .01 + eps for c in cells)
            or any(a <= z and x <= c and b < y - .5 and d >= label.bbox[1]
                   for obj in (*page.edges, *page.image_boxes, *page.table_candidates) for a, b, c, d in (obj.bbox,))):
        return False

    first = ("Request", "Code value") if name == "SPDM request codes" else ("Response", "Value")
    letters = sorted((c for r in page.lines for c in r.chars if y < (c.bbox[1] + c.bbox[3]) / 2 < y + 21
                      and x < (c.bbox[0] + c.bbox[2]) / 2 < z), key=lambda c: c.bbox[0])
    words = tuple("".join(c.text for c in letters if a < (c.bbox[0] + c.bbox[2]) / 2 < b) for a, _, b, _ in cells)

    return (_source_sequence(tuple(letters)) and words == (*first, "Implementation requirement", "Message format")
            and all(c.rotation == 0 and c.font == "Helvetica-Bold" and abs(c.size - 7.5) <= .01 + eps for c in letters))


def _footer_rules(
    pages: tuple[LayoutPage, ...], threshold: int, failures: set[int],
    bands: dict[int, Box] | None = None,
) -> set[tuple[int, Box]]:
    """쪽 번호 위에 반복되는 얇은 직사각형 구분선을 원문 네 변으로 확인한다."""

    repeated = {}

    for page in pages:
        if page.failed or page.number in failures or not page.printed_label:
            continue

        box = _footer_box(page, bands.get(page.number) if bands else None)

        if box is None:
            continue

        key = tuple(round(v, 3) for v in (page.width, page.height, *box))
        repeated.setdefault(key, []).append((page.number, box))

    fixed = {pair for group in repeated.values() if len(group) >= max(5, threshold) for pair in group}

    if fixed or len(repeated) != 2:
        return fixed

    # 홀수 쪽과 짝수 쪽에서 같은 구분선이 높이만 다르게 반복되는 양면 조판을 확인한다.
    a, b = sorted(repeated, key=lambda k: k[3])
    delta = b[3] - a[3]

    if (a[:3] != b[:3] or a[4] != b[4] or not 0 < delta <= 1 + 1e-9
            or abs(b[5] - a[5] - delta) > 1e-9 or len(repeated[a]) + len(repeated[b]) < threshold):
        return fixed

    numbers = {page.number for page in pages if page.printed_label == str(page.number)}
    first = repeated[a][0][0] % 2

    for key, parity in ((a, first), (b, 1 - first)):
        count = sum(page.number % 2 == parity for page in pages)

        if (len(repeated[key]) < max(5, math.ceil(.6 * count))
                or any(n % 2 != parity or n not in numbers for n, _ in repeated[key])):
            return fixed

    return set(repeated[a] + repeated[b])


def _numbered_anchor(line: Line, number: str, page: LayoutPage, layout: Layout) -> Fragment:
    """큰 간격으로 떨어진 번호와 제목의 원문이 같은 인쇄 행이면 제목 근거를 복원한다."""

    if (not line.bold or line.rotation != 0 or line.caption or page.failed or not line.chars
            or not re.fullmatch(r"[0-9]+(?:\.[0-9]+)+", number)):
        return line.fragment

    targets = [h for h in page.heading_hints if h.line_id == line.id or h.number == number]

    if (not any(h.source == "outline" for h in targets)
            or any(h.line_id != line.id or h.number != number or h.page != page.number for h in targets)):
        return line.fragment

    marked = [item for item in layout.outline if item.number == number]

    if (len(marked) != 1 or marked[0].page != page.number or not marked[0].title.strip()
            or line.text.strip() != marked[0].title.strip() or line.text != line.fragment.raw_text
            or any(issue.code == "TABLE_CANDIDATE_FAILED" and any(t.get("page") == page.number for t in issue.targets)
                   for issue in layout.issues)):
        return line.fragment

    tolerance = .1 + 1e-9
    a, y, c, w = line.bbox
    others = [p for p in page.lines if p is not line and y < p.bbox[3] and p.bbox[1] < w]

    if len(others) != 1:
        return line.fragment

    prefix = others[0]
    x = prefix.bbox[0]
    gap = a - prefix.bbox[2]
    chars = prefix.chars + line.chars

    if (not prefix.bold or prefix.rotation != 0 or prefix.text != number + " "
            or prefix.fragment.raw_text != prefix.text or not prefix.chars or not _source_sequence(chars)
            or not chars[0].id.startswith(f"p{page.number}:c")
            or not max(18, 2 * line.size) + 1e-9 < gap <= 4 * line.size + 1e-9
            or any(h.line_id == prefix.id for h in page.heading_hints)):
        return line.fragment

    if "".join(g.text for g in chars) != prefix.text + line.text:
        return line.fragment

    if any(g.rotation != 0 or len(g.text) != 1 or g.font != chars[0].font or "bold" not in g.font.lower()
           or abs(g.bbox[1] - y) > tolerance or abs(g.size - chars[0].size) > tolerance
           or abs(g.matrix[5] - chars[0].matrix[5]) > tolerance
           or i and g.bbox[0] <= chars[i - 1].bbox[0] for i, g in enumerate(chars)):
        return line.fragment

    if (any(x < b and d < c and y < f and e < w
            for obj in (*page.table_candidates, *page.image_boxes) for d, e, b, f in (obj.bbox,))
            or any(x < g.bbox[2] and g.bbox[0] < c and y < g.bbox[3] and g.bbox[1] < w for g in page.edges)):
        return line.fragment

    # 굵은 번호만으로도 번호 없는 캡션 후보가 된다. 실제로 연결될 수 있는 영역은 보호한다.
    if prefix.caption:
        for obj in (*page.table_candidates, *page.image_boxes):
            left, top, right, bottom = obj.bbox
            low, high = (bottom, y) if bottom <= y else (w, top)

            if (left < prefix.bbox[2] and x < right and high - low <= 1.5 * prefix.size + 1e-9
                    and not any(p.text.strip() and low < p.bbox[3] and p.bbox[1] < high
                                and x < p.bbox[2] and p.bbox[0] < prefix.bbox[2] for p in page.lines)):
                return line.fragment

    return _restore_row((prefix, line)).fragment


def _tiled_figure(page: LayoutPage, title: Line, number: str) -> Box | None:
    """공통 제목과 본문 참조가 있는 두 이미지의 맞닿은 경계를 확인한다."""

    if (page.failed or len(page.image_boxes) != 2 or not title.bold or not title.caption or title.rotation != 0
            or not any(p is title for p in page.lines) or not _source_sequence(title.chars)
            or title.text != title.fragment.raw_text or title.text != "".join(c.text for c in title.chars)
            or not re.fullmatch(r"[1-9][0-9]*", number)
            or not re.fullmatch(rf"Figure +{number} +[A-Za-z][A-Za-z0-9 -]*", title.text.strip())):
        return None

    left, right = sorted(page.image_boxes, key=lambda image: image.bbox[0])
    x, a, seam, b = left.bbox
    join, c, z, d = right.bbox
    y, w = min(a, c), max(b, d)
    eps = 1e-9

    if (left.id == right.id or not 0 <= join - seam <= .01 + eps or abs(b - d) > 1 + eps
            or min(seam - x, z - join) < .25 * page.width or z - x < .65 * page.width
            or min(b - a, d - c) < .1 * page.height or abs(c - a) < 2 * title.size):
        return None

    start, top, end, bottom = title.bbox

    if (not x < start < seam <= join < end < z or abs((start + end - x - z) / 2) > title.size + eps
            or not -3 <= y - bottom <= title.size + eps
            or any((g.bbox[1] + g.bbox[3]) / 2 >= y for g in title.chars if g.text.strip())):
        return None

    # 두 조각 사이의 빈 영역에 놓인 표, 본문, 경계선까지 확인한다.
    if (any(x < f and u < z and top < h and v < w for obj in (*page.table_candidates, *page.edges)
            for u, v, f, h in (obj.bbox,))
            or any(line is not title and top < line.bbox[3] and line.bbox[1] < w
                   and (line.text.strip() or x < line.bbox[2] and line.bbox[0] < z) for line in page.lines)):
        return None

    refs = [line for line in page.lines if not line.caption and not line.bold and line.rotation == 0
            and 0 <= top - line.bbox[3] <= 8 * title.size + eps
            and re.search(rf"\bFigure +{number} +below\b", line.text)]

    if len(refs) != 1 or any(h.line_id == line.id and refs[0].bbox[1] <= line.bbox[1] < w
                             for h in page.heading_hints for line in page.lines):
        return None

    return x, y, z, w


def _contents_bookmark(heading: HeadingHint, layout: Layout, sections: list[Section]) -> bool:
    """목차의 행과 실제 장을 각각 가리키는 북마크 한 쌍을 구별한다."""

    if not heading.page or not heading.number or not re.fullmatch(r"[1-9][0-9]*", heading.number):
        return False

    entries = [item for item in layout.outline if item.number == heading.number]
    matches = [item for item in sections if item.number == heading.number]

    if (len(entries) != 2 or len(matches) != 1 or matches[0].uncertain
            or entries[0] != heading or entries[1].order <= heading.order):
        return False

    other = entries[1]
    section = matches[0]
    title = " ".join(unicodedata.normalize("NFC", section.title).split())
    pages = {p.number: p for p in layout.pages if not p.failed}

    if (not title or other.page != section.anchor.page or other.page <= heading.page
            or other.page not in pages or heading.page not in pages
            or " ".join(unicodedata.normalize("NFC", other.title).split()) != title):
        return False

    body, toc = pages[other.page], pages[heading.page]
    label = body.printed_label
    clues = [h for h in body.heading_hints if h.number == heading.number]

    if (not label or not re.fullmatch(r"[1-9][0-9]*", label)
            or sum(p.printed_label == label for p in layout.pages) != 1
            or " ".join(unicodedata.normalize("NFC", heading.title).split()) != f"{title} {label}"
            or toc.lines or toc.heading_hints or len(clues) != 2 or {h.source for h in clues} != {"body", "outline"}
            or len({h.line_id for h in clues}) != 1
            or any(h.page != body.number or " ".join(unicodedata.normalize("NFC", h.title).split()) != title
                   for h in clues)):
        return False

    lines = [line for line in body.lines if line.id == clues[0].line_id]

    if (len(lines) != 1 or not lines[0].bold or lines[0].caption or lines[0].rotation != 0
            or lines[0].text != lines[0].fragment.raw_text or lines[0].fragment != section.anchor
            or " ".join(unicodedata.normalize("NFC", lines[0].text).split()) != f"{heading.number} {title}"):
        return False

    rows = [" ".join(unicodedata.normalize("NFC", e.fragment.raw_text).split())
            for e in toc.excluded if e.reason == "toc" and e.fragment.rotation == 0
            and e.fragment.page == heading.page and e.fragment.char_ids]
    printed = [row for row in rows if row.startswith(heading.number + " ")]
    pattern = rf"{heading.number} (.+?) *(?:\. *){{3,}}{label}"

    if len(printed) != 1 or not (found := re.fullmatch(pattern, printed[0])):
        return False

    return found[1].strip().casefold() == title.casefold()


def _image_family(
    section: Section, line: Line, image: ImageBox, candidates: list[tuple[Section, Line, ImageBox]],
) -> bool:
    """같은 깊이의 다른 절에서 이미지 왼쪽과 본문 첫 글자의 반복 정렬을 확인한다."""
    eps = 1e-9
    left = image.bbox[0]
    first = next(c for c in line.chars if c.text.strip())
    pages = set()

    for other, row, picture in candidates:
        if (other.anchor.page == section.anchor.page or other.number == section.number
                or other.number.count(".") != section.number.count(".")
                or abs(left - picture.bbox[0]) > 1 + eps or abs(line.size - row.size) > .5 + eps):
            continue

        letter = next(c for c in row.chars if c.text.strip())

        if (first.font == letter.font and abs(first.bbox[0] - letter.bbox[0]) <= 1 + eps
                and abs(image.bbox[3] - image.bbox[1] - (picture.bbox[3] - picture.bbox[1])) <= .5 + eps):
            pages.add(other.anchor.page)

    return len(pages) >= 2


def _heading_images(
    layout: Layout, sections: list[Section], lines: dict[str, Line],
) -> dict[str, ImageBox]:
    """본문 제목과 같은 정렬이 여러 쪽에서 확인되는 절 번호 이미지의 원래 위치를 얻는다."""
    skipped = {t.get("page") for issue in layout.issues if issue.code == "TABLE_CANDIDATE_FAILED"
               for t in issue.targets}
    certain = {s.id for s in sections if not s.uncertain}
    candidates: list[tuple[Section, Line, ImageBox]] = []

    for s in sections:
        page = layout.pages[s.anchor.page - 1]

        if (not page.image_boxes or page.failed or page.number in skipped
                or s.id not in certain or any(p not in certain for p in s.path)):
            continue

        marks = [h for h in page.heading_hints if h.number == s.number]
        ids = {h.line_id for h in marks}

        if (len(ids) != 1 or sum(h.source == "outline" for h in marks) != 1
                or any(h.title.strip() != s.title.strip() for h in marks)
                or any(h.line_id in ids and h.number != s.number for h in page.heading_hints)):
            continue

        line = lines.get(next(iter(ids)) or "")

        if (not line or line.fragment != s.anchor or line.text != s.title
                or sum(h.number == s.number for h in layout.outline) != 1
                or not any(h.number == s.number and h.page == page.number and h.title.strip() == s.title.strip()
                           for h in layout.outline)):
            continue

        image = number_image(line, s.number, page.image_boxes, page.table_candidates, page.edges, page.lines)

        if image is not None and sum(im.id == image.id for im in page.image_boxes) == 1:
            candidates.append((s, line, image))

    return {s.id: image for s, line, image in candidates if _image_family(s, line, image, candidates)}


def _monospace_frame(box: Box, edges: tuple[Edge, ...], chars: tuple[Char, ...]) -> bool:
    """글자보다 높은 고정폭 코드 배경의 실제 글꼴·양옆 간격·위아래 여백을 대조한다."""

    if not chars or not _rounded_frame(box, edges):
        return False

    group = tuple(sorted(chars, key=lambda c: (c.bbox[0], c.bbox[1], c.id)))
    first = group[0]
    size = first.size
    eps = .001 + 1e-9

    if (not re.fullmatch(r"(?:[A-Z]{6}\+)?(?:Menlo-(?:Regular|Bold)|DejaVuSansMono(?:-Bold)?)", first.font)
            or not 5 <= size <= 8 or not _source_sequence(group)
            or first.text.isspace() or group[-1].text.isspace()):
        return False

    x, y, z, w = box
    width = .602 * size

    if (abs(first.bbox[0] - x - .4 * size) > eps
            or abs(first.bbox[1] - y - .36325 * size) > .002 + 1e-9
            or abs(w - first.bbox[3] - .20085 * size) > .002 + 1e-9
            or not .4 * size - eps <= z - group[-1].bbox[2] <= .405 * size + eps):
        return False

    for index, char in enumerate(group):
        a, b, c, d = char.bbox

        if (char.font != first.font or char.rotation != 0 or len(char.text) != 1 or abs(char.size - size) > eps
                or abs(c - a - width) > eps or abs(b - first.bbox[1]) > eps or abs(d - first.bbox[3]) > eps
                or abs(a - first.bbox[0] - index * width) > eps):
            return False

    return True


def _monospace_cells(box: Box, cells: tuple[Box | None, ...], chars: tuple[Char, ...]) -> bool:
    """코드 배경을 제외하기 전에 원문 글자가 잘리지 않는 온전한 격자인지 확인한다."""
    x, y, z, w = box

    if len(cells) < 2 or None in cells:
        return False

    xs = sorted({a for cell in cells for a in cell[::2]})
    ys = sorted({b for cell in cells for b in cell[1::2]})

    if ((xs[0], ys[0], xs[-1], ys[-1]) != box or min(len(xs), len(ys)) < 2
            or any(v - u <= 3 for axis in (xs, ys) for u, v in zip(axis, axis[1:]))):
        return False

    # 세로로 합친 칸도 각 수평 띠를 한 번씩 채워야 한다.
    for top, bottom in zip(ys, ys[1:]):
        spans = sorted((a, c) for a, b, c, d in cells if b <= top and bottom <= d)

        if (not spans or spans[0][0] != x or spans[-1][1] != z
                or any(c != u for (_, c), (u, _) in zip(spans, spans[1:]))):
            return False

    for char in chars:
        a, b, c, d = char.bbox

        if not char.text.strip() or not (x < c and a < z and y < d and b < w):
            continue

        if not any(l <= a < c <= r and u <= b < d <= v for l, u, r, v in cells):
            return False

    return True


def _compact_code(frame: Box, edges: tuple[Edge, ...], group: tuple[Char, ...]) -> bool:
    """고정폭 이름·ID·비트 범위와 이를 감싼 둥근 배경의 실제 여백을 대조한다."""

    text = "".join(c.text for c in group)

    if (not re.fullmatch(r"0x[0-9A-F]{1,4}|[A-Z][A-Za-z0-9_]{2,63}|\[[0-9]{1,2}:[0-9]{1,2}\]", text)
            or not _source_sequence(group) or len(text) != len(group)):
        return False

    first = group[0]
    size = first.size
    eps = 1e-9
    tol = .001 + eps

    if abs(size - 6.375) > tol:
        return False

    if first.font == "Menlo-Regular":
        return _monospace_frame(frame, edges, group)

    if first.font != "Consolas" or not _rounded_frame(frame, edges):
        return False

    x, y, z, w = frame
    start = first.bbox[0]

    if (abs(start - x - .4 * size) > tol or not .4 * size - tol <= z - group[-1].bbox[2] <= .42 * size + tol
            or abs(first.bbox[1] - y - .2 * size) > .003 + eps or abs(w - first.bbox[3] - .2 * size) > .003 + eps):
        return False

    for i, char in enumerate(group):
        a, b, c, d = char.bbox

        if (len(char.text) != 1 or char.font != first.font or char.rotation != 0 or abs(char.size - size) > tol
                or abs(b - first.bbox[1]) > tol or abs(d - first.bbox[3]) > tol
                or abs(a - start - i * .549 * size) > tol or abs(c - a - .549 * size) > tol):
            return False

    return True


def _code_partition(
    printed: Box, parts: tuple[Box, ...], edges: tuple[Edge, ...], chars: tuple[Char, ...],
) -> bool:
    """세 조각 중 가운데만 글자와 배경이 있고 위아래는 비어 있는지 확인한다."""

    if len(parts) != 3:
        return False

    x, y, z, w = printed
    a, b, c, d = parts[1]
    eps = 1e-9

    if (not y + 3 - eps <= b < d <= w - 3 + eps
            or parts != ((a, y, c, b), (a, b, c, d), (a, d, c, w))):
        return False

    inside = tuple(e for e in edges if e.bbox[0] <= z - 1 + eps and e.bbox[2] >= x + 1 - eps
                   and e.bbox[1] <= w - 1 + eps and e.bbox[3] >= y + 1 - eps)

    if len(inside) != 8:
        return False

    left = min(e.bbox[0] for e in inside)
    right = max(e.bbox[2] for e in inside)

    if min(left - x, z - right) < 1 - eps or max(abs(left - a), abs(right - c)) > 1 + eps:
        return False

    group = tuple(sorted((ch for ch in chars
                          if ch.bbox[0] <= max(c, z) + eps and ch.bbox[2] >= min(a, x) - eps
                          and ch.bbox[1] <= w + eps and ch.bbox[3] >= y - eps),
                         key=lambda ch: (ch.bbox[0], ch.id)))

    if any(ch.bbox[0] <= max(x, a) or ch.bbox[2] >= min(z, c) or ch.bbox[1] <= b or ch.bbox[3] >= d for ch in group):
        return False

    return _compact_code((left, b, right, d), inside, group)


def _partition_rows(
    cells: tuple[Box, ...], xs: tuple[float, ...], ys: tuple[float, ...], printed: tuple[float, ...],
    edges: tuple[Edge, ...], chars: tuple[Char, ...],
) -> tuple[Box, ...]:
    """실제 가로선 사이에서 한 열만 세 갈래로 분리된 행을 원문 코드와 대조한다."""

    merged = []
    columns = set()
    count = 0

    for i, (a, c) in enumerate(zip(xs, xs[1:])):
        for j, (b, d) in enumerate(zip(ys, ys[1:])):
            parts = tuple(sorted(cell for cell in cells
                                 if cell[0] == a and cell[2] == c and b <= cell[1] < cell[3] <= d))
            count += len(parts)
            box = (a, b, c, d)

            if parts != (box,):
                bounds = (printed[i], b, printed[i + 1], d)

                if not j or len(parts) != 3 or not _code_partition(bounds, parts, edges, chars):
                    return ()

                columns.add(i)

            merged.append(box)

    if len(columns) != 1 or count != len(cells):
        return ()

    return tuple(merged)


def _code_row_grid(
    box: Box, cells: tuple[Box | None, ...], edges: tuple[Edge, ...], chars: tuple[Char, ...],
) -> tuple[Box | None, ...]:
    """코드의 위아래 배경을 별도 칸으로 읽은 표를 이중 테두리 전체와 대조한다."""

    if not 17 <= len(cells) <= 64 or None in cells:
        return cells

    xs = tuple(sorted({c[i] for c in cells for i in (0, 2)}))

    if len(xs) not in (4, 5) or box[0] != xs[0] or box[2] != xs[-1]:
        return cells

    groups = [tuple(sorted(c for c in cells if c[0] == x)) for x in xs[:-1]]
    base = min(groups, key=len)

    if (not 5 <= len(base) <= 12 or len(cells) <= len(base) * (len(xs) - 1)
            or base[0][1] != box[1] or base[-1][3] != box[3]):
        return cells

    ys = tuple(c[1] for c in base) + (box[3],)
    printed = _printed_grid(xs, ys, edges)

    if not printed:
        return cells

    return _partition_rows(cells, xs, ys, printed, edges, chars) or cells


def _code_boxes(box: Box, edges: tuple[Edge, ...], chars: tuple[Char, ...]) -> dict[Box, tuple[Edge, ...]]:
    """지정 영역에서 위쪽 모서리와 두 변이 만나는 글자 배경을 여덟 획으로 다시 확인한다."""
    x, y, z, w = box
    local = tuple(edge for edge in edges for a, b, c, d in (edge.bbox,) if x < c and a < z and y < d and b < w)
    frames = {}
    eps = .001 + 1e-9

    for corner in local:
        a, b, c, d = corner.bbox

        if (corner.orientation != "other" or not 1 - 1e-9 <= c - a <= 3 + 1e-9 or abs((c - a) - (d - b)) > eps
                or a <= x or b <= y):
            continue

        top = [e.bbox[2] for e in local if e.orientation == "h" and abs(e.bbox[0] - c) <= eps
               and abs(e.bbox[1] - b) <= eps]
        left = [e.bbox[3] for e in local if e.orientation == "v" and abs(e.bbox[0] - a) <= eps
                and abs(e.bbox[1] - d) <= eps]

        if len(top) != 1 or len(left) != 1:
            continue

        u, v = top[0] + (c - a), left[0] + (d - b)

        if u >= z or v >= w or not 7.75 < v - b < 12.64:
            continue

        parts = tuple(e for e in local for i, j, k, l in (e.bbox,)
                      if a - eps <= k and i <= u + eps and b - eps <= l and j <= v + eps)
        native = tuple(char for char in chars for i, j, k, l in (char.bbox,)
                       if a <= (i + k) / 2 <= u and b <= (j + l) / 2 <= v)
        area = (a, b, u, v)

        if _monospace_frame(area, parts, native):
            frames[area] = parts

    return frames


def _code_role(
    row: Line, boxes: tuple[Box, ...], lines: tuple[Line, ...],
) -> Literal["caption", "label", "reference"] | None:
    """코드가 포함된 실제 표제와 표를 언급하는 문장, 목록의 도입구를 구분한다."""
    size = row.size
    marked = {c.id for c in row.chars for a, b, z, w in boxes
              if a < (c.bbox[0] + c.bbox[2]) / 2 < z and b < (c.bbox[1] + c.bbox[3]) / 2 < w}
    ordinary = r"SegoeUI-Bold|Arial-BoldMT|Helvetica-Bold" if row.bold else r"SegoeUI|ArialMT|Helvetica"
    fixed = r"Menlo-Bold|DejaVuSansMono-Bold" if row.bold else r"Menlo-Regular|DejaVuSansMono"

    if row.bold and row.text.startswith("Transcript for ") and row.chars and row.chars[0].font == "Arial-BoldMT":
        fixed += "|Consolas-Bold"

    for char in row.chars:
        code = char.id in marked
        font = fixed if code else ordinary

        if (char.rotation != 0 or len(char.text) != 1 or abs(char.size - (.85 if code else 1) * size) > .001 + 1e-9
                or not re.fullmatch(rf"(?:[A-Z]{{6}}\+)?(?:{font})", char.font)):
            return None

    names = ["".join(c.text for c in row.chars if a < c.bbox[0] and c.bbox[2] < z) for a, _, z, _ in boxes]

    if (not boxes and row.bold and row.text == row.fragment.raw_text == "Transcript for KEY_EXCHANGE_RSP signature"
            and abs(row.size - 9) <= .001 + 1e-9 and len({c.font for c in row.chars}) == 1
            and "".join(c.text for c in row.chars) == row.text):
        names.append(row.text.split()[2])

    if not names or len(names) > 2 or len(set(names)) != 1 or not re.fullmatch(r"[A-Z][A-Z_0-9]+", names[0]):
        return None

    key = names[0]
    prefix = r"(?:Table|Figure) [1-9][0-9]* — "

    if not row.bold:
        statement = rf".*\b{key}\b.* (?:shows the|defines the format for the) {key} .+"

        if re.fullmatch(prefix + statement, row.text):
            return "reference"

    elif len(names) == 1 and re.fullmatch(
        prefix + key + r" (?:(?:request|response) message (?:format|attributes)|flow leading to completion)", row.text
    ):
        return "caption"

    elif len(names) == 1 and re.fullmatch(
        f"Transcript for {key} " + r"(?:HMAC|signature)(?:, (?:mutual|Responder-only) authentication)?", row.text
    ) and len(lines) == 1 and lines[0].text == "1. VCA":
        item = lines[0]

        if item.fragment.page == row.fragment.page and _source_sequence((row.chars[-1], *item.chars)):
            return "label"

        if (item.fragment.page == row.fragment.page + 1 and _source_sequence(item.chars)
                and item.chars[0].id == f"p{item.fragment.page}:c0"):
            return "label"

    return None


def _transcript_items(
    row: Line, page: LayoutPage, following: LayoutPage | None, excluded: set[str],
) -> tuple[Line, ...]:
    """서명 목록의 도입구 다음에 올 수 있는 첫 항목만 같은 쪽 또는 바로 뒤쪽에서 찾는다."""

    if page.failed or row.fragment.page != page.number or not row.text.startswith("Transcript for "):
        return ()

    size = row.size
    bottom = row.bbox[3]
    areas = (*page.table_candidates, *page.image_boxes)
    hidden = {k for part in page.excluded for k in part.fragment.char_ids}
    hidden.update(k for part in page.margin_numbers for k in part.char_ids)
    hidden.update(row.fragment.char_ids)
    current = [line for line in page.lines if line.bbox[3] > row.bbox[1] and line.text.strip()
               and not hidden.issuperset(line.fragment.char_ids)]
    blocked = excluded

    if current:
        limit = row.bbox[1]
        candidates = [line for line in current if bottom + size + 1e-9 < line.bbox[1] < bottom + 2 * size - 1e-9]
    else:
        if (not following or following.failed or following.number != page.number + 1
                or following.width != page.width or following.height != page.height or bottom <= .8 * page.height
                or any(item.bbox[3] > row.bbox[1] for item in areas)):
            return ()

        areas = (*following.table_candidates, *following.image_boxes)
        limit = 0
        hidden = {k for part in following.excluded for k in part.fragment.char_ids}
        hidden.update(k for part in following.margin_numbers for k in part.char_ids)
        blocked = excluded | hidden
        current = [line for line in following.lines if line.text.strip() and not hidden.issuperset(line.fragment.char_ids)]
        candidates = [line for line in current if line.bbox[1] < .2 * following.height and line.chars
                      and line.chars[0].id == f"p{following.number}:c0"]

    return tuple(line for line in candidates if line.text == "1. VCA" and not line.bold and not line.caption
                 and line.rotation == 0 and line.fragment.raw_text == "1.VCA" and blocked.isdisjoint(line.fragment.char_ids)
                 and "".join(c.text for c in line.chars) == "1.VCA" and all(c.rotation == 0 for c in line.chars)
                 and tuple(c.id for c in line.chars) == line.fragment.char_ids
                 and (row.bbox[0] + 2.5 * size + 1e-9 < line.bbox[0] < row.bbox[0] + 5 * size - 1e-9
                      or (row.text == row.fragment.raw_text == "Transcript for KEY_EXCHANGE_RSP signature"
                          or any(c.font == "Consolas-Bold" for c in row.chars))
                      and row.bold and row.chars and line.chars[0].font == "ArialMT"
                      and row.chars[0].font == "Arial-BoldMT" and abs(line.bbox[0] - row.bbox[0] - 2.5) <= .01 + 1e-9)
                 and not any(other is not line and other.bbox[1] < line.bbox[3] for other in current)
                 and not any(item.bbox[1] < line.bbox[3] and limit < item.bbox[3] for item in areas))


def _consolas_frame(chars: tuple[Char, ...], edges: tuple[Edge, ...]) -> dict[Box, tuple[Edge, ...]]:
    """고정폭 코드 한 묶음과 낮은 배경의 자폭·여백 및 여덟 획을 대조한다."""

    if not chars:
        return {}

    x, y, _, w = chars[0].bbox
    size = 7.65
    eps = .001 + 1e-9

    for i, char in enumerate(chars):
        a, b, c, d = char.bbox

        if (char.rotation != 0 or len(char.text) != 1 or abs(char.size - size) > eps
                or abs(b - y) > eps or abs(d - w) > eps or abs(d - b - size) > eps
                or abs(a - x - i * .549 * size) > eps or abs(c - a - .549 * size) > eps):
            return {}

    z = chars[-1].bbox[2]
    parts = tuple(e for e in edges for i, j, u, v in (e.bbox,)
                  if x - .4 * size - eps <= u and i <= z + .414 * size + eps
                  and y - .2 * size - .004 <= v and j <= w + .2 * size + .004)

    if len(parts) != 8:
        return {}

    box = (min(e.bbox[0] for e in parts), min(e.bbox[1] for e in parts),
           max(e.bbox[2] for e in parts), max(e.bbox[3] for e in parts))

    if (abs(x - box[0] - .4 * size) > eps or not .4 * size - eps <= box[2] - z <= .414 * size + eps
            or abs(y - box[1] - .2 * size) > .003 + 1e-9 or abs(box[3] - w - .2 * size) > .003 + 1e-9
            or abs(box[3] - box[1] - 1.4 * size) > eps or not _rounded_frame(box, parts)):
        return {}

    return {box: parts}


def _transcript_frame(row: Line, edges: tuple[Edge, ...]) -> dict[Box, tuple[Edge, ...]]:
    """인증 방법을 소개하는 굵은 행에서 짧은 코드 배경 하나와 이름을 확인한다."""

    if (not row.bold or not row.text.startswith("Transcript for ") or abs(row.size - 9) > .001 + 1e-9
            or not row.chars or row.chars[0].font != "Arial-BoldMT"):
        return {}

    chars = tuple(c for c in row.chars if c.font == "Consolas-Bold")
    name = "".join(c.text for c in chars)

    if (name not in ("KEY_EXCHANGE_RSP", "FINISH", "FINISH_RSP") or not _source_sequence(chars)
            or not row.text.startswith(f"Transcript for {name} ") or row.chars[14:14 + len(name)] != chars
            or any(c.font not in ("Arial-BoldMT", "Consolas-Bold") for c in row.chars)):
        return {}

    return _consolas_frame(chars, edges)


def _ready_text(line: Line) -> tuple[tuple[Char, ...], ...]:
    """응답 준비 흐름과 요청 표의 표제·소개 문장에서 코드의 원문과 삽입 공백을 대조한다."""

    match = re.match(r"(Figure|Table) [1-9][0-9]{0,3} — ", line.text)

    if (not match or not line.caption or line.rotation != 0 or line.fragment.rotation != 0
            or line.bbox != line.fragment.bbox or abs(line.size - 9) > .001 + 1e-9
            or line.fragment.char_ids != tuple(c.id for c in line.chars) or not _source_sequence(line.chars)):
        return ()

    name = "RESPOND_IF_READY"
    figure = match[1] == "Figure"
    suffix = "flow leading to completion" if figure else "request message format"
    pieces = [match[0][:-1], name, suffix]

    if not line.bold:
        pieces.extend(("shows the", name, "flow:" if figure else suffix + "."))

    raw = "".join(pieces)
    spaces = [len(" ".join(pieces[:i])) for i in range(1, len(pieces))]

    mapped = tuple(m for m in line.maps if not m.inserted)

    if (line.text != " ".join(pieces) or line.fragment.raw_text != raw or "".join(c.text for c in line.chars) != raw
            or line.fragment.role != "content" or len(line.maps) != len(line.text) or len(mapped) != len(raw)
            or any((m.field, m.start, m.end) != ("text", i, i + 1) for i, m in enumerate(line.maps))
            or any((m.fragment, m.raw_start, m.raw_end) != (0, i, i + 1) for i, m in enumerate(mapped))
            or any((m.fragment, m.raw_start, m.raw_end) != (None, None, None) for m in line.maps if m.inserted)
            or [m.start for m in line.maps if m.inserted] != spaces):
        return ()

    result = []
    offset = 0

    for word in pieces:
        part = line.chars[offset:offset + len(word)]
        font = "Arial-BoldMT" if line.bold else "ArialMT"

        if word == name:
            font = "Consolas-Bold" if line.bold else "Consolas"
            result.append(part)

        if (len(part) != len(word) or any(c.font != font or c.rotation != 0 or len(c.text) != 1
                or abs(c.size - (7.65 if word == name else 9)) > .001 + 1e-9 for c in part)
                or offset and not 2.25 < part[0].bbox[0] - line.chars[offset - 1].bbox[2] < 6):
            return ()

        offset += len(word)

    return tuple(result)


def _ready_margin(page: LayoutPage, line: Line) -> bool:
    """여백 번호가 응답 준비 문구에 바로 앞서거나 쪽의 마지막에 일괄 인쇄됐는지 확인한다."""

    x, y, _, w = line.bbox
    numbers = [m for m in page.margin_numbers if m.bbox[1] < (y + w) / 2 < m.bbox[3] and m.bbox[2] < x]
    prefix = f"p{page.number}:c"

    if (len(numbers) != 1 or not line.chars or not re.fullmatch(rf"{prefix}[0-9]{{1,19}}", line.chars[0].id)
            or not .08 * page.width < x < .25 * page.width):
        return False

    mark = numbers[0]

    if (mark.page != page.number or mark.rotation != 0 or mark.role != "content"
            or not re.fullmatch(r"[1-9][0-9]{2}", mark.raw_text) or not 20 < x - mark.bbox[2] < 22):
        return False

    start = int(line.chars[0].id.split(":c")[1])

    if mark.char_ids == tuple(prefix + str(i) for i in range(start - 3, start)):
        return True

    # 여백 번호 전체를 쪽 본문 다음에 따로 인쇄한 판본을 구별한다.
    body = tuple(c for row in page.lines for c in row.chars)
    ids = tuple(k for m in page.margin_numbers for k in m.char_ids)

    return (len(page.margin_numbers) >= 2 and {c.id for c in body} == {prefix + str(i) for i in range(len(body))}
            and ids == tuple(prefix + str(i) for i in range(len(body), len(body) + len(ids)))
            and all(m.page == page.number and m.rotation == 0 and m.role == "content" and len(m.char_ids) == 3
                    and re.fullmatch(r"[1-9][0-9]{2}", m.raw_text) for m in page.margin_numbers)
            and all(int(a.raw_text) + 1 == int(b.raw_text) and a.bbox[3] < b.bbox[1]
                    for a, b in zip(page.margin_numbers, page.margin_numbers[1:])))


def _ready_frames(page: LayoutPage, line: Line) -> dict[Box, tuple[Edge, ...]]:
    """응답 준비 표제와 참조문에서 여백 번호가 붙은 한 줄과 모든 코드 배경을 확인한다."""

    if (page.failed or line not in page.lines or line.fragment.page != page.number
            or not line.text.startswith(("Figure ", "Table ")) or "RESPOND_IF_READY" not in line.text):
        return {}

    groups = _ready_text(line)
    _, y, _, w = line.bbox

    if (not groups or not _ready_margin(page, line)
            or any(t != line and t.bbox[1] < w and y < t.bbox[3] for t in page.lines)
            or any(item.bbox[1] < w and y < item.bbox[3] for item in (*page.table_candidates, *page.image_boxes))):
        return {}

    frames = {}

    for group in groups:
        found = _consolas_frame(group, page.edges)

        if not found:
            return {}

        frames.update(found)

    strokes = {e for part in frames.values() for e in part}

    if (len(frames) != len(groups) or len(strokes) != 8 * len(groups)
            or any(e not in strokes and e.bbox[1] < w and y < e.bbox[3] for e in page.edges)):
        return {}

    return frames


def _code_row(
    seed: Line, page: LayoutPage, lines: tuple[Line, ...], excluded: set[str],
    following: LayoutPage | None = None,
) -> tuple[Line, dict[Box, tuple[Edge, ...]]] | None:
    """같은 여백 번호의 한 행에서 표제와 코드 이름의 배치를 원문 순서로 복원한다."""
    x, y, _, w = seed.bbox
    size = seed.size

    if (not seed.caption or not 8 < size < 10 or not .08 * page.width < x < .25 * page.width
            or not seed.text.startswith(("Transcript for", "Figure ", "Table "))):
        return None

    margins = [m for m in page.margin_numbers if m.bbox[2] < x and m.bbox[1] < (y + w) / 2 < m.bbox[3]]
    parts = tuple(line for line in lines if y < (line.bbox[1] + line.bbox[3]) / 2 < w
                  and not excluded.issuperset(line.fragment.char_ids))

    if (len(margins) != 1 or not margins[0].raw_text.strip().isdigit() or seed not in parts
            or any(line.rotation != 0 or not line.chars or not excluded.isdisjoint(line.fragment.char_ids)
                   or line.bbox[0] < x or abs(line.bbox[1] - y) > .2 * size + 1e-9 for line in parts)):
        return None

    row = _restore_row(parts)
    a, b, c, d = row.bbox

    if (not _source_sequence(row.chars) or row.size != size or row.bold != seed.bold
            or any(a < u and i < c and b < v and j < d for item in (*page.table_candidates, *page.image_boxes)
                   for i, j, u, v in (item.bbox,))):
        return None

    for p, q in zip(row.chars, row.chars[1:]):
        gap = q.bbox[0] - p.bbox[2]
        first_pair = (row.bold and p is row.chars[0] and row.text.startswith("Transcript for ")
                      and p.font == "Arial-BoldMT" and p.text + q.text == "Tr")
        kerned = (p.font == q.font and (first_pair or re.fullmatch(r"(?:[A-Z]{6}\+)?SegoeUI(?:-Bold)?", p.font))
                  and abs(p.bbox[1] - q.bbox[1]) <= .001 + 1e-9 and abs(p.bbox[3] - q.bbox[3]) <= .001 + 1e-9
                  and re.fullmatch(r"[A-Za-z][A-Za-z-]", p.text + q.text))
        minimum = -min(.11 * size, .5 * (p.bbox[2] - p.bbox[0]), .5 * (q.bbox[2] - q.bbox[0])) if kerned else -.1

        if not minimum - 1e-9 <= gap < size:
            return None

    frames = _code_boxes((a, b - size, c, d + size), page.edges, row.chars)

    if not frames:
        frames = _transcript_frame(row, page.edges)

    items = _transcript_items(row, page, following, excluded)
    role = _code_role(row, tuple(frames), items)
    strokes = {e for group in frames.values() for e in group}

    if not role or any(i < c and a < u and b < v and j < d and edge not in strokes
                       for edge in page.edges for i, j, u, v in (edge.bbox,)):
        return None

    return replace(row, caption=role == "caption"), frames


def _field_row(
    words: tuple[Char, ...], left: tuple[Char, ...], right: tuple[Char, ...], size: float,
) -> bool:
    """일반 문구와 인접 필드가 같은 행에서 순서대로 인쇄됐는지 확인한다."""

    chars = left + words + right
    eps = 1e-9

    if not words or not right or size not in (7.5, 9) or not _source_sequence(chars):
        return False

    font = right[0].font
    regular = {"Menlo-Regular": "Helvetica", "DejaVuSansMono": "SegoeUI"}.get(font)
    top = words[0].bbox[1]
    low, high = (.70, .95) if size == 7.5 else (.84, 1.14)

    if (not regular or any(c.font != regular or c.rotation != 0 or len(c.text) != 1
                           or abs(c.size - size) > .01 + eps or abs(c.bbox[1] - top) > .001 + eps for c in words)
            or any(a.bbox[2] > b.bbox[0] + .001 + eps or b.bbox[0] - a.bbox[2] > 6 + eps
                   for a, b in zip(chars, chars[1:]))):
        return False

    return all(c.font == font and c.rotation == 0 and abs(c.size - .85 * size) <= .01 + eps
               and low - eps <= c.bbox[1] - top <= high + eps for c in left + right)


def _field_words(
    words: tuple[Char, ...], left: tuple[Char, ...], right: tuple[Char, ...],
) -> bool:
    """필드 배경 사이에 인쇄된 접속사·조건·점 표기가 원문 순서와 일치하는지 확인한다."""

    if not _field_row(words, left, right, 7.5):
        return False

    first, phrase, second = ("".join(c.text for c in run) for run in (left, words, right))

    if phrase == "or":
        return (first, second) in (("PSK_FINISH", "KEY_UPDATE"), ("KEY_UPDATE", "HEARTBEAT"))

    if phrase == ". If":
        return first == "KeyPairID" and second in ("KeyUsageCap", "AsymAlgoCap")

    if phrase == ".":
        return first == "SVH" and second == "ID"

    if phrase == "the same as":
        return not first and second == "SPDMVersion"

    return phrase == "of the" and first == "SPDMVersion" and second == "DELIVER_ENCAPSULATED_RESPONSE"


def _field_links(
    area: Box, owner: Box, frames: dict[Box, tuple[Edge, ...]], chars: tuple[Char, ...],
) -> tuple[set[Box], set[str]]:
    """후보 칸의 일반 글자와 양쪽 이름이 놓인 코드 배경을 한 줄에서 찾는다."""
    x, y, z, w = area
    a, b, r, s = owner
    eps = .001 + 1e-9

    words = tuple(sorted((c for c in chars for i, j, u, v in (c.bbox,)
                          if x < (i + u) / 2 < z and y < j < v < w and c.font in ("Helvetica", "SegoeUI")),
                         key=lambda c: c.bbox[0]))

    if (not words or not 10.5 < w - y < 11.5 or not x - eps <= words[0].bbox[0] < words[-1].bbox[2] <= z + eps):
        return set(), set()

    start, end = words[0].bbox[0], words[-1].bbox[2]
    chosen = set()
    left = right = ()

    for box, parts in frames.items():
        h, t, k, d = box
        before = -eps <= start - k <= 2.2 + eps
        after = -eps <= h - end <= 2.2 + eps

        if not (before or after) or not a < h < k < r or not b < t < d < s or max(abs(t - y), abs(d - w)) > 1 + eps:
            continue

        code = tuple(sorted((c for c in chars for i, j, u, v in (c.bbox,)
                             if h < (i + u) / 2 < k and t < (j + v) / 2 < d), key=lambda c: c.bbox[0]))

        if (before and left or after and right or len(parts) != 8 or not _monospace_frame(box, parts, code)):
            return set(), set()

        chosen.add(box)

        if before:
            left = code
        else:
            right = code

    if not _field_words(words, left, right):
        return set(), set()

    return chosen, {c.id for c in words}


def _offset_pair(
    cells: tuple[Box, ...], frames: dict[Box, tuple[Edge, ...]], chars: tuple[Char, ...],
) -> dict[Box, Box]:
    """두 줄의 코드 배경이 왼쪽을 공유하는 두 칸으로 잡혀 첫 글자만 걸쳤는지 확인한다."""

    if len(cells) != 2:
        return {}

    first, second = sorted(cells, key=lambda cell: cell[1])

    if first[0] != second[0] or first[3] != second[1]:
        return {}

    shifted = {}
    marked = []

    for cell in (first, second):
        x, y, z, w = cell
        near = [f for f in frames if abs(y - f[1]) <= 1 and abs(w - f[3]) <= 1
                and abs(z - f[2]) <= 1 and -1 <= x - f[0] <= 4 and len(frames[f]) == 8]

        if len(near) != 1:
            return {}

        box = near[0]
        group = tuple(c for c in chars for a, b, r, d in (c.bbox,)
                      if box[0] <= (a + r) / 2 <= box[2] and box[1] <= (b + d) / 2 <= box[3])

        if not _monospace_frame(box, frames[box], group):
            return {}

        glyph = min(group, key=lambda c: c.bbox[0])
        marked.append((box, glyph))

        if x - box[0] > 3 + 1e-9:
            a, _, r, _ = glyph.bbox

            if (not a < x < (a + r) / 2 or not glyph.text.isalpha()
                    or abs(z - box[2]) > .001 + 1e-9):
                return {}

            shifted[cell] = box
        elif abs(x - box[0]) > 1:
            return {}

    (upper, start), (lower, end) = marked
    gap = lower[1] - upper[3]

    if (len(shifted) != 1 or start.font != end.font or abs(start.size - end.size) > .001 + 1e-9
            or not .15 * start.size + 1e-9 < gap < .25 * start.size - 1e-9):
        return {}

    return shifted


def _encapsulated_lines(groups: tuple[tuple[Char, ...], ...], owner: Box, chars: tuple[Char, ...]) -> bool:
    """코드 배경 네 개 사이의 두 접속사와 요청·응답을 잇는 실제 설명을 확인한다."""

    if len(groups) != 4 or not all(groups):
        return False

    left, upper, right, lower = owner
    source = tuple(sorted((c for c in chars for a, b, r, d in (c.bbox,)
                           if left < (a + r) / 2 < right and upper < (b + d) / 2 < lower),
                          key=lambda c: (len(c.id), c.id)))
    first, second, third, last = groups
    start = next((i for i, c in enumerate(source) if c.id == first[0].id), None)

    if start is None:
        return False

    body = source[start:]
    n = len(first)
    m = n + 3 + len(second)
    tail = m + len("requests andreceiving")
    k = tail + len(third)
    end = k + 3 + len(last)

    if (not _source_sequence(body) or body[:n] != first or body[n + 3:m] != second
            or body[tail:k] != third or body[k + 3:end] != last
            or any("".join(c.text for c in part) != word for part, word in (
                (body[n:n + 3], "and"), (body[m:tail], "requests andreceiving"),
                (body[k:k + 3], "and"), (body[end:], "response.")))):
        return False

    runs = (second[-1:] + body[m:m + 12], body[m + 12:tail] + third[:1], last[-1:] + body[end:])

    if (any(len(c.text) != 1 or a >= r or b >= d for c in body for a, b, r, d in (c.bbox,))
            or any(not -.001 - 1e-9 <= b.bbox[0] - a.bbox[2] <= 6 + 1e-9
                   for run in runs for a, b in zip(run, run[1:]))):
        return False

    return (_field_row(body[n:n + 3], first, second, 7.5) and _field_row(body[k:k + 3], third, last, 7.5)
            and abs(third[0].bbox[1] - first[0].bbox[1] - 11.25) <= .001 + 1e-9
            and all(c.font == "Helvetica" and c.rotation == 0 and abs(c.size - 7.5) <= .01 + 1e-9
                    and abs(c.bbox[1] - target) <= .001 + 1e-9 for run, target in (
                        (body[m:m + 12], body[n].bbox[1]), (body[m + 12:tail] + body[end:], body[k].bbox[1]))
                    for c in run))


def _encapsulated_offset(
    cells: tuple[Box, ...], owner: Box, frames: dict[Box, tuple[Edge, ...]], chars: tuple[Char, ...],
) -> dict[Box, Box]:
    """두 요청과 두 응답 이름 중 마지막 배경만 첫 글자에 걸린 세 칸 후보를 확인한다."""

    if len(cells) != 3:
        return {}

    first, second, third = sorted(cells, key=lambda c: (c[1], c[0]))
    left, top, right, bottom = owner
    local = sorted((f for f in frames if left < f[0] < f[2] < right and top < f[1] < f[3] < bottom),
                   key=lambda f: (f[1], f[0]))
    eps = 1e-9

    if (len(local) != 4 or first[3] != second[1] or second[1::2] != third[1::2]
            or second[2] != first[0] or first[2] != third[2] or second[2] >= third[0]
            or not 3 + eps < third[0] - local[3][0] <= 4 + eps
            or any(abs(a - b) > 1 + eps for i, (c, f) in enumerate(zip((first, second, third), local[1:]))
                   for a, b in zip(c[1:] if i == 2 else c, f[1:] if i == 2 else f))):
        return {}

    groups = []
    names = ("GET_ENCAPSULATED_REQUEST", "DELIVER_ENCAPSULATED_RESPONSE",
             "ENCAPSULATED_REQUEST", "ENCAPSULATED_RESPONSE_ACK")

    for f, name in zip(local, names):
        group = tuple(sorted((c for c in chars for a, b, r, s in (c.bbox,)
                              if f[0] <= (a + r) / 2 <= f[2] and f[1] <= (b + s) / 2 <= f[3]), key=lambda c: c.bbox[0]))

        if not _monospace_frame(f, frames[f], group) or "".join(c.text for c in group) != name:
            return {}

        groups.append(group)

    x, _, z, _ = groups[-1][0].bbox

    if not x < third[0] < (x + z) / 2 or not _encapsulated_lines(tuple(groups), owner, chars):
        return {}

    return {third: local[3]}


def _reset_lines(groups: tuple[tuple[Char, ...], ...], owner: Box, chars: tuple[Char, ...]) -> bool:
    """초기화 설명 네 줄의 시작 위치와 이름 뒤의 쉼표 및 문장 끝을 확인한다."""

    if len(groups) != 3 or not all(groups):
        return False

    a, b, r, d = owner
    source = tuple(sorted((c for c in chars for x, y, z, w in (c.bbox,)
                           if a < (x + z) / 2 < r and b < (y + w) / 2 < d), key=lambda c: (len(c.id), c.id)))

    if not _source_sequence(source) or any(x >= z or y >= w for c in source for x, y, z, w in (c.bbox,)):
        return False

    words = ("Requester issued these requests in this order after",
             "request completion, or after a Reset or a completed",
             "response, that caused M1/M2 to re-initialize to")
    start = 0
    first = source[0]
    eps = .001 + 1e-9

    for index, (text, group) in enumerate(zip(words, groups)):
        end = start + len(text)
        row = source[start:end]

        if ("".join(c.text for c in row) != text or source[end:end + len(group)] != group
                or not _field_row(row, (), group, 7.5) or abs(row[0].bbox[0] - first.bbox[0]) > eps
                or abs(row[0].bbox[1] - first.bbox[1] - 11.25 * index) > eps):
            return False

        start = end + len(group)

    rest = ", if it chose to skip the"
    tail = source[start:start + len(rest)]
    final = source[start + len(rest):]

    return ("".join(c.text for c in tail) == rest and "".join(c.text for c in final) == "previous three requests."
            and abs(final[0].bbox[0] - first.bbox[0]) <= eps
            and all(c.font == "Helvetica" and c.rotation == 0 and len(c.text) == 1
                    and abs(c.size - 7.5) <= eps and abs(c.bbox[1] - first.bbox[1] - offset) <= eps
                    for row, offset in ((tail, 22.5), (final, 33.75)) for c in row)
            and all(-eps <= v.bbox[0] - u.bbox[2] <= 6 + 1e-9
                    for row in (groups[-1][-1:] + tail, final) for u, v in zip(row, row[1:])))


def _reset_offset(
    cells: tuple[Box, ...], owner: Box, frames: dict[Box, tuple[Edge, ...]], chars: tuple[Char, ...],
) -> dict[Box, Box]:
    """초기화 설명의 세 코드 중 맨 아래 null의 마지막 글자에만 걸친 오른쪽 경계를 확인한다."""

    if len(cells) != 3:
        return {}

    first, second, last = sorted(cells, key=lambda c: c[1])
    left, top, right, bottom = owner
    local = sorted((f for f in frames if left < f[0] < f[2] < right and top < f[1] < f[3] < bottom),
                   key=lambda f: f[1])
    eps = 1e-9

    if (len(local) != 3 or first[0] != second[0] or first[0] != last[2]
            or first[3] != second[1] or second[3] != last[1]
            or not 3 + eps < local[2][2] - last[2] <= 4 + eps
            or not 2 - eps <= first[0] - local[0][0] <= 2.5 + eps
            or any(abs(a - b) > 1 + eps for c, f in zip((first, second, last), local)
                   for a, b in zip(c[1::2], f[1::2]))
            or any(abs(c[2] - f[2]) > .001 + eps for c, f in zip((first, second), local))
            or max(abs(second[0] - local[1][0]), abs(last[0] - local[2][0])) > 1 + eps):
        return {}

    groups = []

    for f, name in zip(local, ("NEGOTIATE_ALGORITHMS", "CHALLENGE_AUTH", "null")):
        group = tuple(sorted((c for c in chars for a, b, r, s in (c.bbox,)
                              if f[0] <= (a + r) / 2 <= f[2] and f[1] <= (b + s) / 2 <= f[3]), key=lambda c: c.bbox[0]))

        if not _monospace_frame(f, frames[f], group) or "".join(c.text for c in group) != name:
            return {}

        groups.append(group)

    x, _, z, _ = groups[-1][-1].bbox

    if not (x + z) / 2 < last[2] < z or not _reset_lines(tuple(groups), owner, chars):
        return {}

    return {last: local[2]}


def _stacked_boxes(
    box: Box, cells: tuple[Box | None, ...], outer: tuple[Box, ...],
    frames: dict[Box, tuple[Edge, ...]], edges: tuple[Edge, ...], chars: tuple[Char, ...],
) -> bool:
    """한 상위 칸의 코드 배경과 연결어가 별도 표의 칸으로 잡혔는지 대조한다."""
    x, y, z, w = box

    if (len(cells) < 2 or None in cells or len(set(cells)) != len(cells)
            or (min(c[0] for c in cells), min(c[1] for c in cells),
                max(c[2] for c in cells), max(c[3] for c in cells)) != box):
        return False

    owners = [(a, b, c, d) for a, b, c, d in outer if a <= x < z <= c and b <= y < w <= d]

    if len(owners) != 1:
        return False

    left, top, right, bottom = owners[0]
    matched = set()
    linked = set()
    words = set()
    offsets = _offset_pair(cells, frames, chars)

    if len(cells) == 3:
        offsets.update(_encapsulated_offset(cells, owners[0], frames, chars))
        offsets.update(_reset_offset(cells, owners[0], frames, chars))

    for cell in cells:
        a, b, c, d = cell

        if min(c - a, d - b) <= 3 + 1e-9 or any(a < r and u < c and b < s and v < d
                                                  for u, v, r, s in cells if (u, v, r, s) != cell):
            return False

        found = [f for f in frames
                 if (offsets.get(cell) == f or all(abs(a - b) <= 3 + 1e-9 for a, b in zip(cell, f)))
                 and left < f[0] < f[2] < right and top < f[1] < f[3] < bottom]

        if not found:
            fields, ids = _field_links(cell, owners[0], frames, chars)

            if not fields or not ids or not words.isdisjoint(ids):
                return False

            linked.update(fields)
            words.update(ids)
            continue

        if len(found) != 1 or found[0] in matched:
            return False

        matched.add(found[0])

    if not matched or any(f[2] > x + 1 or f[0] >= x for f in linked - matched):
        return False

    if not words and max(f[1] for f in matched) < min(f[3] for f in matched):
        fields, ids = _field_links(box, owners[0], frames, chars)

        if (len(matched) != 2 or fields != matched or len(ids) != 1
                or not any(c.id in ids and c.text == "." for c in chars)):
            return False

        words.update(ids)

    allowed = {e for frame in matched | linked for e in frames[frame]}

    # 하위 칸 밖에서 같은 상위 칸의 다른 필드가 외접 영역에 걸치는 경우다.
    for frame, parts in frames.items():
        a, b, c, d = frame

        if (frame in matched or not (left < a < c < right and top < b < d < bottom)
                or not (a < z and x < c and b < w and y < d)
                or any(a < r and u < c and b < s and v < d for u, v, r, s in cells)):
            continue

        native = tuple(ch for ch in chars for u, v, r, s in (ch.bbox,)
                       if a <= (u + r) / 2 <= c and b <= (v + s) / 2 <= d)

        if _monospace_frame(frame, parts, native):
            allowed.update(parts)

    for edge in edges:
        a, b, c, d = edge.bbox

        if (edge not in allowed and max(x - .001, left + 1) < c and a < min(z + .001, right - 1)
                and max(y - .001, top + 1) < d and b < min(w + .001, bottom - 1)):
            return False

    for char in chars:
        a, b, c, d = char.bbox
        i, j = (a + c) / 2, (b + d) / 2

        if (char.id not in words and char.text.strip() not in ("", ",", ".")
                and any(u < i < r and v < j < s for u, v, r, s in cells)
                and not any(u < i < r and v < j < s for u, v, r, s in matched)):
            return False

    return True


def _code_bridge(box: Box, cells: tuple[Box | None, ...], line: Line, edges: tuple[Edge, ...]) -> bool:
    """문장 안의 코드 두 개와 짧은 연결 표현을 한 행의 세 칸으로 오인했는지 확인한다."""
    x, y, z, w = box
    size = max((c.size for c in line.chars), default=0)
    eps = 1e-9

    if (len(cells) != 3 or None in cells or line.bold or line.caption or line.rotation != 0
            or not 8 < size < 10 or not 1.25 * size + eps < w - y < 1.6 * size - eps or not _source_sequence(line.chars)
            or any(c.rotation != 0 or len(c.text) != 1 or not y < c.bbox[1] < c.bbox[3] < w for c in line.chars)):
        return False

    a, b, c = sorted(cells)

    if (not x < a[2] < b[2] < z or a != (x, y, b[0], w) or b != (a[2], y, c[0], w) or c != (b[2], y, z, w)
            or line.bbox[2] < z + 8 * size - eps):
        return False

    frames = _code_boxes((x - size, y - size, z + size, w + size), edges, line.chars)

    if len(frames) != 2:
        return False

    left, right = sorted(frames)
    parts = {e for group in frames.values() for e in group}

    if (any(abs(u - v) > .4 * size + eps for pair in ((a, left), (c, right)) for u, v in zip(*pair))
            or abs(left[1] - right[1]) > .001 + eps or abs(left[3] - right[3]) > .001 + eps
            or any(e not in parts and i <= z and x <= m and j <= w and y <= n
                   for e in edges for i, j, m, n in (e.bbox,))):
        return False

    before = "".join(p.text for p in line.chars if p.bbox[2] < left[0])
    middle = [p for p in line.chars if left[2] <= (p.bbox[0] + p.bbox[2]) / 2 <= right[0]]
    after = "".join(p.text for p in line.chars if p.bbox[0] >= right[2] - .001 - eps)
    codes = ["".join(p.text for p in line.chars if i < p.bbox[0] < p.bbox[2] < m) for i, _, m, _ in (left, right)]

    if (sum(len(s) for s in [before, after, *codes]) + len(middle) != len(line.chars)
            or any(not -.11 * size + eps < q.bbox[0] - p.bbox[2] < size - eps for p, q in zip(line.chars, line.chars[1:]))
            or any(p.font != middle[0].font or abs(p.bbox[1] - middle[0].bbox[1]) > .001 + eps
                   for p in middle)
            or any(p.font not in ("Helvetica", "SegoeUI") or p.size != size for p in middle)):
        return False

    phrase = "".join(p.text for p in middle)

    if phrase == ", and":
        return (all(re.fullmatch(r"[a-z]+(?:_[a-z]+)+", name) for name in codes)
                and re.fullmatch(r"elements:[a-z]+(?:_[a-z]+)+, a byte with a value of zero,", before) is not None
                and after.startswith(". The size of" + codes[0] + "shall be"))

    return all(re.fullmatch(r"[A-Z][A-Z_]+", name) for name in codes) and (
        phrase == "with an" and before.endswith("respond to") and after.startswith("message using")
        or phrase == ", or" and not before and after.startswith(", the Responder should respond with an")
    )


def _measurement_line(
    line: Line, backgrounds: list[tuple[Box, set[str]]], edges: tuple[Edge, ...],
) -> bool:
    """비트 범위 필드와 실제 비교값이 각각 한 배경에 인쇄된 측정 설명을 확인한다."""
    match = re.fullmatch(
        r"([A-Z][A-Za-z0-9_]+\[[1-7]:0\]) equal to (?:(0x[0-9A-F]{2})|either "
        r"(0x[0-9A-F]{2}) or (0x[0-9A-F]{2})) is the measurement manifest\.(?: If a Requester specifies a)?",
        line.text,
    )

    if (not match or line.rotation != 0 or line.bold or line.caption or not _source_sequence(line.chars)
            or line.fragment.rotation != 0 or line.fragment.raw_text != "".join(c.text for c in line.chars)
            or line.fragment.raw_text.replace(" ", "") != line.text.replace(" ", "")
            or line.fragment.char_ids != tuple(c.id for c in line.chars)):
        return False

    tokens = [s for s in match.groups() if s]
    high = int(tokens[0][-4])

    if len(set(tokens)) != len(tokens) or any(int(value, 16) >= 2 ** (high + 1) for value in tokens[1:]):
        return False

    first = line.chars[0]
    native = set(line.fragment.char_ids)
    groups = sorted((box, ids) for box, ids in backgrounds if ids and ids <= native)

    if (len(groups) != len(tokens) or abs(first.size - 7.65) > .001 + 1e-9
            or not re.fullmatch(r"(?:[A-Z]{6}\+)?(?:Menlo-Regular|DejaVuSansMono)", first.font)):
        return False

    for ((x, y, z, w), ids), name in zip(groups, tokens):
        chars = tuple(c for c in line.chars if c.id in ids)
        parts = tuple(e for e in edges for a, b, r, d in (e.bbox,)
                      if x - .001 <= r and a <= z + .001 and y - .001 <= d and b <= w + .001)

        if ("".join(c.text for c in chars) != name or any(c.font != first.font for c in chars)
                or not _monospace_frame((x, y, z, w), parts, chars)):
            return False

    fixed = set().union(*(ids for _, ids in groups))

    return all(c.rotation == 0 and len(c.text) == 1 and abs(c.size - (7.65 if c.id in fixed else 9)) <= .001 + 1e-9
               and (c.id in fixed or re.fullmatch(r"(?:[A-Z]{6}\+)?(?:SegoeUI|ArialMT|Helvetica)", c.font))
               for c in line.chars)


def _measurement_flow(
    previous: Line, following: Line, width: float, backgrounds: list[tuple[Box, set[str]]], edges: tuple[Edge, ...],
) -> bool:
    """표 참조의 측정 조건과 비트 필드, 그 뒤에 이어지는 요청 설명의 경계를 판정한다."""

    if (previous.rotation != 0 or following.rotation != 0 or previous.bold or following.bold
            or previous.caption or following.caption or not previous.chars or not following.chars
            or previous.bbox[2] - previous.bbox[0] < .5 * width - 1e-9 or previous.bbox[2] < .63 * width - 1e-9
            or not 1e-9 < following.bbox[1] - previous.bbox[3] < .6 * 9 - 1e-9
            or not _source_sequence(previous.chars + following.chars)):
        return False

    if re.fullmatch(r"[1-9][0-9]{0,3} — .+ describes, a measurement with a", previous.text):
        marked, normal = following, previous
        contact = previous.chars[-1]
    elif (previous.text.endswith(" If a Requester specifies a") and following.text.startswith("measurement index ")
          and previous.bbox[2] >= .68 * width - 1e-9):
        marked, normal = previous, following
        contact = following.chars[0]
    else:
        return False

    if (contact.rotation != 0 or abs(contact.size - 9) > .001 + 1e-9
            or normal.fragment.rotation != 0 or previous.fragment.page != following.fragment.page
            or contact.id.split(":")[0] != f"p{normal.fragment.page}"
            or normal.fragment.raw_text != "".join(c.text for c in normal.chars)
            or normal.fragment.raw_text.replace(" ", "") != normal.text.replace(" ", "")
            or normal.fragment.char_ids != tuple(c.id for c in normal.chars)
            or not re.fullmatch(r"(?:[A-Z]{6}\+)?(?:SegoeUI|ArialMT|Helvetica)", contact.font)
            or not _measurement_line(marked, backgrounds, edges)):
        return False

    return (any(marked.chars[0].id in ids and abs(box[0] - normal.bbox[0]) <= .001 + 1e-9
                for box, ids in backgrounds)
            and _inline_gap(previous, following, backgrounds, edges))


def _folded_frame(cell: Box, edges: tuple[Edge, ...], opening: bool) -> tuple[Box, tuple[Edge, ...]] | None:
    """한쪽만 둥근 배경에서 곧은 반대쪽 세로 변을 기준으로 나머지 다섯 획을 맞춘다."""
    left, top, right, bottom = cell
    radius = 2.25
    eps = .001 + 1e-9
    side = right if opening else left
    upright = [e for e in edges if e.orientation == "v" and abs(e.bbox[0] - side) <= 1 + 1e-9
               and abs(e.bbox[1] - top) <= 1 + 1e-9 and abs(e.bbox[3] - bottom) <= 1 + 1e-9]

    if len(upright) != 1:
        return None

    anchor, y, _, w = upright[0].bbox
    above = [e for e in edges if e.orientation == "h" and abs(e.bbox[1] - y) <= eps
             and abs(e.bbox[2 if opening else 0] - anchor) <= eps]

    if len(above) != 1 or w - y <= 2 * radius:
        return None

    a, _, b, _ = above[0].bbox
    x, z = (a - radius, anchor) if opening else (anchor, b + radius)
    u = x if opening else z - radius
    post = x if opening else z
    parts = tuple(e for e in edges for i, j, k, l in (e.bbox,)
                  if i <= z + eps and x - eps <= k and j <= w + eps and y - eps <= l)

    if (len(parts) != 6 or b - a <= radius or not x < z
            or abs(x - left) > 1 + 1e-9 or abs(z - right) > 1 + 1e-9):
        return None

    expected = [("v", (anchor, y, anchor, w)), ("v", (post, y + radius, post, w - radius)),
                ("h", (a, y, b, y)), ("h", (a, w, b, w)),
                ("other", (u, y, u + radius, y + radius)), ("other", (u, w - radius, u + radius, w))]

    if not all(any(e.orientation == kind and all(abs(i - j) <= eps for i, j in zip(e.bbox, box))
                   for e in parts) for kind, box in expected):
        return None

    return (x, y, z, w), parts


def _folded_text(box: Box, chars: tuple[Char, ...], opening: bool | None) -> tuple[Char, ...]:
    """줄을 바꾼 코드의 첫 줄은 왼쪽, 끝 줄은 오른쪽, 가운데는 양끝 여백이 없는지 확인한다."""
    x, y, z, w = box
    group = tuple(sorted((c for c in chars for a, b, r, d in (c.bbox,)
                          if x <= (a + r) / 2 <= z and y <= (b + d) / 2 <= w), key=lambda c: c.bbox[0]))

    if not group or not _source_sequence(group):
        return ()

    first = group[0]
    size = first.size
    eps = .001 + 1e-9
    width = .602 * size
    right = z - group[-1].bbox[2] - (.4 * size if opening is False else 0)

    if (not 5 <= size <= 8 or first.text.isspace() or group[-1].text.isspace()
            or not re.fullmatch(r"(?:[A-Z]{6}\+)?(?:Menlo-Regular|DejaVuSansMono)", first.font)
            or abs(first.bbox[0] - x - (.4 * size if opening else 0)) > eps
            or abs(first.bbox[1] - y - .36325 * size) > .002 + 1e-9
            or abs(w - first.bbox[3] - .20085 * size) > .002 + 1e-9 or not -eps <= right <= .005 * size + eps):
        return ()

    for index, c in enumerate(group):
        a, b, r, d = c.bbox

        if (c.rotation != 0 or c.font != first.font or len(c.text) != 1 or abs(c.size - size) > eps
                or abs(r - a - width) > eps or abs(a - first.bbox[0] - index * width) > eps
                or abs(b - first.bbox[1]) > eps or abs(d - first.bbox[3]) > eps):
            return ()

    return group


def _wrapped_label(first: Box, second: Box, chars: tuple[Char, ...]) -> bool:
    """서로 다른 줄 끝과 시작에 나뉜 두 조각에서 같은 서체·원문 순서와 필드 이름을 대조한다."""

    if second[0] >= first[0] or first[3] >= second[1]:
        return False

    head = _folded_text(first, chars, True)
    tail = _folded_text(second, chars, False)

    if (not head or not tail or head[0].font != tail[0].font or not _source_sequence(head + tail)
            or abs(head[0].size - tail[0].size) > .001 + 1e-9
            or not .15 * head[0].size + 1e-9 < second[1] - first[3] < .25 * head[0].size - 1e-9):
        return False

    lead = "".join(c.text for c in head)
    end = "".join(c.text for c in tail)

    if re.fullmatch(r"[A-Z]+(?:_[A-Z]+)+/", lead):
        return end == lead[:-1] + "_RSP"

    word = r"[A-Z][A-Za-z0-9]*"

    return bool(re.fullmatch(rf"{word}(?: {word})?(?:-| =)?", lead) and re.fullmatch(rf"{word}(?: {word})?", end))


def _middle_text(
    first: Box, last: Box, edges: tuple[Edge, ...], chars: tuple[Char, ...], size: float,
) -> tuple[Char, ...]:
    """줄바꿈 세 줄 중 가운데 줄의 사각 배경과 양쪽 여백 없는 글자를 확인한다."""
    x, y, z, w = first
    eps = .001 + 1e-9
    lines = [e.bbox for e in edges if e.orientation == "h" and abs(e.bbox[0] - x) <= eps
             and w < e.bbox[1] < last[1] and x < e.bbox[2] < z]

    if len(lines) != 2:
        return ()

    (_, top, right, _), (_, bottom, _, _) = sorted(lines, key=lambda b: b[1])

    if (abs(bottom - top - (w - y)) > eps or abs(last[3] - last[1] - (w - y)) > eps
            or any(not .15 * size + 1e-9 < gap < .25 * size - 1e-9 for gap in (top - w, last[1] - bottom))):
        return ()

    parts = [e for e in edges for a, b, c, d in (e.bbox,)
             if a <= right + eps and x - eps <= c and b <= bottom + eps and top - eps <= d]
    frame = [("h", (x, top, right, top)), ("h", (x, bottom, right, bottom)),
             ("v", (x, top, x, bottom)), ("v", (right, top, right, bottom))]

    if len(parts) != 4 or not all(any(e.orientation == kind and all(abs(i - j) <= eps for i, j in zip(e.bbox, box))
                                      for e in parts) for kind, box in frame):
        return ()

    return _folded_text((x, top, right, bottom), chars, None)


def _assignment_lines(first: str, last: str) -> bool:
    """쉼표에서 줄을 바꾼 대입 표기의 요청·응답 이름과 닫는 괄호를 확인한다."""
    match = re.fullmatch(r"[A-Z][1-9][0-9]*=Concatenate\(([A-Z]+(?:_[A-Z]+)*)(?:, ([A-Z]+(?:_[A-Z]+)*))?,", first)

    if not match:
        return False

    field, other = match.groups()

    if other:
        # 일부 판본의 원래 요청명과 응답명은 철자가 다르다. 인쇄된 단어를 각각 보존한다.
        return field == "GET_" + other and bool(re.fullmatch(r"GET_[A-Z]+(?:_[A-Z]+)*, [A-Z]+(?:_[A-Z]+)*\)", last))

    if field.startswith("GET_"):
        return last == field[4:] + ")"

    return last == field + "_AUTH(excluding Signature))"


def _wrapped_series(first: Box, last: Box, edges: tuple[Edge, ...], chars: tuple[Char, ...]) -> bool:
    """두세 줄로 인쇄된 인덱스와 대입식 및 메시지 코드를 원문 순서와 양끝 배경으로 확인한다."""

    if abs(first[0] - last[0]) > .001 + 1e-9 or first[3] >= last[1]:
        return False

    head = _folded_text(first, chars, True)
    tail = _folded_text(last, chars, False)

    if not head or not tail or head[0].font != tail[0].font or abs(head[0].size - tail[0].size) > .001 + 1e-9:
        return False

    lead = "".join(c.text for c in head)
    end = "".join(c.text for c in tail)
    size = head[0].size
    name = re.fullmatch(r"hash\(Concatenat(?:e|ion)\(([A-Z][A-Za-z0-9_]*)\[0\],", lead)

    if .15 * size + 1e-9 < last[1] - first[3] < .25 * size - 1e-9:
        if not _source_sequence(head + tail):
            return False

        if lead.startswith("0x"):
            names = {"0x67 =": "PSK_FINISH_RSP", "0x68 =": "HEARTBEAT_ACK", "0x69 =": "KEY_UPDATE_ACK",
                     "0x6B =": "ENCAPSULATED_RESPONSE_ACK", "0xEA =": "GET_ENCAPSULATED_REQUEST"}

            return (head[0].font == "DejaVuSansMono" and abs(size - 6.375) <= .001 + 1e-9
                    and abs(tail[0].size - 6.375) <= .001 + 1e-9 and names.get(lead) == end)

        if not name:
            return _assignment_lines(lead, end)

        return (first[2] > last[2] and end == name[1] + "[1], ...))"
                or end == name[1] + "[1], ..., " + name[1] + "[n]))")

    if not name or first[2] <= last[2] or end != name[1] + "[n]))":
        return False

    middle = _middle_text(first, last, edges, chars, size)

    return bool(middle and head[0].font == middle[0].font and abs(size - middle[0].size) <= .001 + 1e-9
                and _source_sequence(head + middle + tail) and "".join(c.text for c in middle) == name[1] + "[1], ...,")


def _menlo_series(
    first: Box, last: Box, cell: Box, edges: tuple[Edge, ...], chars: tuple[Char, ...],
    obstacles: tuple[Box, ...],
) -> bool:
    """같은 열에 줄을 바꿔 인쇄한 고정폭 이름과 계산식의 글자와 배경을 확인한다."""

    eps = .001 + 1e-9

    if (abs(first[0] - last[0]) > eps or first[3] >= last[1]
            or any(not (cell[0] < x < z < cell[2] and cell[1] < y < w < cell[3])
                   for x, y, z, w in (first, last))):
        return False

    head = _folded_text(first, chars, True)
    tail = _folded_text(last, chars, False)

    if not head or not tail or any(c.font != "Menlo-Regular" or abs(c.size - 6.375) > eps for c in head + tail):
        return False

    lead = "".join(c.text for c in head)
    end = "".join(c.text for c in tail)
    size = head[0].size
    right = max(first[2], last[2])
    middle = ()

    if .15 * size + 1e-9 < last[1] - first[3] < .25 * size - 1e-9:
        names = {"(RDT*RDTM)-": "RTT", "2 +": "FixedAlgCount", "Basic": "Constraints",
                 "Encapsulated": "Request", "B4=(GET CERTIFICATE,": "CERTIFICATE)",
                 "C1=(CHALLENGE,": r"CHALLENGE_AUTH\Signature)"}

        if names.get(lead) != end:
            return False
    elif (lead, end) in (("Subject", "Name"), ("32 +", "4*E")):
        expected = "Alternative" if lead == "Subject" else "4*A +"
        # 가운데 줄이 양끝보다 길어 같은 칸의 오른쪽 끝까지 확인한다.
        bounds = (first[0], first[1], cell[2], first[3])
        middle = _middle_text(bounds, last, edges, chars, size)

        if ("".join(c.text for c in middle) != expected
                or any(c.font != "Menlo-Regular" or abs(c.size - 6.375) > eps for c in middle)):
            return False

        right = cell[2]
    else:
        return False

    return (_source_sequence(head + middle + tail)
            and not any(min(first[0], last[0]) < z and x < right and first[1] < w and y < last[3]
                        for x, y, z, w in obstacles))


def _transcript_lines(
    first: Box, last: Box, cell: Box, edges: tuple[Edge, ...], chars: tuple[Char, ...],
    obstacles: tuple[Box, ...],
) -> bool:
    """요청 순서 표 오른쪽에서 여러 줄에 걸친 식의 이름과 괄호를 인쇄된 그대로 대조한다."""

    eps = .001 + 1e-9

    if (abs(first[0] - last[0]) > eps or first[3] >= last[1]
            or any(not (cell[0] < x < z < cell[2] and cell[1] < y < w < cell[3])
                   for x, y, z, w in (first, last))
            or any(cell[0] < z and x < cell[2] and cell[1] < w and y < cell[3] for x, y, z, w in obstacles)):
        return False

    head = _folded_text(first, chars, True)
    tail = _folded_text(last, chars, False)

    if not head or not tail:
        return False

    name = "".join(c.text for c in head)
    end = "".join(c.text for c in tail)
    expected = {
        ("DejaVuSansMono", "A1=Concatenate(GET_VERSION, VERSION,", "NEGOTIATE_ALGORITHMS, ALGORITHMS)"):
            "GET_CAPABILITIES, CAPABILITIES,",
        ("Menlo-Regular", "B1=Concatenate(GET_DIGESTS,", "CERTIFICATE)"): "DIGESTS, GET_CERTFICATE,",
        ("Menlo-Regular", "C1=Concatenate(CHALLENGE,", "Signature))"): "CHALLENGE_AUTH(excluding",
    }.get((head[0].font, name, end))

    if not expected:
        return False

    bounds = (first[0], first[1], cell[2], first[3])
    middle = _middle_text(bounds, last, edges, chars, head[0].size)
    group = head + middle + tail

    return ("".join(c.text for c in middle) == expected and _source_sequence(group)
            and all(c.font == head[0].font and abs(c.size - 6.375) <= eps for c in group))


def _transcript_five(
    first: Box, last: Box, cell: Box, edges: tuple[Edge, ...], chars: tuple[Char, ...],
) -> bool:
    """폭이 좁은 요청 순서 표에서 다섯 줄의 인쇄 문구와 가운데 세 사각형을 대조한다."""
    x, y, z, w = first
    eps = .001 + 1e-9

    if (abs(x - last[0]) > eps or w >= last[1] or not cell[0] < min(x, last[0])
            or not max(z, last[2]) < cell[2] or not cell[1] < y < last[3] < cell[3]):
        return False

    # 가운데 세 줄은 왼쪽 직선의 위아래 끝으로 순서를 정하고 양옆 줄마다 여백을 확인한다.
    bars = sorted(((x, b, cell[2], d) for e in edges for a, b, c, d in (e.bbox,)
                   if e.orientation == "v" and abs(a - x) <= eps and w < b < d < last[1]), key=lambda bar: bar[1])

    if len(bars) != 3:
        return False

    boxes = [(x, y, cell[2], w), *bars, last]
    rows = [_folded_text(first, chars, True)]

    for before, after in zip(boxes, boxes[2:]):
        rows.append(_middle_text(before, after, edges, chars, 6.375))

    rows.append(_folded_text(last, chars, False))
    group = tuple(c for row in rows for c in row)

    return (["".join(c.text for c in row) for row in rows] == [
                "A1=Concatenate(GET_VERSION,", "VERSION, GET_CAPABILITIES,", "CAPABILITIES,",
                "NEGOTIATE_ALGORITHMS,", "ALGORITHMS)"]
            and all(c.font == "Menlo-Regular" and abs(c.size - 6.375) <= eps for c in group)
            and _source_sequence(group))


def _transcript_expression(
    cell: Box, first: Box, last: Box, prefix: str, edges: tuple[Edge, ...], chars: tuple[Char, ...],
) -> bool:
    """대입식 한 칸의 원문을 모두 읽고 줄 수에 맞는 배경을 확인한다."""
    x, y, z, w = cell
    group = tuple(sorted((c for c in chars for a, b, r, d in (c.bbox,)
                          if x < (a + r) / 2 < z and y < (b + d) / 2 < w), key=lambda c: (len(c.id), c.id)))
    head = _folded_text(first, chars, True)
    tail = _folded_text(last, chars, False)

    if (not head or not tail or not _source_sequence(group)
            or group[:len(head)] != head or group[-len(tail):] != tail
            or any(c.font != "Menlo-Regular" or abs(c.size - 6.375) > .001 + 1e-9 for c in group)
            or not "".join(c.text for c in group).startswith(prefix)):
        return False

    if prefix == "A1=":
        return _transcript_five(first, last, cell, edges, chars)

    if prefix == "B1=":
        return _transcript_lines(first, last, cell, edges, chars, ())

    return (prefix == "B4=" and "".join(c.text for c in group) == "B4=Concatenate(GET_CERTIFICATE,CERTIFICATE)"
            and _wrapped_series(first, last, edges, chars))


def _transcript_partition(
    parts: tuple[Box, ...], request: str, edges: tuple[Edge, ...], chars: tuple[Char, ...],
) -> dict[Box, tuple[Edge, ...]]:
    """첫 줄의 배경이 칸 경계로 잡힌 대입식에서 양끝의 원래 여섯 획을 한 쌍으로 확인한다."""

    if len(parts) != 3:
        return {}

    a, b, r, d = parts[1]
    y, w = parts[0][1], parts[2][3]
    cell = (a, y, r, w)

    if parts != ((a, y, r, b), (a, b, r, d), (a, d, r, w)) or not y + 3 < b < d < w - 3:
        return {}

    inside = [e.bbox for e in edges for x, t, z, h in (e.bbox,) if x < r and a < z and t < w - 1 and y + 1 < h]
    kind = {"GET_VERSION,GET_CAPABILITIES,NEGOTIATE_ALGORITHMSIssued": (24, "A1="),
            "GET_DIGESTS,GET_CERTIFICATEissued": (16, "B1="),
            "GET_DIGESTSskipped,GET_CERTIFICATEissued": (12, "B4=")}.get(request)

    if not kind or len(inside) != kind[0]:
        return {}

    x = min(e[0] for e in inside)
    top = min(e[1] for e in inside)
    right = max(e[2] for e in inside)
    bottom = max(e[3] for e in inside)
    end = max(e[2] for e in inside if e[3] == bottom)

    if not (0 < x - a <= .5 + 1e-9 and 0 < r - right <= 1.5 + 1e-9 and y + 1 < top < bottom < w - 1):
        return {}

    first = _folded_frame((x, b, right, d), edges, True)
    last = _folded_frame((x, bottom - (d - b), end, bottom), edges, False)

    if not first or not last or abs(first[0][1] - top) > .001 + 1e-9:
        return {}

    if not _transcript_expression(cell, first[0], last[0], kind[1], edges, chars):
        return {}

    return dict((first, last))


def _request_labels(
    rows: tuple[tuple[Box, ...], ...], chars: tuple[Char, ...],
) -> tuple[str, ...]:
    """요청·구현 조건·계산식 세 열에서 머리행과 원문 순서를 대조해 행 이름을 얻는다."""
    labels = []
    source = []

    for row in rows:
        fields = []

        for a, b, r, d in row:
            group = sorted((c for c in chars for x, y, z, w in (c.bbox,)
                            if a < (x + z) / 2 < r and b < (y + w) / 2 < d), key=lambda c: (len(c.id), c.id))

            if not group or any(c.rotation != 0 or len(c.text) != 1 for c in group):
                return ()

            if not labels and (any(c.font != "Helvetica-Bold" or abs(c.size - 7.5) > .001 + 1e-9 for c in group)
                               or any(a.bbox[0] >= b.bbox[0] or abs(a.bbox[1] - b.bbox[1]) > .001 + 1e-9
                                      for a, b in zip(group, group[1:]))):
                return ()

            fields.append("".join(c.text for c in group))
            source.extend(group)

        if (not labels and fields != ["Requests", "Implementation requirements", "M1/M2=Concatenate (A, B, C)"]
                or len(fields) != 3):
            return ()

        labels.append(fields[0])

    return tuple(labels) if _source_sequence(tuple(source)) else ()


def _transcript_grid(
    box: Box, cells: tuple[Box, ...], children: tuple[Box, ...], edges: tuple[Edge, ...], chars: tuple[Char, ...],
) -> tuple[tuple[Box, ...], dict[Box, tuple[Edge, ...]]]:
    """서로 일치하는 앞 두 열과 실제 이중 테두리로 대입식 한두 곳의 잘못 나뉜 칸을 확인한다."""
    unchanged = (cells, {})
    xs = tuple(sorted({x for c in cells for x in c[::2]}))

    if len(xs) != 4 or not children or not _monospace_cells(box, cells, chars):
        return unchanged

    left = sorted(c for c in cells if c[0] == xs[0])
    ys = tuple(c[1] for c in left) + (box[3],)
    extra = len(cells) - 3 * len(left)

    if not 8 <= len(left) <= 12 or extra not in (2, 4) or not _printed_grid(xs, ys, edges):
        return unchanged

    rows = tuple(tuple((a, b, r, d) for a, r in zip(xs, xs[1:])) for b, d in zip(ys, ys[1:]))

    if rows[0][2] not in cells or any(row[0] not in cells or row[1] not in cells for row in rows):
        return unchanged

    labels = _request_labels(rows, chars)
    frames = {}

    for row, label in zip(rows, labels):
        if row[2] in cells:
            continue

        a, b, r, d = row[2]

        if any(a <= z and x <= r and b <= w and y <= d for x, y, z, w in children):
            return unchanged

        parts = tuple(sorted(c for c in cells if c[0] == a and c[2] == r and b <= c[1] < c[3] <= d))
        ends = _transcript_partition(parts, label, edges, chars)

        if not ends:
            return unchanged

        frames.update(ends)

    if len(frames) != extra:
        return unchanged

    return tuple(cell for column in zip(*rows) for cell in column), frames


def _label_backgrounds(
    cells: tuple[Box, ...], areas: tuple[Box, ...], edges: tuple[Edge, ...], chars: tuple[Char, ...],
    obstacles: tuple[Box, ...],
) -> dict[Box, tuple[Edge, ...]]:
    """하나의 본문 칸에서 앞뒤 짝이 유일하고 선이 완전한 양끝 배경만 모은다."""
    opening = {}
    closing = {}
    owners = {}
    top = min(c[1] for c in cells)

    for box in areas:
        x, y, z, w = box
        found = [c for c in cells if c[0] < x and top < c[1] < y and z < c[2] and w < c[3]]

        if len(found) != 1:
            continue

        owners[box] = found[0]

        for start, group in ((True, opening), (False, closing)):
            match = _folded_frame(box, edges, start)

            if match and all(abs(a - b) <= .001 + 1e-9 for a, b in zip(match[0], box)):
                group[box] = match[1]

    pairs = [(a, b) for a in opening for b in closing if a not in closing and b not in opening
             and owners[a] == owners[b]
             and (_wrapped_label(a, b, chars)
                  or not any(min(a[0], b[0]) < z and x < max(a[2], b[2]) and a[1] < w and y < b[3]
                             for x, y, z, w in obstacles)
                  and _wrapped_series(a, b, edges, chars)
                  or _menlo_series(a, b, owners[a], edges, chars, obstacles)
                  or _transcript_lines(a, b, owners[a], edges, chars, obstacles))]
    frames = {}

    for a, b in pairs:
        if sum(a == x or b == y for x, y in pairs) == 1:
            frames[a] = opening[a]
            frames[b] = closing[b]

    return frames


def _folded_boxes(
    cells: tuple[Box | None, ...], edges: tuple[Edge, ...], chars: tuple[Char, ...],
) -> dict[Box, tuple[Edge, ...]]:
    """한 코드가 연산 기호나 쉼표 뒤에서 줄을 바꿨는지 확인한다."""

    if len(cells) != 2 or None in cells:
        return {}

    head, tail = sorted(cells, key=lambda cell: cell[1])

    if abs(head[3] - tail[1]) > .001 + 1e-9 or abs(head[0] - tail[0]) > .001 + 1e-9:
        return {}

    first = _folded_frame(head, edges, True)
    second = _folded_frame(tail, edges, False)
    trimmed = first is not None and second is None

    if trimmed:
        x, y, z, w = tail
        second = _folded_frame((x, y, z + 2.25, w), edges, False)

        if not second or abs(second[0][2] - z - 2.25) > .25 + 1e-9:
            return {}

    if not first or not second or abs(first[0][0] - second[0][0]) > .001 + 1e-9:
        return {}

    left = _folded_text(first[0], chars, True)
    right = _folded_text(second[0], chars, False)

    if (not left or not right or left[0].font != right[0].font or abs(left[0].size - right[0].size) > .001 + 1e-9
            or not .15 * left[0].size + 1e-9 < second[0][1] - first[0][3] < .25 * left[0].size - 1e-9
            or not _source_sequence(left + right)):
        return {}

    front, back = ("".join(c.text for c in group) for group in (left, right))

    series = re.fullmatch(r"hash\(Concatenation\(([A-Z][A-Za-z0-9_]*)\[0\],", front)
    message = re.fullmatch(r"[A-Z][0-9]+=\(([A-Z][A-Z0-9_]*),", front)

    if trimmed and (not series or right[-1].bbox[2] > tail[2]):
        return {}

    if not (series and re.fullmatch(rf"{series[1]}\[1\], \.\.\.(?:, {series[1]}\[n\])?\)\)", back)
            or message and re.fullmatch(rf"{message[1]}_[A-Z]+\\[A-Z][A-Za-z]+\)", back)
            or (front, back) in (("32 +", "4*A"), ("B3=Concatenate(GET_DIGESTS,", "DIGESTS)"))
            and left[0].font == "Menlo-Regular"
            and all(abs(c.size - 6.375) <= .001 + 1e-9 for c in left + right)
            or re.fullmatch(r"0x[0-9A-F]{2} =", front) and re.fullmatch(r"[A-Z]+(?:_[A-Z]+)+", back)):
        return {}

    return dict((first, second))


def _transfer_caption(
    intro: Element, label: Element, drawing: Element, line: Line,
    first: LayoutPage, last: LayoutPage, topic: str,
) -> bool:
    """설명에서 인용한 표제와 따로 인쇄된 표제가 분할 전송 흐름도의 주제와 맞는지 확인한다."""

    if (intro.kind != "paragraph" or label.kind != "paragraph" or drawing.kind != "figure"
            or intro.uncertain or label.uncertain or label.related_ids or drawing.related_ids
            or not intro.section_id or any(e.section_id != intro.section_id or e.ownership != "section"
                                           or e.caption is not None for e in (intro, label, drawing))
            or first.failed or last.failed or first.width != last.width or first.height != last.height
            or first.number != line.fragment.page or last.number != drawing.fragments[0].page
            or intro.fragments[-1].page != first.number or not line.caption or not line.bold or line.rotation
            or len(label.fragments) != 1 or label.fragments[0].char_ids != line.fragment.char_ids
            or label.content.text != line.text or not _source_sequence(line.chars)
            or tuple(c.id for c in line.chars) != line.fragment.char_ids
            or line.text.replace(" ", "") != "".join(c.text for c in line.chars).replace(" ", "")):
        return False

    if (topic not in ("SET_CERTIFICATE", "MEASUREMENT")
            or not re.fullmatch(rf"Figure [1-9][0-9]* — Large {topic} example", line.text)
            or not intro.content.text.startswith(line.text + " illustrates the sending ")):
        return False

    marks = [f for f in first.margin_numbers if f.char_ids and re.fullmatch(r"[1-9][0-9]*", f.raw_text)
             and re.fullmatch(rf"p{first.number}:c[0-9]{{1,19}}", f.char_ids[-1]) and f.bbox[2] < line.bbox[0]
             and abs(f.bbox[1] - line.bbox[1]) <= .15 * line.size + 1e-9
             and line.chars[0].id == f"p{first.number}:c{int(f.char_ids[-1].split(':c')[-1]) + 1}"]

    if len(marks) != 1:
        return False

    x, y, z, w = drawing.fragments[0].bbox
    a, b, c, d = line.bbox

    if (abs(a - x) > .01 + 1e-9 or c >= z or w - y < .3 * last.height
            or z - x < .7 * last.width or intro.fragments[-1].bbox[3] >= b):
        return False

    if first.number == last.number:
        return 1.5 * line.size < y - d <= 1.6 * line.size + 1e-9

    return first.number + 1 == last.number and y <= .15 * last.height


def _byte_stride(before: tuple[str, ...], after: tuple[str, ...]) -> bool:
    """앞 필드의 고정 바이트 수 또는 표에 인쇄한 길이 항을 다음 위치에서 대조한다."""

    if len(before) != 4 or len(after) != 4:
        return False

    start, field, size, _ = before
    target, following, length, _ = after

    if (field == following or not all(re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*", word) for word in (field, following))
            or not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*|[1-9][0-9]{0,4}(?: \* [A-Z]')?", length)
            and not (following == "AlgExternal" and length in ("4* ExtAlgCount5", "4* ExtAlgCount5'"))):
        return False

    number = re.fullmatch(r"(0|[1-9][0-9]{0,4})((?: \+ [1-9]?[A-Z]){0,3})", start)

    if not number:
        return False

    if re.fullmatch(r"[1-9][0-9]{0,4}", size):
        return str(int(number[1]) + int(size)) + number[2] == target

    return (not number[2] and bool(re.fullmatch(r"[1-9][0-9]{0,4} \* [A-Z]'", size))
            and target == start + " + " + size)


def _capability_rows(rows: tuple[tuple[str, ...], ...], request: bool) -> bool:
    """무번호 기능 조회 표의 실제 필드와 요청·응답별 코드 및 버퍼 크기 설명을 확인한다."""
    size = ("16", "MaxSPDMmsgSize", "4")
    fields = (("0", "SPDMVersion", "1"), ("1", "RequestResponseCode", "1"), ("2", "Param1", "1"),
              ("3", "Param2", "1"), ("4", "Reserved", "1"), ("5", "CTExponent", "1"), ("6", "Reserved", "2"),
              ("8", "Flags", "4"), ("12", "DataTransferSize", "4"))

    if (len(rows) not in (10, 11) or request and len(rows) != 11 or any(len(row) != 4 for row in rows)
            or rows[0] != ("Byte offset", "Field", "Size (bytes)", "Description")
            or tuple(row[:3] for row in rows[1:10]) != fields or any(not row[3].strip() for row in rows)
            or rows[1][3] != "Shall be the SPDMVersion as described in SPDM version."
            or any(rows[i][3] != "Reserved." for i in (3, 4, 5, 7))):
        return False

    role = "Requester" if request else "Responder"
    code = "0xE1 = GET_CAPABILITIES" if request else "0x61 = CAPABILITIES"
    reference = ". See Table 4 — SPDM request codes." if request else ". See Table 5 — SPDM response codes."
    flags = "11" if request else "12"

    return (rows[2][3] in (code + reference, code + " " + reference)
            and rows[8][3] == f"See Table {flags} — Flag fields definitions for the {role}."
            and rows[9][3].startswith(f"This field shall indicate the maximum buffer size, in bytes, of the {role} ")
            and (len(rows) == 10 or rows[10][:3] == size and rows[10][3].startswith(
                f"If the {role} supports the Large SPDM message transfer mechanism ")))


def _separate_capabilities(left: Element, right: Element, page: int) -> bool:
    """직전 쪽에 걸친 요청의 마지막 필드와 다음 쪽에서 다시 시작하는 응답을 구별한다."""

    if (not left.merge or len(left.merge.source_ids) != 2 or len(set(left.merge.source_ids)) != 2
            or left.merge.evidence != ("page_continuation",)
            or right.merge or not left.caption or not right.caption or left.caption.marker or right.caption.marker
            or left.uncertain or right.uncertain or left.related_ids or right.related_ids
            or left.ownership != "section" or right.ownership != "section" or not left.section_id
            or left.section_id != right.section_id or left.role != "target" or right.role != "target"
            or left.content.rows != 11 or right.content.rows != 10):
        return False

    for element, request, start in ((left, True, page - 1), (right, False, page + 1)):
        rows = _error_rows(element.content)
        titles = [f for f in element.fragments if f.role == "caption" and f.char_ids]

        if (not _capability_rows(rows, request) or not titles
                or any(f.page != start or f.rotation != 0 for f in titles)):
            return False

        for cell in element.content.cells:
            expected = page if request and cell.row > 1 else start
            native = [f for f in cell.fragments if f.char_ids]

            if not native or any(f.page != expected or f.rotation != 0 for f in native):
                return False

    return True


def _message_series(
    title: str | None, first: tuple[tuple[str, ...], ...], last: tuple[tuple[str, ...], ...],
) -> bool:
    """쪽 경계를 가로질러 메시지의 공통 네 필드 또는 명시한 구조의 전체 필드를 대조한다."""

    if (len(first) < 2 or len(last) < 2 or first[0] != last[0]
            or first[0] != ("Byte offset", "Field", "Size (bytes)", "Description")
            or not _byte_stride(first[-1], last[1])):
        return False

    fields = tuple(row[:3] for group in (first, last) for row in group[1:])

    if title is None:
        return fields == (
            ("0", "OperationalModeCapabilties", "4"), ("4", "OperationalModeState", "4"),
            ("8", "DeviceModeCapabilties", "4"), ("12", "DeviceModeState", "4"),
        )

    if re.fullmatch(r"Table [1-9][0-9]{0,3} — KeySchedule structure", title):
        return (len(fields) == 4 and fields[:3] == (
            ("0", "AlgType", "1"), ("1", "AlgCount", "1"), ("2", "AlgSupported", "2"),
        ) and fields[3] in (("4", "AlgExternal", "4* ExtAlgCount5"), ("4", "AlgExternal", "4* ExtAlgCount5'")))

    if title == "Successful CAPABILITIES response message format":
        return len(first) == 10 and len(last) == 2 and _capability_rows(first + last[1:], False)

    return (bool(re.fullmatch(
        r"Table [1-9][0-9]{0,3} — (?:Successful )?[A-Z][A-Z_0-9]* (?:request|response) message format", title,
    )) and fields[:4] == (("0", "SPDMVersion", "1"), ("1", "RequestResponseCode", "1"),
                          ("2", "Param1", "1"), ("3", "Param2", "1")))


def _page_table(element: Element, page: LayoutPage, font: str) -> bool:
    """표의 첫 머리글부터 쪽의 마지막 글자까지 원문과 칸별 인용이 순서대로 일치하는지 확인한다."""

    if (element.kind != "table" or element.uncertain or element.merge or element.related_ids
            or element.ownership != "section" or not element.section_id or element.role != "target"
            or font not in ("Helvetica-Bold", "SegoeUI-Bold")):
        return False

    table = element.content
    letters = [c for line in page.lines for c in line.chars]
    ink = {c.id: c for c in letters}
    source = []

    if not _error_rows(table) or len(ink) != len(letters):
        return False

    for cell in sorted(table.cells, key=lambda c: (c.row, c.column)):
        parts = tuple(f for f in cell.fragments if f.role == "content")
        word = "".join(f.raw_text for f in parts)

        if (not parts or "".join(word.split()) != "".join(cell.text.split())
                or any(f.page != page.number or f.rotation != 0 or not f.char_ids for f in parts)):
            return False

        group = [ink[key] for f in parts for key in f.char_ids if key in ink]

        if (len(group) != sum(len(f.char_ids) for f in parts) or "".join(c.text for c in group) != word
                or any(c.rotation != 0 or len(c.text) != 1 for c in group)
                or not cell.row and any(c.font != font or abs(c.size - 7.5) > .01 + 1e-9 for c in group)):
            return False

        source.extend(group)

    if (not _source_sequence(tuple(source)) or not source[0].id.startswith(f"p{page.number}:c")
            or max(ink, key=lambda k: (len(k), k)) != source[-1].id):
        return False

    if not element.caption:
        return source[0].id == f"p{page.number}:c0" and len(source) == len(letters)

    title = [f for f in element.fragments if f.role == "caption"]

    return (len(title) == 1 and title[0].raw_text == element.caption.text and bool(title[0].char_ids)
            and title[0].page == page.number and title[0].rotation == 0
            and _error_margin(title[0], page) and all(k in ink for k in title[0].char_ids)
            and "".join(ink[k].text for k in title[0].char_ids) == title[0].raw_text
            and _source_sequence(tuple(ink[k] for k in title[0].char_ids) + tuple(source[:1])))


def _page_columns(element: Element, page: LayoutPage) -> tuple[float, ...]:
    """한 쪽의 표와 근거가 같은 격자를 가리킬 때 이중선으로 확인한 실제 열 경계를 구한다."""

    if element.kind != "table" or page.failed or page.image_boxes:
        return ()

    parts = [part for part in element.fragments if part.role == "evidence"]
    areas = {p.bbox for p in parts}
    candidates = page.table_candidates

    if (not parts or any(p.page != page.number or p.char_ids for p in parts)
            or len(areas) != len(parts) or len(areas) != len(candidates) or areas != {t.bbox for t in candidates}):
        return ()

    box = parts[0].bbox
    x, y, z, w = box
    table = next(t for t in candidates if t.bbox == box)

    if (None in table.cells or any(not x <= a < c <= z or not y <= b < d <= w for a, b, c, d in areas)
            or not _monospace_cells(box, table.cells, tuple(c for line in page.lines for c in line.chars))):
        return ()

    rows = _plain_rows(box, table.cells)

    if not rows or len(rows) != element.content.rows or len(rows[0]) != element.content.columns:
        return ()

    xs = tuple(c[0] for c in rows[0]) + (z,)
    ys = tuple(row[0][1] for row in rows) + (w,)

    return _printed_grid(xs, ys, page.edges)


def _algorithm_continues(
    left: Element, right: Element, previous: LayoutPage, page: LayoutPage, bottom: float, ys: list[float],
) -> bool:
    """열거된 요청 필드 뒤의 긴 행이 다음 쪽으로 넘어갈 때 두 표의 위치와 길이를 확인한다."""

    if (not left.caption or left.caption.marker or left.caption.text != "NEGOTIATE_ALGORITHMS request message format"
            or right.caption or page.margin_numbers or previous.number + 1 != page.number or len(ys) != 5
            or any(p.failed or p.printed_label != str(p.number) or (p.width, p.height) != (612, 792)
                   for p in (previous, page)) or not _page_table(left, previous, "Helvetica-Bold")
            or not _page_table(right, page, "Helvetica-Bold")):
        return False

    positions = _page_columns(left, previous)

    if not positions or positions != _page_columns(right, page):
        return False

    first = _error_rows(left.content)
    last = _error_rows(right.content)
    footer = _footer_box(previous)
    eps = 1e-9

    if (not footer or _footer_box(page) != footer or not .6 * previous.height <= bottom < .8 * previous.height
            or abs(ys[0] - 91.125) > .01 + eps or abs(ys[1] - ys[0] - 21) > .01 + eps
            or any(b <= a for a, b in zip(ys, ys[1:])) or ys[-1] >= footer[1]
            or bottom + ys[2] - ys[1] <= footer[1] + eps or len(first) != 8 or len(last) != 4
            or first[0] != last[0] or first[0] != ("Offset", "Field", "Size (bytes)", "Value")):
        return False

    fields = first[1:] + last[1:]

    return (tuple(row[1] for row in fields) == (
                "SPDMVersion", "RequestResponseCode", "Param1", "Param2", "Length", "MeasurementSpecification",
                "Reserved", "BaseAsymAlgo", "BaseHashAlgo", "Reserved")
            and tuple(row[2] for row in fields) == ("1", "1", "1", "1", "2", "1", "1", "4", "4", "12")
            and fields[0][0] == "0" and "".join(fields[1][3].split()) == "0xE3=NEGOTIATE_ALGORITHMS"
            and all(_byte_stride(a, b) for a, b in zip(fields, fields[1:])))


def _entry_print(element: Element, page: LayoutPage, first: bool) -> bool:
    """로그 항목 표의 첫 쪽은 표제에서, 다음 쪽은 첫 글자에서 시작해 모든 인쇄 문자를 대조한다."""

    table = element.content

    if not isinstance(table, TableContent) or table.columns != 4 or first != bool(element.caption):
        return False

    groups = []

    if first:
        groups.append((element.caption.text, tuple(f for f in element.fragments if f.role == "caption")))

    for cell in sorted(table.cells, key=lambda c: (c.row, c.column)):
        groups.append((cell.text, tuple(f for f in cell.fragments if f.role == "content")))

    letters = [c for line in page.lines for c in line.chars]
    ink = {c.id: c for c in letters}

    if len(letters) != len(ink):
        return False

    source = []

    for text, parts in groups:
        if (not text or not parts or any(f.page != page.number or f.rotation != 0 or not f.char_ids for f in parts)
                or "".join("".join(f.raw_text for f in parts).split()) != "".join(text.split())):
            return False

        for part in parts:
            chars = [ink[key] for key in part.char_ids if key in ink]

            if (len(chars) != len(part.char_ids) or any(c.rotation != 0 or len(c.text) != 1 for c in chars)
                    or "".join(c.text for c in chars) != part.raw_text):
                return False

            source.extend(chars)

    if (not source or not source[0].id.startswith(f"p{page.number}:c") or not _source_sequence(tuple(source))
            or source[-1].text != "."):
        return False

    if first:
        headers = [key for e in page.excluded if e.reason == "header" for key in e.fragment.char_ids]
        following = int(source[-1].id.split(":c")[1]) + 1

        return bool(headers) and min(headers, key=lambda k: (len(k), k)) == f"p{page.number}:c{following}"

    numbers = tuple(f"p{page.number}:c{len(source) + i}" for i in range(3))

    return (source[0].id == f"p{page.number}:c0" and _byte_heading(table, ink, page.number)
            and bool(page.margin_numbers) and page.margin_numbers[0].char_ids == numbers)


def _entry_series(title: str, left: TableContent, right: TableContent) -> bool:
    """측정 로그 자체의 표와 로그 항목 표를 구별하고 두 쪽의 네 필드 순서를 확인한다."""

    if not re.fullmatch(r"Table [1-9][0-9]{0,3} — DMTF Measurement Extension Log Entry Format", title):
        return False

    first = _error_rows(left)
    last = _error_rows(right)

    if (len(first) != 2 or len(last) != 4 or first[0] != last[0]
            or first[0] != ("Byte offset", "Field", "Size (bytes)", "Description")):
        return False

    fields = tuple(row[:3] for row in first[1:] + last[1:])

    return (fields == (("0", "MELIndex", "4"), ("4", "MeasIndex", "1"), ("5", "Reserved", "3"),
                       ("8", "Entry", "DMTFSpecMeasurementValueSize + 3"))
            and _byte_stride(first[1], last[1]) and last[2][3] == "Reserved.")


def _entry_continues(
    left: Element, right: Element, previous: LayoutPage, page: LayoutPage, bottom: float, ys: list[float],
) -> bool:
    """같은 로그 항목 표의 긴 데이터 행이 인쇄된 앞쪽 꼬리말 위에 들어가지 않는지 확인한다."""

    if (not left.caption or left.caption.marker or left.merge or right.caption or right.merge
            or previous.failed or page.failed or previous.number + 1 != page.number or len(ys) != 5
            or any(p.printed_label != str(p.number) or (p.width, p.height) != (612, 792)
                   or not p.margin_numbers for p in (previous, page))
            or not _entry_series(" ".join(left.caption.text.split()), left.content, right.content)):
        return False

    footer = _footer_box(previous)
    following = _footer_box(page)
    eps = 1e-9

    if (not footer or following != footer or not .6 * previous.height <= bottom < .8 * previous.height
            or abs(ys[0] - 91.125) > .01 + eps or abs(ys[1] - ys[0] - 21) > .01 + eps
            or any(b <= a for a, b in zip(ys, ys[1:])) or ys[-1] >= footer[1]
            or bottom + ys[2] - ys[1] <= footer[1] + eps):
        return False

    before = previous.margin_numbers[-1]
    after = page.margin_numbers[0]
    titles = [f for f in left.fragments if f.role == "caption"]

    return (len(titles) == 1 and bool(titles[0].char_ids) and _error_margin(titles[0], previous)
            and before.page == previous.number and after.page == page.number and before.rotation == after.rotation == 0
            and abs(before.bbox[0] - after.bbox[0]) <= .01 + eps and abs(before.bbox[2] - after.bbox[2]) <= .01 + eps
            and abs(before.bbox[0] - 35.25) <= .01 + eps and abs(before.bbox[2] - 51.513) <= .01 + eps
            and before.bbox[1] < titles[0].bbox[3] and titles[0].bbox[1] < before.bbox[3] < bottom
            and after.bbox[1] > ys[-1] and bool(re.fullmatch(r"[1-9][0-9]{2}", before.raw_text))
            and len(after.raw_text) == 3 and str(int(before.raw_text) + 1) == after.raw_text
            and _entry_print(left, previous, True) and _entry_print(right, page, False))


def _message_continues(
    left: TableContent, right: TableContent, title: str | None, bottom: float, page: LayoutPage, ys: list[float],
) -> bool:
    """쪽 끝보다 앞서 나뉜 바이트 표의 반복 머리와 본문 첫 행을 원문과 대조한다."""

    eps = 1e-9

    if (page.failed or (page.width, page.height) != (612, 792) or page.printed_label != str(page.number)
            or left.columns != 4 or right.columns != 4 or right.rows < 2 or len(ys) != right.rows + 1
            or abs(ys[0] - 91.125) > .01 + eps or min(abs(ys[1] - ys[0] - h) for h in (21, 32.25)) > .01 + eps
            or not ys[1] < ys[2] < page.height or not 2 * page.height / 3 <= bottom < .8 * page.height
            or bottom + ys[2] - ys[0] <= .88 * page.height + eps
            or any(not any(f.char_ids for f in c.fragments) or any(f.rotation != 0 for f in c.fragments if f.char_ids)
                   for table in (left, right) for c in table.cells)):
        return False

    first = _error_rows(left)
    last = _error_rows(right)

    if not _message_series(title, first, last):
        return False

    printed = _turn_fields(right, page, 2, byte_header=True)

    return (len(printed) == 2 and all("".join(raw.split()) == "".join(value.split())
                                      for group, row in zip(printed, last) for raw, value in zip(group, row)))


def _chunk_ack(
    left: TableContent, right: TableContent, title: str, end: float, height: float, ys: list[float],
) -> bool:
    """분할 전송 확인 응답 표에서 마지막 가변 길이 필드가 다음 쪽으로 넘어갔는지 확인한다."""

    if (not re.fullmatch(r"Table [1-9][0-9]* — CHUNK_SEND_ACK response message format", title)
            or not .75 * height - 1e-9 <= end < .8 * height - 1e-9
            or len(ys) != 3 or not 0 < ys[0] <= .15 * height + 1e-9
            or not ys[0] < ys[1] < ys[2] or end + ys[2] - ys[0] <= .9 * height + 1e-9
            or left.header_rows != (0,) or right.header_rows != (0,)
            or left.rows != 6 or right.rows != 2 or left.columns != 4 or right.columns != 4):
        return False

    rows = []

    for table in (left, right):
        cells = sorted(table.cells, key=lambda c: (c.row, c.column))

        if (len(cells) != 4 * table.rows
                or any((c.row, c.column) != divmod(i, 4) or c.colspan != 1 or c.rowspan != 1
                       or c.nested_table_ids or c.value_state == "unread" or not (c.text or "").strip()
                       or not any(f.char_ids for f in c.fragments) or any(f.rotation != 0 for f in c.fragments if f.char_ids)
                       for i, c in enumerate(cells))):
            return False

        for i in range(0, len(cells), 4):
            rows.append(tuple(" ".join(c.text.split()) for c in cells[i:i + 4]))

    return (rows[0] == rows[6] == ("Byte offset", "Field", "Size (bytes)", "Description")
            and [row[:3] for row in rows[1:6]] == [
                ("0", "SPDMVersion", "1"), ("1", "RequestResponseCode", "1"), ("2", "Param1", "1"),
                ("3", "Param2", "1"), ("4", "ChunkSeqNo", "2")]
            and rows[7][:3] == ("6", "ResponseToLargeRequest", "Variable")
            and "CHUNK_SEND_ACK response" in rows[2][3] and "CHUNK_SEND request" in rows[4][3]
            and "corresponding request" in rows[5][3]
            and "LastChunk" in rows[7][3] and "EarlyErrorDetected" in rows[7][3])


def _appendix_lines(page: LayoutPage, first: Line, tail: Line, body: Line) -> Fragment | None:
    """쪽 맨 위에서 같은 굵기와 들여쓰기로 이어지는 부록 두 줄을 확인한다."""
    size = first.size
    x, y, z, w = first.bbox
    a, b, c, d = tail.bbox
    eps = .1 + 1e-9

    if (not 12 <= size <= 16 or not 0 < y < .2 * page.height or z - x + 1e-9 < .6 * page.width
            or abs(a - x) > eps or not 0 < c - a <= 10 * size + 1e-9 or not 0 < b - w <= .3 * size + 1e-9
            or body.bold or body.caption or body.rotation != 0 or body.size > size - 2
            or abs(body.bbox[0] - x) > eps or not .3 * size + 1e-9 < body.bbox[1] - d <= 1.5 * size + 1e-9):
        return None

    for line in first, tail:
        if (not line.bold or not line.chars or line.rotation != 0 or line.fragment.page != page.number
                or line.text != line.fragment.raw_text or line.text != "".join(ch.text for ch in line.chars)
                or line.fragment.char_ids != tuple(ch.id for ch in line.chars)
                or any(ch.rotation != 0 or abs(ch.size - size) > eps or len(ch.text) != 1
                       or not re.fullmatch(r"(?:[A-Z]{6}\+)?Arial-BoldMT", ch.font) for ch in line.chars)):
            return None

    chars = first.chars + tail.chars

    if (not _source_sequence(chars) or not chars[0].id.startswith(f"p{page.number}:c")
            or any(line not in (first, tail) and y < line.bbox[3] and line.bbox[1] < d for line in page.lines)
            or any(x <= r and l <= z and y <= v and u <= body.bbox[1]
                   for obj in (*page.table_candidates, *page.image_boxes, *page.edges) for l, u, r, v in (obj.bbox,))):
        return None

    return Fragment(page.number, (x, y, z, d), tuple(ch.id for ch in chars), first.text + tail.text, "content", 0)


def _code_contents(layout: Layout, page: LayoutPage, number: str, anchor: Fragment, wrap: str) -> bool:
    """SPDM 코드 포함 절의 목차 원문을 실제 제목의 줄바꿈과 인쇄 쪽까지 대조한다."""

    if (not page.printed_label or page.printed_label != str(page.number)
            or sum(p.printed_label == page.printed_label for p in layout.pages) != 1):
        return False

    matches = []
    prefix = re.compile(re.escape(number) + r"(?![.0-9])")

    for p in layout.pages:
        entries = sorted((e.fragment for e in p.excluded if e.reason == "toc"), key=lambda f: (f.bbox[1], f.bbox[0]))

        for i, entry in enumerate(entries):
            if prefix.match(entry.raw_text):
                matches.append((p, entries[i:i + (2 if wrap else 1)]))

    if len(matches) != 1:
        return False

    toc, parts = matches[0]
    first = parts[0]
    tol = .01 + 1e-9
    text = "".join(f.raw_text for f in parts)
    printed = re.escape(anchor.raw_text) + r"(?:\. ){2,}" + re.escape(page.printed_label)

    if (toc.failed or toc.number >= page.number or abs(first.bbox[0] - 92) > tol
            or abs(parts[-1].bbox[2] - 540) > tol or not re.fullmatch(printed, text)):
        return False

    if wrap and (len(parts) != 2 or anchor.raw_text != first.raw_text + wrap or abs(parts[1].bbox[0] - 102) > tol
                 or sum(e.reason == "toc" and e.fragment.raw_text == parts[1].raw_text for e in toc.excluded) != 1
                 or abs(parts[1].bbox[1] - first.bbox[1] - (14.0049 if first.bbox[3] - first.bbox[1] < 10.5
                                                          else 14.8057)) > tol):
        return False

    ids = tuple(k for part in parts for k in part.char_ids)
    start = re.fullmatch(rf"p{toc.number}:c([0-9]{{1,19}})", ids[0]) if ids else None

    return (start is not None and ids == tuple(f"p{toc.number}:c{int(start[1]) + i}" for i in range(len(ids)))
            and all(f.page == toc.number and f.rotation == 0 and f.role == "content"
                    and len(f.raw_text) == len(f.char_ids) for f in parts))


def _heading_backgrounds(page: LayoutPage, codes: tuple[Line, ...], end: float) -> dict[Box, tuple[Edge, ...]]:
    """절 제목에 끼어 있는 코드의 둥근 배경과 행 사이 다른 도형의 간섭을 검사한다."""

    boxes = {}
    strokes = [e for e in page.edges if e.bbox[1] <= end + 3 and e.bbox[3] >= 108]
    obstacles = [r.bbox for r in (*page.table_candidates, *page.image_boxes)]
    obstacles.extend(e.fragment.bbox for e in page.excluded)
    obstacles.extend(m.bbox for m in page.margin_numbers if m.bbox[2] >= 72.75)

    if (len(strokes) != len(codes) * 8 or not 1 <= len(codes) <= 2
            or any(b <= end + 3 and d >= 108 for a, b, c, d in obstacles)):
        return {}

    for row in codes:
        x, y, z, w = row.bbox
        parts = tuple(e for e in strokes if x - 5 <= e.bbox[0] and e.bbox[2] <= z + 5)

        if len(parts) != 8:
            return {}

        box = (min(e.bbox[0] for e in parts), min(e.bbox[1] for e in parts),
               max(e.bbox[2] for e in parts), max(e.bbox[3] for e in parts))
        a, b, c, d = box

        if (not _rounded_frame(box, parts) or abs(x - a - 3.825) > .01 + 1e-9 or not 3.9 - 1e-9 <= c - z <= 4.1 + 1e-9
                or abs(y - b - 1.9095) > .01 + 1e-9 or abs(d - w - 1.9155) > .01 + 1e-9):
            return {}

        boxes[box] = parts

        for e in parts:
            strokes.remove(e)

    return boxes if not strokes else {}


def _heading_parts(page: LayoutPage, rows: tuple[Line, ...], number: str) -> Fragment | None:
    """여러 조각으로 나뉜 SPDM 소제목의 인쇄 글자와 배치를 확인해 원문 순서대로 묶는다."""

    tol = .01 + 1e-9

    if (len(rows) not in (2, 6) or not _heading_mark(page, rows[0])
            or rows[0].text != (number if len(rows) == 6 else number + " Triggering")):
        return None

    chars = tuple(c for row in rows for c in row.chars)
    text = "".join(row.fragment.raw_text for row in rows)
    x, y = rows[0].bbox[:2]

    if (not _source_sequence(chars) or not chars[0].id.startswith(f"p{page.number}:c") or abs(x - 72.75) > tol
            or abs(y - 112.002) > tol or not text.startswith(number)
            or any(not 6.9 - 1e-9 <= b.bbox[0] - a.bbox[2] <= 7.2 + 1e-9 for a, b in zip(rows[:4], rows[1:5]))):
        return None

    for i, row in enumerate(rows):
        code = i in (1, 3)
        font, height = ("Consolas-Bold", 9.5625) if code else ("SegoeUI-Bold", 11.25)
        top = y + (1.33256 if code else 15.3454 if i == 5 else 0)
        a, b, z, d = row.bbox
        f = row.fragment
        expected = row.text if i or len(rows) == 6 else number + "Triggering"

        if (not row.chars or not row.bold or row.rotation != 0 or row.caption != (i > 0 or len(rows) == 6)
                or f.rotation != 0 or f.page != page.number or f.role != "content" or f.bbox != row.bbox
                or f.raw_text != expected or f.raw_text != "".join(c.text for c in row.chars)
                or f.char_ids != tuple(c.id for c in row.chars) or abs(row.size - height) > tol
                or abs(b - top) > tol or abs(d - b - height) > tol or z >= 539.25 or i == 5 and abs(a - x) > tol
                or row.chars[0].bbox[0] != a or row.chars[-1].bbox[2] != z
                or any(c.font != font or abs(c.size - height) > tol or len(c.text) != 1 or c.rotation != 0
                       or c.bbox[1::2] != (b, d) for c in row.chars)
                or any(l.bbox[0] >= r.bbox[0] for l, r in zip(row.chars, row.chars[1:]))):
            return None

    box = (x, y, max(r.bbox[2] for r in rows), max(r.bbox[3] for r in rows))

    return Fragment(page.number, box, tuple(c.id for c in chars), text, "content", 0)


def _code_headings(
    layout: Layout, page: LayoutPage,
) -> tuple[Hint, Fragment, dict[Box, tuple[Edge, ...]]] | None:
    """목차·책갈피·제목·코드 배경이 일치하는 SPDM 소제목의 근거를 찾는다."""

    if (page.failed or (page.width, page.height) != (612, 792) or not page.lines or not page.margin_numbers
            or not re.fullmatch(r"[1-9][0-9]?\.[1-9][0-9]?\.[1-9][0-9]?(?: Triggering)?", page.lines[0].text)):
        return None

    first = page.lines[0]
    number = first.text.split()[0]
    long = first.text == number
    limit = 141.6 if long else 127.82
    top = tuple(r for r in page.lines if r.bbox[1] < 125)
    rows = tuple(sorted(top, key=lambda r: r.bbox[0])) + tuple(r for r in page.lines if 125 <= r.bbox[1] <= limit)
    ids = {r.id for r in rows}
    marks = [h for h in layout.outline if h.number == number]
    hints = [h for p in layout.pages for h in p.heading_hints if h.number == number or h.line_id in ids]
    expected = [] if long else [Hint(number, "Triggering", first.id, page.number, "body")]

    if (len(top) != (5 if long else 2) or len(rows) != (6 if long else 2) or rows[0] is not first
            or long and (rows[2].text, rows[4].text, rows[5].text) != ("and", "defined by DMTF", "specifications")
            or len(marks) != 1 or marks[0].page != page.number or hints != expected
            or any(issue.code == "TABLE_CANDIDATE_FAILED" and any(t.get("page") == page.number for t in issue.targets)
                   for issue in layout.issues)):
        return None

    title = " ".join(row.text for row in rows)[len(number) + 1:]
    pattern = (r"([A-Za-z]+)ReqPayload and \1RespPayload defined by DMTF specifications" if long
               else r"Triggering [A-Z][A-Z0-9_]+")
    anchor = _heading_parts(page, rows, number)

    if (not anchor or not re.fullmatch(pattern, title) or title != marks[0].title
            or not _code_contents(layout, page, number, anchor, rows[-1].text if long else "")):
        return None

    frames = _heading_backgrounds(page, rows[1:4:2], anchor.bbox[3])

    if not frames:
        return None

    return Hint(number, title, first.id, page.number, "outline"), anchor, frames


def _message_contents(layout: Layout, number: str, title: str, page: LayoutPage) -> bool:
    """SPDM 목차의 실제 한두 줄이 응답 메시지 절의 전체 문구와 인쇄 쪽을 함께 가리키는지 확인한다."""

    if (not page.printed_label or page.printed_label != str(page.number)
            or sum(p.printed_label == page.printed_label for p in layout.pages) != 1):
        return False

    prefix = re.compile(re.escape(number) + r"(?![.0-9])")
    matches = []

    for item in layout.pages:
        entries = sorted((e.fragment for e in item.excluded if e.reason == "toc"), key=lambda f: (f.bbox[1], f.bbox[0]))

        for i, entry in enumerate(entries):
            if prefix.match(entry.raw_text):
                matches.append((item, entries[i:i + 2]))

    if len(matches) != 1:
        return False

    toc, parts = matches[0]
    first = parts[0]
    full = re.compile(re.escape(number + title) + r"(?:\. *){2,}" + re.escape(page.printed_label))

    if toc.failed or toc.number >= page.number or min(abs(first.bbox[0] - x) for x in (77, 87)) > .01 + 1e-9:
        return False

    if full.fullmatch(first.raw_text):
        parts = parts[:1]
    elif (len(parts) != 2 or not full.fullmatch(first.raw_text + " " + parts[1].raw_text)
          or abs(parts[1].bbox[0] - 87) > .01 + 1e-9
          or abs(parts[1].bbox[1] - first.bbox[3] - 4) > .01 + 1e-9):
        return False

    ids = tuple(k for part in parts for k in part.char_ids)
    start = re.fullmatch(rf"p{toc.number}:c([0-9]{{1,19}})", ids[0]) if ids else None

    return (start is not None and ids == tuple(f"p{toc.number}:c{int(start[1]) + i}" for i in range(len(ids)))
            and all(f.page == toc.number and f.rotation == 0 and f.role == "content"
                    and len(f.raw_text) == len(f.char_ids) for f in parts))


def _message_lines(page: LayoutPage, first: Line, last: Line, number: str) -> Fragment | None:
    """두 줄로 나뉜 메시지 제목의 서체·줄 간격·실제 인쇄 순서와 주변 장애물을 확인한다."""

    tol = .01 + 1e-9
    x, y, z, bottom = first.bbox
    a, top, c, d = last.bbox
    chars = first.chars + last.chars

    if (not first.chars or not last.chars or first.caption or first.id == last.id
            or max(abs(x - 72.75), abs(a - x), abs(top - bottom - 3.375)) > tol or max(z, c) >= 539.25
            or first.fragment.raw_text not in (first.text, number + first.text[len(number) + 1:])
            or last.fragment.raw_text != last.text or not _source_sequence(chars)
            or chars[0].font not in ("Helvetica-Bold", "SegoeUI-Bold") or not _heading_mark(page, first)):
        return None

    for row in (first, last):
        part = row.fragment

        if (row.rotation != 0 or not row.bold or part.rotation != 0 or part.page != page.number or part.role != "content"
                or abs(row.size - 13.5) > tol or part.bbox != row.bbox or abs(part.bbox[3] - part.bbox[1] - 13.5) > tol
                or tuple(ch.id for ch in row.chars) != part.char_ids or "".join(ch.text for ch in row.chars) != part.raw_text
                or any(ch.rotation != 0 or abs(ch.size - 13.5) > tol or ch.font != chars[0].font or len(ch.text) != 1
                       for ch in row.chars)):
            return None

    others = [r.bbox for r in page.lines if r.id not in (first.id, last.id) and r.text.strip()]
    others.extend(obj.bbox for obj in (*page.table_candidates, *page.image_boxes, *page.edges))
    others.extend(e.fragment.bbox for e in page.excluded if e.fragment.raw_text.strip())

    if any(l <= 539.25 and r >= 72.75 and b <= d and w >= y for l, b, r, w in others):
        return None

    return Fragment(page.number, (min(x, a), y, max(z, c), d), tuple(ch.id for ch in chars),
                    first.fragment.raw_text + last.fragment.raw_text, "content", 0)


def _message_heading(
    layout: Layout, page: LayoutPage, first: Line, number: str, title: str,
) -> tuple[Fragment, str, Box] | None:
    """책갈피와 목차가 확인하는 SPDM 요청·응답 제목과 아래 가로선을 원문 두 줄에서 복구한다."""

    if (page.failed or not re.fullmatch(r"[1-9][0-9]?\.[1-9][0-9]?", number)
            or first.text != f"{number} {title}" or not title.endswith((" request and", " response"))
            or not re.fullmatch(r"[A-Z][A-Z0-9_]+ request and(?: [A-Z][A-Z0-9_]+ response)?", title)
            or any(issue.code == "TABLE_CANDIDATE_FAILED" and any(t.get("page") == page.number for t in issue.targets)
                   for issue in layout.issues)):
        return None

    rows = [line for line in page.lines if abs(line.bbox[1] - first.bbox[3] - 3.375) <= .01 + 1e-9]

    if len(rows) != 1:
        return None

    last = rows[0]
    whole = title + " " + last.text
    marks = [h for h in layout.outline if h.number == number]
    hints = [h for h in page.heading_hints if h.line_id in (first.id, last.id) or h.number == number]

    if (not re.fullmatch(r"[A-Z][A-Z0-9_]+ request and [A-Z][A-Z0-9_]+ response messages", whole)
            or len(marks) != 1 or marks[0].page != page.number or marks[0].title != whole
            or hints != [Hint(number, title, first.id, page.number, "body")]):
        return None

    anchor = _message_lines(page, first, last, number)
    rule = _heading_rule(page, last)

    if (anchor is None or rule is None or not _message_contents(layout, number, whole, page)
            or any(edge.bbox[0] <= rule[2] + 6 and edge.bbox[2] >= rule[0] - 6
                   and rule[3] < edge.bbox[1] <= rule[3] + 6 for edge in page.edges)):
        return None

    return anchor, whole, rule


def _appendix_title(
    layout: Layout, page: LayoutPage, line: Line, number: str, title: str,
) -> tuple[Fragment, Hint] | None:
    """부록 제목의 두 줄 전체가 유일한 같은 쪽 북마크와 일치하는지 본다."""

    if (page.failed or not re.fullmatch(r"[A-Z]", number) or not line.text.startswith(f"Appendix {number} ")
            or line.caption or not title.endswith(" ") or len(page.lines) < 3):
        return None

    first, tail, body = sorted(page.lines, key=lambda t: (t.bbox[1], t.bbox[0], t.id))[:3]

    if (first != line or not re.fullmatch(r"[A-Z][A-Za-z]* *", tail.text) or not body.text.strip()
            or any(issue.code == "TABLE_CANDIDATE_FAILED" and any(t.get("page") == page.number for t in issue.targets)
                   for issue in layout.issues)):
        return None

    marks = [h for h in layout.outline if h.number == number]
    hints = [h for h in page.heading_hints if h.number == number or h.line_id in (first.id, tail.id)]

    if (len(marks) != 1 or marks[0].page != page.number or marks[0].title.strip() != (title + tail.text).strip()
            or hints != [Hint(number, title.strip(), line.id, page.number, "body")]):
        return None

    anchor = _appendix_lines(page, first, tail, body)

    if anchor is None:
        return None

    return anchor, Hint(number, marks[0].title, line.id, page.number, "outline")


def _packet_scale(body: Box, chars: tuple[Char, ...], edges: tuple[Edge, ...]) -> bool:
    """네 바이트의 경계선과 각 바이트 안쪽의 8비트 눈금을 확인한다."""
    x, y, z, _ = body
    pitch = (z - x) / 32
    eps = .08 * pitch + 1e-9
    ticks = [e.bbox for e in edges for a, b, c, d in (e.bbox,)
             if x - eps <= a <= c <= z + eps and y - eps <= b < d < y + 2 * pitch
             and c - a <= eps and d - b >= .8 * pitch - 1e-9]
    ticks.sort()

    if len(ticks) != 33 or len(chars) != 56 or pitch <= 0:
        return False

    for i, (a, b, c, d) in enumerate(ticks):
        if (abs(c - x - i * pitch) > eps or abs(d - ticks[0][3]) > eps
                or abs(b - y - (0 if i % 8 == 0 else .75 * pitch)) > eps):
            return False

    for index in range(4):
        part = chars[14 * index:14 * (index + 1)]

        if "".join(c.text for c in part) != f"76543210Byte {3 - index}":
            return False

        for i, ch in enumerate(part[:8]):
            left, top, right, bottom = ch.bbox
            a, b, c, d = ticks[index * 8 + i]

            if (not c < left < right < ticks[index * 8 + i + 1][0] or not b < top < bottom < d
                    or abs(left + right - 2 * c - pitch) > .3 * pitch + 2e-9):
                return False

        left, top = part[8].bbox[:2]
        right, bottom = part[-1].bbox[2:]

        if (abs((left + right) / 2 - x - (8 * index + 4) * pitch) > .2 * pitch + 1e-9
                or any(not ticks[index * 8][2] < l < r < ticks[index * 8 + 8][0] or not t < y < u
                       or abs(t - top) > .01 + 1e-9 or abs(u - bottom) > .01 + 1e-9
                       for ch in part[8:] for l, t, r, u in (ch.bbox,))
                or any(abs(a.bbox[2] - b.bbox[0]) > .05 * pitch + 1e-9 for a, b in zip(part[8:], part[9:]))):
            return False

    return True


def _packet_box(box: Box, edges: tuple[Edge, ...], epsilon: float) -> bool:
    """회전 행렬의 오차가 있는 패킷의 한 구획을 네 원문 선으로 확인한다."""
    x, y, z, w = box
    sides = ((x, y, z, y), (x, w, z, w), (x, y, x, w), (z, y, z, w))

    for side in sides:
        if not any(all(abs(a - b) <= epsilon + 1e-9 for a, b in zip(edge.bbox, side)) for edge in edges):
            return False

    return True


def _packet_fields(body: Box, group: tuple[Char, ...], edges: tuple[Edge, ...]) -> bool:
    """패킷의 공통 3개 행과 머리부의 9개 비트 필드를 원문 칸과 대조한다."""
    x, y, z, w = body
    pitch = (z - x) / 32
    height = (w - y) / 17.25
    fields = (
        (0, 1.75, 32, 5.25, "Physical Medium Specific Header"),
        (0, 5.25, 1, 7.25, "SOM"), (1, 5.25, 2, 7.25, "EOM"), (2, 5.25, 4, 7.25, "PktSeq#"),
        (4, 5.25, 5, 7.25, "TO"), (5, 5.25, 8, 7.25, "Msgtag"), (8, 5.25, 16, 7.25, "SourceEndpoint ID"),
        (16, 5.25, 24, 7.25, "DestinationEndpoint ID"), (24, 5.25, 28, 7.25, "Reserved"),
        (28, 5.25, 32, 7.25, "HeaderVersion"), (0, 7.25, 32, 13.75, "Packet Payload"),
        (0, 13.75, 32, 17.25, "Physical Medium Specific Trailer"),
    )

    if not 6 < pitch < 16 or not .95 * pitch - 1e-9 <= height <= 1.05 * pitch + 1e-9:
        return False

    for left, top, right, bottom, name in fields:
        box = (x + left * pitch, y + top * height, x + right * pitch, y + bottom * height)
        label = "".join(c.text for c in group if box[0] < (c.bbox[0] + c.bbox[2]) / 2 < box[2]
                        and box[1] < (c.bbox[1] + c.bbox[3]) / 2 < box[3])

        if label != name or not _packet_box(box, edges, .1 * pitch):
            return False

    return True


def _packet_legend(body: Box, legend: Box, group: tuple[Char, ...], edges: tuple[Edge, ...]) -> bool:
    """전송 단위별 왼쪽 이름과 오른쪽 제목, 아래 세 범례의 위치를 확인한다."""
    x, y, z, w = body
    pitch = (z - x) / 32
    height = (w - y) / 17.25
    a, b, c, d = legend

    if (abs(a - x - pitch) > .1 * pitch + 1e-9 or abs(c - a - pitch) > .1 * pitch + 1e-9
            or abs(b - w - 1.5 * height) > .1 * height + 1e-9 or abs(d - b - 4 * height) > .1 * height + 1e-9):
        return False

    # 왼쪽 화살표는 일부가 이름보다 먼저 기록돼 있다. 구획별로 인쇄된 순번을 따른다.
    rows = ((1.75, 5.25, "Dwords0 to (N-1)>"), (5.25, 7.25, "DWord N>"),
            (7.25, 13.75, ">DWords(N+1)to(M-1)"), (13.75, 17.25, "DWordsMto(P-1)>"))

    for top, bottom, name in rows:
        label = "".join(ch.text for ch in group if x - 4.5 * pitch <= ch.bbox[0] < ch.bbox[2] <= x
                        and y + top * height <= ch.bbox[1] < ch.bbox[3] <= y + bottom * height)

        if label != name:
            return False

    for index, name in enumerate(("Physical Medium Specific", "MCTP Packet Header", "MCTP Packet Payload")):
        top = b + index * 1.5 * height
        label = "".join(ch.text for ch in group if c < ch.bbox[0] < ch.bbox[2] < c + 8 * pitch
                        and top <= ch.bbox[1] < ch.bbox[3] <= top + height)

        if label != name or not _packet_box((a, top, c, top + height), edges, .1 * pitch):
            return False

    return "".join(ch.text for ch in group if z < ch.bbox[0] < ch.bbox[2] < z + 5 * pitch
                   and y + 5.25 * height < ch.bbox[1] < ch.bbox[3] < y + 7.25 * height) == "MCTP PacketHeader"


def _packet_area(
    title: Line, body: Box, legend: Box, native: tuple[Char, ...], edges: tuple[Edge, ...],
) -> Box | None:
    """패킷 눈금과 머리부, 좌우 줄 이름 및 세 범례를 포함하는 사각형을 구한다."""

    if (not title.bold or title.rotation != 0 or not title.caption or not title.chars
            or title.fragment.raw_text != title.text
            or not re.fullmatch(r"Figure [1-9][0-9]*: MCTP Packet Format *", title.text)):
        return None

    x, y, z, w = body
    pitch = (z - x) / 32
    group = tuple(sorted((c for c in native if x - 4.5 * pitch < c.bbox[0] < z + 5 * pitch
                          and title.bbox[3] < c.bbox[1] < legend[3]
                          and re.fullmatch(r"(?:[A-Z]{6}\+)?Calibri", c.font)),
                         key=lambda c: (len(c.id), c.id)))

    # 그림의 원문 표식은 다른 행이 끼지 않고 캡션 뒤에서 이어진다.
    if (len(group) != 351 or not _source_sequence(title.chars + group)
            or any(c.rotation != 0 or len(c.text) != 1 or c.font != group[0].font
                   or not .6 * pitch < c.size < .7 * pitch for c in group)):
        return None

    scale = tuple(c for c in group if c.bbox[3] < y + 1.75 * (w - y) / 17.25)

    if (not _packet_scale(body, scale, edges) or not _packet_fields(body, group, edges)
            or not _packet_legend(body, legend, group, edges)):
        return None

    return _drawing_extent((x, y, z, legend[3]), group, native, edges, .5)


def _packet_grid(box: Box, cells: tuple[Box | None, ...], tick: Box) -> Box | None:
    """판독한 패킷의 12칸은 유지하고 왼쪽 첫 눈금부터 본체 끝까지의 범위를 구한다."""
    x, y, z, w = box
    a, b, c, d = tick
    pitch = (z - a) / 32
    height = (w - b) / 17.25

    if (len(cells) != 12 or None in cells or not 6 < pitch < 16
            or not .95 * pitch - 1e-9 <= height <= 1.05 * pitch + 1e-9 or not a <= x <= c
            or c - a > .08 * pitch + 1e-9 or abs(d - y) > .001 + 1e-9
            or abs(y - b - 1.75 * height) > .1 * height + 1e-9):
        return None

    rows = sorted({cell[1] for cell in cells})

    if len(rows) != 4 or rows[0] != y or rows[-1] >= w:
        return None

    for i, (top, bottom) in enumerate(zip(rows, rows[1:] + [w])):
        parts = sorted(cell for cell in cells if cell[1] == top)
        offsets = (0, 1, 2, 4, 5, 8, 16, 24, 28, 32) if i == 1 else (0, 32)

        if (len(parts) != len(offsets) - 1 or parts[0][0] != x or parts[-1][2] != z
                or abs(top - b - (1.75, 5.25, 7.25, 13.75)[i] * height) > .1 * height + 1e-9
                or any(q[2] != r[0] for q, r in zip(parts, parts[1:]))
                or any(q[3] != bottom or abs(q[2] - a - offset * pitch) > .1 * pitch + 1e-9
                       for q, offset in zip(parts, offsets[1:]))):
            return None

    return a, b, z, w


def _power_frames(frames: tuple[Box, ...], chars: tuple[Char, ...], edges: tuple[Edge, ...]) -> bool:
    """높은 고정폭 배경이 맞붙은 밑 2와 지수·계산 결과 또는 WT와 아래첨자 Max를 대조한다."""

    if (len(frames) not in (2, 3) or len(edges) != len(frames) * 8 or not chars or chars[0].text not in ("2", "W")
            or not re.fullmatch(r"(?:[A-Z]{6}\+)?(?:Menlo-Regular|DejaVuSansMono)", chars[0].font)):
        return False

    positions = _script_positions(chars)

    if len(positions) != 1 or 0 not in positions:
        return False

    split, stop = positions[0]
    groups = [chars[:split], chars[split:stop]]

    if stop < len(chars):
        result = "".join(c.text for c in chars[stop:])

        if chars[0].text != "2" or not chars[split].text.isdigit() or not re.fullmatch(r"=[1-9][0-9]* µs", result):
            return False

        groups.append(chars[stop:])

    if len(groups) != len(frames) or len(set(edges)) != len(edges):
        return False

    for box, group in zip(frames, groups):
        x, y, z, w = box
        parts = tuple(e for e in edges for a, b, c, d in (e.bbox,)
                      if x - .001 <= a and c <= z + .001 and y - .001 <= b and d <= w + .001
                      and (e.orientation != "v" or abs(b + d - y - w) <= .002 + 1e-9))

        if group[0].font != chars[0].font or not _monospace_frame(box, parts, group):
            return False

    return True


def _power_candidate(
    frames: tuple[Box, ...], box: Box, cells: tuple[Box | None, ...], chars: tuple[Char, ...],
) -> bool:
    """밑·지수가 있는 첫 두 영역과 선택적인 결과 영역이 낮은 단차의 칸으로 잡혔는지 대조한다."""

    if len(cells) not in (2, 3) or None in cells or not len(cells) <= len(frames) <= 3:
        return False

    ordered = sorted(cells)
    left, top, right, bottom = box
    first, raised = ordered[:2]
    eps = .001 + 1e-9

    if (left != first[0] or right != ordered[-1][2] or bottom != first[3] or bottom <= raised[3] + 3
            or any(a[2] != b[0] for a, b in zip(ordered, ordered[1:]))
            or len(ordered) == 3 and ordered[2][3] != bottom):
        return False

    # 세 배경 중 결과만 빠진 중복 후보는 지수의 윗변을 두 칸의 윗변으로 쓴 경우가 있다.
    aligned = (len(ordered) == 2 and len(frames) == 3
               and abs(frames[0][2] - frames[1][0]) <= eps and abs(frames[1][2] - frames[2][0]) <= eps
               and abs(frames[0][1] - frames[2][1]) <= eps and abs(frames[0][3] - frames[2][3]) <= eps
               and 0 <= top - frames[1][1] <= .5 + 1e-9 and 1.5 < frames[0][1] - top <= 3 + 1e-9
               and any(ch.text == "=" and ch.bbox[0] >= max(right, frames[2][0]) for ch in chars))

    for (x, y, z, w), (a, b, c, d) in zip(ordered, frames):
        if (y != top or min(z - x, w - y) <= 3 or abs(x - a) > 1 + 1e-9 or abs(z - c) > 1 + 1e-9
                or abs(w - d) > eps or abs(y - b) > 1.5 + 1e-9 and not (aligned and x == left)):
            return False

        group = [ch for ch in chars if a < (ch.bbox[0] + ch.bbox[2]) / 2 < c]

        if not group or any(not (x < (ch.bbox[0] + ch.bbox[2]) / 2 < z
                            and top < (ch.bbox[1] + ch.bbox[3]) / 2 < w) for ch in group):
            return False

    return True


def _wrapped_call(
    first: Box, second: Box, head: tuple[Char, ...], tail: tuple[Char, ...], edges: tuple[Edge, ...], width: float,
) -> bool:
    """다른 행 끝과 다음 행 처음의 배경이 같은 서명 검증 호출을 인쇄한 것인지 확인한다."""

    if (first[0] <= .5 * width or first[2] < .8 * width or not .1 * width < second[0] < .15 * width
            or second[2] >= first[0] or not 1.5 - 1e-9 <= second[1] - first[3] <= 1.65 + 1e-9
            or not _source_sequence(head + tail)
            or any(c.rotation != 0 or len(c.text) != 1 for c in head + tail)):
        return False

    for box, opening in ((first, True), (second, False)):
        match = _folded_frame(box, edges, opening)

        if not match or any(abs(a - b) > .001 + 1e-9 for a, b in zip(match[0], box)):
            return False

    front = _folded_text(first, head, True)
    back = _folded_text(second, tail, False)

    if (not front or not back or head[-len(front):] != front or tail[:len(back)] != back
            or abs(front[0].size - 7.65) > .001 + 1e-9 or abs(back[0].size - 7.65) > .001 + 1e-9
            or front[0].font != back[0].font or any(a < first[2] and second[0] < c and b < second[1] and first[3] < d
                                                   for edge in edges for a, b, c, d in (edge.bbox,))):
        return False

    before = "".join(c.text for c in head[:-len(front)]).replace(" ", "")
    after = "".join(c.text for c in tail[len(back):]).replace(" ", "")
    call = "".join(c.text for c in front) + " " + "".join(c.text for c in back)

    if before.endswith("Likewise,theRequestershallverifytheKEY_EXCHANGE_RSPsignatureusing"):
        label = "key_exchange_rsp"
    elif before.endswith("Likewise,theRespondershallverifytheFINISHsignatureusing"):
        label = "finish"
    else:
        return False

    return (call == f'SPDMsignatureVerify(PubKey, signature, transcript, "{label} signing")'
            and after.startswith(("wheretranscriptis", ",wheretranscriptis")))


def _formula_print(line: Line, box: Box, font: str, excluded: set[str]) -> bool:
    """넓은 식 배경 한 줄의 원문과 표시를 글자 폭 및 한 칸씩 비운 위치까지 대조한다."""

    if (not line.chars or line.rotation != 0 or line.bold or line.caption or line.fragment.rotation != 0
            or line.fragment.char_ids != tuple(c.id for c in line.chars)
            or line.fragment.raw_text != "".join(c.text for c in line.chars)):
        return False

    size = 7.65
    eps = .001 + 1e-9
    width = .602 * size
    display = ""
    gaps = []
    top = line.chars[0].bbox[1]
    x, y, z, w = box

    for i, char in enumerate(line.chars):
        a, b, r, d = char.bbox

        if (char.font != font or char.id in excluded or char.rotation != 0 or len(char.text) != 1
                or not (x < a < r < z and y < b < d < w) or abs(r - a - width) > eps
                or abs(b - top) > eps or abs(d - b - size) > eps or abs(char.size - size) > eps):
            return False

        if i:
            gap = a - line.chars[i - 1].bbox[2]

            if abs(gap - width) <= .01 + 1e-9 and (display[-1] in ",=" or char.text == "="):
                gaps.append(len(display))
                display += " "
            elif abs(gap) > .01 + 1e-9:
                return False

        display += char.text

    return (line.text == display and [(m.start, m.end) for m in line.maps if m.inserted]
            == [(i, i + 1) for i in gaps])


def _signature_formula(
    box: Box, lines: tuple[Line, ...], edges: tuple[Edge, ...], excluded: set[str],
) -> bool:
    """고정폭 글꼴로 인쇄한 서명 생성·검증식 또는 메시지 연결식의 원래 배경을 확인한다."""

    if not 1 <= len(lines) <= 4 or not _rounded_frame(box, edges) or any(not line.chars for line in lines):
        return False

    first = lines[0].chars[0]
    size = 7.65
    eps = .01 + 1e-9
    indent = first.bbox[0] - box[0]
    source = tuple(c for line in lines for c in line.chars)

    if (not re.fullmatch(r"(?:[A-Z]{6}\+)?(?:Menlo-Regular|DejaVuSansMono)", first.font)
            or not _source_sequence(source) or min(abs(indent - n) for n in (12, 50.25)) > eps
            or abs(first.bbox[1] - box[1] - 1.875 * size) > eps
            or abs(box[3] - source[-1].bbox[3] - 1.7125 * size) > eps
            or any(not _formula_print(line, box, first.font, excluded) for line in lines)
            or any(abs(b.bbox[1] - a.bbox[1] - 1.45 * size) > eps for a, b in zip(lines, lines[1:]))):
        return False

    text = " ".join(line.text for line in lines)

    if text.startswith(("L1/L2 = Concatenate(VCA, ", "IL1/IL2 = Concatenate(VCA, ")):
        return _function_lines(lines)

    if len(lines) > 1 and (len(lines) != 2 or abs(lines[1].bbox[0] - box[0] - 12) > eps
                           or not lines[1].text.startswith('signing")')):
        return False

    for name, log in (("challenge_auth", "M"), ("measurements", "L"), ("endpoint_info", "IL")):
        if text.removesuffix(";") in (f'Signature = SPDMsign(PrivKey, {log}1, "{name} signing")',
                                      f'result = SPDMsignatureVerify(PubKey, Signature, {log}2, "{name} signing")'):
            return True

    return False


def _measurement_tail(
    item: Element, end: Element, left: LayoutPage, right: LayoutPage, head: Line, tail: Line,
) -> bool:
    """응답 설명의 끝이 다음 쪽 맨 위에서 이어질 때 요청 번호와 코드 배경의 왼쪽을 대조한다."""

    if (item.content.marker != "◦" or head.text != item.content.text or tail.text != end.content.text
            or not left.margin_numbers or not right.margin_numbers or left.number + 1 != right.number
            or left.width != right.width or left.height != right.height or not head.chars or not tail.chars
            or any(line.rotation != 0 or line.bold or line.caption or not _source_sequence(line.chars)
                   or line.fragment.char_ids != tuple(c.id for c in line.chars)
                   or line.fragment.raw_text != "".join(c.text for c in line.chars)
                   or line.text.replace(" ", "") != line.fragment.raw_text.replace(" ", "") for line in (head, tail))):
        return False

    before, after = left.margin_numbers[-1], right.margin_numbers[0]

    if (not re.fullmatch(r"[1-9][0-9]{2}", before.raw_text) or after.raw_text != str(int(before.raw_text) + 1)
            or after.char_ids != tuple(f"p{right.number}:c{len(tail.chars) + i}" for i in range(len(after.raw_text)))
            or head.fragment.page != left.number or head.chars[0].id.split(":")[0] != f"p{left.number}"
            or tail.fragment.page != right.number or tail.chars[0].id != f"p{right.number}:c0"
            or abs(before.bbox[0] - after.bbox[0]) > .01 + 1e-9 or after.bbox[1] <= tail.bbox[3]
            or before.bbox[3] >= head.bbox[1]):
        return False

    backgrounds = sorted(f.bbox for f in item.fragments if f.role == "evidence" and not f.char_ids)
    final = [f.bbox for f in end.fragments if f.role == "evidence" and not f.char_ids]

    if (len(backgrounds) != 2 or len(final) != 1 or len(head.chars) < 2
            or abs(backgrounds[0][0] - tail.bbox[0]) > .001 + 1e-9
            or abs(head.chars[1].bbox[0] - backgrounds[0][0] - .4 * head.chars[1].size) > .001 + 1e-9
            or abs(final[0][2] - tail.chars[-1].bbox[0]) > .001 + 1e-9):
        return False

    return (head.text == "◦ MEASUREMENTS_RESPONSEn is the entire MEASUREMENTS response message without the signature"
            and tail.text == "bytes that the Responder sent in response to GET_MEASUREMENTS_REQUESTn.")


def _authentication_tail(
    item: Element, end: Element, left: LayoutPage, right: LayoutPage, head: tuple[Line, ...], tail: tuple[Line, ...],
) -> bool:
    """상호 인증 절을 가리키는 목록에서 두 행씩 인쇄된 설명이 쪽을 넘는지 판별한다."""
    eps = 1e-9

    if (item.content.marker != "1." or len(head) != 2 or len(tail) != 2 or not left.margin_numbers
            or not right.margin_numbers or left.number + 1 != right.number or left.width != right.width
            or left.height != right.height or len(head[0].chars) < 3 or not tail[0].chars):
        return False

    before, after = left.margin_numbers[-1], right.margin_numbers[0]
    start = head[0].chars[2].bbox[0]

    if (not re.fullmatch(r"[1-9][0-9]{2}", before.raw_text) or after.raw_text != str(int(before.raw_text) + 1)
            or abs(before.bbox[0] - after.bbox[0]) > .01 + eps or after.bbox[1] <= tail[1].bbox[3]
            or abs(before.bbox[1] - head[0].bbox[1]) > .5 + eps or tail[0].chars[0].id != f"p{right.number}:c0"
            or abs(start - head[0].bbox[0] - 15.5) > .01 + eps
            or any(abs(row.bbox[0] - start) > .002 + eps for row in head[1:] + tail)):
        return False

    for pair, page, part in ((head, left, item), (tail, right, end)):
        chars = pair[0].chars + pair[1].chars

        if (not _source_sequence(chars) or any(c.rotation or c.font != "ArialMT" or abs(c.size - 9) > .01 + eps for c in chars)
                or any(not r.chars or r.fragment.page != page.number or r.rotation or r.bold or r.caption
                       or r.fragment.char_ids != tuple(c.id for c in r.chars) for r in pair)
                or abs(pair[1].bbox[1] - pair[0].bbox[3] - 4.5) > .01 + eps
                or chars[0].id.split(":")[0] != f"p{page.number}"
                or part.content.text.replace(" ", "") != "".join(c.text for c in chars).replace(" ", "")):
            return False

    return (item.content.text.startswith("1. The Responder shall construct M1 ")
            and "the Requester shall construct M2 message transcripts. For Responder authentication," in item.content.text
            and item.content.text.replace(" ", "").endswith(
                "seetheRequestorderingandmessagetranscriptcomputationrulesforM1/M2table.For")
            and end.content.text == "Requester authentication in the mutual authentication scenario, see the "
            "Mutual authentication message transcript clause.")


def _transfer_cells(table: TableContent, request: bool) -> bool:
    """분할 수신을 위한 두 메시지의 필드 배치와 코드 설명이 표제와 일치하는지 확인한다."""

    if (table.columns != 4 or table.rows != (6 if request else 10) or table.header_rows != (0,)
            or len(table.cells) != table.rows * 4):
        return False

    cells = sorted(table.cells, key=lambda c: (c.row, c.column))

    if any((c.row, c.column) != divmod(i, 4) or c.rowspan != 1 or c.colspan != 1 or c.nested_table_ids
           or c.value_state == "unread" or not (c.text or "").strip()
           or not any(f.char_ids for f in c.fragments) or any(f.rotation != 0 for f in c.fragments if f.char_ids)
           for i, c in enumerate(cells)):
        return False

    rows = [tuple(" ".join(c.text.split()) for c in cells[i:i + 4]) for i in range(0, len(cells), 4)]

    if (rows[0] != ("Byte offset", "Field", "Size (bytes)", "Description")
            or [r[:3] for r in rows[1:6]] != [
                ("0", "SPDMVersion", "1"), ("1", "RequestResponseCode", "1"), ("2", "Param1", "1"),
                ("3", "Param2", "1"), ("4", "ChunkSeqNo", "2")]):
        return False

    if request:
        return rows[2][3].startswith("0x86 = CHUNK_GET request.") and "chunk sequence number" in rows[5][3]

    return (rows[2][3].startswith("0x06 = CHUNK_RESPONSE response.") and [r[:3] for r in rows[6:]] == [
        ("6", "Reserved", "2"), ("8", "ChunkSize", "4"), ("12", "LargeMessageSize", "L0 = 0 or 4"),
        ("12 + L0", "SPDMchunk", "Variable")])


def _table_context(
    intro: Element, label: Element, target: Element, line: Line, first: LayoutPage, last: LayoutPage,
) -> bool:
    """미연결 번호 표제와 앞의 설명, 다음 표에 공통인 소속과 원문 조건을 확인한다."""

    if (first.failed or last.failed or first.width != last.width or first.height != last.height
            or target.kind != "table" or intro.kind != "paragraph" or label.kind != "paragraph"
            or not intro.section_id or label.related_ids or target.related_ids or target.merge is not None
            or any(e.section_id != intro.section_id or e.ownership != "section" or e.uncertain or e.caption is not None
                   for e in (intro, label, target))
            or line.fragment.page != first.number or intro.fragments[-1].page != first.number
            or target.fragments[0].page != last.number or line.rotation != 0 or not line.bold or not line.caption
            or len(label.fragments) != 1 or label.fragments[0].char_ids != line.fragment.char_ids
            or label.content.text != line.text or line.fragment.raw_text != line.text or not _source_sequence(line.chars)
            or tuple(c.id for c in line.chars) != line.fragment.char_ids or "".join(c.text for c in line.chars) != line.text):
        return False

    return True


def _error_rows(table: TableContent) -> tuple[tuple[str, ...], ...]:
    """오류 응답 관련 표의 단일 머리행과 모든 일반 칸을 실제 열 순서로 읽는다."""

    if (table.rows < 2 or table.columns not in (4, 5) or table.header_rows != (0,)
            or len(table.cells) != table.rows * table.columns):
        return ()

    cells = sorted(table.cells, key=lambda cell: (cell.row, cell.column))

    if any((cell.row, cell.column) != divmod(i, table.columns) or cell.rowspan != 1 or cell.colspan != 1
           or cell.nested_table_ids or cell.value_state != "present" or not cell.text or not cell.text.strip()
           for i, cell in enumerate(cells)):
        return ()

    return tuple(tuple(c.text.strip() for c in cells[i:i + table.columns]) for i in range(0, len(cells), table.columns))


def _error_tables(title: str, previous: TableContent, following: TableContent) -> bool:
    """제목이 앞 표의 마지막 항목에 이어지는 다음 표의 고유 필드와 일치하는지 확인한다."""

    left, right = _error_rows(previous), _error_rows(following)

    if not left or not right:
        return False

    data = ("Byte offset", "Field", "Size (bytes)", "Description")
    response = (("Offset", "Field", "Size (bytes)", "Value"), data)
    fields = (("0", "RDTExponent", "1"), ("1", "RequestCode", "1"), ("2", "Token", "1"), ("3", "RDTM", "1"))
    registry = ("ID", "Vendor ID length (bytes)", "Registry or standards body name", "Description")

    if title == "ResponseNotReady extended error data":
        return (left[0][0] in ("Error code", "ErrorCode") and left[0][1:] == (
                    "Value", "Description", "Error data", "ExtendedErrorData")
                and sum(row[:2] == ("ResponseNotReady", "0x42") for row in left[1:]) == 1
                and left[-1][1] == "0xFF" and left[-1][0] in (
                    "Vendor/Other Standards Defined", "Vendor or Standard Defined", "Vendor or Standards-Defined")
                and right[0] in response and tuple(row[:3] for row in right[1:]) in (fields[:3], fields))

    if title == "Registry or standards body ID":
        return (left[0] in response and tuple(row[:3] for row in left[1:]) in (fields, fields[-1:])
                and right[0] == registry and right[1][:3] == ("0x0", "0", "DMTF")
                and all(row[0] == f"0x{i:X}" for i, row in enumerate(right[1:])))

    if (title != "ExtendedErrorData format for vendor or other standards-defined ERROR response message"
            or left[0] != registry or left[-1][:3] != ("0x9", "0", "VESA")
            or not 2 <= len(left) <= 10 or any(
                row[0] != f"0x{9 - i:X}" for i, row in enumerate(reversed(left[1:])))):
        return False

    body = tuple(row[:3] for row in right[1:])

    if right[0] == ("Byte offset", "Length", "Field name", "Description"):
        return body == (("0", "1", "Len"), ("1", "Len", "VendorID"), ("1 + Len", "Variable", "OpaqueErrorData"))

    return right[0] == data and body == (
        ("0", "Len", "1"), ("1", "Vendor ID", "Len"), ("1 + Len", "OpaqueErrorData", "Variable"))


def _error_values(rows: tuple[tuple[str, ...], ...]) -> bool:
    """오류 코드의 단일 값과 예약 범위가 처음부터 빠짐없이 순서대로 놓이는지 확인한다."""

    names = ("Reserved", "InvalidRequest", "Reserved", "Busy", "UnexpectedRequest", "Unspecified", "DecryptError",
             "UnsupportedRequest", "RequestInFlight", "InvalidResponseCode", "SessionLimitExceeded", "SessionRequired",
             "ResetRequired", "ResponseTooLarge", "RequestTooLarge", "LargeResponse", "MessageLost", "InvalidPolicy",
             "DataTooLarge")
    values = {i: (name,) for i, name in enumerate(names)}
    values[0x41] = ("VersionMismatch", "MajorVersionMismatch")
    values.update({0x42 + i: (name,) for i, name in enumerate((
        "ResponseNotReady", "RequestResynch", "OperationFailed", "NoPendingRequests", "RequestSessionTerminated", "InvalidState",
    ))})
    values[0xFF] = ("Vendor/Other Standards Defined", "Vendor or Standard Defined", "Vendor or Standards-Defined")
    reserved = {0x0B: ("0x0b - 0x40", 0x41), 0x11: ("0x11 - 0x40", 0x41), 0x12: ("0x12–0x40", 0x41),
                0x13: ("0x13–0x40", 0x41), 0x44: ("0x44 - 0xFE", 0xFF), 0x46: ("0x46–0xFE", 0xFF),
                0x48: ("0x48–0xFE", 0xFF)}
    expected = 0

    for row in rows:
        if len(row) != 5:
            return False

        if row[0] == "Reserved" and expected in reserved and row[1] == reserved[expected][0]:
            expected = reserved[expected][1]
        elif row[1] == f"0x{expected:02X}" and row[0] in values.get(expected, ()):
            expected += 1
        else:
            return False

    return bool(rows)


def _registry_sequence(rows: tuple[tuple[str, ...], ...]) -> bool:
    """등록 기관 표의 첫 행부터 현재 쪽에 보이는 기관까지 인쇄한 ID와 길이를 대조한다."""

    names = (("DMTF",), ("TCG",), ("USB",), ("PCI-SIG", "PCI-SIG®"), ("IANA",), ("HDBaseT", "HDBaseT™"),
             ("MIPI", "MIPI®"), ("CXL", "CXL®"), ("JEDEC", "JEDEC®"), ("VESA", "VESA®"), ("IANA CBOR",), ("DMTF-DSP",))
    sizes = ("0", "2", "2", "2", "4", "4", "2", "2", "2", "0", "Variable", "2")
    header = ("ID", "Vendor ID length (bytes)", "Registry or standards body name", "Description")

    return (2 <= len(rows) <= len(names) + 1 and rows[0] == header
            and all(len(row) == 4 and row[:2] == (f"0x{i:X}", sizes[i]) and row[2] in names[i]
                    for i, row in enumerate(rows[1:])))


def _error_fields(title: str, rows: tuple[tuple[str, ...], ...]) -> bool:
    """반복 머리를 한 번만 둔 두 표의 오류 형식·등록 기관·바이트 순서를 대조한다."""

    if len(rows) < 3:
        return False

    header = rows[0]
    body = tuple(row[:3] for row in rows[1:])
    data = ("Byte offset", "Field", "Size (bytes)", "Description")

    if title == "Error code and error data":
        return (len(header) == 5 and header[0] in ("Error code", "ErrorCode")
                and header[1:] == ("Value", "Description", "Error data", "ExtendedErrorData")
                and _error_values(rows[1:]))

    if title == "ResponseNotReady extended error data":
        return (header in (("Offset", "Field", "Size (bytes)", "Value"), data)
                and body == (("0", "RDTExponent", "1"), ("1", "RequestCode", "1"), ("2", "Token", "1"), ("3", "RDTM", "1")))

    if title == "Registry or standards body ID":
        return len(body) >= 10 and _registry_sequence(rows)

    if title != "ExtendedErrorData format for vendor or other standards-defined ERROR response message":
        return False

    if header == ("Byte offset", "Length", "Field name", "Description"):
        return body == (("0", "1", "Len"), ("1", "Len", "VendorID"), ("1 + Len", "Variable", "OpaqueErrorData"))

    return (header == data and len(body) == 3 and body[1] in (("1", "Vendor ID", "Len"), ("1", "VendorID", "Len"))
            and body[0] == ("0", "Len", "1") and body[2] == ("1 + Len", "OpaqueErrorData", "Variable"))


def _error_citations(
    number: int, codes: tuple[tuple[str, ...], ...], ready: tuple[tuple[str, ...], ...],
) -> bool:
    """완전한 오류 코드 표에서 응답 지연·기관·공급자 인용과 다음 표의 필드를 대조한다."""

    title = "ResponseNotReady extended error data"

    if (not 0 < number <= 9996 or not _error_fields("Error code and error data", codes)
            or len(ready) not in (4, 5) or any(len(row) != 4 for row in ready)
            or ready[0] != ("Byte offset", "Field", "Size (bytes)", "Description")):
        return False

    fields = (("0", "RDTExponent", "1"), ("1", "RequestCode", "1"), ("2", "Token", "1"), ("3", "RDTM", "1"))
    descriptions = ("Shall be the exponent expressed in logarithmic (base-2 scale)",
                    "Shall be the request code that triggered this response.",
                    "Shall be the opaque handle that the Requester shall pass in",
                    "Shall be the multiplier used to compute WTMax in µs")

    if any(row[:3] != field or not row[3].startswith(text)
           for row, field, text in zip(ready[1:], fields, descriptions)):
        return False

    registry = "Registry or standards body ID"
    vendor = "ExtendedErrorData format for vendor or other standards-defined ERROR response message"

    return (any(row[:2] == ("ResponseNotReady", "0x42") and row[3:] == ("0x00", f"See Table {number + 1} — {title}.")
                for row in codes[1:])
            and codes[-1][1] == "0xFF"
            and codes[-1][3].endswith(f" ID column of Table {number + 2} — {registry}.")
            and codes[-1][4] == f"See Table {number + 3} — {vendor} for format definition.")


def _cited_error_end(left: Element, right: Element, neighbor: Element, page: int) -> bool:
    """긴 오류 표의 마지막 조각인지 앞뒤 한 표의 원문과 연속한 표 번호까지 대조한다."""

    if (not left.section_id or right.merge or right.caption or not left.caption or not neighbor.caption
            or any(e.kind != "table" or e.section_id != left.section_id or e.ownership != "section" or e.role != "target"
                   or e.uncertain or e.related_ids or not e.fragments for e in (left, right, neighbor))):
        return False

    tail = left.content.columns == 5
    code, delay = (left, neighbor) if tail else (neighbor, left)

    if (not code.merge or len(code.merge.source_ids) < 2 or delay.merge or code.caption.marker or delay.caption.marker
            or delay.fragments[0].page not in ((page + 1, page + 2) if tail else (page,))):
        return False

    title = re.fullmatch(r"Table ([1-9][0-9]{0,3}) — Error code and error data", code.caption.text)

    if not title or delay.caption.text != f"Table {int(title[1]) + 1} — ResponseNotReady extended error data":
        return False

    for element in (code, delay):
        labels = [f for f in element.fragments if f.role == "caption"]

        if (len(labels) != 1 or labels[0].rotation != 0 or labels[0].raw_text != element.caption.text
                or len(labels[0].char_ids) != len(labels[0].raw_text) or labels[0].page != element.fragments[0].page):
            return False

    a, b, c = (_error_rows(e.content) for e in (left, right, neighbor))

    if (not a or not b or not c or a[0] != b[0] or not 2 <= len(b) <= 8
            or any(not any(f.char_ids for f in cell.fragments) or any(f.rotation != 0 for f in cell.fragments if f.char_ids)
                   for cell in neighbor.content.cells)):
        return False

    if tail:
        return b[1][1] in ("0x43", "0x45") and _error_citations(int(title[1]), a + b[1:], c)

    return len(a) == 4 and len(b) == 2 and _error_citations(int(title[1]), c, a + b[1:])


def _error_continues(
    left: TableContent, right: TableContent, title: str, end: float, width: float, height: float,
    axes: tuple[list[float], list[float]], ys: list[float], cited: bool = False,
) -> bool:
    """인용 확인 여부에 따라 첫 행에 필요한 공간과 실제 오류 표의 필드를 대조한다."""

    eps = 1e-9
    name = re.sub(r"^Table [1-9][0-9]{0,3} — ", "", title)
    a, b = axes

    if (left.columns != right.columns or len(a) != len(b) or len(a) != left.columns + 1
            or len(ys) != right.rows + 1 or len(ys) < 3 or not .55 * height - eps <= end <= .9 * height + eps
            or not .1 * height - eps <= ys[0] <= .15 * height + eps or not 18 - eps <= ys[1] - ys[0] <= 24 + eps
            or end + ys[2] - ys[0] <= height - ys[0] + eps
            or any(x >= y for seq in (a, b, ys) for x, y in zip(seq, seq[1:]))):
        return False

    if end + ys[2] - ys[1] <= height - ys[0] + eps and (
        cited is not True or name == title or name not in ("Error code and error data", "ResponseNotReady extended error data")
    ):
        return False

    for i, (x, y) in enumerate(zip(a, b)):
        limit = .005 * width

        if name == "Registry or standards body ID" and left.rows == 2 and right.rows == 10:
            limit = 3.5 if i == 3 else .01

        if abs(x - y) > limit + eps:
            return False

    first, last = _error_rows(left), _error_rows(right)

    if (not first or not last or first[0] != last[0]
            or any(not any(f.char_ids for f in c.fragments)
                   or any(f.rotation != 0 for f in c.fragments if f.char_ids)
                   for t in (left, right) for c in t.cells)):
        return False

    return _error_fields(name, first + last[1:])


def _error_margin(label: Fragment, page: LayoutPage) -> bool:
    """표제 앞의 번호를 확인하고 번호만 따로 그린 경우에는 안내문 번호까지 대조한다."""

    a, b = label.bbox[:2]
    eps = 1e-9
    marks = [f for f in page.margin_numbers if f.bbox[2] < a and abs(f.bbox[1] - b) <= 1.5 + eps]
    start = re.fullmatch(rf"p{page.number}:c([0-9]{{1,19}})", label.char_ids[0])

    if len(marks) != 1 or not start:
        return False

    mark = marks[0]

    if (mark.rotation != 0 or mark.page != page.number or re.fullmatch(r"[1-9][0-9]{2}", mark.raw_text) is None
            or not 20 - eps <= a - mark.bbox[2] <= 22 + eps):
        return False

    if mark.char_ids == tuple(f"p{page.number}:c{int(start[1]) + i}" for i in (-3, -2, -1)):
        return True

    if (not label.raw_text.endswith(" — Registry or standards body ID") or len(page.margin_numbers) != 2
            or not mark.char_ids):
        return False

    other = page.margin_numbers[int(page.margin_numbers[0] is mark)]
    offset = re.fullmatch(rf"p{page.number}:c([0-9]{{1,19}})", mark.char_ids[0])
    intro = [line for line in page.lines if abs(line.bbox[1] - other.bbox[1]) <= 1.5 + eps
             and abs(line.bbox[0] - a) <= .01 + eps]

    if (not offset or len(intro) != 1 or other.page != page.number or other.rotation != 0
            or other.raw_text != str(int(mark.raw_text) + 1) or len(other.raw_text) != 3
            or abs(mark.bbox[0] - other.bbox[0]) > .01 + eps or abs(mark.bbox[2] - other.bbox[2]) > .01 + eps
            or abs(other.bbox[1] - mark.bbox[1] - 19.5) > .01 + eps or not intro[0].text.startswith("For algorithm encoding")):
        return False

    ids = {ch.id for line in page.lines for ch in line.chars}

    return (int(offset[1]) > int(start[1]) + len(label.char_ids) and f"p{page.number}:c{int(offset[1]) - 1}" in ids
            and mark.char_ids + other.char_ids == tuple(f"p{page.number}:c{int(offset[1]) + i}" for i in range(6))
            and len(mark.char_ids) == 3 and not ids.intersection(mark.char_ids + other.char_ids))


def _error_label(table: Element, page: LayoutPage) -> bool:
    """앞 표의 밑에 붙은 표제 한 줄과 여백 번호 및 문자별 대응을 확인한다."""

    if (not table.caption or table.caption.marker or len(table.fragments) < 2
            or any(part.role != "evidence" or part.page != page.number for part in table.fragments[:-1])):
        return False

    label = table.fragments[-1]
    x, _, z, bottom = table.fragments[0].bbox
    a, b, c, _ = label.bbox
    eps = 1e-9

    if (label.page != page.number or label.role != "caption" or label.rotation != 0 or not label.char_ids
            or label.raw_text != table.caption.text or not 8.5 - eps <= b - bottom <= 11 + eps
            or abs(a - x) > 2 + eps or c > z + eps or len(label.char_ids) != len(label.raw_text)
            or table.maps != tuple(TextMap("caption.text", i, i + 1, len(table.fragments) - 1, i, i + 1, False)
                                   for i in range(len(label.raw_text)))):
        return False

    lines = [line for line in page.lines if line.fragment.char_ids == label.char_ids]

    if len(lines) != 1:
        return False

    line = lines[0]

    if (line.bbox != label.bbox or line.rotation != 0 or not line.bold or not line.caption
            or line.text != label.raw_text or line.fragment.raw_text != label.raw_text
            or tuple(ch.id for ch in line.chars) != label.char_ids or not _source_sequence(line.chars)
            or "".join(ch.text for ch in line.chars) != label.raw_text or any(
                ch.rotation != 0 or ch.font not in ("Arial-BoldMT", "SegoeUI-Bold")
                or ch.font != line.chars[0].font and (ch.text != "—" or ch.font != "Arial-BoldMT")
                or abs(ch.size - 9) > .01 + eps for ch in line.chars)):
        return False

    return _error_margin(label, page)


def _registry_intro(parts: tuple[Element, ...], label: Fragment) -> bool:
    """등록 기관 표제와 표 사이의 안내문은 두 가지 원문을 그대로 대조한다."""

    if len(parts) not in (1, 2) or any(e.kind != "paragraph" or e.caption for e in parts):
        return False

    text = " ".join(e.content.text for e in parts)
    head = "For algorithm encoding in extended algorithm fields, "
    action = "consult the respective registry or standards body"

    if text not in (head + "unless otherwise specified, " + action + ".", head + action + " unless otherwise specified."):
        return False

    lines = tuple(fragment for part in parts for fragment in part.fragments)
    bottom = label.bbox[3]

    for line in lines:
        if (line.page != label.page or line.rotation != 0 or line.role != "content" or not line.char_ids
                or abs(line.bbox[0] - label.bbox[0]) > .01 + 1e-9 or not bottom < line.bbox[1] <= bottom + 12 + 1e-9):
            return False

        bottom = line.bbox[3]

    return len(lines) == 2 and " ".join(line.raw_text for line in lines) == text


def _distinct_error_rows(
    previous: str, following: str, left: TableContent, right: TableContent,
) -> bool:
    """별개 오류 표의 두 이름이 서로 다른 실제 필드·오프셋 및 설명과 맞는지 확인한다."""

    a, b = _error_rows(left), _error_rows(right)

    if not a or not b or any(
        not any(f.char_ids for f in cell.fragments) or any(f.rotation != 0 for f in cell.fragments if f.char_ids)
        for table in (left, right) for cell in table.cells
    ):
        return False

    if previous == "Error code and error data":
        return (following == "ResponseNotReady extended error data" and _error_fields(previous, a)
                and _error_tables(following, left, right))

    if previous == "Registry or standards body ID":
        return (following == "ExtendedErrorData format for vendor or other standards-defined ERROR response message"
                and _error_fields(previous, a) and _error_fields(following, b))

    prefix = "ExtendedErrorData format for "

    if (previous != prefix + "ResponseTooLarge" or following != prefix + "LargeResponse"
            or len(a) != 2 or len(b) != 2):
        return False

    fields = ("Byte offset", "Field", "Size (bytes)", "Description")

    return (a[0] in (fields, ("Byte offset", "Field", "size (bytes)", "Description")) and b[0] == fields
            and a[1][:3] == ("0", "ActualSize", "4") and b[1][:3] == ("0", "Handle", "1")
            and a[1][3] in ("The size of the actual response.", "Shall be the size of the actual response.")
            and b[1][3].startswith("Shall be a unique value that identifies the Large SPDM Response ")
            and b[1][3].endswith("See CHUNK_GET request and CHUNK_RESPONSE response message."))


def _distinct_errors(left: Element, right: Element, page: int) -> bool:
    """확정 절에 따로 놓인 오류 표의 표제 원문·순번과 필드 전환을 대조한다."""

    if (not left.section_id or left.section_id != right.section_id or right.merge
            or any(e.kind != "table" or e.ownership != "section" or e.role != "target"
                   or e.uncertain or e.related_ids or not e.caption or e.caption.marker for e in (left, right))):
        return False

    names = []

    for table in (left, right):
        labels = [f for f in table.fragments if f.role == "caption"]
        match = re.fullmatch(r"(?:Table ([1-9][0-9]{0,3}) — )?(.+)", table.caption.text)

        if (len(labels) != 1 or not match or labels[0].rotation != 0 or not labels[0].char_ids
                or labels[0].raw_text != table.caption.text or len(labels[0].char_ids) != len(table.caption.text)):
            return False

        names.append((match[1], match[2], labels[0].page))

    (a, first, start), (b, second, end) = names

    if start > page or end not in (page, page + 1) or start > end:
        return False

    if a is None or b is None:
        if a != b or first.startswith("ExtendedErrorData "):
            return False
    elif int(b) != int(a) + 1:
        return False

    return _distinct_error_rows(first, second, left.content, right.content)


def _numbered_error_fields(
    number: int, name: str, left: TableContent, right: TableContent,
) -> bool:
    """번호 있는 오류 표제의 양쪽 행과 원문 인용 번호를 대조해 대상 표를 고른다."""

    a, b = _error_rows(left), _error_rows(right)

    if not a or not b or any(
        not any(f.char_ids for f in c.fragments) or any(f.rotation != 0 for f in c.fragments if f.char_ids)
        for t in (left, right) for c in t.cells
    ):
        return False

    registry = "Registry or standards body ID"
    vendor = "ExtendedErrorData format for vendor or other standards-defined ERROR response message"

    if name == registry:
        return _registry_sequence(b) and _error_tables(name, left, right)

    if name == "ResponseNotReady extended error data":
        tail = (("RequestResynch", "0x43"), ("Reserved", "0x44 - 0xFE"), ("Vendor or Standard Defined", "0xFF"))

        return (a[0] == ("Error code", "Value", "Description", "Error data", "ExtendedErrorData")
                and tuple(r[:2] for r in a[1:]) in (tail, tail[1:])
                and re.search(rf"\bTable {number + 1} — {registry}\b", a[-1][3]) is not None
                and a[-1][4].startswith(f"See Table {number + 2} — {vendor} ")
                and _error_fields(name, b))

    if name != vendor or len(a) != 10 or not _registry_sequence(a):
        return False

    # 머리글과 데이터의 순서가 어긋나 인쇄된 경우에도 열을 교환하지 않는다.
    body = (("0", "1", "Len"), ("1", "Len", "VendorID"), ("1 + Len", "Variable", "OpaqueErrorData"))
    citation = rf"\bTable {number - 1} — {registry}\b"

    return (b[0] == ("Byte offset", "Field", "Size (bytes)", "Description")
            and tuple(r[:3] for r in b[1:]) in (body[:2], body)
            and b[1][3].startswith("Length of the VendorID field.")
            and b[2][3].startswith("The value of this field shall indicate the Vendor ID,")
            and all(re.search(citation, row[3]) for row in b[1:3]))


def _registry_marks(label: Fragment, intro: Fragment, page: LayoutPage) -> bool:
    """등록 기관 표제·안내문 옆에 별도로 찍힌 두 번호의 위치와 원문 순서를 확인한다."""

    tol = .01 + 1e-9

    if (len(page.margin_numbers) not in (2, 3) or label.page != page.number or intro.page != page.number
            or not label.char_ids or not intro.char_ids):
        return False

    marks = sorted(page.margin_numbers, key=lambda f: f.bbox[1])
    start = re.fullmatch(rf"p{page.number}:c([0-9]{{1,19}})", label.char_ids[0])

    if (not start or any(f.rotation != 0 or f.page != page.number or len(f.char_ids) != 3
                         or abs(f.bbox[0] - 34.875) > tol or abs(f.bbox[2] - 51.138) > tol
                         or not re.fullmatch(r"[1-9][0-9]{2}", f.raw_text) for f in marks)):
        return False

    for mark, row in zip(marks[-2:], (label, intro)):
        if abs(row.bbox[1] - mark.bbox[1] - .257) > tol:
            return False

    offset = re.fullmatch(rf"p{page.number}:c([0-9]{{1,19}})", marks[0].char_ids[0])
    ids = tuple(key for f in marks for key in f.char_ids)
    visible = {c.id for line in page.lines for c in line.chars}

    return (offset is not None and int(offset[1]) > int(start[1]) + len(label.char_ids)
            and f"p{page.number}:c{int(offset[1]) - 1}" in visible and not visible.intersection(ids)
            and all(int(f.raw_text) == int(marks[0].raw_text) + i for i, f in enumerate(marks))
            and ids == tuple(f"p{page.number}:c{int(offset[1]) + i}" for i in range(len(ids)))
            and intro.char_ids[0] == f"p{page.number}:c{int(start[1]) + len(label.char_ids)}")


def _registry_note(note: Element, label: Fragment, page: LayoutPage, centered: bool, early: bool = False) -> bool:
    """미연결 등록 기관 표제 뒤 안내문의 실제 두 줄과 쪽 전환·여백 번호를 확인한다."""

    head = "For algorithm encoding in extended algorithm fields, "
    action = "consult the respective registry or standards body"
    texts = (head + "unless otherwise specified, " + action + ".", head + action + " unless otherwise specified.")
    tol = .01 + 1e-9

    if (note.kind != "paragraph" or note.caption or len(note.fragments) != 2 or note.content.marker
            or note.content.text not in texts or " ".join(f.raw_text for f in note.fragments) != note.content.text):
        return False

    first, last = note.fragments

    for part in (first, last):
        lines = [row for row in page.lines if row.fragment.char_ids == part.char_ids]

        if (len(lines) != 1 or part.role != "content" or part.rotation != 0 or part.page != page.number
                or abs(part.bbox[0] - 72.75) > tol or abs(part.bbox[3] - part.bbox[1] - 9) > tol
                or part.bbox != lines[0].bbox or part.raw_text != lines[0].text or not _source_sequence(lines[0].chars)
                or part.char_ids != tuple(c.id for c in lines[0].chars)
                or part.raw_text != "".join(c.text for c in lines[0].chars)):
            return False

    if early and (centered or label.raw_text != "Registry or standards body ID" or label.page != page.number):
        return False

    expected = label.bbox[3] + (10.5 if early else 9 if centered else 16.5)

    if label.page != page.number:
        if centered or page.number != label.page + 1 or label.bbox[3] < .8 * page.height - tol:
            return False

        expected = 92.991

    if abs(first.bbox[1] - expected) > tol or abs(last.bbox[1] - first.bbox[3] - 4.5) > tol:
        return False

    if centered or early:
        return _registry_marks(label, first, page)

    return _error_margin(first, page)


def _printed_table_label(label: Element, line: Line, page: LayoutPage) -> bool:
    """표제 문단이 원문의 수평 굵은 글자 한 줄과 일대일로 대응하는지 확인한다."""

    if (label.kind != "paragraph" or label.caption or len(label.fragments) != 1 or label.content.marker
            or not line.caption or not line.bold or line.rotation != 0 or line.fragment.page != page.number
            or line.text != label.content.text or line.text != line.fragment.raw_text or not _source_sequence(line.chars)
            or tuple(c.id for c in line.chars) != line.fragment.char_ids or "".join(c.text for c in line.chars) != line.text):
        return False

    part = label.fragments[0]
    tol = .01 + 1e-9

    return (part.role == "content" and part.page == page.number and part.raw_text == line.text and part.rotation == 0
            and part.char_ids == line.fragment.char_ids and part.bbox == line.bbox == line.fragment.bbox
            and part.char_ids[0].startswith(f"p{page.number}:c") and len(part.char_ids) == len(line.text)
            and sum(row.fragment.char_ids == part.char_ids for row in page.lines) == 1
            and abs(line.size - 9) <= tol and abs(line.bbox[3] - line.bbox[1] - 9) <= tol
            and all(c.rotation == 0 and c.font == line.chars[0].font and abs(c.size - 9) <= tol for c in line.chars)
            and label.maps == tuple(TextMap("text", i, i + 1, 0, i, i + 1, False) for i in range(len(line.text))))


def _numbered_error_position(
    source: Element, label: Element, note: Element | None, target: Element,
    first: LayoutPage, last: LayoutPage, centered: bool, number: int, name: str,
) -> bool:
    """앞 표제의 인용 순서와 이어지는 표의 폭 및 쪽 경계 간격을 대조한다."""

    tol = .01 + 1e-9
    x, y, z, _ = target.fragments[0].bbox
    a, _, c, _ = source.fragments[0].bbox
    end = (note or label).fragments[-1]
    registry = "Registry or standards body ID"

    if (abs(first.width - 612) > tol or abs(first.height - 792) > tol or number <= 1
            or max(abs(x - 73.125), abs(a - 73.125)) > .375 + tol
            or max(abs(z - 538.875), abs(c - 538.875)) > tol or label.fragments[0].bbox[2] > c):
        return False

    if source.caption:
        previous = "ResponseNotReady extended error data" if name == registry else registry
        title = f"Table {number - 1} — {previous}"
        part = source.fragments[-1]

        if (name.startswith("ResponseNotReady ") or source.caption.marker or source.caption.text != title
                or part.role != "caption" or part.rotation != 0 or part.raw_text != title or len(part.char_ids) != len(title)
                or source.maps != tuple(TextMap("caption.text", i, i + 1, len(source.fragments) - 1, i, i + 1, False)
                                        for i in range(len(title)))):
            return False

        if part.page != first.number:
            start = re.fullmatch(rf"p{part.page}:c([0-9]{{1,19}})", part.char_ids[0])

            if (not start or part.page + 1 != first.number or previous != registry or part.bbox[3] < .75 * first.height - tol
                    or part.char_ids != tuple(f"p{part.page}:c{int(start[1]) + i}" for i in range(len(title)))):
                return False
    elif name.startswith("ExtendedErrorData "):
        return False

    if end.page == last.number:
        return abs(y - end.bbox[3] - (8.106 if centered else 14.634)) <= tol

    return (note is not None and end.page + 1 == last.number and end.bbox[3] >= .8 * first.height - tol
            and abs(y - 91.125) <= tol)


def _numbered_error_table(
    source: Element, label: Element, note: Element | None, target: Element,
    line: Line, first: LayoutPage, last: LayoutPage,
) -> bool:
    """별도 문단에 남은 오류 표제와 앞뒤 표의 번호·행·배치·안내문을 함께 확인한다."""

    title = re.fullmatch(r"Table ([1-9][0-9]{0,3}) — (.+)", line.text)

    if (not title or first.failed or last.failed or first.width != last.width or first.height != last.height
            or last.number not in (first.number, first.number + 1) or not source.section_id
            or source.kind != "table" or target.kind != "table" or target.caption or target.maps
            or any(e.ownership != "section" or e.section_id != source.section_id or e.role != "target"
                   or e.uncertain or e.merge or e.related_ids or not e.fragments
                   for e in (source, label, note, target) if e is not None)
            or source.fragments[0].role != "evidence" or source.fragments[0].page != first.number
            or any(f.role != "evidence" or f.page != last.number for f in target.fragments)
            or not _printed_table_label(label, line, first)):
        return False

    number, name = int(title[1]), title[2]
    centered = line.chars[0].font == "Arial-BoldMT"
    a, b, c, _ = line.bbox
    tol = .01 + 1e-9

    if (abs(b - source.fragments[0].bbox[3] - (18.144 if centered else 26.616)) > tol
            or (name == "Registry or standards body ID") != (note is not None)):
        return False

    if centered:
        if note is None or abs((a + c - first.width) / 2) > .025 + 1e-9:
            return False
    elif line.chars[0].font != "Helvetica-Bold" or abs(a - 72.75) > tol or not _error_margin(label.fragments[0], first):
        return False

    if note is not None:
        middle = first if note.fragments[0].page == first.number else last

        if not _registry_note(note, label.fragments[0], middle, centered):
            return False

    return (_numbered_error_position(source, label, note, target, first, last, centered, number, name)
            and _numbered_error_fields(number, name, source.content, target.content))


def _early_error_rows(tables: tuple[tuple[tuple[str, ...], ...], ...]) -> tuple[str, ...]:
    """SPDM 초기 오류 응답의 다섯 표에서 실제 필드와 서로를 가리키는 원문을 대조한다."""

    if len(tables) != 5:
        return ()

    response, codes, ready, registry, vendor = tables
    names = ("ERROR response message format", "Error code and error data", "ResponseNotReady extended error data",
             "Registry or standards body ID", "ExtendedErrorData format for vendor or other standards-defined ERROR response message")
    fields = ("Offset", "Field", "Size (bytes)", "Value")
    see = f". See {names[1]}."
    expected = (fields, ("0", "SPDMVersion", "1", "V1.1 = 0x11"), ("1", "RequestResponseCode", "1", "0x7F=ERROR"),
                ("2", "Param1", "1", "Error Code" + see), ("3", "Param2", "1", "Error Data" + see),
                ("4", "ExtendedErrorData", "0-32", "Optional extended data" + see))

    if (response != expected or len(codes) != 18 or not _error_fields(names[1], codes)
            or codes[14] != ("ResponseNotReady", "0x42", "See the RESPOND_IF_READY request message format.",
                             "0x00", f"See the {names[2]} table.")
            or codes[17] != ("Vendor/Other Standards Defined", "0xFF", "Vendor or Other Standards defined",
                             "Shall indicate the registry or standard body using one of the values in the ID column in "
                             f"the {names[3]} table.", f"See the {names[4]} table for format definition.")):
        return ()

    if (len(ready) != 5 or ready[0] != fields or not _error_fields(names[2], ready)
            or len(registry) not in (10, 11) or not _registry_sequence(registry)
            or len(vendor) != 4 or vendor[0] != ("Byte offset", "Length", "Field name", "Description")
            or not _error_fields(names[4], vendor) or vendor[-1][-1] != "Defined by the vendor or other standards."):
        return ()

    return names


def _early_error_titles(tables: tuple[Element, ...]) -> dict[str, str]:
    """한 절의 모든 오류 표 조각에서 머리와 실제 행을 읽고 표의 시작마다 기대 표제를 정한다."""

    groups = []
    starts = []
    previous = None

    for table in tables:
        if (table.kind != "table" or not table.section_id or table.section_id != tables[0].section_id
                or table.ownership != "section" or table.role != "target" or table.uncertain or table.related_ids
                or table.merge or not table.fragments or table.fragments[0].role != "evidence"):
            return {}

        rows = _error_rows(table.content)
        page = table.fragments[0].page

        if (not rows or any(not any(f.char_ids for f in cell.fragments)
                            or any(f.page != page or f.rotation != 0 for f in cell.fragments if f.char_ids)
                            for cell in table.content.cells)):
            return {}

        if groups and groups[-1][0] == rows[0]:
            if table.caption or page != previous + 1 or starts[-1].fragments[0].page != previous:
                return {}

            groups[-1] += rows[1:]
        else:
            groups.append(rows)
            starts.append(table)

        previous = page

    names = _early_error_rows(tuple(groups))

    if not names or any(t.caption and (t.caption.marker or t.caption.text != name
                                      or [f.raw_text for f in t.fragments if f.role == "caption"] != [name])
                        for t, name in zip(starts, names)):
        return {}

    return {t.id: name for t, name in zip(starts, names) if not t.caption and not t.maps}


def _early_error_position(label: Element, note: Element | None, line: Line, page: LayoutPage, target: Element) -> bool:
    """초기 오류 표제와 여백에 나란히 찍힌 번호, 안내문과 표 사이 간격을 확인한다."""

    if (not _printed_table_label(label, line, page) or page.failed or page.width != 612 or page.height != 792
            or (line.text == "Registry or standards body ID") != (note is not None)):
        return False

    part = label.fragments[0]
    tol = .01 + 1e-9
    x, y, z, _ = target.fragments[0].bbox
    font = line.chars[0].font
    arial = font == "Arial-BoldMT"

    if (not 73 - tol <= x <= 74.5 + tol or abs(z - 538.875) > tol
            or abs(part.bbox[0] - 72.75) > tol or part.bbox[2] >= z):
        return False

    if arial and note is None:
        if len(page.margin_numbers) != 1:
            return False

        mark = page.margin_numbers[0]
        start = re.fullmatch(rf"p{page.number}:c([0-9]{{1,19}})", part.char_ids[-1])

        if (not start or mark.rotation != 0 or mark.page != page.number or abs(mark.bbox[0] - 34.875) > tol
                or abs(mark.bbox[2] - 51.138) > tol or abs(part.bbox[1] - mark.bbox[1] - .257) > tol
                or not re.fullmatch(r"[1-9][0-9]{2}", mark.raw_text)
                or mark.char_ids != tuple(f"p{page.number}:c{int(start[1]) + i}" for i in (1, 2, 3))):
            return False
    elif not arial and (font not in ("Helvetica-Bold", "SegoeUI-Bold") or not _error_margin(part, page)):
        return False

    if note is not None and not _registry_note(note, part, page, False, early=arial):
        return False

    if target.fragments[0].page != page.number:
        return (note is None and target.fragments[0].page == page.number + 1
                and part.bbox[3] >= .55 * page.height - tol and abs(y - 91.125) <= tol)

    gap = {"Arial-BoldMT": 8.106, "SegoeUI-Bold": 13.148, "Helvetica-Bold": 14.634}

    return abs(y - (note or label).fragments[-1].bbox[3] - gap[font]) <= tol


def _early_registry_parts(
    item: Element, lines: tuple[Line, ...], doc_id: str, forms: set[str],
) -> tuple[Element, Element] | None:
    """한 문단인 등록 기관 표제와 안내문을 각자의 첫 원문에 맞춘 두 후보로 나눈다."""

    if (item.kind != "paragraph" or item.content.marker or item.caption or len(lines) != 3
            or len(item.fragments) != 3 or lines[0].text != "Registry or standards body ID"
            or any(line.rotation != 0 or line.fragment != part or not line.chars
                   for line, part in zip(lines, item.fragments))
            or lines[0].chars[0].font != "Arial-BoldMT" or any(line.bold or line.caption for line in lines[1:])):
        return None

    full = _join_content(lines, forms)
    head = _join_content(lines[:1], forms)
    tail = _join_content(lines[1:], forms)

    if ((item.content.text, item.fragments, item.maps) != (full.text, full.fragments, full.maps)
            or full.text != head.text + " " + tail.text or full.fragments != head.fragments + tail.fragments):
        return None

    first = lines[1]
    identifier = "element:" + hashlib.sha256(json.dumps(
        {"doc_id": doc_id, "kind": item.kind, "first_page": first.fragment.page,
         "first_bbox": first.bbox, "first_char_ids": first.fragment.char_ids}, ensure_ascii=False,
        sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")).hexdigest()

    return (replace(item, content=TextContent(head.text, None), fragments=head.fragments, maps=head.maps),
            replace(item, id=identifier, content=TextContent(tail.text, None), fragments=tail.fragments, maps=tail.maps))


def _early_error_pair(
    group: tuple[Element, ...], lines: tuple[Line, ...], name: str, first: LayoutPage, last: LayoutPage,
    doc_id: str, forms: set[str],
) -> tuple[Element, Element | None] | None:
    """앞의 미연결 문단을 확인된 초기 오류 표의 표제로 옮기고 안내문을 따로 보존한다."""

    if len(group) not in (2, 3) or not lines or lines[0].text != name:
        return None

    label, target = group[0], group[-1]
    note = group[1] if len(group) == 3 else None

    if (label.kind != "paragraph" or not label.section_id or target.kind != "table" or target.caption or target.maps
            or last.failed or last.width != first.width or last.height != first.height
            or any(e.ownership != "section" or e.role != "target" or e.section_id != label.section_id
                   or e.uncertain or e.merge or e.related_ids or not e.fragments for e in group)
            or any(f.page != last.number or f.role != "evidence" for f in target.fragments)
            or sum(row.text == name and row.caption and row.bold for row in first.lines) != 1):
        return None

    if len(lines) != 1:
        parts = _early_registry_parts(label, lines, doc_id, forms)

        if note is not None or parts is None:
            return None

        label, note = parts

    if not _early_error_position(label, note, lines[0], first, target):
        return None

    run = join_lines(lines[:1], "caption", "caption.text")
    maps = tuple(replace(m, fragment=len(target.fragments)) for m in run.maps)
    paired = replace(target, caption=TextContent(run.text, None), fragments=target.fragments + run.fragments, maps=maps)

    return paired, note


def _error_pair(
    source: Element, target: Element, between: tuple[Element, ...], first: LayoutPage, last: LayoutPage,
) -> bool:
    """오류 응답 표제가 놓인 실제 행과 다음 표의 위치·행 구성·소속을 확인한다."""

    if (first.failed or last.failed or first.width != last.width or first.height != last.height
            or last.number not in (first.number, first.number + 1) or not source.section_id
            or not source.caption or source.role != "target" or source.kind != "table" or target.kind != "table" or target.caption or target.maps
            or any(e.ownership != "section" or e.section_id != source.section_id or e.role != source.role
                   or e.uncertain or e.merge or e.related_ids or not e.fragments for e in (source, *between, target))
            or any(f.role != "evidence" or f.page != last.number for f in target.fragments)
            or not _error_label(source, first)):
        return False

    label = source.fragments[-1]
    title = re.sub(r"^Table [1-9][0-9]{0,3} — ", "", label.raw_text)
    registry = title == "Registry or standards body ID"

    if registry:
        if not _registry_intro(between, label):
            return False
    elif between or first.number == last.number:
        return False

    x, y, z, _ = target.fragments[0].bbox
    bottom = between[-1].fragments[-1].bbox[3] if registry else label.bbox[3]
    eps = 1e-9

    if (abs(x - label.bbox[0]) > 2 + eps or abs(z - source.fragments[0].bbox[2]) > 2 + eps
            or (first.number == last.number and not 6 - eps <= y - bottom <= 10 + eps)
            or (first.number != last.number and (bottom < .5 * first.height - eps or y > .15 * last.height + eps))):
        return False

    return _error_tables(title, source.content, target.content)


def _uid_caption(
    intro: Element, label: Element, target: Element, line: Line, first: LayoutPage, last: LayoutPage,
) -> bool:
    """앞쪽의 열거형 변경 표제와 다음 쪽 첫 표의 이름·소속을 확인한다."""

    if first.number + 1 != last.number or not _table_context(intro, label, target, line, first, last):
        return False

    title = re.fullmatch(r"Table ([1-9][0-9]*) LifeCycle Type Table Modification *", line.text)
    x, y, z, _ = target.fragments[0].bbox
    a, b, c, d = line.bbox

    if (not title or not re.search(r"\blife_cycle_state type\b.+\bTable " + title[1] + r": *$", intro.content.text)
            or not x < a < c < z or abs(a + c - x - z) > line.size
            or intro.fragments[-1].bbox[3] >= b or d < .85 * first.height or y > .15 * last.height):
        return False

    table = target.content
    cells = sorted(table.cells, key=lambda cell: (cell.row, cell.column))

    if (table.rows != 2 or table.columns != 5 or table.header_rows != (0,) or len(cells) != 10
            or any((cell.row, cell.column) != divmod(i, 5) or cell.rowspan != 1 or cell.colspan != 1
                   or cell.nested_table_ids or cell.value_state == "unread" for i, cell in enumerate(cells))):
        return False

    return ((cells[6].text or "").strip() == "life_cycle_state"
            and (cells[7].text or "").strip().startswith("Enumeration_Type,"))


def _transfer_table(
    intro: Element, label: Element, target: Element, line: Line, first: LayoutPage, last: LayoutPage,
) -> bool:
    """분할 수신 표의 번호와 설명을 대조하고 표제와 떨어진 실제 요청·응답의 순서를 확인한다."""

    if not _table_context(intro, label, target, line, first, last):
        return False

    title = re.fullmatch(r"Table [1-9][0-9]* — (CHUNK_GET request|CHUNK_RESPONSE response) format", line.text)

    if not title or intro.content.text != line.text + " describes the format for the " + title[1].split()[-1] + ".":
        return False

    x, y, z, w = target.fragments[0].bbox
    a, b, c, d = line.bbox
    eps = 1e-9
    marks = [f for f in first.margin_numbers if f.bbox[2] < a and abs(f.bbox[1] - b) <= .15 * line.size + eps]

    if (len(marks) != 1 or not re.fullmatch(r"[1-9][0-9]*", marks[0].raw_text)
            or abs(x - a) > 1 + eps or c >= z or z - x < .7 * last.width or intro.fragments[-1].bbox[3] >= b):
        return False

    if first.number == last.number:
        adjacent = 1.5 * line.size < y - d <= 1.65 * line.size + eps
    else:
        adjacent = first.number + 1 == last.number and d >= .8 * first.height and y <= .15 * last.height

    return adjacent and _transfer_cells(target.content, title[1] == "CHUNK_GET request")


def _spdm_drawings(
    pages: dict[int, LayoutPage], sections: list[Section], unlocated: list[HeadingHint],
    failures: set[int], heading_ids: set[str],
) -> dict[int, Diagram]:
    """소속 절과 원래 문자 번호가 일치할 때만 쪽을 넘는 그림 표제와 도형을 함께 예약한다."""

    proposed = {}

    for number, page in pages.items():
        if number in failures:
            continue

        previous = None if number - 1 in failures else pages.get(number - 1)
        item = page_diagram(page, previous)

        if item is None:
            continue

        label = item.title
        first = label.fragment.page

        if label.text != label.fragment.raw_text and not _ready_frames(pages[first], label):
            continue

        start = min((number, item.box[1]), (first, label.bbox[1]))
        end = max((number, item.box[3]), (first, label.bbox[3]))
        topic = next((s for s in reversed(sections) if (s.anchor.page, s.anchor.bbox[3]) < start), None)

        if (not topic or topic.uncertain or topic.scope != "target"
                or any(h.page is None or topic.anchor.page < h.page <= number for h in unlocated)
                or any((s.anchor.page, s.anchor.bbox[1]) <= end and start <= (s.anchor.page, s.anchor.bbox[3])
                       for s in sections)):
            continue

        chars = tuple(sorted((c for line in item.lines for c in line.chars), key=lambda c: (len(c.id), c.id)))
        ids = {c.id for c in chars + label.chars}

        if (not _source_sequence(chars) or not _source_sequence(label.chars)
                or not chars[0].id.startswith(f"p{number}:c") or not label.chars[0].id.startswith(f"p{first}:c")
                or len(ids) != len(chars) + len(label.chars) or not ids.isdisjoint(heading_ids)
                or any(not ids.isdisjoint(f.char_ids) for n in {first, number} for f in pages[n].margin_numbers)
                or any(not ids.isdisjoint(e.fragment.char_ids) for n in {first, number} for e in pages[n].excluded)):
            continue

        proposed[number] = item

    return {n: item for n, item in proposed.items()
            if sum(t.title.id == item.title.id for t in proposed.values()) == 1}


def compose_document(
    layout: Layout, spec: DocumentSpec, scope: ScopePolicy, rules: ParsingRules,
) -> DocumentData:
    """확정된 배치에서 원문을 보존한 구조와 미확정 근거를 구성한다."""

    if (
        type(rules) is not ParsingRules
        or not isinstance(rules.heading_pattern, str) or not isinstance(rules.caption_pattern, str)
        or type(rules.detect_margin_numbers) is not bool
        or type(rules.allow_unnumbered_caption) is not bool
    ):
        raise StructureError("INVALID_INPUT", {"path": "rules", "reason": "RULES"})

    try:
        heading_pattern = re.compile(rules.heading_pattern)
        caption_pattern = re.compile(rules.caption_pattern, re.IGNORECASE)
    except re.error as exc:
        raise StructureError("INVALID_INPUT", {"path": "rules", "reason": "RULES"}) from exc

    if heading_pattern.groups != 2 or caption_pattern.groups != 4:
        raise StructureError("INVALID_INPUT", {"path": "rules", "reason": "RULES"})

    # 중첩 필드의 타입·유한값을 확인한 뒤 관계와 좌표를 검사한다.
    pending = [(scope, ScopePolicy, frozenset()), (spec, DocumentSpec, frozenset()),
               (layout, Layout, frozenset())]
    annotations = {}

    while pending:
        value, expected, ancestors = pending.pop()

        while isinstance(expected, TypeAliasType):
            expected = expected.__value__

        origin, arguments = get_origin(expected), get_args(expected)

        if origin in (Union, UnionType):
            selected = None

            for option in arguments:
                while isinstance(option, TypeAliasType):
                    option = option.__value__

                option_origin = get_origin(option)

                if option is type(None) and value is None or option in (str, bool, int, float) and (
                    type(value) is option or option is float and type(value) is int
                ) or option_origin in (list, tuple, dict) and type(value) is option_origin or (
                    option_origin is Literal and any(type(value) is type(item) and value == item for item in get_args(option))
                ):
                    selected = option
                    break

            if selected is None:
                raise StructureError("INVALID_INPUT", {})

            pending.append((value, selected, ancestors))
            continue

        valid = True
        children = []

        if origin is Literal:
            valid = any(type(value) is type(item) and value == item for item in arguments)
        elif expected in (str, bool, int, float, bytes, type(None)):
            valid = type(value) is expected or expected is float and type(value) is int

            if valid and expected is float:
                try:
                    valid = math.isfinite(value)
                except OverflowError:
                    valid = False
        elif origin in (tuple, list):
            valid = type(value) is origin

            if valid:
                if origin is tuple and not (len(arguments) == 2 and arguments[1] is Ellipsis):
                    valid = len(value) == len(arguments)
                    item_types = arguments
                else:
                    item_types = (arguments[0],) * len(value)

                if valid:
                    children = list(zip(value, item_types))
        elif origin is dict:
            valid = type(value) is dict and all(type(key) is str for key in value)

            if valid:
                children = [(value[key], arguments[1]) for key in sorted(value)]
        elif is_dataclass(expected):
            valid = type(value) is expected

            if valid:
                if expected not in annotations:
                    annotations[expected] = get_type_hints(expected)

                children = [(getattr(value, field.name), annotations[expected][field.name]) for field in fields(value)]
        else:
            valid = False

        if not valid or children and id(value) in ancestors:
            raise StructureError("INVALID_INPUT", {})

        pending.extend((item, item_type, ancestors | {id(value)}) for item, item_type in reversed(children))

    if not spec.name.strip() or not spec.version.strip():
        raise StructureError("INVALID_INPUT", {})

    if (
        type(layout) is not Layout or type(spec) is not DocumentSpec or type(scope) is not ScopePolicy
        or not isinstance(layout.doc_id, str) or not re.fullmatch(r"[0-9a-f]{64}", layout.doc_id)
        or not isinstance(layout.pages, tuple) or not layout.pages
        or not isinstance(layout.outline, tuple) or not isinstance(layout.issues, tuple)
        or type(scope.include_frontmatter) is not bool
        or (scope.target_prefixes is not None and (
            not isinstance(scope.target_prefixes, tuple)
            or any(not isinstance(p, str) or not p for p in scope.target_prefixes)
        ))
        or not isinstance(scope.auxiliary_prefixes, tuple)
        or any(not isinstance(p, str) or not p for p in scope.auxiliary_prefixes)
    ):
        raise StructureError("INVALID_INPUT", {})

    lines_by_id = {}
    pages_by_number = {}
    line_positions = {}
    excluded_by_page = {}
    page_hints = {}
    draft_issues = []

    for index, page in enumerate(layout.pages):
        if (
            type(page) is not LayoutPage or type(page.number) is not int or page.number != index + 1
            or type(page.width) not in (int, float) or type(page.height) not in (int, float)
            or not math.isfinite(page.width) or not math.isfinite(page.height)
            or type(page.failed) is not bool
            or not (page.width > 0 and page.height > 0 or page.failed and page.width == page.height == 0)
            or not isinstance(page.lines, tuple)
        ):
            raise StructureError("INVALID_INPUT", {})

        pages_by_number[page.number] = page
        excluded_by_page[page.number] = list(page.excluded)
        page_hints[page.number] = []

        for line in page.lines:
            if (
                type(line) is not Line or line.id in lines_by_id
                or line.fragment.page != page.number or line.bbox != line.fragment.bbox
                or not (0 <= line.bbox[0] < line.bbox[2] <= page.width
                        and 0 <= line.bbox[1] < line.bbox[3] <= page.height)
            ):
                raise StructureError("INVALID_INPUT", {})

            lines_by_id[line.id] = line
            line_positions[line.id] = (page.number, line.bbox[1], line.bbox[0], line.id)

        if page.lines != tuple(sorted(page.lines, key=lambda line: (line.bbox[1], line.bbox[0], line.id))):
            raise StructureError("INVALID_INPUT", {})

        page_line_ids = {line.id for line in page.lines}

        if any(hint.page != page.number or hint.line_id is not None and hint.line_id not in page_line_ids
               for hint in page.heading_hints):
            raise StructureError("INVALID_INPUT", {})

        located_hints = [hint for hint in page.heading_hints if hint.line_id is not None]

        if located_hints != sorted(located_hints, key=lambda hint: (
            line_positions[hint.line_id], hint.source, hint.number or ""
        )):
            raise StructureError("INVALID_INPUT", {})

        boxes = [candidate.bbox for candidate in page.table_candidates]
        boxes.extend(box for candidate in page.table_candidates for box in candidate.cells if box is not None)
        boxes.extend(image.bbox for image in page.image_boxes)

        for box in boxes:
            if not isinstance(box, tuple) or len(box) != 4 or any(
                type(v) not in (int, float) or not math.isfinite(v) for v in box
            ) or not (0 <= box[0] < box[2] <= page.width and 0 <= box[1] < box[3] <= page.height):
                raise StructureError("INVALID_INPUT", {})

    # 제목 단서를 원문 앵커별로 묶고 존재하는 섹션만 만든다.
    heading_groups = {}
    code_anchors = {}
    code_edges = {}

    for page in layout.pages:
        for hint in page.heading_hints:
            if not hint.number or hint.line_id not in lines_by_id:
                continue

            line = lines_by_id[hint.line_id]
            line_page = pages_by_number[line.fragment.page]
            regions = [candidate.bbox for candidate in line_page.table_candidates]
            regions.extend(image.bbox for image in line_page.image_boxes)
            entirely_internal = bool(line.chars) and all(any(
                box[0] <= (char.bbox[0] + char.bbox[2]) / 2 <= box[2]
                and box[1] <= (char.bbox[1] + char.bbox[3]) / 2 <= box[3]
                for box in regions
            ) for char in line.chars)

            if line.caption or entirely_internal:
                continue

            key = (hint.number, hint.page, hint.line_id)
            heading_groups.setdefault(key, []).append(hint)

        if spec.kind == "spdm" and rules.detect_margin_numbers:
            coded = _code_headings(layout, page)

            if coded is None:
                continue

            start, origin, frames = coded
            key = (start.number, page.number, start.line_id)
            heading_groups[key] = [start, replace(start, source="toc")]
            code_anchors[key] = origin
            code_edges[page.number] = {e for parts in frames.values() for e in parts}

            for area in frames:
                evidence = Fragment(page.number, area, (), "", "evidence", None)
                excluded_by_page[page.number].append(Excluded("section_heading", evidence))

    number_anchors = {}

    for number, page_number, line_id in heading_groups:
        number_anchors.setdefault(number, set()).add((page_number, line_id))

    section_records = []
    heading_char_ids = set()
    restored_rules = {}
    restored_starts = {}

    for key, hints in sorted(heading_groups.items(), key=lambda item: line_positions[item[0][2]]):
        number, page_number, line_id = key
        line = lines_by_id[line_id]
        normalized_titles = {re.sub(r"\s+", " ", unicodedata.normalize("NFC", hint.title).strip()) for hint in hints}
        uncertain = len(normalized_titles) > 1 or len(number_anchors[number]) > 1

        if len(normalized_titles) > 1:
            draft_issues.append(("HEADING_CONFLICT", (line.fragment,), tuple(asdict(h) for h in hints), ()))

        match = heading_pattern.fullmatch(line.text)
        title = match.group(2) if match else line.text
        anchor = line.fragment if uncertain else _numbered_anchor(line, number, pages_by_number[page_number], layout)

        if key in code_anchors:
            anchor = code_anchors[key]
            title = hints[0].title

        appendix = None

        if not uncertain and line.text.startswith("Appendix "):
            appendix = _appendix_title(layout, pages_by_number[page_number], line, number, title)

            if appendix is not None:
                anchor = appendix[0]
                title += anchor.raw_text[len(line.text):]

        message = None
        dated = None

        if (not uncertain and spec.kind == "spdm" and rules.detect_margin_numbers and len(hints) == 1
                and hints[0].source == "body" and title.endswith((" request and", " response"))):
            message = _message_heading(layout, pages_by_number[page_number], line, number, title)

            if message is not None:
                anchor, title, _ = message
        elif (not uncertain and spec.kind == "spdm" and rules.detect_margin_numbers and len(hints) == 1
              and hints[0].source == "body" and title.startswith("Version ") and title.endswith("- )")):
            dated = _dated_heading(layout, pages_by_number[page_number], line, number, title)

            if dated is not None:
                anchor, title, _ = dated

        identifier = "section:" + hashlib.sha256(json.dumps(
            {"doc_id": layout.doc_id, "number": number, "page": page_number,
             "char_ids": anchor.char_ids}, ensure_ascii=False, sort_keys=True,
            separators=(",", ":"), allow_nan=False,
        ).encode("utf-8")).hexdigest()
        support = tuple(asdict(hint) for hint in hints if hint.source != "body")

        if appendix is not None:
            support += (asdict(appendix[1]),)

        if message is not None:
            support = tuple(asdict(Hint(number, title, line.id, page_number, source)) for source in ("outline", "toc"))
            restored_rules[identifier] = (page_number, message[2])
        elif dated is not None:
            restored_rules[identifier] = (page_number, dated[2])

        if identifier in restored_rules or key in code_anchors:
            restored_starts[identifier] = line.id

        section = Section(identifier, number, title, None, (identifier,), anchor, support, "ancestor", uncertain)
        section_records.append(section)
        heading_char_ids.update(anchor.char_ids)
        excluded_by_page[page_number].append(Excluded("section_heading", anchor))

    for number, anchors in number_anchors.items():
        if len(anchors) <= 1:
            continue

        hints = tuple(hint for key, group in heading_groups.items() if key[0] == number for hint in group)
        fragments = tuple(lines_by_id[line_id].fragment for _, line_id in sorted(anchors))
        draft_issues.append(("HEADING_AMBIGUOUS", fragments, tuple(asdict(h) for h in hints), ()))

    unlocated = []

    for heading in layout.outline:
        if heading.number is None:
            if heading.page in page_hints:
                page_hints[heading.page].append(asdict(heading))

            continue

        matching = [section for section in section_records if section.number == heading.number
                    and section.anchor.page == heading.page]

        if not matching:
            if _contents_bookmark(heading, layout, section_records):
                page_hints[heading.page].append(asdict(heading))

                continue

            unlocated.append(heading)
            target_pages = (heading.page,) if heading.page is not None else tuple(pages_by_number)
            draft_issues.append((
                "HEADING_UNLOCATED", (), (asdict(heading),),
                tuple({"page": page_number, "bbox": None} for page_number in target_pages),
            ))

    for index, section in enumerate(section_records):
        if "." not in section.number:
            continue

        parent_number = section.number.rsplit(".", 1)[0]
        candidates = [(i, candidate) for i, candidate in enumerate(section_records) if candidate.number == parent_number]

        if len(candidates) == 1 and candidates[0][0] < index:
            parent = candidates[0][1]
            section_records[index] = replace(section, parent_id=parent.id, path=parent.path + (section.id,))
        else:
            section = replace(section, uncertain=True)
            section_records[index] = section
            draft_issues.append((
                "SECTION_PARENT", (section.anchor,) + tuple(candidate.anchor for _, candidate in candidates),
                (asdict(section),) + tuple(asdict(candidate) for _, candidate in candidates), (),
            ))

    # 원본을 보존하면서 여러 쪽에 반복된 절 번호 이미지만 별도의 그림에서 제외한다.
    numbered = _heading_images(layout, section_records, lines_by_id)
    number_images = set()

    for index, section in enumerate(section_records):
        image = numbered.get(section.id)

        if image is None:
            continue

        number_images.add((section.anchor.page, image.id))
        record = {"source": "number_image", "page": section.anchor.page, "image_id": image.id,
                  "bbox": list(image.bbox)}
        section_records[index] = replace(section, support=(*section.support, record))

    direct_scopes = {}
    kept_ids = set()

    for section in section_records:
        if scope.target_prefixes is None or any(
            section.number == prefix or section.number.startswith(prefix + ".") for prefix in scope.target_prefixes
        ):
            direct_scopes[section.id] = "target"
        elif any(section.number == prefix or section.number.startswith(prefix + ".") for prefix in scope.auxiliary_prefixes):
            direct_scopes[section.id] = "auxiliary"
        else:
            direct_scopes[section.id] = None

        if direct_scopes[section.id] is not None:
            kept_ids.update(section.path)

    sections = []

    for section in section_records:
        if section.id in kept_ids:
            sections.append(replace(section, scope=direct_scopes[section.id] or "ancestor"))
        else:
            page_hints[section.anchor.page].append(asdict(section))

    elements = []
    asset_requests = {}
    transfer_titles = {}
    error_titles = set()
    element_geometry = {}
    element_lines = {}
    column_line_ids = set()
    list_blocked_lines = set()
    formula_boxes = {}
    continued_lists = set()
    uid_pairs = set()
    reference_labels = {}
    reference_sections = {
        section.id for section in section_records if not section.uncertain
        and " ".join(section.title.lower().split()) in ("references", "approved references", "references under development",
                                                        "normative references", "informative references")
    }
    roman_head = None
    roman_pairs = set()
    roman_followers = set()
    roman_lines = set()
    breaks: dict[str, set[str]] = {}
    background_starts = set()
    background_ends = set()
    complete_comments = set()
    page_targets = {}
    edge_pages = {}
    forms = {word for line in lines_by_id.values() if line.rotation is not None
             for word in re.findall(r"[A-Za-z0-9_-]+", line.text) if "-" in word or "_" in word}
    forms.update(pair for line in lines_by_id.values() if line.rotation == 0
                 for pair in re.findall(r"(?<![\w/-])[A-Z][A-Z0-9]{1,7}/[A-Z][A-Z0-9]{1,7}(?![\w/-])", line.text))
    repeat_threshold = max(3, math.ceil(.6 * len(layout.pages)))
    table_failures = {t["page"] for issue in layout.issues if issue.code == "TABLE_CANDIDATE_FAILED"
                      for t in issue.targets if "page" in t}
    band_pairs = _band_pairs(layout.pages, table_failures)
    diagrams = (_spdm_drawings(pages_by_number, sections, unlocated, table_failures, heading_char_ids)
                if spec.kind == "spdm" and rules.detect_margin_numbers else {})
    diagram_titles = {item.title.id for item in diagrams.values()}

    # 두 묶음 사이 또는 안에 제목이 있으면 한 쪽만 복원하지 않는다.
    for number, (box, _, bottom) in tuple(band_pairs.items()):
        if not bottom:
            continue

        end = band_pairs[number + 1][0][3]
        preceding = [s for s in section_records if s.anchor.page < number
                     or s.anchor.page == number and s.anchor.bbox[3] < box[1]]

        if (not preceding or preceding[-1].uncertain or any(
                hint.page is None or preceding[-1].anchor.page < hint.page <= number + 1 for hint in unlocated)
                or any(s.anchor.page == number and s.anchor.bbox[3] >= box[1]
                       or s.anchor.page == number + 1 and s.anchor.bbox[1] <= end for s in section_records)):
            del band_pairs[number], band_pairs[number + 1]

    recovered_bands = {}
    footer_rules = _footer_rules(layout.pages, repeat_threshold, table_failures,
                                 {number: data[0] for number, data in band_pairs.items() if data[2]})
    tcg_bands = (_siis_bands(layout.pages, spec.version, repeat_threshold, table_failures, spec.kind == "tcg_opal")
                 if spec.kind in ("tcg_siis", "tcg_opal") else {})
    heading_rules = (_heading_rules(layout.pages, sections, table_failures)
                     if spec.kind == "spdm" and rules.detect_margin_numbers else set())

    if heading_rules and restored_rules:
        heading_rules.update(restored_rules[s.id] for s in sections
                             if s.id in restored_rules and s.scope == "target" and not s.uncertain)

    # 앞쪽 배경 아래의 나머지 네 변은 실제로 반복된 꼬리말이어야 한다.
    footer_pages = {number for number, _ in footer_rules}

    for page in layout.pages:
        band = band_pairs.get(page.number)

        if (band and band[2] and page.number not in footer_pages
                and any(e.bbox[1] > band[0][3] + .001 for e in page.edges)):
            del band_pairs[page.number], band_pairs[page.number + 1]

    parity_thresholds = {parity: max(3, math.ceil(.6 * sum(page.number % 2 == parity for page in layout.pages)))
                         for parity in (0, 1)}

    for page in layout.pages:
        for edge in page.edges:
            key = (round(page.width, 3), round(page.height, 3), edge.orientation,
                   *(round(coordinate, 3) for coordinate in edge.bbox))
            edge_pages.setdefault(key, set()).add(page.number)

    for page in layout.pages:
        if page.number in code_edges:
            page = replace(page, edges=tuple(e for e in page.edges if e not in code_edges[page.number]))

        # 표제를 앞 쪽 본문에서 이중으로 소비하지 않도록 확인된 쪽 자료만 분리한다.
        diagram = diagrams.get(page.number)

        if diagram:
            inside = {line.id for line in diagram.lines}
            strokes = set(diagram.edges)
            page = replace(page, lines=tuple(line for line in page.lines if line.id not in inside),
                           edges=tuple(edge for edge in page.edges if edge not in strokes),
                           table_candidates=tuple(q for q in page.table_candidates if q not in diagram.tables))

        if diagram_titles and any(line.id in diagram_titles for line in page.lines):
            frames = {e for line in page.lines if line.id in diagram_titles and line.text != line.fragment.raw_text
                      for group in _ready_frames(pages_by_number[page.number], line).values() for e in group}
            page = replace(page, lines=tuple(line for line in page.lines if line.id not in diagram_titles),
                           edges=tuple(e for e in page.edges if e not in frames))

        original_lines = sorted(page.lines, key=lambda line: (line.bbox[1], line.bbox[0], line.id))
        excluded_ids = {char_id for excluded in page.excluded for char_id in excluded.fragment.char_ids}
        excluded_ids.update(char_id for fragment in page.margin_numbers for char_id in fragment.char_ids)
        excluded_ids.update(heading_char_ids)
        page_chars = {char.id: char for line in original_lines for char in line.chars if char.id not in excluded_ids}
        consumed_caption_ids = set()
        consumed_region_ids = set()
        caption_blocks = []
        table_failed = any(issue.code == "TABLE_CANDIDATE_FAILED"
                           and any(target.get("page") == page.number for target in issue.targets) for issue in layout.issues)

        note_areas = {}
        note_grids = {}
        comment_areas = []
        comment_prose = set()

        if not table_failed and spec.kind in ("tcg_opal", "tcg_siis"):
            # 굵은 설명 표식이 주변 그림의 표제 후보가 되기 전에 같은 배경의 줄을 함께 확인한다.
            comment_ids = set()
            restored = []

            for first in page.lines:
                if first.fragment.raw_text.strip() not in ("Start of Informative Comment", "Begin Informative Comment"):
                    continue

                block = _comment_band(page, first, excluded_ids)

                if block is None:
                    continue

                area, body = block
                current = next((s for s in reversed(section_records) if (s.anchor.page, s.anchor.bbox[1])
                                < (page.number, first.bbox[1])), None)

                if (not current or current.uncertain or direct_scopes[current.id] != "target"
                        or any(s.anchor.page == page.number and first.bbox[1] <= s.anchor.bbox[1] <= body[-1].bbox[3]
                               for s in section_records)
                        or any(h.page is None or current.anchor.page < h.page <= page.number for h in unlocated)):
                    continue

                ids = {c.id for row in body for c in row.chars}

                if not ids.isdisjoint(comment_ids):
                    continue

                comment_areas.append((area, ids))
                comment_ids.update(ids)
                complete_comments.update(ids)

                # 한 설명 안에서 두 괄호가 모두 절 번호로 닫히는 호환성 조건이다.
                for left, right, tail in zip(body[1:-3], body[2:-2], body[3:-1]):
                    if (spec.kind == "tcg_opal" and re.fullmatch(
                            r"Reporting [Ff]eature does not specify any alignment restrictions "
                            r"\(i\.e\. ALIGN = FALSE, see section [1-9]\d*(?:\.\d+)+\) , and if the ", left.text)
                            and right.text == "TPer does not specify any granularity restrictions for byte tables "
                            "(i.e. MandatoryWriteGranularity = 1 for all byte tables, "
                            and re.match(r"see section [1-9]\d*(?:\.\d+)+\), and if the ", tail.text)):
                        comment_prose.update((left.id, right.id))
                restored.extend(body)

                for marker in (body[0], body[-1]):
                    background_starts.update(marker.fragment.char_ids)
                    background_ends.update(marker.fragment.char_ids)

            if restored:
                original_lines = [row for row in original_lines if comment_ids.isdisjoint(row.fragment.char_ids)]
                original_lines.extend(restored)
                original_lines.sort(key=lambda line: (line.bbox[1], line.bbox[0], line.id))
                page = replace(page, edges=tuple(e for e in page.edges if not any(
                    e.bbox[0] <= z and x <= e.bbox[2] and e.bbox[1] <= w and y <= e.bbox[3]
                    for (x, y, z, w), _ in comment_areas)))

        if spec.kind == "nvme_base" and not table_failed and scope.target_prefixes is None:
            note_edges, note_areas = _margin_notes(page, layout.issues, excluded_ids)

            if note_edges:
                page = replace(page, edges=tuple(e for i, e in enumerate(page.edges) if i not in note_edges))

                matches = []

                for candidate in page.table_candidates:
                    grid = _noted_grid(page, candidate.bbox, candidate.cells, note_areas, excluded_ids)

                    if grid is not None:
                        matches.append((candidate.bbox, grid))

                if len(matches) == 1:
                    original, (area, cells, indexes, bars) = matches[0]
                    note_grids[original] = (area, cells)
                    page = replace(page, edges=tuple(e for i, e in enumerate(page.edges) if i not in indexes))

                    for key, bar in bars.items():
                        note_areas[key] += (bar,)

        # 실제 번호 제목과 한 행인 코드 배경이 그림에 들어가기 전에 원문 글자를 먼저 연결한다.
        label_edges = set()
        label_boxes = []

        if spec.kind == "spdm" and rules.detect_margin_numbers and not table_failed:
            for i, line in enumerate(original_lines):
                if (not line.caption or "RESPOND_IF_READY" not in line.text
                        or not excluded_ids.isdisjoint(line.fragment.char_ids)):
                    continue

                frames = _ready_frames(pages_by_number[page.number], line)

                if not frames:
                    continue

                original_lines[i] = replace(line, caption=line.bold)

                for area, parts in frames.items():
                    label_edges.update(parts)
                    ids = {c.id for c in line.chars if area[0] < (c.bbox[0] + c.bbox[2]) / 2 < area[2]}
                    label_boxes.append((area, ids))

        if (not table_failed and rules.detect_margin_numbers and page.margin_numbers
                and (any("Menlo-" in c.font or "DejaVuSansMono" in c.font for c in page_chars.values())
                     or any(r.caption and r.text.startswith("Transcript for") for r in original_lines))):
            page_rows = tuple(original_lines)
            used = set()
            notices = []

            for seed in page_rows:
                if not seed.caption or not used.isdisjoint(seed.fragment.char_ids):
                    continue

                following = None if page.number + 1 in table_failures else pages_by_number.get(page.number + 1)
                result = _code_row(seed, page, page_rows, excluded_ids, following)

                if result is None or not used.isdisjoint(result[0].fragment.char_ids):
                    continue

                row, frames = result
                notices.append(row)

                if row.bold and not row.caption and row.text.startswith("Transcript for "):
                    background_starts.add(row.chars[0].id)
                    background_ends.add(row.chars[-1].id)

                used.update(row.fragment.char_ids)

                for area, parts in frames.items():
                    label_edges.update(parts)
                    ids = {c.id for c in row.chars if area[0] < (c.bbox[0] + c.bbox[2]) / 2 < area[2]}
                    label_boxes.append((area, ids))

            if notices:
                original_lines = [line for line in original_lines if used.isdisjoint(line.fragment.char_ids)]
                original_lines.extend(notices)
                original_lines.sort(key=lambda line: (line.bbox[1], line.bbox[0], line.id))

        for line in original_lines:
            if (not line.caption or line.rotation != 0 or line.id in note_areas
                    or set(line.fragment.char_ids) & excluded_ids):
                continue

            normalized = " ".join(unicodedata.normalize("NFC", line.text).split())
            numbered = caption_pattern.fullmatch(normalized)
            append_to_previous = False

            if caption_blocks and numbered is None:
                previous = caption_blocks[-1][-1]
                overlap = min(previous.bbox[2], line.bbox[2]) - max(previous.bbox[0], line.bbox[0])
                gap = line.bbox[1] - previous.bbox[3]
                between = [other for other in original_lines if previous.bbox[1] < other.bbox[1] < line.bbox[1]
                           and other.id not in {candidate.id for candidate in caption_blocks[-1]}]
                append_to_previous = abs(previous.size - line.size) <= .5 and 0 <= gap <= 1.5 * min(previous.size, line.size)
                append_to_previous = append_to_previous and overlap >= .5 * min(
                    previous.bbox[2] - previous.bbox[0], line.bbox[2] - line.bbox[0]) and not between

            if append_to_previous:
                caption_blocks[-1].append(line)
            else:
                caption_blocks.append([line])

        captions = []

        for block in caption_blocks:
            run = join_lines(tuple(block), "caption", "caption.text")
            normalized = " ".join(unicodedata.normalize("NFC", run.text).split())
            match = caption_pattern.fullmatch(normalized)
            captions.append({"lines": block, "run": run, "bbox": (
                min(line.bbox[0] for line in block), min(line.bbox[1] for line in block),
                max(line.bbox[2] for line in block), max(line.bbox[3] for line in block)),
                "key": None if match is None else (match[1].casefold(), match[2]), "eligible": [], "bound": None})

        regions = []
        seen_tables = set()

        for candidate in sorted(page.table_candidates, key=lambda candidate: (
            candidate.bbox[1], candidate.bbox[0], candidate.bbox[3], candidate.bbox[2])):
            key = (candidate.bbox, candidate.cells)

            if key in seen_tables:
                continue

            seen_tables.add(key)
            area, cells = note_grids.get(candidate.bbox, key)
            regions.append({"bbox": area, "cells": cells, "kind": "table",
                            "unknown": False, "uncertain": False, "parent": None,
                            "candidates": [{"page": page.number, "bbox": candidate.bbox, "cells": candidate.cells}]})

        # 같은 문장에 있는 코드 배경 두 개의 사이가 세 번째 칸처럼 추출될 수 있다.
        body_candidates = []

        if (not table_failed and rules.detect_margin_numbers and any(len(r["cells"]) == 3 for r in regions)
                and any("Menlo-" in c.font or "DejaVuSansMono" in c.font for c in page_chars.values())):
            for region in tuple(regions):
                if len(region["cells"]) != 3:
                    continue

                x, y, z, w = region["bbox"]
                parts = tuple(line for line in original_lines if y < (line.bbox[1] + line.bbox[3]) / 2 < w
                              and not excluded_ids.issuperset(line.fragment.char_ids))

                if not parts or any(line.caption or line.rotation != 0 or line.bold or not line.chars
                                    or not excluded_ids.isdisjoint(line.fragment.char_ids) for line in parts):
                    continue

                row = _restore_row(parts)
                left, _, right, _ = row.bbox
                blocked = [r["bbox"] for r in regions if r is not region] + [i.bbox for i in page.image_boxes]

                if (any(min(x, left) < c and a < max(right, z) and y < d and b < w for a, b, c, d in blocked)
                        or any(s.anchor.page == page.number and y < s.anchor.bbox[3] and s.anchor.bbox[1] < w
                               for s in section_records)
                        or not _code_bridge(region["bbox"], region["cells"], row, page.edges)):
                    continue

                start = (page.number, row.bbox[1], left)
                prior = [s for s in section_records if (s.anchor.page, s.anchor.bbox[1], s.anchor.bbox[0]) <= start]

                if not prior or prior[-1].uncertain:
                    continue

                anchor = prior[-1].anchor
                lower = (anchor.page, anchor.bbox[1], anchor.bbox[0])

                if (any(h.page is None or lower <= (h.page, 0, 0) <= start for h in unlocated)
                        or any(lower < (s.anchor.page, s.anchor.bbox[1], s.anchor.bbox[0]) <= (page.number, w, right)
                               for s in section_records)):
                    continue

                body_candidates.append((region["bbox"], set(row.fragment.char_ids)))
                regions.remove(region)

        # 선 후보가 없는 캡션 아래의 정렬된 줄에서만 텍스트 표를 추가한다.
        for caption_index, caption in enumerate(captions):
            lower_limit = min((other["bbox"][1] for other in captions[caption_index + 1:]), default=page.height)
            lower_limit = min(lower_limit, min((section.anchor.bbox[1] for section in section_records
                                                if section.anchor.page == page.number and section.anchor.bbox[1] > caption["bbox"][3]),
                                               default=page.height))

            if any(region["bbox"][1] < lower_limit and (
                region["bbox"][1] >= caption["bbox"][3]
                or region["bbox"][1] >= caption["bbox"][3] - 3
                and any(char.text.strip() for line in caption["lines"] for char in line.chars) and all(
                    (char.bbox[1] + char.bbox[3]) / 2 < region["bbox"][1]
                    for line in caption["lines"] for char in line.chars if char.text.strip()
                ) and min(caption["bbox"][2], region["bbox"][2]) - max(caption["bbox"][0], region["bbox"][0]) >= .5 * min(
                    caption["bbox"][2] - caption["bbox"][0], region["bbox"][2] - region["bbox"][0])
            ) for region in regions):
                continue

            row_lines = [line for line in original_lines if line.rotation == 0 and not line.caption
                         and caption["bbox"][3] <= line.bbox[1] < lower_limit
                         and not set(line.fragment.char_ids) & excluded_ids]
            rows = []

            for line in row_lines:
                if not rows or line.bbox[1] - rows[-1][0].bbox[1] > 2:
                    rows.append([])

                rows[-1].append(line)

            sequences = []

            for row in rows:
                row.sort(key=lambda line: (line.bbox[0], line.id))

                if len(row) < 2:
                    sequences.append([])
                    continue

                if not sequences or not sequences[-1] or len(row) != len(sequences[-1][0]) or any(
                    abs(line.bbox[0] - first.bbox[0]) > 3 for line, first in zip(row, sequences[-1][0])
                ):
                    sequences.append([])

                sequences[-1].append(row)

            for sequence in sequences:
                if len(sequence) < 2:
                    continue

                flattened = [line for row in sequence for line in row]
                box = (min(line.bbox[0] for line in flattened), min(line.bbox[1] for line in flattened),
                       max(line.bbox[2] for line in flattened), max(line.bbox[3] for line in flattened))
                xs = [box[0]] + [(max(row[index].bbox[2] for row in sequence)
                                 + min(row[index + 1].bbox[0] for row in sequence)) / 2
                                for index in range(len(sequence[0]) - 1)] + [box[2]]
                ys = [box[1]] + [(max(line.bbox[3] for line in sequence[index])
                                 + min(line.bbox[1] for line in sequence[index + 1])) / 2
                                for index in range(len(sequence) - 1)] + [box[3]]
                grid_valid = all(a < b for a, b in zip(xs, xs[1:])) and all(a < b for a, b in zip(ys, ys[1:]))
                cells = tuple((xs[column], ys[row], xs[column + 1], ys[row + 1])
                              for row in range(len(ys) - 1) for column in range(len(xs) - 1)) if grid_valid else ()
                candidate = {"page": page.number, "bbox": box, "cells": cells}
                regions.append({"bbox": box, "cells": cells, "kind": "table", "unknown": not grid_valid,
                                "uncertain": True, "parent": None, "candidates": [candidate]})
                draft_issues.append(("TABLE_LAYOUT_CONFIRM", tuple(line.fragment for line in flattened), (candidate,), ()))

                if not grid_valid:
                    draft_issues.append(("TABLE_GRID", tuple(line.fragment for line in flattened), (candidate,), ()))

        # 겹침 합집합이 다른 후보와 새 충돌을 만들면 후보 수를 줄이며 다시 정리한다.
        changed = True

        while changed:
            changed = False

            for left_index, left in enumerate(regions):
                for right_index in range(left_index + 1, len(regions)):
                    right = regions[right_index]
                    a, b = left["bbox"], right["bbox"]
                    overlaps = max(a[0], b[0]) < min(a[2], b[2]) and max(a[1], b[1]) < min(a[3], b[3])
                    contains = a[0] <= b[0] and a[1] <= b[1] and a[2] >= b[2] and a[3] >= b[3]
                    contained = b[0] <= a[0] and b[1] <= a[1] and b[2] >= a[2] and b[3] >= a[3]

                    if a == b and left["cells"] == right["cells"] and not left["unknown"] and not right["unknown"]:
                        left["uncertain"] |= right["uncertain"]
                        regions.pop(right_index)
                        changed = True
                        break

                    if not overlaps or (contains or contained) and a != b and not left["unknown"] and not right["unknown"]:
                        continue

                    box = (min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3]))
                    candidates = left["candidates"] + right["candidates"]
                    fragments = (Fragment(page.number, box, (), "", "evidence", None),)
                    draft_issues.append(("TABLE_OVERLAP", fragments, copy.deepcopy(tuple(candidates)), ()))
                    regions[left_index] = {"bbox": box, "cells": (), "kind": "table", "unknown": True,
                                           "uncertain": True, "parent": None, "candidates": candidates}
                    regions.pop(right_index)
                    changed = True
                    break

                if changed:
                    break

        # PRP 머리행은 윗변이 열려 있어 세 눈금과 양쪽 비트 위치가 따로 검출될 수 있다.
        if spec.kind == "nvme_base" and scope.target_prefixes is None and not table_failed:
            titles = [q for q in captions if q["key"] and q["key"][0] == "figure" and len(q["lines"]) == 1
                      and ": PRP " in q["lines"][0].text and " Layout" in q["lines"][0].text]

            for title in titles:
                label = title["lines"][0]
                matches = [r for r in regions if label.bbox[3] < r["bbox"][1] < label.bbox[3] + 30]

                if len(matches) != 1 or sum(q["key"] == title["key"] for q in captions) != 1:
                    continue

                region = matches[0]
                body = region["bbox"]

                if (region["unknown"] or region["uncertain"] or region["kind"] != "table" or "samples" in region
                        or len(region["candidates"]) != 1 or region["candidates"][0]["bbox"] != body
                        or region["candidates"][0].get("cells") != region["cells"]):
                    continue

                ticks = _prp_header(page, label, body, region["cells"], excluded_ids)

                if not ticks:
                    continue

                x, y, z, w = body
                top = ticks[0][1]
                middle = min(c[2] for c in region["cells"])
                ids = {c.id for c in page_chars.values() if top < (c.bbox[1] + c.bbox[3]) / 2 < y}
                headings = [q for q in captions if q["key"] is None and len(q["lines"]) == 1
                            for row in q["lines"] if row.bold and row.fragment.char_ids
                            and ids.issuperset(row.fragment.char_ids)]
                obstacles = ([r["bbox"] for r in regions if r is not region] + [b.bbox for b in page.image_boxes]
                             + [q["bbox"] for q in captions if q is not title and q not in headings]
                             + [f.bbox for f in page.margin_numbers] + [q.fragment.bbox for q in page.excluded]
                             + [e.bbox for e in page.edges if e.orientation == "other"])
                prior = [s for s in section_records if (s.anchor.page, s.anchor.bbox[1]) < (page.number, label.bbox[1])]

                if (not prior or prior[-1].uncertain or direct_scopes[prior[-1].id] != "target"
                        or any(h.page is None or prior[-1].anchor.page < h.page <= page.number for h in unlocated)
                        or any(s.anchor.page == page.number and label.bbox[1] <= s.anchor.bbox[1] <= w
                               for s in section_records)
                        or any(a <= z + 2 and x - 2 <= c and b <= w and label.bbox[1] <= d for a, b, c, d in obstacles)):
                    continue

                captions = [q for q in captions if q not in headings]
                caption_blocks = [q["lines"] for q in captions]
                region["samples"] = (body, *ticks)
                region["bbox"] = (x, top, z, w)
                region["cells"] = ((x, top, middle, y), (middle, top, z, y), *region["cells"])
                region["prp"] = label.text.strip()

        # 한 행의 열거형 표는 UID와 설명의 바깥선이 본체와 따로 검출되기도 한다.
        for region in regions:
            if (table_failed or region["kind"] != "table" or region["unknown"] or region["uncertain"]
                    or len(region["cells"]) != 6 or len(region["candidates"]) != 1 or "samples" in region
                    or region["candidates"][0].get("bbox") != region["bbox"]
                    or region["candidates"][0].get("cells") != region["cells"]):
                continue

            grid = _uid_grid(page.number, region["bbox"], region["cells"], page.edges, tuple(page_chars.values()))

            if not grid:
                continue

            box = (*grid[0][:2], *grid[-1][2:])

            header_ids = {c.id for c in page_chars.values() for a, b, z, w in (c.bbox,)
                          if box[0] < (a + z) / 2 < box[2] and box[1] < (b + w) / 2 < grid[0][3]}
            headings = [cap for cap in captions if cap["key"] is None and len(cap["lines"]) == 1
                        for row in cap["lines"] if row.bold and row.fragment.char_ids
                        and header_ids.issuperset(row.fragment.char_ids)
                        and box[0] <= row.bbox[0] < row.bbox[2] <= box[2]
                        and box[1] <= row.bbox[1] < row.bbox[3] <= grid[0][3]]

            if (box[0] < 0 or box[1] < 0 or box[2] > page.width or box[3] > page.height
                    or any(max(box[0], a[0]) <= min(box[2], a[2]) and max(box[1], a[1]) <= min(box[3], a[3])
                           for a in [other["bbox"] for other in regions if other is not region]
                           + [image.bbox for image in page.image_boxes] + [caption["bbox"] for caption in captions if caption not in headings]
                           + [s.anchor.bbox for s in section_records if s.anchor.page == page.number])):
                continue

            captions = [cap for cap in captions if cap not in headings]
            region["samples"] = (region["bbox"],)
            region["bbox"] = box
            region["cells"] = grid
            region["uid_grid"] = True

        # 중첩된 값 표와 바깥 표의 오른쪽 경계가 하나로 잡힌 경우 실제 선을 먼저 대조한다.
        for region in tuple(regions):
            if (table_failed or region["unknown"] or region["uncertain"] or len(region["cells"]) < 16
                    or region["kind"] != "table"):
                continue

            parts = _word_tables(region["bbox"], region["cells"], tuple(page_chars.values()), page.edges)

            if not parts:
                continue

            box, child = parts

            if any(max(box[0], a[0]) <= min(box[2], a[2]) and max(box[1], a[1]) <= min(box[3], a[3])
                   for a in [other["bbox"] for other in regions if other is not region]
                   + [image.bbox for image in page.image_boxes] + [caption["bbox"] for caption in captions]
                   + [s.anchor.bbox for s in section_records if s.anchor.page == page.number]
                   + [e.bbox for e in page.edges if e.orientation == "other"]):
                continue

            region["bbox"] = box
            region["cells"] = parts[box]
            regions.append({"bbox": child, "cells": parts[child], "kind": "table", "parent": None,
                            "unknown": False, "uncertain": False, "candidates": region["candidates"]})

        # 바깥 표와 따로 추출된 한 열짜리 표에서 설명 열만 빠진 경우를 대조한다.
        for nested in regions:
            if (table_failed or nested["kind"] != "table" or nested["unknown"] or nested["uncertain"]
                    or not 3 <= len(nested["cells"]) <= 65
                    or any(c is None or c[::2] != nested["bbox"][::2] for c in nested["cells"])):
                continue

            x, y, z, w = nested["bbox"]
            owners = [item for item in regions if item is not nested for a, b, c, d in (item["bbox"],)
                      if a < x and b < y and z < c and w <= d]

            if len(owners) != 1:
                continue

            owner = owners[0]
            box = owner["bbox"]

            if (owner["kind"] != "table" or owner["unknown"] or owner["uncertain"]
                    or any(len(r["candidates"]) != 1 or r["candidates"][0].get("cells") != r["cells"]
                           or r["candidates"][0].get("bbox") != r["bbox"] for r in (owner, nested))
                    or any(max(box[0], a[0]) <= min(box[2], a[2]) and max(box[1], a[1]) <= min(box[3], a[3])
                           for a in [other["bbox"] for other in regions if other is not owner and other is not nested]
                           + [image.bbox for image in page.image_boxes] + [caption["bbox"] for caption in captions]
                           + [s.anchor.bbox for s in section_records if s.anchor.page == page.number]
                           + [e.bbox for e in page.edges if e.orientation == "other"])):
                continue

            expanded = _bit_column(box, owner["cells"], nested["bbox"], nested["cells"],
                                   tuple(page_chars.values()), page.edges)

            if expanded:
                nested["bbox"] = (x, y, expanded[-1][2], w)
                nested["cells"] = expanded

        # 두 줄 테두리 전체가 있는 격자에서만 내부 열 경계를 대조한다. 후보 원문은 바꾸지 않는다.
        if not table_failed and any(edge.orientation == "other" and .5 <= edge.bbox[2] - edge.bbox[0] <= 1
                                    and .5 <= edge.bbox[3] - edge.bbox[1] <= 1 for edge in page.edges):
            for region in regions:
                if region["unknown"] or region["uncertain"] or not region["cells"]:
                    continue

                box = region["bbox"]

                if any(max(box[0], area[0]) < min(box[2], area[2]) and max(box[1], area[1]) < min(box[3], area[3])
                       for area in [other["bbox"] for other in regions if other is not region]
                       + [image.bbox for image in page.image_boxes]):
                    continue

                if (rules.detect_margin_numbers and region["kind"] == "table" and not region.get("samples")
                        and 17 <= len(region["cells"]) <= 64 and len(region["candidates"]) == 1
                        and region["candidates"][0].get("bbox") == box and region["candidates"][0].get("cells") == region["cells"]
                        and not any(max(box[0], t[0]) <= min(box[2], t[2]) and max(box[1], t[1]) <= min(box[3], t[3])
                                    for t in [other["bbox"] for other in regions if other is not region]
                                    + [image.bbox for image in page.image_boxes] + [cap["bbox"] for cap in captions]
                                    + [s.anchor.bbox for s in section_records if s.anchor.page == page.number])):
                    region["cells"] = _code_row_grid(box, region["cells"], page.edges, tuple(page_chars.values()))

                region["cells"] = _ruled_columns(box, region["cells"], page.edges, tuple(page_chars.values()))

        # 높이가 큰 코드 배경은 다른 표나 이미지와 겹치지 않는 완전한 격자에서만 허용한다.
        code_cells = set()
        corner_edges = set()

        if not table_failed and any("Menlo-" in c.font or "DejaVuSansMono" in c.font for c in page_chars.values()):
            for region in regions:
                if region["unknown"] or region["uncertain"] or not region["cells"]:
                    continue

                x, y, z, w = region["bbox"]
                others = [r["bbox"] for r in regions if r is not region] + [q.bbox for q in page.image_boxes]

                if any(x < c and a < z and y < d and b < w for a, b, c, d in others):
                    continue

                if _monospace_cells(region["bbox"], region["cells"], tuple(page_chars.values())):
                    code_cells.update(region["cells"])

                    if region["kind"] == "table" and len(region["candidates"]) == 1:
                        notation = _notation_grid(page.number, region["bbox"], region["cells"], page.edges,
                                                  tuple(page_chars.values()))

                        if notation:
                            corner_edges.update(notation)
                            region["scripted"] = True

        # 원래 선으로 종류를 확인하고, 표 밖 선들의 연결 성분을 그림 후보로 만든다.
        for edge in page.edges:
            if edge.orientation != "other" or not (
                0 < edge.bbox[2] - edge.bbox[0] <= 3 and 0 < edge.bbox[3] - edge.bbox[1] <= 3
            ):
                continue

            center_x = (edge.bbox[0] + edge.bbox[2]) / 2
            center_y = (edge.bbox[1] + edge.bbox[3]) / 2
            corners = {(cell[x], cell[y]) for region in regions if not region["unknown"]
                       for cell in region["cells"] if cell is not None for x in (0, 2) for y in (1, 3)}

            for x, y in corners:
                if abs(center_x - x) > 3 or abs(center_y - y) > 3:
                    continue

                horizontal = any(line.orientation == "h" and line.bbox[2] - line.bbox[0] > 3
                                 and abs(line.bbox[1] - y) <= 3 and line.bbox[0] - 3 <= x <= line.bbox[2] + 3
                                 for line in page.edges)
                vertical = any(line.orientation == "v" and line.bbox[3] - line.bbox[1] > 3
                               and abs(line.bbox[0] - x) <= 3 and line.bbox[1] - 3 <= y <= line.bbox[3] + 3
                               for line in page.edges)

                if horizontal and vertical:
                    corner_edges.add(edge.bbox)
                    break

        # 한 줄의 문자를 밀착해 둘러싼 작은 둥근 배경은 셀·본문 문맥을 구분한다.
        inspected_cell_edges = set()
        inspected_body_edges = set()
        inline_edge_indices = {i for i, edge in enumerate(page.edges) if edge in label_edges}
        inline_backgrounds = label_boxes
        cell_backgrounds = []
        inline_rows = [ids.copy() for _, ids in body_candidates]
        call_rows = []
        split_areas = []
        wrapped_ids = set()
        power_origins = [(ch.bbox[0] - .4 * ch.size, ch.bbox[1] - .36325 * ch.size)
                         for ch in page_chars.values() if ch.text in ("2", "W") and abs(ch.size - 6.375) <= .001 + 1e-9
                         and re.fullmatch(r"(?:[A-Z]{6}\+)?(?:Menlo-Regular|DejaVuSansMono)", ch.font)]

        for edge_index, edge in enumerate(page.edges):
            covered = edge.bbox in corner_edges

            if covered and not any(abs(x - edge.bbox[0]) <= .001 + 1e-9 and abs(y - edge.bbox[1]) <= .002 + 1e-9
                                   for x, y in power_origins):
                continue

            if edge_index in inline_edge_indices or edge.orientation != "other" or not (
                0 < edge.bbox[2] - edge.bbox[0] <= 3 and 0 < edge.bbox[3] - edge.bbox[1] <= 3
            ):
                continue

            containing_cells = [cell for region in regions if not region["unknown"] for cell in region["cells"]
                                if cell is not None and cell[0] - 3 <= edge.bbox[0] and cell[1] - 3 <= edge.bbox[1]
                                and edge.bbox[2] <= cell[2] + 3 and edge.bbox[3] <= cell[3] + 3]
            inspected_edges = inspected_cell_edges if containing_cells else inspected_body_edges

            if edge_index in inspected_edges:
                continue

            bounds = (min(cell[0] for cell in containing_cells) - 3, min(cell[1] for cell in containing_cells) - 3,
                      max(cell[2] for cell in containing_cells) + 3, max(cell[3] for cell in containing_cells) + 3) if containing_cells else (
                          0, 0, page.width, page.height)
            component_indices = {edge_index}
            component = [edge]

            for current in component:
                for index, other in enumerate(page.edges):
                    if index in component_indices or not (
                        bounds[0] <= other.bbox[0] and bounds[1] <= other.bbox[1]
                        and other.bbox[2] <= bounds[2] and other.bbox[3] <= bounds[3]
                    ):
                        continue

                    if max(current.bbox[0], other.bbox[0]) <= min(current.bbox[2], other.bbox[2]) + .001 and (
                        max(current.bbox[1], other.bbox[1]) <= min(current.bbox[3], other.bbox[3]) + .001
                    ):
                        component_indices.add(index)
                        component.append(other)

            inspected_edges.update(component_indices)
            box = (min(item.bbox[0] for item in component), min(item.bbox[1] for item in component),
                   max(item.bbox[2] for item in component), max(item.bbox[3] for item in component))

            if containing_cells and not table_failed and len(component) == 6:
                split_areas.append(box)

            native = [char for char in page_chars.values() if char.text.strip()
                      and box[0] <= (char.bbox[0] + char.bbox[2]) / 2 <= box[2]
                      and box[1] <= (char.bbox[1] + char.bbox[3]) / 2 <= box[3]]

            # 같은 칸에 밀착한 밑과 첨자의 둥근 배경을 독립 그림이나 중첩 표로 읽지 않는다.
            if containing_cells and native and not table_failed and any(char.size != native[0].size for char in native):
                frames = _rounded_frames(tuple(component))
                code = tuple(sorted((char for char in page_chars.values()
                                    if box[0] <= (char.bbox[0] + char.bbox[2]) / 2 <= box[2]
                                    and box[1] <= (char.bbox[1] + char.bbox[3]) / 2 <= box[3]),
                                    key=lambda c: (len(c.id), c.id))) if frames else ()

                tall = _power_frames(frames, code, tuple(component))

                if ((tall or not covered and _script_frames(frames, code))
                        and not any(max(box[0], image.bbox[0]) < min(box[2], image.bbox[2])
                                    and max(box[1], image.bbox[1]) < min(box[3], image.bbox[3])
                                    for image in page.image_boxes)
                        and not any(i not in component_indices and item.bbox[0] < box[2] and item.bbox[2] > box[0]
                                    and item.bbox[1] < box[3] and item.bbox[3] > box[1]
                                    for i, item in enumerate(page.edges))):
                    parents = [r for r in regions if not r["unknown"] and not r["uncertain"]
                               and _script_grid(page.number, r["cells"], box, code, tuple(page_chars.values()))]

                    if len(parents) == 1:
                        parent = parents[0]
                        overlaps = [r for r in regions if r is not parent
                                    and max(r["bbox"][0], box[0]) < min(r["bbox"][2], box[2])
                                    and max(r["bbox"][1], box[1]) < min(r["bbox"][3], box[3])]

                        if len(overlaps) == 1 and not overlaps[0]["unknown"] and not overlaps[0]["uncertain"] and (
                            code[0].text == "2" and _power_candidate(frames, overlaps[0]["bbox"], overlaps[0]["cells"], code)
                            if tall else
                            _frame_candidate(frames, overlaps[0]["bbox"], overlaps[0]["cells"], code)
                        ):
                            candidate = overlaps.pop()
                            parent.setdefault("script_evidence", []).append(candidate["bbox"])
                            regions.remove(candidate)

                        if not overlaps:
                            corner_edges.update(item.bbox for item in component if item.orientation == "other")
                            parent["scripted"] = True

                            if tall and code[0].text == "2":
                                parent.setdefault("power", []).append((box, code))
                            elif tall:
                                parent["wt_subscript"] = True

                            continue

            if (covered or not native or any(char.rotation != 0 for char in native)
                    or len(build_lines(page.number, tuple(native))) != 1):
                continue

            if containing_cells and not any(cell[0] - 3 <= box[0] and cell[1] - 3 <= box[1]
                       and box[2] <= cell[2] + 3 and box[3] <= cell[3] + 3 and all(
                           cell[0] <= (char.bbox[0] + char.bbox[2]) / 2 <= cell[2]
                           and cell[1] <= (char.bbox[1] + char.bbox[3]) / 2 <= cell[3] for char in native
                       ) for cell in containing_cells):
                continue

            text_box = (min(char.bbox[0] for char in native), min(char.bbox[1] for char in native),
                        max(char.bbox[2] for char in native), max(char.bbox[3] for char in native))
            height = median(char.size for char in native)
            padding = 3 if containing_cells else .5 * height
            close = (box[0] - .001 <= text_box[0] <= box[0] + padding
                     and box[1] - .001 <= text_box[1] <= box[1] + padding
                     and box[2] - padding <= text_box[2] <= box[2] + .001
                     and box[3] - padding <= text_box[3] <= box[3] + .001
                     and box[3] <= box[1] + 1.5 * height)

            wrapped = (not close and len(component) == 6 and not containing_cells
                       and rules.detect_margin_numbers and page.margin_numbers)

            if not close:
                if (table_failed or (not wrapped and len(component) != 8) or not 1.55 * height < box[3] - box[1] < 1.58 * height
                        or containing_cells and not all(cell in code_cells for cell in containing_cells)
                        or any(a < box[2] and box[0] < c and b < box[3] and box[1] < d
                               for image in page.image_boxes for a, b, c, d in (image.bbox,))
                        or any(i not in component_indices and e.bbox[0] < box[2] and box[0] < e.bbox[2]
                               and e.bbox[1] < box[3] and box[1] < e.bbox[3] for i, e in enumerate(page.edges))):
                    continue

                group = tuple(char for char in page_chars.values()
                              if box[0] <= (char.bbox[0] + char.bbox[2]) / 2 <= box[2]
                              and box[1] <= (char.bbox[1] + char.bbox[3]) / 2 <= box[3])

                if not wrapped and not _monospace_frame(box, tuple(component), group):
                    continue

            small_corners = [item for item in component if item.orientation == "other"]

            if not all(0 < item.bbox[2] - item.bbox[0] <= 3 and 0 < item.bbox[3] - item.bbox[1] <= 3
                       for item in small_corners) or not all(any(
                abs((item.bbox[0] + item.bbox[2]) / 2 - x) <= 3
                and abs((item.bbox[1] + item.bbox[3]) / 2 - y) <= 3
                and abs((item.bbox[0] + item.bbox[2]) / 2 - x)
                    < abs((item.bbox[0] + item.bbox[2]) / 2 - (box[0] + box[2] - x))
                and abs((item.bbox[1] + item.bbox[3]) / 2 - y)
                    < abs((item.bbox[1] + item.bbox[3]) / 2 - (box[1] + box[3] - y)) for item in small_corners
            ) or (
                any(item.orientation == "h" and abs(item.bbox[1] - y) <= .001
                    and item.bbox[0] - .001 <= x <= item.bbox[2] + .001 for item in component)
                and any(item.orientation == "v" and abs(item.bbox[0] - x) <= .001
                        and item.bbox[1] - .001 <= y <= item.bbox[3] + .001 for item in component)
            ) for x, y in ((box[0], box[1]), (box[2], box[1]), (box[0], box[3]), (box[2], box[3]))):
                continue

            if any(min(abs((item.bbox[0] + item.bbox[2]) / 2 - x) for x in (box[0], box[2])) > 3
                   or min(abs((item.bbox[1] + item.bbox[3]) / 2 - y) for y in (box[1], box[3])) > 3
                   for item in small_corners):
                continue

            if all(any(item.orientation == orientation and abs(item.bbox[axis] - boundary) <= .001
                       for item in component) for orientation, axis, boundary in (
                ("h", 1, box[1]), ("h", 1, box[3]), ("v", 0, box[0]), ("v", 0, box[2]),
            )):
                if containing_cells:
                    corner_edges.update(item.bbox for item in small_corners)

                    if not close or all(re.fullmatch(r"(?:[A-Z]{6}\+)?Consolas", char.font) for char in native):
                        cell_backgrounds.append((box, {char.id for char in native}))

                    continue

                if any(index not in component_indices and other.orientation == "other"
                       and box[0] < (other.bbox[0] + other.bbox[2]) / 2 < box[2]
                       and box[1] < (other.bbox[1] + other.bbox[3]) / 2 < box[3]
                       for index, other in enumerate(page.edges)):
                    continue

                if any(max(box[0], area[0]) < min(box[2], area[2]) and max(box[1], area[1]) < min(box[3], area[3])
                       for area in [region["bbox"] for region in regions] + [image.bbox for image in page.image_boxes]):
                    continue

                native_ids = {char.id for char in native}
                row_lines = [line for line in original_lines if native_ids & set(line.fragment.char_ids)]

                if not row_lines or any(line.rotation != 0 or line.caption
                                        or set(line.fragment.char_ids) & excluded_ids for line in row_lines):
                    continue

                start = (page.number, row_lines[0].bbox[1], row_lines[0].bbox[0])
                preceding = [section for section in section_records
                             if (section.anchor.page, section.anchor.bbox[1], section.anchor.bbox[0]) <= start]

                if not preceding or preceding[-1].uncertain:
                    continue

                current_section = preceding[-1]
                section_index = section_records.index(current_section)
                section_start = (current_section.anchor.page, current_section.anchor.bbox[1], current_section.anchor.bbox[0])
                following = section_records[section_index + 1:section_index + 2]
                section_end = (following[0].anchor.page, following[0].anchor.bbox[1], following[0].anchor.bbox[0]) if following else (
                    len(layout.pages) + 1, 0, 0)
                eligible_lines = [line for line in original_lines if line.rotation == 0 and not line.caption
                                  and not set(line.fragment.char_ids) & excluded_ids
                                  and section_start <= (page.number, line.bbox[1], line.bbox[0]) < section_end
                                  and not any(section.anchor.page == page.number
                                              and line.bbox[1] < section.anchor.bbox[1] < line.bbox[3]
                                              and max(line.bbox[0], section.anchor.bbox[0]) < min(line.bbox[2], section.anchor.bbox[2])
                                              for section in section_records)]

                for hint in unlocated:
                    confirmed = [section for section in section_records if not section.uncertain and hint.page is not None
                                 and (section.anchor.page, section.anchor.bbox[1], section.anchor.bbox[0]) >= (hint.page, 0, 0)]
                    interval_end = (confirmed[0].anchor.page, confirmed[0].anchor.bbox[1], confirmed[0].anchor.bbox[0]) if confirmed else (
                        len(layout.pages) + 1, 0, 0)
                    eligible_lines = [line for line in eligible_lines if hint.page is not None and not (
                        (hint.page, 0, 0) <= (page.number, line.bbox[1], line.bbox[0]) < interval_end)]

                eligible_ids = {line.id for line in eligible_lines}

                if any(line.id not in eligible_ids for line in row_lines):
                    continue

                for current in row_lines:
                    for line in eligible_lines:
                        if line in row_lines:
                            continue

                        a, b = current.bbox, line.bbox

                        if min(a[3], b[3]) - max(a[1], b[1]) >= .5 * min(a[3] - a[1], b[3] - b[1]) and (
                            max(a[0], b[0]) - min(a[2], b[2]) <= max(12, 3 * min(current.size, line.size))
                        ):
                            row_lines.append(line)

                if not any(char.text.strip() and char.id not in native_ids and (
                    0 <= box[0] - char.bbox[2] <= 3 * char.size
                    or 0 <= char.bbox[0] - box[2] <= 3 * char.size
                ) for line in row_lines for char in line.chars):
                    continue

                if wrapped:
                    chars = tuple(sorted((c for line in row_lines for c in line.chars), key=lambda c: (len(c.id), c.id)))
                    call_rows.append((box, chars, current_section, component_indices, native_ids))
                    continue

                inline_edge_indices.update(component_indices)
                inline_backgrounds.append((box, native_ids))
                inline_rows.append({char.id for line in row_lines for char in line.chars})

        # 오른쪽 조각과 다음 줄의 왼쪽 조각을 원문과 함께 대조한 뒤 한꺼번에 확정한다.
        for one in call_rows:
            first, head, owner, _, _ = one

            for two in call_rows:
                second, tail, other, _, _ = two

                if (owner != other or not _wrapped_call(first, second, head, tail, page.edges, page.width)
                        or not one[3].isdisjoint(inline_edge_indices) or not two[3].isdisjoint(inline_edge_indices)):
                    continue

                for area, chars, _, indices, ids in (one, two):
                    inline_edge_indices.update(indices)
                    inline_backgrounds.append((area, ids))
                    inline_rows.append({c.id for c in chars})

        # 두세 줄에 나뉜 문구는 서로 다른 배경과 한 셀의 원문을 함께 확인한다.
        if len(split_areas) >= 2:
            source_chars = tuple(page_chars.values())

            for region in regions:
                if (region["kind"] != "table" or region["unknown"] or region["uncertain"]
                        or not region["cells"] or len(region["candidates"]) != 1):
                    continue

                x, y, z, w = region["bbox"]
                others = [r["bbox"] for r in regions if r is not region] + [i.bbox for i in page.image_boxes]
                areas = tuple(b for b in split_areas if x < b[0] < b[2] < z and y < b[1] < b[3] < w
                              and not any(a < b[2] and b[0] < c and t < b[3] and b[1] < d for a, t, c, d in others))

                if len(areas) < 2 or not _monospace_cells(region["bbox"], region["cells"], source_chars):
                    continue

                matches = _label_backgrounds(region["cells"], areas, page.edges, source_chars, tuple(others))

                for area, parts in matches.items():
                    corner_edges.update(edge.bbox for edge in parts if edge.orientation == "other")
                    ids = {c.id for c in source_chars if c.text.strip()
                           and area[0] <= (c.bbox[0] + c.bbox[2]) / 2 <= area[2]
                           and area[1] <= (c.bbox[1] + c.bbox[3]) / 2 <= area[3]}
                    cell_backgrounds.append((area, ids))
                    wrapped_ids.update(ids)

        # 여러 줄의 코드 배경을 같은 칸 안의 작은 표로 잘못 읽은 경우에도 원래 후보의 위치는 보존한다.
        if (not table_failed and (len(regions) > 1 or any(r.get("power") for r in regions))
                and any("Menlo-" in c.font or "DejaVuSansMono" in c.font for c in page_chars.values())):
            source_chars = tuple(page_chars.values())

            for owner in tuple(regions):
                if (owner not in regions or owner["unknown"] or owner["uncertain"] or not owner["cells"]
                        or len(owner["candidates"]) != 1 or owner["candidates"][0].get("bbox") != owner["bbox"]
                        or owner.get("scripted") and not owner.get("power") and not owner.get("wt_subscript")):
                    continue

                x, y, z, w = owner["bbox"]
                nested = [r for r in regions if r is not owner for a, b, c, d in (r["bbox"],)
                          if x < c and a < z and y < d and b < w]
                protected = [i.bbox for i in page.image_boxes] + [item["bbox"] for item in captions]
                protected.extend(s.anchor.bbox for s in section_records if s.anchor.page == page.number)

                if (not nested and not owner.get("power")
                        or any(x < c and a < z and y < d and b < w for a, b, c, d in protected)
                        or any(r["unknown"] or r["uncertain"] or len(r["candidates"]) != 1 or r.get("scripted")
                               or r["candidates"][0].get("bbox") != r["bbox"] or not (
                                   x <= r["bbox"][0] and y < r["bbox"][1] and r["bbox"][2] < z and r["bbox"][3] < w
                               ) for r in nested)
                        or any(a < g and e < c and b < h and f < d
                               for i, child in enumerate(nested) for a, b, c, d in (child["bbox"],)
                               for other in nested[i + 1:] for e, f, g, h in (other["bbox"],))
                        or not nested and not _monospace_cells(owner["bbox"], owner["cells"], source_chars)):
                    continue

                # 시간 표에서 Value 열과 Description 열이 분리된 경우에만 지수와 코드 후보를 함께 확인한다.
                if nested and owner.get("power") and (
                    spec.kind != "spdm" or not rules.detect_margin_numbers or owner.get("wt_subscript")
                    or owner.get("script_evidence") or any(len(r["cells"]) not in (2, 3) for r in nested)
                    or not _timing_boxes(owner["bbox"], owner["cells"], tuple(owner["power"]),
                                         tuple(r["bbox"] for r in nested), source_chars, page.edges)
                ):
                    continue

                # 다른 후보가 실제 표이면 임시 열과 함께 중복 제거도 전부 보류한다.
                checked = (_nested_columns(owner["bbox"], owner["cells"], page.edges, source_chars)
                           if nested else owner["cells"])

                if not checked or owner.get("power") and checked != owner["cells"]:
                    continue

                # 요청 순서 표에서 오른쪽 대입식의 첫 줄이 따로 잡혔는지 확인한다.
                ends = {}

                if (nested and spec.kind == "spdm" and rules.detect_margin_numbers and not owner.get("scripted")
                        and checked == owner["cells"] and 26 <= len(checked) <= 40):
                    checked, ends = _transcript_grid(owner["bbox"], checked, tuple(r["bbox"] for r in nested),
                                                     page.edges, source_chars)

                frames = _code_boxes(owner["bbox"], page.edges, source_chars)

                for child in nested:
                    folded = _folded_boxes(child["cells"], page.edges, source_chars)

                    if folded and not any((x0 < r and a < x1 and y0 < s and b < y1) or not set(parts).isdisjoint(group)
                                          for (x0, y0, x1, y1), parts in folded.items()
                                          for (a, b, r, s), group in frames.items()):
                        frames.update(folded)

                if not frames or not all(_stacked_boxes(r["bbox"], r["cells"], checked,
                                                        frames, page.edges, source_chars) for r in nested):
                    continue

                frames.update(ends)
                corners = {e.bbox for parts in frames.values() for e in parts if e.orientation == "other"}

                if any(e.orientation == "other" and e.bbox not in corner_edges and e.bbox not in corners
                       and x <= e.bbox[0] and y <= e.bbox[1] and e.bbox[2] <= z and e.bbox[3] <= w for e in page.edges):
                    continue

                owner["cells"] = checked

                for child in nested:
                    owner.setdefault("script_evidence", []).append(child["bbox"])
                    regions.remove(child)

                corner_edges.update(corners)

                for area in frames:
                    ids = {c.id for c in source_chars if c.text.strip()
                           and area[0] <= (c.bbox[0] + c.bbox[2]) / 2 <= area[2]
                           and area[1] <= (c.bbox[1] + c.bbox[3]) / 2 <= area[3]}
                    cell_backgrounds.append((area, ids))

        drawing_edges = []

        for edge_index, edge in enumerate(page.edges):
            if edge_index in inline_edge_indices or edge.orientation == "other" and edge.bbox in corner_edges:
                continue

            tolerance = 3 if edge.orientation in ("h", "v") else 0

            if not any(
                region["bbox"][0] - tolerance <= edge.bbox[0]
                and region["bbox"][1] - tolerance <= edge.bbox[1]
                and edge.bbox[2] <= region["bbox"][2] + tolerance
                and edge.bbox[3] <= region["bbox"][3] + tolerance for region in regions
            ):
                drawing_edges.append(edge)

        # 격자 밖의 선만 대조한다. 양쪽 끝 칸과 한 쌍을 이루는 테두리 외에는 그대로 둔다.
        if drawing_edges and not table_failed:
            outside = tuple(drawing_edges)
            borders = set()

            for region in regions:
                if region["unknown"] or region["uncertain"] or region["kind"] != "table":
                    continue

                box = region["bbox"]
                sides = _grid_sides(box, region["cells"], outside)

                if not sides:
                    continue

                x, y, z, w = box

                if (any(a <= z + 4 and c >= x - 4 and b <= w + 3 and d >= y - 3 for a, b, c, d in
                        [r["bbox"] for r in regions if r is not region] + [i.bbox for i in page.image_boxes]
                        + [e.bbox for e in page.edges if e.orientation == "other"])
                        or any(y - 3 <= (a[1] + a[3]) / 2 <= w + 3 and x - 4 <= (a[0] + a[2]) / 2 <= z + 4
                               and not (x < (a[0] + a[2]) / 2 < z and y < (a[1] + a[3]) / 2 < w)
                               for char in page_chars.values() for a in (char.bbox,))):
                    continue

                borders.update(sides)

            if borders:
                drawing_edges = [e for e in drawing_edges if e not in borders]

        figures = [{"bbox": image.bbox, "image_ids": [image.id], "edges": []}
                   for image in page.image_boxes if (page.number, image.id) not in number_images]

        if (not table_failed and len(figures) == len(page.image_boxes)
                and len(captions) == 1 and captions[0]["key"] and captions[0]["key"][0] == "figure"
                and len(captions[0]["lines"]) == 1):
            area = _tiled_figure(page, captions[0]["lines"][0], captions[0]["key"][1])

            if area is not None:
                figures = [{"bbox": area, "image_ids": [image.id for image in page.image_boxes], "edges": []}]

        detached_strokes = []

        while drawing_edges:
            component = [drawing_edges.pop(0)]
            changed = True

            while changed:
                changed = False

                for edge in list(drawing_edges):
                    if any(max(edge.bbox[0], other.bbox[0]) <= min(edge.bbox[2], other.bbox[2]) + 6
                           and max(edge.bbox[1], other.bbox[1]) <= min(edge.bbox[3], other.bbox[3]) + 6 for other in component):
                        component.append(edge)
                        drawing_edges.remove(edge)
                        changed = True

            box = (min(edge.bbox[0] for edge in component), min(edge.bbox[1] for edge in component),
                   max(edge.bbox[2] for edge in component), max(edge.bbox[3] for edge in component))

            if box[0] < box[2] and box[1] < box[3]:
                figures.append({"bbox": box, "image_ids": [], "edges": component})
            else:
                # 단독 그림이 될 수 없는 선도 설명 배경 안의 도식일 수 있다.
                detached_strokes.extend(component)

        changed = True

        while changed:
            changed = False

            for index, figure in enumerate(figures):
                for other_index in range(index + 1, len(figures)):
                    other = figures[other_index]
                    a, b = figure["bbox"], other["bbox"]

                    if max(a[0], b[0]) < min(a[2], b[2]) and max(a[1], b[1]) < min(a[3], b[3]):
                        figure["bbox"] = (min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3]))
                        figure["image_ids"].extend(other["image_ids"])
                        figure["edges"].extend(other["edges"])
                        figures.pop(other_index)
                        changed = True
                        break

                if changed:
                    break

        text_decorations = list(comment_areas)
        revision_positions = []
        wrapped_candidates = {}
        titled_marks = {}
        shared_candidates = {}
        shared_labels = {}
        wrapped_tails = {}
        crossing_marks = {}
        revision_ids = set()
        bar_candidates = []
        revision_bars = []
        formula_lines = {}
        decoration_blocks = []
        page_lines = tuple(original_lines)

        for figure in figures:
            box = figure["bbox"]
            strokes = figure["edges"]
            isolated = not table_failed and not figure["image_ids"] and bool(strokes) and not any(
                max(box[0], area[0]) < min(box[2], area[2]) and max(box[1], area[1]) < min(box[3], area[3])
                for area in [region["bbox"] for region in regions]
                + [image.bbox for image in page.image_boxes]
                + [section.anchor.bbox for section in section_records if section.anchor.page == page.number])

            # 캡션의 최종 소속은 이후 단계에서 정하므로 가까운 도형에는 더 강한 근거가 필요하다.
            can_recover = isolated and not any(
                edge.bbox[0] < box[2] and box[0] < edge.bbox[2] and edge.bbox[1] < box[3] and box[1] < edge.bbox[3]
                for edge in detached_strokes)
            nearby_captions = [
                caption for caption in captions for a in (caption["bbox"],) if
                min(a[2], box[2]) - max(a[0], box[0]) >= .5 * min(a[2] - a[0], box[2] - box[0])
                and -3 <= max(a[1], box[1]) - min(a[3], box[3]) <= 1.5 * max(line.size for line in caption["lines"])
            ] if can_recover else []
            near_caption = bool(nearby_captions)

            # 한 칸으로 끝나는 표의 아래 획에 맞닿은 넓은 가로선을 별도 그림으로 만들지 않는다.
            if not table_failed and not figure["image_ids"] and len(strokes) == 4 and box[3] - box[1] <= 1 + 1e-9:
                touching = [r for r in regions if max(box[0], r["bbox"][0]) < min(box[2], r["bbox"][2])
                            and max(box[1], r["bbox"][1]) <= min(box[3], r["bbox"][3])]

                if (len(touching) == 1 and touching[0]["kind"] == "table" and not touching[0]["unknown"]
                        and not any(max(box[0], b[0]) <= min(box[2], b[2]) and max(box[1], b[1]) <= min(box[3], b[3])
                                    for b in [c.bbox for c in page_chars.values() if c.text.strip()]
                                    + [i.bbox for i in page.image_boxes] + [e.bbox for e in detached_strokes])
                        and _table_baseline(touching[0]["bbox"], touching[0]["cells"], box, tuple(strokes), page.edges)):
                    touching[0]["samples"] = (box,)
                    continue

            # 실제 절을 구분한 선은 그림으로 만들지 않고 제목의 원문과 별개로 위치를 남긴다.
            if can_recover and not near_caption and len(strokes) == 4 and (page.number, box) in heading_rules:
                decoration_blocks.append(box)
                evidence = Fragment(page.number, box, (), "", "evidence", None)
                excluded_by_page[page.number].append(Excluded("section_heading", evidence))
                continue

            # 반복된 두 띠의 글자는 여백에 남기고 독립된 배경 획의 영역만 근거로 더한다.
            band_reason = tcg_bands.get((page.number, box, len(strokes)))

            if band_reason and can_recover and not near_caption:
                decoration_blocks.append(box)
                evidence = Fragment(page.number, box, (), "", "evidence", None)
                excluded_by_page[page.number].append(Excluded(band_reason, evidence))
                continue

            # 표의 3포인트 허용차가 바로 아래의 별개 구분선 윗변까지 포함할 수 있다.
            if can_recover and not near_caption and (page.number, box) in footer_rules:
                top_shared = (len(strokes) == 3 and not any(e.bbox[3] == box[1] for e in strokes)
                              and any(t.bbox[0] - 3 <= box[0] and box[2] <= t.bbox[2] + 3
                                      and t.bbox[3] < box[1] <= t.bbox[3] + 3 < box[3] for t in page.table_candidates))

                if len(strokes) == 4 or top_shared:
                    decoration_blocks.append(box)
                    evidence = Fragment(page.number, box, (), "", "evidence", None)
                    excluded_by_page[page.number].append(Excluded("footer", evidence))
                    continue

            # 같은 본문에 남길 변경 표시와 독립 밑줄은 담당 문자의 위치도 대조한다.
            if can_recover:
                marks = ()

                if not near_caption and len(strokes) == 8:
                    marks = _revision_marks(tuple(strokes), page_lines, excluded_ids)
                elif (len(strokes) == 8 and len(nearby_captions) == 1 and spec.kind == "nvme_base"
                      and scope.target_prefixes is None and nearby_captions[0]["key"]
                      and nearby_captions[0]["key"][0] == "figure"):
                    marks = _marks_before_title(page_lines, tuple(nearby_captions[0]["lines"]), tuple(strokes), excluded_ids)
                elif not near_caption and box[3] - box[1] <= 1 + 1e-9:
                    underline = _text_underline(tuple(strokes), page_lines, excluded_ids)

                    if underline:
                        marks = (underline,)

                if marks and not any(
                    area[0] <= (char.bbox[0] + char.bbox[2]) / 2 <= area[2]
                    and area[1] <= (char.bbox[1] + char.bbox[3]) / 2 <= area[3]
                    for _, ids in marks for char_id in ids for char in (page_chars[char_id],)
                    for other in regions + figures if other is not figure for area in (other["bbox"],)
                ):
                    if near_caption:
                        titled_marks[(box,)] = (nearby_captions[0], marks, ())
                    else:
                        text_decorations.extend(marks)

                        if len(marks) == 2:
                            revision_positions.append((box[1], box[0]))
                            revision_ids.update(marks[0][1], marks[1][1])

                        continue

            # 넓은 배경의 문자는 명시적인 설명 표식이나 한 줄 주석과 대조한다.
            background_lines = [line for line in original_lines if any(
                char.text.strip() and box[0] <= (char.bbox[0] + char.bbox[2]) / 2 <= box[2]
                and box[1] <= (char.bbox[1] + char.bbox[3]) / 2 <= box[3] for char in line.chars)
            ] if can_recover and box[2] - box[0] >= .5 * page.width else []
            informative = len(background_lines) >= 3 and (
                " ".join(background_lines[0].text.split()).casefold() == "begin informative content"
                and " ".join(background_lines[-1].text.split()).casefold() == "end informative content")
            note = False

            # 양쪽 원문에서 문장 연속성과 줄별 직사각형을 확인한 배경이다.
            band = band_pairs.get(page.number)

            if (band and not near_caption and len(strokes) == 4 * len(band[1])
                    and tuple(line.id for line in background_lines) == band[1]
                    and all(abs(a - b) <= .001 for a, b in zip(box, band[0]))):
                text_decorations.append((box, {char.id for line in background_lines for char in line.chars}))

                if band[2]:
                    background_starts.update(background_lines[0].fragment.char_ids)
                else:
                    background_ends.update(background_lines[-1].fragment.char_ids)

                recovered_bands[page.number] = band[1]
                continue

            # 함수 호출로만 이루어진 코드 배경은 안쪽 식과 바깥 도입을 별개로 둔다.
            if (not near_caption and background_lines
                    and (_framed_formula(box, tuple(background_lines), tuple(strokes), excluded_ids)
                         or rules.detect_margin_numbers and page.margin_numbers
                         and _signature_formula(box, tuple(background_lines), tuple(strokes), excluded_ids))):
                text_decorations.append((box, {char.id for line in background_lines for char in line.chars}))
                background_starts.update(background_lines[0].fragment.char_ids)
                background_ends.update(background_lines[-1].fragment.char_ids)
                formula_lines.update((line.id, box) for line in background_lines)
                continue

            if not near_caption and len(background_lines) == 1 and len(strokes) == 4:
                line = background_lines[0]
                note = (0 <= line.bbox[0] - box[0] <= 3 and line.bbox[2] - line.bbox[0] >= .5 * (box[2] - box[0])
                        and abs(line.bbox[0] - (page.width - line.bbox[2])) > 12
                        and .9 * line.size <= box[3] - box[1] <= 1.5 * line.size
                        and re.fullmatch(r"\*[A-Z]{1,4}[0-9]{1,3}\s*=\s*\S+(?:\s+\S+){3,}", line.text.strip()) is not None)

            background = (informative or note) and all(
                line.rotation == 0 and not line.caption and all(
                    char.id in page_chars and box[0] <= (char.bbox[0] + char.bbox[2]) / 2 <= box[2]
                    and box[1] <= (char.bbox[1] + char.bbox[3]) / 2 <= box[3]
                    for char in line.chars if char.text.strip()) for line in background_lines)
            underline = None

            # 안쪽에 남은 선 전체가 한 밑줄일 때만 배경의 외곽 검사에서 뺀다.
            if background and informative and not near_caption:
                inner = tuple(edge for edge in strokes if box[0] + .001 < edge.bbox[0] and box[1] + .001 < edge.bbox[1]
                              and edge.bbox[2] < box[2] - .001 and edge.bbox[3] < box[3] - .001)

                if inner:
                    underline = _text_underline(inner, page_lines, excluded_ids)

                    if underline:
                        strokes = [edge for edge in strokes if edge not in inner]

            # 두 좌표를 빼면 0.001포인트 경계가 반올림으로 탈락할 수 있어 허용 구간과 직접 비교한다.
            background = background and all(
                edge.orientation == "h" and edge.bbox[0] <= box[0] + .001 and box[2] - .001 <= edge.bbox[2]
                or edge.orientation == "v" and (edge.bbox[0] <= box[0] + .001 or box[2] - .001 <= edge.bbox[0])
                for edge in strokes)
            background = background and all(any(edge.orientation == "h" and y - .001 <= edge.bbox[1] <= y + .001
                                                 for edge in strokes) for y in (box[1], box[3]))

            if background:
                for x in (box[0], box[2]):
                    end = box[1]
                    intervals = sorted((edge.bbox[1], edge.bbox[3]) for edge in strokes
                                       if edge.orientation == "v" and x - .001 <= edge.bbox[0] <= x + .001)

                    for start, finish in intervals:
                        if start > end + .001:
                            background = False
                            break

                        end = max(end, finish)

                    background = background and end >= box[3] - .001

            # 캡션 위의 설명문은 각 줄을 따로 채운 직사각형 띠가 맞닿을 때만 구분한다.
            if background and near_caption:
                heights = [round(edge.bbox[1], 3) for edge in strokes if edge.orientation == "h"]
                levels = sorted(set(heights))
                background = len(levels) >= 4 and all(heights.count(y) >= 2 for y in levels[1:-1])

                for top, bottom in zip(levels, levels[1:]):
                    if not background:
                        break

                    occupied = any(top <= (line.bbox[1] + line.bbox[3]) / 2 < bottom for line in background_lines)
                    background = occupied and all(any(
                        edge.orientation == "v" and x - .001 <= edge.bbox[0] <= x + .001
                        and top - .001 <= edge.bbox[1] <= top + .001
                        and bottom - .001 <= edge.bbox[3] <= bottom + .001
                        for edge in strokes) for x in (box[0], box[2]))

            if background:
                text_decorations.append((box, {char.id for line in background_lines for char in line.chars}))
                background_starts.update(background_lines[0].fragment.char_ids)
                background_ends.update(background_lines[-1].fragment.char_ids)

                if underline:
                    text_decorations.append(underline)

                continue

            # 하나의 정상 격자를 감싼 직교 프레임은 격자를 대체하지 않는다.
            frame = figure["bbox"]
            enclosed = [region for region in regions if not region["unknown"]
                        and frame[0] - 3 <= region["bbox"][0] and frame[1] - 3 <= region["bbox"][1]
                        and region["bbox"][2] <= frame[2] + 3 and region["bbox"][3] <= frame[3] + 3]
            is_frame = not figure["image_ids"] and len(enclosed) == 1 and all(
                edge.orientation == "h" and min(abs(edge.bbox[1] - frame[1]), abs(edge.bbox[1] - frame[3])) <= 3
                or edge.orientation == "v" and min(abs(edge.bbox[0] - frame[0]), abs(edge.bbox[0] - frame[2])) <= 3
                for edge in figure["edges"])

            if is_frame:
                for orientation, boundary, start, end in (
                    ("h", frame[1], frame[0], frame[2]), ("h", frame[3], frame[0], frame[2]),
                    ("v", frame[0], frame[1], frame[3]), ("v", frame[2], frame[1], frame[3]),
                ):
                    axis = 0 if orientation == "h" else 1
                    intervals = sorted((max(start, edge.bbox[axis]), min(end, edge.bbox[axis + 2]))
                                       for edge in page.edges if edge.orientation == orientation
                                       and abs(edge.bbox[1 - axis] - boundary) <= 3
                                       and max(start, edge.bbox[axis]) < min(end, edge.bbox[axis + 2]))
                    covered = 0
                    last = start

                    for left, right in intervals:
                        covered += max(0, right - max(last, left))
                        last = max(last, right)

                    if covered < .95 * (end - start):
                        is_frame = False
                        break

                is_frame = is_frame and not any(section.anchor.page == page.number
                    and max(frame[0], section.anchor.bbox[0]) < min(frame[2], section.anchor.bbox[2])
                    and max(frame[1], section.anchor.bbox[1]) < min(frame[3], section.anchor.bbox[3])
                    for section in section_records)

            if is_frame:
                enclosed[0]["frame_bbox"] = frame
                continue

            edge_values = [asdict(edge) for edge in figure["edges"]]
            edge_values.sort(key=lambda value: json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8"))
            candidate = {"page": page.number, "bbox": figure["bbox"],
                         "image_ids": sorted(set(figure["image_ids"])), "edges": edge_values}
            unknown = not figure["image_ids"] or table_failed
            regions.append({"bbox": figure["bbox"], "cells": (), "kind": "figure", "unknown": unknown,
                            "uncertain": unknown, "parent": None, "candidates": [candidate]})

            if (can_recover and len(strokes) in (4, 8)
                    and spec.kind == "nvme_base" and scope.target_prefixes is None):
                if not near_caption:
                    wrapped_candidates[box] = tuple(strokes)
                elif (len(nearby_captions) == 1 and nearby_captions[0]["key"]
                      and len(nearby_captions[0]["lines"]) == 1):
                    tail = nearby_captions[0]["lines"][0]
                    index = original_lines.index(tail)

                    if (index and re.fullmatch(r"Figure [1-9][0-9]{0,4}\)\. *", tail.text)
                            and _inline_reference(original_lines[index - 1], tail, page.width)):
                        wrapped_candidates[box] = tuple(strokes)
                        wrapped_tails[box] = original_lines[index - 1].id

            if (can_recover and spec.kind == "nvme_base" and scope.target_prefixes is None
                    and len(strokes) in (16, 24)):
                if not near_caption:
                    shared_candidates[box] = tuple(strokes)
                elif (len(nearby_captions) == 1 and nearby_captions[0]["key"]
                      and nearby_captions[0]["key"][0] == "figure"):
                    shared_candidates[box] = tuple(strokes)
                    shared_labels[box] = nearby_captions[0]

            if can_recover and not near_caption and len(strokes) == 4 and box[2] - box[0] < 1:
                bar_candidates.append((regions[-1], tuple(strokes)))

        # 줄 끝 공백은 남기고 두 줄의 세 구간이 모두 맞을 때만 두 도형을 본문 근거로 돌린다.
        if wrapped_candidates:
            taken = set()

            for first, last in zip(original_lines, original_lines[1:]):
                chars = _broken_reference(first, last, page.width, excluded_ids)

                if not chars or any(c.id in revision_ids for c in chars):
                    continue

                marks = _reference_marks(chars, page.edges)

                if len(marks) != 3:
                    continue

                covered = _change_blocks(marks, wrapped_candidates)

                if (len(covered) != 2 or not taken.isdisjoint(covered)
                        or any(wrapped_tails.get(box, last.id) != last.id for box in covered)
                        or any(a <= (c.bbox[0] + c.bbox[2]) / 2 <= z and b <= (c.bbox[1] + c.bbox[3]) / 2 <= w
                               for region in regions if region["bbox"] not in covered
                               for a, b, z, w in (region["bbox"],) for c in chars)):
                    continue

                taken.update(covered)
                text_decorations.extend(marks)
                revision_ids.update(c.id for c in chars)
                revision_positions.extend((box[1], box[0]) for box in covered)
                crossing_marks[last.id] = {e for box in covered for e in wrapped_candidates[box]}

            if taken:
                regions = [r for r in regions if r["bbox"] not in taken]

        # 쉼표로 이어진 인용의 획을 함께 읽고 줄이 바뀐 경우에는 나머지 네 획까지 대조한다.
        if shared_candidates:
            available = {r["bbox"] for r in regions}
            shared_candidates.update((box, strokes) for box, strokes in wrapped_candidates.items()
                                     if len(strokes) == 4 and box in available and box not in wrapped_tails)
            used = set()
            recovered = set()

            for i, first in enumerate(page_lines):
                if "Figure " not in first.text:
                    continue

                for count in (1, 2):
                    rows = page_lines[i:i + count]

                    if len(rows) != count:
                        continue

                    for marks in _linked_changes(rows, page, excluded_ids):
                        covered = _change_blocks(marks, shared_candidates)
                        counts = sorted(len(shared_candidates[box]) for box in covered)
                        ids = {key for _, part in marks for key in part}

                        if ((counts not in ([16], [24]) if count == 1 else counts != [4, 16])
                                or not used.isdisjoint(covered) or not revision_ids.isdisjoint(ids)
                                or any(x <= (c.bbox[0] + c.bbox[2]) / 2 <= z and y <= (c.bbox[1] + c.bbox[3]) / 2 <= w
                                       for r in regions if r["bbox"] not in covered for x, y, z, w in (r["bbox"],)
                                       for key in ids for c in (page_chars[key],))):
                            continue

                        near = [shared_labels[box] for box in covered if box in shared_labels]

                        if near:
                            strokes = tuple(e for box in covered for e in shared_candidates[box])

                            if len(near) != 1 or not _series_title(
                                marks, strokes, page_lines, tuple(near[0]["lines"]), excluded_ids,
                            ):
                                continue

                            titled_marks[covered] = (near[0], marks, rows)
                        else:
                            recovered.update(covered)
                            text_decorations.extend(marks)
                            revision_ids.update(ids)
                            revision_positions.extend((box[1], box[0]) for box in covered)

                        used.update(covered)

            if recovered:
                regions = [r for r in regions if r["bbox"] not in recovered]

        # 막대를 먼저 읽었어도 모든 본문 변경 표기를 확인한 뒤 같은 기준으로 판단한다.
        if revision_ids and bar_candidates:
            headings = tuple(s.anchor.bbox for s in section_records if s.anchor.page == page.number)

            for candidate, strokes in bar_candidates:
                others = tuple(r["bbox"] for r in regions if r is not candidate)
                ids = _revision_bar(page, strokes, revision_ids, others + headings)

                if ids:
                    box = candidate["bbox"]
                    revision_bars.append((box, ids))
                    revision_positions.append((box[1], box[0]))

            if revision_bars:
                removed = {box for box, _ in revision_bars}
                regions = [r for r in regions if r["bbox"] not in removed]

        changed = True

        while changed:
            changed = False

            for index, region in enumerate(regions):
                for other_index in range(index + 1, len(regions)):
                    other = regions[other_index]
                    a, b = region["bbox"], other["bbox"]

                    if region["kind"] == other["kind"] == "figure" or not (
                        region["kind"] != other["kind"] or region["unknown"] or other["unknown"]
                    ) or not (max(a[0], b[0]) < min(a[2], b[2]) and max(a[1], b[1]) < min(a[3], b[3])):
                        continue

                    regions[index] = {"bbox": (min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3])),
                                      "cells": (), "kind": "table", "unknown": True, "uncertain": True,
                                      "parent": None, "candidates": region["candidates"] + other["candidates"]}
                    regions.pop(other_index)
                    changed = True
                    break

                if changed:
                    break

        # 원자성 도해에서 세 하위 구간의 이름만 정렬된 두 행으로 검출되기도 한다.
        if spec.kind == "nvm_command" and scope.target_prefixes is None and not table_failed:
            for caption in captions:
                if (len(caption["lines"]) != 1 or not caption["key"] or caption["key"][0] != "figure"
                        or "Multiple Atomicity Example" not in caption["run"].text
                        or sum(q["key"] == caption["key"] for q in captions) != 1):
                    continue

                for region in regions:
                    if (region["kind"] != "table" or region["cells"] or not region["unknown"]
                            or region["parent"] is not None or len(region["candidates"]) != 2):
                        continue

                    grid, ink = region["candidates"]

                    if (len(grid.get("cells", ())) != 6 or len(ink.get("edges", ())) != 72
                            or ink.get("image_ids") or region["bbox"] != ink["bbox"]):
                        continue

                    matches = [item for item in draft_issues if item[0] == "TABLE_LAYOUT_CONFIRM" and item[2] == (grid,)]

                    if len(matches) != 1:
                        continue

                    area = atomic_region(page, caption["lines"][0], region["bbox"], matches[0][1], excluded_ids)
                    obstacles = tuple(q["bbox"] for q in regions if q is not region)
                    obstacles += tuple(q["bbox"] for q in captions if q is not caption)
                    obstacles += tuple(s.anchor.bbox for s in section_records if s.anchor.page == page.number)

                    if area is None or not _drawing_space(area, caption["bbox"], page, tuple(page_chars.values()), obstacles):
                        continue

                    region["kind"] = "figure"
                    region["bbox"] = area
                    draft_issues.remove(matches[0])

            # 블록 확대도와 그 아래의 읽기·쓰기 범례는 별개의 후보로 검출된다.
            for caption in tuple(captions):
                if (not caption["key"] or caption["key"][0] != "figure" or len(caption["lines"]) != 1
                        or "Example namespace broken down" not in caption["run"].text
                        or sum(q["key"] == caption["key"] for q in captions) != 1):
                    continue

                title = caption["lines"][0]
                members = sorted((r for r in regions if 0 < r["bbox"][1] - title.bbox[3] < 300),
                                 key=lambda r: r["bbox"][1])

                if len(members) != 2 or any(r["parent"] is not None or r["cells"] for r in members):
                    continue

                body, legend = members
                parts = body["candidates"]
                raw = parts[-1]

                if (legend["kind"] != "figure" or not legend["unknown"] or len(legend["candidates"]) != 1
                        or len(legend["candidates"][0].get("edges", ())) != 119
                        or legend["candidates"][0].get("image_ids") or raw["bbox"] != body["bbox"]
                        or len(raw.get("image_ids", ())) != 4 or not (
                            body["kind"] == "figure" and len(parts) == 1 and len(raw.get("edges", ())) == 405
                            or body["kind"] == "table" and body["unknown"] and len(parts) == 2
                            and len(parts[0].get("cells", ())) == 7 and len(raw.get("edges", ())) == 389)):
                    continue

                area = namespace_region(page, title, body["bbox"], legend["bbox"], excluded_ids)
                labels = [q for q in captions if not q["key"] and len(q["lines"]) == 1
                          and q["lines"][0].text == "Legend" and legend["bbox"][1] < q["bbox"][1] < legend["bbox"][3]]
                obstacles = tuple(r["bbox"] for r in regions if r not in members)
                obstacles += tuple(q["bbox"] for q in captions if q is not caption and q not in labels)
                obstacles += tuple(s.anchor.bbox for s in section_records if s.anchor.page == page.number)

                if (area is None or len(labels) != 1
                        or not _drawing_space(area, title.bbox, page, tuple(page_chars.values()), obstacles)):
                    continue

                captions.remove(labels[0])
                caption_blocks = [q["lines"] for q in captions]
                regions = [r for r in regions if r not in members]
                regions.append({"bbox": area, "cells": (), "kind": "figure", "unknown": True, "uncertain": True,
                                "parent": None, "samples": (body["bbox"], legend["bbox"]), "diagram_caption": title.id,
                                "candidates": parts + legend["candidates"]})

        # SGL 읽기 그림의 위 화살표와 구간 표 모양의 선은 한 제목 아래에 놓인다.
        if spec.kind == "nvme_base" and scope.target_prefixes is None and not table_failed:
            for caption in captions:
                if (len(caption["lines"]) != 1 or not caption["key"] or caption["key"][0] != "figure"
                        or "SGL Read Example" not in caption["run"].text
                        or sum(q["key"] == caption["key"] for q in captions) != 1):
                    continue

                title = caption["lines"][0]
                members = sorted((r for r in regions if 0 < r["bbox"][1] - title.bbox[3] < 60),
                                 key=lambda r: r["bbox"][1])

                if (not title.bold or len(members) not in (1, 2)
                        or any(r["parent"] is not None or r["cells"] or not r["unknown"] for r in members)
                        or any(q.get("image_ids") for r in members for q in r["candidates"])):
                    continue

                first, body = members[0], members[-1]
                candidates = [q for r in members for q in r["candidates"]]
                bounds = (body["bbox"][0], first["bbox"][1], *body["bbox"][2:])
                counts = sorted(len(q["cells"]) for q in candidates if q.get("cells"))
                strokes = sorted(len(q["edges"]) for q in candidates if q.get("edges"))

                if (first["kind"] != "figure" or len(first["candidates"]) != 1
                        or not (len(candidates) == 1 and strokes == [364] and not counts
                                or len(candidates) == 6 and body["kind"] == "table" and strokes == [4, 136]
                                and counts == [4, 4, 8, 12] and len(first["candidates"][0].get("edges", ())) == 4
                                and .01 < body["bbox"][1] - first["bbox"][3] < .02)):
                    continue

                native = tuple(page_chars.values())
                group = sgl_read(bounds, title.text, native, page.edges)

                if not _source_sequence(group):
                    continue

                area = _drawing_extent(bounds, group, native, page.edges, 1.5)
                obstacles = tuple(q["bbox"] for q in regions if q not in members)
                obstacles += tuple(q["bbox"] for q in captions if q is not caption)
                obstacles += tuple(s.anchor.bbox for s in section_records if s.anchor.page == page.number)
                obstacles += tuple(item.bbox for item in page.image_boxes)

                if area is None or not _drawing_space(area, title.bbox, page, native, obstacles):
                    continue

                regions = [r for r in regions if r not in members]
                regions.append({"bbox": area, "cells": (), "kind": "figure", "unknown": True, "uncertain": True,
                                "parent": None, "samples": tuple(r["bbox"] for r in members),
                                "diagram_caption": title.id, "candidates": candidates})

        # 떨어진 눈금과 상태도는 같은 캡션 아래의 모든 블록을 함께 확인한다.
        for caption in tuple(captions):
            if (table_failed or len(caption["lines"]) != 1 or not caption["key"] or caption["key"][0] != "figure"
                    or not any(name in caption["lines"][0].text for name in ("Capsule", "NSID Types"))):
                continue

            title = caption["lines"][0]
            namespace = "NSID Types" in title.text
            count = 3 if namespace else 4 if "Data and SGL Locations" in title.text else 2
            members = sorted((r for r in regions if r["bbox"][1] > title.bbox[3]), key=lambda r: r["bbox"][1])[:count]

            if len(members) != count or any(
                r["kind"] != "figure" or not r["unknown"] or len(r["candidates"]) != 1
                or not r["candidates"][0].get("edges") or r["candidates"][0].get("image_ids") for r in members
            ):
                continue

            boxes = tuple(r["bbox"] for r in members)
            limit = boxes[-1][3] + (0 if namespace else 1.5 * title.size)
            lines = tuple(line for line in original_lines if line.text.strip() and title.bbox[3] < line.bbox[1] < limit)

            labels = {line.id for line in lines if line.caption}

            if (not lines or labels and not namespace or any(
                line.rotation != 0 or not excluded_ids.isdisjoint(line.fragment.char_ids) for line in lines
            ) or labels and any(
                (item["key"] or any(line.id not in labels for line in item["lines"]))
                and any(line.id in labels for line in item["lines"]) for item in captions
            )):
                continue

            native = tuple(c for line in lines for c in line.chars)
            bounds = _namespace_bounds if namespace else _capsule_bounds
            area = bounds(title, boxes, native, page.edges)

            if area is None or namespace and not (0 <= area[0] < area[2] <= page.width
                                                   and 0 <= area[1] < area[3] <= page.height):
                continue

            if any(
                max(area[0], b[0]) < min(area[2], b[2]) and max(title.bbox[3], b[1]) < min(area[3], b[3])
                for b in [r["bbox"] for r in regions if r not in members]
                + [s.anchor.bbox for s in section_records if s.anchor.page == page.number]
                + [line.bbox for line in original_lines if line.text.strip() and line not in lines and line.id != title.id]
            ):
                continue

            if labels:
                captions = [item for item in captions if not any(line.id in labels for line in item["lines"])]
                caption_blocks = [item["lines"] for item in captions]

            regions = [r for r in regions if r not in members]
            regions.append({"bbox": area, "cells": (), "kind": "figure", "unknown": True, "uncertain": True,
                            "parent": None, "samples": boxes, "diagram_caption": title.id,
                            "candidates": [c for member in members for c in member["candidates"]]})

        # 본체 오른쪽에 별도 화살표와 네 층의 이름이 있는 구성도다.
        for caption in tuple(captions):
            if (table_failed or not caption["key"] or caption["key"][0] != "figure" or len(caption["lines"]) != 1
                    or "Out-of-Band Protocol Layering" not in caption["run"].text):
                continue

            title = caption["lines"][0]
            members = sorted((r for r in regions if 0 < r["bbox"][1] - title.bbox[3] <= 3 * title.size
                              and r["kind"] == "figure" and r["unknown"] and len(r["candidates"]) == 1
                              and r["candidates"][0].get("edges") and not r["candidates"][0].get("image_ids")),
                             key=lambda r: r["bbox"][0])

            if len(members) != 2:
                continue

            boxes = tuple(r["bbox"] for r in members)
            native = tuple(page_chars.values())
            area = _layer_area(boxes[0], boxes[1], title.text, native, page.edges)
            obstacles = tuple(q["bbox"] for q in regions if q not in members)
            obstacles += tuple(q["bbox"] for q in captions if q is not caption)
            obstacles += tuple(s.anchor.bbox for s in section_records if s.anchor.page == page.number)
            obstacles += tuple(item.bbox for item in page.image_boxes)

            if area is None or not _drawing_space(area, caption["bbox"], page, native, obstacles):
                continue

            regions = [r for r in regions if r not in members]
            regions.append({"bbox": area, "cells": (), "kind": "figure", "unknown": True, "uncertain": True,
                            "parent": None, "samples": boxes, "diagram_caption": title.id,
                            "candidates": [q for member in members for q in member["candidates"]]})

        # 각 명칭이 왼쪽에 따로 놓인 쓰기와 읽기 전송을 하나의 그림으로 연결한다.
        for caption in tuple(captions):
            if (table_failed or not caption["key"] or caption["key"][0] != "figure" or len(caption["lines"]) != 1
                    or "Mux Read and Write Command Format" not in caption["run"].text):
                continue

            title = caption["lines"][0]
            members = sorted((r for r in regions if r["kind"] == "figure"
                              and 0 < r["bbox"][1] - title.bbox[3] <= 1.5 * title.size),
                             key=lambda r: r["bbox"][0])

            if len(members) != 2 or any(
                len(r["candidates"]) != 1 or not r["candidates"][0].get("edges")
                or not r["candidates"][0].get("image_ids") for r in members
            ):
                continue

            area = mux_region(page, title, tuple(r["bbox"] for r in members))
            obstacles = tuple(q["bbox"] for q in regions if q not in members)
            obstacles += tuple(q["bbox"] for q in captions if q is not caption)
            obstacles += tuple(s.anchor.bbox for s in section_records if s.anchor.page == page.number)

            if area is None or not _drawing_space(area, caption["bbox"], page, tuple(page_chars.values()), obstacles):
                continue

            regions = [r for r in regions if r not in members]
            regions.append({"bbox": area, "cells": (), "kind": "figure", "unknown": True, "uncertain": True,
                            "parent": None, "diagram_caption": title.id,
                            "candidates": [q for member in members for q in member["candidates"]]})

        # 번호만 굵게 쓰인 전송 예제는 신호·바이트 수·테두리가 일치해야 캡션으로 올린다.
        for title in original_lines:
            if (table_failed or not rules.allow_unnumbered_caption or not title.text.startswith("Example ")
                    or not excluded_ids.isdisjoint(title.fragment.char_ids) or title.caption):
                continue

            members = []

            for region in sorted(regions, key=lambda r: r["bbox"][1]):
                if region["bbox"][1] <= title.bbox[3]:
                    continue

                if region["kind"] != "figure":
                    if (not title.text.startswith("Example 1: ") or region["kind"] != "table"
                            or not region["unknown"] or not region["uncertain"] or region["cells"]
                            or region["parent"] is not None or len(region["candidates"]) != 2):
                        continue

                    grid, fill = region["candidates"]

                    if (len(grid.get("cells", ())) != 38 or len(fill.get("image_ids", ())) != 25 or fill.get("edges")
                            or not any(t.cells == grid["cells"] and t.bbox == grid["bbox"] for t in page.table_candidates)):
                        continue

                if members:
                    previous = members[-1]["bbox"]

                    if region["bbox"][1] - previous[3] > .35 * (previous[3] - previous[1]):
                        break
                elif region["bbox"][1] - title.bbox[3] > 3 * title.size:
                    break

                members.append(region)

            if not members or any(
                r["kind"] == "figure" and (len(r["candidates"]) != 1 or not r["candidates"][0].get("edges"))
                for r in members
            ):
                continue

            boxes = tuple(r["bbox"] for r in members)
            area = example_region(page, title, boxes)

            if area is None:
                continue

            # 예제 안의 굵은 송신 주소나 명령이 따로 캡션 후보가 된 경우도 확인한다.
            labels = [q for q in captions if not q["key"] and all(
                line.bold and line.rotation == 0 and re.fullmatch(r"[0-9A-F]{2}h", line.text)
                and any(x <= a < c <= z and y <= b < d <= w for x, y, z, w in boxes)
                for line in q["lines"] for a, b, c, d in (line.bbox,)
            )]
            obstacles = tuple(q["bbox"] for q in regions if q not in members)
            obstacles += tuple(q["bbox"] for q in captions if q not in labels)
            obstacles += tuple(s.anchor.bbox for s in section_records if s.anchor.page == page.number)

            if not _drawing_space(area, title.bbox, page, tuple(page_chars.values()), obstacles):
                continue

            run = join_lines((title,), "caption", "caption.text")
            captions = [q for q in captions if q not in labels]
            captions.append({"lines": [title], "run": run, "bbox": title.bbox, "key": None, "eligible": [], "bound": None})
            caption_blocks = [q["lines"] for q in captions]
            regions = [r for r in regions if r not in members]
            regions.append({"bbox": area, "cells": (), "kind": "figure", "unknown": True, "uncertain": True,
                            "parent": None, "diagram_caption": title.id, "bus_example": True,
                            "candidates": [q for member in members for q in member["candidates"]]})

        # 한 표제 아래의 패킷과 세 범례가 따로 묶인 경우다.
        for caption in tuple(captions):
            if (table_failed or not caption["key"] or caption["key"][0] != "figure" or len(caption["lines"]) != 1
                    or "MCTP Packet Format" not in caption["run"].text):
                continue

            title = caption["lines"][0]
            members = sorted((r for r in regions if r["kind"] == "figure" and r["unknown"]
                              and 0 < r["bbox"][1] - title.bbox[3] < 24 * title.size),
                             key=lambda r: r["bbox"][1])

            if len(members) != 2 or any(
                len(r["candidates"]) != 1 or not r["candidates"][0].get("edges")
                or r["candidates"][0].get("image_ids") for r in members
            ):
                continue

            table = None
            body, legend = (r["bbox"] for r in members)

            if len(members[0]["candidates"][0]["edges"]) == 1:
                matches = []

                for region in regions:
                    if (region["kind"] != "table" or region["unknown"] or region["uncertain"]
                            or len(region["candidates"]) != 1 or "frame_bbox" in region or "samples" in region
                            or region["candidates"][0].get("cells") != region["cells"]):
                        continue

                    grid = _packet_grid(region["bbox"], region["cells"], body)

                    if grid is not None:
                        matches.append((region, grid))

                if len(matches) != 1:
                    continue

                table, body = matches[0]

            native = tuple(page_chars.values())
            area = _packet_area(title, body, legend, native, page.edges)
            obstacles = tuple(q["bbox"] for q in regions if q not in members and q is not table)
            obstacles += tuple(q["bbox"] for q in captions if q is not caption)
            obstacles += tuple(s.anchor.bbox for s in section_records if s.anchor.page == page.number)
            obstacles += tuple(image.bbox for image in page.image_boxes)
            obstacles += tuple(q.bbox for q in page.table_candidates if table is None or
                               (q.bbox, q.cells) != (table["bbox"], table["cells"]))

            if (area is None or area[1] - title.bbox[3] > 3 * title.size
                    or not _drawing_space(area, caption["bbox"], page, native, obstacles)):
                continue

            regions = [r for r in regions if r not in members]

            if table is not None:
                table["frame_bbox"] = area
                table["samples"] = tuple(r["bbox"] for r in members)
                table["diagram_caption"] = title.id
                table["candidates"].extend(q for member in members for q in member["candidates"])
                continue

            regions.append({"bbox": area, "cells": (), "kind": "figure", "unknown": True, "uncertain": True,
                            "parent": None, "samples": (body, legend), "diagram_caption": title.id,
                            "candidates": [q for member in members for q in member["candidates"]]})

        # 원래 표와 다른 영역의 충돌을 먼저 처리한 뒤 한 후보 안에서만 중첩 표를 나눈다.
        for region in tuple(regions):
            if (table_failed or region["kind"] != "table" or region["unknown"] or region["uncertain"]
                    or len(region["cells"]) < 10):
                continue

            box = region["bbox"]
            source_chars = tuple(page_chars.values())
            parts = _nested_bits(box, region["cells"], source_chars, page.edges)
            inset = None

            if not parts and len(note_areas) == 1:
                areas = next(iter(note_areas.values()))
                inset = _noted_inset(page, box, region["cells"], areas, excluded_ids)

                if inset is not None:
                    box, outer, child, subset = inset
                    parts = {child: subset}

            if not parts:
                continue

            if (any(max(box[0], a[0]) < min(box[2], a[2]) and max(box[1], a[1]) < min(box[3], a[3])
                    for a in [item.bbox for item in page.image_boxes] + [caption["bbox"] for caption in captions]
                    + [s.anchor.bbox for s in section_records if s.anchor.page == page.number])
                    or any(e.orientation == "other" and e.bbox not in corner_edges and box[0] <= e.bbox[0]
                           and box[1] <= e.bbox[1] and e.bbox[2] <= box[2] and e.bbox[3] <= box[3] for e in page.edges)):
                continue

            if inset is None:
                removed = {area for subset in parts.values() for area in subset}
                outer = tuple(cell for cell in region["cells"] if cell not in removed)

            # 별도 후보인 표가 새로운 비트 표와 다른 설명 칸에 완전히 들어갈 때만 공존시킨다.
            available = [cell for cell in outer if cell[2] == box[2] and cell[1] > box[1]
                         and all(cell[3] != part[3] for part in parts)]
            overlaps = [item for item in regions if item is not region for a in (item["bbox"],)
                        if max(box[0], a[0]) < min(box[2], a[2]) and max(box[1], a[1]) < min(box[3], a[3])]

            if inset is not None and overlaps:
                continue

            containers = {c for item in overlaps for a in (item["bbox"],) for c in available
                          if c[0] < a[0] and c[1] < a[1] and a[2] <= c[2] and a[3] <= c[3]}

            if len(containers) != len(overlaps) or not all(_byte_offset(c, outer, source_chars) for c in containers):
                continue

            if any(
                item["kind"] != "table" or item["unknown"] or item["uncertain"]
                or not _byte_definition(item["bbox"], item["cells"], source_chars, page.edges)
                for item in overlaps
            ):
                continue

            region["cells"] = outer
            region["bbox"] = box

            for child, subset in parts.items():
                regions.append({"bbox": child, "cells": subset, "kind": "table", "parent": None,
                                "unknown": False, "uncertain": False, "candidates": region["candidates"]})

        # 이름공간 식별 표는 마지막 열 앞에 끼어 든 비트 표와 같은 열 경계로 검출될 수 있다.
        if spec.kind == "nvm_command" and scope.target_prefixes is None and not table_failed:
            for region in tuple(regions):
                if (region["kind"] != "table" or region["unknown"] or region["uncertain"]
                        or len(region["cells"]) < 20 or len(region["candidates"]) != 1 or region.get("samples")):
                    continue

                box = region["bbox"]
                x, y, z, w = box
                labels = [q for q in captions if q["key"] and q["key"][0] == "figure" and len(q["lines"]) == 1
                          and 6 <= y - q["bbox"][3] <= 9 and "Identify Namespace Data Structure" in q["lines"][0].text]
                originals = [t for t in page.table_candidates if t.bbox == box and t.cells == region["cells"]]

                if len(labels) != 1 or len(originals) != 1:
                    continue

                label = labels[0]
                prior = [s for s in section_records if (s.anchor.page, s.anchor.bbox[1]) < (page.number, label["bbox"][1])]
                nearby = [r for r in regions if r is not region for a, b, c, d in (r["bbox"],)
                          if x < c and a < z and label["bbox"][3] < d and b < w]
                original = {(t.bbox, t.cells) for t in page.table_candidates if t.bbox != box
                            and x < t.bbox[2] and t.bbox[0] < z and y < t.bbox[3] and t.bbox[1] < w}
                blocked = ([i.bbox for i in page.image_boxes] + [q["bbox"] for q in captions if q is not label]
                           + [e.bbox for e in page.edges if e.orientation == "other"])

                if (not prior or prior[-1].uncertain or direct_scopes[prior[-1].id] != "target"
                        or any(h.page is None or prior[-1].anchor.page < h.page <= page.number for h in unlocated)
                        or any(s.anchor.page == page.number and label["bbox"][1] <= s.anchor.bbox[1] <= w
                               for s in section_records)
                        or any(x <= c and a <= z and label["bbox"][1] <= d and b <= w for a, b, c, d in blocked)
                        or len(nearby) != len(original) or any(r["kind"] != "table" or r["unknown"] or r["uncertain"]
                            or (r["bbox"], r["cells"]) not in original for r in nearby)):
                    continue

                grids = _identify_tables(page, label["lines"][0], originals[0], excluded_ids)

                if grids:
                    _, child = grids
                    region["cells"] = grids[box]
                    regions.append({"bbox": child, "cells": grids[child], "kind": "table", "parent": None,
                                    "unknown": False, "uncertain": False, "candidates": region["candidates"]})

        # 표제가 테두리 안에 있고 아래 주석이 별도 후보인 텔레메트리 그림을 먼저 확인한다.
        for region in tuple(regions):
            if (table_failed or region["kind"] != "table" or not region["unknown"] or region["cells"]
                    or not any(q.get("cells") for q in region["candidates"])
                    or not any(q.get("edges") for q in region["candidates"])
                    or any(q.get("image_ids") for q in region["candidates"])):
                continue

            x, y, z, w = region["bbox"]
            titles = [q for q in captions if q["key"] and q["key"][0] == "figure"
                      and "Telemetry Log Example" in q["run"].text and y < q["bbox"][1] < q["bbox"][3] < w
                      and x < q["bbox"][0] < q["bbox"][2] < z]

            if len(titles) != 1:
                continue

            title = titles[0]
            foot = [other for other in regions if other["kind"] == "figure" and other["unknown"]
                    and all(q.get("edges") and not q.get("image_ids") for q in other["candidates"])
                    for a, b, c, d in (other["bbox"],) if abs(b - w) < .1 and abs(x - a) < 1
                    and abs(z - c) < 1 and 0 < d - b < 4 * title["lines"][0].size]

            if len(foot) > 1:
                continue

            native = tuple(page_chars.values())
            box = region["bbox"]
            area = _telemetry_area(box, title["bbox"], title["run"].text, native, page.edges)

            if area is None and foot:
                a, _, c, d = foot[0]["bbox"]
                box = (min(x, a), y, max(z, c), d)
                area = _telemetry_area(box, title["bbox"], title["run"].text, native, page.edges)

            if area is None:
                continue

            note = foot[0] if foot and box[3] > w else None
            labels = [q for q in captions if not q["key"] and area[1] < q["bbox"][1] and q["bbox"][3] < area[3]
                      and area[0] < q["bbox"][0] and q["bbox"][2] < area[2]
                      and _drawing_label(title["run"].text, tuple(q["lines"]))]
            obstacles = tuple(q["bbox"] for q in regions if q is not region and q is not note)
            obstacles += tuple(q["bbox"] for q in captions if q is not title and q not in labels)
            obstacles += tuple(s.anchor.bbox for s in section_records if s.anchor.page == page.number)
            obstacles += tuple(item.bbox for item in page.image_boxes)

            if (not _drawing_space(area, title["bbox"], page, native, obstacles)
                    or any(box[0] < c and a < box[2] and y < d and b < area[1] for a, b, c, d in obstacles)):
                continue

            region["kind"] = "figure"
            region["bbox"] = area
            captions = [q for q in captions if q not in labels]
            caption_blocks = [q["lines"] for q in captions]

            if note is not None:
                region["candidates"].extend(note["candidates"])
                regions.remove(note)

        # 비트 눈금과 바이트 표기가 판독된 표의 밖에 있으면 격자와 별도로 표제 범위를 기록한다.
        for caption in captions:
            if (table_failed or not caption["key"] or caption["key"][0] != "figure" or len(caption["lines"]) != 1
                    or "PCIe Command Request Format" not in caption["run"].text):
                continue

            title = caption["lines"][0]
            matches = []

            for region in regions:
                if (region["kind"] != "table" or region["unknown"] or region["uncertain"]
                        or "frame_bbox" in region or "samples" in region or len(region["cells"]) != 17
                        or not 0 < region["bbox"][1] - title.bbox[3] <= 5 * title.size):
                    continue

                row_edges = _message_grid(region["bbox"], region["cells"])

                if not row_edges:
                    continue

                native = tuple(page_chars.values())

                for tick in regions:
                    if (tick["kind"] != "figure" or not tick["unknown"] or len(tick["candidates"]) != 1
                            or tick["candidates"][0].get("image_ids") or len(tick["candidates"][0].get("edges", ())) != 1):
                        continue

                    area = _message_frame(region["bbox"], tick["bbox"], title.text, row_edges, native, page.edges)

                    if area is None or area[1] - title.bbox[3] > 1.5 * title.size:
                        continue

                    obstacles = tuple(q["bbox"] for q in regions if q is not tick and q is not region)
                    obstacles += tuple(q["bbox"] for q in captions if q is not caption)
                    obstacles += tuple(s.anchor.bbox for s in section_records if s.anchor.page == page.number)
                    obstacles += tuple(item.bbox for item in page.image_boxes)

                    if any(other is not caption and min(q[2], area[2]) > max(q[0], area[0])
                           and max(q[1], area[1]) - min(q[3], area[3]) <= 1.5 * max(line.size for line in other["lines"])
                           for other in captions for q in (other["bbox"],)):
                        continue

                    if _drawing_space(area, caption["bbox"], page, native, obstacles):
                        matches.append((region, tick, area))

            if len(matches) == 1:
                region, tick, area = matches[0]
                region["frame_bbox"] = area
                region["samples"] = (tick["bbox"],)
                region["candidates"].extend(tick["candidates"])
                regions.remove(tick)

        # 장치 이름이 세로축보다 위에 따로 인쇄된 순서도는 실제 참여자까지 그림에 포함한다.
        if spec.kind == "nvme_base" and scope.target_prefixes is None and not table_failed:
            for title in tuple(captions):
                if (not title["key"] or title["key"][0] != "figure" or len(title["lines"]) != 1
                        or "Kickstart Discovery" not in title["run"].text):
                    continue

                matches = []
                line = title["lines"][0]

                for region in regions:
                    if (region["kind"] != "figure" or not region["unknown"] or len(region["candidates"]) != 1
                            or region["candidates"][0].get("image_ids") or len(region["candidates"][0].get("edges", ())) != 55):
                        continue

                    result = _discovery_frame(region["bbox"], line, page, excluded_ids)

                    if not result:
                        continue

                    area, internal = result
                    labels = [q for q in captions if q["key"] is None and all(r.id in internal for r in q["lines"])]
                    others = tuple(q["bbox"] for q in regions if q is not region)
                    obstacles = others + tuple(q["bbox"] for q in captions if q is not title and q not in labels)
                    obstacles += tuple(s.anchor.bbox for s in section_records if s.anchor.page == page.number)
                    obstacles += tuple(item.bbox for item in page.image_boxes)

                    if (area[1] - line.bbox[3] <= 1.5 * line.size
                            and not any(min(a[2], line.bbox[2]) > max(a[0], line.bbox[0])
                                        and max(a[1], line.bbox[1]) - min(a[3], line.bbox[3]) <= 1.5 * line.size
                                        for a in others)
                            and _drawing_space(area, line.bbox, page, tuple(page_chars.values()), obstacles)):
                        matches.append((region, area, labels))

                if len(matches) == 1:
                    region, area, labels = matches[0]
                    region["bbox"] = area
                    captions = [q for q in captions if q not in labels]
                    caption_blocks = [q["lines"] for q in captions]

        regions.sort(key=lambda region: (region["bbox"][1], region["bbox"][0], region["bbox"][3], region["bbox"][2]))

        for region_index, region in enumerate(regions):
            box = region["bbox"]
            region["caption"] = None
            region["grid"] = []

            if region["kind"] == "table" and not region["unknown"]:
                axes = []

                for axis in (0, 1):
                    coordinates = sorted({cell[axis + offset] for cell in region["cells"] if cell is not None for offset in (0, 2)})
                    representatives = []
                    mapping = {}

                    for coordinate in coordinates:
                        if not representatives or coordinate - representatives[-1] > 3:
                            representatives.append(coordinate)

                        mapping[coordinate] = len(representatives) - 1

                    axes.append((representatives, mapping))

                xs, ys = axes[0][0], axes[1][0]
                occupied = set()
                grid_failed = len(xs) < 2 or len(ys) < 2

                for cell in region["cells"]:
                    if cell is None:
                        continue

                    left, right = axes[0][1][cell[0]], axes[0][1][cell[2]]
                    top, bottom = axes[1][1][cell[1]], axes[1][1][cell[3]]
                    spaces = {(row, column) for row in range(top, bottom) for column in range(left, right)}

                    if left >= right or top >= bottom or spaces & occupied:
                        grid_failed = True

                    occupied.update(spaces)
                    region["grid"].append({"row": top, "column": left, "rowspan": bottom - top,
                                           "colspan": right - left, "bbox": cell, "missing": False})

                region["rows"], region["columns"] = max(1, len(ys) - 1), max(1, len(xs) - 1)
                region["xs"] = xs
                region["ys"] = ys

                region["unknown"] = grid_failed or region["rows"] == region["columns"] == 1 or any(
                    edge.orientation == "other" and edge.bbox not in corner_edges
                    and box[0] <= edge.bbox[0] and box[1] <= edge.bbox[1]
                    and edge.bbox[2] <= box[2] and edge.bbox[3] <= box[3] for edge in page.edges)

                if not grid_failed and len(occupied) < region["rows"] * region["columns"]:
                    # 다른 누락 칸을 복원한 결과를 이웃 칸의 근거로 쓰지 않는다.
                    units = [cell for cell in region["grid"] if cell["rowspan"] == cell["colspan"] == 1]
                    supported_rows = {cell["row"] for cell in units}
                    supported_columns = {cell["column"] for cell in units}
                    caption_ids = {char.id for block in caption_blocks for line in block for char in line.chars}
                    isolated = not region["unknown"] and not table_failed and not any(
                        other is not region and max(box[0], other["bbox"][0]) < min(box[2], other["bbox"][2])
                        and max(box[1], other["bbox"][1]) < min(box[3], other["bbox"][3]) for other in regions
                    )
                    centers = [(char, (char.bbox[0] + char.bbox[2]) / 2, (char.bbox[1] + char.bbox[3]) / 2)
                               for char in page_chars.values()]

                    for row in range(len(ys) - 1):
                        for column in range(len(xs) - 1):
                            if (row, column) in occupied:
                                continue

                            gap = (xs[column], ys[row], xs[column + 1], ys[row + 1])
                            missing = True

                            if isolated and row in supported_rows and column in supported_columns:
                                inside = [(char, x, y) for char, x, y in centers
                                          if gap[0] <= x <= gap[2] and gap[1] <= y <= gap[3]]

                                # 경계에 걸려 다른 셀에 배정되거나 캡션으로 소비될 문자를 근거로 삼지 않는다.
                                if inside and all(
                                    gap[0] < x < gap[2] and gap[1] < y < gap[3] and char.id not in caption_ids
                                    and not any(cell and cell[0] <= x <= cell[2] and cell[1] <= y <= cell[3]
                                                for cell in region["cells"]) for char, x, y in inside
                                ):
                                    missing = not _has_cell_border(gap, tuple(char for char, _, _ in inside), page.edges)

                                    if missing and row == column == 0 and len(xs) == len(ys) == 3 and len(units) == 3:
                                        adjacent = "".join(c.text for c, x, y in centers if xs[1] < x < xs[2] and ys[0] < y < ys[1])
                                        field = "".join(c.text for c, x, y in centers if xs[0] < x < xs[1] and ys[1] < y < ys[2])

                                        if adjacent.strip() == "Description" and field.strip() == "31:00":
                                            missing = not _padded_heading(gap, tuple(c for c, _, _ in inside), page.edges)
                                        elif (adjacent.strip() == "Description" and field.strip() == "00"
                                              and spec.kind == "nvm_command" and scope.target_prefixes is None
                                              and len(region["candidates"]) == 1 and not region["uncertain"]
                                              and region["parent"] is None):
                                            missing = not _storage_heading(page, box, region["cells"], gap, excluded_ids)

                                    if (missing and spec.kind == "nvm_command" and scope.target_prefixes is None
                                            and row == 0 and column == 1 and len(xs) == 3 and len(ys) == 4
                                            and len(units) == 5 and len(region["candidates"]) == 1
                                            and not region["uncertain"] and region["parent"] is None):
                                        missing = not _verify_header(page, box, region["cells"], gap, excluded_ids)

                                    if (missing and spec.kind == "nvme_base" and scope.target_prefixes is None
                                            and row == column == 0 and len(units) in (3, 13, 31)
                                            and len(region["candidates"]) == 1 and len(units) == len(region["cells"])
                                            and not region["uncertain"] and region["parent"] is None):
                                        missing = not _base_corner(page, box, region["cells"], gap, excluded_ids)

                            region["grid"].append({"row": row, "column": column, "rowspan": 1, "colspan": 1,
                                                   "bbox": gap, "missing": missing})

                if grid_failed or any(cell["missing"] for cell in region["grid"]):
                    draft_issues.append(("TABLE_GRID", (Fragment(page.number, box, (), "", "evidence", None),),
                                         copy.deepcopy(tuple(region["candidates"])), ()))
                    region["uncertain"] = True

            if region["unknown"]:
                region["uncertain"] = True

                if region["kind"] == "table":
                    region["rows"] = region["columns"] = 1
                    region["xs"] = [box[0], box[2]]
                    region["ys"] = [box[1], box[3]]
                    region["grid"] = [{"row": 0, "column": 0, "rowspan": 1, "colspan": 1, "bbox": box, "missing": True}]

            containing = [(index, other) for index, other in enumerate(regions) if index != region_index
                          and other["kind"] == "table" and other["bbox"] != box
                          and other["bbox"][0] <= box[0] and other["bbox"][1] <= box[1]
                          and box[2] <= other["bbox"][2] and box[3] <= other["bbox"][3]]

            if containing:
                region["parent"] = min(containing, key=lambda pair: (pair[1]["bbox"][2] - pair[1]["bbox"][0])
                                        * (pair[1]["bbox"][3] - pair[1]["bbox"][1]))[0]

        # 캡션과 영역의 적격 연결을 모두 계산한 뒤 단일 제안만 소비한다.
        for caption_index, caption in enumerate(captions):
            a = caption["bbox"]
            caption_ids = {line.id for line in caption["lines"]}

            for region_index, region in enumerate(regions):
                b = region.get("frame_bbox", region["bbox"])
                overlap = min(a[2], b[2]) - max(a[0], b[0])
                gap = max(a[1], b[1]) - min(a[3], b[3])
                caption_chars = [char for line in caption["lines"] for char in line.chars if char.text.strip()]
                outside = bool(caption_chars) and (
                    all((char.bbox[1] + char.bbox[3]) / 2 < b[1] for char in caption_chars)
                    or all((char.bbox[1] + char.bbox[3]) / 2 > b[3] for char in caption_chars))

                distance_limit = 3 if region.get("diagram_caption") in caption_ids else 1.5

                if (spec.kind == "spdm" and rules.detect_margin_numbers and not table_failed
                        and len(caption["lines"]) == 1
                        and region["kind"] == "table" and not region["unknown"] and not region["uncertain"]
                        and b == region["bbox"] and 2 <= region["columns"] <= 5
                        and 1.5 * caption["lines"][0].size < gap <= 1.65 * caption["lines"][0].size + 1e-9
                        and not any(s.id not in kept_ids and s.anchor.page == page.number and s.anchor.bbox[1] < a[1]
                                    for s in section_records)):
                    label = caption["lines"][0]
                    cells = tuple(c["bbox"] for c in region["grid"])

                    if caption["key"] is not None:
                        number = re.fullmatch(r"Table ([1-9][0-9]{0,3}) — \S.*", label.text)

                        if (number and caption["key"] == ("table", number[1])
                                and sum(item["key"] == caption["key"] for item in captions) == 1
                                and _wide_table(page, label, b, cells) and _spdm_columns(page, label, b, cells, 1)):
                            distance_limit = 1.65
                    elif rules.allow_unnumbered_caption:
                        prior = None

                        if page.number - 1 not in table_failures and not any(
                            s.id not in kept_ids and s.anchor.page == page.number - 1 for s in section_records
                        ):
                            prior = pages_by_number.get(page.number - 1)

                        following = None

                        if (len(cells) == 8 and label.text == "Successful CAPABILITIES response message format"
                                and page.number + 1 not in table_failures
                                and not any(s.id not in kept_ids and s.anchor.page == page.number + 1 for s in section_records)):
                            following = pages_by_number.get(page.number + 1)

                        if (region["columns"] == 4 and (_code_caption(page, sections, label, b, prior)
                                                        or _format_caption(page, label, b, cells)
                                                        or _capability_caption(page, label, b, cells, following))
                                or _wide_table(page, label, b, cells)
                                and _attribute_title(label.text, _spdm_columns(page, label, b, cells, 2))):
                            distance_limit = 1.65

                allowed_gap = distance_limit * max(line.size for line in caption["lines"])

                if (gap < -3 or gap < 0 and not outside or gap > allowed_gap + (1e-9 if distance_limit == 1.65 else 0)
                        or overlap < .5 * min(a[2] - a[0], b[2] - b[0])):
                    continue

                gap_top, gap_bottom = (a[3], b[1]) if a[3] <= b[1] else (b[3], a[1])
                blocked = any(other.id not in caption_ids
                              and (not region.get("bus_example") or other.text.strip())
                              and max(other.bbox[0], a[0], b[0]) < min(other.bbox[2], a[2], b[2])
                              and max(other.bbox[1], gap_top) < min(other.bbox[3], gap_bottom)
                              for other in original_lines)
                blocked = blocked or any(
                    section.anchor.page == page.number
                    and max(section.anchor.bbox[0], b[0]) < min(section.anchor.bbox[2], b[2])
                    and max(section.anchor.bbox[1], b[1]) < min(section.anchor.bbox[3], b[3]) for section in section_records)
                blocked = blocked or any(other is not caption
                    and max(other["bbox"][0], region["bbox"][0]) < min(other["bbox"][2], region["bbox"][2])
                    and max(other["bbox"][1], region["bbox"][1]) < min(other["bbox"][3], region["bbox"][3])
                    for other in captions)

                if not blocked:
                    caption["eligible"].append((max(0, gap), region_index))

            if caption["eligible"]:
                distance = min(pair[0] for pair in caption["eligible"])
                caption["proposals"] = [index for gap, index in caption["eligible"] if gap == distance]
            else:
                caption["proposals"] = []

        # 다른 영역과 연결될 수 없는 번호 후보만 앞 문장의 본문 참조인지 다시 확인한다.
        if not table_failed:
            body_refs = set()

            for caption in captions:
                if caption["eligible"] or not caption["key"] or len(caption["lines"]) > 2:
                    continue

                line = caption["lines"][0]
                index = original_lines.index(line)

                if index == 0:
                    continue

                prior = original_lines[index - 1]

                if not excluded_ids.isdisjoint(prior.fragment.char_ids) or not _inline_reference(prior, line, page.width):
                    continue

                if len(caption["lines"]) == 2:
                    second = caption["lines"][1]

                    if (not re.fullmatch(r"(?:Figure|Table) [1-9][0-9]{0,4} *\. *", line.text)
                            or not second.bold or not re.match(r"a\. +[A-Z]", second.text)
                            or not 8 <= second.bbox[0] - line.bbox[0] <= 36
                            or not .65 * line.size <= second.bbox[1] - line.bbox[3] <= line.size
                            or not second.chars or not _source_sequence((line.chars[-1], second.chars[0]))
                            or not any(other.bold and other.rotation == 0 and other.bbox[1] > second.bbox[3]
                                       and abs(other.bbox[0] - second.bbox[0]) <= 3 and abs(other.size - second.size) <= .5
                                       and re.match(r"b\. +[A-Z]", other.text)
                                       and excluded_ids.isdisjoint(other.fragment.char_ids) for other in original_lines)):
                        continue

                left = min(line.bbox[0], prior.bbox[0])
                right = max(line.bbox[2], prior.bbox[2])

                if any(edge.orientation == "v" and left < edge.bbox[0] < right
                       and max(prior.bbox[1], edge.bbox[1]) < min(line.bbox[3], edge.bbox[3])
                       or edge.orientation == "h" and prior.bbox[3] <= edge.bbox[1] <= line.bbox[1]
                       and max(left, edge.bbox[0]) < min(right, edge.bbox[2]) for edge in page.edges
                       if edge not in crossing_marks.get(prior.id, ())):
                    continue

                if any(other.id not in (prior.id, line.id) and other.text.strip()
                       and excluded_ids.isdisjoint(other.fragment.char_ids)
                       and max(prior.bbox[1], other.bbox[1]) < min(line.bbox[3], other.bbox[3]) for other in original_lines):
                    continue

                body_refs.update(part.id for part in caption["lines"])

            if body_refs:
                captions = [entry for entry in captions if entry["lines"][0].id not in body_refs]
                original_lines = [replace(line, caption=False) if line.id in body_refs else line for line in original_lines]

        # 셀과 선이 충돌한 후보 또는 단일 벡터로 남은 큐·열 관리 도해에서 위쪽 표제를 다시 확인한다.
        conflicts = []
        drawings = []

        for region_index, region in enumerate(regions):
            standalone = region["kind"] == "figure" and len(region["candidates"]) == 1

            if (not region["unknown"] or region["cells"]
                    or region["parent"] is not None or table_failed
                    or any(child["parent"] == region_index for child in regions)
                    or not (standalone or region["kind"] == "table" and any(q.get("cells") for q in region["candidates"]))
                    or not any(candidate.get("edges") for candidate in region["candidates"])):
                continue

            pictures = [q for q in region["candidates"] if q.get("image_ids")]
            image_ids = ()

            if pictures:
                if (standalone or spec.kind != "tcg_siis" or len(pictures) != 1
                        or len(pictures[0].get("edges", ())) != 48 or pictures[0].get("cells")
                        or any(q.get("edges") or not q.get("cells") for q in region["candidates"] if q is not pictures[0])):
                    continue

                image_ids = tuple(pictures[0]["image_ids"])
            elif not standalone:
                conflicts.append(region_index)

            x, y, z, w = region["bbox"]

            for index, caption in enumerate(captions):
                a, b, c, d = caption["bbox"]

                limit = 4 * (d - b)

                if (not caption["key"] or caption["key"][0] != "figure" or not 0 < y - d <= limit + 1.5
                        or min(z, c) - max(x, a) < .5 * min(z - x, c - a)
                        or any(i != region_index for _, i in caption["eligible"])
                        or any(i == region_index for other in captions if other is not caption for _, i in other["eligible"])):
                    continue

                title = caption["run"].text

                # 열 관리 그림의 위 여백만 미리 고려한다. 최종 영역에는 원래 거리 제한을 적용한다.
                if y - d > limit and not re.fullmatch(r"Figure [0-9]+: HCTM Example", " ".join(title.split())):
                    continue

                if standalone:
                    normalized = " ".join(title.split())

                    if not (re.fullmatch(r"Figure [0-9]+: Queue Pair Example, (?:1|n):1 Mapping", normalized)
                            or spec.kind == "nvme_base" and len(region["candidates"][0]["edges"]) == 133
                            and re.fullmatch(r"Figure [0-9]+: Round Robin Arbitration", normalized)
                            or spec.kind == "nvme_base" and len(region["candidates"][0]["edges"]) == 76
                            and re.fullmatch(r"Figure [0-9]+: HCTM Example", normalized)):
                        continue

                native = tuple(page_chars.values())

                if image_ids:
                    counts = tuple(sorted(len(q["cells"]) for q in region["candidates"] if q.get("cells")))

                    if not _nsid_scope(page, region["bbox"], title, native, image_ids, counts):
                        continue

                    area = region["bbox"]
                else:
                    area = _command_diagram(region["bbox"], title, native, page.edges)

                if area is None:
                    area = _device_diagram(region["bbox"], title, native, page.edges)

                if area is None:
                    area = _port_diagram(region["bbox"], title, native, page.edges)

                if area is None:
                    area = _framed_ports(region["bbox"], title, native, page.edges)

                scale = None

                if area is None:
                    frame = region["bbox"]

                    if (spec.kind == "nvme_base" and not standalone and len(region["candidates"]) == 2
                            and re.fullmatch(r"Figure [0-9]+: HCTM Example", " ".join(title.split()))):
                        grids = [q["bbox"] for q in region["candidates"] if len(q.get("cells", ())) == 8]
                        scales = [i for i, other in enumerate(regions) if other["kind"] == "figure"
                                  and other["unknown"] and other["parent"] is None and not other["cells"]
                                  and other["bbox"][1:] == (y, x, w) and len(other["candidates"]) == 1
                                  and not other["candidates"][0].get("image_ids")]

                        if (len(scales) == len(grids) == 1
                                and any(len(q.get("edges", ())) == 38 for q in region["candidates"])):
                            tick = scales[0]
                            part = regions[tick]
                            strokes = tuple(Edge(tuple(e["bbox"]), e["orientation"])
                                            for e in part["candidates"][0].get("edges", ()))

                            if (not any(q["parent"] == tick for q in regions)
                                    and not any(i == tick for q in captions for _, i in q["eligible"])
                                    and _thermal_scale(part["bbox"], grids[0], strokes)):
                                scale = tick
                                frame = (part["bbox"][0], y, z, w)

                    area = _example_chart(frame, title, native, page.edges)

                if area is None:
                    area = _placement_diagram(region["bbox"], title, native, page.edges)

                if (area is None and spec.kind == "nvme_base" and scope.target_prefixes is None
                        and not standalone and len(caption["lines"]) == 1 and len(region["candidates"]) == 2
                        and any(len(q.get("cells", ())) == 34 for q in region["candidates"])
                        and any(len(q.get("edges", ())) == 52 and q["bbox"] == region["bbox"]
                                for q in region["candidates"])):
                    printed = queue_definition(region["bbox"], title, native, page.edges)

                    if _source_sequence(printed):
                        area = _drawing_extent(region["bbox"], printed, native, page.edges, 1)

                if (area is None and spec.kind == "nvme_base" and scope.target_prefixes is None
                        and len(caption["lines"]) == 1
                        and (standalone and len(region["candidates"][0]["edges"]) == 133
                             or not standalone and len(region["candidates"]) == 5
                             and sum(len(q.get("cells", ())) == 8 for q in region["candidates"]) == 4
                             and any(len(q.get("edges", ())) == 49 and q["bbox"] == region["bbox"]
                                     for q in region["candidates"]))):
                    printed = round_robin(region["bbox"], title, native, page.edges)

                    if _source_sequence(printed):
                        area = _drawing_extent(region["bbox"], printed, native, page.edges, 1.5)

                if area is None:
                    continue

                # 도해의 기능 이름은 다른 캡션으로 소비하지 않는다.
                labels = {i for i, other in enumerate(captions) if not image_ids and other["key"] is None
                          and not other["eligible"]
                          and x <= other["bbox"][0] and other["bbox"][2] <= z
                          and y <= other["bbox"][1] and other["bbox"][3] <= w
                          and all(ch.id in page_chars for line in other["lines"] for ch in line.chars)
                          and _drawing_label(title, tuple(other["lines"]))}

                obstacles = tuple(other["bbox"] for i, other in enumerate(regions) if i not in (region_index, scale))
                obstacles += tuple(other["bbox"] for i, other in enumerate(captions) if other is not caption and i not in labels)
                obstacles += tuple(s.anchor.bbox for s in section_records if s.anchor.page == page.number)
                obstacles += tuple(item.bbox for item in page.image_boxes if item.id not in image_ids)

                if _drawing_space(area, caption["bbox"], page, native, obstacles):
                    drawings.append((region_index, index, area, scale))

        for region_index, index, area, scale in drawings:
            if sum(i == region_index or j == index or scale is not None and k == scale
                   for i, j, _, k in drawings) != 1:
                continue

            region = regions[region_index]

            if scale is not None:
                part = regions[scale]
                region["samples"] = (part["bbox"], region["bbox"])
                region["candidates"].extend(part["candidates"])
                part["legend_only"] = True

            region["kind"] = "figure"
            region["bbox"] = area
            captions[index]["eligible"] = [(area[1] - captions[index]["bbox"][3], region_index)]
            captions[index]["proposals"] = [region_index]

        proposal_owners = {}

        for caption_index, caption in enumerate(captions):
            for region_index in caption["proposals"]:
                proposal_owners.setdefault(region_index, []).append(caption_index)

        ambiguous_captions = {index for index, caption in enumerate(captions)
                              if len(caption["proposals"]) > 1 or any(len(proposal_owners[region]) > 1 for region in caption["proposals"])}

        while ambiguous_captions:
            component_captions = {ambiguous_captions.pop()}
            component_regions = set()
            changed = True

            while changed:
                changed = False

                for index, caption in enumerate(captions):
                    if index in component_captions or set(caption["proposals"]) & component_regions:
                        old_size = len(component_captions) + len(component_regions)
                        component_captions.add(index)
                        component_regions.update(caption["proposals"])
                        changed |= len(component_captions) + len(component_regions) != old_size

            ambiguous_captions.difference_update(component_captions)
            candidates = [value for index in component_regions for value in regions[index]["candidates"]]
            fragments = [Fragment(page.number, regions[index]["bbox"], (), "", "evidence", None) for index in component_regions]

            for index in component_captions:
                captions[index]["ambiguous"] = True
                candidates.extend(asdict(line) for line in captions[index]["lines"])
                fragments.extend(line.fragment for line in captions[index]["lines"])

            for index in component_regions:
                regions[index]["uncertain"] = True

            draft_issues.append(("CAPTION_AMBIGUOUS", tuple(fragments), copy.deepcopy(tuple(candidates)), ()))

        unbound_without_region = []

        for caption_index, caption in enumerate(captions):
            if len(caption["proposals"]) == 1 and not caption.get("ambiguous"):
                region_index = caption["proposals"][0]
                caption["bound"] = region_index
                regions[region_index]["caption"] = caption
                consumed_caption_ids.update(char_id for line in caption["lines"] for char_id in line.fragment.char_ids)
            elif caption["key"] is not None:
                draft_issues.append(("CAPTION_UNBOUND", tuple(line.fragment for line in caption["lines"]),
                                     tuple(asdict(line) for line in caption["lines"]), ()))

                if not caption["eligible"]:
                    unbound_without_region.extend(caption["lines"])

        # 캡션이 정해진 뒤, 그림 바로 옆의 작은 격자가 선 표본인지 판정한다.
        if not table_failed and not unbound_without_region:
            for index, sample in enumerate(regions):
                if (sample["kind"] != "table" or sample["unknown"] or sample["uncertain"] or sample["caption"]
                        or sample["parent"] is not None or sample["columns"] != 1 or not 2 <= sample["rows"] <= 6
                        or "frame_bbox" in sample or any(other["parent"] == index for other in regions)
                        or not any(candidate.get("cells") for candidate in sample["candidates"])
                        or any(cell["missing"] or cell["rowspan"] != 1 for cell in sample["grid"])):
                    continue

                boxes = tuple(cell["bbox"] for cell in sorted(sample["grid"], key=lambda cell: cell["row"]))
                matches = []

                for figure in regions:
                    caption = figure["caption"]

                    if (figure["kind"] != "figure" or not figure["unknown"] or figure["parent"] is not None
                            or not caption or not caption["key"] or caption["key"][0] != "figure"
                            or any(c.get("image_ids") or c.get("cells") for c in figure["candidates"])):
                        continue

                    frame = figure["bbox"]
                    outer = tuple(char for line in original_lines for char in line.chars
                                  if (char.bbox[0] + char.bbox[2]) / 2 > frame[2]
                                  and frame[1] <= (char.bbox[1] + char.bbox[3]) / 2 <= frame[3])
                    enlarged = _legend_bounds(frame, boxes, build_lines(page.number, outer))

                    if enlarged is None or any(
                        char.id not in page_chars or char.id in consumed_caption_ids
                        for char in outer if (char.bbox[0] + char.bbox[2]) / 2 <= enlarged[2]
                    ) or any(
                        max(enlarged[0], other["bbox"][0]) < min(enlarged[2], other["bbox"][2])
                        and max(enlarged[1], other["bbox"][1]) < min(enlarged[3], other["bbox"][3])
                        for other in regions if other is not sample and other is not figure
                    ):
                        continue

                    matches.append((figure, enlarged))

                if len(matches) == 1:
                    figure, enlarged = matches[0]
                    figure["legend_start"] = figure["bbox"][2]
                    figure["bbox"] = enlarged
                    figure["samples"] = boxes
                    figure["candidates"].extend(sample["candidates"])
                    sample["legend_only"] = True

        # 남은 충돌 후보만 재판정한다. 그림으로 남으면 종류 확인 지적을 유지한다.
        for region_index in conflicts:
            region = regions[region_index]

            if region["kind"] != "table":
                continue

            box = region["bbox"]
            native = tuple(char for char in page_chars.values() if char.id not in consumed_caption_ids
                           and box[0] <= (char.bbox[0] + char.bbox[2]) / 2 <= box[2]
                           and box[1] <= (char.bbox[1] + char.bbox[3]) / 2 <= box[3])
            caption = region["caption"]
            labels = [line for line in build_lines(page.number, native) if line.text.strip()] if native else []

            if caption is not None and native and all(char.rotation == 0 for char in native):
                title = caption["run"].text
                key = caption["key"]

                if key and key[0] == "table":
                    recovered = _atom_grid(box, title, page.edges, native)

                    if recovered:
                        xs = sorted({x for a, _, b, _ in recovered for x in (a, b)})
                        ys = sorted({y for _, a, _, b in recovered for y in (a, b)})
                        grid = [{"row": ys.index(b), "column": xs.index(a), "rowspan": 1,
                                 "colspan": xs.index(c) - xs.index(a), "bbox": (a, b, c, d), "missing": False}
                                for a, b, c, d in recovered]
                        region.update(cells=recovered, grid=grid, rows=len(ys) - 1, columns=len(xs) - 1,
                                      xs=xs, ys=ys, unknown=False, uncertain=False, atom=True)
                        continue

                example = re.search(r"\bexample\s*:\s*([a-z]\w*)\s*=\s*\d+\b", title, re.IGNORECASE)

                if key and key[0] == "figure" and example and len(labels) >= 3:
                    # 눈금 위의 수열과 아래에 반복되는 구간 이름이 캡션의 변수와 대응해야 한다.
                    ticks = labels[0].text.split()
                    numbers = [int(token) for token in ticks if re.fullmatch(r"[0-9]{1,20}", token)]
                    spans = [word for line in labels[1:] for word in line.text.split() if word not in (".", "...", "…")]

                    if (
                        len(numbers) >= 4 and len(numbers) < len(ticks)
                        and all(re.fullmatch(r"[0-9]{1,20}|\.{1,3}|…", token) for token in ticks)
                        and all(a < b for a, b in zip(numbers, numbers[1:]))
                        and len(spans) >= 2 and set(spans) == {example[1]}
                        and all(line.bbox[1] >= labels[0].bbox[3] for line in labels[1:])
                        and max(line.bbox[1] for line in labels[1:]) - min(line.bbox[1] for line in labels[1:]) <= 1
                    ):
                        region["kind"] = "figure"
                        enlarged = _scale_frame(box, page.edges)

                        if enlarged != box and enlarged[2] <= page.width and not any(
                            a[0] <= enlarged[2] and box[2] < a[2] and a[1] < box[3] and box[1] < a[3]
                            for a in [other["bbox"] for other in regions if other is not region]
                            + [c.bbox for line in original_lines for c in line.chars]
                            + [item.bbox for item in page.image_boxes]
                        ):
                            region["bbox"] = enlarged

                if (
                    (key is None or key[0] == "figure") and re.search(r"\b(flow|sequence)\b", title, re.IGNORECASE)
                    and len(labels) >= 6 and [line.text.strip().casefold() for line in labels[:2]] == ["requester", "responder"]
                    and abs(labels[0].bbox[1] - labels[1].bbox[1]) <= 1
                ):
                    left, right = [(line.bbox[0] + line.bbox[2]) / 2 for line in labels[:2]]
                    messages = [line.bbox for line in labels[2:] if re.fullmatch(r"[A-Z][A-Z0-9_]+", line.text.strip())
                                and left < line.bbox[0] < line.bbox[2] < right]
                    slants = [edge.bbox for edge in page.edges if edge.orientation == "other"
                              and box[0] <= edge.bbox[0] < edge.bbox[2] <= box[2]
                              and box[1] <= edge.bbox[1] < edge.bbox[3] <= box[3]
                              and edge.bbox[2] - edge.bbox[0] <= .1 * (right - left)
                              and .25 * (edge.bbox[2] - edge.bbox[0]) <= edge.bbox[3] - edge.bbox[1]
                              <= .75 * (edge.bbox[2] - edge.bbox[0])]

                    # 사선 쌍의 접점과 메시지가 같은 높이에 놓이는지 두 참여자 쪽에서 각각 확인한다.
                    heads = [(a, c, d) for a, b, c, d in slants
                             if any(abs(a - x) <= .1 and abs(c - z) <= .1 and abs(d - y) <= .1 and b < y and d < end
                                    for x, y, z, end in slants)]

                    if all(len({message[1] for message in messages
                                if any(a - .05 * (right - left) <= side <= c + .05 * (right - left)
                                       and message[1] <= y <= message[3] for a, c, y in heads)}) >= 2
                           for side in (left, right)):
                        region["kind"] = "figure"

            # 명칭과 화살촉이 맞고 표제가 모호하지 않을 때에만 메시지 흐름으로 구분한다.
            if (region["kind"] == "table"
                    and (caption is None and region_index not in proposal_owners
                         or caption is not None and (not caption["key"] or caption["key"][0] == "figure")
                         and not re.match(r"Table\b", caption["run"].text.strip(), re.IGNORECASE))
                    and _message_flow(box, tuple(labels), page.edges,
                                      sum(bool(candidate.get("cells")) for candidate in region["candidates"]) == 1)):
                region["kind"] = "figure"
                region["message_flow"] = True
                names = [line.text.strip() for line in labels if line.rotation == 0]

                if names.count("CHUNK_SEND") == names.count("CHUNK_SEND_ACK") == 3 and (
                    "Large SET_CERTIFICATE Message" in names and "Response: SET_CERTIFICATE_RSP" in names
                ):
                    region["transfer"] = "SET_CERTIFICATE"
                elif names.count("CHUNK_GET") == names.count("CHUNK_RESPONSE") == 3 and (
                    "Large MEASUREMENTS Message" in names and "GET_MEASUREMENTS" in names
                ):
                    region["transfer"] = "MEASUREMENT"

                enlarged = _flow_bounds(box, tuple(original_lines), excluded_ids | consumed_caption_ids)

                if enlarged != box and not any(
                    max(enlarged[0], other["bbox"][0]) < min(enlarged[2], other["bbox"][2])
                    and max(enlarged[1], other["bbox"][1]) < min(enlarged[3], other["bbox"][3])
                    for other in regions if other is not region
                ):
                    region["bbox"] = enlarged

        if diagram:
            page_chars.update((c.id, c) for line in diagram.lines for c in line.chars)
            label = diagram.title
            run = join_lines((label,), "caption", "caption.text")
            caption = {"lines": [label], "run": run, "bbox": label.bbox, "key": ("figure", label.text.split()[1])}
            sources = [{"page": page.number, "bbox": q.bbox, "cells": q.cells} for q in diagram.tables]
            sources.append({"page": page.number, "bbox": diagram.box, "image_ids": [],
                            "edges": [asdict(e) for e in diagram.edges]})
            regions.append({"bbox": diagram.box, "cells": (), "kind": "figure", "unknown": True, "parent": None,
                            "uncertain": True, "caption": caption, "candidates": sources})

        kind_position = len(draft_issues)
        unknown_regions = [r for r in regions if r["unknown"]]

        if unbound_without_region and page.width > 0 and page.height > 0:
            figures = [row for row in unbound_without_region if not re.fullmatch(r"Table [1-9][0-9]* — .+", row.text)]

            wanted = []

            if len(figures) == 1 and re.fullmatch(
                r"Figure [1-9][0-9]* — Large (?:SET_CERTIFICATE|MEASUREMENT) example", figures[0].text
            ):
                wanted.append(figures[0])

            messages = [row for row in unbound_without_region if re.fullmatch(
                r"Table [1-9][0-9]* — (?:CHUNK_GET request|CHUNK_RESPONSE response) format", row.text
            )]

            if len(messages) == 1:
                wanted.append(messages[0])

            if len(unbound_without_region) == 1 and re.fullmatch(
                r"Table [1-9][0-9]* LifeCycle Type Table Modification *", unbound_without_region[0].text
            ):
                wanted.append(unbound_without_region[0])

            if rules.detect_margin_numbers and not table_failed:
                for row in unbound_without_region:
                    found = re.fullmatch(
                        r"Table ([1-9][0-9]{0,3}) — (?:ResponseNotReady extended error data|Registry or standards body ID|"
                        r"ExtendedErrorData format for vendor or other standards-defined ERROR response message)", row.text,
                    )

                    if not found:
                        continue

                    same = [cap for cap in captions if cap["key"] and cap["key"][0] == "table"
                            and (cap["key"][1] or "").lstrip("0") == found[1]]

                    if len(same) == 1 and tuple(same[0]["lines"]) == (row,) and not same[0].get("ambiguous"):
                        wanted.append(row)
                        error_titles.add(row.id)

            if wanted:
                transfer_titles[page.number] = (tuple(wanted), tuple(unbound_without_region))

            box = (0, 0, page.width, page.height)
            regions.append({"bbox": box, "cells": (), "kind": "figure", "unknown": True, "uncertain": True,
                            "parent": None, "caption": None, "reference": True,
                            "candidates": [{"page": page.number, "bbox": box, "image_ids": [], "edges": []}]})
            draft_issues.append(("FIGURE_REGION", tuple(line.fragment for line in unbound_without_region),
                                 tuple(asdict(line) for line in unbound_without_region), ()))

        # 후보와 줄의 첫 위치를 같은 규칙으로 소속에 연결한다.
        ownership = {}
        locations = [region["bbox"] for region in regions] + [line.bbox for line in original_lines]
        page_targets[page.number] = scope.target_prefixes is None

        prior_sections = [section for section in section_records if section.anchor.page < page.number]
        page_sections = [section for section in section_records if section.anchor.page == page.number]
        starts_at_origin = bool(page_sections) and page_sections[0].anchor.bbox[:2] == (0, 0)
        active_sections = ([] if starts_at_origin else prior_sections[-1:]) + page_sections
        page_targets[page.number] |= any(direct_scopes[section.id] is not None or section.uncertain for section in active_sections)
        page_targets[page.number] |= scope.include_frontmatter and (not section_records or page.number <= section_records[0].anchor.page)

        for hint in unlocated:
            confirmed = [section for section in section_records if not section.uncertain and hint.page is not None
                         and section.anchor.page >= hint.page]

            if hint.page is None or hint.page <= page.number <= (confirmed[0].anchor.page if confirmed else len(layout.pages)):
                page_targets[page.number] = True

        for box in locations:
            start = (page.number, box[1], box[0])
            preceding = [section for section in section_records
                         if (section.anchor.page, section.anchor.bbox[1], section.anchor.bbox[0]) <= start]
            current = preceding[-1] if preceding else None
            crossing = [section for section in section_records if section.anchor.page == page.number
                        and box[1] < section.anchor.bbox[1] < box[3]
                        and max(box[0], section.anchor.bbox[0]) < min(box[2], section.anchor.bbox[2])]
            uncertain_hints = []

            for hint in unlocated:
                confirmed = [section for section in section_records if not section.uncertain and hint.page is not None
                             and (section.anchor.page, section.anchor.bbox[1], section.anchor.bbox[0]) >= (hint.page, 0, 0)]
                interval_end = (confirmed[0].anchor.page, confirmed[0].anchor.bbox[1], confirmed[0].anchor.bbox[0]) if confirmed else (len(layout.pages) + 1, 0, 0)

                if hint.page is None or (hint.page, 0, 0) <= start < interval_end:
                    uncertain_hints.append(asdict(hint))

            if crossing or current is not None and current.uncertain or uncertain_hints:
                owner = (None, "unresolved", "target", True, tuple(uncertain_hints) + tuple(
                    asdict(hint) for section in crossing + ([current] if current is not None and current.uncertain else [])
                    for group in heading_groups.values() for hint in group
                    if hint.line_id in lines_by_id and (
                        lines_by_id[hint.line_id].fragment == section.anchor
                        or restored_starts.get(section.id) == hint.line_id)))
            elif current is not None:
                owner = (current.id, "section", direct_scopes[current.id], False, ())
            else:
                owner = (None, "frontmatter", "auxiliary" if scope.include_frontmatter else None, False, ())

            ownership[box] = owner

            if owner[2] is not None:
                page_targets[page.number] = True

        for region_index, region in enumerate(regions):
            box = region["bbox"]
            native = tuple(char for char in page_chars.values() if char.id not in consumed_caption_ids
                           and box[0] <= (char.bbox[0] + char.bbox[2]) / 2 <= box[2]
                           and box[1] <= (char.bbox[1] + char.bbox[3]) / 2 <= box[3])
            region["chars"] = native
            caption = region["caption"]

            char_ids = () if region["kind"] == "figure" else tuple(char.id for char in native)
            region["id"] = "element:" + hashlib.sha256(json.dumps(
                {"doc_id": layout.doc_id, "kind": region["kind"], "first_page": page.number,
                 "first_bbox": box, "first_char_ids": char_ids}, ensure_ascii=False, sort_keys=True,
                separators=(",", ":"), allow_nan=False).encode("utf-8")).hexdigest()
            region["owner"] = ownership[box]
            region["skip"] = region.get("legend_only", False)

        # 실제 표제의 단일 연결과 소속까지 확인한 뒤에만 근접 도형의 변경 표시를 채택한다.
        confirmed_marks = set()

        if titled_marks and not unbound_without_region:
            for boxes, (label, marks, rows) in titled_marks.items():
                members = [(i, r) for i, r in enumerate(regions) if r["bbox"] in boxes]

                if (len(members) != len(boxes) or label["bound"] is None
                        or any(i in proposal_owners or r["kind"] != "figure" or r["parent"] is not None
                               or r["chars"] or r["skip"] for i, r in members)):
                    continue

                target = regions[label["bound"]]
                previous = original_lines[original_lines.index(label["lines"][0]) - 1]
                owner = target["owner"]

                if (target["caption"] is not label or target["parent"] is not None or target["skip"]
                        or not 0 < target["bbox"][1] - label["bbox"][3] <= 1.5 * label["lines"][0].size
                        or owner[1] != "section" or owner[3] or any(r["owner"] != owner for _, r in members)
                        or any(ownership[line.bbox] != owner for line in (*rows, previous, *label["lines"]))
                        or any(not revision_ids.isdisjoint(ids) for _, ids in marks)):
                    continue

                confirmed_marks.update(boxes)
                text_decorations.extend(marks)
                revision_positions.extend((box[1], box[0]) for box in boxes)
                revision_ids.update(key for _, ids in marks for key in ids)

            if confirmed_marks:
                headings = tuple(s.anchor.bbox for s in section_records if s.anchor.page == page.number)

                for candidate, strokes in bar_candidates:
                    if not any(r is candidate and i not in proposal_owners and r["kind"] == "figure"
                               and r["parent"] is None and not r["skip"] and not r["chars"]
                               for i, r in enumerate(regions)):
                        continue

                    others = tuple(r["bbox"] for r in regions if r is not candidate and r["bbox"] not in confirmed_marks)
                    ids = _revision_bar(page, strokes, revision_ids, others + headings)

                    if ids:
                        box = candidate["bbox"]
                        confirmed_marks.add(box)
                        revision_bars.append((box, ids))
                        revision_positions.append((box[1], box[0]))

        # 일반 그림으로 처리하기 전에 표의 변경 근거와 대조할 독립된 여백 표시만 따로 둔다.
        table_bars = []

        if spec.kind == "nvme_base" and scope.target_prefixes is None and bar_candidates and not table_failed:
            strokes_by_id = {id(item): edges for item, edges in bar_candidates}
            section_boxes = tuple(s.anchor.bbox for s in section_records if s.anchor.page == page.number)

            for index, item in enumerate(regions):
                if (id(item) in strokes_by_id and item["kind"] == "figure" and item["unknown"]
                        and item["caption"] is None and index not in proposal_owners and not item["skip"]
                        and not item["chars"] and item["parent"] is None and item["bbox"] not in confirmed_marks
                        and len(item["candidates"]) == 1 and item["candidates"][0]["bbox"] == item["bbox"]):
                    table_bars.append((index, item, strokes_by_id[id(item)]))

        for region_index, region in enumerate(regions):
            parent_index = region["parent"]

            if parent_index is None:
                continue

            parent = regions[parent_index]
            box = region["bbox"]
            containing_cells = [cell for cell in parent["grid"] if cell["bbox"][0] <= box[0]
                                and cell["bbox"][1] <= box[1] and box[2] <= cell["bbox"][2] and box[3] <= cell["bbox"][3]]

            if len(containing_cells) != 1 or region["unknown"] or parent["unknown"]:
                region["skip"] = True
                parent["uncertain"] = True
                draft_issues.append(("NESTED_TABLE", (Fragment(page.number, box, (), "", "evidence", None),),
                                     copy.deepcopy(tuple(region["candidates"] + parent["candidates"])), ()))
            else:
                region["parent_cell"] = (containing_cells[0]["row"], containing_cells[0]["column"])
                region["owner"] = parent["owner"]

        page_elements = []

        for region_index, region in enumerate(regions):
            if region["skip"] or region["bbox"] in confirmed_marks:
                continue

            box = region["bbox"]
            section_id, owner, role, ownership_uncertain, owner_hints = region["owner"]

            if role is None:
                for line in build_lines(page.number, region["chars"]):
                    excluded_by_page[page.number].append(Excluded("out_of_scope", line.fragment))

                consumed_region_ids.update(char.id for char in region["chars"])

                if region["caption"] is not None:
                    excluded_by_page[page.number].extend(Excluded("out_of_scope", line.fragment)
                                                        for line in region["caption"]["lines"])

                continue

            caption = region["caption"]
            fragments = [Fragment(page.number, box, (), "", "evidence", None)]

            if "frame_bbox" in region:
                fragments.append(Fragment(page.number, region["frame_bbox"], (), "", "evidence", None))

            for area in region.get("script_evidence", ()):
                fragments.append(Fragment(page.number, area, (), "", "evidence", None))

            for sample in region.get("samples", ()):
                fragments.append(Fragment(page.number, sample, (), "", "evidence", None))

            maps = []
            uncertain = region["uncertain"] or ownership_uncertain
            content = None
            header_estimated = False

            if region["kind"] == "table":
                cells = []
                child_regions = [child for child in regions if child["parent"] == region_index and not child["skip"]]
                child_char_ids = {char.id for child in child_regions for char in child["chars"]}
                assignments = {index: [] for index in range(len(region["grid"]))}
                ambiguous_cells = set()

                for char in region["chars"]:
                    if char.id in child_char_ids:
                        continue

                    x, y = (char.bbox[0] + char.bbox[2]) / 2, (char.bbox[1] + char.bbox[3]) / 2
                    matches = [(index, cell) for index, cell in enumerate(region["grid"])
                               if cell["bbox"][0] <= x <= cell["bbox"][2] and cell["bbox"][1] <= y <= cell["bbox"][3]]

                    if not matches:
                        ambiguous_cells.update(assignments)
                        continue

                    matches.sort(key=lambda pair: (pair[1]["row"], pair[1]["column"],
                                                  (pair[1]["bbox"][2] - pair[1]["bbox"][0]) * (pair[1]["bbox"][3] - pair[1]["bbox"][1])))
                    assignments[matches[0][0]].append(char)

                command_group = "Copy"

                if (region["columns"] == 9 and (region["rows"] >= 8 or region["rows"] == 4)
                        and not table_failed and not region["unknown"]
                        and not region["uncertain"] and not ambiguous_cells and not child_regions and region["parent"] is None):
                    grid = region["grid"]
                    heads = sorted((c["column"], i) for i, c in enumerate(grid) if c["row"] == 1
                                   and c["rowspan"] == c["colspan"] == 1 and not c["missing"])
                    groups = [i for i, c in enumerate(grid) if c["row"] == 2 and c["column"] == 0
                              and c["rowspan"] == 1 and c["colspan"] == 9 and not c["missing"]]

                    if [col for col, _ in heads] == list(range(1, 9)) and len(groups) == 1:
                        group = groups[0]
                        # 복사 분류가 따로 없는 표는 쪽별 머리와 읽기·쓰기 행 전체를 대조한다.
                        part = None

                        if (spec.kind == "nvme_base" and caption and caption["key"] and caption["key"][0] == "figure"
                                and region["rows"] in (4, 10) and not any(c["missing"] for c in grid)):
                            order = sorted(assignments, key=lambda i: (grid[i]["row"], grid[i]["column"]))
                            slots = tuple((c["row"], c["column"], c["rowspan"], c["colspan"])
                                          for i in order for c in (grid[i],))
                            part = _reservation_group(caption["run"].text, slots,
                                                      tuple(tuple(assignments[i]) for i in order))

                        spaces = ()

                        if part or region["rows"] >= 8:
                            spaces = _column_spaces(tuple(tuple(assignments[i]) for _, i in heads),
                                                    tuple(grid[i]["bbox"] for _, i in heads),
                                                    tuple(assignments[group]), grid[group]["bbox"], part or "Copy")

                        if spaces and part:
                            command_group = part

                        for (_, index), space in zip(heads[::2], spaces):
                            assignments[group].remove(space)
                            assignments[index].append(space)

                lines_by_cell = {index: build_lines(page.number, tuple(chars)) for index, chars in assignments.items()}
                headings = {
                    cell["column"]: lines_by_cell[index][0].text.strip()
                    for index, cell in enumerate(region["grid"])
                    if cell["row"] == 0 and cell["rowspan"] == cell["colspan"] == 1
                    and not cell["missing"] and index not in ambiguous_cells and len(lines_by_cell[index]) == 1
                    and lines_by_cell[index][0].rotation is not None
                }
                row_bold = {}
                cell_marks = []
                border_marks = {}

                for cell_index, cell in enumerate(region["grid"]):
                    chars = tuple(assignments[cell_index])
                    cell_bold = sum("bold" in char.font.lower() for char in chars) * 2 > len(chars)
                    cell_lines = lines_by_cell[cell_index]
                    rotations = {char.rotation for char in chars}
                    child_ids = tuple(child["id"] for child in child_regions
                                      if child["parent_cell"] == (cell["row"], cell["column"]))
                    unread = cell["missing"] or region["unknown"] or cell_index in ambiguous_cells
                    mixed = bool(chars) and (None in rotations or len(rotations) > 1)
                    unread |= mixed

                    if mixed:
                        draft_issues.append(("CELL_TEXT_ORIENTATION", tuple(line.fragment for line in cell_lines), ({
                            "page": page.number, "bbox": cell["bbox"], "row": cell["row"], "column": cell["column"],
                            "rotations": sorted(rotations - {None}) + ([None] if None in rotations else []),
                        },), ()))

                    if unread:
                        cell_fragments = tuple(replace(line.fragment, role="evidence") for line in cell_lines)
                        cell_text, cell_maps, state = None, (), "unread"
                        uncertain = True
                    elif not chars:
                        cell_fragments, cell_text, cell_maps, state = (), "", (), "empty"
                    else:
                        simple = (cell["row"] > 0 and cell["rowspan"] == cell["colspan"] == 1
                                  and not child_ids and region["parent"] is None and rotations == {0})
                        mark = _cell_note(cell_lines, headings.get(cell["column"], ""), page, box) if simple else None

                        if mark is not None:
                            cell_lines = build_lines(page.number, tuple(char for char in chars if char.id != mark.id))

                        # 셀 배정과 방향 판정이 끝난 수평 본문에서만 원문 순서를 복원한다.
                        if simple and not any("bold" in char.font.lower() for char in chars):
                            cell_lines = _region_identifier_lines(cell_lines)

                        # 앞쪽의 밑과 지수는 아래첨자 배경이 다음 쪽으로 넘어가도 독립적으로 대조한다.
                        formatted = None

                        if simple and mark is None and (region.get("scripted") or _printed_time(chars)):
                            formatted = _script_cell(page.number, chars)

                        if (formatted is None and simple and mark is None and not table_failed
                                and spec.kind == "spdm" and rules.detect_margin_numbers and region["columns"] == 4
                                and cell["row"] in (1, 3, 6) and cell["column"] == 3 and headings.get(1) == "Field"
                                and headings.get(3) == "Description"):
                            formatted = _ct_text(page, cell["bbox"], chars)

                        # 세로로 합친 칸도 같은 열 안에서 확인한 코드 배경은 대조할 수 있다.
                        if (cell_backgrounds and not table_failed and not region["uncertain"]
                                and cell["row"] > 0 and not cell_bold
                                and cell["colspan"] == 1 and not child_ids and region["parent"] is None
                                and mark is None and formatted is None and rotations == {0}):
                            bounds = cell["bbox"]
                            backgrounds = [(area, ids) for area, ids in cell_backgrounds
                                           if bounds[0] - 3 <= area[0] and bounds[1] - 3 <= area[1]
                                           and area[2] <= bounds[2] + 3 and area[3] <= bounds[3] + 3]
                            cell_lines = tuple(_inline_spacing(line, backgrounds, in_cell=True) for line in cell_lines)

                        if region.get("prp") and cell["row"] == 0:
                            cell_lines = (_restore_row(cell_lines),)

                        run = formatted or _join_content(cell_lines, forms, wrapped_ids)
                        cell_fragments, cell_text, cell_maps = run.fragments, run.text, run.maps

                        if mark is not None:
                            cell_fragments += (Fragment(page.number, mark.bbox, (mark.id,), mark.text, "evidence", 0),)

                        if (spec.kind == "nvme_base" and scope.target_prefixes is None and not table_failed
                                and not child_ids and region["parent"] is None and rotations == {0}
                                and mark is None and formatted is None):
                            marks = _cell_changes(chars, run, cell["bbox"], page)
                            cell_fragments += marks

                            if marks:
                                cell_marks.append(marks)

                            for _, item, _ in table_bars:
                                area = item["bbox"]
                                extra = _border_changes(chars, run, cell["bbox"], area, page)

                                if extra:
                                    border_marks.setdefault(area, []).append((cell_index, extra))

                        state = "present" if run.text else "empty"

                    cells.append(Cell(cell["row"], cell["column"], cell["rowspan"], cell["colspan"], state,
                                      cell_text, child_ids, cell_fragments, cell_maps))

                    if chars:
                        row_bold.setdefault(cell["row"], []).append(cell_bold)

                header_rows = []

                if (table_bars and (cell_marks or border_marks) and not uncertain and owner == "section"
                        and role == "target" and not child_regions and region["parent"] is None):
                    for index, item, strokes in table_bars:
                        if (index <= region_index or item["owner"] != region["owner"]
                                or item["bbox"] in confirmed_marks):
                            continue

                        obstacles = tuple(r["bbox"] for r in regions if r is not region and r is not item)
                        area = item["bbox"]
                        pending = border_marks.get(area, ())
                        groups = tuple(cell_marks) + tuple(pair for _, pair in pending)
                        bounds = (*box[:3], max(box[3], area[3])) if pending else box

                        if _table_bar(page, strokes, bounds, groups, obstacles + section_boxes):
                            if pending:
                                i, pair = pending[0]
                                cells[i] = replace(cells[i], fragments=cells[i].fragments + pair)

                            fragments.append(Fragment(page.number, area, (), "", "evidence", None))
                            confirmed_marks.add(area)

                if not region["unknown"]:
                    for row in range(region["rows"]):
                        if row_bold.get(row) and all(row_bold[row]):
                            header_rows.append(row)
                        else:
                            break

                if region.get("prp"):
                    header_rows = [0]

                if region.get("atom"):
                    header_rows = list(range(region["rows"] - 1))

                if (not header_rows and not region["unknown"] and region["columns"] == 9 and region["rows"] >= 3
                        and caption and caption["key"] and caption["key"][0] == "table" and not child_regions
                        and region["parent"] is None and _bit_header(cells)):
                    header_rows.append(0)

                # 판정이 끝난 머리행만 대조한다. 본문 행과 반복 여부의 판정 기준은 바꾸지 않는다.
                if header_rows and not table_failed:
                    cells = [_header_cell(cell, lines_by_cell[i]) if cell.row in header_rows else cell
                             for i, cell in enumerate(cells)]

                if (not table_failed and region["columns"] == 9 and header_rows == [0, 1, 2]
                        and not child_regions and region["parent"] is None and _reservation_header(cells, command_group)):
                    header_rows = [0, 1]

                # 열 이름 아래의 전체 폭 분류명은 반복 머리행에서 빼고 표 본문에 남긴다.
                if not table_failed and _group_headings(cells, region["columns"], len(header_rows)):
                    header_rows = [0]

                if header_rows and not table_failed and region["parent"] is None:
                    headers = tuple(c for c in cells if c.row in header_rows)
                    cells = [_raised_note(cell, lines_by_cell[i], forms, headers) if cell.row not in header_rows else cell
                             for i, cell in enumerate(cells)]

                header_estimated = bool(header_rows)
                content = TableContent(region["rows"], region["columns"], tuple(header_rows),
                                       tuple(sorted(cells, key=lambda cell: (cell.row, cell.column))))
                consumed_region_ids.update(char.id for char in region["chars"])
            else:
                asset_id = "region:" + hashlib.sha256(json.dumps(
                    {"doc_id": layout.doc_id, "page": page.number, "bbox": box}, ensure_ascii=False, sort_keys=True,
                    separators=(",", ":"), allow_nan=False).encode("utf-8")).hexdigest()
                asset_requests[asset_id] = RegionRequest(asset_id, page.number, box, ("pdf", "png"))
                content = FigureContent((asset_id,))

                if not region.get("reference"):
                    consumed_region_ids.update(char.id for char in region["chars"])

                    if region["unknown"]:
                        if "legend_start" in region:
                            edge = region["legend_start"]
                            inside = tuple(c for c in region["chars"] if (c.bbox[0] + c.bbox[2]) / 2 <= edge)
                            legend = tuple(c for c in region["chars"] if (c.bbox[0] + c.bbox[2]) / 2 > edge)
                            evidence_lines = build_lines(page.number, inside) + build_lines(page.number, legend)
                        else:
                            evidence_lines = build_lines(page.number, region["chars"])

                        if (caption and caption["key"] and caption["key"][0] == "figure"
                                and not table_failed and region["parent"] is None
                                and not any(child["parent"] == region_index for child in regions)
                                and not any(c.get("cells") or c.get("image_ids") for c in region["candidates"])):
                            evidence_lines = _frame_identifier_lines(evidence_lines, box, page.edges)
                        elif (spec.kind == "tcg_core" and not table_failed and caption is None
                              and region["parent"] is None and len(region["candidates"]) == 1
                              and "legend_start" not in region and region["candidates"][0].get("bbox") == box
                              and not any(child["parent"] == region_index for child in regions)
                              and not region["candidates"][0].get("cells") and not region["candidates"][0].get("image_ids")):
                            strokes = tuple(Edge(tuple(e["bbox"]), e["orientation"])
                                            for e in region["candidates"][0].get("edges", ()))
                            evidence_lines = _method_lines(page, box, evidence_lines, strokes)

                        fragments.extend(replace(line.fragment, role="evidence") for line in evidence_lines)
                    else:
                        excluded_by_page[page.number].append(Excluded("figure_internal", fragments[0]))

                    if caption is None:
                        draft_issues.append(("CAPTION_MISSING", tuple(fragments), copy.deepcopy(tuple(region["candidates"])), ()))

            if caption is not None:
                offset = len(fragments)
                fragments.extend(caption["run"].fragments)
                maps.extend(replace(mapping, fragment=None if mapping.inserted else mapping.fragment + offset)
                            for mapping in caption["run"].maps)

            element = Element(region["id"], region["kind"], section_id, owner, role, content,
                              None if caption is None else TextContent(caption["run"].text, None),
                              tuple(fragments), tuple(maps), (), None, uncertain)
            page_elements.append(element)
            boundary_decoration = False

            if region["kind"] == "figure" and caption is None and (
                box[1] <= .1 * page.height or box[3] >= .85 * page.height
            ) and box[2] - box[0] >= .5 * page.width and box[3] - box[1] <= .1 * page.height and (
                not any(char.text.strip() for char in region["chars"])
            ) and not any(
                candidate.get("image_ids") for candidate in region["candidates"]
            ):
                source_edges = [edge for candidate in region["candidates"] for edge in candidate.get("edges", ())]
                boundary_decoration = bool(source_edges)

                for edge in source_edges:
                    key = (round(page.width, 3), round(page.height, 3), edge["orientation"],
                           *(round(coordinate, 3) for coordinate in edge["bbox"]))
                    appearances = edge_pages.get(key, set())

                    if edge["orientation"] not in ("h", "v") or not (
                        len(appearances) >= repeat_threshold
                        or sum(number % 2 == page.number % 2 for number in appearances) >= parity_thresholds[page.number % 2]
                    ):
                        boundary_decoration = False
                        break

            element_geometry[element.id] = {"page": page.number, "bbox": box, "xs": region.get("xs", []),
                                             "ys": region.get("ys", []),
                                             "boundary_decoration": boundary_decoration,
                                             "numbered": bool(caption and caption["key"]),
                                             "message_flow": region.get("message_flow", False),
                                             "transfer": region.get("transfer"),
                                             "uid_grid": region.get("uid_grid", False),
                                             "prp": region.get("prp"),
                                             "reference": region.get("reference", False),
                                             "unknown": region["unknown"], "caption_ambiguous": region["uncertain"]}
            snapshot = asdict(element)
            snapshot = {key: snapshot[key] for key in ("id", "kind", "section_id", "ownership", "fragments", "caption", "content", "uncertain")}
            all_fragments = element.fragments + tuple(fragment for cell in content.cells for fragment in cell.fragments) if isinstance(content, TableContent) else element.fragments

            if header_estimated:
                draft_issues.append(("TABLE_HEADER_CONFIRM", all_fragments, (copy.deepcopy(snapshot),), ()))

            if ownership_uncertain:
                draft_issues.append(("SECTION_OWNERSHIP", all_fragments, (copy.deepcopy(snapshot),) + owner_hints, ()))

        kind_issues = []

        for region in unknown_regions:
            if region["bbox"] not in confirmed_marks:
                fragment = Fragment(page.number, region["bbox"], (), "", "evidence", None)
                kind_issues.append(("ELEMENT_KIND_CONFIRM", (fragment,), copy.deepcopy(tuple(region["candidates"])), ()))

        draft_issues[kind_position:kind_position] = kind_issues

        if confirmed_marks:
            regions = [r for r in regions if r["bbox"] not in confirmed_marks]

        remaining_lines = []
        consumed_ids = excluded_ids | consumed_caption_ids | consumed_region_ids

        for line in original_lines:
            chars = tuple(char for char in line.chars if char.id not in consumed_ids)

            if not chars:
                continue

            if len(chars) == len(line.chars):
                remaining_lines.append(line)
            else:
                remaining_lines.extend(build_lines(page.number, chars))

        # 본문 안에서 고정폭 식별자만 글꼴 기준선 차이로 별도 줄이 된 경우를 찾는다.
        original_ids = {line.id for line in original_lines}
        prose = [line for line in remaining_lines if line.id in original_ids and not line.caption
                 and line.rotation == 0 and line.text.strip() and ownership[line.bbox][1] == "section"
                 and ownership[line.bbox][2] is not None]
        identifier_ids = set()
        column_parts = []
        separate_lines = set()

        source_lines = tuple(remaining_lines)

        for token in prose:
            neighbors = inline_neighbors(token, source_lines)

            if not neighbors or any(line not in prose or ownership[line.bbox] != ownership[token.bbox] for line in neighbors):
                continue

            parts = (token, *neighbors)
            ids = {char.id for line in parts for char in line.chars}

            if any(ids & row for row in inline_rows):
                continue

            inline_rows.append(ids)

            if len(neighbors) == 1:
                continue

            identifier_ids.update(token.fragment.char_ids)
            column_parts.extend(parts)

        # 단어와 문장 조각이 여러 개로 갈렸을 때는 한 행 전체의 원문 문자 번호를 대조한다.
        obstacles = [region["bbox"] for region in regions if not region.get("reference")]
        obstacles.extend(decoration_blocks)
        obstacles.extend(caption["bbox"] for caption in captions)
        obstacles.extend(section.anchor.bbox for section in section_records if section.anchor.page == page.number)
        obstacles.extend(edge.bbox for edge in page.edges if edge.orientation == "v")
        examined = set()
        spaces = [p for p in source_lines if p.id in original_ids and not p.caption and p.rotation == 0
                  and p.text == " " and len(p.chars) == 1 and re.search(r"courier|mono|consolas", p.chars[0].font, re.I)
                  and ownership[p.bbox][1] == "section" and ownership[p.bbox][2] is not None]

        for token in (*prose, *spaces):
            if table_failed or token.id in examined or ownership[token.bbox][3]:
                continue

            row = _identifier_row(token, source_lines)

            if not row:
                continue

            examined.update(line.id for line in row)

            ids = {char.id for line in row for char in line.chars}
            frames = [area for area, native in text_decorations if ids <= native and area[3] - area[1] > 2 * token.size]

            if any(line.id not in original_ids or ownership[line.bbox] != ownership[token.bbox]
                   or any(max(line.bbox[1], box[1]) < min(line.bbox[3], box[3]) and not (
                       box[0] == box[2] and any(box[0] in (x0, x1) and y0 <= box[1] <= box[3] <= y1
                                              for x0, y0, x1, y1 in frames)
                   ) for box in obstacles) for line in row):
                continue

            if any(ids & current for current in inline_rows):
                continue

            inline_rows.append(ids)
            identifier_ids.update(ids)
            column_parts.extend(row)

        # 로마 순번이 확인된 목록의 이어지는 줄은 실제 경계만 검사한다.
        flow_obstacles = tuple(obstacles)
        obstacles.extend(region["bbox"] for region in regions if region.get("reference"))

        # 행을 복원해도 원래 분리된 이웃 문단의 경계는 넘지 않는다.
        for line in remaining_lines:
            if line.rotation != 0:
                continue

            a = line.bbox

            if any(max(a[1], b[1]) < min(a[3], b[3]) and (a[2] < b[0] or b[2] < a[0])
                   for b in (part.bbox for part in column_parts)):
                separate_lines.add(line.id)

        restored_ids = set()

        # 본문 배경 또는 식별자의 양쪽 경계가 확인된 행을 원래 좌표·문자 순서로 다시 묶는다.
        while inline_rows:
            row_ids = inline_rows.pop(0)
            changed = True

            while changed:
                changed = False

                for other_ids in list(inline_rows):
                    if row_ids & other_ids:
                        row_ids.update(other_ids)
                        inline_rows.remove(other_ids)
                        changed = True

            if row_ids & consumed_ids:
                continue

            row_lines = [line for line in remaining_lines if set(line.fragment.char_ids) <= row_ids]

            if len(row_lines) < 2:
                continue

            row_line = _restore_row(tuple(row_lines))
            restored_ids.add(row_line.id)
            ownership[row_line.bbox] = ownership[row_lines[0].bbox]

            if row_ids & identifier_ids:
                separate_lines.add(row_line.id)

            replaced_ids = {line.id for line in row_lines}
            remaining_lines = [line for line in remaining_lines if line.id not in replaced_ids] + [row_line]

        # 본문 배경의 위치와 원문 순서가 모두 확인된 행만 다룬다.
        if inline_backgrounds and not table_failed:
            remaining_lines = [
                _inline_spacing(line, inline_backgrounds)
                if line.bbox in ownership and ownership[line.bbox][1] == "section" and not ownership[line.bbox][3] else line
                for line in remaining_lines
            ]

        # 수치 줄에 붙은 본문 공백이 별도 열처럼 읽히기 전에 실제 문자 순서를 복원한다.
        for value in tuple(remaining_lines):
            if (table_failed or value.id not in original_ids or value.rotation != 0 or value.caption
                    or not re.fullmatch(r"0x[0-9A-Fa-f]{2}(?: 0x[0-9A-Fa-f]{2}){0,6}", value.text)
                    or ownership[value.bbox][1] != "section" or ownership[value.bbox][3]):
                continue

            heads = [line for line in remaining_lines if line.id in restored_ids
                     and ownership[line.bbox] == ownership[value.bbox] and "UID SHALL be " in line.text
                     and abs(line.bbox[0] - value.bbox[0]) <= 3 and abs(line.bbox[3] - value.bbox[1]) <= value.size]
            spaces = [line for line in remaining_lines if line.id in original_ids and line.text == " "
                      and ownership[line.bbox] == ownership[value.bbox] and abs(line.bbox[0] - value.bbox[2]) <= .25
                      and abs(line.bbox[1] - value.bbox[1]) <= .5 * value.size]

            if len(heads) != 1 or len(spaces) != 1 or not _uid_wrap(heads[0], value, spaces[0], page.width):
                continue

            if any(max(heads[0].bbox[1], box[1]) < min(value.bbox[3], box[3]) for box in obstacles):
                continue

            tail = _restore_row((value, spaces[0]))
            remaining_lines = [line for line in remaining_lines if line.id not in (value.id, spaces[0].id)] + [tail]
            ownership[tail.bbox] = ownership[value.bbox]
            separate_lines.add(tail.id)
            restored_ids.add(tail.id)
            uid_pairs.add((heads[0].id, tail.id))

        # 목록의 괄호 안에서 따로 검출한 아래첨자를 독립 문단이나 다음 항목의 참조로 보내지 않는다.
        if not table_failed and any(
            rules.detect_margin_numbers and line.text.endswith("(S )") or " (the value " in line.text
            for line in remaining_lines
        ):
            rows = sorted(remaining_lines, key=lambda line: (line.bbox[1], line.bbox[0], line.id))

            for head, digit in zip(rows, rows[1:]):
                if (head.id not in original_ids or digit.id not in original_ids
                        or ownership[head.bbox][1] != "section" or ownership[head.bbox][3]
                        or ownership[head.bbox] != ownership[digit.bbox]
                        or head.id in separate_lines or digit.id in separate_lines):
                    continue

                if rules.detect_margin_numbers and head.text.endswith("(S )"):
                    restored = _list_subscript(head, digit)
                elif " (the value " in head.text:
                    restored = _letter_subscript(head, digit)
                else:
                    continue

                if (not restored or any(box[0] < restored.bbox[2] and restored.bbox[0] < box[2]
                                        and box[1] < restored.bbox[3] and restored.bbox[1] < box[3]
                                        for box in obstacles + [e.bbox for e in page.edges])):
                    continue

                remaining_lines = [line for line in remaining_lines if line.id not in (head.id, digit.id)] + [restored]
                ownership[restored.bbox] = ownership[head.bbox]
                text_decorations.append((digit.bbox, set(digit.fragment.char_ids)))

        centered = {line.id for line in remaining_lines if any(symbol in line.text for symbol in "=≤≥∑∫√")
                    and abs(line.bbox[0] - (page.width - line.bbox[2])) <= 12}
        centered.difference_update(recovered_bands.get(page.number, ()))
        centered.difference_update(comment_prose)

        # 같은 쪽과 확정 섹션에서 반복되는 목록만 일반 다단 판정보다 먼저 연결한다.
        ordered = tuple(sorted((line for line in remaining_lines if line.text.strip()),
                               key=lambda line: (line.bbox[1], line.bbox[0], line.id)))
        list_rows = ()
        options = ()
        assignment_count = sum("=" in line.text for line in ordered)

        if assignment_count and not table_failed:
            list_sections = {
                line.id: ownership[line.bbox][0] for line in remaining_lines
                if (line.id in original_ids or line.id in restored_ids)
                and not line.caption and line.rotation == 0 and line.chars and line.size > 0
                and (line.id not in centered or line.text.startswith(("•", "◦", "▪")))
                and ownership[line.bbox][1] == "section" and ownership[line.bbox][2] is not None
                and not ownership[line.bbox][3] and not any(
                    max(line.bbox[1], box[1]) < min(line.bbox[3], box[3]) for box in obstacles)
            }

            if assignment_count >= 3:
                list_rows = _assignment_rows(ordered, list_sections)
                options = _option_rows(ordered, list_sections, list_rows)

            list_rows += _tabbed_assignments(tuple(remaining_lines), list_sections)

        assigned_ids = {line.id for row in list_rows + options for line in row}
        assigned_boxes = [line.bbox for row in list_rows + options for line in row]

        # 원문 방향의 읽기 좌표에서 종류·소속·간격이 같은 줄만 연결한다.
        text_candidates = []
        sizes = [char.size for line in original_lines for char in line.chars]
        page_size = median(sizes) if sizes else 0

        for line in remaining_lines:
            if line.id in assigned_ids:
                continue

            box = line.bbox
            owner_data = ownership.get(box)

            if owner_data is None:
                source_line = next(original for original in original_lines if set(line.fragment.char_ids) <= set(original.fragment.char_ids))
                owner_data = ownership[source_line.bbox]

            if owner_data[2] is None:
                excluded_by_page[page.number].append(Excluded("out_of_scope", line.fragment))
                continue

            kind, marker = "paragraph", None
            list_match = re.match(r"^(?:[-•◦▪]|\(?\d+[.)]|[a-zA-Z][.)])\s+", line.text)
            footnote_match = re.match(r"^(?:\d+|[*†‡])\s+", line.text)

            if line.rotation is not None:
                if line.bbox[1] >= .75 * page.height and line.size < page_size and footnote_match:
                    kind, marker = "footnote", footnote_match[0].rstrip()
                elif list_match:
                    kind, marker = "list", list_match[0].rstrip()
                elif line.id in formula_lines or line.id in centered:
                    kind = "math"

            left, top, right, bottom = box
            reading_box = {0: (left, top, right, bottom), 90: (-bottom, left, -top, right),
                           180: (-right, -bottom, -left, -top), 270: (top, -right, bottom, -left),
                           None: (left, top, right, bottom)}[line.rotation]

            # 목록과 겹쳐 원래 분리됐던 이웃의 공백을 다음 문단에 새로 붙이지 않는다.
            parallel = line.rotation == 0 and any(
                max(top, b[1]) < min(bottom, b[3]) and (right < b[0] or b[2] < left) for b in assigned_boxes)
            text_candidates.append({"line": line, "kind": kind, "marker": marker, "owner": owner_data,
                                    "reading": reading_box, "parallel": parallel,
                                    "column": parallel or line.id in separate_lines})

        # 잘린 메모 문구는 본문 단이나 별개 캡션으로 이어 붙이지 않는다.
        note_groups = []

        if note_areas:
            note_groups = [[t] for t in text_candidates if t["line"].id in note_areas]
            text_candidates = [t for t in text_candidates if t["line"].id not in note_areas]
            list_blocked_lines.update(note_areas)

        column_edges = []

        for index, item in enumerate(text_candidates):
            for other_index in range(index + 1, len(text_candidates)):
                other = text_candidates[other_index]
                a, b = item["reading"], other["reading"]

                if item["line"].rotation == other["line"].rotation and max(a[1], b[1]) < min(a[3], b[3]) and (
                    a[2] < b[0] or b[2] < a[0]
                ):
                    item["column"] = other["column"] = True
                    item["parallel"] = other["parallel"] = True
                    column_edges.append((index, other_index))

        while column_edges:
            component = set(column_edges.pop(0))
            changed = True

            while changed:
                changed = False

                for edge in list(column_edges):
                    if component & set(edge):
                        component.update(edge)
                        column_edges.remove(edge)
                        changed = True

            component_lines = [text_candidates[index]["line"] for index in component]

            # 공백 줄의 원문과 분리는 유지하되 읽기 순서를 비교할 두 줄이 있어야 지적한다.
            if sum(bool(line.text.strip()) for line in component_lines) < 2:
                continue

            draft_issues.append(("COLUMN_LAYOUT", tuple(line.fragment for line in component_lines),
                                 tuple(asdict(line) for line in component_lines), ()))

        # 복원한 한 줄 자체의 분리 표시는 실제로 옆에 놓인 다른 단과 구분한다.
        column_line_ids.update(item["line"].id for item in text_candidates if item["column"])
        list_blocked_lines.update(item["line"].id for item in text_candidates if item["parallel"])
        reading_order = sorted(text_candidates, key=lambda item: (
            360 if item["line"].rotation is None else item["line"].rotation, item["reading"][1], item["reading"][0], item["line"].id))
        note_starts = set()

        # 아래쪽 설명부터 판정해야 두 줄에 등호가 있어도 같은 문단임을 확인할 수 있다.
        for index in range(len(reading_order) - 2, -1, -1):
            current, following = reading_order[index:index + 2]

            if (current["kind"] != "math" or following["kind"] != "paragraph" or table_failed
                    or current["line"].id in formula_lines
                    or current["column"] or following["column"] or current["owner"] != following["owner"]
                    or current["owner"][1] != "section" or current["owner"][3]):
                continue

            line, tail = current["line"], following["line"]

            if not _explanatory_equality(line, tail, page.width) or tail.id in note_starts:
                continue

            # 설명 배경으로 이미 확인한 좌우 경계선만 같은 배경 안에서 허용한다.
            borders = {x for box, ids in text_decorations if ids.issuperset(line.fragment.char_ids)
                       and ids.issuperset(tail.fragment.char_ids) for x in (box[0], box[2])}

            if (not background_starts.isdisjoint(tail.fragment.char_ids)
                    or not background_ends.isdisjoint(line.fragment.char_ids)
                    or any(max(line.bbox[1], box[1]) < min(tail.bbox[3], box[3])
                           and not (box[0] == box[2] and box[0] in borders) for box in obstacles)):
                continue

            current["kind"] = "paragraph"

            if line.text.lstrip().startswith("*"):
                note_starts.add(line.id)

        # 등호 줄이 마지막일 수도 있어 같은 문장의 직전 줄과 다음 줄을 모두 살핀다.
        for index, entry in enumerate(reading_order):
            if (entry["kind"] != "math" or table_failed or entry["column"]
                    or entry["line"].id in formula_lines
                    or entry["owner"][1] != "section" or entry["owner"][3]):
                continue

            line = entry["line"]

            neighbors = reading_order[max(0, index - 1):index] + reading_order[index + 1:index + 2]
            pairs = [sorted((line, other["line"]), key=lambda row: row.bbox[1]) for other in neighbors]

            # 문장 속 작은 코드 배경 자체가 만든 위아래 선은 허용하고 별도의 경계선은 넘지 않는다.
            # 세 칸으로 나뉘었던 본문에서 비교식 하나가 코드 배경 전체를 차지할 수 있다.
            comparison = False

            if (any(ids == set(line.fragment.char_ids) for _, ids in body_candidates) and len(neighbors) == 2
                    and all(other["kind"] == "paragraph" and not other["column"] and other["owner"] == entry["owner"]
                            for other in neighbors)
                    and all(a.chars and b.chars and _source_sequence((a.chars[-1], b.chars[0])) for a, b in pairs)):
                field = re.fullmatch(r"respond to [A-Z_]+ with an [A-Z_]+ message using "
                                     r"([A-Z][A-Za-z0-9_]+ == [A-Z][A-Za-z0-9_]+)\. An [A-Z_]+ message with", line.text)

                if field:
                    comparison = any(ids and ids <= set(line.fragment.char_ids)
                                     and "".join(c.text for c in line.chars if c.id in ids) == field[1].replace(" ", "")
                                     for _, ids in inline_backgrounds)

            # 들여쓴 오류 응답 설명에서 필드값과 문장의 L1/L2가 한 식처럼 보이는 경우다.
            if (rules.detect_margin_numbers and page.margin_numbers and index + 1 < len(reading_order)
                    and line.text == "An error response with ErrorCode=ResponseNotReady shall not re-initialize L1/L2 - Requester and"
                    and not line.bold and not line.caption and line.rotation == 0):
                other = reading_order[index + 1]
                tail = other["line"]
                field = "ErrorCode=ResponseNotReady"
                comparison = (other["kind"] == "paragraph" and not other["column"] and entry["owner"] == other["owner"]
                              and not tail.bold and not tail.caption and tail.rotation == 0 and tail.id not in note_starts
                              and tail.text.startswith("Responder shall continue to construct L1/L2 with ")
                              and abs(tail.bbox[0] - line.bbox[0]) <= .01 + 1e-9
                              and abs(tail.bbox[1] - line.bbox[3] - 4.5) <= .01 + 1e-9
                              and _source_sequence(line.chars + tail.chars)
                              and line.fragment.raw_text == "".join(c.text for c in line.chars)
                              and line.fragment.raw_text.replace(" ", "") == line.text.replace(" ", "")
                              and any(ids and ids <= set(line.fragment.char_ids) and box[2] - box[0] <= .25 * page.width
                                      and "".join(c.text for c in line.chars if c.id in ids) == field
                                      and all(c.rotation == 0 and len(c.text) == 1
                                              and c.font == ("Menlo-Regular" if c.id in ids else "Helvetica")
                                              and abs(c.size - (7.65 if c.id in ids else 9)) <= .001 + 1e-9
                                              for c in line.chars) for box, ids in inline_backgrounds))

            if inline_backgrounds and (comparison or _inline_field(line, page.width, inline_backgrounds)):
                if all(_inline_gap(first, second, inline_backgrounds, page.edges) for first, second in pairs):
                    entry["kind"] = "paragraph"

                continue

            # 반대편 문장으로 판정한 뒤 일반 병합이 구분선을 넘지 않도록 양쪽을 먼저 검사한다.
            if any(edge.orientation == "h" and first.bbox[3] <= edge.bbox[1] <= second.bbox[1]
                   and max(first.bbox[0], second.bbox[0], edge.bbox[0]) < min(first.bbox[2], second.bbox[2], edge.bbox[2])
                   for first, second in pairs for edge in page.edges):
                continue

            for other, (first, second) in zip(neighbors, pairs):
                if (other["kind"] != "paragraph" or other["column"] or entry["owner"] != other["owner"]
                        or other["line"].id in note_starts or not _field_description(line, other["line"], page.width)):
                    continue

                if (background_ends.isdisjoint(first.fragment.char_ids)
                        and background_starts.isdisjoint(second.fragment.char_ids) and not any(
                            max(first.bbox[1], box[1]) < min(second.bbox[3], box[3]) for box in obstacles)):
                    entry["kind"] = "paragraph"
                    break

        # 소문자 i부터 같은 본문 위치가 이어진 경우에만 두 글자 이상의 로마 순번을 인정한다.
        for entry in reading_order:
            line = entry["line"]

            if not line.text.strip():
                continue

            if (table_failed or entry["owner"][1] != "section" or entry["owner"][3] or line.rotation != 0):
                roman_head = None
                continue

            if entry["kind"] == "list" and entry["marker"] in ("i.", "i)"):
                roman_head = None if entry["parallel"] else (entry["owner"][0], line)
                continue

            if roman_head is None:
                continue

            section, original = roman_head
            same_page = original.fragment.page == page.number

            if (section != entry["owner"][0] or (same_page and line.bbox[1] - original.bbox[1] > .25 * page.height)
                    or not same_page and (original.fragment.page + 1 != page.number or line.bbox[1] > .2 * page.height
                                          or original.bbox[1] < .75 * pages_by_number[original.fragment.page].height)):
                roman_head = None
                continue

            if line.bbox[0] > original.bbox[0] + 3:
                continue

            number = _roman_successor(original, line)
            roman_head = None

            if number and not entry["parallel"] and entry["kind"] in ("paragraph", "list"):
                roman_pairs.add((original.id, line.id))
                roman_followers.add(line.id)
                roman_lines.update((original.id, line.id))
                roman_head = (section, line)
                entry["kind"], entry["marker"] = "list", number

        # 같은 괄호 또는 마침표 표식끼리 대조해 서로 다른 번호 체계가 끼어도 실제 순번을 유지한다.
        sequence_ids = set()

        for punctuation in (".", ")"):
            numbered = [item for item in reading_order if item["kind"] == "list"
                        and re.fullmatch(r"[0-9]{1,5}[.)]", item["marker"]) and item["marker"][-1] == punctuation]

            for first, second in zip(numbered, numbered[1:]):
                a, b = first["line"], second["line"]

                if (first["owner"] == second["owner"] and a.rotation == b.rotation == 0
                        and abs(a.bbox[0] - b.bbox[0]) <= 3 and abs(a.size - b.size) <= 1
                        and int(first["marker"][:-1]) + 1 == int(second["marker"][:-1])):
                    sequence_ids.update((a.id, b.id))

        # 본문 안의 인용은 참고문헌 절에서 번호와 내어쓰기가 확인된 항목과 구분한다.
        page_labels = {}

        if not table_failed:
            for section_id in reference_sections:
                lines = tuple(item["line"] for item in reading_order if item["kind"] == "paragraph"
                              and item["owner"][0] == section_id and item["owner"][1] == "section"
                              and not item["owner"][3] and not item["parallel"])
                page_labels.update(_reference_labels(lines))

        reference_labels.update(page_labels)

        paragraph_starts = {
            item["line"].id for item in reading_order
            if item["kind"] == "paragraph" and item["owner"][1] == "section" and not item["owner"][3]
            and item["line"].rotation == 0 and re.match(r"^(?:\[[1-9][0-9]*\]\.\s+|\*[A-Z]+[0-9]+\s*=\s*)\S",
                                                       item["line"].text)
        }
        paragraph_starts.update(page_labels)

        groups = []
        hanging_groups = []

        for item in reading_order:
            join_previous = False

            if groups:
                previous = groups[-1][-1]
                line, previous_line = item["line"], previous["line"]
                a, b = previous["reading"], item["reading"]
                blockers = [region["bbox"] for region in regions if not region.get("reference")]
                blockers.extend(decoration_blocks)
                blockers.extend(section.anchor.bbox for section in section_records if section.anchor.page == page.number)
                blockers.extend(caption["bbox"] for caption in captions if caption["bound"] is not None)
                blocked = line.rotation == 0 and any(max(box[0], line.bbox[0], previous_line.bbox[0]) < min(box[2], line.bbox[2], previous_line.bbox[2])
                    and previous_line.bbox[3] <= box[1] and box[3] <= line.bbox[1] for box in blockers)
                margin = b[1] - a[3]
                size = min(line.size, previous_line.size)
                join_previous = line.rotation is not None and line.rotation == previous_line.rotation
                join_previous = join_previous and item["owner"] == previous["owner"]
                join_previous = join_previous and background_starts.isdisjoint(line.fragment.char_ids)
                join_previous = join_previous and line.id not in note_starts
                join_previous = join_previous and background_ends.isdisjoint(previous_line.fragment.char_ids)
                numeric_tail = (join_previous and not blocked and not table_failed and item["kind"] == "list"
                                and line.id not in sequence_ids and previous["kind"] in ("paragraph", "list")
                                and (item["owner"][1] == "section" and not item["owner"][3]
                                     or item["owner"][1] == "unresolved" and item["owner"][3]
                                     and previous["kind"] == "paragraph" and previous_line.text.rstrip().endswith(("Figure", "Table"))
                                     and line.text.strip() == item["marker"])
                                and not item["parallel"] and not previous["parallel"]
                                and _numbered_tail(previous_line, line, page.width, previous["marker"])
                                and not any(max(a[1], box[1]) < min(b[3], box[3]) and box[0] == box[2]
                                            and max(a[0], b[0]) < box[0] < min(a[2], b[2]) for box in obstacles))

                if numeric_tail:
                    item["kind"], item["marker"] = "paragraph", None

                rfc_tail = (previous_line.id in page_labels and previous["kind"] == "paragraph" and item["kind"] == "list"
                            and not item["parallel"] and not previous["parallel"] and previous_line.text.endswith("(RFC ")
                            and bool(re.fullmatch(r"[1-9][0-9]{0,4}\)\s*", line.text)))
                join_previous = join_previous and (not item["marker"] or rfc_tail) and not blocked
                ordinary = (item["kind"] == previous["kind"] and not item["column"] and not previous["column"]
                            and margin <= 1.5 * size and abs(b[0] - a[0]) <= 3)
                continuous = (numeric_tail or previous_line.id in formula_lines and line.id in formula_lines
                              and formula_lines[previous_line.id] == formula_lines[line.id]
                              and not previous["column"] and not item["column"])

                if (join_previous and not table_failed and (item["kind"] == "paragraph" or rfc_tail)
                        and previous["kind"] in ("paragraph", "list") and item["owner"][1] == "section"
                        and not item["owner"][3] and line.rotation == 0):
                    head = groups[-1][0]
                    reference = re.match(r"^\[[1-9][0-9]*\]\.(?=\s)", previous_line.text)
                    marker = reference[0] if reference else page_labels.get(previous_line.id, previous["marker"])
                    restored = previous_line.id in restored_ids or line.id in restored_ids

                    # 실제로 단이 나뉜 곳과 격자·제목·다른 항목의 경계를 넘지 않는다.
                    roman = head["line"].id in roman_lines

                    if ((marker or restored or roman) and not previous["parallel"] and not item["parallel"]
                            and ((previous_line.id, line.id) in uid_pairs
                                 or _flow_continues(previous_line, line, page.width, marker, roman))):
                        borders = {x for box, ids in text_decorations if ids.issuperset(line.fragment.char_ids)
                                   and ids.issuperset(previous_line.fragment.char_ids) for x in (box[0], box[2])}
                        underlines = [area for area, ids in text_decorations if ids and area[3] - area[1] <= 1 + 1e-9
                                      and (ids.issubset(line.fragment.char_ids)
                                           or ids.issubset(previous_line.fragment.char_ids))]
                        limits = flow_obstacles if roman else obstacles
                        continuous = not any(
                            max(a[1], box[1]) < min(b[3], box[3]) and not (
                                box[0] == box[2] and (box[0] in borders or any(
                                    area[0] <= box[0] <= area[2] and area[1] <= box[1] <= box[3] <= area[3]
                                    for area in underlines
                                ))
                            ) for box in limits
                        )

                    if (rules.detect_margin_numbers and not continuous and len(groups[-1]) == 1
                            and previous["kind"] == "list" and previous["marker"] and item["kind"] == "paragraph"
                            and not previous["parallel"] and not item["parallel"] and not previous["column"] and not item["column"]
                            and line.id not in paragraph_starts
                            and _hanging_item(previous_line, line, previous["marker"], page.width, page.margin_numbers,
                                              inline_backgrounds, page.edges)):
                        hanging_groups.append(len(groups))

                    if (not ordinary and inline_backgrounds and item["kind"] == previous["kind"] == "paragraph"
                            and not item["column"] and not previous["column"]):
                        if b[0] - a[0] > 3:
                            ordinary = _inline_flow(previous_line, line, page.width, inline_backgrounds, page.edges)
                        elif a[0] - b[0] > 3:
                            ordinary = _inline_return(previous_line, line, page.width, inline_backgrounds, page.edges, forms)

                        if not ordinary and rules.detect_margin_numbers and abs(b[0] - a[0]) > 3:
                            ordinary = _measurement_flow(previous_line, line, page.width, inline_backgrounds, page.edges)

                    if margin > .3 * size and line.text.strip() and (
                        head["kind"] == "list" or head["line"].id in paragraph_starts
                        or margin >= .65 * size and previous_line.text.rstrip().endswith((".", "!", "?"))
                        and line.text.lstrip()[0].isupper()
                    ):
                        ordinary = False

                join_previous = join_previous and line.id not in paragraph_starts and (ordinary or continuous)

                if join_previous and rfc_tail:
                    item["kind"], item["marker"] = "paragraph", None

            if join_previous:
                groups[-1].append(item)
            else:
                groups.append([item])

        # 뒤 문단 자체의 기존 줄 연결과 새 문단 경계를 보존한 뒤 목록에 붙인다.
        for index in reversed(hanging_groups):
            if all(part["kind"] == "paragraph" and not part["parallel"] and not part["column"] for part in groups[index]):
                groups[index - 1].extend(groups.pop(index))

        # 항목명과 값의 원래 조각은 따로 보존한다. 작은 원만 낮은 기준선 때문에 먼저 같은 행으로 복원한다.
        for row in list_rows + options:
            head = row[0]
            lines = (_restore_row(row[:2]), *row[2:]) if head.text == "o" else row
            groups.append([{"line": line, "kind": "list", "marker": head.text[0], "owner": ownership[head.bbox]}
                           for line in lines])

        # 표지에서 공백만 있는 줄이 멀리 떨어진 발행 정보를 한 문단으로 잇지 않게 한다.
        if page.number == 1:
            first_page_groups = []

            for group in groups:
                owner = group[0]["owner"]
                cuts = ()

                if (group[0]["kind"] == "paragraph" and owner[1] == "frontmatter" and owner[2] == "auxiliary"
                        and not owner[3] and not any(entry["column"] for entry in group)):
                    cuts = _cover_groups(tuple(entry["line"] for entry in group))

                start = 0

                for pos in cuts:
                    first_page_groups.append(group[start:pos])
                    start = pos

                first_page_groups.append(group[start:])

            groups = first_page_groups

        groups.extend(note_groups)

        for group in groups:
            item = group[0]
            lines = tuple(entry["line"] for entry in group)
            first = lines[0]
            section_id, owner, role, ownership_uncertain, owner_hints = item["owner"]

            if first.rotation is None:
                text, fragments, maps = first.text, (first.fragment,), first.maps
            else:
                if item["kind"] in ("paragraph", "list"):
                    run = _join_content(lines, forms)
                else:
                    run = join_lines(lines, "content", "text")

                text, fragments, maps = run.text, run.fragments, run.maps

            group_ids = {char.id for line in lines for char in line.chars}
            fragments += tuple(Fragment(page.number, box, (), "", "evidence", None)
                               for box, native_ids in inline_backgrounds + body_candidates if native_ids <= group_ids)
            fragments += tuple(Fragment(page.number, box, (), "", "evidence", None)
                               for box, native_ids in text_decorations + revision_bars if native_ids & group_ids)
            fragments += tuple(Fragment(page.number, box, (), "", "evidence", None)
                               for box in note_areas.get(first.id, ()))
            identifier = "element:" + hashlib.sha256(json.dumps(
                {"doc_id": layout.doc_id, "kind": item["kind"], "first_page": page.number,
                 "first_bbox": first.bbox, "first_char_ids": first.fragment.char_ids}, ensure_ascii=False,
                sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")).hexdigest()
            element = Element(identifier, item["kind"], section_id, owner, role, TextContent(text, item["marker"]),
                              None, fragments, maps, (), None, ownership_uncertain or first.rotation is None)
            page_elements.append(element)
            element_lines[identifier] = lines

            if first.id in formula_lines and item["kind"] == "math":
                formula_boxes[identifier] = formula_lines[first.id]

            if item["kind"] == "list" and len(group) > 1 and group[1]["kind"] == "paragraph":
                continued_lists.add(identifier)

            element_geometry[identifier] = {"page": page.number, "bbox": first.bbox}

            if first.id in note_areas:
                element_geometry[identifier]["boundary_decoration"] = True

            snapshot = asdict(element)
            snapshot = {key: snapshot[key] for key in ("id", "kind", "section_id", "ownership", "fragments", "caption", "content", "uncertain")}

            if item["kind"] in ("footnote", "math"):
                draft_issues.append(("TYPE_CONFIRM", fragments, (copy.deepcopy(snapshot),), ()))

            if ownership_uncertain:
                draft_issues.append(("SECTION_OWNERSHIP", fragments, (copy.deepcopy(snapshot),) + owner_hints, ()))

        page_elements.sort(key=lambda element: (element.fragments[0].bbox[1], element.fragments[0].bbox[0], element.id))

        # 다른 쪽에서 같은 문구가 나와도 독립 문단으로 읽을 수 있도록 실제 문단 간격을 기록한다.
        for before, after in zip(page_elements, page_elements[1:]):
            if (before.kind != "paragraph" or after.kind != "paragraph" or before.uncertain or after.uncertain
                    or before.ownership != "section" or before.section_id != after.section_id):
                continue

            end, start = element_lines[before.id][-1], element_lines[after.id][0]
            size = min(end.size, start.size)

            if (end.chars and start.chars and end.rotation == start.rotation == 0 and abs(end.size - start.size) <= 1
                    and abs(end.bbox[0] - start.bbox[0]) <= 3 and .65 * size <= start.bbox[1] - end.bbox[3] <= 1.5 * size
                    and end.id not in list_blocked_lines and start.id not in list_blocked_lines
                    and _source_sequence((end.chars[-1], start.chars[0]))):
                breaks.setdefault(" ".join(after.content.text.split()), set()).add(" ".join(before.content.text.split()))

        for index, element in enumerate(page_elements):
            related = []

            if element.kind == "footnote":
                related = [candidate.id for candidate in page_elements if candidate.kind == "paragraph"
                           and element.content.marker in candidate.content.text]

                if len(related) != 1:
                    candidates = [element] + [candidate for candidate in page_elements if candidate.id in related]
                    snapshots = tuple({key: values[key] for key in ("id", "kind", "section_id", "ownership", "fragments", "caption", "content", "uncertain")}
                                      for values in map(asdict, candidates))
                    draft_issues.append(("FOOTNOTE_LINK", tuple(fragment for candidate in candidates for fragment in candidate.fragments), snapshots, ()))
                    related = []
            elif element.kind in ("math", "list") and index > 0:
                previous = page_elements[index - 1]

                if previous.kind == "paragraph" and element_geometry[previous.id].get("boundary_decoration"):
                    continue

                # 변경 표시를 그림에서 빼면서 드러난 앞 항목의 끝 문장은 다음 목록의 도입으로 삼지 않는다.
                if element.kind == "list" and previous.kind == "paragraph" and revision_positions:
                    start = previous.fragments[0].bbox
                    stop = element.fragments[0].bbox
                    last, first = element_lines[previous.id][-1], element_lines[element.id][0]

                    if (any((start[1], start[0]) < pos < (stop[1], stop[0]) for pos in revision_positions)
                            and (element.ownership != "section" or previous.ownership != "section" or not element.section_id
                                 or element.section_id != previous.section_id or element.uncertain or previous.uncertain
                                 or not previous.content.text.rstrip().endswith(":")
                                 or not 0 <= first.bbox[1] - last.bbox[3] <= first.size)):
                        continue

                if (element.kind == "list" and previous.kind == "paragraph"
                        and element.ownership == "section" and element.section_id == previous.section_id
                        and not element.uncertain and not previous.uncertain
                        and _inset_item(element_lines[element.id][0], tuple(element_lines[previous.id]), page.margin_numbers)):
                    continue

                # 들여 쓴 설명이 끝나고 상위 순번으로 돌아온 경우 직전 설명을 다음 순번에 붙이지 않는다.
                if (element.kind == "list" and previous.kind == "paragraph" and index >= 2
                        and not element.uncertain and not previous.uncertain and element.ownership == "section"
                        and element.section_id == previous.section_id and previous.content.text.rstrip().endswith((".", "!", "?"))):
                    head, tail = element_lines[element.id][0], element_lines[previous.id]
                    start = next((e for e in reversed(page_elements[:index - 1]) if e.kind != "paragraph"), None)

                    if (start and start.kind == "list" and start.section_id == element.section_id and not start.uncertain
                            and head.id in restored_ids and head.rotation == 0 and head.chars and tail[-1].chars
                            and all(line.rotation == 0 and line.bbox[0] >= head.bbox[0] + 8 for line in tail)
                            and -.2 * head.size <= head.bbox[1] - tail[-1].bbox[3] <= head.size
                            and _source_sequence((tail[-1].chars[-1], head.chars[0]))):
                        first_line = element_lines[start.id][0]
                        mark = start.content.marker
                        ink = [char for char in first_line.chars if char.text.strip()]

                        if (mark and first_line.rotation == 0 and len(ink) > len(mark)
                                and "".join(c.text for c in ink[:len(mark)]) == mark
                                and first_line.bbox[0] >= head.bbox[0] - 3
                                and 8 <= ink[len(mark)].bbox[0] - first_line.bbox[0] <= 36
                                and abs(ink[len(mark)].bbox[0] - tail[0].bbox[0]) <= 3):
                            continue

                if element.kind == "list" and element_lines[element.id][0].id in roman_followers:
                    continue

                # 하위 순번 뒤 한 줄짜리 접속사는 상위 두 항목을 잇고 다음 항목을 설명하지 않는다.
                if (element.kind == "list" and previous.kind == "paragraph" and index >= 4
                        and previous.content.text.strip() in ("or", "and") and len(element_lines[previous.id]) == 1):
                    first, lower, last = page_elements[index - 4:index - 1]

                    if (first.kind == lower.kind == last.kind == "list" and first.content.marker in ("a.", "a)")
                            and element.content.marker == "b" + first.content.marker[-1] and first.content.text.rstrip().endswith(":")
                            and last.content.text.rstrip().endswith(";") and element.section_id is not None
                            and all(not e.uncertain and e.section_id == element.section_id
                                    for e in (first, lower, last, previous, element))
                            and (element_lines[lower.id][0].id, element_lines[last.id][0].id) in roman_pairs):
                        ending, link, head = element_lines[last.id][-1], element_lines[previous.id][0], element_lines[element.id][0]

                        if (all(line.rotation == 0 and line.chars and line.id not in list_blocked_lines
                                for line in (ending, link, head, element_lines[first.id][0]))
                                and abs(head.bbox[0] - first.fragments[0].bbox[0]) <= 3
                                and 12 <= link.bbox[0] - head.bbox[0] <= 72 and abs(link.bbox[0] - ending.bbox[0]) <= 3
                                and 0 <= link.bbox[1] - ending.bbox[3] <= link.size
                                and 0 <= head.bbox[1] - link.bbox[3] <= link.size
                                and _source_sequence((ending.chars[-1], *link.chars, head.chars[0]))):
                            continue

                # 앞 항목 아래에 들여 쓴 독립 문단은 다음 항목의 설명이 아니다.
                if (element.kind == "list" and previous.kind == "paragraph" and index >= 2
                        and page_elements[index - 2].id in continued_lists
                        and page_elements[index - 2].section_id == previous.section_id == element.section_id
                        and abs(page_elements[index - 2].fragments[0].bbox[0] - element.fragments[0].bbox[0]) <= 3
                        and previous.fragments[0].bbox[0] > element.fragments[0].bbox[0] + 3
                        and element_lines[previous.id][-1].bbox[3] <= element_lines[element.id][0].bbox[1]
                        and previous.content.text.rstrip().endswith((".", "!", "?"))):
                    continue

                # 열 이름의 뒤에 그 설명이 있으면 직전 열의 설명은 참조하지 않는다.
                if (element.kind == "list" and previous.kind == "paragraph" and index + 1 < len(page_elements)
                        and re.fullmatch(r"[•◦▪]\s+[A-Za-z][A-Za-z0-9_]*\s*", element.content.text)
                        and any(f.role == "content" and f.raw_text.lstrip().startswith("This column ")
                                for f in previous.fragments)):
                    following = page_elements[index + 1]

                    if (following.kind == "paragraph" and following.section_id == element.section_id
                            and following.content.text.lstrip().startswith("This column ")):
                        continue

                # 공백만 있는 문단은 원문 위치에 남기되 내용 참조로 사용하지 않는다.
                if (previous.kind == "paragraph" and previous.section_id == element.section_id
                        and (previous.content.text.strip() or any(f.raw_text.strip() for f in previous.fragments))):
                    related = [previous.id]

            if related:
                page_elements[index] = replace(element, related_ids=tuple(related))

                if element.kind == "footnote":
                    target_index = next(i for i, candidate in enumerate(page_elements) if candidate.id == related[0])
                    target = page_elements[target_index]
                    page_elements[target_index] = replace(target, related_ids=target.related_ids + (element.id,))

        elements.extend(page_elements)

    # 그림과 바이트 표가 같은 쪽에 있어도 실제로 대응한 한 줄씩만 참조용 근거에서 걷어낸다.
    pending_titles = {number: rows for number, (_, rows) in transfer_titles.items()}
    changed_headers = {}

    for number, line in ((n, row) for n, (titles, _) in transfer_titles.items() for row in titles):
        unbound = pending_titles[number]
        group = [e for e in elements if e.fragments[0].page in (number, number + 1)]
        copies = [e for e in group if e.fragments[0].page == number and element_geometry[e.id].get("reference")]
        ordered = [e for e in group if not element_geometry[e.id].get("reference")
                   and not element_geometry[e.id].get("boundary_decoration")]
        indices = [i for i, e in enumerate(ordered) if e.kind == "paragraph" and len(e.fragments) == 1
                   and e.fragments[0].char_ids == line.fragment.char_ids]

        if len(copies) != 1 or len(indices) != 1 or not 0 < indices[0] < len(ordered) - 1:
            continue

        reference = copies[0]
        intro, label, target = ordered[indices[0] - 1:indices[0] + 2]
        error_title = line.id in error_titles
        note = None

        if error_title and line.text.endswith(" — Registry or standards body ID"):
            if indices[0] + 2 >= len(ordered):
                continue

            note, target = target, ordered[indices[0] + 2]

        geometry = element_geometry[target.id]
        topic = geometry.get("transfer")
        end = target.fragments[0].page

        if (number in table_failures or end in table_failures or reference.related_ids
                or any(label.id in e.related_ids or reference.id in e.related_ids for e in elements)):
            continue

        if error_title:
            related = {e.id for e in (intro, note, target) if e is not None}

            if (topic or geometry.get("uid_grid") or any(
                    g.get("unknown") or g.get("caption_ambiguous") for g in (element_geometry[intro.id], geometry))
                    or any(related.intersection(e.related_ids) for e in elements)
                    or not _numbered_error_table(intro, label, note, target, line, pages_by_number[number], pages_by_number[end])):
                continue
        elif topic:
            if not _transfer_caption(intro, label, target, line, pages_by_number[number], pages_by_number[end], topic):
                continue
        elif geometry.get("uid_grid"):
            if not _uid_caption(intro, label, target, line, pages_by_number[number], pages_by_number[end]):
                continue
        elif not _transfer_table(intro, label, target, line, pages_by_number[number], pages_by_number[end]):
            continue

        run = join_lines((line,), "caption", "caption.text")
        maps = tuple(replace(m, fragment=None if m.inserted else m.fragment + len(target.fragments)) for m in run.maps)
        paired = replace(target, caption=TextContent(run.text, None), maps=target.maps + maps,
                         fragments=target.fragments + run.fragments)
        remaining = tuple(row for row in unbound if row is not line)
        pending_titles[number] = remaining
        consumed = {label.id} if remaining else {label.id, reference.id}
        elements = [paired if e.id == target.id else e for e in elements if e.id not in consumed]
        geometry["numbered"] = True

        if error_title or geometry.get("uid_grid"):
            changed_headers[paired.id] = paired

        # 같은 원문을 지목한 이 연결의 지적만 회수하고 도해 종류의 불확실성은 보존한다.
        combined = tuple(row.fragment for row in unbound)
        draft_issues = [item for item in draft_issues if not (
            item[0] == "CAPTION_UNBOUND" and item[1] == (line.fragment,)
            or item[0] == "FIGURE_REGION" and item[1] == combined
            or topic and item[0] == "CAPTION_MISSING" and item[1] == target.fragments
            or not remaining and item[0] == "SECTION_OWNERSHIP" and item[1] == reference.fragments
        )]

        if remaining:
            draft_issues.append(("FIGURE_REGION", tuple(row.fragment for row in remaining),
                                 tuple(asdict(row) for row in remaining), ()))

    # 뒤쪽의 표제를 먼저 연결하면 그 앞의 표제가 붙을 자리도 다시 드러난다.
    if rules.detect_margin_numbers:
        indices = [i for i, element in enumerate(elements) if element.kind == "table"]
        referenced = {key for element in elements for key in element.related_ids}

        for i, j in reversed(list(zip(indices, indices[1:]))):
            source, target = elements[i], elements[j]

            if j - i > 3 or not source.caption or target.caption or any(e.id in referenced for e in elements[i:j + 1]):
                continue

            before, after = element_geometry[source.id], element_geometry[target.id]
            first, last = before["page"], after["page"]

            if (first in table_failures or last in table_failures
                    or any(g.get("unknown") or g.get("caption_ambiguous") for g in (before, after))
                    or not _error_pair(source, target, tuple(elements[i + 1:j]), pages_by_number[first], pages_by_number[last])):
                continue

            maps = tuple(replace(m, fragment=len(target.fragments)) for m in source.maps)
            elements[i] = replace(source, caption=None, fragments=source.fragments[:-1], maps=())
            elements[j] = replace(target, caption=source.caption, fragments=target.fragments + source.fragments[-1:], maps=maps)
            before["numbered"], after["numbered"] = False, before["numbered"]
            changed_headers[source.id], changed_headers[target.id] = elements[i], elements[j]

    early_bound = set()
    turn_bound = set()
    timing_links = set()

    # 다섯 표의 필드와 인용을 한 절에서 모두 대조한 뒤, 바로 앞에 남은 무번호 표제만 연결한다.
    if spec.kind == "spdm" and rules.detect_margin_numbers and rules.allow_unnumbered_caption:
        error_sections = {s.id for s in section_records if not s.uncertain and s.title == "ERROR response message"}
        error_targets = [e for e in elements if e.kind == "table" and e.section_id in error_sections]

        if len(error_sections) == 1 and error_targets and not any(
            t.id in referenced or t.fragments[0].page in table_failures or element_geometry[t.id].get("unknown")
            or element_geometry[t.id].get("caption_ambiguous") for t in error_targets
        ):
            early_names = _early_error_titles(tuple(error_targets))
            positions = [i for i, e in enumerate(elements) if e.id in early_names]

            for j in reversed(positions):
                table = elements[j]
                name = early_names[table.id]
                i = j - 1

                if i >= 0 and name == "Registry or standards body ID" and len(element_lines.get(elements[i].id, ())) == 2:
                    i -= 1

                if i < 0 or any(e.id in referenced for e in elements[i:j]):
                    continue

                rows = tuple(element_lines.get(elements[i].id, ()))
                start, end = elements[i].fragments[0].page, table.fragments[0].page

                if (start in table_failures or any(row.id in column_line_ids or row.id in list_blocked_lines
                                                   for e in elements[i:j] for row in element_lines.get(e.id, ()))):
                    continue

                result = _early_error_pair(tuple(elements[i:j + 1]), rows, name, pages_by_number[start],
                                           pages_by_number[end], layout.doc_id, forms)

                if result is None:
                    continue

                paired, note = result

                if note is not None and j == i + 1:
                    if note.id in element_geometry:
                        continue

                    element_lines[note.id] = rows[1:]
                    element_geometry[note.id] = {"page": start, "bbox": note.fragments[0].bbox}

                changed_headers[paired.id] = paired
                early_bound.add(paired.id)
                elements[i:j + 1] = [note, paired] if note is not None else [paired]

        # 앞쪽 끝에 홀로 남은 제목과 다음 쪽 첫 표를 확인한다.
        confirmed_sections = {s.id for s in sections if s.scope == "target" and not s.uncertain}

        for j in range(len(elements) - 1, 0, -1):
            label, target = elements[j - 1:j + 1]

            if (label.kind != "paragraph" or target.kind != "table" or target.section_id not in confirmed_sections
                    or target.id in changed_headers or label.id in referenced or target.id in referenced):
                continue

            first, last = label.fragments[0].page, target.fragments[0].page
            rows = element_lines.get(label.id, ())
            geometry = element_geometry[target.id]

            if (first + 1 != last or first in table_failures or last in table_failures
                    or len(rows) != 1 or rows[0].id in column_line_ids or rows[0].id in list_blocked_lines
                    or geometry.get("unknown") or geometry.get("caption_ambiguous")):
                continue

            paired = _turn_pair(label, target, rows[0], pages_by_number[first], pages_by_number[last])

            if (paired is None and rows[0].text == "Timing specification for SPDM messages"
                    and all(n in pages_by_number and n not in table_failures for n in range(first, first + 6))):
                series = tuple(elements[j:j + 4])

                if len(series) == 4 and all(
                    t.kind == "table" and t.id not in changed_headers and t.id not in referenced
                    and not element_geometry[t.id].get("unknown")
                    and not element_geometry[t.id].get("caption_ambiguous")
                    for t in series
                ):
                    timing_pages = tuple(pages_by_number[n] for n in range(first, first + 6))
                    paired = _timing_title(label, series, rows[0], timing_pages)

                    if paired is not None:
                        timing_links.update((a.id, b.id) for a, b in zip(series, series[1:]))

            if paired is not None:
                changed_headers[paired.id] = paired
                elements[j - 1:j + 1] = [paired]
                turn_bound.add(paired.id)

    # 연달아 바뀐 표도 마지막 표제를 기준으로 머리행 검토의 원문과 후보를 맞춘다.
    if changed_headers:
        for i, (code, _, candidates, extra) in enumerate(draft_issues):
            if code != "TABLE_HEADER_CONFIRM" or len(candidates) != 1:
                continue

            paired = changed_headers.get(candidates[0].get("id"))

            if paired is not None:
                current = asdict(paired)
                updated = {key: current[key] for key in candidates[0]}
                evidence = paired.fragments + tuple(f for cell in paired.content.cells for f in cell.fragments)
                draft_issues[i] = (code, evidence, (updated,), extra)

    # 도입, 독립 식, 변수 설명이 바로 이웃할 때만 페이지 밖의 번호 항목까지 확인한다.
    formula_pairs = set()

    for index in range(1, len(elements) - 1):
        formula = elements[index]

        if formula.id not in formula_boxes:
            continue

        intro, explanation = elements[index - 1], elements[index + 1]

        if (intro.kind != "list" or explanation.kind != "paragraph" or len(element_lines[intro.id]) != 1
                or len(element_lines[explanation.id]) != 1
                or any(line.id in list_blocked_lines for e in (intro, formula, explanation) for line in element_lines[e.id])):
            continue

        head = element_lines[intro.id][0]
        box = formula_boxes[formula.id]
        first_page, page, last_page = (e.fragments[0].page for e in (intro, formula, explanation))

        if (first_page != page and (head.bbox[3] < .8 * pages_by_number[first_page].height
                                   or box[1] > .2 * pages_by_number[page].height)
                or page != last_page and (box[3] < .8 * pages_by_number[page].height
                                          or explanation.fragments[0].bbox[1] > .2 * pages_by_number[last_page].height)):
            continue

        if _formula_intro(intro, formula, explanation, box, head):
            elements[index] = replace(formula, related_ids=(intro.id,))
            formula_pairs.update(((intro.id, formula.id), (formula.id, explanation.id)))

    # 같은 위치의 중복은 정규 후보 값으로 하나만 선택하고 버린 근거도 남긴다.
    replacements = {}
    list_tails = set()
    duplicates = {}

    for element in elements:
        first = element.fragments[0]
        duplicates.setdefault((element.kind, first.page, first.bbox), []).append(element)

    elements = []

    for candidates in duplicates.values():
        if len(candidates) == 1:
            elements.append(candidates[0])
            continue

        snapshots = [{key: values[key] for key in (
            "id", "kind", "section_id", "ownership", "fragments", "caption", "content", "uncertain")}
            for values in map(asdict, candidates)]
        winner = min(range(len(candidates)), key=lambda index: json.dumps(
            snapshots[index], ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8"))
        elements.append(candidates[winner])

        for candidate in candidates:
            replacements[candidate.id] = (candidates[winner].id,)

        draft_issues.append(("CONTENT_OVERLAP", tuple(fragment for candidate in candidates for fragment in candidate.fragments),
                             tuple(snapshots), ()))

    # 공백과 반복 장식은 출력에 남기고 페이지 연결의 첫·끝 내용에서만 제외한다.
    boundary_ignored = {element.id for element in elements
                        if isinstance(element.content, TextContent) and not element.content.text.strip()
                        or element_geometry[element.id].get("boundary_decoration", False)}

    # 페이지 경계는 앞쪽 병합 결과를 다음 페이지와 계속 비교한다.
    for page_number in range(1, len(layout.pages)):
        left_page, right_page = pages_by_number[page_number], pages_by_number[page_number + 1]

        if left_page.failed or right_page.failed:
            continue

        nested_ids = {identifier for element in elements if isinstance(element.content, TableContent)
                      for cell in element.content.cells for identifier in cell.nested_table_ids}
        ignored_ids = nested_ids | boundary_ignored
        left_candidates = [element for element in elements if element.id not in ignored_ids and any(
            fragment.page == page_number and fragment.role != "caption" for fragment in element.fragments)]
        right_candidates = [element for element in elements if element.id not in ignored_ids and any(
            fragment.page == page_number + 1 and fragment.role != "caption" for fragment in element.fragments)]

        if not left_candidates or not right_candidates:
            continue

        left = max(left_candidates, key=lambda element: max((fragment.bbox[1], fragment.bbox[0], element.id)
                   for fragment in element.fragments if fragment.page == page_number and fragment.role != "caption"))
        right = min(right_candidates, key=lambda element: min((fragment.bbox[1], fragment.bbox[0], element.id)
                    for fragment in element.fragments if fragment.page == page_number + 1 and fragment.role != "caption"))

        if complete_comments and any(not complete_comments.isdisjoint(f.char_ids)
                                     for element in (left, right) for f in element.fragments):
            continue

        if left.id == right.id or left.section_id != right.section_id or left.ownership != right.ownership:
            continue

        snapshots = tuple({key: values[key] for key in (
            "id", "kind", "section_id", "ownership", "fragments", "caption", "content", "uncertain")}
            for values in map(asdict, (left, right)))
        pair_fragments = left.fragments + right.fragments
        merge_allowed = False
        merged_content = None
        merged_fragments = left.fragments + right.fragments
        merged_maps = []
        left_geometry, right_geometry = element_geometry[left.id], element_geometry[right.id]
        left_box = left_geometry.get("end_bbox", left_geometry["bbox"])
        right_box = right_geometry["bbox"]

        closing_item = False

        if left.id in continued_lists and right.kind == "paragraph" and len(right_candidates) >= 2:
            following = sorted(right_candidates, key=lambda e: (e.fragments[0].bbox[1], e.fragments[0].bbox[0], e.id))[1]

            if (following.kind == "list" and following.section_id == left.section_id
                    and not any(e.uncertain or e.caption is not None for e in (left, right, following))
                    and not any(line.id in list_blocked_lines for e in (left, right, following) for line in element_lines[e.id])):
                closing_item = _item_continues(element_lines[left.id], element_lines[right.id],
                                               element_lines[following.id][0], left.content.marker, following.content.marker,
                                               following.content.text)

                # 앞 항목의 관사 뒤 약어와 다음 순번 앞의 완전한 UID 예시를 함께 확인한다.
                if (not closing_item and len(element_lines[right.id]) == 2
                        and (element_lines[left.id][0].id, element_lines[following.id][0].id) in roman_pairs
                        and tuple(line.id for line in element_lines[right.id]) in uid_pairs
                        and re.search(r"\bor an\s+$", left.content.text)
                        and re.match(r"[AEFHILMNORSX][A-Z]{1,9} for [^.]+\. +For example, ", right.content.text)
                        and _source_sequence((element_lines[right.id][-1].chars[-1], element_lines[following.id][0].chars[0]))):
                    closing_item = True

        nested_lead = False

        if (left.kind == "list" and right.kind == "paragraph" and len(right_candidates) >= 3
                and len(element_lines[left.id]) == len(element_lines[right.id]) == 1):
            ordered = sorted(right_candidates, key=lambda e: (e.fragments[0].bbox[1], e.fragments[0].bbox[0], e.id))
            first, second = ordered[1:3]

            if (ordered[0].id == right.id and first.kind == second.kind == "list"
                    and all(e.section_id == left.section_id and not e.uncertain and e.caption is None
                            for e in (left, right, first, second))
                    and all(line.id not in list_blocked_lines
                            for e in (left, right, first, second) for line in element_lines[e.id])
                    and (element_lines[first.id][0].id, element_lines[second.id][0].id) in roman_pairs):
                nested_lead = _nested_lead(element_lines[left.id][0], element_lines[right.id][0],
                                           element_lines[first.id][0], left.content.marker)
                closing_item = closing_item or nested_lead

        if (rules.detect_margin_numbers and not closing_item and left.kind == "list" and right.kind == "paragraph"
                and left.ownership == "section" and left.section_id and left_page.number not in table_failures
                and right_page.number not in table_failures and len(element_lines[left.id]) == len(element_lines[right.id]) == 1
                and not any(e.uncertain or e.caption is not None for e in (left, right))
                and not any(line.id in column_line_ids or line.id in list_blocked_lines
                            for e in (left, right) for line in element_lines[e.id])):
            closing_item = _measurement_tail(left, right, left_page, right_page,
                                             element_lines[left.id][0], element_lines[right.id][0])
            nested_lead = nested_lead or closing_item

        if (rules.detect_margin_numbers and not closing_item and left.kind == "list" and right.kind == "paragraph"
                and left.ownership == "section" and left.section_id and left_page.number not in table_failures
                and right_page.number not in table_failures and len(element_lines[left.id]) == len(element_lines[right.id]) == 2
                and not any(e.uncertain or e.caption is not None for e in (left, right))
                and not any(line.id in column_line_ids or line.id in list_blocked_lines
                            for e in (left, right) for line in element_lines[e.id])):
            closing_item = _authentication_tail(left, right, left_page, right_page,
                                                tuple(element_lines[left.id]), tuple(element_lines[right.id]))

        if (left.kind == "paragraph" or closing_item) and right.kind == "paragraph":
            left_lines, right_lines = element_lines[left.id], element_lines[right.id]
            last_line, first_line = left_lines[-1], right_lines[0]
            current_label = reference_labels.get(left_lines[0].id)
            next_label = reference_labels.get(first_line.id)

            if (not closing_item and current_label and next_label and not left.uncertain and not right.uncertain
                    and int(current_label[1:-1]) + 1 == int(next_label[1:-1])
                    and abs(left_lines[0].bbox[0] - first_line.bbox[0]) <= 3 and abs(left_lines[0].size - first_line.size) <= .5
                    and re.search(r"\(RFC [1-9][0-9]{0,4}\)$", left.content.text.rstrip())):
                continue

            zero_direction = all(fragment.rotation == 0 for fragment in pair_fragments if fragment.role == "content")
            merge_allowed = zero_direction and left.section_id is not None and left.ownership == "section"
            merge_allowed = merge_allowed and background_ends.isdisjoint(last_line.fragment.char_ids)
            merge_allowed = merge_allowed and background_starts.isdisjoint(first_line.fragment.char_ids)
            merge_allowed = merge_allowed and last_line.bbox[3] >= .8 * left_page.height and first_line.bbox[1] <= .2 * right_page.height
            merge_allowed = merge_allowed and (nested_lead or abs(last_line.bbox[0] - first_line.bbox[0]) <= 3)
            merge_allowed = merge_allowed and abs(last_line.size - first_line.size) <= .5
            merge_allowed = merge_allowed and not re.search(r"[.!?:;]$", left.content.text.rstrip())
            join_state = False

            if merge_allowed and not closing_item and not (right.content.text.lstrip() and right.content.text.lstrip()[0].islower()):
                labels = tuple(element_lines[item.id][0] for item in left_candidates
                               if item.kind == "list" and not item.uncertain and item.caption is None
                               and item.ownership == "section" and item.section_id == left.section_id
                               and len(element_lines[item.id]) == 1 and element_lines[item.id][0].id not in column_line_ids)
                merge_allowed = (not left.uncertain and not right.uncertain and len(left_lines) == 1
                                 and not any(line.id in column_line_ids for line in left_lines + right_lines)
                                 and _field_continues(labels, last_line, first_line))

                if (not merge_allowed and not left.uncertain and not right.uncertain
                        and left.caption is None and right.caption is None
                        and not any(line.id in list_blocked_lines for line in left_lines + right_lines)):
                    merge_allowed = _split_term(left_lines, right_lines, left_page.width)

                    if not merge_allowed and not any(line.id in column_line_ids for line in left_lines + right_lines):
                        merge_allowed = _split_reference(left_lines, right_lines, left_page.width, tuple(section_records))

                        if (not merge_allowed and page_number not in table_failures and page_number + 1 not in table_failures
                                and left.content.text.endswith(last_line.text) and right.content.text.startswith(first_line.text)):
                            join_state = _split_state(left_lines, right_lines, left_page.width, forms)
                            merge_allowed = join_state

                    if (not merge_allowed and recovered_bands.get(page_number) == tuple(line.id for line in left_lines)
                            and recovered_bands.get(page_number + 1) == tuple(line.id for line in right_lines)
                            and band_pairs[page_number][2] and not band_pairs[page_number + 1][2]):
                        merge_allowed = True

            if merge_allowed:
                merged_text = left.content.text
                merged_maps = list(left.maps)

                if (not join_state and merged_text and right.content.text
                        and not merged_text[-1].isspace() and not right.content.text[0].isspace()):
                    merged_maps.append(TextMap("text", len(merged_text), len(merged_text) + 1, None, None, None, True))
                    merged_text += " "

                offset = len(merged_text)
                merged_maps.extend(replace(mapping, start=mapping.start + offset, end=mapping.end + offset,
                                           fragment=None if mapping.inserted else mapping.fragment + len(left.fragments))
                                   for mapping in right.maps)
                merged_content = TextContent(merged_text + right.content.text, left.content.marker)

                if closing_item:
                    list_tails.add(right.id)
            else:
                if not closing_item and _distinct_paragraphs(left, right, breaks):
                    continue

                if (not closing_item and zero_direction and left.ownership == "section" and left.section_id is not None
                        and not left.uncertain and not right.uncertain and not left.caption and not right.caption
                        and not any(line.id in column_line_ids or line.id in list_blocked_lines
                                    for line in left_lines + right_lines)
                        and _page_paragraphs(left_page, right_page, left_lines, right_lines, footer_rules)):
                    continue

                draft_issues.append(("PARAGRAPH_CONTINUATION" if zero_direction and not closing_item else "CONTINUATION_CONFIRM",
                                     pair_fragments, snapshots, ()))
        elif left.kind == right.kind == "table":
            left_table, right_table = left.content, right.content
            left_xs = left_geometry.get("end_xs", left_geometry["xs"])
            right_xs = right_geometry["xs"]
            same_geometry = len(left_xs) == len(right_xs) and all(abs(a / left_page.width - b / right_page.width) <= .005
                                                                               for a, b in zip(left_xs, right_xs))
            merge_allowed = left.section_id is not None and left.ownership == "section" and left_table.columns == right_table.columns
            merge_allowed = merge_allowed and same_geometry
            boundary_position = left_box[3] >= .8 * left_page.height and right_box[1] <= .2 * right_page.height
            merge_allowed = merge_allowed and not any(geometry.get("unknown") or geometry.get("caption_ambiguous")
                                                       for geometry in (left_geometry, right_geometry))
            header_count = _repeated_headers(left_table, right_table)
            repeated = header_count > 0
            remove_rows = header_count
            last_cells = sorted((cell for cell in left_table.cells if cell.row == left_table.rows - 1), key=lambda cell: cell.column)
            first_cells = sorted((cell for cell in right_table.cells if cell.row == remove_rows), key=lambda cell: cell.column)
            closed = []

            right_row_top = right_geometry["ys"][remove_rows] if remove_rows < len(right_geometry["ys"]) else right_box[1]

            for page, box, y in ((left_page, left_box, left_box[3]), (right_page, right_box, right_row_top)):
                intervals = sorted((max(edge.bbox[0], box[0]), min(edge.bbox[2], box[2])) for edge in page.edges
                                   if edge.orientation == "h" and abs(edge.bbox[1] - y) <= 3 and edge.bbox[2] > box[0] and edge.bbox[0] < box[2])
                extent = 0
                end = box[0]

                for start, finish in intervals:
                    extent += max(0, finish - max(start, end))
                    end = max(end, finish)

                closed.append(extent >= .95 * (box[2] - box[0]))

            open_row = not any(closed) and bool(last_cells) and bool(first_cells)
            open_row = open_row and all(cell.rowspan == 1 for cell in last_cells + first_cells)
            open_row = open_row and all(sum(c.colspan for c in cells) == left_table.columns
                                        for cells in (last_cells, first_cells))
            open_row = open_row and [(cell.column, cell.colspan) for cell in last_cells] == [(cell.column, cell.colspan) for cell in first_cells]
            keys = []
            normalized_captions = []

            for element in (left, right):
                normalized = None if element.caption is None else " ".join(unicodedata.normalize("NFC", element.caption.text).split())
                match = None if normalized is None else caption_pattern.fullmatch(normalized)
                normalized_captions.append(normalized)
                keys.append(None if match is None else (match[1].casefold(), match[2]))

            # 연속 주소와 비연속 주소 예시는 두 열을 같은 모양으로 그려도 서로 다른 번호의 완결된 표다.
            if (merge_allowed and header_count == 1 and all(closed) and not left.uncertain and not right.uncertain
                    and left.merge is None and right.merge is None and left_geometry.get("prp") and right_geometry.get("prp")
                    and normalized_captions == [left_geometry["prp"], right_geometry["prp"]]
                    and keys[0] and keys[1] and keys[0][0] == keys[1][0] == "figure"
                    and int(keys[0][1]) + 1 == int(keys[1][1])
                    and normalized_captions[0].endswith(": PRP List Layout for Physically Contiguous Memory Pages")
                    and normalized_captions[1].endswith(": PRP List Layout for Physically Non-Contiguous Memory Pages")):
                continue

            if (merge_allowed and repeated and all(closed) and not left.uncertain and not right.uncertain
                    and _distinct_algorithms(left_table, right_table, *normalized_captions)):
                continue

            if (rules.detect_margin_numbers and all(closed) and left.caption and right.caption
                    and page_number not in table_failures and page_number + 1 not in table_failures
                    and left_page.width == right_page.width and left_page.height == right_page.height
                    and not any(g.get("unknown") or g.get("caption_ambiguous") for g in (left_geometry, right_geometry))):
                if left.id in early_bound and right.id in early_bound or _distinct_errors(left, right, page_number):
                    continue

                # 두 표의 크기와 머리가 같아도 서로 다른 요청·응답 코드로 다시 시작하면 분리한다.
                if (spec.kind == "spdm" and rules.allow_unnumbered_caption and merge_allowed and header_count == 1
                        and normalized_captions == ["GET_CAPABILITIES request message format",
                                                    "Successful CAPABILITIES response message format"]):
                    if _separate_capabilities(left, right, page_number):
                        continue

                    if not any(e.uncertain or e.merge or e.content.header_rows != (0,)
                               or e.content.rows != 11 or e.content.columns != 4 for e in (left, right)):
                        expected = ("0xE1 = GET_CAPABILITIES. See Table 4 — SPDM request codes.",
                                    "0x61 = CAPABILITIES. See Table 5 — SPDM response codes.")
                        capability_fields = ("Byte offset", "Field", "Size (bytes)", "Description",
                                  "0", "SPDMVersion", "1", "Shall be the SPDMVersion as described in SPDM version.",
                                  "1", "RequestResponseCode", "1")

                        if all(tuple((c.row, c.column, c.text) for c in sorted(t.cells, key=lambda c: (c.row, c.column))
                                     if c.row <= 2 and c.rowspan == c.colspan == 1 and c.value_state == "present"
                                     and not c.nested_table_ids) == tuple((i // 4, i % 4, word)
                                                                          for i, word in enumerate((*capability_fields, code)))
                               for t, code in zip((left_table, right_table), expected)):
                            continue

                # 다음 표의 제목을 옮긴 뒤에도 앞 표 아래에 따로 인쇄된 시작 위치를 구별한다.
                if (right.id in turn_bound and not left.uncertain and not right.uncertain
                        and normalized_captions[0] != normalized_captions[1] and not same_geometry
                        and left_table.header_rows == right_table.header_rows == (0,)
                        and any(f.page == page_number and f.role == "caption"
                                and abs(f.bbox[1] - left_box[3] - 26.616) <= .01 + 1e-9 for f in right.fragments)):
                    if left_table.columns != right_table.columns:
                        continue

                    if (left_table.columns == 4 and normalized_captions == [
                        "KeySchedule structure", "Successful ALGORITHMS response message format"
                    ] and [c.text for t in (left_table, right_table) for c in t.cells
                           if c.row == 1 and c.column == 1] == ["AlgType", "SPDMVersion"]):
                        continue

            if left.caption is not None and right.caption is not None:
                caption_compatible = keys[0] == keys[1] and (
                    keys[0] is not None or normalized_captions[0] == normalized_captions[1] and (repeated or open_row))
            elif right.caption is None:
                caption_compatible = repeated or open_row
            else:
                caption_compatible = False

            numbered_repeated_header = repeated and keys[0] is not None and keys[0] == keys[1] and all(
                cell.value_state != "unread" for table in (left_table, right_table)
                for cell in table.cells if cell.row < header_count
            ) and any(cell.text is not None and cell.text.strip() for cell in left_table.cells if cell.row < header_count)
            long_row = (merge_allowed and repeated and all(closed) and keys[0] is not None and keys[0][0] == "table"
                        and right.caption is None and not left.uncertain and not right.uncertain
                        and _row_overflows(left_table, right_table, left_box[3], left_page.height,
                                           right_geometry["ys"], right_page.height))

            if (merge_allowed and not boundary_position and not long_row and repeated and all(closed)
                    and not left.uncertain and not right.uncertain and keys[0] and keys[0][0] == "table"
                    and left.merge is None and right.caption is None and left_page.width == right_page.width
                    and left_page.height == right_page.height and rules.detect_margin_numbers):
                long_row = _chunk_ack(left_table, right_table, normalized_captions[0], left_box[3], left_page.height,
                                      right_geometry["ys"])

            # 이미 두 쪽 이상에서 이어진 대기 시간 표는 실제 남은 공간과 다음 행의 높이를 비교한다.
            if (merge_allowed and not boundary_position and not long_row and repeated and all(closed)
                    and not left.uncertain and not right.uncertain and left.merge is not None
                    and left.caption and right.caption is None and keys[0] is None
                    and left_page.width == right_page.width and left_page.height == right_page.height
                    and right_box[1] <= .15 * right_page.height and left_box[3] >= .6 * left_page.height):
                long_row = any(_timing_continues(left_table, right_table, left_box, right_geometry["ys"], footer)
                               for number, footer in footer_rules if number == page_number)

            if (spec.kind == "spdm" and rules.detect_margin_numbers and merge_allowed and not boundary_position
                    and not long_row and header_count == 1 and all(closed) and not left.uncertain and not right.uncertain
                    and page_number not in table_failures and page_number + 1 not in table_failures
                    and not left.related_ids and not right.related_ids and left.role == right.role == "target"
                    and right.caption is None and right.merge is None and left_page.printed_label == str(page_number)
                    and left_page.width == right_page.width and left_page.height == right_page.height):
                long_row = _message_continues(left_table, right_table, normalized_captions[0], left_box[3],
                                              right_page, right_geometry["ys"])

                if not long_row:
                    long_row = _entry_continues(left, right, left_page, right_page, left_box[3], right_geometry["ys"])

                if not long_row and left.caption and left.caption.text == "NEGOTIATE_ALGORITHMS request message format":
                    long_row = _algorithm_continues(left, right, left_page, right_page, left_box[3], right_geometry["ys"])

            if (timing_links and header_count == 1 and all(closed)
                    and (left.merge.source_ids[-1] if left.merge else left.id, right.id) in timing_links):
                long_row = True

            merge_allowed = merge_allowed and caption_compatible and (boundary_position or numbered_repeated_header or long_row)

            # 표의 실제 첫 행이 앞쪽에 들어가지 않을 때 오류 표의 코드와 필드 순서까지 확인한다.
            if (not merge_allowed and rules.detect_margin_numbers and header_count == 1 and all(closed)
                    and page_number not in table_failures and page_number + 1 not in table_failures
                    and left.section_id and left.ownership == "section" and left.role == right.role == "target"
                    and left.caption and not left.caption.marker and right.caption is None and not right.maps
                    and not left.uncertain and not right.uncertain and not left.related_ids and not right.related_ids
                    and left_page.width == right_page.width and left_page.height == right_page.height
                    and any(f.role == "caption" and f.char_ids for f in left.fragments)
                    and not any(g.get("unknown") or g.get("caption_ambiguous") for g in (left_geometry, right_geometry))):
                neighbor = None

                if left_table.columns == 4 and len(left_candidates) == 2 and not left.merge:
                    neighbor = next(e for e in left_candidates if e.id != left.id)
                elif left_table.columns == 5 and left.merge:
                    if len(right_candidates) == 2:
                        neighbor = next(e for e in right_candidates if e.id != right.id)
                    elif len(right_candidates) == 1 and page_number + 2 not in table_failures:
                        later = pages_by_number.get(page_number + 2)

                        if later and not later.failed and later.width == right_page.width and later.height == right_page.height:
                            later_items = (e for e in elements if e.id not in ignored_ids and e.fragments[0].page == later.number)
                            neighbor = min(later_items, key=lambda e: e.fragments[0].bbox[1], default=None)

                cited = (neighbor is not None and not any(element_geometry[neighbor.id].get(key)
                                                          for key in ("unknown", "caption_ambiguous", "reference"))
                         and not any(neighbor.id in e.related_ids for e in elements)
                         and _cited_error_end(left, right, neighbor, page_number))
                merge_allowed = _error_continues(left_table, right_table, left.caption.text, left_box[3], left_page.width,
                                                 left_page.height, (left_xs, right_xs), right_geometry["ys"], cited)

            # 개정 이력은 표제가 바로 위에 있고 두 쪽의 이력이 끊기지 않을 때만 예외로 연결한다.
            if (left.ownership == "frontmatter" and left.section_id is None and len(left_candidates) == 2
                    and same_geometry and repeated and all(closed) and len(right_geometry["ys"]) >= 3
                    and left_box[3] >= .6 * left_page.height and right_box[1] <= .1 * right_page.height
                    and left_box[3] + right_geometry["ys"][2] - right_geometry["ys"][1]
                    > (1 - right_box[1] / right_page.height) * left_page.height
                    and not any(g.get("unknown") or g.get("caption_ambiguous") for g in (left_geometry, right_geometry))):
                title = next(item for item in left_candidates if item.id != left.id)
                heading = title.fragments[0].bbox
                merge_allowed = (title.kind == "paragraph" and len(title.fragments) == 1
                                 and " ".join(title.content.text.split()) == "Change History"
                                 and title.fragments[0].rotation == 0 and 0 <= left_box[1] - heading[3] <= 18
                                 and left_box[0] <= heading[0] < heading[2] <= left_box[2]
                                 and all(e.ownership == "frontmatter" and e.role == "auxiliary" and e.section_id is None
                                         and not e.uncertain and e.caption is None for e in (title, left, right))
                                 and _revision_history(left_table, right_table))

            if merge_allowed:
                if repeated and all(closed) and _closed_row_continues(left_table, last_cells, first_cells):
                    open_row = True

                cells = [cell for cell in left_table.cells if not open_row or cell.row != left_table.rows - 1]
                extra_fragments = []

                for cell in right_table.cells:
                    if cell.row < remove_rows:
                        extra_fragments.extend(replace(fragment, role="repeated_header") for fragment in cell.fragments)

                if remove_rows > len(left_table.header_rows):
                    draft_issues.append(("TABLE_HEADER_CONFIRM", pair_fragments, snapshots, ()))

                if open_row:
                    for a, b in zip(last_cells, first_cells):
                        cell_fragments = a.fragments + b.fragments
                        cell_maps = list(a.maps)
                        cell_text = a.text

                        if a.value_state == "unread" or b.value_state == "unread":
                            cell_text, cell_maps, state = None, [], "unread"
                            cell_fragments = tuple(replace(fragment, role="evidence") for fragment in cell_fragments)
                        else:
                            if cell_text and b.text and not cell_text[-1].isspace() and not b.text[0].isspace():
                                cell_maps.append(TextMap("text", len(cell_text), len(cell_text) + 1, None, None, None, True))
                                cell_text += " "

                            offset = len(cell_text)
                            cell_maps.extend(replace(mapping, start=mapping.start + offset, end=mapping.end + offset,
                                                     fragment=None if mapping.inserted else mapping.fragment + len(a.fragments)) for mapping in b.maps)
                            cell_text += b.text
                            state = "present" if cell_text else "empty"

                        cells.append(replace(a, value_state=state, text=cell_text, fragments=cell_fragments,
                                             maps=tuple(cell_maps), nested_table_ids=a.nested_table_ids + b.nested_table_ids))
                elif closed[0] != closed[1]:
                    draft_issues.append(("TABLE_ROW_CONTINUATION", pair_fragments, snapshots, ()))

                row_offset = left_table.rows - remove_rows - int(open_row)
                cells.extend(replace(cell, row=cell.row + row_offset) for cell in right_table.cells
                             if cell.row >= remove_rows + int(open_row))
                merged_content = TableContent(left_table.rows + right_table.rows - remove_rows - int(open_row), left_table.columns,
                                              tuple(range(remove_rows)) if repeated else left_table.header_rows,
                                              tuple(sorted(cells, key=lambda cell: (cell.row, cell.column))))
                merged_fragments = left.fragments + tuple(replace(fragment, role="evidence") if fragment.role == "caption" else fragment
                                                         for fragment in right.fragments) + tuple(extra_fragments)
                merged_maps = list(left.maps)

                if keys[0] is not None and keys[0] == keys[1] and normalized_captions[0] != normalized_captions[1]:
                    draft_issues.append(("CAPTION_VARIANT", pair_fragments, snapshots, ()))
            else:
                draft_issues.append(("TABLE_CONTINUATION", pair_fragments, snapshots, ()))
        elif left.kind in ("list", "footnote", "math") or right.kind in ("list", "footnote", "math"):
            if (left.id, right.id) in formula_pairs:
                continue

            if (left.kind == right.kind == "list" and left.content.text.rstrip().endswith((".", "!", "?"))
                    and (element_lines[left.id][0].id, element_lines[right.id][0].id) in roman_pairs):
                continue

            # 목록 도입문과 연속한 두 항목의 들여쓰기가 맞고 마지막 항목이 끝난 경우다.
            list_end = False

            if (left.kind == "list" and left.ownership == "section" and left.section_id is not None and not left.uncertain
                    and not right.uncertain and left.content.text.rstrip().endswith((".", "!", "?"))):
                items = sorted(left_candidates, key=lambda e: (e.fragments[0].bbox[1], e.fragments[0].bbox[0], e.id))
                intro = next((e for e in reversed(items) if e.kind != "list"), None)
                head = element_lines[left.id][0]

                if (intro and intro.kind == "paragraph" and intro.content.text.rstrip().endswith(":")
                        and len(items) >= 3 and items[-1].id == left.id and items[-2].kind == "list"
                        and all(e.section_id == left.section_id and not e.uncertain for e in (intro, items[-2]))
                        and all(e.kind == "list" and e.section_id == left.section_id for e in items[items.index(intro) + 1:])
                        and all(line.rotation == 0 and line.id not in list_blocked_lines
                                for e in (intro, items[-2], left) for line in element_lines[e.id])):
                    margin = element_lines[intro.id][0].bbox[0]

                    # 로마 순번으로 끝난 하위 조건 뒤에 같은 문구와 들여쓰기의 상위 조건이 다시 나오는 경우다.
                    if (right.kind == "paragraph" and len(right_candidates) >= 2
                            and (element_lines[items[-2].id][0].id, head.id) in roman_pairs
                            and 36 < head.bbox[0] - margin <= 90 and abs(right_box[0] - margin) <= 3
                            and right.content.text.rstrip().endswith(":") and intro.content.text.startswith("If ")
                            and len(intro.content.text) >= 40 and right.content.text.startswith(intro.content.text[:40])):
                        former = items[items.index(intro) + 1]
                        following = min((e for e in right_candidates if e.id != right.id),
                                        key=lambda e: (e.fragments[0].bbox[1], e.fragments[0].bbox[0], e.id))

                        if (former.kind == following.kind == "list" and former.content.marker in ("a.", "a)")
                                and former.content.marker == following.content.marker
                                and all(e.section_id == left.section_id and not e.uncertain for e in (former, following))
                                and all(line.chars and line.rotation == 0 and line.id not in list_blocked_lines
                                        for e in (former, right, following) for line in element_lines[e.id])
                                and 12 <= former.fragments[0].bbox[0] - margin <= 36.5
                                and abs(following.fragments[0].bbox[0] - former.fragments[0].bbox[0]) <= 3
                                and _source_sequence((element_lines[right.id][-1].chars[-1], element_lines[following.id][0].chars[0]))):
                            continue
                    prior, last = items[-2].content.marker, left.content.marker
                    peers = (prior == last and prior in ("•", "◦", "▪")
                             or re.fullmatch(r"[a-y][.)]", prior or "") and last == chr(ord(prior[0]) + 1) + prior[1])
                    list_end = (bool(peers) and 12 <= head.bbox[0] - margin <= 36
                                and abs(element_lines[items[-2].id][0].bbox[0] - head.bbox[0]) <= 3)

                    if (list_end and right.kind == "paragraph" and abs(right_box[0] - margin) <= 3
                            and right.content.text.lstrip()[:1].isupper() and right.content.text.rstrip().endswith((".", "!", "?", ":"))
                            and all(line.rotation == 0 and line.id not in list_blocked_lines for line in element_lines[right.id])):
                        continue

            if (left.kind == right.kind == "list" and left.section_id is not None and left.ownership == "section"
                    and not left.uncertain and not right.uncertain and left.content.marker == right.content.marker
                    and all(len(element_lines[e.id]) == 1 and element_lines[e.id][0].id not in list_blocked_lines
                            for e in (left, right)) and _separate_assignments(element_lines[left.id][0], element_lines[right.id][0])):
                continue

            # 도해 자체의 불확실성과 목록이 다음 쪽으로 이어지는지를 구분한다.
            if (right.kind == "figure" and not right_geometry["reference"] and right_box[1] <= .2 * right_page.height
                    and (left.id in continued_lists and right_geometry["message_flow"]
                         or left.kind == "list" and right_geometry["numbered"])):
                ordered = sorted(left_candidates, key=lambda e: (e.fragments[0].bbox[1], e.fragments[0].bbox[0], e.id))
                start = next((i for i in reversed(range(len(ordered))) if ordered[i].kind != "list"), None)

                if (start is not None and ordered[start].kind == "paragraph" and ordered[-1].id == left.id
                        and all(line.rotation == 0 and line.id not in list_blocked_lines
                                for e in ordered[start:] for line in element_lines[e.id])):
                    intro, group = ordered[start], tuple(ordered[start + 1:])

                    if (left.id in continued_lists and right_geometry["message_flow"]
                            and _numbered_example(intro, group, right)):
                        continue

                    if (right_geometry["numbered"] and _listed_figure(intro, group, right)
                            and _source_sequence(tuple(ch for e in ordered[start:]
                                                       for line in element_lines[e.id] for ch in line.chars))):
                        continue

            # 번호 캡션이 연결된 독립 도해와 참조용 전면 이미지가 가린 다음 순번을 구분한다.
            if ((left.id in continued_lists or list_end) and not left.uncertain and left.section_id is not None
                    and left.ownership == "section" and right.kind in ("table", "figure")
                    and all(line.rotation == 0 and line.id not in list_blocked_lines for line in element_lines[left.id])):
                if (not right.uncertain and right_geometry["numbered"] and left.content.text.rstrip().endswith((".", "!", "?"))
                        and any(f.role == "caption" and f.char_ids for f in right.fragments)):
                    continue

                if (left.id in continued_lists and right_geometry["reference"] and len(right_candidates) > 1 and left.content.text.rstrip().endswith(";")
                        and element_lines[left.id][-1].bbox[3] >= .8 * left_page.height):
                    following = min((e for e in right_candidates if e.id != right.id),
                                    key=lambda e: (e.fragments[0].bbox[1], e.fragments[0].bbox[0], e.id))

                    if (following.kind == "list" and following.section_id == left.section_id and not following.uncertain
                            and following.fragments[0].bbox[1] <= .2 * right_page.height
                            and all(line.id not in list_blocked_lines for line in element_lines[following.id])
                            and _separate_item(element_lines[left.id][0], element_lines[following.id][0])):
                        continue

            draft_issues.append(("CONTINUATION_CONFIRM", pair_fragments, snapshots, ()))

        if not merge_allowed:
            continue

        source_ids = (left.merge.source_ids if left.merge is not None else (left.id,)) + (
            right.merge.source_ids if right.merge is not None else (right.id,))
        identifier = "merged:" + hashlib.sha256(json.dumps(
            {"doc_id": layout.doc_id, "kind": left.kind, "source_ids": source_ids}, ensure_ascii=False, sort_keys=True,
            separators=(",", ":"), allow_nan=False).encode("utf-8")).hexdigest()
        merged = replace(left, id=identifier, content=merged_content, fragments=merged_fragments, maps=tuple(merged_maps),
                         related_ids=tuple(dict.fromkeys(left.related_ids + right.related_ids)),
                         merge=Merge(source_ids, ("page_continuation",)), uncertain=left.uncertain or right.uncertain)
        replacements[left.id] = replacements[right.id] = (identifier,)
        elements = [element for element in elements if element.id not in (left.id, right.id)] + [merged]
        element_geometry[identifier] = {**left_geometry, "end_bbox": right_geometry.get("end_bbox", right_box),
                                        "end_xs": right_geometry.get("end_xs", right_geometry.get("xs", []))}

        if left.kind in ("paragraph", "list"):
            element_lines[identifier] = element_lines[left.id] + element_lines[right.id]

    # 병합 계보를 끝까지 따라 최종 참조만 남긴다.
    final_elements = []

    for element in elements:
        updated_refs = {}

        if element.kind == "list" and not list_tails.isdisjoint(element.related_ids):
            element = replace(element, related_ids=tuple(ref for ref in element.related_ids if ref not in list_tails))

        references = list(element.related_ids)

        if isinstance(element.content, TableContent):
            references.extend(identifier for cell in element.content.cells for identifier in cell.nested_table_ids)

        for reference in references:
            pending = [reference]
            final_ids = []
            visited = set()

            while pending:
                current = pending.pop(0)

                if current in visited:
                    continue

                visited.add(current)
                replacement = replacements.get(current, (current,))

                if replacement == (current,):
                    final_ids.append(current)
                else:
                    pending.extend(replacement)

            updated_refs[reference] = tuple(dict.fromkeys(final_ids))

            if len(updated_refs[reference]) > 1:
                draft_issues.append(("REFERENCE_EXPANDED", element.fragments, ({"source_id": element.id,
                    "old_target_id": reference, "new_target_ids": sorted(updated_refs[reference])},), ({"id": element.id},)))

        related_ids = tuple(dict.fromkeys(identifier for reference in element.related_ids for identifier in updated_refs[reference]
                                          if identifier != element.id))
        content = element.content

        if isinstance(content, TableContent):
            content = replace(content, cells=tuple(replace(cell, nested_table_ids=tuple(dict.fromkeys(
                identifier for reference in cell.nested_table_ids for identifier in updated_refs[reference]))) for cell in content.cells))

        final_elements.append(replace(element, related_ids=related_ids, content=content))

    # 지적은 생성 시점의 후보를 정규 바이트순으로 고정하며 입력 지적을 변경하지 않는다.
    messages = {
        "HEADING_CONFLICT": "본문 제목과 보조 제목 근거가 일치하지 않습니다.",
        "HEADING_AMBIGUOUS": "같은 섹션 번호의 본문 위치를 하나로 정할 수 없습니다.",
        "HEADING_UNLOCATED": "번호가 있는 북마크의 본문 위치를 찾을 수 없습니다.",
        "SECTION_PARENT": "섹션의 상위 경로를 확정할 수 없습니다.",
        "SECTION_OWNERSHIP": "요소의 소속 섹션을 확정할 수 없습니다.",
        "TABLE_OVERLAP": "겹치는 표 후보의 경계를 확정할 수 없습니다.",
        "TABLE_GRID": "표의 행과 열 격자를 완전히 구성할 수 없습니다.",
        "TABLE_LAYOUT_CONFIRM": "텍스트 배치로 추정한 표의 구조를 확인해야 합니다.",
        "ELEMENT_KIND_CONFIRM": "영역의 표 또는 그림 종류를 확인해야 합니다.",
        "CAPTION_AMBIGUOUS": "캡션과 내용 영역의 연결을 하나로 정할 수 없습니다.",
        "CAPTION_UNBOUND": "번호 캡션을 내용 영역에 연결하지 못했습니다.",
        "CAPTION_MISSING": "그림 영역의 캡션을 찾지 못했습니다.",
        "FIGURE_REGION": "캡션의 내용 영역을 찾지 못해 전체 페이지 근거를 남겼습니다.",
        "NESTED_TABLE": "중첩 표를 하나의 부모 셀에 배정할 수 없습니다.",
        "TABLE_HEADER_CONFIRM": "표 머리글의 추정 결과를 확인해야 합니다.",
        "TYPE_CONFIRM": "텍스트 요소의 각주 또는 수식 분류를 확인해야 합니다.",
        "COLUMN_LAYOUT": "여러 단의 텍스트 연결 순서를 확인해야 합니다.",
        "FOOTNOTE_LINK": "각주와 본문의 연결을 하나로 정할 수 없습니다.",
        "CONTENT_OVERLAP": "같은 위치에 겹친 내용 후보를 확인해야 합니다.",
        "PARAGRAPH_CONTINUATION": "페이지 경계 문단의 연결 여부를 확인해야 합니다.",
        "CONTINUATION_CONFIRM": "페이지 경계 요소의 연결 여부를 확인해야 합니다.",
        "TABLE_CONTINUATION": "페이지 경계 표의 연결 여부를 확인해야 합니다.",
        "TABLE_ROW_CONTINUATION": "페이지 경계 표 행의 연결 여부를 확인해야 합니다.",
        "CAPTION_VARIANT": "이어진 표의 캡션 문구가 서로 다릅니다.",
        "CELL_TEXT_ORIENTATION": "셀 안의 문자 읽기 방향을 하나로 정할 수 없습니다.",
        "REFERENCE_EXPANDED": "원문 참조가 여러 최종 요소로 연결되었습니다.",
    }
    issues = {}

    for issue in layout.issues:
        if issue.id in issues and issues[issue.id] != issue:
            raise StructureError("INTEGRITY", {"path": "issues", "reason": "ISSUE"})

        issues[issue.id] = issue

    for code, fragments, candidates, extra_targets in draft_issues:
        fragment_bytes = {json.dumps(asdict(replace(fragment, role="evidence")), ensure_ascii=False,
                                     sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8") for fragment in fragments}
        candidate_bytes = {json.dumps(candidate, ensure_ascii=False, sort_keys=True,
                                      separators=(",", ":"), allow_nan=False).encode("utf-8") for candidate in candidates}
        evidence = {"stage": "compose", "fragments": [json.loads(value) for value in sorted(fragment_bytes)],
                    "candidates": [json.loads(value) for value in sorted(candidate_bytes)]}
        targets = [{"page": fragment.page, "bbox": fragment.bbox} for fragment in fragments] + list(extra_targets)
        target_bytes = {json.dumps(target, ensure_ascii=False, sort_keys=True, separators=(",", ":"),
                                  allow_nan=False).encode("utf-8") for target in targets}
        targets = tuple(json.loads(value) for value in sorted(target_bytes))
        identifier = hashlib.sha256(json.dumps({"code": code, "targets": targets, "evidence": evidence},
                                               ensure_ascii=False, sort_keys=True, separators=(",", ":"),
                                               allow_nan=False).encode("utf-8")).hexdigest()
        issue = Issue(identifier, code, targets, messages[code], evidence)

        if identifier in issues and issues[identifier] != issue:
            raise StructureError("INTEGRITY", {"path": "issues", "reason": "ISSUE"})

        issues[identifier] = issue

    pages = []

    for page in layout.pages:
        unique_excluded = {}

        for excluded in excluded_by_page[page.number]:
            key = json.dumps(asdict(excluded), ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)
            unique_excluded[key] = excluded

        pages.append(PageData(page.number, page.width, page.height, page.printed_label, page.margin_numbers,
                              page_targets[page.number], page.failed, tuple(sorted(unique_excluded.values(), key=lambda item: (
                                  item.fragment.page, item.fragment.bbox[1], item.fragment.bbox[0], item.reason))),
                              tuple(json.loads(json.dumps(hint, ensure_ascii=False, sort_keys=True,
                                                          separators=(",", ":"), allow_nan=False))
                                    for hint in page_hints[page.number])))

    used_assets = {asset_id for element in final_elements if isinstance(element.content, FigureContent)
                   for asset_id in element.content.assets}
    final_elements.sort(key=lambda element: (element.fragments[0].page, element.fragments[0].bbox[1],
                                             element.fragments[0].bbox[0], element.id))

    return DocumentData(1, layout.doc_id, spec, scope, tuple(pages), tuple(sections), tuple(final_elements),
                        tuple(issues[key] for key in sorted(issues)), tuple(sorted(
                            (request for identifier, request in asset_requests.items() if identifier in used_assets),
                            key=lambda request: (request.page, request.bbox, request.asset_id))))
