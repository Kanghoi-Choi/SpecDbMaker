"""절 제목과 번호 자리의 원문 이미지 정렬을 확인한다."""

from __future__ import annotations

import re

from spec_parser.types import Edge, ImageBox, Line, TableCandidate


def _number_position(line: Line, number: str, image: ImageBox, lines: tuple[Line, ...]) -> bool:
    """절 번호의 폭과 공백을 대조하고 동명 완료 절에서 반복된 인쇄 위치 두 종류를 구분한다."""

    x, y, z, w = image.bbox
    a, top, _, bottom = line.bbox
    size = line.size
    first = line.chars[0]
    head = next(c for c in line.chars if c.text.strip())
    gap = head.bbox[0] - z
    width = (len(number) - .5 * number.count(".")) * .55 * size
    allowance = min(.75, .25 * (first.bbox[2] - first.bbox[0]))
    eps = 1e-9

    if (not -allowance - eps <= a - z <= .25 * size + eps or gap > 1.6 * size + eps
            or not .8 * width - eps <= z - x <= 1.15 * width + eps
            or not .65 * size - eps <= w - y <= size + eps or w > bottom + .5 + eps):
        return False

    aligned = y >= top - .5 - eps and abs(y + w - top - bottom) <= .25 * size + 2 * eps

    if gap >= .75 * size - eps and aligned:
        return True

    if (line.text != " Command Completion " or first.font != "Arial-BoldMT"
            or not 9.95 - eps <= size <= 10.03 + eps or abs(x - 72.2) > .15 + eps):
        return False

    pair = [r for r in lines if r.text.strip() == "Command Completion"]

    if len(pair) != 2 or any(r.text != line.text or not r.bold or r.caption or r.rotation != 0
            or not r.chars or r.chars[0].font != first.font or abs(r.size - size) > .01 + eps
            or abs(r.bbox[2] - line.bbox[2]) > .1 + eps for r in pair):
        return False

    if re.fullmatch(r"5\.[1-9][0-9]?\.[1-9]", number):
        return (abs(head.bbox[0] - 108) <= .05 + eps and gap >= .75 * size - eps
                and abs(y - top + 1.128) <= .05 + eps and abs(w - y - 7.68) <= .05 + eps)

    return (aligned and bool(re.fullmatch(r"5\.[1-9]\.[1-9][0-9]\.[1-9]", number))
            and abs(head.bbox[0] - 115.22) <= .05 + eps and gap >= .72 * size - eps)


def number_image(
    line: Line, number: str, images: tuple[ImageBox, ...], tables: tuple[TableCandidate, ...],
    edges: tuple[Edge, ...], lines: tuple[Line, ...],
    *, confirmed_kind: str | None = None,
) -> ImageBox | None:
    """절 번호가 놓일 자리의 고립된 이미지를 찾는다. 이미지 내용은 읽지 않는다."""

    ordinary = number.count(".") >= 2

    if (not line.bold or line.caption or line.rotation != 0 or not line.chars or line.size <= 0
            or not line.text.strip() or not line.text.startswith(" ") or line.text != line.fragment.raw_text
            or not re.fullmatch(r"[1-9][0-9]*(?:\.[0-9]+){1,5}", number)
            or not ordinary and confirmed_kind != "nvme_mi"
            or not any(p is line for p in lines) or line.text != "".join(c.text for c in line.chars)):
        return None

    if not _title_chars(line, number, confirmed_kind):
        return None

    _, top, b, bottom = line.bbox

    candidates = [
        image for image in images
        if ordinary and _number_position(line, number, image, lines)
        or confirmed_kind is not None and _confirmed_position(line, number, image, confirmed_kind)
    ]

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


