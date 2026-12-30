"""물리 표의 원문과 병합 결과에서 같은 머리글 확인 요청을 찾는다."""

from __future__ import annotations

import json
import re
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass, replace
from unicodedata import normalize

from spec_parser.review.correction_io import _restore
from spec_parser.types import Box, Cell, DocumentData, Element, Fragment, Issue, JsonValue, TableContent, TextContent


@dataclass(frozen=True, slots=True)
class CheckTarget:
    unit_id: str
    code: str
    issue_ids: tuple[str, ...]
    element_ids: tuple[str, ...]
    locations: tuple[tuple[int, Box], ...]
    expected: tuple[str, ...]
    method: str


def reading(text: str) -> str:
    return " ".join(normalize("NFC", text).split())


def _sequence(values: list[str], label: str) -> str:
    if len(values) < 2:
        return "visual"

    if label == "Value":
        if values[0].endswith("b"):
            pattern, base = r"([01]{1,64})b", 2
        elif values[0].endswith("h"):
            pattern, base = r"([0-9A-Fa-f]{1,16})h", 16
        else:
            pattern, base = r"([0-9]{1,9})", 10

        for index, value in enumerate(values):
            match = re.fullmatch(pattern, value)

            if not match or int(match[1], base) != index:
                return "visual"

        return "enum_values"

    expected = 0

    for value in reversed(values) if label == "Bits" else values:
        interval = re.fullmatch(r"([0-9]{1,9})(?::([0-9]{1,9}))?", value)

        if not interval:
            return "visual"

        high = int(interval[1])
        low = high if interval[2] is None else int(interval[2])

        if low != expected or interval[2] is not None and high <= low:
            return "visual"

        expected = high + 1

    return "bit_ranges" if label == "Bits" else "byte_ranges"


def _range_method(table: TableContent) -> str:
    if table.columns not in (2, 4) or table.header_rows != (0,) or table.rows < 3:
        return "visual"

    cells = sorted(table.cells, key=lambda cell: (cell.row, cell.column))

    for cell in cells:
        if (
            cell.rowspan != 1 or cell.colspan != 1 or cell.value_state != "present"
            or cell.nested_table_ids or not cell.text or not cell.text.strip()
            or not cell.maps or not cell.fragments
            or any(not f.char_ids or not f.raw_text or f.rotation != 0 or f.role != "content" for f in cell.fragments)
        ):
            return "visual"

    names = tuple(reading(cell.text) for cell in cells[:table.columns])

    if names[0] in ("Offset", "Offsets", "Byte offset"):
        return _offsets(names, [reading(cell.text) for cell in cells[table.columns:]])

    if names not in (
        ("Bits", "Description"), ("Bits", "Definition"), ("Bytes", "Description"),
        ("Value", "Description"), ("Value", "Definition"), ("Bits", "Type", "Reset", "Description"),
    ):
        return "visual"

    body = cells[table.columns:]

    if not all(re.search("[A-Za-z]", cell.text) for cell in body[table.columns - 1::table.columns]):
        return "visual"

    return _sequence([reading(cell.text) for cell in body[::table.columns]], names[0])


def _proof(fragment: dict[str, JsonValue]) -> Fragment:
    if fragment.keys() != {"page", "bbox", "char_ids", "raw_text", "role", "rotation"}:
        raise ValueError

    box = fragment["bbox"]
    characters = fragment["char_ids"]
    rotation = fragment["rotation"]

    if (
        type(fragment["page"]) is not int or type(box) is not list or len(box) != 4
        or any(type(v) not in (int, float) for v in box)
        or type(characters) is not list or any(type(v) is not str for v in characters)
        or type(fragment["raw_text"]) is not str
        or fragment["role"] not in ("content", "caption", "evidence", "repeated_header")
        or rotation is not None and (type(rotation) is not int or rotation not in (0, 90, 180, 270))
    ):
        raise ValueError

    return Fragment(fragment["page"], tuple(box), tuple(characters), fragment["raw_text"], "evidence", rotation)


def _location(issue: Issue, candidate: dict[str, JsonValue]) -> tuple[int, Box]:
    source = candidate["fragments"]
    proof = issue.evidence["fragments"]
    first = _proof(source[0])

    if (
        issue.evidence.keys() != {"stage", "fragments", "candidates"} or issue.evidence["stage"] != "compose"
        or len(issue.evidence["candidates"]) != 1 or type(source) is not list or type(proof) is not list
        or source[0]["role"] != "evidence" or first.char_ids or first.raw_text or first.rotation is not None
        or any(item["role"] != "evidence" for item in proof)
    ):
        raise ValueError

    fragments = {_proof(item) for item in source}

    for cell in candidate["content"]["cells"]:
        fragments.update(_proof(item) for item in cell["fragments"])

    if (
        any(f.page != first.page for f in fragments) or len(proof) != len(fragments)
        or fragments != {_proof(item) for item in proof}
        or {(t["page"], tuple(t["bbox"])) for t in issue.targets} != {(f.page, f.bbox) for f in fragments}
    ):
        raise ValueError

    return first.page, first.bbox


