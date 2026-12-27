"""NVMe Base Identify Controller에서 머리를 생략한 필드와 쪽을 넘는 비트 표를 대조한다."""

from __future__ import annotations

import re

from spec_parser.structure.base_tables import framed_chars, framed_tables, framed_values
from spec_parser.types import Cell, Char, Element, LayoutPage, TableCandidate, TableContent


def _field_shapes(original: tuple[TableCandidate, ...], parts: tuple[TableCandidate, ...], columns: int) -> bool:
    """자동 검출에서 바깥 칸과 안표가 한 격자로 합쳐졌는지 칸 수와 실제 외곽으로 대조한다."""

    if not 2 <= len(parts) <= 4:
        return False

    outer = parts[0]
    sizes = tuple(len(t.cells) for t in parts)
    old = tuple(len(t.cells) for t in original)

    if (not sizes[0] or sizes[0] % columns or len({c[0] for c in outer.cells}) != columns
            or any(len({c[0] for c in g.cells}) != 2 for g in parts[1:])):
        return False

    if old == (sizes[0] + sizes[1] + 1, *sizes[2:]):
        kept = (outer, *parts[2:])
    elif old == sizes and old in ((15, 12, 6), (5, 10, 10)):
        kept = parts
    else:
        return False

    if any(abs(u - v) > (1.81 if i else .85) for i, (a, b) in enumerate(zip(original, kept))
           for u, v in zip(a.bbox, b.bbox)):
        return False

    for i, child in enumerate(parts[1:], 1):
        x, y, z, w = child.bbox
        owners = [c for c in outer.cells[columns - 1::columns] if c[0] < x < z < c[2] and c[1] < y < w < c[3]]

        if len(owners) != 1:
            return False

        for other in parts[1:i]:
            if other.bbox[3] <= y:
                continue

            if sum(a < x < z < c and b < y < w < d for a, b, c, d in other.cells[1::2]) != 1:
                return False

    return True


def _field_body(page: LayoutPage, outer: TableCandidate, excluded: set[str]) -> tuple[Char, ...]:
    """표제와 머리가 모두 없는 한 행에서 바깥쪽 문자와 불연속 ID를 구분한다."""

    x, y, z, w = outer.bbox

    if not 0 < y < .12 * page.height or not .85 * page.height < w < page.height:
        return ()

    letters = tuple(sorted((c for line in page.lines for c in line.chars
                            if c.id not in excluded), key=lambda c: (len(c.id), c.id)))

    if not letters:
        return ()

    first = re.fullmatch(rf"p{page.number}:c([0-9]+)", letters[0].id)

    if (not first or any(c.id != f"p{page.number}:c{i}" or c.rotation or len(c.text) != 1
                         or not x < (a + u) / 2 < z or not y < (b + v) / 2 < w
                         for i, c in enumerate(letters, int(first[1])) for a, b, u, v in (c.bbox,))
            or any(c.id in excluded and y <= (c.bbox[1] + c.bbox[3]) / 2 <= w
                   for l in page.lines for c in l.chars)):
        return ()

    return letters


def _bare_values(values: tuple[tuple[str, ...], ...]) -> bool:
    """머리 없이 한 쪽의 첫 칸부터 이어지는 ONCS 또는 SANICAP의 열과 비트를 대조한다."""

    outer, bits = values[:2]

    if len(outer) != 5:
        return False

    if len(values) == 2:
        return (outer[:4] == ("", "", "", "") and outer[4] == "".join(bits)
                and bits[::2] == ("", *(f"{i} " for i in range(7, -1, -1)))
                and bits[1].startswith("If this bit is cleared to ‘0’, then the controller does not support the NVM ")
                and bits[-1].endswith("the controller does not support the NVM Command Set Compare command. "))

    return (len(values) == 3 and outer[:4] == ("331:328 ", "O ", "O ", "R ")
            and outer[4].startswith("Sanitize Capabilities (SANICAP): ") and outer[4].endswith("".join(bits))
            and bits[:2] == ("Bits ", "Description ") and bits[::2] == ("Bits ", "31:30 ", "29 ", "28:06 ", "05 ")
            and bits[3].endswith("".join(values[2]) + " ") and bits[-1].endswith("); and ")
            and values[2][::2] == ("Value ", "00b ", "01b ", "10b ", "11b ") and values[2][1] == "Definition ")


