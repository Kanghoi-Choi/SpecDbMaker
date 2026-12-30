"""현재 근거가 있는 검수 대상만 배정하고 자동 해소 여부를 판정한다."""

from __future__ import annotations

import hashlib
import json
from collections import defaultdict
from dataclasses import dataclass, replace

from spec_parser.review.targets import CheckTarget, header_checks, reading
from spec_parser.types import Box, DocumentData, FigureContent, Issue, JsonValue, ReviewRecord, TableContent, Unit


@dataclass(frozen=True, slots=True)
class CheckResult:
    target: CheckTarget
    status: str
    observed: tuple[str, ...]
    reason: str
    conflicts: tuple[str, ...]
    pending: tuple[str, ...]


def _owners(document: DocumentData) -> dict[tuple[int, Box], str | None]:
    owners = {}
    groups = [(s.id, (s.anchor,)) for s in document.sections]

    for element in document.elements:
        groups.append((element.id, element.fragments))

        if isinstance(element.content, TableContent):
            groups.extend((element.id, cell.fragments) for cell in element.content.cells)

    for identifier, fragments in groups:
        for fragment in fragments:
            key = fragment.page, fragment.bbox

            if owners.setdefault(key, identifier) != identifier:
                owners[key] = None

    return owners


def check_plan(document: DocumentData, units: tuple[Unit, ...]) -> dict[str, tuple[CheckTarget, ...]]:
    candidates = header_checks(document)

    if not candidates:
        return {}

    owners = _owners(document)
    by_id = {unit.id: unit for unit in units}
    issues = {issue.id: issue for issue in document.issues}
    plans = defaultdict(list)

    for candidate in candidates:
        unit = by_id.get(candidate.unit_id)

        if (
            unit is None or not set(candidate.element_ids).issubset(unit.element_ids)
            or any(page not in unit.pages for page, _ in candidate.locations)
        ):
            continue

        if all(
            owners.get((point["page"], tuple(point["bbox"]))) in candidate.element_ids
            for key in candidate.issue_ids for point in issues[key].targets
        ):
            plans[unit.id].append(candidate)

    return {key: tuple(rows) for key, rows in plans.items()}


def _related(document: DocumentData) -> dict[str, set[str]]:
    elements = {e.id: e for e in document.elements}
    sections = {s.id: s for s in document.sections}
    edges = defaultdict(set)

    for element in document.elements:
        ids = set(element.related_ids)

        if isinstance(element.content, TableContent):
            ids.update(key for cell in element.content.cells for key in cell.nested_table_ids)

        for key in ids.intersection(elements):
            edges[element.id].add(key)
            edges[key].add(element.id)

    result = {}

    for key in elements:
        if key in result:
            continue

        pending = [key]
        related = set()
        members = set()

        while pending:
            identifier = pending.pop()

            if identifier in members:
                continue

            members.add(identifier)
            element = elements[identifier]
            pending.extend(edges[identifier] - members)

            if element.merge:
                related.update(element.merge.source_ids)

            if element.section_id:
                related.update(sections[element.section_id].path)

            if isinstance(element.content, FigureContent):
                related.update(element.content.assets)

        related.update(members)
        result.update(dict.fromkeys(members, related))

    return result


def _conflict_index(
    issues: tuple[Issue, ...],
    assigned: set[str],
) -> tuple[dict[str, set[str]], dict[int, list[tuple[Box | None, str]]]]:
    blocked = defaultdict(set)
    regions = defaultdict(list)

    for issue in issues:
        sources = issue.evidence.get("candidates")
        ids = {v["id"] for v in issue.targets if "id" in v}

        if type(sources) is list:
            ids.update(v["id"] for v in sources if type(v) is dict and type(v.get("id")) is str)

        for key in ids:
            blocked[key].add(issue.id)

        if issue.code == "TABLE_HEADER_CONFIRM" and issue.id in assigned:
            continue

        boxes = set()
        pending = [*issue.targets, issue.evidence]

        while pending:
            value = pending.pop()

            if type(value) is dict:
                if type(value.get("page")) is int and "bbox" in value:
                    box = value["bbox"]
                    boxes.add((value["page"], tuple(box) if box else None))

                pending.extend(value.values())
            elif type(value) is list:
                pending.extend(value)

        for page, box in boxes:
            regions[page].append((box, issue.id))

    return dict(blocked), dict(regions)


