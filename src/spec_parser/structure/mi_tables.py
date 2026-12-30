"""NVMe-MI 표의 인쇄 경계와 중첩된 칸의 원문을 대조한다."""

from __future__ import annotations

from spec_parser.types import Box, Char, Edge, TableCandidate


def _inset_rules(
    xs: tuple[float, ...], ys: tuple[float, ...], half: float, *, outer: bool = False,
) -> tuple[Box, ...]:
    """안팎 표가 공유하는 인쇄 순서에 따라 모서리와 선의 사각형을 구한다."""
    t = half

    if (len(xs) not in (3, 4) or len(ys) < 3 or t not in (.24, .30, .36)
            or t == .24 and (not outer or len(xs) != 3)
            or any(b - a < 10 for axis in (xs, ys) for a, b in zip(axis, axis[1:]))):
        return ()

    parts = []
    outside = outer or len(xs) == 4

    for i, y in enumerate(ys):
        last = i == len(ys) - 1

        for j, x in enumerate(xs):
            end = j == len(xs) - 1

            if last:
                parts.append((x - t, ys[i - 1] + t, x + t, y - t))

            corner = (x - t, y - t, x + t, y + t)
            parts.append(corner)

            if (not j and (not i or last)) or (end and (last or not outside and not i)):
                parts.append(corner)

            if not end:
                start = x + t

                if outside and not i and not j:
                    parts.append((start, y - t, start + 2 * t, y + t))
                    start += 2 * t

                parts.append((start, y - t, xs[j + 1] - t, y + t))

        if i < len(ys) - 2:
            parts.extend((x - t, y + t, x + t, ys[i + 1] - t) for x in xs)

    return tuple(parts)


def _inset_fills(
    header: tuple[Box, ...], fills: tuple[Box, ...], half: float, *, padding: float = 0., top_offset: float = 0.,
) -> bool:
    """각 열 이름 뒤의 칸 배경과 글자 배경 두 장을 순서대로 확인한다."""

    if (len(header) not in (2, 3) or len(fills) != 2 * len(header) or half not in (.24, .30, .36)
            or half == .24 and len(header) != 2 or padding < 0 or top_offset < 0):
        return False

    for i, (x, y, z, w) in enumerate(header):
        a, b, c, d = fills[2 * i]
        left, top, right, bottom = fills[2 * i + 1]
        gap = (.90 if half == .30 and len(header) == 3 else half) + top_offset
        inset = 5.10

        if (abs(a - x - half) > .611 + 1e-9 or abs(c - z + half) > .151 + 1e-9
                or abs(b - y - gap) > .02 + 1e-9 or abs(d - w + half) > .02 + 1e-9
                or abs(top - b - padding) > .02 + 1e-9 or abs(bottom - d + padding) > .02 + 1e-9
                or abs(left - a - inset) > .341 + 1e-9 or abs(c - right - inset) > .341 + 1e-9
                or not a < left < right < c or not top < bottom or not b < d):
            return False

    return True


def _ruled_cells(
    borders: tuple[Box, ...], columns: int, rows: int, half: float, outer: bool,
) -> tuple[Box, ...]:
    """첫 행 세로선과 설명 열 가로선의 중심을 따로 구하고 표 전체의 테두리를 대조한다."""

    if columns not in (2, 3) or not 2 <= rows <= 9:
        return ()

    first = tuple((x + z) / 2 for x, y, z, w in borders if z - x < 1 and w - y > 5)
    ys = tuple((y + w) / 2 for x, y, z, w in borders if z - x > 200 and w - y < 1)
    xs = first[:columns + 1]

    if len(xs) != columns + 1 or len(ys) != rows + 1:
        return ()

    rules = _inset_rules(xs, ys, half, outer=outer)

    if not rules or len(rules) != len(borders) or any(
        abs(p - q) > .025 + 1e-9 for a, b in zip(rules, borders) for p, q in zip(a, b)
    ):
        return ()

    return tuple((x, y, z, w) for y, w in zip(ys, ys[1:]) for x, z in zip(xs, xs[1:]))


def _inset_cells(frames: tuple[Box, ...], columns: int, rows: int, half: float) -> tuple[Box, ...]:
    """각 열의 머리 배경과 그 뒤에 인쇄된 UDID 격자를 대조한다."""

    if columns not in (2, 3) or not 2 <= rows <= 8:
        return ()

    fills = frames[:2 * columns]
    cells = _ruled_cells(frames[2 * columns:], columns, rows, half, columns == 3)

    return cells if cells and _inset_fills(cells[:columns], fills, half) else ()


