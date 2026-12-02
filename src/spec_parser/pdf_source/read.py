"""원문 추출 예외와 표 탐지용 객체 판정."""

from __future__ import annotations

import math

from spec_parser.types import JsonValue


class SourceError(Exception):
    code: str
    details: dict[str, JsonValue]

    def __init__(self, code: str, details: dict[str, JsonValue]) -> None:
        self.code = code
        self.details = details
        super().__init__(code)


def is_table_object(obj: dict[str, object]) -> bool:
    if not isinstance(obj, dict) or not isinstance(obj.get("object_type"), str):
        raise ValueError("TABLE_OBJECT")

    if obj["object_type"] != "rect":
        return True

    stroke = obj.get("stroke")
    fill = obj.get("fill")
    width = obj.get("width")
    height = obj.get("height")

    if not isinstance(stroke, bool) or not isinstance(fill, bool):
        raise ValueError("TABLE_OBJECT")

    for dimension in (width, height):
        if (
            not isinstance(dimension, (int, float))
            or isinstance(dimension, bool)
            or dimension < 0
            or (isinstance(dimension, float) and not math.isfinite(dimension))
        ):
            raise ValueError("TABLE_OBJECT")

    if stroke:
        return True

    return fill and 0 < min(width, height) <= 1 and max(width, height) >= 3
