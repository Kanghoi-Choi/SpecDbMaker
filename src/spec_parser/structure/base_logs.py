"""NVMe Base 로그에서 두 쪽에 걸친 비트 표와 값 표의 실제 열과 직접 원문을 대조한다."""

from __future__ import annotations

from spec_parser.structure.base_tables import framed_chars, framed_tables, framed_values, inset_grids
from spec_parser.types import Element, LayoutPage, TableCandidate, TableContent


def _log_layout(
    left: tuple[TableCandidate, ...], right: tuple[TableCandidate, ...],
    first: tuple[TableCandidate, ...], last: tuple[TableCandidate, ...],
) -> bool:
    """쪽 끝의 분리 후보와 다음 쪽 첫 혼합 후보에서 두 열과 설명 칸의 실제 접점을 대조한다."""

    counts = tuple(tuple(len(t.cells) for t in part) for part in (first, last))

    if (counts not in (((4, 4), (22, 8)), ((8, 10, 12), (28, 2)), ((8, 10, 10), (28, 4)),
                       ((4, 6), (6, 6)), ((4, 8), (6, 4)))
            or tuple(len(t.cells) for t in left[-len(first):]) != counts[0]
            or len(right[0].cells) != sum(counts[1]) + 1
            or any(t.bbox[3] >= first[0].bbox[1] for t in left[:-len(first)])
            or any(t.bbox[1] <= last[0].bbox[3] for t in right[1:])):
        return False

    for group, actual in ((left[-len(first):], first), (right[:1], last)):
        if (any(abs(x - y) > .37 for a, b in zip(group, actual) for x, y in zip(a.bbox, b.bbox))
                or any(len({c[0] for c in t.cells}) != 2 for t in actual)):
            return False

        for i, t in enumerate(actual[1:]):
            x, y, z, w = actual[0].cells[3 + 4 * i]
            a, b, c, d = t.bbox

            if not x < a < c < z or not y < b < d < w:
                return False

    for a, b in ((first[0], last[0]), (first[-1], last[-1])):
        if any(abs(x - y) > .025 for i in (0, 1) for x, y in zip(a.cells[i][::2], b.cells[i][::2])):
            return False

    return True


def _reclaim_values(
    title: str, desc: str, head: tuple[str, ...], rest: tuple[str, ...], tail: tuple[str, ...],
) -> bool:
    """Reclaim Unit Handle의 유형 표와 속성 표에서 2h의 시작과 설명 연장을 구분한다."""

    if (len(head) not in (6, 8) or head[:3] != ("Value ", "Definition ", "0h ")
            or head[4] != "1h " or len(tail) != 2):
        return False

    if title.endswith(": Reclaim Unit Handle Descriptor "):
        return (len(head) == 6 and desc.startswith("Reclaim Unit Handle Type (RUHT): ")
                and head[3] == "Reserved " and head[5].startswith("Initially Isolated: ")
                and rest[::2] == ("2h ", "3h to BFh ", "C0h to FFh ") and rest[1].startswith("Persistently Isolated: ")
                and rest[3::2] == ("Reserved ", "Vendor Specific ") and tail == ("03:01 ", "Reserved "))

    return (title.endswith(": Reclaim Unit Handle Usage Descriptor ") and len(head) == 8
            and desc.startswith("Reclaim Unit Handle Attributes (RUHA): ") and head[5].startswith("Host Specified: ")
            and head[6] == "2h " and head[7].endswith("Namespace Management command requesting ")
            and rest[::2] == ("", "3h to FFh ") and rest[1].startswith("the controller to select the one and only ")
            and rest[3] == "Reserved " and tail == ("07:01 ", "Reserved "))


def _latency_rows(
    body: tuple[str, ...], values: tuple[str, ...], head: tuple[str, ...], rest: tuple[str, ...], tail: tuple[str, ...],
) -> bool:
    """첫 바이트의 값 표와 03:02의 오름차순 비트 및 뒤쪽 분류 행을 구분한다."""

    if (len(body) != 8 or body[4:7] != ("01 ", "Reserved ", "03:02 ")
            or not body[3].startswith("Status: This field indicates the status of the specified NVM Set. ")
            or not body[3].endswith("  " + "".join(values) + " ")
            or values[::2] != ("Value ", "000b ", "001b ", "010b ", "011b to 111b ") or values[1] != "Definition "
            or not body[7].startswith("Event Type: ") or not body[7].endswith("  " + "".join(head))):
        return False

    bits = head + rest

    return (bits[::2] == ("Bit ", "00 ", "01 ", "02 ", "03 to 13 ", "14 ", "15 ") and bits[1] == "Description "
            and bits[-3].endswith("typical or maximum value exceeded ")
            and bits[-1].endswith("Deterministic Excursion ")
            and tail[:3] == ("31:04 ", "Reserved ", "Typical, Maximum, and Minimum Values ")
            and tail[3:15:2] == ("39:32 ", "47:40 ", "55:48 ", "63:56 ", "71:64 ", "127:72 ")
            and tail[15] == "Reliable Estimates " and tail[16::2] == ("135:128 ", "143:136 ", "151:144 ", "511:152 "))


