"""NVM 명령 집합의 LBA 상태 예시에서 세 열과 값 안의 작은 표를 구분한다."""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import replace

from spec_parser.types import Box, Char, Edge, Element, LayoutPage, Line, Merge, TableCandidate, TableContent


def _example_title(version: str, series: int) -> tuple[str, ...]:
    """제목의 시작 위치와 길이 명칭 및 괄호 안쪽 공백도 판본별 인쇄대로 둔다."""
    numbers = {"1.0": 138, "1.0a": 138, "1.0b": 138, "1.0c": 139, "1.0d": 139, "1.0e": 139,
               "1.1": 134, "1.2": 134, "1.3": 142}

    if version not in numbers or series not in (0, 1, 2):
        return ()

    number = numbers[version]
    start = f"Figure {number + series}: Example LBA "
    early = version in ("1.0", "1.0a", "1.0b", "1.0c")

    if not series:
        if early:
            return (start + "Range Identifiers returned by LBA Status Information Log Page ",)

        return start + "Status Log Namespace Element returned by LBA Status Information ", "Log Page "

    first, length = ("10", "1,000") if series == 1 else ("15,000", "15,010")
    left, right = ("Starting LBA", "Range Length") if version.startswith("1.0") else ("RSLBA", "RNLB")
    space = " " if early and series == 1 else ""

    return (start + "Status Descriptors for Get LBA Status Command issued for LBA ",
            f"Range Descriptor {series - 1} in Figure {number} ({left} set to {first}, {right} set to {length}{space}) ")


def _entry_words(modern: bool, series: int, entry: int) -> tuple[str, ...]:
    """설명 안의 다른 필드 이름과 실제 예시 수치를 바꾸지 않고 원문 순서로 대응시킨다."""
    codes = (("31:16 ", "47:32 "), ("23:08 ", "39:24 ", "55:40 "), ("23:08 ",))
    examples = ((("10 ", "1,000 "), ("15,000 ", "15,010 ")),
                (("10 ", "30 "), ("550 ", "75 "), ("1,000 ", "10 ")), (("15,000 ", "15,010 "),))

    if not 0 <= series < 3 or not 0 <= entry < len(codes[series]):
        return ()

    order = ("first ", "second ", "third ")[entry] if series != 2 else "only " if modern else ""
    start, length = examples[series][entry]
    number = codes[series][entry]
    name = "LBA Status Descriptor Entry" if modern and series and entry != 2 else "LBA Range Descriptor"
    prefix = f"{name} {entry}: This field contains the {order}"
    meaning = ("LBA Status Descriptor Entry in this list. " if modern and series else
               "LBA Range Descriptor in this LBA Status Log Namespace Element. ")
    base = (number, prefix + meaning)
    first = "Descriptor Starting LBA " if series else "Range Starting LBA "
    count = "Number of Logical Blocks " if series else "Range Number of Logical Blocks "

    if not modern:
        return base + ("Description ", "Value ", first, start, count, length)

    first += "(DSLBA) " if series else "(RSLBA) "
    count += "(NLB) " if series else "(RNLB) "
    tail = ("… ", "… ", "… ") if series else ("15:12 ", "Reserved ", "0h ")

    return base + ("Bytes ", "Description ", "Value ", "07:00 ", first, start, "11:08 ", count, length) + tail


def _example_rows(version: str, slot: int) -> tuple[tuple[str, ...], ...]:
    """실제 페이지마다 반복한 머리와 안쪽 표가 끊긴 위치까지 범위별로 구별한다."""
    head = (("Bytes ", "Description ", "Value "),)
    modern = version in ("1.1", "1.2", "1.3")
    early = version in ("1.0", "1.0a", "1.0b", "1.0c")
    empty = "0h " if modern else " "

    if not slot:
        rows = [("03:00 ", "Namespace Element Identifier " + ("(NEID) " if modern else ""), "1 "),
                ("07:04 ", "Number of LBA Range Descriptors " + ("(NLRD) " if modern else ""), "2 ")]

        if not early:
            action = "Recommended Action Type " + ("(RATYPE) " if modern else "")
            rows.append(("08 ", action, "11h (i.e., Tracked LBAs) "))

        rows.append(("15:08 " if early else "15:09 ", "Reserved ", empty))

        return head + tuple(rows) + tuple(_entry_words(modern, 0, i) for i in range(2))

    if slot not in (1, 2, 3):
        return ()

    one = slot == 3 or version == "1.3" and slot == 2
    count = "Number of LBA Status Descriptors " + ("(NLSD) " if modern else "")
    condition = "Completion Condition " + ("(CMPC) " if modern else "")
    main = (("03:00 ", count, "1 " if one else "3 "), ("04 ", condition, "2 "), ("07:05 ", "Reserved ", empty))
    body = main + tuple(_entry_words(modern, 2 if one else 1, i) for i in range(1 if one else 3))

    if version == "1.3":
        return head + (body if slot == 1 else body[:2] if slot == 2 else body[2:])

    if one:
        return head + body

    if version == "1.1":
        return head + (body[:-1] + (body[-1][:5],) if slot == 1 else (("", "") + body[-1][5:],))

    end = 5 if early else 4

    return head + (body[:end] if slot == 1 else body[end:])


