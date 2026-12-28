"""NVMe Base에서 두 개의 독립 표제가 만날 때 각 열과 필드의 완결성을 대조한다."""

from __future__ import annotations

import re

from spec_parser.types import Element, LayoutPage, Line, TableContent


def _title_lines(title: str, page: LayoutPage) -> tuple[Line, ...]:
    """한 줄 표제와 오류 정보·LBA 상태 표제의 둘째 줄을 표시된 순서로 대조한다."""

    suffix = ""

    if ": Additional Hardware Error Information for " in title:
        if title.endswith("correctable and uncorrectable PCIe errors "):
            suffix = "errors "
        elif title.endswith("Controller Ready Timeout Exceeded errors "):
            suffix = "Exceeded errors "
    elif ": Example LBA Status Descriptors for Get LBA Status Command issued for LBA " in title:
        suffix = "Range Descriptor 0 in Figure " + title.partition("Range Descriptor 0 in Figure ")[2]

    parts = (title.removesuffix(suffix), suffix) if suffix else (title,)
    lines = tuple(l for l in page.lines if l.bold and l.caption and l.rotation == 0 and l.text in parts)

    if tuple(l.text for l in lines) != parts or any(not l.chars or l.fragment.raw_text != l.text for l in lines):
        return ()

    if suffix:
        first, second = lines
        lo, hi = (11.5, 11.55) if suffix.startswith("Range Descriptor ") else (13.17, 13.3)

        if (not lo + 1e-9 < second.bbox[1] - first.bbox[1] < hi - 1e-9
                or not first.bbox[0] < second.bbox[0] < second.bbox[2] < first.bbox[2]
                or abs(first.size - second.size) > .01 + 1e-9):
            return ()

    return lines


def _direct_title(item: Element, number: int, lines: tuple[Line, ...]) -> bool:
    """표제의 근거와 열 이름의 첫 문자가 원문 ID에서 연속하는지 확인한다."""

    labels = [f for f in item.fragments if f.page == number and f.role in ("caption", "evidence")
              and f.raw_text and f.rotation == 0]

    if (not lines or len(labels) != len(lines)
            or any(f.raw_text != l.text or not l.chars or f.char_ids != tuple(c.id for c in l.chars)
                   or "".join(c.text for c in l.chars) != l.text for f, l in zip(labels, lines))):
        return False

    chars = tuple(c for line in lines for c in line.chars)
    start = re.fullmatch(rf"p{number}:c([0-9]+)", chars[0].id)

    if (not start or any(c.id != f"p{number}:c{i}" or c.rotation != 0 or len(c.text) != 1
                         for i, c in enumerate(chars, int(start[1])))):
        return False

    head = item.content.cells[0]
    repeated = item.merge and labels[0].role == "evidence"
    item_parts = item.fragments if repeated else head.fragments
    role = "repeated_header" if repeated else "content"
    title_end = int(start[1]) + len(chars)

    return (head.row == head.column == 0 and head.value_state == "present" and bool(head.text)
            and all(f.role == ("evidence" if repeated else "caption") for f in labels)
            and any(f.page == number and f.rotation == 0 and f.role == role and f.char_ids
                    and f.char_ids[0] == f"p{number}:c{title_end}" and f.raw_text and head.text.startswith(f.raw_text)
                    for f in item_parts))


