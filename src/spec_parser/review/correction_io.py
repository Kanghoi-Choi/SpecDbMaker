"""수정안 JSON 복원과 재생성할 영역 선택."""

from __future__ import annotations

import json
from dataclasses import is_dataclass
from pathlib import Path
from types import UnionType
from typing import Literal, TypeAliasType, Union, get_args, get_origin, get_type_hints

from spec_parser.types import (
    Change, CorrectionError, CorrectionSet, Element, FigureContent, PageData, RegionRequest,
    Section, Snapshot, TableContent, TextContent,
)


def read_correction_bytes(path: Path) -> bytes:
    try:
        return path.read_bytes()
    except (OSError, ValueError, OverflowError) as exc:
        raise CorrectionError("INVALID_CORRECTION", {"path": "corrections", "reason": "SCHEMA"}) from exc


def _object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    obj = dict(pairs)

    if len(obj) != len(pairs):
        raise ValueError

    return obj


def _field_type(expected: object, obj: dict[str, object], name: str, declared: object) -> object:
    if expected is Change and name == "key":
        return int if obj["collection"] == "pages" else str

    if expected is Change and name == "value":
        if obj["op"] == "delete":
            return type(None)

        return {
            "pages": PageData, "sections": Section, "elements": Element, "asset_requests": RegionRequest,
        }[obj["collection"]]

    if expected is Element and name == "content":
        return {"figure": FigureContent, "table": TableContent}.get(obj["kind"], TextContent)

    return declared


def _restore(value: object, expected: object, schemas: dict[type, dict[str, object]]) -> object:
    if get_origin(expected) in (Union, UnionType) and type(None) in get_args(expected):
        if value is None:
            return None

        expected, = (part for part in get_args(expected) if part is not type(None))

    if isinstance(expected, TypeAliasType):
        expected = expected.__value__

    origin = get_origin(expected)
    args = get_args(expected)

    if is_dataclass(expected):
        if expected not in schemas:
            schemas[expected] = get_type_hints(expected)

        fields = schemas[expected]

        if type(value) is not dict or value.keys() != fields.keys():
            raise ValueError

        return expected(**{
            name: _restore(value[name], _field_type(expected, value, name, field), schemas)
            for name, field in fields.items()
        })

    if origin is tuple:
        repeated = args[-1] is Ellipsis

        if type(value) is not list or not repeated and len(value) != len(args):
            raise ValueError

        return tuple(_restore(item, args[0] if repeated else args[i], schemas) for i, item in enumerate(value))

    if origin is dict:
        if type(value) is not dict:
            raise ValueError
    elif origin is Literal:
        if not any(type(value) is type(option) and value == option for option in args):
            raise ValueError
    elif type(value) is not expected and not (expected is float and type(value) is int):
        raise ValueError

    return value


def decode_corrections(data: bytes) -> CorrectionSet:
    """수정 파일 한 개를 복원한다. 버전과 변경 의미는 후보를 만들 때 검사한다."""
    try:
        if type(data) is not bytes:
            raise ValueError

        root = json.loads(data.decode("utf-8"), object_pairs_hook=_object)
        # 타입이 고정되지 않은 중첩 메타데이터의 비유한 수와 잘못된 유니코드도 확인한다.
        json.dumps(root, ensure_ascii=False, allow_nan=False).encode("utf-8")

        return _restore(root, CorrectionSet, {})
    except (ValueError, KeyError, TypeError, IndexError, OverflowError, RecursionError) as exc:
        raise CorrectionError("INVALID_CORRECTION", {"path": "corrections", "reason": "SCHEMA"}) from exc


def render_requests(base: Snapshot, candidate: Snapshot, corrections: CorrectionSet) -> tuple[RegionRequest, ...]:
    """명시적으로 다시 만들거나 새로 필요해진 영역을 후보의 순서로 반환한다."""
    explicit = {change.key for change in corrections.changes
                if change.collection == "asset_requests" and change.op == "put"}
    previous = {request.asset_id: request for request in base.document.asset_requests}

    return tuple(request for request in candidate.document.asset_requests
                 if request.asset_id in explicit or previous.get(request.asset_id) != request)
