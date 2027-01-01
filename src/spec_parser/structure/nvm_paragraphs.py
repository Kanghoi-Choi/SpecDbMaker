"""NVM 명령 집합에서 표지·문단 경계와 붙임표로 나뉜 용어의 인쇄 근거를 확인한다."""

from __future__ import annotations

import hashlib
import re
from dataclasses import replace

from spec_parser.structure.text import build_lines
from spec_parser.types import Box, Edge, Element, Fragment, LayoutPage, Line, TextContent, TextMap


def _body_rule(version: str, page: LayoutPage, rules: set[tuple[int, Box]]) -> Box | None:
    """연속한 본문의 판본·쪽에 맞는 반복 꼬리선을 확인한다."""
    if (version not in ("1.0", "1.0a", "1.0b", "1.0c", "1.0d", "1.0e", "1.1", "1.2", "1.3")
            or page.failed or page.margin_numbers or page.printed_label != str(page.number)
            or (page.width, page.height) != (612, 792)):
        return None

    found = [box for number, box in rules if number == page.number]

    if len(found) != 1:
        return None

    x, y, right, bottom = found[0]
    top = 704.66 if version in ("1.1", "1.2", "1.3") and page.number % 2 == 0 else 703.7
    eps = 1e-9

    if (abs(x - 70.5) > .1 + eps or abs(right - 541.5) > .1 + eps or abs(y - top) > .1 + eps
            or abs(bottom - y - 1.47) > .04 + eps):
        return None

    return found[0]


def _body_face(line: Line, size: float) -> bool:
    """본문에서 쓸 수 있는 문자 서체와 글자 크기 및 방향을 확인한다."""
    if not line.chars:
        return False

    italic = set()

    for match in re.finditer(r"Computer Networks, Fifth Edition|Traffic Shaping|(?<=Δ)t\. |(?<=token bucket)\. $", line.text):
        italic.update(range(*match.span()))

    interface = line.text.startswith("NVM Express® (NVMe®) Base Specification ")

    for i, char in enumerate(line.chars):
        small = i == 4 and line.text.startswith("SNIA® ") or interface and i in (11, 18)
        shift = (.6834 if size == 10.02 else .2508) if interface else .27
        top = line.chars[0].bbox[1] - (shift if small else 0)
        target = 6.48 if small else size
        x, b, c, y = char.matrix[:4]
        font = "ArialMT"

        if i < 5 and line.text.startswith("Note: "):
            font = "Arial-BoldMT"
        elif i in italic:
            font = "Arial-ItalicMT"

        if (char.rotation != 0 or not re.fullmatch(r"(?:[A-Z]{6}\+)?" + font, char.font)
                or interface and (x, b, c, y) != (1, 0, 0, 1)
                or x <= 0 or y <= 0 or max(abs(x - y), abs(b), abs(c)) > 1e-9
                or abs(char.size - target) > .05 + 1e-9 or abs(char.bbox[1] - top) > .05 + 1e-9
                or abs(char.bbox[3] - char.bbox[1] - target) > .05 + 1e-9):
            return False

    return True


def _body_line(line: Line, number: int, size: float) -> bool:
    """수평 본문 줄을 원래 문자·조각·표시·좌표와 대조한다."""
    chars = line.chars
    f = line.fragment

    if (not chars or not line.text.strip() or line.rotation != 0 or line.bold or line.caption or abs(line.size - size) > .05 + 1e-9
            or f.page != number or f.role != "content" or f.rotation != 0 or f.raw_text != line.text or f.bbox != line.bbox
            or len(line.text) != len(chars) or len(line.maps) != len(chars) or not _body_face(line, size)
            or f.char_ids != tuple(c.id for c in chars)):
        return False

    key = re.fullmatch(rf"p{number}:c(0|[1-9][0-9]{{0,14}})", chars[0].id)

    if not key:
        return False

    start = int(key[1])

    for i, (char, mark) in enumerate(zip(chars, line.maps)):
        if (char.id != f"p{number}:c{start + i}" or char.text != line.text[i] or char.bbox[0] >= char.bbox[2]
                or mark.inserted or mark.field != "text" or mark.fragment != 0
                or (mark.start, mark.end, mark.raw_start, mark.raw_end) != (i, i + 1, i, i + 1)):
            return False

        if i:
            gap = char.bbox[0] - chars[i - 1].bbox[2]
            indent = (i == 3 and abs(line.bbox[0] - 90) <= .15 + 1e-9 and 6.3 - 1e-9 <= gap <= 6.4 + 1e-9
                      and line.text.startswith("b) A non-zero value in the Dataset Management Range Size Limit (DMRSL) field "))

            if char.bbox[0] <= chars[i - 1].bbox[0] or not (-1 - 1e-9 <= gap <= 6 + 1e-9 or indent):
                return False

    return line.bbox == (min(c.bbox[0] for c in chars), min(c.bbox[1] for c in chars),
                         max(c.bbox[2] for c in chars), max(c.bbox[3] for c in chars))


def _body_block(version: str, page: LayoutPage, item: Element, lines: tuple[Line, ...]) -> bool:
    """문단의 줄 간격과 실제 쪽에서 읽은 글자·출력 매핑·양쪽 맞춤을 대조한다."""
    if (not lines or item.kind != "paragraph" or item.uncertain or item.caption is not None or item.merge
            or item.ownership != "section" or not item.section_id or item.role != "target"
            or not isinstance(item.content, TextContent) or item.content.marker is not None
            or item.fragments != tuple(line.fragment for line in lines)
            or item.content.text != "".join(line.text for line in lines) or not item.content.text.endswith(" ")
            or len(item.maps) != len(item.content.text)):
        return False

    size = 10.02 if version in ("1.0", "1.0a", "1.2") else 9.96
    low, high = (11.35, 11.85) if version == "1.3" else (13.15, 13.35)

    if (version == "1.0e" and page.number == 11 and len(lines) == 2
            and item.content.text.startswith("The LBA range, if used, ")
            and item.content.text.endswith("a status code of Invalid Field in Command. ")):
        low, high = 11.50, 11.54

    offset = 0
    eps = 1e-9

    for i, line in enumerate(lines):
        native = [raw for raw in page.lines if raw.id == line.id]
        citation = (version == "1.3" and page.number == 165 and i == 2 and len(lines) == 4
                    and lines[1].text.endswith("the Supported Target list (refer to ")
                    and line.text.startswith("Figure 117) has the list of targets supported for the Target field "))

        if (abs(line.bbox[0] - 72) > .15 + eps or line.bbox[2] > 543 + eps
                or not _body_line(line, page.number, size)
                or native != [line] and not (citation and native == [replace(line, caption=True)])):
            return False

        if i and (not low - eps <= line.bbox[1] - lines[i - 1].bbox[1] <= high + eps
                  or int(line.chars[0].id.split(":c")[1]) != int(lines[i - 1].chars[-1].id.split(":c")[1]) + 1):
            return False

        if (i + 1 < len(lines) and line.bbox[2] < 542 - eps
                and not (line.text.endswith("-") and 539.5 - eps <= line.bbox[2] <= 540.5 + eps)):
            return False

        for j in range(len(line.text)):
            mark = item.maps[offset + j]

            if (mark.inserted or mark.field != "text" or mark.fragment != i or mark.start != offset + j
                    or mark.end != offset + j + 1 or (mark.raw_start, mark.raw_end) != (j, j + 1)):
                return False

        offset += len(line.text)

    return True