def _boundary_title(item: Element, page: LayoutPage) -> tuple[int, str] | None:
    """실제 표제의 글자와 그 직후부터 시작한 표의 첫 열 이름을 대조한다."""

    if (item.kind != "table" or item.role != "target" or item.ownership != "section" or item.uncertain
            or item.related_ids or not item.caption or item.caption.marker or page.failed
            or not isinstance(item.content, TableContent) or not item.content.cells or not item.content.header_rows
            or any(c.value_state == "unread" for c in item.content.cells)):
        return None

    match = re.fullmatch(r"Figure ([1-9][0-9]{0,3}): (.+) ", item.caption.text)

    if not match or re.search(r"\bcont(?:inued)?\b", match[2], re.I):
        return None

    if "Figure " in match[2] and not re.fullmatch(
        r"Example LBA Status Descriptors for Get LBA Status Command issued for LBA Range Descriptor 0 in "
        r"Figure [1-9][0-9]{0,3} \(Starting LBA set to 10, Range Length set to 1,000 \)", match[2]
    ):
        return None

    labels = _title_lines(item.caption.text, page)
    parts = [f for f in item.fragments if f.page == page.number]
    bodies = [f for f in parts if f.role == "evidence" and not f.raw_text and not f.char_ids
              and f.bbox[2] - f.bbox[0] > .45 * page.width and f.bbox[3] - f.bbox[1] > 16]

    if match[2] == "Common Completion Queue Entry Layout – Admin and All I/O Command Sets":
        if len(bodies) != 2 or not _queue_ruler(item, page):
            return None

        bodies = bodies[:1]

    if not labels or len(bodies) != 1:
        return None

    line = labels[-1]
    frame = bodies[0].bbox
    gap = frame[1] - line.bbox[3]
    close = (match[2] == "Manage Exported Port Data Structure– Command Dword 10"
             and .5 + 1e-9 < gap < .52 - 1e-9)

    example = match[2].startswith("Example LBA ") and 4.44 + 1e-9 < gap < 4.7 - 1e-9

    if (not line.chars or line.rotation != 0 or not (4.5 + 1e-9 < gap < 8.3 - 1e-9 or close or example)
            or any(not frame[0] < l.bbox[0] < l.bbox[2] < frame[2] for l in labels)
            or not (abs(line.size - 9) < .01 - 1e-9 if close else 9.8 + 1e-9 < line.size < 10.2 - 1e-9)
            or not _direct_title(item, page.number, labels)):
        return None

    return int(match[1]), " ".join(match[2].split())


def _bits_width(table: TableContent) -> int:
    """비트가 위쪽부터 0까지 빠짐없이 내려오는 표의 전체 폭을 구한다."""

    cells = table.cells
    rows = table.rows

    if (rows == 4 and len(cells) == 7 and cells[3].text and cells[3].text.startswith("Log Specific Identifier: ")
            and cells[5].text and cells[5].text.startswith("Number of Dwords (NUMDU): ")):
        note = cells[-1]

        if ((note.row, note.column, note.rowspan, note.colspan) != (3, 0, 1, 2) or not note.fragments
                or note.nested_table_ids or note.value_state != "present" or not note.text
                or not note.text.startswith("Notes: 1. If the NVM subsystem does not support multiple domains, ")
                or not note.text.endswith("with Invalid Field in Command. ")):
            return 0

        cells, rows = cells[:-1], rows - 1

    if (table.columns != 2 or rows < 2 or len(cells) != 2 * rows or table.header_rows != (0,)
            or (cells[0].text, cells[1].text) != ("Bits ", "Description ")
            or any((c.row, c.column) != divmod(i, 2) or c.colspan != 1 or c.rowspan != 1
                   or c.value_state != "present" or not c.text or not c.text.strip() or not c.fragments
                   or not c.column and c.nested_table_ids for i, c in enumerate(cells))):
        return 0

    positions = tuple(c.text.strip() for c in cells[2::2])

    if positions == ("15:(16-RGIF)", "(15-RGIF):00"):
        return 16 if (cells[3].text.startswith("Reclaim Group Identifier (RGID): ")
                      and cells[5].text.startswith("Placement Handle (PHNDL): ")) else 0

    width = 0
    limit = 0

    for position in positions:
        pair = re.fullmatch(r"([0-9]{1,3})(?::([0-9]{1,3}))?", position)

        if not pair:
            return 0

        upper, lower = int(pair[1]), int(pair[2] or pair[1])

        if not width:
            width = limit = upper + 1

        if upper + 1 != limit or lower > upper:
            return 0

        limit = lower

    return width if not limit and width in (16, 32, 64, 128) else 0


