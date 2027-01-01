"""NVM 명령 집합의 도해에서 표제와 글자·획의 실제 범위를 대조한다."""

from __future__ import annotations

import hashlib
import re
from collections import Counter

from spec_parser.types import (
    Box, Char, Edge, Element, Fragment, ImageBox, LayoutPage, Line, TableCandidate, TextContent, TextMap,
)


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


def _match_strokes(edges: tuple[Edge, ...], expected: tuple[Box, ...], tolerance: float) -> bool:
    """방향 분류에 영향을 주는 미세한 기울기와 무관하게 순서대로 각 선의 외곽을 대조한다."""

    return (bool(edges) and len(edges) == len(expected) and tolerance >= 0
            and all(abs(a - b) <= tolerance + 1e-9 for edge, box in zip(edges, expected)
                    for a, b in zip(edge.bbox, box)))


def _logical_blocks(edges: tuple[Edge, ...], tables: tuple[TableCandidate, ...]) -> Box | None:
    """여덟 논리 블록 테두리와 가운데 겹선을 확인하고 표 후보도 이 범위의 눈금인지 대조한다."""

    if len(edges) != 405 or len(tables) > 1:
        return None

    sides = tuple(sorted(edges[:8], key=lambda e: e.bbox[0]))
    x, y, _, w = sides[0].bbox
    z = sides[-1].bbox[0]
    width = (z - x) / 8
    stops = tuple(x + i * width for i in range(9) if i != 4)
    half = (x + z) / 2
    frame = ((x, w, z, w), (z, y, z, w), (x, y, z, y), (x, y, x, w))
    a, c = half - 1.3, half + 1.3
    center = ((a, w, c, w), (c, y, c, w), (a, y, c, y), (a, y, a, w))

    if (abs(width - 45.7) > .1 + 1e-9 or abs(w - y - 26) > .1 + 1e-9
            or not _match_strokes(sides, tuple((v, y, v, w) for v in stops), .02)
            or not _match_strokes(edges[77:89], frame * 2 + center, .02)):
        return None

    if tables:
        table = tables[0]

        if (len(table.cells) != 7 or None in table.cells
                or max(abs(p - q) for p, q in zip(table.bbox, (x, y, z, w))) > 1 + 1e-9
                or (table.cells[0][0], table.cells[-1][2]) != table.bbox[::2]
                or any(cell[1::2] != table.bbox[1::2] for cell in table.cells)
                or any(p[2] != q[0] for p, q in zip(table.cells, table.cells[1:]))):
            return None

        for cell, left, right in zip(table.cells, stops, stops[1:]):
            if max(abs(p - q) for p, q in zip(cell, (left, y, right, w))) > 1 + 1e-9:
                return None

    return x, y, z, w


def _namespace_scale(edges: tuple[Edge, ...], blocks: Box, top: float) -> bool:
    """네임스페이스에서 눈금까지, 눈금에서 여덟 블록까지의 확대선과 구간 상자를 대조한다."""

    if len(edges) != 405:
        return False

    x, y, z, _ = blocks
    ticks = tuple(sorted(edges[8:49], key=lambda e: e.bbox[0]))
    left, level = ticks[0].bbox[:2]
    right = ticks[-1].bbox[0]
    step = (right - left) / 40
    bottom = level + 38.24
    marks = tuple(left + step * i for i in range(41))
    a, b, c, _ = edges[61].bbox
    d = top + 24.88
    links = ((x, bottom, marks[8], y), (marks[10], bottom, z, y),
             (left, d - .86, a + .86, level), (c - .86, d - .86, right, level))

    if (abs(step - 9.63) > .02 + 1e-9 or abs(level - top - 70.33) > .05 + 1e-9
            or abs(y - bottom - 74.7) > .05 + 1e-9 or abs(c - a - 110.5) > .2 + 1e-9
            or abs(b - top) > .001 + 1e-9 or not _match_strokes(edges[49:53], links, .125)
            or not _match_strokes(ticks, tuple((v, level, v, level + 6.76) for v in marks), .02)):
        return False

    for i, (start, stop) in enumerate(((0, 40), (8, 10), (18, 20), (20, 22), (33, 35), (31, 33), (29, 31))):
        p = 73 if i == 0 else 85 + i * 12
        u, v = marks[start] - .86, marks[stop] + .86
        h, k = level - .86, bottom + .86
        frame = ((u, h, v, h), (v, h, v, k), (u, k, v, k), (u, h, u, k))

        if not _match_strokes(edges[p:p + 4], frame, .25):
            return False

    return _match_strokes(edges[61:65], ((a, top, c, top), (c, top, c, d), (a, d, c, d), (a, top, a, d)), .02)


def _setting_braces(edges: tuple[Edge, ...], images: tuple[ImageBox, ...], lines: tuple[Line, ...]) -> bool:
    """확대도에 찍힌 네 괄호와 각각의 그림 배경 및 옆 이름을 대조한다."""

    if (len(edges) != 405 or len(images) != len({i.id for i in images}) or len(images) != 4 or len(lines) != 5):
        return False

    eps = 1e-9
    positions = ((161, 2, 19.4, 16.7), (383, 3, 44.85, 28.85), (389, 4, 364, 14.73), (395, 1, 9.05, 14))
    used = set()

    for offset, row, width, height in positions:
        parts = tuple(e.bbox for e in edges[offset:offset + 6])
        a, c = parts[0][0], parts[-1][2]
        b, d = min(p[1] for p in parts), max(p[3] for p in parts)
        mid = (a + c) / 2
        base = (b + d) / 2
        above = row in (1, 3)
        tip = b if above else d
        start = d if above else b
        u, v = (b, base) if above else (base, d)
        l, r = parts[1][0], parts[4][2]
        m, n = parts[2][0], parts[3][2]
        expected = ((a, min(start, base), l, max(start, base)), (l, base, m, base), (m, u, mid, v),
                    (mid, u, n, v), (n, base, r, base), (r, min(start, base), c, max(start, base)))
        mark = lines[row].bbox
        anchor = (mark[0] + mark[2]) / 2 if row in (3, 4) else mark[0]
        matches = [i.id for i in images for x, y, z, w in (i.bbox,) if 0 < a - x < 6 and 0 < z - c < 6
                   and 0 < b - y < 6 and 0 < w - d < 10]

        if (len(matches) != 1 or not a < l < m < mid < n < r < c or abs(c - a - width) > .5 + eps
                or abs(d - b - height) > .1 + eps or not _match_strokes(edges[offset:offset + 6], expected, .05)
                or abs(anchor - mid) > 2 + eps or abs(mark[3 if above else 1] - tip) > 3.1 + eps):
            return False

        used.add(matches[0])

    return len(used) == 4


def _settings_legend(legend: Box, edges: tuple[Edge, ...], lines: tuple[Line, ...], code: str) -> bool:
    """다섯 행 범례의 실선·점선 예시와 읽기 또는 쓰기 명칭 및 격자 위치를 맞춘다."""

    if len(edges) != 119 or len(lines) != 5 or code not in ("R", "W"):
        return False

    x, y, z, w = legend
    split = edges[6].bbox[0]
    name = "Read" if code == "R" else "Write"
    labels = ("Legend", "Conformant I/O", "Non-Conformant I/O", f"Namespace Preferred {name} Alignment (NP{code}A)",
              f"Namespace Preferred {name} Granularity (NP{code}G)")
    heights = (y, y + 18.84, y + 37.68, y + 56.52, y + 75.36, w)
    rows = tuple((x, heights[i], z, heights[i]) for i in (1, 0, 2, 3, 4, 5))
    frame = ((split, y, split, heights[3]), (x, w, z, w), (z, y, z, w), (x, y, z, y), (x, y, x, w))
    eps = 1e-9

    if (abs(z - x - 342) > .3 + eps or abs(w - y - 92.63) > .02 + eps or abs(split - x - 93.25) > .1 + eps
            or not _match_strokes(edges[:11], rows + frame, .02) or tuple(line.text for line in lines) != labels):
        return False

    for i, line in enumerate(lines):
        a, b, c, d = line.bbox
        start = split if i in (1, 2) else x

        if (line.caption != (i == 0) or line.bold != (i == 0) or abs(line.size - 10.3) > .02 + eps
                or abs(a - start - 3.4) > .2 + eps or c >= (split if i == 0 else z)
                or not heights[i] < b < d < heights[i + 1]):
            return False

    # 실선 두 개와 점선 세 개는 왼쪽 칸에만 있고 각 표식의 양끝에 짧은 세로선이 있다.
    marks = (
        (edges[11:23], 68.1, 28.95, 34.72, 11.30), (edges[23:35], 24.28, 28.81, 34.72, 11.30),
        (edges[35:63], 15.96, 47.30, 24.14, 11.61), (edges[63:91], 46.06, 47.33, 24.14, 11.61),
        (edges[91:], 76.74, 47.30, 24.14, 11.61),
    )

    return all(_setting_mark(parts, x + center, y + level, width, height)
               for parts, center, level, width, height in marks)


def _settings_body(
    body: Box, edges: tuple[Edge, ...], tables: tuple[TableCandidate, ...],
    images: tuple[ImageBox, ...], lines: tuple[Line, ...], code: str,
) -> bool:
    """위 상자와 확대선, 눈금과 블록, 네 괄호 및 읽기·쓰기 이름이 한 본체에 속하는지 확인한다."""

    x, y, z, w = body

    if (code not in ("R", "W") or len(lines) != 5 or len(images) != 4
            or tuple(line.text for line in lines) != ("Namespace", f"NP{code}A", f"NP{code}G", "logical block", f"NP{code}G")
            or any(line.caption or line.bold or not re.fullmatch(r"(?:[A-Z]{6}\+)?Calibri", c.font)
                   for line in lines for c in line.chars)
            or any(abs(line.size - (12.24 if i == 3 else 15.47)) > .03 + 1e-9 for i, line in enumerate(lines))):
        return False

    blocks = _logical_blocks(edges, tables)

    if (blocks is None or not _namespace_scale(edges, blocks, y) or not _settings_ink(edges, blocks, y)
            or not _setting_braces(edges, images, lines)):
        return False

    boxes = tuple(e.bbox for e in edges) + tuple(i.bbox for i in images)
    name = lines[0].bbox
    upper = edges[61].bbox

    return (body == (min(p[0] for p in boxes), min(p[1] for p in boxes), max(p[2] for p in boxes),
                     max(p[3] for p in boxes))
            and abs(name[0] + name[2] - upper[0] - upper[2]) <= 1 + 1e-9 and y < name[1] < name[3] < edges[63].bbox[1]
            and x < blocks[0] < blocks[2] < z and blocks[3] < w < lines[-1].bbox[3])


def namespace_region(
    page: LayoutPage, title: Line, body: Box, legend: Box, excluded: set[str],
) -> Box | None:
    """설정 그림의 제목과 세 층의 본체, 범례 전체와 이름을 모두 포함한 범위를 찾는다."""

    x, y, z, w = body
    a, b, c, d = legend
    pattern = r"Figure [1-9][0-9]{0,3}: Example namespace broken down to illustrate potential NP([RW])A and NP\1G settings "
    match = re.fullmatch(pattern, title.text)
    eps = 1e-9

    if (page.failed or not match or not title.bold or not title.caption or title not in page.lines
            or not x < a < c < z or abs(y - title.bbox[3] - 12) > 4 + eps or abs(b - w - 41.45) > .1 + eps):
        return None

    top = title.bbox[3]
    rows = tuple(line for line in page.lines if top < line.bbox[3] and line.bbox[1] < d + 1.5 and line.text.strip())
    images = tuple(i for i in page.image_boxes if top < i.bbox[3] and i.bbox[1] < d + 1.5)
    tables = tuple(t for t in page.table_candidates if top < t.bbox[3] and t.bbox[1] < d + 1.5)
    edges = tuple(e for e in page.edges if top < e.bbox[3] and e.bbox[1] < d + 1.5)

    # 범례가 본체보다 먼저 인쇄된 쪽에서도 두 묶음 안의 원래 순서를 유지한다.
    drawing = tuple(e for e in edges if e.bbox[3] <= w)
    key = tuple(e for e in edges if e.bbox[1] >= b)

    if (len(rows) != 10 or len(edges) != 524 or not _printed_block(page, (title, *rows), excluded)
            or title.chars[0].id != min((ch.id for row in (title, *rows) for ch in row.chars), key=lambda s: (len(s), s))
            or not _settings_body(body, drawing, tables, images, rows[:5], match[1])
            or not _settings_legend(legend, key, rows[5:], match[1])):
        return None

    left = min(x, *(line.bbox[0] for line in rows)) - 1.5
    area = (left, y - 1.5, z + 1.5, d + 1.5)

    if (not 0 < left < area[2] < page.width or not top < area[1] < area[3] < page.height
            or any(line.bbox[2] > z or line.bbox[1] < y or line.bbox[3] > d for line in rows)
            or any(not line.text.strip() and line.bbox[0] < area[2] and left < line.bbox[2]
                   and line.bbox[1] < area[3] and area[1] < line.bbox[3] for line in page.lines)):
        return None

    return area


def _setting_mark(edges: tuple[Edge, ...], x: float, y: float, width: float, height: float) -> bool:
    """실선 또는 점선의 닫힌 사각형과 양 끝의 짧은 세로 막대를 확인한다."""

    if len(edges) < 12 or len(edges) % 4:
        return False

    eps = 1e-9
    count = len(edges) // 4 - 2
    previous = 0
    left = edges[0].bbox[0]
    right = (edges[-3].bbox[0] + edges[-1].bbox[0]) / 2

    if abs((left + right) / 2 - x) > .3 + eps or abs(right - left - width) > .1 + eps:
        return False

    for i in range(count + 2):
        parts = edges[i * 4:i * 4 + 4]
        a, b, c, d = parts[0].bbox[0], parts[1].bbox[1], parts[0].bbox[2], parts[1].bbox[3]
        u, v = (b, d) if i < count and count > 1 else (d, b)
        frame = ((a, u, c, u), (c, b, c, d), (a, v, c, v), (a, b, a, d))

        if abs((b + d) / 2 - y) > .05 + eps or not _match_strokes(parts, frame, .001):
            return False

        if i >= count:
            center = left if i == count else right

            if (abs(c - a - 1.73) > .02 + eps or abs(d - b - height) > .02 + eps
                    or abs((a + c) / 2 - center) > .02 + eps):
                return False
        else:
            if (abs(d - b - 1.72) > .02 + eps or i and abs(a - previous - 1.73) > .02 + eps
                    or count > 1 and abs(c - a - (2.38 if count == 27 and i == 26 else 3.45)) > .05 + eps):
                return False

            previous = c

    return -.02 - eps <= right - previous <= (1.6 if count > 1 else .02) + eps


def _settings_ink(edges: tuple[Edge, ...], blocks: Box, top: float) -> bool:
    """상자 안쪽 테두리 여덟 개와 본체 여섯 표식이 모두 닫혀 있는지 확인한다."""

    if len(edges) != 405 or any(e.orientation != "v" for e in edges[:53]):
        return False

    for first in (53, 65, 89, 101, 113, 125, 137, 149):
        x, y, z, _ = edges[first + 8].bbox
        w = edges[first + 10].bbox[3]
        a, b, c, d = x + .86, y + .86, z - .86, w - .86
        p, q, r, s = x + 1.72, y + 1.72, z - 1.72, w - 1.72
        frame = ((a, s, p, d), (a, s, c, s), (r, s, c, d), (r, b, r, d),
                 (r, b, c, q), (a, q, c, q), (a, b, p, q), (p, b, p, d))

        if not _match_strokes(edges[first:first + 8], frame, .03):
            return False

    x = blocks[0]
    marks = (
        (edges[167:183], 133.55, 64.77, 10.2),
        (edges[183:207], 235.3, 65.73, 19.43),
        (edges[207:247], 351.62, 65.73, 40.31),
        (edges[247:259], 229.84, 59.49, 19.19),
        (edges[401:] + edges[259:267], 345.3, 59.49, 38.36),
        (edges[267:383], 160.09, 175.27, 137.08),
    )

    return all(_setting_mark(parts, x + center, top + level, width, 6.24) for parts, center, level, width in marks)