def _printed_slot(version: str, page: LayoutPage, labels: tuple[Line, ...]) -> int | None:
    """같은 표제가 양쪽 물리 쪽에 반복될 때도 인쇄 구간을 따로 구분한다."""
    starts = {"1.0": 97, "1.0a": 97, "1.0b": 97, "1.0c": 97, "1.0d": 99, "1.0e": 99,
              "1.1": 117, "1.2": 118, "1.3": 121}

    if (version not in starts or page.failed or page.margin_numbers or (page.width, page.height) != (612, 792)
            or not labels or page.number - starts[version] not in (0, 1)):
        return None

    titles = (0, 1, 2, 2) if version == "1.3" else (0, 1, 1, 2)
    split = 3 if version == "1.3" else 2
    printed = tuple(line.text for line in labels)

    for slot, series in enumerate(titles):
        if (slot < split) == (page.number == starts[version]) and printed == _example_title(version, series):
            return slot

    return None


def _caption_end(page: LayoutPage, labels: tuple[Line, ...], box: Box, blocked: set[str]) -> int | None:
    """제목의 인쇄 위치와 글자를 확인하고 그 뒤에 이어질 Bytes의 첫 번호를 찾는다."""
    if len(labels) not in (1, 2) or not labels[0].chars:
        return None

    start = re.fullmatch(rf"p{page.number}:c([0-9]{{1,15}})", labels[0].chars[0].id)
    gap = box[1] - labels[-1].bbox[3]
    eps = 1e-9

    if (not start or not (6.25 - eps <= gap <= 6.50 + eps or 7.90 - eps <= gap <= 8.20 + eps)
            or len(labels) == 2 and not 1.4 - eps <= labels[1].bbox[1] - labels[0].bbox[3] <= 3.5 + eps):
        return None

    first = int(start[1])

    for n, line in enumerate(labels):
        f = line.fragment
        keys = tuple(c.id for c in line.chars)

        if not line.chars or f.role != "content" or f.rotation != 0 or line.rotation != 0:
            return None

        bounds = (min(c.bbox[0] for c in line.chars), min(c.bbox[1] for c in line.chars),
                  max(c.bbox[2] for c in line.chars), max(c.bbox[3] for c in line.chars))

        if (not line.text or not line.caption or line not in page.lines or line.bbox != bounds or not line.bold
                or not 9.94 - eps <= line.size <= 10.04 + eps or not box[0] < line.bbox[0] < line.bbox[2] < box[2]
                or f.page != page.number or f.bbox != line.bbox or line.text != f.raw_text
                or f.char_ids != keys or keys != tuple(f"p{page.number}:c{first + i}" for i in range(len(line.text)))
                or any(c.rotation != 0 or c.id in blocked or c.text != t for c, t in zip(line.chars, line.text))
                or len(line.maps) != len(keys) or any(m.field != "text" or m.fragment != 0 or m.inserted
                    or (m.start, m.end, m.raw_start, m.raw_end) != (i, i + 1, i, i + 1) for i, m in enumerate(line.maps))):
            return None

        for i, char in enumerate(line.chars):
            end = n == len(labels) - 1 and i == len(keys) - 1

            if (char.font != "Arial-BoldMT" or abs(char.size - (9 if end else line.size)) > .01 + eps
                    or char.matrix[:4] not in ((1, 0, 0, 1), (10.02, 0, 0, 10.02), (9, 0, 0, 9))
                    or end and char.text != " "):
                return None

        first += len(keys)

    ids = {c.id for l in labels for c in l.chars}

    return first if sum(c.id in ids for l in page.lines for c in l.chars) == len(ids) else None


