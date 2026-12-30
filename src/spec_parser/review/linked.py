"""쪽 경계의 분리 판단에 필요한 도입 문단과 목록 또는 수식을 함께 대조한다."""

from __future__ import annotations

import re
from collections import defaultdict
from dataclasses import replace

from spec_parser.review.content_checks import _index, _text_values
from spec_parser.review.targets import CheckTarget
from spec_parser.types import DocumentData, Element, Fragment, TableContent


def _links(document: DocumentData) -> dict[str, set[str]]:
    edges = defaultdict(set)

    for element in document.elements:
        others = set(element.related_ids)

        if isinstance(element.content, TableContent):
            others.update(key for cell in element.content.cells for key in cell.nested_table_ids)

        for key in others:
            edges[element.id].add(key)
            edges[key].add(element.id)

    return dict(edges)


def _neighbor(
    element: Element, index: int, available: dict[str, Element], order: dict[str, int], links: dict[str, set[str]],
) -> Element:
    adjacent = links[element.id]

    if len(adjacent) != 1:
        raise ValueError

    other = available[next(iter(adjacent))]
    intro, detail = (other, element) if index == 0 else (element, other)

    if (links[other.id] != {element.id} or intro.kind != "paragraph" or intro.related_ids
            or detail.kind not in ("list", "math") or detail.related_ids != (intro.id,)
            or intro.section_id != detail.section_id or order[intro.id] + 1 != order[detail.id]
            or intro.fragments[0].page != detail.fragments[0].page):
        raise ValueError

    bottom = max(f.bbox[3] for f in intro.fragments if f.role == "content")
    top = min(f.bbox[1] for f in detail.fragments if f.role == "content")

    if bottom > top:
        raise ValueError

    return other


def _expand(
    target: CheckTarget, available: dict[str, Element], owners: dict[Fragment, Element | None],
    order: dict[str, int], links: dict[str, set[str]],
) -> CheckTarget:
    """경계의 두 요소 뒤에 같은 쪽에서 함께 읽어야 할 도입과 설명을 붙인다."""
    elements = [available[key] for key in target.element_ids]

    if (len(elements) != 2 or len(target.issue_ids) != 1
            or any(e.kind not in ("list", "math", "paragraph") for e in elements)):
        raise ValueError

    values = list(target.expected)
    locations = list(target.locations)
    keys = list(target.element_ids)
    seen = set()

    for index, element in enumerate(elements):
        if element.id in links:
            other = _neighbor(element, index, available, order, links)
            keys.append(other.id)
            values.append("intro" if index == 0 else "detail")
            values.extend(_text_values(other))
            locations.extend((f.page, f.bbox) for f in other.fragments)

    for key in keys:
        element = available[key]

        if not _printed(element):
            raise ValueError

        for fragment in element.fragments:
            if owners.get(fragment) is not element or seen.intersection(fragment.char_ids):
                raise ValueError

            seen.update(fragment.char_ids)

    return replace(target, element_ids=tuple(keys), locations=tuple(locations),
                   expected=tuple(values), method="linked_text")


def linked_targets(document: DocumentData, candidates: tuple[CheckTarget, ...]) -> tuple[CheckTarget, ...]:
    """한 쪽과 독립된 경계는 그대로 두고 연결 전체를 확인할 수 있는 경계만 넓힌다."""
    links = _links(document)

    if not candidates or not links:
        return candidates

    available, owners, order = _index(document)
    checks = []

    for target in candidates:
        if target.unit_id.startswith("page:") or not any(key in links for key in target.element_ids):
            checks.append(target)
            continue

        try:
            checks.append(_expand(target, available, owners, order, links))
        except (KeyError, ValueError):
            continue

    shared = _shared(document, checks)

    return tuple(row for row in checks if row.method != "linked_text" or shared.isdisjoint(row.element_ids))


def _printed(element: Element) -> bool:
    if element.kind == "list" and not re.fullmatch(
        r"[-•◦▪]|[1-9][0-9]?[.)]|\([1-9][0-9]?\)|(?:[A-Za-z]|ii|iii|iv|vi|vii|viii|ix|xi|xii)[.)]",
        element.content.marker or "",
    ):
        return False

    previous = -1

    for fragment in element.fragments:
        if len(fragment.raw_text) != len(fragment.char_ids):
            return False

        for key in fragment.char_ids:
            match = re.fullmatch(rf"p{fragment.page}:c(0|[1-9][0-9]{{0,18}})", key)

            if not match or int(match[1]) <= previous:
                return False

            previous = int(match[1])

    return True


def _shared(document: DocumentData, checks: list[CheckTarget]) -> set[str]:
    """추가 경계에 사용한 문자만 추적하여 다른 원문 소속과 공유하는 요소를 찾는다."""
    selected = {key for row in checks if row.method == "linked_text" for key in row.element_ids}

    if not selected:
        return set()

    elements = [e for e in document.elements if e.id in selected]
    names = {char for e in elements for fragment in e.fragments for char in fragment.char_ids}
    occupied = [section.anchor for section in document.sections]

    for page in document.pages:
        occupied.extend(page.margin_numbers)
        occupied.extend(item.fragment for item in page.excluded)

    for element in document.elements:
        occupied.extend(element.fragments)

        if isinstance(element.content, TableContent):
            for cell in element.content.cells:
                occupied.extend(cell.fragments)

    seen = set()
    shared = set()

    for fragment in occupied:
        for char in fragment.char_ids:
            if char not in names:
                continue

            if char in seen:
                shared.add(char)

            seen.add(char)

    return {e.id for e in elements if any(not shared.isdisjoint(f.char_ids) for f in e.fragments)}
