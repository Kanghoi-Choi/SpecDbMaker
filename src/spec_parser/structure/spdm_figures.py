"""SPDM 도해의 시각적 연결과 실제 표제를 표 후보와 구분한다."""

from __future__ import annotations

import re
from dataclasses import dataclass

from spec_parser.types import Box, Edge, LayoutPage, Line, TableCandidate


@dataclass(frozen=True, slots=True)
class Diagram:
    """표나 본문으로 나누지 않고 한 그림에 보존할 원문 근거."""

    box: Box
    title: Line
    lines: tuple[Line, ...]
    edges: tuple[Edge, ...]
    tables: tuple[TableCandidate, ...]


def _rectangles(edges: tuple[Edge, ...]) -> tuple[Box, ...]:
    """같은 끝점을 공유하는 수평·수직 네 변을 찾는다."""

    rows = {(a, b, c) for e in edges if e.orientation == "h" for a, b, c, d in (e.bbox,)
            if b == d and a < c}
    sides = {}

    for edge in edges:
        a, b, c, d = edge.bbox

        if edge.orientation == "v" and a == c and b < d:
            sides.setdefault((b, d), set()).add(a)

    frames = [(x, y, z, w) for (y, w), columns in sides.items() for x in columns for z in columns
              if x < z and (x, y, z) in rows and (x, w, z) in rows]

    return tuple(sorted(frames, key=lambda b: (b[1], b[0], b[3], b[2])))


def _chain_arrows(chain: tuple[Box, ...], edges: tuple[Edge, ...]) -> bool:
    """한 열에서 제목 아래의 구분선과 각 인증서 상자 사이의 아래쪽 화살표를 확인한다."""

    x, y, z, w = chain[0]
    middle = (x + z) / 2

    if not any(e.orientation == "h" and w < b == d < chain[1][1] and x - 6 < a < x and z < c < z + 6
               for e in edges for a, b, c, d in (e.bbox,)):
        return False

    for above, below in zip(chain[1:], chain[2:]):
        start, end = above[3], below[1]
        stems = [(a, d) for e in edges if e.orientation == "v" for a, b, c, d in (e.bbox,)
                 if a == c and abs(a - middle) < .05 and abs(b - start) < 3 and b < d < end]

        if len(stems) != 1:
            return False

        axis, tip = stems[0]
        caps = [(a, b, c) for e in edges if e.orientation == "h" for a, b, c, d in (e.bbox,)
                if b == d and abs(b - tip) < .05 and 6 < c - a < 8 and abs((a + c) / 2 - axis) < .05]

        if len(caps) != 1:
            return False

        left, base, right = caps[0]
        bends = [(a, c, d) for e in edges if e.orientation == "other" for a, b, c, d in (e.bbox,)
                 if abs(b - base) < .05 and abs(end - d) < 1 and 7 < d - b < 12 and left - .05 < a < c < right + .05]

        if (len(bends) != 2 or abs(bends[0][2] - bends[1][2]) > .05
                or any(abs(a - p) > .05 or abs(c - q) > .05
                       for (a, c, _), (p, q) in zip(sorted(bends), ((left, axis), (axis, right))))):
            return False

    return True


def _certificate_models(diagram: Diagram) -> bool:
    """세 인증서 모델의 상자와 내부 낱말, 각 모형의 화살표 연결을 대조한다."""

    if diagram.tables or len(diagram.edges) != 127 or len(diagram.lines) != 31:
        return False

    boxes = [box for box in _rectangles(diagram.edges) if box != diagram.box]
    heads = sorted(boxes[:3])
    endings = (("Device Certificate",),
               ("Device Certificate CA", "Alias Intermediate CA", "...", "Alias Certificate"),
               ("Generic Leaf Certificate",))

    if (len(boxes) != 18 or any(a[2] >= b[0] for a, b in zip(heads, heads[1:]))
            or max(b[1] for b in heads) - min(b[1] for b in heads) > 1):
        return False

    used = set()

    for head, model, tail in zip(heads, ("DeviceCert", "AliasCert", "GenericCert"), endings):
        chain = tuple(b for b in boxes if abs((b[0] + b[2] - head[0] - head[2]) / 2) < .05)
        names = (model + " Model", "Root CA", "Intermediate CA", "...") + tail

        if (len(chain) != len(names) or chain[0] != head or any(a[3] >= b[1] for a, b in zip(chain, chain[1:]))
                or not _chain_arrows(chain, diagram.edges)):
            return False

        for box, name in zip(chain, names):
            x, y, z, w = box
            rows = sorted((line for line in diagram.lines for a, b, c, d in (line.bbox,)
                           if x < a < c < z and y < (b + d) / 2 < w), key=lambda line: line.bbox[1])

            if (" ".join(line.fragment.raw_text.strip() for line in rows) != name
                    or any(line.id in used or line.bold != (box == head) for line in rows)):
                return False

            used.update(line.id for line in rows)

    return len(used) == len(diagram.lines)


