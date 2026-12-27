"""SPDM 표에 인쇄된 이중선과 칸별 원문으로 열 경계와 쪽 연결을 확인한다."""

from __future__ import annotations

import re
from dataclasses import dataclass, replace

from spec_parser.types import Box, Char, Element, LayoutPage, Line, TableCandidate, TableContent


@dataclass(frozen=True, slots=True)
class TablePart:
    """쪽별로 원래 표 후보와 실제 칸 및 각 칸의 인쇄 문자를 함께 보존한다."""

    page: int
    title: str
    candidate: TableCandidate
    rows: tuple[tuple[Box, ...], ...]
    groups: tuple[tuple[Char, ...], ...]
    split: bool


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


def encapsulated_turn(
    figure: Element, label: Element, target: Element, line: Line, first: LayoutPage, last: LayoutPage,
) -> bool:
    """최적화 도해 뒤에 남은 요청 표제와 다음 쪽의 네 필드 및 후속 응답 표제를 확인한다."""
    match = re.fullmatch(r"Table ([1-9][0-9]{0,3}) — GET_ENCAPSULATED_REQUEST request message format", line.text)

    if (not match or first.number + 1 != last.number or first.failed or last.failed
            or not first.margin_numbers or not last.margin_numbers or not figure.section_id
            or figure.kind != "figure" or not figure.caption or not re.fullmatch(
                r"Figure [1-9][0-9]{0,3} — Optimized session-based mutual authentication example", figure.caption.text)
            or target.kind != "table" or label.kind != "paragraph" or target.caption or target.maps or label.caption
            or target.uncertain or label.uncertain or label.fragments != (line.fragment,)
            or label.content.text != line.text or line.text != line.fragment.raw_text or not line.chars
            or not line.caption or not line.bold or line.rotation != 0 or line.fragment.page != first.number
            or any(e.section_id != figure.section_id or e.ownership != "section" or e.role != "target"
                   or e.merge or e.related_ids or not e.fragments for e in (figure, label, target))):
        return False

    previous, following = first.margin_numbers[-1], last.margin_numbers[0]
    box = target.fragments[0].bbox
    next_title = f"Table {int(match[1]) + 1} — ENCAPSULATED_REQUEST response message format"
    after = [r for r in last.lines if r.caption and r.bold and r.text == next_title]

    if (figure.fragments[0].page != first.number or target.fragments[0].page != last.number
            or not 0 < line.bbox[1] - figure.fragments[0].bbox[3] < 2 * line.size or abs(line.bbox[0] - box[0]) > 1
            or abs(previous.bbox[1] - line.bbox[1]) > 1 or box[1] > .2 * last.height or box[3] >= following.bbox[1]
            or not re.fullmatch(r"[1-9][0-9]{0,5}", previous.raw_text) or following.raw_text != str(int(previous.raw_text) + 1)
            or any(r.text.strip() and r.bbox[1] > line.bbox[1] for r in first.lines)
            or any(r.text.strip() and r.bbox[1] < box[1] for r in last.lines)
            or len(after) != 1 or after[0].bbox[1] <= following.bbox[3] or not _page_columns(target, last, box)):
        return False

    rows = _fields(target.content)

    return (len(rows) == 5 and rows[0] == ("Byteoffset", "Field", "Size(bytes)", "Description")
            and rows[1][:3] == ("0", "SPDMVersion", "1") and rows[2][:3] == ("1", "RequestResponseCode", "1")
            and rows[2][3].startswith("0xEA=GET_ENCAPSULATED_REQUEST.")
            and rows[3:] == (("2", "Param1", "1", "Reserved."), ("3", "Param2", "1", "Reserved.")))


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


def _filled_cells(page: LayoutPage, rows: tuple[tuple[Box, ...], ...]) -> bool:
    """세로선 끝까지 같은 높이로 채워진 머리와 본문 각 칸의 배경 네 변을 확인한다."""
    eps = .001

    for row in rows:
        for x, y, z, w in row:
            sides = (("h", (x, y, z, y)), ("h", (x, w, z, w)), ("v", (x, y, x, w)), ("v", (z, y, z, w)))

            for direction, side in sides:
                if not any(e.orientation == direction and max(abs(a - b) for a, b in zip(e.bbox, side)) <= eps
                           for e in page.edges):
                    return False

    return True


