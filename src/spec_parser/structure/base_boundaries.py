"""NVMe Base에서 두 쪽 사이의 필드 순서, 열 경계와 제목의 관계를 대조한다."""

from __future__ import annotations

import re
from dataclasses import replace

from spec_parser.types import Element, LayoutPage, TableContent


def _register_lines(page: LayoutPage, xs: tuple[float, ...], y: float) -> tuple[float, ...]:
    """인쇄 세로선의 양끝을 따라 네 열을 가르는 다섯 선의 중심을 구한다."""

    if len(xs) != 5 or any(b - a < 30 - 1e-9 for a, b in zip(xs, xs[1:])):
        return ()

    centers = []
    thickness = []

    for x in xs:
        edges = sorted(e.bbox[0] for e in page.edges if e.orientation == "v"
                       and e.bbox[1] < y < e.bbox[3] and abs(e.bbox[0] - x) < 1.6 - 1e-9)

        if len(edges) != 2:
            return ()

        centers.append(sum(edges) / 2)
        thickness.append(edges[1] - edges[0])

    if (not any(all(abs(d - width) < .01 - 1e-9 for d in thickness) for width in (.48, .72))
            or any(abs(c - x) >= 1.15 - 1e-9 for c, x in zip(centers, xs))):
        return ()

    return tuple(centers)


def _register_rows(title: str, a: TableContent, b: TableContent, child: TableContent) -> bool:
    """CMBSWTP와 CMBEBS의 비트 순서 및 3:0의 단위 표를 확인한다."""

    values = tuple(c.text for c in a.cells + b.cells)
    units = tuple(c.text for c in child.cells)

    if (values[:4] != ("Bits ", "Type ", "Reset ", "Description ") or values[4:7] != ("31:8 ", "RO ", "Impl Spec ")
            or values[-4:-1] != ("3:0 ", "RO ", "Impl Spec ") or not values[-1].rstrip().endswith("field.")
            or units[::2] != ("Value ", "0h ", "1h ", "2h ", "3h ", "4h – Fh ")
            or units[1] != "Granularity " or units[-1] != "Reserved "):
        return False

    if title.endswith(": Offset 60h: CMBSWTP – Controller Memory Buffer Sustained Write Throughput "):
        return (a.rows in (2, 3) and a.rows + b.rows == 4 and values[8:12] == ("7:4 ", "RO ", "0h ", "Reserved ")
                and values[7].startswith("CMB Sustained Write Throughput (CMBSWTV): ")
                and values[-1].startswith("CMB Sustained Write Throughput Units (CMBSWTU): ")
                and units[3:10:2] == ("Bytes/second ", "1 KiB/second ", "1 MiB/second ", "1 GiB/second "))

    return (title.endswith(": Offset 5Ch: CMBEBS – Controller Memory Buffer Elasticity Buffer Size ")
            and (a.rows, b.rows) == (4, 1) and values[7].startswith("CMB Elasticity Buffer Size Base (CMBWBZ): ")
            and values[8:15] == ("7:5 ", "RO ", "0h ", "Reserved ", "4 ", "RO ", "Impl Spec ")
            and values[15].startswith("Read Bypass Behavior: ")
            and values[-1].startswith("CMB Elasticity Buffer Size Units (CMBSZU): ")
            and units[3:10:2] == ("Bytes ", "1 KiB ", "1 MiB ", "1 GiB "))


def register_bits(
    left: Element, right: Element, elements: list[Element], first: LayoutPage, last: LayoutPage,
    before: tuple[float, ...], after: tuple[float, ...],
) -> bool:
    """앞쪽 한 번의 머리 아래 다음 쪽 단위 필드와 값 표가 계속되는지 확인한다."""

    if (not left.caption or right.caption or right.maps or not left.section_id or first.failed or last.failed
            or first.number + 1 != last.number or not re.match(r"Figure [1-9][0-9]{0,3}: Offset ", left.caption.text)
            or not isinstance(right.content, TableContent) or not right.content.cells):
        return False

    refs = right.content.cells[-1].nested_table_ids
    matches = [e for e in elements if e.id in refs]

    if len(refs) != 1 or len(matches) != 1:
        return False

    child = matches[0]

    if (child.caption or child.maps or any(t.merge or t.uncertain or t.related_ids or not t.fragments
            or t.role != "target" or t.ownership != "section" or t.section_id != left.section_id
            or not isinstance(t.content, TableContent) for t in (left, right, child))):
        return False

    a, b, c = left.content, right.content, child.content

    if (a.rows not in (2, 3, 4) or b.rows not in (1, 2) or c.rows != 6 or a.header_rows != (0,)
            or b.header_rows or c.header_rows != (0,) or child.id in (left.id, right.id)):
        return False

    for table, page, columns in ((a, first, 4), (b, last, 4), (c, last, 2)):
        if (table.columns != columns or len(table.cells) != columns * table.rows
                or any((cell.row, cell.column) != divmod(i, columns) or cell.rowspan != 1 or cell.colspan != 1
                       or cell.value_state != "present" or not cell.text or not cell.fragments
                       or any(f.page != page.number or f.rotation for f in cell.fragments)
                       or cell.nested_table_ids != (refs if table is b and i == len(b.cells) - 1 else ())
                       for i, cell in enumerate(table.cells))):
            return False

    origins = _register_lines(first, before, left.fragments[0].bbox[3] - 5)
    ends = _register_lines(last, after, right.fragments[0].bbox[1] + 5)

    return (len(origins) == len(ends) == 5 and all(abs(x - y) < .025 - 1e-9 for x, y in zip(origins, ends))
            and _register_rows(left.caption.text, a, b, c))


