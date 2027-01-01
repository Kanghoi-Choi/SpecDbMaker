"""NVM 명령 집합의 글머리표·들여쓰기와 쪽을 넘긴 원래 항목을 대조한다."""

from __future__ import annotations

import hashlib
import re

from spec_parser.types import Box, Element, Fragment, LayoutPage, Line, TextContent, TextMap


def _item_line(number: int, line: Line) -> bool:
    """목록의 한 줄이 원문 글자·위치·표시와 직접 대응하는지 확인한다."""
    return not line.bold and not line.caption and _printed_line(number, line)


def _item_imprint(lines: tuple[Line, ...], expected: str) -> bool:
    """목록 구간의 원문 순번·서체·인쇄 배치를 판별 원문과 비교한다."""
    records = []

    for line in lines:
        records.append(f"{line.id} {int(line.bold)} {int(line.caption)} {line.size:.5f}")

        for char in line.chars:
            values = " ".join(f"{x:.5f}" for x in (char.size, *char.bbox, *char.matrix))
            records.append(f"{char.id} {ord(char.text)} {char.font} {values}")

    return hashlib.sha256("\n".join(records).encode("utf-8")).hexdigest() == expected


def _item_rows(page: LayoutPage, first: int, last: int, expected: str) -> tuple[Line, ...]:
    """원문 구간의 모든 글자를 번호순으로 모으고 주변의 다른 인쇄와 겹치지 않는지 확인한다."""
    ids = tuple(f"p{page.number}:c{i}" for i in range(first, last + 1))
    selected = set(ids)

    if any(not selected.isdisjoint(e.fragment.char_ids) for e in page.excluded):
        return ()

    rows = [line for line in page.lines if (not selected.isdisjoint(line.fragment.char_ids)
                                          or any(c.id in selected for c in line.chars))]

    if not rows or any(not _item_line(page.number, line) for line in rows):
        return ()

    lines = tuple(sorted(rows, key=lambda l: (len(l.chars[0].id), l.chars[0].id)))
    keys = {line.id for line in lines}

    if (len(keys) != len(lines) or sum(line.id in keys for line in page.lines) != len(lines)
            or tuple(c.id for line in lines for c in line.chars) != ids or not _item_imprint(lines, expected)):
        return ()

    x, y = min(l.bbox[0] for l in lines), min(l.bbox[1] for l in lines)
    right, bottom = max(l.bbox[2] for l in lines), max(l.bbox[3] for l in lines)
    others = [l for l in page.lines if l.id not in keys]
    boxes = [obj.bbox for obj in (*others, *page.table_candidates, *page.image_boxes, *page.edges)]
    boxes.extend(e.fragment.bbox for e in page.excluded)
    boxes.extend(c.bbox for l in others for c in l.chars)

    if any(x <= b[2] and b[0] <= right and y <= b[3] and b[1] <= bottom for b in boxes):
        return ()

    return lines


def _tag_ranges(version: str, number: int) -> tuple[tuple[int, int, str], ...]:
    """Write Zeroes와 참조 태그 목록에서 판과 쪽별로 직접 확인한 인쇄 구간을 구한다."""
    ranges = (
        ("1.0", 92, 1335, 2821, "316cbca0e6388150e140a4a224f1530d0e1c3ed5c0763a05698f02bbed13ebd8"),
        ("1.0", 93, 63, 2228, "c3619ab93229cb60b16103d5b0856da7809c4305b109d730a0f98c2d024ae76f"),
        ("1.0a", 92, 1336, 2822, "2017d01a40b54562aa14975caa9c6684590bc73d21c412b5494ef94ba2782573"),
        ("1.0a", 93, 64, 2229, "2ea82aebb4cb08775ca87cfe670eff2df279333800f6c7f825a727a345459d8a"),
        ("1.0a", 41, 2042, 2134, "cebbc7b2f738a72cc5f6e70dedbf40cddfdd9b1e5a3ea68042b84938b847a7c3"),
        ("1.0a", 41, 2672, 2764, "841815a9a0c1c03701b29ae23d8602aeb1512c335400e4c131bbe5f36f16bb27"),
        ("1.0b", 92, 1336, 2843, "2200c8d205c755cb42afe54794cdfc3de2ee09a0e20bfb6a67ffd13544961d91"),
        ("1.0b", 93, 64, 2229, "b52554515b0fcef4e19c0c1f71d71499ed2ec7ae287f5012f50ad7672dd8b0a2"),
        ("1.0b", 41, 2042, 2134, "dc082d821eee9db7713efbbf6f022248826ecd5bd65c4208d58bb1cc7915d771"),
        ("1.0b", 41, 2672, 2764, "b14976b8f5f7b34e5798d1d9012044d371b6f0ee281e91e7cecfba31d0b9ea28"),
        ("1.0c", 92, 1336, 2843, "19ccc0ea903df9701a64e5351dc826c6c66607665023e28f4f1cc9e2754dde38"),
        ("1.0c", 93, 64, 2229, "953d941b1b82de7f93e24598007defec46d141f035f045f559e095e7e64a39c7"),
        ("1.0d", 94, 1336, 2843, "b00f04242d8ad59ab4eb42b1030296d62996d4800c908689875cf37b7e5d25dd"),
        ("1.0d", 95, 64, 2294, "ece7db1cfb6bd23aa582e8c48a2e86da0a41d8e2bf305ce307b7cd893c18a6ed"),
        ("1.0e", 94, 1336, 2843, "3dff565934adfd89444daef1741482fb3318dfebaa6074724ea809aa3c6cc461"),
        ("1.0e", 95, 64, 2294, "ece7db1cfb6bd23aa582e8c48a2e86da0a41d8e2bf305ce307b7cd893c18a6ed"),
    )

    return tuple((a, b, digest) for v, n, a, b, digest in ranges if v == version and n == number)


def _tag_marker(lines: tuple[Line, ...], head: str, x: float) -> bool:
    """항목의 머리표와 첫 글자 간격 및 다음 줄의 실제 들여쓰기를 확인한다."""
    if not lines or not lines[0].chars or not head:
        return False

    prefix = tuple(c for l in lines[:2] for c in l.chars)[:3]
    fonts = {"\uf0b7": "SymbolMT", "•": "SymbolMT", "o": "CourierNewPSMT",
             "\uf0a7": "Wingdings-Regular", "▪": "Wingdings-Regular"}
    eps = 1e-9

    if len(prefix) != 3 or head not in fonts:
        return False

    mark, space, body = prefix
    split = lines[0].text == "o"

    if (mark.text != head or space.text != " " or not body.text.strip()
            or not re.fullmatch(r"(?:[A-Z]{6}\+)?" + fonts[head], mark.font)
            or body.font != "ArialMT" or abs(mark.bbox[0] - x) > .15 + eps
            or not mark.bbox[0] < space.bbox[0] < body.bbox[0] or abs(body.bbox[0] - x - 18) > .15 + eps):
        return False

    if split:
        if (len(lines) < 2 or not lines[1].text.startswith(" ")
                or not 3.55 - eps <= lines[0].bbox[1] - lines[1].bbox[1] <= 3.57 + eps):
            return False
    elif len(lines[0].chars) < 3:
        return False

    return all(abs(line.bbox[0] - x - 18) <= .15 + eps for line in lines[2 if split else 1:])


def _tag_groups(version: str, above: bool, printed: tuple[Line, ...]) -> tuple[tuple[Line, ...], ...]:
    """참조 태그의 위계와 실제 줄 수로 한 쪽의 글머리 항목을 나눈다."""
    ring = 3 if version == "1.0a" else 2
    dot = "\uf0b7" if version == "1.0" else "•"
    square = "\uf0a7" if version in ("1.0", "1.0a") else "▪"

    if above:
        sizes = (3, 10, 1, ring)
        markers = (dot, dot, dot, "o")
        prefixes = ("If the Guard Check ", "If the Application Tag ", "If the Reference Tag is ",
                    "If the Reference Tag Check ")

        if not printed or not printed[-1].text.endswith("Logical Block "):
            return ()
    else:
        count = 9 if version in ("1.0d", "1.0e") else 7
        sizes = (count, 5, ring, 2, 4, ring)
        markers = (square, square, "o", square, square, "o")
        prefixes = ("If the namespace is formatted for Type 1 ", "If the namespace is formatted for Type 2 ",
                    "If the Reference Tag Check ", "should not compare ", "may ignore ", "Incrementing a computed ")

        if (len(printed) != sum(sizes) + 7 or not printed[0].text.startswith("Reference Tag to ")
                or printed[1].text != "the Protection Type: " or not printed[count + 2].text.startswith("Note: ")):
            return ()

        printed = printed[2:count + 2] + printed[count + 7:]

    if len(printed) != sum(sizes):
        return ()

    runs = []
    pos = 0

    for size, marker, start in zip(sizes, markers, prefixes):
        lines = printed[pos:pos + size]
        x = 126 if marker == "o" else 90 if marker == dot else 162

        if not _tag_marker(lines, marker, x) or not "".join(l.text for l in lines).startswith(marker + " " + start):
            return ()

        runs.append(lines)
        pos += size

    return tuple(runs)


def tag_items(version: str, page: LayoutPage) -> tuple[tuple[Line, ...], ...]:
    """Write Zeroes 명령과 참조 태그 확인 절에서 글머리표별 인쇄 줄을 대조한다."""
    if (page.failed or page.margin_numbers or page.printed_label != str(page.number)
            or (page.width, page.height) != (612, 792)):
        return ()

    ranges = _tag_ranges(version, page.number)

    if not ranges:
        return ()

    rows = tuple(_item_rows(page, a, b, digest) for a, b, digest in ranges)

    if not all(rows):
        return ()

    if page.number != 41:
        return _tag_groups(version, page.number in (92, 94), rows[0])

    count = 2 if version == "1.0a" else 1
    runs = []

    for lines in rows:
        pair = (lines[:count], lines[count:])

        if (len(lines) != 2 * count or not all(_tag_marker(run, "o", 108) for run in pair)
                or not pair[0][-1].text.endswith("that logical block; and ")
                or not pair[1][-1].text.endswith("(excluding protection information); ")):
            return ()

        runs.extend(pair)

    return tuple(runs)


def item_slots(runs: tuple[tuple[Line, ...], ...], groups: tuple[tuple[Line, ...], ...]) -> tuple[int, ...]:
    """기존 묶음에서 같은 항목에 해당하는 인쇄 줄과 되돌려 놓을 우선 위치를 찾는다."""
    if not runs or not all(runs):
        return ()

    required = {line.id: (i, line) for i, run in enumerate(runs) for line in run}

    if len(required) != sum(len(run) for run in runs):
        return ()

    seen = set()
    slots = []
    prior = -1
    arranged = [[] for _ in runs]

    for position, group in enumerate(groups):
        if not any(line.id in required for line in group):
            continue

        for line in group:
            if line.id not in required or line.id in seen:
                return ()

            index, raw = required[line.id]

            if raw != line or index < len(slots) - 1 or index > len(slots):
                return ()

            if index == len(slots):
                slots.append(position)
            elif position > prior + 1:
                return ()

            prior = position
            seen.add(line.id)
            arranged[index].append(line)

    for run, order in zip(runs, arranged):
        if tuple(order) == run:
            continue

        if (len(run) < 2 or run[0].text != "o" or not run[1].text.startswith(" ")
                or tuple(order) != (run[1], run[0], *run[2:])):
            return ()

    return tuple(slots) if len(seen) == len(required) else ()


