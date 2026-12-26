"""NVMe Base의 도해와 인쇄 표식의 관계를 확인한다."""

from __future__ import annotations

import re

from spec_parser.types import Box, Char, Edge, Fragment


def _outlines(box: Box) -> tuple[Edge, ...]:
    """직사각형의 위·아래·왼쪽·오른쪽을 가로선 두 개와 세로선 두 개로 만든다."""
    x, y, z, w = box

    return (Edge((x, y, z, y), "h"), Edge((x, w, z, w), "h"),
            Edge((x, y, x, w), "v"), Edge((z, y, z, w), "v"))


def _same_ink(edges: tuple[Edge, ...], expected: tuple[Edge, ...]) -> bool:
    """중복 횟수를 포함해 필요한 모든 획과 실제 획을 방향 및 끝점별로 맞춘다."""

    if not expected or len(edges) != len(expected):
        return False

    remaining = list(expected)

    for edge in edges:
        for i, target in enumerate(remaining):
            if edge.orientation == target.orientation and all(
                abs(a - b) <= .01 + 1e-9 for a, b in zip(edge.bbox, target.bbox)
            ):
                remaining.pop(i)
                break
        else:
            return False

    return not remaining


def _queue_ink(box: Box, edges: tuple[Edge, ...], full: bool) -> bool:
    """두 겹의 큐 칸과 시작 주소·머리·꼬리의 세 화살표를 원문에서 확인한다."""
    x, y, z, w = box
    u, v = (z - x) / 73, (w - y) / 37
    expected = list(_outlines(box)) * 4
    levels = (4, 7, 10, 13, 16, 19, 24, 27, 30, 33)

    for start, stop in zip(levels, levels[1:]):
        for offset in (0, 1):
            area = (x + (28 + offset) * u, y + (start + offset) * v,
                    x + (50 + offset) * u, y + (stop + offset) * v)
            expected.extend(_outlines(area) * 4)

    for level, right in ((4, False), ((14 if full else 17) + 19 / 24, False), (12 if full else 17, True)):
        corner = x + (50 if right else 28) * u
        center = y + level * v
        sign = 1 if right else -1
        back = corner + sign * 1.125 * u
        tip = corner + sign * .9375 * u
        end = corner + sign * 7 * u
        left, last = sorted((corner, back))
        over, under = center - .5625 * v, center + .5625 * v
        expected.extend((Edge((min(tip, end), center, max(tip, end), center), "h"),
                         Edge((left, over, last, center), "other"), Edge((left, center, last, under), "other"),
                         Edge((back, over, back, under), "other")) * 2)

    return _same_ink(edges, tuple(expected))


def _queue_print(box: Box, chars: tuple[Char, ...], full: bool) -> bool:
    """원본과 그림자를 함께 인쇄한 두 벌의 큐 이름과 상태 글자를 각 칸의 위치와 대조한다."""
    x, y, z, w = box
    u, v = (z - x) / 73, (w - y) / 37
    words = []

    for i, level in enumerate((4, 7, 10, 13, 16, 20, 24, 27, 30)):
        if i == 2:
            words.extend((("Queue Base Address", 12, 3.083, 1.66),
                          ("Head (Consumer)", 17, 12.083 if full else 15.083, 1.66),
                          ("Tail (Producer)", 60, 9.083 if full else 14.083, 1.66)))

        status = "…" if i == 5 else "occupied" if full and i != 2 else "empty"

        for offset in (1, 0):
            words.append((status, 39 + offset, level + (.866 if i == 5 else .886) + offset, 2))

    size = sum(len(word) for word, *_ in words)

    if (len(chars) != size * 2 or any(len(c.text) != 1 or c.font != "Verdana" or c.rotation != 0 for c in chars)
            or any((a.text, a.bbox, a.size, a.matrix) != (b.text, b.bbox, b.size, b.matrix)
                   for a, b in zip(chars, chars[size:]))):
        return False

    start = 0
    eps = 1e-9

    for word, center, level, height in words:
        group = chars[start:start + len(word)]
        start += len(word)
        top = y + level * v

        if ("".join(c.text for c in group) != word
                or abs((group[0].bbox[0] + group[-1].bbox[2]) / 2 - x - center * u) > .15 + eps
                or any(abs(a.bbox[2] - b.bbox[0]) > .15 + eps for a, b in zip(group, group[1:]))
                or any(not x < a < c < z or abs(b - top) > .01 + eps
                       or abs(d - top - height * v) > .01 + eps or abs(t.size - height * v) > .01 + eps
                       for t in group for a, b, c, d in (t.bbox,))):
            return False

    return True


def queue_definition(
    box: Box, title: str, chars: tuple[Char, ...], edges: tuple[Edge, ...],
) -> tuple[Char, ...]:
    """큐 정의 도해의 표제와 맞는 상태·화살표·모든 인쇄 획과 문자를 대조한다."""
    match = re.fullmatch(r"Figure [1-9][0-9]*: (Empty|Full) Queue Definition", " ".join(title.split()))
    x, y, z, w = box

    if not match or not 340 < z - x < 350 or not 170 < w - y < 175:
        return ()

    group = tuple(sorted((c for c in chars for a, b, d, e in (c.bbox,)
                          if x <= (a + d) / 2 <= z and y <= (b + e) / 2 <= w), key=lambda c: (len(c.id), c.id)))
    ink = tuple(e for e in edges for a, b, c, d in (e.bbox,) if x <= a <= c <= z and y <= b <= d <= w)
    full = match[1] == "Full"

    if len(ink) != 328 or not _queue_print(box, group, full) or not _queue_ink(box, ink, full):
        return ()

    return group


def _arbitration_rows(box: Box, edges: tuple[Edge, ...]) -> bool:
    """네 제출 큐의 같은 높이와 중복 외곽, 오른쪽 여덟 칸의 두 겹 세로선을 대조한다."""
    x, y, z, w = box
    step = (w - y) / 11
    width = 85.106
    expected = []

    for i in range(4):
        start = y + 3 * i * step
        end = start + 2 * step
        frame = _outlines((x, start, x + width, end))
        expected.extend((*frame, frame[0], frame[1], frame[3]))

        for j in range(1, 9):
            a = x + width * (22 - j) / 22
            expected.extend((Edge((a, start, a, end), "v"), Edge((a, start + step * 7 / 16, a, end), "v")))

    other = sum(e.orientation == "other" for e in edges)

    if other == 92:
        expected = [Edge(e.bbox, "other") for e in expected]
    elif other == 76:
        expected = [Edge(e.bbox, "other") if e.orientation == "v" else e for e in expected]

    return _same_ink(edges, tuple(expected))


def _arbitration_arrows(box: Box, edges: tuple[Edge, ...]) -> bool:
    """네 큐 끝의 화살촉, 순환 표시와 중재자 타원의 두 인쇄본을 확인한다."""
    x, y, z, w = box
    paths = ((85.105, 10.559, 158.794, 38.056), (85.105, 38.716, 153.490, 50.554),
             (85.105, 66.394, 153.315, 75.672), (85.106, 79.059, 158.151, 107.350))
    expected = []

    if len(edges) == 41:
        # 면으로 인쇄한 화살대는 중심선 양쪽의 긴 변과 두 끝면까지 있어야 한다.
        offsets = ((.499, 1.318), (.244, 1.387), (-.193, 1.394), (-.515, 1.312))

        for (a, b, c, d), (u, v) in zip(paths, offsets):
            for k in (-1, 1):
                expected.append(Edge((x + a + k * u, y + b - k * v, x + c + k * u, y + d - k * v), "other"))

            for p, q in ((a, b), (c, d)) if u > 0 else ((a, d), (c, b)):
                expected.append(Edge((x + p - abs(u), y + q - v, x + p + abs(u), y + q + v), "other"))
    else:
        expected = [Edge((x + a, y + b, x + c, y + d), "v") for a, b, c, d in paths]

    for a, b in ((169.768, 196.807), (196.807, 223.846)):
        for c, d in ((33.437, 58.954), (58.954, 84.472)):
            expected.extend((Edge((x + a, y + c, x + b, y + d), "other"),) * 2)

    expected.extend((Edge((x + 122.340, y + 54.907, x + 132.130, y + 97.570), "other"),
                     Edge((x + 122.340, y + 10.560, x + 139.361, y + 54.907), "other")))
    arrows = (((174.860, 44.051), (159.530, 31.713), (155.138, 43.310)),
              ((170.397, 53.481), (153.025, 44.185), (150.880, 56.390)),
              ((170.319, 64.082), (150.922, 60.467), (152.617, 72.742)),
              ((174.140, 72.865), (154.429, 73.851), (158.966, 85.392)),
              ((143.616, 105.590), (134.024, 92.696), (128.148, 100.986)))

    for vertices in arrows:
        for (a, b), (c, d) in zip(vertices, vertices[1:] + vertices[:1]):
            expected.append(Edge((x + min(a, c), y + min(b, d), x + max(a, c), y + max(b, d)), "other"))

    return _same_ink(edges, tuple(expected))


def _arbitration_labels(box: Box, chars: tuple[Char, ...]) -> bool:
    """관리 큐 하나와 큐 세 개, 타원의 두 글자가 제 위치에 인쇄되었는지 확인한다."""
    x, y, z, w = box
    eps = 1e-9

    if len(chars) != 11:
        return False

    font = chars[0].font
    outlined = re.fullmatch(r"[A-Z]{6}\+(?:ARIAL NARROW|ArialNarrow)", font)

    if (not (outlined or font == "ArialNarrow") or "".join(c.text for c in chars) != "ASQSQSQSQRR"
            or any(len(c.text) != 1 or c.rotation != 0 or c.font != font
                   or abs(c.size - 14.0783) > .01 + eps for c in chars)):
        return False

    labels = (chars[:3], chars[3:5], chars[5:7], chars[7:9], chars[9:])

    for i, label in enumerate(labels):
        if i < 4:
            start = x - (33.560 if i == 0 else 24.362)
            end = x - (8.993 if i == 0 else 7.554)
            top = y + (3.660 if outlined else 5.027) + i * (w - y) * 3 / 11
        else:
            start, end, top = x + 188.413, x + 205.207, y + (52.054 if outlined else 53.422)

        if (abs(label[0].bbox[0] - start) > .01 + eps or abs(label[-1].bbox[2] - end) > .01 + eps
                or any(abs(a.bbox[2] - b.bbox[0]) > .01 + eps for a, b in zip(label, label[1:]))
                or any(abs(b - top) > .01 + eps or abs(d - top - t.size) > .01 + eps or a >= c
                       for t in label for a, b, c, d in (t.bbox,))):
            return False

    return True


def round_robin(
    box: Box, title: str, chars: tuple[Char, ...], edges: tuple[Edge, ...],
) -> tuple[Char, ...]:
    """라운드 로빈 중재 그림에서 네 큐와 회전 표시, 외곽 왼쪽의 이름을 확인한다."""
    x, y, z, w = box

    if (not re.fullmatch(r"Figure [1-9][0-9]*: Round Robin Arbitration", " ".join(title.split()))
            or abs(z - x - 223.846) > .01 + 1e-9 or abs(w - y - 116.148) > .01 + 1e-9):
        return ()

    group = tuple(sorted((c for c in chars for a, b, d, e in (c.bbox,)
                          if x - 36 <= (a + d) / 2 <= z and y <= (b + e) / 2 <= w), key=lambda c: (len(c.id), c.id)))

    if not _arbitration_labels(box, group):
        return ()

    ink = [e for e in edges for a, b, c, d in (e.bbox,) if x - 36 <= a <= c <= z and y <= b <= d <= w]
    other = sum(e.orientation == "other" for e in ink)

    if len(ink) == 133 and "+" in group[0].font and other in (117, 133):
        rows = tuple(e for e in ink for a, b, c, d in (e.bbox,) if min(c - a, d - b) <= .01 + 1e-9)
        arrows = tuple(e for e in ink for a, b, c, d in (e.bbox,) if min(c - a, d - b) > .01 + 1e-9)
    elif len(ink) == 121 and "+" not in group[0].font and other == 25:
        rows = tuple(e for e in ink if e.bbox[2] < x + 86)
        arrows = tuple(e for e in ink if e.bbox[2] >= x + 86)
    else:
        return ()

    return group if _arbitration_rows(box, rows) and _arbitration_arrows(box, arrows) else ()


def _sgl_frames(edges: tuple[Edge, ...]) -> tuple[Box, ...]:
    """읽기 예시의 메모리와 논리 블록, 세 구간의 이중 외곽을 실제 획으로 재구성한다."""

    if len(edges) != 280:
        return ()

    frames = []
    side = "other" if all(e.orientation != "v" for e in edges) else "v"

    for start in range(0, len(edges), 8):
        group = edges[start:start + 8]
        x = min(e.bbox[0] for e in group)
        y = min(e.bbox[1] for e in group)
        z = max(e.bbox[2] for e in group)
        w = max(e.bbox[3] for e in group)
        bounds = (x, y, z, w)

        if not 25 < z - x < 443 or not 15 < w - y < 127:
            return ()

        outline = _outlines(bounds)
        expected = (*outline[:2], Edge(outline[2].bbox, side), Edge(outline[3].bbox, side))

        if not _same_ink(group, expected * 2):
            return ()

        frames.append(bounds)

    return tuple(frames)


def _sgl_fields(frames: tuple[Box, ...], chars: tuple[Char, ...]) -> bool:
    """논리 블록과 메모리, 세 구간 안의 주소와 길이 및 빈 칸을 원래 인쇄 위치에 맞춘다."""

    if len(frames) != 35:
        return False

    positions = (0, 4, 17, 30)
    labels = ("Host DRAM", "Destination SGL Segment 0", "Destination SGL Segment 1", "Destination SGL Segment 2")
    content = ("Data Block A", "Data Block B", "Data Block C",
               "Address = DataSection[16]", "0", "", "Length = 3KiB", "Address = Segment 1", "2", "", "Length = 48",
               "3KiB", "4KiB", "4KiB", "2KiB",
               "Address = DataSection[4112]", "0", "", "Length = 4KiB", "", "1", "", "Length = 2KiB",
               "Address = Segment 2", "3", "", "Length = 16", "Address = C", "0", "", "Length = 4KiB")
    words = []

    for x, y, z, w in frames:
        words.append("".join(t.text for t in chars for a, b, c, d in (t.bbox,)
                             if x < (a + c) / 2 < z and y < (b + d) / 2 < w))

    if tuple(word for i, word in enumerate(words) if i not in positions) != content:
        return False

    for i, label, end in zip(positions, labels, (4, 13, 30, 35)):
        x, y, z, w = frames[i]

        if (words[i] != label + "".join(words[i + 1:end])
                or any(not x < a < c < z or not y < b < d < w for a, b, c, d in frames[i + 1:end])):
            return False

    tol = .01 + 1e-9

    for i in (5, 9, 18, 22, 26, 31):
        address, code, empty, length = frames[i:i + 4]

        if (abs(address[0] - code[0]) > tol or abs(address[2] - length[2]) > tol
                or abs(code[2] - empty[0]) > tol or not .38 < length[0] - empty[2] < .41
                or any(abs(a[1] - address[3]) > tol or abs(a[3] - code[3]) > tol for a in (code, empty, length))
                or i in (9, 22, 26) and abs(frames[i - 1][3] - address[1]) > tol):
            return False

    return (frames[1][2] < frames[3][0] < frames[3][2] < frames[2][0]
            and all(frames[i][3] < frames[j][1] for i, j in zip(positions, positions[1:]))
            and all(abs(frames[i][2] - frames[j][0]) <= .01 + 1e-9 for i, j in ((13, 14), (14, 16), (16, 15))))