def _header_values(table: TableContent) -> list[dict[str, JsonValue]]:
    rows = table.header_rows

    if (
        not rows or rows != tuple(range(len(rows))) or len(rows) >= table.rows
        or any(cell.value_state == "unread" for cell in table.cells)
    ):
        raise ValueError

    cells = sorted((cell for cell in table.cells if cell.row in rows), key=lambda cell: (cell.row, cell.column))

    for cell in cells:
        if (
            cell.row + cell.rowspan > len(rows) or cell.nested_table_ids or cell.value_state != "present"
            or not cell.text or not reading(cell.text) or not cell.maps or not cell.fragments
            or any(not f.char_ids or not f.raw_text or f.role != "content" for f in cell.fragments)
        ):
            raise ValueError

    if len({reading(cell.text) for cell in cells}) < 2:
        raise ValueError

    return json.loads(json.dumps([asdict(cell) for cell in cells], ensure_ascii=False, allow_nan=False))


def _same_columns(headers: list[dict[str, JsonValue]], other: list[dict[str, JsonValue]]) -> bool:
    if len(headers) != len(other):
        return False

    for left, right in zip(headers, other):
        if (
            any(type(right[key]) is not int or left[key] != right[key]
                for key in ("row", "column", "rowspan", "colspan"))
            or right["value_state"] != "present" or right["nested_table_ids"] != []
            or not right["maps"] or not right["fragments"] or reading(left["text"]) != reading(right["text"])
        ):
            return False

    return True


def _physical(
    element: Element,
    issue: Issue,
    headers: list[dict[str, JsonValue]],
    first: bool,
) -> tuple[int, Box]:
    candidate = issue.evidence["candidates"][0]
    content = candidate["content"]
    rows = content["header_rows"]
    page, box = _location(issue, candidate)

    if (
        candidate["kind"] != "table" or candidate["uncertain"] is not False
        or candidate["ownership"] != element.ownership or candidate["section_id"] != element.section_id
        or type(content["columns"]) is not int or content["columns"] != element.content.columns
        or type(content["rows"]) is not int or content["rows"] <= len(rows)
        or rows != list(element.content.header_rows) or any(type(row) is not int for row in rows)
        or not any(f.page == page and f.role == "evidence" and f.bbox == box for f in element.fragments)
    ):
        raise ValueError

    _verify_source(element, candidate, page, first)
    cells = [cell for cell in content["cells"] if cell["row"] in rows]

    if not _same_columns(headers, cells) or first and headers != cells:
        raise ValueError

    parts = [item for cell in cells for item in cell["fragments"]]

    if any(item["role"] != "content" or not item["char_ids"] or not item["raw_text"] for item in parts):
        raise ValueError

    repetitions = [replace(f, role="evidence") for f in element.fragments
                   if f.page == page and f.role == "repeated_header"]

    if repetitions != ([] if first else [_proof(item) for item in parts]):
        raise ValueError

    return page, box


def _target(element: Element, issues: list[Issue]) -> CheckTarget:
    table = element.content
    headers = _header_values(table)
    positions = tuple(_physical(element, issue, headers, i == 0) for i, issue in enumerate(issues))
    pages = {f.page for f in element.fragments}
    pages.update(f.page for cell in table.cells for f in cell.fragments)

    if [number for number, _ in positions] != sorted(pages) or bool(element.merge) != (len(pages) > 1):
        raise ValueError

    unit_id = "merge:" + element.id if element.merge else f"page:{positions[0][0]}"
    values = (str(len(table.header_rows)), *(reading(cell["text"]) for cell in headers))
    method = "visual" if element.merge else _range_method(table)

    return CheckTarget(unit_id, "TABLE_HEADER_CONFIRM", tuple(issue.id for issue in issues),
                       (element.id,), positions, values, method)


def header_checks(document: DocumentData) -> tuple[CheckTarget, ...]:
    """원문과 표 구조가 대응하는 경우에만 물리 지적 전체를 한 대상에 둔다."""
    by_source = defaultdict(list)

    for issue in document.issues:
        candidates = issue.evidence.get("candidates")

        if issue.code != "TABLE_HEADER_CONFIRM" or type(candidates) is not list:
            continue

        for candidate in candidates:
            if type(candidate) is dict and type(candidate.get("id")) is str:
                by_source[candidate["id"]].append(issue)

    origins = {e.id: e.merge.source_ids if e.merge else (e.id,) for e in document.elements}
    counts = Counter(key for keys in origins.values() for key in keys)
    sections = {s.id: s for s in document.sections}
    available = {p.number for p in document.pages if p.target and not p.failed}
    targets = []

    for element in document.elements:
        if (
            not isinstance(element.content, TableContent) or element.uncertain or element.ownership == "unresolved"
            or element.section_id and any(sections[k].uncertain for k in sections[element.section_id].path)
        ):
            continue

        keys = origins[element.id]

        if not keys or any(counts[key] != 1 or len(by_source[key]) != 1 for key in keys):
            continue

        try:
            target = _target(element, [by_source[key][0] for key in keys])
        except (AttributeError, IndexError, KeyError, TypeError, ValueError, OverflowError, RecursionError):
            continue

        if all(page in available for page, _ in target.locations):
            targets.append(target)

    return tuple(targets)


