"""사람이 한 줄씩 대조한 주석에서 문자 방향 지적별 기각 근거를 준비한다."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass

from spec_parser.review.comment_lines import comment_lines
from spec_parser.review.correction_io import decode_corrections
from spec_parser.review.feedback import _canonical, _is_digest
from spec_parser.types import CorrectionError, CorrectionSet, Resolution, StoredSnapshot, recheck_text


@dataclass(frozen=True, slots=True)
class CommentChoice:
    first_issue_id: str
    binding: str
    matches_left_to_right: bool
    reason: str


def _comment_resolutions(
    base: StoredSnapshot, choices: tuple[CommentChoice, ...],
) -> tuple[Resolution, ...]:
    """주석 줄을 다시 확인하고 사람의 판단이 있는 글자에만 지적별 근거를 남긴다."""

    requested = {}
    details = {"path": "choices", "reason": "DECISION_REQUIRED"}

    for choice in choices:
        if (type(choice) is not CommentChoice or type(choice.first_issue_id) is not str
                or not _is_digest(choice.first_issue_id) or choice.first_issue_id in requested
                or type(choice.binding) is not str or not _is_digest(choice.binding)
                or choice.matches_left_to_right is not True or not recheck_text(choice.reason)):
            raise CorrectionError("INVALID_CORRECTION", details)

        requested[choice.first_issue_id] = choice

    results = []

    for row in comment_lines(base.snapshot):
        choice = requested.pop(row.letters[0][0], None)

        if choice is None:
            continue

        if choice.binding != row.binding:
            raise CorrectionError("INVALID_CORRECTION", {"path": "choices", "reason": "TARGET_MISMATCH"})

        reason = f"주석 한 줄을 왼쪽부터 대조해 원문 순서를 확인함. {choice.reason}"
        results.extend(Resolution(key, "rejected", reason, (part,)) for key, part in row.letters)

    if requested or len({r.issue_id for r in results}) != len(results):
        raise CorrectionError("INVALID_CORRECTION", {"path": "choices", "reason": "RECHECK"})

    return tuple(results)


def draft_comments(
    base: StoredSnapshot, choices: tuple[CommentChoice, ...], *, expected_snapshot_id: str,
    expected_generation: int, actor: str,
) -> bytes:
    """직접 확인한 주석과 같은 판의 현재 근거만 한 수정안으로 준비한다."""

    if (type(base) is not StoredSnapshot or type(choices) is not tuple or not choices or not recheck_text(actor)
            or type(expected_snapshot_id) is not str or not _is_digest(expected_snapshot_id)
            or type(expected_generation) is not int or expected_generation < 1):
        raise CorrectionError("INVALID_CORRECTION", {"path": "choices", "reason": "DECISION_REQUIRED"})

    if (base.snapshot_id != expected_snapshot_id or type(base.generation) is not int
            or base.generation != expected_generation):
        raise CorrectionError("STALE_SNAPSHOT", {})

    try:
        if type(base.source_bytes) is not bytes or hashlib.sha256(base.source_bytes).hexdigest() != base.snapshot.document.doc_id:
            raise CorrectionError("INVALID_CORRECTION", {"path": "choices", "reason": "SOURCE_EVIDENCE"})

        resolutions = _comment_resolutions(base, choices)
        data = _canonical(CorrectionSet(1, expected_snapshot_id, actor, (), resolutions))
        decode_corrections(data)
    except (AttributeError, KeyError, ValueError, TypeError, IndexError, OverflowError, RecursionError) as exc:
        raise CorrectionError("INVALID_CORRECTION", {"path": "choices", "reason": "SCHEMA"}) from exc

    return data
