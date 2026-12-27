"""NVMe Base의 네임스페이스 식별 기술자에서 바이트 설명과 식별자 종류별 값 표를 대조한다."""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import replace

from spec_parser.structure.base_tables import framed_chars, framed_tables, framed_values
from spec_parser.types import Char, Element, LayoutPage, Merge, TableCandidate, TableContent


def _nid_values(values: tuple[str, ...], kind: str, modern: bool) -> bool:
    """길이 열의 공백과 4h의 예약 또는 명령 집합 설명을 실제 값에 따라 구분한다."""

    if len(values) not in {"whole": (18, 21), "first": (15,), "last": (6,)}.get(kind, ()):
        return False

    if kind != "last":
        if (values[:6] != ("Value ", "Length (NIDL) ", "Definition ", "0h ", " ", "Reserved ")
                or values[6:15:3] != ("1h ", "2h ", "3h ") or values[7:15:3] != ("8h ", "10h ", "10h ")):
            return False

        labels = ("IEEE Extended Unique Identifier", "Namespace Globally Unique Identifier", "Namespace UUID")

        for i, (name, marker) in enumerate(zip(labels, ("IEUID", "NGUID", "NUUID")), 1):
            description = values[3 * i + 5]
            start = name + (f" ({marker})" if modern else "")

            if not description.startswith(start + ": ") or not description.endswith(f"type {i}h. "):
                return False

        values = values[15:]

    if kind == "first":
        return not modern and not values

    if len(values) == 3:
        return kind == "whole" and not modern and values == ("4h to FFh ", " ", "Reserved ")

    return (len(values) == 6 and values[:2] == ("4h ", "1h ")
            and values[2].startswith("Command Set Identifier (CSI): ")
            and bool(re.search(r"Refer to (Figure [1-9][0-9]{0,3})\1?\. $", values[2]))
            and values[-3:] == ("5h to FFh ", " ", "Reserved "))


def _nid_rows(
    grids: tuple[TableCandidate, ...], chars: tuple[Char, ...], kind: str,
) -> bool:
    """안표의 두 예약 공백과 바깥 설명 맨 끝의 좁은 공백을 구별한다."""

    full, codes = grids
    x, y, z, w = codes.bbox
    inside = tuple(c for c in chars for a, b, d, e in (c.bbox,) if x < (a + d) / 2 < z and y < (b + e) / 2 < w)
    ids = {c.id for c in inside}
    outer = framed_values(full, tuple(c for c in chars if c.id not in ids))
    values = framed_values(codes, inside)

    if (len(outer) != len(full.cells) or len(values) != len(codes.cells) or not inside
            or outer[:3] != ("Bytes ", "Description ", "" if kind == "last" else "00 ")):
        return False

    before = ("Namespace Identifier Type (NIDT): This field indicates the data type contained in the Namespace "
              "Identifier field and the length of that type as defined in the following table. ")
    prefix = "" if kind == "last" else before + (" " if len(values) == 18 else "")
    index = sum(map(len, outer[:3])) + len(prefix)
    small = [c for c in chars if c.size < 1]

    if (outer[3] != prefix + ("" if kind == "first" else " ") or chars[index:index + len(inside)] != inside
            or len(small) != int(kind != "first")):
        return False

    if kind == "first":
        return _nid_values(values, kind, False)

    pad = small[0]
    a, b, d, e = pad.bbox

    if (pad.text != " " or abs(pad.size - .48) > .01 + 1e-9 or index + len(inside) >= len(chars)
            or pad != chars[index + len(inside)]
            or not x < a < d < x + 4 or not w < (b + e) / 2 < full.cells[3][3]):
        return False

    return (outer[4] == "01 " and outer[5].startswith("Namespace Identifier Length (NIDL): ")
            and outer[6] in ("02:03 ", "03:02 ") and outer[7:9] == ("Reserved ", "(NIDL + 3):04 ")
            and outer[9].startswith("Namespace Identifier (NID): ")
            and _nid_values(values, kind, outer[6] == "03:02 "))


def _nid_grids(
    page: LayoutPage, excluded: set[str], kind: str,
) -> tuple[TableCandidate, ...]:
    """실선과 표제에서 네임스페이스 식별 기술자의 두 격자만 분리한다."""

    sizes = {"whole": (28, 31), "first": (19,), "last": (15,)}
    candidates = page.table_candidates
    matches = [t for t in candidates if len(t.cells) in sizes.get(kind, ())]

    if (page.failed or len(matches) != 1 or kind == "first" and len(candidates) != 1
            or kind == "last" and matches[0] != candidates[0]):
        return ()

    table = matches[0]
    x, y, z, w = table.bbox
    titles = [l for l in page.lines if l.caption
              and l.text.endswith(": Identify – Namespace Identification Descriptor ")
              and 4 + 1e-9 < y - l.bbox[3] < 9 - 1e-9]

    if (len(titles) != 1 or any(c is None for c in table.cells) or len(set(table.cells)) != len(table.cells)
            or any(a < z + 2 and b < w + 2 and x - 2 < c and y - 2 < d
                   for t in candidates if t is not table for a, b, c, d in (t.bbox,))):
        return ()

    grids = framed_tables(page, table.bbox)
    count = len(table.cells)
    shape = {28: (10, 18), 31: (10, 21), 19: (4, 15), 15: (10, 6)}

    if tuple(len(g.cells) for g in grids) != shape[count]:
        return ()

    full, values = grids
    a, b, c, d = full.cells[3]
    low, top, high, bottom = values.bbox
    eps = 1e-9

    if (max(abs(s - t) for s, t in zip(full.bbox, table.bbox)) > 1.5 + eps
            or not 1.9 + eps < low - a < 2.3 - eps or not 1.95 + eps < c - high < 2.06 - eps
            or not .45 + eps < d - bottom < .68 - eps or not b < top < bottom
            or len({q[0] for q in full.cells}) != 2 or len({q[0] for q in values.cells}) != 3):
        return ()

    chars = framed_chars(page, titles[0], full, excluded)

    return grids if chars and _nid_rows(grids, chars, kind) else ()