def _candidate_axis(printed: tuple[float, ...], detected: tuple[float, ...]) -> dict[float, float]:
    """인접한 선이 하나로 검출된 축에서 각 선분의 중심과 평균 위치를 대조한다."""

    if not printed or not detected:
        return {}

    mapped = {}

    for value in set(printed):
        close = [v for v in detected if abs(v - value) < 3 - 1e-9]

        if len(close) != 1:
            return {}

        mapped[value] = close[0]

    for v in detected:
        group = [p for p in printed if mapped[p] == v]

        if not group or abs(sum(group) / len(group) - v) > .001 + 1e-9:
            return {}

    return mapped


def _projected_tables(
    grids: tuple[tuple[Box, ...], ...], tables: tuple[TableCandidate, ...],
) -> bool:
    """분리한 표를 다시 포개어 검출했을 때 원래 후보와 각 칸이 그대로 남는지 확인한다."""

    if not grids or not all(grids) or len(tables) not in (1, 2) or len(tables) > len(grids):
        return False

    cells = tuple(c for t in tables for c in t.cells if c is not None)

    if len(cells) != sum(map(len, grids)) or len(cells) != sum(len(t.cells) for t in tables):
        return False

    axes = []

    for i in (0, 1):
        printed = tuple(c[i] for grid in grids for c in grid)
        printed += tuple(c[i + 2] for grid in grids for c in grid if c[i + 2] == grid[-1][i + 2])
        detected = tuple(sorted({p for c in cells for p in (c[i], c[i + 2])}))
        axis = _candidate_axis(printed, detected)

        if not axis or any(c[i] >= c[i + 2] or c[i + 2] not in axis for grid in grids for c in grid):
            return False

        axes.append(axis)

    xs, ys = axes
    flat = tuple(tuple((xs[x], ys[y], xs[z], ys[w]) for x, y, z, w in g) for g in grids)

    for i, table in enumerate(tables):
        want = flat[i]

        if not i:
            want += tuple(c for grid in flat[len(tables):] for c in grid)

        if (table.bbox != flat[i][0][:2] + flat[i][-1][2:] or len(table.cells) != len(want)
                or len(set(want)) != len(want) or set(table.cells) != set(want)):
            return False

    return True


def _written_fields(
    cells: tuple[Box, ...], columns: int, chars: tuple[Char, ...], *, subset: bool = False,
) -> tuple[str, ...]:
    """한 격자 안의 문자를 모두 같은 순서로 각 칸에 대응시켜 원문을 읽는다."""

    if not cells or columns not in (2, 3) or len(cells) % columns:
        return ()

    a, b = cells[0][:2]
    c, d = cells[-1][2:]
    fonts = ("BCDEEE+ArialMT", "BCDFEE+Arial-BoldMT") if subset else ("ArialMT", "Arial-BoldMT")

    # 조합부는 외곽선의 문자도 이 표에 배정한다. 어느 칸의 안쪽에도 없으면 아래 수량 대조에서 보류한다.
    inside = [t for t in chars if a <= (t.bbox[0] + t.bbox[2]) / 2 <= c and b <= (t.bbox[1] + t.bbox[3]) / 2 <= d]
    used = []
    values = []

    for i, (x, y, z, w) in enumerate(cells):
        group = [t for t in inside if x < (t.bbox[0] + t.bbox[2]) / 2 < z and y < (t.bbox[1] + t.bbox[3]) / 2 < w]
        value = "".join(t.text for t in group)

        if (not value.strip() or not value.endswith(" ")
                or i < columns and any(t.font != fonts[1] for t in group)
                or any(t.rotation != 0 or len(t.text) != 1 or not t.bbox[0] < t.bbox[2]
                       or not t.bbox[1] < t.bbox[3] or t.font not in fonts for t in group)):
            return ()

        used.extend(group)
        values.append(value)

    if used != inside or not used or chars[chars.index(used[0]):][:len(used)] != tuple(used):
        return ()

    return tuple(values)