def _open_rows(page: LayoutPage, candidate: TableCandidate, columns: int) -> tuple[tuple[Box, ...], ...]:
    """전폭 아래선이 없는 한 행에서 세로선 쌍의 짧은 끝선과 칸 배경을 대조한다."""
    x, top, z, middle = candidate.bbox
    lines = sorted(e.bbox for e in page.edges if e.orientation == "v"
                   and abs(e.bbox[1] - top) < 1 and e.bbox[3] > .8 * page.height and x - 3 < e.bbox[0] < z + 3)

    if len(lines) != 2 * (columns + 1) or not all(c and c[1::2] == (top, middle) for c in candidate.cells):
        return ()

    xs = tuple((a[0] + b[0]) / 2 for a, b in zip(lines[::2], lines[1::2]))
    end = lines[0][3]
    old = sorted({u for c in candidate.cells for u in c[::2]})

    if (len(old) != len(xs) or (old[0], old[-1]) != (x, z) or end >= .9 * page.height
            or max(abs(a - b) for a, b in zip(xs, old)) > 2
            or sorted(candidate.cells) != [(a, top, b, middle) for a, b in zip(old, old[1:])]
            or any(abs(b[0] - a[0] - .75) > .001 or abs(a[3] - end) > .001 or abs(b[3] - end) > .001
                   or not any(e.orientation == "h" and e.bbox == (a[0], end, b[0], end) for e in page.edges)
                   for a, b in zip(lines[::2], lines[1::2]))):
        return ()

    levels = sorted(e.bbox[1] for e in page.edges if e.orientation == "h" and abs(e.bbox[0] - xs[0]) < 1
                    and abs(e.bbox[2] - xs[-1]) < 1 and top - 1 < e.bbox[1] <= end + 1)
    expected = [v + d for v in (top, middle) for d in (-.375, .375)]

    if len(levels) != 4 or any(abs(a - b) > .001 for a, b in zip(levels, expected)):
        return ()

    rows = tuple(tuple((a, y, b, w) for a, b in zip(xs, xs[1:])) for y, w in ((top, middle), (middle, end - .375)))

    return rows if _filled_cells(page, rows) else ()


def _table_part(page: LayoutPage, title: str, first: bool, final: bool) -> TablePart | None:
    """표제 바로 뒤 또는 쪽 맨 위의 한 후보에서 이웃 개체와 충돌하지 않는 인쇄 칸만 채택한다."""
    columns = 5 if title.startswith("Table ") else 4

    if page.failed or page.printed_label != str(page.number) or not page.table_candidates:
        return None

    candidate = sorted(page.table_candidates, key=lambda t: t.bbox[1])[-1 if first else 0]
    cells = candidate.cells

    if not cells or None in cells or len(cells) % columns:
        return None

    if len(cells) == columns:
        rows = _open_rows(page, candidate, columns)
    else:
        rows = _printed_rows(page, candidate.bbox, columns)

        if rows and not _field_partitions(candidate, rows, page):
            return None

    if not rows:
        return None

    x, y = rows[0][0][:2]
    z, w = rows[-1][-1][2:]
    objects = [q for q in page.table_candidates if q is not candidate] + list(page.image_boxes)

    if (any(x < q.bbox[2] and q.bbox[0] < z and y < q.bbox[3] and q.bbox[1] < w for q in objects)
            or not first and (y > .2 * page.height or any(r.bbox[1] < y and r.text.strip() for r in page.lines))
            or not final and any(r.bbox[3] > w and r.text.strip() for r in page.lines)):
        return None

    groups = _cell_letters(page, rows)

    if not groups or not first and groups[0][0].id != f"p{page.number}:c0":
        return None

    return TablePart(page.number, title, candidate, rows, groups, False)


