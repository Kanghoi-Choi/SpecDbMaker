"""NVMe Base의 표와 안표에서 직접 인쇄한 주 번호와 글자 순서를 대조한다."""

from __future__ import annotations

import re

from spec_parser.types import Cell, Char


def _field_note(title: str, cell: Cell, columns: int, nested: bool, raw: str) -> bool:
    """명령·속성·특징의 각 열에서 명칭과 주 번호가 짝을 이루는지 확인한다."""

    column = cell.column

    if nested:
        if columns != 3 or column != 1 or cell.row == 0:
            return False

        if title.endswith(": Manage Exported NVM Subsystem Receive – Command Dword 10 "):
            return raw in ("List Exported Controllers1 ", "List Exported Ports2 ")

        return (title.endswith(": Manage Exported NVM Subsystem Send – Command Dword 10 ")
                and raw in ("Change Access Mode1 ", "Grant Host Access1 ", "Revoke Host Access1 ",
                            "Associate Controllers2 "))

    if columns == 6 and title.endswith(": Opcodes for NVM Commands "):
        return (cell.row, column, cell.rowspan, raw) in ((0, 3, 3, "Combined Opcode 1 "), (0, 4, 3, "Command 2 "),
                                                         (2, 2, 1, "Data Transfer 3 "))

    if cell.row == 0:
        if columns == 5 and title.endswith(": Set Features – Feature Identifiers "):
            return column == 4 and raw == "Scope 6 "

        return (columns == 3 and title.endswith(": Doorbell Buffer Config – Shadow Doorbell and EventIdx ")
                and (column == 0 and raw in ("Start (Offset in Buffer)1, 2 ", "Start  (Offset in Buffer)1, 2 ")
                     or column == 1 and raw == "End (Offset in Buffer)1, 2 "))

    if columns == 6 and title.endswith(": Property Definition "):
        return column in (2, 3) and raw in ("M2 ", "O3 ")

    if columns == 6 and title.endswith(": Memory-Based Property Definition "):
        return (column, raw) in ((0, "1000h + Variable2 "), (1, "Variable2 "))

    return (columns == 5 and title.endswith(": Set Features – Feature Identifiers ")
            and (column, raw) in ((1, "n/a9 "), (1, "No8 "), (2, "Yes10 "), (4, "Controller7 "), (4, "Controller 7 ")))


def _note_height(chars: tuple[Char, ...], start: int, split: int, bold: bool, opcode: bool) -> bool:
    """주 번호와 끝 공백의 기준선을 바탕 글자에 비추어 확인한다."""

    size = chars[0].size
    top = chars[start - 1].bbox[1]
    tail = chars[-1]
    small = (abs(tail.size - 6) < .01 - 1e-9 and chars[start - 1].text == " "
             and chars[start].text == ("6" if bold else "7"))
    font = r"(?:[A-Z]{6}\+)?Arial-BoldMT" if bold else r"(?:[A-Z]{6}\+)?ArialMT"

    delta = .459 if opcode else .63 if small else 0
    raised = 4.94, 5.16

    if bold and split and abs(size - 9.12) <= .01 + 1e-9:
        if (opcode or small or "".join(c.text for c in chars[split:]) != "(Offset in Buffer)1, 2 "
                or any(abs(top - c.bbox[1] - 15.12) > .01 + 1e-9 for c in chars[:split])):
            return False

        raised = 4.55, 4.57

    if opcode and (not bold or tail.font != "ArialMT" or abs(size - 9) > .01 + 1e-9 or split
                   or start != len(chars) - 2 or abs(top - chars[start].bbox[1] - 5.04) > .01 + 1e-9):
        return False

    if (not 8.98 + 1e-9 < size < (9.14 if bold else 9.02) - 1e-9 or tail.text != " "
            or any(c.rotation != 0 or not re.fullmatch(font, c.font) for c in (chars[:-1] if opcode else chars))
            or tail.rotation != 0
            or any(abs(c.size - size) > .01 + 1e-9 for c in (chars[:-1] if small else chars))
            or abs(tail.bbox[1] - top + delta) > .035 + 1e-9
            or any(abs(c.bbox[1] - top) > .01 + 1e-9 for c in chars[split:start])
            or any(not raised[0] + 1e-9 < top - c.bbox[1] < raised[1] - 1e-9 for c in chars[start:-1])
            or any(abs(c.bbox[1] - chars[start].bbox[1]) > .01 + 1e-9 for c in chars[start:-1])
            or any(not -.32 + 1e-9 < b.bbox[0] - a.bbox[2] < .32 - 1e-9
                   for a, b in zip(chars[start - 1:], chars[start:]))):
        return False

    return (not split or chars[split - 1].text == " "
            and all(14.85 + 1e-9 < top - c.bbox[1] < 15.3 - 1e-9 for c in chars[:split]))