def _middle_bits(nums: tuple[str, ...], later: list[tuple[str, ...]]) -> bool:
    """바이트 구간 중간에서 다른 필드가 시작되지 않는 OAES와 CTRATT의 비트 순서를 확인한다."""

    if later:
        return (nums == ("19", "18", "17", "16", "15", "14")
                and len(later) == 1 and later[0][::2] == ("Value ", "0b ", "1b "))

    return nums in (
        ("31", "30:28", "27", "26:22", *(str(i) for i in range(21, 12, -1))),
        tuple(str(i) for i in range(13, 1, -1)),
        ("", *(str(i) for i in range(15, 7, -1))),
        tuple(str(i) for i in range(7, -1, -1)),
        ("5", "4", "3", "2", "1", "0"),
    )


def _recovery_fields(
    tail: tuple[str, ...], nums: tuple[str, ...], start: str, later: list[tuple[str, ...]],
) -> bool:
    """CTRATT의 마지막 비트와 그 다음 복구 수준의 두 가지 열 순서를 구분한다."""

    if len(later) != 1 or len(later[0]) != 35 or not start.startswith("Read Recovery Levels Supported (RRLS): "):
        return False

    levels = later[0]
    order = tuple(v.strip() for v in levels[2:-1:2])

    return (tail == ("101:100",) and nums == ("1", "0") and levels[:2] == ("Bits ", "Description ")
            and order == tuple(str(i) for i in range(15, -1, -1)) and levels[-1].startswith("Notes: ")
            or tail == ("101:100", "110:102") and nums == ("3", "2", "1", "0") and levels[:2] == ("Bit ", "Definition ")
            and order == tuple(str(i) for i in range(16)) and levels[-1].startswith("NOTE: "))


def _following_fields(values: tuple[tuple[str, ...], ...], columns: int) -> bool:
    """비트가 끝난 뒤 시작하는 바이트와 뒤따르는 비트 또는 값 표의 첫 열을 대조한다."""

    outer, bits, *later = values
    tail = tuple(t.strip() for t in outer[2 * columns::columns])
    nums = tuple(t.strip() for t in bits[::2])
    start = outer[3 * columns - 1] if tail else ""

    if tail in (("335:332", "337:336", "339:338", "341:340"), ("335:332", "337:336", "339:338", "341:340", "342")):
        return (not later and start.startswith("Host Memory Buffer Minimum Descriptor Entry Size (HMMINDS): ")
                and (columns == 3 and nums in (("", "00"), ("28:03", "02", "01", "00"))
                     or columns == 5 and nums in (("02", "01", "00"), ("03", "02", "01", "00"),
                                                  ("04", "03", "02", "01", "00"), ("", "04", "03", "02", "01", "00"))))

    if columns != 5:
        return False

    if not tail:
        return _middle_bits(nums, later)

    if tail == ("258",):
        return (not later and start.startswith("Abort Command Limit (ACL): ")
                and nums == tuple(str(i) for i in range(11, -1, -1)))

    if tail == ("523:522",):
        return (start.startswith("Fused Operation Support (FUSES): ") and nums == ("5", "4", "3", "2", "1", "0")
                and len(later) == 1 and later[0][::2] == ("Bits ", "7:1 ", "0 "))

    if tail == ("99:96",):
        return (start.startswith("Controller Attributes (CTRATT): ") and nums == (*(str(i) for i in range(17, 7, -1)), "7:0")
                and len(later) == 1 and later[0][::2] == ("Bits ", "31:20 ")
                or start.startswith("Controller Attributes (CTRATT): ") and nums == ("12", "11", "10", "9", "8", "7:0")
                and len(later) == 2 and later[0][::2] == ("Bits ", "31:22 ", "21 ", "20 ", "19 ", "18 ", "17 ", "16 ")
                and later[1][::2] == ("Value ", "0b ", "1b "))

    return _recovery_fields(tail, nums, start, later)


