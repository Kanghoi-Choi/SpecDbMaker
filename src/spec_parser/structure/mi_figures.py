"""NVMe-MI 도해의 전원 표시·시간 구간·사건 및 안쪽 이름의 위치를 확인한다."""

from __future__ import annotations

import re

from spec_parser.types import Box, Char, Edge, Fragment


def _timing_braces(edges: tuple[Edge, ...]) -> bool:
    """가동 시간 그림에서 각 상태와 시간의 폭을 나타내는 위아래 괄호를 확인한다."""

    if len(edges) != 131:
        return False

    spans = ((19, 7.875, 67.500, 5.962, 0.), (25, 68.062, 321.800, 25.374, 0.),
             (31, 321.800, 420.800, 9.900, 0.), (37, 70., 133., 6.300, 120.730),
             (43, 8.990, 70., 6.901, 120.730), (57, 70.914, 160.630, 8.972, 181.300),
             (63, 70.914, 205., 13.409, 244.300), (93, 231.720, 297.250, 6.550, 120.730))

    for start, left, right, bend, top in spans:
        center = (left + right) / 2
        y = top + 14.4
        point, base = (top, y + 14.4) if not top else (y + 14.4, top)
        corners = ((left, base), (left + bend, y), (center, y), (center, point),
                   (center, y), (right - bend, y), (right, base))

        if top:
            corners = corners[::-1]

        for edge, (x, y), (z, w) in zip(edges[start:start + 6], corners, corners[1:]):
            expected = min(x, z), min(y, w), max(x, z), max(y, w)

            if edge.orientation != "other" or any(
                abs(a - b) > .006 + 1e-9 for a, b in zip(edge.bbox, expected)
            ):
                return False

    return True


def _timing_marks(edges: tuple[Edge, ...]) -> bool:
    """가로축의 여덟 시점이 같은 중심에서 각 네 조각씩 겹쳐 그려졌는지 확인한다."""

    if len(edges) != 131:
        return False

    centers = ((115, 8.719), (49, 67.469), (69, 132.720), (77, 160.),
               (85, 204.720), (99, 231.720), (107, 296.970), (123, 322.880))

    for i, x in centers:
        y = 96.020 if i == 123 else 95.750
        left = x - 8.72
        right = x + (8.71 if i == 123 else 8.72)
        parts = ((left, y - 8.72, x, y), (x, y - 8.72, right, y),
                 (x, y, right, y + 8.72), (left, y, x, y + 8.72))

        for edge, part in zip(edges[i:i + 8], parts * 2):
            if edge.orientation != "other" or any(abs(a - b) > .003 + 1e-9 for a, b in zip(edge.bbox, part)):
                return False

    return True


def _timing_axis(edges: tuple[Edge, ...]) -> bool:
    """전원 표시 빗선과 각 시점의 세로선, 두 겹 가로축을 실제 방향과 대조한다."""

    if len(edges) != 131:
        return False

    stems = (
        (8.076, 28.8, 8.076, 289.8), (67.75, 28.8, 69.84, 287.516),
        (8.076, 54.13, 26.357, 92.38), (132.999, 28.8, 132.999, 120.73),
        (160.629, 28.8, 160.629, 181.299), (204.919, 28.8, 205, 244.3),
        (231.72, 28.8, 231.72, 118.3), (297.25, 28.8, 297.25, 120.73),
        (322, 54.13, 340.28, 92.38), (322, 28.8, 322, 92.38),
        (421, 28.8, 421, 92.38),
    )
    bar = ((8.076, 99.130, 420.997, 99.130), (420.997, 92.380, 420.997, 99.130),
           (8.076, 92.380, 420.997, 92.380), (8.076, 92.380, 8.076, 99.130))

    for i, (edge, bounds) in enumerate(zip(edges, stems + bar * 2)):
        if edge.orientation != ("v" if i < 11 else "other") or any(
            abs(a - b) > .001 + 1e-9 for a, b in zip(edge.bbox, bounds)
        ):
            return False

    return True