def _segment_rows(a: TableContent, b: TableContent, page: int) -> bool:
    """자가 시험 예시의 구간 번호와 세로 표식이 놓인 칸을 확인한다."""

    names = ("Segment ", "Test Performed ", "Failure Criteria ")

    if ((a.rows, a.columns, len(a.cells)) != (4, 3, 12) or (b.rows, b.columns, len(b.cells)) != (7, 4, 21)
            or a.header_rows != (0,) or b.header_rows != (0,) or tuple(c.text for c in a.cells[:3]) != names
            or tuple(c.text for c in b.cells[:3]) != names):
        return False

    for n, table in enumerate((a, b)):
        for row in range(table.rows):
            cells = [c for c in table.cells if c.row == row]
            spans = (1, 1, 1) if n == 0 else (2, 1, 1)

            if n == 1 and row in (3, 6):
                spans = (1, 1, 1, 1) if row == 3 else (2, 2)

            if tuple(c.colspan for c in cells) != spans:
                return False

            for i, cell in enumerate(cells):
                direction = 90 if (n, row, i) == (1, 3, 0) else 0

                if (cell.column != sum(spans[:i]) or cell.rowspan != 1 or cell.nested_table_ids
                        or cell.value_state != "present" or not cell.text or not cell.fragments
                        or any(f.page != page + n or f.rotation != direction for f in cell.fragments)):
                    return False

    labels = tuple(c.text.strip() for table in (a, b) for c in table.cells if c.row and c.column == 0)

    return (labels == ("1 – RAM Check", "2 – SMART Check", "3 – Volatile memory backup", "4 – Metadata validation",
                       "5 – NVM integrity", "Extended only", "7 – Media Check", "8 – Drive Life", "9 – SMART Check")
            and b.cells[10].text == "6 – Data Integrity " and b.cells[-1].text == "Same as 2 – SMART Check ")


def segment_start(
    left: Element, right: Element, page: LayoutPage,
    before: tuple[float, ...], after: tuple[float, ...], heights: tuple[float, ...],
) -> TableContent | None:
    """여섯째 구간에만 세로 표식이 인쇄된 예시에서 앞쪽 Segment 칸의 공통 폭을 구한다."""

    if (not left.caption or left.caption != right.caption or not left.section_id or page.failed
            or not re.fullmatch(r"Figure [1-9][0-9]{0,3}: Example Device Self-test Operation \(Informative\) ",
                                left.caption.text)
            or any(t.merge or t.uncertain or t.related_ids or t.role != "target" or t.ownership != "section"
                   or t.section_id != left.section_id or not isinstance(t.content, TableContent) for t in (left, right))
            or len(before) != 4 or len(after) != 5 or len(heights) != 8
            or any(abs(x - y) > .03 + 1e-9 for x, y in zip(before, (after[0], *after[2:])))
            or not 25 + 1e-9 < after[1] - after[0] < 27 - 1e-9
            or not _segment_rows(left.content, right.content, page.number - 1)):
        return None

    lines = sorted((e.bbox for e in page.edges if e.orientation == "v" and abs(e.bbox[0] - after[1]) < .5 - 1e-9
                    and e.bbox[3] - e.bbox[1] > 2 + 1e-9 and e.bbox[1] < heights[-1] and e.bbox[3] > heights[0]))

    if (len(lines) != 2 or abs(lines[1][0] - lines[0][0] - .48) >= .01 - 1e-9
            or abs((lines[0][0] + lines[1][0]) / 2 - after[1]) >= .01 - 1e-9
            or any(abs(y - heights[3]) > .5 + 1e-9 or abs(w - heights[4]) > .5 + 1e-9 for _, y, _, w in lines)):
        return None

    cells = tuple(replace(c, colspan=2) if c.column == 0 else replace(c, column=c.column + 1)
                  for c in left.content.cells)

    return replace(left.content, columns=4, cells=cells)