def _field_columns(values: tuple[tuple[str, ...], ...], columns: int) -> bool:
    """반복된 열 이름과 첫 설명 칸의 직접 문자, 그 안에 들어간 비트 표를 대조한다."""

    outer, bits = values[:2]
    head = (("Bytes ", "O/M 1 ", "Description ") if columns == 3
            else ("Bytes ", "I/O1 ", "Admin1 ", "Disc1 ", "Description "))

    if (len(outer) < 2 * columns or outer[:columns] != head or any(outer[columns:2 * columns - 1])
            or any(not v.strip() for t in values[1:] for v in t[1:]) or len(bits) % 2
            or any(t[0] == "Value " and t[1] != "Definition " for t in values[2:])
            or any(t[0] == "Bits " and t[1] != "Description " for t in values[2:])):
        return False

    body = outer[2 * columns - 1]
    contents = "".join(bits)

    if len(outer) > 2 * columns and outer[2 * columns] == "523:522 ":
        note = "NOTE: This field applies to all I/O Command Sets. The original name has been retained for historical continuity.  "

        if body != contents + note:
            return False
    elif body not in (contents, contents + " ", " " + contents):
        return False

    return _following_fields(values, columns)


def field_grids(page: LayoutPage, excluded: set[str]) -> tuple[TableCandidate, ...]:
    """세 열 또는 다섯 열의 계속 부분과 머리 없는 ONCS·SANICAP을 실제 격자로 구분한다."""

    original = page.table_candidates

    if (page.failed or page.image_boxes or not 1 <= len(original) <= 3
            or not 5 <= len(original[0].cells) <= 46):
        return ()

    titles = [l for l in page.lines if l.caption]
    name = ": Identify – Identify Controller Data Structure"

    if titles:
        if len(titles) != 1 or not titles[0].text.endswith((name + " ", name + ", I/O Command Set Independent ")):
            return ()

        columns = 3 if titles[0].text.endswith(name + " ") else 5
    elif tuple(len(t.cells) for t in original) in ((24,), (5, 10, 10)):
        columns = 5
    else:
        return ()

    printed = framed_tables(page, original[0].bbox)
    parts = tuple(sorted(printed, key=lambda t: (t.bbox[1], t.bbox[0])))

    if not _field_shapes(original, parts, columns):
        return ()

    chars = (framed_chars(page, titles[0], parts[0], excluded) if titles
             else _field_body(page, parts[0], excluded))
    values = tuple(framed_values(t, chars) for t in parts)

    if not all(values) or not (_field_columns(values, columns) if titles else _bare_values(values)):
        return ()

    return parts


def oncs_note(last: list[Cell], first: list[Cell], following: tuple[Cell, ...]) -> bool:
    """ONCS 문단의 마지막 비트나 바깥 주석이 다음 필드 직전에 놓였는지 확인한다."""

    if (len(last) != 5 or len(first) != 5 or len(following) != 5 or last[0].text != "521:520 "
            or any(c.column != i or c.colspan != 1 or c.rowspan != 1 or c.value_state == "unread"
                   or c.nested_table_ids and i < 4 for row in (last, first, following) for i, c in enumerate(row))
            or any(c.value_state != "empty" or c.fragments or c.maps for c in first[:4])
            or first[4].nested_table_ids or not last[4].text or not first[4].text
            or tuple(c.text for c in following[:4]) != ("523:522 ", "M ", "M ", "R ")
            or not (following[4].text or "").startswith("Fused Operation Support (FUSES): ")):
        return False

    note = "NOTE: This field applies to all I/O Command Sets. The original name has been retained for historical continuity."
    prefix = " ".join(last[4].text.split())
    suffix = " ".join(first[4].text.split())

    if not prefix.startswith("Optional NVM Command Support (ONCS): "):
        return False

    if last[4].nested_table_ids:
        return len(last[4].nested_table_ids) == 1 and suffix == note and len(following[4].nested_table_ids) == 1

    return (not following[4].nested_table_ids and prefix.endswith("non-zero data size limit in the WUSL field.")
            and suffix.startswith("Bit 0 if set to ‘1’, then the controller supports the NVM Command Set Compare command.")
            and suffix.endswith("does not support the NVM Command Set Compare command. " + note))