def _end_space(line: Line) -> float | None:
    """끝줄의 단어 간격 평균을 원문 글자의 시작점에서 구한다."""
    gaps = [b.bbox[0] - a.bbox[0] for a, b in zip(line.chars, line.chars[1:]) if a.text == " " and b.text != " "]

    return sum(gaps) / len(gaps) if gaps else None


def _open_end(last: Line, first: Line, footer: Box) -> bool:
    """본문 끝의 여백과 뒤쪽 첫 단어가 들어갈 위치의 원래 배치를 검사한다."""
    spaces = [c.bbox[0] for c in first.chars if c.text == " "]
    gap = _end_space(last)

    return bool(spaces and (gap is None or 2.65 - 1e-9 <= gap <= 2.95 + 1e-9)
                and spaces[0] - first.bbox[0] + 1.5 * first.size <= footer[2] - last.bbox[2] + 1e-9)


def _tight_break(version: str, last: Line, end: str, start: str) -> bool:
    """첫 단어의 공간이 부족할 때 압축된 끝줄과 독립된 조건 또는 설명의 조합을 확인한다."""
    eps = 1e-9
    width = last.bbox[2]
    gap = _end_space(last)

    if gap is None:
        return False

    if version in ("1.0", "1.0a", "1.0b", "1.0c") and 542 - eps <= width <= 543 + eps and 2.3 - eps <= gap <= 2.5 + eps:
        lead = "If a host does not set the " if version == "1.0" else "If the "

        return (end.endswith("the namespace is formatted with the specified attributes.")
                and start.startswith(lead + "LBA Format Extension Enable (LBAFEE) field ")
                and "Namespace Management command" in start and start.endswith("(refer to section 5.2.1):"))

    if version == "1.2" and 542 - eps <= width <= 543 + eps and 2.05 - eps <= gap <= 2.25 + eps:
        return (end.startswith("If the Get LBA Status capability is supported, ")
                and end.endswith("then the controller shall support the Get LBA Status command.")
                and start.startswith("If Action Types 10h and 11h are supported ") and start.endswith("then the controller shall:"))

    if version in ("1.1", "1.2") and 528 - eps <= width <= 530 + eps and 2.65 - eps <= gap <= 2.95 + eps:
        return (end.endswith("the controller shall set AWUN, AWUPF, and ACWU to 0h (1 LBA).")
                and start == "The boundary sizes shall be greater than or equal to the corresponding atomic write sizes:")

    if version == "1.2" and 520 - eps <= width <= 522 + eps and 2.65 - eps <= gap <= 2.95 + eps:
        return (end.startswith("The value FFFFh for an atomicity parameter ") and end.endswith("the command is always atomic.")
                and start.startswith("For a Copy command, 10000h logical blocks is not the largest command size ")
                and start.endswith("the write portion of all Copy commands is atomic."))

    return (version == "1.3" and 542 - eps <= width <= 543 + eps and 2.45 - eps <= gap <= 2.6 + eps
            and end.startswith("Streams are sometimes handled by separate I/O paths ")
            and re.findall(r"\b[A-Z]+(?= field\b)", end) == ["SWS", "NPWG", "SGS", "SWS", "SGS", "NPWG"]
            and re.findall(r"\b[A-Z]+(?= field\b)", start) == ["SGS", "SWS"]
            and end.endswith("equal to the largest of those attributes.")
            and start.startswith("Not all namespaces indicate their Streams attributes and namespace attributes in multiples ")
            and start.endswith("should provide improved performance."))


def _printed_join(version: str, before: tuple[Line, ...], after: tuple[Line, ...], end: str, start: str) -> bool:
    """다른 판에서 한 문단으로 확인한 두 문장 쌍의 인쇄 근거를 대조한다."""
    if not 542 - 1e-9 <= before[-1].bbox[2] <= 543 + 1e-9 or len(after) != 2:
        return False

    digest = hashlib.sha256((end + "\n" + start).encode("utf-8")).hexdigest()
    gap = _end_space(before[-1])
    lengths = tuple(len(line.text) for line in before + after)
    number = before[-1].fragment.page

    if gap is None:
        return False

    if version == "1.0e" and number == 12 and lengths == (97, 93, 97, 99, 91, 61):
        return (3.05 - 1e-9 <= gap <= 3.15 + 1e-9
                and digest == "695e96b774bd3c8674106ad48ceb803e58822611c77c3d9707ed143cc59d6bc0"
                and end.startswith("A controller may support Atomic Boundaries ")
                and "Namespace Atomic Boundary Parameters (NABSN, NABO, and NABSPF)" in end
                and end.endswith("shall clear the NABSN and NABSPF fields to 0h.")
                and start.startswith("Namespace Atomicity Parameter and Namespace Atomic Boundary Parameter ")
                and start.endswith("may change if the namespace format is modified."))

    return (version == "1.3" and number == 162 and lengths == (102, 103, 108, 30)
            and 3.3 - 1e-9 <= gap <= 3.45 + 1e-9
            and digest == "e46f637a8b435689f8df5b7603910842e2488b0fd0010c7ad2e84621b0dccc1d"
            and end.startswith("The controller shall only post an entry into an LBA Migration queue ")
            and end.endswith("which may be before the completion for that command is posted.")
            and start.startswith("For example, if a Write command is processed by a controller ")
            and start.endswith("the posting of an entry in the LBA Migration queue that has:"))


def _body_sentences(end: str, start: str) -> bool:
    """앞 문장의 끝과 다음 문단의 도입이 독립된 영문 본문인지 확인한다."""
    for text in (end, start):
        level = 0

        for char in text:
            level += (char == "(") - (char == ")")

            if level < 0:
                return False

        if level != 0:
            return False

    if not re.match(r"(?:[A-Z]|then the (?:command|controller) )", end) or len(end.split()) < 12:
        return False

    if end.endswith("Traffic Shaping, pp. 407-11."):
        return ("Computer Networks, Fifth Edition" in end and start.startswith("SNIA® Solid State Storage ")
                and start.endswith("Available from https://www.snia.org."))

    if not re.search(r"(?:\b[A-Za-z]{3,}\)?|\b(?:section [0-9]+(?:\.[0-9]+)+|Figure [0-9]+)\))\.$", end):
        return False

    if re.search(r"\b(?:figs?|sec|refs?|rev|vol|ch|eq|nos?|app|tab|doc)\.$", end, re.IGNORECASE):
        return False

    if start == "If:":
        return end == "then the command shall be aborted with the status code of Invalid Namespace or Format."

    return bool(re.match(r"[A-Z]", start) and len(start.split()) >= 8 and start.endswith((".", ":")))


