"""SPDM 표에 인쇄된 이중선과 칸별 원문으로 열 경계와 쪽 연결을 확인한다."""

from __future__ import annotations

import re

from spec_parser.types import Box, Char, Element, LayoutPage, TableCandidate, TableContent


def _printed_rows(page: LayoutPage, box: Box, columns: int) -> tuple[tuple[Box, ...], ...]:
    """후보 전폭과 전고를 잇는 이중선 및 내부 세로선 양 끝의 모서리로 실제 칸을 구한다."""
    x, y, z, w = box
    vertical = sorted(e.bbox[0] for e in page.edges if e.orientation == "v"
                      and abs(e.bbox[1] - y) < 1 and abs(e.bbox[3] - w) < 1 and x - 3 < e.bbox[0] < z + 3)

    if len(vertical) != 2 * (columns + 1):
        return ()

    xs = tuple((a + b) / 2 for a, b in zip(vertical[::2], vertical[1::2]))
    horizontal = sorted(e.bbox[1] for e in page.edges if e.orientation == "h"
                        and abs(e.bbox[0] - xs[0]) < 1 and abs(e.bbox[2] - xs[-1]) < 1 and y - 1 < e.bbox[1] < w + 1)
    ys = tuple((a + b) / 2 for a, b in zip(horizontal[::2], horizontal[1::2]))

    if (len(ys) < 3 or len(horizontal) != len(ys) * 2 or abs(y - ys[0]) > .01 or abs(w - ys[-1]) > .01
            or max(abs(x - xs[0]), abs(z - xs[-1])) > 2.5
            or any(abs(b - a - .75) > .001 for axis in (horizontal, vertical) for a, b in zip(axis[::2], axis[1::2]))
            or any(b - a < 12 for axis in (xs, ys) for a, b in zip(axis, axis[1:]))):
        return ()

    corners = [e.bbox for e in page.edges if e.orientation == "other"]

    for a, c in zip(vertical[2:-2:2], vertical[3:-2:2]):
        for b, d in (horizontal[:2], horizontal[-2:]):
            if not any(max(abs(u - v) for u, v in zip(rect, (a, b, c, d))) <= .001 for rect in corners):
                return ()

    return tuple(tuple((a, b, c, d) for a, c in zip(xs, xs[1:])) for b, d in zip(ys, ys[1:]))


def _cell_letters(page: LayoutPage, rows: tuple[tuple[Box, ...], ...]) -> tuple[tuple[Char, ...], ...]:
    """모든 문자가 한 칸 안에 있고 행·열 순서로 원문 번호가 연속할 때 칸별 문자열을 반환한다."""
    x, y = rows[0][0][:2]
    z, w = rows[-1][-1][2:]
    letters = [c for line in page.lines for c in line.chars for a, b, u, v in (c.bbox,)
               if a < z and x < u and b < w and y < v]

    if not letters or any(c.rotation != 0 or len(c.text) != 1 for c in letters):
        return ()

    groups = tuple(tuple(sorted((ch for ch in letters for a, b, c, d in (ch.bbox,)
                                 if l <= a < c <= r and t <= b < d <= h), key=lambda ch: (len(ch.id), ch.id)))
                   for row in rows for l, t, r, h in row)
    source = tuple(c for group in groups for c in group)

    if len(source) != len(letters) or not all(groups[:len(rows[0])]):
        return ()

    start = re.fullmatch(rf"p{page.number}:c([0-9]{{1,19}})", source[0].id)
    font = source[0].font
    header = groups[:len(rows[0])]
    alternate = (font == "SegoeUI-Bold" and len(header) == 4
                 and "".join(c.text for c in header[2]) == "Size (bytes)")

    if (not start or font not in ("Helvetica-Bold", "SegoeUI-Bold", "Arial-BoldMT")
            or any(c.id != f"p{page.number}:c{int(start[1]) + i}" for i, c in enumerate(source))
            or any(abs(c.size - 7.5) > .01 or c.font != font and not (
                alternate and j == 2 and c.text in "()" and c.font == "Arial-BoldMT"
            ) for j, group in enumerate(header) for c in group)):
        return ()

    return groups


