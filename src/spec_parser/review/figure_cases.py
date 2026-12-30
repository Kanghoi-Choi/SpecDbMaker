"""원문 그림 하나와 함께 사람이 확인할 수 있는 지적을 찾는다."""

from __future__ import annotations

import hashlib
import math
from collections import Counter, defaultdict
from dataclasses import dataclass

from spec_parser.review.automatic import _conflict_index, _related
from spec_parser.review.feedback import _canonical
from spec_parser.review.handoff import _units
from spec_parser.review.preview_evidence import _parts, _rotation
from spec_parser.review.state import explain
from spec_parser.review.triage import ReviewCase, group_issues
from spec_parser.types import (
    Assessment, Box, DocumentData, Element, FigureContent, Fragment, Issue, JsonValue, RegionRequest, ReviewError, Snapshot,
)


@dataclass(frozen=True, slots=True)
class FigureCase:
    case: ReviewCase
    asset_id: str
    region: Fragment
    caption: str | None
    captions: tuple[Fragment, ...]
    interior: tuple[Fragment, ...]
    grid_count: int
    structure_id: str
    kind_id: str
    missing_id: str | None
    orientations: tuple[tuple[str, Fragment], ...]
    binding: str


@dataclass(frozen=True, slots=True)
class _FigureIndex:
    issues: dict[str, Issue]
    active: set[str]
    protected: set[str]
    requests: dict[str, RegionRequest]
    assets: Counter[str]
    related: dict[str, set[str]]
    blocked: dict[str, set[str]]
    risks: dict[int, list[tuple[Box | None, str]]]
    sources: dict[int, list[tuple[str | None, Box]]]
    letters: Counter[str]
    invalid: set[str]
    unavailable: set[int]
    unbound: set[int]


def _figure_index(
    snapshot: Snapshot, current: Assessment, active: tuple[Issue, ...],
) -> _FigureIndex:
    """같은 자산이나 원문을 다른 대상과 함께 쓰는지 한 판에서 대조한다."""

    document = snapshot.document
    issues = {row.id: row for row in (*snapshot.issues, *active)}
    blocked, risks = _conflict_index(tuple(issues.values()), set())
    related = _related(document)
    sections = {s.id: s for s in document.sections}
    invalid = set()
    assets = Counter()

    for element in document.elements:
        if not isinstance(element.content, FigureContent):
            continue

        assets.update(element.content.assets)
        section = sections.get(element.section_id)

        if document.spec.kind.startswith("tcg_"):
            name = "".join(element.caption.text.casefold().split()) if element.caption else ""

            if not name or any(word in name for word in ("definition", "calculation", "granularity")):
                invalid.add(element.id)

        if (not section or section.scope != "target" or any(sections[key].uncertain for key in section.path)
                or related[element.id] != {element.id, *section.path, *element.content.assets}):
            invalid.add(element.id)

    unavailable = {p.number for p in document.pages if p.failed or not p.target}
    failed = _units(snapshot, snapshot, current, current)
    unavailable.update(page for row in failed if row.failure_id for page in row.pages)
    unbound = {page for page, pairs in risks.items() if any(
        issues[key].code in ("CAPTION_UNBOUND", "CAPTION_AMBIGUOUS", "CAPTION_VARIANT", "FIGURE_REGION")
        for _, key in pairs
    )}
    sources, letters = _source_index(document)

    return _FigureIndex(
        issues, {i.id for i in active}, {d.issue_id for d in snapshot.human_decisions},
        {r.asset_id: r for r in document.asset_requests}, assets, related, blocked, risks,
        sources, letters, invalid, unavailable, unbound,
    )


def _source_index(
    document: DocumentData,
) -> tuple[dict[int, list[tuple[str | None, Box]]], Counter[str]]:
    """그림의 모든 문자에 대해 본문·제외 근거·여백·표 셀의 다른 사용 위치도 센다."""

    wanted = {key for item in document.elements if item.kind == "figure" and item.uncertain
              for part in item.fragments for key in part.char_ids}
    sources = defaultdict(list)
    letters = Counter()

    for item in (*document.sections, *document.elements, *document.pages):
        owner = getattr(item, "id", None)

        for part in _parts(item):
            sources[part.page].append((owner, part.bbox))
            letters.update(key for key in part.char_ids if key in wanted)

    return dict(sources), letters