def note_cuts(
    title: str, cell: Cell, columns: int, nested: bool, chars: tuple[Char, ...],
) -> tuple[int, ...]:
    """원래 셀 안에서 위첨자만 앞서 읽힌 경우의 원문 조각 경계를 반환한다."""

    opcode = not nested and title.endswith(": Opcodes for NVM Commands ")

    if (not chars or len(chars) > 32 or not opcode and cell.rowspan != 1
            or cell.colspan != 1 or cell.value_state != "present"
            or cell.nested_table_ids or len(cell.fragments) < 2
            or not re.fullmatch(r"Figure [1-9][0-9]{0,3}: .+ ", title)):
        return ()

    raw = "".join(c.text for c in chars)
    page = cell.fragments[0].page
    first = re.fullmatch(rf"p{page}:c([0-9]+)", chars[0].id)

    if (not first or not _field_note(title, cell, columns, nested, raw)
            or any(len(c.text) != 1 or c.id != f"p{page}:c{i}" for i, c in enumerate(chars, int(first[1])))
            or any(f.page != page or f.role != "content" or f.rotation != 0 or len(f.char_ids) != len(f.raw_text)
                   for f in cell.fragments)):
        return ()

    pairs = [(k, t) for f in cell.fragments for k, t in zip(f.char_ids, f.raw_text)]
    source = [(c.id, c.text) for c in chars]

    if pairs == source or sorted(pairs) != sorted(source):
        return ()

    offset = cell.row == 0 and columns == 3
    start = raw.index("1, 2") if offset else len(raw) - (3 if raw == "Yes10 " else 2)
    split = raw.index("(") if offset else 8 if raw.startswith("1000h + ") else 0
    marks = source[start:-1]
    base = source[:start] + source[-1:]

    if ([p for p in pairs if p not in marks] != base or [p for p in pairs if p in marks] != marks
            or not _note_height(chars, start, split, cell.row == 0 or opcode, opcode)):
        return ()

    return tuple(sorted({0, split, start, len(chars) - 1, len(chars)}))


def _event_marker(previous: Char, digit: Char, stop: Char, second: bool) -> bool:
    """그림 번호의 끝과 닫는 괄호 사이에서 같은 칸의 주 1만 따로 판별한다."""

    if (previous.text not in "0123456789" or digit.text != "1" or stop.text != ")"
            or any(c.rotation != 0 or c.font != "ArialMT" for c in (previous, digit, stop))
            or abs(previous.size - 9) > .01 + 1e-9
            or abs(previous.bbox[2] - digit.bbox[0]) > .1 + 1e-9 or abs(digit.bbox[2] - stop.bbox[0]) > .1 + 1e-9):
        return False

    rise = previous.bbox[1] - digit.bbox[1]
    offset = previous.bbox[1] - stop.bbox[1]

    if second and abs(stop.size - 14.04) <= .01 + 1e-9:
        return (abs(offset - 3.9816) <= .01 + 1e-9 and abs(digit.size - 9) <= .01 + 1e-9
                and abs(rise - 5.04) <= .01 + 1e-9)

    if abs(stop.size - 9) > .01 + 1e-9 or abs(offset) > .01 + 1e-9:
        return False

    styles = ((9., 5.04), (9., 4.98))

    if second:
        styles += ((6., .63), (6., .978))
    else:
        styles += ((8.04, 3.202), (7.98, 3.332))

    return any(abs(size - digit.size) <= .01 + 1e-9 and abs(height - rise) <= .01 + 1e-9
               for size, height in styles)


