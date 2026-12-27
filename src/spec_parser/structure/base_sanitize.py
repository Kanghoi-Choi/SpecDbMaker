"""NVMe Base의 Sanitize Status 표와 로그의 쪽을 넘는 비트·상태값을 대조한다."""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import replace

from spec_parser.structure.base_tables import framed_chars, framed_tables, framed_values
from spec_parser.types import Cell, Char, Element, LayoutPage, Merge, TableCandidate, TableContent


def _status_chars(page: LayoutPage, grid: TableCandidate, excluded: set[str]) -> tuple[Char, ...]:
    """표제와 바이트 머리 없이 쪽을 채우는 03:02의 문자 범위를 구한다."""

    x, y, z, w = grid.bbox

    if (page.image_boxes or y > .12 * page.height or w < .85 * page.height
            or any(l.caption for l in page.lines)):
        return ()

    chars = []

    for line in page.lines:
        for char in line.chars:
            a, b, c, d = char.bbox
            center = (b + d) / 2

            if y <= center <= w:
                if not x < (a + c) / 2 < z or char.id in excluded or char.rotation or len(char.text) != 1:
                    return ()

                chars.append(char)

    chars.sort(key=lambda c: (len(c.id), c.id))
    start = chars and re.fullmatch(rf"p{page.number}:c([0-9]+)", chars[0].id)

    if not start or any(c.id != f"p{page.number}:c{i}" for i, c in enumerate(chars, int(start[1]))):
        return ()

    return tuple(chars)


def _status_shape(
    first: tuple[TableCandidate, ...], middle: tuple[TableCandidate, ...], last: tuple[TableCandidate, ...],
) -> bool:
    """세 쪽에 인쇄된 바이트·비트·상태값의 두 열과 바로 위 설명 칸을 확인한다."""

    counts = tuple(tuple(len(t.cells) for t in part) for part in (first, middle, last))

    if (counts[0] != (4,) or counts[1:] not in (
        ((2, 12, 12), (14, 2, 4)), ((2, 12, 10), (14, 2, 4)),
        ((2, 14, 4), (8, 2, 12)), ((2, 12), (6, 4, 14)),
    )):
        return False

    for part in (first, middle, last):
        for i, grid in enumerate(part):
            if (len({c[0] for c in grid.cells}) != 2 or any(a[2] != b[0] or a[3] != b[3] or a[1] != b[1]
                    for a, b in zip(grid.cells[::2], grid.cells[1::2]))):
                return False

            if i:
                # 03:02 한 행뿐인 쪽과 머리글이 돌아오는 쪽의 첫 설명을 구분한다.
                owner = part[i - 1]
                host = owner.cells[3] if part is last and i == 1 else owner.cells[-1]
                x, y, z, w = grid.bbox

                if not (host[0] < x < z < host[2] and host[1] <= y < w <= host[3]):
                    return False

    for a, b in ((first[0], middle[0]), *zip(middle, last)):
        edges = (a.bbox[0], a.cells[0][2], a.bbox[2])

        if any(abs(x - y) > .15 for x, y in zip(edges, (b.bbox[0], b.cells[0][2], b.bbox[2]))):
            return False

    return True


def _state_turn(left: tuple[str, ...], right: tuple[str, ...]) -> bool:
    """상태값이 새로 시작되는 경계와 직전 값의 조건이 이어지는 경계를 구분한다."""

    if len(left) < 2 or len(right) < 2:
        return False

    end, start = left[-2].strip(), right[0].strip()
    before, after = left[-1].rstrip(), right[1].lstrip()

    return (end == "100b" and not right[0] and before.endswith("Sanitized Unexpected Deallocate: If:")
            and after.startswith("a) the most recent sanitize operation ")
            or end == "011b" and start == "100b" and before.endswith("in the Idle state.")
            and after.startswith("Sanitized Unexpected Deallocate: If:")
            or end == "000b" and not right[0] and before.endswith("this value shall be reported.")
            and after.startswith("If the NSID specifies a namespace "))