def _timing_words(chars: tuple[Char, ...], box: Box) -> bool:
    """상태 세 구간과 전원, 시간 이름·시점 및 범례를 원문 위치와 함께 대조한다."""

    if len(chars) != 277:
        return False

    x, y, z, w = box
    sx, sy = 421 / (z - x), 289.8 / (w - y)
    labels = (
        "Not", "Operational", "Operational", "Not", "Operational", "Power", "On", "MUT", "1", "second", "2", "MERIMTO",
        "MERWMTO", "3", "4", "5", "MUT", "6", "7", "Power", "Off", "1", "8", "Key:",
        "MUT: Maximum Unresponsiveness Time field value",
        "MERIMTO: Management Endpoint Read Independent of Media Timeout field value",
        "MERWMTO: Management Endpoint Read With Media Timeout field value",
    )
    positions = (
        (26.539, -36.207, 48.494, 14.275), (1.189, -19.387, 73.321, 14.275), (179.419, -25.407, 251.549, 14.3),
        (361.76, -34.237, 383.772, 14.275), (336.44, -17.407, 408.572, 14.275), (30.064, 37.067, 58.144, 9.75),
        (30.064, 49.048, 43.024, 9.775), (84.939, 150.862, 115.445, 14.275), (35.314, 153.292, 43.251, 14.275),
        (16.614, 170.112, 62.08, 14.275), (64.739, 91.24, 69.757, 9.025), (82.539, 213.992, 149.089, 14.275),
        (104.259, 277.112, 179.96, 14.275), (130.119, 91.24, 135.137, 9.025), (157.439, 91.24, 162.457, 9.025),
        (202.239, 91.24, 207.257, 9.025), (249.49, 150.862, 279.952, 14.275), (229.26, 91.24, 234.278, 9.025),
        (294.64, 91.24, 299.658, 9.025), (344.26, 37.648, 372.246, 9.775), (344.26, 49.668, 357.466, 9.775),
        (5.889, 91.24, 10.907, 9.025), (320.59, 91.51, 325.608, 9.025), (8.814, 298.329, 28.29, 9),
        (8.814, 309.154, 213.88, 9), (8.814, 319.934, 338.281, 9.025), (8.814, 330.759, 302.317, 9.025),
    )
    index = 0
    tol = .001 + 1e-9

    for label, (left, top, right, size) in zip(labels, positions):
        part = chars[index:index + len(label)]
        font = "Arial-BoldMT" if label == "Key:" else "ArialMT"
        index += len(label)

        if ("".join(c.text for c in part) != label or abs((part[0].bbox[0] - x) * sx - left) > tol
                or abs((part[-1].bbox[2] - x) * sx - right) > tol
                or any(c.rotation != 0 or c.font.split("+")[-1] != font or len(c.text) != 1 or a >= r
                       or abs((b - y) * sy - top) > tol or abs(c.size * sy - size) > tol
                       or abs(d - b - c.size) > tol for c in part for a, b, r, d in (c.bbox,))
                or any(abs(b.bbox[0] - a.bbox[2]) * sx > .645 + 1e-9 for a, b in zip(part, part[1:]))):
            return False

    return index == len(chars)


def _power_cells(
    group: tuple[Char, ...], labels: tuple[Fragment, ...], grid: Box, cells: tuple[Box | None, ...],
) -> bool:
    """가동 시간 그림의 전원을 켜고 끄는 두 줄이 격자 후보 네 칸의 원문인지 확인한다."""

    if len(group) != 277 or len(labels) != 4:
        return False

    words = (group[39:44], group[79:84], group[44:46], group[84:87])

    for label, chars in zip(labels, words):
        box = (min(t.bbox[0] for t in chars), min(t.bbox[1] for t in chars),
               max(t.bbox[2] for t in chars), max(t.bbox[3] for t in chars))

        if (label.char_ids != tuple(c.id for c in chars) or label.role != "content" or label.bbox != box
                or label.raw_text != "".join(c.text for c in chars) or label.rotation != 0
                or not chars[0].id.startswith(f"p{label.page}:c")):
            return False

    a, b, c, d = (t.bbox for t in labels)
    x = min(a[0], c[0])
    y = min(a[1], b[1])
    z = max(b[2], d[2])
    w = max(c[3], d[3])
    middle = (max(a[2], c[2]) + min(b[0], d[0])) / 2
    split = (max(a[3], b[3]) + min(c[1], d[1])) / 2

    return (grid == (x, y, z, w) and cells == ((x, y, middle, split), (middle, y, z, split),
                                              (x, split, middle, w), (middle, split, z, w)))