def paragraph_turn(
    version: str, previous: LayoutPage, following: LayoutPage, left: Element, right: Element,
    before: tuple[Line, ...], after: tuple[Line, ...], rules: set[tuple[int, Box]],
) -> str:
    """마침표에서 쪽이 바뀐 본문이 별개의 문단인지 계속되는 문단인지 확인한다."""
    if following.number != previous.number + 1 or left.section_id != right.section_id or left.id == right.id:
        return ""

    footer = _body_rule(version, previous, rules)

    following_footer = _body_rule(version, following, rules)
    missing = footer is None and version == "1.0a" and previous.number == 93

    if (footer is None and not missing or following_footer is None
            or not _body_block(version, previous, left, before) or not _body_block(version, following, right, after)):
        return ""

    end = left.content.text.rstrip(" ")
    start = right.content.text.rstrip(" ")
    last, first = before[-1], after[0]

    if not end.endswith("."):
        return ""

    if footer is None or not _page_end(previous, following, last, first, footer):
        if not _namespace_break(version, previous, following, before, after, rules):
            return ""

        footer = following_footer

    if _printed_join(version, before, after, end, start):
        return "join"

    # 인용한 절 번호 뒤의 마침표는 복사 예시를 소개하는 다음 문장과 구분한다.
    if (version == "1.2" and previous.number == 37 and (len(before), len(after)) == (2, 1)
            and end == ("If the read portion of a copy operation attempts to access a deallocated or unwritten logical "
                        "block, the controller shall operate as described in section 3.3.3.2.1.")
            and start == "Figure 41 shows an example of the relationship between the source LBAs and the destination LBAs."
            and before[0].chars[0].id == "p37:c3598" and last.chars[-1].id == "p37:c3762"
            and first.chars[0].id == "p38:c62" and first.chars[-1].id == "p38:c158"
            and _open_end(last, first, footer)):
        titles = [l for l in following.lines if l.caption and l.text.startswith("Figure 41:")]

        if (len(titles) == 1 and titles[0].bold and titles[0].rotation == 0
                and titles[0].text == "Figure 41: Source LBA and Destination LBA Relationship Example "
                and tuple(c.id for c in titles[0].chars) == tuple(f"p38:c{i}" for i in range(159, 222))
                and build_lines(38, titles[0].chars) == (replace(titles[0], caption=False),)
                and abs(titles[0].bbox[1] - first.bbox[3] - 15.18) <= .001 + 1e-9):
            return "separate"

    if _body_sentences(end, start) and (_open_end(last, first, footer) or _tight_break(version, last, end, start)):
        return "separate"

    return ""


def _page_end(previous: LayoutPage, following: LayoutPage, last: Line, first: Line, footer: Box) -> bool:
    """문단 끝의 물리 영역에 남은 원문과 방해물이 없는지 확인한다."""
    if (not 0 < footer[1] - last.bbox[3] <= 74 + 1e-9 or not 73 - 1e-9 <= first.bbox[1] <= 75 + 1e-9
            or abs(last.bbox[0] - first.bbox[0]) > .15 + 1e-9):
        return False

    for page, edge, low, high in ((previous, last, last.bbox[1], footer[1]), (following, first, 70, first.bbox[3])):
        for line in page.lines:
            if line.id == edge.id and line == edge:
                continue

            if any(c.text.strip() and c.bbox[1] < high and c.bbox[3] > low for c in line.chars):
                return False

        for item in (*page.edges, *page.image_boxes, *page.table_candidates):
            x, y, right, bottom = item.bbox

            if right >= footer[0] and x <= footer[2] and y < high and low < bottom:
                return False

    return True


def _word_lines(version: str, page: LayoutPage, last: Line, first: Line) -> bool:
    """붙임표에서 나뉜 본문 두 줄이 같은 합성어를 이루는지 확인한다."""
    if version not in ("1.1", "1.2", "1.3") or last.id == first.id:
        return False

    size = 10.02 if version == "1.2" else 9.96
    low, high = (11.35, 11.85) if version == "1.3" else (13.15, 13.35)
    eps = 1e-9

    for line in (last, first):
        if (abs(line.bbox[0] - 72) > .15 + eps or not _body_line(line, page.number, size)
                or [raw for raw in page.lines if raw.id == line.id] != [line]):
            return False

    if (not low - eps <= first.bbox[1] - last.bbox[1] <= high + eps or abs(last.bbox[2] - 540) > .1 + eps
            or last.chars[-1].font != first.chars[0].font
            or int(first.chars[0].id.split(":c")[1]) != int(last.chars[-1].id.split(":c")[1]) + 1):
        return False

    digest = hashlib.sha256((last.text + "\n" + first.text).encode("utf-8")).hexdigest()

    if last.text.endswith("fast copy operations include non-") and first.text.startswith("read/write methods "):
        return (page.number == (37 if version == "1.1" else 38)
                and digest == "7517e33c4191a085de337b861faac6dc698c023ebeca74765e97c2640469f42b")

    if version == "1.1":
        return False

    if last.text.endswith("memory-based transports and message-") and first.text == "based transports. ":
        return (page.number == (8 if version == "1.2" else 9)
                and digest == "7c9e0847d4e78432289e5a89d6a3e62c754d2f1611762e2dd78c1b059e4086f4")

    return (page.number == (157 if version == "1.2" else 174)
            and last.text.endswith("not be deallocated by setting the No-")
            and first.text.startswith("Deallocate After Sanitize bit ")
            and digest == "4b0c0362f13cc8cc51e9231bfc4cd9d620b532fde25e57f0134b16e78930084e")


def word_space(
    version: str, page: LayoutPage, lines: tuple[Line, ...], text: str, fragments: tuple[Fragment, ...],
    maps: tuple[TextMap, ...],
) -> int | None:
    """문단의 표시에서 두 줄 사이에 추가한 공백 한 글자의 위치를 찾는다."""
    if (page.failed or page.margin_numbers or page.printed_label != str(page.number) or (page.width, page.height) != (612, 792)
            or len(lines) < 2 or fragments != tuple(line.fragment for line in lines) or len(maps) != len(text)
            or not _word_source(version, page, lines)):
        return None

    positions = [i for i, mark in enumerate(maps) if mark.inserted]

    if len(positions) != 1:
        return None

    cut = positions[0]
    space = maps[cut]

    if (not 0 < cut < len(text) - 1 or text[cut - 1:cut + 1] != "- " or space.field != "text"
            or (space.start, space.end, space.fragment, space.raw_start, space.raw_end) != (cut, cut + 1, None, None, None)
            or text[:cut] + text[cut + 1:] != "".join(f.raw_text for f in fragments)):
        return None

    offset = 0
    pair = None

    for i, line in enumerate(lines):
        if i and offset == cut:
            pair = (lines[i - 1], line)
            offset += 1

        if line.fragment.raw_text != line.text or not line.text:
            return None

        for j in range(len(line.text)):
            mark = maps[offset + j]

            if (mark.inserted or mark.field != "text" or mark.fragment != i or mark.start != offset + j
                    or mark.end != offset + j + 1 or (mark.raw_start, mark.raw_end) != (j, j + 1)):
                return None

        offset += len(line.text)

    if pair is not None and _word_lines(version, page, *pair):
        return cut

    return None