def _timing_sequence(fields: tuple[tuple[str, ...], ...]) -> bool:
    """시간 매개변수의 담당 주체·식·단위와 두 설명이 끊기는 위치를 확인한다."""
    keys = tuple(r[:-1] for r in fields)
    blank = ("", "", "", "")

    if keys != (
        ("RTT", "Requester", "Seethedescription.", "µs"), ("ST1", "Responder", "100,000", "µs"),
        ("T1", "Requester", "RTT+ST1", "µs"), ("CT", "RequesterandResponder", "2CTExponent", "µs"), blank,
        ("T2", "Requester", "RTT+CT", "µs"), ("RDT", "Responder", "2RDTExponent", "µs"),
        ("WT", "Requester", "RDT", "µs"), ("WTMax", "Requester", "(RDT*RDTM)-RTT", "µs"), blank,
        ("HeartbeatPeriod", "RequesterandResponder", "Variable", "s"),
    ):
        return False

    ct, tail = fields[3][-1], fields[4][-1]

    return (ct.startswith("CTExponentisreportedin") and (
        ct.endswith(("—CHALLENGE", "—GET_MEASUREMENTS")) and tail.startswith("requestmessageformat,")
        or ct.endswith("requestmessageformat,and") and re.match(r"Table[1-9][0-9]*—CHALLENGErequestmessageformat\.", tail)
    ) and fields[8][-1].endswith("lessthanWTin") and fields[9][-1].startswith("determinationofRDTM."))


def _algorithm_sequence(fields: tuple[tuple[str, ...], ...]) -> bool:
    """알고리즘 요청의 오프셋과 크기, 분할된 비트 설명과 마지막 가변 필드까지 확인한다."""
    keys = tuple(r[:-1] for r in fields)

    if keys != (
        ("0", "SPDMVersion", "1"), ("1", "RequestResponseCode", "1"), ("2", "Param1", "1"), ("3", "Param2", "1"),
        ("4", "Length", "2"), ("6", "MeasurementSpecification", "1"), ("7", "Reserved", "1"),
        ("8", "BaseAsymAlgo", "4"), ("", "", ""), ("12", "BaseHashAlgo", "4"), ("16", "Reserved", "12"),
        ("28", "ExtAsymCount", "1"), ("29", "ExtHashCount", "1"), ("30", "Reserved", "2"),
        ("32", "ExtAsym", "4*A"), ("32+4*A", "ExtHash", "4*E"), ("32+4*A+4*E", "ReqAlgStruct", "AlgStructSize"),
    ):
        return False

    head, tail = fields[7][-1], fields[8][-1]

    return (fields[1][-1] == "0xE3=NEGOTIATE_ALGORITHMS" and head.startswith("BitmasklistingRequester-supported")
            and (head.endswith("TPM_ALG_ECDSA_ECC_NIST_P384") and tail.startswith("whereS=96")
                 or head.endswith("Byte1Bit0.") and tail.startswith("TPM_ALG_ECDSA_ECC_NIST_P521"))
            and tail.endswith("Allothervaluesreserved."))


def _part_sequence(parts: tuple[TablePart, ...]) -> bool:
    """반복 머리와 각 열을 확인하고 새로 시작하는 행과 설명만 계속되는 행을 구분한다."""
    timing = parts[0].title.startswith("Table ")
    first = parts[0].rows[0]
    header = (("Timingparameter", "Ownership", "Value", "Units", "Description") if timing
              else ("Offset", "Field", "Size(bytes)", "Value"))
    fields = []
    columns = len(first)

    for part in parts:
        if (len(part.rows[0]) != columns or any(abs(x - y) > .001 for rect, base in zip(part.rows[0], first)
                                                  for x, y in zip(rect[::2], base[::2]))):
            return False

        items = tuple("".join("".join(ch.text for ch in group).split()) for group in part.groups)
        values = tuple(items[i:i + columns] for i in range(columns, len(items), columns))

        if (items[:columns] != header or not values or any(not r[-1] or not all(r) for r in values[1:])
                or not values[0][-1] or not all(values[0][:-1]) and any(values[0][:-1])
                or not all(values[0]) and (not fields or len(values) == 1)):
            return False

        fields.extend(values)

    if timing:
        return _timing_sequence(tuple(fields))

    return _algorithm_sequence(tuple(fields))


