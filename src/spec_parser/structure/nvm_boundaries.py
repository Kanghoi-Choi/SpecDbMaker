"""NVM 명령 집합에서 여러 쪽에 놓인 표의 인쇄 근거와 필드 정의를 대조한다."""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import asdict, replace

from spec_parser.types import Cell, Element, LayoutPage, Line, Merge, TableCandidate, TableContent


def _table_title(item: Element, page: LayoutPage) -> tuple[int, str] | None:
    """한 줄 표제와 격자의 원래 위치, 제목에서 첫 머리칸까지의 연속한 문자 ID를 확인한다."""
    if (page.failed or page.margin_numbers or (page.width, page.height) != (612, 792)
            or item.kind != "table" or item.role != "target" or item.ownership != "section" or not item.section_id
            or item.uncertain or item.merge or item.related_ids or not item.caption or item.caption.marker
            or not isinstance(item.content, TableContent) or item.content.header_rows != (0,) or not item.content.cells
            or len(item.fragments) != 2 or any(f.page != page.number or f.rotation for f in item.fragments)):
        return None

    name = item.caption.text
    match = re.fullmatch(r"Figure ([1-9][0-9]{0,3}): (\S(?:.*\S)?) ", name)
    frames = [f.bbox for f in item.fragments if f.role == "evidence" and not f.char_ids and not f.raw_text]

    if not match or len(frames) != 1:
        return None

    lines = [l for l in page.lines if l.caption and l.text.startswith(f"Figure {match[1]}:")]

    if len(lines) != 1:
        return None

    line = lines[0]
    x, y, z, w = frames[0]
    gap = y - line.bbox[3]
    eps = 1e-9

    if (not x < line.bbox[0] < line.bbox[2] < z
            or not 9.94 - eps <= line.size <= 10.04 + eps or not 430 - eps <= z - x <= 475 + eps or w - y <= 16
            or not (6.30 - eps <= gap <= 6.72 + eps or 7.97 - eps <= gap <= 8.43 + eps)
            or not _title_source(item, page, line)):
        return None

    return int(match[1]), match[2]


def _bit_cells(table: TableContent, page: LayoutPage) -> bool:
    """머리·비트·설명의 행과 열, 해당 쪽에 인쇄된 칸별 문자를 대조한다."""
    cells = table.cells

    if (table.columns != 2 or table.rows < 2 or table.header_rows != (0,) or len(cells) < 2
            or (cells[0].text, cells[1].text) != ("Bits ", "Description ")):
        return False

    row, column = 0, 0

    for cell in cells:
        if ((cell.row, cell.column) != (row, column) or cell.rowspan != 1 or cell.colspan not in (1, 2)
                or cell.colspan == 2 and (not row or column)
                or (not column or not row) and (len(cell.fragments) != 1 or cell.nested_table_ids)):
            return False

        column += cell.colspan

        if column == 2:
            row, column = row + 1, 0

    return row == table.rows and column == 0 and _table_text(table, page)


def _bit_width(table: TableContent) -> int:
    """위쪽 비트부터 영까지 빠짐없이 한 번씩 정의한 표의 전체 폭을 확인한다."""
    if len(table.cells) != 2 * table.rows or table.rows < 2:
        return 0

    width = limit = 0

    for cell in table.cells[2::2]:
        match = re.fullmatch(r"([0-9]{2}|[1-9][0-9]{2})(?::([0-9]{2}|[1-9][0-9]{2}))? ", cell.text or "")

        if not match:
            return 0

        high, low = int(match[1]), int(match[2] or match[1])

        if not width:
            width = limit = high + 1

        if high + 1 != limit or match[2] and low >= high:
            return 0

        limit = low

    return width if not limit and width in (1, 4, 32, 64, 128) else 0


def _command_field(title: str, table: TableContent) -> tuple[str, int, int] | None:
    """명령어와 포인터의 원래 비트 폭을 대조하고 각각의 시작과 마지막 번호를 얻는다."""
    width = _bit_width(table)
    cells = table.cells

    if not width:
        return None

    if title == "Verify - Command Dword 13 if CETYPE is non-zero":
        values = ("31:16 ", "Reserved ", "15:00 ")
        names = ("Command Extention Value (CEV): ", "Command Extension Value (CEV): ")

        if width == 32 and tuple(c.text for c in cells[2:-1]) == values and cells[-1].text.startswith(names):
            return "Verify", 13, 13

        return None

    name, _, role = title.partition(" – ")

    if name not in ("Read", "Write", "Write Zeroes", "Write Uncorrectable", "Verify", "Get LBA Status",
                    "Copy", "Dataset Management"):
        return None

    if table.rows == 2:
        text = cells[3].text

        if role == "Metadata Pointer" and width == 64 and text.startswith("Metadata Pointer (MPTR): "):
            return name, 4, 5

        if role == "Data Pointer" and width == 128 and text.startswith("Data Pointer (DPTR): "):
            return name, 6, 9

        if (role == "Command Dword 10 and Command Dword 11" and width == 64
                and text.startswith(("Starting LBA (SLBA): ", "Starting Destination LBA (SDLBA): "))):
            return name, 10, 11

    if (title == "Write Zeroes – Command Dword 2 and Dword 3" and width == 64
            and tuple(c.text for c in cells[2:-1]) == ("63:48 ", "Reserved ", "47:00 ")
            and cells[-1].text.startswith("Logical Block Tags Upper (LBTU): ")):
        return name, 2, 3

    if width == 32 and re.fullmatch(r"Command Dword 1[0-5]", role):
        return name, int(role[-2:]), int(role[-2:])

    return None


def _guard_examples(first: str, last: str, left: TableContent, right: TableContent) -> bool:
    """보호 정보 예시의 구분 행과 각 명령어 값, 쓰기와 읽기의 참조 태그를 대조한다."""
    title = "16b Guard Protection Information "

    if first != title + "Write Command Example" or last != title + "Read Command Example":
        return False

    fields = ("Command Dword 2 ", "15:00 ", "Ignored ", "Command Dword 3 ", "31:00 ", "Ignored ",
              "Command Dword 14 ", "31:00 ")

    for table, tag in ((left, "ILBRT "), (right, "EILBRT ")):
        if (table.rows != 7 or any(c.nested_table_ids for c in table.cells)
                or tuple(c.colspan for c in table.cells[2:]) != (2, 1, 1) * 3
                or tuple(c.text for c in table.cells[2:]) != fields + (tag,)):
            return False

    return True


def _bit_pair(first: str, last: str, left: TableContent, right: TableContent) -> bool:
    """명령 필드와 조건별 정의에서 각 표의 비트가 독립적으로 끝나는지 확인한다."""
    a = tuple(c.text for c in left.cells[2:])
    b = tuple(c.text for c in right.cells[2:])

    if first == last or a == b:
        return False

    if first.startswith("16b Guard Protection Information "):
        return _guard_examples(first, last, left, right)

    if first == "Protection Information Field Definition" and last == "Storage Tag Check Definition":
        return (_bit_width(left) == 4 and _bit_width(right) == 1 and a[::2] == ("03 ", "02:00 ") and b[::2] == ("00 ",)
                and a[1].startswith("Protection Information Action (PRACT): ")
                and a[3].startswith("Protection Information Check (PRCHK): ") and b[1].startswith("Storage Tag Check: "))

    condition = "Write Zeroes – Command Dword 13 if CETYPE is "

    if first == condition + "cleared to 0h" and last == condition + "non-zero":
        return (_bit_width(left) == _bit_width(right) == 32 and a[::2] == b[::2] == ("31:16 ", "15:00 ")
                and all(s[1].startswith("Directive Specific (DSPEC): ") for s in (a, b))
                and a[3] == "Reserved " and b[3].startswith("Command Extension Value (CEV): "))

    if first == "LBA Range Type – Command Dword 11" and last == "LBA Range Type – Completion Queue Entry Dword 0":
        name = "Number of LBA Ranges (NUM): This field "

        return (_bit_width(left) == _bit_width(right) == 32 and a[:-1] == b[:-1] == ("31:06 ", "Reserved ", "05:00 ")
                and a[-1].startswith(name + "specifies the number of LBA ranges")
                and b[-1].startswith(name + "indicates the number of valid LBA ranges"))

    start = _command_field(first, left)
    end = _command_field(last, right)

    return bool(start and end and start[0] == end[0] and start[2] < end[1])


def separate_bit_tables(left: Element, right: Element, before: LayoutPage, after: LayoutPage) -> bool:
    """서로 다른 번호와 완전한 비트 정의를 갖춘 같은 절의 두 표를 구분한다."""
    if (before.number + 1 != after.number or left.id == right.id or not left.section_id
            or left.section_id != right.section_id):
        return False

    first = _table_title(left, before)
    last = _table_title(right, after)

    if not first or not last or first[0] + 1 != last[0]:
        return False

    return (_bit_cells(left.content, before) and _bit_cells(right.content, after)
            and _bit_pair(first[1], last[1], left.content, right.content))