def _word_field(title: str, content: TableContent) -> tuple[str, str, int] | None:
    """한 명령의 포인터 이름 또는 시작 명령어 번호와 비트 폭을 확인한다."""

    width = _bits_width(content)

    if not width or len(content.cells) % 2 and title != "Get Log Page – Command Dword 11":
        return None

    label = content.cells[3].text

    if title.startswith("Completion Queue Entry: DW "):
        key = title.removeprefix("Completion Queue Entry: DW ")

        if width == 32 and (key == "2" and label.startswith("SQ Identifier (SQID): ")
                            or key == "3" and label.startswith(("Status (STATUS): ", "Status : "))):
            return "Completion Queue Entry", "completion", int(key)

        return None

    command, sep, part = title.partition("– ")

    if not sep or not command.rstrip():
        return None

    pointers = {"Metadata Pointer": (64, "Metadata Pointer (MPTR): "), "Data Pointer": (128, "Data Pointer (DPTR): "),
                "PRP Entry 1": (64, "PRP Entry 1 (PRP1): "), "PRP Entry 2": (64, "PRP Entry 2 (PRP2): ")}

    if part in pointers:
        size, name = pointers[part]

        return (command.rstrip(), part, 0) if width == size and content.rows == 2 and label.startswith(name) else None

    if width == 32 and re.fullmatch(r"Completion Queue Entry Dword [01]", part):
        return command.rstrip(), "completion", int(part[-1])

    if width == 64 and part == "Command Dword 10 and Command Dword 11" and command.rstrip() == "Get LBA Status":
        return command.rstrip(), "command", 10

    if width == 32 and re.fullmatch(r"Command Dword 1[0-5]", part):
        return command.rstrip(), "command", int(part[-2:])

    return None


def _separate_words(left: str, right: str, a: TableContent, b: TableContent) -> bool:
    """같은 명령에서 역할이나 번호가 다른 두 개의 완전한 필드를 구분한다."""

    if (left == "Placement Identifier Format without Reclaim Group Identifier"
            and right == "Placement Identifier Format with a non-zero RGIF"):
        return (_bits_width(a) == _bits_width(b) == 16 and a.rows == 2 and b.rows == 3
                and a.cells[3].text.startswith("Placement Handle (PHNDL): ") and b.cells[2].text == "15:(16-RGIF) ")

    first, second = _word_field(left, a), _word_field(right, b)

    if not first or not second or tuple(c.text for c in a.cells) == tuple(c.text for c in b.cells):
        return False

    command, role, start = first
    target, field, end = second

    if target == "Manage Exported Port Data Structure" and role == "Data Pointer":
        target = "Manage Exported Port"

    if command != target:
        return False

    if role == field:
        if role == "completion":
            return (command, start, end) in (("Completion Queue Entry", 2, 3), ("Asynchronous Event Request", 0, 1))

        # 두 명령어를 함께 정의했으면 같은 범위의 둘째 번호를 새 필드로 보지 않는다.
        return role == "command" and end >= start + _bits_width(a) // 32

    if role == "command":
        return field == "completion" and command == "Allocate Resources" and (start, end) == (12, 0)

    return (role in ("Data Pointer", "PRP Entry 1") and field == "command" and end == 10
            or (role, field) in (("Metadata Pointer", "Data Pointer"), ("PRP Entry 1", "PRP Entry 2")))


def _column_unit(table: TableContent) -> str:
    """두 열의 단위와 세부 형식 및 명령 응답·속성·오프셋의 실제 열 구성을 대조한다."""

    cells = [c for c in table.cells if c.row == 0]
    names = tuple(" ".join((c.text or "").split()) for c in cells)
    width = table.columns

    if (table.header_rows not in ((0,), (0, 1)) or table.rows < 2 or not names
            or any(c.value_state != "present" or not c.fragments or c.column != i or c.rowspan != 1
                   or c.nested_table_ids for i, c in enumerate(cells))):
        return ""

    if names == ("Status Code", "Definition of Dword 0"):
        return "Status" if width in (2, 5) and (cells[0].colspan, cells[1].colspan) == (1, width - 1) else ""

    if len(cells) != width or any(c.colspan != 1 for c in cells):
        return ""

    if names in (("Value", "Definition"), ("Value", "Description"), ("Bytes", "Value"), ("Bytes", "Description"),
                 ("Bits", "Description"), ("Bytes", "O/M1", "Description"), ("Bytes", "O/M", "Description")):
        return names[0]

    if names == ("Start (Offset in Buffer)1, 2", "End (Offset in Buffer)1, 2", "Description 2"):
        return "Start"

    if (names[:3] == ("Offset (OFST)", "Size (in bytes)", "I/O Controller1") and width == 6
            and names[3] in ("Administrative Controller1", "Admin. Controller1")
            and names[4:] == ("Discovery Controller1", "Name")):
        return "Offset"

    return ""


