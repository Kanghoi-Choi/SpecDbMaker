"""닫힌 문서 자료의 구조·원문 대응과 현재 미확정 상태를 검사한다."""

from __future__ import annotations

import hashlib
import json
import math
import re
from bisect import bisect_left
from dataclasses import asdict, fields, is_dataclass, replace
from types import UnionType
from typing import Literal, TypeAliasType, Union, get_args, get_origin, get_type_hints

from spec_parser.types import (
    Cell, DocumentData, Element, FigureContent, Fragment, Issue, JsonValue, Section,
    StructureError, TableContent, TextContent,
)


def _check_json(value: object, location: str, ancestors: frozenset[int]) -> None:
    """조상 경로만 검사해 순환은 거부하고 형제 사이의 자료 공유는 허용한다."""

    stack = [(value, location, ancestors)]

    while stack:
        item, path, parents = stack.pop()
        kind = type(item)

        if item is None or kind is bool or kind is int or kind is str or kind is float and math.isfinite(item):
            continue

        if id(item) in parents:
            raise StructureError("INTEGRITY", {"path": path, "reason": "TYPE"})

        branch = parents | {id(item)}

        if kind is list:
            for i in range(len(item) - 1, -1, -1):
                stack.append((item[i], f"{path}[{i}]", branch))
        elif kind is dict and all(type(key) is str for key in item):
            for key in sorted(item, reverse=True):
                stack.append((item[key], f"{path}.{key}", branch))
        else:
            raise StructureError("INTEGRITY", {"path": path, "reason": "TYPE"})