def _udid_labels(grids: tuple[tuple[Box, ...], ...], chars: tuple[Char, ...], half: float) -> bool:
    """UDID 상위 일곱 필드와 세 설명 안에 들어간 독립적인 비트 표를 대조한다."""

    if tuple(map(len, grids)) != (24, 8, 8, 14) or half not in (.30, .36):
        return False

    tiny = 1.20 if half == .30 else .48
    spaces = [t for t in chars if abs(t.size - 9) > .001 + 1e-9]

    if len(spaces) != 3 or any(t.text != " " or t.font != "ArialMT"
                                or abs(t.size - tiny) > .001 + 1e-9 for t in spaces):
        return False

    outer = _written_fields(grids[0], 3, chars)
    names = ("Field", "Device Capabilities", "Version and Revision", "Vendor ID", "Device ID",
             "Interface", "Subsystem Vendor ID", "Subsystem Device ID")
    labels = ("Bits", "127:120", "119:112", "111:96", "95:80", "79:64", "63:48", "47:32")

    if (not outer or "".join(outer) != "".join(t.text for t in chars)
            or tuple(s + " " for s in labels) != outer[::3] or tuple(s + " " for s in names) != outer[1::3]
            or outer[2] != "Description " or not all(s.startswith("This field ") for s in outer[5::3])):
        return False

    ranges = (("7:6", "5:1", "0"), ("7:6", "5:3", "2:0"), ("15:08", "07", "06", "05", "04", "03:00"))

    for row, grid, bits, gap in zip((1, 2, 5), grids[1:], ranges, spaces):
        x, y, z, w = grids[0][3 * row + 2]
        inner = _written_fields(grid, 2, chars)

        if (not x < gap.bbox[0] < gap.bbox[2] < grid[0][0] < grid[-1][2] < z
                or not y < gap.bbox[1] < gap.bbox[3] < grid[0][1] < grid[-1][3] < w
                or inner[:2] != ("Bits ", "Description ") or inner[2::2] != tuple(v + " " for v in bits)
                or not outer[3 * row + 2].endswith(".  " + "".join(inner))):
            return False

    return outer[-1].endswith("for the Management Endpoint. ")


def udid_bits(
    tables: tuple[TableCandidate, ...], frames: tuple[Box, ...], chars: tuple[Char, ...], half: float,
) -> tuple[tuple[Box, ...], ...]:
    """UDID의 두 검출 후보에서 인쇄된 일곱 필드와 설명 안의 비트 표 세 개를 구한다."""

    if tuple(len(t.cells) for t in tables) != (46, 8) or len(frames) != 264:
        return ()

    # 첫 행의 인쇄 뒤에는 해당 설명의 하위 표가 그 행의 윗변보다 먼저 들어간다.
    upper = list(frames[:19])
    pieces = []
    start = 19

    for count, following in ((4, 1), (4, 3), (7, 0)):
        stop = start + 8 * count + 13
        pieces.append(_inset_cells(frames[start:stop], 2, count, half))
        start = stop + 11 * following
        upper.extend(frames[stop:start])

    upper.extend(frames[start:])
    outer = _inset_cells(tuple(upper), 3, 8, half)
    grids = (outer, *pieces)

    if not _projected_tables(grids, tables) or not _udid_labels(grids, chars, half):
        return ()

    return grids


def _vendor_fills(parent: Box, values: tuple[Box, ...], fills: tuple[Box, ...]) -> bool:
    """UDID 형식 설명 네 줄과 값 표 네 행의 배경을 실제 칸과 대조한다."""

    if len(values) != 10 or len(fills) != 21:
        return False

    x, y, z, w = parent
    expected = [(x + .24, y + .49, z - .36, w - .36)]
    top = y + .48

    for row in range(4):
        bottom = top + 10.32 if row < 3 else values[0][1] - .36
        expected.append((x + 5.28, top, z - 5.40, bottom))
        top = bottom

    for i, (a, b, c, d) in enumerate(values[2:]):
        top = b + (.48 if i >= 6 else .36)
        expected.append((a + .36, top, c - .36, d - .36))
        expected.append((a + (5.40 if i % 2 else 5.52), top, c - 5.40, d - .36))

    return all(a < c and b < d and all(abs(p - q) <= .025 + 1e-9 for p, q in zip((a, b, c, d), actual))
               for (a, b, c, d), actual in zip(expected, fills))


