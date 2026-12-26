"""NVM 명령 집합의 도해에서 표제와 글자·획의 실제 범위를 대조한다."""

from __future__ import annotations

import re

from spec_parser.types import Box, Edge, Fragment, LayoutPage, Line, TextMap


def _printed_block(page: LayoutPage, lines: tuple[Line, ...], excluded: set[str]) -> bool:
    """그림의 한 인쇄 묶음이 같은 쪽의 연속된 원문을 한 번씩 쓰는지 대조한다."""

    numbers = []
    prefix = f"p{page.number}:c"

    for line in lines:
        chars = line.chars
        part = line.fragment
        ids = tuple(c.id for c in chars)

        if (not chars or line.rotation != 0 or line.text != part.raw_text or part.role != "content"
                or not line.text.strip() or part.page != page.number or part.rotation != 0 or ids != part.char_ids
                or part.bbox != line.bbox or line.text != "".join(c.text for c in chars)
                or any(c.id in excluded or len(c.text) != 1 or c.rotation != 0 or c.size <= 0
                       or c.bbox[0] >= c.bbox[2] or c.bbox[1] >= c.bbox[3] for c in chars)
                or line.maps != tuple(TextMap("text", i, i + 1, 0, i, i + 1, False) for i in range(len(line.text)))
                or not re.fullmatch(prefix + r"[0-9]{1,19}", ids[0])):
            return False

        first = int(ids[0][len(prefix):])

        if (ids != tuple(prefix + str(i) for i in range(first, first + len(ids)))
                or any(a.bbox[0] >= b.bbox[0] for a, b in zip(chars, chars[1:]))
                or line.bbox != (min(c.bbox[0] for c in chars), min(c.bbox[1] for c in chars),
                                 max(c.bbox[2] for c in chars), max(c.bbox[3] for c in chars))):
            return False

        numbers.extend(range(first, first + len(ids)))

    return bool(numbers) and len(set(numbers)) == len(numbers) == max(numbers) - min(numbers) + 1


def _atomic_brace(edges: tuple[Edge, ...], span: Box, above: bool) -> bool:
    """구간의 양끝에 걸치고 두 겹의 가운데 획이 바깥을 향하는 여섯 획 괄호를 확인한다."""

    if len(edges) != 6 or any(e.orientation != "other" for e in edges):
        return False

    parts = [e.bbox for e in reversed(edges)] if above else [e.bbox for e in edges]
    x, y, z, w = span
    left, right = parts[0][0], parts[-1][2]
    mid = (left + right) / 2
    inset = (right - left) / 10
    base = parts[1][1]
    eps = 1e-9

    if (z - x < 85 - eps or max(abs(x - left), abs(z - right)) > (0.05 if above else 1.25) + eps
            or not (32 + eps < base - y < 34 - eps if above else 13 + eps < base - w < 15 - eps)):
        return False

    low, high = (base, base + 12) if above else (base - 12, base)
    stem = (mid, base - 12, mid, base) if above else (mid, base, mid, base + 12)
    expected = ((left, low, left + inset, high), (left + inset, base, mid, base), stem, stem,
                (mid, base, right - inset, base), (right - inset, low, right, high))

    return all(abs(a - b) < .05 - eps for part, target in zip(parts, expected) for a, b in zip(part, target))


def _atomic_bars(edges: tuple[Edge, ...], guides: tuple[float, ...], top: float) -> tuple[Box, ...]:
    """경계 둘을 공유하는 위쪽 세 막대와 그 아래의 긴 막대에 각각 그린 두 직사각형을 대조한다."""

    if len(guides) != 4 or len(edges) != 32 or any(e.orientation != "other" for e in edges):
        return ()

    boxes = []
    eps = 1e-9

    for i in range(0, len(edges), 4):
        parts = tuple(e.bbox for e in edges[i:i + 4])
        a, b, c, d = parts[2][0], parts[2][1], parts[0][2], parts[0][3]
        frame = ((a, d, c, d), (c, b, c, d), (a, b, c, b), (a, b, a, d))

        if (not 16 + eps < d - b < 17 - eps or a >= c
                or any(abs(x - y) > .001 + eps for p, q in zip(parts, frame) for x, y in zip(p, q))):
            return ()

        boxes.append((a, b, c, d))

    for i, (first, second) in enumerate(zip(boxes[::2], boxes[1::2])):
        # 왼쪽 막대의 두 번째 사각형 오른쪽만 다음 막대의 밑으로 들어간다.
        for j, (x, y) in enumerate(zip(first, second)):
            if not (2 + eps < y - x < 2.25 - eps if (i, j) == (0, 2) else abs(x - y) <= .05 + eps):
                return ()

    first, middle, last, whole = boxes[::2]

    if (not 40 + eps < first[0] - guides[0] < 42 - eps
            or not 36 + eps < guides[3] - last[2] < 37 - eps
            or max(abs(first[2] - guides[1]), abs(middle[0] - guides[1]), abs(middle[2] - guides[2]),
                   abs(last[0] - guides[2]), abs(whole[0] - first[0])) > .05 + eps
            or not .9 + eps < last[2] - whole[2] < 1.1 - eps or not 62 + eps < first[1] - top < 64 - eps
            or any(abs(p[j] - first[j]) > .001 + eps for p in (middle, last) for j in (1, 3))
            or not 3 + eps < whole[1] - first[3] < 4 - eps):
        return ()

    return first, middle, last, whole


