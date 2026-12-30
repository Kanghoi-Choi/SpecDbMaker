"""확장 검수 배정"""

from __future__ import annotations

import hashlib
import json
from collections import defaultdict

from spec_parser.review.automatic import _owners, check_plan
from spec_parser.review.content_checks import content_checks
from spec_parser.review.linked import linked_targets
from spec_parser.review.targets import CheckTarget
from spec_parser.types import DocumentData, TableContent, Unit


def _attached(document: DocumentData) -> set[str]:
    attached = set()

    for element in document.elements:
        others = set(element.related_ids)

        if isinstance(element.content, TableContent):
            others.update(key for cell in element.content.cells for key in cell.nested_table_ids)

        if others:
            attached.add(element.id)
            attached.update(others)

    return attached


def _boundary(start: int, targets: list[CheckTarget], pages: dict[int, Unit]) -> Unit:
    """실제 경계 양쪽의 원문과 같은 절의 비교 대상만 새 단위로 묶는다."""
    numbers = (start, start + 1)
    ids = {key for target in targets for key in target.element_ids}
    first = pages[start].payload
    selected = []
    elements = []

    for number in numbers:
        source = pages[number].payload
        selected.append(next(p for p in source["pages"] if p["number"] == number))
        elements.extend(e for e in source["elements"] if e["id"] in ids and e["fragments"][0]["page"] == number)

    owners = {e["section_id"] for e in elements}
    paths = {key for section in first["sections"] if section["id"] in owners for key in section["path"]}
    payload = {
        "doc_id": first["doc_id"], "spec": first["spec"], "scope": first["scope"], "pages": selected,
        "sections": [s for s in first["sections"] if s["id"] in paths], "elements": elements, "asset_requests": [],
    }
    encoded = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)

    return Unit(f"boundary:{start}", numbers, tuple(sorted(ids)), "boundary", payload,
                hashlib.sha256(encoded.encode("utf-8")).hexdigest())


def extended_plan(
    document: DocumentData, units: tuple[Unit, ...], *, linked: bool = False,
) -> tuple[tuple[Unit, ...], dict[str, tuple[CheckTarget, ...]]]:
    """추가 대조를 기존 쪽에 배정하고 두 쪽이 함께 필요한 경우에만 새 단위를 만든다."""
    initial = check_plan(document, units)
    candidates = content_checks(document)

    if not candidates:
        return (), initial

    owners = _owners(document)
    pages = {int(unit.id[5:]): unit for unit in units if unit.kind == "page"}
    attached = set() if linked else _attached(document)
    checks = defaultdict(list)
    borders = defaultdict(list)
    extra = []

    for key, rows in initial.items():
        checks[key].extend(rows)

    if linked:
        candidates = linked_targets(document, candidates)

    for target in candidates:
        ids = set(target.element_ids)

        if any(page not in pages or owners.get((page, box)) not in ids
               or owners[page, box] not in pages[page].element_ids for page, box in target.locations):
            continue

        if target.unit_id.startswith("page:"):
            checks[target.unit_id].append(target)
        elif ids.isdisjoint(attached):
            borders[target.locations[0][0]].append(target)

    for start, targets in sorted(borders.items()):
        unit = _boundary(start, targets, pages)
        extra.append(unit)
        checks[unit.id].extend(targets)

    return tuple(extra), {key: tuple(rows) for key, rows in checks.items()}
