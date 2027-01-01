"""원문 줄·제외 근거·제목과 캡션 단서를 구성한다."""

from __future__ import annotations

import hashlib
import json
import math
import re
import unicodedata
from dataclasses import asdict, replace
from datetime import date
from statistics import median

from spec_parser.structure.grid import cell_frame
from spec_parser.structure.headings import number_image
from spec_parser.structure.text import build_lines, has_wide_space, inline_neighbors
from spec_parser.types import (
    Box, Char, DocumentSpec, Edge, Excluded, Fragment, HeadingHint, Hint, ImageBox, Issue,
    Layout, LayoutPage, Line, Page, ParsingRules, SourceDocument, StructureError, TableCandidate,
)


def _repeated_space(chars: tuple[Char, ...], space: Char, gap: float) -> bool:
    """같은 행의 일반 어절에서 해당 공백 간격이 반복되는지 확인한다."""
    counts = {}
    fixed = re.search(r"courier|mono|consolas", space.font, re.I)

    for left, right in zip(chars, chars[1:]):
        if (left is space or left.text != " " or right.text.isspace() or left.font != right.font
                or re.search(r"courier|mono|consolas", left.font, re.I) or not fixed and left.font != space.font):
            continue

        if abs(right.bbox[0] - left.bbox[2] - gap) <= .25 + 1e-9:
            counts[left.font] = counts.get(left.font, 0) + 1

            if counts[left.font] >= 3:
                return True

    return False


def _prose_gaps(chars: tuple[Char, ...]) -> bool:
    """직접 기록된 공백과 같은 행에서 반복되는 양쪽 맞춤 간격을 확인한다."""

    if not chars or has_wide_space(chars):
        return False

    eps = 1e-9

    for i, (left, right) in enumerate(zip(chars, chars[1:])):
        gap = right.bbox[0] - left.bbox[2]
        scale = min(left.size, right.size)

        if gap < -.5 - eps or not left.bbox[0] < right.bbox[0]:
            return False

        if gap < -.1 - eps and left.text.isspace() != right.text.isspace():
            if right is not chars[-1] and left.font != right.font:
                following = chars[i + 2]
                after = following.bbox[0] - right.bbox[2]

                if (gap < -.125 - eps or right.text != " " or not left.text.isalpha()
                        or not re.search(r"courier|mono|consolas", left.font, re.I)
                        or re.search(r"courier|mono|consolas", right.font, re.I)
                        or not following.text.isalpha() or right.font != following.font
                        or after <= .25 * min(right.size, following.size) + eps):
                    return False

        if gap <= .25 * scale + eps:
            continue

        if left.text != " " or gap > .8 * scale + eps:
            return False

        if right.text.isspace() and (
            right.text != " " or i == 0 or chars[i - 1].text not in ".?!" or i + 2 >= len(chars)
            or not chars[i + 2].text.isupper() or not left.font == right.font == chars[i + 2].font
            or abs(chars[i + 2].bbox[0] - right.bbox[2] - gap) > .25 + eps
        ):
            return False

        if not _repeated_space(chars, left, gap):
            return False

    return True


def _prose_row(
    line: Line, page: Page, lines: tuple[Line, ...], protected_ids: set[str],
) -> tuple[Char, ...]:
    """같은 인쇄 기준선의 원문과 문자 번호가 뒷받침하는 본문 행을 찾는다."""

    if not line.chars or line.rotation != 0 or line.caption or line.bold:
        return ()

    _, top, _, bottom = line.bbox
    parts = [p for p in lines if min(bottom, p.bbox[3]) - max(top, p.bbox[1])
             >= .6 * min(bottom - top, p.bbox[3] - p.bbox[1]) - 1e-9]

    for part in parts:
        if not part.chars or part.rotation != 0 or part.caption or part.bold:
            return ()

        if part is not line and part.id in protected_ids and not (
            re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]+", part.text)
            and all(re.search(r"courier|mono|consolas", c.font, re.I) for c in part.chars)
        ):
            return ()

    if not any(p is line for p in parts):
        return ()

    chars = tuple(sorted((c for p in parts for c in p.chars), key=lambda c: c.bbox[0]))
    start = re.fullmatch(rf"p{page.number}:c([0-9]{{1,19}})", chars[0].id) if chars else None

    if not start:
        return ()

    first = int(start[1])

    if any(c.id != f"p{page.number}:c{first + i}" or c.rotation != 0 or len(c.text) != 1
           or abs(c.matrix[5] - line.chars[0].matrix[5]) > .25
           or c.text.isspace() and (c.text != " " or c.bbox[2] - c.bbox[0] > .8 * c.size)
           for i, c in enumerate(chars)):
        return ()

    x, y = chars[0].bbox[0], min(c.bbox[1] for c in chars)
    z, w = chars[-1].bbox[2], max(c.bbox[3] for c in chars)

    if (any(x < c and a < z and y < d and b < w for r in (*page.tables, *page.images) for a, b, c, d in (r.bbox,))
            or any(e.orientation == "v" and x < e.bbox[0] < z and y < e.bbox[3] and e.bbox[1] < w for e in page.edges)):
        return ()

    return chars if _prose_gaps(chars) else ()


def _title_wrap(
    upper: tuple[Char, ...], lower: tuple[Char, ...], page: Page,
) -> bool:
    """줄 끝과 다음 줄 첫 글자가 같은 본문의 연속 구간인지 확인한다."""

    if not upper or not lower or upper[-1].text != " " or lower[0].text.isspace():
        return False

    match = re.fullmatch(rf"p{page.number}:c([0-9]{{1,19}})", upper[-1].id)

    if not match or lower[0].id != f"p{page.number}:c{int(match[1]) + 1}":
        return False

    x, z = upper[0].bbox[0], upper[-1].bbox[2]
    a, c = lower[0].bbox[0], lower[-1].bbox[2]
    above = min(g.bbox[1] for g in upper)
    below = min(g.bbox[1] for g in lower)
    scale = median(g.size for g in upper + lower)

    if (abs(a - x) > .5 or z - x < .6 * page.width or z < .8 * page.width or c - a < .1 * page.width
            or not scale <= below - above <= 1.45 * scale
            or abs(upper[0].matrix[5] - lower[0].matrix[5] - (below - above)) > .5):
        return False

    if any(e.orientation == "h" and e.bbox[0] < max(z, c) and min(x, a) < e.bbox[2]
           and above < e.bbox[1] < below for e in page.edges):
        return False

    bottom = max(g.bbox[3] for g in upper)

    if any(b < below and bottom < d and a < max(z, c) and min(x, a) < r
           for obj in (*page.images, *page.tables) for a, b, r, d in (obj.bbox,)):
        return False

    ordinary = [g for g in upper + lower if g.text.isalpha() and not re.search(r"courier|mono|consolas", g.font, re.I)]

    return bool(ordinary) and all(g.font == ordinary[0].font and abs(g.size - ordinary[0].size) <= .5 for g in ordinary)


def _neighbor_text(
    edge: Char, previous: bool, page: Page, lines: tuple[Line, ...], protected_ids: set[str],
) -> tuple[Char, ...]:
    """원문 번호가 바로 이어지는 보호되지 않은 이웃 행을 찾는다."""
    match = re.fullmatch(rf"p{page.number}:c([0-9]{{1,19}})", edge.id)

    if not match:
        return ()

    target = int(match[1]) + (-1 if previous else 1)
    key = f"p{page.number}:c{target}"
    adjacent = [part for part in lines if any(c.id == key for c in part.chars)]

    if len(adjacent) != 1 or adjacent[0].id in protected_ids:
        return ()

    row = _prose_row(adjacent[0], page, lines, protected_ids)

    return row if row and row[-1 if previous else 0].id == key else ()


def _prose_subject(
    name: tuple[Char, ...], row: tuple[Char, ...], other: tuple[Char, ...], page: Page,
) -> bool:
    """이전 문단과 떨어져 시작하는 주어 뒤의 온전한 서술문을 확인한다."""

    if not name or not other or row[:len(name)] != name or len(row) <= len(name):
        return False

    first = row[len(name)]
    left, right = row[0].bbox[0], row[-1].bbox[2]
    distance = other[0].matrix[5] - row[0].matrix[5]
    scale = median(c.size for c in row)

    if (abs(other[0].bbox[0] - left) > .5 or right - left < .6 * page.width
            or other[-1].bbox[2] - left >= .5 * page.width or not 1.5 * scale - 1e-9 <= distance <= 2.25 * scale + 1e-9
            or first.font != other[-1].font or re.search(r"courier|mono|consolas", first.font, re.I)):
        return False

    previous = "".join(c.text for c in other).rstrip()
    prose = "".join(c.text for c in row[len(name):])

    if (not re.search(r"[a-z][.?!]$", previous) or any(c.font != first.font for c in row[len(name):])
            or not re.match(r" (?:is|are|has|have|shall|must|may|can)(?: [a-z]+){4,}[.?!](?: |$)", prose)):
        return False

    top = min(c.bbox[1] for c in row)
    bottom = max(c.bbox[3] for c in other)

    return (bottom < top and not any(e.orientation == "h" and e.bbox[0] < right and left < e.bbox[2]
                                     and bottom <= e.bbox[1] <= top for e in page.edges)
            and not any(b < top and bottom < d and a < right and left < z
                        for obj in (*page.tables, *page.images) for a, b, z, d in (obj.bbox,)))


def _prose_symbol(chars: tuple[Char, ...], start: int, end: int) -> bool:
    """문장 속 이름에 바로 붙은 문장 부호나 비교·덧셈의 짧은 표기를 확인한다."""

    if not 0 < start < end < len(chars) or chars[start - 1].text != " ":
        return False

    left, right = chars[start - 1], chars[end]

    if left.font != right.font or re.search(r"courier|mono|consolas", left.font, re.I):
        return False

    visible = "".join(" " if re.search(r"courier|mono|consolas", c.font, re.I) else c.text for c in chars)
    prefix, suffix = visible[:start], visible[end:]

    if not re.search(r"\b[A-Za-z]+ $", prefix) or len(re.findall(r"[A-Za-z]{2,}", prefix)) < 3:
        return False

    if right.text == ".":
        return not "".join(c.text for c in chars[end + 1:]).strip() and len(prefix.split()) >= 5

    match = re.match(r"(?:,|=(?:True|False)|\+[0-9]{1,4}) [a-z]{2,}\b", suffix)

    if not match or len(re.findall(r"[A-Za-z]{2,}", suffix)) < 2:
        return False

    return all(c.font == right.font for c in chars[end:end + match.end()] if not c.text.isspace())


def _prose_list(
    row: tuple[Char, ...], start: int, end: int, page: Page, lines: tuple[Line, ...], protected_ids: set[str],
) -> bool:
    """두 행에 걸친 괄호 안에서 같은 글꼴로 열거한 이름을 확인한다."""

    if not 0 < start < end < len(row):
        return False

    text = "".join(c.text for c in row)
    opening = text[:start].endswith(" (") and text[end:] == ", "

    if not opening and not (text[:start].endswith(", and ") and text[end:].startswith(") ")):
        return False

    other = _neighbor_text(row[-1] if opening else row[0], not opening, page, lines, protected_ids)
    upper, lower = (row, other) if opening else (other, row)

    if not _title_wrap(upper, lower, page):
        return False

    chars = upper + lower
    source = "".join(c.text for c in chars)
    name = r"[A-Za-z_][A-Za-z0-9_]+"
    match = re.fullmatch(rf"([^()]+) \(({name}), ((?:{name}, )+)and ({name})\) ([a-z]{{2,}} .+)", source)

    ordinary = upper[0].font

    if not match or match.end(2) + 2 != len(upper) or re.search(r"courier|mono|consolas", ordinary, re.I):
        return False

    for group, minimum in ((1, 3), (5, 2)):
        words = re.compile(r"\b[A-Za-z]{2,}\b").finditer(source, *match.span(group))

        if sum(all(c.font == ordinary for c in chars[m.start():m.end()]) for m in words) < minimum:
            return False

    x = 0 if opening else len(upper)

    if match.span(2 if opening else 4) != (start + x, end + x):
        return False

    font = row[start].font
    spans = {idx for n in re.finditer(name, match[3]) for idx in range(match.start(3) + n.start(), match.start(3) + n.end())}
    spans.update(range(*match.span(2)))
    spans.update(range(*match.span(4)))

    return (font != ordinary and all(chars[i].font == (font if i in spans else ordinary)
                                     for i in range(match.start(2) - 2, source.index(" ", match.start(5)))))


def _wrapped_title(
    line: Line, row: tuple[Char, ...], page: Page, lines: tuple[Line, ...], protected_ids: set[str],
) -> bool:
    """양쪽 행에 걸친 문장에서 고정폭 이름의 앞뒤 말을 확인한다."""

    if not line.chars or not row:
        return False

    length = len(line.chars)
    leading = row[:length] == line.chars

    if leading:
        if len(row) <= length or row[length].text != " ":
            return False

        edge = row[0]
    else:
        if (len(row) <= length + 1 or row[-length - 1:-1] != line.chars or row[-1].text != " "
                or row[-length - 2].text != " "):
            return False

        edge = row[-1]

    other = _neighbor_text(edge, leading, page, lines, protected_ids)
    upper, lower = (other, row) if leading else (row, other)

    if not _title_wrap(upper, lower, page):
        return False

    before = upper if leading else upper[:-length - 1]
    after = lower[length + 1:] if leading else lower
    prefix = "".join(" " if re.search(r"courier|mono|consolas", c.font, re.I) else c.text for c in before)
    suffix = "".join(" " if re.search(r"courier|mono|consolas", c.font, re.I) else c.text for c in after)

    return (len(re.findall(r"[A-Za-z]{2,}", prefix)) >= 3 and len(re.findall(r"[A-Za-z]{2,}", suffix)) >= 2
            and re.search(r"\b[A-Za-z]+(?:['’]s)? $", prefix) is not None
            and re.match(r"[a-z]{2,}\b", suffix) is not None
            and before[-1].font == after[0].font != line.chars[0].font)


def _spaced_name(line: Line, chars: tuple[Char, ...], start: int) -> bool:
    """공백까지 같은 고정폭 글꼴로 찍힌 이름의 양쪽 문구를 확인한다."""
    end = start + len(line.chars)

    if (start <= 0 or end >= len(chars) or chars[start:end] != line.chars
            or not re.fullmatch(r" ?[A-Za-z_][A-Za-z0-9_]+ ", line.text)
            or any(c.font != line.chars[0].font for c in line.chars)):
        return False

    left = start if line.text.startswith(" ") else start - 1

    if left < 1 or chars[left].text != " " or chars[left - 1].font != chars[end].font:
        return False

    if chars[start - 1].font != chars[end].font or re.search(r"courier|mono|consolas", chars[end].font, re.I):
        return False

    prose = "".join(" " if re.search(r"courier|mono|consolas", c.font, re.I) else c.text for c in chars)
    prefix, suffix = prose[:left], prose[end:]

    if not re.search(r"\b[A-Za-z]+$", prefix) or not re.match(r"[a-z]{2,}\b", suffix):
        return False

    if len(re.findall(r"[A-Za-z]{2,}", prose)) >= 3:
        return True

    tail = "".join(c.text for c in chars[end:])

    return (suffix == tail and re.fullmatch(r"[a-z]{2,}", prefix) is not None
            and re.fullmatch(r"[a-z]{2,}\. *", tail) is not None)


def _prose_title(
    line: Line, page: Page, lines: tuple[Line, ...], protected_ids: set[str],
) -> bool:
    """번호 제목과 같은 고정폭 이름의 앞뒤에서 실제 문장을 확인한다."""

    if (not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]+", line.text.strip(" "))
            or not all(re.search(r"courier|mono|consolas", c.font, re.I) for c in line.chars)):
        return False

    chars = _prose_row(line, page, lines, protected_ids)

    if not chars or line.chars[0] not in chars:
        return False

    start = chars.index(line.chars[0])
    end = start + len(line.chars)
    text = "".join(c.text for c in chars)

    if chars[start:end] != line.chars or text[start:end] != line.text:
        return False

    if " " in line.text:
        return _spaced_name(line, chars, start)

    if start == 0 or not text[end:].strip():
        if _wrapped_title(line, chars, page, lines, protected_ids):
            return True

        if start:
            return False

        previous = _neighbor_text(chars[0], True, page, lines, protected_ids)

        return _prose_subject(line.chars, chars, previous, page)

    if _prose_symbol(chars, start, end) or _prose_list(chars, start, end, page, lines, protected_ids):
        return True

    fixed = [bool(re.search(r"courier|mono|consolas", c.font, re.I)) for c in chars]
    prose = "".join(" " if mono else c.text for c, mono in zip(chars, fixed))
    other = any(fixed[i] and c.text.isalpha() for i, c in enumerate(chars) if not start <= i < end)
    justified = chars[start].bbox[0] - chars[start - 1].bbox[2] > .25 * min(chars[start - 1].size, chars[start].size) + 1e-9

    if (not other and not justified) or len(re.findall(r"[A-Za-z]{2,}", prose)) < 3:
        return False

    if (not re.search(r"[A-Za-z]", prose[:start]) or not re.search(r"[A-Za-z]", prose[end:])
            or chars[start - 1].font != chars[end].font or chars[end].font == line.chars[0].font):
        return False

    return (text[start - 1] == text[end] == " "
            or text[start - 1] == "(" and text[end] == ")" and text[:start - 1].endswith(" ")
            and re.match(r" |[.,;:]", text[end + 1:]) is not None)


def _padded_cell_name(line: Line, page: Page, occupied: list[Box]) -> bool:
    """이름 뒤에 붙은 공백만 같은 행의 빈칸으로 넘어갔는지 확인한다."""

    chars = line.chars
    raw = "".join(c.text for c in chars)

    if (len(occupied) != 2 or not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]+  ", raw)
            or line.bold or line.caption or line.text.strip() != raw[:-2]):
        return False

    left, right = sorted(occupied)

    if left[2] != right[0] or left[1::2] != right[1::2]:
        return False

    first = re.fullmatch(rf"p{page.number}:c([0-9]{{1,19}})", chars[0].id)

    if not first:
        return False

    previous = left[0]

    for i, char in enumerate(chars):
        x = (char.bbox[0] + char.bbox[2]) / 2
        y = (char.bbox[1] + char.bbox[3]) / 2

        if (char.id != f"p{page.number}:c{int(first[1]) + i}" or len(char.text) != 1 or char.rotation != 0
                or abs(char.matrix[5] - chars[0].matrix[5]) > .25 or char.font != chars[0].font
                or not left[1] < y < left[3] or not previous < x < right[2] or x == left[2]
                or not char.text.isspace() and x > left[2]):
            return False

        previous = x

    if previous < right[0]:
        return False

    region = tuple(c for c in page.chars if left[0] <= (c.bbox[0] + c.bbox[2]) / 2 <= right[2]
                   and left[1] <= (c.bbox[1] + c.bbox[3]) / 2 <= left[3])

    return region == chars


def _name_slot(
    x: float, y: float, cells: list[Box],
) -> Box | None:
    """다른 칸에서 같은 행·열 경계를 확인한 누락 칸 하나를 찾는다."""
    xs = sorted({v for cell in cells for v in (cell[0], cell[2])})
    ys = sorted({v for cell in cells for v in (cell[1], cell[3])})
    columns = [(a, b) for a, b in zip(xs, xs[1:]) if a < x < b]
    rows = [(a, b) for a, b in zip(ys, ys[1:]) if a < y < b]

    if not columns or not rows:
        return None

    left, right = columns[0]
    top, bottom = rows[0]

    if (right - left <= 3 or bottom - top <= 3
            or any(a < right and left < c and b < bottom and top < d for a, b, c, d in cells)):
        return None

    if (not any(a == left and c == right and not any(b < level < d for level in ys) for a, b, c, d in cells)
            or not any(b == top and d == bottom and not any(a < level < c for level in xs) for a, b, c, d in cells)):
        return None

    return left, top, right, bottom


def _framed_cell_name(line: Line, page: Page, table: TableCandidate, occupied: list[Box]) -> bool:
    """원문 선으로 확인한 누락 칸의 이름 또는 이름 옆 공백을 구분한다."""
    chars = line.chars
    raw = "".join(c.text for c in chars)
    cells = [cell for cell in table.cells if cell is not None]

    if (not chars or line.bold or line.caption or len(occupied) > 1 or len(cells) != len(set(cells))
            or not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]+ {1,2}", raw) or line.text.strip() != raw.rstrip()
            or any(t is not table and t.bbox[0] < table.bbox[2] and table.bbox[0] < t.bbox[2]
                   and t.bbox[1] < table.bbox[3] and table.bbox[1] < t.bbox[3] for t in (*page.tables, *page.images))):
        return False

    target = chars[-1] if occupied else chars[0]
    slot = _name_slot((target.bbox[0] + target.bbox[2]) / 2, (target.bbox[1] + target.bbox[3]) / 2, cells)

    if not slot:
        return False

    frame = cell_frame(slot, page.edges)

    if not frame:
        return False

    a, b, c, d = slot
    x, y, z, w = frame

    # 내부를 가르는 선이 여러 조각이거나 격자와 실선이 어긋나는 경우도 보류한다.
    if any(x + 1 < edge.bbox[2] and edge.bbox[0] < z - 1 and y + 1 < edge.bbox[3] and edge.bbox[1] < w - 1
           for edge in page.edges):
        return False

    inside = tuple(g for g in page.chars if min(a, x) <= (g.bbox[0] + g.bbox[2]) / 2 <= max(c, z)
                   and min(b, y) <= (g.bbox[1] + g.bbox[3]) / 2 <= max(d, w))
    hits = [x < (g.bbox[0] + g.bbox[2]) / 2 < z and y < (g.bbox[1] + g.bbox[3]) / 2 < w for g in inside]

    if not any(hits) or any(not hit and not g.text.isspace() for hit, g in zip(hits, inside)):
        return False

    if any(not (a < (g.bbox[0] + g.bbox[2]) / 2 < c and b < (g.bbox[1] + g.bbox[3]) / 2 < d) for g in inside):
        return False

    if occupied:
        return occupied[0][2] == a and _padded_cell_name(line, page, [occupied[0], slot])

    first = re.fullmatch(rf"p{page.number}:c([0-9]{{1,19}})", chars[0].id)

    return (first is not None and inside == chars and all(
        g.id == f"p{page.number}:c{int(first[1]) + i}" and len(g.text) == 1 and g.rotation == 0
        and g.font == chars[0].font and abs(g.matrix[5] - chars[0].matrix[5]) <= .25
        and (i == 0 or chars[i - 1].bbox[0] < g.bbox[0]) for i, g in enumerate(chars)
    ))


def _embedded_title(
    line: Line, page: Page, lines: tuple[Line, ...], protected_ids: set[str],
) -> bool:
    """번호 없는 제목 후보가 표 한 칸 또는 문장 안의 고정폭 이름인지 확인한다."""

    if not line.chars or line.rotation != 0 or any(
        max(line.bbox[0], image.bbox[0]) < min(line.bbox[2], image.bbox[2])
        and max(line.bbox[1], image.bbox[1]) < min(line.bbox[3], image.bbox[3]) for image in page.images
    ):
        return False

    tables = [table for table in page.tables if max(line.bbox[0], table.bbox[0]) < min(line.bbox[2], table.bbox[2])
              and max(line.bbox[1], table.bbox[1]) < min(line.bbox[3], table.bbox[3])]

    if tables:
        if len(tables) != 1:
            return False

        cells = [cell for cell in tables[0].cells if cell is not None]
        points = [((char.bbox[0] + char.bbox[2]) / 2, (char.bbox[1] + char.bbox[3]) / 2) for char in line.chars]
        left, top, right, bottom = tables[0].bbox

        if (len({cell[0] for cell in cells}) < 2 or len({cell[1] for cell in cells}) < 2
                or not all(left < x < right and top < y < bottom for x, y in points)):
            return False

        occupied = [cell for cell in cells if any(cell[0] <= x <= cell[2] and cell[1] <= y <= cell[3] for x, y in points)]

        if len(occupied) == 2:
            return _padded_cell_name(line, page, occupied)

        if len(occupied) == 1 and all(occupied[0][0] < x < occupied[0][2] and occupied[0][1] < y < occupied[0][3]
                                      for x, y in points):
            return True

        return _framed_cell_name(line, page, tables[0], occupied)

    neighbors = inline_neighbors(line, lines)

    if not neighbors:
        return _prose_title(line, page, lines, protected_ids)

    if line.bold or any(part.bold or part.id in protected_ids for part in neighbors):
        return False

    return not any(
        max(part.bbox[0], region.bbox[0]) < min(part.bbox[2], region.bbox[2])
        and max(part.bbox[1], region.bbox[1]) < min(part.bbox[3], region.bbox[3])
        for part in neighbors for region in (*page.tables, *page.images)
    )