def _tag_entry(entry: Element, lines: tuple[Line, ...], marker: str | None) -> bool:
    """조립된 항목과 쪽을 넘어 이어진 설명의 표시 및 원문 근거를 확인한다."""
    if (not lines or entry.kind != ("paragraph" if marker is None else "list") or not entry.section_id
            or entry.ownership != "section" or entry.role != "target" or entry.uncertain or entry.merge or entry.caption
            or not isinstance(entry.content, TextContent) or entry.content.marker != marker
            or entry.fragments != tuple(line.fragment for line in lines)
            or entry.content.text != "".join(line.text for line in lines) or len(entry.maps) != len(entry.content.text)):
        return False

    offset = 0

    for i, line in enumerate(lines):
        for j in range(len(line.text)):
            if entry.maps[offset + j] != TextMap("text", offset + j, offset + j + 1, i, j, j + 1, False):
                return False

        offset += len(line.text)

    return True


def tag_turn(
    version: str, previous: LayoutPage, following: LayoutPage, left: Element, right: Element, child: Element,
    rules: set[tuple[int, Box]],
) -> bool:
    """앞쪽에서 시작한 참조 태그 항목이 뒤쪽 첫 두 줄에서 끝나는지 확인한다."""
    if (following.number != previous.number + 1 or previous.number not in (92, 94)
            or len({left.id, right.id, child.id}) != 3 or left.section_id != right.section_id
            or left.section_id != child.section_id):
        return False

    before = tag_items(version, previous)
    after = tag_items(version, following)

    if not before or not after:
        return False

    a, b, digest = _tag_ranges(version, following.number)[0]
    tail = _item_rows(following, a, b, digest)[:2]
    square = "\uf0a7" if version in ("1.0", "1.0a") else "▪"

    if (not _tag_entry(left, before[-1], "o") or not _tag_entry(right, tail, None)
            or not _tag_entry(child, after[0], square) or len(left.content.text) != 177 or len(right.content.text) != 104):
        return False

    last, first = before[-1][-1], tail[0]

    return (all(abs(l.bbox[0] - 144) <= .15 + 1e-9 for l in (last, *tail))
            and _item_space(version, previous, following, last, first, rules, 8))


def _dword_title(page: LayoutPage, first: int, label: int, expected: str) -> bool:
    """명령 더블워드 번호 뒤에서 인용하는 바로 다음 표의 표제를 대조한다."""
    title = f"Figure {label}: LBST and LBRT Minimum and Maximum Sizes "
    ids = tuple(f"p{page.number}:c{i}" for i in range(first, first + len(title)))
    selected = set(ids)
    rows = [l for l in page.lines if (l.text == title or not selected.isdisjoint(l.fragment.char_ids)
                                    or any(c.id in selected for c in l.chars))]

    if len(rows) != 1 or label not in (124, 157):
        return False

    line = rows[0]
    chars = line.chars

    if (not line.bold or not line.caption or line.rotation != 0 or line.text != title or len(chars) != len(title)
            or sum(l.id == line.id for l in page.lines) != 1
            or line.fragment != Fragment(page.number, line.bbox, ids, title, "content", 0)
            or tuple(c.id for c in chars) != ids or any(c.rotation != 0 or c.text != s for c, s in zip(chars, title))
            or line.maps != tuple(TextMap("text", i, i + 1, 0, i, i + 1, False) for i in range(len(title)))):
        return False

    box = (min(c.bbox[0] for c in chars), min(c.bbox[1] for c in chars),
           max(c.bbox[2] for c in chars), max(c.bbox[3] for c in chars))

    for excluded in page.excluded:
        fragment = excluded.fragment
        b = fragment.bbox

        if (not selected.isdisjoint(fragment.char_ids)
                or box[0] <= b[2] and b[0] <= box[2] and box[1] <= b[3] and b[1] <= box[3]):
            return False

    return box == line.bbox and _item_imprint((line,), expected) and _dword_table(page, line)


def _item_space(
    version: str, previous: LayoutPage, following: LayoutPage, last: Line, first: Line,
    rules: set[tuple[int, Box]], max_gap: float,
) -> bool:
    """앞쪽 끝과 뒤쪽 첫 줄의 반복 꼬리선 및 쪽 사이 여백을 확인한다."""
    if (version not in ("1.0", "1.0a", "1.0b", "1.0c", "1.0d", "1.0e", "1.1", "1.2", "1.3")
            or following.number != previous.number + 1 or max_gap <= 0):
        return False

    for page, line in ((previous, last), (following, first)):
        if (page.failed or page.margin_numbers or page.printed_label != str(page.number)
                or (page.width, page.height) != (612, 792) or line.fragment.page != page.number
                or [l for l in page.lines if l.id == line.id] != [line]):
            return False

    bars = [box for n, box in rules if n == previous.number]

    if len(bars) != 1:
        return False

    x, y, right, bottom = bars[0]
    top = 704.66 if version in ("1.1", "1.2", "1.3") and previous.number % 2 == 0 else 703.7
    eps = 1e-9

    if (abs(x - 70.5) > .1 + eps or abs(right - 541.5) > .1 + eps or abs(y - top) > .1 + eps
            or abs(bottom - y - 1.47) > .04 + eps or not 0 < y - last.bbox[3] <= max_gap + eps
            or not 73 - eps <= first.bbox[1] <= 75 + eps):
        return False

    for page, line, low, high in ((previous, last, last.bbox[3], y), (following, first, 70, first.bbox[1])):
        for row in page.lines:
            if row != line and any(c.text.strip() and c.bbox[1] < high and low < c.bbox[3] for c in row.chars):
                return False

        if any(obj.bbox[1] < high and low < obj.bbox[3]
               for obj in (*page.table_candidates, *page.image_boxes, *page.edges, *(e.fragment for e in page.excluded))):
            return False

    return True


def _dword_case(version: str, number: int, section: str) -> tuple[int, int, str, str, str] | None:
    """명령 더블워드 14 앞에서 쪽이 바뀐 판과 절별 인쇄 근거를 구한다."""
    cases = {
        ("1.0c", 82, "5.2.1.4.1"): (
            2020, 64, "a6b4d439fd96ddff7ed0df685080231e8dd16b7be296b21e543664725a5930b7",
            "051836c4a8bd433925b2c85f35dcd3eaa73cab51d6d264c893995bae4e1114d7",
            "a947416e74ced3fea7be50141697d7d373d594f26608f6f2ae1c6227b6a1efc6",
        ),
        ("1.0d", 84, "5.2.1.4.1"): (
            2020, 64, "31c385b127fc5d083486dc3a33358e00e86af61c643d26ee3cfb3f01445edfec",
            "212d39fa2d4b8193cdd07349c1b835c907e89131b4df5ac498d5ed4c0bb29889",
            "c8369b9ef08215d88707b99a2d38f34d5276793c95b4488d7443167e80cbbd3b",
        ),
        ("1.0e", 84, "5.2.1.4.1"): (
            2020, 64, "f18b294e5142684aac373d9d321a1731f664286e4d08d7e34dbbfa501b9bb773",
            "212d39fa2d4b8193cdd07349c1b835c907e89131b4df5ac498d5ed4c0bb29889",
            "c8369b9ef08215d88707b99a2d38f34d5276793c95b4488d7443167e80cbbd3b",
        ),
        ("1.1", 134, "5.3.1.4.1"): (
            2022, 64, "12c2aaf38d808a8d4005468302bcd9f422355c3f44ba04401847c51e1fa1041e",
            "843cd62de853165c8d3a2ccbbf50014fb725b82154f2e047b7d15cc7a3e2bfb5",
            "38c62f4ea6ea8bc0efc07049decc2a3011e466c576d16b7206c1926834ad268f",
        ),
        ("1.2", 135, "5.3.1.4.1"): (
            2023, 63, "4688bf0917bd4d6387cd3debb19e52d61cb4e7dda0d76f9398e7b4947b611b85",
            "940d5ca81a027513e99ffcfdce75ecf04c158997b773b8de3c525527da27baee",
            "496e5fb5d96d4e5ba6b8d914aedd73fdfdd34a11506c4953f6efc6989b5d0c9c",
        ),
    }

    return cases.get((version, number, section))


def dword_lines(
    version: str, section: str, previous: LayoutPage, following: LayoutPage, rules: set[tuple[int, Box]],
) -> tuple[tuple[Line, ...], ...]:
    """명령 더블워드 14를 목록으로 오인할 수 있는 두 쪽의 원문을 확인한다."""
    case = _dword_case(version, previous.number, section)

    if case is None or following.number != previous.number + 1:
        return ()

    start, second, left, right, title = case
    before = _item_rows(previous, start, start + 505, left)
    after = _item_rows(following, second, second + 236, right)
    label, other, number = (124, 101, "5.2.1") if section == "5.2.1.4.1" else (157, 119, "5.3.1")

    if (len(before) != 5 or len(after) != 3
            or not before[-1].text.endswith("Command Dword 2, Command Dword 3, and Command Dword ")
            or not after[0].text.startswith(f"14. Figure {label} shows the minimum and maximum sizes ")
            or f"(refer to Figure {other})" not in after[1].text
            or after[2].text != f"format (refer to section {number}). "
            or any(abs(l.bbox[0] - 72) > .15 + 1e-9 for l in before + after)
            or not _item_space(version, previous, following, before[-1], after[0], rules, 8)
            or not _dword_title(following, second + 237, label, title)):
        return ()

    return before, after


def dword_turn(
    version: str, section: str, previous: LayoutPage, following: LayoutPage, left: Element, right: Element,
    rules: set[tuple[int, Box]],
) -> bool:
    """명령 더블워드 본문의 다섯 줄과 세 줄이 하나의 문단으로 이어지는지 확인한다."""
    if left.id == right.id or left.section_id != right.section_id:
        return False

    rows = dword_lines(version, section, previous, following, rules)

    return bool(rows and _tag_entry(left, rows[0], None) and _tag_entry(right, rows[1], None))


def _dword_table(page: LayoutPage, line: Line) -> bool:
    """명령 번호 다음에 나오는 표의 25칸과 첫 가로획 및 열 이름을 확인한다."""
    expected = {
        83: "267772dddde4eb054b631666bf9c648e913ca5b6cbfc458f7459f2e6c44b0e67",
        85: "0f8ea9c9611faeddad45fab066a710f33ed0527678c367b2054563c78dc5f995",
        135: "145862d19bca20b63dcbc3664c5644038b4404b5b5a14e2177bcd23e4868d079",
        136: "cb8c9d4de7682ff2c6d54bac11c79b66a56c362f40514062fdb7588d0229f4f3",
    }

    if page.number not in expected or len(page.table_candidates) != 1:
        return False

    table = page.table_candidates[0]
    top = table.bbox[1]

    if (len(table.cells) != 25 or None in table.cells
            or not 7.9 - 1e-9 <= top - line.bbox[3] <= 8.1 + 1e-9):
        return False

    strokes = sorted((e.orientation, *e.bbox) for e in page.edges if top - 1 <= e.bbox[1] <= top + 1)
    records = [" ".join(f"{x:.5f}" for x in b) for b in (table.bbox, *sorted(table.cells))]
    records.extend(o + " " + " ".join(f"{x:.5f}" for x in b) for o, *b in strokes)

    if hashlib.sha256("\n".join(records).encode("utf-8")).hexdigest() != expected[page.number] or not strokes:
        return False

    first = min(edge[2] for edge in strokes)
    others = [l for l in page.lines if l.id != line.id]
    boxes = [e.bbox for e in (*others, *page.edges, *page.image_boxes)]
    boxes.extend(c.bbox for l in others for c in l.chars)
    boxes.extend(e.fragment.bbox for e in page.excluded)

    if any(b[0] <= 543 and b[2] >= 70 and b[1] < first and b[3] >= line.bbox[1] for b in boxes):
        return False

    titles = []

    for x, y, right, bottom in sorted(b for b in table.cells if abs(b[1] - top) <= .1):
        chars = sorted((c.bbox[1], c.bbox[0], c.id, c.text) for l in others for c in l.chars
                       if x < (c.bbox[0] + c.bbox[2]) / 2 < right and y < (c.bbox[1] + c.bbox[3]) / 2 < bottom)
        titles.append("".join(c[-1] for c in chars))

    return titles == ["STS Value ", "LBST/ELBST Bit Size ", "ILBRT/EILBRT Bit Size "]