def event_notes(title: str, location: str, chars: tuple[Char, ...]) -> tuple[int, ...]:
    """네임스페이스 변경 사건의 네 설명에서 참조가 끝나고 주 번호가 놓인 위치를 구한다."""

    fields = {"34 ": "Namespace Multi-path I/O and Namespace Sharing Capabilities (NMIC)",
              "39:36 ": "ANA Group Identifier (ANAGRPID)", "41:40 ": "NVM Set Identifier (NVMSETID)",
              "43:42 ": "Endurance Group Identifier (ENDGID)"}

    if (location not in fields or not chars
            or not re.fullmatch(r"Figure [1-9][0-9]{0,3}: Change Namespace Event Data Format \(Event Type 06h\) ",
                                title)):
        return ()

    text = "".join(c.text for c in chars)
    first = re.fullmatch(r"(p[1-9][0-9]*:c)([0-9]+)", chars[0].id)

    if (not text.startswith(fields[location] + ": ") or not text.endswith(". ") or not first
            or any(len(c.text) != 1 or c.rotation != 0 or c.id != first[1] + str(i)
                   for i, c in enumerate(chars, int(first[2])))):
        return ()

    matches = list(re.finditer(r"\(refer to (Figure [1-9][0-9]{2})(\1)?1\) ", text))

    if (len(matches) != (2 if location == "39:36 " else 1)
            or len({m[0] for m in matches}) != 1 or text.count("Figure ") != sum(1 + bool(m[2]) for m in matches)):
        return ()

    marks = tuple(m.end() - 3 for m in matches)

    if any(not _event_marker(chars[i - 1], chars[i], chars[i + 1], j == 1) for j, i in enumerate(marks)):
        return ()

    return marks


def _ordered_cuts(cell: Cell, chars: tuple[Char, ...], marks: tuple[int, ...]) -> tuple[int, ...]:
    """한 칸에서 지정한 글자만 자리를 옮겼을 때 원문 차례의 조각 경계를 구한다."""

    if (not chars or not marks or cell.value_state != "present" or cell.nested_table_ids
            or cell.rowspan != 1 or cell.colspan != 1 or len(cell.fragments) < 2
            or any(i < 0 or i >= len(chars) for i in marks) or list(marks) != sorted(set(marks))):
        return ()

    page = cell.fragments[0].page
    first = re.fullmatch(rf"p{page}:c([0-9]+)", chars[0].id)

    if (not first or any(len(c.text) != 1 or c.rotation != 0 or c.id != f"p{page}:c{i}"
                        for i, c in enumerate(chars, int(first[1])))
            or any(f.page != page or f.role != "content" or f.rotation != 0 or not f.char_ids
                   or len(f.char_ids) != len(f.raw_text) for f in cell.fragments)):
        return ()

    source = [(c.id, c.text) for c in chars]
    pairs = [(k, t) for f in cell.fragments for k, t in zip(f.char_ids, f.raw_text)]
    moved = {source[i] for i in marks}

    if (pairs == source or sorted(pairs) != sorted(source)
            or [p for p in pairs if p not in moved] != [p for p in source if p not in moved]
            or [p for p in pairs if p in moved] != [source[i] for i in marks]):
        return ()

    group = {k: i for i, f in enumerate(cell.fragments) for k in f.char_ids}
    cuts = {0, len(chars), *marks, *(i + 1 for i in marks)}
    cuts.update(i for i, c in enumerate(chars[1:], 1) if group[c.id] != group[chars[i - 1].id])

    return tuple(sorted(cuts))


def prp_cuts(title: str, cell: Cell, chars: tuple[Char, ...]) -> tuple[int, ...]:
    """공통 명령의 PRP2 설명에서 첫 줄 뒤로 밀린 네 목록 머리의 글자 순서를 확인한다."""

    if (not re.fullmatch(r"Figure [1-9][0-9]{0,3}: Common Command Format ", title)
            or (cell.row, cell.column) != (0, 1) or any(len(c.text) != 1 for c in chars)):
        return ()

    text = "".join(c.text for c in chars)
    marks = tuple(i for i, c in enumerate(chars) if c.font == "CourierNewPSMT")

    if (not text.startswith("PRP Entry 2 (PRP2): This field: • is reserved ")
            or not text.endswith("the Offset portion of the PBAO field of PRP1 is equal to 0h. ")
            or text.count("• ") != 3 or len(marks) != 4 or text.count(" o the ") != 4):
        return ()

    for j, i in enumerate(marks):
        prefix = "Offset portion of the PBAO" if j == 1 else "command data transfer length"

        if i == 0 or not text.startswith(" o the " + prefix, i - 1):
            return ()

        head, gap, word = chars[i:i + 3]

        if (gap.font != "ArialMT" or word.font != "ArialMT"
                or any(abs(c.size - 9) > .01 + 1e-9 for c in (head, gap, word))
                or abs(head.bbox[1] - word.bbox[1] - 3.195) > .01 + 1e-9
                or abs(gap.bbox[1] - word.bbox[1]) > .01 + 1e-9
                or abs(gap.bbox[0] - head.bbox[2]) > .01 + 1e-9
                or abs(word.bbox[0] - head.bbox[0] - 18) > .01 + 1e-9):
            return ()

    return _ordered_cuts(cell, chars, marks)