def _inside(inner: Box, outer: Box) -> bool:
    return (outer[0] <= inner[0] < inner[2] <= outer[2]
            and outer[1] <= inner[1] < inner[3] <= outer[3])


def _touches(first: Box, second: Box) -> bool:
    return (max(first[0], second[0]) < min(first[2], second[2])
            and max(first[1], second[1]) < min(first[3], second[3]))


def _separate(element: Element, case: ReviewCase, index: _FigureIndex) -> bool:
    """원문이나 판단 이력을 다른 대상과 나눠 쓰는 그림은 따로 검토한다."""

    own = set(case.issue_ids)
    region = element.fragments[0]

    if (element.id in index.invalid or index.protected & own or not index.unavailable.isdisjoint(case.pages)
            or any(index.letters[key] != 1 for part in element.fragments for key in part.char_ids)
            or any(index.blocked.get(key, set()) - own for key in index.related[element.id])):
        return False

    if element.caption is None and any(abs(region.page - p) <= 1 for p in index.unbound):
        return False

    for part in element.fragments:
        if part is not region and part.role != "caption":
            continue

        if (any(key != element.id and _touches(part.bbox, box) for key, box in index.sources[part.page])
                or any(key not in own and (box is None or _touches(part.bbox, box))
                       for box, key in index.risks.get(part.page, ()))):
            return False

    return True


def _figure_parts(element: Element, index: _FigureIndex) -> bool:
    """영역 하나와 그 안 글자를 이름표 원문과 분리할 수 있는지 확인한다."""

    if (not element.uncertain or element.ownership != "section" or element.role != "target"
            or element.related_ids or element.merge or not isinstance(element.content, FigureContent)
            or len(element.content.assets) != 1 or not element.fragments):
        return False

    asset = element.content.assets[0]
    request = index.requests.get(asset)
    region = element.fragments[0]
    x, y, z, w = region.bbox

    if (not request or index.assets[asset] != 1 or region.role != "evidence" or region.rotation is not None
            or region.char_ids or region.raw_text or request.page != region.page or min(z - x, w - y) <= 15
            or _canonical(request.bbox) != _canonical(region.bbox)):
        return False

    if _example_text(element):
        return False

    titles = set()
    printed = False

    for part in element.fragments[1:]:
        if not part.char_ids or not part.raw_text:
            return False

        if part.role == "caption":
            if (part.rotation != 0 or abs(part.page - region.page) > 1
                    or part.page == region.page and _touches(part.bbox, region.bbox)):
                return False

            titles.add(part.page)
        elif part.role != "evidence" or part.page != region.page or not _inside(part.bbox, region.bbox):
            return False
        elif part.raw_text.strip():
            printed = True

    if element.caption is None:
        return printed and not titles and not element.maps

    return (printed and len(titles) == 1 and bool(element.caption.text.strip()) and bool(element.maps)
            and any(f.role == "caption" and f.raw_text.strip() for f in element.fragments)
            and all(m.inserted or m.field == "caption.text" and element.fragments[m.fragment].role == "caption"
                    for m in element.maps))


def _candidate_boxes(value: JsonValue, region: Fragment) -> bool:
    """종류 지적의 후보가 다른 쪽이나 그림 밖으로 이어지면 한 번에 판단하지 않는다."""

    if not isinstance(value, list) or not value:
        return False

    if any(item in value[:i] for i, item in enumerate(value)):
        return False

    outlines = []
    strokes = set()
    images = set()

    for item in value:
        if (not isinstance(item, dict) or type(item.get("page")) is not int or item["page"] != region.page
                or not _box(item.get("bbox"), region.bbox)):
            return False

        area = tuple(item["bbox"])

        if set(item) == {"page", "bbox", "cells"}:
            cells = item["cells"]

            if (not isinstance(cells, list) or not cells or not all(_box(cell, area) for cell in cells)
                    or len(set(map(tuple, cells))) != len(cells)):
                return False
        elif set(item) == {"page", "bbox", "image_ids", "edges"} and _drawing(item, area):
            ids = item["image_ids"]

            if len(set(ids)) != len(ids) or images.intersection(ids):
                return False

            outlines.append(area)
            images.update(ids)
            strokes.update(tuple(v["bbox"]) for v in item["edges"] if v["bbox"][:2] != v["bbox"][2:])
        else:
            return False

    if not outlines or not images and len(strokes) <= 8:
        return False

    bounds = tuple(fn(box[i] for box in outlines) for i, fn in enumerate((min, min, max, max)))

    return bounds == region.bbox


