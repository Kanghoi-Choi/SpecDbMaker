"""NVMe Base에서 인쇄 격자와 필드 원문을 대조한다."""

from __future__ import annotations

import re
from dataclasses import replace

from spec_parser.types import Box, Char, Edge, Element, LayoutPage, Line, TableCandidate, TableContent


def _printed_boxes(edges: tuple[Edge, ...]) -> tuple[Box, ...]:
    """닫힌 사각형을 그린 네 변을 원래 순서로 확인한다."""

    if len(edges) % 4:
        return ()

    boxes = []

    for i in range(0, len(edges), 4):
        top, bottom, left, right = edges[i:i + 4]
        x, y, z, _ = top.bbox
        w = bottom.bbox[1]

        expected = ((x, y, z, y), (x, w, z, w), (x, y, x, w), (z, y, z, w))

        if (x >= z or y >= w or (top.orientation, bottom.orientation, left.orientation, right.orientation)
                != ("h", "h", "v", "v") or any(abs(a - b) > 1e-9 for e, box in zip(edges[i:i + 4], expected)
                                                for a, b in zip(e.bbox, box))):
            return ()

        boxes.append((x, y, z, w))

    return tuple(boxes)


def _field_band(page: LayoutPage, title: Line) -> tuple[Box, ...]:
    """표제 바로 아래에서 높이 방향으로 이어지는 첫 인쇄 구획을 고른다."""

    start = title.bbox[3]
    spans = sorted((e.bbox[1], e.bbox[3]) for e in page.edges if e.bbox[3] >= start)

    if not spans or not 4 < spans[0][0] - start < 9:
        return ()

    top, end = spans[0]

    for y, w in spans:
        if y > end + .2:
            break

        end = max(end, w)

    if end - top > 160:
        return ()

    return _printed_boxes(tuple(e for e in page.edges if e.bbox[1] <= end and top <= e.bbox[3]))


