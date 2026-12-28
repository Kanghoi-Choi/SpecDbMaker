"""NVMe Base에서 표 후보로 갈라진 도해의 범위를 원문으로 확인한다."""

from __future__ import annotations

import re

from spec_parser.structure.spdm_figures import Diagram
from spec_parser.types import Box, Char, Edge, Element, ImageBox, Layout, LayoutPage, Line, Section, TableCandidate


def _scale_boxes(tables: tuple[TableCandidate, ...]) -> bool:
    """바이트와 워드, 더블워드의 비트 눈금과 같은 너비로 겹쳐 그린 분할 칸을 대조한다."""

    if tuple(len(t.cells) for t in tables) != (8, 16, 2, 32, 2, 4):
        return False

    right = tables[0].bbox[2]
    bottom = None

    for index, table in enumerate(tables):
        x, y, z, w = table.bbox

        if (abs(z - right) > .1 or not 45 < w - y < 47
                or abs(z - x - (108, 216, 216, 428.4, 428.4, 428.4)[index]) > .2):
            return False

        if bottom is not None and abs(y - bottom - (40 if index in (1, 3) else 15.7)) > .3:
            return False

        previous = x

        for cell in table.cells:
            if cell is None or cell[:2] != (previous, y) or cell[3] != w or cell[2] <= previous:
                return False

            if index in (0, 1, 3) and not 11 < cell[2] - previous < 14:
                return False

            previous = cell[2]

        if previous != z:
            return False

        bottom = w

    return True


def _scale_labels(chars: tuple[Char, ...], tables: tuple[TableCandidate, ...]) -> bool:
    """비트 번호와 각 눈금 오른쪽 단위, 아래쪽 워드·바이트 이름을 제자리에서 확인한다."""

    if not _scale_boxes(tables):
        return False

    labels = ("byte", "word", "byte", "dword", "word", "byte")
    remaining = list(chars)
    expected_text = ("76543210byte" + "".join(f"{v:02}" for v in reversed(range(16))) + "wordbyte1byte0"
                     + "".join(f"{v:02}" for v in reversed(range(32))) + "dwordword1word0byte3byte2byte1byte0")

    if "".join(c.text for c in remaining) != expected_text:
        return False

    for i, table in enumerate(tables):
        x, y, z, w = table.bbox
        count = len(table.cells)
        expected = labels[i]

        if i in (0, 1, 3):
            row = [c for c in remaining if y <= (c.bbox[1] + c.bbox[3]) / 2 < w]

            if "".join(c.text for c in row) != expected or any(c.bbox[0] < z for c in row):
                return False

        for j, (a, _, b, _) in enumerate(table.cells):
            top, end = (y - 19, y) if i in (0, 1, 3) else (y, w)
            segment = [c for c in remaining if a < (c.bbox[0] + c.bbox[2]) / 2 < b
                       and top < (c.bbox[1] + c.bbox[3]) / 2 < end]
            number = count - j - 1
            value = str(number) if i == 0 else f"{number:02}" if i in (1, 3) else f"{expected}{number}"

            if "".join(c.text for c in segment) != value:
                return False

        remaining = [c for c in remaining if (c.bbox[1] + c.bbox[3]) / 2 > w]

    return not remaining