def _caption_position(page: LayoutPage, previous: LayoutPage | None, box: Box, title: Line) -> bool:
    """같은 쪽 아래의 표제 또는 바로 앞 쪽 마지막 표제와 여백 번호를 맞춘다."""

    x, y, z, w = box
    a, b, c, d = title.bbox
    owner = page if title.fragment.page == page.number else previous

    if (not owner or owner.failed or title.fragment.page != owner.number or not title.caption or not title.bold or title.rotation != 0
            or not title.chars or title.text != title.fragment.raw_text or not 8 <= title.size <= 11
            or title.fragment.char_ids != tuple(c.id for c in title.chars)
            or title.text != "".join(c.text for c in title.chars) or any(c.rotation != 0 for c in title.chars)
            or any(line.id != title.id and line.text.strip() and line.bbox[1] < d and b < line.bbox[3]
                   for line in owner.lines)
            or any(q.bbox[1] < d and b < q.bbox[3] for q in (*owner.image_boxes, *owner.table_candidates))):
        return False

    numbers = [f for f in owner.margin_numbers if f.bbox[1] < d and b < f.bbox[3]]

    if len(numbers) != 1 or not re.fullmatch(r"[1-9][0-9]{0,5}", numbers[0].raw_text):
        return False

    if owner is page:
        return (0 < b - w <= 1.5 * title.size and x < a < c < z and abs((a + c - x - z) / 2) < 2
                and not any(line.text.strip() and line.bbox[1] < b and w < line.bbox[3] for line in page.lines)
                and not any(e.bbox[1] < b and w < e.bbox[3]
                            for e in (*page.edges, *page.image_boxes, *page.table_candidates)))

    tail = tuple(e for e in owner.edges if e.bbox[3] > b)

    if tail and (len(tail) != 4 or not any(top > .9 * owner.height and end - top < 1 and right - left > .7 * owner.width
                                           for left, top, right, end in _rectangles(tail))):
        return False

    return (owner.number + 1 == page.number and b > owner.height / 3 and abs(a - x) < 1 and c < z
            and max(owner.margin_numbers, key=lambda f: f.bbox[1]) == numbers[0]
            and not any(line.bbox[1] >= d and line.text.strip() for line in owner.lines)
            and not any(line.text.strip() and line.bbox[1] < y for line in page.lines)
            and not any(q.bbox[3] > d for q in (*owner.image_boxes, *owner.table_candidates))
            and not any(q.bbox[1] < y for q in (*page.edges, *page.image_boxes, *page.table_candidates))
            and bool(page.margin_numbers) and abs(page.margin_numbers[0].bbox[1] - y) < title.size
            and page.margin_numbers[0].raw_text == str(int(numbers[0].raw_text) + 1))


def _panel(page: LayoutPage, box: Box, title: Line) -> Diagram | None:
    """원문 외곽을 가로지르는 요소가 없을 때만 내부의 문자와 선·표 후보를 모은다."""

    x, y, z, w = box

    if any(x < c and a < z and y < d and b < w for item in page.image_boxes for a, b, c, d in (item.bbox,)):
        return None

    lines = tuple(line for line in page.lines if line.bbox[1] < w and y < line.bbox[3])
    edges = tuple(e for e in page.edges if e.bbox[1] <= w and y <= e.bbox[3])
    tables = tuple(q for q in page.table_candidates if q.bbox[1] < w and y < q.bbox[3])

    if any(a < x or c > z or b < y or d > w for part in (*lines, *edges, *tables) for a, b, c, d in (part.bbox,)):
        return None

    if (not lines or any(line.rotation != 0 or not line.chars
                         or line.fragment.raw_text != "".join(c.text for c in line.chars) for line in lines)
            or any(c.rotation != 0 for line in lines for c in line.chars)):
        return None

    for table in tables:
        left, top, right, bottom = table.bbox
        cells = sorted(cell for cell in table.cells if cell is not None)

        if not cells or len(cells) != len(table.cells):
            return None

        for i, (a, b, c, d) in enumerate(cells):
            if not (left <= a < c <= right and top <= b < d <= bottom):
                return None

            for j in range(i + 1, len(cells)):
                start, high, _, low = cells[j]

                if start >= c:
                    break

                if high < d and b < low:
                    return None

    return Diagram(box, title, lines, edges, tables)