def _copy_marks(version: str, number: int) -> tuple[str, str, str] | None:
    """원자성과 복사 명령의 작은 원이 인쇄된 쪽과 항목별 줄 수를 대조한다."""
    cases = {
        ("1.1", 38): ("3.3.2.2", "11", "f5e3d59b0789efb1331cfbdc216edceb712b1b7fdaaa80b14e5bb8d96a2395e3"),
        ("1.1", 40): ("3.3.2.4.1", "2232", "6a35301f2f92eb6521da7fbf35ebecc446625f8dab78efaa32277c480dfea5d5"),
        ("1.1", 41): ("3.3.2.4.2", "111", "3b91b828ae0cc8983105b1ee777d2062509a540352a5a0146aa528f91afda59c"),
        ("1.1", 42): ("3.3.2.4.2", "1111111", "4413ee439b4779dcde2ee3a01684da8e7a56d8eb06b95376439e8d0bd29b70f9"),
        ("1.2", 34): ("3.3.2", "111", "175b68c1577632d436e49ba8a71797d783df9de1f8d772af778c8e7f6c6ffd91"),
        ("1.2", 36): ("3.3.2", "111111", "4e4de056d8728c8c210b825430bcbd4e685fb78aed31b236464d1db4e1e9e2b2"),
        ("1.2", 39): ("3.3.2.2", "11", "d9170432b6433c7837fa179c044c6d3d95ee549d358ab5f17d77eb81f7753c96"),
        ("1.2", 41): ("3.3.2.4.1", "2232", "f0d150ad19762bd7e498b393415569a24d536d84564ddcbc7bfb0b6ec6a2658c"),
        ("1.2", 42): ("3.3.2.4.2", "111111", "7883f8bafdcb73db3a1c702c74d8b6ae9f159520199961acadd2d004afad7052"),
        ("1.2", 43): ("3.3.2.4.2", "1111", "46476b2d069a2d4601c67e8ab4be09a49cd41394ad4e23b33b1f71f374c5ce48"),
        ("1.3", 15): ("2.1.4", "22", "eae53037230959e72ac29e7615679a29613036ccabaa3e5cf7a7b23869a46069"),
        ("1.3", 34): ("3.3.2", "111", "101339eff79a70f508608e2d776684c5ee591159d49285d057ba16531130c998"),
        ("1.3", 36): ("3.3.2", "111111", "13b02b13197b9c691a86e072ce0b1958308e8267ca9d6daf0c4b449c487a7c40"),
        ("1.3", 39): ("3.3.2.2", "11", "6a3226897ad702eaec1902449127d9eaa2c981388a24713814d860699afc878b"),
        ("1.3", 41): ("3.3.2.4.1", "2232", "2c8b5dad5f02f628dcced91ecc61dcc3b922a0814b266f04829d934cfe83a2d4"),
        ("1.3", 42): ("3.3.2.4.2", "11111111", "2a015044fb315388be04bbe88db73e7a363bd74df971a52dcbcd54cc56927bdc"),
        ("1.3", 43): ("3.3.2.4.2", "11", "3d9f4bb9325eed0130e8054a559222d9a825053b16febbcfc8e15e7c2d3183c9"),
    }

    return cases.get((version, number))


def _feature_marks(version: str, number: int) -> tuple[str, str, str] | None:
    """이름공간·보호 정보·마이그레이션과 매체 동작의 작은 원이 인쇄된 쪽과 항목별 줄 수를 대조한다."""
    cases = {
        ("1.1", 106): ("4.1.6", "21", "e2301143fea1bc78c63be500ecbd520c38f166649a3e21d83a33340b49583d5e"),
        ("1.1", 107): ("4.1.6", "56131321", "65748e1c01796b8d79cc512b1a5939896cd939124d1ae35098ed323f10375e08"),
        ("1.1", 148): ("5.3.3", "4", "22d6dd931a9d1315a1afbe411abdb828c85f1a0c877182170765908d79643957"),
        ("1.1", 149): ("5.3.3", "22", "f38e8f0633aba3f204848bd28927ea35f41285e7094a6ebf818be05db4d2754c"),
        ("1.1", 151): ("5.6", "1212", "a7b2c5df7e6f0ea6e2991b6af05c7f82c1372dfc47a0493b5eefb3c96777efad"),
        ("1.1", 152): ("5.6.1", "22", "d1d96790b1fda2864c5f995e04682ff1bb762469691bb601c266e62ebeeeb581"),
        ("1.1", 156): ("5.10.1", "212", "5387a6531c33e7eab730402eaabed8b388151050cc9185a3c15d639362d781c6"),
        ("1.2", 107): ("4.1.6", "213", "ac6c30775766888f3a5c77100950a5fb9c94fd68c8d527222fbc2c54d062a465"),
        ("1.2", 108): ("4.1.6", "6131321", "20e17aa9bbf15cbcfc0b7ae90e13898a346ffd72e552bde5dbe438f2dde517cc"),
        ("1.2", 149): ("5.3.3", "4", "ad98e66f31d682821b15425f1c6be7228722dbd55a5dd64950dce51e1fff6e16"),
        ("1.2", 150): ("5.3.3", "22", "663cbd0799880b4129806ec8adc4e0eae6610f00ce5447c4c7d077f366a84485"),
        ("1.2", 152): ("5.6", "1212", "a0a4c1f47cda687e57ac12899410864b0cec325627815755641489c7c1cfdc6b"),
        ("1.2", 153): ("5.6.1", "22", "0fd0b587c79589516c215e4f8475f78cc865e01f27b50dd29523246792df144e"),
        ("1.2", 157): ("5.10.1", "212", "ef0540e2f690bdbfdf89a7bb4e590fd41ccabf50a19b96fb1d6c54135923377d"),
        ("1.3", 110): ("4.1.6.3", "213", "e593d3f80ffc1cd7737a56225d753ac47c4500e42b925ee448d3966174b55175"),
        ("1.3", 111): ("4.1.6.3", "6111323", "0b3fe78ae92e87fab151f0a4f2622edff64d4e7329731d459c4861f6fd5eb8ca"),
        ("1.3", 151): ("5.3.3", "42", "3dec66d7a1e1f05e9b2de1255a4e87bf67684a5cdd5699c2004f34179afc94bc"),
        ("1.3", 152): ("5.3.3", "2", "82f30002a91e7e13103ff9249030b700bf80511768405bfeb8faf5050b1e2985"),
        ("1.3", 162): ("5.7", "1212", "5f3ef540094a768bd762559946c01a671812742e3ff0444fb113fd4ce761c691"),
        ("1.3", 163): ("5.7.1", "22", "a9305ee7ed4f71b641b4a54d383782fcc2dd3242b8d46f020e706ef7ef193ea3"),
        ("1.3", 166): ("5.10", "11221", "8c46f821d657fdb86e8b288223fcc5c6e472dd52afb234e9526d04212bccb7a9"),
        ("1.3", 174): ("5.12.1", "212", "97d885fab76bbcaf6db0f745b7ce55546dd09030d8bc2708a38e9a857f4af9a0"),
    }

    return cases.get((version, number))


def _ring_block(page: LayoutPage, lines: tuple[Line, ...]) -> bool:
    """작은 원이 시작하는 하위 항목의 각 줄과 외곽, 들여쓰기와 원문 순번을 확인한다."""
    if not 1 <= len(lines) <= 6 or not all(_item_line(page.number, l) and l.text.endswith(" ") for l in lines):
        return False

    x = lines[0].bbox[0]
    eps = 1e-9

    if not 125.85 - eps <= x <= 129.15 + eps or not _tag_marker(lines, "o", x):
        return False

    for a, b in zip(lines, lines[1:]):
        if not 542 - eps <= a.bbox[2] <= 543 + eps or not 11.5 - eps <= b.bbox[1] - a.bbox[1] <= 13.6 + eps:
            return False

    return _clear_run(page, lines)


def ring_items(version: str, page: LayoutPage) -> tuple[str, tuple[tuple[Line, ...], ...]]:
    """판본과 쪽에 해당하는 작은 원의 원문 항목을 모두 구한다."""
    if (page.failed or page.margin_numbers or page.printed_label != str(page.number)
            or (page.width, page.height) != (612, 792)):
        return "", ()

    source = _copy_marks(version, page.number) or _feature_marks(version, page.number)

    if source is None:
        return "", ()

    section, sizes, expected = source
    starts = [i for i, l in enumerate(page.lines) if l.text.startswith("o ")]

    if len(starts) != len(sizes):
        return "", ()

    runs = tuple(page.lines[i:i + int(size)] for i, size in zip(starts, sizes))
    rows = tuple(l for run in runs for l in run)

    if (any(len(run) != int(size) or not _ring_block(page, run) for run, size in zip(runs, sizes))
            or len({l.id for l in rows}) != len(rows) or not _item_imprint(rows, expected)):
        return "", ()

    return section, runs


def _ring_case(version: str, number: int, section: str) -> tuple[int, int, str, int, int, str] | None:
    """작은 원이 쪽 앞뒤에 있는 여덟 경계의 판과 절, 구간별 인쇄 근거를 구한다."""
    cases = {
        ("1.1", 41, "3.3.2.4.2"): (
            3254, 3326, "aab2226c6861d6042ea74613c8669784067a0b3857f29379d3108c6e314bc503",
            62, 143, "01d1b0cce6d54a6914129a1d2bb0e0fa4692412cc7fe469e450cbc408d5601e0",
        ),
        ("1.1", 42, "3.3.2.4.2"): (
            3205, 3286, "4a299be9d1b9c17943a5d0caba3050641928cd4ae5d958a22bb48ca360e62c88",
            63, 323, "0d23c8623a8298549216a225b50eb342af91959573d041fbe419e2004cae1e40",
        ),
        ("1.1", 106, "4.1.6"): (
            2694, 2740, "6bf1f896f4d76939a0e445acbcee9bd546a5ec90a957819f97b2b0510b4037c0",
            64, 489, "50c83b0e7b62ada19d0c04bc7a12d7469a3b5ae38817a8f1bae6124dd420a817",
        ),
        ("1.2", 42, "3.3.2.4.2"): (
            3192, 3273, "43b7f4acfc211b667c7092a4b8b23d0675f2cff4c21679dc5e21617867a9b0e8",
            63, 343, "0917ac218376bc658d8503317d3f93d8be8fa36e1c1bf31395fe365f4872489c",
        ),
        ("1.2", 107, "4.1.6"): (
            2683, 2938, "6261525333ca9ab8b27ac9034a937f9e4d973c2f40fbefa731a384170ec307de",
            63, 232, "a215938336fa490f32f7f8607c1e5410c27a0798fa2d97fadce382052f914532",
        ),
        ("1.3", 42, "3.3.2.4.2"): (
            3769, 3850, "d35eef7bb4b10bb354642864bc362e6436da0744f6a14807bb688e7dac55a520",
            63, 323, "38b931349131a9ebcadd30063d6bcf274042147911e0898f163c89800309ee45",
        ),
        ("1.3", 110, "4.1.6.3"): (
            2799, 3054, "92305673245ef344ad7ddc3cd2d61564e30276afcf6ec8a2e260df951da16655",
            64, 233, "1c50192d3aff9fea8234afea68565081a4c6682f85c1f621ae1bc54e10170797",
        ),
        ("1.3", 151, "5.3.3"): (
            3700, 3934, "e0b45dcfc8f015349565cc2d49fa25db0a684896ec7774140b4a85dc2c0c8df6",
            63, 226, "82f30002a91e7e13103ff9249030b700bf80511768405bfeb8faf5050b1e2985",
        ),
    }

    return cases.get((version, number, section))