def _box(value: JsonValue, outer: Box, *, stroke: bool = False) -> bool:
    if (not isinstance(value, list) or len(value) != 4
            or any(type(v) not in (int, float) or not math.isfinite(v) for v in value)):
        return False

    if not stroke:
        return _inside(tuple(value), outer)

    return (outer[0] <= value[0] <= value[2] <= outer[2]
            and outer[1] <= value[1] <= value[3] <= outer[3])


def _drawing(value: dict[str, JsonValue], outer: Box) -> bool:
    ids, edges = value["image_ids"], value["edges"]

    if not isinstance(ids, list) or not isinstance(edges, list) or not (ids or edges):
        return False

    return (all(type(key) is str and key.strip() for key in ids)
            and all(type(edge) is dict and set(edge) == {"orientation", "bbox"}
                    and edge["orientation"] in ("h", "v", "other")
                    and _box(edge["bbox"], outer, stroke=True) for edge in edges))


def _direction(issue: Issue, fragment: Fragment) -> bool:
    matrix = issue.evidence.get("matrix")

    if (issue.code != "TEXT_ORIENTATION" or fragment.rotation is not None or len(fragment.char_ids) != 1
            or set(issue.evidence) != {"stage", "fragments", "char_id", "matrix"}
            or issue.evidence["stage"] != "source" or issue.evidence["char_id"] != fragment.char_ids[0]
            or not isinstance(matrix, list) or len(matrix) != 6
            or any(type(v) not in (int, float) or not math.isfinite(v) for v in matrix)):
        return False

    target = {"page": fragment.page, "bbox": fragment.bbox}

    return (_rotation(tuple(matrix)) is None and _canonical(issue.targets) == _canonical([target])
            and _canonical(issue.evidence["fragments"]) == _canonical([fragment]))


def _orientations(
    issues: tuple[Issue, ...], interior: tuple[Fragment, ...],
) -> tuple[tuple[str, Fragment], ...] | None:
    tilted = tuple(f for f in interior if f.rotation is None)
    lookup = {f.char_ids[0]: f for f in tilted if len(f.char_ids) == 1}

    if len(lookup) != len(tilted) or len(tilted) != len(issues):
        return None

    keys = {}

    for issue in issues:
        key = issue.evidence.get("char_id")

        if not isinstance(key, str) or key in keys or key not in lookup or not _direction(issue, lookup[key]):
            return None

        keys[key] = issue.id

    return tuple((keys[k], part) for k, part in lookup.items())


def _figure_evidence(element: Element, kind: Issue, missing: Issue | None, structure: Issue) -> bool:
    """현재 미확정 요소와 원래 도형의 전 영역, 캡션이 없는 경우 모든 지적 위치를 대조한다."""

    region = element.fragments[0]
    location = {"page": region.page, "bbox": region.bbox}
    values = kind.evidence

    if (structure.targets != ({"id": element.id},) or structure.evidence.get("field") != "element.uncertain"
            or structure.evidence.get("value") is not True or set(values) != {"stage", "candidates", "fragments"}
            or values["stage"] != "compose" or _canonical(kind.targets) != _canonical([location])
            or _canonical(values["fragments"]) != _canonical([region])
            or not _candidate_boxes(values["candidates"], region)):
        return False

    if element.caption is not None:
        return missing is None

    if missing is None:
        return False

    locations = {_canonical({"page": f.page, "bbox": f.bbox}) for f in element.fragments}
    expected = {**values, "fragments": structure.evidence["fragments"]}

    return (_canonical(missing.evidence) == _canonical(expected)
            and {_canonical(t) for t in missing.targets} == locations)


