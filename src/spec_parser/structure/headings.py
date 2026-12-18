"""절 제목과 번호 자리의 원문 이미지 정렬을 확인한다."""

from __future__ import annotations

import re

from spec_parser.types import Edge, ImageBox, Line, TableCandidate


def number_image(
    line: Line, number: str, images: tuple[ImageBox, ...], tables: tuple[TableCandidate, ...],
    edges: tuple[Edge, ...], lines: tuple[Line, ...],
) -> ImageBox | None:
    """절 번호가 놓일 자리의 고립된 이미지를 찾는다. 이미지 내용은 읽지 않는다."""

    if (not line.bold or line.caption or line.rotation != 0 or not line.chars or line.size <= 0
            or not line.text.strip() or not line.text.startswith(" ") or line.text != line.fragment.raw_text
            or not re.fullmatch(r"[1-9][0-9]*(?:\.[0-9]+){2,5}", number)
            or not any(p is line for p in lines) or line.text != "".join(c.text for c in line.chars)):
        return None

    first = line.chars[0]
    prefix = f"p{line.fragment.page}:c"

    if not re.fullmatch(rf"{prefix}[0-9]{{1,15}}", first.id):
        return None

    start = int(first.id[len(prefix):])
    a, top, b, bottom = line.bbox
    size = line.size
    eps = 1e-9

    if any(c.id != f"{prefix}{start + i}" or c.rotation != 0 or len(c.text) != 1
           or c.font != first.font or "bold" not in c.font.lower() or abs(c.size - size) > .1 + eps
           or abs(c.bbox[1] - top) > .1 + eps or i and c.bbox[0] <= line.chars[i - 1].bbox[0]
           for i, c in enumerate(line.chars)):
        return None

    width = (len(number) - .5 * number.count(".")) * .55 * size
    head = next(c for c in line.chars if c.text.strip())
    allowance = min(.75, .25 * (first.bbox[2] - first.bbox[0]))
    candidates = [im for im in images for x, y, z, w in (im.bbox,)
                  if -allowance - eps <= a - z <= .25 * size + eps
                  and .75 * size - eps <= head.bbox[0] - z <= 1.6 * size + eps
                  and .8 * width - eps <= z - x <= 1.15 * width + eps
                  and .65 * size - eps <= w - y <= size + eps and top - .5 - eps <= y < w <= bottom + .5 + eps
                  and abs(y + w - top - bottom) <= .25 * size + 2 * eps]

    if len(candidates) != 1:
        return None

    image = candidates[0]
    left, y, _, w = image.bbox
    low, high = min(y, top), max(w, bottom)

    if (any(p is not line and low < p.bbox[3] and p.bbox[1] < high and p.text.strip() for p in lines)
            or any(obj is not image and left < z and x < b and low < end and begin < high
                   for obj in (*images, *tables, *edges) for x, begin, z, end in (obj.bbox,))):
        return None

    return image