def _status_columns(
    first: tuple[str, ...], middle: tuple[tuple[str, ...], ...], last: tuple[tuple[str, ...], ...],
) -> bool:
    """각 인쇄 격자의 바이트·비트·상태값 번호와 설명이 한 계층씩 이어지는지 확인한다."""

    outer, bits, values = last
    head = ("Bytes ", "Description ")

    if (first[:3] != (*head, "01:00 ") or not first[3].startswith("Sanitize Progress (SPROG): ")
            or middle[0][0] != "03:02 " or not middle[0][1].startswith("Sanitize Status (SSTAT): ")
            or outer[:3] != (*head, "") or not outer[5].startswith("Sanitize Command Dword 10 Information (SCDW10): ")
            or outer[3] != "".join(bits) + " " or bits[-1] != "".join(values) + " " and not bits[0]
            or outer[4::2] != ("07:04 ", "11:08 ", "15:12 ", "19:16 ", "23:20 ")[:len(outer) // 2 - 2]
            or middle[1][:2] != ("Bits ", "Description ")):
        return False

    codes = ("Value", "000b", "001b", "010b", "011b", "100b", "101b to 111b")
    tail = tuple(v.strip() for v in values[::2])
    labels = tuple(v.strip() for v in middle[1][::2])

    if len(middle) == 2:
        return (labels == ("Bits", "15:12", "11", "10", "09", "08")
                and bits[::2] == ("07:03 ", "02:00 ") and bits[1].startswith("Overwrite Passes Completed")
                and bits[-1].startswith("Sanitize Operation Status") and bits[-1].endswith("".join(values) + " ")
                and values[1] == "State " and tail == codes)

    start = middle[2]
    prior = tuple(v.strip() for v in start[::2])

    return (labels in (("Bits", "15:10", "09", "08", "07:03", "02:00"),
                       ("Bits", "15:11", "10", "09", "08", "07:03", "02:00"))
            and bits[0] == "" and middle[1][-1].endswith("".join(start)) and start[1] == "State "
            and prior + (tail if tail[0] else tail[1:]) == codes and _state_turn(start, values))


def sanitize_grids(
    first: LayoutPage, middle: LayoutPage, last: LayoutPage, excluded: set[str],
) -> tuple[tuple[TableCandidate, ...], ...]:
    """표제와 첫 바이트, 표제가 없는 한 행 및 반복 머리까지 세 쪽의 격자를 함께 판정한다."""

    pages = first, middle, last

    if (any(p.number != first.number + i or p.failed or not p.table_candidates or p.width != first.width
            or p.height != first.height for i, p in enumerate(pages))
            or len(first.table_candidates[-1].cells) != 4
            or tuple(len(t.cells) for t in middle.table_candidates) not in ((2, 12, 12), (2, 12, 10), (2, 14, 4), (2, 12))
            or tuple(len(t.cells) for t in last.table_candidates) not in ((22,), (24,), (6, 4, 14))):
        return ()

    titles = [[l for l in p.lines if l.caption and l.text.endswith(": Sanitize Status Log Page ")] for p in (first, last)]

    if any(len(group) != 1 for group in titles) or titles[0][0].text != titles[1][0].text:
        return ()

    candidates = first.table_candidates[-1:], middle.table_candidates, last.table_candidates
    grids = tuple(framed_tables(p, group[0].bbox) for p, group in zip(pages, candidates))

    if not _status_shape(*grids):
        return ()

    for group, part in zip(candidates, grids):
        if len(group) > len(part) or any(abs(x - y) > 1.3 for a, b in zip(group, part) for x, y in zip(a.bbox, b.bbox)):
            return ()

    if any(t.bbox[3] >= grids[0][0].bbox[1] for t in first.table_candidates[:-1]):
        return ()

    start = framed_chars(first, titles[0][0], grids[0][0], excluded)
    body = _status_chars(middle, grids[1][0], excluded)
    end = framed_chars(last, titles[1][0], grids[2][0], excluded)
    values = [tuple(framed_values(t, chars) for t in part) for part, chars in zip(grids, (start, body, end))]

    if any(not all(v) for v in values) or not _status_columns(values[0][0], values[1], values[2]):
        return ()

    return grids


def _status_pair(
    a: Cell, b: Cell, elements: dict[str, Element], page: int, section_id: str,
) -> tuple[Element, ...]:
    """연속한 설명 두 칸에서 직접 참조한 안표와 해당 쪽의 두 열을 대조한다."""

    if len(a.nested_table_ids) != 1 or len(b.nested_table_ids) != 1:
        return ()

    pair = []

    for i, key in enumerate(a.nested_table_ids + b.nested_table_ids):
        item = elements.get(key)

        if (item is None or key != item.id or item.kind != "table" or not isinstance(item.content, TableContent)
                or item.ownership != "section" or item.section_id != section_id or item.role != "target" or item.uncertain
                or item.merge or item.related_ids or item.maps or item.caption
                or {f.page for f in item.fragments} != {page + i}):
            return ()

        table = item.content

        if (table.columns != 2 or table.header_rows != (() if i else (0,)) or table.rows < 2 - i
                or len(table.cells) != 2 * table.rows or any(
                    (c.row, c.column) != divmod(j, 2) or c.rowspan != 1 or c.colspan != 1
                    or c.value_state == "unread" or c.text is None
                    or c.value_state == "empty" and (j or not i or c.fragments or c.maps or c.text)
                    or c.value_state == "present" and (not c.text or not c.fragments)
                    or c.nested_table_ids and j != len(table.cells) - 1 for j, c in enumerate(table.cells))):
            return ()

        pair.append(item)

    left, right = pair

    if any(abs(x - y) > .15 for x, y in zip(left.fragments[0].bbox[::2], right.fragments[0].bbox[::2])):
        return ()

    return left, right


def _join_status(doc_id: str, left: Element, right: Element, child: Element | None) -> Element | None:
    """비어 있는 첫 번호의 설명만 앞쪽에 이어 놓고 두 원본을 병합 계보에 보존한다."""

    a, b = left.content, right.content
    cells = a.cells
    same = b.cells[0].value_state == "empty"

    if same:
        prev, after = cells[-1], b.cells[1]

        if (not prev.text or not prev.text[-1].isspace() or not after.text
                or len(prev.nested_table_ids) != int(child is not None)
                or len(after.nested_table_ids) != int(child is not None)):
            return None

        offset = len(prev.text)
        maps = tuple(replace(m, start=m.start + offset, end=m.end + offset,
                             fragment=None if m.inserted else m.fragment + len(prev.fragments)) for m in after.maps)
        combined = replace(prev, text=prev.text + after.text, maps=prev.maps + maps,
                           nested_table_ids=(child.id,) if child else (), fragments=prev.fragments + after.fragments)
        cells = cells[:-1] + (combined,)
    elif child:
        return None

    start = a.rows - int(same)
    cells += tuple(replace(c, row=c.row + start) for c in b.cells if c.row >= int(same))
    content = TableContent(start + b.rows, 2, (0,), cells)
    ids = (left.id, right.id)
    data = {"doc_id": doc_id, "kind": "table", "source_ids": ids}
    payload = json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)
    identifier = "merged:" + hashlib.sha256(payload.encode("utf-8")).hexdigest()

    return replace(left, id=identifier, content=content, fragments=left.fragments + right.fragments,
                   merge=Merge(ids, ("page_continuation",)))