def timing_example(
    box: Box, title: str, chars: tuple[Char, ...], edges: tuple[Edge, ...], labels: tuple[Fragment, ...],
    grid: Box, cells: tuple[Box | None, ...],
) -> tuple[Char, ...]:
    """가동 시간 예시에서 원문 범례와 전원 이름까지 포함하는 도해의 문자를 구한다."""
    x, y, z, w = box
    eps = 1e-9

    if (not re.fullmatch(r"Figure [1-9][0-9]{0,3}: Operational Time Example Timing Diagram ", title)
            or not 452.7 + eps < z - x < 453.4 - eps or not 312.6 + eps < w - y < 313.8 - eps):
        return ()

    sx, sy = 421 / (z - x), 289.8 / (w - y)
    strokes = tuple(Edge(((a - x) * sx, (b - y) * sy, (c - x) * sx, (d - y) * sy), t.orientation)
                    for t in edges for a, b, c, d in (t.bbox,)
                    if x - 2 < c and a < z + 2 and y - 41 < d and b < w + 56)

    if not _timing_axis(strokes) or not _timing_braces(strokes) or not _timing_marks(strokes):
        return ()

    group = tuple(sorted((t for t in chars for a, b, c, d in (t.bbox,)
                          if x - 2 < (a + c) / 2 < z + 2 and y - 41 < (b + d) / 2 < w + 56),
                         key=lambda t: (len(t.id), t.id)))

    if _timing_words(group, box) and _power_cells(group, labels, grid, cells):
        return group

    return ()


def _event_braces(edges: tuple[Edge, ...], retry: bool) -> bool:
    """각 사건의 상태와 전송 간격, 재시도 지연에 대응하는 괄호를 확인한다."""

    if len(edges) != (139 if retry else 165):
        return False

    if retry:
        spans = ((24, 7.541, 165.065, 0.), (30, 165.047, 393.922, .018), (43, 165.181, 343.148, 51.884),
                 (105, 183.280, 222.490, 251.854), (111, 7.820, 110.376, 251.854), (125, 303.545, 342.754, 252.259))
    else:
        spans = ((28, 7.702, 106.278, 0.), (34, 106.278, 295.221, 0.), (40, 295.221, 389.692, 0.),
                 (53, 295.221, 393.800, 71.421), (131, 311.651, 360.812, 282.360),
                 (137, 106.278, 295.221, 282.360), (143, 377.498, 426.659, 283.661))

    height = 25.933 if retry else 26.575
    directions = ("other", "h", "other", "other", "h", "other")

    for start, left, right, top in spans:
        step = (right - left) / 10
        x, y = (left + right) / 2, top + height / 2
        w, p = (top, top + height) if start > 100 else (top + height, top)
        points = ((left, w), (left + step, y), (x, y), (x, p), (x, y), (right - step, y), (right, w))

        if start > 100:
            points = points[::-1]

        for i, ((a, b), (c, d)) in enumerate(zip(points, points[1:])):
            edge = edges[start + i]
            box = min(a, c), min(b, d), max(a, c), max(b, d)

            if edge.orientation != directions[i] or any(abs(u - v) > .008 + 1e-9 for u, v in zip(box, edge.bbox)):
                return False

    return True


def _event_marks(edges: tuple[Edge, ...], retry: bool) -> bool:
    """알림 사건의 번호를 감싼 겹선이 시간축을 따라 늘어서는지 확인한다."""

    if len(edges) != (139 if retry else 165):
        return False

    if retry:
        marks = ((97, 7.792), (131, 164.422), (117, 183.164), (49, 222.740), (57, 240.839),
                 (65, 303.429), (73, 343.907), (81, 371.551), (89, 393.922))
        y, width, height = 216.378, 7.793, 7.852
    else:
        marks = ((123, 7.958), (59, 106.278), (67, 155.823), (75, 201.005), (83, 295.221),
                 (91, 311.395), (99, 338.094), (107, 361.716), (115, 377.626), (157, 393.544))
        y, width, height = 226.100, 7.959, 8.047

    for i, x in marks:
        parts = ((x - width, y - height, x, y), (x, y - height, x + width, y),
                 (x, y, x + width, y + height), (x - width, y, x, y + height))

        if edges[i:i + 4] != edges[i + 4:i + 8]:
            return False

        for edge, box in zip(edges[i:i + 4], parts):
            if edge.orientation != "other" or any(abs(a - b) > .010 + 1e-9 for a, b in zip(edge.bbox, box)):
                return False

    return True


