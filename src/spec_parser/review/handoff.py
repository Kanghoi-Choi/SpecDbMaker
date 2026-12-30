"""작업 사본의 실제 검수 상태와 직전 세대의 차이를 사람이 확인할 수 있도록 정리한다."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from spec_parser.bundle_store.load import _load_version
from spec_parser.bundle_store.working import _lineage
from spec_parser.confirmed import ApplicationReceipt, recheck_application
from spec_parser.review.feedback import PublishedItem, PublishedList, _canonical, _index_publications
from spec_parser.review.preview import PreviewState, _assessment, _state
from spec_parser.review.preview_evidence import current_issues
from spec_parser.review.triage import group_issues
from spec_parser.types import Assessment, DocumentSpec, ReviewError, Snapshot, StoreError, StoredSnapshot, Unit


@dataclass(frozen=True, slots=True)
class HandoffIssue:
    id: str
    code: str
    message: str
    pages: tuple[int, ...]
    status: Literal["remaining", "reopened", "added", "closed", "automatic"]
    before_binding: str | None
    binding: str | None
    target_pages: tuple[int, ...] = ()


@dataclass(frozen=True, slots=True)
class HandoffUnit:
    id: str
    pages: tuple[int, ...]
    content_hash: str
    status: Literal["reused", "reviewed", "failed", "missing"]
    reason: Literal["success", "failure", "no_policy", "new_unit", "content", "policy", "unreviewed"]
    failure_id: str | None
    failure_code: str | None


@dataclass(frozen=True, slots=True)
class HandoffQuestion:
    id: str
    pages: tuple[int, ...]
    title: str
    question: str
    current: str
    reason: str
    related_issue_id: str | None
    relation: Literal["independent", "open", "closed", "automatic", "changed", "missing"]


@dataclass(frozen=True, slots=True)
class ReviewHandoff:
    bundle_dir: Path
    spec: DocumentSpec
    source: str
    snapshot_id: str
    generation: int
    baseline_id: str
    baseline_generation: int
    before: PreviewState
    current: PreviewState
    issues: tuple[HandoffIssue, ...]
    units: tuple[HandoffUnit, ...]
    expired_failures: tuple[str, ...]
    policy_hash: str | None
    policy_changed: bool
    approved_by: str | None
    approval_cleared: bool
    questions: tuple[HandoffQuestion, ...] | None


def _versions(
    original_dir: Path,
    bundle_dir: Path,
    receipt: ApplicationReceipt | None,
) -> tuple[StoredSnapshot, StoredSnapshot, int, str]:
    current, generation, identifier, parent = _lineage(original_dir, bundle_dir)

    if receipt is not None:
        if type(receipt) is not ApplicationReceipt or receipt.bundle_dir != current.bundle_dir:
            raise StoreError("STORE_INTEGRITY", {"reason": "DIFFERENT_COPY"})

        if receipt.expected_id != current.snapshot_id:
            raise StoreError("STALE_SNAPSHOT", {"reason": "VERSION"})

        result = recheck_application(receipt)

        if result.status == "unchanged":
            parent = None
        elif result.status != "published" or receipt.previous_id != parent:
            raise StoreError("STORE_INTEGRITY", {"reason": "UNCONFIRMED"})

    baseline = current

    if parent is not None:
        baseline = _load_version(current.bundle_dir, (current.generation - 1, parent))

    return current, baseline, generation, identifier


def _policy(snapshot: Snapshot) -> str | None:
    if snapshot.review_policy is None:
        return None

    return hashlib.sha256(_canonical(snapshot.review_policy)).hexdigest()


def _failure_id(unit: Unit, policy_hash: str) -> str:
    key = {"unit_id": unit.id, "content_hash": unit.content_hash, "policy_hash": policy_hash}

    return "review_failed:" + hashlib.sha256(_canonical(key)).hexdigest()


def _missing_reason(
    unit: Unit,
    previous: dict[str, str],
    policy_hash: str | None,
    policy_changed: bool,
) -> str:
    if policy_hash is None:
        return "no_policy"

    if unit.id not in previous:
        return "new_unit"

    if previous[unit.id] != unit.content_hash:
        return "content"

    return "policy" if policy_changed else "unreviewed"


def _units(
    previous: Snapshot,
    current: Snapshot,
    before: Assessment,
    after: Assessment,
) -> tuple[HandoffUnit, ...]:
    policy = _policy(current)
    changed = _policy(previous) != policy
    prior = {unit.id: unit.content_hash for unit in before.units}
    successes = {(row.unit_id, row.content_hash, row.policy_hash)
                 for row in previous.review_records if row.status == "success"}
    successes.difference_update((row.unit_id, row.content_hash, row.policy_hash)
                                for row in current.review_records[len(previous.review_records):]
                                if row.status == "success")
    errors = {(row.unit_id, row.content_hash, row.policy_hash): row.failure_code
              for row in current.review_records if row.status == "failed"}
    failures = {key for key in after.open_issue_ids if key.startswith("review_failed:")}
    pending = set(after.missing_unit_ids)
    rows = []

    for unit in after.units:
        key = unit.id, unit.content_hash, policy
        identifier = _failure_id(unit, policy) if policy and unit.id in pending else None
        failure, code = None, None

        if unit.id not in pending:
            status = "reused" if key in successes else "reviewed"
            reason = "success"
        elif identifier in failures and key in errors:
            status, reason = "failed", "failure"
            failure, code = identifier, errors[key]
            failures.remove(identifier)
        else:
            status = "missing"
            reason = _missing_reason(unit, prior, policy, changed)

        rows.append(HandoffUnit(unit.id, unit.pages, unit.content_hash, status, reason, failure, code))

    if failures:
        raise ReviewError("INTEGRITY", {"path": "review_records"})

    return tuple(rows)


def _issue_rows(
    snapshot: Snapshot,
    identifiers: set[str],
    before: Assessment,
    after: Assessment,
    closed: bool,
) -> list[HandoffIssue]:
    if not identifiers:
        return []

    items = current_issues(snapshot, identifiers)

    if identifiers != items.keys():
        raise ReviewError("INTEGRITY", {"path": "issues"})

    cases = group_issues(snapshot.document, tuple(items.values()))
    pages = {key: case.pages for case in cases for key in case.issue_ids}
    prior = set(before.open_issue_ids)
    automatic = set(after.automatic_issue_ids)
    rows = []

    for key in sorted(identifiers):
        issue = items[key]

        if key in automatic:
            status = "automatic"
        elif closed:
            status = "closed"
        elif key in prior:
            status = "remaining"
        elif key in before.issue_bindings:
            status = "reopened"
        else:
            status = "added"

        rows.append(HandoffIssue(
            key, issue.code, issue.message, pages[key], status,
            before.issue_bindings.get(key), after.issue_bindings.get(key),
            tuple(sorted({target["page"] for target in issue.targets if "page" in target})),
        ))

    return rows


def _issues(
    previous: Snapshot,
    current: Snapshot,
    before: Assessment,
    after: Assessment,
) -> tuple[HandoffIssue, ...]:
    old = {key for key in before.open_issue_ids if not key.startswith("review_failed:")}
    new = {key for key in after.open_issue_ids if not key.startswith("review_failed:")}
    new.update(after.automatic_issue_ids)
    rows = _issue_rows(current, new, before, after, False)
    rows.extend(_issue_rows(previous, old - new, before, after, True))

    return tuple(sorted(rows, key=lambda row: (row.status in ("closed", "automatic"), not row.pages, row.pages, row.id)))


def _question(item: PublishedItem, after: Assessment) -> HandoffQuestion:
    pages = tuple(sorted({shot["page"] for shot in item.location["shots"]}))
    key = item.related_issue_id

    if key is None:
        relation = "independent"
    elif key not in after.issue_bindings:
        relation = "missing"
    elif item.related_binding != after.issue_bindings[key]:
        relation = "changed"
    elif key in after.automatic_issue_ids:
        relation = "automatic"
    else:
        relation = "open" if key in after.open_issue_ids else "closed"

    return HandoffQuestion(
        item.ref["id"], pages, item.location["title"], item.question, item.current, item.reason, key, relation,
    )


def _published(
    publications: tuple[PublishedList, ...],
    slug: str,
    original: StoredSnapshot,
    assessment: Assessment,
) -> tuple[PublishedItem, ...]:
    if not any(publication.scope == "source" for publication in publications):
        raise ValueError

    catalog = _index_publications(publications)

    if catalog.keys() != {(row.scope, row.bundle) for row in publications}:
        raise ValueError

    doc = original.snapshot.document
    parsed = hashlib.sha256(_canonical(doc)).hexdigest()
    pages = {page.number for page in doc.pages}
    matched = False
    selected = {}

    for (scope, _), origin in catalog.items():
        for (edition, key), item in origin.items.items():
            if edition != slug:
                continue

            matched = True
            ref = item.ref

            if (
                item.spec != doc.spec or item.snapshot_id != original.snapshot_id
                or ref["source"] != doc.doc_id or ref["parsed"] != parsed or ref["doc"] != assessment.document_hash
            ):
                raise ValueError

            if scope == "source":
                if any(shot["page"] not in pages for shot in item.location["shots"]):
                    raise ValueError

                if item.related_issue_id and assessment.issue_bindings.get(item.related_issue_id) != item.related_binding:
                    raise ValueError

                selected[key] = item

    if not matched:
        raise ValueError

    return tuple(selected[key] for key in sorted(selected))


def _questions(
    publications: tuple[PublishedList, ...],
    slug: str | None,
    baseline: StoredSnapshot,
    origin: tuple[int, str],
    before: Assessment,
    after: Assessment,
) -> tuple[HandoffQuestion, ...] | None:
    if type(publications) is tuple and not publications and slug is None:
        return None

    try:
        if (
            type(publications) is not tuple or not publications or type(slug) is not str or not slug.strip()
            or any(type(row) is not PublishedList for row in publications)
        ):
            raise ValueError

        if baseline.snapshot_id == origin[1]:
            original, assessment = baseline, before
        else:
            original = _load_version(baseline.bundle_dir, origin)
            assessment = _assessment(original.snapshot)

        items = _published(publications, slug, original, assessment)

        return tuple(_question(item, after) for item in items)
    except (ValueError, TypeError, KeyError, AttributeError, IndexError, RecursionError, OverflowError) as exc:
        raise ReviewError("INTEGRITY", {"path": "publications"}) from exc


def review_handoff(
    original_dir: Path,
    bundle_dir: Path,
    *,
    receipt: ApplicationReceipt | None = None,
    slug: str | None = None,
    publications: tuple[PublishedList, ...] = (),
) -> ReviewHandoff:
    """현재 세대의 실제 근거로 인계한다. 검수 호출이나 승인 요청은 실행하지 않는다."""
    current, previous, generation, identifier = _versions(original_dir, bundle_dir, receipt)
    old, new = previous.snapshot, current.snapshot
    before = _assessment(old)
    after = before if current is previous else _assessment(new)
    ended = set(before.open_issue_ids) - set(after.open_issue_ids)
    expired = tuple(sorted(key for key in ended if key.startswith("review_failed:")))
    policy = _policy(new)
    approved = new.approval.actor if after.state == "approved" else None
    issues = _issues(old, new, before, after)
    units = _units(old, new, before, after)
    questions = _questions(publications, slug, previous, (generation, identifier), before, after)

    return ReviewHandoff(
        current.bundle_dir, new.document.spec, new.document.doc_id, current.snapshot_id, current.generation,
        previous.snapshot_id, previous.generation, _state(before), _state(after), issues, units, expired, policy,
        policy != _policy(old), approved, before.state == "approved" and approved is None, questions,
    )
