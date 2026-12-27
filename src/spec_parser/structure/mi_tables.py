"""NVMe-MI 표의 인쇄 경계와 중첩된 칸의 원문을 대조한다."""

from __future__ import annotations

from spec_parser.types import Box, Char, TableCandidate


def _inset_rules(xs: tuple[float, ...], ys: tuple[float, ...], half: float) -> tuple[Box, ...]:
    """안팎 표가 공유하는 인쇄 순서에 따라 모서리와 선의 사각형을 구한다."""
    t = half

    if (len(xs) not in (3, 4) or len(ys) < 3 or t not in (.30, .36)
            or any(b - a < 10 for axis in (xs, ys) for a, b in zip(axis, axis[1:]))):
        return ()

    parts = []
    outside = len(xs) == 4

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
    header: tuple[Box, ...], fills: tuple[Box, ...], half: float,
) -> bool:
    """각 열 이름 뒤의 칸 배경과 글자 배경 두 장을 순서대로 확인한다."""

    if len(header) not in (2, 3) or len(fills) != 2 * len(header) or half not in (.30, .36):
        return False

    for i, (x, y, z, w) in enumerate(header):
        a, b, c, d = fills[2 * i]
        left, top, right, bottom = fills[2 * i + 1]
        gap = .90 if half == .30 and len(header) == 3 else half
        inset = 5.10

        if (abs(a - x - half) > .611 + 1e-9 or abs(c - z + half) > .151 + 1e-9
                or abs(b - y - gap) > .02 + 1e-9 or abs(d - w + half) > .02 + 1e-9
                or abs(top - b) > .02 + 1e-9 or abs(bottom - d) > .02 + 1e-9
                or abs(left - a - inset) > .341 + 1e-9 or abs(c - right - inset) > .341 + 1e-9
                or not a < left < right < c or not b < d):
            return False

    return True


def _inset_cells(frames: tuple[Box, ...], columns: int, rows: int, half: float) -> tuple[Box, ...]:
    """첫 행 세로선과 설명 열 가로선의 중심을 따로 구하고 표 전체의 테두리를 대조한다."""

    if columns not in (2, 3) or not 2 <= rows <= 8 or half not in (.30, .36):
        return ()

    fills = frames[:2 * columns]
    borders = frames[2 * columns:]
    first = tuple((x + z) / 2 for x, y, z, w in borders if z - x < 1 and w - y > 5)
    ys = tuple((y + w) / 2 for x, y, z, w in borders if z - x > 200 and w - y < 1)
    xs = first[:columns + 1]

    if len(xs) != columns + 1 or len(ys) != rows + 1:
        return ()

    rules = _inset_rules(xs, ys, half)

    if not rules or len(rules) != len(borders) or any(
        abs(p - q) > .025 + 1e-9 for a, b in zip(rules, borders) for p, q in zip(a, b)
    ):
        return ()

    cells = tuple((x, y, z, w) for y, w in zip(ys, ys[1:]) for x, z in zip(xs, xs[1:]))

    return cells if _inset_fills(cells[:columns], fills, half) else ()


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


def _written_fields(cells: tuple[Box, ...], columns: int, chars: tuple[Char, ...]) -> tuple[str, ...]:
    """한 격자 안의 문자를 모두 같은 순서로 각 칸에 대응시켜 원문을 읽는다."""

    if not cells or columns not in (2, 3) or len(cells) % columns:
        return ()

    a, b = cells[0][:2]
    c, d = cells[-1][2:]

    # 조합부는 외곽선의 문자도 이 표에 배정한다. 어느 칸의 안쪽에도 없으면 아래 수량 대조에서 보류한다.
    inside = [t for t in chars if a <= (t.bbox[0] + t.bbox[2]) / 2 <= c and b <= (t.bbox[1] + t.bbox[3]) / 2 <= d]
    used = []
    values = []

    for i, (x, y, z, w) in enumerate(cells):
        group = [t for t in inside if x < (t.bbox[0] + t.bbox[2]) / 2 < z and y < (t.bbox[1] + t.bbox[3]) / 2 < w]
        value = "".join(t.text for t in group)

        if (not value.strip() or not value.endswith(" ")
                or i < columns and any(t.font != "Arial-BoldMT" for t in group)
                or any(t.rotation != 0 or len(t.text) != 1 or not t.bbox[0] < t.bbox[2]
                       or not t.bbox[1] < t.bbox[3] or t.font not in ("ArialMT", "Arial-BoldMT") for t in group)):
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