def _field_axes(boxes: tuple[Box, ...]) -> tuple[tuple[float, ...], tuple[float, ...]] | None:
    """세 세로획과 가로획 두 개씩의 양끝을 맞춰 인쇄 중심선을 구한다."""

    vertical = sorted((b, a, c, d) for a, b, c, d in boxes if .45 <= c - a <= .8 and d - b > 9)
    horizontal = sorted((b, a, c, d) for a, b, c, d in boxes if .45 <= d - b <= .8 and c - a > 10)

    if len(vertical) not in (6, 9, 12) or len(horizontal) != 2 * (len(vertical) // 3 + 1):
        return None

    xs = tuple((a + c) / 2 for _, a, c, _ in vertical[:3])

    if xs[1] - xs[0] <= 30 or xs[2] - xs[1] <= 300:
        return None

    ys = []

    for i in range(0, len(horizontal), 2):
        first, second = sorted(horizontal[i:i + 2], key=lambda h: h[1])

        if abs(first[0] - second[0]) > .02 or abs(first[3] - second[3]) > .02:
            return None

        for (_, x, z, _), left, right in zip((first, second), xs, xs[1:]):
            if max(abs(x - left), abs(z - right)) > 1.2:
                return None

        ys.append((first[0] + first[3]) / 2)

    for i, (y, x, z, w) in enumerate(vertical):
        row, column = divmod(i, 3)

        if (abs((x + z) / 2 - xs[column]) > .02
                or max(abs(y - ys[row]), abs(w - ys[row + 1])) > .6):
            return None

    return xs, tuple(ys)


def _field_cells(boxes: tuple[Box, ...]) -> tuple[Box, ...]:
    """머리의 두 겹 배경과 격자 바깥의 추가 획을 대조한다."""

    axes = _field_axes(boxes)

    if axes is None:
        return ()

    xs, ys = axes

    for i, (x, y, z, w) in enumerate(boxes):
        if x < xs[0] - .6 or z > xs[-1] + .6 or y < ys[0] - .6 or w > ys[-1] + .6:
            return ()

        if i < 4:
            column, inset = divmod(i, 2)
            offsets = (x - xs[column], xs[column + 1] - z)

            if (min(z - x, w - y) <= 1 or max(abs(y - ys[0]), abs(w - ys[1])) > .6
                    or not all(5 <= gap <= 6 if inset else abs(gap) <= .6 for gap in offsets)):
                return ()
        elif not (z - x <= 1 and any(abs((x + z) / 2 - k) <= 1.2 for k in xs)
                  or w - y <= 1 and any(abs((y + w) / 2 - k) <= 1.2 for k in ys)):
            return ()

    return tuple((x, y, z, w) for x, z in zip(xs, xs[1:]) for y, w in zip(ys, ys[1:]))


def _field_names(name: str, values: tuple[str, ...]) -> bool:
    """표제와 행 순서에 따라 비트·바이트 범위 및 같은 행의 필드명을 대조한다."""

    header = "Bytes" if name.startswith("Reservation ") else "Bits"

    if values[:2] != (header, "Description"):
        return False

    if name in ("Fabric Zoning Receive (FZR) – Data Pointer", "Fabric Zoning Send (FZS) – Data Pointer"):
        rows = [("127:00", "Data Pointer (DPTR): ")]
    elif name == "Fabric Zoning Receive (FZR) – Command Dword 10":
        rows = [("31:00", "Zoning Data Key (ZDK): ")]
    elif name == "Boot Partition Log Specific Parameter Field":
        rows = [("08", "Boot Partition Identifier: ")]
    elif name == "Host Memory Buffer – Command Dword 15":
        rows = [("31:00", "Host Memory Descriptor List Entry Count (HMDLEC): ")]
    elif name == "Host Memory Buffer – Host Memory Buffer Descriptor Entry":
        if values[2:4] != ("127:96", "Reserved"):
            return False

        rows = [("127:96", "Reserved"), ("95:64", "Buffer Size (BSIZE): ")]

        if len(values) == 8:
            rows.append(("63:00", "Buffer Address (BADD): "))
    elif name in ("Reservation Acquire Data Structure", "Reservation Register Data Structure"):
        rows = [("07:00", "Current Reservation Key (CRKEY): ")]

        if name.startswith("Reservation Register"):
            rows.append(("15:08", "New Reservation Key (NRKEY): "))
        elif len(values) == 6:
            rows.append(("15:08", "Preempt Reservation Key (PRKEY): "))
    else:
        return False

    return len(values) == 2 + 2 * len(rows) and all(
        value == key and text.startswith(field) for (key, field), value, text in zip(rows, values[2::2], values[3::2]))


def _field_letters(
    page: LayoutPage, title: Line, cells: tuple[Box, ...], excluded: set[str],
) -> tuple[str, ...]:
    """표제부터 칸별 원문까지 번호가 끊기지 않고 열 순서가 맞는지 확인한다."""

    if (not title.chars or title.text != title.fragment.raw_text or title.text != "".join(t.text for t in title.chars)
            or title.fragment.char_ids != tuple(t.id for t in title.chars)):
        return ()

    chars = [t for line in page.lines if line is not title for t in line.chars
             if title.bbox[3] <= (t.bbox[1] + t.bbox[3]) / 2 <= cells[-1][3]]
    ordered: list[Char] = list(title.chars)
    values = []

    for x, y, z, w in sorted(cells, key=lambda c: (c[1], c[0])):
        group = sorted((t for t in chars for a, b, c, d in (t.bbox,) if x < (a + c) / 2 < z and y < (b + d) / 2 < w),
                       key=lambda t: (len(t.id), t.id))
        value = "".join(t.text for t in group).strip()

        if not value or len(values) < 2 and any("bold" not in t.font.lower() for t in group if t.text.strip()):
            return ()

        ordered.extend(group)
        values.append(value)

    first = re.fullmatch(rf"p{page.number}:c([0-9]+)", ordered[0].id)

    if (not first or len(ordered) != len(title.chars) + len(chars)
            or any(t.id in excluded or t.rotation != 0 or t.id != f"p{page.number}:c{i}"
                   for i, t in enumerate(ordered, int(first[1])))):
        return ()

    return tuple(values)


def _field_candidate(
    page: LayoutPage, title: Line, excluded: set[str],
) -> tuple[TableCandidate, TableCandidate | None] | None:
    """원래 표가 없거나 예약 키의 오른쪽 열만 검출된 경우에 한해 인쇄 칸을 돌려준다."""

    match = re.fullmatch(r"(Figure [1-9][0-9]{0,3}: )((?:Host Memory Buffer|Reservation|Fabric Zoning|Boot Partition) .+) ",
                         title.text)

    if (not match or not title.bold or title.rotation != 0
            or sum(line.text.startswith(match[1]) for line in page.lines) != 1):
        return None

    cells = _field_cells(_field_band(page, title))

    if not cells:
        return None

    x, y, z, w = box = cells[0][:2] + cells[-1][2:]
    others = [i.bbox for i in page.image_boxes]
    others.extend(l.bbox for l in page.lines if l is not title and re.match(r"Figure [0-9]+:", l.text))

    if (not x < title.bbox[0] < title.bbox[2] < z or abs(title.bbox[0] + title.bbox[2] - x - z) > 6
            or any(a <= z and x <= c and b <= w and title.bbox[1] <= d for a, b, c, d in others)
            or not _field_names(match[2], _field_letters(page, title, cells, excluded))):
        return None

    original = [t for t in page.table_candidates for a, b, c, d in (t.bbox,)
                if a <= z and x <= c and b <= w and title.bbox[1] <= d]

    if not original:
        return TableCandidate(box, cells), None

    right = cells[len(cells) // 2:]
    old = original[0]

    if (len(original) != 1 or not match[2].startswith("Reservation ") or len(old.cells) != len(right)
            or any(cell is None or any(abs(a - b) > gap for a, b, gap in zip(cell, ref, (.6, .6, 3, .6)))
                   for cell, ref in zip(old.cells, right)) or old.bbox != old.cells[0][:2] + old.cells[-1][2:]):
        return None

    return TableCandidate(box, cells), old


def ruled_fields(page: LayoutPage, excluded: set[str]) -> LayoutPage:
    """실제 두 열이 확인된 표만 조합용 사본에서 보완하고 내부의 잘못된 표제 표시를 없앤다."""

    if page.failed:
        return page

    changes = [pair for line in page.lines if line.caption and line.text.startswith("Figure ")
               if (pair := _field_candidate(page, line, excluded)) is not None]

    if not changes:
        return page

    tables = tuple(t for t, _ in changes)
    spans = sorted((t.bbox[1], t.bbox[3]) for t in tables)

    if any(w >= y for (_, w), (y, _) in zip(spans, spans[1:])):
        return page

    keep = tuple(t for t in page.table_candidates if all(t is not old for _, old in changes))
    lines = tuple(replace(l, caption=False) if l.caption and any(y < (l.bbox[1] + l.bbox[3]) / 2 < w
                                                               for y, w in spans) else l for l in page.lines)

    return replace(page, table_candidates=keep + tables, lines=lines)


def _complete_fields(name: str, values: tuple[str, ...]) -> bool:
    """독립적으로 끝나는 필드의 범위와 이름, 예약 형식의 값 순서를 확인한다."""

    if name == "Host Memory Buffer – Command Dword 11":
        return (values[:5] == ("Bits", "Description", "31:02", "Reserved", "01") and len(values) == 8
                and values[5].startswith("Memory Return (MR): ") and values[6] == "00"
                and values[7].startswith("Enable Host Memory (EHM): "))

    if name == "Host Memory Buffer – Command Dword 12":
        return (values[:3] == ("Bits", "Description", "31:00") and len(values) == 4
                and values[3].startswith("Host Memory Buffer Size (HSIZE): "))

    if name == "Host Memory Buffer – Command Dword 13":
        return (values[:3] == ("Bits", "Description", "31:00") and len(values) == 4
                and values[3].startswith("Host Memory Descriptor List Lower Address (HMDLLA): "))

    if name == "Reservation Acquire Data Structure":
        return len(values) == 6 and _field_names(name, values)

    if name == "Reservation Type Encoding":
        return (values[::2] == ("Value", "0h", "1h", "2h", "3h", "4h", "5h", "6h", "7h to FFh")
                and values[1:6:2] == ("Description", "Reserved", "Write Exclusive Reservation")
                and values[-1] == "Reserved")

    return False


def _numbered_fields(table: Element, page: int) -> tuple[int, str] | None:
    """별개의 표를 시작하는 번호와 머리, 필드 순서를 함께 확인한다."""

    if (table.kind != "table" or table.ownership != "section" or table.uncertain or table.merge
            or table.related_ids or not table.caption or table.caption.marker or len(table.fragments) != 2):
        return None

    body, title = table.fragments
    content = table.content
    match = re.fullmatch(r"Figure ([1-9][0-9]{0,3}): (.+) ", table.caption.text)

    if (not match or body.role != "evidence" or title.role != "caption" or title.raw_text != table.caption.text
            or len(title.char_ids) != len(title.raw_text) or not 0 <= body.bbox[1] - title.bbox[3] <= 10
            or body.page != page or title.page != page or body.rotation is not None or title.rotation != 0
            or body.char_ids or body.raw_text
            or content.columns != 2 or content.header_rows != (0,) or len(content.cells) != 2 * content.rows):
        return None

    if any((c.row, c.column) != divmod(i, 2) or c.rowspan != 1 or c.colspan != 1 or c.nested_table_ids
           or c.value_state != "present" or not c.text.strip() for i, c in enumerate(content.cells)):
        return None

    values = tuple(c.text.strip() for c in content.cells)
    name = match[2].replace("Buffer–", "Buffer –")

    return (int(match[1]), name) if _complete_fields(name, values) else None


def separate_fields(left: Element, right: Element, page: int) -> bool:
    """연속된 번호로 새 범위가 시작되는 두 독립 표를 구별한다."""

    if not left.section_id or left.section_id != right.section_id:
        return False

    first = _numbered_fields(left, page)
    second = _numbered_fields(right, page + 1)

    if not first or not second or first[0] + 1 != second[0]:
        return False

    return (first[1], second[1]) in (
        ("Host Memory Buffer – Command Dword 11", "Host Memory Buffer – Command Dword 12"),
        ("Host Memory Buffer – Command Dword 12", "Host Memory Buffer – Command Dword 13"),
        ("Reservation Acquire Data Structure", "Reservation Type Encoding"),
    )


def _speed_start(cells: tuple[Box, ...], split: float, edges: tuple[Edge, ...]) -> float | None:
    """회전 속도 값 표의 다섯 행에 공통인 왼쪽 겹선과 가로 접점을 확인한다."""

    if len(cells) != 10 or len(set(cells)) != 10:
        return None

    old = min(c[0] for c in cells)
    column = sorted(c for c in cells if c[0] == old)

    if not 6 + 1e-9 < old - split < 6.2 - 1e-9 or len(column) != 5:
        return None

    if (len({c[2] for c in column}) != 1 or any(c[1] >= c[3] for c in column)
            or any(a[3] != b[1] for a, b in zip(column, column[1:]))):
        return None

    left = None

    for _, y, z, w in column:
        sides = {x for e in edges for x, b, a, d in (e.bbox,)
                 if e.orientation == "v" and x == a and abs(x - old) < 1 - 1e-9
                 and abs(b - y) < .6 - 1e-9 and abs(d - w) < .6 - 1e-9}

        if len(sides) != 2:
            return None

        a, b = sorted(sides)

        if (abs(b - a - .48) > .01 + 1e-9 or left is not None and left != (a, b)
                or not 5.5 + 1e-9 < (a + b) / 2 - split < 5.8 - 1e-9):
            return None

        for boundary in (y, w):
            if not any(e.orientation == "h" and abs(x - b) < .02 - 1e-9 and abs(c - z) < 1 - 1e-9
                       and abs(t - boundary) < .6 - 1e-9 and t == d for e in edges for x, t, c, d in (e.bbox,)):
                return None

        left = a, b

    return sum(left) / 2 if left else None


def _speed_space(page: LayoutPage, cell: Box, limit: float, char: Char) -> bool:
    """검출 경계를 가로지르는 Spinup Count 줄 끝의 수평 공백을 다음 줄과 함께 대조한다."""

    x, y, z, w = cell
    a, b, c, d = char.bbox

    if (char.text != " " or char.rotation != 0 or not x + 1e-9 < a < z - 1e-9 or not z + 1e-9 < c < limit - 1e-9
            or not y + 1e-9 < b < d < w - 1e-9 or not -1e-9 <= (a + c) / 2 - z < .05 - 1e-9):
        return False

    parts = sorted((t for line in page.lines for t in line.chars for u, v, r, s in (t.bbox,)
                    if x < (u + r) / 2 < limit and y < (v + s) / 2 < w), key=lambda t: (len(t.id), t.id))
    text = "".join(t.text for t in parts)
    prefix = "Spinup Count: "
    end = "If the Spinup Count is less than FFFFFFFFh,"
    after = "then the controller shall increment this count"

    if not text.startswith(prefix) or text.count(end + " " + after) != 1 or len(text) != len(parts):
        return False

    i = text.index(end) + len(end)
    before, current, following = parts[i - 1:i + 2]
    first = re.fullmatch(rf"p{page.number}:c([0-9]+)", parts[0].id)

    return (current == char and first is not None
            and all(t.rotation == 0 and t.id == f"p{page.number}:c{n}" for n, t in enumerate(parts, int(first[1])))
            and before.bbox[1::2] == (b, d) and abs(before.bbox[2] - a) < .2 - 1e-9
            and abs(following.bbox[0] - x - 5.4) < .2 - 1e-9 and 1e-9 < following.bbox[1] - d < 2 - 1e-9)


def speed_columns(
    page: LayoutPage, table: TableCandidate, excluded: set[str],
) -> tuple[tuple[Box, ...], Char | None] | None:
    """회전식 매체 정보 로그 표의 안쪽 왼쪽 경계와 바깥 마지막 설명의 공백을 대조한다."""

    cells = tuple(c for c in table.cells if c is not None)
    x, y, z, w = table.bbox
    labels = [l for l in page.lines if l.caption and l.bold and 7 + 1e-9 < y - l.bbox[3] < 9 - 1e-9
              and re.fullmatch(r"Figure [1-9][0-9]{0,3}: Rotational Media Information Log Page ", l.text)]

    if (len(cells) != 22 or len(table.cells) != 22 or len(labels) != 1 or page.failed
            or table not in page.table_candidates or not labels[0].chars or labels[0].rotation != 0
            or labels[0].text != labels[0].fragment.raw_text or labels[0].text != "".join(t.text for t in labels[0].chars)
            or labels[0].fragment.char_ids != tuple(t.id for t in labels[0].chars)
            or any(t.id in excluded for t in labels[0].chars) or not x < labels[0].bbox[0] < labels[0].bbox[2] < z):
        return None

    if any(t.id in excluded for l in page.lines for t in l.chars for a, b, c, d in (t.bbox,)
           if x <= (a + c) / 2 < z + 5 - 1e-9 and y <= (b + d) / 2 <= w):
        return None

    split = cells[0][2]
    left = _speed_start(cells[12:], split, page.edges)
    last = cells[11]

    if left is None or (last[0], last[2], last[3]) != (split, z, w):
        return None

    keys = tuple("".join(t.text for line in page.lines for t in line.chars for a, b, c, d in (t.bbox,)
                         if x < (a + c) / 2 < split and top < (b + d) / 2 < bottom).strip()
                 for _, top, _, bottom in cells[:6])

    if keys != ("Bytes", "1:0", "3:2", "5:4", "7:6", "11:8"):
        return None

    old = min(c[0] for c in cells[12:])
    inner = tuple((left if a == old else a, b, c, d) for a, b, c, d in cells[12:])
    extra = [t for line in page.lines for t in line.chars for a, b, c, d in (t.bbox,)
             if z - 1e-9 <= (a + c) / 2 < z + 5 - 1e-9 and y < (b + d) / 2 < w]

    if extra and (len(extra) != 1 or extra[0].id in excluded or not _speed_space(page, last, z + 3, extra[0])):
        return None

    return cells[:12] + inner, extra[0] if extra else None


def _limit_columns(table: TableCandidate, tail: tuple[TableCandidate, ...]) -> tuple[TableCandidate, ...]:
    """위쪽 24칸과 아래쪽 9칸·10칸이 공유하는 열과 상태 행을 대조한다."""

    if (len(table.cells) != 24 or tuple(len(t.cells) for t in tail) != (9, 10)
            or any(c is None for t in (table, *tail) for c in t.cells)):
        return ()

    xs = sorted({x for c in table.cells for x in c[::2]})
    ys = sorted({y for c in table.cells for y in c[1::2]})
    ux = sorted({x for t in tail for c in t.cells for x in c[::2]})
    vs = sorted({y for t in tail for c in t.cells for y in c[1::2]})

    if (len(xs) != 9 or len(ux) != 9 or len(ys) != 7 or len(vs) != 5 or table.bbox != (xs[0], ys[0], xs[8], ys[6])
            or any(abs(a - b) > .01 for a, b in zip(xs, ux))
            or tail[0].bbox != (ux[0], vs[0], ux[3], vs[4]) or tail[1].bbox != (ux[4], vs[0], ux[8], vs[4])
            or any(abs(b - a - width) > .5 for a, b, width in zip(xs, xs[1:], (45, 54, 54, 126, 54, 45, 68, 44)))
            or not 31 < ys[1] - ys[0] < 32 or not 33 < ys[3] - ys[2] < 34
            or any(not 10 < b - a < 12 for a, b in zip(ys, ys[1:]) if a != ys[0] and a != ys[2])
            or any(not 10 < b - a < 12 for a, b in zip(vs, vs[1:]))):
        return ()

    upper = [(0, 0, 8, 1), (4, 1, 8, 2)]
    upper.extend((j, 1, j + 1, 3) for j in range(3))
    upper.extend((j, 2, j + 1, 3) for j in range(4, 8))
    upper.extend((j, 3, j + 1, 6) for j in (2, 6, 7))
    upper.extend((j, i, j + 1, i + 1) for i in range(3, 6) for j in (0, 1, 4, 5))
    lower = [(j, 0, j + 1, 4) for j in (2, 6, 7)]
    lower.extend((j, i, j + 1, i + 1) for i in range(4) for j in (0, 1, 4, 5))
    first = {(xs[a], ys[b], xs[c], ys[d]) for a, b, c, d in upper}
    last = {(ux[a], vs[b], ux[c], vs[d]) for a, b, c, d in lower}

    if (set(table.cells) != first or set(tail[0].cells) != {c for c in last if c[2] <= ux[3]}
            or set(tail[1].cells) != {c for c in last if c[0] >= ux[4]}):
        return ()

    first.add((xs[3], ys[1], xs[4], ys[6]))
    last.add((ux[3], vs[0], ux[4], vs[4]))

    return (TableCandidate(table.bbox, tuple(sorted(first, key=lambda c: (c[1], c[0])))),
            TableCandidate((ux[0], vs[0], ux[8], vs[4]), tuple(sorted(last, key=lambda c: (c[1], c[0])))))


def _limit_middle(page: LayoutPage, box: Box, head: bool) -> bool:
    """위쪽 설정 세 줄과 아래쪽 빈 중앙 열의 실제 사각형을 확인한다."""

    x, y, z, w = box
    frames = []

    for i, edge in enumerate(page.edges):
        a, b, c, d = edge.bbox

        if not (edge.orientation == "h" and x - .5 < a < x + 6 and z - 6 < c < z + .5 and y - .5 < b < w):
            continue

        rect = page.edges[i:i + 4]

        if len(rect) == 4 and (printed := _printed_boxes(rect)) and 9 < printed[0][3] - b <= w - y + .5:
            frames.append(printed[0])

    if head:
        if len(frames) != 4 or max(abs(a - b) for a, b in zip(box, frames[0])) > .4:
            return False

        lines = frames[1:]

        return (21 < lines[0][1] - y < 23 and 21 < w - lines[-1][3] < 23
                and all(10 < d - b < 12 and max(abs(a - x - 5.4), abs(c - z + 5.4)) < .1 for a, b, c, d in lines)
                and all(abs(a[3] - b[1]) < .01 for a, b in zip(lines, lines[1:])))

    return (len(frames) == 4 and 0 < frames[0][1] - y < .5 and 0 < w - frames[-1][3] < .5
            and all(10 < d - b < 12 and max(abs(a - x), abs(c - z)) < .4 for a, b, c, d in frames)
            and all(0 < a[3] - b[1] < .1 for a, b in zip(frames, frames[1:])))


def _limit_part(
    page: LayoutPage, grid: TableCandidate, excluded: set[str], head: bool,
) -> tuple[Char, ...]:
    """전력 설정과 상태 값, 비어 있는 열이 원문에 놓인 순서대로 각 칸에 한 번씩 들어가는지 확인한다."""

    x, y, z, w = grid.bbox
    chars = tuple(sorted((t for l in page.lines for t in l.chars if y < (t.bbox[1] + t.bbox[3]) / 2 < w),
                         key=lambda t: (len(t.id), t.id)))

    if (not chars or any(t.id in excluded or t.rotation != 0 or t.font not in ("ArialMT", "Arial-BoldMT")
                         or len(t.text) != 1 for t in chars)
            or any(a < z and x < c and b < w and y < d for i in page.image_boxes for a, b, c, d in (i.bbox,))):
        return ()

    if head:
        values = ("Case 1: Set Power Limit to 16W", "Power State", "Maximum Power (MP)", "Default Value1",
                  "Host sets Power Limit Value: PLV = 16W", "Power Limit Impact", "Change", "Result MP",
                  "Maximum Unlimited Power (MUP)", "Default Value1", "0", "25W", "PS1", "25W", "15W", "25W",
                  "PS0", "1", "18W", "18W", "10W", "2", "18W", "18W", "8W")
    else:
        values = ("3", "15W", "", "", "15W", "5W", "", "", "4", "10W", "10W", "N/A",
                  "5", "8W", "8W", "N/A", "6", "5W", "5W", "N/A")

    if len(grid.cells) != len(values) or not _limit_middle(page, grid.cells[4 if head else 3], head):
        return ()

    seen = []

    for index, ((a, b, c, d), value) in enumerate(zip(grid.cells, values)):
        group = [t for t in chars if a < t.bbox[0] < t.bbox[2] < c and b < (t.bbox[1] + t.bbox[3]) / 2 < d]

        if ("".join(t.text for t in group) != (value + " " if value else "")
                or head and index < 10 and any(t.font != "Arial-BoldMT" and t.text not in (" ", "=") for t in group)):
            return ()

        seen.extend(group)

    return chars if tuple(seen) == chars else ()


def _limit_neighbors(
    left: LayoutPage, right: LayoutPage, title: Line, end: float, excluded: set[str],
) -> bool:
    """앞의 첫 예시와 다음 쪽의 별도 주석 및 두 번째 표제를 대조한다."""

    number = re.fullmatch(r"Figure ([1-9][0-9]{0,3}): First Example of Controller Power Limit Effects ", title.text)

    if not number or not title.caption or not title.bold or title.rotation != 0 or title not in left.lines:
        return False

    label = f"Figure {int(number[1]) + 1}: Second Example of Controller Power Limit Effects "
    following = [l for l in right.lines if l.caption and l.bold and l.text == label]
    notes = sorted((l for l in right.lines if end <= l.bbox[1] < end + 22), key=lambda l: l.bbox[1])
    note = "1. The default value (for this example) of the Power Management feature (02h). "

    for page, rows in ((left, (title,)), (right, (*notes, *following))):
        index = -1

        for row in rows:
            start = re.fullmatch(rf"p{page.number}:c([0-9]+)", row.chars[0].id) if row.chars else None

            if (not start or int(start[1]) <= index
                    or any(c.id != f"p{page.number}:c{i}" for i, c in enumerate(row.chars, int(start[1])))):
                return False

            index = int(start[1]) + len(row.chars) - 1

    return (len(following) == 1 and len(notes) == 2 and (notes[0].text, notes[1].text) == ("Notes: ", note)
            and 0 < notes[0].bbox[1] - end < 3 and notes[1].bbox[3] < following[0].bbox[1]
            and all(row.rotation == 0 and all(c.rotation == 0 and c.id not in excluded for c in row.chars)
                    and row.text == row.fragment.raw_text and row.text == "".join(c.text for c in row.chars)
                    and row.fragment.char_ids == tuple(c.id for c in row.chars) for row in (title, *notes, *following)))


def limit_parts(
    left: LayoutPage, right: LayoutPage, title: Line, excluded: set[str],
) -> tuple[TableCandidate, ...]:
    """전력 제한 첫 예시에서 상태 0~2와 3~6이 갈라진 두 쪽의 칸을 묶는다."""

    if (left.failed or right.failed or left.number + 1 != right.number or left.height != right.height
            or left.width != right.width or not title.chars or title.bbox[1] < .7 * left.height):
        return ()

    head = [t for t in left.table_candidates if t.bbox[3] > title.bbox[1]]
    tail = tuple(sorted((t for t in right.table_candidates if t.bbox[1] < .2 * right.height), key=lambda t: t.bbox))

    if len(head) != 1 or len(tail) != 2:
        return ()

    x, y, z, w = head[0].bbox

    if (not 8 < y - title.bbox[3] < 10 or not x < title.bbox[0] < title.bbox[2] < z or w < .85 * left.height
            or tail[0].bbox[1] > .12 * right.height or tail[0].bbox[3] > .2 * right.height
            or not _limit_neighbors(left, right, title, tail[0].bbox[3], excluded)):
        return ()

    pair = _limit_columns(head[0], tail)

    if not pair:
        return ()

    first = _limit_part(left, pair[0], excluded, True)
    last = _limit_part(right, pair[1], excluded, False)

    if not first or not last or any(t.font != "Arial-BoldMT" for t in title.chars):
        return ()

    for page, chars in ((left, title.chars + first), (right, last)):
        start = re.fullmatch(rf"p{page.number}:c([0-9]+)", chars[0].id)

        if not start or any(c.id != f"p{page.number}:c{i}" for i, c in enumerate(chars, int(start[1]))):
            return ()

    return pair


def limit_rows(first: TableContent, last: TableContent) -> TableContent | None:
    """다음 쪽의 비어 있는 세로 범위를 앞쪽 네 칸에 연결하고 상태별 네 열만 추가한다."""

    if (first.columns != 8 or last.columns != 8 or first.rows != 6 or last.rows != 4
            or len(first.cells) != 25 or len(last.cells) != 20 or last.header_rows
            or any(c.value_state == "unread" or c.nested_table_ids for c in first.cells + last.cells)):
        return None

    joined = (2, 3, 6, 7)

    for table in (first, last):
        if (any(not 0 <= c.row < c.row + c.rowspan <= table.rows
                or not 0 <= c.column < c.column + c.colspan <= table.columns for c in table.cells)
                or table.cells != tuple(sorted(table.cells, key=lambda c: (c.row, c.column)))):
            return None

        slots = [(i, j) for c in table.cells for i in range(c.row, c.row + c.rowspan)
                 for j in range(c.column, c.column + c.colspan)]

        if (sorted(slots) != [(i, j) for i in range(table.rows) for j in range(table.columns)]
                or any(c.value_state != "present" or not c.text or not c.text.strip() for c in table.cells
                       if table is first or c.column not in joined)):
            return None
    blank = [c for c in last.cells if c.column in joined]
    upper = [c for c in first.cells if c.column in joined and c.row + c.rowspan == first.rows]

    if (sorted(c.column for c in blank) != list(joined) or sorted(c.column for c in upper) != list(joined)
            or any(c.row or c.rowspan != 4 or c.colspan != 1 or c.value_state != "empty"
                   or c.text != "" or c.fragments or c.maps
                   for c in blank)
            or any(c.row != (1 if c.column == 3 else 3) or c.colspan != 1 or c.value_state != "present" for c in upper)):
        return None

    cells = tuple(replace(c, rowspan=c.rowspan + 4) if c in upper else c for c in first.cells)
    cells += tuple(replace(c, row=c.row + first.rows) for c in last.cells if c.column not in joined)

    return TableContent(10, 8, first.header_rows, cells)


def _frame_bars(page: LayoutPage, box: Box) -> tuple[Box, ...]:
    """표 주변에서 가는 인쇄선의 네 변을 각각 확인한다."""

    x, y, z, w = box
    bars = []

    for i, edge in enumerate(page.edges):
        a, b, c, _ = edge.bbox

        if (edge.orientation != "h" or i + 4 > len(page.edges) or not x - 2 < a < c < z + 2
                or not y - 2 < b < w + 2 or page.edges[i + 1].orientation != "h"):
            continue

        height = page.edges[i + 1].bbox[1] - b

        if not (.46 < c - a < .745 and height > 8
                or .46 < height < .745 and (c - a > 8 or .46 < c - a < .745)):
            continue

        rectangles = _printed_boxes(page.edges[i:i + 4])

        if rectangles and rectangles[0][3] < w + 2:
            bars.append(rectangles[0])

    return tuple(bars)


def _frame_edge(bars: tuple[Box, ...], x: float, y: float, z: float) -> bool:
    """인쇄된 가로선들이 두 세로선의 중심 사이를 빈틈없이 잇는지 확인한다."""

    end = x

    for a, b, c, d in bars:
        if abs((b + d) / 2 - y) > .025 or c <= end:
            continue

        if a - end > (1.1 if end == x else .75) + 1e-9:
            return False

        end = c

        if end >= z - .5:
            return True

    return False


def _frame_row(
    strokes: tuple[Box, ...], horizontal: tuple[Box, ...], *, mixed: bool = False,
) -> tuple[Box, ...]:
    """같은 높이로 놓인 세로선의 중심에서 각 칸의 양쪽 끝과 위아래 접점을 구한다."""

    if len(strokes) < 2:
        return ()

    x, y, z, w = strokes[0]
    widths = (.48, .72, .72, .48) if mixed else (z - x,) * len(strokes)
    levels = []

    for side, edge in ((3, y), (1, w)):
        # 세로선 두께 대신 그 끝에 맞닿은 실제 가로선의 중심을 사용한다.
        heights = {round((bar[1] + bar[3]) / 2, 3) for bar in horizontal
                   if abs(bar[side] - edge) < .025 and bar[2] - bar[0] > 8 and abs(bar[0] - x) < 2}

        if len(heights) != 1:
            return ()

        levels.append(heights.pop())

    top, bottom = levels
    xs = tuple(round((a + c) / 2, 3) for a, b, c, d in strokes)

    if (len(widths) != len(strokes)
            or any(max(abs(c - a - width), abs(b - y), abs(d - w)) > .025 + (1e-9 if mixed else 0)
                   for (a, b, c, d), width in zip(strokes, widths))
            or any(b - a < 10 for a, b in zip(xs, xs[1:]))
            or not all(_frame_edge(horizontal, xs[0], h, xs[-1]) for h in (top, bottom))):
        return ()

    return tuple((a, top, b, bottom) for a, b in zip(xs, xs[1:]))


def _frame_contact(
    page: LayoutPage, strokes: tuple[Box, ...], horizontal: tuple[Box, ...], *, mixed: bool = False,
) -> tuple[Box, ...]:
    """가로선 끝과 각 세로선 사이를 채운 짧은 인쇄 조각을 하나씩 확인한다."""

    if mixed:
        widths = (.48, .72, .72, .48)

        if len(strokes) != 4 or any(abs(c - a - width) > .002 + 1e-9 for (a, _, c, _), width in zip(strokes, widths)):
            return ()
    elif len(strokes) not in (2, 3, 4, 6) or any(abs(c - a - .72) > .001 for a, _, c, _ in strokes):
        return ()

    x, y = strokes[0][:2]
    ends = {round(d, 3) for a, b, c, d in horizontal if c - a > 8 and abs(x - a) < 2 and abs(y - d - .06) < .003}

    if len(ends) != 1:
        return ()

    top = ends.pop()
    joints = []

    for i, edge in enumerate(page.edges):
        a, b, c, _ = edge.bbox

        if (edge.orientation != "h" or not y - .79 < b < y
                or (min(abs(c - a - u) for u in (.48, .72)) > .002 + 1e-9 if mixed else abs(c - a - .72) > .001)):
            continue

        rectangle = _printed_boxes(page.edges[i:i + 4])

        if not rectangle:
            continue

        d = rectangle[0][3]

        if abs(d - y) < .002 and min(abs(b - top), abs(b + .72 - top)) < .003:
            joints.append((a, c))

    if any(sum(abs(a - u) < .002 and abs(c - v) < .002 for u, v in joints) != 1 for a, _, c, _ in strokes):
        return ()

    joined = tuple((a, top, c, d) for a, b, c, d in strokes)

    return _frame_row(joined, horizontal, mixed=mixed)


def framed_tables(page: LayoutPage, box: Box, *, lba: bool = False) -> tuple[TableCandidate, ...]:
    """연속된 행을 바깥 두 세로선에 따라 묶고 안쪽 표는 따로 둔다."""

    bars = _frame_bars(page, box)
    horizontal = tuple(sorted(b for b in bars if b[3] - b[1] < .745))
    bands = {}

    for bar in bars:
        if bar[3] - bar[1] > 8:
            bands.setdefault((round(bar[1], 3), round(bar[3], 3)), []).append(bar)

    grids = []

    for band in sorted(bands):
        strokes = tuple(sorted(bands[band]))

        if len(strokes) == 1:
            continue

        mixed = lba and len(strokes) == 4
        row = _frame_row(strokes, horizontal, mixed=mixed) or _frame_contact(page, strokes, horizontal, mixed=mixed)

        if not row:
            return ()

        x, y = row[0][:2]
        z, w = row[-1][2:]
        previous = [q for q in grids if (x, z) == q.bbox[::2] and abs(q.bbox[3] - y) < .025]

        if len(previous) > 1:
            return ()

        if previous:
            prior = previous[0]
            grids.remove(prior)
            y = prior.bbox[1]
            row = prior.cells + tuple((a, prior.bbox[3], c, d) for a, b, c, d in row)

        grids.append(TableCandidate((x, y, z, w), row))

    return tuple(sorted(grids, key=lambda q: (q.bbox[0], q.bbox[1])))


def framed_chars(
    page: LayoutPage, title: Line, grid: TableCandidate, excluded: set[str],
) -> tuple[Char, ...]:
    """표제와 본체 사이의 간격, 글자 방향, 실제 원문 문자 ID의 연속성을 확인한다."""

    x, y, z, w = grid.bbox

    gap = y - title.bbox[3]
    compact = (title.text.endswith((": Identify – Identify Controller Data Structure ",
                                    ": Identify – Identify Controller Data Structure, I/O Command Set Independent "))
               and (4.64 < gap < 4.82 or 6.36 < gap < 6.48))
    compact_log = (title.text.endswith((": Get Log Page – Endurance Group Log (Log Identifier 09h) ",
                                       ": Get Log Page – Predictable Latency Per NVM Set Log "))
                   and (4.54 < gap < 4.67 or 6.27 < gap < 6.30))
    compact_ana = (title.text.endswith(": ANA Group Descriptor format ")
                   and (4.55 + 1e-9 < gap < 4.67 - 1e-9 or 6.27 + 1e-9 < gap < 6.33 - 1e-9))
    compact_lock = (title.text.endswith(": Get Log Page – Command and Feature Lockdown Log ")
                    and 6.42 + 1e-9 < gap < 6.44 - 1e-9)
    compact_nid = (title.text.endswith(": Identify – Namespace Identification Descriptor ")
                   and (4.55 + 1e-9 < gap < 4.65 - 1e-9 or 6.27 + 1e-9 < gap < 6.37 - 1e-9))

    if (page.failed or not title.caption or not title.bold or title.rotation != 0
            or not title.chars or not (7 < gap < 9 or compact or compact_log or compact_ana or compact_lock
                                       or compact_nid)
            or not x < title.bbox[0] < title.bbox[2] < z
            or not re.fullmatch(r"Figure [1-9][0-9]{0,3}: .+ ", title.text)
            or not title.text == title.fragment.raw_text == "".join(c.text for c in title.chars)
            or title.fragment.char_ids != tuple(c.id for c in title.chars)
            or any(i.bbox[0] <= z and x <= i.bbox[2] and i.bbox[1] <= w and title.bbox[1] <= i.bbox[3]
                   for i in page.image_boxes)):
        return ()

    body = tuple(sorted((c for l in page.lines for c in l.chars for a, b, h, k in (c.bbox,)
                         if x <= (a + h) / 2 <= z and y <= (b + k) / 2 <= w), key=lambda c: (len(c.id), c.id)))
    start = re.fullmatch(rf"p{page.number}:c([0-9]+)", title.chars[0].id)

    if (not start or not body or any(c.id != f"p{page.number}:c{i}" or c.id in excluded
                                   or c.rotation != 0 or len(c.text) != 1
                                   for i, c in enumerate(title.chars + body, int(start[1])))):
        return ()

    return body


def framed_values(grid: TableCandidate, chars: tuple[Char, ...]) -> tuple[str, ...]:
    """안표의 문자도 포함한 칸별 원문이 행 우선으로 한 번씩 이어지는지 본다."""

    x, y, z, w = grid.bbox
    inside = tuple(c for c in chars for a, b, h, k in (c.bbox,) if x <= (a + h) / 2 <= z and y <= (b + k) / 2 <= w)
    selected = []
    values = []

    for left, top, right, bottom in grid.cells:
        group = [c for c in inside for a, b, h, k in (c.bbox,)
                 if left < (a + h) / 2 < right and top < (b + k) / 2 < bottom]
        values.append("".join(c.text for c in group))
        selected.extend(group)

    return tuple(values) if inside and tuple(selected) == inside else ()


def _inset_positions(originals: tuple[TableCandidate, ...], grids: tuple[TableCandidate, ...]) -> bool:
    """검출된 조각의 양끝을 인쇄 격자의 해당 행·열과 대조한다."""

    outer, mid, child = grids[0], grids[1], grids[-1]
    expected = [outer.bbox]

    if len(grids) == 6:
        second, last, success = grids[2:5]

        if len(originals) == 4:
            expected.extend((mid.bbox, success.bbox, child.bbox))
        else:
            expected.extend(((*second.cells[2][:2], *second.cells[5][2:]),
                             (*last.cells[2][:2], *last.cells[3][2:]),
                             (*success.bbox[:2], *success.cells[7][2:]), child.bbox))
    elif len(originals) == 3:
        expected.extend((mid.bbox, (*child.cells[1][:2], *child.bbox[2:])))
    elif len(grids) == 4:
        expected.append(child.bbox)
    else:
        expected.append(mid.bbox)

    return all(max(abs(a - b) for a, b in zip(t.bbox, bounds)) < 3.5
               and all(t.bbox[0] <= x < z <= t.bbox[2] and t.bbox[1] <= y < w <= t.bbox[3] for x, y, z, w in t.cells)
               for t, bounds in zip(originals, expected, strict=True))


def _inset_shape(
    name: str, originals: tuple[TableCandidate, ...], grids: tuple[TableCandidate, ...],
) -> bool:
    """겹쳐 추출된 후보와 인쇄된 표의 개수, 겉선 및 내부 격자의 위치를 대조한다."""

    layouts = {
        "CDP Response Data Frame": {(19, 18): (19, 4, 14)},
        "UUID List Entry": {(8, 16): (8, 6, 10), (8, 6, 5): (8, 6, 10)},
        "Identify – Identify Controller Data Structure, I/O Command Set Independent": {(15, 34): (15, 24, 10)},
        "Connect Response – Dword 0 Value Based on Status Code": {
            (4, 16): (4, 6, 10), (20, 6): (6, 8, 4, 6),
            (22, 6, 10, 6): (8, 6, 8, 4, 10, 6), (14, 4, 2, 8, 6): (8, 6, 8, 4, 10, 6),
        },
    }
    counts = tuple(len(q.cells) for q in originals)
    expected = layouts.get(name, {}).get(counts)

    if (not expected or tuple(len(q.cells) for q in grids) != expected
            or any(c is None for t in originals for c in t.cells)
            or any(len(set(q.cells)) != len(q.cells) for q in originals)):
        return False

    outer = grids[0]

    if max(abs(a - b) for a, b in zip(originals[0].bbox, outer.bbox)) > 1.8:
        return False

    if len(grids) == 6:
        pairs = ((grids[1], grids[4]), (grids[2], grids[5]))
        middle = grids[1:4]
    else:
        pairs = ((grids[1], grids[-1]),)
        middle = grids[1:-1]

    for mid, child in pairs:
        if (not 5.4 < child.bbox[0] - mid.cells[1][0] < 6
                or not 1.8 < mid.bbox[2] - child.bbox[2] < (14 if counts == (8, 6, 5) else 6)):
            return False

    for parent, sub in [(outer, q) for q in middle] + list(pairs):
        hosts = [c for c in parent.cells if c[0] < sub.bbox[0] and c[1] <= sub.bbox[1]
                 and sub.bbox[2] < c[2] and sub.bbox[3] < c[3]]

        if len(hosts) != 1 or hosts[0][2] != parent.bbox[2] or not .4 < hosts[0][3] - sub.bbox[3] < 5:
            return False

    return _inset_positions(originals, grids)


def _connect_columns(values: tuple[tuple[str, ...], ...], left: tuple[str, ...], codes: tuple[str, ...]) -> bool:
    """응답 상태에 따라 바이트와 비트 열이 놓이는 순서를 구별한다."""

    outer, middle, inner = values[0], values[1], values[-1]

    if middle[1] != "Description ":
        return False

    if len(values) == 6:
        first = values[4]
        second = values[2]
        extra = (outer[:2] + outer[4:], second, values[3], inner)

        return (_connect_columns((outer[:4], middle, first), left, tuple(t.strip() for t in first[::2]))
                and _connect_columns(extra, tuple(t.strip() for t in second[::2]), codes))

    if len(outer) == 4:
        return (outer[2] == "Successful Completion " and left == ("Bytes", "01:00", "03:02")
                and middle[3].startswith("Controller ID (CNTLID): ")
                and middle[5].startswith("Authentication and Security Requirements (AUTHREQ): ")
                and codes == ("Bits", "15:03", "02", "01", "00")
                and inner[1] == "Description " and inner[-1] == "Obsolete. ")

    return (len(values) == 4 and outer[2] == "Connect Invalid Parameters "
            and outer[4] == "All Other Status Values " and left == ("Bytes", "01:00", "02", "03")
            and middle[3].startswith("Invalid Parameter Offset (IPO): ")
            and middle[5].startswith("Invalid Attributes (IATTR): ")
            and values[2] == ("Bytes ", "Description ", "03:00 ", "Reserved ")
            and codes == ("Bits", "7:1", "0") and inner[1] == "Description "
            and inner[-1].startswith("Invalid Parameter Start (IPS): "))


def _inset_columns(values: tuple[tuple[str, ...], ...]) -> bool:
    """열 이름과 필드 순서로 값 표, 성공 응답과 오류 응답을 구분한다."""

    outer, middle, inner = values[0], values[1], values[-1]
    binary = ("Value", "00b", "01b", "10b", "11b")
    left = tuple(t.strip() for t in middle[::2])
    codes = tuple(t.strip() for t in inner[::2])

    if not all(t.strip() for row in values for t in row) or middle[1] != "Description ":
        return False

    if outer[:2] == ("Status Code  ", "Definition of Dword 0 "):
        return _connect_columns(values, left, codes)

    if len(outer) in (8, 19) and outer[:2] != ("Bytes ", "Description "):
        return False

    if len(outer) == 8 and outer[::2] != ("Bytes ", "00 ", "15:01 ", "31:16 "):
        return False

    if len(outer) == 8 and inner[1] == "Description ":
        return (outer[2] == "00 " and outer[3].startswith("UUID Lists Entry Header: ")
                and left == ("Bits", "7:2", "1:0") and middle[-1].startswith("Identifier Association: ")
                and codes == binary and inner[-1] == "Reserved ")

    if inner[1] != "Definition " or inner[-1] != "Reserved ":
        return False

    if len(outer) == 19:
        sections = (outer[9], outer[16])
        labels = tuple(outer[i] for i in (2, 3, 5, 7, 10, 12, 14, 17))

        return (labels == ("Header ", "00 ", "01 ", "03:02 ", "04 ", "05 ", "06 ", "(RESPDS+6):07 ")
                and sections in (("Request Common Payload ", "CDP Request Data "),
                                 ("Response Common Payload ", "CDP Response Data "))
                and outer[13].startswith("Result Code (RC): ")
                and left == ("Bits", "7:0") and middle[3].startswith("Result Code: ")
                and codes == ("Value", "00h", "01h", "02h", "03h", "04h", "05h to FFh"))

    if len(outer) == 8:
        return (outer[2] == "00 " and outer[3].startswith("UUID Lists Entry Header (ULEH): ")
                and left == ("Bits", "7:2", "1:0") and middle[-1].startswith("Identifier Association (IDASSOC): ")
                and codes == binary)

    return (len(outer) == 15 and outer[:5] == ("Bytes ", "I/O1 ", "Admin1 ", "Disc1 ", "Description ")
            and outer[5:9] == ("539:536 ", "O ", "O ", "M ") and outer[11:14] == ("O ", "O ", "R ")
            and outer[9].startswith("SGL Support (SGLS): ") and outer[10] == "543:540 "
            and left == ("Bits", "31:22", "21", "20", "19", "18", "17", "16", "15:08", "07:03", "02", "01:00")
            and middle[-1].startswith("This field is used to determine the SGL support.") and codes == binary)


def _inset_spaces(grids: tuple[TableCandidate, ...], chars: tuple[Char, ...]) -> bool:
    """각 안표 바로 전이나 뒤에 인쇄된 작은 공백과 그 소속을 확인한다."""

    padding = [c for c in chars if c.size < 1]

    if len(padding) != len(grids) - 1 or any(c.text != " " or abs(c.size - .48) > .02 + 1e-9 for c in padding):
        return False

    for q in grids[1:]:
        x, y, z, w = q.bbox
        indices = [i for i, c in enumerate(chars) for a, b, h, k in (c.bbox,)
                   if x <= (a + h) / 2 <= z and y <= (b + k) / 2 <= w]

        if not indices or indices != list(range(indices[0], indices[-1] + 1)):
            return False

        before = len(grids) == 3 and len(grids[0].cells) == 8 and q is grids[-1]
        index = indices[0] - 1 if before else indices[-1] + 1

        if not 0 <= index < len(chars) or chars[index] not in padding:
            return False

        a, b, c, d = chars[index].bbox
        gap = (y if before else w) - (b + d) / 2

        aligned = 0 < x - c < 1.3 or len(grids) == 6 and q is grids[3] and 11.8 < x - c < 12.2

        if not aligned or not (9 < gap < 12 if before else -1 < gap < .5):
            return False

        padding.remove(chars[index])

    return not padding


def inset_grids(page: LayoutPage, excluded: set[str]) -> LayoutPage:
    """한 격자로 뭉친 바이트·비트·값 표를 원문 열과 일치할 때만 분리한다."""

    if page.failed or not any(len(q.cells) in (5, 8, 10, 14, 16, 18, 19, 20, 21, 22, 24, 34)
                              for q in page.table_candidates):
        return page

    for title in page.lines:
        if not title.caption or not title.bold or not title.text.startswith("Figure "):
            continue

        name = title.text.partition(": ")[2].strip()

        fabrics = name in ("Fabrics Command – Submission Queue Entry Format", "Fabrics Command – Command Dword 0")
        event = name in ("Voltage Threshold Event – Event Specific Parameter",
                         "Predictable Latency Per NVM Set Log Page")
        legacy = name == "Get Log Page – Command and Feature Lockdown Log"
        log = legacy or name in ("Command and Feature Lockdown Log Page",
                                 "Command and Feature Lockdown Log Page – Enhanced",
                                 "Discovery Log Page Entry Data Structure",
                                 "Send Discovery Log Page (SDLP) – Command Dword 10")

        if not fabrics and not event and not log and name not in ("CDP Response Data Frame", "UUID List Entry",
                        "ANA Group Descriptor format",
                        "Identify – Primary Controller Capabilities Data Structure",
                        "Identify – Identify Controller Data Structure, I/O Command Set Independent",
                        "Connect Response – Dword 0 Value Based on Status Code"):
            continue

        ana = name == "ANA Group Descriptor format"
        heads = [t for t in page.table_candidates for gap in (t.bbox[1] - title.bbox[3],)
                 if 7 < gap < 9 or legacy and 6.62 + 1e-9 < gap < 6.64 - 1e-9
                 or ana and (4.55 + 1e-9 < gap < 4.67 - 1e-9 or 6.27 + 1e-9 < gap < 6.33 - 1e-9)]

        if len(heads) != 1:
            continue

        x, y, z, w = heads[0].bbox
        original = tuple(sorted((t for t in page.table_candidates for a, b, c, d in (t.bbox,)
                                 if x - 2 < c and a < z + 2 and y - 2 < d and b < w + 2), key=lambda t: t.bbox))

        if not 2 <= len(original) <= 5 or original[0] != heads[0]:
            continue

        # 구판의 첫 비트 표에서 오른쪽 열을 잃으면 바깥 검출선도 실제 인쇄선 안으로 밀린다.
        extend = log and tuple(len(g.cells) for g in original) == (12, 4, 14, 10)
        grids = framed_tables(page, (x, y, z + int(extend), w))

        sections = ana and len(original) == 3

        if not grids:
            continue

        chars = framed_chars(page, title, grids[0], excluded)

        if fabrics:
            if len(grids) == 1 and len(original) == 3:
                grids = _wide_fabrics(page, grids[0])

            accepted = _fabrics_columns(name, original, grids, chars)
        elif event:
            accepted = _event_columns(name, original, grids, chars)
        elif name == "Send Discovery Log Page (SDLP) – Command Dword 10":
            accepted = _sdlp_columns(original, grids, chars)
        elif log:
            accepted = _log_columns(name, original, grids, chars)
        elif name == "Identify – Primary Controller Capabilities Data Structure":
            accepted = _resource_grid(original, grids, chars)
        elif sections:
            accepted = _ana_sections(original, grids, chars)
        elif not (_ana_shape(original, grids) if ana else _inset_shape(name, original, grids)):
            continue
        elif ana:
            accepted = _ana_columns(grids, chars)
        else:
            values = tuple(framed_values(q, chars) for q in grids)
            accepted = all(values) and _inset_columns(values) and _inset_spaces(grids, chars)

        if accepted:
            other = tuple(t for t in page.table_candidates if t not in original)

            return replace(page, table_candidates=other + grids)

    return page


def _ana_shape(original: tuple[TableCandidate, ...], grids: tuple[TableCandidate, ...]) -> bool:
    """ANA 상태 비트 양옆의 조각과 실제 설명 칸 및 참조 열의 인쇄선을 맞춘다."""

    counts = tuple(len(t.cells) for t in original)
    shape = {(19, 21): (12, 6, 21), (21, 21): (14, 6, 21), (27, 21): (20, 6, 21)}

    if (shape.get(counts) != tuple(len(t.cells) for t in grids)
            or any(c is None for t in original for c in t.cells)):
        return False

    outer, bits, values = grids
    index = 3 if counts[0] == 21 else 9
    x, y, z, w = outer.cells[index]
    a, b, c, d = bits.bbox
    p, q, r, s = bits.cells[-1]
    left, top, right, bottom = values.bbox

    if (not (x < a < c < z and y <= b < d < w and p < left < right < r and q < top < bottom < s)
            or not .4 < w - d < .6 or not .4 < s - bottom < .6
            or any(abs(v - u) > .5 for group, grid in zip(original, (outer, values))
                   for v, u in zip(group.bbox, grid.bbox))):
        return False

    # 검출 후보는 비트 표를 감싼 한 칸 대신 비트 두 열과 좌우의 빈 조각을 포함한다.
    mixed = outer.cells[:index] + ((x, y, a, w), (c, y, z, w)) + bits.cells + outer.cells[index + 1:]

    # 설명이 끝나는 곳은 두 개의 작은 공백 높이와 안표 밑변이 함께 검출돼 경계가 위로 밀린다.
    return all(all(abs(v - u) < .5 - 1e-9 or target is mixed and i in (1, 3) and u == w and 0 < u - v < .55 - 1e-9
                   for i, (v, u) in enumerate(zip(actual, printed)))
               for candidate, target in zip(original, (mixed, values.cells))
               for actual, printed in zip(sorted(candidate.cells), sorted(target), strict=True))


def _ana_columns(
    grids: tuple[TableCandidate, ...], chars: tuple[Char, ...],
) -> bool:
    """바이트 16과 비트 03:00의 상태·참조 열, 마지막 공백 칸과 두 단계의 끝을 대조한다."""

    outer, bits, values = (framed_values(t, chars) for t in grids)
    full = len(outer) == 20
    final = "All others " if full else "All other values "
    suffix = "through this controller.  " if full else "through this controller. "
    prefix = "8.20.3." if full else "8.1.3."
    references = ("Reference ",) + tuple(prefix + str(i) + " " for i in range(1, 6)) + (" ",)

    if (not outer or not bits or not values or outer[:2] != ("Bytes ", "Description ")
            or any(not text.strip() for text in outer + bits + values[:-1])
            or bits[:5] != ("Bits ", "Definition ", "07:04 ", "Reserved ", "03:00 ")
            or not bits[-1].startswith("Asymmetric Namespace Access State: ")
            or not bits[-1].endswith(suffix + "".join(values) + " ")
            or values[::3] != ("Value ", "01h ", "02h ", "03h ", "04h ", "0Fh ", final)
            or values[1::3] != ("Description ", "ANA Optimized state ", "ANA Non-Optimized state ",
                                "ANA Inaccessible state ", "ANA Persistent Loss state ", "ANA Change state ", "Reserved ")
            or values[2::3] != references):
        return False

    index = 3 if len(outer) == 14 else 9
    spaces = [c for c in chars if c.size < 1]

    if (outer[index - 1:index + 3] != ("16 ", "".join(bits) + " ", "31:17 ", "Reserved ") or len(spaces) != 2
            or any(c.text != " " or abs(c.size - .48) > .01 for c in spaces)
            or chars[chars.index(spaces[0]) + 1] != spaces[1]):
        return False

    if index == 9 and not (outer[2:8:2] == ("03:00 ", "07:04 ", "15:08 ") and outer[3].startswith("ANA Group ID: ")
                           and outer[5].startswith("Number of NSID Values: ") and outer[7].startswith("Change Count: ")):
        return False

    if len(outer) == 12:
        return True

    return (outer[-8::2] == ("35:32 ", "39:36 ", "… ", "((n*4) + 35): ((n*4) + 32) ")
            and outer[-7].startswith("Namespace Identifier 0: ") and outer[-5].startswith("Namespace Identifier 1: ")
            and outer[-3] == "… " and outer[-1].startswith("Namespace Identifier n: "))


def _ana_sections(
    original: tuple[TableCandidate, ...], grids: tuple[TableCandidate, ...], chars: tuple[Char, ...],
) -> bool:
    """전폭 구획이 있는 ANA 표에서 두 설명의 작은 끝 공백과 병합된 예약 행을 구별한다."""

    shape = tuple(len(t.cells) for t in original)

    if (not chars or shape not in ((13, 6, 20), (22, 6, 20)) or shape != tuple(len(t.cells) for t in grids)
            or any(c is None for t in original for c in t.cells)):
        return False

    for candidate, grid in zip(original, grids):
        if (max(abs(v - u) for v, u in zip(candidate.bbox, grid.bbox)) >= .5 - 1e-9
                or any(max(abs(v - u) for v, u in zip(a, b)) >= .5 - 1e-9
                       for a, b in zip(sorted(candidate.cells), sorted(grid.cells)))):
            return False

    outer, bits, values = (framed_values(t, chars) for t in grids)
    spaces = [c for c in chars if c.size < 1]

    if (not all((outer, bits, values)) or len(spaces) != 2
            or any(c.text != " " or abs(c.size - .48) > .01 for c in spaces)
            or any(not inner.bbox[3] < (c.bbox[1] + c.bbox[3]) / 2 < parent.cells[i][3]
                   for c, inner, parent, i in ((spaces[0], grids[2], grids[1], 5), (spaces[1], grids[1], grids[0], 10)))
            or outer[:4] != ("Bytes ", "Description ", "Header ", "03:00 ")
            or not outer[4].startswith("ANA Group ID (AGID): ") or outer[5:10:2] != ("07:04 ", "15:08 ", "16 ")
            or not outer[6].startswith("Number of NSID Values (NNV): ") or not outer[8].startswith("Change Count (CHGC): ")
            or outer[10] != "Asymmetric Namespace Access State Attributes (ANASA): " + "".join(bits) + " "
            or outer[11:13] != ("31:17 ", "Reserved ")
            or bits[:5] != ("Bits ", "Description ", "07:04 ", "Reserved ", "03:00 ")
            or not bits[-1].startswith("Asymmetric Namespace Access State (ANAS): ")
            or not bits[-1].endswith("through this controller. " + "".join(values) + " ")
            or values[::3] != ("Value ", "01h ", "02h ", "03h ", "04h ", "0Fh ", "All other values ")
            or values[1::3] != ("Asymmetric Namespace Access State ", "ANA Optimized state ", "ANA Non-Optimized state ",
                                "ANA Inaccessible state ", "ANA Persistent Loss state ", "ANA Change state ", "Reserved ")
            or values[2::3] != ("Reference ", "8.1.1.4 ", "8.1.1.5 ", "8.1.1.6 ", "8.1.1.7 ", "8.1.1.8 ")):
        return False

    return (len(outer) == 13 or outer[13] == "Namespace Identifier List "
            and outer[14::2] == ("35:32 ", "39:36 ", "… ", "(((NNV-1)*4) + 35): (((NNV-1)*4) + 32) ")
            and outer[15].startswith("Namespace Identifier 0: ") and outer[17].startswith("Namespace Identifier 1: ")
            and outer[19] == "… " and outer[-1].startswith("Namespace Identifier NNV-1: "))


def _resource_grid(
    original: tuple[TableCandidate, ...], grids: tuple[TableCandidate, ...], chars: tuple[Char, ...],
) -> bool:
    """검출된 비트 0의 왼쪽·아래에서 겹친 바깥 설명의 공백 한 자를 확인한다."""

    if (not chars or tuple(len(q.cells) for q in original) != (24, 8)
            or tuple(len(q.cells) for q in grids) != (24, 8)
            or any(c is None for q in original for c in q.cells)
            or any(abs(v - u) > 1.3 + 1e-9 for group, grid in zip(original, grids)
                   for actual, printed in zip(sorted(group.cells), sorted(grid.cells))
                   for v, u in zip(actual, printed))):
        return False

    outer, bits = (framed_values(q, chars) for q in grids)
    spaces = [c for c in chars if c.size < 1]

    if (len(spaces) != 1 or spaces[0].text != " " or abs(spaces[0].size - .48) > .01 + 1e-9 or not bits or not outer
            or outer[::2] != ("Bytes ", "01:00 ", "03:02 ", "04 ", "31:05 ", "35:32 ", "39:36 ", "41:40 ",
                              "43:42 ", "45:44 ", "47:46 ", "63:48 ")
            or outer[1] != "Description " or not outer[7].startswith("Controller Resource Types (CRT): ")
            or not outer[7].endswith("".join(bits) + " ") or outer[9] != outer[-1] or outer[-1] != "Reserved "
            or bits[:5] != ("Bits ", "Description ", "7:2 ", "Reserved ", "1 ") or bits[6] != "0 "
            or not bits[5].startswith("VI Resources Support (VIRS): ")
            or not bits[7].startswith("VQ Resources Support (VQRS): ")):
        return False

    x, y, z, w = grids[0].cells[7]
    a, b, c, d = grids[1].bbox
    left, top, right, bottom = spaces[0].bbox
    old = original[1].bbox

    return (x < left < right < a < c < z and y < b < top < d < bottom < w
            and old[0] < (left + right) / 2 < old[2] and old[1] < (top + bottom) / 2 < old[3]
            and 1.77 + 1e-9 < w - d < 1.83 - 1e-9)


def _lockdown_values(
    values: tuple[tuple[str, ...], ...], enhanced: bool, early: bool,
) -> bool:
    """공통 필드의 두 값 표를 확인하고 두 버전의 바이트 순서와 주체를 구분한다."""

    outer, bits, contents, scope = values[:4]

    if (bits[:5] != ("Bits ", "Description ", "7:6 ", "Reserved ", "5:4 ") or bits[6] != "3:0 "
            or not bits[5].startswith("Contents Selected (CS): ") or not bits[5].endswith("".join(contents) + " ")
            or not bits[7].startswith("Scope Selected (SS): ") or not bits[7].endswith("".join(scope) + " ")
            or contents[::2] != ("Value ", "00b ", "01b ", "10b ", "11b ") or contents[-1] != "Reserved "
            or contents[1] not in ("Description ", "Definition ")
            or scope[1] != ("Description " if early else "Definition ")
            or scope[::2] != ("Value ", "0h ", "1h ", "2h ", "3h ", "4h ", "5h to Fh ")
            or scope[5] != "Reserved " or scope[-1] != "Reserved "):
        return False

    if enhanced:
        controllers = values[4]

        return (outer[2:4] == ("Header ", "0 ") and outer[4].startswith("Version (VER): ") and outer[5] == "1 "
                and outer[6].startswith("Command and Feature Identifier Attributes (CFIA): ")
                and outer[6].endswith("".join(bits) + " ") and outer[7] == "3:2 "
                and outer[8].startswith("Controller Identifier (CNTLID): ") and outer[8].endswith("".join(controllers))
                and controllers[:3] == ("Value ", "Definition ", "FFFFh ")
                and controllers[4] == "All Others " and controllers[5].endswith("and Scope "))

    label = outer[3].startswith("Command and Feature Identifier List Attributes (CFILA): ")

    if early:
        label = outer[3] == " " + "".join(bits) + " "

    return (label and (outer[2] == "0 " or early and outer[2] == " ")
            and outer[4::2] == ("2:1 ", "3 ", "n+3:4 ", "511:n+4 ")
            and outer[3].endswith("".join(bits) + " ") and outer[5] == outer[-1] == "Reserved "
            and outer[7].startswith("Length (LNGTH): ")
            and outer[9].startswith("Command and Feature Identifier List (CFIL): "))


def _discovery_values(values: tuple[tuple[str, ...], ...]) -> bool:
    """하위 시스템 유형과 전송 요구 사항에 속하는 세 값 표와 비트를 차례로 확인한다."""

    outer, kind, bits, security, channel = values
    keys = ("Value ", "00b ", "01b ", "10b ", "11b ")

    return (outer[2::2] == ("02 ", "03 ", "05:04 ") and outer[3].startswith("Subsystem Type (SUBTYPE): ")
            and outer[3].endswith("".join(kind) + " ") and outer[5].startswith("Transport Requirements (TREQ): ")
            and outer[5].endswith("".join(bits) + " ") and outer[7].startswith("Port ID (PORTID): ")
            and kind[::2] == ("Value ", "00 ", "01 ", "02 ", "03 ", "04 to 255 ") and kind[1] == "Definition "
            and kind[3] == kind[-1] == "Reserved " and kind[5].startswith("Referral: ")
            and bits[::2] == ("Bits ", "7:6 ", "5:4 ", "3 ", "2 ", "1:0 ") and bits[1] == "Description "
            and bits[3] == "Reserved " and bits[5].startswith("Transport Authentication and Secure Channel (TASC): ")
            and bits[5].endswith("".join(security) + " ") and bits[7].startswith("Zero Host ID Support (ZHIDS): ")
            and bits[9].startswith("SQ Flow Control Disable (SQFCD): ")
            and bits[11].startswith("Transport Secure Channel (TSC): ") and bits[11].endswith("".join(channel) + " ")
            and security[::2] == channel[::2] == keys and security[1] == channel[1] == "Definition "
            and security[3] == channel[3] == "Not specified " and security[5] == "Authentication required "
            and channel[5] == "Required " and security[-1] == channel[-1] == "Reserved ")


def _log_spaces(grids: tuple[TableCandidate, ...], chars: tuple[Char, ...], discovery: bool) -> bool:
    """안표 바로 다음의 작은 공백이 인쇄선과 상위 설명의 양끝 안에 있는지 확인한다."""

    padding = [c for c in chars if c.size < 1]
    outer = grids[0]
    bits = grids[2 if discovery else 1]

    if not discovery and len(grids) == 2:
        desc = 7 if len(outer.cells) == 8 else 5 if len(outer.cells) == 12 else 3
        pairs = [(bits, outer.cells[desc])]
    elif not discovery and len(grids) == 3:
        pairs = [(bits, outer.cells[5]), (grids[2], bits.cells[5])]
    elif not discovery and len(grids) == 4 and len(outer.cells) in (19, 26):
        pairs = [(bits, outer.cells[3]), (grids[2], bits.cells[5]), (grids[3], outer.cells[7])]
    else:
        desc = 5 if discovery else 3 if len(grids) == 4 else 6
        pairs = [(bits, outer.cells[desc]), (grids[3 if discovery else 2], bits.cells[5]),
                 (grids[4 if discovery else 3], bits.cells[-1])]

        if discovery:
            pairs.append((grids[1], outer.cells[3]))

    if len(padding) != len(pairs) or any(c.text != " " or abs(c.size - .48) >= .01 - 1e-9 for c in padding):
        return False

    for grid, cell in pairs:
        x, y, z, w = grid.bbox
        a, b, h, k = cell
        indices = [i for i, c in enumerate(chars) for u, v, s, t in (c.bbox,)
                   if x <= (u + s) / 2 <= z and y <= (v + t) / 2 <= w]

        if (not a < x < z < h or not b < y < w < k or not indices or indices[-1] + 1 >= len(chars)
                or indices != list(range(indices[0], indices[-1] + 1))):
            return False

        tail = chars[indices[-1] + 1]
        u, v, s, t = tail.bbox

        offset = (v + t) / 2 - w
        wide = len(grids) == 3 and len(outer.cells) == 10

        if (tail not in padding or not 5.15 + 1e-9 < u - a < 5.8 - 1e-9 or s >= x
                or not .09 + 1e-9 < offset - (.24 if wide else 0) < .19 - 1e-9
                or (v + t) / 2 >= k):
            return False

        padding.remove(tail)

    return not padding


def _log_columns(
    name: str, original: tuple[TableCandidate, ...], grids: tuple[TableCandidate, ...], chars: tuple[Char, ...],
) -> bool:
    """Lockdown과 Discovery의 안표 끝을 다음 바이트로 넘긴 격자만 대조한다."""

    enhanced = name == "Command and Feature Lockdown Log Page – Enhanced"
    discovery = name == "Discovery Log Page Entry Data Structure"
    expected = (8, 12, 12, 10, 10) if discovery else (9, 8, 10, 14, 6) if enhanced else (12, 8, 10, 14)
    grids = tuple(sorted(grids, key=lambda g: g.bbox[1]))
    original = tuple(sorted(original, key=lambda g: g.bbox[1]))
    counts = tuple(len(g.cells) for g in original)
    short = discovery and counts == (8, 12, 12, 10, 8)
    early = not discovery and not enhanced and counts == (12, 4, 10, 14)
    legacy = name == "Get Log Page – Command and Feature Lockdown Log"

    if (not chars or not (enhanced or discovery or legacy or name == "Command and Feature Lockdown Log Page")
            or legacy and not early
            or counts != expected and not short and not early or tuple(len(g.cells) for g in grids) != expected
            or any(c is None for g in original for c in g.cells)):
        return False

    for i, (before, printed) in enumerate(zip(original, grids)):
        cells = printed.cells[::2] if early and i == 1 else printed.cells[:len(before.cells)]
        limit = 3.3 if short and i == 0 else 1.76 if enhanced and i in (2, 3) else 1.16

        if early and i == 0:
            limit = 2.31

        if (len(set(before.cells)) != len(cells)
                or any(abs(a - b) > limit + 1e-9 for x, y in zip(sorted(before.cells), sorted(cells))
                       for a, b in zip(x, y))):
            return False

    values = tuple(framed_values(g, chars) for g in grids)

    if (not all(values) or any(not v.strip() and not (early and group is values[0] and j == 2)
                               for group in values for j, v in enumerate(group))
            or values[0][:2] != ("Bytes ", "Description ") or not _log_spaces(grids, chars, discovery)):
        return False

    if early and (values[0][2] == "0 ") != legacy:
        return False

    return _discovery_values(values) if discovery else _lockdown_values(values, enhanced, early)


def _sdlp_columns(
    original: tuple[TableCandidate, ...], grids: tuple[TableCandidate, ...], chars: tuple[Char, ...],
) -> bool:
    """송신 상태의 10b 인용과 11b 시작, 상위 31:30과 29:28 사이의 인쇄선을 대조한다."""

    if (not chars or len(original) != 2 or len(grids) != 2
            or any(len(t.cells) != 10 or len(set(t.cells)) != 10 or None in t.cells for t in original + grids)):
        return False

    for old, printed in zip(original, grids):
        if any(abs(a - b) > 1.28 + 1e-9 for x, y in zip(sorted(old.cells), sorted(printed.cells))
               for a, b in zip(x, y)):
            return False

    outer, states = (framed_values(q, chars) for q in grids)
    before = sorted(original[1].cells)[8]
    current = grids[1].cells[7]

    if (not outer or not states or not 1.27 + 1e-9 < current[3] - before[3] < 1.28 - 1e-9
            or not _log_spaces(grids, chars, False)):
        return False

    return (outer[:3] == ("Bits ", "Description ", "31:30 ")
            and outer[3].startswith("Requested Log Page Status (RLPS): ") and outer[3].endswith("".join(states) + " ")
            and outer[4:7] == ("29:28 ", "Reserved ", "27:25 ") and outer[7].startswith("Status Code Type (SCT): ")
            and outer[8] == "24:17 " and outer[9].startswith("Status Code (SC): ")
            and states[:3] == ("Value ", "Definition ", "00b ") and states[3].startswith("Valid Log Page: ")
            and states[4] == "01b " and states[5].startswith("Invalid Log Page: ")
            and states[6] == "10b " and states[7].startswith("Not Allowed Log Page: ")
            and re.search(r"command \(refer to (Figure [1-9][0-9]{2})\1\)\. $", states[7]) is not None
            and states[8] == "11b " and states[9].startswith("Not Successful: "))


def _event_values(values: tuple[tuple[str, ...], ...]) -> bool:
    """전압 임계 사건의 값 표와 예측 지연 로그의 두 비트 표 및 값 표를 구분한다."""

    outer = values[0]

    if len(values) == 2:
        levels = values[1]

        return (outer[:5] == ("Bits ", "Description ", "31:18 ", "Reserved ", "17:16 ")
                and outer[5].startswith("Voltage Sensor Triggered (VSENT): ")
                and re.search(r"defined in (Figure [1-9][0-9]{2})\1 that triggered the voltage threshold event\. $",
                              outer[5]) is not None
                and outer[6] == "15:14 " and outer[7].startswith("Voltage Threshold Type (VTHT): ")
                and outer[7].endswith("".join(levels) + " ")
                and levels == ("Value ", "Definition ", "00b ", "Overvoltage Threshold ", "01b ",
                               "Undervoltage Threshold ", "10b to 11b ", "Reserved "))

    status, levels, events = values[1:]
    fields = ("39:32 ", "47:40 ", "55:48 ", "63:56 ")

    if len(outer) == 26 and (outer[19] != "71:64 "
                             or outer[21:25] != ("127:72 ", "Reserved ", "Reliable Estimates ", "135:128 ")):
        return False

    return (outer[:3] == ("Bytes ", "Description ", "00 ") and outer[3].startswith("Status (STSNVMS): ")
            and outer[3].endswith("".join(status) + " ") and outer[4:7] == ("01 ", "Reserved ", "03:02 ")
            and outer[7].startswith("Event Type (ETYP): ") and outer[7].endswith("".join(events) + " ")
            and outer[8:11] == ("31:04 ", "Reserved ", "Typical, Maximum, and Minimum Values ")
            and outer[11:19:2] == fields and status[:5] == ("Bits ", "Description ", "7:3 ", "Reserved ", "2:0 ")
            and status[5].startswith("Predictable Latency Mode Window (PLMW): ")
            and status[5].endswith("".join(levels) + " ")
            and levels[::2] == ("Value ", "000b ", "001b ", "010b ", "011b to 111b ")
            and levels[1] == "Definition " and levels[-1] == "Reserved "
            and events[::2] == ("Bits ", "15 ", "14 ", "13:03 ", "02 ", "01 ", "00 ")
            and events[1] == "Description " and events[7] == "Reserved ")


def _event_columns(
    name: str, original: tuple[TableCandidate, ...], grids: tuple[TableCandidate, ...], chars: tuple[Char, ...],
) -> bool:
    """전압 사건과 예측 지연 로그에서 안표에 닿은 경계와 설명 끝의 공백을 확인한다."""

    voltage = name == "Voltage Threshold Event – Event Specific Parameter"
    original = tuple(sorted(original, key=lambda t: t.bbox[1]))
    grids = tuple(sorted(grids, key=lambda t: t.bbox[1]))
    counts = tuple(len(t.cells) for t in grids)

    if (not chars or not (voltage or name == "Predictable Latency Per NVM Set Log Page")
            or (counts != (8, 8) if voltage else counts not in ((19, 6, 10, 14), (26, 6, 10, 14)))
            or counts != tuple(len(t.cells) for t in original)
            or any(None in t.cells or len(set(t.cells)) != len(t.cells) for t in original + grids)):
        return False

    for old, printed in zip(original, grids):
        limit = 1.28 if voltage else .57

        if any(abs(a - b) > limit + 1e-9 for u, v in zip(sorted(old.cells), sorted(printed.cells))
               for a, b in zip(u, v)):
            return False

    if voltage:
        shift = grids[0].cells[5][3] - sorted(original[0].cells)[6][3]

        if not 1.27 + 1e-9 < shift < 1.28 - 1e-9:
            return False
    else:
        shift = grids[0].cells[3][3] - sorted(original[0].cells)[1][3]

        if not .47 + 1e-9 < shift < .53 - 1e-9:
            return False

    values = tuple(framed_values(q, chars) for q in grids)

    return (all(values) and all(v.strip() for group in values for v in group)
            and _log_spaces(grids, chars, False) and _event_values(values))


def _wide_fabrics(page: LayoutPage, outer: TableCandidate) -> tuple[TableCandidate, ...]:
    """제출 큐 04의 굵은 인쇄선에서 비트 세 행과 값 다섯 행의 격자를 구한다."""

    if page.failed or len(outer.cells) != 10 or outer.cells[5] is None:
        return ()

    x, y, z, w = outer.cells[5]
    bands = {}
    horizontal = []

    for i, edge in enumerate(page.edges):
        a, b, c, _ = edge.bbox

        if edge.orientation != "h" or not x < a < c < z or not y < b < w:
            continue

        boxes = _printed_boxes(page.edges[i:i + 4])

        if not boxes or boxes[0][3] >= w:
            continue

        d = boxes[0][3]

        if abs(c - a - .96) < .01 - 1e-9 and d - b > 8:
            bands.setdefault((round(b, 3), round(d, 3)), []).append(boxes[0])
        elif min(abs(d - b - h) for h in (.48, .96)) < .01 - 1e-9:
            horizontal.append(boxes[0])

    if len(bands) != 8 or any(len(row) != 3 for row in bands.values()):
        return ()

    bars = tuple(sorted(horizontal))
    rows = [_frame_row(tuple(sorted(bands[key])), bars) for key in sorted(bands)]

    if not all(rows):
        return ()

    thick = tuple(b for b in bars if abs(b[3] - b[1] - .96) < .01 - 1e-9)
    result = [outer]

    for group in (rows[:3], rows[3:]):
        if any(a[0][3] != b[0][1] or a[0][::2] != b[0][::2] or a[1][::2] != b[1][::2]
               for a, b in zip(group, group[1:])):
            return ()

        cells = tuple(cell for row in group for cell in row)
        frame = (*cells[0][:2], *cells[-1][2:])

        if not _frame_edge(thick, frame[0], frame[3], frame[2]):
            return ()

        result.append(TableCandidate(frame, cells))

    return tuple(result)


def _fabrics_fields(values: tuple[tuple[str, ...], ...]) -> bool:
    """바이트 04의 전송 방향과 Dword 0의 15:14에 붙은 전송 방식의 값 열을 구별한다."""

    outer, levels = values[0], values[-1]

    if levels[::2] != ("Value ", "00b ", "01b ", "10b ", "11b ") or levels[-1] != "Reserved ":
        return False

    if len(values) == 2:
        return (outer[::2] == ("Bits ", "31:16 ", "15:14 ", "13:10 ", "09:08 ", "07:00 ")
                and outer[1] == "Description " and outer[3].startswith("Command Identifier (CID): ")
                and outer[5] == "PRP or SGL for Data Transfer (PSDT): " + "".join(levels) + " "
                and outer[7] == "Reserved " and outer[9].startswith("Fused Operation (FUSE): ")
                and outer[11].startswith("Opcode (OPC): ") and "7Fh" in outer[11]
                and levels[1] in ("Description ", "Definition ") and levels[3].startswith("No Data Transfered: ")
                and levels[5] == "Reserved " and levels[7].startswith("Data Transferred: "))

    bits = values[1]

    return (outer[:3] == ("Bytes ", "Description ", "03:00 ") and outer[3].startswith("Command Dword 0 (CDW0): ")
            and outer[4] == "04 " and outer[5].startswith("Fabrics Command Type (FCTYPE): ")
            and outer[5].endswith("".join(bits) + " ") and outer[6:9] == ("23:05 ", "Reserved ", "39:24 ")
            and outer[9].startswith("SGL Descriptor 1 (SGL1): ") and (len(outer) == 10
                or outer[10] == "63:40 " and outer[11].startswith("Fabrics Command Type Specific (FCTS): "))
            and bits[:3] == ("Bits ", "Description ", "07:02 ") and bits[3].startswith("Function (FN): ")
            and bits[4] == "01:00 " and bits[5].startswith("Data Transfer Direction (DTD): ")
            and bits[5].endswith("".join(levels) + " ") and levels[1] == "Definition "
            and levels[3].startswith("No Data Transfer: ") and levels[5].startswith("Host to Controller Transfer: ")
            and levels[7].startswith("Controller to Host Transfer: "))


def _fabrics_columns(
    name: str, original: tuple[TableCandidate, ...], grids: tuple[TableCandidate, ...], chars: tuple[Char, ...],
) -> bool:
    """두 형식의 마지막 공백이 다른 행 또는 안쪽 값 표에 잘못 들어간 후보만 고른다."""

    submission = name == "Fabrics Command – Submission Queue Entry Format"
    counts = tuple(len(t.cells) for t in grids)

    if (not chars or not (submission or name == "Fabrics Command – Command Dword 0")
            or (counts not in ((10, 6, 10), (12, 6, 10)) if submission else counts != (12, 10))
            or counts != tuple(len(t.cells) for t in original)
            or any(None in t.cells or len(set(t.cells)) != len(t.cells) for t in original + grids)):
        return False

    for i, (old, new) in enumerate(zip(original, grids)):
        limit = 1.33 if not submission else .57

        if submission and counts[0] == 10:
            limit = 2.84 if i == 1 else .93

        if any(abs(a - b) > limit + 1e-9 for u, v in zip(sorted(old.cells), sorted(new.cells))
               for a, b in zip(u, v)):
            return False

    padding = [c for c in chars if c.size < 1]

    if len(padding) != (2 if submission else 1):
        return False

    a, b, c, d = padding[-1].bbox
    x, y, z, w = original[0 if submission else 1].bbox

    if submission:
        if (b + d) / 2 <= sorted(original[0].cells)[2][3]:
            return False
    elif not (x < (a + c) / 2 < z and y < (b + d) / 2 < w):
        return False

    values = tuple(framed_values(q, chars) for q in grids)

    return (all(values) and all(v.strip() for group in values for v in group)
            and _log_spaces(grids, chars, False) and _fabrics_fields(values))


def _legend_end(rules: tuple[Box, ...], frame: Box) -> Box | None:
    """범례와 주석으로 끝나는 네 열 표에서 마지막 안쪽 밑변과 더 긴 바깥선을 확인한다."""

    if len(rules) != 7 or rules[1] != rules[2]:
        return None

    x, y, z, w = frame
    eps = 1e-9
    start, left, _, middle, stop, right, outer = rules
    a, b, c, d = outer

    if (abs((left[0] + left[2]) / 2 - x) > .001 + eps or abs((right[0] + right[2]) / 2 - z) > .001 + eps
            or start[::2] != left[::2] or stop[::2] != right[::2] or start[1::2] != stop[1::2]
            or abs(start[3] - left[1]) > .001 + eps or abs(stop[3] - right[1]) > .001 + eps
            or abs(left[2] - middle[0]) > .01 + eps or abs(middle[2] - right[0]) > .01 + eps
            or abs(left[2] - left[0] - .72) > .001 + eps or abs(right[2] - right[0] - .48) > .001 + eps
            or any(abs(v - u - .72) > .001 + eps or abs(w - v) > .061 + eps
                   for _, u, _, v in (left, middle, right))
            or abs(d - b - .72) > .001 + eps or not -.001 + eps < b - w < .121 - eps
            or not y < start[1] < start[3] or not 5 + eps < x - a < 5.1 - eps or not 4.15 + eps < c - z < 4.3 - eps):
        return None

    return outer


def _legend_first(page: LayoutPage, grid: TableCandidate, excluded: set[str]) -> str:
    """로그 식별자 표의 머리 네 칸, 범례와 주석을 원문 순서로 읽고 다음 쪽에 이어질 문구를 구한다."""

    title = [l for l in page.lines if l.caption and l.bold and l.rotation == 0
             and re.fullmatch(r"Figure [1-9][0-9]{2}: Get Log Page – Log Page Identifiers ", l.text)]

    if (len(title) != 1 or len(grid.cells) not in (118, 120)
            or None in grid.cells or len(set(grid.cells)) != len(grid.cells)):
        return ""

    x, y, z, w = grid.bbox
    cells = tuple(sorted(grid.cells, key=lambda b: (b[1], b[0])))
    label = title[0]
    letters = tuple(sorted((c for l in page.lines for c in l.chars), key=lambda c: (len(c.id), c.id)))
    start = re.fullmatch(rf"p{page.number}:c([0-9]+)", letters[0].id) if letters else None

    if (not start or not label.chars or letters[:len(label.chars)] != label.chars
            or label.text != "".join(c.text for c in label.chars) or not x < label.bbox[0] < label.bbox[2] < z
            or not 6.6 + 1e-9 < y - label.bbox[3] < 8.2 - 1e-9 or not y < .15 * page.height < .85 * page.height < w
            or any(c.id != f"p{page.number}:c{i}" or c.id in excluded or c.rotation != 0 or len(c.text) != 1
                   for i, c in enumerate(letters, int(start[1])))
            or any(b[1] != y for b in cells[:4]) or cells[4][1] == y
            or any(b[::2] != (x, z) for b in cells[-2:]) or cells[-2][3] != cells[-1][1] or cells[-1][3] != w):
        return ""

    body = letters[len(label.chars):]
    values = framed_values(TableCandidate(grid.bbox, cells), body)

    if (values[:4] != ("Log Identifier ", "Scope ", "Log Page Name ", "Reference Section ")
            or values[-4:-2] != ("C0h to FFh ", "Vendor specific 5 ") or not all(values)
            or "".join(values) != "".join(c.text for c in body)):
        return ""

    return _legend_text(values[-2], values[-1], len(cells))


def _legend_text(key: str, notes: str, count: int) -> str:
    """범례 안의 명칭과 앞선 주 1~4 또는 1~5를 보고 주 5·6의 인용을 연결한다."""

    if ((key[:5], notes[:7]) not in (("KEY: ", "NOTES: "), ("Key: ", "Notes: "))
            or re.findall(r"(?:^|\. )([A-Za-z ]+) = The log page contains information", key[5:]) != [
                "Namespace", "Endurance Group", "Controller", "Domain", "NVM subsystem", "Vendor Specific"]
            or not key.endswith("Vendor Specific = The log page contains information that is vendor specific. ")):
        return ""

    match = re.fullmatch(
        r"1\. For namespace identifiers of 0h or FFFFFFFFh\. "
        r"2\. For namespace identifiers other than 0h or FFFFFFFFh\. "
        r"3\. Bit 0 is cleared to ‘0’ in the DSTO field in the Identify Controller data structure "
        r"\(refer to (Figure [1-9][0-9]{2})\)\. "
        r"4\. Bit 0 is set to ‘1’ in the DSTO field in the Identify Controller data structure\. (.*)", notes[7:])
    fifth = "5. Selection of a UUID may be supported. Refer to section 8.25. "

    if not match or (count, match[2]) not in ((118, fifth), (120, "")):
        return ""

    return (("" if match[2] else fifth)
            + "6. For NVM subsystems that support multiple domains (refer to the MDS bit in the Identify Controller "
            + f"data structure, {match[1]}), Domain scope information is returned. ")


def _legend_frame(page: LayoutPage, grid: Box, rule: Box) -> tuple[Box, ...]:
    """새 쪽의 짧은 주석 틀과 긴 바깥선을 앞 표와 대조한다."""

    edges = tuple(e for e in page.edges if .08 * page.height <= e.bbox[1] < .14 * page.height)
    parts = _printed_boxes(edges)

    if len(parts) not in (11, 12):
        return ()

    top = parts[:-7]
    first, last = parts[-7], parts[-3]
    x, _, z, _ = grid
    y, w = top[1][1], parts[-4][3]
    left, right = top[1], top[-1]
    eps = 1e-9
    bottom = _legend_end(parts[-7:], (x, y, z, w))

    if (not bottom or bottom[::2] != rule[::2] or first[::2] != left[::2] or last[::2] != right[::2]
            or left[1::2] != right[1::2] or abs(left[3] - y - .72) > .001 + eps
            or top[2][1::2] != left[1::2] or abs(top[2][0] - left[2]) > .01 + eps
            or abs(top[2][2] - right[0]) > .01 + eps or abs(first[1] - left[3]) >= .061 - eps):
        return ()

    if len(top) == 4:
        if top[0] != left or abs(left[3] - first[1]) > .005 + eps:
            return ()
    elif (top[0][:3] != left[:3] or top[0][3] != first[1] or top[3][::2] != right[::2]
          or abs(top[3][1] - right[3]) > .001 + eps or abs(top[3][3] - last[1]) > .001 + eps
          or abs(top[3][3] - top[3][1] - .06) > .001 + eps):
        return ()

    return (rule[0], y, rule[2], bottom[3]), (x, (y + left[3]) / 2, z, (parts[-4][1] + w) / 2)


def _legend_tail(page: LayoutPage, frame: Box, outer: Box, expected: str, excluded: set[str]) -> bool:
    """주 6 또는 주 5·6의 직접 문자, 직속 공백 한 자와 뒤따르는 절을 대조한다."""

    x, y, z, w = frame
    lines = sorted((l for l in page.lines if l.bbox[1] <= outer[3]), key=lambda l: l.bbox[1])
    head = [l for l in page.lines if l.bbox[1] > outer[3] and l.bbox[1] < outer[3] + 13]
    total = 3 if expected.startswith("5. ") else 2

    if (not expected or len(lines) != total + 1 or len(head) != 1 or not head[0].chars
            or not re.fullmatch(r"[0-9.]+ Supported Log Pages \(Log Identifier 00h\) ", head[0].text)
            or not 9 + 1e-9 < head[0].bbox[1] - outer[3] < 12 - 1e-9 or not head[0].bold
            or any(l.rotation != 0 or not l.chars or l.fragment.char_ids != tuple(c.id for c in l.chars)
                   or l.text != "".join(c.text for c in l.chars) for l in lines)):
        return False

    body = tuple(c for l in lines[:-1] for c in l.chars)
    space = lines[-1].chars[0]
    a, b, h, d = space.bbox
    start = re.fullmatch(rf"p{page.number}:c([0-9]+)", body[0].id)

    return (bool(start) and "".join(l.text for l in lines[:-1]) == expected and lines[-1].text == " "
            and len(lines[-1].chars) == 1 and abs(space.size - .48) < .001 - 1e-9
            and space.font == "Arial-BoldMT" and space.rotation == 0 and w < (b + d) / 2 < outer[3]
            and abs((a + h - x - z) / 2) < .1 - 1e-9
            and all(c.id == f"p{page.number}:c{i}"
                    for i, c in enumerate(body + (space, head[0].chars[0]), int(start[1])))
            and all(c.id not in excluded for c in body + (space,))
            and all(c.rotation == 0 and c.font == "ArialMT" and abs(c.size - 9) < .001 - 1e-9 and len(c.text) == 1
                    and x < u < s < z and y < (v + t) / 2 < w for c in body for u, v, s, t in (c.bbox,))
            and all(10.3 + 1e-9 < r.bbox[1] - l.bbox[1] < 10.5 - 1e-9 for l, r in zip(lines, lines[1:-1]))
            and abs(lines[-2].bbox[0] - lines[-3].bbox[0] - 18) < .01 - 1e-9)


def log_note_boxes(page: LayoutPage, following: LayoutPage, excluded: set[str]) -> tuple[Box, ...]:
    """두 쪽의 원문에서 로그 식별자 주석의 첫 표와 밑선, 다음 쪽의 외곽과 주석 한 칸을 찾는다."""

    if (page.failed or following.failed or following.number != page.number + 1
            or (page.width, page.height) != (612, 792) or (following.width, following.height) != (612, 792)
            or len(page.table_candidates) != 1 or page.image_boxes
            or any(i.bbox[1] < .16 * following.height for i in following.image_boxes)
            or any(g.bbox[1] < .16 * following.height for g in following.table_candidates)):
        return ()

    grid = page.table_candidates[0]
    expected = _legend_first(page, grid, excluded)

    if not expected:
        return ()

    x, _, z, w = grid.bbox
    ends = [i for i, e in enumerate(page.edges) if e.orientation == "h" and e.bbox[0] < x and e.bbox[2] > z
            and w - .01 < e.bbox[1] < w + .2]

    if len(ends) != 1 or ends[0] < 24:
        return ()

    i = ends[0]
    rule = _legend_end(_printed_boxes(page.edges[i - 24:i + 4]), grid.bbox)
    frames = _legend_frame(following, grid.bbox, rule) if rule else ()

    if not frames or not _legend_tail(following, frames[1], frames[0], expected, excluded):
        return ()

    # 합쳐진 도형의 아래 끝은 가로선의 양 끝과 두 세로선이 모두 들어가는 위치다.
    bottom = max(e.bbox[3] for e in page.edges[i:i + 4])

    return grid.bbox, (*rule[:3], bottom), *frames


def log_note_parent(parent: Element, boxes: tuple[Box, ...], page: int, chars: tuple[Char, ...]) -> bool:
    """앞서 조립한 표의 마지막 두 행이 원문 주석 및 다음 쪽의 문자와 일치하는지 확인한다."""

    if (len(boxes) != 4 or not chars or parent.kind != "table" or not parent.caption or parent.caption.marker
            or not re.fullmatch(r"Figure [1-9][0-9]{2}: Get Log Page – Log Page Identifiers ", parent.caption.text)
            or parent.role != "target" or parent.uncertain or parent.ownership != "section" or not parent.section_id
            or parent.related_ids or parent.merge or len(parent.fragments) != 3
            or any(f.page != page - 1 for f in parent.fragments)
            or tuple(f.bbox for f in parent.fragments if f.role == "evidence") != boxes[:2]
            or not isinstance(parent.content, TableContent)):
        return False

    table = parent.content
    cells = table.cells

    if (table.columns != 4 or table.header_rows != (0,) or (table.rows, len(cells)) not in ((35, 118), (36, 120))
            or tuple(c.text for c in cells[:4]) != ("Log Identifier ", "Scope ", "Log Page Name ", "Reference Section ")
            or any(c.value_state != "present" or not c.text or c.nested_table_ids for c in cells)
            or any((c.row, c.column, c.rowspan, c.colspan) != (i, 0, 1, 4)
                   or "".join(f.raw_text for f in c.fragments if f.role == "content") != c.text
                   for i, c in enumerate(cells[-2:], table.rows - 2))):
        return False

    expected = _legend_text(cells[-2].text, cells[-1].text, len(cells))

    return (bool(expected) and "".join(c.text for c in chars) == expected + " "
            and all(abs(c.size - 9) < .001 - 1e-9 for c in chars[:-1])
            and abs(chars[-1].size - .48) < .001 - 1e-9)


def _log_specific_grid(grid: TableCandidate, chars: tuple[Char, ...]) -> Box | None:
    """NVM 명령 집합별 로그 표의 네 열과 전폭 범례를 대조해 마지막 열 머리를 구한다."""

    if len(grid.cells) != 15 or None in grid.cells:
        return None

    x, y, z, w = grid.bbox
    cells = tuple(sorted(grid.cells, key=lambda b: (b[1], b[0])))
    xs = sorted({p for c in cells for p in c[::2]})
    ys = sorted({p for c in cells for p in c[1::2]})

    if len(xs) != 5 or len(ys) != 6 or (xs[0], ys[0], xs[-1], ys[-1]) != (x, y, z, w):
        return None

    rows = tuple((a, u, b, v) for u, v in zip(ys, ys[1:4]) for a, b in zip(xs, xs[1:]))
    tail = ((x, ys[3], xs[1], ys[4]), (xs[1], ys[3], z, ys[4]), (x, ys[4], z, w))

    if cells != rows + tail:
        return None

    values = framed_values(TableCandidate(grid.bbox, cells), chars)
    expected = ("Log Identifier ", "Scope ", "Description ", "Reference Section ",
                "80h  ", "Controller ", "Reservation Notification ", "5.14.1.16.1 ",
                "81h ", "NVM subsystem ", "Sanitize Status ", "5.14.1.16.2 ",
                "82h to BFh ", "Reserved ",
                "KEY: Controller = The log page contains information about the controller that is processing "
                "the command. NVM subsystem = The log page contains information about the NVM subsystem. ")

    return cells[3] if values == expected and "".join(values) == "".join(c.text for c in chars) else None


def _log_tip_frame(header: Box, rules: tuple[Box, ...], side: Box) -> bool:
    """마지막 열의 윗선과 직각 모서리 및 오른쪽 세로선이 실제로 이어지는지 확인한다."""

    if len(rules) not in (4, 6):
        return False

    x, y, z, w = header
    line, *joins, corner, extra, tip = rules
    top, bottom = line[1::2]
    eps = 1e-9

    if (not 2.3 + eps < line[0] - x < 2.7 - eps or abs(line[2] - corner[0]) > .002 + eps
            or abs(bottom - top - .72) > .001 + eps or abs((corner[0] + corner[2]) / 2 - z) > .001 + eps
            or any(b[1::2] != (top, bottom) for b in (corner, extra, tip))
            or any(abs(b[2] - b[0] - .72) > .001 + eps for b in (corner, extra))
            or abs(corner[2] - extra[0]) > .001 + eps or abs(extra[2] - tip[0]) > .001 + eps
            or not 2.7 + eps < tip[2] - tip[0] < 2.9 - eps or side[::2] != corner[::2]
            or abs(w - side[3] - .36) > .001 + eps):
        return False

    if not joins:
        return abs(y - top - .36) <= .001 + eps and abs(side[1] - bottom) <= .001 + eps

    # 얇은 덧선 두 개는 긴 윗선과 모서리 아래에만 있고 바깥으로 연장되지는 않는다.
    return (abs(y - top - .555) <= .001 + eps and abs(side[1] - bottom - .06) <= .001 + eps
            and all(j[::2] == b[::2] and j[1] == bottom and abs(j[3] - side[1]) <= .001 + eps
                    and abs(j[3] - bottom - .06) <= .001 + eps for j, b in zip(joins, (line, corner))))


def log_header_tip(
    page: LayoutPage, label: Line, grid: TableCandidate, chars: tuple[Char, ...], tip: Box, strokes: tuple[Edge, ...],
) -> bool:
    """표제와 직접 문자가 일치하는 NVM 명령 집합별 로그 표의 윗선 끝을 판별한다."""

    x, y, z, w = grid.bbox

    if (page.failed or not label.caption or not label.bold or not label.chars or label.rotation != 0
            or not re.fullmatch(r"Figure [1-9][0-9]{2}: Get Log Page – Log Page Identifiers, NVM Command Set Specific ",
                                label.text)
            or label.text != "".join(c.text for c in label.chars)
            or label.fragment.char_ids != tuple(c.id for c in label.chars)
            or not x < label.bbox[0] < label.bbox[2] < z or not 4.7 + 1e-9 < y - label.bbox[3] < 6.5 - 1e-9
            or [g for g in page.table_candidates if g.bbox[3] >= label.bbox[1] and g.bbox[1] <= w] != [grid]
            or any(i.bbox[1] <= w and label.bbox[1] <= i.bbox[3] for i in page.image_boxes)):
        return False

    start = re.fullmatch(rf"p{page.number}:c([0-9]+)", label.chars[0].id)
    header = _log_specific_grid(grid, chars)

    if (not header or not start or any(c.id != f"p{page.number}:c{i}" or len(c.text) != 1 or c.rotation != 0
                                      for i, c in enumerate(label.chars + chars, int(start[1])))):
        return False

    # 네 열의 세로선 다섯 개는 윗선을 인쇄한 직후에 나온다.
    ends = [i for i, e in enumerate(page.edges) if e.orientation == "h" and e.bbox[:3] == tip[:3]]

    if len(ends) != 1 or len(strokes) != 3:
        return False

    i = ends[0]
    a = i - (20 if y - tip[1] > .5 else 12)
    rules = _printed_boxes(page.edges[a:i + 4]) if a >= 0 else ()
    sides = _printed_boxes(page.edges[i + 4:i + 24])
    lefts = sorted(c[0] for c in grid.cells if c[1] == y)

    # 앞 조각과 겹치는 왼쪽 변은 표 안에 있고 나머지 세 변만 그림으로 남는다.
    return (len(sides) == 5 and bool(rules) and _log_tip_frame(header, rules, sides[-1])
            and 9 < sides[-1][3] - sides[-1][1] < 11
            and all(abs(b[2] - b[0] - .72) <= .001 + 1e-9 and b[1::2] == sides[-1][1::2] for b in sides)
            and all(abs((a + c) / 2 - x0) <= .001 + 1e-9 for (a, _, c, _), x0 in zip(sides, lefts[:3]))
            and abs(sides[3][2] - rules[0][0]) <= .001 + 1e-9
            and all(page.edges[j] in strokes for j in (i, i + 1, i + 3))
            and tip[3] == max(e.bbox[3] for e in page.edges[i:i + 4])
            and not any(e.bbox[2] > z and e.bbox[3] >= y - 1 and e.bbox[1] <= y + 1
                        for j, e in enumerate(page.edges) if not a <= j < i + 24))


def _buffer_list_values(values: tuple[str, ...]) -> bool:
    """호스트 메모리 기술자 목록에서 처음 네 항목과 생략 행 및 마지막 항목을 대조한다."""

    # 판본에 따라 같은 설명에서 인용한 번호가 다르므로 인쇄된 숫자를 고치지 않는다.
    return (len(values) == 13 and values[:3] == ("Bytes ", "Description ", "15:0 ")
            and bool(re.fullmatch(r"Host Memory Buffer Descriptor \(refer to Figure [1-9][0-9]{2}\) Entry 0 ",
                                  values[3]))
            and values[4:10:2] == ("31:16 ", "47:32 ", "63:48 ")
            and all(values[2 * i + 3] == f"Host Memory Buffer Descriptor Entry {i} " for i in range(1, 4))
            and values[10:12] == ("… ", "16*n+15:16*n ")
            and bool(re.fullmatch(r"Host Memory Buffer Descriptor Entry n \(where n = HMDLEC - 1 "
                                  r"\(refer to Figure [1-9][0-9]{2}\)\) ", values[12])))


def _buffer_list_cells(grid: TableCandidate, printed: TableCandidate, chars: tuple[Char, ...]) -> bool:
    """안으로 좁아진 원래 격자와 세로선 중심에서 복원한 일곱 행을 대조한다."""

    if len(grid.cells) != 13 or None in grid.cells or len(printed.cells) != 13 or None in printed.cells:
        return False

    cells = tuple(sorted(grid.cells, key=lambda b: (b[1], b[0])))
    x, y, z, w = grid.bbox
    xs = sorted({p for c in cells for p in c[::2]})
    ys = sorted({p for c in cells for p in c[1::2]})

    if (len(xs) != 3 or len(ys) != 8 or (xs[0], ys[0], xs[-1], ys[-1]) != (x, y, z, w)
            or cells != tuple((a, u, b, v) for i, (u, v) in enumerate(zip(ys, ys[1:]))
                              for a, b in (((x, z),) if i == 5 else zip(xs, xs[1:])))):
        return False

    left, _, right, _ = printed.bbox

    if not (3 + 1e-9 < x - left < 3.2 - 1e-9 and 3 + 1e-9 < right - z < 3.2 - 1e-9):
        return False

    for (a, b, c, d), (l, u, r, v) in zip(cells, printed.cells):
        if (abs((left if a == x else a) - l) > .01 + 1e-9 or abs((right if c == z else c) - r) > .01 + 1e-9
                or abs(b - u) > (.2 if b == y else .01) + 1e-9 or abs(d - v) > .01 + 1e-9):
            return False

    values = framed_values(printed, chars)

    return (_buffer_list_values(values) and values == framed_values(TableCandidate(grid.bbox, cells), chars)
            and "".join(values) == "".join(c.text for c in chars))


def _buffer_list_sides(edges: tuple[Edge, ...], boxes: tuple[Box, ...], strokes: tuple[Edge, ...]) -> bool:
    """표의 양쪽 세로선과 모서리를 그린 사각형에서 독립 그림에 남은 세 변씩을 확인한다."""

    parts = _printed_boxes(edges)

    if len(boxes) != 2 or len(parts) not in (68, 74):
        return False

    expected = []
    eps = 1e-9

    for i, (x, y, z, w) in enumerate(boxes):
        spans = []

        for j, bar in enumerate(parts):
            if bar[::2] == (x, z):
                spans.append(bar[1::2])
                expected.extend(edges[4 * j + k] for k in (0, 1, 2 + i))

        if (len(spans) != (16 if i and len(parts) == 68 else 17) or abs(z - x - .72) > .001 + eps
                or sum(10.3 + eps < b - a < 10.6 - eps for a, b in spans) != 7
                or sum(abs(b - a - .06) <= .001 + eps for a, b in spans) != int(i == 1 and len(parts) == 74)):
            return False

        end = y

        for a, b in sorted(spans):
            if (a - end > .006 + eps or a < y - eps
                    or not (.058 + eps < b - a < .062 - eps or .7 + eps < b - a < .8 - eps
                            or 10.3 + eps < b - a < 10.6 - eps)):
                return False

            end = max(end, b)

        if abs(w - end) > eps:
            return False

    return sorted((e.orientation, e.bbox) for e in expected) == sorted((e.orientation, e.bbox) for e in strokes)


def buffer_list_frame(
    page: LayoutPage, label: Line, grid: TableCandidate, chars: tuple[Char, ...],
    boxes: tuple[Box, ...], strokes: tuple[Edge, ...],
) -> Box | None:
    """호스트 메모리 기술자 목록의 양쪽 세로선을 원래 격자와 대조해 인쇄 외곽을 구한다."""

    if (page.failed or len(boxes) != 2 or not label.bold or not label.caption or label.rotation != 0 or not label.chars
            or not re.fullmatch(r"Figure [1-9][0-9]{2}: Host Memory Buffer – Host Memory Descriptor List ", label.text)
            or label.text != "".join(c.text for c in label.chars) or label.fragment.raw_text != label.text
            or label.fragment.char_ids != tuple(c.id for c in label.chars) or label.fragment.page != page.number):
        return None

    x, y, _, w = boxes[0]
    z = boxes[1][2]
    outer = (x, y, z, w)
    first = re.fullmatch(rf"p{page.number}:c([0-9]+)", label.chars[0].id)

    if (not first or boxes[1][1::2] != (y, w) or not x < label.bbox[0] < label.bbox[2] < z
            or not 4.7 + 1e-9 < grid.bbox[1] - label.bbox[3] < 8.2 - 1e-9
            or not 3.4 + 1e-9 < grid.bbox[0] - x < 3.6 - 1e-9 or not 3.4 + 1e-9 < z - grid.bbox[2] < 3.6 - 1e-9
            or [g for g in page.table_candidates if g.bbox[3] >= label.bbox[1] and g.bbox[1] <= w] != [grid]
            or any(i.bbox[1] <= w and label.bbox[1] <= i.bbox[3] for i in page.image_boxes)
            or any(c.id != f"p{page.number}:c{i}" or c.rotation != 0 or len(c.text) != 1
                   for i, c in enumerate(label.chars + chars, int(first[1])))):
        return None

    letters = tuple(c for l in page.lines for c in l.chars for a, b, h, k in (c.bbox,)
                    if x <= (a + h) / 2 <= z and y <= (b + k) / 2 <= w)
    edges = tuple(e for e in page.edges if e.bbox[3] >= y - 1 and e.bbox[1] <= w + 1)

    if (tuple(sorted(letters, key=lambda c: (len(c.id), c.id))) != chars
            or not _buffer_list_sides(edges, boxes, strokes)):
        return None

    printed = framed_tables(page, outer)

    return outer if len(printed) == 1 and _buffer_list_cells(grid, printed[0], chars) else None


def buffer_attribute_marks(
    page: LayoutPage, label: Line, box: Box, chars: tuple[Char, ...], excluded: set[str],
) -> tuple[TableCandidate, ...]:
    """호스트 메모리 속성 표에 두 번씩 인쇄된 목록과 항목 인용의 실제 칸을 대조한다."""

    match = re.fullmatch(r"Figure ([1-9][0-9]{2}): Host Memory Buffer – Attributes Data Structure ", label.text)

    if not match or not chars or label.fragment.page != page.number:
        return ()

    rows = framed_tables(page, box)

    if len(rows) != 1 or len(rows[0].cells) != 12 or framed_chars(page, label, rows[0], excluded) != chars:
        return ()

    # 목록은 두 주소의 설명과 항목 수의 마지막 인용에, 항목 자체는 그 앞 인용에 나타난다.
    listing = f"Figure {int(match[1]) - 3}" * 2
    entry = f"Figure {int(match[1]) - 2}" * 2
    values = framed_values(rows[0], chars)
    names = ("Host Memory Buffer Size (HSIZE): ",
             "Host Memory Descriptor List Address Lower (HMDLAL): ",
             "Host Memory Descriptor List Address Upper (HMDLAU): ",
             "Host Memory Descriptor List Entry Count (HMDLEC): ")

    if (values[::2] != ("Bytes ", "3:0 ", "7:4 ", "11:8 ", "15:12 ", "4095:16 ")
            or values[1] != "Description " or values[-1] != "Reserved "
            or any(not value.startswith(name) for value, name in zip(values[3:10:2], names))
            or any(f"(refer to {listing}) for the host memory buffer." not in values[i] for i in (5, 7))
            or not values[9].endswith(f"Host Memory Descriptor Entries (refer to {entry}) in the Host Memory "
                                      f"Descriptor List (refer to {listing}). ")
            or "".join(values).count("Figure ") != 8):
        return ()

    return rows
