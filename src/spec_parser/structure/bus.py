"""SMBus와 I2C 전송 그림의 신호와 경계를 원문에서 확인한다."""

from __future__ import annotations

import re

from spec_parser.types import Box, LayoutPage, Line, TableCandidate


def _signal_frame(page: LayoutPage, box: Box, marks: tuple[Line, ...]) -> bool:
    """세로로 인쇄한 버스 신호의 양옆과 위아래를 둘러싼 원문 획을 확인한다."""
    x, y, z, w = box
    height = w - y
    eps = .01 + 1e-9
    strokes = [edge.bbox for edge in page.edges for a, b, c, d in (edge.bbox,)
               if x <= (a + c) / 2 <= z and y <= (b + d) / 2 <= w]

    if not strokes or any(a < x - eps or b < y - eps or c > z + eps or d > w + eps for a, b, c, d in strokes):
        return False

    count = len(marks) + sum(line.text in ("Ack", "NACK") for line in marks)

    if not _signal_corners(strokes, height, count):
        return False

    # 원본의 회전 행렬 오차 때문에 수직선도 other로 들어올 수 있다.
    sides = {a for a, b, c, d in strokes if c - a <= eps and d - b >= .84 * height}
    bars = [(a, b, c) for a, b, c, d in strokes if d - b <= eps and c - a > eps]

    if not sides or min(sides) - x > 3 or z - max(sides) > 3:
        return False

    for line in marks:
        left, top, right, bottom = line.bbox
        middle = (left + right) / 2

        if (not any(abs(a - left) <= 1.5 for a in sides) or not any(abs(a - right) <= 1.5 for a in sides)
                or not any(a < middle < c and y <= b < top and b - y <= 3 for a, b, c in bars)
                or not any(a < middle < c and bottom < b <= w and w - b <= 3 for a, b, c in bars)):
            return False

    return True


def _signal_row(page: LayoutPage, box: Box) -> tuple[str, ...]:
    """행 안에서 세로 신호와 그 직전의 굵은 바이트 값이 번갈아 나타나는지 대조한다."""
    x, y, z, w = box
    lines = [line for line in page.lines if x < line.bbox[2] and line.bbox[0] < z
             and y < line.bbox[3] and line.bbox[1] < w]

    if not lines or any(
        line.rotation not in (0, 90) or not line.chars or a < x or b < y or c > z or d > w
        or any(not re.fullmatch(r"(?:[A-Z]{6}\+)?Calibri(?:-Bold)?", ch.font) for ch in line.chars)
        for line in lines for a, b, c, d in (line.bbox,)
    ):
        return ()

    marks = tuple(sorted((line for line in lines if line.rotation == 90), key=lambda line: line.bbox[0]))
    values = [line for line in lines if line.rotation == 0 and line.bold]

    if len(marks) < 2 or not values or not _signal_frame(page, box, marks):
        return ()

    trace = []
    start = x

    for mark in marks:
        left, top, right, bottom = mark.bbox

        if (mark.text not in ("Start", "Restart", "Ack", "NACK", "Stop") or mark.bold or mark.caption
                or mark.text != mark.fragment.raw_text or left < start or abs(top + bottom - y - w) > 3):
            return ()

        if mark.text in ("Ack", "NACK"):
            fields = [v for v in values if start < v.bbox[0] < v.bbox[2] < left]

            if (len(fields) != 1 or not re.fullmatch(r"[0-9A-F]{2}h", fields[0].text)
                    or fields[0].text != fields[0].fragment.raw_text or fields[0].bbox[1] <= (y + w) / 2):
                return ()

            trace.append(fields[0].text)

        trace.append(mark.text)
        start = right

    return tuple(trace) if len(trace) == len(values) + len(marks) else ()