def _table_text(table: TableContent, page: LayoutPage, *, spaces: tuple[int, ...] = ()) -> bool:
    """모든 칸에 인쇄된 글자를 조각과 표시, 일대일 원문 매핑까지 따라가며 대조한다."""
    source = {c.id: c for line in page.lines for c in line.chars}
    seen = set()

    if len(set(spaces)) != len(spaces) or any(not 0 <= n < len(table.cells) for n in spaces):
        return False

    for n, cell in enumerate(table.cells):
        if (not cell.text or cell.value_state != "present" or not cell.fragments or len(cell.text) != len(cell.maps)
                or (cell.text != " " if n in spaces else not cell.text.strip())):
            return False

        offset = 0

        for i, part in enumerate(cell.fragments):
            if (part.page != page.number or part.rotation or part.role != "content" or not part.char_ids
                    or len(part.char_ids) != len(part.raw_text) or offset + len(part.char_ids) > len(cell.text)):
                return False

            for j, key in enumerate(part.char_ids):
                char = source.get(key)
                link = cell.maps[offset]

                if (key in seen or not char or char.rotation or char.text != part.raw_text[j]
                        or char.text != cell.text[offset] or link.field != "text" or link.inserted
                        or (link.start, link.end, link.fragment, link.raw_start, link.raw_end) != (offset, offset + 1, i, j, j + 1)):
                    return False

                seen.add(key)
                offset += 1

        if offset != len(cell.text):
            return False

    return bool(table.cells)


def _title_source(item: Element, page: LayoutPage, line: Line) -> bool:
    """한 줄에 표시된 제목과 표제의 직접 매핑을 확인하고 머리칸까지의 문자 순서를 비교한다."""
    if (not isinstance(item.content, TableContent) or not item.content.cells
            or len(item.content.cells[0].fragments) != 1 or not _caption_letters(item, page, line)):
        return False

    head = item.content.cells[0].fragments[0]
    first = int(line.chars[-1].id.split(":c")[1]) + 1

    return (bool(head.raw_text) and head.page == page.number and head.raw_text == item.content.cells[0].text
            and head.role == "content" and not head.rotation
            and head.char_ids == tuple(f"p{page.number}:c{first + i}" for i in range(len(head.raw_text))))


def _controller_title(item: Element, page: LayoutPage, version: str) -> bool:
    """원문의 Identify·Identity 표기를 판본 그대로 유지하며 제목과 첫 머리칸을 대조한다."""
    first = version in ("1.0", "1.0a")
    number = 102 if version.startswith("1.0") else 129 if version == "1.3" else 120
    prefix = f"Figure {number}: "
    verb = "Identity" if number == 102 else "Identify"
    title = ("Identify – Identify Controller Data Structure, NVM Command Set (CSI 00h) " if first
             else f"I/O Command Set Specific {verb} Controller Data Structure for the NVM Command Set ")
    lines = [line for line in page.lines if line.caption and line.text.startswith(f"Figure {number}:")]
    frames = [f.bbox for f in item.fragments if f.role == "evidence"]

    if not item.caption or item.caption.text != prefix + title or len(lines) != 1 or len(frames) != 1:
        return False

    line = lines[0]
    start, end = (101.46, 508.78) if first else (70.88, 543.88)
    gap = frames[0][1] - line.bbox[3]
    eps = 1e-9

    return (abs(line.bbox[0] - start) <= .12 + eps and abs(line.bbox[2] - end) <= .12 + eps
            and 9.95 - eps <= line.size <= 10.03 + eps
            and (6.40 - eps <= gap <= 6.65 + eps or 8.08 - eps <= gap <= 8.37 + eps)
            and _title_source(item, page, line))


def _controller_fields(version: str) -> tuple[tuple[str, str, str, bool], ...]:
    """표에 인쇄된 순서로 바이트, 필수 여부, 설명 시작과 안표 유무를 반환한다."""
    fields = (
        ("00", "O", "Verify Size Limit (VSL): ", False),
        ("01", "O", "Write Zeroes Size Limit (WZSL): ", False),
        ("02", "O", "Write Uncorrectable Size Limit (WUSL): ", False),
        ("03", "O", "Dataset Management Ranges Limit (DMRL): ", False),
        ("07:04", "O", "Dataset Management Range Size Limit (DMRSL): ", False),
        ("15:08", "O", "Dataset Management Size Limit (DMSL): ", False),
    )

    if version.startswith("1.0"):
        return fields + (("4095:16", "M", "Reserved ", False),)

    fields += (
        ("16", "O", "Key Per I/O Capabilities (KPIOCAP): ", True),
        ("17", "O", "Write Zeroes With Deallocate Size Limit (WZDSL): ", False),
        ("19:18", "M", "Admin Optional Command Support (AOCS): ", True),
        ("23:20", "M", "Version (VER): ", False),
        ("24", "O", "LBA Migration Queue Format (LBAMQF): ", True),
    )

    if version == "1.3":
        fields += (("25", "O", "Rate Limiting Attributes (RLA): ", True),
                   ("27:26", "O", "Soft Limit Maximum Controllers (SLMC): ", False))

    return fields + (("4095:28" if version == "1.3" else "4095:25", "M", "Reserved ", False),)


def _controller_rows(item: Element, page: LayoutPage, version: str, part: int) -> bool:
    """첫 쪽의 머리와 중간의 본문 행, 마지막 주석을 확인한다."""
    table = item.content
    fields = _controller_fields(version)
    old = version.startswith("1.0")
    borders = (0, 3, len(fields)) if old else (0, 2, 5, 8, len(fields))

    if not isinstance(table, TableContent) or table.columns != 3 or not 0 <= part < len(borders) - 1:
        return False

    rows = fields[borders[part]:borders[part + 1]]
    last = part == len(borders) - 2
    header = ("Bytes ", "O/M 1 " if old else "O/M1 ", "Description ")
    label = "NOTES" if version in ("1.0", "1.0a", "1.0b") else "Notes"
    note = label + ": 1. O/M definition: O = Optional, M = Mandatory. "
    cells = table.cells

    if (table.rows != len(rows) + (part == 0) + last or len(cells) != 3 * (table.rows - last) + last
            or table.header_rows != ((0,) if not part else ()) or not _table_text(table, page)
            or part and (item.caption or item.maps)
            or not part and (tuple(c.text for c in cells[:3]) != header or not _controller_title(item, page, version))
            or last and cells[-1].text != note):
        return False

    for i, cell in enumerate(cells):
        if ((cell.row, cell.column) != divmod(i, 3) or cell.rowspan != 1
                or cell.colspan != (3 if last and i == len(cells) - 1 else 1)
                or cell.nested_table_ids and (cell.column != 2 or not part and not cell.row)):
            return False

    for row, (code, status, name, nested) in enumerate(rows, start=int(not part)):
        left, middle, right = cells[3 * row:3 * row + 3]

        if (left.text != code + " " or middle.text != status + " " or len(right.nested_table_ids) != int(nested)
                or not right.text.startswith(name) or (right.text != name if name == "Reserved "
                else not right.text.endswith(".  " if nested else ". "))):
            return False

    return True


def _controller_grid(item: Element, page: LayoutPage, axes: tuple[float, ...], version: str, part: int) -> bool:
    """중간에 여백이 긴 쪽까지 세 열과 원래 가로획의 실제 범위를 확인한다."""
    frames = [f.bbox for f in item.fragments if f.role == "evidence" and not f.char_ids and not f.raw_text]
    old = version.startswith("1.0")
    expected = (74.28, 127.63, 164.29, 537.80) if version in ("1.0", "1.0a") else (
        (78.86, 132.14, 168.86, 542.38) if old else (74.30, 123.77, 164.30, 537.82))
    bottom = ((660.30, 660.75), (558.10, 558.50)) if old else (
        (691.75, 693.85), (612.25, 612.60), (623.40, 629.80), (484.80, 485.15) if version == "1.3" else (322.90, 323.25))
    eps = 1e-9

    if (page.failed or page.margin_numbers or (page.width, page.height) != (612, 792)
            or len(item.fragments) != 1 + (part == 0) or not 0 <= part < len(bottom) or len(frames) != 1
            or any(f.page != page.number or f.rotation for f in item.fragments)
            or len(axes) != 4 or not all(abs(a - b) <= .15 + eps for a, b in zip(axes, expected))):
        return False

    x, y, z, w = frames[0]
    low, high = (101.87, 103.79) if not part else (72.31, 72.41)

    if ((x, z) != (axes[0], axes[-1]) or not low - eps <= y <= high + eps
            or not bottom[part][0] - eps <= w <= bottom[part][1] + eps):
        return False

    return _grid_edges(item, page)