def _field_partitions(candidate: TableCandidate, rows: tuple[tuple[Box, ...], ...], page: LayoutPage) -> bool:
    """검출 칸과 인쇄 칸의 대응을 확인하고 세 줄 코드의 양끝 배경이 만든 분할만 허용한다."""
    xs = sorted({x for rect in candidate.cells for x in rect[::2]})
    printed = [b[0] for b in rows[0]] + [rows[0][-1][2]]

    if (len(xs) != len(printed) or max(abs(x - u) for x, u in zip(xs, printed)) > 3.5
            or (xs[0], xs[-1]) != candidate.bbox[::2]):
        return False

    count = 0

    for i, row in enumerate(rows):
        for j, (x, y, z, w) in enumerate(row):
            parts = sorted(b for b in candidate.cells if b[0] == xs[j] and b[2] == xs[j + 1]
                           and y - .001 <= b[1] < b[3] <= w + .001)
            count += len(parts)

            if (not parts or abs(parts[0][1] - y) > .001 or abs(parts[-1][3] - w) > .001
                    or any(a[3] != b[1] for a, b in zip(parts, parts[1:]))):
                return False

            if len(parts) == 1:
                continue

            if (len(rows) != 6 or len(row) != 5 or j != 3 or i not in (1, 2) or len(parts) != 3
                    or not 9 < parts[1][3] - parts[1][1] < 12
                    or any(not any(e.orientation == "h" and x < e.bbox[0] < e.bbox[2] < z
                                   and abs(e.bbox[1] - bound) < 1 for e in page.edges) for bound in parts[1][1::2])):
                return False

    return count == len(candidate.cells)


def _message_fields(words: tuple[str, ...], columns: int) -> bool:
    """요청 뒷부분, 서명 속성 또는 공통 필드의 머리와 각 행의 필드 순서를 대조한다."""
    keys = tuple(words[i:i + columns - 1] for i in range(columns, len(words), columns))

    if columns == 3:
        return (words[:3] == ("Bits", "Value", "Description")
                and keys == (("0", "1"), ("0", "0"), ("[7:1]", "Reserved"))
                and words[5].startswith("If the Responder can generate a signature")
                and words[8].startswith("For Responders that can generate signatures") and words[11] == "Reserved")

    if columns == 4:
        return (words[:4] == ("Offset", "Field", "Size(bytes)", "Value")
                and keys == (("3", "Param2", "1"), ("4", "Nonce", "32"), ("36", "SlotIDParam", "1"))
                and words[7].startswith("Measurement operation.") and "GET_MEASUREMENTS" in words[11])

    if columns != 5 or words[:5] != ("Byte", "Bits", "Length(bits)", "Field", "Description"):
        return False

    return (keys == (("0", "[7:4]", "4", "SPDMMajorVersion"),) and words[9].startswith("The major version")
            or keys == (("0", "[3:0]", "4", "SPDMMinorVersion"), ("1", "[7:0]", "8", "RequestResponseCode"),
                        ("2", "[7:0]", "8", "Param1"), ("3", "[7:0]", "8", "Param2"),
                        ("4", "See thedescription.", "Variable", "SPDMmessagepayload"))
            and words[9].startswith("The minor version"))


def message_grid(
    page: LayoutPage, candidate: TableCandidate, excluded: set[str],
) -> tuple[Box, tuple[Box, ...]] | None:
    """원래 칸이 문자를 자를 때만 인쇄 경계와 공통 메시지의 원문을 대조해 새 격자를 구한다."""
    cells = candidate.cells
    columns = {10: 5, 34: 5, 16: 4, 12: 3}.get(len(cells))

    if not columns or None in cells or page.failed or len({b[0] for b in cells}) != columns:
        return None

    rows = _printed_rows(page, candidate.bbox, columns)

    if not rows or not _field_partitions(candidate, rows, page):
        return None

    groups = _cell_letters(page, rows)

    if not groups or not all(groups) or not _message_fields(tuple("".join(c.text for c in g) for g in groups), columns):
        return None

    x, y, z, w = candidate.bbox
    xs = sorted({u for b in cells for u in b[::2]})
    clipped = False

    for i, group in enumerate(groups):
        j = i % columns

        for ch in group:
            a, _, c, _ = ch.bbox

            if ch.id in excluded or not xs[j] < (a + c) / 2 < xs[j + 1]:
                return None

            clipped |= a < xs[j] or c > xs[j + 1]

    if not clipped:
        return None

    # 바깥 글자가 실제로 잘린 쪽만 외곽을 넓힌다. 나머지는 표제와 원래 후보의 대응을 유지한다.
    end = rows[0][-1][2] if any(c.bbox[2] > z for group in groups for c in group) else z
    result = tuple((x if not j else a, b, end if j == columns - 1 else c, d)
                   for j, column in enumerate(zip(*rows)) for a, b, c, d in column)

    return (x, y, end, w), result


