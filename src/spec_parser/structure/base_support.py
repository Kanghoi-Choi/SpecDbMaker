"""NVMe Base의 명령 지원 표에서 표제 배경과 두 층의 열 이름을 대조한다."""

from __future__ import annotations

import re

from spec_parser.types import Box, Cell, Char, Edge, Element, LayoutPage, Line


def support_frame(
    page: LayoutPage, title: Line, table: Box, boxes: tuple[Box, ...], strokes: tuple[Edge, ...],
) -> tuple[Box, ...]:
    """표제와 본체의 인쇄 위치에서 좌우에 같은 여백을 둔 두 사각형만 대조한다."""

    if (page.failed or len(boxes) not in (1, 2) or not title.bold or not title.caption or title.rotation != 0
            or not re.fullmatch(r"Figure [1-9][0-9]{0,3}: Fabrics Command Support Requirements ", title.text)
            or title.text != title.fragment.raw_text or title.fragment.page != page.number or not title.chars):
        return ()

    x, y, _, w = boxes[0]
    z = boxes[-1][2]
    a, b, c, d = title.bbox
    gap = table[1] - w
    eps = 1e-9

    if (not x + 5.4 + eps < a < c < z - 5.4 - eps
            or not 31.18 + eps < w - y < 31.34 - eps or not 13.4 + eps < b - y < 13.6 - eps
            or not 7.7 + eps < w - d < 7.95 - eps
            or abs(x - table[0]) > .025 + eps or abs(z - table[2]) > .025 + eps
            or not (.3 + eps < gap < .42 - eps or .54 + eps < gap < .57 - eps)
            or any(l.id != title.id and l.bbox[0] < z and l.bbox[2] > x
                   and l.bbox[1] < w and l.bbox[3] > y for l in page.lines)
            or any(i.bbox[0] < z and i.bbox[2] > x and i.bbox[1] < w and i.bbox[3] > y for i in page.image_boxes)):
        return ()

    outer = (x, y, z, w)
    inner = (x + 5.4, y, z - 5.4, w)

    return (outer, inner) if _support_edges(page, boxes, strokes, outer, inner) else ()


def _support_labels(cells: tuple[Cell, ...], columns: int) -> bool:
    """두 행을 차지하는 바깥 열과 지원 구분 아래의 실제 세 열을 대조한다."""

    if columns not in (6, 7):
        return False

    offset = columns - 4
    top, bottom = (sorted((c for c in cells if c.row == n), key=lambda c: c.column) for n in (0, 1))
    names = (("Command ", "Opcode Value ", "Fabrics Command Type ") if columns == 7
             else ("Command ", "Combined Opcode Value "))

    if (len(top) != offset + 2 or len(bottom) != 3
            or any(c.value_state != "present" or not c.text or not c.fragments or c.nested_table_ids
                   or any(f.role != "content" or f.rotation != 0 for f in c.fragments) for c in top + bottom)
            or tuple(c.text for c in top[:offset]) != names or top[-1].text != "Reference "
            or any((c.column, c.rowspan, c.colspan) != (i, 2, 1) for i, c in enumerate(top[:offset]))
            or (top[-1].column, top[-1].rowspan, top[-1].colspan) != (columns - 1, 2, 1)
            or (top[-2].column, top[-2].rowspan, top[-2].colspan) != (offset, 1, 3)):
        return False

    return (tuple(c.text for c in bottom) == ("I/O ", "Administrative ", "Discovery ")
            and all((c.column, c.rowspan, c.colspan) == (i, 1, 1) for i, c in enumerate(bottom, offset)))