def sanitize_children(
    doc_id: str, left: Element, right: Element, elements: dict[str, Element], page: int,
) -> tuple[Element, ...]:
    """바이트 03:02가 쪽을 넘을 때 상태값부터 비트까지 원문 순서로 연결한다."""

    if (not left.section_id or left.section_id != right.section_id or left.caption != right.caption
            or not left.merge or len(left.merge.source_ids) != 2 or right.merge
            or not isinstance(left.content, TableContent) or not isinstance(right.content, TableContent)
            or left.content.rows != 3 or len(left.content.cells) != 6 or len(right.content.cells) < 6
            or left.content.cells[-2].text != "03:02 " or right.content.cells[2].value_state != "empty"
            or right.content.cells[2].fragments or right.content.cells[3].text != " "):
        return ()

    pair = _status_pair(left.content.cells[-1], right.content.cells[3], elements, page, left.section_id)

    if not pair:
        return ()

    a, b = (e.content.cells for e in pair)
    states = None

    if (a[-2].text, b[0].text) == ("08 ", "07:03 "):
        if len(b) != 4 or b[2].text != "02:00 " or a[-1].nested_table_ids or len(b[-1].nested_table_ids) != 1:
            return ()
    elif a[-2].text == "02:00 " and len(b) == 2 and b[0].value_state == "empty" and b[1].text == " ":
        parts = _status_pair(a[-1], b[1], elements, page, left.section_id)

        if not parts or any(c.nested_table_ids for t in parts for c in t.content.cells):
            return ()

        if not _state_turn(*(tuple(c.text for c in t.content.cells) for t in parts)):
            return ()

        states = _join_status(doc_id, *parts, None)

        if states is None:
            return ()
    else:
        return ()

    bits = _join_status(doc_id, *pair, states)

    if bits is None:
        return ()

    return (bits, states) if states else (bits,)