def _printed_rectangles(edges: tuple[Edge, ...]) -> tuple[Box, ...]:
    """닫힌 직사각형의 네 변을 중복 수까지 지키며 짝짓는다."""
    counts = Counter()
    ends = {}

    for edge in edges:
        a, b, c, d = (round(v, 3) for v in edge.bbox)

        if edge.orientation == "h" and a < c and b == d:
            ends.setdefault((a, b), set()).add(c)
        elif edge.orientation != "v" or a != c or b >= d:
            return ()

        counts[a, b, c, d] += 1

    result = []

    for a, b, c, d in sorted(counts):
        if a != c:
            continue

        while counts[a, b, c, d]:
            choices = [z for z in ends.get((a, b), ()) if counts[a, b, z, b] and counts[a, d, z, d] and counts[z, b, z, d]]

            if len(choices) != 1:
                return ()

            z = choices[0]
            result.append((a, b, z, d))
            counts.subtract(((a, b, a, d), (a, d, z, d), (z, b, z, d), (a, b, z, b)))

    return tuple(sorted(result)) if not any(counts.values()) else ()


def _guard_joints(ink: tuple[Box, ...], bands: tuple[tuple[Box, ...], ...], frame: Box) -> bool:
    """긴 가로선을 뺀 양쪽 테두리와 눈금 사이 연결부의 위치·중복을 확인한다."""
    x, y, z, w = frame
    last = len(bands) - 1
    actual = Counter(r for r in ink if r[2] - r[0] <= 20)
    small = [(x + .72, y, x + 1.44, y + .72)]

    for i, row in enumerate(bands):
        level = row[0][1]

        if len(row) > 2:
            small.extend((a[2], level, b[0], level + .72) for a, b in zip(row, row[1:]))

        for a in (x, z - .72):
            if i == 0 or i == last:
                small.append((a, level, a + .72, level + .72))

            if i == last:
                small.append((a, level, a + .72, w))
                continue

            start = level

            if i == 0 and a > x and not actual[round(a, 3), y, z, round(y + .78, 3)]:
                start += .72

            small.append((a, start, a + .72, level + .78))
            small.append((a, level + .78, a + .72, bands[i + 1][0][1]))

    return Counter(tuple(round(v, 3) for v in r) for r in small) == actual