def _drawing_keys(name: str) -> tuple[tuple[int, float, float, tuple[int, ...]], ...]:
    """오인식된 인쇄 양식의 전체 획 수와 너비·높이, 내부 후보 조각을 대조할 기준을 구한다."""

    styles = {
        "Queue Pair Example, 1:1 Mapping": ((180, 466, 176, (3,) * 9),),
        "Queue Pair Example, n:1 Mapping": ((176, 467, 171, (2,)),),
        "NSID Types": ((100, 451, 219, (2,)),),
        "Multiple Namespace groups": ((312, 301, 210, (5,)), (312, 304, 208, ())),
        "Two-Namespace NVM Subsystem": ((70, 274, 289, (2,)),),
        "Complex NVM Subsystem": ((162, 428, 321, (2,)),),
        "SGL Example Using Memory Transactions": ((62, 276, 207, (4,)), (62, 276, 207, ())),
        "SGL Example Using In Capsule Data Transfer": (
            (93, 449, 180, (3,)), (93, 449, 180, ()), (101, 468, 195, (3,)), (101, 468, 195, ())),
        "Simple NVM Subsystem": ((227, 350, 241, (6,)), (227, 350, 241, ()), (235, 353, 245, ())),
        "Horizontally-Organized Dual NAND NVM Subsystem": ((213, 351, 242, (22,)),),
        "Directive Streams – Stream Alignment and Granularity": ((60, 294, 95, (5, 3)), (60, 294, 95, ())),
        "Byte, Word, and Dword Relationships": ((3432, 429, 405, (8, 16, 2, 32, 2, 4)),),
    }

    return styles.get(name, ())


def _queue_names(shared: bool) -> str:
    """호스트·컨트롤러와 관리 큐, 코어별 제출·완료 큐를 원문 순서로 준비한다."""

    admin = "ControllerMgmtAdminSubmissionQueueAdminCompletionQueue"
    first = "HostController"
    pairs = ("XM", "WN")

    if shared:
        names = "".join(f"I/OSubmissionQueue{x}I/OCompletionQueue{y}" for x, y in zip(*pairs))

        return first + "CoreBCoreA" + names + "I/OSubmissionQueueYI/OSubmissionQueueZ" + admin

    names = "".join(f"I/OSubmissionQueue{x}I/OCompletionQueue{x}" for x in "12N")

    return first + "ControllerMgmtCore0Core1CoreN-1AdminSubmissionQueueAdminCompletionQueue" + names


def _panel_names(name: str) -> str:
    """표제별 도형 안팎 표식을 인쇄 순서로 확인할 문자열을 구성한다."""

    if name.startswith("Queue Pair Example, "):
        return _queue_names("n:1" in name)

    labels = {
        "NSID Types": ("Inv.ValidInvalid01NNNN+1NSIDAllocatedUnallocatedActiveInactiveNVMSubsystemController"
                       "FFFFFFFFhBBroadcastValue"),
        "Multiple Namespace groups": (
            "NSID1NSID2NVMeController1NSANSBNVMeController2PortxPortyNVMeSubsystemPortzNVMeController3"
            "NSID2NSDNSID4NSID4NSID4NSCNSID3NSID2NSID3MediaAccessBoundaryANAGroupANAGroupANAGroup"),
        "Two-Namespace NVM Subsystem": "NVMSubsystem(SSD)Domain0EnduranceGroup1PortNVMSet1ControllerNamespace1Namespace2",
        "Complex NVM Subsystem": (
            "NVMSubsystemDomain2EnduranceGroup3NVMSet3EnduranceGroup2NVMSet2Domain1EnduranceGroup1NVMSet1"
            "PortControllerNamespace1PortControllerNamespace2PortControllerNamespace3...Namespace4"),
        "SGL Example Using Memory Transactions": (
            "HostDRAMDataBlockASGLDescriptorAddress=DataBlockAKeyedDataBlockdescriptorspecifiestotransfer8KiB"
            "throughmemoryLength=8KiBSGLIdentifier=40hKey=TagA"),
        "SGL Example Using In Capsule Data Transfer": (
            "DataBlockADestinationSGLSegment0Offset=20hSGLDataBlockdescriptorspecifiestotransfer8KiBwithinthecapsule"
            "atoffset20h.Length=8KiBSGLIdentifier=01hSubmissionQueueEntryByte0Data6364(N-1)96Undefined"),
        "Simple NVM Subsystem": "EnduranceGroup1NVMSubsystem(SSD)PortNVMSet1ControllerKey:MUChannelNVMSetEnduranceGroupSet1EG1",
        "Horizontally-Organized Dual NAND NVM Subsystem": (
            "EnduranceGroup2(QLC)EnduranceGroup1(SLC)NVMSet2NVMSet1NVMSubsystem(SSD)PortController"),
        "Directive Streams – Stream Alignment and Granularity": (
            "SGS(first)SGS(last)...CompleteStreamStreamGranularity(SGS)SWS(first)SWS(last)..."),
    }

    return labels.get(name, "")