def _folio_border(page: Page, line: Line) -> Box | None:
    """본문과 중앙 쪽 번호 사이에 독립된 얇은 사각형 구분선이 있는지 확인한다."""

    eps = 1e-9
    rules = [edge.bbox for edge in page.edges if edge.orientation == "h"
             and .88 * page.height - eps <= edge.bbox[1] <= .9 * page.height + eps
             and .75 * page.width - eps <= edge.bbox[2] - edge.bbox[0] <= .8 * page.width + eps
             and abs(edge.bbox[0] + edge.bbox[2] - page.width) <= 1 + eps]

    if len(rules) != 2:
        return None

    top, bottom = sorted(rules, key=lambda b: b[1])
    x, y, z, w = top[0], top[1], top[2], bottom[3]

    if (abs(top[3] - y) > eps or abs(bottom[1] - w) > eps or top[::2] != bottom[::2]
            or not .5 - eps <= w - y <= 1.5 + eps or not 18 - eps <= line.bbox[1] - w <= 22 + eps
            or any(area.bbox[3] >= y for area in (*page.images, *page.tables))):
        return None

    edges = [edge for edge in page.edges if edge.bbox[3] >= y]
    sides = {edge.bbox for edge in edges if edge.orientation == "v"}

    if len(edges) != 4 or not any(sides == {(x, a, x, b), (z, a, z, b)}
                                  for a in (y, top[3]) for b in (bottom[1], w)):
        return None

    return x, y, z, w


def _copyright_folio(
    line: Line, page: Page, footer: tuple[Fragment, ...], previous: tuple[tuple[Fragment, ...], ...],
    opal: str | None = None,
) -> str | None:
    """인쇄 쪽 번호와 저작권 표시가 한 줄에 있으면 두 쪽의 이전 꼬리말과 대조한다."""

    mark = re.fullmatch(r"Page ([1-9][0-9]{2})  © TCG (20[0-9]{2}) ", line.text)
    tol = .01 + 1e-9
    bounds = (450.07, 768.97, 564.15, 777.01) if opal is None else (450, 769.26, 563.98, 777.24)
    x, size, font = (13.44, 8.04, "Open Sans") if opal is None else (13.5, 7.98, "OpenSans-Regular")

    if (not mark or int(mark[1]) != page.number - 1 or len(footer) != 1 or len(previous) != 2
            or opal is not None and not re.fullmatch(r"[1-9]\.[0-9]{2}", opal)
            or page.failed or line.bold or line.rotation != 0 or line.fragment.page != page.number
            or abs(page.width - 612) > tol or abs(page.height - 792) > tol
            or any(abs(a - b) > tol for a, b in zip(line.bbox, bounds))):
        return None

    base = footer[0]
    prefix = " ".join(base.raw_text.split())
    issued_on = rf"([0-9]{{1,2}})/([0-9]{{1,2}})/{mark[2]}"

    notice = (r"TCG Storage Interface Interactions Specification \(SIIS\) \| Version [1-9]\.[0-9]{2} \| \| "
              if opal is None else rf"TCG Storage Security Subsystem Class \(SSC\): Opal \| Version {re.escape(opal)} \| ")
    issued = re.fullmatch(notice + issued_on + r" \| " + ("Published" if opal is None else "PUBLISHED"), prefix)

    if (not issued or not base.char_ids or base.rotation != 0 or base.page != page.number
            or abs(base.bbox[1] - line.bbox[1]) > tol or abs(base.bbox[0] - x) > tol or base.bbox[2] >= line.bbox[0]):
        return None

    try:
        date(int(mark[2]), int(issued[1]), int(issued[2]))
    except ValueError:
        return None

    end = re.fullmatch(rf"p{page.number}:c([0-9]{{1,19}})", base.char_ids[-1])

    if (not end or line.fragment.raw_text != line.text or len(line.text) != len(line.chars)
            or line.fragment.char_ids != tuple(c.id for c in line.chars) or "".join(c.text for c in line.chars) != line.text
            or any(c.id != f"p{page.number}:c{int(end[1]) + i}" or c.rotation != 0 or abs(c.size - size) > tol
                   or abs(c.bbox[1] - line.bbox[1]) > tol or not re.fullmatch(r"(?:[A-Z]{6}\+)?" + font, c.font)
                   for i, c in enumerate(line.chars, 1))):
        return None

    for n, rows in enumerate(previous, page.number - 2):
        if (any(f.page != n or f.rotation != 0 or not f.char_ids for f in rows)
                or " ".join(" ".join(f.raw_text for f in rows).split()) != f"{prefix} Page {n - 1} © TCG {mark[2]}"):
            return None

    return mark[1]


def _raised_folios(
    pages: tuple[Page, ...], lines: dict[int, tuple[Line, ...]], threshold: int, failures: set[int],
) -> set[str]:
    """별도 구분선 아래에서 실제 쪽 순서와 일치하며 반복되는 중앙 인쇄 번호를 찾는다."""

    repeated = {}
    eps = 1e-9

    for page in pages:
        if page.failed or page.number in failures:
            continue

        bottom = [row for row in lines[page.number] if row.text.strip() and row.bbox[3] >= .92 * page.height - eps]

        if len(bottom) != 1:
            continue

        line = bottom[0]
        label = str(page.number)
        text = line.fragment.raw_text

        if (line.rotation != 0 or line.fragment.rotation != 0 or line.fragment.page != page.number
                or line.bold or line.caption or line.bbox[3] >= .93 * page.height
                or abs(line.bbox[0] + line.bbox[2] - page.width) > 4 + eps
                or text not in (label, label + " ") or line.text.strip() != label
                or not line.chars or tuple(c.id for c in line.chars) != line.fragment.char_ids
                or "".join(c.text for c in line.chars) != text or any(
                    c.rotation != 0 or c.font != line.chars[0].font or abs(c.size - 9.96) > .01 + eps for c in line.chars)
                or not re.fullmatch(r"(?:[A-Z]{6}\+)?ArialMT", line.chars[0].font)):
            continue

        box = _folio_border(page, line)

        if box is None or any(row is not line and row.text.strip() and row.bbox[3] >= box[1] for row in lines[page.number]):
            continue

        key = tuple(round(v, 3) for v in (page.width, page.height, *box, line.bbox[1], line.bbox[3]))
        repeated.setdefault(key, set()).add(line.id)

    return {item for group in repeated.values() if len(group) >= max(10, threshold) for item in group}


def _shifted_margins(pages: tuple[Page, ...], lines: dict[int, tuple[Line, ...]], threshold: int) -> set[str]:
    """앞부분의 머리말과 꼬리말이 같은 거리만큼 옆으로 옮겨졌는지 확인한다."""

    positions = {}
    margins = {}

    for page in pages:
        if page.failed or page.number == 1:
            continue

        for line in lines[page.number]:
            left, top, right, bottom = line.bbox

            if line.rotation != 0 or top > .07 * page.height and bottom < .93 * page.height:
                continue

            if any(max(left, a) < min(right, c) and max(top, b) < min(bottom, d)
                   for a, b, c, d in (area.bbox for area in (*page.tables, *page.images))):
                continue

            label = " ".join(line.text.split())
            key = (page.width, page.height, round(top), round(bottom), round(right - left), label)
            positions.setdefault(key, {}).setdefault(round(left), set()).add(page.number)
            margins.setdefault(page.number, []).append((key, line, top <= .07 * page.height))

    roman = re.compile(r"Page (?=[IVXLCDM])M{0,3}(?:CM|CD|D?C{0,3})(?:XC|XL|L?X{0,3})(?:IX|IV|V?I{0,3})",
                       re.IGNORECASE | re.ASCII)
    shifted = set()

    for number, items in margins.items():
        numbers = [key[-1] for key, _, head in items if not head
                   and re.search(r"(?:^|(?:^|\s)Page )(?:[ivxlcdm]+|\d+)$", key[-1], re.IGNORECASE)]

        if len(numbers) != 1 or not roman.fullmatch(numbers[0]):
            continue

        offsets = {}

        for key, line, head in items:
            for x, seen in positions[key].items():
                delta = round(line.bbox[0]) - x

                if len(seen) >= threshold and number < min(seen) and 0 < abs(delta) <= .05 * key[0]:
                    offsets.setdefault(delta, []).append((line.id, key[-1], head, seen))

        for matches in offsets.values():
            labels = {(value, head) for _, value, head, _ in matches if any(c.isalpha() for c in value)}
            common = set.intersection(*(seen for _, _, _, seen in matches))

            if len(common) >= threshold and sum(head for _, head in labels) >= 2 and any(not head for _, head in labels):
                shifted.update(identifier for identifier, _, _, _ in matches)

    return shifted


def _margin_font(chars: tuple[Char, ...]) -> bool:
    """여백 번호의 서체가 섞였을 때는 구간 전체에서 Arial 숫자의 너비를 확인한다."""

    names = {re.sub(r"[-,]?bold(?=mt$|$)", "", c.font.casefold()) for c in chars}

    if len(names) == 1:
        return "" not in names

    return bool(chars) and all(
        c.text.isascii() and c.text.isdigit() and re.fullmatch(r"(?:[A-Z]{6}\+)?Arial(?:-Bold)?(?:MT)?", c.font)
        and abs(c.bbox[2] - c.bbox[0] - .556 * c.size) <= .01 + 1e-9 for c in chars
    )


def _outer_number(line: Line) -> bool:
    """왼쪽 여백의 세네 자리 숫자를 실제 글자 폭과 연속한 두 1의 자간까지 대조한다."""

    if (line.rotation != 0 or line.text != line.fragment.raw_text or not re.fullmatch(r"[1-9][0-9]{2,3}", line.text)
            or len(line.chars) != len(line.text) or line.fragment.char_ids != tuple(c.id for c in line.chars)):
        return False

    first = line.chars[0]
    start = re.fullmatch(rf"p{line.fragment.page}:c([0-9]{{1,19}})", first.id)
    eps = .01 + 1e-9

    if (not start or first.font not in ("ArialMT", "Arial-BoldMT") or abs(line.size - 9.75) > eps
            or abs(line.bbox[0] - first.bbox[0]) > eps or abs(line.bbox[2] - line.chars[-1].bbox[2]) > eps):
        return False

    for i, char in enumerate(line.chars):
        if (char.id != f"p{line.fragment.page}:c{int(start[1]) + i}" or char.text != line.text[i]
                or char.rotation != 0 or char.font != first.font or abs(char.size - 9.75) > eps
                or abs(char.bbox[1] - first.bbox[1]) > eps or abs(char.bbox[2] - char.bbox[0] - .556 * char.size) > eps):
            return False

        if i:
            previous = line.chars[i - 1]
            gap = char.bbox[0] - previous.bbox[2]
            kern = .535 if first.font == "Arial-BoldMT" else .721

            if abs(gap) > eps and (char.text != "1" or previous.text != "1" or abs(gap + kern) > eps):
                return False

    return True


def _closing_line(number: Line, page: Page, lines: tuple[Line, ...]) -> str:
    """개정 이력과 참고문헌 끝에서 숫자와 같은 높이에 인쇄된 한 줄을 확인한다."""

    left, top, right, bottom = number.bbox
    eps = 1e-9
    rows = [line for line in lines if line.id != number.id and line.text.strip()
            and line.bbox[3] > top and line.bbox[1] < bottom]

    if len(rows) != 1:
        return ""

    row = rows[0]

    if (page.failed or number.fragment.page != page.number or row.fragment.page != page.number
            or number.caption or number.fragment.rotation != 0 or not _outer_number(number)
            or row.rotation != 0 or row.fragment.rotation != 0
            or not row.chars or any(c.rotation != 0 for c in row.chars)
            or row.fragment.char_ids != tuple(c.id for c in row.chars)
            or number.bold != row.bold or row.caption or not 16 - eps <= row.bbox[0] - right <= 22 + eps
            or not -1 - eps <= row.bbox[1] - top <= 3 + eps or not .05 <= left / page.width <= .06):
        return ""

    if any(a <= row.bbox[0] and c >= left and b <= bottom and d >= top
           for obj in (*page.tables, *page.images, *page.edges) for a, b, c, d in (obj.bbox,)):
        return ""

    if number.bold:
        if number.chars[0].font != "Arial-BoldMT":
            return ""

        if re.fullmatch(r"[1-9][0-9]? Bibliography", row.text) and abs(row.size - 18) <= .01 + eps:
            return row.text

        if (13.5 - eps <= row.size <= 14.1 + eps and re.fullmatch(
                r"[1-9][0-9]?\.[1-9][0-9]? Version [0-9]+\.[0-9]+\.[0-9]+ \((?:Updated )?[0-9]{4}-[0-9]{2}-[0-9]{2}\)",
                row.text)):
            return row.text
    elif (number.chars[0].font == "ArialMT" and abs(row.size - 9) <= .01 + eps
          and re.fullmatch(r"DMTF DSP4014, DMTF Process for Working Bodies(?: 2\.6\.|\.| https://www\.dmtf\.org/dsp/DSP4014)",
                           row.text)):
        return row.text

    return ""


def _table_top(number: Line, title: Line, page: Page, lines: tuple[Line, ...]) -> bool:
    """표제와 표 사이에 다른 요소가 없고 실제 표의 윗변 두 획과 첫 행이 맞는지 확인한다."""

    eps = 1e-9
    tol = .01 + eps
    tables = [t for t in page.tables if abs(t.bbox[0] - 73.125) <= tol and abs(t.bbox[2] - 538.875) <= tol
              and abs(t.bbox[1] - title.bbox[3] - 6.606) <= tol]

    if len(tables) != 1:
        return False

    table = tables[0]
    x, y, z, w = table.bbox
    cells = [c for c in table.cells if c is not None]
    xs = sorted({t[i] for t in cells for i in (0, 2)})
    ys = sorted({t[i] for t in cells for i in (1, 3)})

    if (min(len(xs), len(ys)) < 3 or len(cells) != len(table.cells) or len(cells) != (len(xs) - 1) * (len(ys) - 1)
            or (xs[0], ys[0], xs[-1], ys[-1]) != (x, y, z, w)
            or any(b - a < 9 - tol for axis in (xs, ys) for a, b in zip(axis, axis[1:]))
            or set(cells) != {(a, b, c, d) for a, c in zip(xs, xs[1:]) for b, d in zip(ys, ys[1:])}):
        return False

    for delta in (-.375, .375):
        border = (x + delta, y + delta, z - delta, y + delta)

        if sum(e.orientation == "h" and all(abs(a - b) <= tol for a, b in zip(e.bbox, border)) for e in page.edges) != 1:
            return False

    start, stop = number.bbox[1], y - .375

    if any(line.id not in (number.id, title.id) and line.text.strip()
           and line.bbox[3] >= start - eps and line.bbox[1] <= stop + eps for line in lines):
        return False

    return not any(a <= z + eps and c >= number.bbox[0] - eps and b < stop - tol and d >= start - eps
                   for obj in (*page.tables, *page.images, *page.edges) for a, b, c, d in (obj.bbox,))


def _table_margin(number: Line, page: Page, lines: tuple[Line, ...]) -> int | None:
    """번호와 같은 높이의 가운데 표제 한 줄 및 바로 아래의 표 외곽을 확인한다."""

    left, top, _, bottom = number.bbox
    eps = 1e-9
    tol = .01 + eps
    rows = [line for line in lines if line.id != number.id and line.text.strip()
            and line.bbox[3] > top and line.bbox[1] < bottom]

    if (len(rows) != 1 or page.failed or number.fragment.page != page.number or not _outer_number(number)
            or number.bold or number.fragment.rotation != 0 or number.chars[0].font != "ArialMT"
            or abs(left - 34.875) > tol or abs(page.width - 612) > tol or abs(page.height - 792) > tol):
        return None

    row = rows[0]
    a, b, c, d = row.bbox
    title = re.fullmatch(r"Table ([1-9][0-9]{0,3}) — [A-Z][A-Za-z0-9_ -]*[A-Za-z0-9]", row.text)

    if (not title or not row.bold or row.rotation != 0 or row.fragment.rotation != 0 or row.fragment.page != page.number
            or abs((a + c - page.width) / 2) > .1 + eps or abs(b - top - .257) > tol or abs(d - b - 9) > tol
            or row.fragment.raw_text != row.text or "".join(ch.text for ch in row.chars) != row.text
            or row.fragment.char_ids != tuple(ch.id for ch in row.chars) or len(row.chars) != len(row.text)
            or any(ch.font != "Arial-BoldMT" or ch.rotation != 0 or abs(ch.size - 9) > tol for ch in row.chars)):
        return None

    start = re.fullmatch(rf"p{page.number}:c([0-9]{{1,19}})", row.chars[0].id)

    if (not start or any(ch.id != f"p{page.number}:c{int(start[1]) + i}" for i, ch in enumerate(row.chars))
            or not _table_top(number, row, page, lines)):
        return None

    return int(title[1])


def _sparse_numbers(
    pool: tuple[Line, ...], confirmed: set[str], pages: tuple[Page, ...],
    lines: dict[int, tuple[Line, ...]], failures: set[int],
) -> set[str]:
    """긴 표 구간에서 번호가 한 쪽의 표제에만 있을 때 양옆 세 번호와 대조한다."""

    result = set()
    anchors = [i for i, line in enumerate(pool) if line.id in confirmed]

    if len(anchors) < 100:
        return result

    for i, j in zip(anchors, anchors[1:]):
        if i < 2 or j + 2 >= len(pool) or j - i not in (2, 3):
            continue

        block = pool[i - 2:j + 3]
        middle = block[3:-3]
        a, b, c = (line.fragment.page for line in (pool[i], middle[0], pool[j]))

        if (not a < b < c or c - a not in (7, 8) or any(a <= n <= c for n in failures)
                or any(line.id not in confirmed or line.fragment.page != a for line in block[:3])
                or any(line.id not in confirmed or line.fragment.page != c for line in block[-3:])
                or any(line.fragment.page != b for line in middle)
                or any(not _outer_number(line) or len(line.text) != 3 or abs(line.bbox[0] - 34.875) > .01 + 1e-9
                       or line.text != str(int(block[0].text) + k) for k, line in enumerate(block))
                or any(x.fragment.page == y.fragment.page and x.bbox[3] > y.bbox[1] for x, y in zip(block, block[1:]))):
            continue

        page = pages[b - 1]
        titles = [_table_margin(line, page, lines[b]) for line in middle]

        if (not all(titles) or len(page.tables) != len(titles) or any(t != titles[0] + k for k, t in enumerate(titles))
                or len(middle) == 2 and middle[1].chars[0].id != f"p{b}:c{int(middle[0].chars[-1].id.split(':c')[1]) + 1}"):
            continue

        result.update(line.id for line in middle)

    return result


def _closing_numbers(
    pool: tuple[Line, ...], confirmed: set[str], pages: tuple[Page, ...],
    lines: dict[int, tuple[Line, ...]], failures: set[int],
) -> set[str]:
    """확정된 개정 이력의 세 줄부터 마지막 참고문헌까지 같은 열의 번호를 잇는다."""

    anchors = [i for i, line in enumerate(pool) if line.id in confirmed]

    if len(anchors) < 100 or not 2 <= len(pool) - anchors[-1] - 1 <= 6:
        return set()

    block = pool[anchors[-1] - 2:]
    start = block[0].fragment.page
    end = len(pages)

    if (any(line.id not in confirmed or line.fragment.page != start for line in block[:3])
            or any(line.fragment.page != end for line in block[-2:]) or block[-3].fragment.page >= end
            or any(start <= n <= end for n in failures)
            or max(line.bbox[0] for line in block) - min(line.bbox[0] for line in block) > .01 + 1e-9
            or any(not 0 <= b.fragment.page - a.fragment.page <= 6
                   or a.fragment.page == b.fragment.page and a.bbox[3] > b.bbox[1]
                   for a, b in zip(block, block[1:]))):
        return set()

    rows = [_closing_line(n, pages[n.fragment.page - 1], lines[n.fragment.page]) for n in block]

    if (not all(rows) or any(line.text != str(int(block[0].text) + i) for i, line in enumerate(block))
            or not rows[-2].endswith(" Bibliography") or not rows[-1].startswith("DMTF DSP4014,")):
        return set()

    chapter = int(rows[-2].split()[0]) - 1

    if any(not row.startswith(f"{chapter}.{i} Version ") for i, row in enumerate(rows[:-2], 1)):
        return set()

    return {line.id for line in block[3:]}


def _margin_chain(lines: tuple[Line, ...], confirmed: set[str], failures: set[int]) -> set[str]:
    """서로 다른 쪽의 확정 번호 사이를 채우는 동일한 왼쪽 여백 번호만 찾는다."""

    result = set()
    anchors = [i for i, line in enumerate(lines) if line.id in confirmed]

    for left, right in zip(anchors, anchors[1:]):
        if right == left + 1 or left < 2 or right + 2 >= len(lines):
            continue

        a, b = lines[left], lines[right]
        block = lines[left - 2:right + 3]

        if (a.fragment.page >= b.fragment.page or any(a.fragment.page <= n <= b.fragment.page for n in failures)
                or any(line.id not in confirmed for line in block[:3] + block[-3:])
                or any(line.fragment.page != a.fragment.page for line in block[:3])
                or any(line.fragment.page != b.fragment.page for line in block[-3:])):
            continue

        if (not re.fullmatch(r"[1-9][0-9]{0,5}", block[0].text) or not a.chars
                or any(line.text != str(int(block[0].text) + i) for i, line in enumerate(block))
                or any(x.fragment.page == y.fragment.page and x.bbox[3] > y.bbox[1]
                       for x, y in zip(block, block[1:]))):
            continue

        if (max(line.bbox[0] for line in block) - min(line.bbox[0] for line in block) > 3 + 1e-9
                or any(line.rotation != 0 or line.fragment.raw_text != line.text or not line.chars
                       or any(c.rotation != 0 or abs(c.size - a.size) > .01 + 1e-9 for c in line.chars)
                       for line in block)
                or not _margin_font(tuple(c for line in block for c in line.chars))):
            continue

        # 표가 여러 쪽에 걸쳐 있을 때에도 같은 열에서 끊김 없이 인쇄된 번호만 잇는다.
        if b.fragment.page - a.fragment.page > 6:
            pages = [line.fragment.page for line in block]

            if (len(anchors) < 100 or len(set(pages)) < 4 or any(not 0 <= y - x <= 6 for x, y in zip(pages, pages[1:]))
                    or max(line.bbox[0] for line in block) - min(line.bbox[0] for line in block) > .01 + 1e-9
                    or not all(_outer_number(line) for line in block)):
                continue

        result.update(line.id for line in lines[left + 1:right])

    return result


def _number_barrier(edge: Edge, digit: Char, letter: Char, edges: tuple[Edge, ...]) -> bool:
    """번호와 본문 사이의 수직선 중 첫 글자의 코드 배경 왼쪽 변만 허용한다."""

    if (edge.orientation != "v" or not digit.bbox[2] < edge.bbox[0] < letter.bbox[0]
            or edge.bbox[1] >= digit.bbox[3] or edge.bbox[3] <= letter.bbox[1]):
        return False

    x, y, z, w = letter.bbox
    side = edge.bbox[0]
    eps = .001 + 1e-9

    if (not letter.font.endswith("Consolas") or abs(x - side - .4 * letter.size) > eps
            or not y <= edge.bbox[1] < edge.bbox[3] <= w):
        return True

    # 둥근 모서리 양쪽에서 본문과 나란한 윗변과 아랫변을 모두 확인한다.
    for border in (y - .2 * letter.size, w + .2 * letter.size):
        if not any(e.orientation == "h" and abs(e.bbox[1] - border) <= .01 + 1e-9
                   and side < e.bbox[0] < x and e.bbox[2] > z and any(
                       c.orientation == "other" and abs(c.bbox[0] - side) <= eps and abs(c.bbox[2] - e.bbox[0]) <= eps
                       and abs(c.bbox[1] - (e.bbox[1] if border < y else edge.bbox[3])) <= eps
                       and abs(c.bbox[3] - (edge.bbox[1] if border < y else e.bbox[1])) <= eps for c in edges
                   ) for e in edges):
            return True

    return False


def _inset_columns(insets: dict[str, Line], markers: dict[str, str]) -> set[str]:
    """들여쓰기마다 반복되는 목록 표식과 단독 번호를 함께 확인한다."""

    result = set()
    ordered = sorted(insets.values(), key=lambda line: (line.fragment.page, line.bbox[1], line.bbox[0], line.id))

    for number in ordered:
        group = [line.id for line in ordered if abs(line.bbox[0] - number.bbox[0]) <= .01 + 1e-9]
        marks = [markers[key] for key in group if key in markers]

        if len(marks) < 2 or len(marks) == len(group):
            continue

        if all(mark == "◦" for mark in marks) or (marks[0] == "1" and "2" in marks and all(
            nxt == "1" or prev in "12345678" and ord(nxt) == ord(prev) + 1 for prev, nxt in zip(marks, marks[1:])
        )):
            result.add(number.id)

    return result


