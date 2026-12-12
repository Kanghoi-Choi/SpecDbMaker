"""원문 추출에 사용하는 공통 자료형 선언."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal


type JsonValue = None | bool | int | float | str | list[JsonValue] | dict[str, JsonValue]
type Box = tuple[float, float, float, float]


@dataclass(frozen=True, slots=True)
class Issue:
    id: str
    code: str
    targets: tuple[dict[str, JsonValue], ...]
    message: str
    evidence: dict[str, JsonValue]


@dataclass(frozen=True, slots=True)
class Char:
    id: str
    text: str
    bbox: Box
    font: str
    size: float
    matrix: tuple[float, float, float, float, float, float]
    rotation: Literal[0, 90, 180, 270] | None


@dataclass(frozen=True, slots=True)
class Edge:
    bbox: Box
    orientation: Literal["h", "v", "other"]


@dataclass(frozen=True, slots=True)
class ImageBox:
    id: str
    bbox: Box


@dataclass(frozen=True, slots=True)
class TableCandidate:
    bbox: Box
    cells: tuple[Box | None, ...]


@dataclass(frozen=True, slots=True)
class HeadingHint:
    number: str | None
    title: str
    page: int | None
    order: int


@dataclass(frozen=True, slots=True)
class Page:
    number: int
    width: float
    height: float
    chars: tuple[Char, ...]
    edges: tuple[Edge, ...]
    images: tuple[ImageBox, ...]
    tables: tuple[TableCandidate, ...]
    failed: bool


@dataclass(frozen=True, slots=True)
class SourceDocument:
    source_bytes: bytes
    sha256: str
    pages: tuple[Page, ...]
    outline: tuple[HeadingHint, ...]
    metadata: dict[str, str | None]
    issues: tuple[Issue, ...]


@dataclass(frozen=True, slots=True)
class RegionRequest:
    asset_id: str
    page: int
    bbox: Box
    formats: tuple[Literal["pdf", "png"], ...]


@dataclass(frozen=True, slots=True)
class AssetResult:
    asset_id: str
    format: Literal["pdf", "png"]
    data: bytes | None
    issue: Issue | None