def _ruled_axis(edges: tuple[Edge, ...], box: Box, axis: int, position: float, tolerance: float) -> bool:
    """같은 선의 양쪽 획을 두 번 세지 않고 한 축에서 잉크가 이어진 구간을 확인한다."""
    start, stop = box[axis], box[axis + 2]
    orientation = "v" if axis else "h"
    spans = sorted((max(start, e.bbox[axis]), min(stop, e.bbox[axis + 2])) for e in edges
                   if e.orientation == orientation and abs(e.bbox[1 - axis] - position) <= tolerance
                   and e.bbox[axis] < stop and start < e.bbox[axis + 2])
    end = start
    covered = 0

    for a, b in spans:
        covered += max(0, b - max(a, end))
        end = max(end, b)

    return stop > start and covered >= .95 * (stop - start)


def _printed_grid(page: LayoutPage, grid: TableCandidate, chars: tuple[Char, ...], nested: bool) -> bool:
    """실제 격자선과 칸을 대조하고 근처 세로축 때문에 글자가 옮겨질 경우 보류한다."""
    box = grid.bbox

    if not grid.cells or any(not a or a[0] >= a[2] or a[1] >= a[3] for a in grid.cells):
        return False

    xs = sorted({x for a in grid.cells for x in (a[0], a[2])})
    ys = sorted({y for a in grid.cells for y in (a[1], a[3])})

    if ((xs[0], ys[0], xs[-1], ys[-1]) != box or (len(xs) - 1) * (len(ys) - 1) != len(grid.cells)
            or grid.cells != tuple((x, y, z, w) for y, w in zip(ys, ys[1:]) for x, z in zip(xs, xs[1:]))):
        return False

    for axis, positions in ((0, ys), (1, xs)):
        for pos in positions:
            if _ruled_axis(page.edges, box, axis, pos, 1):
                continue

            # 후보가 인접한 안표의 세로축과 정렬된 경우 실제 획까지 글자가 없어야 한다.
            if (not nested or not axis or pos in (xs[0], xs[-1])
                    or any(abs((c.bbox[0] + c.bbox[2]) / 2 - pos) <= 2 for c in chars)
                    or not _ruled_axis(page.edges, box, axis, pos, 2)):
                return False

    return True


def _box_chars(box: Box, chars: tuple[Char, ...]) -> tuple[Char, ...]:
    """글자의 중심을 기준으로 경계를 포함하여 원래 순서대로 고른다."""
    x, y, z, w = box

    return tuple(c for c in chars if x <= (c.bbox[0] + c.bbox[2]) / 2 <= z and y <= (c.bbox[1] + c.bbox[3]) / 2 <= w)


def _outer_grid(original: TableCandidate) -> TableCandidate | None:
    """첫 두 열과 머리 세 칸이 가리키는 행마다 독립된 Value 한 칸을 잡는다."""
    x, y, z, w = original.bbox
    cells = original.cells
    eps = 1e-9

    if (abs(x - 72) > .2 + eps or abs(z - 540) > .2 + eps or not y < w or not cells or len(set(cells)) != len(cells)
            or any(not c or not x <= c[0] < c[2] <= z or not y <= c[1] < c[3] <= w for c in cells)):
        return None

    header = sorted(c for c in cells if c[1] == y)

    if len(header) != 3:
        return None

    a, b = header[0][2], header[1][2]
    cols = ((x, a), (a, b), (b, z))
    rows = sorted(c[1] for c in cells if c[0] == x) + [w]

    if (abs(a - 115.2) > .2 + eps or not 292 - eps <= b <= 354 + eps or len(rows) < 3 or rows[0] != y
            or len(set(rows)) != len(rows) or header != [(l, y, r, rows[1]) for l, r in cols]):
        return None

    parts = tuple((l, u, r, v) for u, v in zip(rows, rows[1:]) for l, r in cols)

    if {c for c in cells if c[0] < b} != {c for c in parts if c[0] < b}:
        return None

    return TableCandidate(original.bbox, parts)