def _info_columns(outer: tuple[str, ...], fields: tuple[str, ...], values: tuple[str, ...]) -> bool:
    """SSI의 비트 경계와 상태별 열, 마지막 세 공백의 소속을 확인한다."""

    labels = outer[::2]

    if (len(outer) != 12 or len(fields) != 6 or len(values) != 27
            or outer[:2] != ("Bytes ", "Description ") or labels[1:] not in (
        ("27:24 ", "31:28 ", "35:32 ", "36 ", "511:37 "),
        ("31:28 ", "35:32 ", "36 ", "39:37 ", "43:40 "),
        ("36 ", "39:37 ", "43:40 ", "47:44 ", "511:48 "),
    )):
        return False

    index = 2 * labels.index("36 ") + 1
    body = outer[index]

    if (not body.startswith("Sanitize State Information (SSI): ") or not body.endswith("".join(fields) + " ")
            or outer[index + 2] != "Reserved " or fields[:3] != ("Bits ", "Description ", "7:4 ") or fields[4] != "3:0 "
            or not fields[3].startswith("Failure State (FAILS): ") or not fields[5].startswith("Sanitize State (SANS): ")
            or not fields[5].endswith("".join(values) + " ") or values[:3] != ("Value ", "State ", "Reference ")
            or values[3::3] != (*(f"{i}h " for i in range(7)), "All other values ")
            or values[-2:] != ("Reserved ", " ")):
        return False

    refs = [re.findall(r"Figure [1-9][0-9]{0,4}", text) for text in fields[3::2]]
    prefix = values[5].rpartition(".")[0]

    return (refs[0] == refs[1] and len(refs[0]) == (2 if index == 3 else 1) and len(set(refs[0])) == 1
            and prefix in ("8.1.24.3", "8.1.26.4", "8.1.27.4")
            and values[5:-1:3] == tuple(f"{prefix}.{i} " for i in range(1, 8)))


