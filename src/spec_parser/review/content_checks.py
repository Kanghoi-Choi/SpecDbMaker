"""현재 내용과 원문 증거가 일치하는 한 쪽 또는 쪽 경계의 대조 대상을 찾는다."""

from __future__ import annotations

import json
from collections import Counter
from dataclasses import asdict, replace

from spec_parser.review.correction_io import _restore
from spec_parser.review.targets import CheckTarget, _grid, reading
from spec_parser.structure.text import build_lines, join_lines
from spec_parser.types import DocumentData, Element, Fragment, Issue, Line, StructureError, TableContent, TextContent, TextMap


def _locations(issue: Issue, fragments: tuple[Fragment, ...]) -> None:
    evidence = issue.evidence

    if (not fragments or evidence.keys() != {"stage", "fragments", "candidates"}
            or evidence["stage"] != "compose"):
        raise ValueError

    encode = json.JSONEncoder(ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode
    expected = sorted({encode(asdict(replace(f, role="evidence"))) for f in fragments})
    points = sorted({encode({"page": f.page, "bbox": f.bbox}) for f in fragments})

    if ([encode(row) for row in evidence["fragments"]] != expected
            or [encode(row) for row in issue.targets] != points):
        raise ValueError


def _text_values(element: Element) -> tuple[str, str]:
    content = element.content

    if (element.kind not in ("math", "footnote", "list", "paragraph") or element.caption
            or type(content) is not TextContent or not (value := reading(content.text))):
        raise ValueError

    if element.kind in ("list", "footnote"):
        marker = content.marker

        if not marker or reading(marker) != marker or not value.startswith(marker + " "):
            raise ValueError

        if element.kind == "footnote" and not (marker.isdecimal() or marker in ("*", "†", "‡")):
            raise ValueError
    elif content.marker is not None:
        raise ValueError

    _mapped_text(content.text, element.fragments, element.maps)

    return element.kind, value


def _table_values(element: Element) -> tuple[str, ...]:
    table = element.content
    first = element.fragments[0]

    if (element.kind != "table" or type(table) is not TableContent or first.role != "evidence"
            or first.char_ids or first.raw_text or first.rotation is not None):
        raise ValueError

    _grid(table, table, first.page)
    values = []
    used = set()

    for cell in table.cells:
        if (cell.value_state == "unread" or cell.nested_table_ids
                or any(f.page != first.page for f in cell.fragments)):
            raise ValueError

        if cell.value_state == "present":
            if (not cell.fragments or not (value := reading(cell.text)) or any(
                f.role != "content" or not f.char_ids or not f.raw_text or f.rotation != 0 for f in cell.fragments
            )):
                raise ValueError

            _mapped_text(cell.text, cell.fragments, cell.maps)
            values.append(value)
        elif any(f.raw_text.strip() for f in cell.fragments):
            raise ValueError

        for fragment in cell.fragments:
            if used.intersection(fragment.char_ids):
                raise ValueError

            used.update(fragment.char_ids)

    if len(set(values)) < 2:
        raise ValueError

    return "table", str(table.rows), str(table.columns), values[0], values[-1]


def _elements(
    issue: Issue, available: dict[str, Element], order: dict[str, int],
) -> tuple[Element, ...]:
    candidates = issue.evidence["candidates"]
    count = 1 if issue.code == "TYPE_CONFIRM" else 2

    if type(candidates) is not list or len(candidates) != count:
        raise ValueError

    elements = tuple(sorted((available[row["id"]] for row in candidates), key=lambda e: order[e.id]))
    start = elements[0].fragments[0].page

    if (len({e.section_id for e in elements}) != 1
            or any(e.fragments[0].page != start + i for i, e in enumerate(elements))):
        raise ValueError

    encode = json.JSONEncoder(ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode
    fields = ("id", "kind", "section_id", "ownership", "fragments", "caption", "content", "uncertain")
    expected = sorted(encode({key: row[key] for key in fields}) for row in map(asdict, elements))

    if [encode(row) for row in candidates] != expected:
        raise ValueError

    _locations(issue, tuple(f for e in elements for f in e.fragments))

    return elements


def _comparison(issue: Issue, elements: tuple[Element, ...]) -> CheckTarget:
    first = elements[0]
    page = first.fragments[0].page
    ids = tuple(e.id for e in elements)
    boxes = tuple((f.page, f.bbox) for element in elements for f in element.fragments)

    if issue.code == "TYPE_CONFIRM":
        if first.kind not in ("math", "footnote"):
            raise ValueError

        expected = _text_values(first)

        return CheckTarget(f"page:{page}", issue.code, (issue.id,), ids, boxes, expected, first.kind)

    kinds = {e.kind for e in elements}

    if (issue.code == "PARAGRAPH_CONTINUATION" and kinds != {"paragraph"}
            or issue.code == "TABLE_CONTINUATION" and kinds != {"table"}):
        raise ValueError

    values = ["separate"]

    for element in elements:
        values.extend(_table_values(element) if element.kind == "table" else _text_values(element))

    method = first.kind if len(kinds) == 1 and first.kind in ("paragraph", "list", "table") else "mixed"

    return CheckTarget(f"boundary:{page}", issue.code, (issue.id,), ids, boxes, tuple(values), "split_" + method)


def _columns(
    issue: Issue, owners: dict[Fragment, Element | None], order: dict[str, int],
    rows_by_page: dict[int, list[Fragment]],
) -> CheckTarget:
    candidates = issue.evidence["candidates"]

    if type(candidates) is not list or len(candidates) < 2:
        raise ValueError

    schemas = {}
    encode = json.JSONEncoder(ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode
    lines = tuple(_restore(item, Line, schemas) for item in candidates)
    _locations(issue, tuple(line.fragment for line in lines))
    page = lines[0].fragment.page
    rebuilt = build_lines(page, tuple(c for line in lines for c in line.chars))

    if ([encode(item) for item in candidates] != sorted({encode(asdict(line)) for line in lines})
            or sorted(encode(asdict(line)) for line in rebuilt) != [encode(item) for item in candidates]
            or any(line.rotation != 0 or line.caption for line in lines) or not _parallel(lines, rows_by_page[page])):
        raise ValueError

    join_lines(lines, "content", "text")
    rows = []

    for line in lines:
        raw = line.fragment
        element = owners[raw]

        if (element is None or len(element.fragments) != 1 or encode(asdict(element.fragments[0])) != encode(asdict(raw))
                or line.maps != element.maps or line.text != element.content.text):
            raise ValueError

        value = _text_values(element)[1]
        rows.append((order[element.id], element, value))

    if (len({value for _, _, value in rows}) != len(rows)
            or len({e.section_id for _, e, _ in rows}) != 1 or len({e.id for _, e, _ in rows}) != len(rows)):
        raise ValueError

    rows.sort(key=lambda row: row[0])
    ids = tuple(e.id for _, e, _ in rows)
    boxes = tuple((page, e.fragments[0].bbox) for _, e, _ in rows)
    expected = tuple(value for _, _, value in rows)

    return CheckTarget(f"page:{page}", issue.code, (issue.id,), ids, boxes, expected, "columns")


def _parallel(lines: tuple[Line, ...], nearby: list[Fragment]) -> bool:
    if len(lines) < 2:
        return False

    covered = {line.fragment for line in lines}
    neighbors = [set() for line in lines]

    for i, line in enumerate(lines):
        x, y, z, w = line.bbox

        for other in nearby:
            a, b, u, v = other.bbox

            if other not in covered and max(y, b) < min(w, v) and (z < a or u < x):
                return False

        for j in range(i):
            a, b, u, v = lines[j].bbox

            if y >= v or b >= w:
                continue

            if z >= a and u >= x:
                return False

            neighbors[i].add(j)
            neighbors[j].add(i)

    seen = {0}
    pending = [0]

    while pending:
        adjacent = neighbors[pending.pop()] - seen
        seen.update(adjacent)
        pending.extend(adjacent)

    return len(seen) == len(lines)


def _index(
    document: DocumentData,
) -> tuple[dict[str, Element], dict[Fragment, Element | None], dict[str, int]]:
    available = {}
    owners = {s.anchor: None for s in document.sections}
    order = {}
    pages = {page.number for page in document.pages if page.target and not page.failed}
    sections = {s.id for s in document.sections if not s.uncertain}
    certain = {s.id for s in document.sections if s.scope == "target" and sections.issuperset(s.path)}
    origins = Counter(key for e in document.elements for key in (e.merge.source_ids if e.merge else (e.id,)))

    for index, element in enumerate(document.elements):
        order[element.id] = index
        source = {f.page for f in element.fragments}

        if (not element.merge and origins[element.id] == 1 and not element.uncertain
                and element.ownership == "section" and element.section_id in certain
                and element.role == "target" and len(source) == 1 and pages.issuperset(source)):
            available[element.id] = element

        for fragment in element.fragments:
            owners[fragment] = None if fragment in owners else available.get(element.id)

        if type(element.content) is TableContent:
            for cell in element.content.cells:
                owners.update(dict.fromkeys(cell.fragments))

    return available, owners, order


def content_checks(document: DocumentData) -> tuple[CheckTarget, ...]:
    """지적 당시와 같은 자료를 원문과 대조할 수 있을 때에만 판독 확인에 포함한다."""
    available, owners, order = _index(document)
    borders = _edges(document)
    counts = Counter(issue.id for issue in document.issues)
    rows_by_page = {}
    checks = []

    for element in document.elements:
        if type(element.content) is TextContent:
            for f in element.fragments:
                if f.role == "content" and f.rotation == 0:
                    rows_by_page.setdefault(f.page, []).append(f)

    for issue in document.issues:
        if counts[issue.id] != 1:
            continue

        try:
            if issue.code == "COLUMN_LAYOUT":
                target = _columns(issue, owners, order, rows_by_page)
            elif issue.code in ("TYPE_CONFIRM", "PARAGRAPH_CONTINUATION", "CONTINUATION_CONFIRM", "TABLE_CONTINUATION"):
                elements = _elements(issue, available, order)

                if any(owners.get(f) is not e for e in elements for f in e.fragments):
                    continue

                if len(elements) == 2 and (elements[0].id, elements[1].id) not in borders:
                    continue

                target = _comparison(issue, elements)
            else:
                continue
        except (AttributeError, IndexError, KeyError, TypeError, ValueError, OverflowError, RecursionError, StructureError):
            continue

        checks.append(target)

    return tuple(checks)


def _mapped_text(text: str, fragments: tuple[Fragment, ...], maps: tuple[TextMap, ...]) -> None:
    rows = {}
    used = set()

    for index, f in enumerate(fragments):
        if f.role == "evidence" and not f.char_ids and not f.raw_text and f.rotation is None:
            continue

        if (f.role != "content" or f.rotation != 0 or not f.char_ids or not f.raw_text
                or len(f.char_ids) != len(set(f.char_ids)) or used.intersection(f.char_ids)):
            raise ValueError

        rows[index] = f.raw_text
        used.update(f.char_ids)

    positions = iter(rows)
    index = next(positions, None)
    raw_end = end = 0

    for item in maps:
        if item.field != "text" or item.start != end or not end < item.end <= len(text):
            raise ValueError

        part = text[end:item.end]
        end = item.end

        if item.inserted:
            if part != " " or (item.fragment, item.raw_start, item.raw_end) != (None, None, None):
                raise ValueError

            continue

        if (index is None or item.fragment != index or item.raw_start != raw_end
                or not raw_end < item.raw_end <= len(rows[index]) or rows[index][raw_end:item.raw_end] != part):
            raise ValueError

        raw_end = item.raw_end

        if raw_end == len(rows[index]):
            index = next(positions, None)
            raw_end = 0

    if not rows or index is not None or end != len(text):
        raise ValueError


def _edges(document: DocumentData) -> set[tuple[str, str]]:
    nested = {key for e in document.elements if isinstance(e.content, TableContent)
              for cell in e.content.cells for key in cell.nested_table_ids}
    first = {}
    last = {}

    for element in document.elements:
        if element.id in nested or isinstance(element.content, TextContent) and not element.content.text.strip():
            continue

        for f in element.fragments:
            if f.role == "caption":
                continue

            key = f.bbox[1], f.bbox[0], element.id
            first[f.page] = min(first.get(f.page, key), key)
            last[f.page] = max(last.get(f.page, key), key)

    return {(item[2], first[number + 1][2]) for number, item in last.items() if number + 1 in first}