def _vendor_fields(grids: tuple[tuple[Box, ...], ...], chars: tuple[Char, ...]) -> bool:
    """업체별 ID의 두 비트 범위와 형식별 값, 안쪽 표 앞뒤의 공백 소속을 확인한다."""

    if tuple(map(len, grids)) != (6, 6, 10):
        return False

    outer, bits, values = grids
    field = _written_fields(outer, 3, chars)
    parts = _written_fields(bits, 2, chars)
    codes = _written_fields(values, 2, chars)
    gaps = [c for c in chars if abs(c.size - 9) > .001 + 1e-9]

    if (field[:5] != ("Bits ", "Field ", "Description ", "31:00 ", "Vendor Specific ID ")
            or "".join(field) != "".join(c.text for c in chars)
            or not field[5].startswith("This field ensures all UDIDs ")
            or not field[5].endswith("NVMe Enclosure.  " + "".join(parts))
            or parts[:3] != ("Bits ", "Description ", "31:30 ") or parts[4] != "29:00 "
            or not parts[3].startswith("UDID Type: This field distinguishes ")
            or not parts[3].endswith("values 1h and 3h. " + "".join(codes) + " ")
            or not parts[5].startswith("UDID Device ID: This field ") or not parts[5].endswith(". ")
            or codes != ("Value ", "Description ", "0h ", "FRU Information Device ", "1h ", "SMBus/I2C Mux ",
                         "2h ", "Management Endpoint ", "3h ", "Vendor Specific Devices ")
            or len(gaps) != 2 or any(c.text != " " or c.font != "ArialMT"
                                    or abs(c.size - .48) > .001 + 1e-9 for c in gaps)):
        return False

    before, after = gaps

    return (outer[5][0] < before.bbox[0] < before.bbox[2] < bits[0][0] < bits[-1][2] < outer[5][2]
            and outer[5][1] < before.bbox[1] < before.bbox[3] < bits[0][1] < bits[-1][3] < outer[5][3]
            and bits[3][0] < after.bbox[0] < after.bbox[2] < values[0][0] < bits[3][2]
            and bits[3][1] < values[0][1] < values[-1][3] < after.bbox[3] < bits[3][3]
            and chars.index(before) == len("".join(field)) - len("".join(parts)) - 1
            and chars.index(after) == len("".join(field)) - len(parts[4] + parts[5]) - 1)


def udid_vendor(
    table: TableCandidate, frames: tuple[Box, ...], chars: tuple[Char, ...],
) -> tuple[tuple[Box, ...], ...]:
    """업체별 ID의 겹친 세 격자를 판독하고 형식 값 표의 빈 오른쪽 여백만 줄인다."""

    if len(table.cells) != 22 or len(frames) != 150:
        return ()

    outer = _inset_cells(frames[:19] + frames[130:], 3, 2, .36)
    bits = _inset_cells(frames[19:33] + frames[107:130], 2, 3, .36)
    borders = frames[38:52]
    fills = frames[33:38]

    for i in range(52, 100, 12):
        fills += frames[i:i + 4]
        borders += frames[i + 4:i + 12]

    values = _inset_cells(borders + frames[100:107], 2, 5, .36)
    grids = (outer, bits, values)

    if (not _projected_tables(grids, (table,)) or not _vendor_fills(bits[3], values, fills)
            or not _vendor_fields(grids, chars)):
        return ()

    right = bits[3][2]
    end = values[-1][2]

    if (abs(end - right - 2.64) > .025 + 1e-9 or end >= outer[5][2] or values[1][0] >= right
            or any(c >= right and a <= end and b <= values[-1][3] and d >= values[0][1]
                   for t in chars for a, b, c, d in (t.bbox,))):
        return ()

    return outer, bits, tuple((x, y, min(z, right), w) for x, y, z, w in values)


def _snapped_columns(frames: tuple[Box, ...], detected: set[float]) -> dict[float, float]:
    """한 쪽의 세로획 양변이 연쇄적으로 합쳐지는 순서로 검출 열의 위치를 확인한다."""
    vertical = [(a, c) for a, b, c, d in frames if 0 < c - a < 1 and d - b > 5]
    groups: list[list[float]] = []

    for edge in sorted(p for pair in vertical for p in pair):
        if not groups or edge - groups[-1][-1] > 3 + 1e-9:
            groups.append([])

        groups[-1].append(edge)

    positions = {}

    for group in groups:
        center = sum(group) / len(group)
        matches = [x for x in detected if abs(x - center) <= .001 + 1e-9]

        if len(matches) > 1:
            return {}

        if matches:
            positions.update((v, matches[0]) for v in group)

    return {(a + c) / 2: positions[a] for a, c in vertical if a in positions and positions.get(c) == positions[a]}