def _transfer_bounds(
    page: LayoutPage, title: Line, boxes: tuple[Box, ...], labels: tuple[Line, ...],
) -> Box | None:
    """원래 도해와 표식 이외의 글자·획·이미지를 포함하지 않는 범위만 반환한다."""
    boxes_all = boxes + tuple(line.bbox for line in labels)
    x = min(b[0] for b in boxes_all) - .5
    y = min(b[1] for b in boxes_all) - .5
    z = max(b[2] for b in boxes_all) + .5
    w = max(b[3] for b in boxes_all) + .5
    top = title.bbox[3]

    if not 0 <= x < z <= page.width or not 0 <= y < w <= page.height or not 0 < y - top <= 3 * title.size:
        return None

    tables = [t for t in page.table_candidates for a, c, b, d in (t.bbox,) if x < b and a < z and top < d and c < w]

    if tables and (len(tables) != 1 or labels or len(boxes) != 1 or not title.text.startswith("Example 1: ")
                   or not _signal_grid(page, tables[0], boxes[0])):
        return None

    for item in (*page.edges, *page.image_boxes):
        a, c, b, d = item.bbox

        if x < b and a < z and top < d and c < w and not any(
            l <= a <= b <= r and u <= c <= d <= v for l, u, r, v in boxes
        ):
            return None

    ids = []

    for line in page.lines:
        a, b, c, d = line.bbox

        if c <= x or z <= a or d <= top or w <= b:
            continue

        if line not in labels and not any(l <= a < c <= r and u <= b < d <= v for l, u, r, v in boxes):
            if d <= y and not line.text.strip():
                continue

            return None

        ids.extend(ch.id for ch in line.chars)

    if not ids or any(not re.fullmatch(rf"p{page.number}:c[0-9]{{1,19}}", ident) for ident in ids):
        return None

    start = min(int(ident.partition(":c")[2]) for ident in ids)

    if set(ids) != {f"p{page.number}:c{start + i}" for i in range(len(ids))}:
        return None

    return x, y, z, w


def mux_region(page: LayoutPage, title: Line, boxes: tuple[Box, ...]) -> Box | None:
    """쓰기와 읽기 두 묶음이 한 캡션에 대응하면 왼쪽 표식과 원래 획을 함께 감싼다."""

    if (page.failed or len(boxes) != 2 or not title.bold or not title.caption or title.rotation != 0
            or not title.chars or title.fragment.page != page.number or title.text != title.fragment.raw_text
            or not re.fullmatch(r"Figure [1-9][0-9]*: (?:SMBus/I2C|2-Wire) Mux Read and Write Command Format *", title.text)):
        return None

    left, right = boxes
    h = left[3] - left[1]
    width = left[2] - left[0]

    if (not 2 * title.size <= h <= 4 * title.size or not 3 * h <= width <= 6 * h
            or not h < right[0] - left[2] < 4 * h or abs(width - right[2] + right[0]) > 1
            or abs(left[1] - right[1]) > .5 or abs(left[3] - right[3]) > .5):
        return None

    names = []

    for name, box in zip(("Write", "Read"), boxes):
        x, y, z, w = box
        hits = [line for line in page.lines if line.text == line.fragment.raw_text == name
                and line.rotation == 0 and not line.bold and not line.caption and .25 * h < line.size < .4 * h
                and .5 * line.size <= x - line.bbox[2] <= 1.5 * line.size
                and abs(line.bbox[1] + line.bbox[3] - y - w) <= 3]

        if len(hits) != 1 or not any(x <= a < b <= z and y <= c < d <= w
                                     for im in page.image_boxes for a, c, b, d in (im.bbox,)):
            return None

        names.append(hits[0])

    a = _signal_row(page, left)
    b = _signal_row(page, right)

    if (a != ("Start", "E8h", "Ack", "02h", "Ack", "01h", "Ack", "Stop")
            or b != ("Start", "E9h", "Ack", "02h", "Ack", "01h", "NACK", "Stop")):
        return None

    return _transfer_bounds(page, title, boxes, tuple(names))


