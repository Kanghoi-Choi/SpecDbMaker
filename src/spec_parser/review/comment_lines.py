"""기울인 원문 주석에서 한 줄씩 사람이 대조할 문자 방향 지적을 구한다."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, replace

from spec_parser.review.feedback import _canonical
from spec_parser.review.figure_cases import (
    _FigureIndex, _drawing, _figure_index, _inside, _orientations, _separate,
)
from spec_parser.review.state import explain
from spec_parser.review.triage import ReviewCase, group_issues
from spec_parser.types import Assessment, Box, Element, FigureContent, Fragment, Issue, ReviewError, Snapshot


@dataclass(frozen=True, slots=True)
class CommentLine:
    case_id: str
    owner_id: str
    region: Fragment
    caption: Fragment
    bbox: Box
    text: str
    letters: tuple[tuple[str, Fragment], ...]
    binding: str


def _comment_box(element: Element, kind: Issue, structure: Issue, index: _FigureIndex) -> bool:
    """기울인 주석이 실제 정의용 상자 안에 있고 별도 표나 사진과 섞이지 않았는지 본다."""

    if (not isinstance(element.content, FigureContent) or not element.uncertain or element.role != "target"
            or element.ownership != "section" or element.merge or element.related_ids or len(element.content.assets) != 1
            or element.caption is None or element.caption.text != "Definition of otherName using the DMTF OID"
            or len(element.fragments) < 3 or structure.id not in index.active
            or structure.targets != ({"id": element.id},) or structure.evidence.get("field") != "element.uncertain"
            or structure.evidence.get("value") is not True):
        return False

    box, *body, title = element.fragments
    asset = element.content.assets[0]
    request = index.requests.get(asset)
    location = {"page": box.page, "bbox": box.bbox}
    items = kind.evidence.get("candidates")

    if (not request or index.assets[asset] != 1 or request.page != box.page
            or _canonical(request.bbox) != _canonical(box.bbox) or box.rotation is not None
            or box.role != "evidence" or box.char_ids or box.raw_text or title.role != "caption"
            or title.page != box.page or title.rotation != 0 or title.raw_text != element.caption.text
            or not title.char_ids or title.bbox[3] >= box.bbox[1] or not box.bbox[0] <= title.bbox[0] < box.bbox[2]
            or kind.evidence.get("stage") != "compose" or _canonical(kind.targets) != _canonical([location])
            or _canonical(kind.evidence.get("fragments")) != _canonical([box])
            or not isinstance(items, list) or len(items) != 1):
        return False

    item = items[0]

    return (isinstance(item, dict) and set(item) == {"page", "bbox", "edges", "image_ids"}
            and item["page"] == box.page and _canonical(item["bbox"]) == _canonical(box.bbox)
            and item["image_ids"] == [] and _drawing(item, box.bbox) and _comment_border(item["edges"], box.bbox)
            and all(f.page == box.page and f.role == "evidence" and f.char_ids and f.raw_text
                    and _inside(f.bbox, box.bbox) for f in body))


def _comment_text(
    line: tuple[tuple[str, Fragment], ...], issues: dict[str, Issue], height: float,
) -> str:
    """원문 번호가 한 글자씩 증가하고 전단을 반영한 원점이 같은 자폭만큼 움직이는지 본다."""

    text = "".join(f.raw_text for _, f in line)

    if (not line or len(text) != len(line) or not text.isascii() or not text.isprintable()
            or not text.startswith("-- ") or not text.endswith(" --") or "--" in text[2:-2]
            or not any(c.isalpha() for c in text)):
        return ""

    first = line[0][1]
    prefix = f"p{first.page}:c"
    digits = first.char_ids[0].removeprefix(prefix)

    if not digits.isascii() or not digits.isdecimal() or len(digits) > 19:
        return ""

    x, y, z, w = first.bbox
    size = w - y
    step = z - x - .2 * size
    origin = issues[line[0][0]].evidence["matrix"]

    if not 7 < size < 8 or not .58 * size < step < .62 * size:
        return ""

    for i, (key, part) in enumerate(line):
        a, b, c, d = part.bbox
        matrix = issues[key].evidence["matrix"]
        baseline = height - matrix[5]

        if (len(part.raw_text) != 1 or part.char_ids != (f"{prefix}{int(digits) + i}",)
                or matrix[:4] != [1., 0., .2, 1.] or not b < baseline < d
                or abs(a + .2 * (d - baseline) - matrix[4]) > .02
                or abs(matrix[4] - origin[4] - i * step) > .02 or abs(matrix[5] - origin[5]) > .02
                or abs(b - y) > .02 or abs(d - w) > .02 or abs(c - a - (z - x)) > .02):
            return ""

    return text


def _comment_rows(
    element: Element, issues: tuple[Issue, ...],
) -> tuple[tuple[tuple[str, Fragment], ...], ...]:
    """원래 줄의 문자 지적 중 한 글자도 누락하지 않고 본문과 분리한다."""

    body = element.fragments[1:-1]
    letters = _orientations(issues, body)

    if not letters:
        return ()

    rows = []

    for key, part in letters:
        if not rows or abs(rows[-1][0][1].bbox[1] - part.bbox[1]) > .02:
            rows.append([])

        rows[-1].append((key, part))

    previous = None

    for row in rows:
        top = min(f.bbox[1] for _, f in row)
        bottom = max(f.bbox[3] for _, f in row)

        if (previous is not None and previous >= top
                or any(f.rotation is not None and f.bbox[1] < bottom and top < f.bbox[3] for f in body)):
            return ()

        previous = bottom

    return tuple(tuple(row) for row in rows)


def _comment_group(
    case: ReviewCase, element: Element, index: _FigureIndex, current: Assessment, height: float,
) -> tuple[CommentLine, ...]:
    """같은 줄의 일부만 기각하지 않으며 다른 줄의 이전 선택을 유지한다."""

    issues = [index.issues[key] for key in case.issue_ids]
    directions = tuple(i for i in issues if i.code == "TEXT_ORIENTATION")
    other = {i.code: i for i in issues if i.code != "TEXT_ORIENTATION"}
    opened = set(current.open_issue_ids)

    if (set(other) != {"ELEMENT_KIND_CONFIRM", "UNRESOLVED_STRUCTURE"} or len(issues) != len(directions) + 2
            or any(i.id not in opened or i.id in index.protected for i in other.values())
            or not _comment_box(element, other["ELEMENT_KIND_CONFIRM"], other["UNRESOLVED_STRUCTURE"], index)):
        return ()

    # 같은 상자의 처리 이력은 줄마다 확인한다. 상자 밖의 원문과 관련 지적은 그대로 대조한다.
    scope = replace(index, protected=index.protected.difference(i.id for i in directions))

    if not _separate(element, case, scope):
        return ()

    selected = []

    for line in _comment_rows(element, directions):
        if any(key not in opened or key in index.protected or key in index.active for key, _ in line):
            continue

        text = _comment_text(line, index.issues, height)

        if not text:
            continue

        left, top, right, bottom = zip(*(part.bbox for _, part in line))
        area = min(left), min(top), max(right), max(bottom)
        proof = [1, current.document_hash, current.evidence_hash, case.id, element.id,
                 [(key, current.issue_bindings[key], part) for key, part in line]]
        selected.append(CommentLine(
            case.id, element.id, element.fragments[0], element.fragments[-1], area, text, line,
            hashlib.sha256(_canonical(proof)).hexdigest(),
        ))

    return tuple(selected)


def comment_lines(snapshot: Snapshot) -> tuple[CommentLine, ...]:
    """한 줄을 함께 대조할 수 있는 원문 방향 지적만 모으고 판정은 남기지 않는다."""

    if type(snapshot) is not Snapshot:
        raise ReviewError("INTEGRITY", {"path": "snapshot"})

    try:
        state = explain(snapshot)
        document = snapshot.document

        if document.spec.kind != "spdm":
            return ()

        current = state.assessment
        index = _figure_index(snapshot, current, state.active_issues)
        pages = {page.number: page.height for page in document.pages}
        elements = {e.id: e for e in document.elements if e.kind == "figure" and e.uncertain and e.fragments}
        result = []

        for case in group_issues(document, tuple(index.issues.values())):
            if ("TEXT_ORIENTATION" not in case.codes or len(case.object_ids) != 1
                    or case.object_ids[0] not in elements):
                continue

            element = elements[case.object_ids[0]]
            height = pages[element.fragments[0].page]
            result.extend(_comment_group(case, element, index, current, height))

        return tuple(result)
    except (AttributeError, KeyError, ValueError, TypeError, IndexError, OverflowError, RecursionError) as exc:
        raise ReviewError("INTEGRITY", {"path": "comment_lines"}) from exc


def _comment_border(edges: list[dict], box: Box) -> bool:
    """각 방향의 선과 모서리가 모두 같은 정의 상자의 테두리를 이루는지 대조한다."""

    x, y, z, w = box

    if len(edges) != 8 or min(z - x, w - y) <= 9:
        return False

    a, b, c, d = x + 2.25, y + 2.25, z - 2.25, w - 2.25
    expected = (
        ("h", (a, y, c, y)), ("h", (a, w, c, w)), ("v", (x, b, x, d)), ("v", (z, b, z, d)),
        ("other", (x, y, a, b)), ("other", (c, y, z, b)), ("other", (x, d, a, w)), ("other", (c, d, z, w)),
    )

    return all(sum(edge["orientation"] == direction and all(
        abs(left - right) <= .001 for left, right in zip(edge["bbox"], area)
    ) for edge in edges) == 1 for direction, area in expected)
