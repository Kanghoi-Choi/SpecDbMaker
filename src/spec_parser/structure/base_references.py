"""NVMe Base에서 표제처럼 줄 첫머리에 놓인 Figure 인용의 실제 문장과 소속을 대조한다."""

from __future__ import annotations

import re

from spec_parser.types import Char, LayoutPage, Line


def _source_lines(lines: tuple[Line, ...], page: int) -> bool:
    """이어진 원문 줄과 그 안의 문자 및 근거 ID가 같은 순서인지 확인한다."""

    if not lines or not lines[0].chars:
        return False

    first = re.fullmatch(rf"p{page}:c([0-9]+)", lines[0].chars[0].id)

    if not first:
        return False

    index = int(first[1])

    for line in lines:
        source = line.fragment

        if (line.rotation != 0 or source.rotation != 0 or source.role != "content" or source.page != page
                or not line.chars or source.char_ids != tuple(c.id for c in line.chars)
                or not line.text == source.raw_text == "".join(c.text for c in line.chars)
                or any(c.id != f"p{page}:c{i}" or c.rotation != 0 or len(c.text) != 1
                       for i, c in enumerate(line.chars, index))):
            return False

        index += len(line.chars)

    return True


def _reference_words(before: str, after: str) -> bool:
    """열린 괄호가 남은 앞 문구와 인용 번호 뒤에 계속된 구문을 비교한다."""

    if before == "2. Issue the Identify command specifying each of the following data structures (refer to ":
        # 닫는 괄호가 생략된 원문도 콜론과 이어지는 설명을 그대로 보존한다.
        return after in ("): the I/O Command Set specific Identify Namespace data structure, the I/O ",
                         ": the I/O Command Set specific Identify Namespace data structure, the I/O ")

    if before.startswith("• "):
        return (before.endswith("shall be initialized to ‘0’ by the host prior to setting CC.EN (refer to ")
                and before.startswith("• the Admin Completion Queue ") and after == ") to ‘1’; and "
                or before.startswith("• if the Verification Support (VERS) bit is set to ‘1’ ")
                and before.endswith("in the Identify Controller data structure (refer to ") and after == "), support: "
                or before == "• abort any command (submitted or in progress) "
                             "not allowed during a sanitize operation (refer to "
                and after == ") with a status code of Sanitize In Progress, unless otherwise specified; ")

    return (before.startswith("(MP) field in the Power State 0 Descriptor (PSD0) ")
            and before.endswith("in the Identify Controller data structure (refer to ")
            and after == ")), then the controller shall perform the following steps in order: ")


def body_reference(previous: Line, line: Line, width: float) -> bool:
    """같은 항목의 다음 줄 또는 같은 문장의 끝에 인쇄한 참조와 독립 표제를 구분한다."""

    match = re.match(r"Figure [1-9][0-9]{0,3}", line.text)

    if (not match or not line.caption or previous.caption or previous.bold or line.bold
            or not _reference_words(previous.text, line.text[match.end():])
            or not _source_lines((previous, line), line.fragment.page)):
        return False

    left, _, right, bottom = previous.bbox
    start, top = line.bbox[:2]
    size = line.size

    if (abs(previous.size - size) > .01 or not 9.9 < size < 10.1 or not .86 * width < right < .91 * width
            or not .12 * size < top - bottom < .18 * size or line.chars[0].font != previous.chars[-1].font):
        return False

    if previous.text.startswith("(MP) "):
        return abs(start - left) < .05

    prefix = 2 if previous.text.startswith("• ") else 3

    return (abs(start - left - 18) < .05 and len(previous.chars) > prefix
            and abs(start - previous.chars[prefix].bbox[0]) < .05)


def metadata_lines(left: LayoutPage, right: LayoutPage, excluded: set[str]) -> tuple[str, ...]:
    """Host Metadata에서 첫 인용과 뒤의 같은 번호 표제를 앞뒤 두 쪽으로 확인한다."""

    if (left.failed or right.failed or left.number + 1 != right.number
            or left.width != right.width or left.height != right.height or not right.table_candidates):
        return ()

    before = sorted((l for l in left.lines if excluded.isdisjoint(l.fragment.char_ids)), key=lambda l: l.bbox[1])
    after = sorted((l for l in right.lines if excluded.isdisjoint(l.fragment.char_ids)), key=lambda l: l.bbox[1])

    if len(before) < 2 or len(after) < 3:
        return ()

    first, last = before[-2:]
    link, tail, title = after[:3]
    number = re.match(r"Figure [1-9][0-9]{0,3}", link.text)

    if (not number or not link.caption or not title.caption or not title.bold
            or any(l.bold for l in (first, last, link, tail)) or any(l.caption for l in (first, last, tail))
            or not _source_lines((first, last), left.number) or not _source_lines((link, tail, title), right.number)
            or first.text != "If the host receives a Host Metadata data structure "
                             "via the Get Features command, then all of the Metadata "
            or last.text != "Element Descriptors present for the specified feature "
                            "are added to a Host Metadata data structure (refer to "
            or link.text[number.end():] != ") and returned in the data buffer for that command. "
                                         "The data buffer size is equal to the size of "
            or tail.text != "the Host Metadata data structure that is 4 KiB in size. "
            or title.text != number[0] + ": Host Metadata Data Structure "):
        return ()

    table = right.table_candidates[0]

    if (not (last.bbox[3] > .85 * left.height and link.bbox[1] < .12 * right.height)
            or len(table.cells) != 16 or not 7 < table.bbox[1] - title.bbox[3] < 9
            or not table.bbox[0] < title.bbox[0] < title.bbox[2] < table.bbox[2]
            or any(abs(l.bbox[0] - link.bbox[0]) > .05 or abs(l.size - link.size) > .01 for l in (first, last, tail))
            or not 1.2 < tail.bbox[1] - link.bbox[3] < 1.8 or not 12 < title.bbox[1] - tail.bbox[3] < 15):
        return ()

    return last.id, link.id