def _panel_positions(name: str, frame: Box, chars: tuple[Char, ...]) -> bool:
    """선 바깥 범례와 각 블록의 표식이 도형에 대응하는 방향과 위치에 있는지 확인한다."""

    text = "".join(c.text for c in chars)

    if not text or text != _panel_names(name):
        return False

    marks = {
        "Queue Pair Example, 1:1 Mapping": (("Host", 5, 1), ("Controller", 5, 9), ("CoreN-1", 9, 2)),
        "Queue Pair Example, n:1 Mapping": (("Host", 5, 1), ("Controller", 5, 9), ("CoreA", 3, 2), ("CoreB", 7, 2)),
        "NSID Types": (("NSID", 5, -2), ("BroadcastValue", 10, 2), ("Allocated", 3, 5), ("Controller", 9, 8)),
        "Multiple Namespace groups": (("Portx", 2, 0), ("Portz", 9, 0), ("NVMeController2", 5, 3), ("NSD", 2, 8)),
        "Two-Namespace NVM Subsystem": (("Port", 5, 1), ("Namespace1", 3, 5), ("Namespace2", 7, 5), ("Domain0", 5, 9)),
        "Complex NVM Subsystem": (("Namespace1", 2, 5), ("Namespace4", 9, 6), ("Domain2", 7, 9)),
        "SGL Example Using Memory Transactions": (("HostDRAM", 5, 1), ("Keyed", -4, 6), ("SGLIdentifier", 5, 9)),
        "SGL Example Using In Capsule Data Transfer": (("Byte0", 1, 0), ("(N-1)", 10, 0), ("Offset", 2, 7),
                                                      ("DataBlockA", 7, 3), ("capsule", 6, 8)),
        "Simple NVM Subsystem": (("Port", 3, 1), ("Controller", 3, 2), ("Key:", 7, 1), ("EG1", 9, 8)),
        "Horizontally-Organized Dual NAND NVM Subsystem": (("Port", 5, 1), ("NVMSet1", 5, 4), ("NVMSet2", 5, 7)),
        "Directive Streams – Stream Alignment and Granularity": (("SWS(first)", 3, 1), ("SGS(last)", 8, 5),
                                                               ("CompleteStream", 5, 9)),
    }
    x, y, z, w = frame

    for label, col, row in marks[name]:
        start = text.index(label)
        segment = chars[start:start + len(label)]
        u = sum((c.bbox[0] + c.bbox[2]) / 2 for c in segment) / len(label)
        v = sum((c.bbox[1] + c.bbox[3]) / 2 for c in segment) / len(label)

        if max(abs(10 * (u - x) / (z - x) - col), abs(10 * (v - y) / (w - y) - row)) > 1.5:
            return False

    return True


def _print_frame(
    page: LayoutPage, title: Line, name: str,
) -> tuple[Box, tuple[Edge, ...], tuple[TableCandidate, ...]] | None:
    """표제와 다음 본문 사이에 독립된 선 묶음과 예상한 격자 조각이 있는지 확인한다."""

    start = title.bbox[3]
    styles = _drawing_keys(name)

    if not styles:
        return None

    below = sorted((e for e in page.edges if e.bbox[1] > start), key=lambda e: e.bbox[1])

    if not below or not 4 < below[0].bbox[1] - start < 62:
        return None

    for size, width, height, counts in styles:
        if len(below) < size:
            continue

        end = max(e.bbox[3] for e in below[:size])
        edges = tuple(e for e in page.edges if e.bbox[3] >= start and e.bbox[1] <= end + 1)
        boxes = [e.bbox for e in edges]
        left = min(a for a, _, _, _ in boxes)
        right = max(c for _, _, c, _ in boxes)
        top = min(b for _, b, _, _ in boxes)

        if (len(edges) != size or top <= start or abs(right - left - width) > 4 or abs(end - top - height) > 4
                or any(q.bbox[1] < end + 1 and q.bbox[3] > title.bbox[1] for q in page.image_boxes)):
            continue

        tables = tuple(sorted((q for q in page.table_candidates if q.bbox[1] < end + 1 and q.bbox[3] > title.bbox[1]),
                              key=lambda q: (q.bbox[1], q.bbox[0])))

        if (tuple(len(q.cells) for q in tables) == counts
                and all(left - 1 <= a < c <= right + 1 and top - 1 <= b < d <= end + 1
                        for q in tables for a, b, c, d in (q.bbox,))):
            return (left, top, right, end), edges, tables

    return None