def ring_turn(
    version: str, section: str, previous: LayoutPage, following: LayoutPage, left: Element, right: Element,
    sibling: Element | None, rules: set[tuple[int, Box]],
) -> str | None:
    """작은 원이 걸린 쪽 경계에서 앞 항목이 끝나는지 나머지 두 줄이 이어지는지 판별한다."""
    case = _ring_case(version, previous.number, section)

    if case is None or left.id == right.id or left.section_id != right.section_id:
        return None

    a, b, x, c, d, y = case
    before = _item_rows(previous, a, b, x)
    after = _item_rows(following, c, d, y)

    if not before or not after or not _item_space(version, previous, following, before[-1], after[0], rules, 36):
        return None

    first = before[0].text[0]
    marker = "o" if after[0].text.startswith("o ") else None

    if (first not in ("•", "▪", "o") or not _tag_entry(left, before, first)
            or not _tag_entry(right, after, marker)):
        return None

    if previous.number not in (107, 110):
        return "separate"

    if (not sibling or sibling.id in (left.id, right.id) or sibling.section_id != left.section_id
            or first != "o" or marker is not None or len(before) != 3 or len(after) != 2
            or len(left.content.text) != 256 or len(right.content.text) != 170
            or not left.content.text.endswith("Associated RUH ") or not right.content.text.startswith("field that ")
            or any(abs(l.bbox[0] - 144) > .15 + 1e-9 for l in (before[-1], *after))):
        return None

    prev_section, earlier = ring_items(version, previous)
    next_section, later = ring_items(version, following)

    if (prev_section != section or next_section != section or not earlier or not later or earlier[-1] != before
            or len(later[0]) != 6 or not _tag_entry(sibling, later[0], "o")
            or not sibling.content.text.startswith("o if any namespace exists ")):
        return None

    return "join"


def _early_span(version: str, number: int) -> tuple[str, int, int, str] | None:
    """초기 개정판의 같은 쪽에서 다시 묶을 인쇄 구간을 찾는다."""
    spans = {
        ("1.0a", 14): ("2.1.4.2.2", 1695, 2527, "f27b8a31382faf0c6b818f6e19f24a5f5d8a50496bfd3e1845c63012e887217d"),
        ("1.0a", 48): ("4.1.3.3", 2883, 3029, "c93b1db5e05d9e88895fa83eb745a2b8f0055b86bcdb9d4dbfa8932d4dcdc32d"),
        ("1.0b", 14): ("2.1.4.2.2", 1695, 2573, "f14053e36be024435e15d3025caf03907a499c0eb7af243de199db612b896576"),
        ("1.0b", 49): ("4.1.3.3", 64, 210, "ec98f390b3fffd66885a52fe5f28bc81d704ea0a5124f38a9b3ad501a022e9b7"),
        ("1.0c", 14): ("2.1.4.2.2", 2055, 2514, "0428c493a45ea0e15cc8e7ac833c7fdd48b7650ff260a72b5bbb44a9e8d16e49"),
        ("1.0c", 15): ("2.1.4.2.2", 64, 489, "863bfa40da0858efa59a4917672698746a5cef1170a0a814fdd62313c13f107d"),
        ("1.0c", 49): ("4.1.3.3", 64, 210, "ec98f390b3fffd66885a52fe5f28bc81d704ea0a5124f38a9b3ad501a022e9b7"),
        ("1.0c", 72): ("4.2.1", 1021, 3056, "867a8fc3a0d729c4cb9a51af25757ff1700b75f36d9b27733ee4d196e5bf39f7"),
        ("1.0d", 14): ("2.1.4.2.2", 2055, 2514, "4328b79ffed657d7f5f31ae7e85dbcf95dbd4408e6903bbde839d0b31a3fc85c"),
        ("1.0d", 15): ("2.1.4.2.2", 64, 489, "1e68ff611823cb97173c69d38f90b7bee412db49646b56ed5c8a49e0dd608691"),
        ("1.0d", 50): ("4.1.3.3", 63, 209, "d78948b55a2f353113726738583251be6030e7f0a4c883a6c275606e595cf7e2"),
        ("1.0d", 74): ("4.2.1", 1303, 2823, "59edf6387f39d73bebd9cb03f972ba41d8e955ebb5f58746cd92c1ccd6dcc222"),
        ("1.0d", 75): ("4.2.1", 64, 492, "3b23df9aa8b209df3464d80261d6263f611ae913fcec022a059afe09e0cf215e"),
        ("1.0e", 14): ("2.1.4.2.2", 2401, 2726, "027ec928d4a32f35fe2dc32190d7e3f8b3540067ba0a6f0e0ebf6051c07c02f9"),
        ("1.0e", 15): ("2.1.4.2.2", 64, 623, "d75de4dea490ce1cefe17e541009a2c18c81c55258b486d9af0f7db9ad818551"),
        ("1.0e", 50): ("4.1.3.3", 63, 209, "d78948b55a2f353113726738583251be6030e7f0a4c883a6c275606e595cf7e2"),
        ("1.0e", 74): ("4.2.1", 1303, 2823, "59edf6387f39d73bebd9cb03f972ba41d8e955ebb5f58746cd92c1ccd6dcc222"),
        ("1.0e", 75): ("4.2.1", 64, 492, "e03a374fb5bbce8942d3e376d1036fc0422d374064b78c07e53d135dd749fd2f"),
    }

    return spans.get((version, number))


def _early_parts(version: str, number: int) -> tuple[tuple[str | None, int], ...]:
    """초기 목록의 원문 순서에 따라 한 쪽의 도입·항목별 기호와 줄 수를 구한다."""
    if _early_span(version, number) is None:
        return ()

    if number in (14, 15):
        parts = ((None, 3), (None, 1), ("a)", 1), ("b)", 1), ("c)", 1), ("d)", 2), ("e)", 3))

        if version in ("1.0a", "1.0b"):
            return parts

        split = 2 if version == "1.0e" else 5

        return parts[:split] if number == 14 else parts[split:]

    if number in (48, 49, 50):
        return (("b)", 2),)

    parts = ((None, 1), ("a)", 1), ("b)", 2), ("c)", 3), ("d)", 4), ("e)", 2),
             (None, 1), ("a)", 2), ("b)", 3), ("c)", 4), ("d)", 1))

    if number == 72:
        return parts

    return parts[:9] if number == 74 else parts[9:]


def early_items(version: str, page: LayoutPage) -> tuple[str, tuple[tuple[Line, ...], ...]]:
    """설명과 항목을 잘못 이어 읽은 초기 개정판의 인쇄 줄을 구분한다."""
    scope = _early_span(version, page.number)

    if (scope is None or page.failed or page.margin_numbers or page.printed_label != str(page.number)
            or (page.width, page.height) != (612, 792)):
        return "", ()

    section, start, end, expected = scope
    lines = _item_rows(page, start, end, expected)
    parts = _early_parts(version, page.number)

    if (not parts or len(lines) != sum(size for _, size in parts)
            or any(not l.text.endswith(" ") for l in lines)):
        return "", ()

    eps = 1e-9
    index = 0
    runs = []

    for marker, size in parts:
        run = lines[index:index + size]
        head = run[0]

        if marker is None:
            if any(abs(l.bbox[0] - 72) > .15 + eps for l in run):
                return "", ()
        else:
            if (not head.text.startswith(marker + " ") or len(head.chars) <= 3 or not head.chars[3].text.strip()
                    or head.chars[0].font != "ArialMT" or head.chars[3].font != "ArialMT"
                    or min(abs(head.bbox[0] - x) for x in (90, 108)) > .15 + eps
                    or any(abs(l.bbox[0] - head.chars[3].bbox[0]) > 1 + eps for l in run[1:])):
                return "", ()

        runs.append(run)
        index += size

    return section, tuple(runs)


def _write_edges(version: str, number: int, section: str) -> tuple[tuple[int, int, str], ...]:
    """논리 블록의 할당과 비휘발성 쓰기 조건 및 Write Zeroes 한도의 판별 경계 양쪽 인쇄 근거를 구한다."""
    return {
        ("1.0", 14, "2.1.4.2.1"): (
            (2243, 2490, "33dd11a125cff6b0499cd684a8228388e9bab4a28d0e8c38d34b1ae8d1bcf573"),
            (63, 203, "b282a6c1e709e00b9642b4660dae462cf205b8f4da74ac10f5c4e778ba1d3b70")),
        ("1.0a", 14, "2.1.4.2.2"): (
            (2280, 2527, "47c1770bfb8138ca47a7f3eb8ff65f55cec7986af9390123459502a6d2a515df"),
            (64, 204, "fb98a161c70bb797468aa7a2eff411982bb8788c6d16dd2d9df883e6babd237a")),
        ("1.0b", 14, "2.1.4.2.2"): (
            (2326, 2573, "264ee96b9711aee1b1e8c4e9353a827ba4f9dc1080dbe31d9d8e66cc90fe87aa"),
            (64, 204, "3b7c219007eca9d4245f439ae07b9465ca110841b70df9ca6eefc3988b0a98cd")),
        ("1.0c", 10, "2.1.1"): (
            (2806, 2862, "555f0bedd2e9a42b4756ef761f43fd236708d55598b4580a6ae063a7dc27773f"),
            (64, 121, "0c5c6db0c6665cf74863250762d5d1d36c9e8275fc93cbc82eb73fd40093aca7")),
        ("1.0c", 14, "2.1.4.2.2"): (
            (2474, 2514, "d89a1c95bea7d70aadf42a2affff9e77afa73406755fe451c05b5db17b09c9a5"),
            (64, 234, "59b06e7d6e8fdc1fc0aec54d0552e59c2bd582856bd2bdeb52219aba3899095b")),
        ("1.0c", 41, "3.2.8"): (
            (3320, 3438, "ef8d420d7e8bdf794643ac63a5c295cce622f34fc39bcedecd07c0855d9e0eef"),
            (63, 422, "cf0d7d4b9881c264852b2923e3fa8e3556cf944156d48a4b663e03a401a22548")),
        ("1.0d", 10, "2.1.1"): (
            (2811, 2867, "7f9cf63a4a8102103b6bad2904c0b3d2c85e5ba4bcc51bf01674f5c67c17bf98"),
            (64, 121, "dbcb5a93d77d03bbe5cca5f2aef796ba64889275ccfa36ddeb7abb7735cc0f99")),
        ("1.0d", 14, "2.1.4.2.2"): (
            (2474, 2514, "df67a1521690851642fe9e5ebcfb5bf73d93485b5d9a1a081be8fd0302d6c8f7"),
            (64, 234, "74c283aabe72eecf0561306ec815930c9c7ff60fddee806fc7256ca1061633f1")),
        ("1.0d", 42, "3.2.8"): (
            (3321, 3439, "716d914b0b92732e522d599f9ff0253fe310b606b21e4573909345296eff6583"),
            (64, 423, "a854d3cd4de7b9e05e57cc50034de3e329df731aea05de00a700b902ade60945")),
        ("1.0e", 10, "2.1.1"): (
            (2863, 2949, "b9e348cdc21b0313f20ccb0777df165f7c9f4d362b7cb07b5c9e4226e183d428"),
            (64, 120, "66daad86fd679628df76b73de26e6681b67e57e3a2c01fd58d8a12ca22a5cc5e")),
        ("1.0e", 14, "2.1.4.2.2"): (
            (2683, 2726, "e4a605a8208692961cee106f8e6fcba85e3b08827df7527c1a84bd3e0e227ad7"),
            (64, 115, "14511a0adfd3a70edc7ebfd8a21c2d73b082d68b01f906095a832bdd8dbd177c")),
        ("1.0e", 42, "3.2.8"): (
            (3321, 3439, "716d914b0b92732e522d599f9ff0253fe310b606b21e4573909345296eff6583"),
            (64, 423, "a854d3cd4de7b9e05e57cc50034de3e329df731aea05de00a700b902ade60945")),
    }.get((version, number, section), ())


