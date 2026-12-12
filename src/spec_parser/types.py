"""원문 추출과 문서 구조에 사용하는 공통 자료형 선언."""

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


@dataclass(frozen=True, slots=True)
class DocumentSpec:
    kind: Literal[
        "nvme_base", "nvm_command", "nvme_mi", "spdm",
        "tcg_core", "tcg_opal", "tcg_siis",
    ]
    name: str
    version: str


@dataclass(frozen=True, slots=True)
class ScopePolicy:
    target_prefixes: tuple[str, ...] | None
    auxiliary_prefixes: tuple[str, ...]
    include_frontmatter: bool


@dataclass(frozen=True, slots=True)
class Fragment:
    page: int
    bbox: Box
    char_ids: tuple[str, ...]
    raw_text: str
    role: Literal["content", "caption", "repeated_header", "evidence"]
    rotation: Literal[0, 90, 180, 270] | None


@dataclass(frozen=True, slots=True)
class Excluded:
    reason: Literal[
        "header", "footer", "toc", "out_of_scope", "figure_internal", "section_heading",
    ]
    fragment: Fragment


@dataclass(frozen=True, slots=True)
class TextMap:
    field: Literal["text", "caption.text"]
    start: int
    end: int
    fragment: int | None
    raw_start: int | None
    raw_end: int | None
    inserted: bool


@dataclass(frozen=True, slots=True)
class TextContent:
    text: str
    marker: str | None


@dataclass(frozen=True, slots=True)
class FigureContent:
    assets: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class Cell:
    row: int
    column: int
    rowspan: int
    colspan: int
    value_state: Literal["present", "empty", "unread"]
    text: str | None
    nested_table_ids: tuple[str, ...]
    fragments: tuple[Fragment, ...]
    maps: tuple[TextMap, ...]


@dataclass(frozen=True, slots=True)
class TableContent:
    rows: int
    columns: int
    header_rows: tuple[int, ...]
    cells: tuple[Cell, ...]


@dataclass(frozen=True, slots=True)
class Merge:
    source_ids: tuple[str, ...]
    evidence: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class Section:
    id: str
    number: str
    title: str
    parent_id: str | None
    path: tuple[str, ...]
    anchor: Fragment
    support: tuple[dict[str, JsonValue], ...]
    scope: Literal["target", "auxiliary", "ancestor"]
    uncertain: bool


@dataclass(frozen=True, slots=True)
class Element:
    id: str
    kind: Literal["paragraph", "list", "footnote", "math", "figure", "table"]
    section_id: str | None
    ownership: Literal["section", "frontmatter", "unresolved"]
    role: Literal["target", "auxiliary"]
    content: TextContent | FigureContent | TableContent
    caption: TextContent | None
    fragments: tuple[Fragment, ...]
    maps: tuple[TextMap, ...]
    related_ids: tuple[str, ...]
    merge: Merge | None
    uncertain: bool


@dataclass(frozen=True, slots=True)
class PageData:
    number: int
    width: float
    height: float
    printed_label: str | None
    margin_numbers: tuple[Fragment, ...]
    target: bool
    failed: bool
    excluded: tuple[Excluded, ...]
    hints: tuple[dict[str, JsonValue], ...]


@dataclass(frozen=True, slots=True)
class DocumentData:
    schema_version: Literal[1]
    doc_id: str
    spec: DocumentSpec
    scope: ScopePolicy
    pages: tuple[PageData, ...]
    sections: tuple[Section, ...]
    elements: tuple[Element, ...]
    issues: tuple[Issue, ...]
    asset_requests: tuple[RegionRequest, ...]


@dataclass(frozen=True, slots=True)
class Hint:
    number: str | None
    title: str
    line_id: str | None
    page: int
    source: Literal["body", "outline", "toc"]


@dataclass(frozen=True, slots=True)
class Line:
    id: str
    text: str
    bbox: Box
    chars: tuple[Char, ...]
    fragment: Fragment
    maps: tuple[TextMap, ...]
    size: float
    bold: bool
    caption: bool
    rotation: Literal[0, 90, 180, 270] | None


@dataclass(frozen=True, slots=True)
class LayoutPage:
    number: int
    width: float
    height: float
    failed: bool
    lines: tuple[Line, ...]
    table_candidates: tuple[TableCandidate, ...]
    image_boxes: tuple[ImageBox, ...]
    edges: tuple[Edge, ...]
    heading_hints: tuple[Hint, ...]
    excluded: tuple[Excluded, ...]
    printed_label: str | None
    margin_numbers: tuple[Fragment, ...]


@dataclass(frozen=True, slots=True)
class Layout:
    doc_id: str
    pages: tuple[LayoutPage, ...]
    outline: tuple[HeadingHint, ...]
    issues: tuple[Issue, ...]


class StructureError(Exception):
    code: str
    details: dict[str, JsonValue]

    def __init__(self, code: str, details: dict[str, JsonValue]) -> None:
        self.code = code
        self.details = details
        super().__init__(code)


@dataclass(frozen=True, slots=True)
class ParsingRules:
    heading_pattern: str
    caption_pattern: str
    detect_margin_numbers: bool
    allow_unnumbered_caption: bool


@dataclass(frozen=True, slots=True)
class TextRun:
    text: str
    fragments: tuple[Fragment, ...]
    maps: tuple[TextMap, ...]
