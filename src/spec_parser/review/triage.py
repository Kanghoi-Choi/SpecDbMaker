"""검토할 지적을 원문과 대조할 대상별로 묶는다."""

from __future__ import annotations

import hashlib
import json
from collections import defaultdict
from dataclasses import dataclass

from spec_parser.review.state import evaluate
from spec_parser.structure import validate_document
from spec_parser.types import Box, DocumentData, Issue, ReviewError, Snapshot, TableContent


@dataclass(frozen=True, slots=True)
class ReviewCase:
    id: str
    pages: tuple[int, ...]
    object_ids: tuple[str, ...]
    issue_ids: tuple[str, ...]
    codes: tuple[str, ...]
    topics: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class _EvidenceIndex:
    pages: dict[str, set[int]]
    boxes: dict[tuple[int, Box], set[str]]
    characters: dict[tuple[int, str], set[str]]
    cells: set[tuple[str, int, int]]


def _index(document: DocumentData, issues: tuple[Issue, ...]) -> _EvidenceIndex:
    """같은 조각이 여러 대상에 쓰였을 때 소유자 후보를 모두 보존한다."""
    wanted = {
        key for issue in issues if issue.code in ("TEXT_ORIENTATION", "CHAR_CLIPPED")
        and isinstance(key := issue.evidence.get("char_id"), str)
    }
    fragments = {section.id: [section.anchor] for section in document.sections}
    cells = set()

    for element in document.elements:
        entries = fragments[element.id] = list(element.fragments)

        if isinstance(element.content, TableContent):
            for cell in element.content.cells:
                cells.add((element.id, cell.row, cell.column))
                entries.extend(cell.fragments)

    pages = {key: set() for key in fragments}
    boxes = defaultdict(set)
    characters = defaultdict(set)

    for key, entries in fragments.items():
        for fragment in entries:
            pages[key].add(fragment.page)
            boxes[fragment.page, fragment.bbox].add(key)

            if wanted:
                for char_id in wanted.intersection(fragment.char_ids):
                    characters[fragment.page, char_id].add(key)

    return _EvidenceIndex(pages, dict(boxes), dict(characters), cells)


def _owners(issue: Issue, index: _EvidenceIndex) -> tuple[str, ...]:
    """대상 하나라도 모호하면 지적 전체를 다른 묶음과 분리한다."""
    owners = set()
    char_id = issue.evidence.get("char_id")

    for target in issue.targets:
        if "id" in target:
            key = target["id"]

            if key not in index.pages:
                return ()

            if "row" in target and (key, target["row"], target["column"]) not in index.cells:
                return ()

            owners.add(key)
            continue

        if target["bbox"] is None:
            return ()

        page = target["page"]
        candidates = index.boxes.get((page, tuple(target["bbox"])), set())

        if issue.code in ("TEXT_ORIENTATION", "CHAR_CLIPPED") and isinstance(char_id, str):
            by_char = index.characters.get((page, char_id), set())

            if candidates and candidates != by_char:
                return ()

            candidates = by_char

        if len(candidates) != 1:
            return ()

        owners.update(candidates)

    return tuple(sorted(owners))