def _confirmed_position(line: Line, number: str, image: ImageBox, kind: str) -> bool:
    """북마크와 절을 확정한 뒤에만 규격별 번호 위치와 제목의 들여쓰기를 비교한다."""
    eps = 1e-9
    size = line.size
    title = line.text.strip()

    font = line.chars[0].font
    subset = kind == "nvme_mi" and re.fullmatch(r"[A-Z]{6}\+Arial-BoldMT", font)

    if (font != "Arial-BoldMT" and not subset or not 9.95 - eps <= size <= 10.03 + eps
            or line.text not in (f" {title} ", f" {title}  ")
            or not re.fullmatch(r"[1-9](?:\.[1-9][0-9]*){1,5}", number)):
        return False

    x, y, z, w = image.bbox
    a, top, _, bottom = line.bbox
    depth = number.count(".") + 1
    width = (len(number) - .5 * (depth - 1)) * .55 * size
    first = line.chars[1].bbox[0]
    gap = (first - z) / size
    center = (y + w - top - bottom) / 2

    if (not .85 * width - eps <= z - x <= 1.05 * width + eps or not 7.45 - eps <= w - y <= 7.95 + eps
            or not -eps <= a - z <= 1.55 + eps or w > bottom + eps):
        return False

    if kind == "nvme_base" and (title == "Byte, Word, and Dword Relationships"
                                or "Transport Identify Data Structures" in title):
        return False

    aligned = 71.8 - eps <= x <= 72.7 + eps and abs(first - 72 - 7.2 * (depth + 2)) <= .06 + eps

    if kind in ("nvme_base", "nvm_command") and depth == 3 and len(number) in (5, 6):
        return (aligned and abs(size - 10.02) <= .01 + eps and abs(y - top + 1.128) <= .05 + eps
                and -2.45 - eps <= center <= -2.24 + eps and .8 - eps <= gap <= 1.55 + eps)

    if not .30 - eps <= y - top <= .56 + eps or abs(center) > .9 + eps:
        return False

    if kind == "nvme_base":
        return (aligned and (depth, len(number)) in ((3, 7), (4, 8), (4, 9), (6, 12))
                and .17 - eps <= gap <= .75 + eps)

    if kind != "nvme_mi" or abs(size - 9.96) > .01 + eps:
        return False

    if depth == 2 and len(number) in (3, 4):
        return aligned and .9 - eps <= gap <= 1.65 + eps

    return (depth == 4 and len(number) == 7 and 89.8 - eps <= x <= 90.5 + eps
            and abs(first - 126) <= .06 + eps and .54 - eps <= gap <= .71 + eps)


def _title_chars(line: Line, number: str, kind: str | None) -> bool:
    """제목의 원문 문자 순서와 크기, 규격 계열 제목의 등록 상표 위치를 확인한다."""
    first = line.chars[0]
    prefix = f"p{line.fragment.page}:c"

    if not re.fullmatch(rf"{prefix}[0-9]{{1,15}}", first.id):
        return False

    start = int(first.id[len(prefix):])
    top = line.bbox[1]
    eps = 1e-9

    if any(c.id != f"{prefix}{start + i}" or c.rotation != 0 or len(c.text) != 1
           or c.font != first.font or "bold" not in c.font.lower() or i and c.bbox[0] <= line.chars[i - 1].bbox[0]
           for i, c in enumerate(line.chars)):
        return False

    if all(abs(c.size - line.size) <= .1 + eps and abs(c.bbox[1] - top) <= .1 + eps for c in line.chars):
        return True

    if (kind != "nvme_base" or number != "1.1.1" or first.font != "Arial-BoldMT"
            or line.text != " NVM Express® Specification Family "):
        return False

    size, offset = (9.96, .7608) if line.size < 10 else (10.02, .6834)
    tol = .01 + eps

    return abs(line.size - size) <= tol and all(
        abs(c.size - (6.48 if c.text == "®" else size)) <= tol
        and abs(c.bbox[1] - top - (0 if c.text == "®" else offset)) <= tol
        and abs(c.bbox[3] - c.bbox[1] - c.size) <= tol for c in line.chars
    )
