"""NVMe Base의 Identify Controller 표에서 겹친 인쇄 격자와 다음 쪽 비트 열을 확인한다."""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import replace

from spec_parser.structure.base_tables import framed_chars, framed_tables, framed_values
from spec_parser.types import Box, Cell, Char, Element, LayoutPage, Merge, TableCandidate, TableContent


def _controller_shape(original: tuple[TableCandidate, ...], parts: tuple[TableCandidate, ...]) -> bool:
    """원래 검출된 격자가 포함하는 본체와 안표의 크기와 위치를 대조한다."""

    patterns = {
        (33,): ((10, 22), (20, 12)),
        (56,): ((15, 12, 12, 10),),
        (34,): ((10, 12, 6),),
        (52,): ((10, 28),),
        (21, 35): ((15, 4, 35),),
        (45,): ((30, 2, 6, 6),),
        (38, 10): ((35, 2, 10),),
    }
    sizes = tuple(len(t.cells) for t in original)

    if (tuple(len(t.cells) for t in parts) not in patterns.get(sizes, ())
            or any(t.bbox[0] >= t.bbox[2] or t.bbox[1] >= t.bbox[3] for t in original)):
        return False

    outer = parts[0]
    x, y, z, w = outer.bbox
    extent = max(t.bbox[2] for t in parts)

    if (max(abs(a - b) for a, b in zip(original[0].bbox, (x, y, extent, w))) > 1.7
            or min(t.bbox[1] for t in parts[1:]) < outer.cells[4][3]
            or any(t.bbox[3] > w for t in parts[1:])):
        return False

    if len(original) == 2:
        source, actual = original[1].bbox, parts[-1].bbox
        tolerance = 1.7 if sizes == (38, 10) and actual[3] <= source[3] <= outer.cells[9][3] else 1

        if max(abs(a - b) for a, b in zip(source[:3], actual[:3])) > 1 or abs(source[3] - actual[3]) > tolerance:
            return False

    return (len({c[0] for c in outer.cells}) == 5 and len(outer.cells) % 5 == 0
            and all(t.bbox[0] > outer.cells[4][0] and t.bbox[2] - z < 7.3 for t in parts[1:]))


def controller_area(parts: tuple[TableCandidate, ...]) -> TableCandidate:
    """바깥 다섯 열을 유지하며 마지막 설명 칸의 할당 영역에 안쪽 표의 끝을 포함한다."""

    outer = parts[0]
    x, y, z, w = outer.bbox
    end = max(t.bbox[2] for t in parts)

    if z == end:
        return outer

    cells = tuple((a, b, end if c == z else c, d) for a, b, c, d in outer.cells)

    return TableCandidate((x, y, end, w), cells)


def _controller_hosts(parts: tuple[TableCandidate, ...]) -> bool:
    """다섯 열의 설명과 그 안에 놓인 값 표 사이의 직접 포함 관계를 확인한다."""

    outer = controller_area(parts)

    for child in parts[1:]:
        x, y, z, w = child.bbox
        owners = []

        for table in (outer, *parts[1:]):
            if child is table:
                continue

            a, b, c, d = table.bbox

            if z <= a or c <= x or w <= b or d <= y or (x < a and c <= z and y < b and d <= w):
                continue

            cells = [cell for cell in table.cells if cell[0] < x and cell[1] <= y and z <= cell[2] and w <= cell[3]]

            if len(cells) != 1 or cells[0][2] != c:
                return False

            owners.append(table)

        if len(owners) != (2 if x > outer.cells[4][0] + 40 else 1):
            return False

    return True


def _controller_middle(values: tuple[tuple[str, ...], ...]) -> bool:
    """이전 쪽 설명의 비트가 이어지고 새 바이트가 없는 쪽인지 확인한다."""

    bits = tuple(t.strip() for t in values[1][::2])

    if len(bits) == 11:
        return bits == ("26:23", *(str(i) for i in range(22, 12, -1)))

    if len(bits) == 6:
        return (bits == ("19", "18", "17", "16", "15", "14") and values[1][-1].endswith("If ")
                and values[2][::2] == ("Value ", "0b ", "1b "))

    return (bits == ("", *(str(i) for i in range(13, 0, -1)))
            and values[1][1].startswith("this bit is cleared ") and values[1][-1].endswith("whether "))