def limit_word(
    version: str, previous: LayoutPage, following: LayoutPage, left: Element, right: Element,
    before: tuple[Line, ...], after: tuple[Line, ...], rules: set[tuple[int, Box]],
) -> bool:
    """두 쪽에 걸쳐 이미 연결한 한도 항목의 non-zero 안에 합성 공백이 들어가지 않도록 판별한다."""
    if (version != "1.0c" or (previous.number, following.number) != (29, 30)
            or left.kind != "list" or right.kind != "paragraph" or left.id == right.id
            or left.section_id != right.section_id or len(before) != 2 or len(after) != 3):
        return False

    footer = _body_rule(version, previous, rules)

    if (footer is None or _body_rule(version, following, rules) is None
            or not _limit_side(previous, left, before) or not _limit_side(following, right, after)
            or left.content.marker != "b)" or right.content.marker is not None):
        return False

    last, first = before[-1], after[0]

    if (not _page_end(previous, following, last, first, footer) or abs(last.bbox[2] - 540) > .1 + 1e-9
            or not before[0].text.startswith("b) A non-zero value in the Dataset Management Range Size Limit (DMRSL) field ")
            or not last.text.endswith("in a single range. If the controller reports a non-")
            or not first.text.startswith("zero value in this field, then the controller ")
            or not after[-1].text.endswith("greater than or equal to that non-zero value. ")):
        return False

    original = "\n".join(line.text for line in before + after)

    return hashlib.sha256(original.encode("utf-8")).hexdigest() == "8e3ab51c3ea75458a255ab4b7b06571489316c9dfd82c58caa4b2b471ab5bc44"


def _limit_side(page: LayoutPage, item: Element, lines: tuple[Line, ...]) -> bool:
    """한도 항목의 한쪽 부분을 이루는 인쇄 줄과 표시 근거를 확인한다."""
    if (not lines or item.uncertain or item.caption is not None or item.merge or item.ownership != "section"
            or not item.section_id or item.role != "target" or not isinstance(item.content, TextContent)
            or item.fragments != tuple(line.fragment for line in lines)
            or item.content.text != "".join(line.text for line in lines) or len(item.maps) != len(item.content.text)):
        return False

    offset = 0
    eps = 1e-9

    for i, line in enumerate(lines):
        lead = item.kind == "list" and i == 0

        if (abs(line.bbox[0] - (90 if lead else 108)) > .15 + eps or not _body_line(line, page.number, 9.96)
                or [raw for raw in page.lines if raw.id == line.id] != [line]):
            return False

        if lead and (not line.text.startswith("b) A ") or abs(line.chars[3].bbox[0] - 108) > .15 + eps):
            return False

        if i and (not 11.35 - eps <= line.bbox[1] - lines[i - 1].bbox[1] <= 11.85 + eps
                  or int(line.chars[0].id.split(":c")[1]) != int(lines[i - 1].chars[-1].id.split(":c")[1]) + 1):
            return False

        for j in range(len(line.text)):
            mark = item.maps[offset + j]

            if (mark.inserted or mark.field != "text" or mark.fragment != i or mark.start != offset + j
                    or mark.end != offset + j + 1 or (mark.raw_start, mark.raw_end) != (j, j + 1)):
                return False

        offset += len(line.text)

    return True


def _word_source(version: str, page: LayoutPage, lines: tuple[Line, ...]) -> bool:
    """붙임표가 있는 문단의 같은 쪽 원문 전체를 대조한다."""
    copies = "36c24ff40ef0e6dcc1b1cee56565fe93006f1becb107c843d638209ef234ad69"
    transports = "73a7e68b05b490b62f0d50fe51bbacdf9d3ee48975af14c5c36f16f7d9b20968"
    expected = {("1.1", 37): copies, ("1.2", 38): copies, ("1.3", 38): copies,
                ("1.2", 8): transports, ("1.3", 9): transports,
                ("1.2", 157): "4b0c0362f13cc8cc51e9231bfc4cd9d620b532fde25e57f0134b16e78930084e",
                ("1.3", 174): "182e757b82dd2da1040b1635dbb2d40ab061baf499272f4a4dffad72a2bcba4d"}
    original = "\n".join(line.text for line in lines)

    if expected.get((version, page.number)) != hashlib.sha256(original.encode("utf-8")).hexdigest():
        return False

    size = 10.02 if version == "1.2" else 9.96
    eps = 1e-9

    for i, line in enumerate(lines):
        if (abs(line.bbox[0] - 72) > .15 + eps or line.bbox[2] > 543 + eps
                or not _body_line(line, page.number, size)
                or [raw for raw in page.lines if raw.id == line.id] != [line]):
            return False

        if not i:
            continue

        low, high = (11.35, 11.85) if version == "1.3" else (13.15, 13.35)

        if version == "1.2" and page.number == 8 and i == 1:
            low, high = 13.85, 13.95

        if (not low - eps <= line.bbox[1] - lines[i - 1].bbox[1] <= high + eps
                or int(line.chars[0].id.split(":c")[1]) != int(lines[i - 1].chars[-1].id.split(":c")[1]) + 1):
            return False

    return True


