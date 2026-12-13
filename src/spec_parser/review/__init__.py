"""검수 상태 계산과 사람의 수정 요청 처리를 공개한다."""

from __future__ import annotations

from spec_parser.review.correct import apply_changes
from spec_parser.review.state import evaluate
from spec_parser.types import CorrectionSet, DocumentState, Snapshot


def state_of(snapshot: Snapshot) -> DocumentState:
    return evaluate(snapshot).state


def correct(snapshot: Snapshot, current_id: str, corrections: CorrectionSet) -> Snapshot:
    return apply_changes(snapshot, current_id, corrections)