def _controller_columns(values: tuple[tuple[str, ...], ...]) -> bool:
    """빈 네 칸 다음에 이어지는 필드와 안표들의 비트 번호 및 값 열을 확인한다."""

    outer, inner = values[:2]

    if (outer[:5] != ("Bytes ", "I/O1 ", "Admin1 ", "Disc1 ", "Description ")
            or outer[5:9] != ("", "", "", "")):
        return False

    tail = tuple(t.strip() for t in outer[10::5])
    bits = tuple(t.strip() for t in inner[::2])

    if tail == ("99:96",):
        return (bits == ("12", "11", "10", "9", "8", "7:0")
                and outer[14].startswith("Controller Attributes (CTRATT): ")
                and values[2][::2] == ("Bits ", "31:25 ", "24:23 ", "22 ", "21 ", "20 ")
                and values[3][::2] == ("Value ", "00b ", "01b ", "10b ", "11b "))

    if tail == ("101:100",):
        return (bits == ("", "0") and inner[1].startswith("the controller may temporarily exceed ")
                and outer[14].startswith("Read Recovery Levels Supported (RRLS): ")
                and values[2][-1].startswith("Notes: ") and bool(values[2][-2].strip())
                and tuple(v.strip() for v in values[2][:-1:2]) == ("Bits", *(str(i) for i in range(15, -1, -1))))

    if tail == ("258", "259"):
        return (bits == ("5", "4", "3", "2", "1", "0") and outer[14].startswith("Abort Command Limit (ACL): "))

    if tail == ("262", "263", "264", "265"):
        return (bits == ("",) and inner[1].startswith("on a per namespace basis. ")
                and outer[14].startswith("Error Log Page Entries (ELPE): ")
                and all(t[:5] == (" Bits ", "Description ", "7:1 ", "Reserved ", "0 ") for t in values[2:]))

    if tail == ("543:540", "559:544", "563:560", "567:564", "568"):
        return (bits == ("01:00",) and inner[1].startswith("SGL Support (SGLS): ")
                and values[2][::2] == ("Value ", "00b ", "01b ", "10b ", "11b "))

    return not tail and _controller_middle(values)


def controller_grids(page: LayoutPage, excluded: set[str]) -> tuple[TableCandidate, ...]:
    """Identify Controller의 열 사이에 섞인 비트·값 표를 인쇄선과 원문으로 구분한다."""

    originals = page.table_candidates

    if (not originals or page.failed or page.image_boxes or len(originals) > 2
            or len(originals[0].cells) not in (21, 33, 34, 38, 45, 52, 56)):
        return ()

    titles = [l for l in page.lines if l.caption]
    name = ": Identify – Identify Controller Data Structure, I/O Command Set Independent "

    if len(titles) != 1 or not titles[0].text.endswith(name):
        return ()

    printed = framed_tables(page, originals[0].bbox)
    parts = tuple(sorted(printed, key=lambda t: (t.bbox[1], t.bbox[0])))

    if not _controller_shape(originals, parts) or not _controller_hosts(parts):
        return ()

    outer = controller_area(parts)
    chars = framed_chars(page, titles[0], outer, excluded)
    values = tuple(framed_values(q, chars) for q in (outer, *parts[1:]))

    if not all(values) or not _controller_columns(values):
        return ()

    for row in values[1:]:
        if not all(v.strip() for v in row[1:]):
            return ()

        if row[0].strip() == "Bits" and row[1] != "Description " or row[0].strip() == "Value" and row[1] != "Definition ":
            return ()

    return parts


def controller_crossings(parts: tuple[TableCandidate, ...], box: Box, chars: tuple[Char, ...]) -> tuple[Char, ...]:
    """옆 설명 열이 바깥 인쇄선을 넘는 경우 경계에서 원문 검수가 필요한 글자를 구한다."""

    if not parts or box not in [q.bbox for q in parts[1:]]:
        return ()

    end = parts[0].bbox[2]

    if not 7 < box[2] - end < 7.3:
        return ()

    return tuple(t for t in chars if t.text.strip() and t.bbox[2] > end - .24)