def _boundary_row(table: TableContent, page: int, last: bool) -> tuple[str, ...]:
    """앞 표의 끝 행이나 다음 표의 첫 실질 행을 그 물리 쪽의 직접 문자와 대조한다."""

    unit = _column_unit(table)

    if not unit:
        return ()

    number = table.rows - 1 if last else 1
    row = [c for c in table.cells if c.row == number]

    if (not last and len(row) == 1 and row[0].colspan == table.columns and row[0].rowspan == 1
            and row[0].text in ("Header ", "Boot Partition Header ") and row[0].fragments
            and all(f.page == page for f in row[0].fragments)):
        row = [c for c in table.cells if c.row == 2]

    start = 0

    for cell in row:
        body = [f for f in cell.fragments if f.role == "content"]
        marks = [f for f in cell.fragments if f.role != "content"]

        if (cell.column != start or cell.rowspan != 1 or cell.colspan < 1 or cell.value_state != "present"
                or not cell.text or not body or any(f.page != page for f in cell.fragments)
                or any(f.rotation != 0 or not f.char_ids or not f.raw_text for f in body)
                or any(f.role != "evidence" or f.rotation is not None or f.char_ids or f.raw_text
                       or not .45 + 1e-9 < f.bbox[3] - f.bbox[1] < .75 - 1e-9 for f in marks)):
            return ()

        if marks and (cell.column == 0 or not 2 <= len(marks) <= 6
                      or not re.search(r"(Figure [1-9][0-9]{0,3})\1", "".join(f.raw_text for f in body))):
            return ()

        start += cell.colspan

    if start != table.columns or row[0].nested_table_ids:
        return ()

    texts = tuple(" ".join(c.text.split()) for c in row)

    if len(texts) == 1:
        return (unit, "Notes", texts[0]) if last and texts[0].startswith("Notes: 1. ") else ()

    if unit == "Status":
        return (unit, texts[0], "Dword 0") if (not last and len(texts) == 2 and row[1].text == " "
                                               and len(row[1].nested_table_ids) == 1) else ()

    if not all(texts) or len(row) != table.columns or unit == "Bytes" and len(row) == 3 and texts[1] != "M":
        return ()

    return unit, texts[0], texts[-1]


def _value_ends(left: str, right: str, tail: tuple[str, ...], head: tuple[str, ...]) -> bool:
    """값 목록이 FFh까지 끝난 뒤 다른 사건이나 상태의 정의가 처음부터 시작하는지 확인한다."""

    if not tail[1].endswith(" to FFh"):
        return False

    if (left == "NVM Subsystem Hardware Error Event Codes"
            and right == "Additional Hardware Error Information for Unexpected Power Loss Errors"):
        return (tail[1:] == ("0Ch to FFh", "Reserved") and head[:2] == ("Bytes", "15:0")
                and head[2].startswith("Unexpected Power Loss (UPL): "))

    if head[0] != "Value":
        return False

    if left == "Status Code – Generic Command Status Values":
        return (right == left + ", NVM Command Set" and tail[1:] == ("C0h to FFh", "Vendor Specific")
                and head[1] == "80h" and head[2].startswith("LBA Out of Range: "))

    prefix = "Asynchronous Event Information – "

    if head[1] != "00h" or not left.startswith(prefix) or not right.startswith(prefix):
        return False

    cases = {
        ("Error Status", "SMART / Health Status"): ("06h", "NVM subsystem Reliability: "),
        ("SMART / Health Status", "Notice"):
            ("03h", ("Namespace Attribute Changed: ", "Attached Namespace Attribute Changed: ")),
        ("Notice", "NVM Command Set Specific Status"): ("F0h", "Reservation Log Page Available: "),
        ("I/O Command Specific Status", "Immediate"): ("03h", "NVM Subsystem Normal Shutdown: "),
        ("Immediate", "One Shot"): ("02h", "Controller Data Queue Tail Pointer: "),
    }
    pair = cases.get((left.removeprefix(prefix), right.removeprefix(prefix)))
    last = "Refer to the NVMe over Fabrics specification" if left.endswith("Notice") else "Reserved"

    return bool(pair and tail[1:] == (pair[0] + " to FFh", last) and head[2].startswith(pair[1]))