def _controller_child(child: Element, cell: Cell, page: LayoutPage) -> bool:
    """설명 아래의 작은 비트 표 또는 값·정의·참조 표에서 실제 칸 순서와 인쇄를 확인한다."""
    table = child.content

    if (child.kind != "table" or child.role != "target" or child.ownership != "section" or not child.section_id
            or child.caption or child.maps or child.uncertain or child.merge or child.related_ids
            or cell.nested_table_ids != (child.id,) or not cell.text or len(cell.fragments) < 2
            or cell.fragments[-1].raw_text != " " or len(child.fragments) != 1
            or not isinstance(table, TableContent) or table.header_rows != (0,)):
        return False

    frame = child.fragments[0]
    x, y, z, w = frame.bbox
    start, end = cell.fragments[0].bbox, cell.fragments[-1].bbox

    if (frame.page != page.number or frame.rotation or frame.role != "evidence" or frame.char_ids or frame.raw_text
            or not start[0] < x < z <= 535 or not start[3] < y < w or abs(w - end[3]) > .5):
        return False

    values = cell.text.startswith("LBA Migration Queue Format (LBAMQF): ")
    admin = cell.text.startswith("Admin Optional Command Support (AOCS): ")
    head = ("Value ", "Definition ", "Reference ") if values else ("Bits ", "Description ")
    codes = ("0h ", "1h to BFh ", "C0h to FFh ") if values else (("15:01 ", "00 ") if admin else ("7:2 ", "1 ", "0 "))

    if (not (values or admin or cell.text.startswith(("Key Per I/O Capabilities (KPIOCAP): ", "Rate Limiting Attributes (RLA): ")))
            or table.columns != len(head) or table.rows != len(codes) + 1 or len(table.cells) != table.rows * table.columns
            or tuple(c.text for c in table.cells[:table.columns]) != head
            or tuple(c.text for c in table.cells[table.columns::table.columns]) != codes):
        return False

    for i, current in enumerate(table.cells):
        if ((current.row, current.column) != divmod(i, table.columns) or current.rowspan != 1
                or current.colspan != 1 or current.nested_table_ids):
            return False

    keys = tuple(k for c in table.cells for f in c.fragments for k in f.char_ids)

    return (_table_text(table, page, spaces=(8, 11) if values else ())
            and _grid_source(child, page, keys) and _grid_edges(child, page))


def _controller_source(item: Element, page: LayoutPage, items: dict[str, Element]) -> bool:
    """안표의 글자를 설명 본문과 끝 공백 사이에 넣어 원문에 인쇄된 모든 글자와 대조한다."""
    if not isinstance(item.content, TableContent) or not item.content.cells:
        return False

    keys = []

    for cell in item.content.cells:
        if not cell.nested_table_ids:
            keys.extend(k for f in cell.fragments for k in f.char_ids)
            continue

        child = items.get(cell.nested_table_ids[0])

        if not child or child.section_id != item.section_id or not _controller_child(child, cell, page):
            return False

        keys.extend(k for f in cell.fragments[:-1] for k in f.char_ids)
        keys.extend(k for c in child.content.cells for f in c.fragments for k in f.char_ids)
        keys.extend(cell.fragments[-1].char_ids)

    return _grid_source(item, page, tuple(keys))


def controller_links(elements: tuple[Element, ...], pages: tuple[LayoutPage, ...], version: str,
                     axes: dict[str, tuple[float, ...]], ignored: set[str]) -> dict[str, tuple[str, ...]]:
    """최종 주석까지 검증된 컨트롤러 정보 표만 앞쪽 병합의 전체 ID와 연결한다."""
    if version not in ("1.0", "1.0a", "1.0b", "1.0c", "1.0d", "1.0e", "1.1", "1.2", "1.3"):
        return {}

    number = 102 if version.startswith("1.0") else 129 if version == "1.3" else 120
    length = 2 if number == 102 else 4
    titles = [e for e in elements if e.caption and e.caption.text.startswith(f"Figure {number}:")]

    if len(titles) != 1 or not titles[0].fragments or titles[0].id not in axes:
        return {}

    first = titles[0]
    start = first.fragments[0].page
    items = {e.id: e for e in elements}
    nested = [k for e in elements if isinstance(e.content, TableContent) for c in e.content.cells for k in c.nested_table_ids]
    omitted = ignored | set(nested)
    visible = [e for e in elements if e.id not in omitted]
    sources = []

    if len(items) != len(elements) or start < 1 or start + length - 1 > len(pages):
        return {}

    for part, page in enumerate(pages[start - 1:start + length - 1]):
        group = [e for e in visible if any(f.page == page.number for f in e.fragments)]
        tables = [e for e in group if e.id in axes and e.section_id == first.section_id]

        if len(tables) != 1 or page.number != start + part or not part and tables[0].id != first.id:
            return {}

        item = tables[0]

        if (item.kind != "table" or item.role != "target" or item.ownership != "section" or not item.section_id
                or item.uncertain or item.merge or item.related_ids or not _controller_grid(item, page, axes[item.id], version, part)
                or not _controller_rows(item, page, version, part) or not _controller_source(item, page, items)
                or any(nested.count(k) != 1 for c in item.content.cells for k in c.nested_table_ids)):
            return {}

        top, end = min(f.bbox[1] for f in item.fragments), max(f.bbox[3] for f in item.fragments)

        if any(not (part == 0 and f.bbox[3] <= top or part == length - 1 and f.bbox[1] >= end)
               for e in group if e.id != item.id for f in e.fragments if f.page == page.number):
            return {}

        sources.append(item.id)

    return {k: tuple(sources[:i]) for i, k in enumerate(sources) if i}


def _grid_source(item: Element, page: LayoutPage, keys: tuple[str, ...]) -> bool:
    """현재 격자 안에 글자 중심이 놓인 원문과 칸의 읽기 순서에 따른 ID 전체를 대조한다."""
    frames = [f for f in item.fragments if f.role == "evidence"]

    if (len(frames) != 1 or frames[0].page != page.number or frames[0].rotation
            or frames[0].char_ids or frames[0].raw_text or not keys):
        return False

    start = re.fullmatch(rf"p{page.number}:c([0-9]{{1,15}})", keys[0])

    if not start or any(k != f"p{page.number}:c{int(start[1]) + i}" for i, k in enumerate(keys)):
        return False

    x, y, z, w = frames[0].bbox
    printed = [c.id for line in page.lines for c in line.chars
               if x <= (c.bbox[0] + c.bbox[2]) / 2 <= z and y <= (c.bbox[1] + c.bbox[3]) / 2 <= w]

    return len(keys) == len(printed) and set(keys) == set(printed)


def _grid_edges(item: Element, page: LayoutPage) -> bool:
    """가로·세로로 인쇄된 선의 겹침을 빼고 네 변의 실제 길이를 각각 확인한다."""
    frames = [f for f in item.fragments if f.role == "evidence"]

    if len(frames) != 1 or frames[0].page != page.number:
        return False

    box = frames[0].bbox

    if not (box[0] < box[2] and box[1] < box[3]):
        return False

    for axis, direction in ((0, "h"), (1, "v")):
        low, high = box[axis], box[axis + 2]

        for border in (box[1 - axis], box[3 - axis]):
            intervals = sorted((max(low, e.bbox[axis]), min(high, e.bbox[axis + 2])) for e in page.edges
                               if e.orientation == direction and abs(e.bbox[1 - axis] - border) <= 1
                               and e.bbox[axis + 2] > low and e.bbox[axis] < high)
            end = low
            length = 0

            for a, b in intervals:
                length += max(0, b - max(end, a))
                end = max(end, b)

            if length < .95 * (high - low):
                return False

    return True