def _field_labels(prior: tuple[Cell, ...], following: tuple[Cell, ...]) -> bool:
    """바이트가 이어지는 두 행의 약호·필드명 및 각 설명이 직접 소유한 안표 수를 확인한다."""

    prev, after = (" ".join(" ".join(c.text for c in row).split()) for row in (prior, following))
    counts = (len(prior[-1].nested_table_ids), len(following[-1].nested_table_ids))

    if len(prior) == 3:
        return (counts == (0, 1) and prev.startswith("327:326 O Maximum Thermal Management Temperature (MXTMT): ")
                and after.startswith("331:328 O Sanitize Capabilities (SANICAP): "))

    if counts == (1, 1):
        return (prev.startswith("260 M M R Firmware Updates (FRMW): ")
                and after.startswith("261 M M M Log Page Attributes (LPA): ")
                or prev.startswith("535:534 M R R Copy Descriptor Formats Supported (CDFS):")
                and after.startswith("539:536 O O M SGL Support (SGLS): "))

    if counts == (0, 1):
        return (prev.startswith("95:92 M M M Optional Asynchronous Events Supported (OAES): ")
                and after.startswith(("99:96 M M R Controller Attributes (CTRATT): ",
                                      "99:96 M M O4 Controller Attributes (CTRATT): "))
                or prev.startswith("327:326 O O R Maximum Thermal Management Temperature (MXTMT): ")
                and after.startswith("331:328 O O R Sanitize Capabilities (SANICAP): ")
                or prev.startswith("519:516 M M R Number of Namespaces (NN): ")
                and after.startswith("521:520 M M R Optional NVM Command Support (ONCS): "))

    return (counts == (0, 0) and prev.startswith("519:516 M M R Number of Namespaces (NN): ")
            and after.startswith("521:520 M M R Optional NVM Command Support (ONCS): ")
            and after.endswith("non-zero data size limit in the WUSL field."))


def controller_field(left: Element, right: Element) -> bool:
    """머리가 생략된 한 바이트 행이 바로 앞의 Identify Controller 표에 이어지는지 확인한다."""

    a, b = left.content, right.content

    if (not isinstance(a, TableContent) or not isinstance(b, TableContent) or a.columns != b.columns or a.columns not in (3, 5)
            or not left.caption or left.caption.marker or right.caption or right.maps or right.merge
            or left.uncertain or right.uncertain or not left.section_id or left.section_id != right.section_id
            or left.ownership != "section" or right.ownership != "section" or left.role != "target" or right.role != "target"
            or a.header_rows != (0,) or a.rows < 2 or b.header_rows or b.rows != 1 or len(b.cells) != a.columns):
        return False

    name = r"Figure [1-9][0-9]{0,3}: Identify – Identify Controller Data Structure"
    names = ("Bytes", "O/M1", "Description")

    if a.columns == 5:
        name += ", I/O Command Set Independent"
        names = ("Bytes", "I/O1", "Admin1", "Disc1", "Description")

    prior = tuple(c for c in a.cells if c.row == a.rows - 1)
    heading = tuple((c.text or "").strip().replace(" ", "") for c in a.cells if c.row == 0)

    if (not re.fullmatch(name + " ", left.caption.text) or heading != names or len(prior) != a.columns
            or any(c.column != i or c.rowspan != 1 or c.colspan != 1 or c.value_state != "present" or not c.text
                   or c.nested_table_ids and i < a.columns - 1 for row in (prior, b.cells) for i, c in enumerate(row))):
        return False

    return _field_labels(prior, b.cells)


def _controller_turn(field: str, last: tuple[Cell, ...], first: tuple[Cell, ...]) -> bool:
    """비트 범위가 이어지거나 앞 설명 문장이 계속되는 경계만 확인한다."""

    end, start = (last[0].text or "").strip(), (first[0].text or "").strip()
    pairs = {
        "95:92": (("Bits", "31"), ("27", "26:23"), ("18", "17"), ("13", "12")),
        "99:96": (("31:20", "19"), ("20", "19"), ("14", "13"), ("8", "7"), ("6", "5"), ("4", "3"), ("2", "1")),
        "257:256": (("15:12", "11"), ("6", "5")),
        "331:328": (("29", "28:03"), ("28:03", "02"), ("28:04", "03"), ("28:05", "04")),
        "521:520": (("6", "5"),),
        "539:536": (("02", "01:00"),),
    }

    if (end, start) in pairs.get(field, ()):
        return True

    if start or first[0].value_state != "empty" or first[0].fragments or first[0].maps:
        return False

    before = " ".join((last[1].text or "").split())
    after = " ".join((first[1].text or "").split())

    return (field == "261" and end == "0" and before.endswith("SMART / Health Information log page")
            and after.startswith("on a per namespace basis.")
            or field == "99:96" and end == "14" and before.endswith("If") and after.startswith("this bit is cleared ")
            or field == "99:96" and end == "1" and before.endswith("whether")
            and after.startswith("the controller may temporarily exceed ")
            or field == "99:96" and end == "16" and before.endswith("MDTS values do not include interleaved metadata.")
            and after.startswith("• The controller reported VSL, WZSL, and WUSL ")
            or field == "331:328" and end == "01" and before.endswith("Block Erase sanitize operation. If cleared to ‘0’, then")
            and after.startswith("the controller does not support the Block Erase sanitize operation.")
            or field == "331:328" and end == "05" and before.endswith("); and")
            and after.startswith("c) the Purge Required (PREQ) bit in the Sanitize Namespace command ")
            or field == "521:520" and end == "8" and before.endswith("supports the NVM Command Set Copy command.")
            and after.startswith("If this bit is cleared to ‘0’, then the controller does not support the NVM "))