def _value_grid(box: Box, parts: tuple[Box, ...], columns: int) -> TableCandidate | None:
    """값 칸의 좌우 띠를 두고 그 사이에 맞닿은 격자만 작은 표로 고른다."""
    x, y, z, w = box
    eps = 1e-9
    left = [a for a in parts if a[0] == x and a[1] == y and a[3] == w and 4.8 - eps <= a[2] - x <= 5.8 + eps]
    right = [a for a in parts if a[2] == z and a[1] == y and a[3] == w and 5.5 - eps <= z - a[0] <= 9 + eps]

    if len(left) != 1 or len(right) != 1 or len(set(parts)) != len(parts):
        return None

    cells = tuple(sorted((a for a in parts if a not in (left[0], right[0])), key=lambda a: (a[1], a[0])))
    points = sorted({u for a in cells for u in (a[0], a[2])})
    lines = sorted({v for a in cells for v in (a[1], a[3])})

    if ((columns, len(lines) - 1) not in ((2, 3), (3, 3), (3, 4)) or len(points) != columns + 1
            or (points[0], lines[0], points[-1], lines[-1]) != (left[0][2], y, right[0][0], w)
            or cells != tuple((a, b, c, d) for b, d in zip(lines, lines[1:]) for a, c in zip(points, points[1:]))):
        return None

    return TableCandidate((points[0], y, points[-1], w), cells)


def _value_source(page: LayoutPage, grid: TableCandidate, chars: tuple[Char, ...], words: tuple[str, ...]) -> bool:
    """마지막의 별도 공백만 따로 비교하고 안표의 나머지 글자는 원래 칸별 순서로 확인한다."""
    expected = words[2:]
    head = len(expected) == 3

    if len(grid.cells) != len(expected) or not chars or not _printed_grid(page, grid, chars, True):
        return False

    letters = chars if head else chars[:-1]
    groups = tuple(_box_chars(area, letters) for area in grid.cells)

    if (tuple("".join(c.text for c in group) for group in groups) != expected
            or tuple(c for group in groups for c in group) != letters):
        return False

    if head:
        return expected == ("Bytes ", "Description ", "Value ")

    last = chars[-1]
    centers = [i for i, a in enumerate(grid.cells) if _box_chars(a, (last,))]

    return (last.text == " " and (not centers and (last.bbox[0] + last.bbox[2]) / 2 < grid.bbox[0]
            or centers == [len(expected) - 3] and expected[-3:] == ("… ", "… ", "… ")))


def _example_child(page: LayoutPage, box: Box, parts: tuple[Box, ...], extras: tuple[TableCandidate, ...],
                   chars: tuple[Char, ...], words: tuple[str, ...]) -> TableCandidate | None:
    """독립 후보로 검출된 세 칸은 두고 나머지 안표에서만 띠를 분리한다."""
    columns = 2 if len(words) == 8 else 3

    if len(words) == 5:
        if (words[0] != "55:40 " or parts != (box,) or len(extras) != 1 or len(extras[0].cells) != 3
                or any(not c for c in extras[0].cells)):
            return None

        x, y, z, w = extras[0].bbox

        if not (box[0] < x < z < box[2] and box[1] < y < w < box[3]):
            return None

        grid = TableCandidate(extras[0].bbox, tuple(sorted(extras[0].cells)))
    else:
        if extras or len(words) not in (8, 11, 14):
            return None

        grid = _value_grid(box, parts, columns)

    if (not grid or len({c[0] for c in grid.cells}) != columns
            or not _value_source(page, grid, chars, words)):
        return None

    return grid


def _grid_letters(page: LayoutPage, box: Box, first: int, blocked: set[str]) -> tuple[Char, ...]:
    """표제 다음부터 원래 격자 안에 인쇄된 마지막 문자까지 끊김 없는 순서를 찾는다."""
    all_chars = tuple(c for line in page.lines for c in line.chars)
    chars = tuple(sorted(_box_chars(box, all_chars), key=lambda c: (len(c.id), c.id)))

    if any(c.id != f"p{page.number}:c{first + i}" or c.id in blocked or c.rotation != 0 or len(c.text) != 1
           or c.matrix[:4] not in ((1, 0, 0, 1), (9, 0, 0, 9), (.48, 0, 0, .48)) for i, c in enumerate(chars)):
        return ()

    found = {c.id for c in chars}

    if (sum(c.id in found for c in all_chars) != len(chars)
            or any(not _grid_line(line, page.number) for line in page.lines if any(c.id in found for c in line.chars))):
        return ()

    return chars