def _parameter_ends(left: str, right: str, tail: tuple[str, ...], head: tuple[str, ...]) -> bool:
    """비트로 끝나는 명령과 그 명령이 가리키는 로그·구조·값 목록을 구별한다."""

    if right == "Asynchronous Event Information – Error Status":
        return (left == "Asynchronous Event Request – Completion Queue Entry Dword 1" and tail[1] == "31:00"
                and tail[2].startswith("Event Specific Parameter (EVNTSP): ") and head[:2] == ("Value", "00h")
                and head[2].startswith("Write to Invalid Doorbell Register: "))

    if head[0] != "Bytes":
        return False

    if left == "Command Dword 10 – Log Specific Field":
        if right == "Get Log Page – Asymmetric Namespace Access Log":
            left = "Asymmetric Namespace Access Log Specific Parameter Field"
            right = "Asymmetric Namespace Access Log Page"
        elif right == "Get Log Page – Boot Partition Log (Log Identifier 15h)":
            left, right = "Boot Partition Log Specific Parameter Field", "Boot Partition Log Page"

    cases = {
        ("Asymmetric Namespace Access Log Specific Parameter Field", "Asymmetric Namespace Access Log Page"):
            ("08", "Return Groups Only (RGO): ", "07:00", "Change Count: "),
        ("Boot Partition Log Specific Parameter Field", "Boot Partition Log Page"):
            ("08", "Boot Partition Identifier", "00", ("Log Identifier: ", "Log Page Identifier (LID): ")),
        ("Host Discovery Log Specific Parameter Field", "Host Extended Discovery Log Page Entry"):
            ("08", "All Host Entries (ALLHOSTE): ", "00", "Transport Type (TRTYPE): "),
        ("Endurance Group Identifier - Log Specific Identifier", "Endurance Group Information Log Page"):
            ("15:00", "Endurance Group Identifier (ENDGID): ", "00", "Endurance Group Critical Warning (EGCW): "),
        ("Management Operation Specific Extended – List Exported Controllers Operation",
         "Exported Controller List Data Structure"):
            ("15:00", "Exported Controller Identifier (ECNTLID): ", "1:0", "Number of Exported Controllers (N): "),
        ("Management Operation Specific: Create operation", "Create Data Structure"):
            ("08", "Generate Exported Port ID (GEPID): ", "255:00",
             "Exported NVM Subsystem NVMe Qualified Name (SUBNQN): "),
    }
    match = cases.get((left, right))

    if match:
        return (tail[1] == match[0] and tail[2].startswith(match[1])
                and head[1] == match[2] and head[2].startswith(match[3]))

    return _command_ends(left, right, tail, head)


def _command_ends(left: str, right: str, tail: tuple[str, ...], head: tuple[str, ...]) -> bool:
    """한 명령 안에서 마지막 비트와 다음 데이터의 첫 바이트를 대조한다."""

    if left == "Host Identifier – Command Dword 11":
        return (right == "Host Identifier – Data Structure Entry" and tail[1] == "00"
                and tail[2].startswith("Enable Extended Host Identifier (EXHID): ") and head[1] == "15:00"
                and head[2].startswith("Host Identifier (HOSTID): "))

    if left == "Discovery Information Management – Command Dword 10":
        return (right == "Discovery Information Management – Data" and tail[1] == head[1] == "03:00"
                and tail[2].startswith("Task (TAS): ") and head[2].startswith("Total Data Length (TDL): "))

    for action, code, key in (("Register", "RREGA", "07:00"), ("Release", "RRELA", "7:0")):
        command = "Reservation " + action

        if left == command + " – Command Dword 10" and right == command + " Data Structure":
            return (tail[1] == "02:00" and tail[2].startswith(f"{command} Action ({code}): ") and head[1] == key
                    and head[2].startswith("Current Reservation Key (CRKEY): "))

    return False


def _detail_start(left: str, right: str, tail: tuple[str, ...], head: tuple[str, ...]) -> bool:
    """명령과 로그의 마지막 바이트 뒤에서 독립 비트 또는 응답 정의를 확인한다."""

    if head[0] == "Status":
        return (left == "Connect Response" and right == "Connect Response – Dword 0 Value Based on Status Code"
                and tail[1] == "15:14" and tail[2].startswith(("Status (STS): ", "Status Info (STS): "))
                and head[1:] == ("Successful Completion", "Dword 0"))

    if head[0] != "Bits":
        return False

    if left == "Supported Log Pages Log Page":
        return (right == "LID Supported and Effects Data Structure" and tail[1] == "1023:1020"
                and tail[2].startswith("Log Page Identifier Supported 255: ") and head[1] == "31:16"
                and head[2].startswith("LID Specific Parameter (LIDSP): "))

    if left == "Fabrics Command – Submission Queue Entry Format":
        return (right == "Fabrics Command – Command Dword 0" and tail[1] == "63:40"
                and tail[2].startswith("Fabrics Command Type Specific (FCTS): ") and head[1] == "31:16"
                and head[2].startswith("Command Identifier (CID): "))

    return (left == "Autonomous Power State Transition Data Structure" and right == left + " Entry"
            and tail[1] == "255:248" and tail[2].startswith("Power State 31 (PS31): ")
            and head[1:] == ("63:32", "Reserved"))