def _example_title(title: Line) -> str:
    """굵은 예제 번호에 이어 대상과 전송 방식이 적힌 한 줄을 구별한다."""
    chars = title.chars
    text = title.text

    if (title.rotation != 0 or title.bold or title.caption or text != title.fragment.raw_text
            or not re.fullmatch(r"Example [1-4]: [^:\r\n]+: *", text)
            or len(text) != len(chars) or not 9 <= title.size <= 11):
        return ""

    prefix = f"p{title.fragment.page}:c"

    if not re.fullmatch(rf"{prefix}[0-9]{{1,19}}", chars[0].id):
        return ""

    start = int(chars[0].id[len(prefix):])

    for i, char in enumerate(chars):
        font = "Arial-BoldMT" if i < 10 else "ArialMT"

        if (char.rotation != 0 or char.id != f"{prefix}{start + i}" or char.text != text[i]
                or abs(title.size - char.size) > .01 or not re.fullmatch(rf"(?:[A-Z]{{6}}\+)?{font}", char.font)):
            return ""

    names = {
        "1": "SMBus block read of the drive’s status (status flags, SMART warnings, temperature)",
        "2": "SMBus block read of the drive’s static data (VID and serial number)",
        "3": "SMBus send byte to reset Arbitration bit",
        "4": "I2C read of status and vendor content, I2C allows reading across SMBus block boundaries",
    }
    number = text[8]

    return number if text[11:].rstrip() == names[number] + ":" else ""


def _example_sequence(number: str, rows: tuple[tuple[str, ...], ...]) -> bool:
    """전송 모양과 시작·끝·신호의 순서가 예제 표제 및 표시한 길이와 맞는지 본다."""

    if (number not in ("1", "2", "3", "4") or not all(rows)
            or len(rows) != (1 if number in ("1", "3") else 3)):
        return False

    trace = tuple(signal for row in rows for signal in row)

    if number == "3":
        return trace == ("Start", "D4h", "Ack", "FFh", "Ack", "Stop")

    code = "08h" if number == "2" else "00h"

    if (trace[:8] != ("Start", "D4h", "Ack", code, "Ack", "Restart", "D5h", "Ack")
            or trace[-2:] != ("NACK", "Stop") or any(t != "Ack" for t in trace[9:-2:2])):
        return False

    data = trace[8:-2:2]
    lengths = {"1": ("06h",), "2": ("16h",), "4": ("06h", "16h")}
    index = 0

    for length in lengths[number]:
        if index >= len(data) or data[index] != length:
            return False

        # 길이 바이트와 맨 끝의 검사 바이트가 블록마다 하나씩 있다.
        index += 2 + int(length[:-1], 16)

    return index == len(data) and len(trace) == 9 + 2 * index


def example_region(page: LayoutPage, title: Line, boxes: tuple[Box, ...]) -> Box | None:
    """버스 전송 예제의 시작부터 마지막 정지 신호까지 한 그림으로 감싼다."""
    number = _example_title(title)

    if (not number or page.failed or title.fragment.page != page.number or not boxes
            or len(boxes) != (1 if number in ("1", "3") else 3)):
        return None

    x, y, z, w = boxes[0]
    height = w - y
    eps = 1e-9

    beveled = any(.09 + 1e-9 < c - a < .13 - 1e-9 and .09 + 1e-9 < d - b < .13 - 1e-9
                  and x <= a and c <= z and y <= b and d <= w
                  for edge in page.edges for a, b, c, d in (edge.bbox,))
    minimum = .35 if beveled and number in ("1", "4") else .8

    if (not 2.5 * title.size - eps <= height <= 4 * title.size + eps or not 0 < x - title.bbox[0] < 2 * title.size
            or not minimum * title.size - eps <= y - title.bbox[3] <= 3 * title.size + eps):
        return None

    for i, (a, b, c, d) in enumerate(boxes):
        if (abs(d - b - height) > .5 + eps or not 2 * height < c - a < 16 * height
                or i and not .1 * height - eps <= b - boxes[i - 1][3] <= .3 * height + eps
                or i and not .4 * height - eps <= a - x <= .6 * height + eps or c > z + .5 + eps):
            return None

    rows = tuple(_signal_row(page, box) for box in boxes)

    if not _example_sequence(number, rows):
        return None

    return _transfer_bounds(page, title, boxes, ())


