"""관련 지적 때문에 보류된 대상을 원인과 함께 한 번씩 찾아볼 순서로 묶는다."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass

from spec_parser.review.audit import ReviewAudit
from spec_parser.types import ReviewError


@dataclass(frozen=True, slots=True)
class ConflictBatch:
    first: tuple[str, ...]
    together: tuple[str, ...]
    later: tuple[str, ...]
    issue_ids: tuple[str, ...]
    outside_ids: tuple[str, ...]


def _batches(owners: dict[str, str], blocked: dict[str, tuple[str, ...]]) -> tuple[ConflictBatch, ...]:
    """묶음 간 연결을 한 번만 따라가고 목록 밖의 충돌은 따로 표시한다."""

    order = {key: i for i, key in enumerate(dict.fromkeys(owners.values()))}
    keep = {owner for key, owner in owners.items() if key not in blocked}
    graph = defaultdict(set)
    pending = defaultdict(list)
    external = defaultdict(set)

    for key, ids in blocked.items():
        if key not in owners or not ids or key in ids or len(ids) != len(set(ids)):
            raise ReviewError("INTEGRITY", {"path": "conflicts"})

        owner = owners[key]
        pending[owner].append(key)
        neighbors = graph[owner]

        for other in ids:
            if other not in owners:
                external[owner].add(other)
                continue

            cause = owners[other]
            keep.add(cause)
            neighbors.add(cause)
            graph[cause].add(owner)

    remaining = set(graph)
    result = []

    for start in order:
        if start not in remaining:
            continue

        remaining.remove(start)
        stack = [start]
        keys = []

        while stack:
            key = stack.pop()
            keys.append(key)
            adjacent = graph[key].intersection(remaining)
            remaining.difference_update(adjacent)
            stack.extend(adjacent)

        result.append(_batch(sorted(keys, key=order.__getitem__), pending, external, keep))

    return tuple(sorted(result, key=lambda item: (-len(item.later), -len(item.issue_ids))))


def _batch(
    keys: list[str], pending: dict[str, list[str]], external: dict[str, set[str]], keep: set[str],
) -> ConflictBatch:
    """직접 판단할 다른 사유가 남았으면 재계산 목록으로 미루지 않는다."""

    first, together, later = [], [], []
    issues = []
    outside = set()

    for key in keys:
        if not pending.get(key):
            first.append(key)
            continue

        issues.extend(pending[key])

        if key in keep or external.get(key):
            together.append(key)
            outside.update(external.get(key, ()))
        else:
            later.append(key)

    return ConflictBatch(tuple(first), tuple(together), tuple(later), tuple(sorted(issues)), tuple(sorted(outside)))


def conflict_batches(report: ReviewAudit) -> tuple[ConflictBatch, ...]:
    """현재 직접 확인 목록에서 실제로 충돌에 의해 보류된 지적을 원인과 연결한다."""

    owners = {}
    blocked = {}
    seen = set()

    for group in report.direct:
        key = group.case.id

        if key in seen or not group.issues or group.case.issue_ids != tuple(row.id for row in group.issues):
            raise ReviewError("INTEGRITY", {"path": "direct"})

        seen.add(key)

        for row in group.issues:
            if row.id in owners:
                raise ReviewError("INTEGRITY", {"path": "direct"})

            owners[row.id] = key

            if row.reason != "conflict":
                continue

            check = row.check

            if not check or check.status != "conflict" or row.id not in check.target.issue_ids:
                raise ReviewError("INTEGRITY", {"path": "conflicts"})

            blocked[row.id] = check.conflicts

    return _batches(owners, blocked)