def _entry_start(left: str, right: str, tail: tuple[str, ...], head: tuple[str, ...]) -> bool:
    """목록이나 로그 뒤에 새로 번호를 매긴 항목·기술자와 오류 정보의 첫 바이트를 확인한다."""

    if left == "Power-on or Reset Event (Event Type 04h)":
        return (right == "Controller Reset Information descriptor" and tail[1] in ("EL-VSIL-1:8", "EL-VSIL-1:08")
                and tail[2].startswith("Reset Information List: ") and head[1] == "01:00"
                and head[2].startswith("Controller ID: "))

    if left == "Additional Hardware Error Information for correctable and uncorrectable PCIe errors":
        return (right == "Additional Hardware Error Information for Controller Ready Timeout Exceeded errors"
                and tail[1] == "79:64" and head[1] == "0"
                and (tail[2].startswith("PCIe AER TLP Prefix Log Register: ")
                     and head[2].startswith("Controller State: ")
                     or tail[2].startswith("PCIe AER TLP Prefix Log Register (PCIEATPLR): ")
                     and head[2].startswith("Controller State (CST): ")))

    cases = {
        ("Exported Ports List Data Structure", "Exported Port Descriptor"):
            ("(N * 40) + 7: ((N-1) * 40) + 8", "Exported Port Descriptor N: ", "01:00", "Exported Port ID (EPID): "),
        ("Ports List Data Structure", "Underlying Fabrics Transport Entry Data Structure"):
            ("576*NUMENT+15: 576*(NUMENT-1)+16", "Fabrics Transport Entry NUMENT: The last Underlying Fabrics ",
             "255:00", "Transport Address (TRADDR): "),
        ("Secondary Controller List", "Secondary Controller Entry"):
            ("(N*32+63): (N*32+32)", "SC Entry N: ", "01:00", "Secondary Controller Identifier (SCID): "),
        ("Reservation Status Extended Data Structure", "Registered Controller Data Structure"):
            ("64*(n+1)+63: 64*(n+1)", "Registered Controller Extended Data Structure n",
             "01:00", "Controller ID (CNTLID): "),
        ("Reservation Status Data Structure", "Reservation Status Extended Data Structure"):
            ("24*n+47: 24*(n+1)", "Registrant Data Structure n", "23:00", "Refer to Figure "),
        ("Device Self-test Log Page", "Self-test Result Data Structure"):
            ("563:536", "Result Data Structure 20 (RDS20): ", "00", "Device Self-test Status (DSTS): "),
        ("Power Measurement Log Page", "Power Histogram Descriptor"):
            ("(NPHD*PHDS)+63+VSS: (NPHD*PHDS)+64", "Vendor Specific (VS): ",
             "3:0", "Power Histogram Bin Count (PHBC): "),
        ("Keyed SGL Data Block descriptor", "Transport SGL Data Block descriptor"):
            ("15", "SGL Identifier: ", "07:00", "Reserved"),
        ("Connect Command – Submission Queue Entry", "Connect Command – Data"):
            ("63:54", "Reserved", "15:00", "Host Identifier (HOSTID): "),
    }
    match = cases.get((left, right))

    return bool(match and tail[1] == match[0] and tail[2].startswith(match[1])
                and head[1] == match[2] and head[2].startswith(match[3]))


def _discovery_start(left: str, right: str, tail: tuple[str, ...], head: tuple[str, ...]) -> bool:
    """일반·확장 검색의 한 항목과 전체 로그 및 적용 조건을 담은 자료를 구분한다."""

    if left == "Discovery Log Page Entry Data Structure":
        return (right == "Extended Discovery Log Page Entry" and tail[1] == "1023:768"
                and tail[2].startswith("Transport Specific Address Subtype (TSAS): ") and head[1] == "00"
                and head[2].startswith("Transport Type (TRTYPE): "))

    if left == "Extended Discovery Log Page Entry":
        return (right == "Discovery Log Page" and tail[1] == "TEL - 1: TEL - (EXATLEN + 4)"
                and tail[2].startswith("Extended Attribute N: ") and head[1] == "07:00"
                and head[2].startswith("Generation Counter (GENCTR): "))

    if tail[1] != "Notes" or not tail[2].startswith("Notes: 1. O/M definition: "):
        return False

    if left == "Discovery Information Management – Data":
        return (right == "Extended Discovery Information Entry" and head[1] == "00"
                and head[2].startswith("Transport Type (TRTYPE): "))

    return (left == "Extended Discovery Information Entry" and right == "Extended Attribute" and head[1] == "01:00"
            and head[2].startswith("Extended Attribute Type (EXATTYPE): "))