def oacs_start(page: LayoutPage, excluded: set[str]) -> TableCandidate | None:
    """앞의 세 비트 표와 바깥 경계를 공유한다고 잘못 추정한 OACS 첫 두 행의 실제 폭을 구한다."""

    original = page.table_candidates
    counts = (26, 8, 6, 8, 4)
    titles = [l for l in page.lines if l.caption]

    if (page.failed or page.image_boxes or tuple(len(t.cells) for t in original) != counts or len(titles) != 1
            or not titles[0].text.endswith(": Identify – Identify Controller Data Structure, I/O Command Set Independent ")):
        return None

    parts = tuple(sorted(framed_tables(page, original[0].bbox), key=lambda t: t.bbox[1]))

    if (tuple(len(t.cells) for t in parts) != counts
            or any(abs(x - y) > 1.8 for a, b in zip(parts, original) for x, y in zip(a.bbox, b.bbox))
            or not all(t.bbox[0] < parts[-1].bbox[0] < parts[-1].bbox[2] < t.bbox[2] for t in parts[1:-1])
            or any(not (x < a < c < z and y < b < d < w) for t, i in zip(parts[1:], (9, 14, 19, 25))
                   for x, y, z, w in (parts[0].cells[i],) for a, b, c, d in (t.bbox,))):
        return None

    chars = framed_chars(page, titles[0], parts[0], excluded)
    values = tuple(framed_values(t, chars) for t in parts)
    outer = values[0]

    if (not all(values) or outer[:5] != ("Bytes ", "I/O1 ", "Admin1 ", "Disc1 ", "Description ")
            or outer[5:20:5] != ("253 ", "254 ", "255 ")
            or outer[20:25] != ("Admin Command Set Attributes & Optional Controller Capabilities ",
                                "257:256 ", "M ", "M ", "R ")
            or not outer[25].startswith("Optional Admin Command Support (OACS): ")
            or not outer[25].endswith("".join(values[-1]))
            or values[-1] != ("Bits ", "Description ", "15:12 ", "Reserved ")):
        return None

    return parts[-1]


def power_states(page: LayoutPage, excluded: set[str]) -> tuple[TableCandidate, ...]:
    """전력 상태 설명의 마지막 줄과 아래 분류 행 사이의 실제 인쇄선을 대조한다."""

    original = page.table_candidates
    titles = [l for l in page.lines if l.caption]

    if (page.failed or page.image_boxes or tuple(len(t.cells) for t in original) != (49, 10) or len(titles) != 1
            or not titles[0].text.endswith(": Identify – Identify Controller Data Structure, I/O Command Set Independent ")):
        return ()

    parts = framed_tables(page, original[0].bbox)

    if (tuple(len(t.cells) for t in parts) != (49, 10)
            or any(abs(x - y) > .5 for a, b in zip(original, parts) for x, y in zip(a.bbox, b.bbox))):
        return ()

    main, child = parts
    chars = framed_chars(page, titles[0], main, excluded)
    body, values = (framed_values(t, chars) for t in parts)
    x, y, z, w = main.cells[9]
    a, b, c, d = child.bbox

    if (not (x < a < c < z and y < b < d < w)
            or body[:9] != ("Bytes ", "I/O1 ", "Admin1 ", "Disc1 ", "Description ", "1806 ", "R ", "R ", "O ")
            or not body[9].startswith("Discovery Controller Type (DCTYPE): ") or not body[9].endswith("".join(values) + " ")
            or values[::2] != ("Value ", "0h ", "1h ", "2h ", "3h to FFh ") or values[1] != "Definition "
            or body[10:20:5] != ("1807 ", "2047:1808 ") or body[20] != "Power State Descriptors "
            or body[36] != "… " or body[42:48] != ("Vendor Specific ", "4095:3072 ", "O ", "O ", "O ", "Vendor Specific (VS) ")
            or not body[48].startswith("Notes: ")):
        return ()

    refs = []

    for index, number in zip((21, 26, 31, 37), (0, 1, 2, 31)):
        start = 2048 + 32 * number
        label = f"Power State {number} Descriptor (PSD{number}): "
        ref = re.search(r"defined in (Figure [1-9][0-9]{0,3})\1\. {1,2}$", body[index + 4])

        if body[index] != f"{start + 31}:{start} " or not body[index + 4].startswith(label) or not ref:
            return ()

        refs.append(ref[1])

    return parts if len(set(refs)) == 1 else ()