def support_header(
    title: str, cells: tuple[Cell, ...], columns: int, chars: tuple[Char, ...],
) -> bool:
    """명령 이름과 지원 구분, 위첨자 및 마지막 공백의 행과 원문 순서를 확인한다."""

    fabrics = columns == 7
    name = "Fabrics" if fabrics else "Common I/O"

    if (not title.endswith(f": {name} Command Support Requirements ") or not chars
            or not _support_labels(cells, columns)):
        return False

    first = next((c for c in cells if c.row == 2 and c.column == 0), None)
    cell = next(c for c in cells if c.row == 0 and c.column == columns - 4)
    match = re.fullmatch(r"p([1-9][0-9]*):c([0-9]+)", chars[0].id)
    expected = "Controller Support Requirements" + ("1, 2 " if fabrics else " 1 ")
    raw = {key: letter for f in cell.fragments for key, letter in zip(f.char_ids, f.raw_text)}

    if (not match or not first or first.text not in ("Property Set " if fabrics else "Flush ", "Vendor Specific ")
            or "".join(c.text for c in chars) != expected or len(chars) != len(expected)
            or sum(len(f.char_ids) for f in cell.fragments) != len(raw) or len(raw) != len(chars)
            or any(f.page != int(match[1]) or len(f.char_ids) != len(f.raw_text) for f in cell.fragments)
            or any(c.rotation != 0 or not re.fullmatch(r"(?:[A-Z]{6}\+)?Arial-BoldMT", c.font)
                   or abs(c.size - 9) > .01 + 1e-9 or c.id != f"p{match[1]}:c{i}" or raw.get(c.id) != c.text
                   for i, c in enumerate(chars, int(match[2])))):
        return False

    start = 31 if fabrics else 32
    y = chars[0].bbox[1]

    return (all(4.95 + 1e-9 < y - c.bbox[1] < 5.06 - 1e-9 for c in chars[start:-1])
            and all(abs(c.bbox[1] - y) < .01 - 1e-9 for c in chars[:start] + chars[-1:])
            and all(-.25 + 1e-9 < b.bbox[0] - a.bbox[2] < .35 - 1e-9 for a, b in zip(chars[start - 1:], chars[start:])))


def separate_support(left: Element, right: Element, page: int) -> bool:
    """두 층의 지원 머리가 같아도 서로 다른 명령 집합에서 완결된 두 표는 구분한다."""

    if (not left.section_id or left.section_id != right.section_id or any(
            t.kind != "table" or t.ownership != "section" or t.uncertain or t.related_ids or t.merge or not t.caption
            or t.caption.marker or not t.fragments or any(f.page != number for f in t.fragments)
            for t, number in ((left, page), (right, page + 1)))):
        return False

    prior = re.fullmatch(r"Figure ([1-9][0-9]{0,3}): Fabrics Command Support Requirements ", left.caption.text)

    if not prior or right.caption.text != f"Figure {int(prior[1]) + 1}: Common I/O Command Support Requirements ":
        return False

    for data, rows, columns, command in ((left.content, 11, 7, "Property Set "), (right.content, 13, 6, "Flush ")):
        if (data.rows != rows or data.columns != columns or data.header_rows != (0, 1)
                or not _support_labels(data.cells, columns) or any(c.value_state == "unread" for c in data.cells)):
            return False

        labels = [c for c in data.cells if c.column == 0 and c.row >= 2]

        if (len(labels) != rows - 2 or labels[0].text != command or labels[-3].text != "Vendor Specific "
                or labels[-3].colspan != columns or labels[-1].colspan != columns
                or not (labels[-1].text or "").startswith("Notes: 1. O/M/P definition: ")):
            return False

    return True


def _support_edges(
    page: LayoutPage, boxes: tuple[Box, ...], strokes: tuple[Edge, ...], outer: Box, inner: Box,
) -> bool:
    """위아래 선 일부가 빠진 후보와 원본 두 사각형의 획을 각각 확인한다."""

    x, y, z, w = outer
    left, _, right, _ = inner
    split = len(boxes) == 2
    groups = ((x, y, left, w), (right, y, z, w)) if split else (outer,)
    margin = .001 - 1e-9

    if (len(boxes) != len(groups) or len(strokes) != (4 if split else 6)
            or any(abs(u - v) >= margin for a, b in zip(boxes, groups) for u, v in zip(a, b))):
        return False

    all_edges = [Edge(s, k) for low, high in ((x, z), (left, right))
                 for s, k in (((low, y, high, y), "h"), ((low, w, high, w), "h"),
                              ((low, y, low, w), "v"), ((high, y, high, w), "v"))]
    kept = [e for e in all_edges if e.orientation == "v" or not split and e.bbox[1] == y]
    source = [e for e in page.edges for a, b, c, d in (e.bbox,)
              if (x - margin < a <= c < z + margin and y - margin < b <= d < w + margin
                  and (b < w - margin or c - a > right - left - margin))]

    for actual, expected in ((strokes, kept), (source, all_edges)):
        if len(actual) != len(expected) or any(not any(
                p.orientation == q.orientation and all(abs(t - u) < margin for t, u in zip(p.bbox, q.bbox))
                for p in actual) for q in expected):
            return False

    return True