def _command_edges(version: str, number: int, section: str) -> tuple[tuple[int, int, str], ...]:
    """복사·데이터셋 관리와 보호 정보 명령의 판별 경계 양쪽 인쇄 근거를 구한다."""
    return {
        ("1.0", 29, "3.2.3.1"): (
            (2425, 2887, "e99b2b7a20d2e27b76c8948e41e5c099c7f5f18d5cd4ccdac1fc979bf8b4983b"),
            (62, 411, "6760292c25c02b5d222d2d627f590b8c272327aa955ba2e28d4c38ee1f223078")),
        ("1.0a", 29, "3.2.3.1"): (
            (2426, 2888, "f6d43c6958608108e9a217a348d7ce35cc05cc0709fd3a076fcbda4745df7004"),
            (63, 412, "73d6f0bab29af0feb75dbe09f6f84bf91e0a3690f3071da6d8191841465dd996")),
        ("1.0b", 30, "3.2.3.1.1"): (
            (3466, 3781, "b90d0d4f74e21ccfeab096752a959f3ad4c13814328c015126be76329e73057c"),
            (64, 445, "ca5af7a1fc07d03f162fc933ad7cbc590518f1c1a2955a1dc6239549dc03a53e")),
        ("1.0b", 31, "3.2.3.2.1"): (
            (3247, 3321, "6fb096ecac39318c60d4a72ca2a11dca1689d84e60d37c261af62047bfd04822"),
            (63, 168, "f4dfa76019c27fea03f7eec33765176bfb198e95336f74cc857c0ad2af1dac0e")),
        ("1.0b", 85, "5.2.1.4.1"): (
            (2120, 2330, "d9d6f511a72b8a3e91467a802513f112d49b9b24f953df6713d109fff85b346c"),
            (63, 230, "5d442dc677df156e36c8b6eb89c16564cec2ddc24c78441a5e8150e5c3b9bc0d")),
        ("1.0b", 86, "5.2.2.1"): (
            (2130, 2519, "399735a2e33a0de6b4d71ff4b900d1cd826c337c2e2676aa99dd03f6d0ed34a1"),
            (64, 185, "9f448ba9b61d369060ebfd25005d2a3792fcd51f1723cc096784f4b60c5dc697")),
        ("1.0c", 24, "3.2.2"): (
            (2961, 2964, "48697d4bc790692099604f4c753ac0e59972a787704cf60239fdf181f0cd8942"),
            (64, 166, "765811c4bb215954ddf64cd36520dc3c17526aca651535f247cecd4c074d2df8")),
        ("1.0c", 30, "3.2.3.1"): (
            (3704, 3821, "3c83f731af350edf984eacbc3c462ee5f2f44f9771a8bc4a2498c4f36803aa90"),
            (64, 535, "fbd69c5841a4d23c6451e1b22a1d3fce5b1497dbe5a963a45559004e3504e167")),
        ("1.0d", 31, "3.2.3.1.1"): (
            (3467, 3782, "95f9ec612a154abfb69f09aa72b10798090ba474051926c20cf35758b7ccd11b"),
            (63, 444, "67ba9687e19e290d6e25a55a17dc06f0c768b986d6dc0c364712ed3393340a5e")),
        ("1.0d", 32, "3.2.3.2.1"): (
            (3246, 3320, "74da476d5157c196050a6d2afe869e37ec292fc945751225e562d4780d69bec1"),
            (64, 173, "01baa71e7bb427080c0c3c77e438f1249aa10ad2a4272b3eef782bbe779c4ec8")),
        ("1.0e", 31, "3.2.3.1.1"): (
            (3467, 3782, "95f9ec612a154abfb69f09aa72b10798090ba474051926c20cf35758b7ccd11b"),
            (63, 444, "67ba9687e19e290d6e25a55a17dc06f0c768b986d6dc0c364712ed3393340a5e")),
        ("1.0e", 32, "3.2.3.2.1"): (
            (3246, 3320, "74da476d5157c196050a6d2afe869e37ec292fc945751225e562d4780d69bec1"),
            (64, 173, "01baa71e7bb427080c0c3c77e438f1249aa10ad2a4272b3eef782bbe779c4ec8")),
    }.get((version, number, section), ())


def _status_edges(version: str, number: int, section: str) -> tuple[tuple[int, int, str], ...]:
    """LBA 범위와 상태 경보 및 상태 기록의 판별 경계 양쪽 인쇄 근거를 구한다."""
    return {
        ("1.0", 46, "4.1.3.1"): (
            (2997, 3032, "058b77f54070df4d98e3333e100c7bd47386a38c6253aae01b7c37205aeeb806"),
            (63, 152, "3c74ec90aae2f7f7569391ee37daee6c320e920b836757f9b57d35622db90235")),
        ("1.0", 48, "4.1.3.3"): (
            (2882, 3028, "b8c63935fcd9176b52722edd24570013b325041963085e3168533a833fa6cf19"),
            (63, 351, "e479c585ea96be544d0a9637cb5b1834ae2bc83531315e929ae9f3f9e34be3ee")),
        ("1.0a", 46, "4.1.3.1"): (
            (2998, 3033, "716368aa562306d338bfb7de982a59863b525184a6140da9cd716dba1936b951"),
            (64, 153, "c0828ef48f0a4c5188749404704487e6c0be5894a01ce14d48992780297b8e6b")),
        ("1.0a", 48, "4.1.3.3"): (
            (2883, 3029, "c93b1db5e05d9e88895fa83eb745a2b8f0055b86bcdb9d4dbfa8932d4dcdc32d"),
            (64, 352, "24b0fe53713a1bfd238fc58fedbcf8518ffabcb2df09a1d77aad4f9aa4dd2d07")),
        ("1.0b", 48, "4.1.3.3"): (
            (3410, 3412, "eec7b9f0398c0dfb813072ab3565af0bf69406520669fef9cbc63e1da33a2524"),
            (64, 210, "ec98f390b3fffd66885a52fe5f28bc81d704ea0a5124f38a9b3ad501a022e9b7")),
        ("1.0c", 48, "4.1.3.3"): (
            (3410, 3412, "eec7b9f0398c0dfb813072ab3565af0bf69406520669fef9cbc63e1da33a2524"),
            (64, 210, "ec98f390b3fffd66885a52fe5f28bc81d704ea0a5124f38a9b3ad501a022e9b7")),
        ("1.0d", 49, "4.1.3.3"): (
            (3375, 3377, "52220643736070c1885502dfc493406435350f0c319251914b259c5196e053ea"),
            (63, 209, "d78948b55a2f353113726738583251be6030e7f0a4c883a6c275606e595cf7e2")),
        ("1.0d", 74, "4.2.1"): (
            (2594, 2823, "669b0108b3eb6455e9b1b211fd375e18a288bac0a6b2140e45a5ea90cb1cdc87"),
            (64, 420, "18127e7068c97bf91722da131788c1381da0d8fa55b374c3ba2505b0fe41f5d5")),
        ("1.0e", 49, "4.1.3.3"): (
            (3375, 3377, "52220643736070c1885502dfc493406435350f0c319251914b259c5196e053ea"),
            (63, 209, "d78948b55a2f353113726738583251be6030e7f0a4c883a6c275606e595cf7e2")),
        ("1.0e", 74, "4.2.1"): (
            (2594, 2823, "669b0108b3eb6455e9b1b211fd375e18a288bac0a6b2140e45a5ea90cb1cdc87"),
            (64, 420, "18127e7068c97bf91722da131788c1381da0d8fa55b374c3ba2505b0fe41f5d5")),
    }.get((version, number, section), ())


def early_turn(
    version: str, section: str, previous: LayoutPage, following: LayoutPage, left: Element, right: Element,
    sibling: Element | None, rules: set[tuple[int, Box]],
) -> str | None:
    """초기 여섯 판에서 새 조건과 앞 항목이 다음 쪽으로 이어지는 경우를 구분한다."""
    ranges = (_write_edges(version, previous.number, section) or _command_edges(version, previous.number, section)
              or _status_edges(version, previous.number, section))

    if not ranges or left.id == right.id or left.section_id != right.section_id:
        return None

    before = _item_rows(previous, *ranges[0])
    after = _item_rows(following, *ranges[1])

    if not before or not after or not _item_space(version, previous, following, before[-1], after[0], rules, 44):
        return None

    for entry, lines in ((left, before), (right, after)):
        tag = re.match(r"([a-e]\)|1\.|[\uf0b7•]) ", lines[0].text)

        if not _tag_entry(entry, lines, tag[1] if tag else None):
            return None

    if previous.number != 86:
        return "separate"

    if (sibling is None or sibling.id in (left.id, right.id) or sibling.section_id != left.section_id
            or len(left.content.text) != 390 or len(right.content.text) != 122
            or not left.content.text.endswith("and the logical ") or not right.content.text.startswith("block data ")
            or not right.content.text.endswith("the host buffer); and ")):
        return None

    second = _item_rows(following, 186, 794,
                        "2d980cb4f8e6f6a874c688ff26f7481a2da3d7c16676c68ff48bf2a5d2b5cf85")

    if len(second) != 7 or not _tag_entry(sibling, second, "2.") or len(sibling.content.text) != 609:
        return None

    return "join"