def _event_lines(edges: tuple[Edge, ...], retry: bool) -> bool:
    """사건이 일어나는 위치에서 설명과 세로 구분선까지 연결되는지 확인한다."""

    if retry:
        lines = (
            (7.541, 28.967, 7.627, 331.881), (110.376, 32.029, 110.376, 331.881),
            (343.148, 78.627, 343.148, 331.881), (393.922, 25.951, 393.922, 332.331),
            (7.792, 178.892, 23.88, 208.526), (136.518, 179.523, 164.422, 208.526),
            (183.164, 224.23, 183.164, 250.841), (165.065, 25.933, 165.181, 331.881),
            (222.74, 224.23, 222.74, 250.841), (303.429, 224.635, 303.429, 251.246),
            (343.014, 224.635, 343.014, 251.246), (393.922, 177.902, 410.01, 208.526),
            (371.551, 121.174, 398.454, 208.526), (289.289, 137.382, 303.429, 208.526),
            (212.873, 117.122, 240.839, 208.526), (152.606, 139.408, 222.74, 208.526),
        )
    else:
        lines = (
            (7.702, 34.049, 7.702, 387.002), (106.278, 34.049, 106.278, 387.002),
            (295.221, 104.639, 295.221, 387.002), (393.8, 104.639, 393.8, 387.002),
            (7.958, 187.687, 24.388, 218.054), (89.594, 137.858, 106.278, 218.054),
            (145.299, 145.905, 155.823, 218.054), (188.427, 173.882, 201.005, 218.054),
            (254.147, 117.927, 338.094, 218.054), (393.544, 146.163, 410.357, 218.054),
            (249.911, 154.468, 311.395, 218.054), (311.395, 234.147, 311.651, 279.038),
            (361.716, 234.147, 361.716, 279.038), (377.242, 235.439, 377.498, 280.339),
            (426.659, 229.21, 427.563, 280.339), (295.221, 258.277, 311.532, 258.277),
            (297.147, 258.277, 303.436, 395.307), (361.716, 258.969, 377.379, 258.969),
            (370.187, 258.969, 373.263, 395.307), (360.283, 145.148, 377.626, 218.054),
        )

    if len(edges) != (139 if retry else 165):
        return False

    for i, box in enumerate(lines):
        direction = "h" if not retry and i in (15, 17) else "v"
        edge = edges[i]

        if edge.orientation != direction or any(abs(a - b) > .001 + 1e-9 for a, b in zip(edge.bbox, box)):
            return False

    return True


def _event_arrows(edges: tuple[Edge, ...], retry: bool) -> bool:
    """마지막 상태 옆의 오른쪽 화살표와 지연 구간의 양방향 화살촉을 대조한다."""

    if len(edges) != (139 if retry else 165):
        return False

    if retry:
        x, y, z, w = 403.307, 10.058, 437.702, 23.565
        left, top, right, bottom = 434.571, 1.036, 450.229, 32.587
        actual = edges[36:43]
    else:
        x, y, z, w = 395.169, 14.672, 430.296, 28.513
        left, top, right, bottom = 427.098, 5.426, 443.089, 37.759
        actual = edges[46:53] + edges[149:157]

    center = (top + bottom) / 2
    parts = [(x, w, z, w), (z, y, z, w), (x, y, z, y), (x, y, x, w),
             (left, top, right, center), (left, center, right, bottom), (left, top, left, bottom)]

    if not retry:
        for i in (15, 17):
            a, b, c, _ = edges[i].bbox
            parts.extend(((a, b - 3.248, a + 3.213, b), (a, b, a + 3.213, b + 3.248),
                          (c - 3.213, b, c, b + 3.248), (c - 3.213, b - 3.248, c, b)))

    for i, (edge, part) in enumerate(zip(actual, parts)):
        if edge.orientation != ("h" if i in (0, 2) else "other") or any(
            abs(a - b) > .001 + 1e-9 for a, b in zip(edge.bbox, part)
        ):
            return False

    return True


def _event_bar(
    edges: tuple[Edge, ...], retry: bool, cells: tuple[Box | None, ...],
) -> bool:
    """시간축의 가는 띠와 세로선 사이에 잡힌 한 행의 모든 칸이 겹선에 맞는지 확인한다."""

    if (len(edges) != (139 if retry else 165) or len(cells) != (4 if retry else 3) or None in cells):
        return False

    if retry:
        start = 16
        x, y, z, w = 7.541, 213.335, 433.866, 219.413
        xs = (7.667, 110.376, 165.065, 343.081, 393.922)
    else:
        start = 20
        x, y, z, w = 7.702, 222.982, 443.091, 229.210
        xs = (7.830, 106.278, 296.184, 393.672)

    sides = ((x, w, z, w), (z, y, z, w), (x, y, z, y), (x, y, x, w))
    tol = .001 + 1e-9

    for i, (edge, side) in enumerate(zip(edges[start:start + 8], sides * 2)):
        if edge.orientation != ("other" if i % 2 else "h") or any(
            abs(a - b) > tol for a, b in zip(edge.bbox, side)
        ):
            return False

    for i, cell in enumerate(cells):
        if any(abs(a - b) > tol for a, b in zip(cell, (xs[i], y, xs[i + 1], w))):
            return False

    return True