def _sgl_labels(frames: tuple[Box, ...], chars: tuple[Char, ...]) -> bool:
    """도해 외곽의 설명을 원래 순서대로 나누고 대응하는 논리 블록과 연결 구간을 확인한다."""

    if len(frames) != 35 or len(chars) != 743:
        return False

    x, y, z, w = frames[13]
    outside = [t for t in chars for a, b, c, d in (t.bbox,)
               if not any(u <= (a + c) / 2 <= r and v <= (b + d) / 2 <= s
                          for i in (0, 4, 13, 14, 15, 16, 17, 30) for u, v, r, s in (frames[i],))]
    texts = ("SGL Data Block descriptor specifies to transfer 4KiB",
             "Segment descriptor points to the next memory location of the SGL",
             "Data Block descriptor specifies to transfer 4KiB",
             "Bit Bucket descriptor specifies to not transfer the next 2KiB of logical block data",
             "Last Segment descriptor points to the last memory location of the SGL",
             "Data Block descriptor specifies to transfer 4KiB",
             "Bit Bucket data not transfered", "NVMe Logical Blocks", "LBA x", "LBA x+26")

    if (chars[-len(outside):] != tuple(outside) or "".join(c.text for c in outside) != "".join(texts)
            or any(abs(t.size - 10.532) > .001 + 1e-9 for t in outside)):
        return False

    ranges = ((-8, 121, 148.800, 171.971), (-3, 123, 196.679, 232.488), (-6, 113, 266.191, 289.362),
              (-29, 119, 303.317, 339.126), (-5, 119, 354.661, 390.470), (-4, 115, 418.243, 441.414),
              (288, 363, -41.873, -18.702), (137, 238, -15.806, -5.274),
              (-17, 13, -13.826, -3.294), (391, 438, -13.826, -3.294))
    tol = .03 + 1e-9
    level = min(t.bbox[1] for t in outside[:len(texts[0])]) - y
    origin = y if abs(level - ranges[0][2]) <= tol else y - 1.205
    start = 0

    for text, (left, right, top, bottom) in zip(texts, ranges):
        group = outside[start:start + len(text)]
        start += len(text)

        if (not group or abs(min(t.bbox[1] for t in group) - origin - top) > tol
                or abs(max(t.bbox[3] for t in group) - origin - bottom) > tol
                or any(not x + left < a < c < x + right or b >= d for t in group for a, b, c, d in (t.bbox,))):
            return False

    return True


def _sgl_links(box: Box, edges: tuple[Edge, ...]) -> bool:
    """논리 블록 첫 칸을 기준으로 직선 아홉 개와 여섯 경로의 꺾임·교차를 대조한다."""

    if len(edges) != 84:
        return False

    x, y, _, _ = box
    strokes = ((47.394, 15.792, 47.394, 57.512), (203.818, 15.791, 347.560, 62.129),
               (121.997, 156.216, 167.893, 180.525), (122.435, 214.800, 167.118, 215.181),
               (118.486, 277.594, 167.537, 295.854), (118.486, 323.849, 167.156, 329.064),
               (118.486, 359.035, 167.317, 371.243), (118.486, 428.511, 151.320, 428.511),
               (257.481, -31.607, 284.367, -4.721))
    paths = ((12, ((157.982, 15.791), (263.139, 41.555), (266.323, 39.624),
                   (268.254, 42.808), (348.989, 62.588))),
             (22, ((315.964, 167.847), (339.661, 167.847), (339.661, 116.503),
                   (-11.849, 116.503), (-11.849, 72.071), (-6.662, 72.071))),
             (30, ((315.964, 199.443), (339.661, 199.443), (339.661, 238.938),
                   (252.771, 238.938), (252.771, 244.125))),
             (37, ((315.964, 278.433), (347.560, 278.433), (347.560, 107.946),
                   (294.241, 107.946), (294.241, 72.071), (299.428, 72.071))),
             (45, ((315.964, 341.625), (339.661, 341.625), (339.661, 389.019),
                   (252.771, 389.019), (252.771, 392.231))),
             (52, ((315.964, 428.514), (362.700, 428.514), (362.700, 100.704), (296.874, 100.704),
                   (294.241, 98.071), (291.608, 100.704), (134.284, 100.704), (134.284, 72.070), (143.421, 72.070))))
    side = "v" if edges[23].orientation == "v" else "other"
    expected = [(i, "h" if i == 7 else "v", stroke) for i, stroke in enumerate(strokes)]

    for start, points in paths:
        for i, ((a, b), (c, d)) in enumerate(zip(points, points[1:]), start):
            direction = "h" if b == d else side if a == c else "other"
            expected.append((i, direction, (min(a, c), min(b, d), max(a, c), max(b, d))))

    return all(edges[i].orientation == direction
               and all(abs(t - origin - u) <= .03 + 1e-9 for t, origin, u in zip(edges[i].bbox, (x, y, x, y), area))
               for i, direction, area in expected)


def _sgl_arrows(frames: tuple[Box, ...], edges: tuple[Edge, ...]) -> bool:
    """논리 블록과 데이터 구간을 잇는 화살촉 열다섯 개의 위치와 각 세 변의 연결을 확인한다."""

    if len(edges) != 84 or len(frames) != 35:
        return False

    x, y, _, _ = frames[13]
    starts = (9, 16, 19, 27, 34, 42, 49, 60, 63, 66, 69, 72, 75, 78, 81)
    targets = ((47.39, 64.17), (355.46, 64.17), (197.48, 64.17), (0, 72.07), (252.77, 250.79),
               (306.09, 72.07), (252.77, 398.89), (150.08, 72.07), (173.78, 183.64), (173.78, 215.24),
               (173.78, 298.18), (173.78, 329.77), (173.78, 357.42), (157.98, 428.51), (252.77, -.01))
    tol = .03 + 1e-9

    if not _sgl_links(frames[13], edges):
        return False

    side = "v" if edges[23].orientation == "v" else "other"

    for start, (u, v) in zip(starts, targets):
        tips = edges[start:start + 3]

        for edge in tips:
            a, b, c, d = edge.bbox
            direction = "h" if d - b < tol else side if c - a < tol else "other"

            if edge.orientation != direction:
                return False

        for axis, point in enumerate((u + x, v + y)):
            pairs = [q.bbox[axis::2] for q in tips]
            ends = sorted(value for pair in pairs for value in pair)

            if (any(abs(a - b) > tol for a, b in zip(ends[::2], ends[1::2]))
                    or not 4 < ends[-1] - ends[0] < 8 or min(abs(a - point) for a in ends) > tol):
                return False

            # 수평·수직 변 스스로의 양 끝을 같은 꼭짓점의 근거로 쓰지 않는다.
            for i, (a, b) in enumerate(pairs):
                first, second = pairs[(i + 1) % 3], pairs[(i + 2) % 3]

                if not any(abs(a - p) <= tol and abs(b - q) <= tol
                           for left, right in ((first, second), (second, first)) for p in left for q in right):
                    return False

    return True


def sgl_read(
    box: Box, title: str, chars: tuple[Char, ...], edges: tuple[Edge, ...],
) -> tuple[Char, ...]:
    """SGL 읽기 도해의 위쪽 화살표와 논리 블록, 저장 구간, 좌우 설명을 하나로 확인한다."""
    x, y, z, w = box
    tol = .03 + 1e-9

    if (not re.fullmatch(r"Figure [1-9][0-9]{0,3}: SGL Read Example ", title)
            or abs(z - x - 442.35) > tol or abs(w - y - 493.695) > tol):
        return ()

    ink = tuple(e for e in edges for a, b, c, d in (e.bbox,) if x <= a <= c <= z and y <= b <= d <= w)
    group = tuple(sorted((t for t in chars for a, b, c, d in (t.bbox,)
                          if x - 6 <= (a + c) / 2 <= z + 20 and y - 12 <= (b + d) / 2 <= w),
                         key=lambda t: (len(t.id), t.id)))

    if (len(ink) != 364 or len(group) != 743 or any(
        t.rotation != 0 or t.font != "ArialMT" or len(t.text) != 1 or not a < c or abs(d - b - t.size) > .001 + 1e-9
        or min(abs(t.size - 10.532), abs(t.size - 8.777)) > .001 + 1e-9
        for t in group for a, b, c, d in (t.bbox,)
    )):
        return ()

    frames = _sgl_frames(ink[9:289])

    if (not frames or abs(frames[0][0] - x) > tol or abs(frames[0][2] - z) > tol
            or abs(frames[-5][3] - w) > tol or abs(frames[13][1] - y - 31.607) > tol
            or not _sgl_fields(frames, group) or not _sgl_labels(frames, group)
            or not _sgl_arrows(frames, ink[:9] + ink[289:])):
        return ()

    return group


def _admin_links(box: Box, edges: tuple[Edge, ...]) -> bool:
    """관리 컨트롤러 하나와 포트의 두 화살촉, 세 겹 구조의 둥근 모서리를 대조한다."""

    if len(edges) != 43:
        return False

    x, y, z, w = box
    u, v = (z - x) / 22.875, (w - y) / 22.5

    eps = 1e-9

    if not 4.5 + eps < u < 4.7 - eps or not 4.4 + eps < v < 4.7 - eps or edges[0].orientation != "v":
        return False

    first = ((edges[0].bbox[0] - x) / u, (edges[0].bbox[1] - y) / v,
             (edges[0].bbox[2] - x) / u, (edges[0].bbox[3] - y) / v)
    tol = .02 + eps

    if any(abs(a - b) > tol for a, b in zip(first, (11.5, 1.4, 11.5, 4.6))):
        return False

    aligned = edges[1].orientation == "h"
    expected = []

    for a, b, c, d, copies in ((1.5, 6, 21.5, 8, 2), (0, 3.5, 22.875, 22.5, 1), (1.5, 8, 21.5, 18, 2)):
        points = ((a + 1, b), (c - 1, b), (c, b + 1), (c, d - 1),
                  (c - 1, d), (a + 1, d), (a, d - 1), (a, b + 1))
        expected.extend([(p, q) for p, q in zip(points, points[1:] + points[:1]) if p != q] * copies)

    for peak, base in ((0, 1.6), (6, 4.4)):
        points = ((11.5, peak), (10.7, base), (12.3, base))
        expected.extend(zip(points, points[1:] + points[:1]))

    for edge in edges[1:]:
        for i, ((a, b), (c, d)) in enumerate(expected):
            target = (min(a, c), min(b, d), max(a, c), max(b, d))
            direction = "h" if aligned and b == d else "v" if aligned and a == c else "other"

            if edge.orientation == direction and all(
                abs((s - start) / step - t) <= tol
                for s, start, step, t in zip(edge.bbox, (x, y, x, y), (u, v, u, v), target)
            ):
                expected.pop(i)
                break
        else:
            return False

    return not expected


def _admin_names(box: Box, chars: tuple[Char, ...], aligned: bool) -> bool:
    """외곽 위의 Port와 안쪽 제목 두 줄, 아래쪽 서브시스템 이름을 원래 위치로 확인한다."""

    if len(chars) != 42 or "".join(c.text for c in chars) != "PortNVM SubsystemAdministrative controller":
        return False

    x, y, z, w = box
    u, v = (z - x) / 22.875, (w - y) / 22.5

    if u <= 0 or v <= 0:
        return False

    plain = "ArialNarrow" if aligned else r"[A-Z]{6}\+ArialNarrow"
    bold = "ArialNarrow-Bold" if aligned else r"[A-Z]{6}\+ARIAL NARROW,Bold"
    labels = ((chars[:4], plain, 10.16, 12.83, -2.675 if aligned else -2.894, 1.74),
              (chars[4:17], plain, 1.48, 12.29, 19.831 if aligned else 19.717, 1.74),
              (chars[17:32], bold, 5.79, 17.62, 11.011 if aligned else 10.839, 2.006),
              (chars[32:], bold, 7.71, 15.28, 13.412 if aligned else 13.245, 2.006))
    eps = 1e-9

    for part, font, left, right, top, size in labels:
        if (not re.fullmatch(font, part[0].font) or abs((part[0].bbox[0] - x) / u - left) > .04 + eps
                or abs((part[-1].bbox[2] - x) / u - right) > .04 + eps
                or any(abs(a.bbox[2] - b.bbox[0]) > .55 + eps for a, b in zip(part, part[1:]))
                or any(t.font != part[0].font or t.rotation != 0 or len(t.text) != 1 or a >= c
                       or abs((b - y) / v - top) > .01 + eps or abs(t.size / v - size) > .01 + eps
                       or abs(d - b - t.size) > .001 + eps for t in part for a, b, c, d in (t.bbox,))):
            return False

    return chars[0].font == chars[4].font and chars[17].font == chars[32].font


def admin_controller(
    box: Box, title: str, chars: tuple[Char, ...], edges: tuple[Edge, ...],
) -> tuple[Char, ...]:
    """관리 컨트롤러 한 개의 도해에서 포트 이름을 포함한 원문 범위를 확인한다."""

    if not re.fullmatch(r"Figure [1-9][0-9]{0,3}: NVM Subsystem with One Administrative Controller ", title):
        return ()

    x, y, z, w = box
    ink = tuple(e for e in edges for a, b, c, d in (e.bbox,) if x <= a <= c <= z and y - 14 <= b <= d <= w)

    if not _admin_links(box, ink):
        return ()

    group = tuple(sorted((t for t in chars for a, b, c, d in (t.bbox,)
                          if x <= (a + c) / 2 <= z and y - 14 <= (b + d) / 2 <= w), key=lambda t: (len(t.id), t.id)))

    return group if _admin_names(box, group, ink[1].orientation == "h") else ()


def _storage_boxes(box: Box, edges: tuple[Edge, ...]) -> tuple[Box, ...]:
    """저장 계층의 겹선과 네 회수 그룹 위에 걸쳐 있는 이름공간을 모두 확인한다."""
    x, y, z, w = box
    tol = .01 + 1e-9

    if abs(z - x - 395.906) > tol or abs(w - y - 249.710) > tol:
        return ()

    frames = [box, (x + 24.481, y + 24.202, x + 377.477, y + 222.651),
              (x + 49.136, y + 54.277, x + 365.197, y + 204.612)]
    frames.extend((x + a, y + 63.507, x + a + 56.416, y + 186.573) for a in (63.097, 140.439, 217.783, 295.127))
    frames.append((x + 78.138, y + 98.491, x + 323.820, y + 135.397))
    expected = tuple(Edge(edge.bbox, "other") for rect in frames for edge in _outlines(rect)) * 2

    return tuple(frames) if _same_ink(edges, expected) else ()


def _printed_label(part: Fragment, chars: tuple[Char, ...]) -> bool:
    """정렬 때문에 표의 한 칸으로 보인 원문 조각을 그림의 해당 글자들과 대조한다."""

    if (not chars or part.page < 1 or not chars[0].id.startswith(f"p{part.page}:c")
            or part.rotation != 0 or part.role != "content" or part.char_ids != tuple(c.id for c in chars)
            or part.raw_text != "".join(c.text for c in chars)):
        return False

    return part.bbox == (min(c.bbox[0] for c in chars), min(c.bbox[1] for c in chars),
                         max(c.bbox[2] for c in chars), max(c.bbox[3] for c in chars))


def _storage_names(frames: tuple[Box, ...], chars: tuple[Char, ...], labels: tuple[Fragment, ...]) -> bool:
    """바깥 계층과 안쪽 네 그룹의 이름 및 가로로 걸친 이름공간을 원문 순서로 확인한다."""

    if (len(frames) != 8 or len(chars) != 105 or len(labels) != 8
            or not re.fullmatch(r"[A-Z]{6}\+Calibri", chars[0].font)):
        return False

    names = [(0, "NVM Subsystem", 4.242), (1, "Domain 0", 4.173), (2, "Endurance Group 1", 4.223)]

    for i in range(4):
        names.extend(((3 + i, "Reclaim", 15.121), (3 + i, f"Group {i}", 4.273)))

    names.append((7, "Namespace 1", 13.473))
    start = 0
    eps = 1e-9

    for index, text, gap in names:
        group = chars[start:start + len(text)]
        start += len(text)
        x, y, z, w = frames[index]
        size = 12.076 if index == 0 else 9.045

        if ("".join(c.text for c in group) != text
                or abs(group[0].bbox[0] + group[-1].bbox[2] - x - z) > .6 + eps
                or any(abs(a.bbox[2] - b.bbox[0]) > .75 + eps for a, b in zip(group, group[1:]))
                or any(t.font != chars[0].font or t.rotation != 0 or len(t.text) != 1 or not x < a < c < z
                       or not y < b < d < w or abs(w - d - gap) > .01 + eps or abs(t.size - size) > .001 + eps
                       or abs(d - b - t.size) > .001 + eps for t in group for a, b, c, d in (t.bbox,))):
            return False

        if 3 <= index <= 6:
            part = labels[(0 if text == "Reclaim" else 4) + index - 3]

            if not _printed_label(part, group):
                return False

    return True