def _print_lines(
    page: LayoutPage, title: Line, end: float, excluded: set[str],
) -> tuple[tuple[Line, ...], tuple[Char, ...]]:
    """도해 안의 비공백 줄과 글자를 원문 ID 순으로 대조한다."""

    initial = re.fullmatch(rf"p{page.number}:c([0-9]+)", title.chars[0].id) if title.chars else None

    if (not initial or title.fragment.page != page.number or title.fragment.rotation != 0
            or title.fragment.role != "content" or title.fragment.bbox != title.bbox
            or any(c.id != f"p{page.number}:c{i}" or c.rotation != 0 or len(c.text) != 1
                   for i, c in enumerate(title.chars, int(initial[1])))):
        return (), ()

    scale = title.text.endswith(": Byte, Word, and Dword Relationships ")
    rows = [l for l in page.lines if l is not title and (l.text.strip() or scale)
            and title.bbox[1] < (l.bbox[1] + l.bbox[3]) / 2 < end + 1]

    if not rows or any(l.bbox[1] <= title.bbox[3] or l.bbox[3] > end + 1.5 or not l.chars for l in rows):
        return (), ()

    chars = sorted((c for l in rows for c in l.chars), key=lambda c: (len(c.id), c.id))
    first = re.fullmatch(rf"p{page.number}:c([0-9]+)", chars[0].id)

    if not first or any(c.id in excluded or c.id != f"p{page.number}:c{i}"
                        for i, c in enumerate(chars, int(first[1]))):
        return (), ()

    if scale and (len(chars) != 835 or int(first[1]) != int(initial[1]) + len(title.chars)):
        return (), ()

    ink = tuple(c for c in chars if c.text.strip())

    if any(c.rotation != 0 and not (c.rotation is None and c.font.endswith("Tahoma") and c.text in "NXYZWM")
           for c in ink):
        return (), ()

    return tuple(rows), ink


def _print_crop(
    page: LayoutPage, title: Line, rows: tuple[Line, ...], frame: Box, excluded: set[str],
) -> Box | None:
    """실제 획과 모든 표식에 여백을 더하고 이웃 표제·문단·이미지와의 충돌을 거른다."""

    boxes = [frame] + [c.bbox for l in rows for c in l.chars]
    x = min(b[0] for b in boxes) - 1.5
    y = min(b[1] for b in boxes) - 1.5
    z = max(b[2] for b in boxes) + 1.5
    w = max(b[3] for b in boxes) + 1.5

    if (not 0 < x < z < page.width or not title.bbox[3] < y < w < page.height
            or not x < (title.bbox[0] + title.bbox[2]) / 2 < z):
        return None

    ids = {l.id for l in rows}
    outer = [c for l in page.lines if l.id not in ids for c in l.chars
             if c.text.strip() or c.id in excluded]
    neighbors = [c.bbox for c in outer] + [i.bbox for i in page.image_boxes]

    if any(a < z and x < c and b < w and y < d for a, b, c, d in neighbors):
        return None

    return x, y, z, w