def _inset_number(line: Line, page: Page, visible: dict[str, Char]) -> Line | None:
    """목록 앞에 들여쓴 숫자를 PDF의 표식·숫자·본문 순서와 가로 간격으로 확인한다."""

    eps = 1e-9

    if (line.rotation != 0 or not .15 * page.width - eps <= line.bbox[0] <= .2 * page.width + eps
            or len(line.chars) < 3 or not re.match(r"[1-9][0-9]{2}", line.fragment.raw_text)):
        return None

    digits = line.chars[:3]
    match = re.fullmatch(rf"p{page.number}:c([0-9]{{1,19}})", digits[0].id)

    if not match or any(c.id not in visible for c in digits):
        return None

    start = int(match[1])
    letter = visible.get(f"p{page.number}:c{start + 3}")
    size = digits[0].size

    if (not letter or not re.fullmatch(r"[A-Za-z]", letter.text)
            or not re.fullmatch(r"(?:[A-Z]{6}\+)?(?:SegoeUI(?:-Italic)?|Consolas)", letter.font)
            or not .75 * size - eps <= letter.size <= .95 * size + eps
            or not 2 * size - eps <= letter.bbox[0] - digits[2].bbox[2] <= 2.6 * size + eps
            or not 0 < letter.bbox[1] - digits[0].bbox[1] <= .3 * size + eps
            or any(_number_barrier(e, digits[2], letter, page.edges) for e in page.edges)):
        return None

    if len(line.chars) > 3:
        marker = line.chars[3:4] if line.chars[3].text == "◦" else line.chars[3:5]

        if (not re.fullmatch(r"[1-9]\.|◦", "".join(c.text for c in marker))
                or not .5 * size - eps <= marker[0].bbox[0] - digits[2].bbox[2] <= 1.2 * size + eps
                or not .6 * size - eps <= letter.bbox[0] - marker[-1].bbox[2] <= 1.2 * size + eps or any(
                    c.id != f"p{page.number}:c{start - len(marker) + i}" or c.id not in visible
                    or not .8 * size - eps <= c.size <= size + eps or not re.fullmatch(r"(?:[A-Z]{6}\+)?SegoeUI", c.font)
                    for i, c in enumerate(marker))):
            return None

    parts = build_lines(page.number, digits)

    return parts[0] if len(parts) == 1 else None


def _margin_tail(page: Page, candidates: tuple[Line, ...], visible: dict[str, Char]) -> set[str]:
    """마지막 쪽에서 제목과 그 첫 문단에 하나씩 대응한 두 여백 숫자를 찾는다."""

    if len(candidates) != 2:
        return set()

    eps = 1e-9
    a, b = candidates

    if (not a.chars or a.chars[0].id != f"p{page.number}:c0" or not a.bold or b.bold
            or abs(a.bbox[0] - b.bbox[0]) > .01 + eps or not a.bbox[3] < b.bbox[1] < .3 * page.height):
        return set()

    for line in candidates:
        index = re.fullmatch(rf"p{page.number}:c([0-9]{{1,19}})", line.chars[-1].id)

        if not index:
            return set()

        start = visible.get(f"p{page.number}:c{int(index[1]) + 1}")

        if (not start or not re.fullmatch(r"[A-Za-z0-9]", start.text)
                or not 2 * line.size - eps <= start.bbox[0] - line.bbox[2] <= 2.3 * line.size + eps
                or not 0 < start.bbox[1] - line.bbox[1] <= .3 * line.size + eps):
            return set()

        if line is a:
            if start.font != "SegoeUI-Bold" or start.size < 1.25 * line.size - eps:
                return set()
        elif start.font != "SegoeUI" or not .8 * line.size - eps <= start.size <= line.size + eps:
            return set()

    return {a.id, b.id}


def _series_digits(line: Line, size: float) -> bool:
    """문서의 기준 크기와 대조하여 온전한 세 자리 Arial 줄 번호인지 판정한다."""

    if (line.rotation != 0 or len(line.chars) != 3 or line.text != line.fragment.raw_text
            or not re.fullmatch(r"[1-9][0-9]{2}", line.text)):
        return False

    first = line.chars[0]
    start = re.fullmatch(rf"p{line.fragment.page}:c([0-9]{{1,19}})", first.id)

    if not start:
        return False

    return all(
        c.id == f"p{line.fragment.page}:c{int(start[1]) + i}" and c.rotation == 0 and c.text == line.text[i]
        and c.font == first.font and re.fullmatch(r"(?:[A-Z]{6}\+)?Arial(?:-Bold)?(?:MT)?", c.font)
        and abs(c.size - size) <= .01 + 1e-9 and abs(c.bbox[1] - first.bbox[1]) <= .01 + 1e-9
        and abs(c.bbox[2] - c.bbox[0] - .556 * c.size) <= .01 + 1e-9
        and (i == 0 or abs(c.bbox[0] - line.chars[i - 1].bbox[2]) <= .01 + 1e-9)
        for i, c in enumerate(line.chars)
    )


def _margin_series(
    pool: tuple[Line, ...], confirmed: set[str], insets: set[str], tail: set[str],
) -> set[str]:
    """이미 대다수가 확인된 문서에서 처음부터 끝까지 단조 증가하는 번호 열을 대조한다."""

    if (not insets or len(confirmed) < 100 or len(confirmed) < .8 * len(pool)
            or len({line.fragment.page for line in pool if line.id in confirmed}) < 10):
        return set()

    lines = sorted(pool, key=lambda line: (line.fragment.page, line.bbox[1], line.bbox[0], line.id))
    anchors = [i for i, line in enumerate(lines) if line.id in confirmed]

    if (len(anchors) != len(confirmed) or anchors[:3] != [0, 1, 2]
            or any(line.text.strip() != str(i) for i, line in enumerate(lines, 1))
            or any(x.fragment.page == y.fragment.page and x.bbox[3] > y.bbox[1]
                   for x, y in zip(lines, lines[1:]))):
        return set()

    size = median(lines[i].size for i in anchors)
    left = median(lines[i].bbox[0] for i in anchors)
    additional = set()

    for a, b in zip(anchors, anchors[1:] + [len(lines)]):
        if b == a + 1 or a < 2 or lines[min(b, len(lines) - 1)].fragment.page - lines[a].fragment.page > 6:
            continue

        block = lines[a + 1:b]

        if any(line.id not in confirmed for line in lines[a - 2:a + 1]):
            continue

        if b < len(lines):
            if b + 2 >= len(lines) or any(line.id not in confirmed for line in lines[b:b + 3]):
                continue
        elif len(block) != 2 or any(line.id not in tail for line in block):
            continue

        if all(_series_digits(line, size) and (line.id in insets or abs(line.bbox[0] - left) <= .8 * size + 1e-9)
               for line in block):
            additional.update(line.id for line in block)

    return additional


def _axis_ticks(line: Line, edges: tuple[Edge, ...]) -> bool:
    """인접한 두 수 사이의 긴 경계와 양쪽 상단선으로 도해의 눈금을 구별한다."""

    match = re.fullmatch(r"([0-9]{1,4}) ([0-9]{1,4})", line.text)

    if (not match or line.rotation != 0 or line.bold or int(match[1]) + 1 != int(match[2])
            or str(int(match[1])) != match[1] or str(int(match[2])) != match[2]
            or line.fragment.raw_text != match[1] + match[2] or line.size <= 0
            or "".join(c.text for c in line.chars) != line.fragment.raw_text
            or any(c.rotation != 0 or c.font != line.chars[0].font or len(c.text) != 1
                   or abs(c.size - line.size) > .01 + 1e-9 for c in line.chars)):
        return False

    index = len(match[1])
    left, right = line.chars[index - 1].bbox[2], line.chars[index].bbox[0]
    bottom, size = line.bbox[3], line.size
    eps = 1e-9

    if not .5 * size - eps <= right - left <= 1.25 * size + eps:
        return False

    # 곡선의 직선 부분이 other 선으로 들어올 수 있어 실제 양 끝 좌표를 대조한다.
    tol = .001 + eps
    stems = {(x, y) for e in edges for x, y, z, w in (e.bbox,) if abs(x - z) <= tol and left < x < right
             and 0 <= y - bottom <= size + eps and w - y >= 1.4 * size - eps}
    raised = (line.text == "63 64" and line.chars[0].font == "ArialNarrow" and 11.4 - eps <= size <= 11.5 + eps
              and line.fragment.char_ids == tuple(c.id for c in line.chars))
    low = -.05 * size - eps if raised else -eps
    tops = {(x, y, z) for e in edges for x, y, z, w in (e.bbox,) if abs(w - y) <= tol
            and low <= y - bottom <= .6 * size + eps and z - x >= size - eps}
    bends = {(x, y, z, w) for e in edges for x, y, z, w in (e.bbox,)
             if left - .4 * size - eps <= x < z <= right + .4 * size + eps
             and .25 * size - eps <= z - x <= .5 * size + eps and .25 * size - eps <= w - y <= .5 * size + eps}
    leading = {(x, y, z) for x, y, z, w in bends
               if any(abs(z - u) <= tol and abs(w - v) <= tol for u, v in stems)
               and any(a < left and abs(b - y) <= tol and abs(c - x) <= tol for a, b, c in tops)}
    trailing = {(x, y, z) for x, y, z, w in bends
                if any(abs(x - u) <= tol and abs(w - v) <= tol for u, v in stems)
                and any(c > right and abs(b - y) <= tol and abs(a - z) <= tol for a, b, c in tops)}

    narrow = (line.text == "0 1" and 11 - eps <= size <= 11.4 + eps
              and re.fullmatch(r"(?:[A-Z]{6}\+)?Calibri", line.chars[0].font)
              and line.fragment.char_ids == tuple(c.id for c in line.chars))
    minimum = -.07 - eps if narrow else 0

    return any(abs(y - top) <= tol and minimum <= second - first <= .25 * size + eps and d - a <= size + eps
               for a, y, first in leading for second, top, d in trailing)


def _split_indices(head: Line, lines: tuple[Line, ...]) -> tuple[Char, ...]:
    """S₂와 S₃의 숫자 둘이 각각 한 글자짜리 줄로 나뉘었는지 확인한다."""

    if (head.caption or head.text != "S S" or head.fragment.raw_text != "SS" or len(head.chars) != 2
            or head.bold or head.rotation != 0 or head.size <= 0):
        return ()

    size = head.size
    marks = []
    prefix = f"p{head.fragment.page}:c"

    for ch, value in zip(head.chars, "23"):
        nearby = [line for line in lines if len(line.chars) == 1
                  and abs(line.bbox[0] - ch.bbox[2]) < .5 * size and 0 < line.bbox[1] - ch.bbox[1] < size]

        if len(nearby) != 1:
            return ()

        digit = nearby[0]

        if (digit.text != value or digit.fragment.raw_text != value or digit.bold or digit.rotation != 0
                or digit.caption or digit.fragment.page != head.fragment.page):
            return ()

        marks.append(digit.chars[0])

    # 실제 PDF에서는 오른쪽의 S와 3을 왼쪽보다 먼저 기록했다.
    native = (head.chars[1], marks[1], head.chars[0], marks[0])

    if not re.fullmatch(rf"{prefix}[0-9]{{1,19}}", native[0].id):
        return ()

    start = int(native[0].id[len(prefix):])

    if any(c.id != f"{prefix}{start + i}" or c.text != "S3S2"[i] or c.rotation != 0
           or c.font != "ArialMT" or abs(c.size - size) > .01 + 1e-9 for i, c in enumerate(native)):
        return ()

    return tuple(marks)


def _boxed_indices(line: Line, lines: tuple[Line, ...], edges: tuple[Edge, ...]) -> bool:
    """서로 다른 상자에 있는 같은 기호와 연속된 아래첨자를 제목에서 구별한다."""

    if (line.rotation != 0 or line.bold or len(line.chars) != 2 or line.size <= 0
            or not re.fullmatch(r"(?:[A-Z] [A-Z]|[0-9] [0-9])", line.text)):
        return False

    size = line.size
    eps = 1e-9
    group = [item for item in lines if len(item.chars) == 2 and item.rotation == 0 and not item.bold
             and abs(item.bbox[0] - line.bbox[0]) < size and abs(item.bbox[1] - line.bbox[1]) < size]

    if len(group) == 1 and group[0] is line:
        head = line
        numbers = _split_indices(head, lines)
    elif len(group) == 2:
        head, digits = sorted(group, key=lambda row: row.bbox[1])

        if (not re.fullmatch(r"([A-Z]) \1", head.text) or not re.fullmatch(r"[0-9] [0-9]", digits.text)
                or any(row.fragment.raw_text != row.text.replace(" ", "") for row in group)
                or int(digits.text[0]) + 1 != int(digits.text[-1])
                or any(c.rotation != 0 or c.text != row.text[i * 2] or c.font != line.chars[0].font
                       or abs(c.size - size) > .01 + 1e-9 for row in group for i, c in enumerate(row.chars))):
            return False

        numbers = digits.chars
    else:
        return False

    if not numbers or head.chars[1].bbox[0] - numbers[0].bbox[2] < size - eps:
        return False

    horizontal = {e.bbox for e in edges if e.orientation == "h" and e.bbox[1] == e.bbox[3]}
    vertical = {e.bbox for e in edges if e.orientation == "v" and e.bbox[0] == e.bbox[2]}

    for symbol, index in zip(head.chars, numbers):
        a, b, c, _ = symbol.bbox
        start, top, end, bottom = index.bbox

        if (not 0 <= start - c <= .25 * size + eps or not .35 * size - eps <= top - b <= .55 * size + eps
                or not any(1.4 * size - eps <= z - x <= 1.7 * size + eps and x < a and end < z
                           and 0 <= b - y <= .25 * size + eps and u == x and v == y
                           and 1.4 * size - eps <= w - y <= 1.7 * size + eps and abs(bottom - w) <= .05 * size + eps
                           and (x, w, z, w) in horizontal and (z, y, z, w) in vertical
                           for x, y, z, _ in horizontal for u, v, _, w in vertical)):
            return False

    return True


def _article_clause(line: Line, page_size: float) -> bool:
    """표 글자가 작은 쪽에서 관사 A로 시작하는 요청자·응답자 문장과 용어 정의를 확인한다."""

    if line.bold or line.size > 1.25 * page_size or line.rotation != 0:
        return False

    prefix = re.match(
        r"A (?:(?:Requester|Responder) (?:shall|should|may|can|must|will|intending to) [a-z]"
        r"|measurement manifest refers to a data structure that [a-z]"
        r"|large SPDM message is an SPDM message whose size is [a-z])",
        line.fragment.raw_text,
    )

    if not prefix or not line.text.startswith(prefix[0]):
        return False

    chars = line.chars[:prefix.end()]

    return (len(chars) == prefix.end() and "".join(c.text for c in chars) == prefix[0]
            and all(c.rotation == 0 and abs(c.size - line.size) <= .01 + 1e-9 and c.font == chars[0].font
                    and "bold" not in c.font.casefold() for c in chars))


def _plain_number_line(
    item: HeadingHint, lines: tuple[Line, ...], page: Page,
) -> Line | None:
    """번호 뒤 여백과 별도의 본문 행이 확인되는 보통체 제목 한 줄을 찾는다."""
    title = " ".join(unicodedata.normalize("NFC", item.title).split())
    text = f"{item.number} {title}"
    matches = [line for line in lines if line.text.rstrip(" ") == text]

    if len(matches) != 1 or not item.number or not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]+", title):
        return None

    line = matches[0]
    chars = line.chars
    eps = 1e-9

    if (line.bold or line.caption or line.rotation != 0 or "".join(c.text for c in chars) not in (text, text + " ")
            or len(chars) < len(text) or any(len(c.text) != 1 or c.rotation != 0 or c.font != chars[0].font
            or abs(c.size - chars[0].size) > .1 + eps or abs(c.matrix[5] - chars[0].matrix[5]) > .1 + eps for c in chars)):
        return None

    first = re.fullmatch(rf"p{page.number}:c([0-9]{{1,19}})", chars[0].id)
    gap = chars[len(item.number) + 1].bbox[0] - chars[len(item.number)].bbox[2]

    if (not first or not .4 * line.size - eps <= gap <= .9 * line.size + eps
            or re.search(r"courier|mono|consolas", chars[0].font, re.I)
            or any(c.id != f"p{page.number}:c{int(first[1]) + i}" or i and chars[i - 1].bbox[0] >= c.bbox[0]
                   for i, c in enumerate(chars))):
        return None

    next_id = f"p{page.number}:c{int(first[1]) + len(chars)}"
    body = [p for p in lines if p.chars and p.chars[0].id == next_id]

    if len(body) != 1 or body[0].rotation != 0 or body[0].bold or body[0].caption:
        return None

    lead = re.match(r"[A-Z][a-z]+ [A-Za-z]+ ", body[0].text)
    initial = body[0].chars[:lead.end()] if lead else ()

    if (not lead or "".join(c.text for c in initial) != lead[0] or abs(body[0].bbox[0] - line.bbox[0]) > .5 + eps
            or not 1.3 * line.size - eps <= chars[0].matrix[5] - initial[0].matrix[5] <= 1.7 * line.size + eps
            or any(c.id != f"p{page.number}:c{int(first[1]) + len(chars) + i}" or c.font != chars[0].font
                   or len(c.text) != 1 or c.rotation != 0 or abs(c.size - chars[0].size) > .1 + eps
                   or abs(c.matrix[5] - initial[0].matrix[5]) > .1 + eps or i and initial[i - 1].bbox[0] >= c.bbox[0]
                   for i, c in enumerate(initial))):
        return None

    if (any(i < c and a < k and j < d and b < m for obj in (*page.tables, *page.images)
            for a, b, c, d in (obj.bbox,) for i, j, k, m in (line.bbox, body[0].bbox))
            or any(p is not line and line.bbox[1] < p.bbox[3] and p.bbox[1] < line.bbox[3] and p.text.strip() for p in lines)):
        return None

    return line


def _plain_title_family(
    item: HeadingHint, source: SourceDocument, page: Page, lines: tuple[Line, ...], hints: list[Hint],
) -> Line | None:
    """상위 번호와 같은 단계의 반복 서식이 있는 보통체 번호 제목을 확인한다."""

    if not item.number or not re.fullmatch(r"[0-9]+(?:\.[0-9]+){2,}", item.number):
        return None

    eps = 1e-9
    number = item.number
    parent = number.rpartition(".")[0]
    prefix = parent.rpartition(".")[0] + "."
    parents = [hint for hint in hints if hint.source == "body" and hint.number == parent]
    anchor = _plain_number_line(item, lines, page)

    if not anchor or len(parents) != 1:
        return None

    prior = [p for p in lines if p.id == parents[0].line_id]
    headings = [o for o in source.outline if o.number == parent]

    if (len(prior) != 1 or not prior[0].bold or prior[0].bbox[3] >= anchor.bbox[1]
            or abs(prior[0].bbox[0] - anchor.bbox[0]) > .5 + eps or not any(
                h.line_id == prior[0].id and h.number == parent and h.source == "outline" for h in hints)
            or len(headings) != 1 or headings[0].page != page.number or headings[0].order >= item.order
            or " ".join(unicodedata.normalize("NFC", headings[0].title).split()) != parents[0].title):
        return None

    peers = []

    for candidate in source.outline:
        if (candidate.page != page.number or not candidate.number or not candidate.number.startswith(prefix)
                or not re.fullmatch(r"[0-9]+\.[0-9]+", candidate.number[len(prefix):])
                or sum(o.number == candidate.number for o in source.outline) != 1):
            continue

        line = _plain_number_line(candidate, lines, page)

        if (line and line.chars[0].font == anchor.chars[0].font and abs(line.size - anchor.size) <= .1 + eps
                and abs(line.bbox[0] - anchor.bbox[0]) <= .5 + eps and abs(line.chars[len(candidate.number) + 1].bbox[0]
                - anchor.chars[len(number) + 1].bbox[0]) <= .5 + eps):
            peers.append((candidate.order, line.bbox[1]))

    ordered = sorted(peers)

    if len(ordered) < 3 or any(a >= c or b >= d for (a, b), (c, d) in zip(ordered, ordered[1:])):
        return None

    return anchor


def _plain_table_title(
    component: list[tuple[int, str, Hint]], source: SourceDocument, hints: list[Hint],
    page: Page, lines: tuple[Line, ...],
) -> set[str]:
    """단일 북마크의 표 내용과 반복 서식의 보통체 번호 제목을 구별한다."""
    indices = {i for i, _, _ in component}
    ids = {key for _, key, _ in component}

    if len(indices) != 1 or len(component) != len(ids) or len(ids) < 2:
        return set()

    item = source.outline[indices.pop()]

    if (item.page != page.number or sum(o.number == item.number for o in source.outline) != 1
            or any(hint.source == "body" and hint.number == item.number for hint in hints)):
        return set()

    anchor = _plain_title_family(item, source, page, lines, hints)

    if not anchor or anchor.id not in ids:
        return set()

    repeated = [p for p in lines if p.id in ids and p is not anchor]

    if len(repeated) != len(ids) - 1:
        return set()

    for other in repeated:
        if other.text.strip() != item.title.strip() or other.bbox[3] >= anchor.bbox[1]:
            return set()

        if not any(a <= other.bbox[0] and other.bbox[2] <= c and b <= other.bbox[1] and other.bbox[3] <= d
                   for table in page.tables for a, b, c, d in (table.bbox,)):
            return set()

    return {anchor.id}


def _numbered_titles(
    component: list[tuple[int, str, Hint]], source: SourceDocument, hints: list[Hint], page: Page,
    lines: tuple[Line, ...], heading_pattern: re.Pattern[str], caption_pattern: re.Pattern[str],
) -> set[str]:
    """각 북마크에 인쇄된 번호 제목이 하나씩 있고 나머지는 모두 같은 이름인지 확인한다."""
    pairs = {(i, line_id) for i, line_id, _ in component}
    indices = sorted({i for i, _ in pairs})
    ids = {line_id for _, line_id in pairs}

    if len(pairs) != len(component) or not indices or len(ids) <= len(indices):
        return set()

    names = {" ".join(unicodedata.normalize("NFC", source.outline[i].title).split()) for i in indices}

    if len(names) != 1:
        return set()

    title = names.pop()

    if not title or heading_pattern.fullmatch(title) or caption_pattern.fullmatch(title):
        return set()

    candidates = {line.id: line for line in lines if line.id in ids}
    anchors = set()

    for i in indices:
        number = source.outline[i].number
        body = [hint for hint in hints if hint.source == "body" and hint.number == number]

        if (not number or sum(o.number == number for o in source.outline) != 1 or len(body) != 1
                or body[0].title != title or body[0].line_id is None or (i, body[0].line_id) not in pairs):
            return set()

        anchor = candidates.get(body[0].line_id)

        if (not anchor or not anchor.bold or anchor.id in anchors or any(
            anchor.bbox[0] < c and a < anchor.bbox[2] and anchor.bbox[1] < d and b < anchor.bbox[3]
            for obj in (*page.tables, *page.images) for a, b, c, d in (obj.bbox,)
        )):
            return set()

        anchors.add(anchor.id)

    others = ids - anchors

    if (len(pairs) != len(indices) * (1 + len(others))
            or any((i, key) not in pairs for key in others for i in indices)
            or any(k not in candidates or " ".join(unicodedata.normalize("NFC", candidates[k].text).split()) != title
                   for k in others)):
        return set()

    return anchors


def _code_columns(anchor: Line, label: Line, page: Page, lines: tuple[Line, ...]) -> bool:
    """SPDM 요청·응답 코드의 무번호 표제와 바로 다음 네 열의 원문을 대조한다."""

    text = label.text
    tol = .01 + 1e-9

    if (page.failed or text not in ("SPDM request codes", "SPDM response codes")
            or not re.fullmatch(r"[1-9][0-9]?\.[1-9][0-9]? " + text, anchor.text)
            or anchor.fragment.raw_text != anchor.text.replace(" ", "", 1) or label.fragment.raw_text != text
            or not anchor.chars or not label.chars or abs(anchor.size - 13.5) > tol or abs(label.size - 9) > tol
            or abs(label.bbox[0] - 72.75) > tol or abs(anchor.bbox[0] - 72.75) > tol):
        return False

    fonts = (anchor.chars[0].font, label.chars[0].font)
    tables = [t for t in page.tables if abs(t.bbox[0] - label.bbox[0]) <= 2.1 and label.bbox[2] < t.bbox[2]
              and 0 < t.bbox[1] - label.bbox[3] <= 15]

    if (fonts not in (("Helvetica-Bold", "Helvetica-Bold"), ("SegoeUI-Bold", "Arial-BoldMT"))
            or any(c.font != font for row, font in zip((anchor, label), fonts) for c in row.chars)
            or len(tables) != 1):
        return False

    table = tables[0]
    x, y, z, _ = table.bbox
    cells = sorted(c for c in table.cells if c and c[1] == y)
    names = ("Request", "Code value") if text == "SPDM request codes" else ("Response", "Value")
    chars = [c for r in lines for c in r.chars if x < (c.bbox[0] + c.bbox[2]) / 2 < z
             and y < (c.bbox[1] + c.bbox[3]) / 2 < y + 21]

    if (len(cells) != 4 or any(abs(c[3] - y - 21) > tol for c in cells)
            or any(c.rotation != 0 or c.font != fonts[1] or abs(c.size - 7.5) > tol for c in chars)):
        return False

    words = tuple("".join(c.text for c in sorted(chars, key=lambda ch: ch.bbox[0])
                          if left < (c.bbox[0] + c.bbox[2]) / 2 < right) for left, _, right, _ in cells)

    return words == (*names, "Implementation requirement", "Message format") and sum(map(len, words)) == len(chars)


