"""사용자가 미리 확인한 한 판의 수정안 반영과 읽기 전용 결과 확인."""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass, fields, is_dataclass
from pathlib import Path
from typing import Literal

from spec_parser import api, bundle_store, review
from spec_parser.bundle_store.working import _envelope, create_working_copy, expected_id, read_working_copy
from spec_parser.review.correction_io import read_correction_bytes
from spec_parser.review.feedback import _canonical
from spec_parser.review.preview import CorrectionPreview, _preview_candidate
from spec_parser.types import AssetResult, CorrectionError, DocumentState, Outcome, Snapshot, StoreError, StoredSnapshot


@dataclass(frozen=True, slots=True)
class ApplicationReceipt:
    bundle_dir: Path
    previous_id: str
    expected_id: str
    generation: int
    source: str
    sha256: str
    state: DocumentState


@dataclass(frozen=True, slots=True)
class ApplicationResult:
    status: Literal["cancelled", "not_published", "unchanged", "published", "unknown"]
    receipt: ApplicationReceipt | None
    observed_id: str | None
    outcome: Outcome | None


def correction_bytes(preview: CorrectionPreview) -> bytes:
    """의견에서 만든 정규 입력만 복원한다. 공백 등이 다른 수정 파일은 원래 파일을 사용한다."""
    try:
        if type(preview) is not CorrectionPreview:
            raise ValueError

        data = _canonical(preview.corrections)
    except (AttributeError, TypeError, ValueError, RecursionError, OverflowError) as exc:
        raise CorrectionError("INVALID_CORRECTION", {"path": "corrections", "reason": "SCHEMA"}) from exc

    if type(preview.sha256) is not str or hashlib.sha256(data).hexdigest() != preview.sha256:
        raise CorrectionError("INVALID_CORRECTION", {"path": "sha256", "reason": "FILE_CHANGED"})

    return data


def _same(left: object, right: object) -> bool:
    if type(left) is not type(right):
        return False

    if is_dataclass(right):
        return all(_same(getattr(left, field.name), getattr(right, field.name)) for field in fields(right))

    if isinstance(right, (tuple, list)):
        return len(left) == len(right) and all(_same(a, b) for a, b in zip(left, right))

    if type(right) is dict:
        return (
            all(type(key) is str for key in left) and left.keys() == right.keys()
            and all(_same(left[key], item) for key, item in right.items())
        )

    if type(right) is float:
        return left.hex() == right.hex()

    if isinstance(right, Path):
        return str(left) == str(right)

    return left == right


def _validate_receipt(receipt: ApplicationReceipt) -> None:
    if (
        type(receipt) is not ApplicationReceipt or not isinstance(receipt.bundle_dir, Path)
        or not receipt.bundle_dir.is_absolute() or "\x00" in str(receipt.bundle_dir) or ".." in receipt.bundle_dir.parts
        or type(receipt.generation) is not int or receipt.generation < 1
        or receipt.previous_id != receipt.expected_id and receipt.generation == 1
        or type(receipt.state) is not str
        or receipt.state not in ("needs_correction", "needs_review", "ready_for_approval", "approved")
        or any(type(item) is not str or not re.fullmatch("[0-9a-f]{64}", item)
               for item in (receipt.previous_id, receipt.expected_id, receipt.source, receipt.sha256))
    ):
        raise CorrectionError("INVALID_INPUT", {"path": "receipt"})


def _uncertain(
    receipt: ApplicationReceipt,
    observed: str | None,
    reason: str,
) -> ApplicationResult:
    err = StoreError("STORE_IO", {"reason": reason, "commit_state": "unknown"})
    outcome = api._error_outcome("correct", "store", str(receipt.bundle_dir), err)

    return ApplicationResult("unknown", receipt, observed, outcome)


def recheck_application(receipt: ApplicationReceipt) -> ApplicationResult:
    """기대하는 현재 내용과 직전 기준을 구별한다. 다시 쓰거나 렌더링하지 않는다."""
    _validate_receipt(receipt)
    observed = None

    try:
        stored = bundle_store.read_bundle(receipt.bundle_dir)
        observed = stored.snapshot_id
        changed = receipt.expected_id != receipt.previous_id

        if stored.bundle_dir != receipt.bundle_dir or stored.snapshot.document.doc_id != receipt.source:
            return _uncertain(receipt, observed, "DIFFERENT_SOURCE")

        if changed and observed == receipt.previous_id and stored.generation == receipt.generation - 1:
            exc = StoreError("STORE_IO", {"reason": "PREVIOUS_VERSION"})
            error = api._error_outcome("correct", "store", str(stored.bundle_dir), exc)

            return ApplicationResult("not_published", receipt, observed, error)

        if observed != receipt.expected_id or stored.generation != receipt.generation:
            return _uncertain(receipt, observed, "UNEXPECTED_VERSION")

        if changed:
            envelope = _envelope(stored.bundle_dir, stored.generation, observed, receipt.source)

            if envelope["parent_id"] != receipt.previous_id:
                return _uncertain(receipt, observed, "UNEXPECTED_PARENT")

            del envelope

        state = review.state_of(stored.snapshot)

        if state != receipt.state:
            return _uncertain(receipt, observed, "UNEXPECTED_STATE")

        label = "partial" if state == "needs_correction" else "ok"
        outcome = Outcome("correct", label, str(stored.bundle_dir), observed, state, stored.snapshot.document, None)

        return ApplicationResult("published" if changed else "unchanged", receipt, observed, outcome)
    except Exception:
        return _uncertain(receipt, observed, "REOPEN_FAILED")