def _field_source(item: Element, page: LayoutPage, title: str) -> bool:
    """상태 또는 범위 정의 한 표에서 표제부터 실제 격자 안의 마지막 칸까지 대조한다."""
    table = item.content

    if (page.failed or page.margin_numbers or (page.width, page.height) != (612, 792)
            or item.kind != "table" or item.role != "target" or item.ownership != "section" or not item.section_id
            or item.uncertain or item.merge or item.related_ids or not item.caption or item.caption.text != title
            or not isinstance(table, TableContent) or table.header_rows not in ((0,), (0, 1)) or not table.cells
            or len(item.fragments) != 2 or any(f.page != page.number or f.rotation for f in item.fragments)):
        return False

    frames = [f.bbox for f in item.fragments if f.role == "evidence"]
    prefix = title.partition(":")[0] + ":"
    lines = [line for line in page.lines if line.caption and line.text.startswith(prefix)]

    if len(frames) != 1 or len(lines) != 1:
        return False

    line = lines[0]
    x, y, z, w = frames[0]
    gap = y - line.bbox[3]
    eps = 1e-9

    if (not x < line.bbox[0] < line.bbox[2] < z or not 9.94 - eps <= line.size <= 10.04 + eps
            or not 430 - eps <= z - x <= 479 + eps or w - y <= 16
            or not (6.30 - eps <= gap <= 6.72 + eps or 7.97 - eps <= gap <= 8.43 + eps)
            or not _title_source(item, page, line) or not _grid_edges(item, page)):
        return False

    row, col = 0, 0

    for cell in table.cells:
        if ((cell.row, cell.column) != (row, col) or cell.rowspan != 1 or cell.nested_table_ids
                or not 1 <= cell.colspan <= table.columns - col):
            return False

        col += cell.colspan

        if col == table.columns:
            row, col = row + 1, 0

    keys = tuple(k for c in table.cells for f in c.fragments for k in f.char_ids)

    return row == table.rows and not col and _table_text(table, page) and _grid_source(item, page, keys)


def _status_fields(left: TableContent, right: TableContent, version: str) -> bool:
    """명령별 상태와 미디어 오류에서 같은 번호가 다른 의미로 다시 쓰인 위치를 대조한다."""
    if ((left.rows, left.columns, right.rows, right.columns) != (10, 3, 3, 2)
            or left.header_rows != (0,) or right.header_rows != (0,)
            or len(left.cells) != 29 or len(right.cells) != 6 or left.cells[-1].colspan != 2):
        return False

    codes = ("80h", "81h", "82h", "83h", "85h", "86h", "87h", "89h")
    names = ("Conflicting Attributes", "Invalid Protection Information", "Attempted Write to Read Only Range",
             "Command Size Limit Exceeded", "Incompatible Namespace or Format", "Fast Copy Not Possible",
             "Overlapping I/O Range", "Insufficient Resources" if version == "1.3" else "Insufficient Resrouces")
    commands = ("Dataset Management, Read, Write", "Compare, Copy, Read, Verify, Write, Write Zeroes",
                "Copy, Dataset Management, Flush, Format NVM, Write, Write Uncorrectable, Write Zeroes",
                "Copy, Dataset Management", "Copy", "Copy", "Copy", "Copy")
    expected = ("Value ", "Definition ", "Commands Affected ")
    expected += tuple(t + " " for fields in zip(codes, names, commands) for t in fields)
    expected += ("8Ah to BFh ", "Reserved ")
    values = tuple(c.text for c in right.cells)

    return (tuple(c.text for c in left.cells) == expected and values[:3] == ("Value ", "Definition ", "85h ")
            and values[4] == "87h " and bool(values[3] and values[5])
            and values[3].startswith("Compare Failure: ") and values[5].startswith("Deallocated or Unwritten Logical Block: ")
            and values[3].endswith(". ") and values[5].endswith(". "))


def _range_fields(left: TableContent, right: TableContent) -> bool:
    """NLRD로 끝나는 목록과 그 목록에서 인용한 16바이트의 단일 정의를 구분한다."""
    if ((left.rows, left.columns, right.rows, right.columns) != (11, 2, 4, 2)
            or left.header_rows not in ((0,), (0, 1)) or right.header_rows != (0,)
            or len(left.cells) != 20 or len(right.cells) != 8
            or tuple(c.row for c in left.cells if c.colspan == 2) != (1, 6)):
        return False

    names = tuple(c.text for c in left.cells)
    entry = tuple(c.text for c in right.cells)
    codes = ("03:00 ", "07:04 ", "08 ", "15:09 ")
    indices = ("31:16 ", "47:32 ", "… ", "(NLRD*16+31): (NLRD*16+16) ")

    if (names[:3] != ("Bytes ", "Description ", "Header ") or names[3:11:2] != codes
            or names[10:12] != ("Reserved ", "LBA Range Descriptor List ") or names[12::2] != indices
            or names[17] != "… " or entry[:2] != names[:2] or entry[2::2] != ("07:00 ", "11:08 ", "15:12 ")
            or entry[-1] != "Reserved " or not names[6] or names[6].count("Figure ") != 1
            or " (refer to Figure 111) " not in names[6]):
        return False

    fields = (names[4], names[6], names[8], names[13], names[15], names[19], entry[3], entry[5])
    labels = ("Namespace Element Identifier (NEID)", "Number of LBA Range Descriptors (NLRD)",
              "Recommended Action Type (RATYPE)", "LBA Range Descriptor 0", "LBA Range Descriptor 1",
              "LBA Range Descriptor N LRD-1", "Range Starting LBA (RSLBA)", "Range Number of Logical Blocks (RNLB)")

    return all(t and t.startswith(label + ": ") and t.endswith(". ") for t, label in zip(fields, labels))


def separate_field_tables(left: Element, right: Element, before: LayoutPage, after: LayoutPage, version: str) -> bool:
    """상태 코드 두 종류 또는 범위 목록과 단일 정의의 새 시작을 확인한다."""
    if (before.number + 1 != after.number or version not in ("1.1", "1.2", "1.3")
            or left.id == right.id or not left.section_id or left.section_id != right.section_id
            or not isinstance(left.content, TableContent) or not isinstance(right.content, TableContent)):
        return False

    if left.content.columns == 3:
        number = 19 if version == "1.3" else 18
        first = f"Figure {number}: Status Code – Command Specific Status Values "
        last = f"Figure {number + 1}: Status Code – Media and Data Integrity Error Values "
    elif version == "1.2" and left.content.columns == 2:
        first = "Figure 110: LBA Status Log Namespace Element "
        last = "Figure 111: LBA Range Descriptor "
    else:
        return False

    if not _field_source(left, before, first) or not _field_source(right, after, last):
        return False

    if left.content.columns == 3:
        return _status_fields(left.content, right.content, version)

    return _range_fields(left.content, right.content)


def _cns_digit(cell: Cell, lines: tuple[Line, ...], page: LayoutPage) -> bool:
    """위 첨자와 두 공백의 기준선 및 여섯 글자의 실제 인쇄 순서를 확인한다."""
    if (cell.value_state != "present" or cell.text != "1 O/M  " or len(cell.maps) != 7 or cell.nested_table_ids
            or (cell.row, cell.column, cell.rowspan, cell.colspan) != (0, 1, 1, 1)
            or tuple(line.text for line in lines) != ("1", "O/M  ") or cell.fragments != tuple(l.fragment for l in lines)):
        return False

    for line in lines:
        f = line.fragment

        if (line.rotation or f.role != "content" or f.page != page.number or f.rotation or f.raw_text != line.text
                or f.char_ids != tuple(c.id for c in line.chars) or tuple(line.text) != tuple(c.text for c in line.chars)
                or f.bbox != line.bbox or f.bbox != (min(c.bbox[0] for c in line.chars), min(c.bbox[1] for c in line.chars),
                                                    max(c.bbox[2] for c in line.chars), max(c.bbox[3] for c in line.chars))):
            return False

    for i, m in enumerate(cell.maps):
        offsets = (None, None, None) if i == 1 else (0, 0, 1) if i == 0 else (1, i - 2, i - 1)

        if ((m.field, m.start, m.end, m.inserted) != ("text", i, i + 1, i == 1)
                or (m.fragment, m.raw_start, m.raw_end) != offsets):
            return False

    body = lines[1].chars
    chars = body[:4] + lines[0].chars + body[4:]
    start = re.fullmatch(rf"p{page.number}:c([0-9]{{1,15}})", chars[0].id)
    original = {c.id: c for line in page.lines for c in line.chars}
    eps = 1e-9

    for i, (char, x) in enumerate(zip(chars, (102.36, 109.38, 111.90, 119.40, 121.92, 126.84))):
        if (not start or char.id != f"p{page.number}:c{int(start[1]) + i}" or char != original.get(char.id)
                or char.rotation != 0 or char.font != ("ArialMT" if i == 4 else "Arial-BoldMT")
                or char.matrix[:4] != (9, 0, 0, 9) or abs(char.size - 9) > .01 + eps or abs(char.bbox[0] - x) > .02 + eps
                or abs(char.matrix[5] - chars[3].matrix[5] - (4.98 if i == 4 else 0)) > .01 + eps
                or abs(chars[3].bbox[1] - char.bbox[1] - (5.439 if i == 4 else 0)) > .01 + eps):
            return False

    return all(abs(a.bbox[2] - b.bbox[0]) <= .1 + eps for a, b in zip(chars[3:5], chars[4:]))