def _log_rows(
    title: str, first: tuple[tuple[str, ...], ...], last: tuple[tuple[str, ...], ...],
) -> bool:
    """반복 머리와 직접 공백 및 쪽을 넘긴 안표의 마지막·첫 행을 원문 순서로 대조한다."""

    body, head = first[0], first[-1]
    following, rest = last

    if (body[:3] != ("Bytes ", "Description ", "00 ") or following[:3] != ("Bytes ", "Description ", "")
            or not body[-1].endswith("".join(head)) or following[3] != "".join(rest) + " "
            or any(not s.strip() for part in first for s in part)
            or any(not s.strip() for s in following[3:] + rest[1:])):
        return False

    tail = following[4:]

    if len(first) == 3:
        return (title.endswith(": Get Log Page – Predictable Latency Per NVM Set Log ")
                and _latency_rows(body, first[1], head, rest, tail))

    if title.endswith(": Get Log Page – Endurance Group Log (Log Identifier 09h) "):
        return (body[3].startswith("Critical Warning: ") and body[3].endswith("  " + "".join(head))
                and head == ("Bits ", "Definition ", "7:4 ", "Reserved ") and rest[::2] == ("3 ", "2 ", "1 ", "0 ")
                and rest[1].startswith("If set to ‘1’, then all namespaces in the Endurance Group ")
                and tail[::2] == ("02:01 ", "03 ", "04 ", "05 ", "31:06 ", "47:32 ", "63:48 ", "79:64 ", "95:80 ")
                and tail[-1].startswith("Media Units Written: "))

    return _reclaim_values(title, body[3], head, rest, tail)


def log_grids(
    left: LayoutPage, right: LayoutPage, excluded: set[str],
) -> tuple[tuple[TableCandidate, ...], ...]:
    """같은 표제와 이어진 바이트·비트 또는 값이 일치하는 양쪽 인쇄 격자를 구한다."""

    a, b = left.table_candidates, right.table_candidates

    if (not a or not b or left.failed or right.failed or left.number + 1 != right.number
            or left.width != right.width or left.height != right.height or len(b[0].cells) not in (11, 13, 24, 31, 33)):
        return ()

    titles = [[l for l in p.lines if l.caption] for p in (left, right)]

    if not all(titles) or titles[0][-1].text != titles[1][0].text:
        return ()

    title = titles[0][-1].text

    if title.endswith(": Command and Feature Lockdown Log Page – Enhanced "):
        return _lockdown_tail(left, right, excluded)

    count = 3 if title.endswith(": Get Log Page – Predictable Latency Per NVM Set Log ") else 2

    if (len(a) < count or count == 2 and not title.endswith((
        ": Get Log Page – Endurance Group Log (Log Identifier 09h) ",
        ": Reclaim Unit Handle Descriptor ", ": Reclaim Unit Handle Usage Descriptor ",
    ))):
        return ()

    first = tuple(sorted(framed_tables(left, a[-count].bbox), key=lambda t: t.bbox[1]))
    last = framed_tables(right, b[0].bbox)

    if not _log_layout(a, b, first, last):
        return ()

    values = []

    for page, caption, part in ((left, titles[0][-1], first), (right, titles[1][0], last)):
        chars = framed_chars(page, caption, part[0], excluded)
        raw = tuple(framed_values(t, chars) for t in part)

        if not all(raw):
            return ()

        values.append(raw)

    return (first, last) if _log_rows(title, *values) else ()