def _signal_corners(strokes: list[Box], height: float, count: int) -> bool:
    """잘린 모서리마다 바깥으로 뻗은 양쪽 변의 끝점을 하나씩만 대응시킨다."""
    eps = .01 + 1e-9
    corners = [(a, b, c, d) for a, b, c, d in strokes if min(c - a, d - b) > eps]

    if not corners:
        return True

    if len(corners) != 4 * count:
        return False

    ends = {(r, s, sign) for a, b, c, d in strokes if c - a <= eps and d - b >= .84 * height
            for r, s, sign in ((a, b, 1), (c, d, -1))}
    tips = {(r, s, sign) for a, b, c, d in strokes if d - b <= eps and c - a > 1
            for r, s, sign in ((a, b, 1), (c, d, -1))}

    for a, b, c, d in corners:
        if not (.09 + 1e-9 < c - a < .13 - 1e-9 and .09 + 1e-9 < d - b < .13 - 1e-9):
            return False

        matches = [(end, tip) for x0, x1, dx in ((a, c, 1), (c, a, -1))
                   for y0, y1, dy in ((b, d, -1), (d, b, 1))
                   for end in ends if end[2] == dy and max(abs(end[0] - x0), abs(end[1] - y0)) <= .001 + 1e-9
                   for tip in tips if tip[2] == dx and max(abs(tip[0] - x1), abs(tip[1] - y1)) <= .001 + 1e-9]

        if len(matches) != 1:
            return False

        end, tip = matches[0]
        ends.remove(end)
        tips.remove(tip)

    return True


def _signal_grid(page: LayoutPage, table: TableCandidate, box: Box) -> bool:
    """첫 번째 읽기 예제의 25개 신호·바이트와 겹친 원본 격자를 확인한다."""
    x, y, z, w = table.bbox
    unit = (z - x) / 58
    half = (w - y) / 2

    if (unit <= 0 or half <= 0 or not 2 + 1e-9 < half / unit < 2.2 - 1e-9
            or (x, y) != box[:2] or len(table.cells) != 38):
        return False

    expected = set()
    columns = []
    offset = 0

    for width in (1, 4, 1, 4, 1, 1, 4, 1, *((4, 1) * 8), 1):
        end = offset + width
        columns.append((offset, 0, end, 2))
        expected.add((offset, int(width == 4), end, 2))

        if width == 4:
            split = end - 1 if offset in (1, 12) else end
            expected.add((offset, 0, split, 1))

            if split < end:
                expected.add((split, 0, end, 1))

        offset = end

    tops = [cell for cell in expected if cell[3] == 1]

    for cell in table.cells:
        if cell is None:
            return False

        a, b, c, d = cell
        indices = ((a - x) / unit, (b - y) / half, (c - x) / unit, (d - y) / half)
        key = tuple(round(v) for v in indices)

        if key not in expected or any(abs(round(v) - v) > .002 + 1e-9 for v in indices):
            return False

        expected.remove(key)

    return _grid_ink(page, box, columns + tops, unit, half)


def _grid_ink(page: LayoutPage, box: Box, frames: list[tuple[int, int, int, int]], unit: float, half: float) -> bool:
    """전체 구획과 위쪽 칸의 이중 실선 및 구획별 바탕 그림을 대조한다."""
    x, y, z, w = box
    strokes = [e.bbox for e in page.edges for a, b, c, d in (e.bbox,) if x <= a <= c <= z and y <= b <= d <= w]
    images = sorted(i.bbox for i in page.image_boxes for a, b, c, d in (i.bbox,)
                    if x <= a <= c <= z and y <= b <= d <= w)

    if len(strokes) != 304 or len(images) != 25 or len(frames) != 38:
        return False

    sides = []

    for a, b, c, d in frames:
        sides.extend(((a, b, c, b), (a, d, c, d), (a, b, a, d), (c, b, c, d)))

    remaining = sides * 2

    for a, b, c, d in strokes:
        indices = ((a - x) / unit, (b - y) / half, (c - x) / unit, (d - y) / half)
        key = tuple(round(v) for v in indices)

        if any(abs(round(v) - v) > .002 + 1e-9 for v in indices) or key not in remaining:
            return False

        remaining.remove(key)

    eps = 1e-9

    for (a, _, c, _), (l, t, r, u) in zip(frames[:25], images, strict=True):
        if (not .3 - eps <= l - x - a * unit <= .36 + eps or not .3 - eps <= t - y <= .36 + eps
                or not 1.89 - eps <= r - x - c * unit <= 1.95 + eps
                or not 1.98 - eps <= u - y - 2 * half <= 2.03 + eps):
            return False

    return images[-1][2] == z and max(i[3] for i in images) == w