def cns_header(cells: list[Cell], lines: tuple[Line, ...], page: LayoutPage, caption: str, candidate: Cell) -> bool:
    """CNS 값과 반복 머리에서 O/M 각주를 바로잡은 후보와 원래 칸의 글자를 확인한다."""
    first = page.number == 54
    head = ("CNS Value ", "1 O/M  ", "Definition ", "NSID 2 ", "CNTID 3 ", "CSI 4 ", "Reference Section ")
    title = "Figure 96: CNS Values "

    if (page.number not in (54, 55) or page.failed or page.margin_numbers or (page.width, page.height) != (612, 792)
            or caption != (title if first else "") or len(cells) != (50 if first else 8)
            or [l.text for l in page.lines if l.caption and l.text.startswith("Figure 96:")] != ([title] if first else [])
            or tuple(c.text for c in cells[:7]) != head or not _cns_digit(cells[1], lines, page)):
        return False

    for i, cell in enumerate(cells):
        position = divmod(i, 7) if i < 7 else (1, 0) if i == 7 else divmod(i + 6, 7)

        if ((cell.row, cell.column) != position or cell.rowspan != 1 or cell.nested_table_ids
                or cell.colspan != (7 if i == 7 else 1)):
            return False

    if first:
        if (cells[7].text != "Active Namespace Management "
                or tuple(c.text for c in cells[8::7]) != ("00h ", "01h ", "05h ", "06h ", "11h ", "16h ")
                or tuple(c.text for c in cells[14::7]) != tuple(f"4.1.5.{j} " for j in range(1, 7))):
            return False
    elif (not cells[7].text or not cells[7].text.startswith("NOTES: 1. O/M definition: O = Optional, M = Mandatory. ")
          or re.findall(r"(?<= )([0-9]+)\.(?= )", cells[7].text) != list("123456")
          or " 6. Selection of a UUID may be supported. " not in cells[7].text
          or not cells[7].text.endswith("in the NVMe Base Specification. ")):
        return False

    groups = (lines[1].chars[:4], lines[0].chars, lines[1].chars[4:])
    boxes = tuple((min(c.bbox[0] for c in group), min(c.bbox[1] for c in group),
                   max(c.bbox[2] for c in group), max(c.bbox[3] for c in group)) for group in groups)
    table = TableContent(8 if first else 2, 7, (0,), (cells[0], candidate, *cells[2:]))

    return ((candidate.row, candidate.column, candidate.rowspan, candidate.colspan) == (0, 1, 1, 1)
            and not candidate.nested_table_ids and candidate.text == "O/M 1 "
            and tuple(f.bbox for f in candidate.fragments) == boxes
            and tuple(f.char_ids for f in candidate.fragments) == tuple(tuple(c.id for c in group) for group in groups)
            and _table_text(table, page))


def _completion_values(child: Element, cell: Cell, page: LayoutPage) -> bool:
    """완료 조건의 값 네 개와 두 열의 안표에 있는 모든 원문 근거를 확인한다."""
    table = child.content

    if (cell.nested_table_ids != (child.id,) or len(cell.fragments) != 3 or cell.fragments[-1].raw_text != " "
            or child.uncertain or child.merge or child.related_ids or child.caption or child.maps
            or child.kind != "table" or child.role != "target" or child.ownership != "section" or not child.section_id
            or len(child.fragments) != 1 or not isinstance(table, TableContent) or table.header_rows != (0,)
            or table.columns != 2 or table.rows != 5 or len(table.cells) != 10 or not _table_text(table, page)):
        return False

    x, y, z, w = child.fragments[0].bbox
    first, line, end = cell.fragments

    if not (first.bbox[0] < x < z <= 535 and max(first.bbox[3], line.bbox[3]) < y < w and abs(w - end.bbox[3]) <= .5):
        return False

    for i, c in enumerate(table.cells):
        if (c.nested_table_ids or c.rowspan != 1 or c.colspan != 1 or (c.row, c.column) != divmod(i, 2)):
            return False

    values = tuple(c.text for c in table.cells)
    keys = tuple(k for c in table.cells for f in c.fragments for k in f.char_ids)

    return (values[::2] == ("Value ", "0h ", "1h ", "2h ", "All others ") and values[1] == "Definition "
            and values[3] == "No indication of the completion condition. " and values[-1] == "Reserved "
            and values[5].startswith("INCOMPLETE: ") and values[7].startswith("COMPLETE: ")
            and values[5].endswith(". ") and values[7].endswith(". ")
            and _grid_source(child, page, keys) and _grid_edges(child, page))


def _descriptor_tail(item: Element, page: LayoutPage, child: Element) -> bool:
    """04의 완료 조건부터 항목 목록의 마지막 식까지 뒤쪽 격자에 인쇄된 내용을 확인한다."""
    table = item.content
    frames = [f.bbox for f in item.fragments if f.role == "evidence"]
    number = {114: 131, 117: 139}.get(page.number)
    lines = [l for l in page.lines if number and l.caption and l.text.startswith(f"Figure {number}:")]

    if (page.failed or page.margin_numbers or (page.width, page.height) != (612, 792)
            or item.kind != "table" or item.ownership != "section" or item.role != "target" or not item.section_id
            or item.uncertain or item.related_ids or item.merge or not isinstance(table, TableContent)
            or (table.rows, table.columns, table.header_rows, len(table.cells)) != (8, 2, (0,), 15)
            or len(item.fragments) != 2 or len(frames) != 1 or len(lines) != 1 or child.section_id != item.section_id
            or not _title_source(item, page, lines[0]) or not _table_text(table, page) or not _grid_edges(item, page)):
        return False

    x, y, z, w = frames[0]
    line = lines[0]
    eps = 1e-9

    if (not x < line.bbox[0] < line.bbox[2] < z or not 9.94 - eps <= line.size <= 10.04 + eps
            or not 460 - eps <= z - x <= 475 + eps or not 265 - eps <= w - y <= 275 + eps
            or not ((7.97 - eps <= y - line.bbox[3] <= 8.43 + eps) if number == 131
                    else (6.30 - eps <= y - line.bbox[3] <= 6.72 + eps))):
        return False

    for i, cell in enumerate(table.cells):
        if ((cell.row, cell.column) != divmod(i + (i > 6), 2) or cell.rowspan != 1 or cell.colspan != 1 + (i == 6)
                or (i != 3 and cell.nested_table_ids)):
            return False

    v = tuple(c.text for c in table.cells)
    codes = ("23:08 ", "39:24 ", "… ", "(NLSD*16+23): (NLSD*16+8) ")

    if (v[:3] != ("Bytes ", "Description ", "04 ") or not v[3].startswith("Completion Condition (CMPC): ")
            or not v[3].endswith(".  ") or v[4:7] != ("07:05 ", "Reserved ", "LBA Status Descriptor Entry List ")
            or v[7::2] != codes or v[12] != "… " or not _completion_values(child, table.cells[3], page)
            or not all(t.startswith(f"LBA Status Descriptor Entry {n}: ") and t.endswith(", if present. ")
                       for t, n in zip((v[8], v[10], v[14]), ("0", "1", "NLSD-1")))):
        return False

    keys = [k for c in table.cells for f in c.fragments for k in f.char_ids]
    end = keys.index(table.cells[3].fragments[-1].char_ids[0])
    keys[end:end] = [k for c in child.content.cells for f in c.fragments for k in f.char_ids]

    return _grid_source(item, page, tuple(keys))


def descriptor_list(left: Element, right: Element, before: LayoutPage, after: LayoutPage, elements: list[Element]) -> bool:
    """Header 구분과 완료 조건이 다른 쪽에 놓였어도 실제 열 이름이 한 번만 반복되는지 본다."""
    number = {(113, 114): 131, (116, 117): 139}.get((before.number, after.number))

    if not number:
        return False

    title = f"Figure {number}: LBA Status Descriptor List "
    table = left.content

    if (before.number + 1 != after.number or left.id == right.id or not left.section_id
            or left.section_id != right.section_id or not right.caption or right.caption.text != title
            or not isinstance(table, TableContent) or not isinstance(right.content, TableContent)
            or (table.rows, table.columns, table.header_rows, len(table.cells)) != (3, 2, (0, 1), 5)
            or not _field_source(left, before, title)):
        return False

    for item in (left, right):
        if [e for e in elements if e.id == item.id] != [item]:
            return False

    values = tuple(c.text for c in table.cells)

    if (values[:4] != ("Bytes ", "Description ", "Header ", "03:00 ") or table.cells[2].colspan != 2
            or not values[4].startswith("Number of LBA Status Descriptors (NLSD): ") or not values[4].endswith(". ")):
        return False

    ids = [k for c in right.content.cells for k in c.nested_table_ids]

    if len(ids) != 1 or sum(c.nested_table_ids.count(ids[0]) for e in elements
                            if isinstance(e.content, TableContent) for c in e.content.cells) != 1:
        return False

    matches = [e for e in elements if e.id == ids[0]]

    return len(matches) == 1 and _descriptor_tail(right, after, matches[0])