def _log_indices(table: TableCandidate, lines: tuple[Line, ...], heading: str, count: int) -> tuple[Box, ...]:
    """첫 열의 인쇄된 머리글과 연속 번호를 확인하고 번호별 영역을 돌려준다."""

    if any(cell is None for cell in table.cells):
        return ()

    column = sorted(cell for cell in table.cells if cell is not None and cell[0] == table.bbox[0])

    if (len(column) != count + 1 or any(x >= z or y >= w or z != column[0][2] for x, y, z, w in column)
            or any(p[3] != q[1] for p, q in zip(column, column[1:])) or column[-1][3] != table.bbox[3]):
        return ()

    for index, (x, y, z, w) in enumerate(column):
        chars = [c for line in lines for c in line.chars for a, b, r, d in (c.bbox,)
                 if x < (a + r) / 2 < z and y < (b + d) / 2 < w]
        chars.sort(key=lambda c: (c.bbox[1], c.bbox[0]))

        if "".join(c.text for c in chars) != (str(index) if index else heading):
            return ()

    return tuple(column[1:])


def _measurement_log(diagram: Diagram) -> bool:
    """측정 응답과 로그를 한 그림으로 잇는 두 격자와 일곱 개의 연결선을 확인한다."""

    if len(diagram.tables) != 2 or len(diagram.lines) != 66 or len(diagram.edges) != 371:
        return False

    left, right = sorted(diagram.tables, key=lambda q: q.bbox[0])
    gap = right.bbox[0] - left.bbox[2]

    if (len(left.cells) != 9 or len(right.cells) != 74 or not 25 < gap < 32
            or not right.bbox[1] < left.bbox[1] < left.bbox[3] < right.bbox[3]):
        return False

    for table, label in ((left, "SPDM MEASUREMENTS response"), (right, "DMTF Measurement Extension Log MELEntriesField")):
        x, y, z, w = table.bbox
        titles = sorted((line for line in diagram.lines for a, b, c, d in (line.bbox,)
                         if abs(a - x) < 2 and c < z and d < y), key=lambda line: line.bbox[1])

        if (not titles or not all(line.bold for line in titles) or y - titles[-1].bbox[3] > 5
                or " ".join(line.fragment.raw_text.strip() for line in titles) != label):
            return False

    responses = _log_indices(left, diagram.lines, "Index", 2)
    entries = _log_indices(right, diagram.lines, "MELIndex", 11)
    strokes = [e.bbox for e in diagram.edges for a, b, c, d in (e.bbox,) if a != c and b != d]

    if not responses or not entries or len(strokes) != 7:
        return False

    pairs = ((1, 2), (1, 3), (1, 9), (2, 5), (2, 6), (2, 7), (2, 11))

    for i, j in pairs:
        _, y, _, w = responses[i - 1]
        _, top, _, bottom = entries[j - 1]
        connected = [s for s in strokes for a, b, c, d in (s,)
                     if abs(a - left.bbox[2]) < .6 and abs(c - right.bbox[0]) < .6
                     and ((y < b < w and top < d < bottom) or (y < d < w and top < b < bottom))]

        if len(connected) != 1:
            return False

        strokes.remove(connected[0])

    return True


def page_diagram(page: LayoutPage, previous: LayoutPage | None) -> Diagram | None:
    """SPDM의 격자와 겹치는 한 도해에 대응하는 표제와 닫힌 외곽을 찾는다."""

    if page.failed or not page.margin_numbers or not page.edges:
        return None

    sources = (page,) if previous is None else (previous, page)
    checks = {"SPDM certificate chain models": _certificate_models,
              "Measurement Extension Log Example": _measurement_log}
    titles = [(line, checks[m[1]]) for owner in sources for line in owner.lines if line.caption and line.bold
              and (m := re.fullmatch(r"Figure [1-9][0-9]{0,3} — (.+)", line.text)) and m[1] in checks]

    if not titles:
        return None

    matched = []

    for box in _rectangles(page.edges):
        x, y, z, w = box

        if not (0 < x < z < page.width and 0 < y < w < page.height and z - x > .5 * page.width
                and w - y > .15 * page.height and y < .2 * page.height):
            continue

        for title, check in titles:
            if not _caption_position(page, previous, box, title):
                continue

            diagram = _panel(page, box, title)

            if diagram is not None and check(diagram):
                matched.append(diagram)

    return matched[0] if len(matched) == 1 else None