def event_tail(left: tuple[Line, ...], right: tuple[Line, ...], after: Line) -> bool:
    """초기화 목록의 마지막 알림 요청과 목록을 닫은 뒤의 문단을 구분한다."""

    if len(left) != 2 or len(right) != 3 or right[0].fragment.page != left[0].fragment.page + 1:
        return False

    head, last = left
    tail = right + (after,)

    if (not _source_lines(left, head.fragment.page) or not _source_lines(tail, right[0].fragment.page)
            or min(abs(head.size - size) for size in (9.96, 10.02)) > .01
            or any(l.caption or l.bold or abs(l.size - head.size) > .01 for l in left + tail)
            or head.text != "12. To enable asynchronous notification of optional events, the host should issue a Set Features "
            or last.text != "command specifying the events to enable. To enable asynchronous notification of events, the host "
            or right[0].text != "should submit an appropriate number of Asynchronous Event Request commands. This step may "
            or right[1].text != "be done at any point after the controller signals that the controller is ready "
                                "(i.e., CSTS.RDY is set "
            or right[-1].text != "to ‘1’). "
            or not after.text.startswith("After performing these steps, the controller shall be ready to process ")):
        return False

    return (abs(head.bbox[0] + 18 - last.bbox[0]) < .05 and abs(after.bbox[0] + 36 - right[0].bbox[0]) < .05
            and abs(right[0].bbox[0] - last.bbox[0]) < .25
            and all(abs(l.bbox[0] - right[0].bbox[0]) < .05 for l in right)
            and all(1.3 < b.bbox[1] - a.bbox[3] < 1.7 for a, b in ((head, last), *zip(right, right[1:])))
            and 7.4 < after.bbox[1] - right[-1].bbox[3] < 7.7)


def marked_item(lines: tuple[Line, ...], marker: str, width: float) -> tuple[Char, ...]:
    """여백선이 붙은 항목 한 개의 문장·들여쓰기와 두 번 인쇄한 인용 범위를 확인한다."""

    if (not 2 <= len(lines) <= 4 or not _source_lines(lines, lines[0].fragment.page)
            or any(l.bold or l.caption or abs(l.size - 9.96) > .01 for l in lines)
            or any(abs(l.bbox[0] - lines[0].bbox[0] - 18) > .05 for l in lines[1:])
            or any(not 1.3 < b.bbox[1] - a.bbox[3] < 1.7 or not .86 * width < a.bbox[2] < .91 * width
                   for a, b in zip(lines, lines[1:]))):
        return ()

    raw = "".join(l.text for l in lines)
    match = re.search(r"(Figure [1-9][0-9]{2})\1", raw)

    if not match:
        return ()

    before, after = raw[:match.start()], raw[match.end():]

    if match.start() < len(lines[0].text):
        valid = marker == "•" and _buffer_reply(lines, match[1])
    elif marker == "2.":
        valid = (before == "2. Issue the Identify command specifying each of the following data structures (refer to "
                 and after.removeprefix(")") == ": the I/O Command Set specific Identify Namespace data structure, "
                 "the I/O Command Set specific Identify Controller data structure, "
                 "and the I/O Command Set independent Identify Namespace data structure; ")
    elif marker == "ii.":
        valid = (before == "ii. Issue the Set Features command with the I/O Command Set Profile Feature Identifier "
                 "(FID 19h) specifying the index of the I/O Command Set Combination (refer to "
                 and after.removeprefix(")") == " to be enabled; ")
    elif marker == "•":
        valid = (before == "• if the Verification Support (VERS) bit is set to ‘1’ or the Namespace Verification "
                 "Support (NVERS) bit is set to ‘1’ in the Identify Controller data structure (refer to "
                 and after == "), support: ")
    elif marker == "b.":
        valid = (before == "b. the entire set of entries in the Autonomous Power State Transition (APST) "
                 "data structure (refer to " and after == "); ")
    else:
        valid = (marker == "b)" and before == "b) the Sanitize Progress (SPROG) field in the Sanitize Status log page "
                 "for the sanitization target shall be set as described in " and after == "; ")

    if not valid:
        return ()

    return tuple(c for l in lines for c in l.chars)[match.start():match.end()]


def _buffer_reply(lines: tuple[Line, ...], reference: str) -> bool:
    """호스트 메모리 버퍼 응답 두 항목에서 첫 줄에 시작한 두 벌 인용과 나머지 줄을 확인한다."""

    if (len(lines) != 2 or not lines[0].chars or lines[0].chars[0].font != "SymbolMT"
            or not re.fullmatch(r"Figure [1-9][0-9]{2}", reference)):
        return False

    first, last = lines[0].text, lines[1].text

    if last == "entry; and ":
        return first == (f"• the attributes specified in {reference}{reference} are returned in Dword 0 "
                         "of the completion queue ")

    return (first == ("• the Host Memory Buffer Attributes data structure, whose structure is defined in "
                      f"{reference}Figure ")
            and last == f"{reference.removeprefix('Figure ')}, is returned in the data buffer for that command. ")