def _caption_letters(item: Element, page: LayoutPage, line: Line) -> bool:
    """한 줄짜리 표제에서 직접 인쇄한 모든 글자와 줄 및 표제의 두 매핑을 확인한다."""
    if not item.caption or item.caption.marker or not line.bold or not line.caption or not line.chars or line.rotation:
        return False

    name = item.caption.text
    ids = [i for i, f in enumerate(item.fragments) if f.role == "caption"]
    start = re.fullmatch(rf"p{page.number}:c([0-9]{{1,15}})", line.chars[0].id)

    if (not start or len(ids) != 1 or line.text != name or len(name) != len(line.chars)
            or any(c.rotation or c.text != t for c, t in zip(line.chars, name))):
        return False

    label = item.fragments[ids[0]]
    keys = tuple(c.id for c in line.chars)

    if (keys != tuple(f"p{page.number}:c{int(start[1]) + i}" for i in range(len(name)))
            or any(f.page != page.number or f.rotation or f.bbox != line.bbox or f.raw_text != name or f.char_ids != keys
                   for f in (line.fragment, label))):
        return False

    for maps, field, index in ((line.maps, "text", 0), (item.maps, "caption.text", ids[0])):
        if (len(maps) != len(name) or any(m.field != field or m.inserted or m.fragment != index
                or (m.start, m.end, m.raw_start, m.raw_end) != (i, i + 1, i, i + 1) for i, m in enumerate(maps))):
            return False

    return True


def _namespace_face(item: Element, page: LayoutPage, title: str) -> bool:
    """이름공간 제목 뒤에 따로 찍힌 공백 하나와 정렬 표의 두 줄짜리 첫 칸을 구별한다."""
    table = item.content

    if (page.failed or page.margin_numbers or (page.width, page.height) != (612, 792)
            or item.kind != "table" or item.role != "target" or item.ownership != "section" or not item.section_id
            or item.uncertain or item.merge or item.related_ids or not item.caption or item.caption.text != title
            or not isinstance(table, TableContent) or table.columns not in (4, 5) or not table.cells
            or len(item.fragments) != 2 or not _grid_edges(item, page)):
        return False

    lines = [l for l in page.lines if l.caption and l.text.startswith(title.partition(":")[0] + ":")]

    if len(lines) != 1 or not _caption_letters(item, page, lines[0]):
        return False

    line = lines[0]
    x, y, z, w = next(f.bbox for f in item.fragments if f.role == "evidence")
    gap = y - line.bbox[3]
    wide = table.columns == 4
    low, high = (494, 496) if wide else (343, 344)
    eps = 1e-9

    if (not x < line.bbox[0] < line.bbox[2] < z or not 9.94 - eps <= line.size <= 10.04 + eps
            or not low - eps <= z - x <= high + eps
            or not (6.30 - eps <= gap <= 6.72 + eps or 7.97 - eps <= gap <= 8.50 + eps)):
        return False

    first = int(line.chars[-1].id.split(":c")[1]) + 1
    head = table.cells[0].fragments

    if wide:
        if not _namespace_space(page, line, f"p{page.number}:c{first}"):
            return False

        first += 1
    elif len(head) != 2 or head[0].bbox[3] >= head[1].bbox[1]:
        return False

    return (tuple(f.raw_text for f in head) == (("Bytes ",) if wide else ("Field ", "Supported "))
            and tuple(k for f in head for k in f.char_ids) == tuple(f"p{page.number}:c{first + i}" for i in range(6 if wide else 16)))


def _namespace_end(item: Element, page: LayoutPage, version: str) -> bool:
    """끝부분의 119:104부터 마지막 공급업체 바이트와 두 주석까지 대조한다."""
    table = item.content

    if (not isinstance(table, TableContent) or (table.rows, table.columns, table.header_rows) != (10, 4, (0,))
            or len(table.cells) != 34 or not _table_text(table, page, spaces=(22, 23, 24))):
        return False

    for i, cell in enumerate(table.cells):
        if ((cell.row, cell.column) != divmod(i + 3 * (i > 12), 4) or cell.nested_table_ids
                or cell.rowspan != 1 or cell.colspan != (4 if i in (12, 33) else 1)):
            return False

    v = tuple(c.text for c in table.cells)
    newer = version == "1.3"
    number = 125 if newer else 116

    if (v[:4] != ("Bytes ", "O/M1 ", "Description ", "Common2 " if newer else "Reported2 ")
            or v[4:6] != ("119:104 ", "O ") or v[7:10] != ("No ", "127:120 ", "O ") or v[11] != "No "
            or not v[6].startswith("Namespace Globally Unique Identifier (NGUID): ") or not v[6].endswith(". ")
            or not v[10].startswith("IEEE Extended Unique Identifier (EUI64): ") or not v[10].endswith(". ")
            or v[12] != f"LBA Formats (refer to section 5.{6 if newer else 5}) " or v[21] != "… "
            or v[29:33] != ("4095:384 ", "O ", "Vendor Specific (VS) ", "No ")):
        return False

    for i, n in ((13, 0), (17, 1), (25, 63)):
        description = (f"LBA Format {n} Support (LBAF{n}): This field indicates the LBA format {n} that is supported "
                       f"by the controller. The LBA format field is defined in Figure {number}. Additional information "
                       f"may be provided in the ELBAF{n} field (refer to Figure {number + 2}). ")

        if v[i:i + 4] != (f"{131 + 4 * n}:{128 + 4 * n} ", "O " if n else "M ", description, "Yes "):
            return False

    notes = ("Notes: 1. O/M definition: O = Optional, M = Mandatory. 2. Identifies fields that report information "
             "for the Identify command when querying the capabilities of LBA formats. ")
    keys = tuple(k for c in table.cells for f in c.fragments for k in f.char_ids)

    return v[-1] == notes and _grid_source(item, page, keys)


def _alignment_values(item: Element, page: LayoutPage) -> bool:
    """지원 필드에 따른 네 가지 값의 열과 최적화 절을 가리키는 마지막 행을 확인한다."""
    table = item.content

    if (not isinstance(table, TableContent) or (table.rows, table.columns, table.header_rows) != (10, 5, (0, 1))
            or len(table.cells) != 42 or not _table_text(table, page)):
        return False

    for i, cell in enumerate(table.cells):
        width = 4 if i == 1 else 5 if i == 41 else 1

        if ((cell.row, cell.column) != divmod(i + 4 * (i >= 2), 5) or cell.nested_table_ids
                or cell.rowspan != 1 + (i == 0) or cell.colspan != width):
            return False

    values = tuple(c.text for c in table.cells)
    head = ("Field Supported ", "Optimal Write Performance Value ", "00b ", "01b ", "10b ", "11b ")
    names = ("NPWG ", "NPWA ", "NPDG ", "NPDA ", "NPDGL ", "NPDAL ", "NOWS ")

    for i, name in enumerate(names):
        offset = 6 + 5 * i
        codes = ("No ", "No " if i in (4, 5) else "Yes ", "No " if i == 2 else "Yes ", "Yes ")

        if values[offset:offset + 5] != (name, *codes):
            return False

    keys = tuple(k for c in table.cells for f in c.fragments for k in f.char_ids)
    note = "The use of these fields by the host for I/O optimization is described in section 5.2.2. "

    return values[:6] == head and values[-1] == note and _grid_source(item, page, keys)


