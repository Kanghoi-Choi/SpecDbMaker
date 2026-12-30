"""한 판의 수정 전후와 검수 영향 계산."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, replace
from pathlib import Path

from spec_parser.bundle_store import read_bundle
from spec_parser.review import correct
from spec_parser.review.correction_io import decode_corrections, read_correction_bytes, render_requests
from spec_parser.review.preview_evidence import change_pairs, check_resolutions
from spec_parser.review.state import evaluate
from spec_parser.types import (
    Assessment, Change, CorrectionError, CorrectionSet, DocumentSpec, DocumentState, RegionRequest,
    Snapshot, StoredSnapshot,
)


@dataclass(frozen=True, slots=True)
class PreviewState:
    state: DocumentState
    document_hash: str
    evidence_hash: str
    open_issue_ids: tuple[str, ...]
    missing_unit_ids: tuple[str, ...]
    unit_count: int
    automatic_issue_ids: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class UnitImpact:
    id: str
    before_hash: str | None
    after_hash: str | None
    before_pages: tuple[int, ...]
    after_pages: tuple[int, ...]
    before_missing: bool
    after_missing: bool


@dataclass(frozen=True, slots=True)
class CorrectionPreview:
    bundle_dir: Path
    snapshot_id: str
    generation: int
    source: str
    spec: DocumentSpec
    sha256: str
    corrections: CorrectionSet
    before: PreviewState
    after: PreviewState
    changes: tuple[tuple[Change, Change], ...]
    units: tuple[UnitImpact, ...]
    bindings: dict[str, tuple[str | None, str | None]]
    added: tuple[str, ...]
    resolved: tuple[str, ...]
    remaining: tuple[str, ...]
    reopened: tuple[str, ...]
    pending_assets: tuple[str, ...]
    expired_failures: tuple[str, ...]
    render_requests: tuple[RegionRequest, ...]
    approval_cleared: bool
    would_publish: bool


def _assessment(snapshot: Snapshot) -> Assessment:
    result = evaluate(snapshot)

    return replace(result, units=tuple(replace(unit, payload={}) for unit in result.units))


def _state(assessment: Assessment) -> PreviewState:
    return PreviewState(
        assessment.state, assessment.document_hash, assessment.evidence_hash,
        assessment.open_issue_ids, assessment.missing_unit_ids, len(assessment.units),
        assessment.automatic_issue_ids,
    )


def _units(before: Assessment, after: Assessment) -> tuple[UnitImpact, ...]:
    old = {unit.id: unit for unit in before.units}
    new = {unit.id: unit for unit in after.units}
    missing = set(before.missing_unit_ids)
    expected = set(after.missing_unit_ids)
    result = []

    for key in sorted(old.keys() | new.keys()):
        left = old.get(key)
        right = new.get(key)

        if left and right and left.content_hash == right.content_hash and (key in missing) == (key in expected):
            continue

        result.append(UnitImpact(
            key, left.content_hash if left else None, right.content_hash if right else None,
            left.pages if left else (), right.pages if right else (), key in missing, key in expected,
        ))

    return tuple(result)


def _bindings(before: Assessment, after: Assessment) -> dict[str, tuple[str | None, str | None]]:
    old, new = before.issue_bindings, after.issue_bindings

    return {
        key: (old.get(key), new.get(key)) for key in sorted(old.keys() | new.keys()) if old.get(key) != new.get(key)
    }


def preview_corrections(
    base: StoredSnapshot,
    data: bytes,
    *,
    expected_sha256: str | None = None,
) -> CorrectionPreview:
    """기준과 입력 바이트를 고정하고 렌더링과 게시 없이 영향만 계산한다."""
    return _preview_candidate(base, data, expected_sha256=expected_sha256)[0]


def _preview_candidate(
    base: StoredSnapshot,
    data: bytes,
    *,
    expected_sha256: str | None = None,
) -> tuple[CorrectionPreview, Snapshot]:
    """검사한 후보 자체를 함께 돌려 주어 확인 후 반영에서 따로 복원하지 않는다."""
    if type(base) is not StoredSnapshot or type(data) is not bytes:
        raise CorrectionError("INVALID_CORRECTION", {"path": "corrections", "reason": "SCHEMA"})

    digest = hashlib.sha256(data).hexdigest()

    if expected_sha256 is not None and expected_sha256 != digest:
        raise CorrectionError("INVALID_CORRECTION", {"path": "sha256", "reason": "FILE_CHANGED"})

    corrections = decode_corrections(data)
    original = base.snapshot
    candidate = correct(original, base.snapshot_id, corrections)
    requests = render_requests(original, candidate, corrections)
    changes = change_pairs(original.document, corrections)
    before = _assessment(original)
    after = before if candidate is original else _assessment(candidate)
    pending = check_resolutions(base, candidate, before, after, corrections, changes)
    would_publish = bool(requests) or candidate != original

    # 정수와 실수처럼 객체 비교만 같고 지문이 다르면 실제로는 게시되지 않는 예측이다.
    if not would_publish and (before.document_hash != after.document_hash or before.evidence_hash != after.evidence_hash):
        raise CorrectionError("INVALID_CORRECTION", {"path": "changes", "reason": "UNPUBLISHED_DIFFERENCE"})

    opened = set(before.open_issue_ids)
    forecast = set(after.open_issue_ids)
    reopened = (forecast - opened) & before.issue_bindings.keys()
    expired = {key for key in opened - forecast if key.startswith("review_failed:")}

    return CorrectionPreview(
        base.bundle_dir, base.snapshot_id, base.generation, original.document.doc_id, original.document.spec,
        digest, corrections, _state(before), _state(after), changes, _units(before, after), _bindings(before, after),
        tuple(sorted(forecast - opened - reopened)), tuple(sorted(opened - forecast - expired - set(pending))),
        tuple(sorted(opened & forecast)), tuple(sorted(reopened)), pending, tuple(sorted(expired)), requests,
        original.approval is not None and candidate.approval is None,
        would_publish,
    ), candidate


def preview_file(
    bundle_dir: Path,
    correction_path: Path,
    *,
    expected_sha256: str | None = None,
) -> CorrectionPreview:
    """한 번 읽은 수정 파일로 현재 저장본의 변경을 미리 본다."""
    for path in (bundle_dir, correction_path):
        if not isinstance(path, Path) or not path.is_absolute() or "\x00" in str(path):
            raise CorrectionError("INVALID_CORRECTION", {"path": "input", "reason": "PATH"})

    base = read_bundle(bundle_dir)
    data = read_correction_bytes(correction_path)

    return preview_corrections(base, data, expected_sha256=expected_sha256)
