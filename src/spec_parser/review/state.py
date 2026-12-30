"""검수 단위와 기록의 유효성을 계산한다."""

from __future__ import annotations

import hashlib
import json
from collections import defaultdict, deque
from dataclasses import asdict, dataclass, replace

from spec_parser.review.automatic import CheckResult, check_plan, check_results, response_bindings
from spec_parser.review.extended import extended_plan
from spec_parser.review.protocol import check_request, current_response
from spec_parser.review.targets import CheckTarget
from spec_parser.structure import validate_document
from spec_parser.types import Assessment, Issue, ReviewError, Snapshot, StructureError, Unit, check_snapshot_records


def evaluate(snapshot: Snapshot) -> Assessment:
    return explain(snapshot).assessment


@dataclass(frozen=True, slots=True)
class ReviewEvaluation:
    assessment: Assessment
    plan: dict[str, tuple[CheckTarget, ...]]
    checks: tuple[CheckResult, ...]
    request_bindings: dict[str, str]
    active_issues: tuple[Issue, ...] = ()


def explain(snapshot: Snapshot) -> ReviewEvaluation:
    """현재 문서·검수·사람 처리 근거만으로 상태와 승인용 해시를 계산한다."""

    try:
        check_snapshot_records(snapshot)
        document = snapshot.document
        unresolved = validate_document(document)
    except StructureError as exc:
        raise ReviewError("INTEGRITY", exc.details) from exc
    except (ValueError, RecursionError, OverflowError) as exc:
        raise ReviewError("INTEGRITY", {"path": "snapshot"}) from exc

    recorded = {issue.id: issue for issue in snapshot.issues}
    issues = recorded.copy()
    active = set()

    for issue in unresolved:
        if issue.id in issues and issue != issues[issue.id]:
            raise ReviewError("INTEGRITY", {"path": "issues"})

        issues[issue.id] = issue
        active.add(issue.id)

    # 문서와 원문 근거를 한 번만 JSON 값으로 바꿔 단위 사이에서 읽기 전용으로 공유한다.
    encoder = json.JSONEncoder(ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)

    try:
        content = asdict(replace(document, issues=()))
        del content["issues"]
        encoded = encoder.encode(content).encode("utf-8")
        document_hash = hashlib.sha256(encoded).hexdigest()
        del content
        content = json.loads(encoded)
        del encoded
    except (ValueError, RecursionError, OverflowError) as exc:
        raise ReviewError("INTEGRITY", {"path": "document"}) from exc

    pages = {page["number"]: page for page in content["pages"]}
    sections = {section["id"]: section for section in content["sections"]}
    elements = {element["id"]: element for element in content["elements"]}
    requests = {request["asset_id"]: request for request in content["asset_requests"]}
    related = defaultdict(set)
    element_pages = {}
    page_elements = defaultdict(set)

    for identifier, element in elements.items():
        numbers = {fragment["page"] for fragment in element["fragments"]}
        neighbors = set(element["related_ids"])

        for cell in element["content"].get("cells", ()):
            numbers.update(fragment["page"] for fragment in cell["fragments"])
            neighbors.update(cell["nested_table_ids"])

        for neighbor in neighbors:
            if neighbor in elements:
                related[identifier].add(neighbor)
                related[neighbor].add(identifier)

        element_pages[identifier] = numbers

        for number in numbers:
            page_elements[number].add(identifier)

    starts = [("page", f"page:{number}", {number}, page_elements[number])
              for number, page in sorted(pages.items()) if page["target"]]
    starts.extend(("merge", f"merge:{identifier}", element_pages[identifier], {identifier})
                  for identifier in sorted(elements)
                  if elements[identifier]["merge"] is not None and len(element_pages[identifier]) >= 2)

    if not starts:
        raise ReviewError("INTEGRITY", {"path": "units"})

    units = []
    page_units = defaultdict(set)
    object_units = defaultdict(set)

    for kind, unit_id, start_pages, seeds in starts:
        visited = set(seeds)
        queue = deque(sorted(seeds))
        numbers = set(start_pages)
        section_ids = set()
        asset_ids = set()

        while queue:
            identifier = queue.popleft()
            element = elements[identifier]
            numbers.update(element_pages[identifier])
            asset_ids.update(element["content"].get("assets", ()))

            if element["section_id"] is not None:
                section_ids.update(sections[element["section_id"]]["path"])

            for neighbor in sorted(related[identifier] - visited):
                visited.add(neighbor)
                queue.append(neighbor)

        # ID 목록은 정렬하고 검수 본문의 각 배열에는 문서 순서를 유지한다.
        unit_pages = tuple(sorted(numbers))
        payload = {
            "doc_id": document.doc_id, "spec": content["spec"], "scope": content["scope"],
            "pages": [pages[number] for number in unit_pages],
            "sections": [section for key, section in sections.items() if key in section_ids],
            "elements": [element for key, element in elements.items() if key in visited],
            "asset_requests": [request for key, request in requests.items() if key in asset_ids],
        }
        content_hash = hashlib.sha256(encoder.encode(payload).encode("utf-8")).hexdigest()
        units.append(Unit(unit_id, unit_pages, tuple(sorted(visited)), kind, payload, content_hash))

        for number in numbers:
            page_units[number].add(unit_id)

        for key in visited | section_ids:
            object_units[key].add(unit_id)

    try:
        policy = asdict(snapshot.review_policy) if snapshot.review_policy is not None else None
        policy_hash = hashlib.sha256(encoder.encode(policy).encode("utf-8")).hexdigest() if policy else None
    except (ValueError, RecursionError, OverflowError) as exc:
        raise ReviewError("INTEGRITY", {"path": "review_policy"}) from exc

    version = policy["instruction_version"] if policy else None
    automatic = version in ("3", "4", "5")
    # 경계 단위는 기존 두 쪽에 담긴 자료만 다룬다. 영향 지문은 기본 단위를 기준으로 유지한다.
    unit_refs = {unit.id: {"id": unit.id, "content_hash": unit.content_hash} for unit in units}

    if version in ("4", "5"):
        boundaries, plan = extended_plan(document, tuple(units), linked=version == "5")
        units.extend(boundaries)
    else:
        plan = check_plan(document, tuple(units)) if automatic else {}

    successes = {}
    failures = set()

    for record in snapshot.review_records:
        key = (record.unit_id, record.content_hash, record.policy_hash)

        if record.status == "success":
            if any(recorded.get(finding.id) != finding for finding in record.findings):
                raise ReviewError("INTEGRITY", {"path": "review_records"})

            successes[key] = record
            failures.discard(key)
        else:
            failures.add(key)

            if automatic:
                successes.pop(key, None)

    # 지적마다 현재 대상과 그 대상에 영향받는 검수 단위를 함께 묶는다.
    objects = sections | elements | requests | {document.doc_id: content}
    bindings = {}

    for issue_id, issue in sorted(issues.items()):
        affected = set()
        identifiers = sorted(target["id"] for target in issue.targets if "id" in target)

        for target in issue.targets:
            if "page" in target:
                affected.update(page_units[target["page"]])
            else:
                affected.update(object_units[target["id"]])

        if any(identifier not in objects for identifier in identifiers):
            pending = [issue.evidence]

            while pending:
                item = pending.pop()

                if isinstance(item, dict):
                    if type(item.get("page")) is int and "bbox" in item:
                        affected.update(page_units[item["page"]])

                    pending.extend(item.values())
                elif isinstance(item, list):
                    pending.extend(item)

        binding = {
            "issue_id": issue_id, "units": [unit_refs[key] for key in sorted(affected or unit_refs)],
            "targets": [objects.get(key) for key in identifiers], "scope": content["scope"],
        }
        bindings[issue_id] = hashlib.sha256(encoder.encode(binding).encode("utf-8")).hexdigest()

    valid_reviews = []
    missing = []
    opened = set()

    for unit in units:
        key = (unit.id, unit.content_hash, policy_hash)

        record = successes.get(key)

        if automatic and record is not None:
            request = check_request(unit, policy_hash, plan.get(unit.id, ()), bindings)

            if not current_response(record, unit, request):
                record = None

        if record is not None:
            valid_reviews.append(record)
        else:
            missing.append(unit.id)

            if key in failures:
                failure = {"unit_id": unit.id, "content_hash": unit.content_hash, "policy_hash": policy_hash}
                opened.add("review_failed:" + hashlib.sha256(encoder.encode(failure).encode("utf-8")).hexdigest())

    request_bindings = bindings

    if automatic:
        bindings = response_bindings(request_bindings, plan, valid_reviews)

    decisions = {}

    for decision in snapshot.human_decisions:
        if decision.issue_id not in bindings:
            raise ReviewError("INTEGRITY", {"path": "human_decisions"})

        if decision.content_hash == bindings[decision.issue_id]:
            decisions[decision.issue_id] = decision

    for issue_id, issue in issues.items():
        if (
            issue_id not in decisions or issue_id in active or decisions[issue_id].action == "reopen"
            or issue.code == "ASSET_FAILED" and decisions[issue_id].action != "fixed"
        ):
            opened.add(issue_id)

    automatic_ids = ()
    checks = ()

    if automatic:
        reviews = {record.unit_id: record for record in valid_reviews}
        risks = {key: issue for key, issue in issues.items() if key in opened}
        risks.update((issue.id, issue) for record in valid_reviews for issue in record.findings)
        protected = {item.issue_id for item in snapshot.human_decisions}
        checks = check_results(document, tuple(units), plan, reviews, tuple(risks.values()),
                               held=tuple(sorted(protected & opened)))
        automatic_ids = tuple(sorted(
            key for result in checks if result.status == "match"
            for key in result.target.issue_ids if key in opened and key not in protected
        ))
        opened.difference_update(automatic_ids)

    open_ids = tuple(sorted(opened))

    try:
        evidence = {
            "policy": policy, "valid_reviews": [asdict(record) for record in valid_reviews],
            "valid_decisions": [asdict(decisions[key]) for key in sorted(decisions)],
            "open_issue_ids": open_ids, "missing_unit_ids": missing,
        }

        if automatic:
            evidence["automatic_issue_ids"] = automatic_ids

        evidence_hash = hashlib.sha256(encoder.encode(evidence).encode("utf-8")).hexdigest()
    except (ValueError, RecursionError, OverflowError) as exc:
        raise ReviewError("INTEGRITY", {"path": "review_records"}) from exc

    approval = snapshot.approval

    if opened:
        state = "needs_correction"
    elif missing or policy is None:
        state = "needs_review"
    elif (
        approval is not None and approval.actor.strip()
        and approval.document_hash == document_hash and approval.evidence_hash == evidence_hash
    ):
        state = "approved"
    else:
        state = "ready_for_approval"

    assessment = Assessment(state, tuple(units), open_ids, tuple(missing), bindings, document_hash, evidence_hash, automatic_ids)

    return ReviewEvaluation(assessment, plan, checks, request_bindings, tuple(unresolved))