def storage_hierarchy(
    box: Box, title: str, chars: tuple[Char, ...], edges: tuple[Edge, ...], labels: tuple[Fragment, ...],
) -> tuple[Char, ...]:
    """여러 회수 그룹을 갖는 저장 계층 그림에서 표로 정렬된 이름까지 원문을 확인한다."""

    if not re.fullmatch(r"Figure [1-9][0-9]{0,3}: Simple NVM Storage Hierarchy with Multiple Reclaim Groups ", title):
        return ()

    x, y, z, w = box
    ink = tuple(e for e in edges for a, b, c, d in (e.bbox,) if x <= a <= c <= z and y <= b <= d <= w)
    frames = _storage_boxes(box, ink)

    if not frames:
        return ()

    group = tuple(sorted((t for t in chars for a, b, c, d in (t.bbox,)
                          if x <= (a + c) / 2 <= z and y <= (b + d) / 2 <= w), key=lambda t: (len(t.id), t.id)))

    return group if _storage_names(frames, group, labels) else ()


def _utf_scale(box: Box, edges: tuple[Edge, ...]) -> tuple[float, ...]:
    """UTF-8 처리 그림의 이중 외곽으로 내부 인쇄의 원점과 두 축 배율을 정한다."""

    if len(edges) != 258:
        return ()

    x, y, z, w = box
    shift = edges[8].bbox[0] - x
    eps = 1e-9

    if (min(abs(shift - .03), abs(shift - .06)) > eps
            or not 372.6 + eps < z - x < 374.1 - eps or not 244.7 + eps < w - y < 245.5 - eps):
        return ()

    first = (x, y, z - shift, w - shift)
    second = (x + shift, y + shift, z, w)

    if not _same_ink(edges[4:12], _outlines(first) + _outlines(second)):
        return ()

    u, v = (z - x - shift) / 372.7, (w - y - shift) / 244.8

    return x + shift - .06 * u, y + shift - .06 * v, u, v


def _utf_mark(edges: tuple[Edge, ...]) -> bool:
    """두 방향 화살표 사이에 선으로 인쇄한 표기의 윤곽 다섯 개가 각각 닫히는지 확인한다."""

    if len(edges) != 174:
        return False

    contours = ((49, (164.080, 216.087, 169.854, 223.816)), (31, (170.829, 216.073, 177.267, 223.835)),
                (51, (178.413, 216.123, 186.721, 223.859)), (36, (188.512, 218.073, 193.390, 223.947)),
                (7, (189.517, 218.839, 192.414, 220.493)))
    start = 0

    for count, target in contours:
        group = [e.bbox for e in edges[start:start + count]]
        start += count
        bounds = (min(c[0] for c in group), min(c[1] for c in group),
                  max(c[2] for c in group), max(c[3] for c in group))

        if any(abs(x - y) > .01 + 1e-9 for x, y in zip(bounds, target)):
            return False

        for a, b in zip(group, group[1:] + group[:1]):
            if a == b or not all(
                any(abs(p - q) <= .001 + 1e-9 for p in a[i::2] for q in b[i::2]) for i in (0, 1)
            ):
                return False

    return True


def _utf_links(edges: tuple[Edge, ...]) -> bool:
    """정규화한 화살표 네 개, 가름선과 번호를 둘러싼 네 원의 사분면별 겹선을 대조한다."""

    if len(edges) != 52:
        return False

    straight = edges[3].orientation == "h"
    strokes = ((66.379, 219.933, 287.998, 220.381), (305.459, 62.161, 305.459, 202.752),
               (48.473, 62.486, 48.473, 203.074), (1.991, 135.143, 357.299, 135.143),
               (49.217, 219.898, 68.811, 229.821), (49.217, 210.055, 68.850, 219.898),
               (68.811, 210.055, 68.850, 229.821), (285.574, 210.493, 305.167, 220.415),
               (285.534, 220.415, 305.167, 230.258), (285.534, 210.493, 285.574, 230.258),
               (160.328, 227.420, 194.024, 227.489), (194.024, 212.892, 194.054, 227.489),
               (160.358, 212.824, 194.054, 212.892), (160.328, 212.824, 160.358, 227.420),
               (305.459, 200.282, 315.266, 220.048), (295.652, 200.282, 305.459, 220.048),
               (295.652, 200.282, 315.266, 200.282), (48.473, 200.603, 58.280, 220.369),
               (38.667, 200.603, 48.473, 220.369), (38.667, 200.603, 58.280, 200.603))
    expected = []

    for i, stroke in enumerate(strokes):
        direction = "h" if straight and i in (3, 16, 19) else "v" if i < 4 else "other"
        expected.append(Edge(stroke, direction))

    for x, y in ((19.718, 172.017), (19.718, 95.561), (338.712, 96.432), (338.712, 172.885)):
        half = 17.733 if x > 300 else 17.728
        sides = ((x - half, x), (x, x + 35.455 - half))
        expected.extend([Edge((a, b, c, d), "other") for a, c in sides
                         for b, d in ((y - 17.866, y), (y, y + 17.866))] * 2)

    return _same_ink(edges, tuple(expected))


def _utf_shapes(box: Box, edges: tuple[Edge, ...]) -> tuple[float, ...]:
    """글자와 화살표를 둘러싼 여섯 상자를 두 종류의 그리기 순서에 맞춰 확인한다."""
    units = _utf_scale(box, edges)

    if not units:
        return ()

    x, y, u, v = units
    straight = edges[3].orientation == "h"
    ordered = edges[:12] + edges[36:] + edges[12:36] if straight else edges
    ink = tuple(Edge(((a - x) / u, (b - y) / v, (c - x) / u, (d - y) / v), e.orientation)
                for e in ordered for a, b, c, d in (e.bbox,))

    if not _utf_links(ink[:4] + ink[12:22] + ink[196:234]):
        return ()

    sides = "v" if straight or ink[235].orientation == "v" else "other"
    tops = "h" if straight else "other"
    areas = ((17.832, 3.743, 83.462, 30.880), (239.618, 2.010, 370.878, 29.147),
             (61.478, 62.710, 144.566, 126.173), (201.145, 62.993, 296.195, 126.457),
             (207.180, 140.602, 295.064, 203.566), (60.616, 139.950, 142.303, 202.915))
    expected = tuple(Edge(e.bbox, sides if e.orientation == "v" else tops) for r in areas for e in _outlines(r))

    if not _same_ink(ink[234:], expected):
        return ()

    horizontal = {34, 91, 111, 122, 141} if straight else set()

    for i, mark in enumerate(ink[22:196], 22):
        if mark.orientation != (sides if i in (60, 188) else "h" if i in horizontal else "other"):
            return ()

    return units if _utf_mark(ink[22:196]) else ()