def _fields(table: TableContent) -> tuple[tuple[str, ...], ...]:
    """병합이나 미판독이 없는 표의 원문과 표시 문자열을 공백 외의 순서까지 대조한다."""

    if (table.columns not in (3, 4, 5) or table.header_rows != (0,) or table.rows < 2
            or len(table.cells) != table.rows * table.columns):
        return ()

    words = []

    for i, cell in enumerate(sorted(table.cells, key=lambda c: (c.row, c.column))):
        if ((cell.row, cell.column) != divmod(i, table.columns) or cell.rowspan != 1 or cell.colspan != 1
                or cell.nested_table_ids or cell.value_state == "unread" or cell.text is None):
            return ()

        raw = "".join(f.raw_text for f in cell.fragments if f.role == "content")
        word = "".join(cell.text.split())

        if (word != "".join(raw.split()) or bool(word) != (cell.value_state == "present")
                or any(f.rotation != 0 or f.role != "content" for f in cell.fragments if f.char_ids)):
            return ()

        words.append(word)

    return tuple(tuple(words[i:i + table.columns]) for i in range(0, len(words), table.columns))


def _page_columns(element: Element, page: LayoutPage, box: Box) -> tuple[float, ...]:
    """반복 머리글과 셀별 인용이 인쇄 격자 안의 원문과 같은 경우에만 실제 가로 위치를 돌려준다."""
    rows = _printed_rows(page, box, element.content.columns)

    if not rows or page.failed or page.printed_label != str(page.number):
        return ()

    groups = _cell_letters(page, rows)
    repeated = tuple(k for f in element.fragments if f.role == "repeated_header" and f.page == page.number
                     for k in f.char_ids)
    cells = sorted(element.content.cells, key=lambda c: (c.row, c.column))
    keys = [tuple(k for f in c.fragments if f.page == page.number and f.role == "content" for k in f.char_ids)
            for c in cells if any(f.page == page.number and f.char_ids for f in c.fragments)]
    count = len(rows[0]) if repeated else 0

    if (not groups or repeated != tuple(ch.id for g in groups[:count] for ch in g)
            or keys != [tuple(ch.id for ch in g) for g in groups[count:] if g]):
        return ()

    return tuple(cell[0] for cell in rows[0]) + (rows[0][-1][2],)


def attribute_turn(source: Element, target: Element, first: LayoutPage, last: LayoutPage) -> bool:
    """요청 뒤의 속성 표제가 바로 다음 쪽의 세 열과 비트 값에 대응하는지 확인한다."""

    if (not source.caption or source.caption.text != "GET_MEASUREMENTS request attributes" or target.caption
            or target.maps or not source.section_id or source.section_id != target.section_id
            or last.number != first.number + 1 or not first.margin_numbers or not last.margin_numbers
            or any(e.uncertain or e.merge or e.related_ids or e.ownership != "section" or e.role != "target"
                   for e in (source, target)) or len(target.fragments) != 1):
        return False

    before, after = _fields(source.content), _fields(target.content)
    title = source.fragments[-1]
    box = target.fragments[0].bbox
    previous, following = first.margin_numbers[-1], last.margin_numbers[0]

    if (len(before) != 4 or len(after) != 4 or before[0] != ("Offset", "Field", "Size(bytes)", "Value")
            or tuple(r[:3] for r in before[1:]) != (("3", "Param2", "1"), ("4", "Nonce", "32"), ("36", "SlotIDParam", "1"))
            or after[0] != ("Bits", "Value", "Description") or tuple(r[:2] for r in after[1:]) != (
                ("0", "1"), ("0", "0"), ("[7:1]", "Reserved"))
            or not after[1][2].startswith("IftheRespondercangenerateasignature")
            or not re.fullmatch(r"[1-9][0-9]{2}", previous.raw_text) or following.raw_text != str(int(previous.raw_text) + 1)
            or box[1] > .2 * last.height or box[3] >= following.bbox[1] or title.bbox[1] < .6 * first.height
            or any(r.bbox[1] > title.bbox[1] and r.text.strip() for r in first.lines)
            or any(r.bbox[1] < box[1] and r.text.strip() for r in last.lines)):
        return False

    head = next(c for c in target.content.cells if (c.row, c.column) == (0, 0))

    return (bool(_page_columns(source, first, source.fragments[0].bbox)) and bool(_page_columns(target, last, box))
            and head.fragments[0].char_ids[:1] == (f"p{last.number}:c0",))