def descriptor_page(page: LayoutPage, excluded: set[str]) -> LayoutPage:
    """한 쪽 안에서 완결된 식별자 종류 표를 해당 기술자와 함께 원래 자리에 둔다."""

    grids = _nid_grids(page, excluded, "whole")

    if not grids:
        return page

    candidates = page.table_candidates
    i = next(i for i, t in enumerate(candidates) if len(t.cells) in (28, 31))

    return replace(page, table_candidates=candidates[:i] + grids + candidates[i + 1:])


def descriptor_pair(
    left: LayoutPage, right: LayoutPage, excluded: set[str],
) -> tuple[tuple[TableCandidate, ...], ...]:
    """같은 표제에서 다음 쪽 맨 위 4h가 직전 쪽 3h 뒤의 같은 세 열에 오는지 확인한다."""

    if (left.number + 1 != right.number or left.width != right.width or left.height != right.height
            or len(left.table_candidates) != 1 or len(left.table_candidates[0].cells) != 19
            or not right.table_candidates or len(right.table_candidates[0].cells) != 15):
        return ()

    titles = [[l for l in p.lines if l.caption] for p in (left, right)]

    if (not all(titles) or titles[0][-1].text != titles[1][0].text
            or not titles[0][-1].text.endswith(": Identify – Namespace Identification Descriptor ")
            or left.table_candidates[0].bbox[3] < .8 * left.height
            or right.table_candidates[0].bbox[1] > .2 * right.height):
        return ()

    first = _nid_grids(left, excluded, "first")
    last = _nid_grids(right, excluded, "last")

    if not first or not last:
        return ()

    for a, b in zip(first, last):
        if any(abs(x - y) > .01 + 1e-9 for p, q in zip(a.cells, b.cells) for x, y in zip(p[::2], q[::2])):
            return ()

    return first, last


def descriptor_child(
    doc_id: str, left: Element, right: Element, elements: dict[str, Element], page: int,
) -> tuple[Element, ...]:
    """원본 두 쪽의 식별자 종류 표에서 반복하지 않은 머리와 병합 계보를 보존한다."""

    a, b = left.content, right.content

    if (not left.section_id or left.section_id != right.section_id or not left.caption or left.caption != right.caption
            or not left.caption.text.endswith(": Identify – Namespace Identification Descriptor ")
            or any(t.kind != "table" or t.uncertain or t.related_ids or t.merge or t.role != "target"
                   or t.ownership != "section" or not isinstance(t.content, TableContent)
                   or (t.content.rows, t.content.columns, t.content.header_rows) != (n, 2, (0,))
                   or len(t.content.cells) != n * 2 or {f.page for f in t.fragments} != {page + i}
                   for i, (t, n) in enumerate(((left, 2), (right, 5))))
            or a.cells[2].text != "00 " or b.cells[2].value_state != "empty" or b.cells[2].fragments or b.cells[2].maps
            or b.cells[3].text != " " or b.cells[4].text != "01 " or len(a.cells[3].nested_table_ids) != 1
            or len(b.cells[3].nested_table_ids) != 1):
        return ()

    ids = a.cells[3].nested_table_ids + b.cells[3].nested_table_ids
    pair = tuple(elements.get(key) for key in ids)

    if not _nid_children(pair, ids, page, left.section_id):
        return ()

    first, last = pair
    cells = first.content.cells + tuple(replace(c, row=c.row + 5) for c in last.content.cells)
    data = {"doc_id": doc_id, "kind": "table", "source_ids": ids}
    payload = json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)
    identifier = "merged:" + hashlib.sha256(payload.encode("utf-8")).hexdigest()
    result = replace(first, id=identifier, content=TableContent(7, 3, (0,), cells),
                     fragments=first.fragments + last.fragments, merge=Merge(ids, ("page_continuation",)))

    return (result,)


def _nid_children(
    pair: tuple[Element | None, ...], ids: tuple[str, ...], page: int, section: str,
) -> bool:
    """첫 쪽의 머리와 두 쪽의 실제 값·길이·정의 열, 소속과 직접 글자를 확인한다."""

    if len(pair) != 2 or len(ids) != 2 or ids[0] == ids[1]:
        return False

    for i, (item, key, count) in enumerate(zip(pair, ids, (5, 2))):
        if (item is None or item.id != key or item.kind != "table" or item.section_id != section
                or item.role != "target" or item.ownership != "section" or item.uncertain
                or item.caption or item.maps or item.merge or item.related_ids
                or {f.page for f in item.fragments} != {page + i} or not isinstance(item.content, TableContent)):
            return False

        table = item.content

        if (table.columns != 3 or table.rows != count or len(table.cells) != count * 3
                or table.header_rows != (() if i else (0,)) or any(
                    (c.row, c.column) != divmod(j, 3) or c.colspan != 1 or c.rowspan != 1 or c.nested_table_ids
                    or c.value_state == "unread" or c.text is None or not c.fragments
                    or any(f.page != page + i for f in c.fragments) for j, c in enumerate(table.cells))):
            return False

        if not _nid_values(tuple(c.text for c in table.cells), "last" if i else "first", False):
            return False

    return True
