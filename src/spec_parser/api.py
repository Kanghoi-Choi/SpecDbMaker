"""규격 PDF를 파싱하고 최초 검수 상태와 저장 결과를 반환한다."""

from __future__ import annotations

from pathlib import Path

from . import bundle_store, pdf_source, review, structure
from .pdf_source.read import SourceError
from .types import DocumentSpec, Error, Outcome, ReviewError, Snapshot, StoreError, StructureError


def parse_pdf(source_path: Path, output_dir: Path, spec: DocumentSpec) -> Outcome:
    """새 출력 경로에 최초 버전을 저장하고 확인된 결과만 반환한다."""
    operation = "parse"
    stage = "input"
    bundle_dir = None
    message = "요청한 작업을 완료하지 못했습니다."

    try:
        if isinstance(output_dir, Path) and output_dir.is_absolute() and "\x00" not in str(output_dir):
            bundle_dir = str(output_dir)

        if (
            not isinstance(source_path, Path) or not source_path.is_absolute() or "\x00" in str(source_path)
            or bundle_dir is None or not output_dir.parent.is_dir() or output_dir.exists() or output_dir.is_symlink()
            or type(spec) is not DocumentSpec or type(spec.kind) is not str
            or type(spec.name) is not str or not spec.name.strip()
            or type(spec.version) is not str or not spec.version.strip()
        ):
            error = Error("INVALID_INPUT", stage, message, {})

            return Outcome(operation, "error", bundle_dir, None, None, None, error)

        _, scope = structure.resolve_profile(spec)

        stage = "source"
        source = pdf_source.read_pdf(source_path)

        stage = "structure"
        document = structure.parse_document(source, spec, scope)

        stage = "assets"
        assets = pdf_source.render_regions(source.source_bytes, document.asset_requests)
        issues = {}

        for issue in (*document.issues, *(asset.issue for asset in assets if asset.issue is not None)):
            if issue.id in issues and issues[issue.id] != issue:
                raise StructureError("INTEGRITY", {"path": "issues", "reason": "ISSUE"})

            issues[issue.id] = issue

        snapshot = Snapshot(document, tuple(issues[key] for key in sorted(issues)), (), (), None, None)

        stage = "review"
        state = review.state_of(snapshot)

        stage = "store"
        stored = bundle_store.create_bundle(output_dir, source, snapshot, assets)

        outcome = "partial" if state == "needs_correction" else "ok"

        return Outcome(operation, outcome, str(stored.bundle_dir), stored.snapshot_id, state, stored.snapshot.document, None)
    except (SourceError, StructureError, ReviewError, StoreError) as exc:
        details = {"code": exc.code, "details": exc.details}

        if isinstance(exc, SourceError):
            code = "ASSET_FAILED" if stage == "assets" else "SOURCE_FAILED"
        elif isinstance(exc, StructureError):
            code = "INVALID_INPUT" if stage == "input" and exc.code == "INVALID_INPUT" else "STRUCTURE_FAILED"
        elif isinstance(exc, ReviewError):
            code = "REVIEW_CONFIG_ERROR" if exc.code == "CONFIG" else "STRUCTURE_FAILED"
        else:
            code = "STALE_SNAPSHOT" if exc.code == "STALE_SNAPSHOT" else "STORE_FAILED"

            if exc.details.get("commit_state") == "unknown":
                details["commit_state"] = "unknown"

        error = Error(code, stage, message, details)
    except Exception:
        # 예상 밖의 예외 문자열에는 경로 등 호출자에게 노출할 수 없는 값이 들어갈 수 있다.
        error = Error("INTERNAL_ERROR", stage, message, {})

    return Outcome(operation, "error", bundle_dir, None, None, None, error)
