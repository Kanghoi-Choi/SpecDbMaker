"""배치와 내용 구성에서 사용하는 표 칸의 원문 선 근거를 확인한다."""

from __future__ import annotations

from spec_parser.types import Box, Edge


def cell_frame(box: Box, edges: tuple[Edge, ...]) -> Box | None:
    """칸의 격자 좌표와 맞는 독립된 원문 테두리를 하나만 찾는다."""
    left, top, right, bottom = box
    tolerance = .01 + 1e-9
    horizontal = {edge.bbox for edge in edges if edge.orientation == "h"
                  and abs(edge.bbox[0] - left) <= 5 and abs(edge.bbox[2] - right) <= 5
                  and edge.bbox[2] - edge.bbox[0] >= .85 * (right - left)}
    vertical = {edge.bbox for edge in edges if edge.orientation == "v"
                and abs(edge.bbox[1] - top) <= 5 + tolerance and abs(edge.bbox[3] - bottom) <= 5 + tolerance}
    rectangles = set()

    for x0, y0, x1, _ in horizontal:
        if abs(y0 - top) > 5:
            continue

        for start, y1, end, _ in horizontal:
            if abs(y1 - bottom) > 5 or y1 - y0 < .75 * (bottom - top):
                continue

            if abs(start - x0) > tolerance or abs(end - x1) > tolerance:
                continue

            if all(any(abs(x - vx) <= tolerance and abs(lower - vx) <= tolerance
                       and abs(y0 - vy) <= tolerance and abs(y1 - vy1) <= tolerance
                       for vx, vy, _, vy1 in vertical) for x, lower in ((x0, start), (x1, end))):
                rectangles.add((x0, y0, x1, y1))

    if len(rectangles) != 1:
        return None

    x0, y0, x1, y1 = rectangles.pop()

    # 외곽의 겹쳐 그린 획과 내부를 가르는 선을 구분한다.
    if any(edge.orientation == "h" and y0 + .1 < b < y1 - .1 and a <= x0 + tolerance and c >= x1 - tolerance
           or edge.orientation == "v" and x0 + .1 < a < x1 - .1 and b <= y0 + tolerance and d >= y1 - tolerance
           for edge in edges for a, b, c, d in (edge.bbox,)):
        return None

    return x0, y0, x1, y1