def _namespace_history(item: Element, parts: dict[str, Element], version: str) -> bool:
    """이름공간 표의 모든 원래 표제와 반복 머리 및 마지막 아홉 행의 문자 근거를 비교한다."""
    table = item.content
    merge = item.merge

    if (not merge or merge.evidence != ("page_continuation",) or len(merge.source_ids) != (9 if version == "1.3" else 10)
            or len(set(merge.source_ids)) != len(merge.source_ids) or not isinstance(table, TableContent)
            or (table.rows, table.columns, table.header_rows, len(table.cells)) != (49, 4, (0,), 190)
            or not item.fragments or item.kind != "table" or item.role != "target" or item.ownership != "section"
            or item.uncertain or item.related_ids or not item.caption or item.caption.marker):
        return False

    fragments = []
    head = ("Bytes ", "O/M1 ", "Description ", "Common2 " if version == "1.3" else "Reported2 ")

    for i, key in enumerate(merge.source_ids):
        part = parts.get(key)
        number = item.fragments[0].page + i

        if (not part or part.id != key or part.kind != "table" or part.ownership != "section" or part.role != "target"
                or part.uncertain or part.merge or part.related_ids or part.section_id != item.section_id
                or part.caption != item.caption or part.maps != item.maps or not isinstance(part.content, TableContent)
                or part.content.columns != 4 or part.content.header_rows != (0,) or len(part.fragments) != 2
                or part.fragments[1].raw_text != item.caption.text or part.fragments[1].rotation
                or len(part.fragments[1].char_ids) != len(item.caption.text)
                or tuple((f.page, f.role) for f in part.fragments) != ((number, "evidence"), (number, "caption"))):
            return False

        cells = part.content.cells[:4]

        if (tuple(c.text for c in cells) != head or any((c.row, c.column, c.rowspan, c.colspan) != (0, j, 1, 1)
                or c.nested_table_ids or not c.fragments for j, c in enumerate(cells))):
            return False

        if not i:
            if cells != table.cells[:4]:
                return False

            fragments.extend(part.fragments)
        else:
            fragments.extend((part.fragments[0], replace(part.fragments[1], role="evidence")))
            fragments.extend(replace(f, role="repeated_header") for c in cells for f in c.fragments)

    return (item.fragments == tuple(fragments)
            and table.cells[-30:] == tuple(replace(c, row=c.row + 39) for c in part.content.cells[4:]))


def separate_namespace_tables(left: Element, right: Element, before: LayoutPage, after: LayoutPage, version: str,
                              parts: dict[str, Element]) -> bool:
    """긴 이름공간 표의 끝과 별도의 정렬·세분도 표 사이에서만 서로 다른 표로 판정한다."""
    if (version not in ("1.1", "1.2", "1.3") or before.number + 1 != after.number or left.id == right.id
            or not left.section_id or left.section_id != right.section_id or not _namespace_history(left, parts, version)):
        return False

    last = parts[left.merge.source_ids[-1]]
    number = 123 if version == "1.3" else 114
    title = f"Figure {number}: Identify – Identify Namespace Data Structure, NVM Command Set  "
    next_title = f"Figure {number + 1}: Namespace Alignment and Granularity Attributes "

    return (_namespace_face(last, before, title) and _namespace_end(last, before, version)
            and _namespace_face(right, after, next_title) and _alignment_values(right, after))


def _namespace_space(page: LayoutPage, line: Line, key: str) -> bool:
    """제목 오른쪽의 인쇄 공백 하나를 원래 줄과 글자, 조각 및 표시 대응에서 확인한다."""
    found = [l for l in page.lines for c in l.chars if c.id == key]

    if len(found) != 1 or len(found[0].chars) != 1 or len(found[0].maps) != 1 or not line.chars:
        return False

    blank = found[0]
    char = blank.chars[0]
    f = blank.fragment
    m = blank.maps[0]
    eps = 1e-9

    return (blank.text == char.text == f.raw_text == " " and not blank.caption and blank.bold
            and blank.rotation == char.rotation == f.rotation == 0 and f.role == "content" and f.page == page.number
            and f.char_ids == (key,) and f.bbox == blank.bbox == char.bbox and char.size == blank.size
            and char.matrix[:4] == (1, 0, 0, 1) and char.font == line.chars[-1].font
            and abs(blank.size - line.size) <= .01 + eps and abs(blank.bbox[0] - 525.82) <= .01 + eps
            and abs(blank.bbox[1] - line.bbox[1]) <= .01 + eps and m.field == "text" and not m.inserted
            and (m.fragment, m.start, m.end, m.raw_start, m.raw_end) == (0, 0, 1, 0, 1))


def _reference_print(page: LayoutPage, number: int) -> tuple[TableCandidate, ...]:
    """1.3의 경계에 걸린 참조 표 두 개에서 네 인쇄 구역의 줄·원문·선과 격자를 대조한다."""
    source = {
        (157, 189): (100, 694, "b1e3b32e5e3665a0605f7afef899aeb091c3b78564614471de1a0fb6723ee59c"),
        (158, 189): (70, 427, "d02f28378e8b5450296dcb95ed156d9c0ed0b8f2224ae0972d49e178d9f95799"),
        (158, 190): (518, 697, "e7af0d3bd344777570306d9680faa9a949aa628f8883eb1561cf1b090bd65fd5"),
        (159, 190): (70, 329, "a57c81f6023976a59888ada94b58deb13844acfaf08695c40ad739150f5b4f5b"),
    }.get((page.number, number))

    if (not source or page.failed or page.margin_numbers or (page.width, page.height) != (612, 792)
            or page.printed_label != str(page.number)):
        return ()

    top, bottom, expected = source
    lines = [l for l in page.lines if top < l.bbox[3] and l.bbox[1] < bottom]
    chars = [c for l in page.lines for c in l.chars if top < c.bbox[3] and c.bbox[1] < bottom]

    ids = {c.id for c in chars}

    if (chars != [c for l in lines for c in l.chars] or len(ids) != len(chars)
            or sum(c.id in ids for l in page.lines for c in l.chars) != len(ids)
            or any(ids.intersection(x.fragment.char_ids) for x in page.excluded)
            or any(top < i.bbox[3] and i.bbox[1] < bottom for i in page.image_boxes)):
        return ()

    edges = sorted((e for e in page.edges if top < e.bbox[3] and e.bbox[1] < bottom),
                   key=lambda e: (e.bbox, e.orientation))
    grids = sorted((g for g in page.table_candidates if top < g.bbox[3] and g.bbox[1] < bottom), key=lambda g: g.bbox)
    values = [[asdict(v) for v in group] for group in (lines, edges, grids)]
    payload = json.dumps(values, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)

    return tuple(grids) if hashlib.sha256(payload.encode("utf-8")).hexdigest() == expected else ()


def reference_grids(
    page: LayoutPage, title: Line, original: TableCandidate, excluded: set[str],
) -> tuple[TableCandidate, ...]:
    """1.3의 참조 표를 넘긴 쪽에서 다섯 열로 검출한 후보를 바깥 바이트 두 열과 비트 두 열로 복원한다."""
    number = {158: 189, 159: 190}.get(page.number)

    if (not number or title not in page.lines or not title.caption or not title.bold
            or title.text != f"Figure {number}: Reference Exported Controller Configuration State "
            or _reference_print(page, number) != (original,)):
        return ()

    bottom = 427 if number == 189 else 329

    if any(c.id in excluded for l in page.lines for c in l.chars if 70 < c.bbox[3] and c.bbox[1] < bottom):
        return ()

    x, _, z, _ = original.bbox
    left = sorted(b for b in original.cells if b[0] == x)
    right = sorted(b for b in original.cells if b[0] == left[0][2])
    tail = next(b for b in original.cells if b[2] == z and b[1] == left[1][1])
    _, top, start, end = right[1]
    inner = tuple(sorted(b for b in original.cells if start <= b[0] and b[2] <= tail[0]))

    if (len(left) != len(right) or len(left) != (6 if number == 189 else 7)
            or len(inner) != (6 if number == 189 else 4)):
        return ()

    right[1] = (left[1][2], top, z, end)

    return (TableCandidate(original.bbox, tuple(left + right)), TableCandidate((start, top, tail[0], end), inner))


def _reference_cells(page: LayoutPage, number: int, outer: TableContent, inner: TableContent) -> bool:
    """두 상태 참조 표의 바이트·비트 칸마다 줄과 문자 순번을 따라 첫 칸부터 끝 칸까지의 직접 대응을 확인한다."""
    data = {
        (157, 189): (255, (6, 12, 6, 358, 6, 112, 6, 126, 6, 110, 6, 109, 6, 175, 6, 120, 3, 227, 3, 227, 3, 9,
                           6, 351, 6, 351, 6, 255, 6, 132), (5, 12, 6, 9, 2, 568)),
        (158, 189): (125, (6, 12, 0, 1, 6, 231, 6, 238, 7, 133, 8, 138), (0, 166, 2, 749, 4, 9)),
        (158, 190): (2341, (6, 12, 6, 205, 6, 445), (5, 12, 6, 9, 6, 62)),
        (159, 190): (126, (6, 12, 0, 1, 6, 236, 6, 243, 6, 9, 6, 368, 6, 367), (6, 73, 6, 55)),
    }.get((page.number, number))

    if not data:
        return False

    start, byte_lengths, bit_lengths = data
    first = byte_lengths[2] != 0
    chars = {c.id: c for line in page.lines for c in line.chars}

    for table, sizes, head in ((outer, byte_lengths, True), (inner, bit_lengths, first)):
        if (table.columns != 2 or table.rows * 2 != len(sizes) or len(table.cells) != len(sizes)
                or table.header_rows != ((0,) if head else ())):
            return False

        for i, (cell, length) in enumerate(zip(table.cells, sizes)):
            if ((cell.row, cell.column) != divmod(i, 2) or cell.rowspan != 1 or cell.colspan != 1
                    or cell.text is None or len(cell.text) != length
                    or not length and (cell.value_state != "empty" or cell.fragments or cell.maps)):
                return False

        filled = tuple(c for c in table.cells if c.text)

        if not _table_text(replace(table, cells=filled), page, spaces=(2,) if not first and head else ()):
            return False

    cells = outer.cells + inner.cells if first else outer.cells[:2] + inner.cells + outer.cells[2:]

    for cell in cells:
        for part in cell.fragments:
            boxes = [chars[key].bbox for key in part.char_ids]

            if (part.char_ids != tuple(f"p{page.number}:c{start + j}" for j in range(len(boxes)))
                    or part.bbox != (min(b[0] for b in boxes), min(b[1] for b in boxes),
                                     max(b[2] for b in boxes), max(b[3] for b in boxes))):
                return False

            start += len(boxes)

    return True


