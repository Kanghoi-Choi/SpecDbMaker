"""규격 PDF를 파싱하고 저장된 문서에 대한 작업을 조정한다."""

from __future__ import annotations

import json
import math
import re
from dataclasses import asdict, is_dataclass, replace
from pathlib import Path
from types import UnionType
from typing import Literal, TypeAliasType, Union, get_args, get_origin, get_type_hints

from . import bundle_store, pdf_source, review, structure
from .pdf_source.read import SourceError
from .types import (
    ApprovalError, ApprovalRequest, Change, CorrectionError, CorrectionSet, DocumentSpec,
    Element, Error, FigureContent, Outcome,
    PageData, RegionRequest, ReviewConfig, ReviewError, Section, Snapshot, StoreError, StructureError,
    TableContent, TextContent,
)


def _error_outcome(operation: str, stage: str, bundle_dir: str | None, exc: Exception) -> Outcome:
    """공개 작업마다 같은 오류 코드와 저장 불명 표시를 사용한다."""
    code = "INTERNAL_ERROR"
    details = {}

    if isinstance(exc, (SourceError, StructureError, ReviewError, StoreError, CorrectionError, ApprovalError)):
        details = {"code": exc.code, "details": exc.details}

        if isinstance(exc, SourceError):
            code = "ASSET_FAILED" if stage == "assets" else "SOURCE_FAILED"
        elif isinstance(exc, StructureError):
            code = "INVALID_INPUT" if stage == "input" and exc.code == "INVALID_INPUT" else "STRUCTURE_FAILED"
        elif isinstance(exc, ReviewError):
            code = "REVIEW_CONFIG_ERROR" if exc.code == "CONFIG" else "STRUCTURE_FAILED"
        elif isinstance(exc, CorrectionError):
            code = exc.code
        elif isinstance(exc, ApprovalError):
            code = exc.code if exc.code in ("STALE_SNAPSHOT", "NOT_READY", "INVALID_INPUT") else "STRUCTURE_FAILED"
        else:
            code = "STALE_SNAPSHOT" if exc.code == "STALE_SNAPSHOT" else "STORE_FAILED"

            if exc.details.get("commit_state") == "unknown":
                details["commit_state"] = "unknown"

    # 예상 밖의 예외 문자열에는 원문·인증 정보가 들어갈 수 있다.
    error = Error(code, stage, "요청한 작업을 완료하지 못했습니다.", details)

    return Outcome(operation, "error", bundle_dir, None, None, None, error)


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
    except Exception as exc:
        return _error_outcome(operation, stage, bundle_dir, exc)


def review_pdf(bundle_dir: Path, config: ReviewConfig) -> Outcome:
    """저장본의 검수 기록을 이어 가되 문서와 원문 파일은 바꾸지 않는다."""
    operation = "review"
    stage = "input"
    directory = None

    try:
        if isinstance(bundle_dir, Path) and bundle_dir.is_absolute() and "\x00" not in str(bundle_dir):
            directory = str(bundle_dir)

        if directory is None or type(config) is not ReviewConfig:
            error = Error("INVALID_INPUT", stage, "요청한 작업을 완료하지 못했습니다.", {})

            return Outcome(operation, "error", directory, None, None, None, error)

        stage = "store"
        base = bundle_store.read_bundle(bundle_dir)
        snapshot = base.snapshot
        stage = "review"
        delta = review.inspect(snapshot, base.source_bytes, config)
        # 정책 해시와 같은 기준으로 JSON의 정수·실수·논리형을 구분한다.
        encoder = json.JSONEncoder(ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)
        changed_policy = (
            snapshot.review_policy is None
            or encoder.encode(asdict(snapshot.review_policy)) != encoder.encode(asdict(delta.policy))
        )
        stored = base

        if not changed_policy and not (delta.records or delta.issues or delta.failures or delta.calls):
            state = review.state_of(snapshot)
        else:
            issues = {issue.id: issue for issue in snapshot.issues}

            for issue in delta.issues:
                if issue.id in issues and issues[issue.id] != issue:
                    raise ReviewError("INTEGRITY", {"path": "issues"})

                issues[issue.id] = issue

            candidate = replace(
                snapshot, review_policy=delta.policy, review_records=snapshot.review_records + delta.records,
                issues=tuple(issues[key] for key in sorted(issues)),
                approval=None if changed_policy else snapshot.approval,
            )
            state = review.state_of(candidate)

            if candidate.approval is not None and state != "approved":
                candidate = replace(candidate, approval=None)

            stage = "store"
            stored = bundle_store.commit_snapshot(bundle_dir, base.snapshot_id, candidate, ())

        partial = delta.failures or delta.unreviewed or state in ("needs_correction", "needs_review")
        outcome = "partial" if partial else "ok"

        return Outcome(operation, outcome, str(stored.bundle_dir), stored.snapshot_id, state, stored.snapshot.document, None)
    except Exception as exc:
        return _error_outcome(operation, stage, directory, exc)