def _conflicts(
    target: CheckTarget,
    related: dict[str, set[str]],
    blocked: dict[str, set[str]],
    regions: dict[int, list[tuple[Box | None, str]]],
) -> tuple[str, ...]:
    found = set()

    for owner in target.element_ids:
        for identifier in related[owner]:
            found.update(blocked.get(identifier, ()))

    for page, box in target.locations:
        for other, key in regions.get(page, ()):
            if other is None or (
                max(box[0], other[0]) < min(box[2], other[2])
                and max(box[1], other[1]) < min(box[3], other[3])
            ):
                found.add(key)

    return tuple(sorted(found.difference(target.issue_ids)))


def _result(
    target: CheckTarget,
    answer: dict[str, JsonValue] | None,
    conflicts: tuple[str, ...],
    pending: tuple[str, ...],
) -> CheckResult:
    observed = tuple(answer["observed"]) if answer else ()
    reason = answer["reason"] if answer else ""

    if answer and answer["verdict"] != "match":
        status = answer["verdict"]
    elif answer and tuple(reading(value) for value in observed) != target.expected:
        status = "mismatch"
    elif conflicts:
        status = "conflict"
    elif pending or not answer:
        status = "pending"
    else:
        status = "match"

    return CheckResult(target, status, observed, reason, conflicts, pending)


def check_results(
    document: DocumentData,
    units: tuple[Unit, ...],
    plan: dict[str, tuple[CheckTarget, ...]],
    reviews: dict[str, ReviewRecord],
    issues: tuple[Issue, ...],
    *,
    held: tuple[str, ...] = (),
) -> tuple[CheckResult, ...]:
    if not plan:
        return ()

    related = _related(document)
    assigned = {key for rows in plan.values() for target in rows for key in target.issue_ids}
    blocked, regions = _conflict_index(issues, assigned)
    missing = defaultdict(set)

    for unit in units:
        if unit.id not in reviews:
            for page in unit.pages:
                missing[page].add(unit.id)

    results = []

    for unit in units:
        record = reviews.get(unit.id)

        for index, target in enumerate(plan.get(unit.id, ())):
            answer = record.response["checks"][index] if record else None
            conflicts = _conflicts(target, related, blocked, regions)
            pending = {key for page, _ in target.locations for key in missing[page]}
            results.append(_result(target, answer, conflicts, tuple(sorted(pending))))

    return _coordinate(results, related, held)


def _coordinate(
    results: list[CheckResult],
    related: dict[str, set[str]],
    held: tuple[str, ...],
) -> tuple[CheckResult, ...]:
    updated = list(results)
    negative = {"error", "uncertain", "mismatch"}
    reopened = set(held)

    for indices in _peer_groups(results, related):
        if len(indices) < 2:
            continue

        peers = [results[i] for i in indices]
        eligible = {key for row in peers if row.status not in negative for key in row.target.issue_ids}
        blockers = {key for row in peers for key in row.conflicts} - eligible
        # 줄 ID만 가진 지적도 연결된 다른 대상을 보류해야 한다.
        blockers.update(eligible & reopened)
        blockers.update(key for row in peers if row.status in negative for key in row.target.issue_ids)
        pending = tuple(sorted({key for row in peers for key in row.pending}))

        for index in indices:
            row = results[index]
            conflicts = tuple(sorted(blockers.difference(row.target.issue_ids)))
            status = row.status

            if status not in negative:
                status = "conflict" if conflicts else "pending" if pending else "match"

            updated[index] = replace(row, status=status, conflicts=conflicts, pending=pending)

    return tuple(updated)


def response_bindings(
    bindings: dict[str, str],
    plan: dict[str, tuple[CheckTarget, ...]],
    reviews: list[ReviewRecord],
) -> dict[str, str]:
    updated = bindings.copy()
    encoder = json.JSONEncoder(ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)

    for record in reviews:
        response = record.response

        for target, answer in zip(plan.get(record.unit_id, ()), response["checks"], strict=True):
            if _result(target, answer, (), ()).status == "match":
                continue

            for key in target.issue_ids:
                objection = [
                    "check_objection", bindings[key], record.policy_hash, record.unit_id,
                    record.content_hash, response["check_set"], answer,
                ]
                updated[key] = hashlib.sha256(encoder.encode(objection).encode("utf-8")).hexdigest()

    return updated


def _peer_groups(results: list[CheckResult], related: dict[str, set[str]]) -> list[list[int]]:
    groups = defaultdict(list)
    links = []

    for i, row in enumerate(results):
        keys = {frozenset(related[key]) for key in row.target.element_ids}
        links.append(keys)

        for key in keys:
            groups[key].append(i)

    seen = set()
    peers = []

    for i in range(len(results)):
        if i in seen:
            continue

        component = []
        pending = [i]

        while pending:
            index = pending.pop()

            if index in seen:
                continue

            seen.add(index)
            component.append(index)

            for key in links[index]:
                pending.extend(groups.pop(key, ()))

        peers.append(sorted(component))

    return peers