def _response_projection(
    table: TableCandidate, grids: tuple[tuple[Box, ...], ...], page_frames: tuple[Box, ...],
) -> bool:
    """쪽 전체의 열 병합과 행별 밑변을 반영해 응답 표의 원래 검출 칸을 재현한다."""

    if len(grids) < 2 or not all(grids) or not table.cells or None in table.cells:
        return False

    found = tuple(c for c in table.cells if c is not None)
    xs = _snapped_columns(page_frames, {p for c in found for p in (c[0], c[2])})
    rows = tuple(c[1] for g in grids for c in g) + tuple(c[3] for g in grids for c in g if c[3] == g[-1][3])
    ys = _candidate_axis(rows, tuple(sorted({p for c in found for p in (c[1], c[3])})))

    if any(x not in xs or z not in xs or y not in ys or w not in ys
           or xs[x] >= xs[z] or ys[y] >= ys[w] for g in grids for x, y, z, w in g):
        return False

    flat = [tuple((xs[x], ys[y], xs[z], ys[w]) for x, y, z, w in g) for g in grids]
    cells = list(flat[0])

    if len(cells) < 4 or cells[0][:2] + cells[-1][2:] != table.bbox:
        return False

    for grid, child in zip(grids[1:], flat[1:]):
        # 두 세로선과 밑변을 공유한 첫 설명은 안쪽 윗변에서 잘리거나 설명 열만 검출된다.
        x, y, z, w = cells[3]

        if (child[0][0], child[-1][2], child[-1][3]) == (x, z, w) and y < child[0][1]:
            if grid[0][0] - x > 3 + 1e-9:
                child = child[1::2]
            else:
                cells[3] = (x, y, z, child[0][1])

        cells.extend(child)

    return len(cells) == len(found) == len(set(cells)) and set(cells) == set(found)


def _event_header(header: tuple[Box, ...], fills: tuple[Box, ...]) -> bool:
    """사건 ID 두 줄과 설명 한 줄의 배경을 상위 머리행에 대조한다."""

    if len(header) != 2 or len(fills) != 5:
        return False

    x, y, middle, w = header[0]
    right = header[1][2]
    expected = (
        (x + .36, y + .36, middle - .36, w - .36),
        (x + 5.40, y + .36, middle - 5.40, y + 10.68),
        (x + 5.40, y + 10.68, middle - 5.40, w - .36),
        (middle + .36, y + .36, right - .36, w - .36),
        (middle + 5.40, y + 5.52, right - 5.40, y + 15.84),
    )

    return (min(abs(w - y - h) for h in (21.36, 21.48)) <= .025 + 1e-9
            and all(abs(a - b) <= .025 + 1e-9 for f, g in zip(fills, expected) for a, b in zip(f, g)))


def _event_grids(frames: tuple[Box, ...]) -> tuple[tuple[Box, ...], ...]:
    """사건별로 먼저 인쇄된 하위 표와 뒤따르는 바깥 행의 획을 나눈다."""

    if len(frames) not in (67, 308):
        return ()

    counts = (3,) if len(frames) == 67 else (3, 3, 4, 4, 0, 0, 2, 2)
    outer = frames[5:15]
    children = []
    start = 15

    for i, rows in enumerate(counts):
        if rows:
            stop = start + rows * 8 + 13
            child = _ruled_cells(frames[start + 4:stop], 2, rows, .36, False)
            padding = (0., .84, .24, 0., 0., 0., .12, 0.)[i]

            if not child or not _inset_fills(child[:2], frames[start:start + 4], .36, padding=padding):
                return ()

            children.append(child)
            start = stop

        end = start + (8 if i < len(counts) - 1 else 15)
        outer += frames[start:end]
        start = end

    main = _ruled_cells(outer, 2, len(counts) + 1, .36, True)

    if start != len(frames) or not _event_header(main[:2], frames[:5]):
        return ()

    return (main, *children)


