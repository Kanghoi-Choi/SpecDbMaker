"""NVMe-MI 도해의 전원 표시·시간 구간 및 안쪽 이름의 위치를 확인한다."""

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
