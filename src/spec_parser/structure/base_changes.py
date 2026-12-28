"""NVMe Base의 설명 안에 격자가 있는 인용과 그 오른쪽·왼쪽의 변경 막대를 대조한다."""

from __future__ import annotations

import re

from spec_parser.types import Box, Fragment, LayoutPage


def _inner_label(title: str, row: int, location: str, text: str) -> bool:
    """비트 또는 값의 명칭과 그 상위 표제가 함께 맞을 때만 안표의 변경 인용을 검사한다."""

    if title == "FDP Configuration Descriptor":
        return (row == 3 and location == "4 " and text.startswith("FDP Volatile Write Cache (FDPVWC): ")
                or row == 4 and location == "3:0 " and text.startswith("Reclaim Group Identifier Format (RGIF): "))

    if title == "I/O Completion Queue State Data Structure":
        fields = {1: ("31:16 ", "Interrupt Vector (IOCQIV): "),
                  5: ("01 ", "Interrupts Enabled (IOCQIEN): "),
                  6: ("00 ", "Physically Contiguous (IOCQPC): ")}

        if row not in fields:
            return False

        key, label = fields[row]

        return location == key and text.startswith("I/O Completion Queue " + label)

    return (title == "Send Discovery Log Page (SDLP) – Command Dword 10" and row == 3
            and location == "10b " and text.startswith("Not Allowed Log Page: "))


def change_label(
    caption: str, parent: tuple[int, int] | None, rows: int, row: int, location: str, text: str, child: int,
) -> bool:
    """설명 안에 다른 표가 있거나 설명 자체가 안표인 변경 인용의 대상 칸을 한정한다."""

    if not re.fullmatch(r"Figure [1-9][0-9]{0,3}: .+ ", caption):
        return False

    title = caption.partition(": ")[2].strip()
    lockdown = "Command and Feature Lockdown Log Page – Enhanced"

    if parent is None:
        if title == "Fabrics Command – Submission Queue Entry Format":
            return ((rows, row, location, child) == (6, 2, "04 ", 3)
                    and text.startswith("Fabrics Command Type (FCTYPE): "))

        if title == "Predictable Latency Per NVM Set Log Page":
            return (rows == 10 and (row, location, child) == (3, "03:02 ", 7)
                    and text.startswith("Event Type (ETYP): "))

        if title == "Lockdown – Command Dword 14":
            return ((rows, row, location, child) == (4, 1, "31:16 ", 6)
                    and text.startswith("Controller Select Specific (CSS): "))

        return (title == lockdown and (rows, row, location, child) == (5, 4, "3:2 ", 3)
                and text.startswith("Controller Identifier (CNTLID): "))

    if (rows == 4 and (title == lockdown and parent == (3, 1)
                       or title == "Command and Feature Lockdown Log Page" and parent == (1, 1))):
        return ((row, location, child) == (2, "5:4 ", 5) and text.startswith("Contents Selected (CS): ")
                or (row, location, child) == (3, "3:0 ", 7) and text.startswith("Scope Selected (SS): "))

    if title == "Discovery Log Page Entry Data Structure":
        return (parent == (2, 1) and (rows, row, location, child) == (6, 2, "5:4 ", 5)
                and text.startswith("Transport Authentication and Secure Channel (TASC): "))

    return (not child and parent == (1, 1)
            and rows == (7 if title == "I/O Completion Queue State Data Structure" else 5)
            and _inner_label(title, row, location, text))


def value_interval(
    page: LayoutPage, bar: Box, marks: tuple[Fragment, ...], location: tuple[Box, ...],
) -> bool:
    """칸 안의 인용에서 아래쪽 값 표의 머리까지 이어진 여백의 실제 너비를 대조한다."""

    if len(location) != 2 or page.failed:
        return False

    cell, values = location
    x, y, z, w = cell
    a, b, c, d = values
    top, end = bar[1], bar[3]
    group = tuple(f for f in marks if f.bbox[1] < end and f.bbox[3] > top)
    heights = (16.32, 16.464, 17.52) if len(group) == 2 else (26.64, 26.76)
    line_end = top + 10.32 if abs(end - top - 16.464) <= .001 + 1e-9 else end - 6

    if (len(group) not in (2, 3) or not x < a < c < z or not y < top < end < b < d <= w
            or min(abs(end - top - h) for h in heights) > .001 + 1e-9 or abs(b - end - .24) > .01 + 1e-9
            or any(not (x < f.bbox[0] < f.bbox[2] < z and top < f.bbox[1] < f.bbox[3] < line_end)
                   for f in group)):
        return False

    letters = [k for l in page.lines if l.bbox[1] < end + 2 and l.bbox[3] > line_end for k in l.chars
               if k.text.strip() and x < k.bbox[0] < z and k.bbox[1] < end + 2 and k.bbox[3] > line_end]

    if not letters or any(not a < k.bbox[0] < k.bbox[2] < c or abs(k.size - 9) > .01 + 1e-9
                          or k.rotation != 0 or abs(k.bbox[1] - end - 1.77) > .01 + 1e-9 for k in letters):
        return False

    label = "".join(k.text for k in sorted(letters, key=lambda k: k.bbox[0]))

    return label in ("ValueDefinition", "CSELfieldDefinition")