def sanitize_info(page: LayoutPage, excluded: set[str]) -> tuple[TableCandidate, ...]:
    """바이트 36 안쪽 세 열 표와 바깥 행의 인쇄선이 다른 위치에서 끝나는지 대조한다."""

    original = page.table_candidates

    if page.failed or tuple(len(t.cells) for t in original) != (12, 6, 27):
        return ()

    titles = [l for l in page.lines if l.caption and l.text.endswith(": Sanitize Status Log Page ")]

    if len(titles) != 1:
        return ()

    tables = framed_tables(page, original[0].bbox)

    if (tuple(len(t.cells) for t in tables) != (12, 6, 27)
            or any(len({c[0] for c in t.cells}) != n for t, n in zip(tables, (2, 2, 3)))
            or any(abs(x - y) > 1.2 for a, b in zip(original, tables) for x, y in zip(a.bbox, b.bbox))):
        return ()

    outer, bits, states = tables
    chars = framed_chars(page, titles[0], outer, excluded)
    body, fields, values = (framed_values(q, chars) for q in tables)

    if not _info_columns(body, fields, values):
        return ()

    host = outer.cells[2 * body[::2].index("36 ") + 1]

    for cell, table in ((host, bits), (bits.cells[-1], states)):
        a, b, c, d = table.bbox

        if not cell[0] < a < c < cell[2] or not cell[1] < b < d < cell[3]:
            return ()

    return tables


def log_child(
    doc_id: str, left: Element, right: Element, elements: dict[str, Element], page: int,
) -> tuple[Element, ...]:
    """두 쪽으로 나뉜 로그에서 같은 바이트의 값 또는 비트 표를 원문 순서대로 잇는다."""

    a, b = left.content, right.content

    enhanced = left.caption and left.caption.text.endswith(": Command and Feature Lockdown Log Page – Enhanced ")

    if (not left.section_id or left.section_id != right.section_id or not left.caption or left.caption != right.caption
            or any(t.merge or t.uncertain or t.related_ids or t.role != "target" or t.ownership != "section"
                   or not isinstance(t.content, TableContent) or t.content.columns != 2 or t.content.header_rows != (0,)
                   for t in (left, right)) or a.rows not in ((5,) if enhanced else (2, 4))
            or len(a.cells) != 2 * a.rows - int(bool(enhanced)) or len(b.cells) < 6
            or any(c.column != i or c.rowspan != 1 or c.colspan != 1 or c.value_state == "unread"
                   for row in (a.cells[-2:], b.cells[2:4]) for i, c in enumerate(row))
            or b.cells[2].value_state != "empty" or b.cells[2].fragments or b.cells[2].maps or b.cells[3].text != " "):
        return ()

    pair = _status_pair(a.cells[-1], b.cells[3], elements, page, left.section_id)

    if not pair or any(c.nested_table_ids for t in pair for c in t.content.cells):
        return ()

    start, end = (t.content.cells for t in pair)
    field = a.cells[-2].text
    headers = (start[0].text, start[1].text)
    previous, following = start[-2].text, end[0].text

    if enhanced:
        if (headers != ("Value ", "Definition ") or field != "3:2 " or len(start) != 6 or len(end) != 2
                or previous != "All Others " or end[0].value_state != "empty" or b.cells[4].text != "7:4 "
                or not start[-1].text.endswith("and Scope ") or not end[1].text.startswith("Selected (SS) field ")):
            return ()
    elif headers == ("Value ", "Definition ") and field == "00 ":
        if previous == "2h " and end[0].value_state == "empty":
            if (not start[-1].text.endswith("requesting ") or not end[1].text.startswith("the controller ")
                    or b.cells[4].text != "07:01 " or len(end) != 4 or end[2].text != "3h to FFh "):
                return ()
        elif (previous, following, b.cells[4].text) != ("1h ", "2h ", "03:01 "):
            return ()
    elif headers == ("Bits ", "Definition ") and field == "00 ":
        if (previous, following, b.cells[4].text) != ("7:4 ", "3 ", "02:01 "):
            return ()
    elif (headers != ("Bit ", "Description ") or field != "03:02 " or b.cells[4].text != "31:04 "
          or (previous, following) not in (("03 to 13 ", "14 "), ("14 ", "15 "))):
        return ()

    child = _join_status(doc_id, *pair, None)

    return (child,) if child else ()