def _event_acknowledgement() -> tuple[tuple[str, float, float, float, float], ...]:
    """세 사건의 수신 확인 예시의 표기와 시간축의 번호를 인쇄 순서와 위치로 나타낸다."""

    return (
        ("AE Disarmed ", 19.082, -32.404, 98.185, 13.172), ("State", 41.833, -16.884, 71.736, 13.172),
        ("AE Armed State", 151.451, -23.408, 242.842, 13.172), ("AE Disarmed ", 302.934, -31.574, 381.803, 13.172),
        ("State", 325.68, -16.053, 355.492, 13.172), ("AE Armed ", 383.44, -18.526, 445.34, 13.149),
        ("State", 397.652, -2.997, 427.503, 13.149), ("AEM", 336.679, 37.448, 364.68, 13.172),
        ("Transmission Interval", 289.744, 52.968, 411.364, 13.172), ("2", 103.851, 222.105, 108.431, 8.328),
        ("3", 153.468, 222.105, 158.049, 8.328), ("4", 198.714, 222.105, 203.294, 8.328),
        ("5", 293.076, 222.105, 297.656, 8.328), ("6", 309.278, 222.105, 313.858, 8.328),
        ("7", 336.022, 222.105, 340.602, 8.328), ("8", 359.662, 222.105, 364.243, 8.328),
        ("9", 375.608, 222.105, 380.189, 8.328), ("1", 5.39, 222.105, 9.971, 8.328),
        ("End of ", 27.776, 166.581, 57.046, 8.997), ("Management ", 27.776, 177.682, 83.825, 8.997),
        ("Endpoint Reset", 27.776, 188.736, 90.063, 9.02), ("AEs Enabled via ", 18.694, 127.946, 88.315, 8.997),
        ("Configuration Set", 15.134, 139.037, 85.547, 8.997), ("AE #1 Occurs", 114.694, 128.241, 171.117, 8.997),
        ("AE #2 Occurs", 159.128, 156.228, 215.784, 9.02), ("AE #3 Occurs", 221.652, 100.199, 278.086, 9.02),
        ("Transmit ", 210.79, 122.409, 248.8, 8.997), ("AEM for AEs ", 194.014, 133.464, 248.466, 9.02),
        ("#1, #2", 220.922, 144.555, 246.395, 9.02), ("Minimize this time", 221.013, 393.377, 293.632, 9.02),
        ("Minimize this time", 379.232, 392.132, 451.931, 9.02), ("AEM Ack", 414.337, 89.098, 451.623, 9.02),
        ("for AEs ", 414.337, 100.199, 446.903, 9.02), ("#1, #2", 414.337, 111.309, 439.79, 8.997),
        ("Return ", 414.337, 133.464, 444.173, 9.02), ("AE #3 in ", 414.337, 144.555, 451.008, 9.02),
        ("AEM Ack ", 414.337, 155.674, 454.394, 8.997), ("Response ", 414.337, 166.729, 457.851, 9.02),
        ("Message", 414.337, 177.82, 451.436, 9.02), ("AEM Delay ", 168.757, 318.187, 236.016, 13.149),
        ("Interval", 179.774, 333.712, 221.644, 13.149), ("AEM ", 322.577, 310.395, 353.561, 13.172),
        ("Retry ", 321.144, 325.92, 355.659, 13.172), ("Delay", 320.067, 341.445, 352.68, 13.172),
        ("AEM ", 398.656, 311.687, 429.719, 13.172), ("Retry ", 397.241, 327.212, 431.718, 13.172),
        ("Delay", 396.164, 342.737, 428.751, 13.172), ("Retransmit ", 312.673, 123.166, 358.897, 8.997),
        ("AEM for AEs ", 304.55, 134.221, 359.002, 9.02), ("#1, #2", 331.449, 145.321, 356.922, 9.02),
        ("10", 389.254, 222.105, 398.626, 8.328),
    )