def _reference_part(page: LayoutPage, number: int, item: Element, elements: list[Element]) -> Element | None:
    """1.3의 연속된 참조 상태 표 한 쪽에서 유일한 바깥 설명 칸과 그 안의 비트 표를 확인한다."""
    grids = _reference_print(page, number)
    expected = f"Figure {number}: Reference Exported Controller Configuration State "
    titles = [l for l in page.lines if l.text == expected]

    if (not grids or len(titles) != 1 or not _title_source(item, page, titles[0]) or len(item.fragments) != 4
            or any(f.role != "evidence" or f.char_ids or f.raw_text for f in item.fragments[:3])):
        return None

    y, w = {(157, 189): (101.06, 130.46), (158, 190): (520.51, 550.03)}.get((page.number, number), (71.996, 101.54))
    frames = ((72.024, y, 540.094, w), (77.424, y, 534.694, w))

    if any(abs(a - b) > 1e-9 for f, box in zip(item.fragments[1:3], frames) for a, b in zip(f.bbox, box)):
        return None

    first = len(grids) == 2

    if not first:
        grids = reference_grids(page, titles[0], grids[0], set())

    ids = [key for c in item.content.cells for key in c.nested_table_ids]
    children = [e for e in elements if e.id in ids]

    if len(grids) != 2 or len(ids) != 1 or len(children) != 1 or ids[0] == item.id:
        return None

    child = children[0]

    for part, grid in zip((item, child), grids):
        if (part.kind != "table" or not isinstance(part.content, TableContent) or not part.fragments
                or part.fragments[0].bbox != grid.bbox or any(f.page != page.number for f in part.fragments)
                or not item.section_id or part.section_id != item.section_id or part.ownership != "section"
                or part.role != "target" or part.uncertain or part.related_ids or part.merge
                or [e for e in elements if e.id == part.id] != [part]):
            return None

    used = [key for e in elements if isinstance(e.content, TableContent) for c in e.content.cells for key in c.nested_table_ids]
    frame = child.fragments[0]

    if (child.caption or child.maps or len(child.fragments) != 1 or frame.role != "evidence"
            or frame.char_ids or frame.raw_text or used.count(child.id) != 1
            or any(child.id in e.related_ids for e in elements) or any(c.nested_table_ids for c in child.content.cells)
            or not _reference_cells(page, number, item.content, child.content)
            or item.content.cells[-1 if first else 3].nested_table_ids != (child.id,)):
        return None

    return child


def join_reference_bits(
    doc_id: str, left: Element, right: Element, elements: list[Element], before: LayoutPage, after: LayoutPage,
) -> Element | None:
    """1.3의 상태 참조 표 189와 190에서 다음 쪽으로 이어진 비트 설명과 비트 행을 구분해 안표를 연결한다."""
    number = {(157, 158): 189, (158, 159): 190}.get((before.number, after.number))

    if not number or left.section_id != right.section_id or left.id == right.id:
        return None

    head = _reference_part(before, number, left, elements)
    tail = _reference_part(after, number, right, elements)

    if not head or not tail or len({head.id, tail.id, left.id, right.id}) != 4:
        return None

    cells = list(head.content.cells)
    rest = tail.content.cells

    # 3번 비트의 마지막 조건과 결론만 다음 쪽에 있다. 190번은 첫 줄부터 새 행이다.
    if number == 189:
        a, b = cells[-1], rest[1]
        offset = len(a.text)
        maps = tuple(replace(m, start=m.start + offset, end=m.end + offset, fragment=m.fragment + len(a.fragments))
                     for m in b.maps)
        cells[-1] = replace(a, text=a.text + b.text, fragments=a.fragments + b.fragments, maps=a.maps + maps)
        rest = rest[2:]

    cells.extend(replace(c, row=3 + i // 2) for i, c in enumerate(rest))
    ids = (head.id, tail.id)
    data = {"doc_id": doc_id, "kind": "table", "source_ids": ids}
    payload = json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)
    identifier = "merged:" + hashlib.sha256(payload.encode("utf-8")).hexdigest()

    return replace(head, id=identifier, content=TableContent(5, 2, (0,), tuple(cells)),
                   fragments=head.fragments + tail.fragments, merge=Merge(ids, ("page_continuation",)))


def column_headers(item: Element, page: LayoutPage, version: str) -> tuple[int, ...] | None:
    """한 쪽에서 완결된 목록과 예약 표의 열 이름에서 뒤따르는 분류 행을 구분한다."""
    table = item.content
    samples = {
        ("1.1", 77): "1a4f5dd2e6f747c316cddb850804b16f630523f1d5ad23200a8f338c7363e5b5",
        ("1.1", 104): "2eadf620737a0339002d18ed1c1aa3bdef39d3d9fbf54bc6e903e70810aa1b0d",
        ("1.1", 113): "b74f796726b62eae6470fcf03ee3de00113274b0b9aaaf978fcef5cf663aecc2",
        ("1.1", 155): "5d7671a0dde7e3105d7041bb1e7e54acae4595552c1b340e96a805390ba0c186",
        ("1.2", 78): "a5214b3944ec7918e26ecccbf0d4483f72d45108123f336210766d39524a870f",
        ("1.2", 105): "20779ec1b098b3cda1b514e6d0dbbb7447fba0f7f660d5908f47389e892c5187",
        ("1.2", 156): "c94fe946b9faf9d032a19db4141fd281f55285baaa05be26a944ae5deffa5292",
        ("1.3", 78): "77019c280bb2c354d6199788820b5d3c5fae244dfad41b53dde6c2dc04f14e08",
        ("1.3", 80): "4f659062a7574da0bd5f0341895602e2c37ca29b77033ec70d1be0c51e3ab916",
        ("1.3", 108): "b43f75789b5d927713290531387a34da46eb1424cc42135cb36a46023cf2e475",
        ("1.3", 173): "ba2662fd8a08516d354879a0ebf1f984a932d370b653ef75bf6c3ef3bb440162",
    }
    expected = samples.get((version, page.number))

    if (not expected or page.failed or page.margin_numbers or (page.width, page.height) != (612, 792)
            or item.kind != "table" or item.ownership != "section" or not item.section_id or item.role != "target"
            or item.uncertain or item.merge or item.related_ids or not item.caption or not isinstance(table, TableContent)
            or table.columns not in (2, 9) or len(item.fragments) != 2):
        return None

    count = 2 if table.columns == 9 else 1
    bands = [c for c in table.cells if c.row == count]
    titles = [l for l in page.lines if l.caption and l.text == item.caption.text]

    if (table.header_rows != tuple(range(count + 1)) or len(bands) != 1 or bands[0].colspan != table.columns
            or bands[0].text != ("Read Command Group " if count == 2 else "Header ")
            or len(titles) != 1 or not _title_source(item, page, titles[0])):
        return None

    # 제목·실제 표와 안표의 원문 번호 및 매핑이 같은 자료에서만 분류 행을 본문으로 남긴다.
    sample = [asdict(item.caption), [asdict(f) for f in item.fragments], asdict(table)]
    raw = json.dumps(sample, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)
    ids = [k for c in table.cells for f in c.fragments for k in f.char_ids]
    keys = set(ids)
    printed = {c.id: c.text for l in page.lines for c in l.chars}
    values = "".join(f.raw_text for c in table.cells for f in c.fragments)

    if (hashlib.sha256(raw.encode("utf-8")).hexdigest() != expected or len(keys) != len(ids)
            or sum(len(l.chars) for l in page.lines) != len(printed)
            or any(k not in printed for k in ids) or "".join(printed[k] for k in ids) != values
            or any(printed_id in keys for x in page.excluded for printed_id in x.fragment.char_ids)):
        return None

    return tuple(range(count))