def _guard_bands(ink: tuple[Box, ...], frame: Box, bits: int) -> bool:
    """여덟 비트 눈금과 보호 정보의 세 구간에 맞게 가로선이 그어졌는지 확인한다."""
    x, y, z, w = frame
    eps = 1e-9
    tol = .001 + eps
    count = 8 if bits == 16 else 16
    rows = {}

    for rect in ink:
        if rect[2] - rect[0] > 20:
            rows.setdefault(rect[1], []).append(rect)

    bands = tuple(tuple(sorted(rows[b])) for b in sorted(rows))

    if (len(bands) != count + 1 or len(bands[0]) != 8 or bands[0][0][1] != y
            or abs(bands[-1][0][1] + .72 - w) > tol
            or any(not 30 - eps <= a[2] - a[0] <= 35 + eps for a in bands[0])):
        return False

    for i, row in enumerate(bands):
        full = i in (bits // 8, bits // 8 + 2, count)

        if (abs(row[0][1] - y - i * 15.15) > .1 + eps or any(abs(d - b - .72) > tol for _, b, _, d in row)
                or abs(row[0][0] - x - (1.44 if i == 0 else .72)) > tol or abs(z - row[-1][2] - .72) > tol
                or len(row) > 2 and any(abs(b[0] - a[2] - .72) > tol for a, b in zip(row, row[1:]))):
            return False

        if i and (len(row) != (3 if full else 2) or row[0][2] != bands[0][0][2]
                  or abs(bands[0][-1][0] - row[-1][0] - (0 if full else .72)) > tol):
            return False

    return _guard_joints(ink, bands, frame)


def _guard_frame(table: TableCandidate, edges: tuple[Edge, ...], bits: int) -> Box | None:
    """축 눈금을 구분하는 실제 사각형과 검출한 안쪽 세 칸을 대조한다."""
    size = 8 if bits == 16 else 16
    eps = 1e-9

    if len(edges) != (6 * size + 31) * 4 or len(table.cells) != 3 or None in table.cells:
        return None

    ink = _printed_rectangles(edges)

    if not ink:
        return None

    x, y = min(a[0] for a in ink), min(a[1] for a in ink)
    z, w = max(a[2] for a in ink), max(a[3] for a in ink)
    left, top, right, bottom = table.bbox
    cells = sorted(table.cells)
    stops = (bits // 8, bits // 8 + 2, size)

    if (abs(left - x) > 1.5 + eps or abs(right - z) > 1.5 + eps or abs(top - y - .36) > .01 + eps
            or abs(z - x - (254.42 if bits == 32 else 269.84)) > .01 + eps
            or cells[0][1] != top or cells[-1][3] != bottom or any(a[3] != b[1] for a, b in zip(cells, cells[1:]))
            or any(a != left or c != right or abs(d - top - 15.15 * n) > .1 + eps
                   for (a, _, c, d), n in zip(cells, stops))):
        return None

    frame = x, y, z, w

    return frame if _guard_bands(ink, frame, bits) else None


def _guard_words(chars: tuple[Char, ...], frame: Box, bits: int, short: bool, *, offset: float = 0.0) -> bool:
    """바깥 두 축과 세 구간에 들어 있는 이름과 양쪽 끝의 바이트 위치를 확인한다."""
    x, y, z, w = frame
    middle = (x + z) / 2
    count = 8 if bits == 16 else 16
    labels = [("Bit", middle, y - 19)]
    labels.extend((str(7 - i), x + (z - x) * (i + .5) / 8, y - 6.6) for i in range(8))
    labels.append(("Byte", x - 49, (y + w) / 2))
    last = "Reference Tag" if short else "Storage and Reference Space"
    entries = {0: (bits // 8, "Guard"), bits // 8: (2, "Application Tag"), bits // 8 + 2: (count - bits // 8 - 2, last)}

    for i in range(count):
        pos = y + 8.5 + i * 15.15
        labels.append((str(i), x - 15.5, pos))

        if i in entries:
            length, label = entries[i]
            labels.append(("MSB", x + 17, pos))
            labels.append((label, middle, pos + (length - 1) * 15.15 / 2))

        if i + 1 in entries or i == count - 1:
            labels.append(("LSB", z - 20, pos - 2.1))

    raw = "".join(c.text for c in chars)
    end = 0

    for label, cx, cy in labels:
        start = len(raw) - len(raw[end:].lstrip(" "))
        end = start + len(label)

        if (not raw.startswith(label, start) or end < len(raw) and raw[end] != " "
                or abs((chars[start].bbox[0] + chars[end - 1].bbox[2]) / 2 - cx) > (5 if label == "Byte" else 3) + 1e-9
                or any(abs((c.bbox[1] + c.bbox[3]) / 2 - (cy + offset)) > 1 + 1e-9 for c in chars[start:end])):
            return False

    return not raw[end:].strip(" ")


def guard_region(
    page: LayoutPage, titles: tuple[Line, ...], table: TableCandidate, excluded: set[str], *, version: str = "1.0",
) -> Box | None:
    """보호 정보 형식의 표제, 비트와 바이트 축, 칸과 구획이 맞을 때만 원문 외곽을 구한다."""
    eps = 1e-9
    pattern = (r"Figure [1-9][0-9]{0,3}: (16|32|64)b Guard Protection Information Format"
               r"(?: when STS field is (cleared to 0h|non-zero))? ")
    match = re.fullmatch(pattern, "".join(t.text for t in titles))

    if (not match or (match[1] == "16") != bool(match[2]) or page.failed or page.margin_numbers
            or (page.width, page.height) != (612, 792) or not titles[0].caption
            or any(not t.bold or t not in page.lines for t in titles) or not _printed_block(page, titles, excluded)
            or len(titles) != 1 and not (len(titles) == 2 and titles[1].text == "zero " and titles[0].text.endswith("non-"))):
        return None

    bits = int(match[1])
    short = match[2] == "cleared to 0h"
    top, bottom = titles[-1].bbox[3], table.bbox[3] + 1.5

    low, high = (32, 34) if version == "1.0" else (31.14, 32.97)

    if (not low - eps <= table.bbox[1] - top <= high + eps
            or any(top < i.bbox[3] and i.bbox[1] < bottom for i in page.image_boxes)
            or [t for t in page.table_candidates if top < t.bbox[3] and t.bbox[1] < bottom] != [table]):
        return None

    edges = tuple(e for e in page.edges if top < e.bbox[3] and e.bbox[1] < bottom)
    frame = (_guard_frame(table, edges, bits) if version == "1.0"
             else _revised_guard(version, page, titles, table, edges, bits))
    matrix = (9, 0, 0, 9) if version == "1.0a" else (1, 0, 0, 1)
    chars = tuple(sorted((c for line in page.lines for c in line.chars if top < c.bbox[3] and c.bbox[1] < bottom),
                         key=lambda c: (len(c.id), c.id)))
    first = int(titles[-1].chars[-1].id.split(":c")[1]) + 1

    if (not frame or len(chars) != (125 if short else 129 if bits == 16 else 167)
            or any(c.id != f"p{page.number}:c{first + i}" or c.id in excluded or len(c.text) != 1
                   or c.rotation != 0 or c.matrix[:4] != matrix or c.font != "ArialMT" or abs(c.size - 9) > .01 + eps
                   or not frame[0] - 64 - eps <= c.bbox[0] < c.bbox[2] <= frame[2] + 40 + eps
                   or not top < c.bbox[1] < c.bbox[3] <= bottom for i, c in enumerate(chars))
            or not _guard_words(chars, frame, bits, short, offset=1.0 if version == "1.0a" else 0.0)):
        return None

    boxes = [edge.bbox for edge in edges] + [c.bbox for c in chars]
    # 1.0a에서 Bit의 실제 인쇄 윗부분이 추출 문자보다 약 0.38포인트 위에 있다.
    upper = min(b[1] for b in boxes) - (.5 if version == "1.0a" else 0)

    return (min(b[0] for b in boxes), upper, max(b[2] for b in boxes), max(b[3] for b in boxes))


def _case_top(table: TableCandidate, bottom: float, strokes: tuple[Edge, ...]) -> bool:
    """두 겹 배경보다 조금 위로 나온 표의 윗변을 양 모서리와 가운데 세로선까지 대조한다."""
    x, y, z, _ = table.bbox
    row = sorted(c for c in table.cells if c and c[1] == y)
    bars = sorted(e.bbox for e in strokes if e.orientation == "h")
    tol = .001 + 1e-9

    if (len(strokes) != 21 or len(bars) != 7 or len(row) != 2 or row[0][2] != row[1][0]
            or row[0][0] != x or row[1][2] != z or row[0][3] != row[1][3]):
        return False

    mid = (bars[4][0] + bars[4][2]) / 2
    top = bars[0][1]
    ends = (x - .24, x + .24, x + .72, mid - .24, mid + .24, z - .24, z + .24)
    pairs = [(ends[0], ends[1]), *zip(ends, ends[1:])]

    if (not 0 < bottom - top <= tol or abs(y - top - .24) > tol or bars[0] != bars[1]
            or abs(mid - row[0][2]) > 2.25 + 1e-9
            or any(b != top or d != top or a >= c or max(abs(a - l), abs(c - r)) > tol
                   for (a, b, c, d), (l, r) in zip(bars, pairs))):
        return False

    sides = [e.bbox for e in strokes if e.orientation == "v"]

    return (len(sides) == 14 and len({d for a, b, c, d in sides}) == 1
            and all(b == top and a == c and abs((top + d) / 2 - y) <= 1e-9 for a, b, c, d in sides)
            and Counter(a for a, _, _, _ in sides) == Counter(p for a, _, c, _ in bars for p in (a, c)))


def case_title_frame(
    page: LayoutPage, title: Line, table: TableCandidate, box: Box, strokes: tuple[Edge, ...], excluded: set[str],
    *, version: str = "1.0",
) -> tuple[Box, ...]:
    """검사·매개변수·상태 참조 표의 제목을 채운 두 상자와 아래쪽까지 이어지는 원본 획을 대조한다."""
    if version != "1.0":
        return _revised_frame(version, page, title, table, box, strokes, excluded)

    pattern = r"Figure [1-9][0-9]{0,3}: (32|64)b CRC Test Cases for 4 KiB Logical Block with no Metadata "
    eps, tol = 1e-9, .001 + 1e-9
    x, y, z, w = box
    a, b, c, _ = table.bbox

    if (page.failed or page.margin_numbers or (page.width, page.height) != (612, 792)
            or not re.fullmatch(pattern, title.text) or not title.bold or not title.caption or title not in page.lines
            or not _printed_block(page, (title,), excluded) or abs(title.bbox[1] - y - 13.4) > .05 + eps
            or abs(title.bbox[0] + title.bbox[2] - x - z) / 2 > 2 + eps
            or abs(x - 72) > tol or abs(z - 539.02) > tol or min(abs(w - y - h) for h in (31.2, 31.22)) > tol
            or max(abs(x - a), abs(z - c), abs(b - w - .24)) > tol
            or any(ch.font != "Arial-BoldMT" or abs(ch.size - 10.02) > .01 + eps or ch.matrix[:4] != (1, 0, 0, 1)
                   or not x < ch.bbox[0] < ch.bbox[2] < z or not y < ch.bbox[1] < ch.bbox[3] < w for ch in title.chars)):
        return ()

    others = (*page.image_boxes, *page.table_candidates, *(line for line in page.lines if line is not title))

    if (len(strokes) != 6 or any(l < z and x < r and t < w and y < d for item in others for l, t, r, d in (item.bbox,))):
        return ()

    tops = sorted(e.bbox for e in strokes if e.orientation == "h")

    if len(tops) != 2 or tops[0] != (x, y, z, y):
        return ()

    left, upper, right, lower = tops[1]
    frames = box, (left, y, right, w)
    sides = [Edge((u, y, u, w), "v") for u in (x, z, left, right)]
    sides.extend(Edge(t, "h") for t in tops)
    overlap = [e for e in page.edges for l, t, r, d in (e.bbox,) if l <= z + .25 and x - .25 <= r and t < w and y <= d]
    extra = tuple((Counter(overlap) - Counter(sides)).elements())

    if (upper != y or lower != y or max(abs(left - x - 5.4), abs(z - right - 5.4)) > tol
            or Counter(strokes) != Counter(sides) or not Counter(overlap) >= Counter(sides)
            or extra and not _case_top(table, w, extra)
            or any(page.edges.count(Edge((u, w, v, w), "h")) != 1 for u, _, v, _ in frames)):
        return ()

    return frames


def _tag_bands(frame: Box, edges: tuple[Edge, ...], images: tuple[ImageBox, ...]) -> bool:
    """태그 분리 그림에서 양쪽 배경과 가운데 띠, 겹쳐 그린 띠의 가장자리를 확인한다."""
    x, y, z, w = frame
    shapes = _printed_rectangles(edges[:16])

    if (len(edges) != 42 or len(shapes) != 4 or len(images) != 5 or len({i.id for i in images}) != 5
            or abs(z - x - 462.63) > .01 + 1e-9 or abs(w - y - 158.55) > .01 + 1e-9):
        return False

    # 겉선, 왼쪽과 오른쪽 바탕, 중앙 띠는 원래 그림 위치를 기준으로 비교한다.
    frames = ((2.13, 20.82, 459.38, 78.23), (2.45, 9.89, 120.86, 154.32),
              (2.54, 21.21, 458.97, 77.84), (120.86, 9.19, 458.97, 153.61))
    bases = sorted(i.bbox for i in images if i.bbox[3] - i.bbox[1] > 100)
    spans = ((0, 8.49, 123.79, 158.55), (117.96, 7.55, 462.14, 157.60))

    if (len(bases) != 2 or any(abs(p - q - s) > .02 + 1e-9 for box, model in zip((*shapes, *bases), frames + spans)
                               for p, q, s in zip(box, (x, y, x, y), model))):
        return False

    a, b, c, d = shapes[2]
    l, r, t, u = a + .40, c - .40, b + .40, d - .39
    rim = ((a, u, l, d), (a, u, c, u), (r, u, c, d), (r, b, r, d),
           (r, b, c, t), (a, t, c, t), (a, b, l, t), (l, b, l, d))

    return (_match_strokes(edges[16:24], rim, .01)
            and tuple(e.orientation for e in edges[16:24]) == ("other", "h", "other", "v") * 2)


def _tag_braces(frame: Box, edges: tuple[Edge, ...], images: tuple[ImageBox, ...]) -> bool:
    """각 괄호의 휘어진 양끝과 중앙의 짧은 이중선, 그 뒤의 이미지 한 개씩을 확인한다."""
    x, y, _, _ = frame
    used = set()
    eps = 1e-9

    if len(edges) != 42:
        return False

    for start, left, right, top in ((24, 4.60, 123.02, 78.86), (30, 123.02, 458.97, 78.86), (36, 3.25, 121.67, 1.83)):
        parts = edges[start:start + 6]
        a, c, b = x + left, x + right, y + top
        d = b + 18.12
        mid, base = (a + c) / 2, b + 9.06
        r = (c - a) / 10
        l, h = (base, d) if start == 36 else (b, base)
        u, v = (b, base) if start == 36 else (base, d)
        leg = (mid, u, mid, v)
        expected = ((a, l, a + r, h), (a + r, base, mid, base), leg, leg,
                    (mid, base, c - r, base), (c - r, l, c, h))
        matches = [i.id for i in images for p, q, s, t in (i.bbox,) if 2 < a - p < 4 and 2 < s - c < 4
                   and abs(b - q - 1.90) <= .1 + eps and 4 < t - d < 5]

        if (len(matches) != 1 or tuple(e.orientation for e in parts) != ("other", "h", "v", "v", "h", "other")
                or parts[2] != parts[3] or not _match_strokes(parts[::-1] if start == 36 else parts, expected, .02)):
            return False

        used.add(matches[0])

    return len(used) == 3


def _tag_words(frame: Box, chars: tuple[Char, ...]) -> bool:
    """두 구역과 중앙 띠, 괄호 옆 이름과 오른쪽 끝 공백을 인쇄 위치 순으로 대조한다."""
    x, y, z, w = frame
    labels = (("Reference Tag", 245.14, 135.64, 335.14, 15.15), ("Storage Tag", 24.55, 136.38, 98.92, 15.13),
              ("Storage and Reference Space", 138.90, 42.89, 322.73, 15.15),
              ("Storage Tag Size", 24.11, -14.98, 100.74, 11.36),
              ("Most Significant Bits", 13.48, 100.85, 110.05, 11.36),
              ("Least Significant Bits", 241.90, 100.85, 338.44, 11.36))
    start = 0
    tol = .02 + 1e-9

    if len(chars) != 111:
        return False

    for text, left, top, right, size in labels:
        group = chars[start:start + len(text)]
        start += len(text)

        if ("".join(c.text for c in group) != text or abs(group[0].bbox[0] - x - left) > tol
                or abs(group[-1].bbox[2] - x - right) > tol
                or any(a.bbox[0] >= b.bbox[0] for a, b in zip(group, group[1:]))
                or any(not re.fullmatch(r"[A-Z]{6}\+Calibri", c.font) or abs(c.size - size) > tol
                       or c.bbox[2] > z or abs(c.bbox[1] - y - top) > tol or abs(c.bbox[3] - y - top - size) > tol
                       or any(abs(a - b) > .00001 + 1e-9 for a, b in zip(c.matrix[:4], (.64726, 0, 0, .62915)))
                       for c in group)):
            return False

    end = chars[-1]
    a, b, c, d = end.bbox

    return (end.text == " " and end.font == "ArialMT" and abs(end.size - 10.02) <= .01 + 1e-9
            and end.matrix[:4] == (1, 0, 0, 1) and abs(a - z + .46) <= tol and abs(b - w + 6.95) <= tol
            and abs(c - z - 2.33) <= tol and abs(d - w - 3.07) <= tol)


def tag_region(
    page: LayoutPage, titles: tuple[Line, ...], frame: Box, strokes: tuple[Edge, ...],
    image_ids: tuple[str, ...], excluded: set[str], *, version: str = "1.0",
) -> Box | None:
    """태그 분리 그림의 표제와 원래 이미지·획을 대조하고 바깥의 이름과 마지막 공백을 포함한다."""
    eps = 1e-9
    pattern = r"Figure [1-9][0-9]{0,3}: Separation of Storage and Reference Space into Storage Tag and Logical Block "

    original = version == "1.0"
    center = .05 if original else .15

    if (page.failed or page.margin_numbers or (page.width, page.height) != (612, 792)
            or len(titles) != 2 or not titles[0].caption or not re.fullmatch(pattern, titles[0].text)
            or titles[1].text != "Reference Tag " or any(not t.bold or t not in page.lines for t in titles)
            or not _printed_block(page, titles, excluded)
            or any(abs((t.bbox[0] + t.bbox[2]) / 2 - 307.4) > center + eps for t in titles)):
        return None

    gap = titles[1].bbox[1] - titles[0].bbox[3]
    low, high = (3.22, 3.26) if original else (1.55, 1.57) if version == "1.3" else (3.23, 3.36)
    top, bottom = titles[1].bbox[3], frame[3] + (4 if original else 4.5)
    images = tuple(i for i in page.image_boxes if top < i.bbox[3] and i.bbox[1] < bottom)
    edges = tuple(e for e in page.edges if top < e.bbox[3] and e.bbox[1] < bottom)

    if (not low - eps <= gap <= high + eps
            or any(top < t.bbox[3] and t.bbox[1] < bottom for t in page.table_candidates)
            or sorted(image_ids) != sorted(i.id for i in images) or Counter(strokes) != Counter(edges)):
        return None

    if original:
        if (abs(frame[1] - top - 27.64) > .02 + eps or not _tag_bands(frame, edges, images)
                or not _tag_braces(frame, edges, images)):
            return None
    elif (not 25.91 - eps <= frame[1] - top <= 27.77 + eps
          or not _revised_tags(version, page, titles, frame, edges, images, excluded)):
        return None

    boxes = [i.bbox for i in images] + [e.bbox for e in edges]
    chars = tuple(sorted((c for line in page.lines for c in line.chars if top < c.bbox[3] and c.bbox[1] < bottom),
                         key=lambda c: (len(c.id), c.id)))
    first = int(titles[1].chars[-1].id.split(":c")[1]) + 1

    if (frame != (min(a for a, _, _, _ in boxes), min(b for _, b, _, _ in boxes),
                  max(c for _, _, c, _ in boxes), max(d for _, _, _, d in boxes))
            or any(c.id != f"p{page.number}:c{first + i}" or c.id in excluded or c.rotation != 0 or len(c.text) != 1
                   or not frame[0] < c.bbox[0] < c.bbox[2] or not top < c.bbox[1] < c.bbox[3] < bottom
                   for i, c in enumerate(chars)) or len(chars) != 111 or original and not _tag_words(frame, chars)):
        return None

    return frame[0], min(c.bbox[1] for c in chars), chars[-1].bbox[2], chars[-1].bbox[3]


def _ink_loop(edges: tuple[Edge, ...]) -> bool:
    """선분 상자의 방향과 공유 끝점을 따라 하나의 닫힌 경로가 생기는지 확인한다."""
    paths = set()

    for i, e in enumerate(edges):
        a, b, c, d = (round(v, 4) for v in e.bbox)

        if (a > c or b > d or a == c and b == d
                or e.orientation != ("h" if b == d else "v" if a == c else "other")):
            return False

        links = {((a, b), (c, d)), ((a, d), (c, b))}
        links.update((q, p) for p, q in tuple(links))

        if i:
            paths = {(head, end) for head, here in paths for start, end in links if here == start}
        else:
            paths = links

        if not paths:
            return False

    return len(edges) >= 3 and any(start == end for start, end in paths)


def _metadata_grid(cells: tuple[Box, ...], separate: bool, top: float, *, early: bool = False) -> bool:
    """버퍼 그림의 한 줄 격자 또는 따로 그린 두 줄 격자가 원래 폭과 높이를 갖는지 확인한다."""
    if separate:
        rows = ((cells[:3], (193.83, 255.54, 317.26, 378.97), 8.98 if early else 10.70, 21.81),
                (cells[3:], (72.96, 175.18, 276.76, 378.97), 68.00 if early else 69.72, 21.17))
    else:
        rows = ((cells, (73.39, 167.42, 224.10, 317.65, 374.30), 28.54 if early else 30.20, 19.50),)

    for row, points, gap, height in rows:
        if (len(row) != len(points) - 1 or any(c[1] != row[0][1] or c[3] != row[0][3] for c in row)
                or any(a[2] != b[0] for a, b in zip(row, row[1:]))
                or abs(row[0][1] - top - gap) > .02 + 1e-9 or abs(row[0][3] - row[0][1] - height) > .02 + 1e-9
                or any(max(abs(c[0] - a), abs(c[2] - b)) > .02 + 1e-9 for c, a, b in zip(row, points, points[1:]))):
            return False

    return True


def _metadata_boxes(cells: tuple[Box, ...], host: Box, edges: tuple[Edge, ...], separate: bool) -> bool:
    """버퍼의 칸과 호스트, 가로 화살표의 네 변씩을 겹쳐 인쇄한 순서와 대조한다."""
    x, y, z, w = host
    targets = (*cells, (x + (64.92 if separate else 59.73), y, z, w))

    if separate:
        slots = (3, 0, 1, 2, 4, 5) + (0, 1, 2) * 4 + (1, 2, 6, 3, 0)
        order = tuple(i for i in slots for _ in range(2))
        tol = .01 + 1e-9
    else:
        targets += ((x, y + 27.43, x + 53.81, y + 29.85), (x + 5.92, y + 27.43, x + 53.81, y + 29.85))
        order = tuple(i for i in (0, 2, 1, 3, 1, 3, 1, 3, 1, 4) for _ in range(3)) + (5,) * 4 + (6,) * 2
        tol = .45 + 1e-9

    if len(cells) != (6 if separate else 4) or len(edges) != len(order) * 4:
        return False

    for i, index in enumerate(order):
        single = _printed_rectangles(edges[i * 4:i * 4 + 4])

        if len(single) != 1 or any(abs(a - b) > tol for a, b in zip(single[0], targets[index])):
            return False

    return True


def _metadata_loops(cells: tuple[Box, ...], host: Box, edges: tuple[Edge, ...], separate: bool) -> bool:
    """겹친 테두리와 화살표 양쪽 끝 및 축의 닫힌 경로와 원문 순서를 확인한다."""
    if len(cells) != (6 if separate else 4) or len(edges) != (48 if separate else 184):
        return False

    x, y, z, w = host

    if not separate:
        targets = (*cells, (x + 59.73, y, z, w))

        for i, band in enumerate((0, 2, 1, 3, 1, 3, 1, 3, 1, 4)):
            part = edges[16 * i:16 * i + 8]
            box = tuple(f(e.bbox[j] for e in part) for j, f in enumerate((min, min, max, max)))

            if (part != edges[16 * i + 8:16 * i + 16] or not _ink_loop(part)
                    or tuple(e.orientation for e in part) != ("other", "h", "other", "v") * 2
                    or any(abs(a - b) > .45 + 1e-9 for a, b in zip(box, targets[band]))):
                return False

        edges = edges[160:]

    return _buffer_arrows(host, edges, separate, False)


def _metadata_text(cells: tuple[Box, ...], chars: tuple[Char, ...], separate: bool, *, vector: bool = False) -> bool:
    """셀 모양의 영역에서 나중에 덧그린 글자와 주변 문구를 원문 번호 순으로 대조한다."""
    buffer = "Data Buffer (PRP1 & PRP2)"

    if separate:
        names = ("", "+1", "+2")
        upper = tuple(("Sector N" + i + "Metadata") * 5 + "LBA n" + i + "Metadata" for i in names)
        expected = upper + ("Sector NDataLBA nData", "LBA n+1 Data", "LBA n+2 Data")
        outside = " Host……" + buffer + "Metadata Buffer (MD)"
        repeat = tuple(a + b for a in (89, 141, 193, 245) for b in (0, 8, 16, 26, 34, 44))
        runs = ((1, 13, 21, 29, 39, 47, 57, 65, 77) + repeat + (297, 304, 312, 319, 327), (378, 387, 392, 400))
    else:
        expected = ("LBA  n Data ", "Sector  N Metadata " * 3 + "LBA n Metadata ", "LBA  n +1  Data ",
                    "Sector  N+2 Metadata " * 2 + "LBA  n +1 Metadata ")
        outside = "  Host … " + buffer + " "
        runs = ((2, 14, 30, 40, 49, 61, 70, 80, 89, 101, 110, 120, 129, 139, 148, 154, 163),)

    if len(cells) != len(expected):
        return False

    values = [""] * (len(cells) + 1)

    for char in chars:
        a, b, c, d = char.bbox
        px, py = (a + c) / 2, (b + d) / 2
        which = [i for i, (x, y, z, w) in enumerate(cells) if x < px < z and y < py < w]

        if len(which) > 1:
            return False

        values[which[0] if which else -1] += char.text

    first, second, data = (2.12, 12.45, 66.25) if separate else (1.68, 11.19, 6.43)

    if vector and not separate:
        first, second, data = 1.78, 11.29, 6.53

    for group in runs:
        for start, end in zip(group, group[1:]):
            line = [c for c in chars[start:end] if c.font != "TimesNewRomanPSMT"]
            limit = 2.5 if start in ((1, 378) if separate else (2, 148)) else .6
            value = "".join(c.text for c in line)
            offset = second if value == "Metadata" else data if value.endswith("Data") else first

            if (not line or abs(line[0].bbox[1] - cells[0][1] - offset) > .02 + 1e-9
                    or any(abs(c.bbox[1] - line[0].bbox[1]) > .02 + 1e-9 for c in line)
                    or any(a.bbox[0] >= b.bbox[0] or not -.5 - 1e-9 <= b.bbox[0] - a.bbox[2] <= limit + 1e-9
                           for a, b in zip(line, line[1:]))):
                return False

    return tuple(values) == (*expected, outside)


def _metadata_print(
    chars: tuple[Char, ...], separate: bool, header_end: str, page: int, excluded: set[str], *, vector: bool = False,
) -> bool:
    """표제에 이어진 한 칸과 따로 인쇄한 버퍼 그림의 글꼴·순번·방향을 대조한다."""
    if len(chars) != (400 if separate else 196) or not re.fullmatch(f"p{page}:c[0-9]{{1,19}}", chars[1].id):
        return False

    blank = chars[0]
    first = int(chars[1].id.split(":c")[1])
    prefix = f"p{page}:c"
    sx, sy = (.8572, .8553) if separate else (.9618, .9643)
    fonts = {("ArialMT", 8.38): 302, ("ArialMT", 10.33): 45, ("Arial-ItalicMT", 8.38): 46,
             ("Arial-BoldMT", 12.25): 4, ("Calibri", 23.86): 1, ("Calibri", 23.88): 1} if separate else {
             ("ArialMT", 7.78): 117, ("ArialMT", 9.63): 25, ("Arial-ItalicMT", 7.78): 15,
             ("Arial-BoldMT", 11.59): 4, ("Calibri", 22.26): 1, ("TimesNewRomanPSMT", 9.63): 33}

    if (blank.id != prefix + str(int(header_end.split(":c")[1]) + 1) or blank.font != "ArialMT"
            or first <= int(header_end.split(":c")[1]) + 1 or abs(blank.matrix[4] - blank.bbox[0]) > .00001 + 1e-9
            or abs(792 - blank.matrix[5] - blank.bbox[1] - blank.size * .79) > .00001 + 1e-9
            or abs(blank.bbox[3] - blank.bbox[1] - blank.size) > .00001 + 1e-9
            or blank.text != " " or blank.matrix[:4] != (1, 0, 0, 1)
            or min(abs(blank.size - s) for s in ((9.96, 10.02) if vector else (10.02,))) > .01 + 1e-9
            or any(c.id in excluded or c.rotation != (180 if separate and c.text == "…" else 0)
                   or len(c.text) != 1 or c.bbox[0] >= c.bbox[2] or c.bbox[1] >= c.bbox[3] for c in chars)):
        return False

    counts = Counter()
    ratios = {"ArialMT": .79, "Arial-BoldMT": .79, "Arial-ItalicMT": .792, "TimesNewRomanPSMT": .784,
              "Calibri": .25 if separate else .75}

    for index, c in enumerate(chars[1:]):
        sign = -1 if c.rotation else 1

        if (c.id != prefix + str(first + index)
                or any(abs(v - s * sign) > .0001 + 1e-9 for v, s in zip(c.matrix[:4], (sx, 0, 0, sy)))):
            return False

        font = "Calibri" if re.fullmatch(r"[A-Z]{6}\+Calibri", c.font) and c.text == "…" else c.font
        a, b, z, w = c.bbox

        if (font not in ratios or font == "TimesNewRomanPSMT" and c.text != " "
                or abs(c.matrix[4] - (z if c.rotation else a)) > .00001 + 1e-9
                or abs(792 - c.matrix[5] - b - c.size * ratios[font]) > .00001 + 1e-9
                or abs(w - b - c.size) > .00001 + 1e-9):
            return False

        counts[font, round(c.size, 2)] += 1

    return counts == fonts


def _metadata_labels(chars: tuple[Char, ...], top: float, host: Line, separate: bool, *, vector: bool = False) -> bool:
    """호스트와 생략부호·버퍼 이름·오른쪽 끝 공백이 원래 그림의 각 위치에 있는지 확인한다."""
    labels = ((0, 1, 540.06, 101.84, 542.85, 111.86), (327, 331, 493.23, 42.46, 521.14, 54.71),
              (331, 332, 383.47, 70.00, 399.97, 93.86), (332, 333, 389.67, 14.05, 406.19, 37.94),
              (333, 358, 161.49, 96.37, 289.63, 106.70), (358, 378, 236.94, 37.52, 335.65, 47.85)) if separate else (
              (0, 1, 540.06, 59.34, 542.85, 69.36), (1, 2, 523.74, 59.68, 526.14, 69.31),
              (163, 168, 479.63, 30.37, 507.67, 41.96), (168, 169, 382.31, 22.25, 397.63, 44.52),
              (169, 170, 397.57, 31.40, 399.97, 41.03), (170, 196, 164.93, 55.34, 287.16, 65.03))

    if (len(chars) != (400 if separate else 196) or not host.bold or not host.caption
            or host.text != ("Host" if separate else "Host ") or host.chars != (chars[327:331] if separate else chars[163:168])):
        return False

    if vector:
        a, b, c, _ = chars[0].bbox
        left, right = (540.06, 542.85) if chars[0].size > 10 else (540.10, 542.87)
        low, high = (81.57, 81.74) if separate else (49.85, 50.03)

        if max(abs(a - left), abs(c - right)) > .01 + 1e-9 or not low - 1e-9 <= b - top <= high + 1e-9:
            return False

        labels = labels[1:]
        top -= 20.322 if separate else 9.511

    for start, stop, x, y, z, w in labels:
        parts = tuple(c.bbox for c in chars[start:stop])
        box = min(p[0] for p in parts), min(p[1] for p in parts), max(p[2] for p in parts), max(p[3] for p in parts)

        if any(abs(a - b) > (.03 if vector else .02) + 1e-9 for a, b in zip(box, (x, y + top, z, w + top))):
            return False

    names = ((327, 331), (333, 358), (358, 378)) if separate else ((163, 167), (170, 195))

    for i, (start, stop) in enumerate(names):
        line = chars[start:stop]
        font = "ArialMT" if i else "Arial-BoldMT"
        low, high = (-1, .70) if i else (-.05, .30)
        size = (10.33 if separate else 9.63) if i else (12.25 if separate else 11.59)

        if (any(c.font != font or round(c.size, 2) != size
                or abs(c.bbox[1] - line[0].bbox[1]) > (.0001 + 1e-9 if vector else 0) for c in line)
                or any(a.bbox[0] >= b.bbox[0] or not low - 1e-9 <= b.bbox[0] - a.bbox[2] <= high + 1e-9
                       for a, b in zip(line, line[1:]))):
            return False

    return True


def _revised_buffers(
    page: LayoutPage, title: Line, host: Line, box: Box, edges: tuple[Edge, ...], separate: bool,
    excluded: set[str],
) -> bool:
    """1.0a 버퍼 그림 두 곳의 호스트 외곽과 중첩된 인쇄 및 화살표를 확인한다."""
    number = 105 if separate else 104
    top = title.bbox[3]
    bottom = top + (115 if separate else 72)
    lines = tuple(l for l in page.lines if top < l.bbox[3] and l.bbox[1] < bottom)
    ink = [e.bbox for e in edges if e.bbox[0] > 400]

    if (page.number != number or page.printed_label != str(number) or len(lines) != (15 if separate else 11)
            or host not in lines or host.text != ("Host" if separate else "Host ")
            or len(edges) != (134 if separate else 424) or len(ink) != (34 if separate else 100)
            or box != (min(b[0] for b in ink), min(b[1] for b in ink), max(b[2] for b in ink), max(b[3] for b in ink))):
        return False

    chars = tuple(c for line in lines for c in line.chars)

    if (len(chars) != (400 if separate else 196)
            or chars != tuple(c for l in page.lines for c in l.chars if top < c.bbox[3] and c.bbox[1] < bottom)
            or any(len(c.text) != 1 or c.id in excluded or c.rotation != (180 if separate and c.text == "…" else 0)
                   for c in chars)):
        return False

    for line in lines:
        part = line.fragment
        raw = "".join(c.text for c in line.chars)

        if (not raw or line.text != raw or part.raw_text != raw or part.role != "content" or part.page != page.number
                or part.rotation != line.rotation or part.char_ids != tuple(c.id for c in line.chars)
                or line.maps != tuple(TextMap("text", i, i + 1, 0, i, i + 1, False) for i in range(len(raw)))):
            return False

    expected = ("25349fef5a609d31bdf9301a4267221907fce3033da0f3c83048f8c4eb48d2f6" if separate
                else "413fec2b3d41c5dbeaa8d815f4f4be04f4f6073290cdfba2bae5bce5010e61f9")

    return _pi_digest((title, *lines), edges) == expected


def metadata_region(
    page: LayoutPage, title: Line, host: Line, grids: tuple[TableCandidate, ...], box: Box,
    strokes: tuple[Edge, ...], excluded: set[str], *, version: str = "1.0",
) -> Box | None:
    """버퍼와 호스트가 같은 메타데이터 도해인지 대조해 그 전체 인쇄 영역을 구한다."""
    tail = ("Contiguous with LBA Data, Forming Extended LBA ", "Transferred as Separate Buffer ")
    separate = title.text.endswith(tail[1])
    pattern = r"Figure [1-9][0-9]{0,3}: Metadata – " + tail[int(separate)]
    top = title.bbox[3]
    bottom = top + (115 if separate else 72)
    expected = (409.20, 20.32, 539.05, 75.49) if separate else (402.48, 9.51, 522.56, 61.44)

    if version == "1.0a":
        expected = (409.50, 18.60, 539.03, 73.77) if separate else (402.47, 7.85, 522.55, 59.78)
    elif version != "1.0":
        return None

    if (page.failed or page.margin_numbers or (page.width, page.height) != (612, 792)
            or not title.bold or not title.caption or not re.fullmatch(pattern, title.text)
            or any(t not in page.lines or not _printed_block(page, (t,), excluded) for t in (title, host))
            or any(abs(v - p - s) > .02 + 1e-9 for v, p, s in zip(box, (0, top, 0, top), expected))
            or any(top < i.bbox[3] and i.bbox[1] < bottom for i in page.image_boxes)
            or len(grids) != (2 if separate else 1) or any(not t.cells or None in t.cells for t in grids)
            or tuple(sorted((t for t in page.table_candidates if top < t.bbox[3] and t.bbox[1] < bottom),
                            key=lambda t: t.bbox[1])) != grids
            or any(len(t.cells) != (3 if separate else 4) or t.bbox != min(t.cells)[:2] + max(t.cells)[2:] for t in grids)):
        return None

    cells = tuple(c for g in grids for c in sorted(g.cells))
    edges = tuple(e for e in page.edges if top < e.bbox[3] and e.bbox[1] < bottom)
    cut = 184 if separate else 144
    chars = tuple(sorted((c for line in page.lines for c in line.chars if top < c.bbox[3] and c.bbox[1] < bottom),
                         key=lambda c: (len(c.id), c.id)))

    early = version == "1.0a"
    counts = (100, 34) if early else (76, 56)

    if (not _metadata_grid(cells, separate, top, early=early) or len(strokes) != counts[int(separate)]
            or Counter(strokes) != Counter(e for e in edges if e.bbox[0] >= box[0])):
        return None

    if early:
        if not _revised_buffers(page, title, host, box, edges, separate, excluded):
            return None
    elif (not _metadata_boxes(cells, box, edges[:cut], separate)
          or not _metadata_loops(cells, box, edges[cut:], separate)
          or not _metadata_print(chars, separate, title.chars[-1].id, page.number, excluded)
          or not _metadata_text(cells, chars, separate) or not _metadata_labels(chars, top, host, separate)):
        return None

    boxes = [e.bbox for e in edges] + [c.bbox for c in chars] + [g.bbox for g in grids]

    # 왼쪽과 위쪽 테두리는 중심선보다 바깥에도 잉크가 있으므로 인쇄 영역으로 포함한다.
    return (min(a for a, _, _, _ in boxes) - 1, min(b for _, b, _, _ in boxes) - 1,
            max(c for _, _, c, _ in boxes), max(d for _, _, _, d in boxes))


def _copy_panels(edges: tuple[Edge, ...], top: float, protection: bool) -> bool:
    """원본·목적 범위와 보호 정보 처리 그림의 두 겹 둥근 테두리를 모서리까지 확인한다."""
    if len(edges) != (234 if protection else 96):
        return False

    if protection:
        indices = (12, 30, 46, 62, 80, 96, 112, 128, 144, 160, 178, 206)
        dx, dy = 4.115, 4.081
        upper = ((348.23, 70.45, 379.31, 84.73), (261.78, 70.16, 319.18, 84.44), (319.53, 70.16, 348.23, 84.44))
        boxes = ((181.43, 9.66, 461.85, 183.90), (92.63, 41.24, 150.03, 82.05),
                 (415.22, 21.96, 455.53, 158.88), (193.52, 23.39, 233.83, 158.88)) + upper
        boxes += tuple((a, b + 33.54, c, d + 33.54) for a, b, c, d in upper)
        boxes += ((263.13, 17.31, 378.29, 52.53), (263.13, 133.14, 378.29, 171.73))
    else:
        indices = (4, 20, 36, 52, 68)
        dx, dy = 6.665, 6.817
        boxes = ((434.80, 119.69, 508.08, 157.95), (369.26, 119.69, 435.91, 157.95),
                 (218.19, 119.69, 284.84, 157.95), (284.84, 119.69, 373.54, 157.95),
                 (215.14, 37.22, 505.03, 75.48))

    for i, (x, y, z, w) in zip(indices, boxes):
        y, w = y + top, w + top
        a, b, c, d = x + dx, y + dy, z - dx, w - dy
        pattern = ((a, w, c, w), (c, d, z, w), (z, b, z, d), (c, y, z, b),
                   (a, y, c, y), (x, y, a, b), (x, b, x, d), (x, d, a, w))
        part = edges[i:i + 8]

        if (part != edges[i + 8:i + 16] or not _ink_loop(part) or not _match_strokes(part, pattern, .02)
                or tuple(e.orientation for e in part) != ("h", "other", "v", "other") * 2):
            return False

    return True


def _range_arrows(edges: tuple[Edge, ...], top: float) -> bool:
    """복사 범위에서 위로 향하는 화살표 네 개의 수직선과 닫힌 화살촉을 대조한다."""
    if len(edges) != 96:
        return False

    y, w = top + 75.48, top + 86.39

    for i, x in enumerate((245.74, 333.18, 400.45, 467.72)):
        start = 84 + i * 3
        head = edges[start:start + 3]
        path = ((x - 5.33, y, x, w), (x, y, x + 5.33, w), (x - 5.33, w, x + 5.33, w))
        stem = (x, top + 85.025, x, top + 119.69)

        if (edges[i].orientation != "v" or not _match_strokes((edges[i],), (stem,), .02)
                or tuple(e.orientation for e in head) != ("other", "other", "h")
                or not _ink_loop(head) or not _match_strokes(head, path, .02)):
            return False

    return True


def _transfer_arrows(edges: tuple[Edge, ...], top: float) -> bool:
    """복사 처리 도해의 양방향 화살표와 짧은 연결선, 가로로 놓인 두 띠를 확인한다."""
    if len(edges) != 234:
        return False

    heights = ((97.19, 146.69, 113.04), (295.80, 345.29, 126.16), (319.18, 319.53, 77.29), (295.80, 345.29, 60.71))
    shafts = tuple((x, top + y, z, top + y) for x, z, y in heights)
    bands = edges[4:8], edges[8:12]
    spans = ((233.83, top + 90.72, 415.22, top + 96.16), (89.56, top + 90.37, 193.52, top + 95.81))

    if any(e.orientation != "h" for e in edges[:4]) or not _match_strokes(edges[:4], shafts, .02):
        return False

    for band, span in zip(bands, spans):
        box = tuple(f(e.bbox[j] for e in band) for j, f in enumerate((min, min, max, max)))

        if len(_printed_rectangles(band)) != 1 or any(abs(a - b) > .02 + 1e-9 for a, b in zip(box, span)):
            return False

    for start, i in ((28, 0), (78, 1), (176, 3)):
        a, y, c, _ = shafts[i]
        x, z = (a, a + 7.81) if i == 3 else (c - 7.81, c)
        wings = ((x, y - 3.872, z, y), (x, y, z, y + 3.872))
        part = edges[start:start + 2]

        if any(e.orientation != "other" for e in part) or not _match_strokes(part, wings if i == 3 else wings[::-1], .02):
            return False

    return True


def _transfer_braces(edges: tuple[Edge, ...], top: float) -> bool:
    """복사 처리 그림의 읽기·쓰기 설명 양쪽에 있는 괄호의 원래 획을 대조한다."""
    if len(edges) != 234:
        return False

    spans = ((194, 249.62, 18.11, 34.06, 50.02), (200, 392.87, 19.11, 35.36, 51.61),
             (222, 248.95, 135.09, 151.45, 167.82), (228, 395.54, 135.23, 151.48, 167.73))

    for i, x, y, middle, w in spans:
        y, middle, w = top + y, top + middle, top + w
        upper, lower = y + (middle - y) / 5, w - (w - middle) / 5
        left, right = (x, x + 13.17), (x - 13.17, x)

        if i in (200, 228):
            left, right = right, left

        center = (right[0], middle, right[1], middle)
        path = ((left[0], lower, left[1], w), (x, middle, x, lower), center, center,
                (x, upper, x, middle), (left[0], y, left[1], upper))
        part = edges[i:i + 6]

        if (part[2] != part[3] or not _match_strokes(part, path, .02)
                or tuple(e.orientation for e in part) != ("other", "v", "h", "h", "v", "other")):
            return False

    return True


def _copy_words(chars: tuple[Char, ...], top: float, protection: bool) -> bool:
    """원래 복사 그림의 글자 묶음과 범위 이름·설명·공백의 인쇄 위치를 확인한다."""
    if protection:
        label = "Protection Information with PRACT bit cleared to     (i.e., pass)"
        middle = "command with end-to-end "
        parts = (("Copy ", 110.90, 49.91, 134.65), ("Command", 100.63, 63.01, 141.99),
                 ("NVM", 425.99, 85.32, 445.89), (label, 200.04, 194.23, 450.10), ("CTLR", 201.91, 86.05, 226.25),
                 ("PI", 361.08, 73.82, 367.77), ("LB Data", 278.64, 73.52, 303.03), ("MD", 329.08, 73.52, 339.45),
                 ("PI", 361.08, 107.47, 367.77), ("LB Data", 278.64, 107.17, 303.03), ("MD", 329.08, 107.17, 339.45),
                 ("Behavior like partial Read ", 268.95, 19.83, 375.58), (middle, 268.19, 30.71, 376.39),
                 ("protection", 301.02, 41.65, 341.06), ("Behavior like partial Write ", 269.22, 137.73, 375.12),
                 (middle, 268.19, 148.64, 376.38), ("protection", 301.02, 159.57, 341.06), (" ", 479.44, 203.88, 482.23))
    else:
        parts = (("Range 3", 449.39, 123.26, 495.07), ("215-224", 450.09, 141.59, 494.40),
                 ("Range 2", 380.37, 123.26, 426.00), ("331-340", 381.04, 141.59, 425.39),
                 ("Range 0", 228.89, 123.26, 274.53), ("101-150", 229.56, 141.59, 273.91),
                 ("Range 1", 306.79, 123.26, 352.25), ("2300-2399", 300.69, 141.59, 358.45),
                 ("SDLBA + Sum (all NLB fields)", 280.10, 40.36, 440.49), ("10001-10170", 324.91, 58.58, 396.12),
                 ("Destination LBAs:", 115.30, 49.48, 211.80), ("Source LBAs:", 133.07, 132.46, 207.78),
                 (" ", 515.98, 191.96, 518.77))

    start = 0

    for name, x, y, z in parts:
        end = start + len(name)
        line = chars[start:end]

        if (len(line) != len(name) or "".join(c.text for c in line) != name
                or max(abs(line[0].bbox[0] - x), abs(line[0].bbox[1] - top - y), abs(line[-1].bbox[2] - z)) > .02 + 1e-9
                or any(a.bbox[0] >= b.bbox[0] or a.bbox[1] != b.bbox[1] or abs(a.bbox[2] - b.bbox[0]) > 1.15 + 1e-9
                       for a, b in zip(line, line[1:]))):
            return False

        start = end

    return start == len(chars)


def _copy_print(chars: tuple[Char, ...], protection: bool, header_end: str, page: int, excluded: set[str]) -> bool:
    """복사 그림에서 표제 직후의 연속 순번과 글자별 글꼴 및 확대·축소 비율을 확인한다."""
    if len(chars) != (230 if protection else 127) or not re.fullmatch(f"p{page}:c[0-9]{{1,19}}", header_end):
        return False

    first = int(header_end.split(":c")[1]) + 1
    matrix = (.914494, 0, 0, .906823) if protection else (1.481069, 0, 0, 1.514819)

    if any(c.id != f"p{page}:c{first + i}" or c.id in excluded or len(c.text) != 1 or c.rotation != 0
           or c.bbox[0] >= c.bbox[2] or c.bbox[1] >= c.bbox[3] or abs(c.bbox[0] - c.matrix[4]) > .00001 + 1e-9
           or abs(792 - c.matrix[5] - c.bbox[1] - c.size * .79) > .00001 + 1e-9
           or abs(c.bbox[3] - c.bbox[1] - c.size) > .00001 + 1e-9 for i, c in enumerate(chars)):
        return False

    for i, c in enumerate(chars[:-1]):
        font = r"[A-Z]{6}\+ArialNarrow"

        if not protection:
            size = 14.883 if (i < 56 and i % 14 < 7) or 86 <= i < 97 else 14.845
        elif i < 84:
            size = 10.905 if 15 <= i < 80 else 10.927

            if 12 <= i < 15 or 80 <= i < 84:
                font += "-Bold"
        elif i < 106:
            size = 8.184
        else:
            size = 8.887 if 133 <= i < 157 else 8.864
            font = "ArialMT"

        if (not re.fullmatch(font, c.font) or abs(c.size - size) > .001 + 1e-9
                or any(abs(a - b) > .000001 + 1e-9 for a, b in zip(c.matrix[:4], matrix))):
            return False

    blank = chars[-1]

    return (blank.text == " " and blank.font == "ArialMT" and abs(blank.size - 10.02) <= .001 + 1e-9
            and blank.matrix[:4] == (1, 0, 0, 1))


def copy_region(
    page: LayoutPage, title: Line, labels: tuple[Line, ...], frame: Box, strokes: tuple[Edge, ...], excluded: set[str],
    *, version: str = "1.0",
) -> Box | None:
    """두 복사 그림에서 표제 바로 뒤의 선과 바깥 설명을 대조하고 원래 인쇄 범위를 구한다."""
    tail = ("Source LBA and Destination LBA Relationship Example ", "Protection Information Processing for Copy ")
    protection = title.text.endswith(tail[1])
    top = title.bbox[3]
    bottom = top + (216 if protection else 205)

    if (page.failed or page.margin_numbers or (page.width, page.height) != (612, 792)
            or not re.fullmatch(r"Figure [1-9][0-9]{0,3}: " + tail[int(protection)], title.text)
            or len(labels) != (2 if protection else 0)
            or any(not t.bold or not t.caption or t not in page.lines or not _printed_block(page, (t,), excluded)
                   for t in (title, *labels))
            or any(top < i.bbox[3] and i.bbox[1] < bottom for i in (*page.image_boxes, *page.table_candidates))):
        return None

    edges = tuple(e for e in page.edges if top < e.bbox[3] and e.bbox[1] < bottom)
    boxes = [e.bbox for e in edges]

    if (not edges or Counter(strokes) != Counter(edges)
            or frame != (min(p[0] for p in boxes), min(p[1] for p in boxes),
                         max(p[2] for p in boxes), max(p[3] for p in boxes))):
        return None

    chars = tuple(sorted((c for line in page.lines for c in line.chars if top < c.bbox[3] and c.bbox[1] < bottom),
                         key=lambda c: (len(c.id), c.id)))

    if version == "1.0":
        if not _copy_panels(edges, top, protection):
            return None

        if protection:
            if not _transfer_arrows(edges, top) or not _transfer_braces(edges, top):
                return None
        elif not _range_arrows(edges, top):
            return None

        if (not _copy_print(chars, protection, title.chars[-1].id, page.number, excluded)
                or not _copy_words(chars, top, protection)):
            return None
    elif not _revised_copy(version, page, title, edges, chars, protection, excluded):
        return None

    if protection and (labels[0].chars != chars[12:15] or labels[1].chars != chars[80:84]):
        return None

    boxes.extend(c.bbox for c in chars)

    return (min(a for a, _, _, _ in boxes), min(b for _, b, _, _ in boxes),
            max(c for _, _, c, _ in boxes), max(d for _, _, _, d in boxes))


def _buffer_arrows(host: Box, edges: tuple[Edge, ...], separate: bool, vector: bool) -> bool:
    """양방향 화살표의 각 축과 화살촉을 호스트에 상대적인 꼭짓점의 인쇄 순서로 확인한다."""
    if len(edges) != (48 if separate else 24) or vector and any(e.orientation != "other" for e in edges):
        return False

    x, y = host[:2]

    if separate:
        lower = ((0, 50.40), (55.48, 36.56), (56.10, 39.04), (.62, 52.88))
        upper = ((55.48, 17.97), (0, 4.13), (.62, 1.64), (56.10, 15.48))
        low_right = ((53.61, 34.38), (62.02, 36.24), (55.48, 41.84))
        high_right = ((55.48, 12.68), (62.02, 18.28), (53.61, 20.15))
        low_left = ((8.73, 53.51), (.31, 51.64), (6.86, 46.04))
        high_left = ((6.86, 8.49), (.31, 2.88), (8.73, 1.02))
        paths = (lower, low_right, upper, high_right) * 2
        paths += (((6.23, 48.84), lower[1], lower[2], (6.86, 51.33)), low_left, low_right)
        paths += ((upper[0], (6.23, 5.69), (6.86, 3.20), upper[3]), high_right, high_left)
    else:
        right = ((52.66, 25.07), (59.73, 28.64), (52.66, 32.21))
        left = ((7.12, 32.21), (0, 28.64), (7.12, 25.07))
        paths = (right,) * 4 + (left, right) * 2

    for path in paths:
        part, edges = edges[:len(path)], edges[len(path):]
        expected = tuple((x + min(a, c), y + min(b, d), x + max(a, c), y + max(b, d))
                         for (a, b), (c, d) in zip(path, path[1:] + path[:1]))

        if (not vector and not _ink_loop(part)) or not _match_strokes(part, expected, .02):
            return False

    return True


def _buffer_outline(edges: tuple[Edge, ...], box: Box, separate: bool, host: bool) -> bool:
    """기울어진 버퍼 또는 호스트 한 칸의 네 변과 반복해서 그려진 모서리를 확인한다."""
    if len(edges) != (8 if separate else 28):
        return False

    level = separate and edges[0].orientation == "h"

    if any(e.orientation != ("h" if level and i % 2 == 0 else "other")
            or e.orientation == "h" and e.bbox[1] != e.bbox[3] for i, e in enumerate(edges)):
        return False

    x, y, z, w = box
    base = ((x, w, z, w), (z, y, z, w), (x, y, z, y), (x, y, x, w))

    if separate:
        return _match_strokes(edges, base * 2, .002)

    a, b = x - (.337 if host else .289), y - .289
    c, d = z + .289, w + .338
    outer = ((a, b, c, b), (c, b, c, d), (a, d, c, d), (a, b, a, d))
    left, right = x + .289, z - .289
    top, bottom = y + (.337 if host else .289), w - .289
    rim = ((x, bottom, left, w), (x, bottom, z, bottom), (right, bottom, z, w), (right, y, right, w),
           (right, y, z, top), (x, top, z, top), (x, y, left, top), (left, y, left, w))

    return _match_strokes(edges, base + (outer + rim) * 2, .002)


def _buffer_cells(edges: tuple[Edge, ...], host: Box, separate: bool) -> tuple[Box, ...]:
    """표 후보가 없는 버퍼에서 겹친 테두리와 원래 바탕의 순서를 확인해 각 칸의 외곽을 얻는다."""
    x, y, _, _ = host

    if separate:
        size = 8
        order = (3, 0, 1, 2, 4, 5) + (0, 1, 2) * 4 + (1, 2, 6, 3, 0)
        upper = (193.827, 255.543, 317.258, 378.973)
        lower = ((72.964, 175.180), (175.184, 276.757), (276.757, 378.973))
        spans = tuple((a, y - 9.622, c, y + 12.188) for a, c in zip(upper, upper[1:]))
        spans += tuple((a, y + 49.395, c, y + 70.564) for a, c in lower)
        spans += ((x + 64.921, y, x + 129.850, y + 55.168),)
    else:
        size = 28
        order = (0, 2, 1, 3, 1, 3, 1, 3, 1, 4)
        points = (73.298, 167.363, 224.158, 317.597, 374.392)
        spans = tuple((a, y + 20.588, c, y + 40.260) for a, c in zip(points, points[1:]))
        spans += ((x + 60.065, y + .290, x + 119.793, y + 51.591),)

    if len(edges) != size * len(order):
        return ()

    found: dict[int, Box] = {}

    for i, target in enumerate(order):
        part = edges[size * i:size * (i + 1)]
        box = (min(e.bbox[0] for e in part[:4]), min(e.bbox[1] for e in part[:4]),
               max(e.bbox[2] for e in part[:4]), max(e.bbox[3] for e in part[:4]))

        if (any(abs(a - b) > .002 + 1e-9 for model in (spans[target], found.get(target, box)) for a, b in zip(box, model))
                or not _buffer_outline(part, box, separate, target == len(spans) - 1)):
            return ()

        found.setdefault(target, box)

    return tuple(found[i] for i in range(len(spans) - 1))


def _buffer_vectors(edges: tuple[Edge, ...], host: Box, separate: bool) -> tuple[Box, ...]:
    """버퍼 도해의 겹친 격자와 호스트, 원래 인쇄 순서의 화살표 축과 양끝을 대조한다."""
    if len(edges) != (232 if separate else 328):
        return ()

    level = separate and edges[0].orientation == "h"

    if any(e.orientation != ("h" if level and i % 2 == 0 and not 168 <= i < 216 else "other")
           for i, e in enumerate(edges)):
        return ()

    cells = _buffer_cells(edges[:168] + edges[216:] if separate else edges[:280], host, separate)

    if not cells:
        return ()

    if separate:
        return cells if _buffer_arrows(host, edges[168:216], True, True) else ()

    x, y = host[:2]
    b, c, d = y + 27.435, x + 53.813, y + 29.846
    tips = []

    for start in (280, 287, 294, 301, 308, 318):
        a = x if start < 308 else x + 5.915
        stem = ((a, b, c, b), (c, b, c, d), (a, d, c, d), (a, b, a, d))

        if not _match_strokes(edges[start:start + 4], stem, .002):
            return ()

        tips.extend(edges[start + 4:start + (7 if start < 308 else 10)])

    return cells if _buffer_arrows(host, tuple(tips), False, True) else ()


def _buffer_groups(
    edges: tuple[Edge, ...], boxes: tuple[Box, ...], groups: tuple[tuple[Edge, ...], ...], separate: bool,
) -> bool:
    """버퍼와 호스트가 각각 독립된 후보에 원본 획을 빠짐없이 가졌는지 확인한다."""
    counts = (144, 32, 56) if separate else (252, 76)

    if len(boxes) != len(counts) or len(groups) != len(counts):
        return False

    x, y = boxes[-1][:2]
    parts = [[] for _ in counts]

    for e in edges:
        index = -1 if e.bbox[0] >= x else int(separate and e.bbox[1] >= y + 30)
        parts[index].append(e)

    for expected, part, box, count in zip(parts, groups, boxes, counts):
        if (len(part) != count or Counter(expected) != Counter(part)
                or box != (min(e.bbox[0] for e in part), min(e.bbox[1] for e in part),
                           max(e.bbox[2] for e in part), max(e.bbox[3] for e in part))):
            return False

    return True


def vector_buffer_region(
    page: LayoutPage, title: Line, host: Line, boxes: tuple[Box, ...], groups: tuple[tuple[Edge, ...], ...],
    excluded: set[str],
) -> Box | None:
    """표가 추출되지 않는 미세 기울기의 버퍼 도해에서 그림 전체의 실제 인쇄 위치를 구한다."""
    tail = ("Contiguous with LBA Data, Forming Extended LBA ", "Transferred as Separate Buffer ")
    separate = title.text.endswith(tail[1])
    pattern = r"Figure [1-9][0-9]{0,3}: Metadata – " + tail[int(separate)]
    top = title.bbox[3]
    bottom = top + (115 if separate else 72)

    if (page.failed or page.margin_numbers or (page.width, page.height) != (612, 792)
            or not re.fullmatch(pattern, title.text) or len(boxes) != (3 if separate else 2)
            or any(t not in page.lines or not t.bold or not t.caption or not _printed_block(page, (t,), excluded)
                   for t in (title, host))
            or any(top < t.bbox[3] and t.bbox[1] < bottom for t in (*page.table_candidates, *page.image_boxes))):
        return None

    x, y, z, w = boxes[-1]
    low, high = (18.52, 20.29) if separate else (7.72, 9.51)
    model = (409.196, 539.047, 55.168) if separate else (402.476, 522.558, 51.929)
    edges = tuple(e for e in page.edges if top < e.bbox[3] and e.bbox[1] < bottom)

    if (not low - 1e-9 <= y - top <= high + 1e-9 or any(abs(a - b) > .002 + 1e-9 for a, b in zip((x, z, w - y), model))
            or not _buffer_groups(edges, boxes, groups, separate)):
        return None

    cells = _buffer_vectors(edges, boxes[-1], separate)
    chars = tuple(sorted((c for line in page.lines for c in line.chars if top < c.bbox[3] and c.bbox[1] < bottom),
                         key=lambda c: (len(c.id), c.id)))

    if (not cells or not _metadata_print(chars, separate, title.chars[-1].id, page.number, excluded, vector=True)
            or not _metadata_text(cells, chars, separate, vector=True)
            or not _metadata_labels(chars, y, host, separate, vector=True)):
        return None

    ink = boxes + tuple(c.bbox for c in chars)

    return (min(p[0] for p in ink) - 1, min(p[1] for p in ink) - 1, max(p[2] for p in ink), max(p[3] for p in ink))


def _pi_imprint(version: str, number: int, lines: tuple[Line, ...], strokes: tuple[Edge, ...]) -> bool:
    """복사 보호 도해의 모든 획과 글자 배치를 판별 원문 지문과 대조한다."""
    expected = {
        ("1.1", 169): "a63fb526093cc6929a313edba7ef1915d949b1d2780ce84de44bc7a591be726a",
        ("1.1", 170): "7e332009fb73747abb040ab4f6db54a85e32a5e62bf541c44c6e9f7370ddedf9",
        ("1.1", 171): "3f9b92c22680654ad74d934b7f5ff29edc7f93c0aaad693cbe4b833f31230331",
        ("1.1", 172): "fb3fc902a9c0130b14c95f77290dd74102878a7a2f7397bac4c23e886c4d3aba",
        ("1.1", 173): "f3670639e925845b21e1cab47b9973df949672633358a55f3d697a75c141649a",
        ("1.1", 174): "b9f6c21fde84897ed8c008d8d1ae3b9fb4027ba55a7026e815c1131b8658b7b7",
        ("1.2", 169): "49cbae3efa7466db952a752d8c4f8aa1ff6768fb53a6d617b4c9f41633766372",
        ("1.2", 170): "cc4876a81ad1d8e64cd8b9f6c4527ff90ca19196ddaaf0280671ef9c138c21f2",
        ("1.2", 171): "ab583eefda2ff2cf4f299cd9bfe9a66733d18cfcebfaf76e9c30c5ebd58d4b84",
        ("1.2", 172): "31cf24ab4c343077ca601843aecbe8e861cc017cea7b055159903cc05e41c90e",
        ("1.2", 173): "131ff4e5f1837d40e22816bca9f816df1a208b2de53f5022f77f666df3bfee7d",
        ("1.2", 174): "67f39e78a1d855bd2fb11a5f87154b23a377445c59e04c307cbde15ea36bb20b",
        ("1.3", 177): "8eacacd349dcfe6d3c6516245764246908ec7d053638da926b4f89ad966b9317",
        ("1.3", 178): "2559fb7d2f19ee1992862fd1d2bf5c415888ec56a4557430ba16bba4b6909f59",
        ("1.3", 179): "8ccd5f0b9852061e995f9e7e8fee57e58d6eb4b48152f969637303aef87f3da3",
        ("1.3", 180): "06141224624d1817b6c344796afeddee0a5c322c717f26500220fdce2c01363f",
        ("1.3", 181): "13021ca09e08b3883da62e0ca515a9921bc39f2944565b2e4b36e9c9ccda7254",
        ("1.3", 182): "54376de66d0dc2325dc63b0a417899f55b5e1f11e4b3b6158d8b34a80293f6a4",
    }

    return _pi_digest(lines, strokes) == expected.get((version, number))


def _pi_words(index: int, number: int, title: Line, lines: tuple[Line, ...]) -> bool:
    """각 복사 처리 예시의 제목과 아래 설명, 원본·목적지 이름의 순서를 대조한다."""
    if not 0 <= index < 6:
        return False

    mode = ("Pass-through", "Pass-through", "Replace", "Replace", "Insert", "Strip")[index]
    width = "MD=16" if index in (1, 3) else "MD=8"

    if title.text != f"Figure {number}: PI Processing for Copy {width} {mode} ":
        return False

    if index < 4:
        note = f"{width}, PI, PRINFOR.PRACT=PRINFOW.PRACT={index // 2} : PI " + mode.lower()
    elif index == 4:
        note = "destination MD=8, PI, PRINFOW.PRACT=1: PI insert"
    else:
        note = "source MD=8, PI, PRINFOR.PRACT=1: PI strip"

    names = ("Copy ", "Command", "NVM", note, "CTLR")

    if width == "MD=16":
        names += ("LB Data", "LB Data", "Source 1", "Source 0", "Destination", "PI", "MD", "PI", "MD", width, width)
    else:
        names += ("LB Data", "PI", "LB Data", "Source 1", width, "Source 0", "Destination")

        if index < 4:
            names += ("PI", width)

    return tuple(line.text for line in lines) == (*names, " ")


def _pi_print(
    page: LayoutPage, title: Line, lines: tuple[Line, ...], labels: tuple[Line, ...], excluded: set[str],
) -> bool:
    """번호 표제와 도해 내부 인쇄 줄의 글자 순서 및 끝 공백을 대조한다."""
    if (len(lines) < 6 or labels != (lines[2], lines[4]) or labels[0].text != "NVM" or labels[1].text != "CTLR"
            or not _printed_block(page, (title, *lines[:-1]), excluded)):
        return False

    block = (title, *lines)

    for i, line in enumerate(block):
        heading = i in (0, 3, 5)

        if (line.bold != heading or line.caption != heading or not line.chars
                or [row for row in page.lines if row.id == line.id] != [line]):
            return False

    blank = lines[-1]
    space = blank.chars[0]

    if (len(blank.chars) != 1 or blank.rotation != 0 or blank.text != " " or space.text != " " or space.rotation != 0
            or space.id in excluded or blank.bbox != space.bbox or space.bbox[0] >= space.bbox[2]
            or space.bbox[1] >= space.bbox[3] or blank.maps != (TextMap("text", 0, 1, 0, 0, 1, False),)
            or blank.fragment != Fragment(page.number, space.bbox, (space.id,), " ", "content", 0)):
        return False

    first = int(title.chars[0].id.split(":c")[1])
    ids = tuple(c.id for line in block for c in line.chars)

    if ids != tuple(f"p{page.number}:c{first + i}" for i in range(len(ids))):
        return False

    taken = set(ids)
    own = {line.id for line in block}

    return not any(line.id not in own and not taken.isdisjoint(line.fragment.char_ids) for line in page.lines)


def _pi_panel(
    version: str, page: LayoutPage, index: int, title: Line, lines: tuple[Line, ...], labels: tuple[Line, ...],
    frame: Box, strokes: tuple[Edge, ...], excluded: set[str], bottom: float,
) -> Box | None:
    """복사 보호 그림 한 개의 원래 외곽과 아래 설명까지 포함한 인쇄 영역을 구한다."""
    top = title.bbox[3]
    number = (177 if version == "1.3" else 169) + index

    if (not _pi_words(index, number, title, lines) or not _pi_print(page, title, lines, labels, excluded)
            or any(top < obj.bbox[3] and obj.bbox[1] < bottom for obj in (*page.image_boxes, *page.table_candidates))):
        return None

    edges = tuple(e for e in page.edges if top < e.bbox[3] and e.bbox[1] < bottom)

    if (len(edges) != (243, 275, 243, 275, 205, 205)[index] or Counter(strokes) != Counter(edges)
            or not 0 < frame[1] - top <= 1.5 * title.size
            or not _pi_imprint(version, number, (title, *lines), strokes)):
        return None

    boxes = [e.bbox for e in edges]

    if frame != (min(b[0] for b in boxes), min(b[1] for b in boxes),
                 max(b[2] for b in boxes), max(b[3] for b in boxes)):
        return None

    boxes.extend(line.bbox for line in lines)

    return (min(b[0] for b in boxes), min(b[1] for b in boxes),
            max(b[2] for b in boxes), max(b[3] for b in boxes))


def copy_pi_pair(
    version: str, page: LayoutPage, titles: tuple[Line, ...], labels: tuple[Line, ...],
    frames: tuple[Box, ...], groups: tuple[tuple[Edge, ...], ...], excluded: set[str],
) -> tuple[Box, ...]:
    """한 쪽의 두 복사 보호 도해를 함께 판독해 각 번호 제목 아래의 인쇄 영역을 돌려준다."""
    start = {"1.1": 144, "1.2": 145, "1.3": 147}.get(version)

    if (start is None or not 0 <= page.number - start < 3 or page.failed or page.margin_numbers
            or page.printed_label != str(page.number) or (page.width, page.height) != (612, 792)
            or len(titles) != 2 or len(labels) != 4 or len(frames) != 2 or len(groups) != 2):
        return ()

    areas = []
    prior = None

    for i, title in enumerate(titles):
        top = title.bbox[3]
        bottom = top + 210 if i else titles[1].bbox[1]
        body = [line for line in page.lines if top < line.bbox[3] and line.bbox[1] < bottom]

        if not body or not title.chars or any(not line.chars for line in body):
            return ()

        lines = tuple(sorted(body, key=lambda l: (len(l.chars[0].id), l.chars[0].id)))
        index = (page.number - start) * 2 + i
        area = _pi_panel(version, page, index, title, lines, labels[i * 2:i * 2 + 2],
                         frames[i], groups[i], excluded, bottom)

        if area is None or prior is not None and title.chars[0].id != f"p{page.number}:c{prior + 1}":
            return ()

        areas.append(area)
        prior = int(lines[-1].chars[-1].id.split(":c")[1])

    if areas[0][3] >= titles[1].bbox[1] or titles[1].bbox[1] - frames[0][3] <= 1.5 * titles[1].size:
        return ()

    return tuple(areas)


def copy_pi_end(
    version: str, page: LayoutPage, following: LayoutPage, intro: Element, items: tuple[Element, ...],
    figure: Element, lines: tuple[Line, ...],
) -> bool:
    """복사 쓰기 처리의 두 항목이 끝나고 다음 쪽에 독립한 도해가 시작되는지 확인한다."""
    number = {"1.1": 143, "1.2": 144, "1.3": 146}.get(version)

    if (page.number != number or page.failed or page.margin_numbers or page.printed_label != str(number)
            or following.number != page.number + 1 or following.failed or following.margin_numbers
            or following.printed_label != str(following.number) or (page.width, page.height) != (612, 792)
            or (following.width, following.height) != (612, 792)
            or len({e.id for e in (intro, *items, figure)}) != 4
            or len(items) != 2 or len(lines) != 7 or figure.kind != "figure" or not figure.caption
            or figure.ownership != "section" or figure.role != "target"
            or any(item.section_id != intro.section_id for item in (*items, figure))
            or not _pi_entry(page, intro, lines[:4], None) or not _pi_entry(page, items[0], lines[4:5], "•")
            or not _pi_entry(page, items[1], lines[5:], "•") or not _printed_block(page, lines, set())):
        return False

    x = (72, 72, 72, 72, 90, 90, 108)
    low, high = (634, 634.2) if version == "1.3" else (668.4, 668.7)
    label = 177 if version == "1.3" else 169
    title = f"Figure {label}: PI Processing for Copy MD=8 Pass-through "
    printed = tuple(line for line in following.lines if line.text == title)
    index = len(figure.fragments) - 1

    if (any(abs(line.bbox[0] - pos) > .15 + 1e-9 for line, pos in zip(lines, x))
            or not low - 1e-9 <= lines[-1].bbox[1] <= high + 1e-9 or "PRINFOW" not in intro.content.text
            or not items[-1].content.text.endswith("in section 5.3.2.1. ") or len(printed) != 1
            or not _printed_block(following, printed, set()) or figure.caption != TextContent(title, None)
            or index != 17 or any(f.page != following.number or f.role != "evidence" for f in figure.fragments[:index])
            or figure.fragments[index] != Fragment(following.number, printed[0].bbox, printed[0].fragment.char_ids,
                                                   title, "caption", 0)
            or figure.maps != tuple(TextMap("caption.text", i, i + 1, index, i, i + 1, False) for i in range(len(title)))):
        return False

    expected = {
        "1.1": "e9138399903d85f10ab26102648b419d9a95fbe00516ea2d177ad0575c596680",
        "1.2": "4eeb351d30b83d19c3f8e687aadb6f9dcf09e474719a5f82510e16c90fd1b9c3",
        "1.3": "e92b636463b982c45548e88ea3b2dea9373cef4b9baeb04cc93c2c53d9602a5f",
    }

    return _pi_digest(lines + printed, ()) == expected[version]


def _pi_entry(page: LayoutPage, item: Element, lines: tuple[Line, ...], marker: str | None) -> bool:
    """복사 쓰기 도입 한 문단이나 목록 한 항목이 원래 줄을 그대로 나타내는지 확인한다."""
    if (not lines or item.kind != ("paragraph" if marker is None else "list") or not item.section_id
            or item.ownership != "section" or item.role != "target" or item.uncertain or item.caption or item.merge
            or not isinstance(item.content, TextContent) or item.content.marker != marker
            or item.fragments != tuple(line.fragment for line in lines)
            or item.content.text != "".join(line.text for line in lines) or len(item.maps) != len(item.content.text)):
        return False

    offset = 0

    for i, line in enumerate(lines):
        if [raw for raw in page.lines if raw.id == line.id] != [line]:
            return False

        for j in range(len(line.text)):
            if item.maps[offset + j] != TextMap("text", offset + j, offset + j + 1, i, j, j + 1, False):
                return False

        offset += len(line.text)

    return True


def _pi_digest(lines: tuple[Line, ...], strokes: tuple[Edge, ...]) -> str:
    """복사 범위·복사 보호 처리·보호 정보·태그·메타데이터·형식 목록·속도 제한 도해와 도입·항목, 검사·매개변수·상태 참조 표제의 글자·선분 지문을 구한다."""
    records = sorted(e.orientation + " " + " ".join(f"{x:.6f}" for x in e.bbox) for e in strokes)

    for line in lines:
        chars = line.chars

        if (not chars or any(len(c.text) != 1 or c.rotation != line.rotation for c in chars)
                or line.bbox != line.fragment.bbox
                or line.bbox != (min(c.bbox[0] for c in chars), min(c.bbox[1] for c in chars),
                                 max(c.bbox[2] for c in chars), max(c.bbox[3] for c in chars))):
            return ""

        records.append(f"{line.id} {int(line.bold)} {int(line.caption)} {line.size:.6f}")

        for c in line.chars:
            values = " ".join(f"{x:.6f}" for x in (c.size, *c.bbox, *c.matrix))
            records.append(f"{c.id} {ord(c.text)} {c.font} {values}")

    return hashlib.sha256("\n".join(records).encode("utf-8")).hexdigest()


def _case_imprint(version: str, number: int) -> str | None:
    """개정판의 32·64비트 검사와 매개변수 표제, 겹친 사각형과 표 윗변의 인쇄 지문을 구한다."""
    return {
        ("1.0a", 78): "9a925e143e727215969b4649427c2875898c0a98acb81d5d691530ad65a17316",
        ("1.0a", 82): "d4cda6466f5d4d17fa4f274d91c36c11cbbb7e2b66b0d29f34b9eb887b9f23e0",
        ("1.0b", 78): "bfb6eabef82d4b234fbaa8f4e4ecf5d6fdf0dac9a32f96986849a8ea26db6bc3",
        ("1.0b", 82): "392ffce95f49d9a55310bbf2a05b10d084fb30c708f2d525c60aa36b747d8a55",
        ("1.0c", 78): "bfb6eabef82d4b234fbaa8f4e4ecf5d6fdf0dac9a32f96986849a8ea26db6bc3",
        ("1.0c", 81): "91bfa8b7966d82892b49a06e569b30cd965141a6425fbbad97fdca249a3a0f95",
        ("1.0c", 82): "4c2a0a77f35738f5de5b0e4aaebaf8a4d118f67d90af800f155c3e3b95874203",
        ("1.0d", 80): "c3cb1361b84886c2792eb1c6f4b63476c312f5e2bbf3ceb36a5acb089599efe6",
        ("1.0d", 83): "448cdc19ca9293221352082cdd754fcc24454fb5b8b868b6df7dc0d1ef01e97e",
        ("1.0d", 84): "02e1576580ec8dab90e78f99cd3c91149a483ddfc60977ee6be54080d7c6b0c5",
        ("1.0e", 80): "c3cb1361b84886c2792eb1c6f4b63476c312f5e2bbf3ceb36a5acb089599efe6",
        ("1.0e", 83): "448cdc19ca9293221352082cdd754fcc24454fb5b8b868b6df7dc0d1ef01e97e",
        ("1.0e", 84): "02e1576580ec8dab90e78f99cd3c91149a483ddfc60977ee6be54080d7c6b0c5",
        ("1.1", 130): "b36eece5f94b1c1fbe6376abaf4d240c06026549159c34a97a07bc72d97673de",
        ("1.1", 133): "cc4373563381738af4dd0c5c3148f43e103b1b5c511284c52f7ad7ab94c9c72f",
        ("1.1", 134): "c63ade4a1483a8ba5ec18b40a8b7ea97b88a53104445efb097a62e44c337ccd1",
        ("1.2", 131): "6bf70d5d4be68388325c87f559ff52ff91632d035d0c3646d1ea293c444d0076",
        ("1.2", 134): "38f5bf33e4d4b17a959c76f192125b13d24a2455acc0c1d67fe9cb20f706a52e",
        ("1.2", 135): "f8e34e61ff03f947309cbb75a9873c10d03041dbda77093d7e804a7d0f9bad93",
        ("1.3", 133): "a8ae719faa3e37d1981410d653883ca1bea06454a473d0cbe6f44cc57c45386d",
        ("1.3", 136): "62e48a8313f9068fd74bc1278d47752ca979a9f122f0806545f98390f5bbe740",
        ("1.3", 137): "fe662274b3ff8f554a5ca5f97345a64057cce62a12fe67aa38c0c21b88509ab7",
    }.get((version, number))


def _frame_layout(version: str, number: int, title: str) -> tuple[str, int, float] | None:
    """검사·매개변수·상태 참조 표의 배경을 대조할 인쇄 지문과 격자 기준을 구한다."""
    if version == "1.3" and ": Reference " in title:
        return {
            (153, "Figure 183"): ("5912bacabbd18e5ce1b240e7247820e73f335d8f2d7368b78a1a50ea1d3c54a7",
                                   6, 115.34),
            (155, "Figure 187"): ("bd87825301a7be4a9309b4624a63cc9aaeb6edde9c62864953b5ab852bbea0da",
                                   20, 162.14),
            (157, "Figure 189"): ("ebd9d20535f6495c0c76fc74cc3f4b8836bf9527154fddfe1d949531469af71e",
                                   30, 115.34),
            (158, "Figure 189"): ("4855d2ce24b7d63d5c9c551dc8ae8f7986b47f62571fe0b0d636ea3419ea1c34",
                                   19, 115.34),
            (158, "Figure 190"): ("9f6f319144478c4c8691e938b0334c0de0f54e8e486d8e43129fd0c46bbdfc3d",
                                   6, 107.42),
            (159, "Figure 190"): ("ad242704b813a5153051b8ba6335dec9003700b55e513bbb8c38b4d29a407b17",
                                   19, 107.42),
            (159, "Figure 191"): ("7306d4c15c90281b28ca05ddfcd5634cf3b85cc2b4f588057552891a7b6a5b5d",
                                   14, 169.580005),
            (160, "Figure 191"): ("fe3b369aba2014fe8fa83e154cb8849b0b69c289a97b37fd93c6a6231aaa81bc",
                                   18, 169.580005),
        }.get((number, title.partition(":")[0]))

    key = _case_imprint(version, number)

    if not key:
        return None

    mode = 2 if "Model Parameters" in title else 0 if "32b CRC" in title else 1
    split = {"1.0a": (434.240, 342.480, 0), "1.2": (434.280, 342.520, 249.800)}
    divider = split.get(version, (434.356, 342.550, 249.770))[mode]

    return key, 18 if mode == 2 else 10, divider


def _revised_frame(
    version: str, page: LayoutPage, title: Line, table: TableCandidate, box: Box, strokes: tuple[Edge, ...],
    excluded: set[str],
) -> tuple[Box, ...]:
    """개정판 검사·매개변수·상태 참조 표에 겹친 제목 배경을 인쇄 지문과 격자에 맞춰 확인한다."""
    layout = _frame_layout(version, page.number, title.text)

    if (not layout or page.failed or page.margin_numbers or (page.width, page.height) != (612, 792)
            or page.printed_label != str(page.number) or not title.bold or not title.caption or title not in page.lines
            or not _printed_block(page, (title,), excluded) or table not in page.table_candidates or None in table.cells
            or sum(t.bbox == table.bbox for t in page.table_candidates) != 1):
        return ()

    x, y, z, w = box
    a, b, c, _ = table.bbox
    key, total, divider = layout
    row = sorted(q for q in table.cells if q[1] == b)
    eps = 1e-9

    if (len(table.cells) != total or len(row) != 2 or row[0][3] != row[1][3]
            or row[0][0] != a or row[1][2] != c or row[0][2] != row[1][0] or abs(row[0][2] - divider) > .001 + eps
            or abs(x - a) > .10 + eps or abs(c - z) > .36 + eps or abs(b - w - .24) > .001 + eps):
        return ()

    if version == "1.3" and ": Reference " in title.text:
        area = sum((r - l) * (d - t) for l, t, r, d in table.cells)

        if (abs(area - (c - a) * (table.bbox[3] - b)) > eps
                or any(not (a <= l < r <= c and b <= t < d <= table.bbox[3]) for l, t, r, d in table.cells)
                or any(l < v and u < r and t < h and g < d for i, (l, t, r, d) in enumerate(table.cells)
                       for u, g, v, h in table.cells[:i])):
            return ()

    others = (*page.image_boxes, *page.table_candidates, *(l for l in page.lines if l is not title))
    tops = sorted(e.bbox for e in strokes if e.orientation == "h")

    if (len(tops) != 2 or tops[0] != (x, y, z, y) or tops[1][1] != tops[1][3]
            or any(l < z and x < r and t < w and y < d for item in others for l, t, r, d in (item.bbox,))):
        return ()

    frames = tuple((l, t, r, w) for l, t, r, _ in tops)
    sides = [Edge(t, "h") for t in tops]
    sides.extend(Edge((u, t, u, w), "v") for l, t, r, _ in tops for u in (l, r))
    ink = tuple(e for e in page.edges for l, t, r, d in (e.bbox,) if l <= z + .25 and x - .25 <= r and t < w + .1 and y <= d)

    if (Counter(strokes) != Counter(sides) or not Counter(ink) >= Counter(sides) or len(ink) != 29
            or any(ink.count(Edge((l, w, r, w), "h")) != 1 for l, _, r, _ in frames)
            or _pi_digest((title,), ink) != key):
        return ()

    return frames


def _guard_imprint(version: str, number: int, figure: int) -> str | None:
    """개정판의 보호 정보 배치도 표제와 눈금·안쪽 글자·획의 전체 지문을 구한다."""
    return {
        ("1.0a", 77, 114): "5fcf2cb3e4ffb50b17cb6b070abb0458ad72394ad48f982a48c41b2a29aaf576",
        ("1.0a", 77, 115): "79b6836ced9c25cdff58b3b95ae7fccc4773d58a206d8c1c2e2a907742ae2cff",
        ("1.0a", 78, 116): "bcf8062bff1da3cd6ab016d90bf100121650b66fefb86863acf87cc4119efd5e",
        ("1.0a", 79, 118): "5b43ffc5e5c7392c4bda1afdd020af60ee793d9cc4cb2a378febefe9809d2315",
        ("1.0b", 77, 114): "923898d4903a4d615a091bd7fe11308e754c6ab84e0b72eb8f6d6c012bc9f5a3",
        ("1.0b", 77, 115): "bbfcae5f2544056da5a113e527e5eabc24d125c6f58ba89cc93e2d11f2f11bac",
        ("1.0b", 78, 116): "bc669812142196d969aede41beae8c497d24d890fc19cf937affdd17a4d7c17e",
        ("1.0b", 79, 118): "47637c2c013a72704bd1dd210f969fa3af19b5764c8d03e7ce62b1aba751fb0c",
        ("1.0c", 77, 114): "05d09e214e8432a1b9899ad86d6bdfff9866fe6fa4b7b27fb88688bc03313b15",
        ("1.0c", 77, 115): "bbfcae5f2544056da5a113e527e5eabc24d125c6f58ba89cc93e2d11f2f11bac",
        ("1.0c", 78, 116): "bc669812142196d969aede41beae8c497d24d890fc19cf937affdd17a4d7c17e",
        ("1.0c", 79, 118): "47637c2c013a72704bd1dd210f969fa3af19b5764c8d03e7ce62b1aba751fb0c",
        ("1.0d", 79, 114): "0a9c89dc1b3d00ec7da28d74fc2e07e525ec71e44d9f829a7383f0cd39fcda6d",
        ("1.0d", 79, 115): "11709e42503ae675f55b2779ed90bc767727b68c97dad528317372e70d318901",
        ("1.0d", 80, 116): "3cf89365660ad59f8658c14fa07bacf6149b708da34206d3390f11c01fb533b1",
        ("1.0d", 81, 118): "582c135d24b85f75c1b29c8775aca315ebcef67c696a810309bd99981c7996e8",
        ("1.0e", 79, 114): "0a9c89dc1b3d00ec7da28d74fc2e07e525ec71e44d9f829a7383f0cd39fcda6d",
        ("1.0e", 79, 115): "11709e42503ae675f55b2779ed90bc767727b68c97dad528317372e70d318901",
        ("1.0e", 80, 116): "3cf89365660ad59f8658c14fa07bacf6149b708da34206d3390f11c01fb533b1",
        ("1.0e", 81, 118): "582c135d24b85f75c1b29c8775aca315ebcef67c696a810309bd99981c7996e8",
        ("1.1", 129, 147): "6da0c81296f8926dabffec71762989e61015e744c4d59a86546c02aa28dcc2b6",
        ("1.1", 129, 148): "4a2c3ec7b013ee1ed68d1b6006209168e87548de106e3f29210def900454f326",
        ("1.1", 130, 149): "5b06ba3e5e5f15fcc51058f517de86cf98742aa69827daf37454fd9d66285742",
        ("1.1", 131, 151): "54ed715ae68369f4fbc3db8be8ff98a1437ffc0e0b65fbb018e711131d97499d",
        ("1.2", 130, 147): "0f6206b958a463c7e89fc80982417b58218be12095298740d08e2595f1d2c663",
        ("1.2", 130, 148): "62366faa4c68c9a03e8d7364d719070949c6e0d1a63537f9337df320e116a4b9",
        ("1.2", 131, 149): "366c608b13cd7109e09e8966bcb40cae9d4fd1a9bece3c6db5341b84225a3b33",
        ("1.2", 132, 151): "012af8d8206d5b144c7b165816376bd7c71c822154356bd548ed5baa141bace0",
        ("1.3", 131, 155): "0267aa19886ff2f03c40a50dd43a22d8f7321db6c72098f4146785dac3a78822",
        ("1.3", 132, 156): "783ba5cf7594149dc852142d6f533b3768f591f2aa7b6c652646618b52a163e4",
        ("1.3", 133, 157): "57d77b5699753a6502000e3c0844b69bb7598f6f7febf22d07cf6fae36c6631f",
        ("1.3", 134, 159): "8635408596a2d7fa6585d83cf0d0997473863219dd721076c537fc7e33e4b7b3",
    }.get((version, number, figure))


def _revised_guard(
    version: str, page: LayoutPage, titles: tuple[Line, ...], table: TableCandidate, edges: tuple[Edge, ...],
    bits: int,
) -> Box | None:
    """개정판 보호 정보 배치도의 원문과 세 칸의 높이를 대조해 인쇄선 범위를 구한다."""
    number = int(titles[0].text.split(":")[0][7:])
    key = _guard_imprint(version, page.number, number)
    count = 8 if bits == 16 else 16

    if (not key or page.printed_label != str(page.number) or len(table.cells) != 3 or None in table.cells
            or len(edges) not in (24 * count + 120, 24 * count + 124)):
        return None

    left, top, right, bottom = table.bbox
    lines = tuple(l for l in page.lines if titles[-1].bbox[3] < l.bbox[3] and l.bbox[1] < bottom + 1.5)

    for line in lines:
        part = line.fragment

        if (not line.chars or line.rotation != 0 or part.rotation != 0 or part.page != page.number
                or part.role != "content" or part.bbox != line.bbox or part.raw_text != line.text
                or part.char_ids != tuple(c.id for c in line.chars) or "".join(c.text for c in line.chars) != line.text
                or line.maps != tuple(TextMap("text", i, i + 1, 0, i, i + 1, False) for i in range(len(line.text)))):
            return None

    if _pi_digest(titles + lines, edges) != key:
        return None

    x, y = min(e.bbox[0] for e in edges), min(e.bbox[1] for e in edges)
    z, w = max(e.bbox[2] for e in edges), max(e.bbox[3] for e in edges)
    low, high = (254.4, 254.45) if bits == 32 else (269.82, 269.93)
    small, large = (121.92, 122.07) if bits == 16 else (243.12, 243.27)
    cells = sorted(table.cells)
    stops = (bits // 8, bits // 8 + 2, count)
    eps = 1e-9

    if (not low - eps <= z - x <= high + eps or not small - eps <= w - y <= large + eps
            or abs(left - x) > 1.5 + eps or abs(right - z) > 1.5 + eps
            or abs(top - y - .36) > .001 + eps or abs(w - bottom - .36) > .001 + eps
            or cells[0][1] != top or cells[-1][3] != bottom or any(a[3] != b[1] for a, b in zip(cells, cells[1:]))
            or any(a != left or c != right or abs(d - top - 15.15 * n) > .16 + eps
                   for (a, _, c, d), n in zip(cells, stops))):
        return None

    return x, y, z, w


def _revised_tags(
    version: str, page: LayoutPage, titles: tuple[Line, ...], frame: Box, edges: tuple[Edge, ...],
    images: tuple[ImageBox, ...], excluded: set[str],
) -> bool:
    """개정판 저장 태그 그림의 여섯 명칭과 바깥 공백·다섯 이미지 및 원래 획을 대조한다."""
    key = {
        ("1.0a", 82): "86ea8699b96c923b22eae68b58e749a899d88a6ec3b3f1e796493a90b48c897b",
        ("1.0b", 82): "846d682fe1fdbe15f3a843a54fca769e66751223566710fbca14c54f94a89d9f",
        ("1.0c", 82): "acc093927d17af6500657270c8e732c959e236f58b63e174b672da483a500c51",
        ("1.0d", 84): "b11b542462203cae9a9a4e2abe71c9c4ffd959f5140b1624acecdcf35687edd8",
        ("1.0e", 84): "b11b542462203cae9a9a4e2abe71c9c4ffd959f5140b1624acecdcf35687edd8",
        ("1.1", 134): "1a698a4b58b694fa1d155c4acb549b86f38f7946a3b31e96e51f3a193d831e73",
        ("1.2", 135): "b6708e9cfcf050565bc230c9c1e8a658e8f046c36f20ea692905586edd5ff014",
        ("1.3", 137): "60ece78b8e5537883f61cbcf9068d30603d896b549502be6a532ff9783685d08",
    }.get((version, page.number))

    if (not key or page.printed_label != str(page.number) or len(edges) != (30 if version == "1.0a" else 42)
            or len(images) != 5 or len({i.id for i in images}) != 5):
        return False

    lines = tuple(l for l in page.lines if titles[1].bbox[3] < l.bbox[3] and l.bbox[1] < frame[3] + 4.5)
    names = ("Storage Tag Size", "Storage and Reference Space", "Most Significant Bits",
             "Least Significant Bits", "Reference Tag", "Storage Tag", " ")

    if tuple(l.text for l in lines) != names or not _printed_block(page, lines[:-1], excluded):
        return False

    blank = lines[-1]
    part = blank.fragment

    if (len(blank.chars) != 1 or blank.rotation != 0 or part.rotation != 0 or part.page != page.number
            or part.role != "content" or part.raw_text != " " or blank.chars[0].text != " "
            or part.char_ids != (blank.chars[0].id,) or part.bbox != blank.bbox or blank.bbox != blank.chars[0].bbox
            or blank.chars[0].id in excluded or blank.maps != (TextMap("text", 0, 1, 0, 0, 1, False),)):
        return False

    records = [_pi_digest(titles + lines, edges)]
    records.extend(i.id + " " + " ".join(f"{x:.6f}" for x in i.bbox) for i in images)

    return hashlib.sha256("\n".join(records).encode("utf-8")).hexdigest() == key


def _revised_copy(
    version: str, page: LayoutPage, title: Line, edges: tuple[Edge, ...], chars: tuple[Char, ...],
    protection: bool, excluded: set[str],
) -> bool:
    """개정판 복사 그림의 화살표와 전체 인쇄 및 떨어져 있는 이름·설명의 대응을 확인한다."""
    key = _copy_imprint(version, page.number)
    expected = (228 if version == "1.0a" else 234) if protection else 96

    if (not key or page.printed_label != str(page.number) or len(edges) != expected
            or len(chars) != (230 if protection else 127)):
        return False

    first = int(title.chars[-1].id.split(":c")[1]) + 1

    if any(c.id != f"p{page.number}:c{first + i}" or c.id in excluded or len(c.text) != 1 or c.rotation != 0
           or c.bbox[0] >= c.bbox[2] or c.bbox[1] >= c.bbox[3] for i, c in enumerate(chars)):
        return False

    top = title.bbox[3]
    bottom = top + (216 if protection else 205)
    lines = tuple(l for l in page.lines if top < l.bbox[3] and l.bbox[1] < bottom)
    gaps = {} if protection else {4: (7, 15), 6: (7, 17, 25)}

    if len(lines) != (18 if protection else 8) or sum(len(l.chars) for l in lines) != len(chars):
        return False

    for i, line in enumerate(lines):
        part = line.fragment
        raw = "".join(c.text for c in line.chars)

        if (not raw or line.rotation != 0 or part.page != page.number or part.role != "content" or part.rotation != 0
                or part.char_ids != tuple(c.id for c in line.chars) or part.raw_text != raw or part.bbox != line.bbox
                or len(line.text) != len(raw) + len(gaps.get(i, ())) or len(line.maps) != len(line.text)):
            return False

        pos = 0

        for j, (text, mapping) in enumerate(zip(line.text, line.maps)):
            if j in gaps.get(i, ()):
                if text != " " or mapping != TextMap("text", j, j + 1, None, None, None, True):
                    return False
            elif (pos >= len(raw) or text != raw[pos]
                  or mapping != TextMap("text", j, j + 1, 0, pos, pos + 1, False)):
                return False
            else:
                pos += 1

    return _pi_digest((title, *lines), edges) == key


def _copy_imprint(version: str, number: int) -> str | None:
    """개정판의 복사 범위·보호 정보 처리 그림을 대조할 인쇄 지문을 구한다."""
    return {
        ("1.0a", 27): "1b789936dc0376d767be0b4903e48c912cba6d47df3b605a12cbc204a05250a2",
        ("1.0a", 92): "83070159b5e6b110987a184bdf1e81ca1678738090a32e2537fd1ccb443475a2",
        ("1.0b", 27): "709d1175be0a2a0984b51ebc42ddfaea8dbef175b7ab14cd58087b3104ee730d",
        ("1.0b", 92): "5b83a8f59f39c8b0b075b97ff3e6a0011a83daf2fe241cf233b64b9ee386ef52",
        ("1.0c", 27): "cd8cd3bdf870ae75debc57cde64e5ee87832ea1f57e369e0a30495c4057294fc",
        ("1.0c", 92): "8faf49e72f9394440a99e3141ee6e519675b564367b6a699c8316737a24cf309",
        ("1.0d", 28): "7329b4787bce74d3da361d8caeed30b6d56f9efe12eb90da23c0949081546732",
        ("1.0d", 94): "7a64db8cfc6552c273780648b822b17474efdecbe64d7698ecdc9185ee235586",
        ("1.0e", 28): "c5875b49f5586b499681e06d5ef2d6baf4ead6f14314a41bd3f6ffedee907e6b",
        ("1.0e", 94): "b7f88a10a64018b755c43edd6114d9a47d796f4ce87a958f1475895b38500d3e",
        ("1.1", 37): "c4026490ddeccff1cab6e9bcbf0953ae1bd222ad8f0384b569cd95546d4fb427",
        ("1.2", 38): "4e95fd69c3ef5aa8e7f625a5667c4b65b770b35813b982c24c01b0d007e6fcc9",
        ("1.3", 38): "d6a5b96a283964cccf0e578204e57afc2e84f3463d64662d538ac8415963f4e6",
    }.get((version, number))


def _format_grid(grid: TableCandidate, middle: tuple[Edge, ...]) -> bool:
    """1.2의 형식 목록 한가운데에 격자로 검출된 네모 아홉 칸을 대조한다."""
    if (len(grid.cells) != 9 or None in grid.cells or len(middle) != 64
            or Counter(e.orientation for e in middle) != {"h": 32, "v": 32}):
        return False

    left, top, right, bottom = grid.bbox
    cells = sorted(grid.cells, key=lambda cell: cell[1])

    if (cells[-1][3] != bottom or any(a != left or z != right for a, _, z, _ in cells)
            or any(c[1] != pos for c, pos in zip(cells, (top, *(row[3] for row in cells[:-1]))))):
        return False

    points = (left, right, top, *(c[3] for c in cells))

    return tuple(round(x, 6) for x in points) == (
        198.899767, 429.339303, 414.391031, 443.070915, 471.136948, 499.202980,
        527.769270, 557.152417, 584.980721, 607.406984, 612.847717, 633.449167,
    )


def _format_parts(
    boxes: tuple[Box, ...], strokes: tuple[tuple[Edge, ...], ...], edges: tuple[Edge, ...],
    grid: TableCandidate | None,
) -> bool:
    """형식 목록의 좌우 괄호와 가운데의 선 또는 격자를 세 후보의 원래 위치에 대응시킨다."""
    if len(boxes) != 3 or len(strokes) != 3:
        return False

    left = tuple(e for e in edges if e.bbox[0] < 195)
    middle = tuple(e for e in edges if 195 <= e.bbox[0] <= 433)
    right = tuple(e for e in edges if e.bbox[0] > 433)

    if (len(left), len(middle), len(right)) != (16, 64, 15):
        return False

    for i, group in enumerate((left, middle, right)):
        if i == 1 and grid is not None:
            if grid.bbox != boxes[i] or strokes[i] or not _format_grid(grid, middle):
                return False

            continue

        area = (min(e.bbox[0] for e in group), min(e.bbox[1] for e in group),
                max(e.bbox[2] for e in group), max(e.bbox[3] for e in group))

        if area != boxes[i] or Counter(group) != Counter(strokes[i]):
            return False

    return True


def format_region(
    version: str, page: LayoutPage, title: Line, boxes: tuple[Box, ...], strokes: tuple[tuple[Edge, ...], ...],
    excluded: set[str],
) -> Box | None:
    """형식 목록 한 장의 제목과 양쪽 괄호·설명까지 들어간 인쇄 영역을 대조한다."""
    expected = {
        ("1.1", 150): "dc908f2634ad7a1b43919ccddfa8b1caf2c7b8ea19c3d00d438acedee09d8c91",
        ("1.2", 151): "518b6ec9a9e35611ed172818fbb7fa89633738f0ade223ac986e264be67a9d80",
        ("1.3", 161): "0282239507554fd5a890d2628694d3f7402d62b9b52012fcc71a45ab9f29ed6e",
    }.get((version, page.number))

    if (not expected or page.printed_label != str(page.number) or page.failed or page.margin_numbers
            or (page.width, page.height) != (612, 792) or not title.caption):
        return None

    top = title.bbox[3]
    bottom = top + 240
    lines = tuple(l for l in page.lines if top < l.bbox[3] and l.bbox[1] < bottom)
    edges = tuple(e for e in page.edges if top < e.bbox[3] and e.bbox[1] < bottom)
    grids = tuple(t for t in page.table_candidates if top < t.bbox[3] and t.bbox[1] < bottom)

    if (len(lines) != 18 or len(edges) != 95 or len(grids) != (1 if version == "1.2" else 0)
            or any(top < b.bbox[3] and b.bbox[1] < bottom for b in page.image_boxes)
            or not _format_parts(boxes, strokes, edges, grids[0] if grids else None)
            or not _example_print(page, title, lines, edges, excluded, expected, bottom)):
        return None

    bounds = boxes + tuple(l.bbox for l in lines)

    return (min(b[0] for b in bounds) - 1, min(b[1] for b in bounds) - 1,
            max(b[2] for b in bounds), max(b[3] for b in bounds))


def _example_print(
    page: LayoutPage, title: Line, lines: tuple[Line, ...], edges: tuple[Edge, ...], excluded: set[str],
    expected: str, bottom: float,
) -> bool:
    """형식 목록과 포트·속도 제한 그림의 내부 원문과 끝 공백을 따로 대조한다."""
    if (not expected or len(lines) < 2 or title not in page.lines or not title.bold or not title.caption
            or not _printed_block(page, (title,), excluded) or not _printed_block(page, lines[:-1], excluded)):
        return False

    last = lines[-1]
    blank = last.fragment

    if (len(last.chars) != 1 or last.rotation != 0 or last.text != " " or last.chars[0].text != " "
            or blank.char_ids != (last.chars[0].id,) or blank.raw_text != " " or blank.role != "content"
            or blank.page != page.number or blank.rotation != 0 or last.chars[0].id in excluded
            or last.chars[0].rotation != 0 or blank.bbox != last.bbox or last.bbox != last.chars[0].bbox
            or last.maps != (TextMap("text", 0, 1, 0, 0, 1, False),)):
        return False

    chars = tuple(c for line in page.lines for c in line.chars if title.bbox[3] < c.bbox[3] and c.bbox[1] < bottom)

    if chars != tuple(c for line in lines for c in line.chars):
        return False

    return _pi_digest((title, *lines), edges) == expected


def rate_region(
    page: LayoutPage, title: Line, box: Box, strokes: tuple[Edge, ...], excluded: set[str],
) -> Box | None:
    """1.3의 포트 그래프와 이중 포트 예제 및 토큰 버킷 그림의 설명과 선을 한 영역으로 확인한다."""
    source = {
        169: (170, 20, 49, "8958fcb87b5ef471823ace365c02a72b90a41d57038cb0cb4d2b8e74674f3445"),
        171: (170, 18, 68, "d6452ca6f3b9417baa697303e14660c832c3e3a7a5efd5a508f87834d48484cd"),
        176: (165, 17, 87, "7a7fe72512a2e8e80b1ca73689f7721fcfd19e4b2a1821303a95612b32a43a7e"),
    }.get(page.number)

    if (not source or page.printed_label != str(page.number) or page.failed or page.margin_numbers
            or (page.width, page.height) != (612, 792)):
        return None

    height, count, amount, expected = source
    top = title.bbox[3]
    bottom = top + height
    lines = tuple(l for l in page.lines if top < l.bbox[3] and l.bbox[1] < bottom)
    edges = tuple(e for e in page.edges if top < e.bbox[3] and e.bbox[1] < bottom)

    if (len(lines) != count or len(edges) != amount or Counter(edges) != Counter(strokes)
            or any(top < b.bbox[3] and b.bbox[1] < bottom for b in (*page.table_candidates, *page.image_boxes))
            or box != (min(e.bbox[0] for e in edges), min(e.bbox[1] for e in edges),
                       max(e.bbox[2] for e in edges), max(e.bbox[3] for e in edges))
            or not _example_print(page, title, lines, edges, excluded, expected, bottom)):
        return None

    bounds = (box, *(l.bbox for l in lines))

    return (min(b[0] for b in bounds) - 1, min(b[1] for b in bounds) - 1,
            max(b[2] for b in bounds) + 1, max(b[3] for b in bounds) + 1)