def printed_drawings(
    page: LayoutPage, excluded: set[str],
) -> tuple[Diagram, ...]:
    """유일한 번호 표제 아래에서 획과 원문을 함께 대조한 도해를 쪽 순서대로 돌려준다."""

    if page.failed:
        return ()

    result = []

    for title in page.lines:
        if not title.caption or not title.bold or title.rotation != 0:
            continue

        match = re.fullmatch(r"(Figure [1-9][0-9]{0,3}: )(.+) ", title.text)

        if (not match or not title.chars or title.fragment.raw_text != title.text
                or title.fragment.char_ids != tuple(c.id for c in title.chars)
                or title.text != "".join(c.text for c in title.chars) or not excluded.isdisjoint(title.fragment.char_ids)
                or sum(l.text.startswith(match[1]) for l in page.lines) != 1):
            continue

        style = _print_frame(page, title, match[2])

        if style is None:
            continue

        frame, edges, tables = style
        rows, chars = _print_lines(page, title, frame[3], excluded)

        if not chars:
            continue

        if match[2] == "Byte, Word, and Dword Relationships":
            if not _scale_labels(chars, tables):
                continue
        elif not _panel_positions(match[2], frame, chars):
            continue

        box = _print_crop(page, title, rows, frame, excluded)

        if box:
            result.append(Diagram(box, title, rows, edges, tables))

    result.sort(key=lambda r: r.box[1])

    if any(a.box[3] >= b.title.bbox[1] for a, b in zip(result, result[1:])):
        return ()

    return tuple(result)


def scale_number(page: LayoutPage, section: Section) -> ImageBox | None:
    """비트 눈금 절의 제목보다 약간 위에 인쇄된 번호 이미지를 같은 쪽의 다른 절과 대조한다."""

    name = "Byte, Word, and Dword Relationships"

    if (page.failed or section.uncertain or section.number != "1.4.3" or section.title.strip() != name
            or section.anchor.page != page.number or len(page.image_boxes) != 2):
        return None

    images = sorted(page.image_boxes, key=lambda i: i.bbox[1])
    rows = []

    for title, number, image in zip((name, "Admin Queue"), (section.number, "1.5.1"), images):
        hints = [h for h in page.heading_hints if h.number == number]

        if len(hints) != 1 or hints[0].title.strip() != title or hints[0].source != "outline":
            return None

        found = [l for l in page.lines if l.id == hints[0].line_id and l.text == f" {title} "]

        if len(found) != 1 or not found[0].bold or found[0].rotation != 0 or found[0].caption:
            return None

        row = found[0]
        x, y, z, w = image.bbox

        if (not 9.9 < row.size < 10.1 or not 2 < (z - x) / row.size < 2.2 or not .75 < (w - y) / row.size < .8
                or not 1 < row.bbox[1] - y < 1.3 or not 0 < row.bbox[0] - z < 2
                or any(l is not row and l.text.strip() and y < l.bbox[3] and l.bbox[1] < row.bbox[3] for l in page.lines)
                or any(x < c and a < row.bbox[2] and y < d and b < row.bbox[3]
                       for q in (*page.table_candidates, *page.edges) for a, b, c, d in (q.bbox,))):
            return None

        rows.append(row)

    if (rows[0].fragment != section.anchor or abs(images[0].bbox[0] - images[1].bbox[0]) > .1
            or abs(rows[0].bbox[0] - rows[1].bbox[0]) > .1 or not rows[0].bbox[1] < .12 * page.height
            or not any(p.title.text.endswith(": " + name + " ") and p.box[3] < rows[1].bbox[1]
                       for p in printed_drawings(page, set(section.anchor.char_ids)))):
        return None

    return images[0]


