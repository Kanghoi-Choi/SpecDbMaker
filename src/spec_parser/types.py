"""원문 추출·문서 구조·검수·저장에 사용하는 공통 자료형 선언."""

from __future__ import annotations

import hashlib
import json
import math
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Literal, NotRequired, TypedDict
from unicodedata import category
from urllib.parse import urlsplit


type JsonValue = None | bool | int | float | str | list[JsonValue] | dict[str, JsonValue]
type Box = tuple[float, float, float, float]
type DocumentState = Literal["needs_correction", "needs_review", "ready_for_approval", "approved"]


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


@dataclass(frozen=True, slots=True)
class ReviewConfig:
    provider: str
    endpoint: str
    model: str
    api_key_env: str
    timeout_seconds: float
    max_request_bytes: int
    max_output_tokens: int
    max_calls: int
    parameters: dict[str, JsonValue]
    auto_resolve: bool = False
    extended_checks: bool = False
    linked_checks: bool = False
    unit_scope: tuple[tuple[str, str], ...] | None = None


@dataclass(frozen=True, slots=True)
class ReviewPolicy:
    provider: str
    endpoint: str
    model: str
    parameters: dict[str, JsonValue]
    max_output_tokens: int
    instruction_version: Literal["1", "2", "3", "4", "5"]
    render_scale: float


@dataclass(frozen=True, slots=True)
class Unit:
    id: str
    pages: tuple[int, ...]
    element_ids: tuple[str, ...]
    kind: Literal["page", "merge", "boundary"]
    payload: dict[str, JsonValue]
    content_hash: str


@dataclass(frozen=True, slots=True)
class ReviewRecord:
    unit_id: str
    content_hash: str
    policy_hash: str
    status: Literal["success", "failed"]
    findings: tuple[Issue, ...]
    failure_code: str | None
    response: dict[str, JsonValue] | None


@dataclass(frozen=True, slots=True)
class HumanDecision:
    issue_id: str
    action: Literal["fixed", "rejected", "reopen"]
    actor: str
    reason: str
    content_hash: str
    evidence: tuple[Fragment, ...]


@dataclass(frozen=True, slots=True)
class Approval:
    actor: str
    document_hash: str
    evidence_hash: str


@dataclass(frozen=True, slots=True)
class ReviewDelta:
    policy: ReviewPolicy
    records: tuple[ReviewRecord, ...]
    issues: tuple[Issue, ...]
    failures: tuple[str, ...]
    calls: int
    unreviewed: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class Assessment:
    state: DocumentState
    units: tuple[Unit, ...]
    open_issue_ids: tuple[str, ...]
    missing_unit_ids: tuple[str, ...]
    issue_bindings: dict[str, str]
    document_hash: str
    evidence_hash: str
    automatic_issue_ids: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class Change:
    collection: Literal["sections", "elements", "pages", "asset_requests"]
    op: Literal["put", "delete"]
    key: str | int
    value: Section | Element | PageData | RegionRequest | None


@dataclass(frozen=True, slots=True)
class Resolution:
    issue_id: str
    action: Literal["fixed", "rejected", "reopen"]
    reason: str
    evidence: tuple[Fragment, ...]


@dataclass(frozen=True, slots=True)
class CorrectionSet:
    schema_version: Literal[1]
    expected_snapshot_id: str
    actor: str
    changes: tuple[Change, ...]
    resolutions: tuple[Resolution, ...]


@dataclass(frozen=True, slots=True)
class ApprovalRequest:
    expected_snapshot_id: str
    actor: str


@dataclass(frozen=True, slots=True)
class Snapshot:
    document: DocumentData
    issues: tuple[Issue, ...]
    review_records: tuple[ReviewRecord, ...]
    human_decisions: tuple[HumanDecision, ...]
    approval: Approval | None
    review_policy: ReviewPolicy | None


@dataclass(frozen=True, slots=True)
class StoredSnapshot:
    bundle_dir: Path
    snapshot_id: str
    generation: int
    snapshot: Snapshot
    source_bytes: bytes


@dataclass(frozen=True, slots=True)
class Error:
    code: str
    stage: Literal["input", "source", "structure", "assets", "store", "review", "correct", "approve"]
    message: str
    details: dict[str, JsonValue]


@dataclass(frozen=True, slots=True)
class Outcome:
    operation: Literal["parse", "review", "correct", "approve"]
    outcome: Literal["ok", "partial", "error"]
    bundle_dir: str | None
    snapshot_id: str | None
    state: DocumentState | None
    document: DocumentData | None
    error: Error | None


class AssetEntry(TypedDict):
    asset_id: str
    format: Literal["pdf", "png"]
    status: Literal["ok", "failed"]
    sha256: NotRequired[str]
    path: NotRequired[str]
    size: NotRequired[int]
    issue_id: NotRequired[str]