def _event_values(event: int, fields: tuple[str, ...]) -> bool:
    """사건의 종류에 맞는 비트·바이트 범위와 각 값 설명의 이름을 확인한다."""
    names = {
        0: (("7:1", "0"), ("Reserved", "Ready Value (RV):")),
        1: (("7:1", "0"), ("Reserved", "Controller Fatal Status Value (CFSV):")),
        2: (("7:3", "2", "1:0"), ("Reserved", "Shutdown Type Value (STV):", "Shutdown Status Value (SSV):")),
        3: (("7:2", "1", "0"), ("Reserved", "Controller Ready Independent of Media Enable (CRIME):",
                                "Controller Enable Value (CEV):")),
        6: (("0",), ("Composite Temperature Value (CTV):",)),
        7: (("0",), ("Percentage Drive Life Used Value (PUV):",)),
    }

    if event not in names or fields[:2] != ("Bits " if event < 4 else "Bytes ", "Description "):
        return False

    keys, labels = names[event]

    if fields[2::2] != tuple(k + " " for k in keys) or len(fields) != 2 + 2 * len(labels):
        return False

    for name, value in zip(labels, fields[3::2]):
        if name == "Reserved":
            if value != "Reserved ":
                return False
        elif not value.startswith(name + " This ") or not value.endswith(". "):
            return False

    return True


def _event_fields(grids: tuple[tuple[Box, ...], ...], chars: tuple[Char, ...], subset: bool) -> bool:
    """사건 ID부터 설명의 작은 공백과 마지막 하위 표까지 원문 순서와 소속을 대조한다."""

    if tuple(map(len, grids)) not in ((4, 6), (18, 6, 6, 8, 8, 4, 4)):
        return False

    names = ("Ready", "Controller Fatal Status", "Shutdown Status", "Controller Enable",
             "Namespace Attribute Changed", "Firmware Activated", "Composite Temperature", "Percentage Drive Life Used")
    tags = ("RI", "CFSI", "SSI", "CEI", "", "", "CTI", "PUI")
    fields = _written_fields(grids[0], 2, chars, subset=subset)
    gaps = [c for c in chars if abs(c.size - 9) > .001 + 1e-9]
    bold = "BCDFEE+Arial-BoldMT" if subset else "Arial-BoldMT"

    if (fields[:2] != ("Asynchronous Event ID ", "Description ") or "".join(fields) != "".join(c.text for c in chars)
            or len(gaps) != len(grids) - 1 or any(c.text != " " or c.font != bold
                                                or abs(c.size - .48) > .001 + 1e-9 for c in gaps)):
        return False

    child = 0

    for i, label in enumerate(fields[2::2]):
        if label != f"{i:02X}h ({names[i]}) ":
            return False

        description = fields[2 * i + 3]

        if not tags[i]:
            if description != "There shall be no AE Occurrence Specific Info field defined for this AE. ":
                return False

            continue

        child += 1
        grid, gap = grids[child], gaps[child - 1]
        x, y, z, w = grids[0][2 * i + 3]
        info = _written_fields(grid, 2, chars, subset=subset)
        prefix = (f"{names[i]} Info ({tags[i]}): This field defines the contents of the "
                  f"AE Occurrence Specific Info field for the {names[i]} AE.  ")

        if (not x < grid[0][0] < grid[-1][2] < z or not x < gap.bbox[0] < gap.bbox[2] < z
                or not y < gap.bbox[1] < gap.bbox[3] < grid[0][1] < grid[-1][3] < w
                or not _event_values(i, info) or description != prefix + "".join(info)
                or chars.index(gap) != len("".join(fields[:2 * i + 3])) + len(prefix) - 1):
            return False

    return True


def event_tables(
    table: TableCandidate, frames: tuple[Box, ...], chars: tuple[Char, ...], page_frames: tuple[Box, ...], subset: bool,
) -> tuple[tuple[Box, ...], ...]:
    """비동기 사건 표의 첫 부분과 실제로 정보 필드가 있는 설명의 하위 표를 복원한다."""

    if (len(table.cells), len(frames)) not in ((7, 67), (54, 308)):
        return ()

    grids = _event_grids(frames)

    if not _response_projection(table, grids, page_frames) or not _event_fields(grids, chars, subset):
        return ()

    return grids


