"""NVMe Base의 LBA 상태 예시에서 여러 줄의 표제와 값 칸의 개별 안표를 대조한다."""

from __future__ import annotations

import re
from dataclasses import replace

from spec_parser.structure.base_tables import framed_tables, framed_values
from spec_parser.types import Char, LayoutPage, Line, TableCandidate


def _range_title(lines: tuple[Line, ...], count: int) -> bool:
    """숫자가 두 번 나오는 예시 표제에서 실제 번호와 내부 인용을 구분한다."""

    if (len(lines) != (1 if count == 32 else 2)
            or any(not l.caption or not l.bold or not l.chars or l.rotation != 0
                   or not l.text == l.fragment.raw_text == "".join(c.text for c in l.chars)
                   or l.fragment.char_ids != tuple(c.id for c in l.chars) for l in lines)):
        return False

    first = re.fullmatch(r"Figure [1-9][0-9]{0,3}: (.+) ", lines[0].text)

    if not first:
        return False

    if count == 32:
        return first[1] == "Example LBA Range Identifiers returned by LBA Status Information Log Page"

    if first[1] != "Example LBA Status Descriptors for Get LBA Status Command issued for LBA":
        return False

    match = re.fullmatch(r"Range Descriptor ([01]) in Figure [1-9][0-9]{0,3} \(Starting LBA set to (.+)\) ", lines[1].text)

    if not match or not 1 + 1e-9 < lines[1].bbox[1] - lines[0].bbox[3] < 2 - 1e-9:
        return False

    if count == 22:
        return match.groups() == ("1", "15,000, Range Length set to 15,010")

    return count in (9, 36, 42) and match.groups() == ("0", "10, Range Length set to 1,000 ")


def _range_chars(
    page: LayoutPage, candidate: TableCandidate, grid: TableCandidate, excluded: set[str],
) -> tuple[Char, ...]:
    """예시 표제부터 본문 끝까지 연속한 수평 원문을 찾는다."""

    x, y, z, w = grid.bbox
    lines = tuple(sorted((l for l in page.lines if l.text.strip() and 1e-9 < y - l.bbox[3] < 20 - 1e-9
                          and x < l.bbox[0] < l.bbox[2] < z), key=lambda l: l.bbox[1]))

    if not _range_title(lines, len(candidate.cells)):
        return ()

    gap = y - lines[-1].bbox[3]

    if (not (4.44 + 1e-9 < gap < 4.7 - 1e-9 or 6.25 + 1e-9 < gap < 6.34 - 1e-9)
            or any(i.bbox[0] <= z and x <= i.bbox[2] and i.bbox[1] <= w and lines[0].bbox[1] <= i.bbox[3]
                   for i in page.image_boxes)):
        return ()

    title = tuple(c for l in lines for c in l.chars)
    start = re.fullmatch(rf"p{page.number}:c([0-9]+)", title[0].id)
    body = tuple(sorted((c for l in page.lines for c in l.chars for a, b, h, k in (c.bbox,)
                         if x <= (a + h) / 2 <= z and y <= (b + k) / 2 <= w), key=lambda c: (len(c.id), c.id)))

    if (not start or any(c.id != f"p{page.number}:c{i}" or c.id in excluded or c.rotation or len(c.text) != 1
                         for i, c in enumerate(title + body, int(start[1])))):
        return ()

    return body


def _range_layout(candidate: TableCandidate, grids: tuple[TableCandidate, ...]) -> bool:
    """겹친 값 표의 좌우 두 조각과 열의 안쪽에 실제로 있는 세 행을 대조한다."""

    counts = {32: (18, 6, 6), 9: (9,), 36: (15, 6, 6, 6), 42: (21, 6, 6, 6), 22: (15, 6)}

    if (counts.get(len(candidate.cells)) != tuple(len(t.cells) for t in grids)
            or any(c is None for c in candidate.cells)
            or any(abs(x - y) > .4 + 1e-9 for x, y in zip(candidate.bbox, grids[0].bbox))):
        return False

    body, *children = grids
    start = len(body.cells) - len(children) * 3
    parts = list(body.cells[:start])

    for i, child in enumerate(children):
        pos = start + 3 * i
        x, y, z, w = body.cells[pos + 2]
        a, b, c, d = child.bbox

        if (not 5.5 + 1e-9 < a - x < 6 - 1e-9 or not 8.5 + 1e-9 < z - c < 8.9 - 1e-9
                or not .2 + 1e-9 < b - y < .9 - 1e-9 or not .4 + 1e-9 < w - d < .9 - 1e-9
                or not 35.9 + 1e-9 < c - child.cells[1][0] < 43.3 - 1e-9):
            return False

        parts.extend(body.cells[pos:pos + 2])
        parts.extend(((x, y, a, w), (c, y, z, w)))
        parts.extend(child.cells)

    return all(all(abs(a - b) < (1 if j % 2 else .03) - 1e-9 for j, (a, b) in enumerate(zip(u, v)))
               for u, v in zip(sorted(parts), sorted(candidate.cells), strict=True))