def voltage_boundary(left: Element, right: Element, page: int) -> bool:
    """컨트롤러의 마지막 바이트와 주석 뒤에서 새로 시작하는 전압 센서 표를 구분한다."""

    a, b = left.content, right.content

    if (not left.section_id or left.section_id != right.section_id or right.merge
            or any(e.kind != "table" or not isinstance(e.content, TableContent) or e.content.header_rows != (0,)
                   or e.ownership != "section" or e.role != "target" or e.uncertain or e.related_ids
                   or not e.caption or e.caption.marker for e in (left, right))
            or a.columns != 5 or a.rows < 3 or b.columns != 2 or b.rows != 4 or len(b.cells) != 8):
        return False

    first = re.fullmatch(r"Figure ([1-9][0-9]{0,3}): Identify – Identify Controller Data Structure, "
                         r"I/O Command Set Independent ", left.caption.text)

    if not first or right.caption.text != f"Figure {int(first[1]) + 1}: Identify – Voltage Sensor Data Structure ":
        return False

    for i, item in enumerate((left, right)):
        titles = [f for f in item.fragments if f.page == page + i and f.raw_text == item.caption.text]

        if (len(titles) != 1 or titles[0].role != ("evidence" if not i and item.merge else "caption")
                or titles[0].rotation != 0 or len(titles[0].char_ids) != len(titles[0].raw_text)):
            return False

    tail = tuple(c for c in a.cells if c.row >= a.rows - 2)

    if (len(tail) != 6 or any(c.value_state != "present" or not c.text or not c.fragments
                             or any(f.page != page for f in c.fragments) or c.nested_table_ids for c in tail)
            or any(c.column != i or c.colspan != 1 or c.rowspan != 1 for i, c in enumerate(tail[:5]))
            or tuple(c.text for c in tail[:5]) != ("4095:3072 ", "O ", "O ", "O ", "Vendor Specific (VS) ")
            or tail[5].column != 0 or tail[5].colspan != 5 or tail[5].rowspan != 1
            or not tail[5].text.startswith("Notes:") or not tail[5].text.rstrip().endswith("both of those fields.")):
        return False

    return (all((c.row, c.column) == divmod(i, 2) and c.rowspan == c.colspan == 1 and c.value_state == "present"
                and c.text and c.fragments and all(f.page == page + 1 for f in c.fragments)
                and len(c.nested_table_ids) == int(i in (3, 5, 7)) for i, c in enumerate(b.cells))
            and tuple(c.text.strip() for c in b.cells[::2]) == ("Bits", "31:16", "15:14", "13:00")
            and b.cells[1].text == "Description " and all(name in c.text for c, name in zip(
                b.cells[3::2], ("(IVMSR):", "(VOLSS):", "(PIT):"))))