def _distinct_fields(left: str, right: str, tail: tuple[str, ...], head: tuple[str, ...]) -> bool:
    """서로 다른 표제의 말단과 시작이 각 단위에 맞는 완전한 필드인지 판별한다."""

    if tail[0] == "Value":
        return _value_ends(left, right, tail, head)

    if tail[0] == "Bits":
        return _parameter_ends(left, right, tail, head)

    if tail[0] == "Bytes":
        if head[0] != "Bytes":
            return _detail_start(left, right, tail, head)

        return _entry_start(left, right, tail, head) or _discovery_start(left, right, tail, head)

    if tail[0] == "Offset":
        return (left == "Property Definition" and right == "Memory-Based Property Definition" and tail[1] == "Notes"
                and tail[2].startswith("Notes: 1. O/M/R definition: ") and head[:2] == ("Offset", "1000h")
                and head[2].startswith("Transport Specific ("))

    return (tail[:2] == ("Start", "Notes") and left == "Doorbell Buffer Config – Shadow Doorbell and EventIdx"
            and right == "Doorbell Buffer Config – PRP Entry 1" and head[:2] == ("Bits", "63:00")
            and tail[2].startswith("Notes: 1. The offsets in Start and End ")
            and head[2].startswith("PRP Entry 1 (PRP1): "))


def separate_titles(left: Element, right: Element, before: LayoutPage, after: LayoutPage) -> bool:
    """인접한 두 쪽에서 각각 새 표제와 독립된 필드가 확인된 표를 구별한다."""

    if (before.number + 1 != after.number or not left.section_id or left.section_id != right.section_id
            or right.merge or left.id == right.id):
        return False

    first, last = _boundary_title(left, before), _boundary_title(right, after)

    if not first or not last or first[0] + 1 != last[0] or first[1] == last[1]:
        return False

    a, b = left.content, right.content

    if first[1] == "Common Completion Queue Entry Layout – Admin and All I/O Command Sets":
        return (last[1] == "Completion Queue Entry: DW 2" and b.rows == 3 and _bits_width(b) == 32
                and b.cells[2].text == "31:16 " and b.cells[3].text.startswith("SQ Identifier (SQID): ")
                and b.cells[4].text == "15:00 " and b.cells[5].text.startswith("SQ Head Pointer (SQHD): ")
                and _queue_body(right, after, 0))

    if first[1] == "Example LBA Range Identifiers returned by LBA Status Information Log Page":
        target = ("Example LBA Status Descriptors for Get LBA Status Command issued for LBA Range Descriptor 0 "
                  f"in Figure {first[0]} (Starting LBA set to 10, Range Length set to 1,000 )")

        return (last[1] == target and not left.merge and _range_fields(a, before.number, False)
                and _range_fields(b, after.number, True))

    if (a.cells[0].text, b.cells[0].text) == ("Bits ", "Bits "):
        return not left.merge and _separate_words(first[1], last[1], a, b)

    tail = _boundary_row(a, before.number, True)
    head = _boundary_row(b, after.number, False)

    return bool(tail and head and _distinct_fields(first[1], last[1], tail, head))


def _queue_body(item: Element, page: LayoutPage, offset: int) -> bool:
    """완료 큐의 네 행 또는 두 비트 범위에서 원문이 실제 행과 열 안에 들어가는지 확인한다."""

    parts = [f.bbox for f in item.fragments if f.page == page.number and f.role == "evidence"]
    cells = item.content.cells[offset:]
    areas = [t for t in page.table_candidates if t.bbox in parts and len(t.cells) == len(cells)]

    if len(areas) != 1 or any(a is None for a in areas[0].cells):
        return False

    boxes = sorted(areas[0].cells, key=lambda b: (b[1], b[0]))

    for cell, (x, y, z, w) in zip(cells, boxes):
        if not cell.fragments or cell.nested_table_ids or any(
            f.page != page.number or f.role != "content" or f.rotation != 0 or not f.char_ids
            or not x < f.bbox[0] < f.bbox[2] < z or not y < f.bbox[1] < f.bbox[3] < w
            for f in cell.fragments
        ):
            return False

    return True