def _example_parts(page: LayoutPage, original: TableCandidate, outer: TableCandidate, extras: tuple[TableCandidate, ...],
                   chars: tuple[Char, ...], rows: tuple[tuple[str, ...], ...]) -> tuple[TableCandidate, ...]:
    """한 행의 Value에서 나온 모든 영역과 그 원문을 대조한 뒤 표 전체를 함께 돌려준다."""
    if not rows or len(outer.cells) != len(rows) * 3 or not _printed_grid(page, outer, chars, False):
        return ()

    by_cell = tuple(_box_chars(a, chars) for a in outer.cells)

    if tuple(c for group in by_cell for c in group) != chars:
        return ()

    used = []
    children = []
    separate = 0

    for i, words in enumerate(rows):
        first, second, value = by_cell[3 * i:3 * i + 3]
        a, b, box = outer.cells[3 * i:3 * i + 3]
        parts = tuple(c for c in original.cells if box[0] <= c[0] and box[1] <= c[1] and c[2] <= box[2] and c[3] <= box[3])
        used.extend((a, b, *parts))

        if ("".join(c.text for c in first), "".join(c.text for c in second)) != words[:2]:
            return ()

        if len(words) == 3:
            if parts != (box,) or "".join(c.text for c in value) != words[2]:
                return ()

            continue

        existing = len(words) == 5
        child = _example_child(page, box, parts, extras if existing else (), value, words)

        if not child:
            return ()

        children.append(child)
        separate += int(existing)

    if separate != len(extras) or sorted(used) != sorted(original.cells):
        return ()

    return (outer, *children)


def example_tables(version: str, page: LayoutPage, labels: tuple[Line, ...], original: TableCandidate,
                   extras: tuple[TableCandidate, ...], blocked: set[str]) -> tuple[TableCandidate, ...]:
    """LBA 예시의 실제 세 열과 각 값의 내부 격자를 원래 인쇄 범위와 대조한다."""
    slot = _printed_slot(version, page, labels)

    if slot is None or page.table_candidates.count(original) != 1:
        return ()

    x, y, z, w = original.bbox
    overlaps = tuple(t for t in page.table_candidates if t != original and x < t.bbox[2] and t.bbox[0] < z
                     and labels[0].bbox[1] < t.bbox[3] and t.bbox[1] < w)
    first = _caption_end(page, labels, original.bbox, blocked)
    outer = _outer_grid(original)

    if overlaps != extras or first is None or not outer:
        return ()

    chars = _grid_letters(page, original.bbox, first, blocked)

    if not chars:
        return ()

    return _example_parts(page, original, outer, extras, chars, _example_rows(version, slot))


def _entry_source(item: Element, page: LayoutPage, head: bool) -> bool:
    """55:40의 머리 및 이어진 세 행에서 직접 인쇄된 글자와 원문 매핑을 확인한다."""
    table = item.content

    if (page.number != (117 if head else 118) or page.failed or page.margin_numbers or item.kind != "table"
            or not item.section_id or item.ownership != "section" or item.role != "target" or item.uncertain
            or item.related_ids or item.maps or item.caption or item.merge or len(item.fragments) != 1
            or not isinstance(table, TableContent) or table.columns != 3 or table.rows != (1 if head else 3)
            or table.header_rows != ((0,) if head else ()) or len(table.cells) != table.rows * 3):
        return False

    box = item.fragments[0]
    words = _entry_words(True, 1, 2)
    expected = words[2:5] if head else words[5:-3] + ("…  ", "… ", "… ")
    ids = []

    if box.page != page.number or box.rotation or box.raw_text or box.char_ids or box.role != "evidence":
        return False

    for i, cell in enumerate(table.cells):
        if ((cell.row, cell.column) != divmod(i, 3) or cell.rowspan != 1 or cell.colspan != 1 or cell.nested_table_ids
                or cell.value_state != "present" or cell.text != expected[i] or len(cell.maps) != len(cell.text)
                or "".join(f.raw_text for f in cell.fragments) != cell.text):
            return False

        index = 0

        for n, f in enumerate(cell.fragments):
            if (f.page != page.number or f.role != "content" or f.rotation or not f.char_ids
                    or len(f.char_ids) != len(f.raw_text)):
                return False

            for j, key in enumerate(f.char_ids):
                m = cell.maps[index]

                if (m.inserted or m.field != "text" or (m.fragment, m.start, m.end, m.raw_start, m.raw_end)
                        != (n, index, index + 1, j, j + 1)):
                    return False

                ids.append((key, f.raw_text[j]))
                index += 1

    if not head:
        ids.append(ids.pop(-5))

    start = re.fullmatch(rf"p{page.number}:c([0-9]{{1,15}})", ids[0][0])

    return bool(start) and ids == [(c.id, c.text) for c in _grid_letters(page, box.bbox, int(start[1]), set())]