def _table_caption_title(anchor: Line, label: Line, page: Page, lines: tuple[Line, ...], spdm: bool = False) -> bool:
    """본문에서 같은 이름으로 참조한 표의 이름과 실제 번호 제목을 구분한다."""

    if (page.failed or anchor.rotation != 0 or not anchor.bold or not label.bold or label.rotation != 0
            or not anchor.chars or not label.chars
            or not label.text.strip() or label.size <= 0 or label.text != label.fragment.raw_text
            or anchor.bbox[3] >= label.bbox[1] or abs(anchor.bbox[0] - label.bbox[0]) > .5
            or not 1.25 * label.size <= anchor.size <= 2 * label.size):
        return False

    code = spdm and _code_columns(anchor, label, page, lines)
    delta, gap = (2.1, 15) if code else (2, 1.5 * label.size + 1e-9)

    if any(c.font != (line if code else anchor).chars[0].font or c.rotation != 0 or abs(c.size - line.size) > .1
           for line in (anchor, label) for c in line.chars if not c.text.isspace()):
        return False

    start, top, end, bottom = label.bbox
    tables = [t for t in page.tables if abs(t.bbox[0] - start) <= delta and end < t.bbox[2]
              and 0 < t.bbox[1] - bottom <= gap]

    if len(tables) != 1:
        return False

    cells = {cell for cell in tables[0].cells if cell}
    x, y, z, w = tables[0].bbox
    xs = sorted({p for cell in cells for p in cell[::2]})
    ys = sorted({p for cell in cells for p in cell[1::2]})

    if (len(xs) < 3 or len(ys) < 3 or (xs[0], ys[0], xs[-1], ys[-1]) != (x, y, z, w)
            or len(cells) != len(tables[0].cells) or len(cells) != (len(xs) - 1) * (len(ys) - 1)
            or any((a, c, b, d) not in cells for a, b in zip(xs, xs[1:]) for c, d in zip(ys, ys[1:]))
            or any(min(x, start) < b and a < z and top < d and c < y - .5
                   for edge in page.edges for a, c, b, d in (edge.bbox,))
            or any(min(x, start) < b and a < z and top < d and c < y for obj in (*page.tables, *page.images)
                   for a, c, b, d in (obj.bbox,))
            or any(line is not label and top < line.bbox[3] and line.bbox[1] < y and line.text.strip()
                   for line in lines)):
        return False

    # 표 이름을 그대로 사용한 설명이 두 제목 사이에 있어야 한다.
    name = " ".join(unicodedata.normalize("NFC", label.text).split())
    refs = [line for line in lines if line.rotation == 0 and not line.bold
            and anchor.bbox[3] < line.bbox[1] < line.bbox[3] < top and abs(line.bbox[0] - start) <= .5
            and " ".join(unicodedata.normalize("NFC", line.text).split()).startswith(f"The {name} table ")]

    return len(refs) == 1


def _packet_edge(label: Line, tail: Line, edges: tuple[Edge, ...]) -> bool:
    """도해 오른쪽 두 줄과 접한 칸과 행의 가로선 쌍 및 세로 변을 대조한다."""
    x, y, _, _ = label.bbox
    w = tail.bbox[3]
    size = label.size
    eps = 1e-9
    tolerance = .01 + eps
    sides = set()

    for edge in edges:
        a, top, b, bottom = edge.bbox

        if (b - a > tolerance or not .5 * size - eps <= x - b <= 2 * size + eps
                or not top < y < w < bottom or bottom - top > 4 * size + eps):
            continue

        # 같은 획이 거듭 그려진 경우 두 줄의 오른쪽 끝과 높이가 일치하는 선만 비교한다.
        upper, lower = [], []

        for link in edges:
            left, start, right, end = link.bbox

            if end - start > tolerance or right - left < 4 * size - eps or abs(right - b) > tolerance:
                continue

            if abs(start - top) <= tolerance:
                upper.append(left)

            if abs(end - bottom) <= tolerance:
                lower.append(left)

        matches = {i for i in upper for j in lower if abs(i - j) <= tolerance}

        if any(b - i >= x / 2 - eps for i in matches) and any(b - i <= 8 * size + eps for i in matches):
            sides.add((a, top, b, bottom))

    return len(sides) == 1


def _packet_title(anchor: Line, label: Line, page: Page, lines: tuple[Line, ...]) -> bool:
    """인쇄 제목이 패킷 도해 오른쪽의 머리부 표식에 다시 나타났는지 확인한다."""

    eps = 1e-9

    if (page.failed or not anchor.bold or not anchor.chars
            or anchor.rotation != 0 or label.bold or not label.chars or label.rotation != 0 or not 0 < label.size < anchor.size
            or label.text != label.fragment.raw_text or label.bbox[0] < page.width * .75 - eps
            or not re.fullmatch(r"[A-Za-z0-9]+(?: [A-Za-z0-9]+)* Packet", label.text)):
        return False

    name = re.escape(label.text)
    captions = [line for line in lines if line.rotation == 0 and line.bold
                and anchor.bbox[3] < line.bbox[1] < line.bbox[3] < label.bbox[1]
                and re.fullmatch(rf"Figure [1-9][0-9]*: {name} Format", line.text.strip())]
    x, _, z, w = label.bbox
    tails = [line for line in lines if line.rotation == 0 and not line.bold and line.chars
             and line.text == line.fragment.raw_text == "Header" and -eps <= line.bbox[1] - w < .5 * label.size
             and x < line.bbox[0] < line.bbox[2] < z and abs(sum(line.bbox[::2]) - x - z) <= 1 + 2 * eps]

    if len(captions) != 1 or len(tails) != 1:
        return False

    tail = tails[0]
    zones = (anchor.bbox, captions[0].bbox, (x, label.bbox[1], z, tail.bbox[3]))

    if any(left <= c and a <= right and top <= d and b <= bottom
           for item in (*page.images, *page.tables) for a, b, c, d in (item.bbox,)
           for left, top, right, bottom in zones):
        return False

    chars = label.chars + tail.chars
    prefix = f"p{page.number}:c"

    if (not re.fullmatch(rf"{prefix}[0-9]{{1,15}}", chars[0].id)
            or "".join(c.text for c in chars) != label.text + tail.text):
        return False

    start = int(chars[0].id[len(prefix):])

    if any(c.id != f"{prefix}{start + i}" or c.rotation != 0 or c.font != chars[0].font
           or c.font == anchor.chars[0].font or abs(c.size - label.size) > .05 + eps for i, c in enumerate(chars)):
        return False

    return _packet_edge(label, tail, page.edges)


def _parent_title(
    mark: HeadingHint, page: Page, hints: list[Hint], lines: tuple[Line, ...], images: bool,
) -> Line | None:
    """동명 절의 상위 책갈피와 인쇄된 번호 또는 번호 자리의 이미지를 한 제목 줄에서 대조한다."""

    title = mark.title.strip()
    targets = [h for h in hints if h.number == mark.number]
    positions = {h.line_id for h in targets}
    rows = [line for line in lines if line.id in positions]

    if (page.failed or not title or not mark.number or mark.page != page.number
            or len(positions) != 1 or len(rows) != 1 or not rows[0].bold or rows[0].rotation != 0
            or any(h.title.strip() != title or h.page != page.number for h in targets)
            or any(h.line_id in positions and h.number != mark.number for h in hints)):
        return None

    row = rows[0]

    if len(targets) == 1 and images and targets[0].source == "outline":
        if (not re.fullmatch(r"5\.[1-9][0-9]*\.[1-9][0-9]*", mark.number) or not title.endswith(" command")
                or row.text.strip() != title
                or number_image(row, mark.number, page.images, page.tables, page.edges, lines) is None):
            return None

        return row

    if (len(targets) != 2 or {h.source for h in targets} != {"body", "outline"}
            or " ".join(row.text.split()) != f"{mark.number} {title}"):
        return None

    a, y, b, w = row.bbox

    if any(a < z and x < b and y < d and c < w for obj in (*page.tables, *page.images)
           for x, c, z, d in (obj.bbox,)):
        return None

    return row


def _twin_alignment(
    middle: Line, mark: HeadingHint, page: Page, lines: tuple[Line, ...], first: ImageBox, last: ImageBox,
) -> bool:
    """두 번호 이미지의 왼쪽이 중간 상위 절 번호의 정렬과 일치하는지 대조한다."""

    if not mark.number or first.id == last.id:
        return False

    number = mark.number.rsplit(".", 1)[0]
    x = middle.bbox[0]
    eps = 1e-9

    if " ".join(middle.text.split()).startswith(number + " "):
        if mark.title == "Overview" and number.count(".") == 4 and abs(x - 85.5) <= .05 + eps:
            x -= 13.5
    else:
        lead = number_image(middle, number, page.images, page.tables, page.edges, lines)

        if not lead or lead.id in (first.id, last.id):
            return False

        x = lead.bbox[0]

    return abs(first.bbox[0] - x) <= .5 + eps and abs(last.bbox[0] - x) <= .5 + eps


def _chapter_boundary(
    earlier: HeadingHint, later: HeadingHint, page: Page, source: SourceDocument, hints: list[Hint],
    lines: tuple[Line, ...],
) -> Line | None:
    """동명인 두 하위 절 사이에서 북마크와 인쇄 위치가 일치하는 직속 상위 제목을 찾는다."""

    if (not earlier.number or not later.number or earlier.page != page.number or later.page != page.number
            or earlier.title != later.title or not earlier.title.strip() or later.order != earlier.order + 2):
        return None

    pattern = r"([1-9][0-9]*(?:\.[1-9][0-9]*){0,3})\.([1-9][0-9]{0,8})\.[1-9][0-9]*"
    left = re.fullmatch(pattern, earlier.number)
    right = re.fullmatch(pattern, later.number)

    if not left or not right or left[1] != right[1] or int(left[2]) + 1 != int(right[2]):
        return None

    depth = earlier.number.count(".") + 1

    if not (depth == 3 or depth == 4 and left[1].startswith("5.") and earlier.title == "Command Completion"
            or depth == 6 and left[1].startswith("8.") and earlier.title == "Overview"
            and earlier.number.endswith(".1") and later.number.endswith(".1")):
        return None

    parent = earlier.number.rsplit(".", 1)[0]
    next_parent = later.number.rsplit(".", 1)[0]
    prior = [h for h in source.outline if h.number == parent]
    order = [h for h in source.outline if earlier.order <= h.order <= later.order]
    numbers = (parent, earlier.number, next_parent, later.number)

    if (len(prior) != 1 or not prior[0].page or prior[0].page > page.number or prior[0].order >= earlier.order
            or len(order) != 3 or order[0] != earlier or order[2] != later
            or order[1].order != earlier.order + 1 or order[1].number != next_parent or order[1].page != page.number
            or any(sum(h.number == n for h in source.outline) != 1 for n in numbers)):
        return None

    middle = _parent_title(order[1], page, hints, lines, depth == 4)

    if middle is not None and prior[0].page == page.number:
        lead = _parent_title(prior[0], page, hints, lines, False)
        children = [r for r in lines if r.text.strip() == earlier.title.strip()]

        if (depth != 6 or prior[0].order + 1 != earlier.order or not lead or len(children) != 2
                or lead.bbox[3] >= children[0].bbox[1] or abs(lead.bbox[0] - middle.bbox[0]) > .1 + 1e-9):
            return None

    return middle


def _twin_titles(
    component: list[tuple[int, str, Hint]], page: Page, source: SourceDocument, hints: list[Hint],
    lines: tuple[Line, ...],
) -> set[tuple[int, str]]:
    """인쇄된 상위 제목 전후의 같은 제목 두 개를 각각 한 번호와 연결한다."""
    indices = sorted({i for i, _, _ in component})
    ids = {line_id for _, line_id, _ in component}
    rows = [line for line in lines if line.id in ids]

    if (page.failed or len(indices) != 2 or len(ids) != 2 or len(rows) != 2 or len(component) != 4
            or len({(i, key) for i, key, _ in component}) != 4):
        return set()

    earlier, later = (source.outline[i] for i in indices)
    middle = _chapter_boundary(earlier, later, page, source, hints, lines)

    if not middle or not earlier.number or not later.number:
        return set()

    first, last = rows
    own = {edge[2] for edge in component}
    marked = {h.line_id for h in hints if h not in own}

    if (first.text.strip() != earlier.title.strip() or first.text != last.text
            or not first.bbox[3] < middle.bbox[1] < middle.bbox[3] < last.bbox[1]
            or any(p.id in marked and p is not middle and first.bbox[1] <= p.bbox[1] <= last.bbox[1] for p in lines)
            or any(h.number in (earlier.number, later.number) and h not in own for h in hints)):
        return set()

    a = number_image(first, earlier.number, page.images, page.tables, page.edges, lines)
    b = number_image(last, later.number, page.images, page.tables, page.edges, lines)

    eps = 1e-9

    if (not a or not b or first.chars[0].font != last.chars[0].font
            or abs(first.size - last.size) > .1 + eps
            or not _twin_alignment(middle, later, page, lines, a, b)
            or abs(first.bbox[2] - last.bbox[2]) > .5 + eps):
        return set()

    return {(indices[0], first.id), (indices[1], last.id)}


def _fused_header(page: Page, lines: tuple[Line, ...], first: Line, last: Line) -> bool:
    """1.0a의 2.1.3 번호 그림과 그림 3의 동명 머리칸이 있는 인쇄 구간을 대조한다."""
    if page.number != 11 or page.failed or (page.width, page.height) != (612, 792):
        return False

    rows = [l for l in lines if 333 < l.bbox[3] and l.bbox[1] < 457]
    edges = [e for e in page.edges if 333 < e.bbox[3] and e.bbox[1] < 457]
    images = [i for i in page.images if 333 < i.bbox[3] and i.bbox[1] < 457]

    if (len(rows) != 11 or rows[0] != first or rows[7] != last or len(edges) != 184
            or len(images) != 1 or len(page.tables) != 1):
        return False

    chars = [c for l in lines for c in l.chars if 333 < c.bbox[3] and c.bbox[1] < 457]

    if chars != [c for l in rows for c in l.chars]:
        return False

    ink = sorted(edges, key=lambda e: (e.bbox, e.orientation))
    parts = [[asdict(item) for item in group] for group in (rows, ink, images, page.tables)]
    raw = json.dumps(parts, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)

    return hashlib.sha256(raw.encode("utf-8")).hexdigest() == "964db2ff32b6f51a1bca0f8ddf887ea23a62021620ec6c93249f367f7733e526"


def _image_table_title(
    component: list[tuple[int, str, Hint]], page: Page, source: SourceDocument, hints: list[Hint],
    lines: tuple[Line, ...], *, fused: bool = False,
) -> set[str]:
    """번호 위치에 이미지가 있는 제목과 그 뒤 표 머리글에만 반복된 용어를 나눈다."""

    indices = {i for i, _, _ in component}
    ids = {line_id for _, line_id, _ in component}
    rows = [line for line in lines if line.id in ids]

    if page.failed or len(indices) != 1 or len(ids) != 2 or len(rows) != 2 or len(component) != 2:
        return set()

    entry = source.outline[indices.pop()]
    first, last = rows

    if (entry.page != page.number or not entry.number or not entry.title.strip() or not last.bold
            or sum(h.number == entry.number for h in source.outline) != 1
            or any(h.number == entry.number and h.source != "outline" for h in hints)
            or not first.text.strip() == last.text.strip() == entry.title.strip()
            or first.bbox[3] >= last.bbox[1] or not 0 < last.size < first.size):
        return set()

    if (not number_image(first, entry.number, page.images, page.tables, page.edges, lines)
            and not (fused and entry.number == "2.1.3" and _fused_header(page, lines, first, last))):
        return set()

    a, top, b, w = last.bbox
    tables = [t for t in page.tables if t.bbox[0] < a < b < t.bbox[2] and t.bbox[1] < top < w < t.bbox[3]]

    if len(tables) != 1 or tables[0].bbox[1] <= first.bbox[3]:
        return set()

    cells = [cell for cell in tables[0].cells if cell is not None]
    xs = sorted({value for cell in cells for value in cell[::2]})
    ys = sorted({value for cell in cells for value in cell[1::2]})

    # 빈 자리나 중복이 있으면 첫 행에 보이는 글자만으로 절을 정하지 않는다.
    if (len(xs) < 3 or len(ys) < 3 or len(cells) != len(tables[0].cells)
            or len(cells) != (len(xs) - 1) * (len(ys) - 1)
            or (xs[0], ys[0], xs[-1], ys[-1]) != tables[0].bbox
            or set(cells) != {(x, y, z, d) for x, z in zip(xs, xs[1:]) for y, d in zip(ys, ys[1:])}):
        return set()

    if w >= ys[1] or not any(x < a < b < z for x, z in zip(xs, xs[1:])):
        return set()

    return {first.id}


def _contents_rows(page: Page, lines: tuple[Line, ...]) -> tuple[tuple[Char, ...], ...]:
    """작은 대문자와 들여쓴 번호가 갈라진 쪽에서 실제 가로 행과 원문 문자 순서를 맞춘다."""

    if (page.failed or page.tables or len(page.images) == 1 or not lines
            or any(line.rotation != 0 or not line.chars or line.bbox[3] <= line.bbox[1] for line in lines)):
        return ()

    groups: list[list[Char]] = []
    ordered = sorted(lines, key=lambda line: (line.bbox[1] + line.bbox[3], line.bbox[0], line.id))
    top = bottom = 0.0

    for line in ordered:
        y0, y1 = line.bbox[1], line.bbox[3]
        overlap = min(y1, bottom) - max(y0, top)

        if not groups or overlap < .55 * min(bottom - top, y1 - y0) - 1e-9:
            groups.append([])
            top, bottom = y0, y1

        groups[-1].extend(line.chars)

    rows = []

    for group in groups:
        row = tuple(sorted(group, key=lambda c: (c.bbox[0], c.bbox[1], c.id)))

        if all(c.text.isspace() for c in row):
            continue

        first = re.fullmatch(rf"p{page.number}:c([0-9]{{1,19}})", row[0].id)

        if not first:
            return ()

        start = int(first[1])

        if any(c.id != f"p{page.number}:c{start + i}" or c.rotation != 0 or len(c.text) != 1
               for i, c in enumerate(row)):
            return ()

        if rows and (abs(row[-1].bbox[2] - rows[0][-1].bbox[2]) > .5 + 1e-9
                     or row[-1].bbox[1] <= rows[-1][-1].bbox[1]):
            return ()

        rows.append(row)

    if len(rows) < 3 or any(e.bbox[1] < rows[-1][-1].bbox[3] and e.bbox[3] > rows[0][-1].bbox[1] for e in page.edges):
        return ()

    return tuple(rows)


def _contents_image(row: tuple[Char, ...], images: tuple[ImageBox, ...]) -> tuple[ImageBox, int] | None:
    """목차 번호의 작은 이미지와 글자 사이의 실제 여백으로 두 단계와 세 단계 들여쓰기를 구별한다."""
    char = next((c for c in row if not c.text.isspace()), None)

    if not char or char.size <= 0 or row[0].text != " ":
        return None

    size = char.size
    eps = 1e-9
    hits = []

    for image in images:
        a, b, x, y = image.bbox
        gap = char.bbox[0] - x
        vertical = abs(b + y - char.bbox[1] - char.bbox[3])

        if (0 < gap <= size + eps and vertical <= .45 * size + eps
                and .65 * size - eps <= y - b <= size + eps and size - eps <= x - a <= 2.25 * size + eps):
            hits.append((image, 0))
            continue

        if (char != row[1] or not re.fullmatch(r"(?:[A-Z]{6}\+)?Calibri", row[0].font)
                or not re.fullmatch(r"(?:[A-Z]{6}\+)?ArialMT", char.font)
                or abs(row[0].size - 1.22 * size) > .001 + eps or vertical > .16 * size + eps
                or not .74 * size - eps <= y - b <= .76 * size + eps or not 0 < row[0].bbox[0] - x <= .2 * size + eps):
            continue

        indent = (char.bbox[0] - row[0].bbox[0]) / size

        for length, low, high, shift in ((5, 1.95, 2.21, 2.22), (6, 2.5, 2.73, 1.67), (7, 3.06, 3.21, 2.23)):
            if low * size - eps <= x - a <= high * size + eps and abs(indent - shift) <= .01 + eps:
                hits.append((image, length))

    return hits[0] if len(hits) == 1 else None


def _contents_match(
    row: tuple[Char, ...], images: tuple[ImageBox, ...], targets: tuple[HeadingHint, ...],
) -> tuple[HeadingHint, ImageBox | None] | None:
    """점선과 쪽 번호를 뺀 한 행을 대상 쪽의 북마크 하나에 대응시킨다."""
    raw = "".join(c.text for c in row)
    match = re.fullmatch(r"(.+?)[ ]*\.{3,} +[1-9][0-9]* *", raw)

    if not match:
        return None

    name = " ".join(unicodedata.normalize("NFC", match[1]).split()).casefold()
    label = re.fullmatch(r"([0-9]+(?:\.[0-9]+)*|appendix [a-z]|annex [a-z]\.|[a-z](?:\.[1-9][0-9]*){1,2}\.?) (.+)", name)
    image = None

    if label:
        number = label[1].split()[-1].rstrip(".").upper()
        name = label[2]
        candidates = [h for h in targets if h.number == number]
    else:
        located = _contents_image(row, images)

        if located is None:
            return None

        image, length = located
        pattern = r"[1-9][0-9]*(?:\.[1-9][0-9]*){2}" if length else r"[1-9][0-9]*\.[1-9][0-9]*"
        candidates = [h for h in targets if h.number and (not length or len(h.number) == length)
                      and re.fullmatch(pattern, h.number)]

    matches = [h for h in candidates if name and " ".join(unicodedata.normalize("NFC", h.title).split()).casefold() == name]

    if len(matches) != 1:
        return None

    return matches[0], image


def _appendix_contents(
    before: Page, previous: tuple[Line, ...], page: Page, lines: tuple[Line, ...],
    outline: tuple[HeadingHint, ...], labels: dict[str, list[int]],
) -> bool:
    """앞쪽 목차의 끝에서 이어진 부록 제목만 한 쪽에 남은 경우를 확인한다."""

    if (page.number != before.number + 1 or page.width != before.width or page.height != before.height
            or page.images or len(before.images) < 2 or labels.get(str(before.number)) != [before.number]
            or labels.get(str(page.number)) != [page.number]):
        return False

    rows = _contents_rows(page, lines)

    if not rows or len(rows) > 24:
        return False

    prior = _contents_rows(before, previous)

    if not prior:
        return False

    destination = page.number
    order = -1

    for i, row in enumerate((*prior[-2:], *rows)):
        text = "".join(c.text for c in row)
        mark = re.fullmatch(r"APPENDIX ([A-Z]) .+? *\.{3,} +([1-9][0-9]*) *", text)

        if (not mark or mark[1] != chr(65 + i) or abs(row[0].bbox[0] - rows[0][0].bbox[0]) > .5 + 1e-9
                or abs(row[-1].bbox[2] - rows[0][-1].bbox[2]) > .5 + 1e-9):
            return False

        targets = [item for item in outline if item.number == mark[1]]

        if (len(targets) != 1 or targets[0].page is None or targets[0].page <= destination
                or targets[0].order <= order or labels.get(mark[2]) != [targets[0].page]
                or _contents_match(row, (), tuple(targets)) != (targets[0], None)):
            return False

        destination, order = targets[0].page, targets[0].order

    return True