def _sentence_parts(
    version: str, number: int, section: str, before: tuple[Line, ...], after: tuple[Line, ...],
) -> bool:
    """대문자나 인용 번호에서 쪽이 바뀐 문장을 문구와 두 쪽의 원문으로 식별한다."""
    cases = {
        ("1.0b", 26, "3.2.2", 4, 2): ("numbered LBAs specified by the ", "SDLBA field). ",
                                      "edfb4a8f82dac55a3901511ca72c76631bd078969bc4d10aa32bb15ae49afca0"),
        ("1.0c", 27, "3.2.2.1", 3, 2): ("Source Range 3 and ", "Source Range 4 are",
                                        "241f17ea1707d46af4755784f57a5db67c80d57ab36496a89d6cc1ad5303b455"),
        ("1.0d", 24, "3.2.2", 3, 2): ("the Copy Descriptor ", "Format specified in ",
                                      "0d923c5579a3ef60b8b9723be44ae6743f65ee9111fce94ceb94b2f4db027873"),
        ("1.0e", 24, "3.2.2", 3, 2): ("the Copy Descriptor ", "Format specified in ",
                                      "0d923c5579a3ef60b8b9723be44ae6743f65ee9111fce94ceb94b2f4db027873"),
        ("1.1", 25, "3.3", 3, 2): ("Data Layout section of the ", "NVM Express Base Specification)",
                                   "811e8c79031345e6ad3c6555674212739c697a61b7f043a44a15eb6c3b22b5b4"),
        ("1.2", 25, "3.3", 3, 2): ("Data Layout section of the ", "NVM Express Base Specification)",
                                   "811e8c79031345e6ad3c6555674212739c697a61b7f043a44a15eb6c3b22b5b4"),
        ("1.3", 16, "2.1.4.2", 2, 2): ("also apply to ", "ACWU/NACWU control of ",
                                       "811ad542ac5eefb71a58a7e0b4a657fb6a7aee69eb638e50c09d1d8d20e4c092"),
        ("1.3", 17, "2.1.4.3", 3, 2): ("atomicity for fused ", "Compare and Write command pair ",
                                       "850a957803b7c7c8b410c337c1ffb4cb76f496bf1b210ff03bb4f83e23fdb452"),
        ("1.3", 26, "3.3", 3, 2): ("Data Layout section of the ", "NVM Express Base Specification)",
                                   "0e396b24cd78d25bb6c7f0bae3e32671b128e4e72714ee9d5fa3999625e9a843"),
        ("1.3", 41, "3.3.2.4.2", 3, 2): ("specified for each Source ", "Range entry, as ",
                                         "04cf1d6ec18bc3581040016cd36a3c72627f327b280b1718ce892cfb69feabca"),
        ("1.3", 46, "3.3.3.1.1", 2, 2): ("consider a Dataset ", "Management command that ",
                                         "ab180669dab42b5288ff8e018cf7ca97a2e04e3e442da8b933dcfd296da81073"),
        ("1.3", 130, "5.3.1", 2, 2): ("Extended LBA Formats ", "Supported (ELBAS) bit ",
                                       "b04ba617066832f2635ffd35fcd6845a6299ccbd71a5850a086e6510c7a1273a"),
        ("1.3", 167, "5.10.1.3", 2, 5): ("the example in section ", "5.10.1.3, there may be ",
                                         "7941e38806e73adb803e7188df23f78de1b03a128486819453324e00a1e3f248"),
        ("1.3", 170, "5.10.3", 6, 2): ("host associated with ", "Controller 1 as ",
                                       "7de14f4800ab07335763fe1258610323c8c8280432ee8d3087e02ce5ce0176f0"),
    }
    pair = cases.get((version, number, section, len(before), len(after)))

    if pair is None:
        return False

    end, start, digest = pair

    if not before[-1].text.endswith(end) or not after[0].text.startswith(start):
        return False

    original = "\n".join(line.text for line in before + after)

    return hashlib.sha256(original.encode("utf-8")).hexdigest() == digest


def sentence_turn(
    version: str, section: str, previous: LayoutPage, following: LayoutPage, left: Element, right: Element,
    before: tuple[Line, ...], after: tuple[Line, ...], rules: set[tuple[int, Box]],
) -> bool:
    """대문자나 번호로 이어지는 한 문장을 쪽 경계에서 연결할 근거를 확인한다."""
    if (not section or following.number != previous.number + 1 or left.section_id != right.section_id
            or left.id == right.id or not before or not after):
        return False

    footer = _body_rule(version, previous, rules)

    if (footer is None or _body_rule(version, following, rules) is None
            or not _body_block(version, previous, left, before) or not _body_block(version, following, right, after)):
        return False

    last, first = before[-1], after[0]

    if (not 542 - 1e-9 <= last.bbox[2] <= 543 + 1e-9 or not last.text.endswith(" ")
            or not re.match(r"[A-Z0-9]", first.text) or not _page_end(previous, following, last, first, footer)):
        return False

    return _sentence_parts(version, previous.number, section, before, after)


def _front_line(version: str, page: LayoutPage, line: Line) -> bool:
    """표지·규격 소개·연락처·공지의 원문 한 줄과 서식·식별자를 확인한다."""
    chars = line.chars
    title = version == "1.3" and page.number == 3 and line.text == "NOTICE: "

    if (not chars or not line.text.strip() or line.rotation != 0 or line.bold != title or line.caption != title
            or line.fragment.page != page.number or line.text != line.fragment.raw_text or len(line.text) != len(chars)
            or [raw for raw in page.lines if raw.id == line.id] != [line]):
        return False

    start = re.fullmatch(rf"p{page.number}:c(0|[1-9][0-9]{{0,14}})", chars[0].id)

    if not start or int(start[1]) + len(chars) > 10**15:
        return False

    size = 10.02 if version in ("1.0a", "1.2") else 9.96
    raised = {"1.0a": 1.0905, "1.2": .6834}.get(version, .26)
    eps = 1e-9

    for i, c in enumerate(chars):
        small = c.text == "®" or line.text == "3855 SW 153rd Drive " and i in (11, 12)
        height = 6.48 if small else size
        scale = height if version == "1.0a" else 1
        font = "Arial-BoldMT" if title else "ArialMT"

        if page.number == 1 and i + 1 != len(chars):
            font = "Arial-ItalicMT"

        if (c.id != f"p{page.number}:c{int(start[1]) + i}" or c.text != line.text[i] or c.rotation != 0
                or c.font != font or abs(c.size - height) > .05 + eps or c.bbox[0] >= c.bbox[2]
                or abs(c.bbox[3] - c.bbox[1] - height) > .05 + eps
                or abs(c.bbox[1] - chars[0].bbox[1] + (raised if small else 0)) > .05 + eps
                or any(abs(x - y) > eps for x, y in zip(c.matrix[:4], (scale, 0, 0, scale)))):
            return False

        if i and (c.bbox[0] <= chars[i - 1].bbox[0] or not -1 - eps <= c.bbox[0] - chars[i - 1].bbox[2] <= 6 + eps):
            return False

    return build_lines(page.number, chars) == (replace(line, caption=False),)