def _frequency_fields(
    outer: tuple[Box, ...], values: tuple[Box, ...], chars: tuple[Char, ...], subset: bool,
) -> bool:
    """주파수 응답의 비트 설명과 값 표를 구분하고 마지막 공백의 소속을 확인한다."""

    if len(outer) != 6 or len(values) != 12 or not chars:
        return False

    fields = _written_fields(outer, 2, chars, subset=subset)
    codes = _written_fields(values, 2, chars, subset=subset)

    if (fields[:5] != ("Bits ", "Description ", "23:04 ", "Reserved ", "03:00 ")
            or "".join(fields) != "".join(c.text for c in chars)
            or not fields[5].startswith("SMBus/I2C Frequency (SFREQ): This field shall indicate the frequency ")
            or not fields[5].endswith("shall set this field to 1h. " + "".join(codes) + " ")
            or codes[:3] != ("Value ", "Description ", "0h ")
            or not codes[3].startswith("Obsolete. This value is obsolete ")
            or not codes[3].endswith("previous definition. ")
            or codes[4:] != ("1h ", "100 kHz ", "2h ", "400 kHz ", "3h ", "1 MHz ", "4h to Fh ", "Reserved ")):
        return False

    x, y, z, w = outer[5]
    space = chars[-1]
    a, b, c, d = space.bbox

    return (all(abs(t.size - 9) <= .001 + 1e-9 for t in chars[:-1])
            and space.text == " " and space.font == ("BCDEEE+ArialMT" if subset else "ArialMT")
            and abs(space.size - .48) <= .001 + 1e-9
            and x < a < c < values[0][0] < values[-1][2] < z
            and y < values[0][1] < values[-1][3] < (b + d) / 2 < d < w)


def frequency_tables(
    table: TableCandidate, frames: tuple[Box, ...], chars: tuple[Char, ...], page_frames: tuple[Box, ...], subset: bool,
) -> tuple[tuple[Box, ...], ...]:
    """서로 다른 두께로 인쇄된 2-Wire 응답의 비트 표와 내부 값 표를 복원한다."""

    if len(table.cells) != 18 or len(frames) != 98:
        return ()

    # 본표의 마지막 행 윗변 앞에 값 표의 머리 배경과 격자 전체가 인쇄된다.
    outer = _ruled_cells(frames[4:22] + frames[83:], 2, 3, .24, True)
    values = _ruled_cells(frames[26:83], 2, 6, .36, False)

    if (not _inset_fills(outer[:2], frames[:4], .24)
            or not _inset_fills(values[:2], frames[22:26], .36, top_offset=.12)
            or not _response_projection(table, (outer, values), page_frames)
            or not _frequency_fields(outer, values, chars, subset)):
        return ()

    return outer, values


def _bit_outline(left: Box, ys: tuple[float, ...]) -> tuple[Box, ...]:
    """비트 열의 왼쪽 위 모서리와 머리글 배경을 포함한 겹선을 복원한다."""

    x, y, z, w = left

    if (len(ys) != 4 or not 49 < z - x < 50 or any(not 10.7 < b - a < 11.1 for a, b in zip(ys, ys[1:]))
            or abs(y - ys[0] + .24) > .025 or abs(w - ys[-1] - .24) > .025):
        return ()

    a, b = x + .48, x + .96
    levels = tuple(q + t for q in ys for t in (-.24, .24))
    top, inside, bottom = levels[:3]
    rules = []

    for i, height in enumerate(levels):
        rules.extend([(x, height, a, height)] * (3 if i in (1, 6) else 2))

        if i < 2:
            rules.extend([(a, height, b, height), (b, height, z, height)])
        else:
            rules.append((a, height, z, height))

    for i, (start, stop) in enumerate(zip(levels, levels[1:])):
        rules.extend([(x, start, x, stop)] * (2 if i in (0, 6) else 1))
        copies = 3 if i in (0, 6) else 2 if i in (1, 2, 4) else 1
        rules.extend([(a, start, a, stop)] * copies)

    rules.extend([(b, top, b, inside)] * 2)

    for height in (inside, bottom):
        rules.extend([(a, height, z - .12, height), (x + 5.52, height, z - 5.28, height)])

    rules.extend((p, inside, p, bottom) for p in (x + 5.52, z - 5.28))

    return tuple(rules)


def _bit_strokes(left: Box, ys: tuple[float, ...], edges: tuple[Edge, ...]) -> bool:
    """겹친 선을 하나씩만 사용해 원래 인쇄와 모서리까지 확인한다."""

    expected = _bit_outline(left, ys)

    if not expected or len(edges) != len(expected):
        return False

    available = list(edges)

    for box in expected:
        direction = "h" if box[1] == box[3] else "v"

        for i, edge in enumerate(available):
            if edge.orientation == direction and all(abs(a - b) <= .025 for a, b in zip(edge.bbox, box)):
                available.pop(i)
                break
        else:
            return False

    return True