def _utf_names(units: tuple[float, ...], chars: tuple[Char, ...], labels: tuple[Fragment, ...]) -> bool:
    """양쪽의 입력·처리 안내, 네 번호와 두 행씩 정렬된 표 근거를 원래 위치에 맞춘다."""

    if (len(units) != 4 or len(chars) != 180 or len(labels) != 8
            or not re.fullmatch(r"[A-Z]{6}\+Calibri", chars[0].font)):
        return False

    x, y, u, v = units

    if u <= 0 or v <= 0:
        return False

    names = (("2", 15.851, 165.615, 23.144), ("1", 15.851, 88.956, 23.131),
             ("3", 335.453, 89.798, 342.745), ("4", 335.453, 166.522, 342.732),
             ("Host", 33.403, 8.816, 67.426), ("NVM subsystem", 245.632, 7.072, 365.112),
             ("UTF-8 Entry", 34.887, 44.908, 83.143), ("UTF-8 Entry", 280.203, 44.908, 328.464),
             ("Text ", 65.313, 62.176, 93.447), ("processed ", 65.313, 79.256, 126.643),
             ("upon entry ", 65.313, 96.336, 131.893), ("to Host", 65.313, 113.416, 107.082),
             ("Text processed ", 205.249, 62.499, 294.470), ("upon entry to ", 205.249, 79.579, 286.947),
             ("NVM ", 205.249, 96.640, 237.899), ("subsystem", 205.249, 113.720, 266.493),
             ("No text ", 211.284, 148.612, 256.850), ("processing ", 211.284, 165.691, 275.750),
             ("upon receipt", 211.284, 182.771, 284.883), ("No text ", 64.433, 147.953, 110.042),
             ("processing ", 64.433, 165.033, 128.985), ("upon receipt", 64.433, 182.113, 138.104))
    offset = 0
    eps = 1e-9

    for i, (text, left, top, right) in enumerate(names):
        group = chars[offset:offset + len(text)]
        offset += len(text)
        size = 18.296 if i in (4, 5) else 9.908 if i in (6, 7) else 14.470 if i in (1, 3, 12, 13) else 14.495

        if ("".join(c.text for c in group) != text or abs((group[0].bbox[0] - x) / u - left) > .01 + eps
                or abs((group[-1].bbox[2] - x) / u - right) > .01 + eps
                or any(abs(a.bbox[2] - b.bbox[0]) / u > .81 + eps for a, b in zip(group, group[1:]))
                or any(t.font != chars[0].font or t.rotation != 0 or len(t.text) != 1 or not a < c
                       or abs((b - y) / v - top) > .01 + eps or abs(t.size / v - size) > .002 + eps
                       or abs(d - b - t.size) > .001 + eps for t in group for a, b, c, d in (t.bbox,))):
            return False

        if 8 <= i < 16 and not _printed_label(labels[(i - 8) % 4 * 2 + (i - 8) // 4], group):
            return False

    return True


def utf_processing(
    box: Box, title: str, chars: tuple[Char, ...], edges: tuple[Edge, ...], labels: tuple[Fragment, ...],
) -> tuple[Char, ...]:
    """양쪽 설명이 두 개의 표로 읽힌 UTF-8 입력 처리 도해에서 원래 글자를 구한다."""

    if not re.fullmatch(r"Figure [1-9][0-9]{0,3}: UTF-8 Input Processing ", title):
        return ()

    x, y, z, w = box
    ink = tuple(e for e in edges for a, b, c, d in (e.bbox,) if x <= a <= c <= z and y <= b <= d <= w)
    units = _utf_shapes(box, ink)

    if not units:
        return ()

    group = tuple(sorted((t for t in chars for a, b, c, d in (t.bbox,)
                          if x <= (a + c) / 2 <= z and y <= (b + d) / 2 <= w), key=lambda t: (len(t.id), t.id)))

    return group if _utf_names(units, group, labels) else ()


def _write_images(box: Box, images: tuple[Box, ...]) -> bool:
    """두 컨트롤러의 쓰기 순서를 나타내는 그림에서 글자 배경 열일곱 장을 원문 순서로 대조한다."""

    if len(images) != 17:
        return False

    x, y, z, w = box
    positions = ((0, 31.2, 92.28, 63.96), (64.32, 0, 114.6, 24),
                 (206.28, 52.44, 256.56, 76.8), (359.28, 52.44, 409.56, 76.8),
                 (88.8, 9.48, 208.56, 33.84), (229.32, 0, 291.96, 27.12), (400.2, 1.08, 462.84, 19.8),
                 (88.92, 34.92, 221.64, 59.16), (88.92, 106.32, 208.56, 136.8),
                 (286.8, 175.44, 406.44, 205.32), (278.4, 215.16, 441.24, 234.96),
                 (100.44, 229.8, 201, 254.88), (306.6, 66.36, 359.28, 89.76), (306.72, 137.88, 359.28, 156.48),
                 (0, 107.16, 90, 168.24), (3.72, 195.12, 88.8, 254.88), (116.88, 177.12, 257.64, 222.24))

    return (min(t[0] for t in images) == x and min(t[1] for t in images) == y
            and max(t[2] for t in images) == z and max(t[3] for t in images) == w
            and all(abs(a - b - base) <= .12 + 1e-9 for image, target in zip(images, positions)
                    for a, b, base in zip(image, target, (x, y, x, y))))


def _write_paths(box: Box, edges: tuple[Edge, ...]) -> bool:
    """연속 쓰기 그림에서 명령, 응답과 처리 시점의 꺾인 테두리와 화살촉을 대조한다."""

    if len(edges) != 64:
        return False

    x, y, _, _ = box
    paths = (((90.37, 14.38), (90.4, 231.36), (89.65, 231.36), (89.62, 14.38)),
             ((93.02, 230.36), (90.02, 236.36), (87.02, 230.36)),
             ((264.37, 233.36), (261.37, 239.36), (258.37, 233.36)),
             ((435.22, 234.11), (432.22, 240.11), (429.22, 234.11)),
             ((90.04, 23.01), (256.44, 40.48), (256.36, 41.23), (89.96, 23.75)),
             ((255.72, 37.77), (261.37, 41.38), (255.09, 43.73)),
             ((90.02, 50), (427.25, 67.74), (427.21, 68.49), (89.98, 50.75)),
             ((426.39, 65.06), (432.22, 68.38), (426.08, 71.06)),
             ((432.21, 77), (94.97, 94.74), (95.01, 95.49), (432.24, 77.75)),
             ((95.83, 92.06), (90, 95.37), (96.15, 98.05)),
             ((90.04, 122), (427.25, 139.73), (427.21, 140.48), (90.01, 122.75)),
             ((426.39, 137.06), (432.22, 140.37), (426.08, 143.05)),
             ((432.21, 148.99), (94.99, 166.73), (95.03, 167.48), (432.24, 149.74)),
             ((95.86, 164.06), (90.02, 167.37), (96.17, 170.05)),
             ((84.02, 28.55), (90.02, 31.55), (84.02, 34.55)),
             ((291.82, 183.01), (266.53, 171.63), (266.84, 170.95), (292.13, 182.32)),
             ((266.37, 174.44), (262.13, 169.24), (268.83, 168.97)),
             ((18.425, 99.7), (12.425, 102.7), (18.425, 105.7)),
             ((17.25, 187.09), (11.25, 190.09), (17.25, 193.09)))
    index = 0

    for points in paths:
        for (a, b), (c, d) in zip(points, points[1:] + points[:1]):
            bounds = (min(a, c), min(b, d), max(a, c), max(b, d))
            orientation = "h" if b == d else "v" if a == c else "other"
            edge = edges[index]
            index += 1

            if edge.orientation != orientation or any(
                abs(t - p - q) > limit + 1e-9
                for t, p, q, limit in zip(edge.bbox, (x, y, x, y), bounds, (.01, .06) * 2)
            ):
                return False

    return True


def _write_strokes(box: Box, edges: tuple[Edge, ...]) -> bool:
    """명령의 진행 구간과 처리 표시 열한 개, 뒤쪽 통신 경로의 순서와 중복을 확인한다."""

    if len(edges) != 108:
        return False

    x, y, _, _ = box
    frames = ((85.5, 30.8, 95.25, 190.59), (426.67, 140.371, 437.92, 149.37),
              (426.67, 68.371, 437.92, 77.37), (256.5, 41.67, 267.75, 169.24),
              (261, 15.05, 261.75, 234.36), (431.85, 16.16, 432.6, 235.11),
              (273.36, 221.736, 284.61, 228.86), (12.375, 31.18, 85.02, 31.93),
              (17.425, 102.32, 90.02, 103.07), (16.25, 189.71, 88.85, 190.46),
              (110.1, 183.491, 121.35, 190.59))
    expected = tuple(e for r in frames for e in _outlines(r))

    for edge, item in zip(edges, expected):
        if edge.orientation != item.orientation or any(
            abs(a - b - p) > limit + 1e-9
            for a, b, p, limit in zip(edge.bbox, item.bbox, (x, y, x, y), (.01, .06) * 2)
        ):
            return False

    return _write_paths(box, edges[44:])


def _write_notes(images: tuple[Box, ...], chars: tuple[Char, ...], labels: tuple[Fragment, ...]) -> bool:
    """쓰기 순서와 설명, 표의 네 칸처럼 정렬된 두 쌍의 문장을 각 배경과 대조한다."""

    if len(images) != 17 or len(chars) != 458 or len(labels) != 4:
        return False

    result = ("higher-level ", "software for ", "completion of ", "Write A.  ")
    notes = (("Host detects a loss ", "of communication.  "), ("Host ",), (" ",), (" ",),
             ("Write A at Location X ",), ("Controller 1 ",), ("Controller 2 ",),
             ("Retry: Write A at Location X ",), ("Write B at Location X ",),
             ("Write A on Controller 1 ", "takes effect. "), ("Controller processing command. ",),
             ("Location X is A not B! ",), ("Success  ",), ("Success  ",),
             ("Unsafe report to ", *result), ("Safe report to ", *result),
             ("Host determines that Controller ", "1 has stopped processing that ", "command. "))
    offset = 0
    eps = 1e-9

    for i, (lines, (x, y, z, w)) in enumerate(zip(notes, images)):
        top = y

        for j, value in enumerate(lines):
            group = chars[offset:offset + len(value)]
            offset += len(value)
            justified = i == 9 and j == 0

            if ("".join(t.text for t in group) != value or not top < group[0].bbox[1] < w
                    or any(not x < a < c < z or not y < b < d < w or t.font != "ArialMT" or len(t.text) != 1
                           or t.rotation != 0 or abs(d - b - t.size) > .001 + eps
                           or not (9.96 - eps <= t.size <= 10.04 + eps if t.text == " " and i in (1, 2, 3, 4)
                                   and t == group[-1] else 9 - eps <= t.size <= 9.02 + eps)
                           or abs(b - group[0].bbox[1]) > .81 + eps for t in group for a, b, c, d in (t.bbox,))
                    or any(not 3.45 - eps <= gap <= 3.7 + eps if justified and a.text == " " else abs(gap) > .55 + eps
                           for a, b in zip(group, group[1:]) for gap in (b.bbox[0] - a.bbox[2],))):
                return False

            if i in (9, 16) and j < 2 and not _printed_label(labels[2 * j + (i == 9)], group):
                return False

            top = max(t.bbox[3] for t in group)

    return offset == len(chars)


def write_after_write(
    box: Box, title: str, chars: tuple[Char, ...], edges: tuple[Edge, ...],
    labels: tuple[Fragment, ...], images: tuple[Box, ...],
) -> tuple[Char, ...]:
    """연속 쓰기 그림에서 앞뒤 표기와 같은 선 위에 정렬된 두 문장의 텍스트 표 근거를 확인한다."""

    if not re.fullmatch(r"Figure [1-9][0-9]{0,3}: Write after Write ", title) or not _write_images(box, images):
        return ()

    x, y, z, w = box
    ink = tuple(e for e in edges for a, b, c, d in (e.bbox,) if x <= a <= c <= z and y <= b <= d <= w)

    if not _write_strokes(box, ink):
        return ()

    group = tuple(sorted((t for t in chars for a, b, c, d in (t.bbox,)
                          if x <= (a + c) / 2 <= z and y <= (b + d) / 2 <= w), key=lambda t: (len(t.id), t.id)))

    return group if _write_notes(images, group, labels) else ()


def _migration_ring(edges: tuple[Edge, ...], cx: float, cy: float) -> bool:
    """이동할 컨트롤러 열을 표시한 두 타원 윤곽의 연결과 굵기를 대조한다."""

    if len(edges) != 328:
        return False

    for ring, rx, ry in ((edges[:200], 34.004, 84.479), (edges[200:], 35.532, 86.008)):
        boxes = tuple(e.bbox for e in ring)
        bounds = (min(b[0] for b in boxes), min(b[1] for b in boxes),
                  max(b[2] for b in boxes), max(b[3] for b in boxes))

        if any(abs(a - b) > .01 + 1e-9 for a, b in zip(bounds, (cx - rx, cy - ry, cx + rx, cy + ry))):
            return False

        for box, after in zip(boxes, (*boxes[1:], boxes[0])):
            a, b, c, d = box

            if not 0 <= c - a <= 1.9 or not 0 <= d - b <= 4.5 or (a, b) == (c, d):
                return False

            if abs((((a + c) / 2 - cx) / rx) ** 2 + (((b + d) / 2 - cy) / ry) ** 2 - 1) > .004:
                return False

            if any(min(abs(s - t) for s in box[i::2] for t in after[i::2]) > .001 for i in (0, 1)):
                return False

    return True


def _migration_boxes(edges: tuple[Edge, ...]) -> bool:
    """출발지와 목적지 각각의 서브시스템, 호스트, 컨트롤러와 이름공간 상자를 확인한다."""

    if len(edges) != 128:
        return False

    expected = []

    for offset in (0, 241.565):
        frame = (offset, 73.238, offset + 217.019, 172.031)
        expected.extend(Edge(e.bbox, "other") for e in _outlines(frame))
        positions = [(7.642, 23.358), (3.057, 78.232), (67.244, 23.358), (67.244, 78.232),
                     (152.829, 21.163), (152.829, 76.037), (152.829, 124.962)]

        if offset == 0:
            positions.append((67.244, 127.16))

        for i, (x, y) in enumerate(positions):
            width = 51.962 if i == 0 else 61.132
            bounds = (offset + x, y, offset + x + width, y + 33.255)
            expected.extend(Edge(e.bbox, "other") for e in _outlines(bounds) for _ in range(2))

    return _same_ink(edges, tuple(expected))


def _migration_strokes(box: Box, edges: tuple[Edge, ...]) -> bool:
    """출발지와 목적지 사이의 화살표와 두 그림의 연결선·상자·타원 윤곽을 대조한다."""
    x, y, z, w = box

    if len(edges) != 797 or not 458.5 <= z - x <= 461.4 or not 181.3 <= w - y <= 182.3:
        return False

    sx, sy = 458.584 / (z - x), 181.38 / (w - y)
    ink = tuple(Edge(((a - x) * sx, (b - y) * sy, (c - x) * sx, (d - y) * sy), e.orientation)
                for e in edges for a, b, c, d in (e.bbox,))

    if any(e.orientation != "other" for e in ink[9:]):
        return False

    links = ((339.377, 56.613, 78.230), (275.188, 56.613, 78.230), (424.961, 54.418, 76.035),
             (424.961, 109.292, 124.961), (97.810, 56.613, 78.230), (97.810, 111.487, 127.160),
             (33.623, 56.613, 78.230), (183.395, 54.418, 76.035), (183.395, 109.292, 124.961))
    arrow = ((96.064, 1.373, 339.859, 10.132), (340.810, 0, 343.051, 7.196),
             (336.401, 1.087, 340.810, 7.196), (336.401, 0, 343.051, 1.087))

    return (_same_ink(ink[:9], tuple(Edge((a, b, a, d), "v") for a, b, d in links))
            and _same_ink(ink[-4:], tuple(Edge(b, "other") for b in arrow))
            and _migration_boxes(ink[9:137])
            and _migration_ring(ink[137:465], 95.7305, 95.372)
            and _migration_ring(ink[465:793], 339.3835, 92.367))


def _migration_names(box: Box, chars: tuple[Char, ...], labels: tuple[Fragment, ...]) -> bool:
    """이동 전후에 표시한 역할과 이름, 네 칸으로 잡힌 서브시스템 설명을 원문 순서대로 확인한다."""
    x, y, z, w = box

    if len(chars) != 479 or len(labels) != 4 or z <= x or w <= y:
        return False

    sx, sy = 458.584 / (z - x), 181.38 / (w - y)
    movable = ("Controller", "(Migratable ", "Controller)")
    manager = ("Migrating ", "Management Host", "(MMH)")
    spaces = ("Attached", "Namespaces")
    groups = ((244, 320, 155.773, ("      NVM subsystem", "(Destination NVM Subsystem)")),
              (324, 356, 84.802, movable), (333, 346, 37.165, ("Host",)),
              (247, 304, 88.485, ("Controller", "(Managing Controller)")),
              (252, 299, 26.123, (*manager, "Named: MMHD")), (376, 389, 82.662, ("...",)),
              (410, 442, 82.619, movable), (419, 432, 34.957, ("Host",)), (409, 442, 135.323, spaces),
              (2, 66, 155.773, ("        NVM subsystem", "(Source NVM Subsystem)")),
              (83, 114, 84.802, movable), (91, 104, 37.165, ("Host",)), (81, 114, 137.545, spaces),
              (16, 52, 81.132, ("Migrating ", "Management ", "Controller", "(MMC)")),
              (10, 57, 26.123, (*manager, "Named: MMHS")), (134, 147, 82.662, ("...",)),
              (168, 200, 82.619, movable), (177, 189, 34.957, ("Host",)), (167, 200, 135.323, spaces),
              (201, 312, -12.054, ("Migrating a migratable controller",)))
    start = 0

    for i, (left, right, top, lines) in enumerate(groups):
        size = 16.343 if i in (5, 15) else 8.172 if i == 19 else 6.116 if i in (0, 6, 9, 12, 16) else 6.133

        for j, value in enumerate(lines):
            line = chars[start:start + len(value)]
            start += len(value)

            if ("".join(t.text for t in line) != value
                    or any(t.font != "BCDFEE+Calibri" or t.rotation != 0 or len(t.text) != 1
                           or abs(t.size * sy - size) > .001 or abs(d - b - t.size) > .001
                           or not left < (a - x) * sx < (c - x) * sx < right
                           or abs((b - y) * sy - top - 7.356 * j) > .01 for t in line for a, b, c, d in (t.bbox,))
                    or any(abs(v.bbox[0] - u.bbox[2]) * sx > .41 for u, v in zip(line, line[1:]))):
                return False

            if i in (0, 9) and not any(_printed_label(part, line) for part in labels):
                return False

    return start == len(chars)


def migration_naming(
    box: Box, title: str, chars: tuple[Char, ...], edges: tuple[Edge, ...], labels: tuple[Fragment, ...],
) -> tuple[Char, ...]:
    """관리 호스트와 컨트롤러의 이름을 표시한 이동 그림과 두 줄씩의 서브시스템 이름을 확인한다."""

    if not re.fullmatch(r"Figure [1-9][0-9]{0,3}: Host Managed Live Migration Host and Controller Naming ", title):
        return ()

    x, y, z, w = box
    ink = tuple(e for e in edges for a, b, c, d in (e.bbox,)
                if x - 2 < c and a < z + 2 and y - 41 < d and b < w + 2)

    if (any(not (x <= a <= c <= z and y <= b <= d <= w) for e in ink for a, b, c, d in (e.bbox,))
            or not _migration_strokes(box, ink)):
        return ()

    group = tuple(sorted((t for t in chars for a, b, c, d in (t.bbox,)
                          if x <= (a + c) / 2 <= z and y - 15 <= (b + d) / 2 <= w), key=lambda t: (len(t.id), t.id)))

    return group if _migration_names(box, group, labels) else ()


def _shadow_frame(box: Box, image: Box, edges: tuple[Edge, ...], thick: bool) -> bool:
    """SGL 상자의 얇거나 굵은 외곽과 뒤에 인쇄한 그림자의 네 방향 여백을 대조한다."""
    x, y, z, w = box
    a, b, c, d = image
    eps = 1e-9
    tol = .021 + eps

    if not (3.8 + eps < x - a < 5.1 - eps and 2.2 + eps < y - b < 3.3 - eps
            and 4.5 + eps < c - z < 5.8 - eps and 6.3 + eps < d - w < 7.2 - eps):
        return False

    if len(edges) not in (4, 8, 12, 16):
        return False

    # 겹선만 인쇄했거나 안팎의 경계 사이에 모서리를 채운 두 방식이 있다.
    outer = ((x, w, z, w), (z, y, z, w), (x, y, z, y), (x, y, x, w))

    if len(edges) <= 8:
        expected = outer * (len(edges) // 4)
    else:
        t = .5 if thick else .125
        expected = (outer if len(edges) == 16 else ()) + (
            (x, w - t, x + t, w), (x, w - t, z, w - t), (z - t, w - t, z, w), (z - t, y, z - t, w),
            (z - t, y, z, y + t), (x, y + t, z, y + t), (x, y, x + t, y + t), (x + t, y, x + t, w),
            (x - t, y - t, z + t, y - t), (z + t, y - t, z + t, w + t),
            (x - t, w + t, z + t, w + t), (x - t, y - t, x - t, w + t),
        )

    for i, (edge, bounds) in enumerate(zip(edges, expected)):
        direction = "h" if len(edges) <= 8 and i % 2 == 0 else "other"

        if edge.orientation != direction or any(abs(s - t) > tol for s, t in zip(edge.bbox, bounds)):
            return False

    return True


def _sgl_shadows(edges: tuple[Edge, ...], images: tuple[Box, ...]) -> bool:
    """그림자와 메모리, 논리 블록, 구간 이름과 내부 필드 상자 서른다섯 개를 짝짓는다."""

    if len(images) != 35 or len(edges) not in (276, 556):
        return False

    # 원문은 목적지 구간 2·1·0, 논리 블록, 메모리, 세 구간의 상세 필드 순서다.
    frames = (
        (180.45, 415.66, 349.44, 477.4), (179.92, 273.87, 348.91, 397.86),
        (180.45, 162.22, 349.45, 255), (27.48, 30.32, 119.66, 46.05),
        (119.1, 30.32, 242.13, 46.05), (241.28, 30.32, 302.79, 46.05),
        (302.7, 30.32, 425.73, 46.05), (27.51, 92.67, 119.69, 114.5),
        (173.53, 92.67, 265.72, 114.5), (324.14, 92.67, 416.33, 114.5),
        (4.51, 66.27, 432, 118.92), (195.6, 184.35, 333.8, 199.87),
        (195.6, 199.92, 233.47, 215.44), (233.75, 199.92, 258.38, 215.44),
        (258.66, 199.92, 333.66, 215.44), (195.65, 215.49, 333.85, 231.01),
        (195.65, 231.06, 233.52, 246.58), (233.79, 231.06, 258.42, 246.58),
        (258.7, 231.06, 333.7, 246.58), (195.37, 295.36, 333.56, 310.88),
        (195.37, 310.94, 233.24, 326.46), (258.43, 310.94, 333.43, 326.46),
        (232.01, 310.94, 258.98, 326.46), (195.32, 326.39, 333.52, 341.92),
        (195.32, 341.96, 233.19, 357.48), (258.56, 341.96, 333.56, 357.48),
        (232.01, 341.96, 258.98, 357.48), (195.37, 357.1, 333.56, 372.62),
        (195.37, 372.67, 233.24, 388.19), (258.43, 372.67, 333.43, 388.19),
        (232.01, 372.67, 258.15, 388.19), (195.85, 435, 334.05, 450.52),
        (195.85, 450.57, 233.72, 466.09), (259.1, 450.57, 334.1, 466.09),
        (233.14, 450.57, 258.98, 466.09),
    )
    step = 8 if len(edges) == 276 else 16
    pos = 0

    for i, (bounds, image) in enumerate(zip(frames, images)):
        end = pos + (step - 4 if i == 10 else step)

        if not _shadow_frame(bounds, image, edges[pos:end], 3 <= i <= 9):
            return False

        pos = end

    return pos == len(edges)


def _shadow_arrows(edges: tuple[Edge, ...], filled: bool) -> bool:
    """위쪽과 세 구간의 화살촉 열다섯 곳에서 세 꼭짓점을 잇는 각 변과 방향을 대조한다."""

    if len(edges) != 86:
        return False

    heads = (
        (8, (272.04, 30.32), (275.28, 23.82), (278.53, 27.06)),
        (11, (219.63, 92.67), (224.84, 87.56), (226.85, 93.77)),
        (18, (370.24, 92.67), (363.11, 94.28), (364.68, 87.94)),
        (24, (73.6, 92.67), (70.33, 86.14), (76.87, 86.14)),
        (31, (264.95, 415.66), (261.68, 409.13), (268.21, 409.13)),
        (38, (264.42, 273.88), (261.15, 267.35), (267.69, 267.35)),
        (46, (27.51, 103.58), (20.98, 106.85), (20.98, 100.32)),
        (54, (324.14, 103.58), (317.61, 106.85), (317.61, 100.32)),
        (65, (173.53, 103.58), (167, 106.85), (167, 100.32)),
        (68, (180.45, 446.53), (173.89, 449.73), (173.96, 443.2)),
        (71, (195.37, 380.43), (189.21, 384.33), (188.55, 377.83)),
        (74, (195.32, 349.72), (188.45, 352.19), (189.22, 345.71)),
        (77, (195.37, 318.69), (188.18, 319.95), (190.06, 313.7)),
        (80, (195.65, 238.82), (189.14, 242.13), (189.1, 235.6)),
        (83, (195.6, 207.68), (188.35, 208.53), (190.57, 202.39)),
    )

    for start, tip, left, right in heads:
        sides = ((tip, right), (tip, left), (left, right))

        for edge, ((a, b), (c, d)) in zip(edges[start:start + 3], sides):
            bounds = (min(a, c), min(b, d), max(a, c), max(b, d))
            direction = "h" if b == d and not filled else "other"

            if edge.orientation != direction or any(abs(x - y) > .01 + 1e-9 for x, y in zip(edge.bbox, bounds)):
                return False

    return True


def _shadow_links(edges: tuple[Edge, ...], filled: bool) -> bool:
    """SGL 설명과 장치를 잇는 선 및 메모리에서 구간으로 이어지는 꺾임과 교차를 확인한다."""

    if not _shadow_arrows(edges, filled):
        return False

    stems = ((276.49, 0, 302.23, 25.85), (225.06, 46.05, 364.22, 90.91),
             (125.05, 445.95, 174.74, 446.47), (125.05, 381, 189.69, 387.54),
             (135.44, 342.60, 189.65, 349.04), (125.05, 297.67, 189.90, 317.05),
             (125.05, 238.86, 189.93, 239.26), (132.21, 184.78, 190.23, 205.73))
    paths = ((14, ((180.61, 46.05), (281.88, 70.94), (285.5, 68.76), (287.70, 72.38), (364.69, 91.30))),
             (21, ((73.57, 46.05), (73.57, 59.53), (73.60, 59.53), (73.60, 86.96))),
             (27, ((333.57, 364.85), (356.32, 364.85), (356.32, 405.51), (264.95, 405.51), (264.95, 409.95))),
             (34, ((333.84, 223.25), (356.32, 223.25), (356.32, 261.73), (264.42, 261.73), (264.42, 268.17))),
             (41, ((333.80, 192.10), (356.32, 192.10), (356.32, 145.98), (14.03, 145.98),
                   (14.03, 103.58), (21.79, 103.58))),
             (49, ((333.57, 303.12), (370.70, 303.12), (370.70, 135.92), (305.05, 135.92),
                   (305.05, 103.58), (318.43, 103.58))),
             (57, ((334.05, 442.76), (382.56, 442.76), (382.56, 126.93), (308.04, 126.93),
                   (305.05, 123.93), (302.05, 126.93), (153.37, 126.93), (153.37, 103.58), (167.82, 103.58))))
    expected = [(i, "v", b) for i, b in enumerate(stems)]

    for start, points in paths:
        for i, ((a, b), (c, d)) in enumerate(zip(points, points[1:]), start):
            direction = "h" if b == d and not filled else "other"
            expected.append((i, direction, (min(a, c), min(b, d), max(a, c), max(b, d))))

    return all(edges[i].orientation == direction and all(abs(s - t) <= .01 + 1e-9 for s, t in zip(edges[i].bbox, box))
               for i, direction, box in expected)


def _shadow_notes(box: Box, chars: tuple[Char, ...]) -> bool:
    """그림자가 있는 SGL 판면의 논리 블록·레이블·상자 안 필드와 양끝 설명을 원문 순서로 대조한다."""
    x, y, z, w = box

    if len(chars) != 709 or z <= x or w <= y:
        return False

    sx, sy = 436.67 / (z - x), 484.09 / (w - y)
    notes = (
        ("3KiB", 62.8, 33.23, 83.6, 9.76), ("4KiB", 170.01, 33.23, 190.78, 9.76),
        ("2KiB", 261.58, 33.23, 282.31, 9.76), ("4KiB", 353.88, 33.23, 374.63, 9.76),
        ("Bit Bucket data ", 306.72, -11.83, 376.76, 9.76), ("not transfered", 309.5, 0.18, 371.04, 9.76),
        ("LBA x+26", 407.54, 14.3, 451.28, 9.735), ("NVMe Logical Blocks", 161.17, 14.3, 255.43, 9.735),
        ("Data Block A", 44.5, 98.75, 101.85, 9.735), ("Data Block C", 190.48, 98.75, 248.36, 9.735),
        ("Data Block B", 341.58, 98.75, 398.93, 9.735), ("Host DRAM", 192.16, 71.51, 244.57, 9.735),
        ("SGL Data Block descriptor ", 4.4, 173.51, 124.79, 9.735),
        ("specifies to transfer 3KiB", 8.02, 185.47, 118.49, 9.76),
        ("Segment descriptor ", 19.95, 219.54, 109.88, 9.735),
        ("points to the next memory ", 5.8, 231.55, 122.94, 9.735),
        ("location in the SGL", 21.08, 243.51, 105.04, 9.76),
        ("Bit Bucket descriptor specifies", -3.39, 325.28, 130.09, 9.735),
        ("to not transfer the next 2KiB of", -4.21, 337.24, 130.16, 9.76),
        ("logical block data", 24.97, 349.25, 101.44, 9.76),
        ("Data Block descriptor", 15.81, 286.77, 110.32, 9.76),
        ("specifies to transfer 4KiB", 8.02, 298.8, 118.45, 9.735),
        ("Last Segment descriptor ", 9.12, 372.39, 120.44, 9.76),
        ("points to the last memory ", 7.47, 384.42, 121.61, 9.735),
        ("location in the SGL", 21.08, 396.43, 105.01, 9.735), ("Data Block descriptor", 15.81, 434.17, 110.3, 9.735),
        ("specifies to transfer 4KiB", 8.02, 446.13, 118.49, 9.76), ("Address = A", 237.42, 187.37, 291.81, 9.76),
        ("0", 211.78, 202.99, 217.19, 9.735), ("Length = 3KiB", 264.73, 202.99, 327.31, 9.735),
        ("Address = Segment 1", 216.59, 218.59, 312.95, 9.735), ("2", 211.82, 234.19, 217.23, 9.735),
        ("Length = 48", 269.77, 234.19, 322.51, 9.735), ("Address = B", 237.19, 298.55, 291.58, 9.76),
        ("0", 211.55, 314.15, 216.98, 9.76), ("Length = 4KiB", 264.5, 314.15, 327.12, 9.76),
        ("1", 211.5, 345.25, 216.91, 9.735), ("Length = 2KiB", 264.63, 345.25, 327.52, 9.735),
        ("Address = Segment 2", 216.31, 360.39, 312.7, 9.76), ("3", 211.55, 376, 216.96, 9.735),
        ("Length = 16", 269.49, 376, 322.23, 9.735), ("Address = C", 237.4, 438.39, 292.33, 9.76),
        ("0", 212.03, 453.99, 217.46, 9.76), ("Length = 4KiB", 265.18, 453.99, 327.8, 9.76),
        ("Destination SGL Segment 2", 201.71, 421.14, 325.43, 9.76),
        ("Destination SGL Segment 1", 201.56, 277.75, 325.6, 9.735),
        ("Destination SGL Segment 0", 201.58, 166.92, 325.16, 9.735), ("LBA x", 12.89, 14.3, 39.44, 9.735),
    )
    start = 0
    eps = 1e-9

    for text, left, top, right, size in notes:
        line = chars[start:start + len(text)]
        start += len(text)

        if ("".join(t.text for t in line) != text or abs((line[0].bbox[0] - x) * sx - left) > .01 + eps
                or abs((line[-1].bbox[2] - x) * sx - right) > .01 + eps or any(
                    t.font != "ArialMT" or len(t.text) != 1 or t.rotation != 0 or not a < c
                    or abs((b - y) * sy - top) > .01 + eps or abs(t.size * sy - size) > .001 + eps
                    or abs(d - b - t.size) > .001 + eps for t in line for a, b, c, d in (t.bbox,)
                ) or any(abs(v.bbox[0] - u.bbox[2]) * sx > .69 + eps for u, v in zip(line, line[1:]))):
            return False

    return start == len(chars)


def shadow_read(
    box: Box, title: str, chars: tuple[Char, ...], edges: tuple[Edge, ...], images: tuple[Box, ...],
) -> tuple[Char, ...]:
    """그림자와 겹선, 설명과 필드의 부호·순서가 모두 대응하는 SGL 읽기 그림의 문자를 돌려준다."""
    x, y, z, w = box

    if (not re.fullmatch(r"Figure [1-9][0-9]{0,3}: SGL Read Example ", title)
            or len(images) != 35 or not 436.6 - 1e-9 <= z - x <= 438.4 + 1e-9
            or not 482.2 - 1e-9 <= w - y <= 484.1 + 1e-9):
        return ()

    sx, sy = 436.67 / (z - x), 484.09 / (w - y)
    ink = tuple(Edge(((a - x) * sx, (b - y) * sy, (c - x) * sx, (d - y) * sy), e.orientation)
                for e in edges for a, b, c, d in (e.bbox,)
                if x - 7 < c and a < z + 18 and y - 15 < d and b < w + 2)
    layers = tuple(((a - x) * sx, (b - y) * sy, (c - x) * sx, (d - y) * sy) for a, b, c, d in images)

    if len(ink) not in (362, 642):
        return ()

    filled = len(ink) == 642
    top, middle, fields = (120, 183, 199) if filled else (64, 95, 111)
    outlines = ink[8:top] + ink[top + 3:middle] + ink[fields:-59]
    links = ink[:8] + ink[top:top + 3] + ink[middle:fields] + ink[-59:]

    if not _sgl_shadows(outlines, layers) or not _shadow_links(links, filled):
        return ()

    group = tuple(sorted((t for t in chars for a, b, c, d in (t.bbox,)
                          if x - 7 <= (a + c) / 2 <= z + 18 and y - 15 <= (b + d) / 2 <= w),
                         key=lambda t: (len(t.id), t.id)))

    return group if _shadow_notes(box, group) else ()


def _sequence_panel(box: Box) -> tuple[Box, ...]:
    """흐름도 표기용 사각형의 변을 아래, 오른쪽, 위, 왼쪽 순서로 돌려준다."""
    x, y, z, w = box

    return ((x, w, z, w), (z, y, z, w), (x, y, z, y), (x, y, x, w))


def _sequence_heads(level: float, left: bool) -> tuple[Box, ...]:
    """흐름도의 가로선 한 쌍에 붙은 화살촉 세 변과 시작점의 네 호를 원문 순서로 놓는다."""
    y = level
    a, b = y - 2.598, y + 2.598
    p, q = y - 1.948, y + 1.948

    if left:
        return ((52.51, y, 60.35, b), (52.51, a, 60.35, y), (60.35, a, 60.35, b),
                (291.00, y, 292.96, q), (292.96, y, 294.92, q),
                (292.96, p, 294.92, y), (291.00, p, 292.96, y))

    return ((52.51, p, 54.47, y), (50.55, p, 52.51, y), (50.55, y, 52.51, q), (52.51, y, 54.47, q),
            (287.73, a, 292.96, y), (287.73, y, 292.96, b), (287.73, a, 287.73, b))


def _sequence_lanes(short: bool, thin: bool) -> tuple[Box, ...]:
    """두 세로축, 이름 두 개, 스무 가로선과 메시지 배경, 바깥 이중 테두리를 원문 순서에 맞춘다."""
    challenge, success, reply = (97.769, 94.466, 82.273) if short else (99.543, 101.791, 84.054)
    widths = (120.983, 91.038, 151.165, 83.075, 75.401, 120.5, 120.983,
              challenge, 60.966, success, reply, 99.446, 65.531, 91.038, 135.313,
              challenge, 60.966, success, reply, success)
    levels = (44.603, 77.813, 64.529, 170.802, 230.581, 243.865, 257.15, 117.666, 104.381, 144.234,
              130.95, 204.013, 190.729, 290.36, 277.076, 323.571, 310.286, 350.142, 336.858, 363.426)
    left = {1, 7, 9, 11, 13, 15, 17}
    across = {0, 3, 4, 5, 6}
    body = [(x, 37.96, x, 392.09) for x in (52.51, 292.96)]

    for i, y in enumerate(levels):
        a, b = (52.51, 292.96) if i in across else (59.69, 291) if i in left else (54.47, 288.39)
        body.append((a, y, b, y))

    body.extend((23.12, y, 47.94, y) for y in (64.529, 170.802, 230.581))
    gap = .03 if thin else .06

    for x, y, z, w in ((0, 0, 468.16 - gap, 403.01 - gap), (gap, gap, 468.16, 403.01)):
        body.extend(((x, y, z, y), (x, w, z, w), (x, y, x, w), (z, y, z, w)))

    body.extend(_sequence_panel((5.75, 1.73, 85.90, 37.96)) * 2)
    body.extend(_sequence_panel((252.88, 4.75, 326.35, 37.96)) * 2)

    for x in (52.51, 292.96):
        body.extend(((x, 391.441, x + 2.612, 396.636), (x - 2.612, 391.441, x, 396.636),
                     (x - 2.612, 391.441, x + 2.612, 391.441)))

    for i, (y, width) in enumerate(zip(levels, widths)):
        if i not in across:
            body.extend(_sequence_heads(y, i in left))

        a = 172.734 - width / 2
        body.extend(_sequence_panel((a, y - 5.314, a + width, y + 5.314)))

    return tuple(body)


def _sequence_brace(x: float, top: float, middle: float, bottom: float, right: bool) -> tuple[Box, ...]:
    """설명과 항목 번호 사이의 중괄호를 위아래 곡선과 연결선으로 나눈다."""
    r = 10.687
    depth = (bottom - top) / 10
    a, b = (x - r, x) if right else (x, x + r)
    c, d = (x, x + r) if right else (x - r, x)
    join = (c, middle, d, middle)

    return ((a, bottom - depth, b, bottom), (x, middle, x, bottom - depth), join, join,
            (x, top + depth, x, middle), (a, top, b, top + depth))


def _sequence_marks() -> tuple[Box, ...]:
    """일곱 번호와 양옆의 중괄호 및 오른쪽 설명 상자의 위치를 원문 인쇄 순으로 구한다."""
    upper = (101.060, 124.308, 147.555)
    lower = (306.965, 336.858, 366.747)
    marks = list(_sequence_brace(315.668, *upper, True))
    marks.extend(_sequence_brace(33.889, *upper, False))
    braces = {4: (186.743, 197.371, 207.998), 6: (272.426, 282.891, 293.681), 7: lower}
    levels = (64.529, 124.308, 170.802, 197.371, 230.581, 283.054, 336.858)

    for i, y in enumerate(levels, 1):
        if i in braces:
            marks.extend(_sequence_brace(34.140, *braces[i], False))

        a, b = y - 10.628, y + 10.628
        marks.extend(((1.746, a, 12.433, y), (12.433, a, 23.120, y),
                      (12.433, y, 23.120, b), (1.746, y, 12.433, b)) * 2)

        if i in (1, 3, 5):
            marks.extend(((47.284, y - 2.598, 52.508, y), (47.284, y, 52.508, y + 2.598),
                          (47.284, y - 2.598, 47.284, y + 2.598)))

    marks.extend(_sequence_panel((326.354, 94.418, 466.618, 154.197)) * 2)
    marks.extend(_sequence_brace(312.996, *lower, True))
    marks.extend(_sequence_panel((323.853, 310.289, 464.117, 370.068)) * 2)

    return tuple(marks)


def _sequence_ink(box: Box, edges: tuple[Edge, ...], short: bool) -> bool:
    """검색 서비스 순서도의 전체 외곽과 내부 선의 종류, 위치와 개수를 확인한다."""
    x, y, z, w = box

    eps = 1e-9

    if len(edges) != 357 or not 468.1 - eps <= z - x <= 468.8 + eps or not 402.9 - eps <= w - y <= 403.1 + eps:
        return False

    sx, sy = 468.16 / (z - x), 403.01 / (w - y)
    thin = edges[34].orientation == "v"
    expected = _sequence_lanes(short, thin) + _sequence_marks()

    if len(expected) != len(edges):
        return False

    for i, (edge, bounds) in enumerate(zip(edges, expected)):
        a, b, c, d = edge.bbox
        local = ((a - x) * sx, (b - y) * sy, (c - x) * sx, (d - y) * sy)

        if i < 25:
            direction = "v"
        elif i < 33:
            direction = "h" if i in (25, 26, 29, 30) else "v"
        else:
            direction = "v" if thin and bounds[0] == bounds[2] else "other"

        tol = .002 if 25 <= i < 33 else .04

        if edge.orientation != direction or any(abs(p - q) > tol + eps for p, q in zip(local, bounds)):
            return False

    return True


def _sequence_notes() -> tuple[tuple[str, float, float, float], ...]:
    """두 참여자 이름과 순번, 양쪽 설명에 실제로 찍힌 단어와 위치를 원문 순서로 돌려준다."""

    return (
        ("Host Functionality ", 12.73, 10.3, 80.36), ("(Host or CDC)", 21.14, 20.96, 69.98),
        ("Discovery ", 272.16, 11.81, 309.22), ("Controller (DC)", 262.59, 22.48, 316.42),
        ("1", 10.3, 61.19, 13.97), ("2", 10.3, 121.03, 13.98),
        ("3", 10.3, 167.58, 13.98), ("4", 10.3, 194.19, 13.98),
        ("5", 10.3, 227.46, 13.97), ("6", 10.3, 280.01, 13.97),
        ("7", 10.3, 333.89, 13.97), ("• ", 329.46, 98.55, 335.79),
        ("Unidirectional authentication", 342.84, 98.85, 449.24), ("• ", 329.46, 109.32, 335.79),
        ("DC authenticates host", 342.84, 109.62, 422.55), ("• ", 329.46, 120.1, 335.79),
        ("Host ", 342.84, 120.4, 361.55), ("does ", 363.98, 120.4, 383.24),
        ("not ", 385.66, 120.4, 400.46), ("authenticate ", 402.89, 120.4, 451.05),
        ("DC ", 453.49, 120.4, 465.52), ("since it is only aware of the well-", 342.84, 131.09, 463.95),
        ("known Discovery service NQN", 342.84, 141.74, 450.9), ("• ", 326.95, 314.71, 333.28),
        ("Bidirectional authentication", 340.33, 315.01, 441.16), ("• ", 326.95, 325.48, 333.28),
        ("DC authenticates host", 340.33, 325.78, 420.04), ("• ", 326.95, 336.26, 333.28),
        ("Host ", 340.33, 336.56, 359.04), ("authenticates ", 365.37, 336.56, 416.88),
        ("DC ", 423.76, 336.56, 435.78), ("using ", 442.11, 336.56, 463.04),
        ("unique ", 340.33, 347.24, 367.36), ("Discovery ", 371.47, 347.24, 408.52),
        ("service ", 412.61, 347.24, 439.65), ("NQN ", 443.76, 347.24, 463.03),
        ("discovered above", 340.33, 357.9, 403.71),
    )


def _sequence_messages(short: bool) -> tuple[str, ...]:
    """메시지 표기의 두 인쇄본에서 달라진 접두사와 철자를 원문 그대로 구분한다."""
    setup = "Transport connection established"
    response = "Response (AUTHREQ = 1)"
    prefix = "KX-HMAC-CHAP_" if short else "DH-HMAC-CHAP_"

    # 긴 쪽의 성공 표시에는 다른 줄보다 H가 하나 더 인쇄되어 있다.
    success = (prefix if short else "DH-HMACH-CHAP_") + "Success"
    names = (prefix + "Challenge", "AUTH_Negotiate", success + "1", prefix + "Reply")

    return (setup, response, "Connect (SUBNQN = well-known DS NQN)", "Controller Initialization",
            "Controller Shutdown", "Transport connection terminated", setup, *names,
            "Response (Unique DS NQN)", "Identify (CNS 01h)", response, "Connect (SUBNQN = Unique DS NQN)",
            *names, success + "2")


def _sequence_letters(
    box: Box, edges: tuple[Edge, ...], chars: tuple[Char, ...], labels: tuple[Fragment, ...],
) -> bool:
    """두 열의 이름과 선 위의 글자, 오른쪽 설명에서 텍스트 표로 잡힌 네 줄의 소속을 확인한다."""
    x, y, z, w = box

    if len(chars) not in (804, 807) or len(labels) != 4 or len(edges) != 357 or x >= z or y >= w:
        return False

    sx, sy = 468.16 / (z - x), 403.01 / (w - y)
    panels = (55, 66, 77, 81, 85, 89, 93, 104, 115, 126, 137, 148, 159, 170, 181, 192, 203, 214, 225, 236)
    notes = _sequence_notes()
    lines = list(notes[:4])

    for value, pos in zip(_sequence_messages(len(chars) == 804), panels):
        a, b, c, _ = edges[pos].bbox
        lines.append((value, (a - x) * sx - .11, (b - y) * sy - 9.28, (c - x) * sx))

    lines.extend(notes[4:])
    eps = 1e-9
    offset = 0
    parts = []

    for i, (text, left, top, right) in enumerate(lines):
        group = chars[offset:offset + len(text)]
        offset += len(text)
        font = "SymbolMT" if text == "• " else "BCDFEE+Calibri"
        low, high = (7.19, 7.22) if 24 <= i < 31 else (8.85, 8.88)
        ax, ay, az = (.06, .25, .42) if 4 <= i < 24 else (.65, .13, .65)

        if ("".join(t.text for t in group) != text or abs((group[0].bbox[0] - x) * sx - left) > ax + eps
                or abs((group[-1].bbox[2] - x) * sx - right) > az + eps
                or any(t.font != font or t.rotation != 0 or len(t.text) != 1 or not a < c
                       or abs((b - y) * sy - top) > ay + eps or not low - eps <= t.size * sy <= high + eps
                       or abs(d - b - t.size) > .001 + eps for t in group for a, b, c, d in (t.bbox,))
                or any(abs(v.bbox[0] - u.bbox[2]) * sx > .8 + eps for u, v in zip(group, group[1:]))):
            return False

        parts.append(group)

    marked = (parts[21], parts[23], tuple(c for part in parts[52:56] for c in part), parts[56])

    return offset == len(chars) and all(any(_printed_label(f, line) for f in labels) for line in marked)


def discovery_sequence(
    box: Box, title: str, chars: tuple[Char, ...], edges: tuple[Edge, ...], labels: tuple[Fragment, ...],
) -> tuple[Char, ...]:
    """검색 서비스 이름을 찾는 순서도에서 두 가로선과 오른쪽 설명에 걸친 텍스트 표를 대조한다."""

    if not re.fullmatch(
        r"Figure [1-9][0-9]{0,3}: Unique Discovery Service NQN retrieval for bidirectional authentication ", title,
    ):
        return ()

    x, y, z, w = box
    group = tuple(sorted((t for t in chars for a, b, c, d in (t.bbox,)
                          if x <= (a + c) / 2 <= z and y <= (b + d) / 2 <= w), key=lambda t: (len(t.id), t.id)))
    ink = tuple(e for e in edges for a, b, c, d in (e.bbox,)
                if x - 1.25 < c and a < z + 1.25 and y - 1.25 < d and b < w + 1.25)

    if (len(group) not in (804, 807) or not _sequence_ink(box, ink, len(group) == 804)
            or not _sequence_letters(box, ink, group, labels)):
        return ()

    return group


def _export_frames(message: bool) -> tuple[Box, ...]:
    """두 형태의 내보내기 그림에 인쇄된 외곽과 각 역할 상자의 상대 위치를 돌려준다."""

    if message:
        return (
            (0.000, 46.300, 399.616, 232.620),
            (71.898, 58.873, 237.059, 220.198),
            (0.000, 0.000, 68.773, 30.498),
            (96.907, 0.000, 165.680, 30.499),
            (6.252, 108.814, 62.521, 133.768),
            (103.159, 67.707, 159.428, 92.660),
            (243.311, 67.651, 299.580, 92.605),
            (103.159, 111.126, 159.428, 136.080),
            (103.159, 142.288, 159.428, 167.241),
            (103.159, 187.514, 159.428, 212.468),
            (243.311, 187.514, 299.580, 212.468),
            (337.093, 187.514, 393.362, 212.468),
            (337.093, 67.651, 393.362, 92.605),
            (208.869, 150.818, 233.989, 216.085),
            (174.537, 111.126, 230.807, 136.080),
            (5.731, 65.340, 62.000, 90.293),
        )

    return (
        (0.000, 54.712, 371.157, 238.909),
        (70.647, 58.205, 205.799, 220.489),
        (0.000, 0.000, 67.576, 30.151),
        (95.220, 0.000, 162.796, 30.151),
        (6.143, 68.525, 61.433, 93.194),
        (101.363, 66.935, 156.653, 91.605),
        (216.857, 66.881, 272.147, 91.550),
        (101.363, 109.860, 156.653, 134.529),
        (101.363, 140.668, 156.653, 165.338),
        (101.363, 185.382, 156.653, 210.051),
        (216.857, 185.382, 272.147, 210.051),
        (309.006, 185.382, 364.296, 210.051),
        (309.006, 66.881, 364.296, 91.550),
        (175.028, 122.251, 199.711, 186.774),
    )


def _export_paths(message: bool) -> tuple[Box, ...]:
    """내보낸 장치와 원래 장치 사이 직선과 꺾인 선의 상대 좌표를 원문 순서대로 구한다."""

    if message:
        return (
            (131.294, 30.499, 131.294, 67.707),
            (131.294, 92.660, 131.294, 111.127),
            (131.294, 167.241, 131.294, 187.515),
            (33.866, 30.498, 33.866, 65.340),
            (159.428, 123.603, 174.537, 123.603),
            (34.126, 90.293, 34.126, 108.815),
            (191.703, 136.080, 191.703, 146.555),
            (159.428, 146.555, 191.703, 146.555),
        )

    return (
        (129.008, 30.151, 129.008, 66.936),
        (129.008, 91.605, 129.008, 109.860),
        (129.008, 165.338, 129.008, 185.382),
        (33.788, 30.151, 33.788, 68.525),
        (85.390, 79.270, 101.363, 79.270),
        (85.390, 79.270, 85.390, 153.003),
        (85.390, 153.003, 101.363, 153.003),
    )


def _export_ink(box: Box, edges: tuple[Edge, ...], frames: tuple[Box, ...], message: bool) -> bool:
    """내보내기 그림의 바깥 상자부터 설정 상자까지 중복 획과 두 종류의 연결을 확인한다."""
    x, y, z, w = box
    eps = 1e-9

    if (len(frames) != (16 if message else 14) or len(edges) != (132 if message else 115)
            or abs(z - x - frames[0][2]) > .002 + eps or abs(w - y - frames[0][3]) > .002 + eps):
        return False

    paths = _export_paths(message)
    n = 6 if message else 4
    expected = list(paths[:n])
    kinds = ["v"] * n

    for index, frame in enumerate(frames):
        if index == 13:
            expected.extend(paths[n:])
            kinds.extend(("other", "other") if message else ("h", "other", "h"))

        count = 1 if index == 1 else 2
        expected.extend(_sequence_panel(frame) * count)
        side = "other" if message else "h"
        kinds.extend([side, "other", side, "other"] * count)

    for edge, bounds, kind in zip(edges, expected, kinds):
        a, b, c, d = edge.bbox
        local = (a - x, b - y, c - x, d - y)

        if edge.orientation != kind or any(abs(p - q) > .002 + eps for p, q in zip(local, bounds)):
            return False

    return True


def _export_line(
    chars: tuple[Char, ...], name: str, frame: Box, dy: float, turned: bool,
) -> bool:
    """가로 표기와 세로로 선 설정 이름을 각 상자의 중앙 및 줄 간격과 대조한다."""

    if not name or len(chars) != len(name) or "".join(t.text for t in chars) != name:
        return False

    x, y, z, w = frame
    left, top = chars[0].bbox[:2]
    right, bottom = chars[-1].bbox[2:]
    eps = 1e-9
    low, high = (20.49, 20.76) if name == "..." else (8.19, 8.34)
    off = 1.07 if name.endswith(" ") else 0.

    if abs((left + right - x - z) / 2 - off) > .45 + eps or abs((top + bottom - y - w) / 2 - dy) > .36 + eps:
        return False

    for t in chars:
        a, b, c, d = t.bbox
        shift = a - left if turned else b - top
        width = c - a if turned else d - b

        if (not x < a < c < z or not y < b < d < w or abs(shift) > .001 + eps
                or t.rotation != (270 if turned else 0) or len(t.text) != 1 or t.font != "ArialMT"
                or not low - eps <= t.size <= high + eps or abs(width - t.size) > .001 + eps):
            return False

    k = int(turned)

    return all(abs(u.bbox[k + 2] - v.bbox[k]) <= .49 + eps for u, v in zip(chars, chars[1:]))


def _export_names(
    box: Box, frames: tuple[Box, ...], chars: tuple[Char, ...], labels: tuple[Fragment, ...], message: bool,
) -> bool:
    """세 이름공간의 두 줄씩과 설정 위치, 양쪽 호스트부터 관리 포트까지의 표기를 대조한다."""

    if len(frames) != (16 if message else 14) or len(labels) != 6:
        return False

    item = "Port" if message else "Controller"
    extra = ((1., 219., 108.6, 231.5), (307., 62., 329.9, 86.2), (307., 182., 329.9, 206.4),
             (184., 68., 227.4, 100.2)) if message else (
                 (1., 225., 106.7, 238.2), (280., 61., 301.4, 85.6), (280., 180., 301.4, 204.),
                 (163., 60., 205.6, 92.4))
    regions = frames + extra
    lines = [
        ("Underlying NVM Subsystem", -4, 0), ("Administrating", 2, -5), ("Host", 2, 5), ("Host", 3, 0),
        ("Controller", 4, 0), ("Exported", 5, -5), (item, 5, 5), ("Underlying", 6, -5), (item, 6, 5),
        ("Underlying", 7, -5), (item, 7, 5), ("Exported ", 8, -5), ("Namespace", 8, 5),
    ]

    for pos in (9, 10, 11):
        lines.extend((("Underlying", pos, -5), ("Namespace", pos, 5)))

    lines.extend((("Underlying", 12, -5), (item, 12, 5), ("...", -3, 0), ("...", -2, 0),
                  ("Export", -1, -10), ("NVM", -1, 0), ("Subsystem", -1, 10), ("Configuration", 13, 0)))

    if message:
        lines.extend((("Controller", 14, 0), ("Port", 15, 0)))

    offset = 0

    for index, (text, pos, dy) in enumerate(lines):
        group = chars[offset:offset + len(text)]
        offset += len(text)
        a, b, c, d = regions[pos]
        area = (a + box[0], b + box[1], c + box[0], d + box[1])

        if (not _export_line(group, text, area, dy, pos == 13)
                or 13 <= index < 19 and not any(_printed_label(f, group) for f in labels)):
            return False

    return offset == len(chars)


def exported_subsystem(
    box: Box, title: str, chars: tuple[Char, ...], edges: tuple[Edge, ...], labels: tuple[Fragment, ...],
) -> tuple[Char, ...]:
    """내보낸 하위 시스템 그림이 이름공간 세 개의 표로 잡힌 경우 장치와 연결선을 대조한다."""

    match = re.fullmatch(
        r"Figure [1-9][0-9]{0,3}: Exported NVM Subsystem that utilizes (memory|message)-based controllers ", title,
    )

    if not match:
        return ()

    message = match[1] == "message"
    x, y, z, w = box
    group = tuple(sorted((t for t in chars for a, b, c, d in (t.bbox,)
                          if x <= (a + c) / 2 <= z and y <= (b + d) / 2 <= w), key=lambda t: (len(t.id), t.id)))
    ink = tuple(e for e in edges for a, b, c, d in (e.bbox,)
                if x - 1.25 < c and a < z + 1.25 and y - 1.25 < d and b < w + 1.25)
    frames = _export_frames(message)

    if (len(group) != (236 if message else 246) or not _export_ink(box, ink, frames, message)
            or not _export_names(box, frames, group, labels, message)):
        return ()

    return group


def _setting_frames() -> tuple[Box, ...]:
    """단일 설정, 복수 설정과 제조 기본값 그림에서 글자를 둘러싼 열다섯 상자의 인쇄 순서다."""

    return (
        (143.710, 38.906, 191.419, 62.340),
        (118.590, 87.196, 166.299, 110.630),
        (148.190, 122.706, 195.899, 146.140),
        (199.470, 72.996, 247.888, 96.430),
        (205.790, 131.226, 267.754, 155.370),
        (22.480, 78.744, 75.723, 101.940),
        (24.540, 128.651, 96.980, 152.550),
        (379.740, 69.600, 426.956, 91.860),
        (370.960, 101.745, 436.996, 123.310),
        (295.530, 109.651, 342.707, 131.880),
        (286.870, 141.825, 352.885, 163.370),
        (302.330, 36.770, 349.546, 59.030),
        (295.530, 61.715, 361.566, 83.280),
        (396.770, 146.425, 458.953, 168.750),
        (302.950, 13.040, 350.166, 35.300),
    )


def _setting_ink(
    box: Box, frames: tuple[Box, ...], edges: tuple[Edge, ...], images: tuple[Box, ...],
) -> bool:
    """글자 상자마다 두 개씩 있는 테두리와 내부 이미지, 다섯 곡선 및 제조 기본값 틀을 확인한다."""

    x, y, z, w = box
    tol = .01 + 1e-9

    if (len(frames) != 15 or len(images) != 15 or len(edges) != 144 or abs(z - x - 458.953) > tol
            or abs(w - y - 174) > tol):
        return False

    expected = list(_outlines((270.8, 0., 452.57, 174.)))
    eps = 1e-9

    for frame, image in zip(frames, images):
        a, b, c, d = frame
        left, top, right, bottom = image

        if (not .15 - eps <= left - x - a <= .31 + eps or not .15 - eps <= c - right + x <= .31 + eps
                or not 3.78 - eps <= top - y - b <= 3.93 + eps or not 3.78 - eps <= d - bottom + y <= 3.93 + eps):
            return False

        expected.extend(_outlines(frame) * 2)

    for a, b, c, d in ((102.05, 24., 263.82, 157.5), (0., 35.2, 98.25, 138.23),
                       (366.63, 47.27, 434.61, 113.55), (282.55, 87.33, 350.49, 153.56),
                       (291.2, 7.22, 359.18, 73.5)):
        mx, my = (a + c) / 2, (b + d) / 2
        expected.extend(Edge(q, "other") for q in (
            (a, b, mx, my), (mx, b, c, my), (mx, my, c, d), (a, my, mx, d)))

    local = tuple(Edge((a - x, b - y, c - x, d - y), e.orientation) for e in edges for a, b, c, d in (e.bbox,))

    return _same_ink(local, tuple(expected))


def _setting_names(images: tuple[Box, ...], chars: tuple[Char, ...]) -> bool:
    """설정과 성격을 구분하는 15개 표시가 이미지 안에 공백까지 들어가는지 확인한다."""

    if len(images) != 15 or len(chars) != 144:
        return False

    offset = 0
    eps = 1e-9

    for index, (x, y, z, w) in enumerate(images):
        name = "Personality " if index in (4, 6, 8, 10, 12, 13) else "Setting "
        group = chars[offset:offset + len(name)]
        offset += len(name)
        top = group[0].bbox[1]
        size = 9.024 if index in (2, 6) else 9.

        if ("".join(t.text for t in group) != name or not 1.29 - eps <= top - y <= 1.47 + eps
                or not 7.26 - eps <= group[0].bbox[0] - x <= 13.71 + eps
                or not 6.06 - eps <= z - group[-1].bbox[2] <= 11.28 + eps
                or any(t.rotation != 0 or t.font != "ArialMT" or len(t.text) != 1 or abs(t.size - size) > .001 + eps
                       or abs(b - top) > .001 + eps or abs(d - b - size) > .001 + eps
                       or not x < a < c < z or not y < b < d < w for t in group for a, b, c, d in (t.bbox,))
                or any(abs(u.bbox[2] - v.bbox[0]) > .2 + eps for u, v in zip(group, group[1:]))):
            return False

    return True


def _setting_legend(box: Box, chars: tuple[Char, ...]) -> bool:
    """설정 그림의 배치 공백과 두 줄 범례가 세 사례 아래에 놓이는지 원문 순서로 대조한다."""
    x, y = box[:2]
    parts = (
        (" ", 222.85, -11.718, 225.619), ("  ", 222.85, -.318, 228.379),
        ("  ", -11.176, 11.202, -5.647), (" ", -11.176, 160.512, -8.407),
        (" " * 6 + "Single Setting" + " " * 18 + "Multiple Setting" + " " * 20, -11.176, 184.032, 279.639),
        ("Manufacturing Default ", 312.87, 184.032, 413.469),
        (" " * 15 + "Personality" + " " * 23 + "Personality" + " " * 27, -11.176, 195.552, 279.639),
        (" " * 8 + "Personality ", 312.87, 195.552, 387.309),
    )
    offset = 0
    tol = .001 + 1e-9

    if len(chars) != 209:
        return False

    gaps = {12: 19.307, 38: 12.951, 79: 6.111, 142: 14.031, 188: -2.649}

    for i, (text, left, top, right) in enumerate(parts):
        group = chars[offset:offset + len(text)]
        offset += len(text)
        font = "ArialMT" if i else "Arial-BoldMT"

        if ("".join(t.text for t in group) != text or abs(group[0].bbox[0] - x - left) > tol
                or abs(group[-1].bbox[2] - x - right) > tol or any(
                    t.rotation != 0 or t.font != font or len(t.text) != 1 or abs(t.size - 9.96) > tol
                    or not a < c or abs(b - y - top) > tol or abs(d - b - 9.96) > tol
                    for t in group for a, b, c, d in (t.bbox,))):
            return False

        for j, (u, v) in enumerate(zip(group, group[1:]), offset - len(text) + 1):
            gap = v.bbox[0] - u.bbox[2]

            if abs(gap - gaps.get(j, 0.)) > (tol if j in gaps else .2 + 1e-9):
                return False

    anchors = ((12, 24.82), (19, 55.308), (44, 149.41), (53, 186.68), (80, 312.87), (94, 378.845),
               (117, 30.46), (151, 157.81), (197, 335.07))

    return all(abs(chars[i].bbox[0] - x - left) <= tol for i, left in anchors)


def personality_example(
    box: Box, title: str, chars: tuple[Char, ...], edges: tuple[Edge, ...], images: tuple[Box, ...],
    cells: tuple[tuple[Box | None, ...], ...],
) -> tuple[Char, ...]:
    """두 개의 작은 표처럼 검출된 영역을 세 설정 사례와 각각의 범례에 맞춘다."""

    if (not re.fullmatch(r"Figure [1-9][0-9]{0,3}: Example Personalities and Associated Settings ", title)
            or len(cells) != 2 or any(len(pair) != 2 for pair in cells)):
        return ()

    x, y, z, w = box
    printed = ((302.64, 13.04, 350.866, 36.992), (302.64, 36.992, 350.866, 61.028),
               (396.77, 146.2825, 452.57, 168.75), (452.57, 146.2825, 458.953, 168.75))

    for cell, bounds in zip(cells[0] + cells[1], printed):
        if cell is None:
            return ()

        a, b, c, d = cell

        if any(abs(u - v) > .001 + 1e-9 for u, v in zip((a - x, b - y, c - x, d - y), bounds)):
            return ()

    ink = tuple(e for e in edges for a, b, c, d in (e.bbox,)
                if x - 13 < c and a < z + 2 and y - 14 < d and b < w + 34)
    group = tuple(sorted((t for t in chars for a, b, c, d in (t.bbox,)
                          if x - 13 < (a + c) / 2 < z + 2 and y - 14 < (b + d) / 2 < w + 34),
                         key=lambda t: (len(t.id), t.id)))

    if (not _setting_ink(box, _setting_frames(), ink, images) or not _setting_names(images, group[209:])
            or not _setting_legend(box, group[:209])):
        return ()

    return group


def _creation_axes(box: Box, edges: tuple[Edge, ...], images: tuple[Box, ...]) -> tuple[float, ...]:
    """큐 생성 도해의 두 축을 기준으로 그림자의 위치와 인쇄 범위를 확인한다."""

    if len(edges) not in (5977, 5979, 5985) or len(images) != 2:
        return ()

    x, y, _, w = edges[9].bbox
    z = edges[6].bbox[0]
    eps = 1e-9

    if not 186.6 + eps < z - x < 187.1 - eps or not 276.3 + eps < w - y < 278.6 - eps:
        return ()

    sx, sy = 187 / (z - x), 277 / (w - y)
    framed = len(edges) == 5985
    outer = (-92.94, -1.67, 302.95, 279.60) if framed else (-4.34, 0., 224.10, 277.)
    samples = (outer, (-4.34, 99.63, 192.10, 132.63), (186.15, 142.37, 224.10, 260.87))

    for (a, b, c, d), target in zip((box, *images), samples):
        relative = ((a - x) * sx, (b - y) * sy, (c - x) * sx, (d - y) * sy)

        if any(abs(p - q) > .08 + eps for p, q in zip(relative, target)):
            return ()

    if framed:
        a, b, c, d = edges[10].bbox[0], edges[10].bbox[1], edges[10].bbox[2], edges[11].bbox[1]
        delta = .03 if abs(edges[14].bbox[0] - a - .03) <= eps else .06
        expected = _outlines((a, b, c, d)) + _outlines((a + delta, b + delta, c + delta, d + delta))

        if not _same_ink(edges[10:18], expected) or any(
            abs(p - q) > .07 + eps for p, q in zip(box, (a, b, c, d))
        ):
            return ()

    return x, y, sx, sy


def _creation_links(strokes: tuple[Edge, ...], math: bool) -> bool:
    """큐 생성 그림에 나란한 양쪽 축, 여덟 빗선과 완료 상자 및 오른쪽 괄호가 있는지 확인한다."""

    if len(strokes) != (5979 if math else 5977):
        return False

    lines = ((.245, 168.814, 186.783, 173.894), (0., 148.904, 187., 154.615),
             (.245, 88.447, 186.783, 93.526), (0., 67.737, 187., 73.447),
             (0., 19.989, 187., 25.699), (.464, 39.179, 187., 44.258), (187., 0., 187., 277.),
             (.245, 237.348, 186.783, 242.430), (0., 216.728, 187., 222.440), (0., 0., 0., 277.))
    brace = ((190.701, 242.88, 219.274, 253.679), (219.274, 156.485, 219.274, 242.88),
             (190.701, 145.685, 219.274, 156.485))
    kinds = tuple(t.orientation for t in strokes)
    h, v = kinds.count("h"), kinds.count("v")

    if kinds.count("other") + h + v != len(kinds) or kinds[:10] != ("v",) * 10:
        return False

    if math:
        frames = _outlines((.057, 102.908, 187., 125.806)) + _outlines((-.015, 102.980, 187., 125.806))

        if (h, v) != (131, 378) or not _same_ink(strokes[10:18], frames):
            return False
    else:
        if (h, v) not in ((0, 10), (202, 10), (0, 430)):
            return False

        panel = _sequence_panel((0., 102.93, 186.995, 125.775))
        directions = ("h" if h else "other", "v" if v > 10 else "other")

        if kinds[10:18] != directions * 4 or any(
            abs(p - q) > .01 + 1e-9 for t, box in zip(strokes[10:18], panel * 2) for p, q in zip(t.bbox, box)
        ):
            return False

    if kinds[-3:] != ("other", "v" if v > 10 else "other", "other"):
        return False

    return all(abs(p - q) <= .04 + 1e-9 for t, box in zip(strokes[:10] + strokes[-3:], lines + brace)
               for p, q in zip(t.bbox, box))


def _creation_messages(strokes: tuple[Edge, ...], math: bool) -> bool:
    """여덟 빗선마다 화살촉과 선 위의 윤곽선 글자가 함께 있는지 확인한다."""
    counts = (392, 1145, 689, 650, 701, 885, 392, 1086)
    marks = ((76.110, 156.555, 110.921, 167.354), (35.504, 136.965, 151.492, 147.764),
             (60.069, 76.187, 126.958, 86.987), (58.758, 55.798, 128.234, 66.597),
             (59.741, 8.049, 127.255, 18.849), (51.347, 26.919, 136.105, 37.719),
             (76.110, 225.089, 110.921, 235.888), (37.090, 204.785, 149.905, 215.585))

    if len(strokes) != (5979 if math else 5977):
        return False

    start = 18

    for i, (size, label) in enumerate(zip(counts, marks)):
        a, _, c, d = strokes[i if i < 6 else i + 1].bbox
        stop = start + 2 + size + int(math and i in (1, 7))
        first, second = strokes[start:start + 2]
        ink = strokes[start + 2:stop]
        start = stop

        if i in (0, 2, 5, 6):
            heads = ((a, d - 2.95, a + 5.478, d), (a, d, a + 5.629, d + 2.65))
        else:
            heads = ((c - 5.645, d, c, d + 2.63), (c - 5.476, d - 2.97, c, d))

        if any(t.orientation != "other" or any(abs(p - q) > .03 + 1e-9 for p, q in zip(t.bbox, bounds))
               for t, bounds in zip((first, second), heads)):
            return False

        outer = (min(t.bbox[0] for t in ink), min(t.bbox[1] for t in ink),
                 max(t.bbox[2] for t in ink), max(t.bbox[3] for t in ink))

        if any(abs(p - q) > .08 + 1e-9 for p, q in zip(outer, label)):
            return False

    return start == len(strokes) - 3


def _creation_labels(chars: tuple[Char, ...], units: tuple[float, ...], math: bool) -> bool:
    """두 축 좌우의 이름과 설명, 완료 표시와 수식 위치의 실제 문자를 확인한다."""

    if len(chars) != 89 or len(units) != 4:
        return False

    x, y, sx, sy = units
    labels = ("ADMIN OR I/O QUEUE CREATED", "HOST", "CONTROLLER", "⋮" if math else " ",
              "Controller ID and ", "AUTHREQ returned", "If AUTHREQ ≠ 0" if math else "If AUTHREQ   0")
    normal = ((35.593, 110.607, 151.937), (-31.004, 262.610, -8.339), (194.253, 262.610, 248.979),
              (92.144, 183.050, 97.713), (-78.849, 82.896, -7.316), (-83.388, 94.915, -5.125),
              (227.320, 195.174, 283.450))
    dotted = ((35.361, 110.874, 151.644), (-31.117, 262.888, -8.471), (193.740, 262.888, 248.290),
              (91.803, 222.948, 97.357), (-78.870, 83.267, -7.491), (-83.397, 95.270, -5.389),
              (226.728, 195.222, 282.759))
    heights = (9., 9.75, 18.) if math else (9.025, 9.774, 18.05)
    tol = .01 + 1e-9
    offset = 0

    for i, (label, (a, b, c)) in enumerate(zip(labels, dotted if math else normal)):
        part = chars[offset:offset + len(label)]
        offset += len(label)
        size = heights[0 if i in (0, 6) else 2 if i == 3 else 1]
        font = "Calibri-Bold" if i in (1, 2) else "CambriaMath" if i == 3 else "Calibri"

        if ("".join(t.text for t in part) != label or abs((part[0].bbox[0] - x) * sx - a) > tol
                or abs((part[-1].bbox[2] - x) * sx - c) > tol
                or any(len(t.text) != 1 or t.rotation != 0 or t.font.split("+")[-1] != font or r <= p
                       or abs((q - y) * sy - b) > tol or abs(t.size * sy - size) > tol
                       or abs(s - q - t.size) > .001 + 1e-9 for t in part for p, q, r, s in (t.bbox,))
                or any(abs(v.bbox[0] - u.bbox[2]) * sx > .64 + 1e-9 for u, v in zip(part, part[1:]))):
            return False

    return offset == len(chars)


def queue_creation(
    box: Box, title: str, chars: tuple[Char, ...], edges: tuple[Edge, ...], images: tuple[Box, ...],
) -> tuple[Char, ...]:
    """큐 생성 순서도에서 두 축 좌우의 이름과 설명을 포함할 때의 모든 원문 문자를 돌려준다."""

    if not re.fullmatch(r"Figure [1-9][0-9]{0,3}: Queue Creation Flow ", title):
        return ()

    left, top, right, bottom = box
    ink = tuple(t for t in edges for a, b, c, d in (t.bbox,)
                if left - 85 < c and a < right + 65 and top - 2 < d and b < bottom + 2)
    units = _creation_axes(box, ink, images)

    if not units:
        return ()

    x, y, sx, sy = units
    math = len(ink) == 5979
    group = tuple(sorted((t for t in chars for a, b, c, d in (t.bbox,)
                          if -85 < ((a + c) / 2 - x) * sx < 285 and top - 2 < (b + d) / 2 < bottom + 2),
                         key=lambda t: (len(t.id), t.id)))

    if not _creation_labels(group, units, math):
        return ()

    inner = ink[:10] + ink[18:] if len(ink) == 5985 else ink
    strokes = tuple(Edge(((a - x) * sx, (b - y) * sy, (c - x) * sx, (d - y) * sy), t.orientation)
                    for t in inner for a, b, c, d in (t.bbox,))

    if _creation_links(strokes, math) and _creation_messages(strokes, math):
        return group

    return ()


def _placement_frames(edges: tuple[Edge, ...]) -> bool:
    """배치 그림의 내구성 그룹 안팎에 반복되는 상자와 마지막 설명의 테두리를 대조한다."""
    boxes = [
        (28, (0, 94.515, 465.568, 348.045)), (36, (259.164, 209.712, 302.243, 344.816)),
        (60, (183.506, 209.712, 226.584, 344.816)), (87, (327.556, 209.712, 370.635, 344.816)),
        (119, (411.783, 209.712, 462.777, 344.816)), (208, (172.037, 172.913, 419.696, 189.807)),
        (240, (0.089, 0, 127.176, 81.174)), (248, (3.347, 14.641, 123.74, 29.467)),
        (256, (3.347, 36.969, 123.74, 71.997)), (264, (7.557, 50.498, 58.552, 68.846)),
        (272, (56.805, 50.498, 117.046, 68.846)), (280, (5.109, 132.214, 112.205, 240.298)),
        (288, (46.943, 175.581, 107.184, 188.924)), (296, (46.943, 193.194, 107.184, 206.538)),
        (304, (46.943, 220.816, 107.184, 234.16)), (321, (162.235, 147.997, 409.894, 164.891)),
        (332, (151.637, 112.866, 399.296, 129.76)), (346, (2.789, 268.882, 129.876, 317.123)),
    ]
    rows = (216.212, 241.402, 268.090, 303.118)
    groups = ((189.723, 188.615, (162, 68, 76, 170)), (265.382, 264.266, (44, 154, 52, 178)),
              (333.774, 332.658, (95, 103, 111, 197)), (420.789, 419.673, (127, 135, 143, 186)))

    for start, end, positions in groups:
        for i, (y, index) in enumerate(zip(rows, positions)):
            x = start if i < 3 else end
            boxes.append((index, (x, y, x + 32.866, y + 18.348)))

    for i, (x, y, z, w) in boxes:
        sides = (Edge((x, w, z, w), "h"), Edge((z, y, z, w), "other"),
                 Edge((x, y, z, y), "h"), Edge((x, y, x, w), "other"))
        actual = edges[i:i + 4]

        if len(actual) != 4 or i != 346 and actual != edges[i + 4:i + 8]:
            return False

        for edge, wanted in zip(actual, sides):
            if edge.orientation != wanted.orientation or any(
                abs(a - b) > .002 + 1e-9 for a, b in zip(edge.bbox, wanted.bbox)
            ):
                return False

    return True


def _placement_links(edges: tuple[Edge, ...]) -> bool:
    """세 핸들에서 각 회수 단위로 이어지는 꺾은선과 이름공간 아래의 괄호를 확인한다."""
    drawing = edges[:28] + edges[340:346]
    bounds = (
        (177.087, 181.356, 177.132, 225.56), (177.132, 225.412, 187.782, 225.56),
        (252.277, 188.027, 252.329, 250.58), (252.329, 250.58, 263.433, 250.58),
        (322.321, 183.439, 322.321, 312.291), (322.321, 312.291, 330.717, 312.291),
        (408.495, 181.356, 408.495, 277.264), (408.495, 277.264, 418.841, 277.264),
        (168.371, 312.291, 186.666, 312.291), (245.264, 158.004, 245.264, 224.515),
        (245.264, 224.515, 263.56, 224.515), (315.627, 154.668, 315.627, 250.58),
        (315.627, 250.58, 331.825, 250.58), (402.568, 154.668, 402.642, 225.382),
        (402.642, 225.382, 418.841, 225.382), (158.249, 277.105, 187.782, 277.254),
        (238.474, 312.295, 262.325, 312.346), (309.425, 225.405, 331.825, 225.612),
        (397.161, 312.304, 417.732, 312.438), (107.185, 158.649, 157.535, 182.253),
        (107.185, 134.134, 148.863, 199.866), (107.185, 184.365, 167.806, 227.488),
        (158.249, 124.067, 158.249, 277.105), (168.371, 159.257, 168.371, 312.291),
        (28.614, 68.846, 86.926, 143.993), (238.474, 125.231, 238.474, 312.346),
        (397.161, 125.327, 397.161, 312.438), (308.629, 127.981, 309.425, 225.612),
        (18.965, 245.524, 28.335, 256.199), (28.335, 256.199, 65.819, 256.199),
        (65.819, 256.199, 65.819, 266.874), (65.819, 256.199, 65.819, 266.874),
        (65.819, 256.199, 103.303, 256.199), (103.303, 245.524, 112.674, 256.199),
    )
    directions = ("v",) * 3 + ("h",) + ("v", "h") * 2 + ("h",) + ("v", "h") * 3
    directions += ("v",) * 13 + ("other", "h", "other", "other", "h", "other")

    return (len(drawing) == len(bounds) and all(
        edge.orientation == direction and all(abs(a - b) <= .001 + 1e-9 for a, b in zip(edge.bbox, box))
        for edge, direction, box in zip(drawing, directions, bounds)
    ))


def _placement_heads(edges: tuple[Edge, ...]) -> bool:
    """네 그룹으로 들어가는 열두 화살촉과 위쪽의 비스듬한 네 화살촉을 확인한다."""

    if len(edges) != 350:
        return False

    ends = ((84, 162), (151, 154), (194, 197), (205, 143), (216, 170), (219, 44),
            (222, 103), (225, 127), (228, 76), (231, 178), (234, 95), (237, 186))
    triangles = [
        (312, (162.235, 156.447), (155.601, 156.284), (158.130, 161.637)),
        (315, (151.637, 129.760), (145.955, 133.177), (150.975, 136.335)),
        (318, (172.037, 181.356), (165.478, 182.386), (168.929, 187.197)),
        (329, (25.658, 147.804), (30.558, 145.454), (26.710, 142.488)),
    ]

    for i, target in ends:
        x, w = edges[target].bbox[:2]
        y = (w + edges[target + 2].bbox[1]) / 2

        if i == 219:
            x += .126
            y -= .871

        triangles.append((i, (x, y), (x - 2.432, y - 2.424), (x - 2.432, y + 2.424)))

    for i, tip, upper, lower in triangles:
        tol = (.001 if i >= 312 else .04) + 1e-9
        links = ((tip, upper), (tip, lower), (upper, lower))

        for edge, ((x, y), (u, v)) in zip(edges[i:i + 3], links):
            bounds = min(x, u), min(y, v), max(x, u), max(y, v)

            if edge.orientation != "other" or any(abs(a - b) > tol for a, b in zip(edge.bbox, bounds)):
                return False

    return True


def _placement_grid(edges: tuple[Edge, ...], cells: tuple[Box | None, ...]) -> bool:
    """세로 연결선과 핸들 사이에서만 격자처럼 검출되는 열일곱 영역을 대조한다."""

    if len(edges) != 350 or len(cells) != 17 or None in cells:
        return False

    lefts = [edges[i].bbox[0] for i in (25, 27, 26)]
    top = 130.987
    middle, lower = edges[323].bbox[1], edges[321].bbox[1]
    split, bottom = 174.247, 189.366
    shallow = (edges[10].bbox[1] + edges[14].bbox[1]) / 2
    parts = []

    for i, left in enumerate(lefts):
        inner = edges[9 + 2 * i].bbox[0]
        last = edges[2 + 2 * i].bbox[0]
        end = edges[3].bbox[1] if i == 1 else shallow

        if i < 2:
            right = lefts[i + 1]
            parts.extend(((left, top, right, middle), (left, middle, right, lower)))

        parts.extend(((left, lower, inner, split), (left, split, inner, bottom)))

        if i < 2:
            parts.extend(((inner, lower, right, split), (inner, split, right, bottom)))

        parts.append((inner, bottom, last, end))

    return all(abs(a - b) <= .001 + 1e-9 for actual, box in zip(cells, parts) for a, b in zip(actual, box))


def _placement_labels() -> tuple[tuple[int, str, float, float], ...]:
    """명령과 그룹, 회수 단위에 인쇄된 표기를 원문 순서의 시작 번호와 위치로 나타낸다."""
    labels = [
        (0, "Endurance Group", 399.244, 98.707), (15, "Reclaim ", 268.87, 325.579),
        (23, "Group 1", 268.535, 334.507), (54, "...", 277.408, 290.987), (57, "Reclaim ", 193.122, 325.579),
        (65, "Group 0", 192.787, 334.507), (96, "...", 201.652, 290.987), (99, "Reclaim ", 337.351, 325.579),
        (107, "Group 2", 337.017, 334.507), (150, "...", 345.859, 290.987),
        (153, "Reclaim Group ", 415.271, 325.579), (167, "NRG-1", 427.75, 334.507), (208, "...", 432.993, 290.987),
        (211, "...", 382.435, 261.774), (286, "Reclaim Unit Handle 0", 262.474, 178.189),
        (307, "...", 288.913, 132.385), (310, "I/O write command", 33.836, 3.958),
        (327, "NSID: Namespace A", 6.077, 18.621), (344, "DSPEC (i.e, Placement Identifer)", 6.077, 40.986),
        (376, "Reclaim Group ", 10.558, 51.847), (390, "Identifier", 18.887, 60.765),
        (400, "Placement ", 70.762, 51.847), (410, "Handle", 76.038, 60.765), (416, "Namespace A", 67.843, 136.408),
        (427, "Placement ", 10.334, 154.217), (437, "Handle", 15.094, 162.252), (443, "1", 75.019, 179.82),
        (444, "0", 24.149, 177.531), (445, "NRUH-1", 64.738, 197.464), (451, "1", 24.149, 195.175),
        (452, "0", 75.019, 225.129), (453, "X", 24.316, 222.841), (454, "...", 75.183, 207.236),
        (457, "Reclaim Unit Handle 1", 252.657, 153.258), (478, "Reclaim Unit ", 58.974, 154.217),
        (491, "Handle Identifier", 53.284, 162.252), (508, "Reclaim Unit Handle NRUH-1", 231.78, 118.06),
    ]
    units = ((194.237, (226, 72, 84, 238)), (269.985, (30, 214, 42, 250)),
             (338.467, (114, 126, 138, 274)), (425.571, (172, 184, 196, 262)))
    positions = ((217.827, 226.746), (243.083, 252.001), (269.795, 278.709), (304.877, 313.792))

    for start, indexes in units:
        for row, (index, (top, bottom)) in enumerate(zip(indexes, positions)):
            x = start if row < 3 else start - 1.115
            labels.extend(((index, "Reclaim ", x, top), (index + 8, "Unit", x + 5.466, bottom)))

    return tuple(sorted(labels))


def _placement_names(box: Box, chars: tuple[Char, ...]) -> bool:
    """모든 배치 표기와 독립 설명 네 줄이 같은 도해의 안쪽에 있는지 확인한다."""
    x, y, z, w = box

    if len(chars) != 663:
        return False

    italic = set(range(167, 172)) | set(range(445, 451)) | {453} | set(range(528, 534))

    for i, t in enumerate(chars):
        a, b, c, d = t.bbox
        font = "Calibri-Italic" if i in italic else "Calibri"

        if (t.rotation != 0 or t.font.split("+")[-1] != font or len(t.text) != 1 or not t.text.isprintable()
                or not x < a < c < z or not y < b < d < w or abs(d - b - t.size) > .001 + 1e-9
                or not 1.5 - 1e-9 <= c - a <= 6.2 + 1e-9):
            return False

    labels = _placement_labels()
    paragraph = ((534, 574, 6.467, 276.652), (574, 606, 7.229, 285.580),
                 (606, 637, 19.743, 294.494), (637, 663, 24.075, 303.376))
    parts = [(i, i + len(label), left, top) for i, label, left, top in labels]
    parts.extend(paragraph)
    fine = (427, 437, 478, 491)
    large = (0, 54, 96, 150, 208, 211, 307, 444, 451, 453, 454)
    tol = .01 + 1e-9

    for i, end, left, top in parts:
        group = chars[i:end]
        size = 6.681 if i in fine else 8.905 if i in large else 7.237

        if (abs(group[0].bbox[0] - x - left) > tol or any(abs(t.bbox[1] - y - top) > tol
                                                        or abs(t.size - size) > tol for t in group)
                or any(abs(b.bbox[0] - a.bbox[2]) > .64 + 1e-9 for a, b in zip(group, group[1:]))
                or i >= 534 and group[-1].bbox[2] > x + 129.876):
            return False

    text = "".join(t.text for t in chars)

    return (all(text.startswith(label, i) for i, label, _, _ in labels)
            and text[534:].startswith("The number of entries ") and text.endswith("specification."))


def placement_model(
    box: Box, title: str, chars: tuple[Char, ...], edges: tuple[Edge, ...], cells: tuple[Box | None, ...],
) -> tuple[Char, ...]:
    """한 배치 그림의 연결선이 표로도 잡힌 경우 해당 도해 안의 실제 문자만 반환한다."""
    x, y, z, w = box
    tol = .001 + 1e-9

    if (not re.fullmatch(r"Figure [1-9][0-9]{0,3}: Flexible Data Placement Model ", title)
            or abs(z - x - 465.568) > tol or abs(w - y - 348.045) > tol):
        return ()

    ink = tuple(Edge((a - x, b - y, c - x, d - y), t.orientation) for t in edges for a, b, c, d in (t.bbox,)
                if x - 1.25 < c and a < z + 1.25 and y - 1.25 < d and b < w + 1.25)
    grid = tuple((a - x, b - y, c - x, d - y) for cell in cells if cell for a, b, c, d in (cell,))

    if (len(ink) != 350 or len(grid) != len(cells) or not _placement_frames(ink)
            or not _placement_links(ink) or not _placement_heads(ink) or not _placement_grid(ink, grid)):
        return ()

    group = tuple(sorted((t for t in chars for a, b, c, d in (t.bbox,)
                          if x < (a + c) / 2 < z and y < (b + d) / 2 < w), key=lambda t: (len(t.id), t.id)))

    return group if _placement_names(box, group) else ()