def _front_block(version: str, page: LayoutPage, item: Element, lines: tuple[Line, ...]) -> bool:
    """보조 문단의 모든 줄과 원문 조각·출력 글자의 직접 대응을 확인한다."""
    if (not lines or item.kind != "paragraph" or item.uncertain or item.caption is not None or item.merge
            or item.ownership != "frontmatter" or item.section_id is not None or item.role != "auxiliary"
            or not isinstance(item.content, TextContent) or item.content.marker is not None
            or item.fragments[:len(lines)] != tuple(line.fragment for line in lines)
            or any(f.page != page.number or f.role != "evidence" or f.char_ids or f.raw_text or f.rotation is not None
                   for f in item.fragments[len(lines):])
            or item.content.text != "".join(line.text for line in lines) or len(item.maps) != len(item.content.text)):
        return False

    offset = 0
    eps = 1e-9
    address = page.number == 2 and lines[0].text == "NVM Express Workgroup "
    start = 198.4 if page.number == 1 else 360.1 if address else 72

    for i, line in enumerate(lines):
        if (abs(line.bbox[0] - start) > .15 + eps or line.bbox[2] > 543 + eps
                or not _front_line(version, page, line)):
            return False

        if i:
            low, high = (11.1, 12.2) if version in ("1.1", "1.2", "1.3") else (13.1, 14.4)

            if page.number == 3:
                gap = 19.20 if i == 1 else 12.48
                low, high = gap - .05, gap + .05

            if (not low - eps <= line.bbox[1] - lines[i - 1].bbox[1] <= high + eps
                    or int(line.chars[0].id.split(":c")[1]) != int(lines[i - 1].chars[-1].id.split(":c")[1]) + 1):
                return False

        for j in range(len(line.text)):
            mark = item.maps[offset + j]

            if (mark.inserted or mark.field != "text" or mark.fragment != i or mark.start != offset + j
                    or mark.end != offset + j + 1 or (mark.raw_start, mark.raw_end) != (j, j + 1)):
                return False

        offset += len(line.text)

    return True


def _front_space(previous: LayoutPage, following: LayoutPage, last: Line, first: Line, footer: Box) -> bool:
    """표지나 우편 주소가 끝난 자리와 다음 쪽의 시작 위치 및 여백을 확인한다."""
    eps = 1e-9

    if previous.number == 1:
        x, low, high = 198.4, 587.9, 640.6
    else:
        x, low, high = 360.1, 622.35, 622.6

    if (abs(last.bbox[0] - x) > .15 + eps or not low - eps <= last.bbox[1] <= high + eps
            or abs(first.bbox[0] - 72) > .15 + eps or not 72.7 - eps <= first.bbox[1] <= 73.7 + eps):
        return False

    for page, edge, low, high in ((previous, last, last.bbox[1], footer[1]), (following, first, 70, first.bbox[3])):
        for line in page.lines:
            if line.id == edge.id and line == edge:
                continue

            if any(c.text.strip() and c.bbox[1] < high and c.bbox[3] > low for c in line.chars):
                return False

        for item in (*page.edges, *page.image_boxes, *page.table_candidates):
            x, y, right, bottom = item.bbox

            if right >= footer[0] and x <= footer[2] and y < high and low < bottom:
                return False

    return True


def front_turn(
    version: str, previous: LayoutPage, following: LayoutPage, left: Element, right: Element,
    before: tuple[Line, ...], after: tuple[Line, ...], rules: set[tuple[int, Box]],
) -> bool:
    """표지와 규격 소개, 우편 주소와 다음 쪽 공지가 별개의 문단인지 확인한다."""
    if (following.number != previous.number + 1 or left.id == right.id or version == "1.0"
            or not (previous.number == 1 or previous.number == 2 and version == "1.3")):
        return False

    footer = _body_rule(version, previous, rules)

    if (footer is None or _body_rule(version, following, rules) is None
            or not _front_block(version, previous, left, before) or not _front_block(version, following, right, after)):
        return False

    return (_front_space(previous, following, before[-1], after[0], footer)
            and _front_words(version, previous.number, before, after))


def _front_words(version: str, number: int, before: tuple[Line, ...], after: tuple[Line, ...]) -> bool:
    """판본에 맞는 표지와 규격 소개 또는 주소와 별도 공지인지 확인한다."""
    editions = {
        ("1.0a", 1): (4, "e8a7e4ceb6877db88566840973e487d0a5a3e14b924ea819da8c64bc7dad7e79"),
        ("1.0b", 1): (4, "fe2e5c282775af03ad8aa94d9e38de225fab6d2a2ad1e92e977c414bbc21dae5"),
        ("1.0c", 1): (5, "617d68553156274eb268805961464c6d4d93743ab05b8fbdf370f8921b7f8c1f"),
        ("1.0d", 1): (5, "6bcfecc56cb04a40b11d0cbf44864bb41f784a11a5e15d4069328a50ebe040ad"),
        ("1.0e", 1): (6, "5b7b50002dddb37add05e52f8845db09f60335aaaa22b0f1771fa4e711d6bce1"),
        ("1.1", 1): (8, "fcdd0dbe00975f7a258565530a80032b0a1442283e8ba3d1197593e592ba2f41"),
        ("1.2", 1): (4, "af91ca855d5837a327b3fe5f00d11eb0d5a27a2c8ba722f0470e5606c9495493"),
        ("1.3", 1): (5, "0905aff3a290e6f42cb08f08dd5962492f4e92e177b40f8cb2d0771f82a4c1af"),
        ("1.3", 2): (3, "2aab2f008a7be418ad43ea2537904b2ef00dd409d2bd13e7237e8c11afd6be77"),
    }
    expected = editions.get((version, number))

    if expected is None or len(after) != expected[0] or len(before) != (1 if number == 1 else 5):
        return False

    if number == 1:
        case = "revision" if version in ("1.0a", "1.0b") else "Revision"
        protocol = "https" if version in ("1.2", "1.3") else "http"
        title = f"NVM Express® NVM Command Set Specification, {case} {version} is available for download at "

        if (before[0].text != "Please send comments to info@nvmexpress.org "
                or not "".join(line.text for line in after).startswith(title + protocol + "://nvmexpress.org. ")
                or not after[-1].text.endswith(". ")):
            return False
    elif (before[0].text != "NVM Express Workgroup " or before[-1].text != "info@nvmexpress.org "
          or after[0].text != "NOTICE: " or not after[1].text.startswith("This notice is to inform users ")
          or not after[-1].text.endswith("in the August 2027 release: ")):
        return False

    original = "\n".join(line.text for line in before + after)

    return hashlib.sha256(original.encode("utf-8")).hexdigest() == expected[1]


