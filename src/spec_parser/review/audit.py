"""사람이 볼 예외와 검수 대기, 자동 해소 및 별도 점검 표본을 나눈다."""

from __future__ import annotations

import hashlib
from collections import defaultdict
from dataclasses import dataclass

from spec_parser.review.automatic import CheckResult, check_plan, check_results
from spec_parser.review.handoff import HandoffUnit, _units
from spec_parser.review.preview import PreviewState, _state
from spec_parser.review.preview_evidence import current_issues
from spec_parser.review.state import ReviewEvaluation, explain
from spec_parser.review.triage import ReviewCase, group_issues
from spec_parser.types import DocumentData, DocumentSpec, Issue, ReviewError, Snapshot


@dataclass(frozen=True, slots=True)
class AuditIssue:
    id: str
    code: str
    message: str
    pages: tuple[int, ...]
    reason: str
    check: CheckResult | None


@dataclass(frozen=True, slots=True)
class AuditCase:
    case: ReviewCase
    issues: tuple[AuditIssue, ...]


@dataclass(frozen=True, slots=True)
class AuditMatch:
    check: CheckResult
    issues: tuple[AuditIssue, ...]


@dataclass(frozen=True, slots=True)
class ReviewAudit:
    doc_id: str
    spec: DocumentSpec
    policy_version: str | None
    current: PreviewState
    direct: tuple[AuditCase, ...]
    waiting: tuple[AuditCase, ...]
    failures: tuple[HandoffUnit, ...]
    automatic: tuple[AuditMatch, ...]
    sample: tuple[AuditMatch, ...]
    seed: int


def _checks(
    snapshot: Snapshot,
    context: ReviewEvaluation,
    issues: tuple[Issue, ...],
    held: set[str],
) -> tuple[CheckResult, ...]:
    if snapshot.review_policy is not None and snapshot.review_policy.instruction_version in ("3", "4", "5"):
        return context.checks

    units = context.assessment.units
    plan = check_plan(snapshot.document, units)

    return check_results(snapshot.document, units, plan, {}, issues, held=tuple(sorted(held)))


def _reason(issue: Issue, check: CheckResult | None, protected: bool) -> str:
    if issue.code in ("UNRESOLVED_STRUCTURE", "ASSET_FAILED", "SOURCE_PAGE"):
        return "required"

    if issue.code == "AI_FINDING":
        return "error"

    if check and check.status in ("error", "uncertain", "mismatch"):
        return check.status

    if protected:
        return "manual"

    if check and check.status in ("pending", "conflict"):
        return check.status

    return "other"


def _cases(document: DocumentData, issues: tuple[Issue, ...], rows: dict[str, AuditIssue]) -> tuple[AuditCase, ...]:
    groups = group_issues(document, issues)
    order = ("required", "error", "mismatch", "manual", "uncertain", "conflict", "other", "pending")
    cases = [AuditCase(group, tuple(rows[key] for key in group.issue_ids)) for group in groups]

    return tuple(sorted(cases, key=lambda item: min(order.index(row.reason) for row in item.issues)))


def _partition(
    snapshot: Snapshot,
    context: ReviewEvaluation,
) -> tuple[tuple[AuditCase, ...], tuple[AuditCase, ...], tuple[AuditMatch, ...]]:
    current = context.assessment
    opened = {key for key in current.open_issue_ids if not key.startswith("review_failed:")}
    matched = set(current.automatic_issue_ids)
    held = opened.intersection(item.issue_id for item in snapshot.human_decisions)
    issues = current_issues(snapshot, opened | matched)

    if issues.keys() != opened | matched or opened & matched:
        raise ReviewError("INTEGRITY", {"path": "issues"})

    checks = _checks(snapshot, context, tuple(issues[key] for key in sorted(opened)), held)
    lookup = {key: result for result in checks for key in result.target.issue_ids}

    if len(lookup) != sum(len(result.target.issue_ids) for result in checks):
        raise ReviewError("INTEGRITY", {"path": "checks"})

    rows = {}
    direct, waiting, automatic = [], [], []

    for key, issue in issues.items():
        check = lookup.get(key)
        pages = tuple(sorted({t["page"] for t in issue.targets if "page" in t}))

        if key in matched:
            if not check or check.status != "match":
                raise ReviewError("INTEGRITY", {"path": "checks"})

            reason = "automatic"
        else:
            reason = _reason(issue, check, key in held)
            (waiting if reason == "pending" else direct).append(issue)

        rows[key] = AuditIssue(key, issue.code, issue.message, pages, reason, check)

    for check in checks:
        items = tuple(rows[key] for key in check.target.issue_ids if key in matched)

        if items:
            automatic.append(AuditMatch(check, items))

    return (_cases(snapshot.document, tuple(direct), rows), _cases(snapshot.document, tuple(waiting), rows),
            tuple(automatic))


def _sample(matches: tuple[AuditMatch, ...], doc_id: str, seed: int, size: int) -> tuple[AuditMatch, ...]:
    if not size or not matches:
        return ()

    prefix = bytes.fromhex(doc_id) + seed.to_bytes(8, "big")
    groups = defaultdict(list)
    ranked = []

    for item in matches:
        target = item.check.target
        digest = hashlib.sha256(prefix + "".join(target.issue_ids).encode("ascii")).digest()
        ranked.append((digest, target.issue_ids, item))

    for _, _, item in sorted(ranked, key=lambda row: row[:2]):
        target = item.check.target
        groups[target.code, target.method, len(target.locations) > 1].append(item)

    chosen = []
    active = list(groups.values())
    offset = 0

    while active and len(chosen) < size:
        chosen.extend(group[offset] for group in active[:size - len(chosen)])
        offset += 1
        active = [group for group in active if len(group) > offset]

    return tuple(chosen)


def review_audit(snapshot: Snapshot, *, sample_size: int = 5, seed: int = 0) -> ReviewAudit:
    """대기와 사람의 확인 대상을 구분하고 실제 자동 해소에서만 표본을 뽑는다."""
    if type(sample_size) is not int or sample_size < 0 or type(seed) is not int or not 0 <= seed < 2 ** 64:
        raise ValueError("sample_size/seed")

    context = explain(snapshot)
    current = context.assessment
    document = snapshot.document
    policy = snapshot.review_policy
    units = _units(snapshot, snapshot, current, current)
    failures = tuple(unit for unit in units if unit.status == "failed")
    direct, waiting, automatic = _partition(snapshot, context)
    sample = _sample(automatic, document.doc_id, seed, sample_size)

    return ReviewAudit(
        document.doc_id, document.spec, policy.instruction_version if policy else None, _state(current),
        direct, waiting, failures, automatic, sample, seed,
    )
