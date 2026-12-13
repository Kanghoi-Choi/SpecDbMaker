"""검수 상태 계산을 공개한다."""

from __future__ import annotations

from spec_parser.review.state import evaluate
from spec_parser.types import DocumentState, Snapshot


def state_of(snapshot: Snapshot) -> DocumentState:
    return evaluate(snapshot).state