def _offsets(names: tuple[str, ...], values: list[str]) -> str:
    if (
        len(names) != 4 or names[0] not in ("Offset", "Offsets", "Byte offset") or names[1] != "Field"
        or names[2] not in ("Size (bytes)", "Size in bytes") or names[3] not in ("Description", "Value")
        or len(values) < 8 or len(values) % 4
    ):
        return "visual"

    start = 0

    for index in range(0, len(values), 4):
        offset, field, size, value = values[index:index + 4]

        if (
            not re.fullmatch("[0-9]{1,9}", offset) or not re.fullmatch("[0-9]{1,9}", size)
            or not re.search("[A-Za-z]", field) or not value or not int(size) or int(offset) != start
        ):
            return "visual"

        start += int(size)

    return "byte_offsets"


def _cell_maps(cell: Cell) -> None:
    if (
        cell.text is None or cell.value_state == "unread"
        or bool(cell.text) != (cell.value_state == "present")
        or len(set(cell.nested_table_ids)) != len(cell.nested_table_ids)
    ):
        raise ValueError

    end = 0
    used = defaultdict(set)

    for item in cell.maps:
        if item.field != "text" or item.start != end or not end < item.end <= len(cell.text):
            raise ValueError

        text = cell.text[end:item.end]
        end = item.end
        key, start, stop = item.fragment, item.raw_start, item.raw_end

        if item.inserted:
            if text != " " or (key, start, stop) != (None, None, None):
                raise ValueError

            continue

        if key is None or not 0 <= key < len(cell.fragments) or start is None or stop is None:
            raise ValueError

        raw = cell.fragments[key].raw_text

        if not 0 <= start < stop <= len(raw) or raw[start:stop] != text or used[key].intersection(range(start, stop)):
            raise ValueError

        used[key].update(range(start, stop))

    if end != len(cell.text):
        raise ValueError


def _grid(table: TableContent, current: TableContent, page: int) -> None:
    if not 0 < table.rows <= current.rows or table.columns != current.columns:
        raise ValueError

    positions = [0] * table.columns
    previous = (-1, -1)
    children = {key for cell in current.cells for key in cell.nested_table_ids}

    for cell in table.cells:
        if (
            (cell.row, cell.column) <= previous or cell.row < 0 or cell.column < 0
            or cell.rowspan < 1 or cell.colspan < 1
            or cell.row + cell.rowspan > table.rows or cell.column + cell.colspan > table.columns
            or not children.issuperset(cell.nested_table_ids)
        ):
            raise ValueError

        previous = cell.row, cell.column
        _cell_maps(cell)

        for column in range(cell.column, cell.column + cell.colspan):
            if positions[column] != cell.row:
                raise ValueError

            positions[column] = cell.row + cell.rowspan

    if any(position != table.rows for position in positions):
        raise ValueError

    source = Counter(f for cell in table.cells if cell.row not in table.header_rows for f in cell.fragments)
    result = Counter(f for cell in current.cells if cell.row not in current.header_rows
                     for f in cell.fragments if f.page == page)

    if source != result:
        raise ValueError


def _verify_source(element: Element, candidate: dict[str, JsonValue], page: int, first: bool) -> None:
    keys = {"id", "kind", "section_id", "ownership", "fragments", "caption", "content", "uncertain"}

    if candidate.keys() != keys:
        raise ValueError

    if element.merge is None:
        current = asdict(element)
        encoder = json.JSONEncoder(ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)

        if encoder.encode(candidate) != encoder.encode({key: current[key] for key in keys}):
            raise ValueError

        return

    schemas = {}
    caption = _restore(candidate["caption"], TextContent | None, schemas)
    fragments = _restore(candidate["fragments"], tuple[Fragment, ...], schemas)

    if first and element.caption != caption:
        raise ValueError

    if not first:
        fragments = tuple(replace(f, role="evidence") if f.role == "caption" else f for f in fragments)

    current = tuple(f for f in element.fragments if f.page == page and f.role != "repeated_header")

    if fragments != current:
        raise ValueError

    _grid(_restore(candidate["content"], TableContent, schemas), element.content, page)