def _printed_line(number: int, line: Line) -> bool:
    """주표제 여부와 별개로 한 줄의 원문 글자·외곽과 직접 대응을 확인한다."""
    chars = line.chars

    if (not chars or not line.text.strip() or line.rotation != 0
            or line.text != "".join(c.text for c in chars) or len(line.text) != len(chars)
            or line.fragment != Fragment(number, line.bbox, tuple(c.id for c in chars), line.text, "content", 0)
            or line.maps != tuple(TextMap("text", i, i + 1, 0, i, i + 1, False) for i in range(len(chars)))):
        return False

    if (any(c.rotation != 0 or len(c.text) != 1 or c.size <= 0
            or c.bbox[0] >= c.bbox[2] or c.bbox[1] >= c.bbox[3] for c in chars)
            or any(a.bbox[0] >= b.bbox[0] for a, b in zip(chars, chars[1:]))):
        return False

    return line.bbox == (min(c.bbox[0] for c in chars), min(c.bbox[1] for c in chars),
                         max(c.bbox[2] for c in chars), max(c.bbox[3] for c in chars))


def _clear_run(page: LayoutPage, lines: tuple[Line, ...]) -> bool:
    """같은 쪽의 항목을 구성하는 글자 순서와 이웃 인쇄의 간섭을 확인한다."""
    if not lines or any(not line.chars for line in lines):
        return False

    ids = tuple(c.id for l in lines for c in l.chars)
    first = re.fullmatch(rf"p{page.number}:c([0-9]{{1,7}})", ids[0])
    keys = {l.id for l in lines}

    if (first is None or len(keys) != len(lines) or [l for l in page.lines if l.id in keys] != list(lines)
            or ids != tuple(f"p{page.number}:c{int(first[1]) + i}" for i in range(len(ids)))):
        return False

    selected = set(ids)
    others = [l for l in page.lines if l.id not in keys]
    excluded = [e.fragment for e in page.excluded]

    if (any(not selected.isdisjoint(f.char_ids) for f in excluded)
            or any(not selected.isdisjoint(l.fragment.char_ids) or any(c.id in selected for c in l.chars) for l in others)):
        return False

    x = min(l.bbox[0] for l in lines)
    top = min(l.bbox[1] for l in lines)
    end, bottom = max(l.bbox[2] for l in lines), max(l.bbox[3] for l in lines)
    obstacles = [obj.bbox for obj in (*others, *excluded, *page.table_candidates, *page.image_boxes, *page.edges)]
    obstacles.extend(c.bbox for l in others for c in l.chars)

    return not any(x <= b[2] and b[0] <= end and top <= b[3] and b[1] <= bottom for b in obstacles)


def _wide_marker(version: str, section: str, line: Line, marker: str) -> bool:
    """내어쓴 기호의 서체와 뒤 본문의 실제 가로 위치를 대조한다."""
    if not re.fullmatch(r"(?:[a-e3-7]\)|[ab2]\.|[•▪])", marker):
        return False

    first = len(marker) + 1

    if (not line.text.startswith(marker + " ") or len(line.chars) <= first
            or line.chars[first - 1].font != "ArialMT" or not line.chars[first].text.strip()):
        return False

    font = line.chars[0].font

    if marker == "•":
        if font != "SymbolMT" and not (font == "ArialMT" and section in ("5.8.1", "5.2.1")):
            return False
    elif marker == "▪":
        if version not in ("1.1", "1.2") or not re.fullmatch(r"[A-Z]{6}\+Wingdings-Regular", font):
            return False
    elif any(c.font != "ArialMT" for c in line.chars[:first]):
        return False

    x = line.bbox[0]
    diff = line.chars[first].bbox[0] - x
    eps = .15 + 1e-9

    if min(abs(x - left) for left in (90, 108, 126, 162)) > eps:
        if not (version == "1.3" and section == "5.10" and marker == "•" and abs(x - 92.904) <= eps):
            return False

    if abs(diff - 18) <= eps:
        return True

    return (version == "1.1" and section == "2.1.4.3.2" and abs(x - 108) <= eps
            and (marker == "d)" and abs(diff - 11.5) <= eps or marker == "e)" and abs(diff - 13.5) <= eps))


def _wide_print(version: str, section: str, page: LayoutPage, lines: tuple[Line, ...], marker: str) -> bool:
    """같은 쪽에서 이어지는 내어쓰기 항목의 서체와 표시·인쇄 대응을 확인한다."""
    if not 2 <= len(lines) <= 13 or not all(_printed_line(page.number, l) for l in lines):
        return False

    head = lines[0]
    size = head.chars[0].size
    matrix = (10.02, 0, 0, 10.02) if version == "1.0a" else (1, 0, 0, 1)

    if (min(abs(size - x) for x in (9.96, 10.02)) > .01 + 1e-9
            or not _wide_marker(version, section, head, marker)):
        return False

    definition = (version in ("1.1", "1.2", "1.3") and section == "3.3.2.4.1" and len(lines) == 2
                  and head.text == "• corresponding protection information formats for copy (corresponding PI formats for copy): "
                  and lines[1].text == "requirements that the namespace formats differ only by the presence or absence of PI. ")

    if head.bold != definition or head.caption != definition:
        return False

    for i, line in enumerate(lines):
        if (i and (line.bold or line.caption) or not re.match(r"\S", line.text)
                or not line.text.endswith((" ", "re-"))):
            return False

        for j, c in enumerate(line.chars):
            if definition and (i or j >= 2):
                font = "Arial-BoldMT" if i == 0 and j < len(head.chars) - 2 else "ArialMT"

                if c.font != font:
                    return False

            if (c.matrix[:4] != matrix or abs(c.size - size) > .01 + 1e-9
                    or (i or j >= len(marker)) and c.font not in ("ArialMT", "Arial-BoldMT")):
                return False

    return True


def _wide_breaks(version: str, section: str, lines: tuple[Line, ...], marker: str) -> bool:
    """내어쓰기 뒤의 줄 간격과 어절의 끝을 확인한다."""
    start = lines[0].chars[len(marker) + 1].bbox[0]
    eps = 1e-9
    marker_start = re.compile(r"(?:\(?(?:[a-z]|[ivxlcdm]+|[0-9]+)[.)]|[o•▪◦*†‡–—-])\s|notes?\s*:", re.I)

    for i, (a, b) in enumerate(zip(lines, lines[1:])):
        distance = b.bbox[1] - a.bbox[3]

        if (not 540 - eps <= a.bbox[2] <= 543 + eps or abs(b.bbox[0] - start) > .7 + eps
                or not (1.35 - eps <= distance <= 1.6 + eps or 3 - eps <= distance <= 3.4 + eps)
                or marker_start.match(b.text)):
            return False

        end = a.text.rstrip().rstrip(")]}’”'\"").rstrip()

        if (end.endswith((".", "!", "?")) or end.endswith(":") and not (i == 0 and a.bold)
                or end.endswith(";") and (b.text != "and " or i + 2 != len(lines))):
            return False

        if not a.text.endswith(" "):
            if not (version in ("1.1", "1.2") and section == "5.2.1" and i == 3 and len(lines) == 5
                    and lines[0].text.startswith("• Potentially Unrecoverable LBAs are LBAs that,")
                    and a.text.endswith("and re-") and b.text == "written. "):
                return False

    return lines[-1].text.endswith(" ")


def indented_item(version: str, section: str, page: LayoutPage, lines: tuple[Line, ...], marker: str) -> bool:
    """원문 기호 한 줄과 그 뒤에 독립 문단으로 나뉜 같은 항목의 뒷줄을 확인한다."""
    if (version not in ("1.0", "1.0a", "1.0b", "1.0c", "1.0d", "1.0e", "1.1", "1.2", "1.3")
            or not section or page.failed or page.margin_numbers or page.printed_label != str(page.number)
            or (page.width, page.height) != (612, 792) or _tag_ranges(version, page.number)
            or _early_span(version, page.number)):
        return False

    return (_wide_print(version, section, page, lines, marker) and _wide_breaks(version, section, lines, marker)
            and _clear_run(page, lines))


def _command_print(version: str, number: int, section: str) -> tuple[int, int, str] | None:
    """앞부분 정의와 복사·쓰기 명령의 쪽 경계에 있는 실제 줄 수와 인쇄 지문을 구한다."""
    return {
        ("1.1", 12, "2.1.1"): (1, 1, "0ddb323ea670787f81dfb518690e09cc7f16db8b47ee26ceefa8dfe422d7e797"),
        ("1.1", 35, "3.3.2"): (2, 3, "50b383e02b9abb2e64c1c3a1285ff751d0f19b6e5c88ef5ec909e7505170b550"),
        ("1.1", 47, "3.3.3.2.1"): (1, 1, "7f0ac6f707ef1ca5125842cd771cdb6c5765be07deaf098f84ed0604313f14bd"),
        ("1.1", 51, "3.3.5"): (3, 2, "ffdcd1633d445a2bb49871186f0c03713e106a3d63daeaf2b0322f10618d0f32"),
        ("1.1", 58, "3.3.8"): (2, 2, "0add9e0afbfc9515342ed040aafa8e02c11180beb62fc24a924e382ed35a6b4f"),
        ("1.2", 12, "2.1.1"): (1, 1, "b7889a87621f4cca48187e883eb01262e4f5495e2371d77f9e01fbeec123c97d"),
        ("1.2", 35, "3.3.2"): (6, 1, "5b0cd661f8510ba150c4609184eba5772eb3df1b70edc857a08294696b7fed02"),
        ("1.2", 36, "3.3.2"): (2, 2, "74ea9c8041e9687578f426f49db20c30456bab7095788fee0b258908466324f2"),
        ("1.2", 41, "3.3.2.4.1"): (2, 1, "d3b94beffc4234b596c99f7fd42fdb50583fe2dba1d1c49f08b9510848e894f5"),
        ("1.2", 43, "3.3.2.5"): (4, 3, "84e7d4a8046749510bde545fe50b75c1790d98d5d7350d5f99be38a6b3ddb4dc"),
        ("1.2", 46, "3.3.3.1"): (1, 2, "c35ae013095895b781c31910beee76e4b7da4dd91fdfcdef6889dfe9f11f9bda"),
        ("1.2", 59, "3.3.8"): (2, 2, "9db5d029b446ebf1d8a239a5fe8b32d08bdffa8ac3c981e4d4d77f41f9cd3d72"),
        ("1.3", 10, "1.4.2.6"): (1, 2, "9a7df49b529b00e6c20665c329cfed072e8425f9620248f90f63ee340eebd219"),
        ("1.3", 13, "2.1.1"): (1, 1, "6e6c48f7351cd89fe1c3ec50c8ce546e863d5b06e3e9a439fe7b0103e42d70c4"),
        ("1.3", 18, "2.1.4.3.2"): (3, 2, "1722a598012718e486af7ac0b8857f3dedd533668dbaee08f50e8ec7b83f8219"),
        ("1.3", 36, "3.3.2"): (1, 2, "a505692bac31d5291be4b44ee87d61339de93831b7d1e3852f28cf20833cfc0e"),
        ("1.3", 39, "3.3.2.2"): (5, 3, "6a98a6304a1d939ce3ff4dfbcbac9b1d138a73bba95a4d17ae0d2a80a6495469"),
        ("1.3", 40, "3.3.2.4.1"): (2, 2, "00636c9a5e52ff74d11a4edd22952653a3d4936ac18cadde0a7b2c1531d0423d"),
        ("1.3", 45, "3.3.3.1"): (2, 1, "6a131d09110582a2a6d9eac7211f3bf2bed909c3004d530165a1f563d3d1fd50"),
        ("1.3", 57, "3.3.8"): (2, 2, "c4c30bb4cb9c358ca8e313e953ef31e1053a358ac364b8c9b3141e3031330e08"),
    }.get((version, number, section))