def apply_corrections(bundle_dir: Path, correction_path: Path) -> Outcome:
    """사람이 지정한 버전에 수정 파일 전체를 반영하고 필요한 자료만 다시 만든다."""
    operation = "correct"
    stage = "input"
    directory = None

    try:
        if isinstance(bundle_dir, Path) and bundle_dir.is_absolute() and "\x00" not in str(bundle_dir):
            directory = str(bundle_dir)

        if (
            directory is None or not isinstance(correction_path, Path)
            or not correction_path.is_absolute() or "\x00" in str(correction_path)
        ):
            error = Error("INVALID_INPUT", stage, "요청한 작업을 완료하지 못했습니다.", {})

            return Outcome(operation, "error", directory, None, None, None, error)

        stage = "store"
        base = bundle_store.read_bundle(bundle_dir)
        stage = "correct"

        try:
            # JSON 객체와 배열을 구분한 채 중복 키와 표준 밖의 수를 검사한다.
            root = [json.loads(correction_path.read_bytes().decode("utf-8"), object_pairs_hook=tuple)]
            pending = [(root, 0)]

            while pending:
                parent, key = pending.pop()
                value = parent[key]

                if type(value) is tuple:
                    obj = dict(value)

                    if len(obj) != len(value):
                        raise ValueError

                    parent[key] = obj

                    for name in obj:
                        name.encode("utf-8")
                        pending.append((obj, name))
                elif type(value) is list:
                    pending.extend((value, index) for index in range(len(value)))
                elif type(value) is str:
                    value.encode("utf-8")
                elif type(value) is float and not math.isfinite(value):
                    raise ValueError

            # 완전 객체만 허용한다. 판별 필드가 정하는 자료형을 선택하고 자식부터 복원한다.
            schemas = {}
            collections = {"pages": PageData, "sections": Section, "elements": Element, "asset_requests": RegionRequest}
            stack = [(root, 0, CorrectionSet, False)]

            while stack:
                parent, key, expected, finish = stack.pop()
                value = parent[key]

                if finish:
                    parent[key] = tuple(value) if expected is tuple else expected(**value)
                    continue

                if get_origin(expected) in (Union, UnionType) and type(None) in get_args(expected):
                    if value is None:
                        continue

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

                    stack.append((parent, key, expected, True))

                    for name, field in fields.items():
                        if expected is Change and name == "key":
                            field = int if value["collection"] == "pages" else str
                        elif expected is Change and name == "value":
                            field = type(None) if value["op"] == "delete" else collections[value["collection"]]
                        elif expected is Element and name == "content":
                            field = {"figure": FigureContent, "table": TableContent}.get(value["kind"], TextContent)

                        stack.append((value, name, field, False))
                elif origin is tuple:
                    repeated = args[-1] is Ellipsis

                    if type(value) is not list or not repeated and len(value) != len(args):
                        raise ValueError

                    stack.append((parent, key, tuple, True))
                    stack.extend((value, i, args[0] if repeated else args[i], False) for i in range(len(value)))
                elif origin is dict:
                    if type(value) is not dict:
                        raise ValueError
                elif origin is Literal:
                    if not any(type(value) is type(option) and value == option for option in args):
                        raise ValueError
                elif type(value) is not expected and not (expected is float and type(value) is int):
                    raise ValueError

            corrections = root[0]
        except (OSError, ValueError, KeyError, TypeError, IndexError, OverflowError, RecursionError) as exc:
            raise CorrectionError("INVALID_CORRECTION", {"path": "corrections", "reason": "SCHEMA"}) from exc

        candidate = review.correct(base.snapshot, base.snapshot_id, corrections)
        explicit_ids = {change.key for change in corrections.changes
                        if change.collection == "asset_requests" and change.op == "put"}
        previous = {request.asset_id: request for request in base.snapshot.document.asset_requests}
        requests = tuple(request for request in candidate.document.asset_requests
                         if request.asset_id in explicit_ids or previous.get(request.asset_id) != request)
        assets = ()

        if requests:
            stage = "assets"
            assets = pdf_source.render_regions(base.source_bytes, requests)
            expected_assets = [(request.asset_id, fmt) for request in requests for fmt in request.formats]

            if (
                [(asset.asset_id, asset.format) for asset in assets] != expected_assets
                or any(asset.issue is not None or type(asset.data) is not bytes or not asset.data for asset in assets)
            ):
                raise SourceError("ASSET_FAILED", {})

        stage = "review"
        state = review.state_of(candidate)
        stored = base

        if requests or candidate != base.snapshot:
            stage = "store"
            stored = bundle_store.commit_snapshot(bundle_dir, base.snapshot_id, candidate, assets)

        outcome = "partial" if state == "needs_correction" else "ok"

        return Outcome(operation, outcome, str(stored.bundle_dir), stored.snapshot_id, state, stored.snapshot.document, None)
    except Exception as exc:
        return _error_outcome(operation, stage, directory, exc)


