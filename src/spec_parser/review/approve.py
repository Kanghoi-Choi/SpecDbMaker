"""사람이 확인한 버전과 검수 근거에 최종 승인을 묶는다."""

from __future__ import annotations

import copy
import re
from dataclasses import replace

from spec_parser.review.state import evaluate
from spec_parser.types import Approval, ApprovalError, ApprovalRequest, ReviewError, Snapshot


def approve_snapshot(snapshot: Snapshot, current_id: str, approval: ApprovalRequest) -> Snapshot:
    """현재 문서와 검수 결과가 모두 준비된 경우에만 승인 후보를 만든다."""
    digest = re.compile("[0-9a-f]{64}")

    if (
        type(snapshot) is not Snapshot or type(approval) is not ApprovalRequest
        or type(current_id) is not str or not digest.fullmatch(current_id)
        or type(approval.expected_snapshot_id) is not str or not digest.fullmatch(approval.expected_snapshot_id)
        or type(approval.actor) is not str or not approval.actor.strip()
    ):
        raise ApprovalError("INVALID_INPUT", {})

    try:
        approval.actor.encode("utf-8")
    except UnicodeError as exc:
        raise ApprovalError("INVALID_INPUT", {"path": "actor"}) from exc

    if approval.expected_snapshot_id != current_id:
        raise ApprovalError("STALE_SNAPSHOT", {})

    try:
        assessment = evaluate(snapshot)

        if assessment.state == "approved":
            return snapshot

        if assessment.state != "ready_for_approval":
            raise ApprovalError("NOT_READY", {
                "open_issue_ids": list(assessment.open_issue_ids),
                "missing_unit_ids": list(assessment.missing_unit_ids),
            })

        record = Approval(approval.actor.strip(), assessment.document_hash, assessment.evidence_hash)
        candidate = replace(copy.deepcopy(snapshot), approval=record)
        del assessment

        if evaluate(candidate).state != "approved":
            raise ApprovalError("INTEGRITY", {"path": "approval"})

        return candidate
    except ReviewError as exc:
        raise ApprovalError("INTEGRITY", exc.details) from exc