class Envelope(TypedDict):
    schema_version: Literal[1]
    generation: int
    parent_id: str | None
    source_sha256: str
    snapshot: Snapshot
    asset_manifest: tuple[AssetEntry, ...]


class Current(TypedDict):
    generation: int
    snapshot_id: str
    path: str


class StructureError(Exception):
    code: str
    details: dict[str, JsonValue]

    def __init__(self, code: str, details: dict[str, JsonValue]) -> None:
        self.code = code
        self.details = details
        super().__init__(code)


class StoreError(Exception):
    code: str
    details: dict[str, JsonValue]

    def __init__(self, code: str, details: dict[str, JsonValue]) -> None:
        self.code = code
        self.details = details
        super().__init__(code)


class ReviewError(Exception):
    code: str
    details: dict[str, JsonValue]

    def __init__(self, code: str, details: dict[str, JsonValue]) -> None:
        self.code = code
        self.details = details
        super().__init__(code)


class CorrectionError(Exception):
    code: str
    details: dict[str, JsonValue]

    def __init__(self, code: str, details: dict[str, JsonValue]) -> None:
        self.code = code
        self.details = details
        super().__init__(code)


class ApprovalError(Exception):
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


def check_snapshot_records(snapshot: Snapshot) -> None:
    """저장·복원과 검수에 공통인 기록 형식을 검사한다."""

    if (
        type(snapshot) is not Snapshot or type(snapshot.document) is not DocumentData
        or type(snapshot.issues) is not tuple or type(snapshot.review_records) is not tuple
        or type(snapshot.human_decisions) is not tuple
    ):
        raise ValueError("snapshot")

    encoder = json.JSONEncoder(ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)
    digest = re.compile("[0-9a-f]{64}")
    json_objects = []

    try:
        pages = {page.number: page for page in snapshot.document.pages}
        issues = {issue.id: issue for issue in snapshot.issues}

        if (
            tuple(sorted(issues)) != tuple(issue.id for issue in snapshot.issues)
            or any(issues.get(issue.id) != issue for issue in snapshot.document.issues)
        ):
            raise ValueError("issues")

        if any(type(record) is not ReviewRecord or type(record.findings) is not tuple
               for record in snapshot.review_records):
            raise ValueError("review_records")

        findings = [item for record in snapshot.review_records for item in record.findings]

        for issue in (*snapshot.issues, *findings):
            if (
                type(issue) is not Issue or type(issue.id) is not str
                or type(issue.code) is not str or not issue.code
                or type(issue.message) is not str or not issue.message
                or type(issue.targets) is not tuple or type(issue.evidence) is not dict
            ):
                raise ValueError("issue")

            issue.message.encode("utf-8")
            json_objects.append((issue.evidence, True))
            target_keys = []

            for target in issue.targets:
                if type(target) is not dict:
                    raise ValueError("target")

                if target.keys() == {"page", "bbox"}:
                    page = pages[target["page"]]
                    box = target["bbox"]

                    if type(target["page"]) is not int or box is not None and (
                        type(box) is not list or len(box) != 4
                        or any(type(v) not in (int, float) for v in box)
                        or not (0 <= box[0] < box[2] <= page.width and 0 <= box[1] < box[3] <= page.height)
                    ):
                        raise ValueError("target")
                elif target.keys() in ({"id"}, {"id", "row", "column"}):
                    if type(target["id"]) is not str or not target["id"] or "row" in target and any(
                        type(target[k]) is not int or target[k] < 0 for k in ("row", "column")
                    ):
                        raise ValueError("target")
                else:
                    raise ValueError("target")

                target_keys.append(encoder.encode(target).encode("utf-8"))

            value = {"code": issue.code, "targets": issue.targets, "evidence": issue.evidence}

            if (
                target_keys != sorted(set(target_keys))
                or hashlib.sha256(encoder.encode(value).encode("utf-8")).hexdigest() != issue.id
            ):
                raise ValueError("issue")

        for record in snapshot.review_records:
            if (
                type(record.unit_id) is not str
                or not re.fullmatch(r"(?:page|boundary):[1-9][0-9]*|merge:(?:element|merged|manual):[0-9a-f]{64}", record.unit_id)
                or not digest.fullmatch(record.content_hash) or not digest.fullmatch(record.policy_hash)
            ):
                raise ValueError("review_records")

            record.unit_id.encode("utf-8")

            if record.status == "success":
                if record.failure_code is not None or type(record.response) is not dict:
                    raise ValueError("review_records")

                json_objects.append((record.response, False))
            elif (
                record.status != "failed" or record.findings or record.response is not None
                or type(record.failure_code) is not str or not record.failure_code
            ):
                raise ValueError("review_records")
            else:
                record.failure_code.encode("utf-8")

        for decision in snapshot.human_decisions:
            if (
                type(decision) is not HumanDecision or not digest.fullmatch(decision.issue_id)
                or decision.action not in ("fixed", "rejected", "reopen") or not digest.fullmatch(decision.content_hash)
                or type(decision.actor) is not str or not decision.actor.strip()
                or type(decision.reason) is not str or not decision.reason.strip()
                or decision.action == "reopen" and (
                    not recheck_text(decision.actor) or not recheck_text(decision.reason)
                )
                or type(decision.evidence) is not tuple or not decision.evidence
            ):
                raise ValueError("human_decisions")

            decision.actor.encode("utf-8")
            decision.reason.encode("utf-8")

            for fragment in decision.evidence:
                page = pages[fragment.page]
                box = fragment.bbox

                if (
                    type(fragment) is not Fragment or type(fragment.page) is not int
                    or type(box) is not tuple or len(box) != 4
                    or any(type(v) not in (int, float) for v in box)
                    or not (0 <= box[0] < box[2] <= page.width and 0 <= box[1] < box[3] <= page.height)
                    or type(fragment.char_ids) is not tuple
                    or any(type(item) is not str or not item for item in fragment.char_ids)
                    or len(set(fragment.char_ids)) != len(fragment.char_ids)
                    or type(fragment.raw_text) is not str
                    or fragment.role not in ("content", "caption", "repeated_header", "evidence")
                    or fragment.rotation is not None and (
                        not fragment.char_ids or type(fragment.rotation) is not int
                        or fragment.rotation not in (0, 90, 180, 270)
                    )
                ):
                    raise ValueError("evidence")

                fragment.raw_text.encode("utf-8")
                encoder.encode(fragment.char_ids).encode("utf-8")

        approval = snapshot.approval

        if approval is not None and (
            type(approval) is not Approval or type(approval.actor) is not str
            or not digest.fullmatch(approval.document_hash) or not digest.fullmatch(approval.evidence_hash)
        ):
            raise ValueError("approval")

        if approval is not None:
            approval.actor.encode("utf-8")

        policy = snapshot.review_policy

        if policy is not None:
            if (
                type(policy) is not ReviewPolicy or type(policy.provider) is not str or not policy.provider.strip()
                or type(policy.endpoint) is not str or type(policy.model) is not str or not policy.model.strip()
                or type(policy.parameters) is not dict or type(policy.max_output_tokens) is not int
                or policy.max_output_tokens <= 0 or policy.instruction_version not in ("1", "2", "3", "4", "5")
                or type(policy.render_scale) not in (int, float) or policy.render_scale != 2.0
            ):
                raise ValueError("review_policy")

            encoder.encode((policy.provider, policy.endpoint, policy.model)).encode("utf-8")
            url = urlsplit(policy.endpoint)
            n = policy.parameters.get("n", 1)

            if (
                url.scheme != "https" or not url.hostname or url.username is not None or "#" in policy.endpoint
                or url.port == 0 or url.netloc.endswith(":")
                or any(ch.isspace() for ch in policy.endpoint)
                or policy.parameters.keys() & {"model", "messages", "stream", "max_tokens", "max_completion_tokens"}
                or type(n) is not int or n != 1
            ):
                raise ValueError("review_policy")

            json_objects.append((policy.parameters, False))

        # JSON 인코더가 암묵적으로 허용하는 튜플과 정수 키도 자유 JSON에서는 거부한다.
        for obj, is_evidence in json_objects:
            encoder.encode(obj).encode("utf-8")
            pending = [obj]

            while pending:
                value = pending.pop()

                if type(value) is dict:
                    if any(type(key) is not str for key in value):
                        raise ValueError("json")

                    if is_evidence and value.get("page") is not None:
                        page = pages[value["page"]]
                        box = value.get("bbox")

                        if type(value["page"]) is not int or box is not None and (
                            type(box) is not list or len(box) != 4
                            or any(type(v) not in (int, float) for v in box)
                            or not (0 <= box[0] < box[2] <= page.width and 0 <= box[1] < box[3] <= page.height)
                        ):
                            raise ValueError("evidence")

                    pending.extend(value.values())
                elif type(value) is list:
                    pending.extend(value)
                elif type(value) not in (str, int, bool, type(None)) and (
                    type(value) is not float or not math.isfinite(value)
                ):
                    raise ValueError("json")
    except (AttributeError, KeyError, TypeError, OverflowError, RecursionError) as exc:
        raise ValueError("snapshot") from exc


def recheck_text(value: object) -> bool:
    """재검토 요청자와 사유에 판독 가능한 글자가 있는지 확인한다."""
    if type(value) is not str or any(c not in "\t\r\n" and category(c) in ("Cc", "Cf", "Cs") for c in value):
        return False

    return any(c.isalnum() and c not in "\u115f\u1160\u3164\uffa0" for c in value)