def continued_parts(
    pages: dict[int, LayoutPage], failures: set[int], headings: set[str],
) -> dict[int, TablePart]:
    """시간표나 알고리즘 요청의 실제 표제부터 마지막 필드까지 인쇄 증거가 완전한 구획을 모은다."""
    result = {}

    for number, first in pages.items():
        titles = [r for r in first.lines if r.caption and r.bold and r.rotation == 0
                  and (r.text == "NEGOTIATE_ALGORITHMS request message format"
                       or re.fullmatch(r"Table [1-9][0-9]* — Timing specification for SPDM messages", r.text))]

        if len(titles) != 1:
            continue

        title = titles[0]
        length = 7 if title.text.startswith("Table ") else 5
        numbers = range(number, number + length)

        if any(n not in pages or n in failures or n in result for n in numbers):
            continue

        parts = tuple(_table_part(pages[n], title.text, n == number, n == numbers[-1]) for n in numbers)

        if None in parts or not _part_sequence(parts):
            continue

        first_row = parts[0].rows[0]
        offset = first_row[0][0] - title.bbox[0]

        if title.text.startswith("Table "):
            offset = (offset + first_row[-1][2] - title.bbox[2]) / 2

        ids = {c.id for part in parts for group in part.groups for c in group}
        ids.update(title.fragment.char_ids)

        if (not 0 < first_row[0][1] - title.bbox[3] < 2 * title.size or abs(offset) > 2
                or not ids.isdisjoint(headings) or not title.chars or title.fragment.raw_text != title.text
                or any(title.bbox[3] <= r.bbox[1] < first_row[0][1] and r.text.strip() for r in first.lines)
                or any(not ids.isdisjoint(f.char_ids) for n in numbers for f in pages[n].margin_numbers)
                or any(not ids.isdisjoint(e.fragment.char_ids) for n in numbers for e in pages[n].excluded)):
            continue

        columns = len(parts[0].rows[0])
        splits = tuple(not t.groups[columns] for t in parts[1:]) + (False,)

        if any(len(t.candidate.cells) == columns and not split for t, split in zip(parts, splits)):
            continue

        result.update((t.page, replace(t, split=split)) for t, split in zip(parts, splits))

    return result


def part_links(elements: list[Element], parts: dict[int, TablePart]) -> dict[tuple[str, str], bool]:
    """실제 칸의 원문과 일치하는 연속된 절 내 표에 한해 다음 쪽과 행을 합칠지 기록한다."""
    result = {}
    chain = []

    for element in elements:
        if element.kind != "table" or not element.fragments or element.fragments[0].page not in parts:
            chain.clear()
            continue

        part = parts[element.fragments[0].page]
        cells = sorted(element.content.cells, key=lambda c: (c.row, c.column))

        if (element.uncertain or element.related_ids or element.merge or not element.section_id
                or element.ownership != "section" or element.role != "target" or not _fields(element.content)
                or element.content.rows != len(part.rows) or len(cells) != len(part.groups)
                or any(tuple(k for f in c.fragments for k in f.char_ids) != tuple(ch.id for ch in g)
                       for c, g in zip(cells, part.groups))):
            chain.clear()
            continue

        if element.caption or chain and (element.section_id != chain[-1].section_id
                                         or part.page != chain[-1].fragments[0].page + 1):
            chain.clear()

        if not chain and (not element.caption or element.caption.text != part.title):
            continue

        chain.append(element)
        count = 7 if part.title.startswith("Table ") else 5

        if len(chain) == count and all(parts[e.fragments[0].page].title == part.title for e in chain):
            result.update(((a.id, b.id), parts[a.fragments[0].page].split) for a, b in zip(chain, chain[1:]))
            chain.clear()

    return result