def telemetry_note(left: Element, right: Element, page: int) -> bool:
    """원격 측정 로그에서 값 0h와 1h를 설명한 직후의 한 문장이 382에 속하는지 확인한다."""

    if (not left.section_id or not left.caption or left.caption != right.caption
            or not left.caption.text.endswith(": Telemetry Controller-Initiated Log Page ")
            or any(t.uncertain or t.merge or t.related_ids or t.section_id != left.section_id
                   or t.ownership != "section" or t.role != "target" or not isinstance(t.content, TableContent)
                   or t.content.columns != 2 or t.content.header_rows != (0,) for t in (left, right))):
        return False

    a, b = left.content, right.content

    if ((a.rows, b.rows) != (11, 8) or len(a.cells) != 22 or len(b.cells) != 16
            or any((cell.row, cell.column) != divmod(i, 2) or cell.rowspan != 1 or cell.colspan != 1
                   or cell.nested_table_ids or cell.value_state == "unread" for table in (a, b)
                   for i, cell in enumerate(table.cells))):
        return False

    blank = b.cells[2]

    if (blank.value_state != "empty" or blank.text != "" or blank.maps or blank.fragments
            or any(not c.text or not c.fragments or any(f.page != n or f.role != "content" or f.rotation
                                                        for f in c.fragments)
                   for n, cells in ((page, a.cells[-4:]), (page + 1, b.cells[3:8])) for c in cells)):
        return False

    description = a.cells[-1].text

    return (tuple(c.text for c in a.cells[:2]) == tuple(c.text for c in b.cells[:2]) == ("Bytes ", "Description ")
            and a.cells[-4].text == "381:20 " and a.cells[-2].text == "382 "
            and description.startswith("Telemetry Controller-Initiated Data Available: If this field is cleared to 0h, ")
            and "If this field is set to 1h, the log contains saved internal controller state. " in description
            and description.endswith("This value is persistent across power states and reset. ")
            and b.cells[3].text == "Other values are reserved. " and b.cells[4].text == "383 "
            and b.cells[5].text.startswith("Telemetry Controller-Initiated Data Generation Number: ")
            and b.cells[6].text == "511:384 " and b.cells[7].text.startswith("Reason Identifier: "))


def _lockdown_tail(
    left: LayoutPage, right: LayoutPage, excluded: set[str],
) -> tuple[tuple[TableCandidate, ...], ...]:
    """확장 잠금 로그의 마지막 컨트롤러 값과 다음 쪽 첫 설명의 안쪽 두 열을 확인한다."""

    b = right.table_candidates

    if (len(left.table_candidates) != 5 or not b or len(b[0].cells) != 24
            or any(t.bbox[1] <= b[0].bbox[3] for t in b[1:]) or any(c is None for c in b[0].cells)
            or len(set(b[0].cells)) != 24):
        return ()

    rebuilt = inset_grids(left, excluded)
    first = rebuilt.table_candidates
    last = framed_tables(right, b[0].bbox)

    if (rebuilt is left or tuple(len(t.cells) for t in first) != (9, 8, 6, 10, 14)
            or tuple(len(t.cells) for t in last) != (21, 2)
            or any(abs(x - y) > .01 + 1e-9 for x, y in zip(first[0].bbox[::2], last[0].bbox[::2]))
            or any(abs(x - y) > .01 + 1e-9 for x, y in zip(first[2].cells[-1][::2], last[1].cells[1][::2]))
            or any(abs(x - y) > .25 + 1e-9 for x, y in zip(b[0].bbox, last[0].bbox))):
        return ()

    title = next((l for l in right.lines if l.caption), None)

    if title is None:
        return ()

    chars = framed_chars(right, title, last[0], excluded)
    outer, inner = (framed_values(t, chars) for t in last)
    spaces = [c for c in chars if c.size < 1]

    if (not outer or not inner or len(spaces) != 1 or abs(spaces[0].size - .48) > .01 + 1e-9
            or inner != ("", "Selected (SS) field of this log page for the identifier of the controller "
                             "indicated by this field. ")
            or outer[:5] != ("Bytes ", "Description ", "", inner[1] + " ", "7:4 ")
            or not outer[5].startswith("Size (SZE): ") or outer[6:12:2] != ("9:8 ", "11:10 ", "15:12 ")
            or outer[11:13] != ("Reserved ", "Command and Feature Identifier Descriptor List ")
            or outer[13::2] != ("15+CFIDS:16 ", "CFIDS*2+15: 16+CFIDS ", "… ", "NCFID*CFIDS+15: (NCFID-1)*CFIDS+16 ")
            or not outer[-1].startswith("Command and Feature Identifier Descriptor NCFID-1: ")):
        return ()

    x, y, z, w = spaces[0].bbox

    return (first, last) if (last[0].cells[3][0] < x < z < last[1].bbox[0]
                             and last[1].bbox[3] < (y + w) / 2 < last[0].cells[3][3]) else ()
