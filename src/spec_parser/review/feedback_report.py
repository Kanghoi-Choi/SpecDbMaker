"""같은 발행 항목의 의견을 출처별로 보존하고 충돌과 재확인 대상을 집계한다."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

from spec_parser.review.feedback import CurrentEvidence, FeedbackFile, FeedbackMatch, PublishedItem, _canonical

_FLAGS = ("duplicate", "conflict", "memo_difference", "hold", "compare", "note", "direct", "correction_review")
_GROUPS = ("edition", "cells", "source", "matched", "recheck", "handled", "blocked", *_FLAGS)


@dataclass(frozen=True, slots=True)
class FeedbackOpinion:
    choice: str
    text: str
    memo: str
    kind: Literal["hold", "compare", "note", "direct", "same", "change"]
    sources: tuple[tuple[int, int], ...]


@dataclass(frozen=True, slots=True)
class FeedbackTarget:
    scope: Literal["edition", "cells", "source"]
    item: PublishedItem
    status: Literal["matched", "recheck", "handled", "blocked"]
    reasons: tuple[str, ...]
    current: CurrentEvidence | None
    opinions: tuple[FeedbackOpinion, ...]
    flags: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class FeedbackReport:
    files: tuple[FeedbackFile, ...]
    targets: tuple[FeedbackTarget, ...]
    relations: dict[tuple[str, str, str], tuple[int, ...]]
    counts: dict[str, int]


def _opinion_kind(choice: str, text: str) -> Literal["hold", "compare", "note", "direct", "same", "change"]:
    if choice == "hold":
        return "hold"

    if choice == "compare":
        return "compare"

    if not choice:
        # 빈 답변과 메모를 구별할 때만 검토 화면의 공백 집합을 쓴다.
        spaces = (
            "\t\n\v\f\r \u00a0\u1680\u2000\u2001\u2002\u2003\u2004\u2005\u2006"
            "\u2007\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000\ufeff"
        )

        return "direct" if text.strip(spaces) else "note"

    return "same" if choice == "same" else "change"


def _opinions(rows: list[tuple[int, FeedbackMatch]]) -> tuple[FeedbackOpinion, ...]:
    groups = {}

    for number, row in rows:
        key = (row.choice, row.text, row.memo)
        groups.setdefault(key, []).append((number, row.row))

    opinions = []

    for (choice, text, memo), sources in sorted(groups.items()):
        kind = _opinion_kind(choice, text)
        opinions.append(FeedbackOpinion(choice, text, memo, kind, tuple(sorted(sources))))

    return tuple(opinions)


def _flags(
    scope: Literal["edition", "cells", "source"],
    status: str,
    opinions: tuple[FeedbackOpinion, ...],
) -> tuple[str, ...]:
    flags = {opinion.kind for opinion in opinions} & {"hold", "compare", "note", "direct"}

    if any(len(opinion.sources) > 1 for opinion in opinions):
        flags.add("duplicate")

    if len(opinions) > 1:
        flags.add("conflict")

        if len({(opinion.choice, opinion.text) for opinion in opinions}) < len(opinions):
            flags.add("memo_difference")
    elif scope != "source" and status == "matched" and opinions[0].kind in ("change", "direct"):
        flags.add("correction_review")

    return tuple(flag for flag in _FLAGS if flag in flags)


def _target(
    scope: Literal["edition", "cells", "source"],
    rows: list[tuple[int, FeedbackMatch]],
) -> FeedbackTarget:
    first = rows[0][1]
    common = (first.item, first.status, first.reasons, first.current)

    for _, row in rows:
        # 사전 동등 비교만으로는 정수 좌표와 실수 좌표의 표현 차이를 구분할 수 없다.
        if row.item is not first.item and _canonical(row.item) != _canonical(first.item):
            raise ValueError("같은 원문 항목의 발행 값이 서로 다릅니다.")

        if (row.status, row.reasons, row.current) != common[1:]:
            raise ValueError("같은 원문 항목의 현재 판정이 서로 다릅니다.")

    opinions = _opinions(rows)
    flags = _flags(scope, first.status, opinions)

    return FeedbackTarget(scope, *common, opinions, flags)


def _anchors(target: FeedbackTarget) -> set[tuple[str, str, str]]:
    item = target.item
    slug = item.ref["slug"]
    issue = item.related_issue_id if target.scope == "source" else item.ref["id"]
    anchors = set()

    if issue:
        anchors.add(("issue", slug, issue))

    if target.scope == "edition":
        owners = [fields[0] for fields in item.location["targets"] if fields]
    else:
        owners = [item.ref["owner"]]

    for owner in owners:
        if isinstance(owner, str) and owner:
            anchors.add(("object", slug, owner))

    return anchors


def _relations(targets: tuple[FeedbackTarget, ...]) -> dict[tuple[str, str, str], tuple[int, ...]]:
    groups = {}

    for number, target in enumerate(targets, 1):
        for key in _anchors(target):
            groups.setdefault(key, []).append(number)

    return {key: tuple(members) for key, members in sorted(groups.items()) if len(members) > 1}


def _counts(files: tuple[FeedbackFile, ...], targets: tuple[FeedbackTarget, ...]) -> dict[str, int]:
    counts = {
        "files": len(files), "accepted_files": 0, "empty_files": 0, "excluded_files": 0,
        "known_rows": 0, "unknown_files": 0, "excluded_rows": 0,
        "rows": 0, "targets": len(targets), "opinions": 0, "duplicate_rows": 0,
    }
    counts.update(dict.fromkeys(_GROUPS, 0))

    for source in files:
        if source.entry_count is None:
            counts["unknown_files"] += 1
        else:
            counts["known_rows"] += source.entry_count

        if source.problem is not None:
            counts["excluded_files"] += 1
            counts["excluded_rows"] += source.entry_count or 0
        else:
            counts["accepted_files"] += 1
            counts["rows"] += len(source.rows)
            counts["empty_files"] += int(not source.rows)

    for target in targets:
        counts["opinions"] += len(target.opinions)

        for group in (target.scope, target.status, *target.flags):
            counts[group] += 1

    counts["duplicate_rows"] = counts["rows"] - counts["opinions"]

    return counts


def summarize_feedback(files: tuple[FeedbackFile, ...]) -> FeedbackReport:
    """한 번에 대조한 의견과 출처를 원문 항목별로 집계한다."""
    grouped = {}

    for number, source in enumerate(files, 1):
        if source.number != number or (source.problem is not None and source.rows):
            raise ValueError("파일 순번이나 제외 파일의 행이 올바르지 않습니다.")

        if source.problem is not None:
            continue

        if source.scope is None or source.entry_count != len(source.rows):
            raise ValueError("정상 파일의 범위나 전체 행 수를 확인할 수 없습니다.")

        for index, row in enumerate(source.rows, 1):
            if row.row != index:
                raise ValueError("대조한 행의 순서가 원래 파일과 다릅니다.")

            ref = row.item.ref
            key = (source.scope, ref["slug"], ref["id"])
            grouped.setdefault(key, []).append((number, row))

    targets = tuple(_target(key[0], grouped[key]) for key in sorted(grouped))
    relations = _relations(targets)
    counts = _counts(files, targets)

    return FeedbackReport(files, targets, relations, counts)