def _measurement_rows(title: str, before: tuple[tuple[str, ...], ...], after: tuple[tuple[str, ...], ...]) -> bool:
    """측정 요청의 고정 오프셋과 응답의 가변 길이 뒤 서명 위치를 식별한다."""

    if before[0] != ("Offset", "Field", "Size(bytes)", "Value"):
        return False

    if title == "GET_MEASUREMENTS request message format":
        return (len(before) == len(after) == 4 and before[2][-1] == "0xE0=GET_MEASUREMENTS"
                and tuple(r[:3] for r in before[1:] + after[1:]) == (
                    ("0", "SPDMVersion", "1"), ("1", "RequestResponseCode", "1"), ("2", "Param1", "1"),
                    ("3", "Param2", "1"), ("4", "Nonce", "32"), ("36", "SlotIDParam", "1"))
                and before[-1][-1].startswith("Requestattributes.") and after[1][-1].startswith("Measurementoperation."))

    return (title == "Successful MEASUREMENTS response message format" and len(before) == 11 and len(after) == 2
            and before[2][-1] == "0x60=MEASUREMENTS"
            and tuple(r[:3] for r in before[-3:]) == (
                ("8+L", "Nonce", "32"), ("40+L", "OpaqueLength", "2"), ("42+L", "OpaqueData", "OpaqueLength"))
            and after[1][:3] == ("42+L+OpaqueLength", "Signature", "S")
            and after[1][3].startswith("SignatureoftheGET_MEASUREMENTS"))


def responder_start(table: TableContent) -> bool:
    """Responder 기능 표가 바이트 0의 처음 세 비트와 해당 역할의 설명으로 시작하는지 본다."""
    rows = _fields(table)

    return (len(rows) == 4 and rows[0] == ("Byte", "Bit", "Field", "Value")
            and tuple(r[:3] for r in rows[1:]) == (("0", "0", "CACHE_CAP"), ("0", "1", "CERT_CAP"), ("0", "2", "CHAL_CAP"))
            and all(r[-1].startswith(("Ifset,theRespondershall", "Ifset,Respondershall")) for r in rows[1:]))


def message_continues(
    left: Element, right: Element, previous: LayoutPage, page: LayoutPage, end: Box, start: Box,
) -> bool:
    """같은 절의 메시지·기능 표가 쪽 아래 여백과 무관하게 인쇄 열과 필드 순서로 이어지는지 확인한다."""

    if (not left.caption or left.caption.marker or right.caption or right.merge or not left.section_id
            or left.section_id != right.section_id or previous.number + 1 != page.number
            or any(e.uncertain or e.related_ids or e.role != "target" or e.ownership != "section" for e in (left, right))
            or start[1] > .2 * page.height or end[3] < .6 * previous.height
            or any(r.text.strip() and r.bbox[1] > end[3] for r in previous.lines)
            or any(r.text.strip() and r.bbox[3] < start[1] for r in page.lines)):
        return False

    title = left.caption.text
    before, after = _fields(left.content), _fields(right.content)

    if not before or not after or before[0] != after[0] or any(not all(row) for row in before + after):
        return False

    if title == "Responder flag fields definitions":
        if (not responder_start(left.content) or len(after) != 7 or after[1][:3] != ("0", "4:3", "MEAS_CAP")
                or "oftheResponder." not in after[1][3] or after[-1][:3] != ("1", "1", "KEY_EX_CAP")):
            return False
    elif not _measurement_rows(title, before, after):
        return False

    columns = _page_columns(left, previous, end)
    following = _page_columns(right, page, start)

    return (bool(columns) and len(columns) == len(following)
            and all(abs(x - y) <= .001 for x, y in zip(columns, following)))