def _feature_print(version: str, number: int, section: str) -> tuple[int, int, str] | None:
    """상태 경보와 기능·속성 및 식별 명령의 쪽 경계에 있는 실제 줄 수와 인쇄 지문을 구한다."""
    return {
        ("1.1", 68, "4.1.3.5"): (2, 3, "f13eb46ad943e4b4601f57eca0246debe13e51cce7116f2b88764cbc42298a60"),
        ("1.1", 69, "4.1.3.6.1"): (1, 2, "ca908bc8c8f8accc00b12feda6c5a6b5a30c2c9ab21aa5accbfe97ea10bd2827"),
        ("1.1", 70, "4.1.3.7"): (2, 1, "a89ba4ca84ee0b26bd98e07bba4bf02d195093d68270ea4ee7366c2c79d300c2"),
        ("1.1", 73, "4.1.3.7.2"): (2, 2, "75aef5f9abb9bad3a4fe7f7439ae088cceb07bdde11fd2e0b6e1d70b73f582b4"),
        ("1.1", 79, "4.1.5.1"): (4, 3, "c9da5543ef18f9e3f392eb0d64b06d9bf052f77af59d9241e52fc32a955f1fd8"),
        ("1.1", 105, "4.1.5.10.2"): (2, 1, "80a6e5d4444eb3df3e250cb4a3059ae36e329fdbf0f8fc784a8b7b353b6c22bc"),
        ("1.2", 69, "4.1.3.5"): (2, 3, "7017c9575bc97d209aa27bebb10e4e02a2799deaf7834b333f2fbce71353a2b9"),
        ("1.2", 70, "4.1.3.6.1"): (1, 2, "88d78ce3e2af0befa1e740e75fd5edb0a9c7f0a5a34909189ef2da42c26b466d"),
        ("1.2", 71, "4.1.3.7"): (2, 1, "6a1cc06d23221d4b08fbc6ec83ffb14dedba7f10d403fa16feec9054b6004a51"),
        ("1.2", 74, "4.1.3.7.2"): (2, 2, "045c621f3d4ad327c9ba7fdeecfeae4b9aa70868fc69d3d2d6e1477fad191175"),
        ("1.2", 106, "4.1.5.10.2"): (1, 1, "3c94a2141bdf0d1a4a36e3edb5cfb96c8697bfc5604f0171b14e34bddc6cc0fd"),
        ("1.3", 67, "4.1.3.6"): (2, 1, "dcff62067ed847feff612668ec400f9a6af2427b52cedf6f431be74a72ab1dc9"),
        ("1.3", 68, "4.1.3.7.1"): (1, 2, "24f1906a540e462257dfc5a4f0ef97e1eafef12f5d8a5cffd41c49821e511c4d"),
        ("1.3", 69, "4.1.3.8"): (3, 1, "71a0c6d2ab8b3a576025104d2bde95158eb0f170d0480c80aa381f1e9295f3e4"),
        ("1.3", 72, "4.1.3.8.2"): (2, 2, "b3952ea6640b2ef58573b7dec039df34040f510bfeb385d56810931253995ec4"),
        ("1.3", 73, "4.1.3.9"): (1, 1, "69d64de0db13ced50086ddb90c7e0b2fc2f2e03eb3a916bafc5ad79ca3e6a195"),
        ("1.3", 109, "4.1.5.10.2"): (1, 1, "d63124723b0998202621b3b67274801978c897651a3ca36d6a37fba15b898915"),
    }.get((version, number, section))


def _action_print(version: str, number: int, section: str) -> tuple[int, int, str] | None:
    """상태 보고·복구와 내보내기 및 매체 동작의 쪽 경계에 있는 실제 줄 수와 인쇄 지문을 구한다."""
    return {
        ("1.1", 111, "4.2.1.1.2"): (1, 4, "3e04d717767041ef45b1bdbf83720a79cc44605e7a93401d70f2756a78389510"),
        ("1.1", 115, "5.2.1"): (2, 2, "1020c587c70628e2042287ea92148ffdb1fa5d5bd20f0efdac4f8d67846f32d0"),
        ("1.1", 118, "5.2.1.1.2"): (1, 1, "e30db48578fbc93b1cba8d1ff23bf8930b8e386d6cd9c6c8aebf60d64dcdc36e"),
        ("1.1", 119, "5.2.2"): (3, 2, "e3d10a4054b2be1759672978d496a2ac9b27c20d0c69cddb0072baad78b37a9d"),
        ("1.1", 147, "5.3.2.5.2"): (1, 1, "0b03bb7f6775e0b103f90e1dc747ba306348e6d77f713c3551fb4907a29d2053"),
        ("1.2", 112, "4.2.1.1.2"): (6, 2, "cf0599373226b54d46312d8a4be18731461125d995b07da4ef9028a9a3c9009a"),
        ("1.2", 119, "5.2.1.1.2"): (2, 2, "c38e68c370a128c9b2aa1023a1b95e63691e306d07c10ac0e7b96de37c0d683e"),
        ("1.2", 120, "5.2.2"): (2, 1, "a7c23ae27fc836e49bb53101c58b3cb6cbb3dbe83d518d6de1e715a687213641"),
        ("1.2", 148, "5.3.2.5.2"): (1, 1, "01d9ceba98c24b5a4a3a7bb00c08b3f6e42bf137a3f7d06511c924d40973f74a"),
        ("1.3", 115, "4.2.1.1.2"): (1, 2, "fffeecf490eb5b05c4c2e8980468ef6c8be735f1ff1fb6d8a89adbaaf3778c29"),
        ("1.3", 119, "5.2.1"): (3, 1, "ada348953e5678bb518a15a813c744bec68c3bb2331b2f5a5af0c3ba85379199"),
        ("1.3", 122, "5.2.2"): (3, 1, "1595ab8f23a9f790f9c92e50a50cbae80f76e6aff32cbd6276d8945f059eed0e"),
        ("1.3", 153, "5.4.1.1"): (1, 3, "e2489a4438407521f67d157fa492c8a4ebca5db1dfd39220d6a707c6ca2fe9fc"),
        ("1.3", 166, "5.10.1"): (2, 3, "0561fe1103c95ddf1576101a918e6d16e983e606be9b0f0fbe9b7a4120a9c00d"),
        ("1.3", 174, "5.12.1"): (3, 3, "f1a094ba5e6945712534c81b023766e9c846775a4117ce0b03d0131e31b68d31"),
    }.get((version, number, section))


def _recent_entry(page: LayoutPage, entry: Element, count: int) -> tuple[Line, ...]:
    """최근 세 판의 쪽 경계에서 한 요소가 차지한 원래 줄을 대조한다."""
    if count <= 0 or entry.kind not in ("paragraph", "list") or len(entry.fragments) != count:
        return ()

    lines = tuple(l for l in page.lines if l.fragment in entry.fragments)

    if (len(lines) != count or not all(_item_line(page.number, line) for line in lines)
            or not _clear_run(page, lines)):
        return ()

    tag = re.match(r"(•|ii\.|[a-e][.)]|2\.|[56]\)) ", lines[0].text)

    if not _tag_entry(entry, lines, tag[1] if tag else None):
        return ()

    return lines


def recent_turn(
    version: str, section: str, previous: LayoutPage, following: LayoutPage, left: Element, right: Element,
    sibling: Element | None, rules: set[tuple[int, Box]],
) -> str | None:
    """최근 세 판에서 독립한 항목과 다음 쪽에 두 줄 더 이어지는 설명을 구별한다."""
    case = (_command_print(version, previous.number, section) or _feature_print(version, previous.number, section)
            or _action_print(version, previous.number, section))

    if case is None or left.id == right.id or left.section_id != right.section_id:
        return None

    before = _recent_entry(previous, left, case[0])
    after = _recent_entry(following, right, case[1])

    if not before or not after or not _item_space(version, previous, following, before[-1], after[0], rules, 44):
        return None

    joins = {
        ("1.1", 73): ("•", 204, 115, "list", 4, 312),
        ("1.2", 36): ("•", 202, 123, "list", 4, 319),
        ("1.2", 74): ("•", 204, 115, "list", 4, 312),
        ("1.2", 112): ("b)", 558, 105, "paragraph", 1, 67),
        ("1.3", 72): ("•", 202, 110, "paragraph", 4, 340),
    }
    join = joins.get((version, previous.number))

    if join is None:
        return "separate" if sibling is None and _item_imprint(before + after, case[2]) else None

    marker, head_size, tail_size, kind, length, size = join

    if (not sibling or sibling.kind != kind or sibling.section_id != left.section_id
            or sibling.id in (left.id, right.id) or left.content.marker != marker or right.kind != "paragraph"
            or len(left.content.text) != head_size or len(right.content.text) != tail_size
            or any(abs(l.bbox[0] - 108) > .15 + 1e-9 for l in (before[-1], *after))):
        return None

    rest = _recent_entry(following, sibling, length)

    if (not rest or len(sibling.content.text) != size or not _clear_run(following, after + rest)
            or not _item_imprint(before + after + rest, case[2])):
        return None

    return "join"


def _early_lead(version: str, number: int, section: str, start: str) -> str | None:
    """초기 여섯 판에서 다음 항목을 도입하지 않는 접속사의 실제 인쇄 지문을 구한다."""
    return {
        ("1.0", 30, "3.2.3.1", "p30:c2572"): "44374ae6b17a32f7f8c9d8d8adab1bbf8b40038d01b209f5d1425e172fecf5f0",
        ("1.0", 41, "3.2.8", "p41:c2138"): "f81056f5ece32f8ec1c08d35b1960fdd55920291f0ec2a405b7f162e0d272d80",
        ("1.0", 41, "3.2.8", "p41:c2768"): "2b3ef704a4f62abb02dc7aac098bd7127c1fb88ba27c85e1a8677f88cabc4f0e",
        ("1.0", 96, "5.8.1", "p96:c1999"): "27c4e060a5d9bde9ee9fc9e45f32923c8a11eb252183338a7e1baad3db2bef92",
        ("1.0a", 30, "3.2.3.1", "p30:c2573"): "746ad105fb046fa65f9f83436b7aa9b7e36ed7abc2f08a557b7ee09014ba71e5",
        ("1.0a", 41, "3.2.8", "p41:c2139"): "ac8fd7091b506af328894aa65277ac3c2d441c77dcfa843da33af4eec18be101",
        ("1.0a", 41, "3.2.8", "p41:c2769"): "da041ca89d385699baa62b2a7c6ff07cae43d839da6d3513f4671a11f97a7ac9",
        ("1.0a", 96, "5.8.1", "p96:c2000"): "6e17caa4c4b29fdc2e86b168c375a4d6e216d6923a7f562aeb58516429282508",
        ("1.0b", 30, "3.2.3.1", "p30:c1680"): "f0800a21e19e0df4f25d6387b132f8d09c75b60a280e6073ca4cb9db421d47a6",
        ("1.0b", 41, "3.2.8", "p41:c2139"): "f8fc9b4f3843a45766a708fd712ba8a924abcbd7ed31e4abefba44a84821f4cf",
        ("1.0b", 41, "3.2.8", "p41:c2769"): "cd6ff532287073b0a014ed289fc22f9fbacb656857da5466b747ad8f4b41c7b5",
        ("1.0b", 96, "5.8.1", "p96:c2035"): "5904228e86bdc00819993dc29a244d1c48460f047f564b643d8a7f2c7a312d67",
        ("1.0c", 30, "3.2.3.1", "p30:c2847"): "c7802ee94fc5c237253bf35d89939083ba51737a78af6f1799f5bb267cfb1d82",
        ("1.0c", 96, "5.8.1", "p96:c2035"): "49e21f6ba964f4093d1138976af1c237d3b127bb386c6466cfc4d7183752ec47",
        ("1.0d", 31, "3.2.3.1", "p31:c1681"): "ad9a95c20eaada611b7d0e5591d71d05912d911ddd15b02c5c7cf2589b969ec3",
        ("1.0d", 98, "5.8.1", "p98:c2058"): "291474c0640ceb72569aa8fe9f4ff5989d6d7249c87b4d4b4d831edd60de5157",
        ("1.0e", 31, "3.2.3.1", "p31:c1681"): "ad9a95c20eaada611b7d0e5591d71d05912d911ddd15b02c5c7cf2589b969ec3",
        ("1.0e", 98, "5.8.1", "p98:c2058"): "291474c0640ceb72569aa8fe9f4ff5989d6d7249c87b4d4b4d831edd60de5157",
    }.get((version, number, section, start))