def _range_values(count: int, body: tuple[str, ...], parts: tuple[tuple[str, ...], ...]) -> bool:
    """식별자와 두 상태 예시에서 범위의 시작 주소와 블록 수가 각 행에 대응하는지 본다."""

    if body[:3] != ("Bytes ", "Description ", "Value "):
        return False

    prefix = ("03:00 ", "Number of LBA Status Descriptors ", "3 ", "04 ", "Completion Condition ", "2 ")
    reserve = ("07:05 ", "Reserved ", " ")

    if count == 9:
        return body[3:] == prefix and not parts

    if count == 32:
        front = ("03:00 ", "Namespace Element Identifier ", "1 ", "07:04 ", "Number of LBA Range Descriptors ",
                 "2 ", "15:08 ", "Reserved ", " ")
        fields = ("31:16 ", "47:32 ")
        expected = (("10 ", "1,000 "), ("15,000 ", "15,010 "))
    elif count == 22:
        front = (*prefix[:2], "1 ", *prefix[3:], *reserve)
        fields = ("23:08 ",)
        expected = (("15,000 ", "15,010 "),)
    else:
        front = prefix + reserve if count == 42 else reserve
        fields = ("23:08 ", "39:24 ", "55:40 ")
        expected = (("10 ", "30 "), ("550 ", "75 "), ("1,000 ", "10 "))

    start = 3 + len(front)
    label = "Range " if count == 32 else ""
    name = "Range Starting LBA " if count == 32 else "Descriptor Starting LBA "

    return (len(parts) == len(fields) and body[3:start] == front and body[start::3] == fields
            and all(body[start + 3 * i + 1].startswith(f"LBA Range Descriptor {i}: ")
                    and part == ("Description ", "Value ", name, a, label + "Number of Logical Blocks ", b)
                    and body[start + 3 * i + 2] == "".join(part) + " "
                    for i, (part, (a, b)) in enumerate(zip(parts, expected))))


def _range_spaces(grids: tuple[TableCandidate, ...], chars: tuple[Char, ...]) -> bool:
    """각 안표가 끝난 직후의 작은 공백 한 자가 바깥 값 칸에 있는지 확인한다."""

    padding = [(i, c) for i, c in enumerate(chars) if c.size < 1]

    if len(padding) != len(grids) - 1:
        return False

    for child, (i, space) in zip(grids[1:], padding):
        x, y, z, w = child.bbox
        a, b, h, k = space.bbox
        last = [j for j, c in enumerate(chars) for u, v, p, q in (c.bbox,)
                if x < (u + p) / 2 < z and y < (v + q) / 2 < w]

        if (not last or last[-1] + 1 != i or space.text != " " or abs(space.size - .48) >= .01 - 1e-9
                or not .15 + 1e-9 < x - (a + h) / 2 < .2 - 1e-9
                or not .09 + 1e-9 < (b + k) / 2 - w < .2 - 1e-9):
            return False

    return True


def lba_examples(page: LayoutPage, excluded: set[str]) -> LayoutPage:
    """LBA 범위와 상태의 세 예시에서 값 열마다 다른 안표를 원문 선으로 분리한다."""

    counts = tuple(len(t.cells) for t in page.table_candidates)

    if (page.failed or counts not in ((32,), (32, 9), (36, 22), (42, 22))
            or not any(l.caption and ": Example LBA " in l.text for l in page.lines)):
        return page

    recovered = []

    for candidate in page.table_candidates:
        grids = framed_tables(page, candidate.bbox, lba=True)

        if not _range_layout(candidate, grids):
            return page

        chars = _range_chars(page, candidate, grids[0], excluded)
        values = tuple(framed_values(t, chars) for t in grids)

        if (not all(values) or not _range_values(len(candidate.cells), values[0], values[1:])
                or not _range_spaces(grids, chars)):
            return page

        recovered.extend(grids)

    return replace(page, table_candidates=tuple(recovered))
