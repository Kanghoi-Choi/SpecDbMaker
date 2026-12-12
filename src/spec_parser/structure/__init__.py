"""등록 규격의 문서 구성과 무결성 검사를 공개한다."""

from __future__ import annotations

import hashlib
import json
import math
import re
from dataclasses import fields, is_dataclass
from types import UnionType
from typing import Literal, TypeAliasType, Union, get_args, get_origin, get_type_hints

from spec_parser.structure.parsers import resolve_profile, select_parser
from spec_parser.structure.validate import check_document
from spec_parser.types import DocumentData, DocumentSpec, Issue, ScopePolicy, SourceDocument, StructureError


def validate_document(document: DocumentData) -> tuple[Issue, ...]:
    return check_document(document)


def parse_document(source: SourceDocument, spec: DocumentSpec, scope: ScopePolicy) -> DocumentData:
    """입력 계약을 확인하고 선택한 파서의 결과를 그대로 전달한다."""
    pending = [(scope, ScopePolicy, frozenset()), (spec, DocumentSpec, frozenset()),
               (source, SourceDocument, frozenset())]
    annotations = {}

    while pending:
        value, expected, ancestors = pending.pop()

        while isinstance(expected, TypeAliasType):
            expected = expected.__value__

        origin, arguments = get_origin(expected), get_args(expected)

        if origin in (Union, UnionType):
            selected = None

            for option in arguments:
                while isinstance(option, TypeAliasType):
                    option = option.__value__

                option_origin = get_origin(option)

                if option is type(None) and value is None or option in (str, bool, int, float) and (
                    type(value) is option or option is float and type(value) is int
                ) or option_origin in (list, tuple, dict) and type(value) is option_origin or (
                    option_origin is Literal and any(type(value) is type(item) and value == item for item in get_args(option))
                ):
                    selected = option
                    break

            if selected is None:
                raise StructureError("INVALID_INPUT", {})

            pending.append((value, selected, ancestors))
            continue

        valid = True
        children = []

        if origin is Literal:
            valid = any(type(value) is type(item) and value == item for item in arguments)
        elif expected in (str, bool, int, float, bytes, type(None)):
            valid = type(value) is expected or expected is float and type(value) is int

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
                    children = list(zip(value, item_types))
        elif origin is dict:
            valid = type(value) is dict and all(type(key) is str for key in value)

            if valid:
                children = [(value[key], arguments[1]) for key in sorted(value)]
        elif is_dataclass(expected):
            valid = type(value) is expected

            if valid:
                if expected not in annotations:
                    annotations[expected] = get_type_hints(expected)

                children = [(getattr(value, field.name), annotations[expected][field.name]) for field in fields(value)]
        else:
            valid = False

        if not valid or children and id(value) in ancestors:
            raise StructureError("INVALID_INPUT", {})

        pending.extend((item, item_type, ancestors | {id(value)}) for item, item_type in reversed(children))

    if not source.source_bytes or source.sha256 != hashlib.sha256(source.source_bytes).hexdigest() or not source.pages or (
        not spec.name.strip() or not spec.version.strip()
        or any(not prefix for prefix in (scope.target_prefixes or ()) + scope.auxiliary_prefixes)
    ):
        raise StructureError("INVALID_INPUT", {})

    char_ids = set()

    for index, page in enumerate(source.pages):
        if page.number != index + 1 or not (page.width > 0 and page.height > 0 or page.failed and page.width == page.height == 0) or (
            page.failed and any((page.chars, page.edges, page.images, page.tables))
        ):
            raise StructureError("INVALID_INPUT", {})

        boxes = [(char.bbox, False) for char in page.chars] + [(image.bbox, False) for image in page.images]
        boxes += [(table.bbox, False) for table in page.tables]
        boxes += [(cell, False) for table in page.tables for cell in table.cells if cell is not None]
        boxes += [(edge.bbox, True) for edge in page.edges]

        for box, is_edge in boxes:
            left, top, right, bottom = box

            if not (0 <= left <= right <= page.width and 0 <= top <= bottom <= page.height) or (
                left == right and top == bottom or not is_edge and (left == right or top == bottom)
            ):
                raise StructureError("INVALID_INPUT", {})

        for char in page.chars:
            if char.id in char_ids or not re.fullmatch(rf"p{page.number}:c(?:0|[1-9]\d*)", char.id):
                raise StructureError("INVALID_INPUT", {})

            char_ids.add(char.id)

        image_ids = set()

        for image in page.images:
            if not re.fullmatch(rf"p{page.number}:i(?:0|[1-9]\d*)", image.id) or image.id in image_ids:
                raise StructureError("INVALID_INPUT", {})

            image_ids.add(image.id)

        if page.tables != tuple(sorted(page.tables, key=lambda table: (
            table.bbox[1], table.bbox[0], table.bbox[3], table.bbox[2]
        ))):
            raise StructureError("INVALID_INPUT", {})

    for heading in source.outline:
        if heading.page is not None and not 1 <= heading.page <= len(source.pages) or heading.order < 0:
            raise StructureError("INVALID_INPUT", {})

    issue_ids = [issue.id for issue in source.issues]

    if issue_ids != sorted(set(issue_ids)):
        raise StructureError("INVALID_INPUT", {})

    for issue in source.issues:
        expected_id = hashlib.sha256(json.dumps({"code": issue.code, "targets": issue.targets, "evidence": issue.evidence},
                                                ensure_ascii=False, sort_keys=True, separators=(",", ":"),
                                                allow_nan=False).encode("utf-8")).hexdigest()

        if issue.id != expected_id:
            raise StructureError("INVALID_INPUT", {})

        target_bytes = [json.dumps(target, ensure_ascii=False, sort_keys=True, separators=(",", ":"),
                                   allow_nan=False).encode("utf-8") for target in issue.targets]

        if target_bytes != sorted(set(target_bytes)):
            raise StructureError("INVALID_INPUT", {})

        for target in issue.targets:
            if set(target) not in ({"id"}, {"page", "bbox"}, {"id", "row", "column"}):
                raise StructureError("INVALID_INPUT", {})

            if "id" in target and (type(target["id"]) is not str or not target["id"]):
                raise StructureError("INVALID_INPUT", {})

            if "row" in target and any(type(target[name]) is not int or target[name] < 0 for name in ("row", "column")):
                raise StructureError("INVALID_INPUT", {})

            if "page" in target and (type(target["page"]) is not int or not 1 <= target["page"] <= len(source.pages)):
                raise StructureError("INVALID_INPUT", {})

            if "bbox" in target and target["bbox"] is not None:
                box = target["bbox"]
                page = source.pages[target["page"] - 1]

                if type(box) is not list or len(box) != 4 or any(type(value) not in (int, float) for value in box) or not (
                    0 <= box[0] < box[2] <= page.width and 0 <= box[1] < box[3] <= page.height
                ):
                    raise StructureError("INVALID_INPUT", {})

    parser = select_parser(spec)

    return parser.parse(source, spec, scope)