def _event_attempts() -> tuple[tuple[str, float, float, float, float], ...]:
    """재전송 시도 예시의 표기와 시간축의 번호를 인쇄 순서와 위치로 나타낸다."""

    return (
        ("AE Armed State", 54.971, -18.367, 144.664, 12.854), ("AE Disarmed State", 232.16, -19.159, 338.617, 12.854),
        ("AE Armed ", 389.793, -22.689, 450.268, 12.854), ("State", 403.718, -7.543, 432.909, 12.854),
        ("AEM", 241.321, 22.757, 268.688, 12.854), ("Transmission Interval", 195.364, 37.929, 314.094, 12.854),
        ("4", 220.523, 212.524, 225.008, 8.127), ("5", 238.64, 212.524, 243.125, 8.127),
        ("6", 301.311, 212.524, 305.795, 8.127), ("7", 341.852, 212.524, 346.337, 8.127),
        ("8", 369.532, 212.524, 374.016, 8.127), ("9", 391.938, 212.524, 396.423, 8.127),
        ("1", 5.278, 212.524, 9.763, 8.127), ("AEs Enabled via ", 27.198, 163.727, 95.509, 8.802),
        ("Configuration Set", 27.198, 174.577, 96.214, 8.779), ("AE #1 ", 120.556, 156.973, 147.073, 8.779),
        ("Occurs", 116.579, 167.797, 145.135, 8.779), ("AEM Delay ", 27.555, 289.046, 93.568, 12.854),
        ("Interval", 38.347, 304.219, 79.353, 12.854), ("AEM ", 189.304, 283.103, 219.644, 12.854),
        ("Retry ", 187.892, 298.253, 221.689, 12.854), ("Delay", 186.846, 313.403, 218.781, 12.854),
        ("3", 180.885, 212.524, 185.37, 8.127), ("...", 235.378, 233.309, 245.629, 12.854),
        ("...", 235.914, 172.412, 246.165, 12.854), ("AEM ", 309.721, 284.364, 340.137, 12.854),
        ("Retry ", 308.327, 299.514, 342.086, 12.854), ("Delay", 307.281, 314.664, 339.19, 12.854),
        ("AE #2 ", 402.288, 110.267, 428.83, 8.802), ("Occurs", 402.288, 121.09, 430.76, 8.802),
        ("Management ", 413.862, 161.052, 468.527, 8.802), ("Controller ", 413.862, 171.876, 455.116, 8.802),
        ("Resyncs", 413.862, 182.708, 447.69, 8.802), ("Transmit ", 126.607, 96.193, 164.025, 8.802),
        ("AEM ", 142.024, 107.025, 163.935, 8.802), ("Attempt ", 130.584, 117.867, 163.794, 8.779),
        ("#1", 151.471, 128.699, 161.008, 8.779), ("Transmit ", 174.486, 95.788, 211.721, 8.802),
        ("AEM ", 189.903, 106.62, 211.753, 8.802), ("Attempt ", 178.463, 117.461, 211.673, 8.779),
        ("#2", 199.341, 128.294, 208.901, 8.779), ("Transmit ", 251.018, 115.445, 288.254, 8.802),
        ("AEM ", 266.418, 126.268, 288.329, 8.802), ("Attempt ", 254.978, 137.1, 288.29, 8.802),
        ("#8", 275.865, 147.924, 285.415, 8.802), ("2", 162.116, 212.524, 166.601, 8.127),
    )


def _event_words(chars: tuple[Char, ...], box: Box, retry: bool) -> bool:
    """시간축 위아래의 상태, 번호, 사건 설명과 오른쪽 끝 글자를 모두 대조한다."""

    if len(chars) != (287 if retry else 399):
        return False

    x, y = box[:2]
    labels = _event_attempts() if retry else _event_acknowledgement()
    tol = .001 + 1e-9
    offset = 0

    for text, left, top, right, size in labels:
        line = chars[offset:offset + len(text)]
        offset += len(text)

        if ("".join(t.text for t in line) != text or abs(line[0].bbox[0] - x - left) > tol
                or abs(line[-1].bbox[2] - x - right) > tol or any(
                    c.rotation != 0 or c.font.split("+")[-1] != "ArialMT" or len(c.text) != 1
                    or not 1.93 - 1e-9 <= r - a <= 10.86 + 1e-9 or abs(c.size - size) > tol
                    or abs(b - y - top) > tol or abs(d - b - size) > tol for c in line for a, b, r, d in (c.bbox,))
                or any(abs(b.bbox[0] - a.bbox[2]) > .8 + 1e-9 for a, b in zip(line, line[1:]))):
            return False

    return offset == len(chars)