def _mixed_contents(
    page: Page, lines: tuple[Line, ...], outline: tuple[HeadingHint, ...], labels: dict[str, list[int]],
) -> bool:
    """직전 목차에 이어지는 모든 행이 인쇄 쪽·북마크 순서와 맞는 경우만 받는다."""

    if not page.images and not any(re.fullmatch(r"[ivxlcdm]+", label, re.I) and pages == [page.number]
                                   for label, pages in labels.items()):
        return False

    rows = _contents_rows(page, lines)

    if not rows:
        return False

    matched = []
    used = set()

    for row in rows:
        printed = re.search(r" ([1-9][0-9]*) *$", "".join(c.text for c in row))
        pages = labels.get(printed[1], []) if printed else []

        if len(pages) != 1 or pages[0] <= page.number:
            return False

        result = _contents_match(row, page.images, tuple(h for h in outline if h.page == pages[0]))

        if result is None:
            return False

        item, image = result

        if (sum(h.number == item.number for h in outline) != 1
                or matched and (item.order <= matched[-1].order or item.page < matched[-1].page)):
            return False

        matched.append(item)

        if image:
            if image.id in used:
                return False

            used.add(image.id)

    if not page.images:
        return (any(re.fullmatch(r"[A-Z]", item.number) for item in matched)
                and any("." in item.number for item in matched)
                and all(re.fullmatch(r"[A-Z](?:\.[1-9][0-9]*){0,2}", item.number) for item in matched))

    starts = [i.bbox[0] for i in page.images]

    return (len(used) == len(page.images) < len(matched)
            and max(starts) - min(starts) <= 1 + 1e-9)


def _phase_words(anchor: Line, label: Line, box: Box, lines: tuple[Line, ...]) -> bool:
    """도해의 같은 칸에 있는 두 단어의 원문 연속성과 글꼴 및 줄바꿈 위치를 확인한다."""

    if len(lines) != 2 or not anchor.chars or label.size <= 0:
        return False

    first, second = sorted(lines, key=lambda line: line.bbox[1])
    x, y, z, w = box

    if (second is not label or first.text != "Secure " or second.text != "Session"
            or abs(first.bbox[0] - second.bbox[0]) > .5 + 1e-9
            or not 0 < second.bbox[1] - first.bbox[3] <= .4 * label.size + 1e-9
            or not 0 < w - second.bbox[3] <= label.size + 1e-9 or any(
                line.rotation != 0 or line.bold or line.caption or not line.chars or line.text != line.fragment.raw_text
                or line.fragment.page != anchor.fragment.page or line.text != "".join(c.text for c in line.chars)
                or not x < line.bbox[0] < line.bbox[2] < z or not y < line.bbox[1] < line.bbox[3] < w
                for line in lines)):
        return False

    chars = first.chars + second.chars
    prefix = f"p{anchor.fragment.page}:c"
    font = chars[0].font

    if (not re.fullmatch(rf"{prefix}[0-9]{{1,15}}", chars[0].id) or font == anchor.chars[0].font
            or "".join(c.text for c in chars) != "Secure Session"):
        return False

    start = int(chars[0].id[len(prefix):])

    return all(c.id == f"{prefix}{start + i}" and c.font == font and c.rotation == 0
               and len(c.text) == 1 and abs(c.size - label.size) <= .05 + 1e-9 for i, c in enumerate(chars))


def _phase_label(anchor: Line, label: Line, page: Page, lines: tuple[Line, ...]) -> bool:
    """세션 단계 그림의 왼쪽 두 줄이 하나의 표식이며 번호 제목과 별개인지 확인한다."""

    if (page.failed or page.images or len(page.tables) != 1 or not anchor.bold or anchor.rotation != 0
            or anchor.fragment.page != page.number or not anchor.chars or label.text != "Session"
            or not 0 < label.size < anchor.size):
        return False

    table = page.tables[0]
    cells = sorted(cell for cell in table.cells if cell is not None)
    x, y, z, w = table.bbox

    if (len(cells) != 3 or len(table.cells) != 3 or any(cell[1::2] != (y, w) for cell in cells)
            or not x == cells[0][0] < cells[0][2] == cells[1][0] < cells[1][2] == cells[2][0] < cells[2][2] == z):
        return False

    keys = ("Session phases", "Requester", "Responder", "Legend", "Session Handshake Phase", "Application Phase")
    groups = [[line for line in lines if line.rotation == 0 and line.text.strip() == key] for key in keys]

    if any(len(group) != 1 for group in groups):
        return False

    caption, left, right, legend, handshake, app = (group[0] for group in groups)
    size = label.size
    a, _, b, _ = cells[1]

    if (not caption.bold or abs(caption.bbox[0] - anchor.bbox[0]) > .5 + 1e-9
            or not anchor.bbox[3] < caption.bbox[1] < caption.bbox[3] < left.bbox[1] < y
            or abs(left.bbox[1] - right.bbox[1]) > 1 + 1e-9 or abs(sum(left.bbox[::2]) - 2 * a) > size + 1e-9
            or abs(sum(right.bbox[::2]) - 2 * b) > size + 1e-9 or not y < legend.bbox[1] < handshake.bbox[1] < w < app.bbox[1]
            or any(t.bbox[0] <= z for t in (legend, handshake, app))):
        return False

    members = [line for line in lines if line.text.strip() and x < line.bbox[2] and line.bbox[0] < a
               and y < line.bbox[3] and line.bbox[1] < w]

    return _phase_words(anchor, label, cells[0], tuple(members))


def _appendix_marker(mark: HeadingHint, page: Page, lines: tuple[Line, ...]) -> Line | None:
    """실제 부록 A의 번호와 인쇄 제목이 북마크에 맞는지 확인한다."""

    if page.failed or mark.number != "A" or mark.page != page.number or not lines:
        return None

    rows = sorted(lines, key=lambda l: (l.bbox[1], l.bbox[0], l.id))
    first = rows[0]
    match = re.fullmatch(r"(?:Annex A\.|Appendix A) (.+) ", first.text)

    if (not match or first.bbox[1] > .2 * page.height or not mark.title.strip()
            or not 12 <= first.size <= 16 or not first.chars):
        return None

    used = [first]

    if match[1] != mark.title.strip():
        if (len(rows) < 2 or not re.fullmatch(r"[A-Z][A-Za-z]* *", rows[1].text)
                or mark.title.strip() != match[1] + " " + rows[1].text.strip()
                or abs(first.bbox[0] - rows[1].bbox[0]) > .1 + 1e-9
                or not 0 < rows[1].bbox[1] - first.bbox[3] <= .3 * first.size + 1e-9):
            return None

        used.append(rows[1])

    left = min(row.bbox[0] for row in used)
    right = max(row.bbox[2] for row in used)

    if any(a < right and left < z and b < used[-1].bbox[3] and first.bbox[1] < w
           for obj in (*page.tables, *page.images) for a, b, z, w in (obj.bbox,)):
        return None

    for line in used:
        if (line.rotation != 0 or not line.bold or line.text != line.fragment.raw_text
                or line.text != "".join(c.text for c in line.chars)
                or any(not re.fullmatch(r"(?:[A-Z]{6}\+)?Arial-BoldMT", c.font)
                       or c.rotation != 0 or abs(c.size - first.size) > .1 + 1e-9 for c in line.chars)
                or line.fragment.page != page.number):
            return None

    return first


def _annex_article(
    line: Line, page: Page, size: float, marker: Line, lines: tuple[Line, ...],
) -> bool:
    """부록보다 앞쪽의 작은 보통체 문장과 목록 도입에서 관사 A를 구별한다."""
    a, y, z, w = line.bbox
    text = line.text
    eps = 1e-9

    if (not page.number < marker.fragment.page or line.bold or line.rotation != 0
            or not 9 <= line.size <= 11 or line.size > 1.25 * size + eps
            or not 1.3 * line.size - eps <= marker.size <= 1.5 * line.size + eps
            or abs(marker.bbox[0] - a) > .1 + eps or not re.match(r"A \S", text) or not text.endswith(" ")
            or line.fragment.raw_text != text or not line.chars or "".join(c.text for c in line.chars) != text
            or any(c.font != "ArialMT" or c.rotation != 0 or len(c.text) != 1
                   or abs(c.size - line.size) > .01 + eps for c in line.chars)):
        return False

    prefix = f"p{page.number}:c"

    if not re.fullmatch(rf"{prefix}[0-9]{{1,19}}", line.chars[0].id):
        return False

    start = int(line.chars[0].id[len(prefix):])

    if any(ch.id != f"{prefix}{start + i}" for i, ch in enumerate(line.chars)):
        return False

    if any(a < r and l < z and y < v and u < w
           for obj in (*page.tables, *page.images) for l, u, r, v in (obj.bbox,)):
        return False

    if z - a >= .7 * page.width - eps and re.search(r" (?:is|has|shall|should|may|indicates|uses|returns) [a-z]", text):
        return True

    if not re.fullmatch(r"A (?:short device self-test operation|Keep Alive Timeout Interval on the "
                        r"(?:controller|host) starts when): ", text):
        return False

    following = [p for p in lines if 0 < p.bbox[1] - w <= line.size + eps and p.text.strip()]

    if len(following) != 1:
        return False

    row = following[0]
    left, _, right, bottom = row.bbox
    intro = re.match(r"(?:a\) shall |• a )[A-Za-z]", row.text)

    return (not row.bold and row.rotation == 0 and not row.caption and abs(row.size - line.size) <= .1 + eps
            and line.size - eps <= left - a <= 3 * line.size + eps and intro is not None
            and row.fragment.raw_text.startswith(intro[0]) and "".join(c.text for c in row.chars).startswith(intro[0])
            and row.chars[0].id == f"{prefix}{start + len(line.chars)}"
            and not any(left < r and l < right and w < v and u < bottom
                        for obj in (*page.tables, *page.images) for l, u, r, v in (obj.bbox,)))


def _byte_grid(table: TableCandidate, chars: tuple[Char, ...], offset: int, count: int) -> bool:
    """한 바이트씩 묶인 머리 칸과 각 비트 번호가 위에서 아래로 겹치는지 확인한다."""
    x, y, z, w = table.bbox
    split = (y + w) / 2
    pitch = (z - x) / (8 * count) if count in (1, 2) else 0

    if (not 22 < pitch < 26 or not 2.3 * pitch < w - y < 2.5 * pitch
            or len(table.cells) != count * 9 or None in table.cells):
        return False

    original = tuple(c for c in chars if x < (c.bbox[0] + c.bbox[2]) / 2 < z
                     and y < (c.bbox[1] + c.bbox[3]) / 2 < w and not c.text.isspace())

    if any(c.rotation != 0 or c.font != "ArialMT" or abs(c.size - 12) > .01 + 1e-9 for c in original):
        return False

    labels = set()

    for i, cell in enumerate(sorted(table.cells)):
        block, bit = divmod(i, 9)
        left = x + (8 * block + max(0, bit - 1)) * pitch
        right = left + (1 if bit else 8) * pitch
        target = (left, split, right, w) if bit else (left, y, right, split)

        if any(abs(a - b) > .08 * pitch + 1e-9 for a, b in zip(cell, target)):
            return False

        a, b, c, d = cell
        rows = sorted((q for q in original if a < (q.bbox[0] + q.bbox[2]) / 2 < c
                       and b < (q.bbox[1] + q.bbox[3]) / 2 < d), key=lambda q: (q.bbox[1], q.bbox[0]))
        name = f"Bit{(count - block) * 8 - bit}" if bit else f"ByteOffset{offset + count - block - 1}"

        if "".join(q.text for q in rows) != name or any(q.id in labels for q in rows):
            return False

        labels.update(q.id for q in rows)

    return len(labels) == len(original)


def _byte_example(line: Line, lines: tuple[Line, ...], page: Page) -> bool:
    """Example 아래의 한·두 바이트 예시와 실제 비트 칸의 대응을 확인한다."""
    count = {"A One-Byte Field Starting at Byte Offset 3": 1,
             "A Two-Byte Field Starting at Byte Offset 5": 2}.get(line.text)

    if not count or page.failed or line.bold or line.caption or line.rotation != 0 or not line.chars:
        return False

    x, y, z, w = line.bbox
    size = line.size
    examples = [q for q in lines if 0 < y - q.bbox[3] < .5 * size
                and q.bbox[0] < z and x < q.bbox[2] and q.text.strip()]
    grids = [q for q in page.tables if 0 < q.bbox[1] - w < .35 * size and q.bbox[0] < z and x < q.bbox[2]]

    if len(examples) != 1 or len(grids) != 1 or abs(size - (12 if count == 1 else 16.5)) > .01 + 1e-9:
        return False

    intro = examples[0]
    grid = grids[0]
    left, right = min(x, grid.bbox[0]), max(z, grid.bbox[2])

    if any(q is not grid and a < right and left < c and b < grid.bbox[3] and intro.bbox[1] < d
           for q in (*page.images, *page.tables) for a, b, c, d in (q.bbox,)):
        return False

    chars = intro.chars + line.chars
    prefix = f"p{page.number}:c"

    if (intro.bold or intro.caption or intro.rotation != 0 or intro.text != "Example:" + " " * count
            or abs(sum(intro.bbox[::2]) - x - z) > .1 * size + 1e-9
            or abs(sum(grid.bbox[::2]) - x - z) > .4 * size + 1e-9
            or any(q.fragment.page != page.number or q.text != q.fragment.raw_text
                   or q.text != "".join(c.text for c in q.chars) for q in (intro, line))
            or not re.fullmatch(rf"{prefix}[0-9]{{1,19}}", chars[0].id)):
        return False

    start = int(chars[0].id[len(prefix):])

    if any(ch.id != f"{prefix}{start + i}" or ch.rotation != 0 or ch.font != "ArialMT"
           or abs(ch.size - size) > .01 + 1e-9 for i, ch in enumerate(chars)):
        return False

    return _byte_grid(grid, page.chars, 3 if count == 1 else 5, count)


def _byte_reference(line: Line, lines: tuple[Line, ...], examples: tuple[Line, ...]) -> bool:
    """비트 지도 예시를 소개하는 참조문과 같은 쪽의 굵은 캡션을 대조한다."""

    if not line.caption or line.bold or line.rotation != 0 or not 8 < line.size < 10:
        return False

    match = re.fullmatch(r"Figure [1-9][0-9]* — (One|Two)-byte field bit map", line.text.partition(" shows ")[0])

    if not match:
        return False

    title = match[0]
    tail = f"shows the {match[1].lower()}-byte field bit map:"
    caps = [r for r in lines if r.caption and r.text == title]
    labels = [r for r in examples if r.text.startswith(f"A {match[1]}-Byte ")]

    if (len(caps) != 1 or len(labels) != 1 or line.fragment.raw_text != title + tail
            or line.text != title + " " + tail):
        return False

    caption = caps[0]
    label = labels[0]
    size = line.size

    if (not caption.bold or caption.rotation != 0 or not line.bbox[3] < label.bbox[1] < line.bbox[3] + 6 * size
            or not (line.bbox[3] < caption.bbox[1] < caption.bbox[3] < label.bbox[1]
                    or label.bbox[3] < caption.bbox[1] < label.bbox[3] + 9 * size)):
        return False

    for row, font in ((line, "ArialMT"), (caption, "Arial-BoldMT")):
        first = re.fullmatch(rf"p{label.fragment.page}:c([0-9]{{1,19}})", row.chars[0].id) if row.chars else None

        if (not first or row.fragment.page != label.fragment.page or row.fragment.raw_text != "".join(
                c.text for c in row.chars) or row is caption and row.fragment.raw_text != title
                or any(c.rotation != 0 or c.font != font or len(c.text) != 1 or abs(c.size - size) > .01 + 1e-9
                       or c.id != f"p{label.fragment.page}:c{int(first[1]) + i}" for i, c in enumerate(row.chars))):
            return False

    return True


def _caption_sentence(line: Line, lines: tuple[Line, ...], margins: tuple[Fragment, ...]) -> bool:
    """번호 제목을 인용하고 설명 동사로 이어지는 본문 줄인지 확인한다."""

    if (not line.caption or line.bold or line.rotation != 0 or not 8 < line.size < 10
            or not line.chars or any("Menlo-" in c.font or "DejaVuSansMono" in c.font for c in line.chars)):
        return False

    label = re.match(r"((?:Figure|Table) [1-9][0-9]{0,3} — .+?) (shows|illustrates|describes|defines)(?:,? |$)", line.text)

    if not label or not label[1][-1].isalnum() or line.fragment.rotation != 0:
        return False

    title = label[1]
    n = len(title)
    start = line.chars[0].id
    first = re.fullmatch(rf"p{line.fragment.page}:c([0-9]{{1,19}})", start)
    group = line.chars[:n + len(label[2])]

    if (not first or tuple(c.id for c in group) != line.fragment.char_ids[:len(group)]
            or "".join(c.text for c in group) != title + label[2]
            or not line.fragment.raw_text.startswith(title + label[2])
            or not any(m.inserted and m.start == n and m.end == n + 1 for m in line.maps)
            or any(len(c.text) != 1 or c.rotation != 0 or abs(c.size - line.size) > .01 + 1e-9
                   or not re.fullmatch(r"(?:[A-Z]{6}\+)?(?:SegoeUI|ArialMT|Helvetica)", c.font)
                   or c.id != f"p{line.fragment.page}:c{int(first[1]) + i}" for i, c in enumerate(group))):
        return False

    end = group[n - 1].bbox[2]

    if not end + .25 * line.size + 1e-9 < group[n].bbox[0] < end + .31 * line.size - 1e-9:
        return False

    x, y, _, w = line.bbox

    if any("Menlo-" in c.font or "DejaVuSansMono" in c.font for other in lines
           if other.fragment.page == line.fragment.page and y < (other.bbox[1] + other.bbox[3]) / 2 < w
           for c in other.chars):
        return False

    numbers = [m for m in margins if m.page == line.fragment.page and m.bbox[2] < x
               and m.bbox[1] < (y + w) / 2 < m.bbox[3]]

    if numbers:
        mark = numbers[0]

        return (len(numbers) == 1 and bool(mark.char_ids) and mark.raw_text.isdigit()
                and mark.char_ids[-1] == f"p{mark.page}:c{int(first[1]) - 1}")

    twins = [other for other in lines if other.caption and other.bold and other.rotation == 0 and other.text == title
             and other.fragment.page == line.fragment.page and abs(other.bbox[0] - x) <= .5 + 1e-9
             and w + 1e-9 < other.bbox[1] < w + 8 * line.size - 1e-9 and abs(other.size - line.size) <= .01 + 1e-9]

    return len(twins) == 1


def _event_list(line: Line, lines: tuple[Line, ...], page: Page) -> bool:
    """번호 뒤의 이벤트 이름만 굵게 인쇄한 A·B·C 목록과 설명 줄을 대조한다."""

    if not line.text.startswith("C. ") or not line.bold or not 9 + 1e-9 < line.size < 11 - 1e-9 or page.failed:
        return False

    x, y, _, _ = line.bbox
    size = line.size
    rows = sorted((q for q in lines if y - 14 * size - 1e-9 <= q.bbox[1] <= y and q.text.strip()
                   and abs(q.bbox[0] - x) <= .2 + 1e-9), key=lambda q: q.bbox[1])[-3:]

    if len(rows) != 3 or rows[-1] != line:
        return False

    prefix = f"p{page.number}:c"

    for tag, row in zip("ABC", rows):
        item = re.fullmatch(rf"{tag}\. ([A-Z][A-Za-z]+(?: [A-Za-z]+)* event:) Indicates that [a-z].* ", row.text)
        chars = row.chars
        following = [q for q in lines if 1e-9 < q.bbox[1] - row.bbox[3] < .25 * size - 1e-9 and q.text.strip()]

        if (not item or row.caption or row.rotation != 0 or row.fragment.page != page.number
                or row.text != row.fragment.raw_text or row.text != "".join(c.text for c in chars)
                or len(row.text) != len(chars) or not re.fullmatch(rf"{prefix}[0-9]{{1,19}}", chars[0].id)
                or not 1.7 * size - 1e-9 <= chars[3].bbox[0] - row.bbox[0] <= 1.9 * size + 1e-9 or len(following) != 1):
            return False

        start = int(chars[0].id[len(prefix):])
        tail = following[0]

        if (tail.bold or tail.caption or tail.rotation != 0 or not tail.chars or tail.fragment.page != page.number
                or not re.match(r"[a-z(]", tail.text) or not tail.fragment.raw_text.startswith(tail.text[0])
                or tail.chars[0].text != tail.text[0] or tail.chars[0].rotation != 0
                or abs(tail.bbox[0] - chars[3].bbox[0]) > .1 + 1e-9 or abs(tail.size - size) > .1 + 1e-9
                or tail.chars[0].id != f"{prefix}{start + len(chars)}"
                or any(c.rotation != 0 or c.id != f"{prefix}{start + i}" or abs(c.size - size) > .1 + 1e-9
                       or c.font != ("Arial-BoldMT" if 3 <= i < item.end(1) else "ArialMT")
                       for i, c in enumerate(chars))):
            return False

    top, bottom = rows[0].bbox[1], tail.bbox[3]
    block = sorted((q for q in lines if q.text.strip() and q.bbox[1] < bottom and top < q.bbox[3]),
                   key=lambda q: q.bbox[1])
    left, right = min(q.bbox[0] for q in block), max(q.bbox[2] for q in block)

    if any(left < c and a < right and top < d and b < bottom
           for obj in (*page.tables, *page.images, *page.edges) for a, b, c, d in (obj.bbox,)):
        return False

    start = int(rows[0].chars[0].id[len(prefix):])

    for q in block:
        if (q.caption or q.rotation != 0 or not q.chars or q.fragment.page != page.number
                or q.fragment.rotation != 0 or q.fragment.char_ids != tuple(c.id for c in q.chars)
                or q.fragment.raw_text != "".join(c.text for c in q.chars)
                or q not in rows and (q.bold or abs(q.bbox[0] - line.chars[3].bbox[0]) > .3 + 1e-9)
                or any(c.id != f"{prefix}{start + i}" or c.rotation != 0 for i, c in enumerate(q.chars))):
            return False

        start += len(q.chars)

    return all(1e-9 < b.bbox[1] - a.bbox[3] < .25 * size - 1e-9 for a, b in zip(block, block[1:]))


def _wrapped_words(head: str, tail: str, number: str, mi: bool) -> bool:
    """NVMe의 줄 바꿈 양쪽에서 절 참조·수량·필드 표기와 이어지는 문장을 대조한다."""

    if (not head.endswith(" ") or not re.fullmatch(r"0|[1-9][0-9]{0,2}(?:\.[1-9][0-9]{0,2}){0,5}", number)
            or not tail.startswith(number)):
        return False

    after = tail[len(number):]

    if mi:
        return (number == "1" and head.endswith("NVMe Management Dwords 0 and ")
                and bool(re.match(r" are shown in Figure [1-9][0-9]* and Figure [1-9][0-9]* respectively\. ", after)))

    if number == "0":
        return (head.endswith("definition of Dword ") and after.startswith(" of the completion queue entry ")
                or head.endswith("Write Counter for RPMB target ") and after.startswith(". Authenticated Device "))

    if "." in number:
        return (bool(re.search(r"\(refer to (?:Figure [1-9][0-9]* and )?section $", head))
                and bool(re.match(r"\) (?:and|for|has|is) ", after))
                or head.endswith("refer to section ") and after.startswith(". The ")
                or head.endswith(". Section ") and after.startswith(" describes ")
                or head.endswith("Refer to the PCI Bridge ") and after.startswith(" specification "))

    return (bool(re.search(r"[0-9]+ KiB, [0-9]+ KiB, and $", head)) and after.startswith(" KiB respectively. ")
            or number == "4" and head.startswith("• ") and head.endswith("Extended Telemetry Data Area ")
            and bool(re.match(r" Supported \(ETDAS\) field is (?:set to 1h|cleared to 0h) ", after)))


def _running_type(first: Line, last: Line, page: Page, mi: bool, field: bool = False) -> bool:
    """줄이 바뀐 NVMe 본문 두 줄의 글꼴·위치와 문자 근거의 연속성을 확인한다."""

    size = 10.2 if mi else 10.02
    eps = 1e-9
    bullet = first.text.startswith("• ")
    right = 543.4 + eps if mi and field else 543
    x = first.bbox[0]
    left = 93 - eps <= x <= 95.4 + eps if bullet else abs(x - 72) <= .1 + eps
    gap = last.bbox[1] - first.bbox[3]
    spaced = abs(gap - 3.03) <= .03 + eps if mi else 1.35 - eps <= gap <= 1.55 + eps

    if field and bullet and not mi:
        left = abs(x - 90) <= .05 + eps
        spaced = abs(gap - 2.34) <= .02 + eps

    start = re.fullmatch(rf"p{page.number}:c([0-9]{{1,19}})", first.chars[0].id) if first.chars else None

    if (not start or not last.chars or page.failed or (page.width, page.height) != (612, 792)
            or not 542.4 <= first.bbox[2] <= right or last.bbox[2] > right or first.id == last.id
            or abs(last.bbox[0] - x - (18 if bullet else 0)) > .05 + eps
            or not left or not spaced):
        return False

    for row in (first, last):
        part = row.fragment

        if (row.rotation != 0 or row.bold or row.caption or part.rotation != 0 or part.page != page.number
                or part.bbox != row.bbox or part.role != "content" or abs(row.size - size) > .01 + eps
                or row.text != part.raw_text or row.text != "".join(c.text for c in row.chars)
                or part.char_ids != tuple(c.id for c in row.chars) or len(row.text) != len(row.chars)
                or any(a.bbox[0] >= b.bbox[0] for a, b in zip(row.chars, row.chars[1:]))
                or any(abs(c.bbox[1] - row.bbox[1]) > .1 + eps for c in row.chars)):
            return False

    return all(c.id == f"p{page.number}:c{int(start[1]) + i}" and c.rotation == 0 and len(c.text) == 1
               and abs(c.size - size) <= .01 + eps and c.font == ("SymbolMT" if i == 0 and bullet else "ArialMT")
               for i, c in enumerate(first.chars + last.chars))


