"""검수 전송 범위와 요청 크기 미리보기"""

from __future__ import annotations

import hashlib
import json
from collections import Counter
from dataclasses import asdict, dataclass, replace
from typing import Literal

from spec_parser.review.inspect import _instructions, _request_body, _request_policy
from spec_parser.review.preview import PreviewState, _state
from spec_parser.review.protocol import check_request
from spec_parser.review.state import ReviewEvaluation, evaluate, explain
from spec_parser.types import ReviewConfig, ReviewError, ReviewPolicy, StoredSnapshot


@dataclass(frozen=True, slots=True)
class PlannedUnit:
    unit_id: str
    kind: Literal["page", "merge", "boundary"]
    content_hash: str
    pages: tuple[int, ...]
    element_count: int
    checks: tuple[tuple[str, int], ...]
    issue_count: int
    status: Literal["reused", "ready", "RENDER", "REQUEST_SIZE", "limit", "unmeasured"]
    request_bytes: int | None
    request_sha256: str | None


@dataclass(frozen=True, slots=True)
class ReviewPlan:
    snapshot_id: str
    generation: int
    doc_id: str
    version: str
    policy_hash: str
    policy_changed: bool
    before: PreviewState
    selected: PreviewState
    units: tuple[PlannedUnit, ...]
    waiting_issue_ids: tuple[str, ...]
    max_units: int | None
    max_calls: int
    max_request_bytes: int
    max_output_tokens: int
    ready_calls: int
    ready_bytes: int
    ready_pages: tuple[int, ...]
    call_upper_bound: int
    byte_upper_bound: int
    output_token_upper_bound: int


def _plan_units(
    base: StoredSnapshot, config: ReviewConfig, policy: ReviewPolicy, policy_hash: str,
    context: ReviewEvaluation, max_units: int | None,
) -> tuple[PlannedUnit, ...]:
    missing = set(context.assessment.missing_unit_ids)
    units = context.assessment.units
    pages = {page.number: page for page in base.snapshot.document.pages}
    remaining = Counter(p for u in units if u.id in missing for p in u.pages)
    instruction = _instructions(policy.instruction_version)
    images = {}
    measured = calls = 0
    rows = []

    for unit in units:
        targets = context.plan.get(unit.id, ())
        counts = Counter(t.code for t in targets)
        length = digest = None

        if unit.id not in missing:
            status = "reused"
        elif calls >= config.max_calls:
            status = "limit"
        elif max_units is not None and measured >= max_units:
            status = "unmeasured"
        else:
            measured += 1
            extra = check_request(unit, policy_hash, targets, context.request_bindings) if config.auto_resolve else {}
            body = _request_body(unit, policy, instruction, extra, pages, base.source_bytes, images, remaining)

            if body is None:
                status = "RENDER"
            else:
                length = len(body)
                digest = hashlib.sha256(body).hexdigest()
                del body
                status = "REQUEST_SIZE" if length > config.max_request_bytes else "ready"
                calls += int(status == "ready")

        rows.append(PlannedUnit(
            unit.id, unit.kind, unit.content_hash, unit.pages, len(unit.element_ids),
            tuple(sorted(counts.items())), sum(len(t.issue_ids) for t in targets), status, length, digest,
        ))

    return tuple(rows)


def preview_review(
    base: StoredSnapshot, config: ReviewConfig, *, max_units: int | None = None,
) -> ReviewPlan:
    """현재 세대에서 지정한 정책의 요청 범위와 전송량을 인증·전송 없이 계산한다."""

    if type(base) is not StoredSnapshot:
        raise ReviewError("INTEGRITY", {"path": "base"})

    if max_units is not None and (type(max_units) is not int or max_units < 0):
        raise ReviewError("CONFIG", {"path": "max_units"})

    snapshot = base.snapshot
    policy, digest, _ = _request_policy(snapshot, base.source_bytes, config, authenticate=False)
    encoder = json.JSONEncoder(ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)
    original = snapshot.review_policy

    try:
        changed = original is None or encoder.encode(asdict(original)) != encoder.encode(asdict(policy))
    except (TypeError, ValueError, OverflowError, RecursionError) as exc:
        raise ReviewError("INTEGRITY", {"path": "review_policy"}) from exc

    before = _state(evaluate(snapshot)) if changed else None
    selected = replace(snapshot, review_policy=policy, approval=None) if changed else snapshot
    context = explain(selected)
    current = _state(context.assessment)
    units = _plan_units(base, config, policy, digest, context, max_units)
    eligible = set(current.open_issue_ids).difference(item.issue_id for item in snapshot.human_decisions)
    waiting = {key for r in context.checks if r.status == "pending" for key in r.target.issue_ids}
    ready = [row for row in units if row.status == "ready"]
    pages = tuple(sorted({page for row in ready for page in row.pages}))
    size = sum(row.request_bytes for row in ready)
    unknown = sum(row.status == "unmeasured" for row in units)
    reserve = min(unknown, config.max_calls - len(ready))
    upper = len(ready) + reserve

    return ReviewPlan(
        base.snapshot_id, base.generation, snapshot.document.doc_id, policy.instruction_version,
        digest, changed, before or current, current, units, tuple(sorted(waiting & eligible)), max_units,
        config.max_calls, config.max_request_bytes, config.max_output_tokens, len(ready), size, pages,
        upper, size + reserve * config.max_request_bytes, upper * config.max_output_tokens,
    )