def approve_pdf(bundle_dir: Path, approval: ApprovalRequest) -> Outcome:
    """사람이 확인한 버전의 최종 승인을 저장한다. 이미 유효한 승인은 유지한다."""
    operation = "approve"
    stage = "input"
    directory = None

    try:
        if isinstance(bundle_dir, Path) and bundle_dir.is_absolute() and "\x00" not in str(bundle_dir):
            directory = str(bundle_dir)

        if (
            directory is None or type(approval) is not ApprovalRequest
            or type(approval.expected_snapshot_id) is not str
            or not re.fullmatch("[0-9a-f]{64}", approval.expected_snapshot_id)
            or type(approval.actor) is not str or not approval.actor.strip()
        ):
            error = Error("INVALID_INPUT", stage, "요청한 작업을 완료하지 못했습니다.", {})

            return Outcome(operation, "error", directory, None, None, None, error)

        try:
            approval.actor.encode("utf-8")
        except UnicodeError as exc:
            raise ApprovalError("INVALID_INPUT", {"path": "actor"}) from exc

        stage = "store"
        base = bundle_store.read_bundle(bundle_dir)
        stage = "approve"

        if approval.expected_snapshot_id != base.snapshot_id:
            raise ApprovalError("STALE_SNAPSHOT", {})

        stage = "review"
        stored = base

        if review.state_of(base.snapshot) != "approved":
            stage = "approve"
            candidate = review.approve(base.snapshot, base.snapshot_id, approval)
            stage = "store"
            stored = bundle_store.commit_snapshot(bundle_dir, base.snapshot_id, candidate, ())

        return Outcome(operation, "ok", str(stored.bundle_dir), stored.snapshot_id, "approved", stored.snapshot.document, None)
    except Exception as exc:
        return _error_outcome(operation, stage, directory, exc)