def _bit_labels(cells: tuple[Box, ...], chars: tuple[Char, ...]) -> bool:
    """각 칸에 인쇄된 한 줄을 원문 순서와 위치로 대조한다."""

    fields = (
        "Bits ", "Description ", "23:16 ", "Reserved ", "15:00 ",
        "Response Data Length: The length, in bytes, of the Response Data field in this Response Message. ",
    )

    if len(cells) != 6 or len(chars) != sum(map(len, fields)):
        return False

    index = 0
    above = 0.

    for i, (text, box) in enumerate(zip(fields, cells)):
        x, y, z, w = box
        line = chars[index:index + len(text)]
        index += len(text)
        a, b = line[0].bbox[:2]
        end = line[-1].bbox[2]

        if (any(u.text != v or u.rotation != 0 or abs(u.size - 9) > .001 for u, v in zip(line, text))
                or not 1.35 < b - y < 1.75
                or any(not x < p < r < z or not y < q < s < w or abs(q - b) > .025 or abs(s - q - 9) > .025
                       for c in line for p, q, r, s in (c.bbox,))
                or any(u.bbox[0] >= v.bbox[0] or abs(v.bbox[0] - u.bbox[2]) > 1.
                       for u, v in zip(line, line[1:]))):
            return False

        if (i < 2 and any(c.text.strip() and "bold" not in c.font.lower() for c in line)
                or i in (2, 3) and sum("bold" in c.font.lower() for c in line) * 2 > len(line)):
            return False

        if i % 2:
            if abs(above - b) > .025 or not 5.1 < a - x < 5.5 or i == 5 and not 5.5 < z - end < 6.:
                return False
        else:
            above = b

            if abs((a + end - x - z) / 2 - 1.07) > .20:
                return False

    return True


def response_bits(
    table: TableCandidate, left: Box, edges: tuple[Edge, ...], chars: tuple[Char, ...], *,
    page_edges: tuple[Edge, ...],
) -> tuple[Box, ...]:
    """원래 세 칸 표의 왼쪽에 잘린 비트 열이 있는지 판독한다."""

    x, y, z, w = table.bbox
    right = tuple(c for c in table.cells if c is not None)

    if (len(right) != 3 or right != table.cells or not 410 < z - x < 414
            or abs(x - left[2] - .24) > .025 or right[0][1] != y or right[-1][3] != w
            or any(a != x or c != z for a, _, c, _ in right)
            or any(a[3] != b[1] for a, b in zip(right, right[1:]))):
        return ()

    ys = (y, *(c[3] for c in right))

    if not _bit_strokes(left, ys, edges) or not _description_space(right, page_edges):
        return ()

    cells = tuple(cell for part in right for cell in ((left[0] + .24, part[1], x, part[3]), part))

    return cells if _bit_labels(cells, chars) else ()


def _description_space(cells: tuple[Box, ...], edges: tuple[Edge, ...]) -> bool:
    """오른쪽 세 칸을 가르는 획과 머리글 배경의 두께를 구별한다."""

    if len(cells) != 3:
        return False

    for i, (x, y, z, w) in enumerate(cells):
        inside = [e for e in edges for a, b, c, d in (e.bbox,)
                  if x + .4 < c and a < z - .4 and y + .4 < d and b < w - .4]

        if not inside:
            continue

        if i or len(inside) != 2:
            return False

        inside.sort(key=lambda e: e.bbox[0])

        for edge, expected in zip(inside, (x + 5.28, z - 5.28)):
            a, b, c, d = edge.bbox

            if (edge.orientation != "v" or abs(a - c) > .025 or abs(a - expected) > .35
                    or abs(b - y - .24) > .025 or abs(d - w + .24) > .025):
                return False

        left, right = inside[0].bbox[0], inside[1].bbox[0]

        for height in (y + .24, w - .24):
            if not any(e.orientation == "h" and abs(a - left) <= .025 and abs(c - right) <= .025
                       and abs(b - height) <= .025 and abs(d - height) <= .025
                       for e in edges for a, b, c, d in (e.bbox,)):
                return False

    return True