def _figure_case(
    case: ReviewCase, element: Element, index: _FigureIndex, current: Assessment,
) -> FigureCase | None:
    """원래 경고를 하나도 빼지 않고 한 그림으로 설명할 수 있는지 확인한다."""

    rows = [index.issues[key] for key in case.issue_ids]
    counts = Counter(row.code for row in rows)

    if (counts["ELEMENT_KIND_CONFIRM"] != 1 or counts["UNRESOLVED_STRUCTURE"] != 1
            or counts["CAPTION_MISSING"] > 1 or set(counts) - {
                "ELEMENT_KIND_CONFIRM", "UNRESOLVED_STRUCTURE", "CAPTION_MISSING", "TEXT_ORIENTATION",
            } or not _figure_parts(element, index) or not _separate(element, case, index)):
        return None

    by_code = {row.code: row for row in rows}
    kind = by_code["ELEMENT_KIND_CONFIRM"]
    structure = by_code["UNRESOLVED_STRUCTURE"]
    missing = by_code.get("CAPTION_MISSING")

    if structure.id not in index.active or not _figure_evidence(element, kind, missing, structure):
        return None

    captions = tuple(f for f in element.fragments if f.role == "caption")
    interior = tuple(f for f in element.fragments[1:] if f.role == "evidence")
    tilted = _orientations(tuple(r for r in rows if r.code == "TEXT_ORIENTATION"), interior)

    if tilted is None:
        return None

    grid_count = sum("cells" in v for v in kind.evidence["candidates"])
    proof = [1, case.id, current.document_hash, current.evidence_hash,
             [current.issue_bindings[key] for key in case.issue_ids]]

    return FigureCase(
        case, element.content.assets[0], element.fragments[0], element.caption.text if element.caption else None,
        captions, interior, grid_count, structure.id, kind.id, missing.id if missing else None, tilted,
        hashlib.sha256(_canonical(proof)).hexdigest(),
    )


def figure_cases(snapshot: Snapshot) -> tuple[FigureCase, ...]:
    """원문 확인과 별도 결정을 거쳐야 하는 그림 후보를 검토 묶음 순서로 돌려준다."""

    if type(snapshot) is not Snapshot:
        raise ReviewError("INTEGRITY", {"path": "snapshot"})

    try:
        state = explain(snapshot)
        current = state.assessment
        document = snapshot.document
        active = state.active_issues
        index = _figure_index(snapshot, current, active)
        items = tuple(index.issues[key] for key in current.open_issue_ids if not key.startswith("review_failed:"))
        elements = {e.id: e for e in document.elements if e.kind == "figure" and e.uncertain}
        cases = []

        for group in group_issues(document, items):
            if len(group.object_ids) != 1 or group.object_ids[0] not in elements:
                continue

            row = _figure_case(group, elements[group.object_ids[0]], index, current)

            if row is not None:
                cases.append(row)

        return tuple(cases)
    except (AttributeError, KeyError, ValueError, TypeError, IndexError, OverflowError, RecursionError) as exc:
        raise ReviewError("INTEGRITY", {"path": "figure_cases"}) from exc


def _example_text(element: Element) -> bool:
    """독립해서 읽을 정의·반환식, 주석과 분리된 표 열 및 겹친 표기를 확인한다."""

    title = element.caption.text if element.caption else ""
    words = "".join(title.casefold().split())

    for part in element.fragments[1:]:
        text = "".join(part.raw_text.casefold().split())
        words += text

        if part.role == "evidence" and (
            text in {"note", "notes", "note:", "notes:"} or _overprinted(part)
            or not element.caption and text in {"bits", "bytes", "description"}
        ):
            return True

    return words.startswith("definitionof") or any(token in words for token in ("::=", "=>", "informativecomment"))


def _overprinted(fragment: Fragment) -> bool:
    """같은 글자끼리 섞인 원문 번호 열을 찾아 따로 확인한다."""

    raw = fragment.raw_text
    keys = fragment.char_ids
    prefix = f"p{fragment.page}:c"

    if len(keys) != len(raw) or len(raw) < 6 or not raw[0].isalpha():
        return False

    width = next((i for i, c in enumerate(raw[:9]) if c != raw[0]), 0)

    if width < 2 or len(raw) < 3 * width:
        return False

    head = raw[:3 * width:width]

    if (not head.isalpha() or len(set(head)) != 3
            or raw[:3 * width] != "".join(c * width for c in head)):
        return False

    first = [key.removeprefix(prefix) for key in keys[:width]]

    if any(not key.startswith(prefix) for key in keys[:width]) or any(
        not number.isascii() or not number.isdecimal() or len(number) > 19 for number in first
    ):
        return False

    ids = sorted(int(number) for number in first)

    return (all(b - a >= 3 for a, b in zip(ids, ids[1:]))
            and all(keys[i + j * width] == f"{prefix}{int(number) + j}"
                    for i, number in enumerate(first) for j in (1, 2)))