def check_document(document: DocumentData) -> tuple[Issue, ...]:
    """검사 순서의 첫 무결성 오류 또는 새 미확정 지적만 반환한다."""

    # 필드 타입을 먼저 검사하여 뒤 단계의 값 접근이 우연한 예외가 되지 않게 한다.
    pending = [(document, DocumentData, "document", frozenset())]
    annotations = {}
    types = {}
    located = []

    while pending:
        value, expected, location, ancestors = pending.pop()

        if expected is JsonValue:
            _check_json(value, location, ancestors)
            continue

        if (expected is str and type(value) is str and location not in ("doc_id", "spec.name", "spec.version")
                or expected is int and type(value) is int or expected is bool and type(value) is bool):
            continue

        while isinstance(expected, TypeAliasType):
            expected = expected.__value__

        if expected not in types:
            types[expected] = (get_origin(expected), get_args(expected))

        origin, arguments = types[expected]

        if origin in (Union, UnionType):
            selected = None

            for option in arguments:
                candidate = option

                while isinstance(candidate, TypeAliasType):
                    candidate = candidate.__value__

                candidate_origin = get_origin(candidate)

                if (
                    candidate is type(None) and value is None
                    or candidate in (str, bool, int, float) and (
                        type(value) is candidate
                        or candidate is float and type(value) is int
                    )
                    or candidate_origin in (list, tuple, dict) and type(value) is candidate_origin
                    or candidate_origin is Literal and any(
                        type(value) is type(option_value) and value == option_value
                        for option_value in get_args(candidate)
                    )
                    or is_dataclass(candidate) and type(value) is candidate
                ):
                    selected = candidate
                    break

            if selected is None:
                raise StructureError("INTEGRITY", {"path": location, "reason": "TYPE"})

            pending.append((value, selected, location, ancestors))
            continue

        valid = True
        children = []

        if origin is Literal:
            valid = any(type(value) is type(option) and value == option for option in arguments)
        elif expected in (str, bool, int, float, type(None)):
            valid = type(value) is expected or expected is float and type(value) is int

            if valid and location == "doc_id":
                valid = re.fullmatch(r"[0-9a-f]{64}", value) is not None

            if valid and location in ("spec.name", "spec.version"):
                valid = bool(value.strip())

            if valid and expected is float:
                try:
                    valid = math.isfinite(value)
                except OverflowError:
                    valid = False
        elif origin in (tuple, list):
            valid = type(value) is origin

            if valid:
                if origin is tuple and not (len(arguments) == 2 and arguments[1] is Ellipsis):
                    valid = len(value) == len(arguments)
                    item_types = arguments
                else:
                    item_types = (arguments[0],) * len(value)

                if valid:
                    children = [(item, item_type, f"{location}[{index}]")
                                for index, (item, item_type) in enumerate(zip(value, item_types))]
        elif origin is dict:
            valid = type(value) is dict and all(type(key) is str for key in value)

            if valid:
                children = [(value[key], arguments[1], f"{location}.{key}") for key in sorted(value)]
        elif is_dataclass(expected):
            valid = type(value) is expected

            if valid:
                located.append((location, value))

                if expected not in annotations:
                    hints = get_type_hints(expected)
                    names = sorted(field.name for field in fields(value))

                    if expected is DocumentData:
                        sections = ("pages", "sections", "elements", "asset_requests", "issues")
                        names = sorted(set(names) - set(sections)) + list(sections)

                    annotations[expected] = tuple((key, hints[key]) for key in names)

                for name, child_type in annotations[expected]:
                    if expected is Fragment and name == "rotation" and not value.char_ids:
                        child_type = type(None)

                    if expected is TextContent and name == "marker":
                        element_index = int(location.split("[", 1)[1].split("]", 1)[0])

                        if location.endswith(".caption") or document.elements[element_index].kind in ("paragraph", "math"):
                            child_type = type(None)

                    if expected is Element and name == "content":
                        child_type = {
                            "paragraph": TextContent, "list": TextContent,
                            "footnote": TextContent, "math": TextContent,
                            "figure": FigureContent, "table": TableContent,
                        }.get(value.kind, child_type) if isinstance(value.kind, str) else child_type

                    child_path = name if expected is DocumentData else f"{location}.{name}"
                    children.append((getattr(value, name), child_type, child_path))
        else:
            valid = False

        if not valid or children and id(value) in ancestors:
            raise StructureError("INTEGRITY", {"path": location, "reason": "TYPE"})

        if not children:
            continue

        child_ancestors = ancestors | {id(value)}
        pending.extend((item, item_type, item_path, child_ancestors)
                       for item, item_type, item_path in reversed(children))

    # 타입 검사 뒤 원문 순서를 검사하며 입력 배열을 자동 정렬하지 않는다.
    section_positions = [(section.anchor.page, section.anchor.bbox[1], section.anchor.bbox[0])
                         for section in document.sections]

    if section_positions != sorted(section_positions):
        raise StructureError("INTEGRITY", {"path": "sections", "reason": "TYPE"})

    element_positions = [(element.fragments[0].page, element.fragments[0].bbox[1],
                          element.fragments[0].bbox[0], element.id)
                         for element in document.elements if element.fragments]

    if element_positions != sorted(element_positions):
        raise StructureError("INTEGRITY", {"path": "elements", "reason": "TYPE"})

    # 페이지 형상과 모든 원문 조각의 가시 영역을 확인한다.
    if not document.pages:
        raise StructureError("INTEGRITY", {"path": "pages", "reason": "PAGE"})

    pages = {}

    for index, page in enumerate(document.pages):
        if page.number != index + 1:
            raise StructureError("INTEGRITY", {"path": f"pages[{index}].number", "reason": "PAGE"})

        if not (page.width > 0 and page.height > 0) and not (
            page.failed and page.width == page.height == 0
        ):
            raise StructureError("INTEGRITY", {"path": f"pages[{index}].width", "reason": "PAGE"})

        pages[page.number] = page

    for location, fragment in located:
        if not isinstance(fragment, Fragment):
            continue

        if fragment.page not in pages:
            raise StructureError("INTEGRITY", {"path": f"{location}.page", "reason": "PAGE"})

        page = pages[fragment.page]
        left, top, right, bottom = fragment.bbox

        if not (0 <= left < right <= page.width and 0 <= top < bottom <= page.height):
            raise StructureError("INTEGRITY", {"path": f"{location}.bbox", "reason": "PAGE"})

    section_by_id = {}
    element_by_id = {}
    request_by_id = {}

    for objects, result, prefix, allowed in (
        (document.sections, section_by_id, "sections", ("section", "manual")),
        (document.elements, element_by_id, "elements", ("element", "merged", "manual")),
        (document.asset_requests, request_by_id, "asset_requests", ()),
    ):
        for index, item in enumerate(objects):
            field = "asset_id" if prefix == "asset_requests" else "id"
            identifier = getattr(item, field)

            if not identifier or identifier in result or (
                allowed and not re.fullmatch("(?:" + "|".join(allowed) + r"):[0-9a-f]{64}", identifier)
            ) or prefix == "elements" and identifier in section_by_id:
                raise StructureError("INTEGRITY", {"path": f"{prefix}[{index}].{field}", "reason": "ID"})

            result[identifier] = item

    # 부모 존재 → 순환 → 번호·경로 관계 순으로 검사한다.
    numbers = {}

    for section in document.sections:
        numbers.setdefault(section.number, []).append(section)

    for index, section in enumerate(document.sections):
        if section.parent_id is not None and section.parent_id not in section_by_id:
            raise StructureError("INTEGRITY", {"path": f"sections[{index}].parent_id", "reason": "SECTION_PARENT"})

    for index, section in enumerate(document.sections):
        visited = set()
        current = section

        while current is not None:
            if current.id in visited:
                raise StructureError("INTEGRITY", {"path": f"sections[{index}].parent_id", "reason": "SECTION_CYCLE"})

            visited.add(current.id)
            current = section_by_id.get(current.parent_id)

    for index, section in enumerate(document.sections):
        parent = section_by_id.get(section.parent_id)
        parent_number = section.number.rsplit(".", 1)[0] if "." in section.number else None

        if (
            not section.number or not section.title
            or section.parent_id is not None and parent is None
            or parent is not None and parent.number != parent_number
            or parent is None and parent_number is not None and not section.uncertain
            or len(numbers[section.number]) > 1 and not all(s.uncertain for s in numbers[section.number])
        ):
            raise StructureError("INTEGRITY", {"path": f"sections[{index}].parent_id", "reason": "SECTION_PARENT"})

    for index, section in enumerate(document.sections):
        parent = section_by_id.get(section.parent_id)
        expected_path = (() if parent is None else parent.path) + (section.id,)

        if section.path != expected_path:
            raise StructureError("INTEGRITY", {"path": f"sections[{index}].path", "reason": "SECTION_PARENT"})

    for index, element in enumerate(document.elements):
        section = section_by_id.get(element.section_id)

        if (
            element.ownership == "section" and (section is None or section.scope == "ancestor")
            or element.ownership != "section" and element.section_id is not None
            or element.ownership == "unresolved" and not element.uncertain
            or element.ownership == "frontmatter" and not document.scope.include_frontmatter
        ):
            raise StructureError("INTEGRITY", {"path": f"elements[{index}].ownership", "reason": "OWNERSHIP"})

        if section is not None:
            target = document.scope.target_prefixes is None or any(
                section.number == p or section.number.startswith(p + ".")
                for p in document.scope.target_prefixes
            )
            auxiliary = any(section.number == p or section.number.startswith(p + ".")
                            for p in document.scope.auxiliary_prefixes)
            expected_role = "target" if target else "auxiliary" if auxiliary else None

            if expected_role != element.role or expected_role != section.scope:
                raise StructureError("INTEGRITY", {"path": f"elements[{index}].role", "reason": "OWNERSHIP"})

    # 각 소유 객체의 문자열 전체를 검사하며 실제 출력 근거를 별도로 모은다.
    owners = []
    content_owners = {}
    caption_owners = {}
    output_sources = []
    evidence_fragments = [fragment for _, fragment in located if isinstance(fragment, Fragment)
                          and fragment.role in ("evidence", "repeated_header")]
    nested_descendants = {}

    for element in document.elements:
        descendants = set()
        pending_ids = [element.id]

        while pending_ids:
            parent = element_by_id.get(pending_ids.pop())

            if parent is None or not isinstance(parent.content, TableContent):
                continue

            for cell in parent.content.cells:
                for child_id in cell.nested_table_ids:
                    if child_id not in descendants:
                        descendants.add(child_id)
                        pending_ids.append(child_id)

        nested_descendants[element.id] = descendants

    for index, element in enumerate(document.elements):
        texts = {}

        if isinstance(element.content, TextContent):
            texts["text"] = element.content.text

        if element.caption is not None:
            texts["caption.text"] = element.caption.text

        owners.append((f"elements[{index}]", element.id, element.fragments, element.maps, texts))

        if isinstance(element.content, TableContent):
            for cell_index, cell in enumerate(element.content.cells):
                owners.append((
                    f"elements[{index}].content.cells[{cell_index}]", element.id,
                    cell.fragments, cell.maps, {} if cell.text is None else {"text": cell.text},
                ))

    # 한 요소의 원문 오류보다 다른 요소의 누락·겹침을 먼저 보고한다.
    for reason in ("MAP_GAP", "MAP_OVERLAP"):
        for location, owner_id, fragments, maps, texts in owners:
            for field, text in texts.items():
                end = 0

                for map_index, mapping in sorted(
                    ((index, mapping) for index, mapping in enumerate(maps) if mapping.field == field),
                    key=lambda pair: (pair[1].start, pair[1].end),
                ):
                    if reason == "MAP_GAP" and mapping.start > end or (
                        reason == "MAP_OVERLAP" and mapping.start < end
                    ):
                        raise StructureError("INTEGRITY", {
                            "path": f"{location}.maps[{map_index}]", "reason": reason,
                        })

                    end = max(end, mapping.end)

                if reason == "MAP_GAP" and end < len(text):
                    raise StructureError("INTEGRITY", {"path": f"{location}.maps", "reason": reason})

    for location, owner_id, fragments, maps, texts in owners:
        sorted_maps = sorted(enumerate(maps), key=lambda pair: (pair[1].field, pair[1].start, pair[1].end))
        positions = {field: 0 for field in texts}

        for map_index, mapping in sorted_maps:
            map_path = f"{location}.maps[{map_index}]"

            if mapping.field not in texts:
                raise StructureError("INTEGRITY", {"path": map_path, "reason": "MAP_SOURCE"})

            text = texts[mapping.field]
            previous_end = positions[mapping.field]

            if mapping.start > previous_end:
                raise StructureError("INTEGRITY", {"path": map_path, "reason": "MAP_GAP"})

            if mapping.start < previous_end:
                raise StructureError("INTEGRITY", {"path": map_path, "reason": "MAP_OVERLAP"})

            if not 0 <= mapping.start < mapping.end <= len(text):
                raise StructureError("INTEGRITY", {"path": map_path, "reason": "MAP_SOURCE"})

            output = text[mapping.start:mapping.end]

            if mapping.inserted:
                if output != " " or any(v is not None for v in (
                    mapping.fragment, mapping.raw_start, mapping.raw_end,
                )):
                    raise StructureError("INTEGRITY", {"path": map_path, "reason": "MAP_SOURCE"})
            else:
                if (
                    mapping.fragment is None or not 0 <= mapping.fragment < len(fragments)
                    or mapping.raw_start is None or mapping.raw_end is None
                ):
                    raise StructureError("INTEGRITY", {"path": map_path, "reason": "MAP_SOURCE"})

                fragment = fragments[mapping.fragment]

                if not 0 <= mapping.raw_start < mapping.raw_end <= len(fragment.raw_text) or (
                    output != fragment.raw_text[mapping.raw_start:mapping.raw_end]
                ):
                    raise StructureError("INTEGRITY", {"path": map_path, "reason": "MAP_SOURCE"})

                output_sources.append((location, owner_id, mapping.field, fragment, mapping))

                if mapping.field == "caption.text" and fragment.role == "caption":
                    for char_id in fragment.char_ids:
                        caption_owners.setdefault(char_id, set()).add(owner_id)

            positions[mapping.field] = mapping.end

        if any(positions[field] != len(text) for field, text in texts.items()):
            raise StructureError("INTEGRITY", {"path": f"{location}.maps", "reason": "MAP_GAP"})

        for fragment_index, fragment in enumerate(fragments):
            output_field = "caption.text" if fragment.role == "caption" else "text"

            if fragment.role not in ("content", "caption") or output_field not in texts:
                continue

            covered = set()

            for mapping in maps:
                if not mapping.inserted and mapping.fragment == fragment_index:
                    covered.update(range(mapping.raw_start, mapping.raw_end))

            for evidence_fragment in evidence_fragments:
                if evidence_fragment.page != fragment.page or not evidence_fragment.char_ids or (
                    not set(evidence_fragment.char_ids) <= set(fragment.char_ids)
                ):
                    continue

                if evidence_fragment.char_ids == fragment.char_ids and evidence_fragment.raw_text == fragment.raw_text:
                    covered.update(range(len(fragment.raw_text)))
                elif evidence_fragment.raw_text:
                    start = fragment.raw_text.find(evidence_fragment.raw_text)

                    if start >= 0 and fragment.raw_text.find(evidence_fragment.raw_text, start + 1) < 0:
                        covered.update(range(start, start + len(evidence_fragment.raw_text)))

            if len(covered) != len(fragment.raw_text):
                raise StructureError("INTEGRITY", {
                    "path": f"{location}.fragments[{fragment_index}]", "reason": "MAP_SOURCE",
                })

        for fragment in fragments:
            if fragment.role == "content":
                for char_id in fragment.char_ids:
                    content_owners.setdefault(char_id, set()).add(owner_id)

    for location, fragment in located:
        if isinstance(fragment, Fragment) and (
            len(set(fragment.char_ids)) != len(fragment.char_ids)
            or any(not char_id for char_id in fragment.char_ids)
        ):
            raise StructureError("INTEGRITY", {"path": f"{location}.char_ids", "reason": "CONTENT_DUPLICATE"})

    for char_id, owner_ids in content_owners.items():
        unrelated = any(
            left != right and right not in nested_descendants[left] and left not in nested_descendants[right]
            for left in owner_ids for right in owner_ids
        )

        if unrelated or char_id in caption_owners:
            raise StructureError("INTEGRITY", {"path": "elements", "reason": "CONTENT_DUPLICATE"})

    if any(len(owner_ids) > 1 for owner_ids in caption_owners.values()):
        raise StructureError("INTEGRITY", {"path": "elements", "reason": "CONTENT_DUPLICATE"})

    output_by_character = {}
    output_intervals = {}

    for location, owner_id, field, fragment, mapping in output_sources:
        if not fragment.char_ids:
            continue

        # 같은 원문 조각의 문자 소유는 한 번, 각 출력의 원문 구간은 순서대로 검사한다.
        group = (location, field, fragment.char_ids)

        if group not in output_intervals:
            for char_id in fragment.char_ids:
                if char_id in output_by_character and output_by_character[char_id] != group:
                    raise StructureError("INTEGRITY", {"path": f"{location}.maps", "reason": "CONTENT_DUPLICATE"})

                output_by_character[char_id] = group

            output_intervals[group] = []

        intervals = output_intervals[group]
        interval = (mapping.raw_start, mapping.raw_end)
        position = bisect_left(intervals, interval)

        if position > 0 and intervals[position - 1][1] > mapping.raw_start or (
            position < len(intervals) and intervals[position][0] < mapping.raw_end
        ):
            raise StructureError("INTEGRITY", {"path": f"{location}.maps", "reason": "CONTENT_DUPLICATE"})

        intervals.insert(position, interval)

    # 모든 표의 범위 오류를 겹침·누락·값 오류보다 먼저 확정한다.
    for index, element in enumerate(document.elements):
        if not isinstance(element.content, TableContent):
            continue

        table = element.content
        location = f"elements[{index}].content"

        if table.rows <= 0 or table.columns <= 0 or (
            table.header_rows != tuple(sorted(set(table.header_rows)))
            or any(row < 0 or row >= table.rows for row in table.header_rows)
        ):
            raise StructureError("INTEGRITY", {"path": location, "reason": "CELL_BOUNDS"})

        for cell_index, cell in enumerate(table.cells):
            if (
                cell.row < 0 or cell.column < 0 or cell.rowspan < 1 or cell.colspan < 1
                or cell.row + cell.rowspan > table.rows or cell.column + cell.colspan > table.columns
            ):
                raise StructureError("INTEGRITY", {
                    "path": f"{location}.cells[{cell_index}]", "reason": "CELL_BOUNDS",
                })

    # 셀의 작은 격자 칸마다 소유자를 하나씩 확정한다.
    cell_errors = []

    for index, element in enumerate(document.elements):
        if not isinstance(element.content, TableContent):
            continue

        table = element.content
        location = f"elements[{index}].content"

        if table.rows <= 0 or table.columns <= 0 or (
            table.header_rows != tuple(sorted(set(table.header_rows)))
            or any(row < 0 or row >= table.rows for row in table.header_rows)
        ):
            raise StructureError("INTEGRITY", {"path": location, "reason": "CELL_BOUNDS"})

        occupied = set()

        for cell_index, cell in enumerate(table.cells):
            cell_path = f"{location}.cells[{cell_index}]"

            if (
                cell.row < 0 or cell.column < 0 or cell.rowspan < 1 or cell.colspan < 1
                or cell.row + cell.rowspan > table.rows or cell.column + cell.colspan > table.columns
            ):
                raise StructureError("INTEGRITY", {"path": cell_path, "reason": "CELL_BOUNDS"})

            for row in range(cell.row, cell.row + cell.rowspan):
                for column in range(cell.column, cell.column + cell.colspan):
                    if (row, column) in occupied:
                        cell_errors.append((0, cell_path, "CELL_OVERLAP"))

                    occupied.add((row, column))

        if len(occupied) != table.rows * table.columns:
            cell_errors.append((1, f"{location}.cells", "CELL_GAP"))

        for cell_index, cell in enumerate(table.cells):
            if (
                cell.value_state == "empty" and cell.text != ""
                or cell.value_state == "present" and not cell.text
                or cell.value_state == "unread" and (cell.text is not None or cell.maps)
            ):
                cell_errors.append((2, f"{location}.cells[{cell_index}]", "CELL_VALUE"))

    if cell_errors:
        _, location, reason = min(cell_errors, key=lambda error: error[0])
        raise StructureError("INTEGRITY", {"path": location, "reason": reason})

    nested_parent = {}
    nested_edges = {element.id: [] for element in document.elements}

    for index, element in enumerate(document.elements):
        if not isinstance(element.content, TableContent):
            continue

        for cell_index, cell in enumerate(element.content.cells):
            for child_id in cell.nested_table_ids:
                child = element_by_id.get(child_id)

                if (
                    child is None or child.kind != "table"
                    or child.section_id != element.section_id or child.ownership != element.ownership
                    or child_id in nested_parent
                ):
                    raise StructureError("INTEGRITY", {
                        "path": f"elements[{index}].content.cells[{cell_index}].nested_table_ids",
                        "reason": "NESTED_REF",
                    })

                nested_parent[child_id] = element.id
                nested_edges[element.id].append(child_id)

    for index, element in enumerate(document.elements):
        stack = [(element.id, frozenset())]

        while stack:
            identifier, parents = stack.pop()

            if identifier in parents:
                raise StructureError("INTEGRITY", {"path": f"elements[{index}]", "reason": "NESTED_CYCLE"})

            stack.extend((child, parents | {identifier}) for child in nested_edges[identifier])

    for index, element in enumerate(document.elements):
        if any(target == element.id or target not in element_by_id for target in element.related_ids):
            raise StructureError("INTEGRITY", {"path": f"elements[{index}].related_ids", "reason": "RELATED_REF"})

    referenced_assets = set()

    for index, element in enumerate(document.elements):
        if not isinstance(element.content, FigureContent):
            continue

        for asset_id in element.content.assets:
            request = request_by_id.get(asset_id)

            if request is None or not any(
                fragment.page == request.page and fragment.bbox == request.bbox
                and fragment.role != "caption" for fragment in element.fragments
            ):
                raise StructureError("INTEGRITY", {"path": f"elements[{index}].content.assets", "reason": "ASSET_REF"})

            referenced_assets.add(asset_id)

    for index, request in enumerate(document.asset_requests):
        page = pages.get(request.page)
        left, top, right, bottom = request.bbox

        if (
            request.asset_id not in referenced_assets or page is None
            or not request.formats or len(set(request.formats)) != len(request.formats)
            or not (0 <= left < right <= page.width and 0 <= top < bottom <= page.height)
        ):
            raise StructureError("INTEGRITY", {"path": f"asset_requests[{index}]", "reason": "ASSET_REF"})

    issue_by_id = {}
    current_ids = set(section_by_id) | set(element_by_id) | set(request_by_id) | {document.doc_id}

    for index, issue in enumerate(document.issues):
        location = f"issues[{index}]"
        target_bytes = [json.dumps(target, ensure_ascii=False, sort_keys=True,
                                   separators=(",", ":"), allow_nan=False).encode("utf-8")
                        for target in issue.targets]
        issue_id = hashlib.sha256(json.dumps(
            {"code": issue.code, "targets": issue.targets, "evidence": issue.evidence},
            ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False,
        ).encode("utf-8")).hexdigest()

        if (
            issue.id != issue_id or not issue.code or not issue.message
            or target_bytes != sorted(set(target_bytes))
            or issue.id in issue_by_id and issue_by_id[issue.id] != issue
        ):
            raise StructureError("INTEGRITY", {"path": location, "reason": "ISSUE"})

        deleted_reference = False
        has_original_location = False

        for target in issue.targets:
            if set(target) not in ({"id"}, {"page", "bbox"}, {"id", "row", "column"}):
                raise StructureError("INTEGRITY", {"path": f"{location}.targets", "reason": "ISSUE"})

            if "id" in target and (not isinstance(target["id"], str) or not target["id"]):
                raise StructureError("INTEGRITY", {"path": f"{location}.targets", "reason": "ISSUE"})

            if "id" in target and target["id"] not in current_ids:
                deleted_reference = True

            if "page" in target:
                if type(target["page"]) is not int or target["page"] not in pages:
                    raise StructureError("INTEGRITY", {"path": f"{location}.targets", "reason": "ISSUE"})

                box = target["bbox"]
                page = pages[target["page"]]
                has_original_location = True

                if box is not None and (
                    type(box) is not list or len(box) != 4
                    or any(type(v) not in (int, float) for v in box)
                    or not (0 <= box[0] < box[2] <= page.width and 0 <= box[1] < box[3] <= page.height)
                ):
                    raise StructureError("INTEGRITY", {"path": f"{location}.targets", "reason": "ISSUE"})

            if "row" in target and any(type(target[k]) is not int or target[k] < 0 for k in ("row", "column")):
                raise StructureError("INTEGRITY", {"path": f"{location}.targets", "reason": "ISSUE"})

        evidence_pending = [(issue.evidence, f"{location}.evidence")]

        while evidence_pending:
            value, evidence_path = evidence_pending.pop()

            if isinstance(value, dict):
                if "page" in value and value["page"] is not None:
                    if type(value["page"]) is not int or value["page"] not in pages:
                        raise StructureError("INTEGRITY", {"path": f"{evidence_path}.page", "reason": "ISSUE"})

                    if "bbox" in value:
                        has_original_location = True
                        box = value["bbox"]
                        page = pages[value["page"]]

                        if box is not None and (
                            type(box) is not list or len(box) != 4
                            or any(type(v) not in (int, float) for v in box)
                            or not (0 <= box[0] < box[2] <= page.width and 0 <= box[1] < box[3] <= page.height)
                        ):
                            raise StructureError("INTEGRITY", {"path": f"{evidence_path}.bbox", "reason": "ISSUE"})

                evidence_pending.extend((value[key], f"{evidence_path}.{key}") for key in reversed(sorted(value)))
            elif isinstance(value, list):
                evidence_pending.extend((value[j], f"{evidence_path}[{j}]") for j in reversed(range(len(value))))

        if deleted_reference and not has_original_location:
            raise StructureError("INTEGRITY", {"path": f"{location}.evidence", "reason": "ISSUE"})

        issue_by_id[issue.id] = issue

    # 기존 지적을 수정하지 않고 현재 미확정 필드별 근거를 새로 만든다.
    findings = []

    for page in document.pages:
        if page.failed:
            findings.append(({"page": page.number, "bbox": None}, "page.failed", True, (),
                             "페이지 추출이 완료되지 않았습니다."))

    for section in document.sections:
        if section.uncertain:
            findings.append(({"id": section.id}, "section.uncertain", True, (section.anchor,),
                             "섹션의 구조가 확정되지 않았습니다."))

    for element in document.elements:
        if element.uncertain:
            findings.append(({"id": element.id}, "element.uncertain", True, element.fragments,
                             "요소의 구조가 확정되지 않았습니다."))

        if element.ownership == "unresolved":
            findings.append(({"id": element.id}, "element.ownership", "unresolved", element.fragments,
                             "요소의 소속이 확정되지 않았습니다."))

        if isinstance(element.content, TableContent):
            for cell in element.content.cells:
                if cell.value_state == "unread":
                    findings.append((
                        {"id": element.id, "row": cell.row, "column": cell.column},
                        "cell.value_state", "unread", cell.fragments or element.fragments,
                        "표 셀의 내용을 읽지 못했습니다.",
                    ))

    result = {}

    for target, field, value, fragments, message in findings:
        fragment_bytes = {json.dumps(
            asdict(replace(fragment, role="evidence")), ensure_ascii=False, sort_keys=True,
            separators=(",", ":"), allow_nan=False,
        ).encode("utf-8") for fragment in fragments}
        evidence = {"field": field, "value": value,
                    "fragments": [json.loads(data) for data in sorted(fragment_bytes)]}
        targets = (target,)
        issue_id = hashlib.sha256(json.dumps(
            {"code": "UNRESOLVED_STRUCTURE", "targets": targets, "evidence": evidence},
            ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False,
        ).encode("utf-8")).hexdigest()
        issue = Issue(issue_id, "UNRESOLVED_STRUCTURE", targets, message, evidence)

        if issue_id in result and result[issue_id] != issue:
            raise StructureError("INTEGRITY", {"path": "issues", "reason": "ISSUE"})

        result[issue_id] = issue

    return tuple(result[identifier] for identifier in sorted(result))