def panel_boundary(left: Element, right: Element, previous: LayoutPage, following: LayoutPage) -> bool:
    """도해를 감싼 두 독립 문단 또는 다음 기호로 다시 시작한 목록 항목을 구별한다."""

    if (previous.failed or following.failed or previous.number + 1 != following.number
            or previous.width != following.width or previous.height != following.height
            or left.kind != right.kind or left.kind not in ("paragraph", "list")
            or left.section_id != right.section_id or not left.section_id
            or any(t.uncertain or t.ownership != "section" or t.caption or t.merge or t.related_ids for t in (left, right))):
        return False

    a, b = (" ".join(t.content.text.split()) for t in (left, right))
    end, start = left.fragments[-1], right.fragments[0]

    if (end.page != previous.number or start.page != following.number
            or end.bbox[3] < .85 * previous.height or start.bbox[1] > .12 * following.height
            or any(f.rotation != 0 for t in (left, right) for f in t.fragments)):
        return False

    if left.kind == "list":
        return (a.startswith("• NVMe over Fabrics does not support transferring metadata from a separate buffer")
                and re.search(r"Metadata Pointer field, refer to Figure [1-9][0-9]*\);$", a) is not None
                and b.startswith("• NVMe over Fabrics does not support PRPs but requires use of SGLs ")
                and b.endswith("optional for I/O commands;")
                and any(l.caption and l.text.endswith(": Queue Pair Example, n:1 Mapping ") for l in previous.lines))

    labels = [l.text for l in following.lines if l.caption and l.bold]

    if (a.endswith("The host selects one I/O Command Set that is used for all I/O queue pairs.")
            and b.startswith("Host software creates queues, up to the maximum supported by the controller.")
            and b.endswith("the Admin Submission Queue and Admin Completion Queue.")):
        return all(sum(label.endswith(f": Queue Pair Example, {code}:1 Mapping ") for label in labels) == 1
                   for code in ("1", "n"))

    return (a.endswith("Each Channel is connected to one or more Media Units.")
            and re.fullmatch(r"A host uses Capacity Management \(refer to section \d+\.\d+\.\d+\) to allocate:", b) is not None
            and any(l.text.strip() == "a) Domain capacity to Endurance Groups;" for l in following.lines)
            and sum(label.endswith(": Simple NVM Subsystem ") for label in labels) == 1)


def _transport_rows(page: LayoutPage, section: Section) -> tuple[Line, Line] | None:
    """전송 방식 제목과 그 다음 설명 한 줄의 원문·문자 ID와 PDF 책갈피 대응을 확인한다."""

    lead = section.title.partition("-")[0].strip()
    text = f"This section describes Identify data structures that are specific to the {lead}-based transport model. "
    titles = [l for l in page.lines if l.text.strip() == section.title.strip()]
    bodies = [l for l in page.lines if l.text.strip() == text.strip()]

    if len(titles) != 1 or len(bodies) != 1:
        return None

    head, body = titles[0], bodies[0]
    marks = [h for h in page.heading_hints if h.number == section.number or h.line_id == head.id]

    if (len(marks) != 1 or marks[0].source != "outline" or marks[0].line_id != head.id
            or marks[0].page != page.number or marks[0].number != section.number
            or marks[0].title != section.title.strip()
            or section.support != ({"number": section.number, "title": marks[0].title, "line_id": head.id,
                                    "page": page.number, "source": "outline"},)
            or head.fragment != section.anchor or head.text != section.title or not head.bold
            or body.text != text or body.bold or not 9.4 + 1e-9 < body.bbox[1] - head.bbox[3] < 9.54 - 1e-9
            or not head.chars or not body.chars):
        return None

    first = re.fullmatch(rf"p{page.number}:c([0-9]{{1,12}})", head.chars[0].id)

    if not first:
        return None

    start = int(first[1])

    for row, font in ((head, "Arial-BoldMT"), (body, "ArialMT")):
        part = row.fragment

        if (row.caption or row.rotation != 0 or part.page != page.number or part.role != "content"
                or part.rotation != 0 or part.bbox != row.bbox or part.raw_text != row.text
                or "".join(c.text for c in row.chars) != row.text or tuple(c.id for c in row.chars) != part.char_ids
                or abs(row.size - head.size) > .001 + 1e-9 or any(
                    c.id != f"p{page.number}:c{start + i}" or c.font != font or c.rotation != 0
                    or len(c.text) != 1 or abs(c.size - head.size) > .001 + 1e-9
                    or abs(c.bbox[1] - row.bbox[1]) > .001 + 1e-9 or i and c.bbox[0] <= row.chars[i - 1].bbox[0]
                    for i, c in enumerate(row.chars))):
            return None

        start += len(row.chars)

    return head, body