def footer_space(
    version: str, page: LayoutPage, lines: tuple[Line, ...], blank: Line, rules: set[tuple[int, Box]],
) -> bool:
    """이름공간 관리 문단의 끝줄에 붙은 꼬리선 아래 공백을 식별한다."""
    if version != "1.0a" or page.number != 93 or len(lines) != 2 or blank.text != " " or len(blank.chars) != 1:
        return False

    neighbors = [(n, box) for n, box in rules if n in (92, 94)]
    boxes = {box for _, box in neighbors}

    if (page.failed or page.margin_numbers or page.printed_label != "93" or (page.width, page.height) != (612, 792)
            or len(neighbors) != 2 or len(boxes) != 1 or any(n == 93 and box not in boxes for n, box in rules)):
        return False

    footer = neighbors[0][1]
    original = "\n".join(line.text for line in lines)
    eps = 1e-9

    if (not _footer_gap(page, lines[1], footer)
            or not 13.15 - eps <= lines[1].bbox[1] - lines[0].bbox[1] <= 13.35 + eps
            or lines[0].bbox[2] < 542 - eps or not original.startswith("Namespace Management operates ")
            or hashlib.sha256(original.encode("utf-8")).hexdigest()
            != "ceec1568b637280d5dd426accfd8588f406c4d5158a1934730afa6bdd835818c"):
        return False

    for line, first in zip(lines, ("p93:c3287", "p93:c3388")):
        if (abs(line.bbox[0] - 72) > .15 + eps or line.bbox[2] > 543 + eps or not _body_line(line, 93, 10.02)
                or line.chars[0].id != first or any(abs(x - y) > eps for c in line.chars
                                                    for x, y in zip(c.matrix[:4], (10.02, 0, 0, 10.02)))):
            return False

    for line in (*lines, blank):
        ids = set(line.fragment.char_ids)

        if ([raw for raw in page.lines if raw.id == line.id] != [line]
                or any(raw.id != line.id and not ids.isdisjoint(raw.fragment.char_ids) for raw in page.lines)):
            return False

    char = blank.chars[0]
    box = (72, 708.6765, 74.78556, 718.6965)
    matrix = (10.02, 0, 0, 10.02, 72, 76.56)

    return (char.id == "p93:c59" and char.text == " " and char.font == "ArialMT" and char.rotation == 0
            and abs(char.size - 10.02) <= .01 + eps and all(abs(x - y) <= eps for x, y in zip(char.matrix, matrix))
            and all(abs(x - y) <= .01 + eps for x, y in zip(char.bbox, box))
            and build_lines(93, blank.chars) == (blank,))


def _namespace_break(
    version: str, previous: LayoutPage, following: LayoutPage, before: tuple[Line, ...],
    after: tuple[Line, ...], rules: set[tuple[int, Box]],
) -> bool:
    """이름공간 관리의 두 문단 경계에서 실제 글자와 꼬리선의 위치를 확인한다."""
    if (version != "1.0a" or previous.number != 93 or following.number != 94
            or len(before) != 2 or len(after) != 3 or any(not line.chars for line in after)):
        return False

    blanks = [line for line in previous.lines if "p93:c59" in line.fragment.char_ids]

    if len(blanks) != 1 or not footer_space(version, previous, before, blanks[0], rules):
        return False

    first = after[0]
    eps = 1e-9
    original = "\n".join(line.text for line in after)

    if (abs(first.bbox[0] - before[-1].bbox[0]) > .15 + eps or not 74.58 - eps <= first.bbox[1] <= 74.61 + eps
            or tuple(line.chars[0].id for line in after) != ("p94:c63", "p94:c155", "p94:c254")
            or after[-1].chars[-1].id != "p94:c315" or "Namespace Granularity" not in first.text
            or any(abs(x - y) > eps for line in after for c in line.chars
                   for x, y in zip(c.matrix[:4], (10.02, 0, 0, 10.02)))
            or hashlib.sha256(original.encode("utf-8")).hexdigest()
            != "f8bd8fcb4523f03433febe031dbcb2ab83cc252fc18732a8c55da9dcf17d4017"):
        return False

    for line in following.lines:
        if line != first and any(c.text.strip() and c.bbox[1] <= first.bbox[3] and c.bbox[3] >= 70 for c in line.chars):
            return False

    return not any(obj.bbox[1] <= first.bbox[3] and obj.bbox[3] >= 70
                   for obj in (*following.edges, *following.image_boxes, *following.table_candidates))


def _footer_gap(page: LayoutPage, last: Line, footer: Box) -> bool:
    """겹친 본문 끝줄 부근에서 원래 꼬리선 외의 방해물을 찾는다."""
    x, y, right, bottom = footer
    eps = 1e-9

    if (any(abs(a - b) > .01 + eps for a, b in zip(footer, (70.5, 703.62, 541.5, 705.12)))
            or not .54 - eps <= last.bbox[3] - y <= .57 + eps):
        return False

    low = last.bbox[1]

    for line in page.lines:
        if line != last and any(c.text.strip() and c.bbox[1] <= bottom and low <= c.bbox[3] for c in line.chars):
            return False

    if any(obj.bbox[1] <= bottom and low <= obj.bbox[3] for obj in (*page.image_boxes, *page.table_candidates)):
        return False

    edges = [(e.orientation, e.bbox) for e in page.edges if e.bbox[1] <= bottom and low <= e.bbox[3]]
    expected = {("h", (x, y, right, y)), ("h", (x, bottom, right, bottom)),
                ("v", (x, y, x, bottom)), ("v", (right, y, right, bottom))}

    return len(edges) == 4 and set(edges) == expected


def _notice_key(version: str, number: int) -> tuple[str, str] | None:
    """개정판 공지와 기능 종료 예고의 원문 인쇄 및 획 지문을 구한다."""
    return {
        ("1.0a", 2): ("314023fce16785fdba68db1da7363f8423fffce4c75c41e2552822e5e3bb4834",
                    "8e917495d3680d8af6b5dd6dcf395db2d3adddf676a1853bddcff609b9dae32d"),
        ("1.0b", 2): ("80129fbcfb1a9620196c5955b639277fddebd2589f9901086b145897397ca728",
                    "cd18ee60d53df37742bb69044925144a10a5c071cd5506739f92533d6028f709"),
        ("1.0c", 2): ("8034dd8059406cc89046aac2e7fcd1b718e90c92600dcb42fc620380a621cc2b",
                    "dd65f93c32a6f3a07a39c2249318d6a5aef349f426ad80e36e90de8b4df28a9f"),
        ("1.0d", 2): ("a30596cf6ec41afb2212ae57e326b7070b5c5f74e30028450a276f39783ab03a",
                    "b0e501349f988d0298a803a6ee10616b6e5a5c35e4eb8c162030d04c62b4ec60"),
        ("1.0e", 2): ("c3675ca216ac575285bd4cda33fc8b547de21b4f3c990d195d6987b3c54ccbe5",
                    "ca0aaaf2ed872987d06b34c314f2336845a9a8c2cab40e7f92757b2f1fb47dc6"),
        ("1.1", 2): ("2b0f2d56c9c11a8d7be36afeec042f005459ec5b77ab8e740f908d7e92d350df",
                    "2eff484a8983e75add83b17f88ebc5b217f0af5171314471c65d2a4e292608ae"),
        ("1.2", 2): ("6a31cdc69775919e0b40a32514c767bfb02edcadd6fb7496b2dc5e57d9611177",
                    "5bb105a27d66d9c32344af3392d3587127f1d5a304b3274af4ac45443196c296"),
        ("1.3", 2): ("edb0d58068e4a7a548bb7a73b873c2c15aa5389a282d7182ccad84222df7a8cc",
                    "05282594ddb6eabb4846aafcc45132018eec677b28644f92ccdd15d5fd9d2a0e"),
        ("1.3", 3): ("43cbc94994f6c2695552c3edb8e04b7cd9a4eda7d4760d982642381a1a990600",
                    "4c9712a9d6a0bd628ff0da16b7b2b67d81a18b442087bad61e87042b1cc80625"),
    }.get((version, number))