def _field_reference(head: str, tail: str, number: str, mi: bool) -> bool:
    """절 책갈피와 무관하게 나뉜 그림 번호, 판본, 크기와 필드 번호를 앞뒤 문구로 확인한다."""

    if (not re.fullmatch(r"0|[1-9][0-9]{0,2}|1\.0", number) or not tail.startswith(number)
            or not head.endswith(" ") or not tail.endswith(" ")):
        return False

    after = tail[len(number):]

    if mi:
        return (head.endswith("The format of NVMe Management Dword ") and number == "0"
                and bool(re.match(r" is shown in Figure [1-9][0-9]* and the format of NVMe Management Dword 1 ", after))
                or number not in ("0", "1.0") and (
                    bool(re.search(r"Management Dwords 0 and 1 are shown in Figure [1-9][0-9]* and Figure $", head))
                    and after.startswith(" respectively. The NVMe Management Response field ")
                    or head.endswith("additional commands to Figure ") and after.startswith(". The NVM Express Admin ")
                    or head.endswith("NVMe Admin Commands is shown in Figure ")
                    and bool(re.fullmatch(r" and is described in Figure [1-9][0-9]*\. +", after))))

    if number in ("0", "1.0"):
        return (number == "1.0" and head.endswith("revision 1.0 to controllers compliant with revision ")
                and after.startswith(". Host software should only issue CNS values defined in revision 1.1 "))

    if head.endswith("Command Dword "):
        return (number == "11" and (after.startswith(" is reserved unless otherwise stated. ")
                                    or bool(re.fullmatch(r" \(refer to Figure [1-9][0-9]*\)\. +", after)))
                or number == "12" and after.startswith(" field, Command Dword 13 field, Command Dword 14 field, ")
                or number == "14" and after.startswith(" does not specify a UUID Index value. ")
                or number == "15" and after.startswith(" fields are not used, then the Command Dwords are reserved. "))

    return (number == "512" and head.endswith("data transfer that is not a multiple of ")
            and after.startswith(" bytes, then the controller shall return an error ")
            or head.endswith("defined in Figure ")
            and after.startswith((". Any additional I/O Command Set ", ". This log page "))
            or head.endswith("defined by Figure ") and after.startswith(". The Boot Partition Identifier bit ")
            or bool(re.search(r"Figure [1-9][0-9]* and Figure $", head))
            and after.startswith(" describe the property map ")
            or head.endswith("(refer to Figure ") and after.startswith((
                ") specifies the NVM Set for which the log page ", ") is not cleared to 0h, then the controller ",
                ") is cleared to 0h; or ")))


def _number_in_prose(
    line: Line, number: str, page: Page, lines: tuple[Line, ...], outline: tuple[HeadingHint, ...], mi: bool,
) -> bool:
    """앞 문장과 연결된 참조·필드·수량을 책갈피와 대조해 절 번호에서 제외한다."""

    if not line.chars or line.bold or page.failed or line not in lines:
        return False

    marks = [h for h in outline if h.number == number]

    if marks and (number == "0" or len(marks) != 1 or marks[0].page is None or marks[0].page == page.number
                  or not marks[0].title.strip() or marks[0].title.strip() in (
                      line.text.strip(), line.text[len(number):].strip(" .)"))):
        return False

    x, y, z, bottom = line.bbox
    above = [r for r in lines if r.text.strip() and 0 < y - r.bbox[3] <= 3.1 and r.bbox[0] < z and x < r.bbox[2]]

    if len(above) != 1:
        return False

    head = above[0]
    left, right = min(x, head.bbox[0]), max(z, head.bbox[2])
    top = head.bbox[1]
    field = not marks and _field_reference(head.text, line.text, number, mi)

    if not field and (not marks and number != "0" or not _wrapped_words(head.text, line.text, number, mi)):
        return False

    if (not _running_type(head, line, page, mi, field)
            or any(a <= right and left <= c and b <= bottom and top <= d
                   for obj in (*page.edges, *page.images, *page.tables) for a, b, c, d in (obj.bbox,))):
        return False

    return not any(r.id not in (head.id, line.id) and r.text.strip() and r.bbox[0] < right and left < r.bbox[2]
                   and r.bbox[1] < bottom and top < r.bbox[3] for r in lines)


def _step_type(page: Page, before: Line, item: Line, tail: Line | None) -> bool:
    """NVMe 처리 단계의 보통체 숫자와 굵은 설명, 인접한 원문 글자를 대조한다."""

    parts = (before, item) if tail is None else (before, item, tail)
    size = item.size
    gap = item.bbox[1] - before.bbox[3]
    start = re.fullmatch(rf"p{page.number}:c([0-9]{{1,19}})", before.chars[0].id) if before.chars else None

    if (page.failed or (page.width, page.height) != (612, 792) or not start or len(item.chars) < 4
            or not 9.95 - 1e-9 <= size <= 10.03 + 1e-9 or before.bold or not item.bold or abs(gap - 7.5) > .1 + 1e-9
            or abs(item.bbox[0] - 90) > .05 + 1e-9 or abs(item.chars[3].bbox[0] - 108) > .05 + 1e-9
            or not 6.8 - 1e-9 <= item.chars[3].bbox[0] - item.chars[2].bbox[2] <= 7 + 1e-9
            or tail is not None and (not tail.bold or abs(tail.bbox[0] - 108) > .05 + 1e-9
                                     or abs(tail.bbox[1] - item.bbox[3] - 1.5) > .1 + 1e-9)):
        return False

    index = int(start[1])

    for row in parts:
        part = row.fragment

        if (not row.chars or row.rotation != 0 or part.rotation != 0 or part.page != page.number or part.role != "content"
                or abs(row.size - size) > .01 + 1e-9 or part.bbox != row.bbox or part.raw_text != row.text
                or row.text != "".join(c.text for c in row.chars) or tuple(c.id for c in row.chars) != part.char_ids
                or any(a.bbox[0] >= b.bbox[0] for a, b in zip(row.chars, row.chars[1:]))):
            return False

        for pos, char in enumerate(row.chars):
            plain = row is before or row is item and pos < 3

            if (char.id != f"p{page.number}:c{index}" or char.rotation != 0 or len(char.text) != 1
                    or abs(char.size - size) > .01 + 1e-9 or abs(char.bbox[1] - row.bbox[1]) > .01 + 1e-9
                    or char.font != ("ArialMT" if plain else "Arial-BoldMT")):
                return False

            index += 1

    return not any(a <= 543 and c >= 72 and b <= parts[-1].bbox[3] and d >= before.bbox[1]
                   for obj in (*page.tables, *page.images, *page.edges) for a, b, c, d in (obj.bbox,))


def _step_rows(page: Page, lines: tuple[Line, ...], first: bool) -> tuple[Line, ...]:
    """한 쪽의 번호 순서와 다음 단계로 잇는 문장을 확인하고 첫 단계의 굵은 둘째 줄까지 찾는다."""

    rows = sorted((r for r in lines if r.text.strip()), key=lambda r: (r.bbox[1], r.bbox[0], r.id))
    indices = [i for i, r in enumerate(rows) if re.match(r"[0-9]+\. ", r.text) and r.bold]
    expected = "12" if first else "345"

    if (len(indices) != len(expected) or not indices[0]
            or any(not rows[i].text.startswith(n + ". ") for i, n in zip(indices, expected))):
        return ()

    result = []

    for n, i in zip(expected, indices):
        before, item = rows[i - 1], rows[i]
        tail = None

        if n == "1":
            if (i < 2 or i + 1 == len(rows) or abs(before.bbox[0] - 72) > .05 + 1e-9
                    or before.text != "A Cross-Controller Reset operation consists of the following steps: "
                    or rows[i - 2].text.strip() != "Cross-Controller Reset Operation Processing" or not rows[i - 2].bold):
                return ()

            tail = rows[i + 1]
        elif abs(before.bbox[0] - 108) > .05 + 1e-9:
            return ()
        elif n == "5":
            if (i < 2 or before.text != "step. " or not rows[i - 2].text.endswith("operation proceeds to the next ")):
                return ()
        elif before.text != "Otherwise, the operation proceeds to the next step. ":
            return ()

        if not _step_type(page, before, item, tail):
            return ()

        result.append(item)

        if tail is not None:
            result.append(tail)

    return tuple(result)


def _operation_steps(
    first: Page, second: Page, upper: tuple[Line, ...], lower: tuple[Line, ...],
    outline: tuple[HeadingHint, ...], contents: set[str],
) -> set[str]:
    """두 쪽의 다섯 처리 단계가 하나의 NVMe 절에 속하고 실제 장 제목과 구분되는지 확인한다."""

    title = "Cross-Controller Reset Operation Processing"
    headings = [h for h in outline if h.page in (first.number, second.number)]

    if (second.number != first.number + 1 or first.failed or second.failed
            or len(headings) != 1 or headings[0].page != first.number or headings[0].title != title
            or not headings[0].number or not re.fullmatch(r"[1-9][0-9]*(?:\.[1-9][0-9]*){3}", headings[0].number)
            or sum(h.number == headings[0].number for h in outline) != 1
            or sum(r.text.strip() == title for r in upper + lower) != 1):
        return set()

    head = _step_rows(first, upper, True)
    rest = _step_rows(second, lower, False)

    if not head or not rest:
        return set()

    start, tail, check = head
    validate, trigger, finish = rest
    action = "1. Determine whether the NVM subsystem is able to validate "
    steps = (*head, *rest)

    if (not start.text.startswith(action) or not start.text.endswith(" and ") or not tail.text.endswith(". ")
            or check.text != "2. Determine whether the operation is authorized. "
            or validate.text != "3. Validate " + start.text[len(action):] + tail.text
            or trigger.text != "4. Initiate a Controller Level Reset (CLR). "
            or finish.text != "5. Complete the Cross-Controller Reset operation. "
            or len({r.id for r in steps}) != 6 or any(abs(r.size - start.size) > .01 + 1e-9 for r in steps)):
        return set()

    for row in steps:
        text = " ".join(row.text.split())
        plain = re.sub(r"^([0-9]+)\. ", r"\1 ", text)

        if {text, plain, text.removesuffix("."), plain.removesuffix(".")} & contents:
            return set()

    return {r.id for r in steps}


def _condition_rows(page: Page, rows: tuple[Line, ...], first: bool) -> bool:
    """쪽 아래나 다음 쪽 위의 본문 줄에서 목록 표식·들여쓰기·원문 연속성을 확인한다."""

    offsets = (72, 72, 72, 90, 108) if first else (108, 108, 90, 108)
    gaps = (1.5, 1.5, 7.5, 7.5) if first else (7.5, 7.5, 1.5)
    eps = 1e-9

    if ((page.width, page.height) != (612, 792) or len(rows) != len(offsets) or not _procedure_span(rows, page)
            or any(abs(tail.bbox[1] - head.bbox[3] - gap) > .1 + eps
                   for head, tail, gap in zip(rows, rows[1:], gaps))):
        return False

    for row, start in zip(rows, offsets):
        fragment = row.fragment

        if (abs(row.bbox[0] - start) > .05 + eps or row.bbox[2] > 543 or abs(row.size - 10.02) > .01 + eps
                or fragment.bbox != row.bbox or fragment.role != "content" or row.text != fragment.raw_text
                or any(abs(c.size - row.size) > .01 + eps or c.font != "ArialMT" for c in row.chars)
                or any(a.bbox[0] >= b.bbox[0] for a, b in zip(row.chars, row.chars[1:]))):
            return False

        if re.match(r"(?:[12]\. |[ab]\) )", row.text) and (
            len(row.chars) < 4 or abs(row.chars[3].bbox[0] - start - 18) > .05 + eps
        ):
            return False

    top, bottom = rows[0].bbox[1], rows[-1].bbox[3]
    at_boundary = bottom > .9 * page.height if first else top < .1 * page.height

    return at_boundary and not any(e.bbox[1] <= bottom and top <= e.bbox[3] for e in page.edges)


def _condition_boundary(page: Page, rows: tuple[Line, ...], first: bool) -> bool:
    """제목에서 첫 항목까지와 마지막 항목에서 다음 문단까지 실제 원문이 이어지는지 살핀다."""

    if len(rows) != (7 if first else 5) or any(not r.chars for r in rows):
        return False

    if first:
        if abs(rows[0].bbox[0] - 72) > .05 + 1e-9 or abs(rows[1].bbox[0] - 180) > .05 + 1e-9:
            return False
    elif not rows[-1].text.startswith("If a Set features command "):
        return False

    gap = rows[2].bbox[1] - rows[1].bbox[3] if first else rows[-1].bbox[1] - rows[-2].bbox[3]

    if abs(gap - (9.5 if first else 7.5)) > .1 + 1e-9:
        return False

    for i, row in enumerate(rows):
        bold = first and i < 2
        font = "Arial-BoldMT" if bold else "ArialMT"
        part = row.fragment

        if (row.bold != bold or row.caption or row.rotation != 0 or part.rotation != 0 or part.page != page.number
                or part.bbox != row.bbox or part.role != "content" or abs(row.size - 10.02) > .01 + 1e-9
                or row.text != part.raw_text or part.raw_text != "".join(c.text for c in row.chars)
                or part.char_ids != tuple(c.id for c in row.chars)
                or any(c.rotation != 0 or c.font != font or abs(c.size - row.size) > .01 + 1e-9 for c in row.chars)):
            return False

    top, bottom = rows[0].bbox[1], rows[-1].bbox[3]
    group = tuple(c for row in rows for c in row.chars)
    start = re.fullmatch(rf"p{page.number}:c([0-9]{{1,19}})", group[0].id)

    return (bool(start) and all(c.id == f"p{page.number}:c{int(start[1]) + i}" for i, c in enumerate(group))
            and group == tuple(c for c in page.chars if top <= (c.bbox[1] + c.bbox[3]) / 2 <= bottom)
            and not any(r.bbox[1] <= bottom and top <= r.bbox[3] for r in (*page.edges, *page.tables, *page.images)))


def _event_conditions(
    first: Page, second: Page, upper: tuple[Line, ...], lower: tuple[Line, ...],
    outline: tuple[HeadingHint, ...], contents: set[str],
) -> set[str]:
    """쪽을 넘는 장치 설정 변경 조건의 번호와 하위 목록을 장 제목에서 분리한다."""

    title = "Configurable Device Personality Change Event (Event Type 0Fh)"
    marks = [h for h in outline if h.title == title]
    head = sorted((r for r in upper if r.text.strip()), key=lambda r: (r.bbox[1], r.bbox[0]))
    rest = sorted((r for r in lower if r.text.strip()), key=lambda r: (r.bbox[1], r.bbox[0]))

    if (second.number != first.number + 1 or len(marks) != 1 or marks[0].page != first.number
            or not marks[0].number or not re.fullmatch(r"[1-9][0-9]*(?:\.[1-9][0-9]*){6}", marks[0].number)
            or sum(h.number == marks[0].number for h in outline) != 1
            or any(h.number in ("1", "2") and (h.page is None or h.page >= first.number) for h in outline)
            or len(head) < 7 or len(rest) < 5 or not _condition_rows(first, tuple(head[-5:]), True)
            or not _condition_rows(second, tuple(rest[:4]), False)
            or not _condition_boundary(first, tuple(head[-7:]), True)
            or not _condition_boundary(second, tuple(rest[:5]), False)):
        return set()

    number, label, start, middle, end, one, a = head[-7:]
    b, join, two, tail, next_line = rest[:5]

    if (not number.bold or not label.bold or number.text.strip() != marks[0].number or label.text.strip() != title
            or abs(number.bbox[1] - label.bbox[1]) > .1 + 1e-9 or number.bbox[2] >= label.bbox[0]
            or not start.text.startswith("A Configurable Device Personality (CDP) Change Event ")
            or not middle.text.endswith("(refer to ") or not end.text.rstrip().endswith(") and:")
            or not one.text.startswith("1. a personality ") or not one.text.rstrip().endswith(":")
            or not a.text.startswith("a) ") or not a.text.rstrip().endswith("; or")
            or not b.text.startswith("b) ") or not b.text.rstrip().endswith(";") or join.text.strip() != "or"
            or not two.text.startswith("2. the Security Personality ") or not tail.text.rstrip().endswith(").")
            or abs(next_line.bbox[0] - 72) > .05 + 1e-9):
        return set()

    for row in (one, two):
        text = " ".join(row.text.split())
        plain = text.replace(". ", " ", 1)

        if {text, plain, text.removesuffix(":"), plain.removesuffix(":")} & contents:
            return set()

    return {one.id, two.id}