def event_example(
    box: Box, title: str, chars: tuple[Char, ...], edges: tuple[Edge, ...], cells: tuple[Box | None, ...],
) -> tuple[Char, ...]:
    """AEM 예시의 상태 전환과 가로축, 사건 간격과 바깥 설명까지 원문을 확인한다."""
    match = re.fullmatch(r"Figure [1-9][0-9]{0,3}: AEM Example ([12]) ", title)

    if match is None:
        return ()

    retry = match[1] == "2"
    x, y, z, w = box
    width, height = (450.229, 332.331) if retry else (443.091, 395.307)
    tol = .001 + 1e-9

    if abs(z - x - width) > tol or abs(w - y - height) > tol:
        return ()

    ink = tuple(Edge((a - x, b - y, c - x, d - y), t.orientation)
                for t in edges for a, b, c, d in (t.bbox,)
                if x - 2 < c and a < z + 21 and y - 35 < d and b < w + 10)
    grid = tuple((a - x, b - y, c - x, d - y) for cell in cells if cell for a, b, c, d in (cell,))

    if (len(grid) != len(cells) or not _event_bar(ink, retry, grid) or not _event_lines(ink, retry)
            or not _event_braces(ink, retry) or not _event_marks(ink, retry) or not _event_arrows(ink, retry)):
        return ()

    group = tuple(sorted((t for t in chars for a, b, c, d in (t.bbox,)
                          if x - 2 < (a + c) / 2 < z + 21 and y - 35 < (b + d) / 2 < w + 10),
                         key=lambda t: (len(t.id), t.id)))

    return group if _event_words(group, box, retry) else ()


def _field_borders(split: bool) -> list[tuple[int, int, int, int]]:
    """같은 경계의 덧그리기까지 포함한 원래 칸 배치를 구성한다."""

    middle = (0, 16, 24, 32) if split else (0, 24, 32)
    rows = ((0, 16, 17, 21, 23, 24, 25, 32), middle, (0, 32))
    result = [(0, 2, 32, 2), (0, 8, 32, 8), (0, 2, 0, 8), (32, 2, 32, 8)]

    for number, columns in enumerate(rows, 1):
        y, w = 2 * number, 2 * (number + 1)

        for x, z in zip(columns, columns[1:]):
            result.extend([(x, y, z, y), (x, w, z, w), (x, y, x, w), (z, y, z, w)] * 2)

    return sorted(result)


def _message_strokes(box: Box, edges: tuple[Edge, ...], split: bool) -> bool:
    """32개의 비트 폭을 기준으로 윗눈금과 반복해서 그린 각 칸의 네 변을 대조한다."""

    x, y, z, w = box
    step = (z - x) / 32
    marks, borders = [], []
    horizontal, vertical = set(), set()

    for edge in edges:
        a, b, c, d = edge.bbox

        if c < x - 1.5 or a > z + 4 * step or d < y - .5 * step or b > w + 1.5:
            continue

        left, right = (a - x) / step, (c - x) / step
        top, end = (b - y) / step, (d - y) / step
        p, r = round(left), round(right)

        if abs(left - p) >= .1 or abs(right - r) >= .1:
            return False

        if edge.orientation == "v" and top < 1:
            level = .77 if p % 8 else 0

            if abs(right - left) >= .05 or p != r or abs(top - level) >= .06 or abs(end - 1.78) >= .08:
                return False

            marks.append(p)
            continue

        q, s = round(top), round(end)

        if (abs(top - q) >= .35 or abs(end - s) >= .35 or abs(end - top) >= .1 and abs(right - left) >= .1
                or edge.orientation == "v" and a != c or edge.orientation == "h" and b != d):
            return False

        if q == s:
            horizontal.add(edge.orientation)
        else:
            vertical.add(edge.orientation)

        borders.append((p, q, r, s))

    styles = (({"other"}, {"other"}), ({"other"}, {"h"}), ({"v"}, {"other"}))

    return (sorted(marks) == list(range(33)) and (vertical, horizontal) in styles
            and sorted(borders) == _field_borders(split))