def _bit_text(left: Cell, right: Cell) -> Cell | None:
    """한 설명의 다음 쪽 원문과 문자 매핑을 앞 설명 끝에 잇는다."""

    if (left.value_state != "present" or right.value_state != "present"
            or not left.text or not right.text or not left.text[-1].isspace()
            or not left.fragments or not right.fragments or left.nested_table_ids or right.nested_table_ids):
        return None

    offset = len(left.text)
    following = tuple(replace(m, start=m.start + offset, end=m.end + offset,
                              fragment=None if m.inserted else m.fragment + len(left.fragments)) for m in right.maps)

    return replace(left, text=left.text + right.text, fragments=left.fragments + right.fragments,
                   maps=left.maps + following)


def _bit_rows(field: str, a: TableContent, b: TableContent) -> TableContent | None:
    """이어지는 안표의 비트와 설명을 보존하고 빈 비트 칸인 경우에만 앞 설명과 합친다."""

    if (a.columns != 2 or b.columns != 2 or a.rows < 1 or b.rows < 1 or a.header_rows != (0,)
            or b.header_rows or len(a.cells) != 2 * a.rows or len(b.cells) != 2 * b.rows
            or any((c.row, c.column) != divmod(i, 2) or c.rowspan != 1 or c.colspan != 1
                   for t in (a, b) for i, c in enumerate(t.cells))
            or tuple((c.text or "").strip() for c in a.cells[:2]) != ("Bits", "Description")):
        return None

    if (a.rows == 1 and field != "95:92" or a.rows > 1 and (a.cells[-2].text or "").strip() == "Bits"
            or not _controller_turn(field, a.cells[-2:], b.cells[:2])):
        return None

    cells = a.cells
    same = b.cells[0].value_state == "empty"

    if same:
        joined = _bit_text(a.cells[-1], b.cells[1])

        if joined is None:
            return None

        cells = cells[:-1] + (joined,)

    offset = a.rows - int(same)
    cells += tuple(replace(c, row=c.row + offset) for c in b.cells if c.row >= int(same))

    return TableContent(offset + b.rows, 2, a.header_rows, cells)


def controller_bits(
    doc_id: str, field: str, left: Element, right: Element, page: int,
) -> Element | None:
    """같은 바이트 설명의 안표 두 개에 쪽 연결 계보를 부여한다."""

    if (left.kind != "table" or right.kind != "table" or not left.section_id or left.section_id != right.section_id
            or left.ownership != "section" or right.ownership != "section" or left.role != "target" or right.role != "target"
            or not isinstance(left.content, TableContent) or not isinstance(right.content, TableContent) or right.merge
            or any(e.caption or e.related_ids or e.maps or not e.fragments for e in (left, right))
            or max(f.page for f in left.fragments) != page or {f.page for f in right.fragments} != {page + 1}):
        return None

    a = next(f.bbox for f in left.fragments if f.page == page)
    b = right.fragments[0].bbox

    if any(abs(x - z) > .05 for x, z in zip(a[::2], b[::2])):
        return None

    content = _bit_rows(field, left.content, right.content)

    if content is None:
        return None

    ids = (left.merge.source_ids if left.merge else (left.id,)) + (right.id,)
    data = {"doc_id": doc_id, "kind": "table", "source_ids": ids}
    payload = json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)
    identifier = "merged:" + hashlib.sha256(payload.encode("utf-8")).hexdigest()

    return replace(left, id=identifier, content=content, fragments=left.fragments + right.fragments,
                   merge=Merge(ids, ("page_continuation",)), uncertain=left.uncertain or right.uncertain)
