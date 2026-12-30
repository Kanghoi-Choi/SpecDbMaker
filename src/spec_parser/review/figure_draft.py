"""직접 확인한 그림의 지적과 원문을 하나의 수정안으로 묶는다."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, replace
from typing import Literal

from spec_parser.review.correction_io import decode_corrections
from spec_parser.review.feedback import _canonical, _is_digest
from spec_parser.review.figure_cases import FigureCase, figure_cases
from spec_parser.types import (
    Change, CorrectionError, CorrectionSet, Element, Excluded, Resolution, StoredSnapshot, recheck_text,
)


@dataclass(frozen=True, slots=True)
class FigureChoice:
    case_id: str
    binding: str
    as_figure: bool
    caption: Literal["printed", "absent"]
    grids_checked: bool
    reason: str


def _selected(
    base: StoredSnapshot, choices: tuple[FigureChoice, ...],
) -> tuple[tuple[FigureCase, FigureChoice], ...]:
    """한 그림마다 확인한 버전·근거와 사용자의 명시적 판단을 대조한다."""

    requested = {}
    details = {"path": "choices", "reason": "DECISION_REQUIRED"}

    for choice in choices:
        if (type(choice) is not FigureChoice or type(choice.case_id) is not str or choice.case_id in requested
                or type(choice.binding) is not str or not _is_digest(choice.binding) or choice.as_figure is not True
                or type(choice.caption) is not str or choice.caption not in ("printed", "absent")
                or type(choice.grids_checked) is not bool or not recheck_text(choice.reason)):
            raise CorrectionError("INVALID_CORRECTION", details)

        requested[choice.case_id] = choice

    selected = []

    for row in figure_cases(base.snapshot):
        choice = requested.get(row.case.id)

        if choice is None:
            continue

        if (row.binding != choice.binding or choice.caption != ("printed" if row.caption is not None else "absent")
                or choice.grids_checked != bool(row.grid_count)):
            raise CorrectionError("INVALID_CORRECTION", {"path": "choices", "reason": "TARGET_MISMATCH"})

        selected.append((row, choice))

    if len(selected) != len(choices):
        raise CorrectionError("INVALID_CORRECTION", {"path": "choices", "reason": "RECHECK"})

    return tuple(selected)


def _confirmed_figure(element: Element, row: FigureCase) -> Element:
    """캡션을 구성한 원래 순서와 글자 위치를 보존하고 조각 번호만 다시 매긴다."""

    positions = {i: n for n, i in enumerate(i for i, f in enumerate(element.fragments) if i == 0 or f.role == "caption")}
    maps = []

    for entry in element.maps:
        if entry.inserted:
            maps.append(entry)
        elif entry.field == "caption.text" and entry.fragment in positions and entry.fragment != 0:
            maps.append(replace(entry, fragment=positions[entry.fragment]))
        else:
            raise CorrectionError("INVALID_CORRECTION", {"path": "choices", "reason": "EVIDENCE_MISMATCH"})

    return replace(element, fragments=(row.region, *row.captions), maps=tuple(maps), uncertain=False)


def _figure_changes(
    base: StoredSnapshot, selected: tuple[tuple[FigureCase, FigureChoice], ...],
) -> tuple[Change, ...]:
    """그림이 있는 쪽마다 기존 제외 근거 뒤에 선택한 모든 그림 영역을 붙인다."""

    document = base.snapshot.document
    elements = {element.id: element for element in document.elements}
    additions = {}
    changed = []

    for row, _ in selected:
        element = elements[row.case.object_ids[0]]
        additions.setdefault(row.region.page, []).append(Excluded("figure_internal", row.region))
        changed.append(Change("elements", "put", element.id, _confirmed_figure(element, row)))

    pages = []

    for page in document.pages:
        if page.number in additions:
            updated = replace(page, excluded=(*page.excluded, *additions[page.number]))
            pages.append(Change("pages", "put", page.number, updated))

    return (*pages, *changed)


def _figure_resolutions(
    base: StoredSnapshot, selected: tuple[tuple[FigureCase, FigureChoice], ...],
) -> tuple[Resolution, ...]:
    """원래 내부 문자와 캡션을 남기고 각 지적에 사용자가 확인한 이유를 연결한다."""

    elements = {e.id: e for e in base.snapshot.document.elements}
    results = []

    for row, choice in selected:
        original = elements[row.case.object_ids[0]]
        scope = "내부 표 후보까지 포함해 한 그림으로 확인" if row.grid_count else "한 그림으로 확인"
        decided = [
            Resolution(row.structure_id, "fixed", f"{scope}. {choice.reason}", original.fragments),
            Resolution(row.kind_id, "fixed", f"원문 그림과 내부 글자 범위 확인. {choice.reason}", (row.region,)),
        ]

        if row.missing_id is not None:
            decided.append(Resolution(row.missing_id, "rejected", f"인쇄 캡션이 없음을 확인. {choice.reason}", (row.region,)))

        for key, part in row.orientations:
            decided.append(Resolution(key, "fixed", f"그림 안쪽의 문자로 분리. {choice.reason}", (part,)))

        if tuple(sorted(r.issue_id for r in decided)) != row.case.issue_ids:
            raise CorrectionError("INVALID_CORRECTION", {"path": "choices", "reason": "EVIDENCE_MISMATCH"})

        results.extend(decided)

    return tuple(results)


def draft_figures(
    base: StoredSnapshot, choices: tuple[FigureChoice, ...], *, expected_snapshot_id: str,
    expected_generation: int, actor: str,
) -> bytes:
    """직접 확인한 그림과 같은 판의 현재 근거만 한 수정안으로 준비한다."""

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

        selected = _selected(base, choices)
        changes = _figure_changes(base, selected)
        resolutions = _figure_resolutions(base, selected)
        data = _canonical(CorrectionSet(1, expected_snapshot_id, actor, changes, resolutions))
        decode_corrections(data)
    except (AttributeError, KeyError, ValueError, TypeError, IndexError, OverflowError, RecursionError) as exc:
        raise CorrectionError("INVALID_CORRECTION", {"path": "choices", "reason": "SCHEMA"}) from exc

    return data