def _message_labels(name: str) -> tuple[tuple[str, float, float], ...]:
    """각 제목의 필드·오른쪽 바이트 표기와 실제 PDF 문자 번호 순서를 대응한다."""

    common = (
        ("Message Integrity Check", 16, 6.85), ("Message Type", 28.5, 2.8),
        ("I", 24.5, 2.5), ("C", 24.5, 3.1), ("R", 22, 2.8),
        ("C", 23.5, 2.2), ("S", 23.5, 2.8), ("I", 23.5, 3.4),
        ("NVMe-MI", 19, 2.5), ("Msg Type", 19, 3.1),
        ("R", 16.5, 2.23), ("O", 16.5, 2.83), ("R", 16.5, 3.43), ("Reserved", 8, 2.83),
    )
    labels = tuple(part for i in range(3)
                   for part in ((f"Byte {4 * i}", 34, 2.9 + 2 * i), ("<", 32.55, 2.9 + 2 * i)))
    status = ("Status", 28, 4.85)
    tag = ("Tag (TAG)", 20, 4.85)

    if name == "Generic Error Response":
        return (*common, status, ("Reserved", 12, 4.85), *labels)

    if name == "Invalid Parameter Error Response":
        return (*common, status, ("Parameter Error Location (PEL)", 12, 4.85), *labels)

    if name == "More Processing Required Response":
        return (*common, status, ("More Processing Required Time (MPRT)", 8, 4.85), *labels, ("Reserved", 20, 4.85))

    if name == "Control Primitive Request Message Format":
        return (*common, ("Control Primitive Opcode", 28, 4.52), ("(CPO)", 28, 5.14),
                ("Control Primitive Specific Parameter (CPSP)", 8, 4.85), *labels, tag)

    if name == "Control Primitive Success Response Format":
        return (*common, status, ("Control Primitive Specific Response (CPSR)", 8, 4.85), tag, *labels)

    return ()


def _message_words(
    box: Box, group: tuple[Char, ...], labels: tuple[tuple[str, float, float], ...],
) -> bool:
    """들쭉날쭉한 한 글자 표기와 여러 줄로 나뉜 칸의 실제 중심도 따로 비교한다."""

    x, y, z, _ = box
    step = (z - x) / 32
    axis = "".join(f"76543210+{i}" for i in (3, 2, 1, 0))
    expected = axis + "".join(text for text, _, _ in labels)

    if (len(group) != len(expected) or any(c.rotation != 0 or c.text != text
                                            for c, text in zip(group, expected))):
        return False

    for i, ch in enumerate(group[:len(axis)]):
        a, b, c, d = ch.bbox
        byte, tick = divmod(i, 10)
        across = ((a + c) / 2 - x) / step
        down = ((b + d) / 2 - y) / step

        if not (.18 < (c - a) / step < .5 and .55 < (d - b) / step < .8):
            return False

        if tick < 8:
            if abs(across - (8 * byte + tick + .5)) >= .13 or abs(down - 1.29) >= .12:
                return False
        elif abs(down - .02) >= .1:
            return False
        elif tick == 9:
            p, q, r, s = group[i - 1].bbox

            if (not p < a or abs((a - r) / step) >= .065 or abs((c - p) / step - .67) >= .08
                    or abs(b - q) >= .06 * step or abs(d - s) >= .06 * step):
                return False

    index = len(axis)

    for text, across, down in labels:
        line = group[index:index + len(text)]
        index += len(text)
        a, b, _, d = line[0].bbox
        center = (a + line[-1].bbox[2]) / 2

        if (abs((center - x) / step - across) >= .23 or abs(((b + d) / 2 - y) / step - down) >= .26
                or not .55 * step < d - b < .8 * step
                or any(abs(q - b) >= .06 * step or abs(s - d) >= .06 * step or not 0 < r - p < step
                       for c in line for p, q, r, s in (c.bbox,))
                or any(first.bbox[0] >= second.bbox[0] or abs(first.bbox[2] - second.bbox[0]) >= .15 * step
                       for first, second in zip(line, line[1:]))):
            return False

    return True


def fixed_message(
    box: Box, title: str, chars: tuple[Char, ...], edges: tuple[Edge, ...],
) -> tuple[Char, ...]:
    """세 줄짜리 고정 메시지의 그림 밖 바이트 표기까지 인쇄된 글자를 돌려준다."""

    found = re.fullmatch(r"Figure [1-9][0-9]{0,3}: (.+?) ?", title)
    x, y, z, w = box
    step = (z - x) / 32

    if not found or not 12 < step < 14 or not 7.6 * step < w - y < 8.2 * step:
        return ()

    name = found[1]
    labels = _message_labels(name)
    split = name not in ("Generic Error Response", "Invalid Parameter Error Response")

    if not labels or not _message_strokes(box, edges, split):
        return ()

    group = tuple(sorted((ch for ch in chars for a, b, c, d in (ch.bbox,)
                          if x - 1.5 < (a + c) / 2 < z + 4 * step and y - .5 * step < (b + d) / 2 < w + 1.5),
                         key=lambda ch: (len(ch.id), ch.id)))

    return group if _message_words(box, group, labels) else ()
