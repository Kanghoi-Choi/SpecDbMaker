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