def _topic(issue: Issue) -> str:
    """현재 상태를 바꾸지 않고 보존된 지적의 내용을 분류한다."""

    if issue.code == "UNRESOLVED_STRUCTURE":
        match issue.evidence.get("field"):
            case "page.failed":
                return "쪽 추출 실패"
            case "section.uncertain":
                return "섹션 미확정"
            case "element.uncertain":
                return "요소 미확정"
            case "element.ownership":
                return "소속 미확정"
            case "cell.value_state":
                return "셀 미판독"
            case _:
                return "구조 미확정"

    match issue.code:
        case "TABLE_HEADER_CONFIRM":
            return "표 머리글"
        case ("TABLE_GRID" | "TABLE_OVERLAP" | "NESTED_TABLE"
              | "TABLE_LAYOUT_CONFIRM" | "CELL_TEXT_ORIENTATION" | "TABLE_CANDIDATE_FAILED"):
            return "표 구조"
        case "PARAGRAPH_CONTINUATION" | "CONTINUATION_CONFIRM" | "TABLE_CONTINUATION" | "TABLE_ROW_CONTINUATION":
            return "표·문단 연결"
        case "CAPTION_AMBIGUOUS" | "CAPTION_MISSING" | "CAPTION_UNBOUND" | "CAPTION_VARIANT":
            return "캡션"
        case "ELEMENT_KIND_CONFIRM" | "FIGURE_REGION" | "TYPE_CONFIRM":
            return "종류·영역"
        case ("HEADING_AMBIGUOUS" | "HEADING_UNLOCATED" | "SECTION_OWNERSHIP"
              | "SECTION_PARENT" | "HEADING_CONFLICT" | "OUTLINE_TARGET" | "OUTLINE_READ"):
            return "섹션"
        case ("CHAR_CLIPPED" | "TEXT_ORIENTATION" | "COLUMN_LAYOUT"
              | "MARGIN_NUMBER_AMBIGUOUS" | "ZERO_AREA_CHAR" | "CONTENT_OVERLAP" | "PAGE_LABEL_AMBIGUOUS"):
            return "문자·배치"
        case "FOOTNOTE_LINK":
            return "각주"
        case "ASSET_FAILED":
            return "그림 저장"
        case "AI_FINDING":
            return "검수 지적"
        case "SOURCE_PAGE":
            return "쪽 추출 실패"
        case "REFERENCE_EXPANDED":
            return "원문 참조"
        case _:
            return "기타"


def _case(doc_id: str, owners: tuple[str, ...], issues: list[Issue], index: _EvidenceIndex) -> ReviewCase:
    """위치와 지적을 요약하고 입력 순서에 영향받지 않는 목록용 ID를 만든다."""
    pages = set()

    for issue in issues:
        for target in issue.targets:
            if "page" in target:
                pages.add(target["page"])
            else:
                pages.update(index.pages.get(target["id"], ()))

    for owner in owners:
        pages.update(index.pages[owner])

    issue_ids = tuple(sorted(issue.id for issue in issues))
    codes = tuple(sorted({issue.code for issue in issues}))
    topics = tuple(sorted({_topic(issue) for issue in issues}))
    payload = json.dumps([1, doc_id, owners, issue_ids], ensure_ascii=False, separators=(",", ":"))
    identifier = "case:" + hashlib.sha256(payload.encode("utf-8")).hexdigest()

    return ReviewCase(identifier, tuple(sorted(pages)), owners, issue_ids, codes, topics)


def group_issues(document: DocumentData, issues: tuple[Issue, ...]) -> tuple[ReviewCase, ...]:
    """검증된 한 문서에서 호출자가 선택한 지적을 대상별로 한 번씩 표시한다."""

    if not issues:
        return ()

    if len({issue.id for issue in issues}) != len(issues):
        raise ReviewError("INTEGRITY", {"path": "issues"})

    index = _index(document, issues)
    groups = defaultdict(list)

    for issue in issues:
        owners = _owners(issue, index)
        groups[owners, "" if owners else issue.id].append(issue)

    cases = [_case(document.doc_id, owners, items, index) for (owners, _), items in groups.items()]

    return tuple(sorted(cases, key=lambda item: (not item.pages, item.pages, item.id)))


def review_cases(snapshot: Snapshot) -> tuple[ReviewCase, ...]:
    """현재 열린 항목만 보여주며 미검수 단위·처리 기록·승인은 바꾸지 않는다."""
    opened = set(evaluate(snapshot).open_issue_ids)
    failures = {key for key in opened if key.startswith("review_failed:")}
    requested = opened - failures
    items = {issue.id: issue for issue in snapshot.issues if issue.id in requested}

    # 상태 계산에서만 생성된 구조 지적도 실제 필드와 위치를 찾아 표시한다.
    if requested - items.keys():
        for issue in validate_document(snapshot.document):
            if issue.id in requested:
                items[issue.id] = issue

        if requested - items.keys():
            raise ReviewError("INTEGRITY", {"path": "issues"})

    cases = group_issues(snapshot.document, tuple(items.values()))

    if not failures:
        return cases

    result = list(cases)

    for key in failures:
        identifier = "case:" + key.removeprefix("review_failed:")
        result.append(ReviewCase(identifier, (), (), (key,), ("REVIEW_FAILED",), ("검수 실패",)))

    return tuple(sorted(result, key=lambda item: (not item.pages, item.pages, item.id)))