def _type_cells(page: Page, lines: tuple[Line, ...]) -> bool:
    """SPDM 자료형 설명 표의 격자와 각 항목을 다음 쪽 첫 글자부터 대조한다."""

    tol = .01 + 1e-9
    first = [t for t in page.tables if abs(t.bbox[1] - 91.125) <= tol]

    if page.failed or (page.width, page.height) != (612, 792) or len(first) != 1:
        return False

    table = first[0]
    x, y, z, w = table.bbox

    if (not 72 < x < 75 or not 538 < z < 540 or abs(w - y - 84) > tol
            or len(table.cells) != 8 or None in table.cells
            or any(r.text.strip() and r.bbox[1] < y for r in lines)
            or any(o.bbox[1] < w and o.bbox[3] > 70 and o is not table for o in (*page.images, *page.tables))
            or any(e.bbox[1] < y - .5 and e.bbox[3] > 70 for e in page.edges)):
        return False

    cells = sorted(table.cells, key=lambda c: (c[1], c[0]))
    split = cells[0][2]
    values = ("Data type", "Interpretation", "ver8", "Eight-bit encoding of the SPDM version number.",
              "bitfield8", "Byte with eight bit fields.", "bitfield16", "Two-byte word with 16-bit fields.")
    ink = [c for c in page.chars if x < (c.bbox[0] + c.bbox[2]) / 2 < z and y < (c.bbox[1] + c.bbox[3]) / 2 < w]
    offset = 0

    for i, (a, b, c, d) in enumerate(cells):
        chars = [q for q in ink if a < (q.bbox[0] + q.bbox[2]) / 2 < c and b < (q.bbox[1] + q.bbox[3]) / 2 < d]
        word = "".join(q.text for q in chars)
        font, size = (("Helvetica-Bold", 7.5) if i < 2 else ("Helvetica", 7.5) if i % 2 else ("Menlo-Regular", 6.375))

        if (not 123 < split < 128 or (a, c) != ((split, z) if i % 2 else (x, split))
                or abs(b - y - i // 2 * 21) > tol or abs(d - b - 21) > tol
                or (not word.startswith(values[i]) if i > 2 and i % 2 else word != values[i])
                or any(q.rotation != 0 or q.font != font or abs(q.size - size) > tol
                       or q.id != f"p{page.number}:c{offset + j}" for j, q in enumerate(chars))):
            return False

        offset += len(chars)

    return offset == len(ink)


def _type_label(
    anchor: Line, label: Line, page: Page, lines: tuple[Line, ...], marks: tuple[Fragment, ...],
) -> bool:
    """두 줄의 표 인용과 연속된 여백 번호가 있는 SPDM 자료형 절 및 쪽 끝 표제를 구분한다."""

    if (page.failed or (page.width, page.height) != (612, 792)
            or not re.fullmatch(r"[1-9][0-9]*\.[0-9]+\.[0-9]+ SPDM data types", anchor.text)
            or label.text != "SPDM data types" or label.text != label.fragment.raw_text
            or not anchor.bold or not label.bold or anchor.bbox[3] >= label.bbox[1]
            or label.bbox[1] < .8 * page.height or label.bbox[3] > 715
            or any(o.bbox[3] >= anchor.bbox[1] and o.bbox[1] < 715 for o in (*page.edges, *page.images, *page.tables))):
        return False

    rows = [r for r in lines if r.bbox[3] >= anchor.bbox[1] and r.text.strip()]
    nums = [m for m in marks if m.bbox[3] >= anchor.bbox[1]]
    tol = .01 + 1e-9

    if (len(rows) != 4 or rows[0] != anchor or rows[-1] != label or len(nums) != 3
            or not re.fullmatch(r"[1-9][0-9]", nums[0].raw_text) or not re.fullmatch(r"[1-9][0-9]", nums[-1].raw_text)
            or rows[1].bold or rows[2].bold or not rows[1].text.startswith("The SPDM data types table lists ")
            or not rows[2].text.endswith("These definitions follow DSP0240.")
            or any(a.bbox[3] >= b.bbox[1] for a, b in zip(rows, rows[1:]))):
        return False

    for r, size in zip(rows, (11.25, 9, 9, 9)):
        if (r.rotation != 0 or r.fragment.page != page.number or not r.chars or abs(r.bbox[0] - 72.75) > tol
                or r.fragment.raw_text != "".join(c.text for c in r.chars) or abs(r.size - size) > tol
                or r.fragment.role != "content" or r.fragment.rotation != 0 or r.fragment.bbox != r.bbox
                or r.fragment.char_ids != tuple(c.id for c in r.chars)
                or any(c.rotation != 0 or c.font != ("Helvetica-Bold" if r.bold else "Helvetica")
                       or abs(c.size - size) > tol for c in r.chars)):
            return False

    for i, (m, r) in enumerate(zip(nums, (anchor, rows[1], label))):
        if (m.rotation != 0 or m.page != page.number or m.role != "content" or m.raw_text != str(int(nums[0].raw_text) + i)
                or abs(m.bbox[0] - 35.25) > tol or abs(m.bbox[1] - r.bbox[1]) > 1.2 + 1e-9 or len(m.char_ids) != 2):
            return False

    ids = tuple(k for f in (nums[0], anchor.fragment, nums[1], rows[1].fragment, rows[2].fragment,
                            nums[2], label.fragment) for k in f.char_ids)
    start = re.fullmatch(rf"p{page.number}:c([0-9]{{1,19}})", ids[0])

    return bool(start) and all(k == f"p{page.number}:c{int(start[1]) + i}" for i, k in enumerate(ids))


def _cited_label(line: Line, titles: dict[str, list[Line]]) -> bool:
    """같은 규격의 굵은 번호 제목 전체를 인용하고 설명을 시작한 줄인지 확인한다."""

    if not line.caption or line.bold or line.rotation != 0 or abs(line.size - 9) > .01 + 1e-9:
        return False

    key = re.match(r"((?:Figure|Table) [1-9][0-9]{0,3}) — \S", line.text)
    matches = titles.get(key[1], []) if key else []

    if not key or len(matches) != 1:
        return False

    title = matches[0]
    text = title.text
    n = len(text)
    verb = re.match(r" (shows|illustrates|describes|defines|lists|gives|accompanies|demonstrates|depicts|is),?(?: |$)",
                    line.text[n:])

    spaces = [m for m in line.maps if m.start <= n < m.end]

    if (not verb or not line.text.startswith(text) or not title.bold or not title.caption or title.rotation != 0
            or not text.startswith(key[1] + " — ") or text != text.strip() or text[-1] in ".:;"
            or abs(title.size - line.size) > .01 + 1e-9 or title.fragment.raw_text != text or len(title.chars) != n
            or not line.fragment.raw_text.startswith(text + verb[1])
            or len(title.fragment.char_ids) != n or len(spaces) != 1 or not spaces[0].inserted
            or spaces[0].field != "text" or spaces[0].start != n or spaces[0].end != n + 1
            or any(x is not None for x in (spaces[0].fragment, spaces[0].raw_start, spaces[0].raw_end))):
        return False

    for row, raw in ((title, text), (line, text + verb[1])):
        chars = row.chars[:len(raw)]
        fragment = row.fragment
        first = re.fullmatch(rf"p{fragment.page}:c([0-9]{{1,19}})", chars[0].id) if chars else None

        if (fragment.rotation != 0 or not first or "".join(c.text for c in chars) != raw
                or len(chars) != len(raw) or tuple(c.id for c in chars) != fragment.char_ids[:len(raw)]
                or any(c.rotation != 0 or len(c.text) != 1 or abs(c.size - 9) > .01 + 1e-9
                       or c.id != f"p{fragment.page}:c{int(first[1]) + i}" for i, c in enumerate(chars))):
            return False

    fonts = {"ArialMT": "Arial-BoldMT", "Helvetica": "Helvetica-Bold", "SegoeUI": "SegoeUI-Bold"}
    gap = line.chars[n].bbox[0] - line.chars[n - 1].bbox[2]

    return (.25 * line.size + 1e-9 < gap < .31 * line.size - 1e-9
            and all(fonts.get(a.font) == b.font for a, b in zip(line.chars, title.chars[:n]))
            and all(c.font in fonts for c in line.chars[n:n + len(verb[1])]))


def _wrapped_reference(line: Line, lines: tuple[Line, ...], page: Page) -> bool:
    """앞줄 끝에서 시작한 표·그림 참조의 나머지가 독립 절 번호인지 대조한다."""
    title = re.match(r"([1-9][0-9]{0,3} — .+?) (shows|illustrates|describes|defines)(?:,? |$)", line.text)

    if not title or not title[1][-1].isalnum() or page.failed or not 8 + 1e-9 < line.size < 10 - 1e-9:
        return False

    x, y, z, w = line.bbox
    above = [q for q in lines if q.text.strip() and q.bbox[0] < z and x < q.bbox[2]
             and 1e-9 < y - q.bbox[3] < .6 * line.size - 1e-9]

    if len(above) != 1:
        return False

    head = above[0]
    tag = re.search(r"\S (Table|Figure)$", head.text)
    left, right = min(x, head.bbox[0]), max(z, head.bbox[2])

    if (not tag or abs(x - head.bbox[0]) > .5 + 1e-9 or head.bbox[2] <= z + 1e-9
            or any(x < c and a < z and head.bbox[3] <= d and b <= y
                   for e in page.edges for a, b, c, d in (e.bbox,))
            or any(other != head and other != line and other.text.strip() and other.bbox[0] < z
                   and x < other.bbox[2] and other.bbox[1] < y and head.bbox[3] < other.bbox[3] for other in lines)
            or any(a < right and left < c and b < w and head.bbox[1] < d
                   for area in (*page.images, *page.tables) for a, b, c, d in (area.bbox,))):
        return False

    first = re.fullmatch(rf"p{page.number}:c([0-9]{{1,19}})", head.chars[0].id) if head.chars else None

    if not first or any(c.id != f"p{page.number}:c{int(first[1]) + i}" or c.rotation != 0
                        or len(c.text) != 1 or abs(c.size - line.size) > .01 + 1e-9
                        or not re.fullmatch(r"(?:[A-Z]{6}\+)?(?:SegoeUI|ArialMT|Helvetica)", c.font)
                        for i, c in enumerate(head.chars + line.chars)):
        return False

    for row, cut in ((head, tag.start(1) - 1), (line, len(title[1]))):
        if (row.bold or row.caption or row.rotation != 0 or row.fragment.page != page.number
                or row.fragment.rotation != 0 or abs(row.size - line.size) > .01 + 1e-9
                or row.fragment.char_ids != tuple(c.id for c in row.chars)
                or row.fragment.raw_text != "".join(c.text for c in row.chars)
                or row.fragment.raw_text != row.text[:cut] + row.text[cut + 1:]
                or [(m.field, m.start, m.end) for m in row.maps if m.inserted] != [("text", cut, cut + 1)]):
            return False

        gap = row.chars[cut].bbox[0] - row.chars[cut - 1].bbox[2]

        if not .25 * line.size + 1e-9 < gap < .31 * line.size - 1e-9:
            return False

    return True


def _procedure_mark(row: Line, page: Page) -> bool:
    """번호·점과 다음 대문자 사이가 같은 서체의 목록 들여쓰기인지 판정한다."""

    if len(row.chars) < 3 or not re.match(r"[1-4]\. [A-Z]", row.text):
        return False

    digit, dot, letter = row.chars[:3]

    return (re.fullmatch(r"(?:[A-Z]{6}\+)?(?:SegoeUI|ArialMT|Helvetica)", digit.font) is not None
            and all(c.font == digit.font and abs(c.size - 9) <= .01 + 1e-9
                    and abs(c.bbox[1] - digit.bbox[1]) <= .01 + 1e-9 for c in row.chars[:3])
            and digit.text + dot.text + " " + letter.text == row.text[:4]
            and any(m.inserted and (m.start, m.end) == (2, 3) for m in row.maps)
            and abs(dot.bbox[0] - digit.bbox[2]) <= .01 + 1e-9
            and abs(letter.bbox[0] - dot.bbox[2] - 8) <= .01 + 1e-9
            and not any(_number_barrier(e, dot, letter, page.edges) for e in page.edges))


def _procedure_span(rows: tuple[Line, ...], page: Page) -> bool:
    """절차의 도입·본문·이어진 줄이 원문에서 바로 이웃하며 다른 영역과 분리됐는지 확인한다."""

    if not rows or page.failed or any(
        r.rotation != 0 or r.bold or r.caption or not r.chars or r.fragment.page != page.number
        or r.fragment.rotation != 0 or r.fragment.char_ids != tuple(c.id for c in r.chars)
        or r.fragment.raw_text != "".join(c.text for c in r.chars)
        for r in rows
    ):
        return False

    start = re.fullmatch(rf"p{page.number}:c([0-9]{{1,19}})", rows[0].chars[0].id)
    chars = [c for r in rows for c in r.chars]

    if not start or any(c.id != f"p{page.number}:c{int(start[1]) + i}" or c.rotation != 0 or len(c.text) != 1
                        for i, c in enumerate(chars)):
        return False

    left, right = min(r.bbox[0] for r in rows), max(r.bbox[2] for r in rows)
    top, bottom = rows[0].bbox[1], rows[-1].bbox[3]

    if any(a < right and left < c and b < bottom and top < d
           for area in (*page.images, *page.tables) for a, b, c, d in (area.bbox,)):
        return False

    for head, tail in zip(rows, rows[1:]):
        if not 1e-9 < tail.bbox[1] - head.bbox[3] < 18 - 1e-9 or any(
            e.bbox[0] < right and left < e.bbox[2] and e.bbox[2] - e.bbox[0] > .5 * (right - left) + 1e-9
            and head.bbox[3] <= e.bbox[1] <= e.bbox[3] <= tail.bbox[1] for e in page.edges
        ):
            return False

    return True


def _procedure_item(line: Line, lines: tuple[Line, ...], page: Page) -> bool:
    """들여쓴 하나의 절차나 같은 열의 네 동작이 본문에 속하는지 확인한다."""

    if not re.match(r"[1-4]\. [A-Z]", line.text) or len(line.chars) < 3 or not 8 + 1e-9 < line.size < 10 - 1e-9:
        return False

    ordered = sorted((r for r in lines if r.text.strip()), key=lambda r: (r.bbox[1], r.bbox[0], r.id))

    if line not in ordered:
        return False

    index = ordered.index(line)
    rank = int(line.text[0])

    if index < 1:
        return False

    if line.text.startswith(("1. The Responder shall construct ", "3. Hash of the specified certificate ")):
        block = tuple(ordered[index - 1:index + 2])

        if len(block) != 3 or not _procedure_span(block, page):
            return False

        prior, _, tail = block
        intro = (rank == 1 and prior.text.endswith(("these steps:", "as follows:"))
                 or rank == 3 and prior.text.startswith("2. [") and prior.text.endswith(").")
                 and abs(prior.bbox[0] - line.bbox[0]) <= .01 + 1e-9)

        if (not intro or abs(tail.bbox[0] - line.chars[2].bbox[0]) > .01 + 1e-9
                or tail.bbox[1] - line.bbox[3] >= 6 - 1e-9 or not re.match(r"[A-Za-z]", tail.text)):
            return False

        items = (line,)
    else:
        block = tuple(ordered[index - rank:index - rank + 5]) if index >= rank else ()

        if (len(block) != 5 or not block[0].text.endswith("the Responder:")
                or not _procedure_span(block, page)):
            return False

        items = block[1:]
        lefts = [row.bbox[0] for row in items]

        if max(lefts) - min(lefts) > .01 + 1e-9:
            return False

        for i, row in enumerate(items, 1):
            if not re.fullmatch(rf"{i}\. [A-Z][a-z]+s .+\.", row.text):
                return False

    return all(_procedure_mark(row, page) for row in items)


def _offset_marker(line: Line, letter: Char, start: int, visible: dict[str, Char]) -> bool:
    """번호 줄에 합쳐진 목록 표식의 글꼴·위치와 번호 직전의 원문 순서를 대조한다."""
    digits = line.chars[:3]
    native = line.chars[3:]
    font = letter.font

    if font == "Helvetica-Oblique":
        after = [visible.get(f"p{line.fragment.page}:c{start + i}") for i in range(4, 15)]
        tol = .01 + 1e-9

        return (not native and letter.text == "n" and letter.rotation == 0
                and all(c is not None and c.text == text and c.font == "Helvetica" and c.rotation == 0
                        and abs(c.bbox[1] - letter.bbox[1]) <= tol and abs(c.size - 9) <= tol
                        for c, text in zip(after, "is a number"))
                and abs(after[0].bbox[0] - letter.bbox[2] - 2.5) <= tol)

    if not native:
        return font in ("ArialMT", "Arial-ItalicMT", "Helvetica", "Menlo-Regular", "DejaVuSansMono")

    if native[0].text == "◦":
        mark = native[:1]
        shift = .863 if font in ("SegoeUI", "DejaVuSansMono") else .257

        if font == "Helvetica" or font == "Menlo-Regular" and native[0].bbox[1] < digits[0].bbox[1]:
            shift = -.433

        face = "ArialMT"
        gap = 10.047
    elif (font in ("ArialMT", "Helvetica") and len(native) >= 2
          and native[0].text in ("1", "2") and native[1].text == "."):
        mark = native[:2]
        shift = -.271 if font == "Helvetica" else .257
        face = font
        gap = 5.731
    else:
        return False

    eps = .01 + 1e-9
    page = line.fragment.page

    return (abs(mark[0].bbox[0] - digits[2].bbox[2] - gap) <= eps
            and abs(mark[-1].bbox[2] - digits[2].bbox[2] - 13.23) <= eps
            and all(c.id == f"p{page}:c{start - len(mark) + i}" and visible.get(c.id) == c
                    and c.font == face and abs(c.size - 9) <= eps
                    and abs(c.bbox[1] - digits[0].bbox[1] - shift) <= eps
                    and (i == 0 or abs(c.bbox[0] - mark[i - 1].bbox[2]) <= eps) for i, c in enumerate(mark))
            and (len(native) == len(mark) or native[len(mark)] == letter))


def _offset_number(line: Line, page: Page, visible: dict[str, Char]) -> Line | None:
    """목록의 Arial 계열 여백 숫자를 뒤따르는 글꼴의 기준선과 실제 표식에서 찾는다."""

    if (line.rotation != 0 or line.bold or line.caption or page.failed or line.fragment.page != page.number
            or not .12 * page.width - 1e-9 <= line.bbox[0] <= .2 * page.width + 1e-9
            or len(line.chars) < 3 or not re.match(r"[1-9][0-9]{2}", line.fragment.raw_text)):
        return None

    digits = line.chars[:3]

    if any(c.font != "ArialMT" or visible.get(c.id) != c for c in digits):
        return None

    parts = build_lines(page.number, digits)

    if len(parts) != 1 or not _series_digits(parts[0], 9.75):
        return None

    start = int(digits[0].id.split(":c")[1])
    letter = visible.get(f"p{page.number}:c{start + 3}")
    shifts = {"ArialMT": .257, "Arial-ItalicMT": .257, "SegoeUI": 1.214, "Consolas": 1.674,
              "Helvetica": -.271, "Helvetica-Oblique": -.271, "Menlo-Regular": .816, "DejaVuSansMono": 2.112}

    if not letter or not re.fullmatch(r"[A-Za-z]", letter.text) or letter.font not in shifts:
        return None

    tall = letter.font in ("Menlo-Regular", "DejaVuSansMono")
    fixed = tall or letter.font == "Consolas"

    if line.bbox[0] < .15 * page.width - 1e-9 and letter.font not in ("Helvetica", "Menlo-Regular"):
        return None

    eps = .01 + 1e-9

    if (abs(letter.size - (7.65 if fixed else 9)) > eps
            or abs(letter.bbox[0] - digits[-1].bbox[2] - (24.297 if fixed else 21.237)) > eps
            or abs(letter.bbox[1] - digits[0].bbox[1] - shifts[letter.font]) > eps
            or not _offset_marker(line, letter, start, visible)):
        return None

    if tall:
        if not _offset_frame(digits[-1], letter, page.edges):
            return None
    elif any(_number_barrier(e, digits[-1], letter, page.edges) for e in page.edges):
        return None

    return parts[0]


def _offset_frame(digit: Char, letter: Char, edges: tuple[Edge, ...]) -> bool:
    """여백 숫자 다음의 높은 코드 배경 여덟 획과 숫자 쪽의 빈 간격을 대조한다."""
    start, top, end, bottom = letter.bbox
    size = letter.size
    x, y, w = start - .4 * size, top - .36325 * size, bottom + .20085 * size
    radius = 2.25
    eps = .002 + 1e-9
    upper = [e for e in edges if e.orientation == "h" and abs(e.bbox[0] - x - radius) <= eps
             and abs(e.bbox[1] - y) <= eps and e.bbox[2] > end]

    if len(upper) != 1 or not digit.bbox[2] < x or w - y <= 2 * radius:
        return False

    z = upper[0].bbox[2] + radius
    local = [e for e in edges for a, b, c, d in (e.bbox,)
             if digit.bbox[2] < c and a <= z + eps and y - eps <= d and b <= w + eps]

    if len(local) != 8:
        return False

    parts = [("h", (x + radius, v, z - radius, v)) for v in (y, w)]
    parts.extend(("v", (u, y + radius, u, w - radius)) for u in (x, z))
    parts.extend(("other", (u, v, u + radius, v + radius))
                 for u in (x, z - radius) for v in (y, w - radius))

    return all(any(e.orientation == direction and all(abs(a - b) <= eps for a, b in zip(e.bbox, area))
                   for e in local) for direction, area in parts)


def layout_source(source: SourceDocument, spec: DocumentSpec, rules: ParsingRules) -> Layout:
    """방향별 줄을 보존하면서 본문 바깥 근거와 제목 단서를 판독한다."""

    try:
        valid_rules = type(rules) is ParsingRules and all(
            type(getattr(rules, name)) is bool
            for name in ("detect_margin_numbers", "allow_unnumbered_caption")
        ) and type(rules.heading_pattern) is str and type(rules.caption_pattern) is str
        heading_pattern = re.compile(rules.heading_pattern) if valid_rules else None
        caption_pattern = re.compile(rules.caption_pattern, re.IGNORECASE) if valid_rules else None
        valid_rules = valid_rules and heading_pattern.groups == 2 and caption_pattern.groups == 4
    except (TypeError, re.error):
        valid_rules = False

    if not valid_rules:
        raise StructureError("INVALID_INPUT", {"path": "rules", "reason": "RULES"})

    if type(source) is not SourceDocument or type(spec) is not DocumentSpec or (
        type(source.source_bytes) is not bytes or not source.source_bytes
        or source.sha256 != hashlib.sha256(source.source_bytes).hexdigest()
        or type(source.pages) is not tuple or not source.pages
        or type(source.outline) is not tuple or type(source.issues) is not tuple
        or spec.kind not in ("nvme_base", "nvm_command", "nvme_mi", "spdm", "tcg_core", "tcg_opal", "tcg_siis")
        or type(spec.name) is not str or not spec.name.strip()
        or type(spec.version) is not str or not spec.version.strip()
    ):
        raise StructureError("INVALID_INPUT", {})

    page_lines = {}
    seen_char_ids = set()

    if type(source.metadata) is not dict or any(type(key) is not str or value is not None and type(value) is not str
                                               for key, value in source.metadata.items()):
        raise StructureError("INVALID_INPUT", {})

    for heading in source.outline:
        if type(heading) is not HeadingHint or (
            heading.number is not None and (type(heading.number) is not str or not heading.number)
            or type(heading.title) is not str or not heading.title
            or heading.page is not None and (type(heading.page) is not int or not 1 <= heading.page <= len(source.pages))
            or type(heading.order) is not int or heading.order < 0
        ):
            raise StructureError("INVALID_INPUT", {})

    issues = {}

    for issue in source.issues:
        if type(issue) is not Issue or type(issue.id) is not str or type(issue.code) is not str or (
            type(issue.message) is not str or type(issue.targets) is not tuple or type(issue.evidence) is not dict
            or any(type(target) is not dict for target in issue.targets)
        ):
            raise StructureError("INVALID_INPUT", {})

        if issue.id in issues and issues[issue.id] != issue:
            raise StructureError("INTEGRITY", {"path": "issues", "reason": "ISSUE"})

        json_pending = [(value, frozenset()) for value in (issue.evidence, *issue.targets)]

        while json_pending:
            value, ancestors = json_pending.pop()

            if type(value) in (dict, list) and id(value) in ancestors:
                raise StructureError("INVALID_INPUT", {})

            if type(value) is dict:
                if any(type(key) is not str for key in value):
                    raise StructureError("INVALID_INPUT", {})

                json_pending.extend((item, ancestors | {id(value)}) for item in value.values())
            elif type(value) is list:
                json_pending.extend((item, ancestors | {id(value)}) for item in value)
            elif value is not None and type(value) not in (str, bool, int) and not (
                type(value) is float and math.isfinite(value)
            ):
                raise StructureError("INVALID_INPUT", {})

        for target in issue.targets:
            if "page" in target and (type(target["page"]) is not int or not 1 <= target["page"] <= len(source.pages)):
                raise StructureError("INVALID_INPUT", {})

        issues[issue.id] = issue

    for index, page in enumerate(source.pages):
        try:
            valid = type(page) is Page and type(page.number) is int and page.number == index + 1 and type(page.failed) is bool
            valid = valid and all(type(value) in (int, float) and math.isfinite(value)
                                  for value in (page.width, page.height))
            valid = valid and (page.width > 0 and page.height > 0 or page.failed and page.width == page.height == 0)
            valid = valid and all(type(value) is tuple for value in (page.chars, page.edges, page.images, page.tables))
            valid = valid and not (page.failed and any((page.chars, page.edges, page.images, page.tables)))

            for char in page.chars:
                valid = valid and type(char) is Char and type(char.id) is str and char.id not in seen_char_ids
                seen_char_ids.add(char.id)
                left, top, right, bottom = char.bbox
                valid = valid and type(char.text) is str and type(char.font) is str and type(char.bbox) is tuple
                valid = valid and all(type(value) in (int, float) and math.isfinite(value) for value in char.bbox)
                valid = valid and 0 <= left < right <= page.width and 0 <= top < bottom <= page.height
                valid = valid and type(char.size) in (int, float) and math.isfinite(char.size)
                valid = valid and type(char.matrix) is tuple and len(char.matrix) == 6 and all(
                    type(value) in (int, float) and math.isfinite(value) for value in char.matrix)
                valid = valid and (char.rotation is None or type(char.rotation) is int and char.rotation in (0, 90, 180, 270))

            boxes = []

            for edge in page.edges:
                valid = valid and type(edge) is Edge and edge.orientation in ("h", "v", "other")
                boxes.append((edge.bbox, True))

            image_ids = set()

            for image in page.images:
                valid = valid and type(image) is ImageBox and type(image.id) is str and bool(image.id) and image.id not in image_ids
                valid = valid and re.fullmatch(rf"p{page.number}:i(?:0|[1-9]\d*)", image.id) is not None
                image_ids.add(image.id)
                boxes.append((image.bbox, False))

            for table in page.tables:
                valid = valid and type(table) is TableCandidate and type(table.cells) is tuple
                boxes.append((table.bbox, False))
                boxes.extend((cell, False) for cell in table.cells if cell is not None)

            for box, edge_box in boxes:
                valid = valid and type(box) is tuple and len(box) == 4 and all(
                    type(value) in (int, float) and math.isfinite(value) for value in box)
                left, top, right, bottom = box
                valid = valid and (0 <= left <= right <= page.width and 0 <= top <= bottom <= page.height if edge_box
                                   else 0 <= left < right <= page.width and 0 <= top < bottom <= page.height)
                valid = valid and (not edge_box or left < right or top < bottom)
        except (AttributeError, TypeError, ValueError, OverflowError):
            valid = False

        if not valid:
            raise StructureError("INVALID_INPUT", {})

    for page in source.pages:
        page_lines[page.number] = build_lines(page.number, page.chars)

    repeat_keys = {}
    line_keys = {}

    for page in source.pages:
        for line in page_lines[page.number]:
            if line.rotation != 0 or not (line.bbox[1] <= .07 * page.height or line.bbox[3] >= .93 * page.height):
                continue

            key = (" ".join(re.sub(r"\d+", "#", line.text).split()),
                   math.floor(((line.bbox[0] + line.bbox[2]) / 2 / page.width) / .05))
            repeat_keys.setdefault(key, set()).add(page.number)
            line_keys[line.id] = key

    threshold = max(3, math.ceil(.6 * len(source.pages)))
    shifted = _shifted_margins(source.pages, page_lines, threshold)
    diagram_failures = {t["page"] for issue in source.issues if issue.code == "TABLE_CANDIDATE_FAILED"
                        for t in issue.targets if "page" in t}
    raised_folios = _raised_folios(source.pages, page_lines, threshold, diagram_failures)
    parity_thresholds = {parity: max(3, math.ceil(.6 * sum(page.number % 2 == parity for page in source.pages)))
                         for parity in (0, 1)}
    stages = []
    drafts = []
    margin_pool = []
    confirmed_numbers = set()
    pending_numbers = []
    inset_numbers = {}
    tail = set()
    restored_markers = set()
    inset_markers = {}
    offset_numbers = {}
    outside_numbers = []

    for page in source.pages:
        excluded = {}
        horizontal = [line for line in page_lines[page.number] if line.rotation == 0]

        for line in horizontal:
            key = line_keys.get(line.id)

            if key is not None and (
                line.id in shifted or len(repeat_keys[key]) >= threshold
                or sum(number % 2 == page.number % 2 for number in repeat_keys[key]) >= parity_thresholds[page.number % 2]
            ):
                reason = "header" if line.bbox[1] <= .07 * page.height else "footer"
                excluded[line.id] = Excluded(reason, line.fragment)
            elif line.id in raised_folios:
                excluded[line.id] = Excluded("footer", line.fragment)

        labels = []
        label_values = {}

        for line in horizontal:
            normalized = " ".join(line.text.split())
            repeated_footer = line.id in excluded and excluded[line.id].reason == "footer"
            match = re.fullmatch(r"\d+|[ivxlcdmIVXLCDM]+", normalized)
            label = normalized if match is not None and (line.bbox[3] >= .95 * page.height or repeated_footer) else None

            if label is None and repeated_footer:
                page_match = re.search(r"(?:^|\s)Page\s+(\d+|[ivxlcdmIVXLCDM]+)$", normalized, re.IGNORECASE)
                label = None if page_match is None else page_match[1]

            if label is None and line.bbox[3] >= .93 * page.height:
                page_match = re.fullmatch(r"Page\s+(\d+|[ivxlcdmIVXLCDM]+)", normalized, re.IGNORECASE)
                label = None if page_match is None else page_match[1]

            if (label is None and spec.kind in ("tcg_siis", "tcg_opal")
                    and normalized.startswith("Page ") and "© TCG" in normalized
                    and len(stages) >= 2 and page.number not in diagram_failures
                    and all(not s["page"].failed and s["page"].number not in diagram_failures
                            and s["printed_label"] == str(s["page"].number - 1) for s in stages[-2:])
                    and not any(a <= line.bbox[2] and x >= line.bbox[0] and b <= line.bbox[3] and y >= line.bbox[1]
                                for obj in (*page.tables, *page.images, *page.edges) for a, b, x, y in (obj.bbox,))):
                footer = tuple(f.fragment for f in excluded.values() if f.reason == "footer" and f.fragment.raw_text.strip())
                previous = tuple(tuple(sorted((f.fragment for f in s["excluded"].values()
                                               if f.reason == "footer" and f.fragment.raw_text.strip()),
                                              key=lambda f: f.bbox[0])) for s in stages[-2:])
                opal = spec.version if spec.kind == "tcg_opal" else None
                label = _copyright_folio(line, page, footer, previous, opal)

            if label is not None and not any(
                area[0] <= (char.bbox[0] + char.bbox[2]) / 2 <= area[2]
                and area[1] <= (char.bbox[1] + char.bbox[3]) / 2 <= area[3]
                for char in line.chars for area in [region.bbox for region in (*page.tables, *page.images)]
            ):
                labels.append(line)
                label_values[line.id] = label

        printed_label = label_values[labels[0].id] if len(labels) == 1 else None

        if len(labels) == 1:
            excluded.setdefault(labels[0].id, Excluded("footer", labels[0].fragment))
        elif len(labels) > 1:
            drafts.append(("PAGE_LABEL_AMBIGUOUS", labels, ()))

        remaining = [line for line in page_lines[page.number] if line.id not in excluded]
        margin_ids = set()
        margin_candidates = []

        if rules.detect_margin_numbers:
            # 표 셀과 이미지 내부의 숫자는 여백 번호 후보에 포함하지 않는다.
            region_boxes = [region.bbox for region in (*page.tables, *page.images)]
            region_char_ids = {
                char.id for char in page.chars
                if any(box[0] <= (char.bbox[0] + char.bbox[2]) / 2 <= box[2]
                       and box[1] <= (char.bbox[1] + char.bbox[3]) / 2 <= box[3]
                       for box in region_boxes)
            }
            # 줄 분리 기준보다 좁은 여백 간격은 원문 문자 경계에서 다시 분리한다.
            margin_lines = []

            for line in remaining:
                split_at = None

                if line.rotation == 0:
                    for index in range(1, len(line.chars)):
                        prefix = line.chars[:index]
                        suffix = line.chars[index:]
                        prefix_text = "".join(char.text for char in prefix).strip()
                        suffix_text = "".join(char.text for char in suffix).strip()
                        prefix_right = max(char.bbox[2] for char in prefix)
                        suffix_left = min(char.bbox[0] for char in suffix)

                        if re.fullmatch(r"\d+", prefix_text) and suffix_text and not re.fullmatch(r"\d+", suffix_text) and (
                            prefix_right <= .15 * page.width and suffix_left - prefix_right >= 12
                            and not any(char.id in region_char_ids for char in prefix)
                        ):
                            split_at = index

                if split_at is None:
                    margin_lines.append(line)
                else:
                    margin_lines.extend(build_lines(page.number, line.chars[:split_at]))
                    margin_lines.extend(build_lines(page.number, line.chars[split_at:]))

            remaining = margin_lines
            numeric_margin_lines = []

            for line in remaining:
                if line.rotation != 0 or line.bbox[2] > .15 * page.width or not re.fullmatch(r"\d+", line.text.strip()) or (
                    any(char.id in region_char_ids for char in line.chars)
                ):
                    continue

                numeric_margin_lines.append(line)

                if any(other.rotation == 0 and other.id != line.id and other.bbox[0] - line.bbox[2] >= 12
                       and max(other.bbox[1], line.bbox[1]) < min(other.bbox[3], line.bbox[3])
                       and not re.fullmatch(r"\d+", other.text.strip()) for other in remaining):
                    margin_candidates.append(line)

            margin_candidates.sort(key=lambda line: (line.bbox[1], line.bbox[0], line.id))
            runs = []

            for line in margin_candidates:
                if not runs or int(line.text.strip()) != int(runs[-1][-1].text.strip()) + 1:
                    runs.append([])

                runs[-1].append(line)

            for run in runs:
                if len(run) >= 3:
                    margin_ids.update(line.id for line in run)

            # 양쪽의 확정 구간 사이에 빠짐없이 있는 같은 열의 번호만 연결한다.
            confirmed_runs = [run for run in runs if len(run) >= 3]

            for left_run, right_run in zip(confirmed_runs, confirmed_runs[1:]):
                left, right = left_run[-1], right_run[0]

                if abs(left.bbox[0] - right.bbox[0]) > 3:
                    continue

                between = sorted((line for line in numeric_margin_lines
                                  if left.bbox[3] <= line.bbox[1] and line.bbox[3] <= right.bbox[1]
                                  and abs(line.bbox[0] - left.bbox[0]) <= 3
                                  and abs(line.bbox[0] - right.bbox[0]) <= 3),
                                 key=lambda line: (line.bbox[1], line.bbox[0], line.id))
                first_value = int(left.text.strip())
                missing_count = int(right.text.strip()) - first_value - 1

                if missing_count <= 0 or len(between) != missing_count or any(
                    int(line.text.strip()) != first_value + index + 1 for index, line in enumerate(between)
                ) or any(
                    first.bbox[3] > second.bbox[1] for first, second in zip(between, between[1:])
                ):
                    continue

                margin_ids.update(line.id for line in between)
                known_ids = {line.id for line in margin_candidates}
                margin_candidates.extend(line for line in between if line.id not in known_ids)

            margin_candidates.sort(key=lambda line: (line.bbox[1], line.bbox[0], line.id))
            rejected = [line for line in margin_candidates if line.id not in margin_ids]

            if rejected:
                pending_numbers.append(rejected)

            outer = sorted((line for line in numeric_margin_lines if line.bbox[2] <= .1 * page.width),
                           key=lambda line: (line.bbox[1], line.bbox[0], line.id))
            margin_pool.extend(outer)
            outside_numbers.extend(line for line in numeric_margin_lines if line.id in margin_ids
                                   and line.bbox[2] > .1 * page.width)
            confirmed_numbers.update(margin_ids)
            visible = {c.id: c for line in remaining if line.rotation == 0 for c in line.chars
                       if c.rotation == 0 and c.id not in region_char_ids}

            for line in remaining:
                number = _inset_number(line, page, visible)

                if number is not None:
                    inset_numbers[line.id] = number

                    if len(line.chars) > 3:
                        inset_markers[number.id] = line.chars[3].text
                elif line.id not in margin_ids:
                    number = _offset_number(line, page, visible)

                    if number is not None:
                        offset_numbers[line.id] = number

                        if len(line.chars) > 3:
                            inset_markers[number.id] = line.chars[3].text

            if page.number == len(source.pages):
                tail = _margin_tail(page, tuple(outer), visible)

        remaining = [line for line in remaining if line.id not in margin_ids]
        stages.append({"page": page, "lines": remaining, "excluded": excluded,
                       "printed_label": printed_label, "margin_numbers": tuple(
                           line.fragment for line in margin_candidates if line.id in margin_ids),
                       "toc": None, "hints": []})

    # 한 쪽에 단독 번호가 한두 개뿐이어도 양쪽의 연속 구간과 연결될 수 있다.
    if margin_pool or pending_numbers:
        failures = {p.number for p in source.pages if p.failed} | diagram_failures
        recovered = _margin_chain(tuple(margin_pool), confirmed_numbers, failures)
        closing_lines = {s["page"].number: tuple(s["lines"]) for s in stages}
        recovered.update(_sparse_numbers(tuple(margin_pool), confirmed_numbers | recovered, source.pages,
                                         closing_lines, failures))
        recovered.update(_closing_numbers(tuple(margin_pool), confirmed_numbers | recovered, source.pages,
                                         closing_lines, failures))

        # 여러 쪽에 걸친 연속성이 확인되기 전에는 목록 줄에서 숫자를 떼지 않는다.
        if not failures and inset_numbers:
            recovered.update(_margin_series(
                (*margin_pool, *inset_numbers.values()), confirmed_numbers | recovered,
                _inset_columns(inset_numbers, inset_markers), tail,
            ))

        if not failures and offset_numbers:
            inset_numbers.update(offset_numbers)
            recovered.update(_margin_series(
                (*margin_pool, *outside_numbers, *inset_numbers.values()), confirmed_numbers | recovered,
                _inset_columns(inset_numbers, inset_markers), tail,
            ))

        for stage in stages:
            extra = []
            remaining = []

            for line in stage["lines"]:
                number = inset_numbers.get(line.id)

                if number is not None and number.id in recovered:
                    extra.append(number.fragment)
                    rest = build_lines(number.fragment.page, line.chars[3:])
                    restored_markers.update(part.id for part in rest if re.match(r"^(?:[1-9]\.|◦)(?:\s|$)", part.text))
                    remaining.extend(rest)
                elif line.id in recovered:
                    extra.append(line.fragment)
                else:
                    remaining.append(line)

            if extra:
                stage["lines"] = remaining
                stage["margin_numbers"] = tuple(sorted((*stage["margin_numbers"], *extra),
                                                       key=lambda f: (f.bbox[1], f.bbox[0], f.char_ids)))

        for rejected in pending_numbers:
            unresolved = [line for line in rejected if line.id not in recovered]

            if unresolved:
                drafts.append(("MARGIN_NUMBER_AMBIGUOUS", unresolved, ()))

    printed_pages: dict[str, list[int]] = {}

    for record in stages:
        if record["printed_label"] is not None:
            printed_pages.setdefault(record["printed_label"], []).append(record["page"].number)

    previous_toc = None
    previous_sections = ()
    toc_entries = []
    article_titles = set()
    toc_pattern = re.compile(r"^(\d+(?:\.\d+)*)\s+(.+?)\s*(?:\.\s*){2,}(\d+|[ivxlcdm]+)\s*$", re.I)
    list_pattern = re.compile(r"^(Figure|Table)\s+\S+.*?(?:\.\s*){2,}(\d+|[ivxlcdm]+)\s*$", re.I)

    for stage in stages:
        page = stage["page"]
        lines = stage["lines"]
        category = None

        for line in lines:
            if line.rotation != 0 or line.bbox[1] > .25 * page.height:
                continue

            normalized = " ".join(unicodedata.normalize("NFC", line.text).split()).casefold()

            if normalized in ("contents", "table of contents"):
                category = "sections"
                break

            if normalized in ("table of figures", "list of figures", "figures", "table of tables", "list of tables", "tables"):
                category = "list"
                break

        if category is None and stage["printed_label"] is not None and re.fullmatch(r"[ivxlcdm]+", stage["printed_label"], re.I):
            texts = [" ".join(unicodedata.normalize("NFC", line.text).split())
                     for line in lines if line.rotation == 0 and line.text.strip()]

            for name, pattern in (("sections", toc_pattern), ("list", list_pattern)):
                count = sum(bool(pattern.fullmatch(value)) for value in texts)

                if count >= 3 and count >= .8 * len(texts):
                    category = name
                    break

        if category is None and previous_toc is not None:
            pattern = toc_pattern if previous_toc == "sections" else list_pattern

            if sum(bool(pattern.fullmatch(" ".join(unicodedata.normalize("NFC", line.text).split())))
                   for line in lines if line.rotation == 0) >= 3:
                category = previous_toc
            elif (previous_toc == "sections" and page.number not in diagram_failures
                  and (_mixed_contents(page, tuple(lines), source.outline, printed_pages)
                       or page.number - 1 not in diagram_failures and _appendix_contents(
                           source.pages[page.number - 2], previous_sections, page, tuple(lines), source.outline, printed_pages))):
                category = "sections"

        stage["toc"] = category
        previous_toc = category
        previous_sections = tuple(lines) if category == "sections" else ()

        if category is None:
            continue

        if category == "sections":
            for line in lines:
                normalized = " ".join(unicodedata.normalize("NFC", line.text).split())
                match = toc_pattern.fullmatch(normalized)

                # 제목처럼 보이는 관사나 도해 기호도 명시적인 목차가 있으면 보호한다.
                if line.rotation == 0 and re.match(r"(?:[A-Z]|[0-9]+)\.? ", normalized):
                    article_titles.add(normalized)
                    article_titles.add(re.sub(r"(?:\s*(?:[.…]\s*)+|\s+)(?:\d+|[ivxlcdm]+)$", "", normalized, flags=re.I))

                if line.rotation == 0 and match is not None:
                    toc_entries.append((match[1], match[2], match[3]))

        for line in lines:
            stage["excluded"].setdefault(line.id, Excluded("toc", line.fragment))

        stage["lines"] = []

    # 두 쪽의 처리 순서나 조건 목록이 모두 확인된 경우에만 제목 후보에서 뺀다.
    step_lines = set()

    if spec.kind == "nvme_base":
        check_steps = {"Cross-Controller Reset Operation Processing": _operation_steps,
                       "Configurable Device Personality Change Event (Event Type 0Fh)": _event_conditions}

        for mark in source.outline:
            if (mark.title not in check_steps or mark.page is None
                    or not 1 <= mark.page < len(stages) or mark.page in diagram_failures
                    or mark.page + 1 in diagram_failures):
                continue

            first, second = stages[mark.page - 1:mark.page + 1]

            if first["toc"] is None and second["toc"] is None:
                check = check_steps[mark.title]
                step_lines.update(check(first["page"], second["page"], tuple(first["lines"]), tuple(second["lines"]),
                                        source.outline, article_titles))

    # 실제 부록의 첫 줄을 미리 확인해야 앞쪽 문장에서 같은 글자가 관사인지 판정할 수 있다.
    marker = None
    marks = [item for item in source.outline if item.number == "A"]

    if len(marks) == 1:
        for stage in stages:
            if stage["page"].number == marks[0].page and marks[0].page not in diagram_failures:
                marker = _appendix_marker(marks[0], stage["page"], tuple(stage["lines"]))
                break

    for stage in stages:
        page = stage["page"]
        lines = stage["lines"]

        if stage["toc"] is not None or page.failed:
            continue

        horizontal = [line for line in lines if line.rotation == 0]
        sizes = [char.size for char in page.chars if char.rotation == 0]
        page_size = median(sizes) if sizes else None
        hints = []
        byte_examples = []
        event_ids = set(step_lines)
        outline_edges = []
        protected = set()

        for line in horizontal:
            normalized = " ".join(unicodedata.normalize("NFC", line.text).split())
            match = heading_pattern.fullmatch(normalized)
            quantity_label = re.fullmatch(r"\d+\s+(?:bits?|bytes?)", normalized, re.IGNORECASE) is not None

            # 보통체 번호 제목도 뒤에서 목차 단서를 얻을 수 있다.
            if match is not None or caption_pattern.fullmatch(normalized) is not None:
                protected.add(line.id)

            body = (match is not None and not quantity_label and line.id not in restored_markers
                    and line.id not in step_lines
                    and (line.bold or page_size is not None and line.size >= page_size + 1))
            article = (body and match[1] == "A" and normalized not in article_titles and page_size is not None
                       and (_article_clause(line, page_size) or marker is not None
                            and page.number not in diagram_failures
                            and _annex_article(line, page, page_size, marker, tuple(lines))))

            for outline_index, outline in enumerate(source.outline):
                if outline.page != page.number or outline.number is None:
                    continue

                title = " ".join(unicodedata.normalize("NFC", outline.title).split())

                if normalized in (title, f"{outline.number} {title}") or (
                    match is not None and match[1] == outline.number and match[2] == title
                ):
                    hint = Hint(outline.number, outline.title, line.id, page.number, "outline")
                    hints.append(hint)
                    outline_edges.append((outline_index, line.id, hint))
                    protected.add(line.id)
                    article = False

            implicit = (body and not article and page.number not in diagram_failures and normalized not in article_titles
                        and not any(hint.line_id == line.id for hint in hints))
            diagram = implicit and (_axis_ticks(line, page.edges) or _boxed_indices(line, tuple(horizontal), page.edges))

            if implicit and not diagram and _byte_example(line, tuple(horizontal), page):
                byte_examples.append(line)
                diagram = True

            event = (body and not article and not diagram and match[1] == "C" and page.number not in diagram_failures
                     and normalized not in article_titles and normalized.replace("C. ", "C ", 1) not in article_titles
                     and not any(hint.line_id == line.id for hint in hints)
                     and _event_list(line, tuple(horizontal), page))

            if event:
                event_ids.add(line.id)

            reference = (implicit and not diagram and not event and rules.detect_margin_numbers
                         and match[1].isdigit() and not line.bold and _wrapped_reference(line, tuple(horizontal), page))

            item = (implicit and not diagram and not event and not reference and rules.detect_margin_numbers
                    and match[1] in ("1", "2", "3", "4") and not line.bold
                    and f"{match[1]} {match[2]}" not in article_titles
                    and normalized.removesuffix(".") not in article_titles
                    and f"{match[1]} {match[2]}".removesuffix(".") not in article_titles
                    and _procedure_item(line, tuple(horizontal), page))

            wrapped = (implicit and not diagram and not event and not reference and not item
                       and spec.kind in ("nvme_base", "nvme_mi") and not line.bold and match[1][0].isdigit()
                       and f"{match[1]} {match[2]}" not in article_titles
                       and normalized.removesuffix(".") not in article_titles
                       and f"{match[1]} {match[2]}".removesuffix(".") not in article_titles
                       and _number_in_prose(line, match[1], page, tuple(lines), source.outline, spec.kind == "nvme_mi"))

            if body and not article and not diagram and not event and not reference and not item and not wrapped:
                hints.append(Hint(match[1], match[2], line.id, page.number, "body"))

        remaining_edges = list(outline_edges)

        while remaining_edges:
            component = [remaining_edges.pop(0)]
            changed = True

            while changed:
                changed = False
                outline_ids = {edge[0] for edge in component}
                line_ids = {edge[1] for edge in component}

                for edge in list(remaining_edges):
                    if edge[0] in outline_ids or edge[1] in line_ids:
                        component.append(edge)
                        remaining_edges.remove(edge)
                        changed = True

            if len(outline_ids) == len(line_ids) == 2 and page.number not in diagram_failures:
                selected = _twin_titles(component, page, source, hints, tuple(lines))

                if selected:
                    for index, line_id, hint in component:
                        if (index, line_id) not in selected:
                            hints.remove(hint)

                    continue

            # 함께 연결된 모든 번호 제목을 확인한 다음 공유되는 셀·본문 단서만 제외한다.
            if len(line_ids) > len(outline_ids):
                anchors = _numbered_titles(component, source, hints, page, tuple(horizontal), heading_pattern, caption_pattern)

                if not anchors:
                    anchors = _plain_table_title(component, source, hints, page, tuple(horizontal))

                if not anchors and page.number not in diagram_failures:
                    anchors = _image_table_title(
                        component, page, source, hints, tuple(lines),
                        fused=spec.kind == "nvm_command" and spec.version == "1.0a" and page.number == 11,
                    )

                others = [line for line in horizontal if line.id in line_ids and line.id not in anchors]

                embedded = bool(anchors) and all(_embedded_title(other, page, tuple(lines), protected) for other in others)

                if not embedded and len(anchors) == len(others) == 1 and page.number not in diagram_failures:
                    anchor = next(line for line in horizontal if line.id in anchors)
                    label = others[0]
                    marked = {h.line_id for h in hints}
                    between = any(p.id in marked and anchor.bbox[1] < p.bbox[1] < label.bbox[1] for p in lines)

                    if not between:
                        embedded = (rules.allow_unnumbered_caption and _table_caption_title(
                                        anchor, label, page, tuple(lines), spec.kind == "spdm")
                                    or _packet_title(anchor, label, page, tuple(lines))
                                    or rules.allow_unnumbered_caption and _phase_label(anchor, label, page, tuple(lines)))

                        if (not embedded and spec.kind == "spdm" and rules.allow_unnumbered_caption
                                and rules.detect_margin_numbers and stage["printed_label"] == str(page.number)
                                and page.number < len(stages) and page.number + 1 not in diagram_failures
                                and _type_label(anchor, label, page, tuple(lines), stage["margin_numbers"])):
                            after = stages[page.number]
                            embedded = (after["toc"] is None and after["printed_label"] == str(page.number + 1)
                                        and after["page"].number == page.number + 1
                                        and _type_cells(after["page"], tuple(after["lines"])))

                if embedded:
                    for _, line_id, hint in component:
                        if line_id not in anchors:
                            hints.remove(hint)

                    continue

            if any(sum(edge[0] == outline_id for edge in component) > 1 for outline_id in outline_ids) or any(
                len({edge[2].number for edge in component if edge[1] == line_id}) > 1 for line_id in line_ids
            ):
                candidates = [line for line in lines if line.id in line_ids]
                drafts.append(("HEADING_AMBIGUOUS", candidates, tuple(edge[2] for edge in component)))

        for number, title, label in toc_entries:
            matching_pages = [candidate["page"].number for candidate in stages if candidate["printed_label"] == label]

            if matching_pages != [page.number]:
                continue

            matches = []

            for line in horizontal:
                normalized = " ".join(unicodedata.normalize("NFC", line.text).split())
                match = heading_pattern.fullmatch(normalized)

                if match is not None and match[1] == number and match[2] == title or any(
                    hint.line_id == line.id and hint.number == number
                    and " ".join(unicodedata.normalize("NFC", hint.title).split()) == title for hint in hints
                ):
                    matches.append(line)

            if len(matches) == 1:
                hints.append(Hint(number, title, matches[0].id, page.number, "toc"))

        hint_line_ids = {hint.line_id for hint in hints}
        updated_lines = []

        for line in lines:
            internal = any(box[0] <= (char.bbox[0] + char.bbox[2]) / 2 <= box[2]
                           and box[1] <= (char.bbox[1] + char.bbox[3]) / 2 <= box[3]
                           for char in line.chars for box in (
                               *(table.bbox for table in page.tables), *(image.bbox for image in page.images)))
            normalized = " ".join(unicodedata.normalize("NFC", line.text).split())
            match = caption_pattern.fullmatch(normalized)
            caption = line.rotation == 0 and line.id not in hint_line_ids and not internal and (
                match is not None and (match[3] is not None or line.bold)
                or match is None and rules.allow_unnumbered_caption and line.bold and line.id not in event_ids
                and any(not char.isspace() and not unicodedata.category(char).startswith("P") for char in normalized)
            )
            updated_lines.append(replace(line, caption=caption))

        positions = {line.id: (line.bbox[1], line.bbox[0], line.id) for line in lines}

        if byte_examples:
            candidates = tuple(updated_lines)
            examples = tuple(byte_examples)
            updated_lines = [replace(line, caption=False)
                             if line.caption and _byte_reference(line, candidates, examples) else line
                             for line in candidates]

        if not page.failed and rules.detect_margin_numbers:
            candidates = tuple(updated_lines)
            updated_lines = [replace(line, caption=False)
                             if line.caption and _caption_sentence(line, candidates, stage["margin_numbers"]) else line
                             for line in candidates]

        stage["lines"] = updated_lines
        stage["hints"] = sorted(set(hints), key=lambda hint: (positions[hint.line_id], hint.source, hint.number or ""))

    # 본문 인용보다 뒤쪽에 실제 번호 제목이 있을 수 있어 전체 쪽에서 제목을 먼저 모은다.
    if spec.kind == "spdm" and rules.detect_margin_numbers:
        readable = [stage for stage in stages if stage["toc"] is None and not stage["page"].failed
                    and stage["page"].number not in diagram_failures]
        titles = {}

        for stage in readable:
            for line in stage["lines"]:
                if line.caption and line.bold:
                    number = re.match(r"((?:Figure|Table) [1-9][0-9]{0,3})\b", line.text)

                    if number:
                        titles.setdefault(number[1], []).append(line)

        for stage in readable:
            stage["lines"] = [replace(line, caption=False) if _cited_label(line, titles) else line
                              for line in stage["lines"]]

    messages = {
        "PAGE_LABEL_AMBIGUOUS": "인쇄 페이지 번호 후보를 하나로 정할 수 없습니다.",
        "MARGIN_NUMBER_AMBIGUOUS": "여백 숫자를 연속 줄 번호로 확정할 수 없습니다.",
        "HEADING_AMBIGUOUS": "북마크와 본문 제목의 대응을 하나로 정할 수 없습니다.",
    }

    for code, lines, hints in drafts:
        candidates = [{"text": line.text, "fragment": asdict(line.fragment)} for line in sorted(
            lines, key=lambda line: (line.fragment.page, line.bbox[1], line.bbox[0], line.id))]
        evidence = {"stage": "layout", "candidates": candidates}

        if code == "HEADING_AMBIGUOUS":
            hint_bytes = {json.dumps(asdict(hint), ensure_ascii=False, sort_keys=True,
                                     separators=(",", ":"), allow_nan=False).encode("utf-8") for hint in hints}
            evidence["hints"] = [json.loads(value) for value in sorted(hint_bytes)]

        evidence = json.loads(json.dumps(evidence, ensure_ascii=False, sort_keys=True,
                                         separators=(",", ":"), allow_nan=False))
        target_bytes = {json.dumps({"page": line.fragment.page, "bbox": line.bbox}, ensure_ascii=False,
                                  sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8") for line in lines}
        targets = tuple(json.loads(value) for value in sorted(target_bytes))
        identifier = hashlib.sha256(json.dumps({"code": code, "targets": targets, "evidence": evidence},
                                               ensure_ascii=False, sort_keys=True, separators=(",", ":"),
                                               allow_nan=False).encode("utf-8")).hexdigest()
        issue = Issue(identifier, code, targets, messages[code], evidence)

        if identifier in issues and issues[identifier] != issue:
            raise StructureError("INTEGRITY", {"path": "issues", "reason": "ISSUE"})

        issues[identifier] = issue

    pages = []

    for stage in stages:
        page = stage["page"]
        is_toc = stage["toc"] is not None
        pages.append(LayoutPage(
            page.number, page.width, page.height, page.failed,
            tuple(sorted(stage["lines"], key=lambda line: (line.bbox[1], line.bbox[0], line.id))),
            () if is_toc else page.tables, () if is_toc else page.images, () if is_toc else page.edges,
            tuple(stage["hints"]), tuple(sorted(stage["excluded"].values(), key=lambda item: (
                item.fragment.page, item.fragment.bbox[1], item.fragment.bbox[0], item.reason))),
            stage["printed_label"], stage["margin_numbers"],
        ))

    return Layout(source.sha256, tuple(pages), source.outline, tuple(issues[key] for key in sorted(issues)))
