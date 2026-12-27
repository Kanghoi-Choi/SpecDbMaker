"""NVMe Base에서 인쇄 격자와 필드 원문을 대조한다."""

from __future__ import annotations

import re
from dataclasses import replace

from spec_parser.types import Box, Char, Edge, Element, LayoutPage, Line, TableCandidate


def _printed_boxes(edges: tuple[Edge, ...]) -> tuple[Box, ...]:
    """닫힌 사각형을 그린 네 변을 원래 순서로 확인한다."""

    if len(edges) % 4:
        return ()

    boxes = []

    for i in range(0, len(edges), 4):
        top, bottom, left, right = edges[i:i + 4]
        x, y, z, _ = top.bbox
        w = bottom.bbox[1]

        expected = ((x, y, z, y), (x, w, z, w), (x, y, x, w), (z, y, z, w))

        if (x >= z or y >= w or (top.orientation, bottom.orientation, left.orientation, right.orientation)
                != ("h", "h", "v", "v") or any(abs(a - b) > 1e-9 for e, box in zip(edges[i:i + 4], expected)
                                                for a, b in zip(e.bbox, box))):
            return ()

        boxes.append((x, y, z, w))

    return tuple(boxes)


def _field_band(page: LayoutPage, title: Line) -> tuple[Box, ...]:
    """표제 바로 아래에서 높이 방향으로 이어지는 첫 인쇄 구획을 고른다."""

    start = title.bbox[3]
    spans = sorted((e.bbox[1], e.bbox[3]) for e in page.edges if e.bbox[3] >= start)

    if not spans or not 4 < spans[0][0] - start < 9:
        return ()

    top, end = spans[0]

    for y, w in spans:
        if y > end + .2:
            break

        end = max(end, w)

    if end - top > 160:
        return ()

    return _printed_boxes(tuple(e for e in page.edges if e.bbox[1] <= end and top <= e.bbox[3]))