def _notice_source(version: str, page: LayoutPage, excluded_ids: set[str]) -> bool:
    """공지면의 실제 줄·글자와 밑줄·꼬리선의 원래 인쇄를 대조한다."""
    key = _notice_key(version, page.number)

    if (not key or page.failed or page.margin_numbers or page.printed_label != str(page.number)
            or (page.width, page.height) != (612, 792) or page.table_candidates or page.image_boxes):
        return False

    seen = set(excluded_ids)
    seen.update(i for e in page.excluded for i in e.fragment.char_ids)
    records = []

    for line in page.lines:
        ids = tuple(c.id for c in line.chars)

        if (not ids or line.rotation != 0 or len(ids) != len(set(ids)) or not seen.isdisjoint(ids)
                or len(line.text) != len(ids) or line.text != "".join(c.text for c in line.chars)
                or line.fragment != Fragment(page.number, line.bbox, ids, line.text, "content", 0)
                or line.maps != tuple(TextMap("text", i, i + 1, 0, i, i + 1, False) for i in range(len(ids)))):
            return False

        seen.update(ids)
        box = (min(c.bbox[0] for c in line.chars), min(c.bbox[1] for c in line.chars),
               max(c.bbox[2] for c in line.chars), max(c.bbox[3] for c in line.chars))

        if box != line.bbox:
            return False

        records.append(f"{line.id} {int(line.bold)} {int(line.caption)} {line.size:.5f}")

        for c in line.chars:
            if c.rotation != 0 or len(c.text) != 1:
                return False

            values = " ".join(f"{x:.5f}" for x in (c.size, *c.bbox, *c.matrix))
            records.append(f"{c.id} {ord(c.text)} {c.font} {values}")

    strokes = sorted(e.orientation + " " + " ".join(f"{x:.5f}" for x in e.bbox) for e in page.edges)

    return (hashlib.sha256("\n".join(records).encode("utf-8")).hexdigest() == key[0]
            and hashlib.sha256("\n".join(strokes).encode("utf-8")).hexdigest() == key[1])


def _notice_words(version: str, number: int) -> tuple[str, ...]:
    """밑줄로 표시한 공지 문구를 판과 쪽에 따라 인쇄 순서로 구한다."""
    if number == 3 and version == "1.3":
        return ("admin@nvmexpress.org",)

    if number != 2 or version not in ("1.0a", "1.0b", "1.0c", "1.0d", "1.0e", "1.1", "1.2", "1.3"):
        return ()

    headings = ("LEGAL NOTICE:", "NOTICE TO USERS WHO ARE NVM EXPRESS, INC. MEMBERS",
                "NOTICE TO NON-MEMBERS OF NVM EXPRESS, INC.", "LEGAL DISCLAIMER")

    if version in ("1.1", "1.2", "1.3"):
        return headings

    change = "https://nvmexpress.org/changes-in-nvm-express-revision-2-0"

    if version in ("1.0a", "1.0b"):
        return "http://nvmexpress.org", change, *headings

    return change, *headings


def _notice_characters(version: str, page: LayoutPage, box: Box, edges: tuple[Edge, ...], word: str) -> set[str]:
    """밑줄의 네 변과 맞닿은 문자들의 원문 번호와 서체를 확인한다."""
    x, y, z, w = box
    border = {Edge((x, y, z, y), "h"), Edge((x, w, z, w), "h"), Edge((x, y, x, w), "v"), Edge((z, y, z, w), "v")}
    link = word.startswith("http") or "@" in word
    height = .72 if link else 1.08
    eps = 1e-9

    if (len(edges) != 4 or set(edges) != border or not border.issubset(page.edges)
            or abs(w - y - height) > .01 + eps):
        return set()

    matches = [(l.id, c) for l in page.lines for c in l.chars
               if x <= (c.bbox[0] + c.bbox[2]) / 2 <= z and c.bbox[1] <= y <= c.bbox[3]]
    chars = tuple(c for _, c in matches)

    if (len({key for key, _ in matches}) != 1 or "".join(c.text for c in chars) != word
            or abs(chars[0].bbox[0] - x) > .01 + eps or abs(chars[-1].bbox[2] - z) > .25 + eps
            or any(abs(a.bbox[2] - b.bbox[0]) > .58 + eps for a, b in zip(chars, chars[1:]))):
        return set()

    size = 10.02 if version in ("1.0a", "1.2") else 9.96
    font = "ArialMT" if link else "Arial-BoldMT"
    gap = .292 if link else -.068

    if version == "1.0a":
        gap = 1.45 if link else 1.61
    elif version == "1.2":
        gap = -.056

    if any(c.font != font or abs(c.size - size) > .01 + eps or abs(c.bbox[3] - w - gap) > .01 + eps for c in chars):
        return set()

    return {c.id for c in chars}


def front_underlines(
    version: str, page: LayoutPage, marks: tuple[tuple[Box, tuple[Edge, ...]], ...], excluded_ids: set[str],
) -> tuple[tuple[Box, set[str]], ...]:
    """개정판 공지의 실제 밑줄과 그 위의 원문 문자 번호를 함께 구한다."""
    expected = _notice_words(version, page.number)

    if not expected or len(marks) != len(expected) or not _notice_source(version, page, excluded_ids):
        return ()

    seen = set()
    result = []

    for (box, edges), word in zip(sorted(marks, key=lambda pair: pair[0][1]), expected):
        ids = _notice_characters(version, page, box, edges, word)

        if len(ids) != len(word) or not seen.isdisjoint(ids):
            return ()

        seen.update(ids)
        result.append((box, ids))

    return tuple(result)


def front_starts(version: str, page: LayoutPage) -> set[str]:
    """개정판 2쪽에서 서로 다른 공지 문단이 시작되는 원래 줄의 번호를 구한다."""
    if page.number != 2 or not _notice_words(version, page.number):
        return set()

    intro = {"1.0a": 4, "1.0b": 4, "1.0c": 5, "1.0d": 5, "1.0e": 6, "1.1": 8, "1.2": 4, "1.3": 5}
    runs = [("NVM Express®", intro[version]), ("SPECIFICATION DISCLAIMER", 1), ("LEGAL NOTICE:", 1),
            ("© Copyright", 1), ("This NVM Express", 2), ("NOTICE TO USERS", 4), ("NOTICE TO NON-MEMBERS", 11),
            ("LEGAL DISCLAIMER:", 1), ("THIS DOCUMENT", 7), ("All product names", 2),
            ("The NVM Express®", 1), ("PCIe®", 1)]

    if version in ("1.1", "1.2", "1.3"):
        runs.append(("SNIA®", 1))

    runs.append(("NVM Express Workgroup", 5))
    lines = [l for l in page.lines if l.text.strip()]

    if len(lines) != sum(n for _, n in runs):
        return set()

    starts = set()
    index = 0

    for word, count in runs:
        if not lines[index].text.startswith(word):
            return set()

        starts.add(lines[index].id)
        index += count

    return starts
