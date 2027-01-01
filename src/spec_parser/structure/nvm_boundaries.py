"""NVM 명령 집합에서 쪽 경계에 놓인 두 표의 인쇄 근거와 필드 정의를 대조한다."""

from __future__ import annotations

import re

from spec_parser.types import Element, LayoutPage, Line, TableContent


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


def _table_text(table: TableContent, page: LayoutPage) -> bool:
    """모든 칸에 인쇄된 글자를 조각과 표시, 일대일 원문 매핑까지 따라가며 대조한다."""
    source = {c.id: c for line in page.lines for c in line.chars}
    seen = set()

    for cell in table.cells:
        if (not cell.text or not cell.text.strip() or cell.value_state != "present" or not cell.fragments
                or len(cell.text) != len(cell.maps)):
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
    if (not item.caption or item.caption.marker or not line.bold or not line.caption or not line.chars or line.rotation
            or not isinstance(item.content, TableContent) or not item.content.cells):
        return False

    name = item.caption.text
    ids = [i for i, f in enumerate(item.fragments) if f.role == "caption"]
    heads = item.content.cells[0].fragments
    start = re.fullmatch(rf"p{page.number}:c([0-9]{{1,15}})", line.chars[0].id)

    if (not start or len(ids) != 1 or len(heads) != 1 or line.text != name or len(name) != len(line.chars)
            or any(c.rotation or c.text != t for c, t in zip(line.chars, name))):
        return False

    label = item.fragments[ids[0]]
    head = heads[0]
    keys = tuple(c.id for c in line.chars)

    if (any(f.page != page.number or f.rotation or f.bbox != line.bbox or f.raw_text != name or f.char_ids != keys
            for f in (line.fragment, label)) or not head.raw_text or head.page != page.number
            or head.raw_text != item.content.cells[0].text or head.role != "content" or head.rotation
            or keys + head.char_ids != tuple(f"p{page.number}:c{int(start[1]) + i}"
                                               for i in range(len(name) + len(head.raw_text)))):
        return False

    for maps, field, index in ((line.maps, "text", 0), (item.maps, "caption.text", ids[0])):
        if (len(maps) != len(name) or any(m.field != field or m.inserted or m.fragment != index
                or (m.start, m.end, m.raw_start, m.raw_end) != (i, i + 1, i, i + 1) for i, m in enumerate(maps))):
            return False

    return True