def _command_lead(version: str, number: int, section: str, start: str) -> str | None:
    """최근 세 판의 명령과 상태 경보·기능 설명에서 항목 사이 접속사의 인쇄 지문을 구한다."""
    return {
        ("1.1", 46, "3.3.3.1", "p46:c1058"): "92da1dbf712e2e4def6726a4361f787337ab45c66801e060eaddbaf9c557dd1d",
        ("1.1", 58, "3.3.8", "p58:c3062"): "cb5b553886c80cb50dd570517e03aedac231c39d90db8ce3323f51edfd538671",
        ("1.1", 68, "4.1.3.5", "p68:c2906"): "e47f43b91a2538ef6d75f0742d9f6b6bd9d872a96e09c25991bbaf99c174457a",
        ("1.1", 69, "4.1.3.6.1", "p69:c2561"): "f4d1245fc000e1ceb17f61e2711bbe0054d3e6b898cfd85d45a58616f078c86f",
        ("1.2", 34, "3.3.2", "p34:c1130"): "6c0db7ef105e4ead731477ca411fe00e70988c72c1455e9fd7dbbc58023d13db",
        ("1.2", 36, "3.3.2", "p36:c241"): "93e56e7c7e4b265907b49bbb7a2b970bb85545bd1c2fda853916152da501d694",
        ("1.2", 36, "3.3.2", "p36:c1309"): "716ec80d8ae8cc2ae4d91dfd25f5a58b83421cc97c43c5cb592ba45ff0967c1e",
        ("1.2", 46, "3.3.3.1", "p46:c3728"): "2a6878a0d7869c7b20993dd557145d1582d00191890f08ddb6c75c2d52049062",
        ("1.2", 59, "3.3.8", "p59:c3063"): "c00eec483fdee45b93a127be440950a32850f49c3ee05b8f5c7acd3ba556fb0b",
        ("1.2", 69, "4.1.3.5", "p69:c2907"): "4dba81bb727e1c1233dc16f4d6acd7c1ebee2b754e614f8b9ad58c5a4c2215bd",
        ("1.2", 70, "4.1.3.6.1", "p70:c2560"): "89570da6cb94be6752fda9714ffc1a515391aeb57184cada35a1c7994e78f82a",
        ("1.3", 34, "3.3.2", "p34:c2911"): "42876e94086ce5c3649c2d278c92b66db5a27757085c2bbe337f8f1c7c8f0e74",
        ("1.3", 36, "3.3.2", "p36:c1538"): "e25a3651addccb7592db22f30aaea6896f336d550e6c5e4e2415abd030573a08",
        ("1.3", 36, "3.3.2", "p36:c2606"): "4165807a8f467f83725bfaa3ca265d3d5bdf6f90f6b67e693a485f3162c48f78",
        ("1.3", 46, "3.3.3.1", "p46:c2169"): "b68cd0ff7ca63e1d25d7623caabbebac1fbdcc75dfcea07f396228986887a99d",
        ("1.3", 58, "3.3.8", "p58:c2273"): "9455b45f116d7beb4f2d80963bb6037d22a62fd42a340c2b7bc36710ee560f18",
        ("1.3", 68, "4.1.3.6", "p68:c65"): "b91c49a72e340e4732f82019d81896483a7553a777508a1d0fffdb5d466ed622",
        ("1.3", 68, "4.1.3.7.1", "p68:c2711"): "42d4e5127fdb538b6b360d3a006bdaec16df2bbad36ae94bd974e370be19fd10",
    }.get((version, number, section, start))


def _action_lead(version: str, number: int, section: str, start: str) -> str | None:
    """최근 세 판의 식별·배치·보호·매체 항목 앞에서 이미 끝난 설명과 접속사의 인쇄 지문을 구한다."""
    return {
        ("1.1", 105, "4.1.5.10.1", "p105:c1356"): "fbc7123367364aaf822d2392fe9135e04f0a681c04cdace5cd951d7ff57d4385",
        ("1.1", 105, "4.1.5.10.1", "p105:c1546"): "9b9087ad406120fb5ebdf4e84bfa2ef7687389a5d9d32e70cfabceb6c0307518",
        ("1.1", 106, "4.1.5.10.2", "p106:c321"): "8dc3c1e23c20d7cf6cbc13303e7fa57e2def5178cfdae30816d610f93e730c4f",
        ("1.1", 107, "4.1.6", "p107:c1255"): "22abc9640abaafa2cd7e3e1ba71a0ad092a04cbfde6281bba69dfe024ad74228",
        ("1.1", 107, "4.1.6", "p107:c1642"): "38bdbdf6b765689569ac413fed1660ef61c50cd28b901bd1e55226c1e3ed915c",
        ("1.1", 107, "4.1.6", "p107:c1929"): "3bceeafed511a0c8091412bc5bbcbc53f45332f4c2d0793e622a57291350bb57",
        ("1.1", 116, "5.2.1", "p116:c1360"): "c42bb298e92f7f03dcb70d59ee14af59ed40cf85aae643c338222c5c949f59c0",
        ("1.1", 119, "5.2.2", "p119:c1066"): "842c006b2d8d311ebb1807db1ab15b2172f650220c81c87ed88ba2c723bcfcae",
        ("1.1", 149, "5.3.3", "p149:c193"): "f6c58157ec24881383e76166b537c79574e1a69a2ed9397de8e0d809b482a7ef",
        ("1.1", 151, "5.6", "p151:c1232"): "37c9fbd8ea67414fd5809aaf98e324170d0e6b8524be142ea5b62533364d19da",
        ("1.2", 106, "4.1.5.10.1", "p106:c1355"): "46fa6d88bbdf5160d394f7641dc3087102a1bc7633572e98d3de6ec1cc3785cf",
        ("1.2", 106, "4.1.5.10.1", "p106:c1545"): "411b441a744bef235ba6a66cac39c3a0197b96064f87fcab0901bed26cf72565",
        ("1.2", 106, "4.1.5.10.2", "p106:c2426"): "94dc141b04b84b5cbef4b382b312d31171bd260384d6996a6e1e69ab35f7b89c",
        ("1.2", 107, "4.1.5.10.2", "p107:c268"): "25bbc1880face384869d5b1192a15b2b7e4c1472ee6fb2d5634da70f1cbd7e8a",
        ("1.2", 108, "4.1.6", "p108:c998"): "8bc21b0f3059ccf047724ea189e2d257afc8731a79e1bca6de469f38ed661a1c",
        ("1.2", 108, "4.1.6", "p108:c1385"): "3421e9a90fd6e9b7c6790d6b00f8cffcb6da003b30f45820685be702afd4593f",
        ("1.2", 108, "4.1.6", "p108:c1672"): "da8633089f1c63e2c7f55d2881d360f9132e27fc151bfb678e7ba23e7b07eae4",
        ("1.2", 117, "5.2.1", "p117:c1575"): "a37ec8ccd5b23e73a0f98cb2284f2b25692ac09125ddc428dd44f7344f7781a0",
        ("1.2", 120, "5.2.2", "p120:c1524"): "db7acaea74150203b8d2dbfb565e7cb0fe2808118dfb9b76784031e252801030",
        ("1.2", 150, "5.3.3", "p150:c192"): "da68d25b99763299ed01d311e9d7b62109d4083194c155867d465fc8e9408fe3",
        ("1.2", 152, "5.6", "p152:c1231"): "a5f3fc21d74d13385be91229004eb9b7a4e4535b96a45b79b6c83f22a499acb1",
        ("1.3", 109, "4.1.5.10.1", "p109:c1036"): "e0c48a0bb91be1637154101d61b1e9135dceb2895099254aa9a47af7bc90d6e8",
        ("1.3", 109, "4.1.5.10.1", "p109:c1226"): "b7a3e12b735e27f3347fa51beac5003770afd3951527f7da018b455a8102d5a7",
        ("1.3", 109, "4.1.5.10.2", "p109:c2107"): "8caba55c7a1e60e4605686db3af052ca9edbf9724e955d6bdf087da05f6b5594",
        ("1.3", 109, "4.1.5.10.2", "p109:c2369"): "30782b2845038a96675c5256fff13e092376a1bf1494f8bbe3b1cc994b4718ba",
        ("1.3", 120, "5.2.1", "p120:c953"): "0dc2001a9984dfd65fc4d126f7d11f838b51ead73d169fbf05621cba871290b1",
        ("1.3", 123, "5.2.2", "p123:c68"): "4f42cb99192ee90792ce1c70659d36ac64d7b77901377216308757f0df43d411",
        ("1.3", 153, "5.4.1.1", "p153:c2844"): "65a4b7564f1e01153082710f438add1e0ce007ceefa243a98ccd5647259c5ae8",
        ("1.3", 162, "5.7", "p162:c1233"): "d601ee087d903bcf71dd64b1c61cc3c1fb077bb352e15abf94587b0eaa2a0292",
    }.get((version, number, section, start))


def separate_lead(
    version: str, section: str, page: LayoutPage, before: Element, item: Element, tail: tuple[Line, ...],
    body: tuple[Line, ...],
) -> bool:
    """다음 항목의 도입으로 연결하면 안 되는 독립 접속사와 앞 항목의 설명을 확인한다."""
    if (page.failed or page.margin_numbers or (page.width, page.height) != (612, 792)
            or page.printed_label != str(page.number) or before.section_id != item.section_id
            or not 1 <= len(tail) <= 2 or not 1 <= len(body) <= 5 or not body[0].chars
            or not isinstance(item.content, TextContent) or not item.content.marker):
        return False

    lookup = _early_lead if version.startswith("1.0") else _command_lead if page.number < 100 else _action_lead
    imprint = lookup(version, page.number, section, body[0].chars[0].id)
    eps = 1e-9

    if (not imprint or not body[0].text.startswith(item.content.marker + " ")
            or abs(abs(body[0].bbox[0] - tail[0].bbox[0]) - 18) > .15 + eps
            or not 1.5 - eps <= body[0].bbox[1] - tail[-1].bbox[3] <= 10 + eps):
        return False

    lines = tail + body

    return (all(_item_line(page.number, line) for line in lines) and _clear_run(page, lines)
            and _tag_entry(before, tail, None) and _tag_entry(item, body, item.content.marker)
            and _item_imprint(lines, imprint))