def _queue_ruler(item: Element, page: LayoutPage) -> bool:
    """완료 큐 배치도의 눈금과 네 행의 명령어·필드 이름 및 열 위치를 대조한다."""

    grid = item.content
    parts = [f for f in item.fragments if f.page == page.number and f.role == "evidence"]
    fields = (" ", "31 ", "23 ", "15 ", "7 0 ", "DW0 ", "Command Specific ", "DW1 ", "Command Specific ",
              "DW2 ", "SQ Identifier ", "SQ Head Pointer ", "DW3 ", "Status Field ", "P ", "Command Identifier ")
    spans = ((1, 1, 2, 1, 1), (1, 5), (1, 5), (1, 3, 2), (1, 2, 1, 2))
    layout = [(i, sum(row[:j]), width) for i, row in enumerate(spans) for j, width in enumerate(row)]

    if (item.merge or grid.rows != 5 or grid.columns != 6 or grid.header_rows != (0,) or len(parts) != 7
            or any(f.raw_text or f.char_ids or f.rotation is not None for f in parts)
            or [(c.row, c.column, c.colspan) for c in grid.cells] != layout):
        return False

    x, y, z, w = parts[0].bbox
    split = parts[1].bbox[1]
    axes = [x] + [(f.bbox[0] + f.bbox[2]) / 2 for f in parts[2:]]

    if (parts[1].bbox != (x, split, z, w) or not 10.7 + 1e-9 < split - y < 10.9 - 1e-9
            or abs(axes[-1] - z) > 1e-9 or any(abs(b - y) > 1e-9 or not .3 + 1e-9 < split - d < .4 - 1e-9
                                               or not .7 + 1e-9 < h - a < .74 - 1e-9 for f in parts[2:]
                                               for a, b, h, d in (f.bbox,))):
        return False

    for i, (cell, text) in enumerate(zip(grid.cells, fields)):
        if (cell.rowspan != 1 or cell.nested_table_ids or cell.value_state != "present" or len(cell.fragments) != 1
                or cell.text != text and not (i == 13 and cell.text == "Status ")):
            return False

        f = cell.fragments[0]
        a, b, h, d = f.bbox

        if (f.page != page.number or f.rotation != 0 or f.role != "content" or f.raw_text != cell.text
                or not f.char_ids or i < 5 and not (axes[i] < a < h < axes[i + 1] and y < b < d < split)):
            return False

    return _queue_body(item, page, 5)


def _range_fields(table: TableContent, page: int, status: bool) -> bool:
    """두 가지 LBA 예시에서 다시 시작하는 바이트와 기술자별 값 표의 소속을 확인한다."""

    cells = table.cells
    names = ("Bytes ", "Description ", "Value ")
    rows = 7 if status else 6

    if (table.columns != 3 or table.rows != rows or len(cells) != 3 * rows or table.header_rows != (0,)
            or any((c.row, c.column) != divmod(i, 3) or c.rowspan != 1 or c.colspan != 1
                   or c.value_state != "present" or not c.text or not c.fragments
                   or any(f.page != page or f.rotation != 0 or f.role != "content" or not f.char_ids
                          for f in c.fragments)
                   or len(c.nested_table_ids) != int(c.row >= 4 and c.column == 2) for i, c in enumerate(cells))):
        return False

    if status:
        start = ("03:00 ", "Number of LBA Status Descriptors ", "3 ", "04 ", "Completion Condition ", "2 ", "07:05 ")
        intervals = ("23:08 ", "39:24 ", "55:40 ")
    else:
        start = ("03:00 ", "Namespace Element Identifier ", "1 ", "07:04 ", "Number of LBA Range Descriptors ",
                 "2 ", "15:08 ")
        intervals = ("31:16 ", "47:32 ")

    return (tuple(c.text for c in cells[:12]) == names + start + ("Reserved ", " ")
            and tuple(c.text for c in cells[12::3]) == intervals
            and all(c.text.startswith(f"LBA Range Descriptor {i}: ") for i, c in enumerate(cells[13::3]))
            and all(c.text == " " for c in cells[14::3])
            and len({c.nested_table_ids[0] for c in cells[14::3]}) == len(intervals))