def _atomic_labels(
    lines: tuple[Line, ...], guides: tuple[float, ...], bars: tuple[Box, ...], top: float,
) -> bool:
    """원자성 도해의 아홉 줄 묶음을 각 세로 경계와 쓰기 폭, 괄호 위치에 맞춘다."""

    if (len(lines) != 29 or len(guides) != 4 or len(bars) != 4 or any(
        line.caption or line.bold or not re.fullmatch(r"(?:[A-Z]{6}\+)?Calibri", c.font)
        for line in lines for c in line.chars
    )):
        return False

    eps = 1e-9
    centers = tuple((a + c) / 2 for a, _, c, _ in bars)
    spans = tuple((a + b) / 2 for a, b in zip(guides, guides[1:]))
    labels = (
        (guides, ("NABO Alignment",) * 4, -29, 10),
        (guides, ("(LBA = Offset)",) + tuple(f"(LBA = Offset + {i}*Size)" for i in range(1, 4)), -17, 10),
        (spans, ("NABSN/NABSPF Size",) * 3, 10, 10),
        (centers[:3], ("Write A", "Write B", "Write C"), 68, 8),
        (centers[3:], ("Write D",), 88, 8),
        (centers[:3], ("Atomic LBA ",) * 3, 128, 10),
        (centers[:3], ("Subrange 0", "Subrange 1", "Subrange 2"), 140, 10),
        (guides, ("Namespace Atomic ",) * 4, 183, 8),
        (guides, ("Boundary N - 1", "Boundary N", "Boundary N+1", "Boundary N+2"), 193, 8),
    )

    for marks, names, offset, size in labels:
        group = sorted((line for line in lines if abs(line.bbox[1] - top - offset) < 2.5 - eps),
                       key=lambda line: line.bbox[0])

        if tuple(line.text for line in group) != names:
            return False

        for line, center in zip(group, marks):
            a, b, c, d = line.bbox

            if (abs((a + c) / 2 - center) > 9 + eps or abs(line.size - size) > .2 + eps
                    or abs(d - b - size) > .2 + eps
                    or any(abs(ch.size - size) > .2 + eps for ch in line.chars)):
                return False

    return all(any(line.text == "Write " + name and a < line.bbox[0] < line.bbox[2] < c
                   and b < line.bbox[1] < line.bbox[3] < d for line in lines)
               for name, (a, b, c, d) in zip("ABCD", bars))


def atomic_region(
    page: LayoutPage, title: Line, frame: Box, labels: tuple[Fragment, ...], excluded: set[str],
) -> Box | None:
    """표로도 검출된 하위 구간 이름이 포함되는 쓰기 원자성 도해의 범위를 구한다."""

    x, y, z, w = frame
    eps = 1e-9

    if (page.failed or not title.caption or not title.bold or title not in page.lines
            or not re.fullmatch(r"Figure [1-9][0-9]{0,3}: Multiple Atomicity Example ", title.text)
            or not 40 + eps < y - title.bbox[3] < 45 - eps or not x < title.bbox[0] < title.bbox[2] < z
            or not _printed_block(page, (title,), excluded)):
        return None

    top = title.bbox[3]
    bottom = w + 26
    lines = tuple(line for line in page.lines if line.bbox[1] < bottom and top < line.bbox[3] and line.text.strip())
    edges = tuple(e for e in page.edges if e.bbox[1] < bottom and top < e.bbox[3])

    if (len(lines) != 29 or len(labels) != 6 or not _printed_block(page, lines, excluded)
            or labels != tuple(line.fragment for line in lines if line.text.startswith(("Atomic LBA ", "Subrange ")))
            or any(t.bbox[1] < bottom and top < t.bbox[3] for t in (*page.image_boxes, *page.table_candidates))
            or not _atomic_strokes(frame, edges, lines)):
        return None

    a = min(line.bbox[0] for line in lines) - 2
    b = min(line.bbox[1] for line in lines) - 2
    c = max(line.bbox[2] for line in lines) + 2
    d = max(line.bbox[3] for line in lines) + 2

    if (not 0 < a < x < z < c < page.width or not top < b < y < w < d <= bottom < page.height
            or any(a < line.bbox[2] and line.bbox[0] < c and b < line.bbox[3] and line.bbox[1] < d
                   and not line.text.strip() for line in page.lines)):
        return None

    return a, b, c, d


def _atomic_strokes(frame: Box, edges: tuple[Edge, ...], lines: tuple[Line, ...]) -> bool:
    """네 세로선·여섯 괄호·막대와 그 안팎에 배치한 원문을 대조한다."""

    if (len(edges) != 72 or any(e.orientation != "v" for e in edges[:4])
            or any(e.orientation != "other" for e in edges[4:])):
        return False

    x, y, z, w = frame
    eps = 1e-9
    sides = sorted(e.bbox for e in edges[:4])
    guides = tuple(a for a, _, _, _ in sides)

    if (not 178 + eps < w - y < 180 - eps
            or abs(x - guides[0]) > .001 + eps or abs(z - guides[-1]) > .001 + eps
            or any(not 126 + eps < b - a < 131 - eps for a, b in zip(guides, guides[1:]))
            or any(max(abs(a - c), abs(y - b), abs(w - d)) > .001 + eps for a, b, c, d in sides)):
        return False

    bars = _atomic_bars(edges[30:54] + edges[4:12], guides, y)

    if not bars:
        return False

    for i, (a, _, c, _) in enumerate(bars[:3]):
        span = (guides[i], y, guides[i + 1], w)
        write = (a, bars[i][1], c, bars[3][3])

        if (not _atomic_brace(edges[12 + 6 * i:18 + 6 * i], span, True)
                or not _atomic_brace(edges[54 + 6 * i:60 + 6 * i], write, False)):
            return False

    return _atomic_labels(lines, guides, bars, y)