def _transport_image(page: LayoutPage, section: Section) -> ImageBox | None:
    """전송 방식 제목의 왼쪽에 고립된 번호 이미지의 폭과 같은 줄의 정렬을 대조한다."""

    if page.failed or (page.width, page.height) != (612, 792) or len(page.image_boxes) != 1:
        return None

    rows = _transport_rows(page, section)

    if not rows:
        return None

    title, body = rows
    picture = page.image_boxes[0]
    x, y, z, w = picture.bbox
    a, top, _, bottom = title.bbox
    second = section.number.endswith(".4")
    eps = 1e-9
    wide = abs(title.size - 9.96) <= .001 + eps
    width = (35.7 if wide else 35.55) + (.24 if second else 0)

    if ((not wide and abs(title.size - 10.02) > .001 + eps) or picture.id != f"p{page.number}:i0"
            or abs(z - x - width) > .01 + eps or abs(w - y - (7.86 if wide else 7.65)) > .01 + eps
            or abs(x - body.bbox[0] - (.096 if wide else .3)) > .01 + eps
            or abs(a - z - ((.32 if wide else .29) - (.24 if second else 0))) > .01 + eps
            or abs(title.chars[1].bbox[0] - a - 7.08) > .01 + eps
            or not .34 + eps < y - top < .54 - eps or not top < y < w < bottom):
        return None

    if any(l is not title and l is not body and l.bbox[1] < body.bbox[3] and top < l.bbox[3] for l in page.lines):
        return None

    objects = (*page.edges, *page.table_candidates, *page.margin_numbers, *(e.fragment for e in page.excluded))

    if any(left <= body.bbox[2] and right >= min(x, body.bbox[0]) and start <= body.bbox[3] and end >= top
           for obj in objects for left, start, right, end in (obj.bbox,)):
        return None

    return picture


def transport_numbers(layout: Layout, sections: list[Section]) -> dict[str, ImageBox]:
    """같은 Identify 명령 아래의 PCIe·Fabrics 제목 둘과 그 절 번호 이미지를 짝지어 반환한다."""

    names = (" Memory-Based Transport Identify Data Structures (PCIe) ",
             " Message-Based Transport Identify Data Structures (Fabrics) ")
    pair = [s for s in sections if s.title in names]

    if tuple(s.title for s in pair) != names:
        return {}

    left, right = pair
    parent = left.number.rpartition(".")[0]
    chain = left.path[:-1]
    pages = {s.anchor.page for s in pair}

    if (not re.fullmatch(r"5\.[1-9]\.[1-9][0-9]", parent) or left.number != parent + ".3"
            or right.number != parent + ".4" or left.id == right.id or left.anchor.page + 2 != right.anchor.page
            or len(chain) != 3 or not 1 <= left.anchor.page < right.anchor.page <= len(layout.pages)
            or any(e.code == "TABLE_CANDIDATE_FAILED" and any(t.get("page") in pages for t in e.targets)
                   for e in layout.issues)):
        return {}

    certain = {s.id: s for s in sections if not s.uncertain}

    if (len(set(chain)) != 3 or any(
        k not in certain or certain[k].path != chain[:i + 1]
        or certain[k].number != ".".join(parent.split(".")[:i + 1]) for i, k in enumerate(chain)
    ) or certain[chain[-1]].title.strip() != "Identify command"):
        return {}

    result = {}

    for row in pair:
        marks = [h for h in layout.outline if h.number == row.number]
        page = layout.pages[row.anchor.page - 1]

        if (row.uncertain or row.id in chain or row.path != chain + (row.id,) or row.parent_id != chain[-1]
                or sum(s.id == row.id for s in sections) != 1
                or sum(s.number == row.number for s in sections) != 1 or page.number != row.anchor.page
                or len(marks) != 1 or marks[0].page != page.number or marks[0].title != row.title.strip()):
            return {}

        image = _transport_image(page, row)

        if not image:
            return {}

        result[row.id] = image

    return result
