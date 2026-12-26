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