def _field_axes(boxes: tuple[Box, ...]) -> tuple[tuple[float, ...], tuple[float, ...]] | None:
    """세 세로획과 가로획 두 개씩의 양끝을 맞춰 인쇄 중심선을 구한다."""

    vertical = sorted((b, a, c, d) for a, b, c, d in boxes if .45 <= c - a <= .8 and d - b > 9)
    horizontal = sorted((b, a, c, d) for a, b, c, d in boxes if .45 <= d - b <= .8 and c - a > 10)

    if len(vertical) not in (6, 9, 12) or len(horizontal) != 2 * (len(vertical) // 3 + 1):
        return None

    xs = tuple((a + c) / 2 for _, a, c, _ in vertical[:3])

    if xs[1] - xs[0] <= 30 or xs[2] - xs[1] <= 300:
        return None

    ys = []

    for i in range(0, len(horizontal), 2):
        first, second = sorted(horizontal[i:i + 2], key=lambda h: h[1])

        if abs(first[0] - second[0]) > .02 or abs(first[3] - second[3]) > .02:
            return None

        for (_, x, z, _), left, right in zip((first, second), xs, xs[1:]):
            if max(abs(x - left), abs(z - right)) > 1.2:
                return None

        ys.append((first[0] + first[3]) / 2)

    for i, (y, x, z, w) in enumerate(vertical):
        row, column = divmod(i, 3)

        if (abs((x + z) / 2 - xs[column]) > .02
                or max(abs(y - ys[row]), abs(w - ys[row + 1])) > .6):
            return None

    return xs, tuple(ys)


def _field_cells(boxes: tuple[Box, ...]) -> tuple[Box, ...]:
    """머리의 두 겹 배경과 격자 바깥의 추가 획을 대조한다."""

    axes = _field_axes(boxes)

    if axes is None:
        return ()

    xs, ys = axes

    for i, (x, y, z, w) in enumerate(boxes):
        if x < xs[0] - .6 or z > xs[-1] + .6 or y < ys[0] - .6 or w > ys[-1] + .6:
            return ()

        if i < 4:
            column, inset = divmod(i, 2)
            offsets = (x - xs[column], xs[column + 1] - z)

            if (min(z - x, w - y) <= 1 or max(abs(y - ys[0]), abs(w - ys[1])) > .6
                    or not all(5 <= gap <= 6 if inset else abs(gap) <= .6 for gap in offsets)):
                return ()
        elif not (z - x <= 1 and any(abs((x + z) / 2 - k) <= 1.2 for k in xs)
                  or w - y <= 1 and any(abs((y + w) / 2 - k) <= 1.2 for k in ys)):
            return ()

    return tuple((x, y, z, w) for x, z in zip(xs, xs[1:]) for y, w in zip(ys, ys[1:]))


def _field_names(name: str, values: tuple[str, ...]) -> bool:
    """표제와 행 순서에 따라 비트·바이트 범위 및 같은 행의 필드명을 대조한다."""

    header = "Bytes" if name.startswith("Reservation ") else "Bits"

    if values[:2] != (header, "Description"):
        return False

    if name in ("Fabric Zoning Receive (FZR) – Data Pointer", "Fabric Zoning Send (FZS) – Data Pointer"):
        rows = [("127:00", "Data Pointer (DPTR): ")]
    elif name == "Fabric Zoning Receive (FZR) – Command Dword 10":
        rows = [("31:00", "Zoning Data Key (ZDK): ")]
    elif name == "Boot Partition Log Specific Parameter Field":
        rows = [("08", "Boot Partition Identifier: ")]
    elif name == "Host Memory Buffer – Command Dword 15":
        rows = [("31:00", "Host Memory Descriptor List Entry Count (HMDLEC): ")]
    elif name == "Host Memory Buffer – Host Memory Buffer Descriptor Entry":
        if values[2:4] != ("127:96", "Reserved"):
            return False

        rows = [("127:96", "Reserved"), ("95:64", "Buffer Size (BSIZE): ")]

        if len(values) == 8:
            rows.append(("63:00", "Buffer Address (BADD): "))
    elif name in ("Reservation Acquire Data Structure", "Reservation Register Data Structure"):
        rows = [("07:00", "Current Reservation Key (CRKEY): ")]

        if name.startswith("Reservation Register"):
            rows.append(("15:08", "New Reservation Key (NRKEY): "))
        elif len(values) == 6:
            rows.append(("15:08", "Preempt Reservation Key (PRKEY): "))
    else:
        return False

    return len(values) == 2 + 2 * len(rows) and all(
        value == key and text.startswith(field) for (key, field), value, text in zip(rows, values[2::2], values[3::2]))


def _field_letters(
    page: LayoutPage, title: Line, cells: tuple[Box, ...], excluded: set[str],
) -> tuple[str, ...]:
    """표제부터 칸별 원문까지 번호가 끊기지 않고 열 순서가 맞는지 확인한다."""

    if (not title.chars or title.text != title.fragment.raw_text or title.text != "".join(t.text for t in title.chars)
            or title.fragment.char_ids != tuple(t.id for t in title.chars)):
        return ()

    chars = [t for line in page.lines if line is not title for t in line.chars
             if title.bbox[3] <= (t.bbox[1] + t.bbox[3]) / 2 <= cells[-1][3]]
    ordered: list[Char] = list(title.chars)
    values = []

    for x, y, z, w in sorted(cells, key=lambda c: (c[1], c[0])):
        group = sorted((t for t in chars for a, b, c, d in (t.bbox,) if x < (a + c) / 2 < z and y < (b + d) / 2 < w),
                       key=lambda t: (len(t.id), t.id))
        value = "".join(t.text for t in group).strip()

        if not value or len(values) < 2 and any("bold" not in t.font.lower() for t in group if t.text.strip()):
            return ()

        ordered.extend(group)
        values.append(value)

    first = re.fullmatch(rf"p{page.number}:c([0-9]+)", ordered[0].id)

    if (not first or len(ordered) != len(title.chars) + len(chars)
            or any(t.id in excluded or t.rotation != 0 or t.id != f"p{page.number}:c{i}"
                   for i, t in enumerate(ordered, int(first[1])))):
        return ()

    return tuple(values)


def _field_candidate(
    page: LayoutPage, title: Line, excluded: set[str],
) -> tuple[TableCandidate, TableCandidate | None] | None:
    """원래 표가 없거나 예약 키의 오른쪽 열만 검출된 경우에 한해 인쇄 칸을 돌려준다."""

    match = re.fullmatch(r"(Figure [1-9][0-9]{0,3}: )((?:Host Memory Buffer|Reservation|Fabric Zoning|Boot Partition) .+) ",
                         title.text)

    if (not match or not title.bold or title.rotation != 0
            or sum(line.text.startswith(match[1]) for line in page.lines) != 1):
        return None

    cells = _field_cells(_field_band(page, title))

    if not cells:
        return None

    x, y, z, w = box = cells[0][:2] + cells[-1][2:]
    others = [i.bbox for i in page.image_boxes]
    others.extend(l.bbox for l in page.lines if l is not title and re.match(r"Figure [0-9]+:", l.text))

    if (not x < title.bbox[0] < title.bbox[2] < z or abs(title.bbox[0] + title.bbox[2] - x - z) > 6
            or any(a <= z and x <= c and b <= w and title.bbox[1] <= d for a, b, c, d in others)
            or not _field_names(match[2], _field_letters(page, title, cells, excluded))):
        return None

    original = [t for t in page.table_candidates for a, b, c, d in (t.bbox,)
                if a <= z and x <= c and b <= w and title.bbox[1] <= d]

    if not original:
        return TableCandidate(box, cells), None

    right = cells[len(cells) // 2:]
    old = original[0]

    if (len(original) != 1 or not match[2].startswith("Reservation ") or len(old.cells) != len(right)
            or any(cell is None or any(abs(a - b) > gap for a, b, gap in zip(cell, ref, (.6, .6, 3, .6)))
                   for cell, ref in zip(old.cells, right)) or old.bbox != old.cells[0][:2] + old.cells[-1][2:]):
        return None

    return TableCandidate(box, cells), old


def ruled_fields(page: LayoutPage, excluded: set[str]) -> LayoutPage:
    """실제 두 열이 확인된 표만 조합용 사본에서 보완하고 내부의 잘못된 표제 표시를 없앤다."""

    if page.failed:
        return page

    changes = [pair for line in page.lines if line.caption and line.text.startswith("Figure ")
               if (pair := _field_candidate(page, line, excluded)) is not None]

    if not changes:
        return page

    tables = tuple(t for t, _ in changes)
    spans = sorted((t.bbox[1], t.bbox[3]) for t in tables)

    if any(w >= y for (_, w), (y, _) in zip(spans, spans[1:])):
        return page

    keep = tuple(t for t in page.table_candidates if all(t is not old for _, old in changes))
    lines = tuple(replace(l, caption=False) if l.caption and any(y < (l.bbox[1] + l.bbox[3]) / 2 < w
                                                               for y, w in spans) else l for l in page.lines)

    return replace(page, table_candidates=keep + tables, lines=lines)


def _complete_fields(name: str, values: tuple[str, ...]) -> bool:
    """독립적으로 끝나는 필드의 범위와 이름, 예약 형식의 값 순서를 확인한다."""

    if name == "Host Memory Buffer – Command Dword 11":
        return (values[:5] == ("Bits", "Description", "31:02", "Reserved", "01") and len(values) == 8
                and values[5].startswith("Memory Return (MR): ") and values[6] == "00"
                and values[7].startswith("Enable Host Memory (EHM): "))

    if name == "Host Memory Buffer – Command Dword 12":
        return (values[:3] == ("Bits", "Description", "31:00") and len(values) == 4
                and values[3].startswith("Host Memory Buffer Size (HSIZE): "))

    if name == "Host Memory Buffer – Command Dword 13":
        return (values[:3] == ("Bits", "Description", "31:00") and len(values) == 4
                and values[3].startswith("Host Memory Descriptor List Lower Address (HMDLLA): "))

    if name == "Reservation Acquire Data Structure":
        return len(values) == 6 and _field_names(name, values)

    if name == "Reservation Type Encoding":
        return (values[::2] == ("Value", "0h", "1h", "2h", "3h", "4h", "5h", "6h", "7h to FFh")
                and values[1:6:2] == ("Description", "Reserved", "Write Exclusive Reservation")
                and values[-1] == "Reserved")

    return False


def _numbered_fields(table: Element, page: int) -> tuple[int, str] | None:
    """별개의 표를 시작하는 번호와 머리, 필드 순서를 함께 확인한다."""

    if (table.kind != "table" or table.ownership != "section" or table.uncertain or table.merge
            or table.related_ids or not table.caption or table.caption.marker or len(table.fragments) != 2):
        return None

    body, title = table.fragments
    content = table.content
    match = re.fullmatch(r"Figure ([1-9][0-9]{0,3}): (.+) ", table.caption.text)

    if (not match or body.role != "evidence" or title.role != "caption" or title.raw_text != table.caption.text
            or len(title.char_ids) != len(title.raw_text) or not 0 <= body.bbox[1] - title.bbox[3] <= 10
            or body.page != page or title.page != page or body.rotation is not None or title.rotation != 0
            or body.char_ids or body.raw_text
            or content.columns != 2 or content.header_rows != (0,) or len(content.cells) != 2 * content.rows):
        return None

    if any((c.row, c.column) != divmod(i, 2) or c.rowspan != 1 or c.colspan != 1 or c.nested_table_ids
           or c.value_state != "present" or not c.text.strip() for i, c in enumerate(content.cells)):
        return None

    values = tuple(c.text.strip() for c in content.cells)
    name = match[2].replace("Buffer–", "Buffer –")

    return (int(match[1]), name) if _complete_fields(name, values) else None


def separate_fields(left: Element, right: Element, page: int) -> bool:
    """연속된 번호로 새 범위가 시작되는 두 독립 표를 구별한다."""

    if not left.section_id or left.section_id != right.section_id:
        return False

    first = _numbered_fields(left, page)
    second = _numbered_fields(right, page + 1)

    if not first or not second or first[0] + 1 != second[0]:
        return False

    return (first[1], second[1]) in (
        ("Host Memory Buffer – Command Dword 11", "Host Memory Buffer – Command Dword 12"),
        ("Host Memory Buffer – Command Dword 12", "Host Memory Buffer – Command Dword 13"),
        ("Reservation Acquire Data Structure", "Reservation Type Encoding"),
    )