def _read_candidate(
    base: StoredSnapshot,
    correction: Path | bytes,
    preview: CorrectionPreview,
) -> tuple[CorrectionPreview, Snapshot]:
    if not _same(preview.bundle_dir, base.bundle_dir):
        raise CorrectionError("INVALID_CORRECTION", {"path": "bundle_dir", "reason": "TARGET_MISMATCH"})

    if not _same(preview.snapshot_id, base.snapshot_id) or not _same(preview.generation, base.generation):
        raise CorrectionError("STALE_SNAPSHOT", {})

    if type(preview.sha256) is not str or not re.fullmatch("[0-9a-f]{64}", preview.sha256):
        raise CorrectionError("INVALID_CORRECTION", {"path": "sha256", "reason": "FILE_CHANGED"})

    data = correction if type(correction) is bytes else read_correction_bytes(correction)
    current, candidate = _preview_candidate(base, data, expected_sha256=preview.sha256)

    if not _same(preview, current):
        raise CorrectionError("INVALID_CORRECTION", {"path": "preview", "reason": "PREVIEW_CHANGED"})

    return current, candidate


def _publish(
    base: StoredSnapshot,
    candidate: Snapshot,
    assets: tuple[AssetResult, ...],
    receipt: ApplicationReceipt,
) -> ApplicationResult:
    try:
        stored = api._commit_corrections(base.bundle_dir, base, candidate, assets)
    except StoreError as exc:
        if exc.details.get("commit_state") == "unknown":
            return recheck_application(receipt)

        outcome = api._error_outcome("correct", "store", str(base.bundle_dir), exc)

        return ApplicationResult("not_published", receipt, None, outcome)
    except Exception:
        return recheck_application(receipt)

    result = recheck_application(receipt)

    if (
        stored.bundle_dir != base.bundle_dir or stored.generation != receipt.generation
        or stored.snapshot_id != receipt.expected_id or stored.source_bytes != base.source_bytes
        or not _same(stored.snapshot, candidate if receipt.expected_id != receipt.previous_id else base.snapshot)
    ):
        return _uncertain(receipt, result.observed_id, "RETURN_MISMATCH")

    if (
        receipt.previous_id == receipt.expected_id and result.observed_id is not None
        and result.observed_id != receipt.expected_id
    ):
        stale = StoreError("STALE_SNAPSHOT", {})
        outcome = api._error_outcome("correct", "store", str(base.bundle_dir), stale)

        return ApplicationResult("not_published", receipt, result.observed_id, outcome)

    return result


def apply_confirmed(
    bundle_dir: Path,
    correction: Path | bytes,
    preview: CorrectionPreview,
    *,
    original_dir: Path,
    confirmed: bool,
) -> ApplicationResult:
    """확인한 사본과 수정안에 한해 반영한다. 취소 시 파일도 열지 않는다."""
    if confirmed is False:
        return ApplicationResult("cancelled", None, None, None)

    directory = None
    stage = "input"
    receipt = None

    try:
        paths = (original_dir, bundle_dir) if type(correction) is bytes else (original_dir, bundle_dir, correction)

        if (
            confirmed is not True or type(preview) is not CorrectionPreview
            or any(not isinstance(p, Path) or not p.is_absolute() or "\x00" in str(p) or ".." in p.parts for p in paths)
        ):
            raise CorrectionError("INVALID_INPUT", {"path": "input"})

        directory = str(bundle_dir)
        stage = "store"
        base = read_working_copy(original_dir, bundle_dir)
        stage = "correct"
        current, candidate = _read_candidate(base, correction, preview)
        stage = "assets"
        assets = api._render_corrections(base.source_bytes, current.render_requests)
        stage = "store"
        receipt = ApplicationReceipt(
            base.bundle_dir, base.snapshot_id, expected_id(base, candidate, assets),
            base.generation + int(current.would_publish), current.source, current.sha256, current.after.state,
        )

        return _publish(base, candidate, assets, receipt)
    except Exception as exc:
        if receipt is not None:
            return _uncertain(receipt, None, "CHECK_FAILED")

        outcome = api._error_outcome("correct", stage, directory, exc)

        return ApplicationResult("not_published", None, None, outcome)
