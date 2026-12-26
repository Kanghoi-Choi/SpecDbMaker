"""NVMe Base의 도해와 인쇄 표식의 관계를 확인한다."""

from __future__ import annotations

import re

from spec_parser.types import Box, Char, Edge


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