def _example_turn(left: Element, right: Element, elements: list[Element]) -> tuple[str, ...]:
    """두 쪽의 바깥 표에서 항목 2의 시작과 다음 쪽의 빈 바이트·설명 칸을 대조한다."""
    title = "".join(_example_title("1.1", 1))

    if not left.section_id or left.section_id != right.section_id or left.id == right.id:
        return ()

    for item, page, rows in ((left, 117, 7), (right, 118, 2)):
        table = item.content

        if (item.kind != "table" or item.role != "target" or item.ownership != "section" or item.uncertain
                or item.merge or item.related_ids or not item.caption or item.caption.marker or item.caption.text != title
                or not item.fragments or {f.page for f in item.fragments} != {page} or not isinstance(table, TableContent)
                or (table.rows, table.columns, table.header_rows, len(table.cells)) != (rows, 3, (0,), rows * 3)
                or tuple(c.text for c in table.cells[:3]) != ("Bytes ", "Description ", "Value ")
                or [e for e in elements if e.id == item.id] != [item]):
            return ()

        for i, cell in enumerate(table.cells):
            if ((cell.row, cell.column) != divmod(i, 3) or cell.rowspan != 1 or cell.colspan != 1
                    or len(cell.nested_table_ids) != int(cell.column == 2 and cell.row >= (4 if page == 117 else 1))):
                return ()

    a, b = left.content.cells, right.content.cells

    if (tuple(c.text for c in a[-3:-1]) != _entry_words(True, 1, 2)[:2] or (a[12].text, a[15].text) != ("23:08 ", "39:24 ")
            or any(c.value_state != "empty" or c.text != "" or c.fragments or c.maps for c in (a[-1], *b[3:]))):
        return ()

    ids = a[-1].nested_table_ids + b[-1].nested_table_ids
    used = [k for e in elements if isinstance(e.content, TableContent) for c in e.content.cells for k in c.nested_table_ids]

    return ids if ids[0] != ids[1] and all(used.count(key) == 1 for key in ids) else ()


def join_example_entry(doc_id: str, left: Element, right: Element, elements: list[Element],
                       before: LayoutPage, after: LayoutPage) -> Element | None:
    """1.1의 범위 0 마지막 값에만 별도 인쇄된 안표 머리와 다음 쪽의 세 행을 붙인다."""
    ids = _example_turn(left, right, elements)

    if not ids or any((p.width, p.height) != (612, 792) for p in (before, after)):
        return None

    heads, tails = ([e for e in elements if e.id == key] for key in ids)

    if len(heads) != 1 or len(tails) != 1:
        return None

    a, b = heads[0], tails[0]

    if (a.section_id != left.section_id or b.section_id != left.section_id or not _entry_source(a, before, True)
            or not _entry_source(b, after, False) or any(abs(x - y) > 1 for x, y in
                zip(a.fragments[0].bbox[::2], b.fragments[0].bbox[::2]))):
        return None

    cells = a.content.cells + tuple(replace(c, row=c.row + 1) for c in b.content.cells)
    data = {"doc_id": doc_id, "kind": "table", "source_ids": ids}
    payload = json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)
    identifier = "merged:" + hashlib.sha256(payload.encode("utf-8")).hexdigest()

    return replace(a, id=identifier, content=TableContent(4, 3, (0,), cells), fragments=a.fragments + b.fragments,
                   merge=Merge(ids, ("page_continuation",)))


def _grid_line(line: Line, number: int) -> bool:
    """이웃한 같은 글자의 원문 번호가 뒤바뀌어도 실제 칸에서 그대로 읽힌 것으로 보지 않는다."""
    chars = line.chars
    f = line.fragment

    if (not chars or f.page != number or f.role != "content" or f.rotation != 0 or line.rotation != 0
            or len(chars) != len(line.maps) or len(line.text) != len(chars) or f.raw_text != line.text
            or f.char_ids != tuple(c.id for c in chars) or f.bbox != line.bbox):
        return False

    bounds = (min(c.bbox[0] for c in chars), min(c.bbox[1] for c in chars),
              max(c.bbox[2] for c in chars), max(c.bbox[3] for c in chars))
    prior = -1

    for i, (char, m) in enumerate(zip(chars, line.maps)):
        key = re.fullmatch(rf"p{number}:c([0-9]{{1,15}})", char.id)

        if (not key or int(key[1]) <= prior or char.text != line.text[i] or char.rotation != 0
                or m.inserted or m.field != "text" or m.fragment != 0
                or (m.start, m.end, m.raw_start, m.raw_end) != (i, i + 1, i, i + 1)):
            return False

        prior = int(key[1])

    return bounds == line.bbox
