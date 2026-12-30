"""사람이 선택한 검수 의견으로 한 판의 수정안 구성."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, replace
from typing import Literal

from spec_parser.review.correction_io import decode_corrections
from spec_parser.review.feedback import _canonical, _is_digest
from spec_parser.review.feedback_report import FeedbackOpinion, FeedbackReport, FeedbackTarget
from spec_parser.review.preview import CorrectionPreview, preview_corrections
from spec_parser.review.preview_evidence import current_issues, evidence_options
from spec_parser.review.state import explain
from spec_parser.types import (
    Change, CorrectionError, CorrectionSet, Element, Fragment, Issue, Resolution, StoredSnapshot, TableContent,
    recheck_text,
)


@dataclass(frozen=True, slots=True)
class DraftChoice:
    scope: Literal["edition", "cells"]
    issue_id: str
    opinion: FeedbackOpinion
    action: Literal["empty", "fixed", "rejected"]
    reason: str
    evidence: tuple[Fragment, ...]


@dataclass(frozen=True, slots=True)
class ChoiceOrigin:
    choice: DraftChoice
    question: str
    choice_label: str
    sources: tuple[tuple[str, str, int], ...]
    alternatives: int


@dataclass(frozen=True, slots=True)
class FeedbackPreview:
    preview: CorrectionPreview
    slug: str
    origins: tuple[ChoiceOrigin, ...]


def _targets(report: FeedbackReport, slug: str) -> dict[tuple[str, str], FeedbackTarget]:
    return {
        (target.scope, target.item.ref["id"]): target for target in report.targets if target.item.ref["slug"] == slug
    }


def _check_choice(base: StoredSnapshot, target: FeedbackTarget, choice: DraftChoice, parsed: str) -> None:
    item = target.item
    ref = item.ref
    current = target.current
    path = f"choices[{choice.issue_id}]"

    if target.status != "matched" or target.reasons or current is None or current.issue_status != "open":
        raise CorrectionError("INVALID_CORRECTION", {"path": path, "reason": "RECHECK"})

    if item.snapshot_id != base.snapshot_id or current.snapshot_id != base.snapshot_id:
        raise CorrectionError("STALE_SNAPSHOT", {})

    doc = base.snapshot.document

    if (
        (item.spec.kind, item.spec.version) != (doc.spec.kind, doc.spec.version) or current.spec != doc.spec
        or ref["source"] != doc.doc_id or current.source != doc.doc_id or current.generation != base.generation
        or ref["parsed"] != parsed or current.parsed != parsed
        or current.doc != ref["doc"] or current.binding != ref["binding"]
    ):
        raise CorrectionError("INVALID_CORRECTION", {"path": path, "reason": "TARGET_MISMATCH"})

    opinion = choice.opinion

    if (
        type(opinion) is not FeedbackOpinion or type(opinion.sources) is not tuple or not opinion.sources
        or any(type(pair) is not tuple or len(pair) != 2 or any(type(k) is not int or k < 1 for k in pair)
               for pair in opinion.sources)
        or opinion not in target.opinions
        or opinion.kind in ("hold", "compare", "note") or opinion.kind == "same" and choice.action != "rejected"
    ):
        raise CorrectionError("INVALID_CORRECTION", {"path": path, "reason": "OPINION_REQUIRED"})

    if (
        choice.action not in ("empty", "fixed", "rejected")
        or choice.action == "empty" and (choice.scope != "cells" or current.cell_state != "unread")
        or type(choice.reason) is not str or not choice.reason.strip()
        or type(choice.evidence) is not tuple or not choice.evidence
        or any(type(part) is not Fragment for part in choice.evidence)
    ):
        raise CorrectionError("INVALID_CORRECTION", {"path": path, "reason": "DECISION_REQUIRED"})


def _cell_key(target: FeedbackTarget, issue: Issue) -> tuple[str, int, int]:
    ref = target.item.ref

    if any(type(ref[k]) is not int or ref[k] < 1 for k in ("row", "col")):
        raise CorrectionError("INVALID_CORRECTION", {"path": "choices", "reason": "CELL_TARGET"})

    owner, row, column = ref["owner"], ref["row"] - 1, ref["col"] - 1

    if {"id": owner, "row": row, "column": column} not in issue.targets:
        raise CorrectionError("INVALID_CORRECTION", {"path": "choices", "reason": "CELL_TARGET"})

    return owner, row, column


def _empty_change(element: Element, positions: set[tuple[int, int]]) -> Change:
    table = element.content

    if not isinstance(table, TableContent):
        raise CorrectionError("INVALID_CORRECTION", {"path": "choices", "reason": "CELL_TARGET"})

    cells = []
    found = set()

    for cell in table.cells:
        position = cell.row, cell.column

        if position in positions:
            if cell.value_state != "unread" or not cell.fragments or cell.nested_table_ids:
                raise CorrectionError("INVALID_CORRECTION", {"path": "choices", "reason": "COMPLETE_CHANGE_REQUIRED"})

            cell = replace(cell, value_state="empty", text="")
            found.add(position)

        cells.append(cell)

    if found != positions:
        raise CorrectionError("INVALID_CORRECTION", {"path": "choices", "reason": "CELL_TARGET"})

    changed = replace(element, content=replace(table, cells=tuple(cells)))

    return Change("elements", "put", element.id, changed)


def _combine(
    base: StoredSnapshot,
    changes: tuple[Change, ...],
    empty: dict[str, set[tuple[int, int]]],
) -> tuple[Change, ...]:
    elements = {item.id: item for item in base.snapshot.document.elements}
    combined = list(changes)

    for key in sorted(empty):
        if key not in elements:
            raise CorrectionError("INVALID_CORRECTION", {"path": "choices", "reason": "CELL_TARGET"})

        combined.append(_empty_change(elements[key], empty[key]))

    if len({(item.collection, item.key) for item in combined}) != len(combined):
        raise CorrectionError("INVALID_CORRECTION", {"path": "changes", "reason": "DUPLICATE"})

    return tuple(combined)


def _select(
    base: StoredSnapshot,
    report: FeedbackReport,
    targets: dict[tuple[str, str], FeedbackTarget],
    choices: tuple[DraftChoice, ...],
) -> tuple[dict[str, set[tuple[int, int]]], tuple[Resolution, ...]]:
    issues = current_issues(base.snapshot, {choice.issue_id for choice in choices})
    parsed = hashlib.sha256(_canonical(base.snapshot.document)).hexdigest()
    selected = {}
    empty = {}

    for choice in choices:
        key = choice.issue_id
        target = targets.get((choice.scope, key))

        if choice.scope not in ("edition", "cells") or target is None or key not in issues:
            raise CorrectionError("INVALID_CORRECTION", {"path": "choices", "reason": "ISSUE_REQUIRED"})

        if key in selected:
            raise CorrectionError("INVALID_CORRECTION", {"path": "choices", "reason": "DUPLICATE"})

        _check_choice(base, target, choice, parsed)
        _sources(report, target, choice)

        if choice.scope == "cells":
            owner, row, column = _cell_key(target, issues[key])

            if choice.action == "empty":
                positions = empty.setdefault(owner, set())

                if (row, column) in positions:
                    raise CorrectionError("INVALID_CORRECTION", {"path": "choices", "reason": "DUPLICATE"})

                positions.add((row, column))

        action = "fixed" if choice.action == "empty" else choice.action
        selected[key] = Resolution(key, action, choice.reason, choice.evidence)

    return empty, tuple(selected.values())


def draft_corrections(
    base: StoredSnapshot,
    report: FeedbackReport,
    slug: str,
    actor: str,
    choices: tuple[DraftChoice, ...],
    changes: tuple[Change, ...] = (),
) -> CorrectionSet:
    """선택한 의견에 사람이 정한 전체 변경과 지적별 근거를 연결한다."""
    if (
        type(base) is not StoredSnapshot or type(report) is not FeedbackReport
        or type(slug) is not str or not slug.strip() or type(actor) is not str or not actor.strip()
        or type(choices) is not tuple or not choices or any(type(choice) is not DraftChoice for choice in choices)
        or type(changes) is not tuple or any(type(change) is not Change for change in changes)
    ):
        raise CorrectionError("INVALID_CORRECTION", {"path": "choices", "reason": "DECISION_REQUIRED"})

    try:
        empty, resolutions = _select(base, report, _targets(report, slug), choices)

        if not changes and any(item.action == "fixed" for item in choices):
            raise CorrectionError("INVALID_CORRECTION", {"path": "changes", "reason": "COMPLETE_CHANGE_REQUIRED"})

        combined = _combine(base, changes, empty)
        corrections = CorrectionSet(1, base.snapshot_id, actor, combined, resolutions)

        return decode_corrections(_canonical(corrections))
    except (AttributeError, ValueError, KeyError, TypeError, IndexError, OverflowError, RecursionError) as exc:
        raise CorrectionError("INVALID_CORRECTION", {"path": "choices", "reason": "SCHEMA"}) from exc


def preview_feedback(
    base: StoredSnapshot,
    report: FeedbackReport,
    slug: str,
    actor: str,
    choices: tuple[DraftChoice, ...],
    changes: tuple[Change, ...] = (),
) -> FeedbackPreview:
    """수정안과 의견 출처를 별도로 유지한 채 변경의 영향을 미리 본다."""
    draft = draft_corrections(base, report, slug, actor, choices, changes)
    result = preview_corrections(base, _canonical(draft))
    targets = _targets(report, slug)
    origins = []

    for choice in choices:
        target = targets[choice.scope, choice.issue_id]
        sources = _sources(report, target, choice)
        label = target.item.choices[choice.opinion.choice] if choice.opinion.choice else "직접 답변"
        origins.append(ChoiceOrigin(choice, target.item.question, label, sources, len(target.opinions) - 1))

    return FeedbackPreview(result, slug, tuple(origins))


def _sources(
    report: FeedbackReport,
    target: FeedbackTarget,
    choice: DraftChoice,
) -> tuple[tuple[str, str, int], ...]:
    opinion = choice.opinion
    error = CorrectionError("INVALID_CORRECTION", {"path": "sources", "reason": "SOURCE_MISMATCH"})

    if tuple(sorted(set(opinion.sources))) != opinion.sources:
        raise error

    result = []

    for number, row in opinion.sources:
        if not 1 <= number <= len(report.files):
            raise error

        source = report.files[number - 1]

        if (
            type(source.number) is not int or source.number != number or source.scope != target.scope
            or source.problem is not None or not _is_digest(source.sha256)
            or type(source.entry_count) is not int or source.entry_count != len(source.rows)
            or not 1 <= row <= len(source.rows)
        ):
            raise error

        original = source.rows[row - 1]

        if (
            type(original.row) is not int or original.row != row or original.status != target.status
            or original.reasons != target.reasons or original.current != target.current
            or original.item is not target.item and _canonical(original.item) != _canonical(target.item)
            or (original.choice, original.text, original.memo) != (opinion.choice, opinion.text, opinion.memo)
        ):
            raise error

        result.append((source.path.name, source.sha256, row))

    return tuple(result)


def draft_recheck(base: StoredSnapshot, issue_id: str, *, actor: str, reason: str) -> bytes:
    """자동 해소된 지적 한 건을 다시 검토하기 위한 수정안을 준비한다."""
    if (
        type(base) is not StoredSnapshot or not _is_digest(base.snapshot_id) or not _is_digest(issue_id)
        or not recheck_text(actor) or not recheck_text(reason)
    ):
        raise CorrectionError("INVALID_CORRECTION", {"path": "reopen", "reason": "DECISION_REQUIRED"})

    context = explain(base.snapshot)

    if issue_id not in context.assessment.automatic_issue_ids:
        raise CorrectionError("INVALID_CORRECTION", {"path": "reopen", "reason": "NOT_AUTOMATIC"})

    target = next(row.target for row in context.checks if issue_id in row.target.issue_ids)
    issue = current_issues(base.snapshot, {issue_id})[issue_id]
    source = {_canonical(item) for item in issue.evidence["fragments"]}
    options = dict.fromkeys(replace(f, role="evidence") for f in evidence_options(base.snapshot, issue_id))
    evidence = tuple(f for f in options if (f.page, f.bbox) in target.locations and _canonical(f) in source)

    if not evidence:
        raise CorrectionError("INVALID_CORRECTION", {"path": "reopen", "reason": "EVIDENCE_MISMATCH"})

    entry = Resolution(issue_id, "reopen", reason, evidence)

    try:
        data = _canonical(CorrectionSet(1, base.snapshot_id, actor, (), (entry,)))
        decode_corrections(data)
    except (ValueError, TypeError, OverflowError, RecursionError) as exc:
        raise CorrectionError("INVALID_CORRECTION", {"path": "reopen", "reason": "SCHEMA"}) from exc

    return data
