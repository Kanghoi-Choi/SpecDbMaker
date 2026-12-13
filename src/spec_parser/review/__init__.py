"""검수 상태 계산, AI 대조와 사람의 수정 요청 처리를 공개한다."""

from __future__ import annotations

from spec_parser.review.correct import apply_changes
from spec_parser.review.inspect import inspect_units
from spec_parser.review.state import evaluate
from spec_parser.types import CorrectionSet, DocumentState, ReviewConfig, ReviewDelta, Snapshot


def state_of(snapshot: Snapshot) -> DocumentState:
    return evaluate(snapshot).state


def inspect(snapshot: Snapshot, source_bytes: bytes, config: ReviewConfig) -> ReviewDelta:
    return inspect_units(snapshot, source_bytes, config)


def correct(snapshot: Snapshot, current_id: str, corrections: CorrectionSet) -> Snapshot:
    return apply_changes(snapshot, current_id, corrections)
