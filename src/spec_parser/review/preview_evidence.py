"""수정 전 원문 조각과 지적별 근거 대조."""

from __future__ import annotations

import copy
import hashlib
import math
from collections import defaultdict
from dataclasses import replace
from io import BytesIO

import pdfplumber
import pypdf

from spec_parser.pdf_source.read import page_transform
from spec_parser.structure import validate_document
from spec_parser.types import (
    Assessment, Box, Cell, Change, CorrectionError, CorrectionSet, DocumentData, Element, Fragment, Issue,
    JsonValue, PageData, RegionRequest, Resolution, Section, Snapshot, StoredSnapshot, TableContent,
)


def current_issues(snapshot: Snapshot, wanted: set[str]) -> dict[str, Issue]:
    """저장 이력에 없는 현재 구조 지적도 같은 식별자로 찾는다."""
    issues = {issue.id: issue for issue in snapshot.issues if issue.id in wanted}

    if wanted - issues.keys():
        issues.update((issue.id, issue) for issue in validate_document(snapshot.document) if issue.id in wanted)

    return issues


def _cells(document: DocumentData) -> dict[tuple[str, int, int], Cell]:
    return {
        (element.id, cell.row, cell.column): cell
        for element in document.elements if isinstance(element.content, TableContent) for cell in element.content.cells
    }


def _parts(item: PageData | Section | Element | RegionRequest | None) -> tuple[Fragment, ...]:
    if isinstance(item, PageData):
        return item.margin_numbers + tuple(entry.fragment for entry in item.excluded)

    if isinstance(item, Section):
        return (item.anchor,)

    if isinstance(item, RegionRequest):
        return (Fragment(item.page, item.bbox, (), "", "evidence", None),)

    if isinstance(item, Element):
        if isinstance(item.content, TableContent):
            return item.fragments + tuple(part for cell in item.content.cells for part in cell.fragments)

        return item.fragments

    return ()


def _locations(
    document: DocumentData,
    pages: set[int],
) -> dict[tuple[str | int, int | None, int | None], tuple[Fragment, ...]]:
    locations = {(item.id, None, None): _parts(item) for item in document.sections}
    locations.update(((item.id, None, None), _parts(item)) for item in document.elements)
    locations.update(((item.asset_id, None, None), _parts(item)) for item in document.asset_requests)

    if pages:
        grouped = defaultdict(list)

        for page in document.pages:
            if page.number in pages:
                grouped[page.number].extend(_parts(page))

        for parts in locations.values():
            for fragment in parts:
                if fragment.page in pages:
                    grouped[fragment.page].append(fragment)

        locations.update(((number, None, None), tuple(parts)) for number, parts in grouped.items())

    # 셀이 비어 있어도 같은 표의 다른 칸이나 표 전체를 셀 근거로 대체하지 않는다.
    locations.update((key, cell.fragments) for key, cell in _cells(document).items())

    return locations


def _in_target(fragment: Fragment, target: dict[str, JsonValue]) -> bool:
    if fragment.page != target["page"]:
        return False

    box = target["bbox"]

    if box is None:
        return True

    left, top, right, bottom = fragment.bbox

    return max(left, box[0]) < min(right, box[2]) and max(top, box[1]) < min(bottom, box[3])


def _options(
    issue: Issue,
    locations: dict[tuple[str | int, int | None, int | None], tuple[Fragment, ...]],
) -> tuple[Fragment, ...]:
    matches = {}
    char_id = issue.evidence.get("char_id")

    for target in issue.targets:
        key = target.get("id", target.get("page")), target.get("row"), target.get("column")

        for part in locations.get(key, ()):
            if "page" in target and not _in_target(part, target):
                continue

            if isinstance(char_id, str) and char_id not in part.char_ids:
                continue

            matches[part] = None

    return tuple(matches)


def evidence_options(snapshot: Snapshot, issue_id: str) -> tuple[Fragment, ...]:
    """처리할 지적의 원래 조각을 반환한다. 근거가 없으면 임의로 만들지 않는다."""
    issue = current_issues(snapshot, {issue_id}).get(issue_id)

    if issue is None:
        return ()

    pages = {target["page"] for target in issue.targets if "page" in target}

    return _options(issue, _locations(snapshot.document, pages))


def _page_chars(original: pypdf.PageObject, page: PageData) -> dict[str, tuple[str, Box, int | None]]:
    # 원문 추출과 같은 표시 좌표를 사용하며 쪽 사본은 메모리 안에서만 유지한다.
    source = copy.copy(original)
    source.pop("/Annots", None)
    writer = pypdf.PdfWriter()

    try:
        sheet = writer.add_page(source)
        width, height, transform = page_transform(
            tuple(map(float, sheet.mediabox)), tuple(map(float, sheet.cropbox)),
            float(sheet.user_unit), float(original.rotation),
        )

        if (width, height) != (page.width, page.height):
            raise ValueError

        sheet.add_transformation(transform)
        sheet.mediabox = pypdf.generic.RectangleObject((0, 0, width, height))
        sheet.cropbox = pypdf.generic.RectangleObject((0, 0, width, height))
        sheet[pypdf.generic.NameObject("/Rotate")] = pypdf.generic.NumberObject(0)
        sheet[pypdf.generic.NameObject("/UserUnit")] = pypdf.generic.NumberObject(1)
        result = {}

        with BytesIO() as stream:
            writer.write(stream)
            stream.seek(0)

            with pdfplumber.open(stream) as pdf:
                for index, char in enumerate(pdf.pages[0].chars):
                    left, top = max(0.0, char["x0"]), max(0.0, char["top"])
                    right, bottom = min(width, char["x1"]), min(height, char["bottom"])

                    if left < right and top < bottom:
                        result[f"p{page.number}:c{index}"] = (
                            char["text"], (left, top, right, bottom), _rotation(char["matrix"]),
                        )

        return result
    finally:
        writer.close()


def _check_fragment(fragment: Fragment, chars: dict[str, tuple[str, Box, int | None]], empty: bool) -> None:
    letters = []
    left, top, right, bottom = fragment.bbox

    for identifier in fragment.char_ids:
        text, box, rotation = chars[identifier]

        if fragment.rotation is not None and fragment.rotation != rotation:
            raise ValueError

        if max(left, box[0]) >= min(right, box[2]) or max(top, box[1]) >= min(bottom, box[3]):
            raise ValueError

        letters.append(text)

    if "".join(letters) != fragment.raw_text:
        raise ValueError

    if empty:
        for text, (x0, y0, x1, y1), _ in chars.values():
            if text.strip() and left <= (x0 + x1) / 2 < right and top <= (y0 + y1) / 2 < bottom:
                raise ValueError


def _check_pdf(
    base: StoredSnapshot,
    selected: set[Fragment],
    empty: set[Fragment],
) -> dict[str, tuple[str, Box, int | None]]:
    if not selected and not empty:
        return {}

    details = {"path": "evidence", "reason": "SOURCE_EVIDENCE"}

    try:
        if hashlib.sha256(base.source_bytes).hexdigest() != base.snapshot.document.doc_id:
            raise ValueError

        letters = {}
        groups = defaultdict(list)
        pages = {page.number: page for page in base.snapshot.document.pages}

        for fragment in selected | empty:
            groups[fragment.page].append(fragment)

        with BytesIO(base.source_bytes) as stream:
            reader = pypdf.PdfReader(stream, strict=False)

            try:
                for number in sorted(groups):
                    details["page"] = number
                    chars = _page_chars(reader.pages[number - 1], pages[number])

                    for part in sorted(groups[number], key=lambda f: (
                        f.bbox, f.char_ids, f.raw_text, f.role, -1 if f.rotation is None else f.rotation,
                    )):
                        details["bbox"] = list(part.bbox)
                        _check_fragment(part, chars, part in empty)
                        del details["bbox"]

                    letters.update(chars)
                del details["page"]
            finally:
                reader.close()

        return letters
    except Exception as exc:
        raise CorrectionError("INVALID_CORRECTION", details) from exc


def _empty_fragments(old: dict[tuple[str, int, int], Cell], new: dict[tuple[str, int, int], Cell]) -> set[Fragment]:
    check = set()

    for key, cell in old.items():
        changed = new.get(key)

        if cell.value_state != "unread" or changed is None or changed.value_state != "empty":
            continue

        if not cell.fragments or cell.fragments != changed.fragments:
            raise CorrectionError("INVALID_CORRECTION", {"path": "changes", "reason": "CELL_EVIDENCE"})

        check.update(cell.fragments)

    return check


def _changed_target(
    target: dict[str, JsonValue],
    pairs: tuple[tuple[Change, Change], ...],
    old: dict[tuple[str, int, int], Cell],
    new: dict[tuple[str, int, int], Cell],
    char_id: str | None,
    chars: dict[str, tuple[str, Box, int | None]],
) -> bool:
    if "row" in target:
        key = target["id"], target["row"], target["column"]
        cell = new.get(key)

        return key in old and old[key] != cell and (cell is None or cell.value_state != "unread")

    for before, after in pairs:
        if before.value == after.value:
            continue

        if "id" in target:
            if before.key == target["id"]:
                return True

            continue

        if target["bbox"] is None and char_id is None:
            if before.key == target["page"] or any(
                part.page == target["page"] for part in _parts(before.value) + _parts(after.value)
            ):
                return True

            continue

        for part in _changed_parts(before, after, chars):
            if _in_target(part, target) and (char_id is None or char_id in part.char_ids):
                return True

    return False


def change_pairs(document: DocumentData, corrections: CorrectionSet) -> tuple[tuple[Change, Change], ...]:
    """명시적 재생성도 포함하도록 변경 요청 하나에 전후 한 쌍을 남긴다."""
    objects = {
        "pages": {item.number: item for item in document.pages},
        "sections": {item.id: item for item in document.sections},
        "elements": {item.id: item for item in document.elements},
        "asset_requests": {item.asset_id: item for item in document.asset_requests},
    }
    result = []

    for change in corrections.changes:
        old = objects[change.collection].get(change.key)
        previous = Change(change.collection, "put" if old is not None else "delete", change.key, old)
        result.append((previous, change))

    return tuple(result)


def _check_one(
    resolution: Resolution,
    issue: Issue,
    locations: dict[tuple[str | int, int | None, int | None], tuple[Fragment, ...]],
    after: Assessment,
) -> None:
    path = f"resolutions[{issue.id}]"
    options = {replace(part, role="evidence") for part in _options(issue, locations)}

    if any(replace(part, role="evidence") not in options for part in resolution.evidence):
        raise CorrectionError("INVALID_CORRECTION", {"path": path, "reason": "EVIDENCE_MISMATCH"})

    if resolution.action == "reopen":
        if issue.id not in after.open_issue_ids:
            raise CorrectionError("INVALID_CORRECTION", {"path": path, "reason": "NOT_REOPENED"})
    elif issue.id in after.open_issue_ids:
        raise CorrectionError("INVALID_CORRECTION", {"path": path, "reason": "STILL_OPEN"})


def check_resolutions(
    base: StoredSnapshot,
    candidate: Snapshot,
    before: Assessment,
    after: Assessment,
    corrections: CorrectionSet,
    pairs: tuple[tuple[Change, Change], ...],
) -> tuple[str, ...]:
    """기준판의 지적·칸·원문을 대조하고 실제 자료 생성에 달린 처리를 분리한다."""
    selected = _new_text(pairs)

    if not corrections.resolutions and not any(item.collection == "elements" for item in corrections.changes):
        _check_pdf(base, selected, set())

        return ()

    issues = current_issues(base.snapshot, {item.issue_id for item in corrections.resolutions})
    pages = {target["page"] for issue in issues.values() for target in issue.targets if "page" in target}
    locations = _locations(base.snapshot.document, pages) if issues else {}
    old = _cells(base.snapshot.document)
    new = _cells(candidate.document)
    opened = set(before.open_issue_ids)
    automatic = set(before.automatic_issue_ids)
    pending = []

    for resolution in corrections.resolutions:
        issue = issues.get(resolution.issue_id)

        eligible = automatic if resolution.action == "reopen" else opened

        if issue is None or issue.id not in eligible:
            path = f"resolutions[{resolution.issue_id}]"

            raise CorrectionError("INVALID_CORRECTION", {"path": path, "reason": "NOT_OPEN"})

        _check_one(resolution, issue, locations, after)

        if issue.code == "ASSET_FAILED":
            pending.append(issue.id)

        selected.update(resolution.evidence)

    if any(issue.code == "UNRESOLVED_STRUCTURE" for issue in issues.values()):
        _check_unresolved(base.snapshot.document, candidate.document, corrections, issues, old, new)

    chars = _check_pdf(base, selected, _empty_fragments(old, new))

    for item in corrections.resolutions:
        if item.action == "fixed" and item.issue_id not in pending:
            _check_fixed(issues[item.issue_id], pairs, old, new, chars)

    return tuple(sorted(pending))


def _rotation(matrix: tuple[float, ...]) -> int | None:
    a, b, c, d, _, _ = map(float, matrix)
    r, s = math.hypot(a, b), math.hypot(c, d)

    if r <= 0 or s <= 0 or a * d - b * c <= 0 or abs(a * c + b * d) / (r * s) > math.sin(math.radians(0.1)):
        return None

    theta = math.degrees(math.atan2(b, a)) % 360
    distance, nearest = min((abs((theta - angle + 180) % 360 - 180), angle) for angle in (0, 90, 180, 270))

    return nearest if distance <= 0.1 else None


def _same_position(left: dict[str, JsonValue], right: dict[str, JsonValue]) -> bool:
    if left.get("page") != right["page"] or not isinstance(left.get("bbox"), list):
        return False

    ids = left.get("char_ids", [])

    if isinstance(ids, list) and any(isinstance(key, str) and key in right["char_ids"] for key in ids):
        return True

    x0, y0, x1, y1 = left["bbox"]
    u0, v0, u1, v1 = right["bbox"]

    return (
        x0 <= (u0 + u1) / 2 < x1 and y0 <= (v0 + v1) / 2 < y1
        and u0 <= (x0 + x1) / 2 < u1 and v0 <= (y0 + y1) / 2 < v1
    )


def _same_problem(
    original: Issue,
    remaining: Issue,
    previous: set[str],
    old: dict[tuple[str, int, int], Cell],
    new: dict[tuple[str, int, int], Cell],
) -> bool:
    if original.evidence.get("field") != remaining.evidence["field"]:
        return False

    if len(original.targets) != 1:
        return False

    a, b = original.targets[0], remaining.targets[0]

    if a == b:
        return True

    if "row" in a and "row" in b and a["id"] == b.get("id"):
        first = old.get((a["id"], a["row"], a["column"]))
        second = new[b["id"], b["row"], b["column"]]

        if first and (
            max(first.row, second.row) < min(first.row + first.rowspan, second.row + second.rowspan)
            and max(first.column, second.column) < min(first.column + first.colspan, second.column + second.colspan)
        ):
            return True

    if remaining.id in previous:
        return False

    fragments = original.evidence.get("fragments", [])

    if not isinstance(fragments, list):
        return False

    return any(
        _same_position(left, right)
        for left in fragments if isinstance(left, dict)
        for right in remaining.evidence["fragments"]
    )


def _check_unresolved(
    original: DocumentData,
    candidate: DocumentData,
    corrections: CorrectionSet,
    issues: dict[str, Issue],
    old: dict[tuple[str, int, int], Cell],
    new: dict[tuple[str, int, int], Cell],
) -> None:
    active = {issue.id: issue for issue in validate_document(original)}
    previous = set(active)

    if not active:
        return

    remaining = validate_document(candidate)

    for item in corrections.resolutions:
        issue = issues[item.issue_id]

        if issue.code != "UNRESOLVED_STRUCTURE":
            continue

        # 이전 ID가 이력에 남아 있으면 현재 같은 원문에서 계속된 문제도 찾아야 한다.
        if issue.id in active:
            related = [active[issue.id]]
        else:
            related = [other for other in active.values() if _same_problem(issue, other, set(), old, old)]

        if not related:
            continue

        path = f"resolutions[{item.issue_id}]"

        if item.action == "rejected":
            raise CorrectionError("INVALID_CORRECTION", {"path": path, "reason": "ACTIVE_REJECTION"})

        if any(_same_problem(origin, other, previous, old, new) for origin in related for other in remaining):
            raise CorrectionError("INVALID_CORRECTION", {"path": path, "reason": "STILL_OPEN"})


def _changed_parts(
    before: Change,
    after: Change,
    chars: dict[str, tuple[str, Box, int | None]],
) -> set[Fragment]:
    a, b = before.value, after.value

    if isinstance(a, PageData) and isinstance(b, PageData):
        touched = set(a.margin_numbers) ^ set(b.margin_numbers)
        touched.update(part.fragment for part in set(a.excluded) ^ set(b.excluded))

        return touched

    if not isinstance(a, Element) or not isinstance(b, Element):
        return set(_parts(a)) ^ set(_parts(b))

    changed = _source_delta(a, b, chars)
    left = {(cell.row, cell.column): cell for cell in a.content.cells} if isinstance(a.content, TableContent) else {}
    right = {(cell.row, cell.column): cell for cell in b.content.cells} if isinstance(b.content, TableContent) else {}

    for key in left.keys() | right.keys():
        if key not in left:
            changed.update(right[key].fragments)
        elif key not in right:
            changed.update(left[key].fragments)
        elif left[key] != right[key]:
            changed.update(_source_delta(left[key], right[key], chars))

    return changed


def _new_text(pairs: tuple[tuple[Change, Change], ...]) -> set[Fragment]:
    selected = set()

    for before, after in pairs:
        previous = set(_parts(before.value))
        selected.update(part for part in _parts(after.value)
                        if (part.char_ids or part.raw_text) and part not in previous)

    return selected


def _source_delta(
    old: Element | Cell,
    new: Element | Cell,
    chars: dict[str, tuple[str, Box, int | None]],
) -> set[Fragment]:
    changed = set(old.fragments) ^ set(new.fragments)
    before = _mapped_letters(old, chars)
    after = _mapped_letters(new, chars)

    for key in before.keys() ^ after.keys():
        _, identifier, _ = key
        page = before[key] if key in before else after[key]
        text, box, rotation = chars[identifier]
        changed.add(Fragment(page, box, (identifier,), text, "evidence", rotation))

    return changed


def _mapped_letters(
    item: Element | Cell,
    chars: dict[str, tuple[str, Box, int | None]],
) -> dict[tuple[str, str, int], int]:
    used = defaultdict(set)

    for mapping in item.maps:
        if not mapping.inserted:
            used[mapping.field, mapping.fragment].update(range(mapping.raw_start, mapping.raw_end))

    result = {}

    for (field, index), offsets in used.items():
        part = item.fragments[index]

        if any(key not in chars for key in part.char_ids):
            continue

        # PDF의 한 글자가 여러 코드 포인트에 대응하므로 실제 전사 길이만큼 이동한다.
        start = 0

        for key in part.char_ids:
            length = len(chars[key][0])

            for offset in range(length):
                if start + offset in offsets:
                    result[field, key, offset] = part.page

            start += length

    return result


def _check_fixed(
    issue: Issue,
    pairs: tuple[tuple[Change, Change], ...],
    old: dict[tuple[str, int, int], Cell],
    new: dict[tuple[str, int, int], Cell],
    chars: dict[str, tuple[str, Box, int | None]],
) -> None:
    char_id = issue.evidence.get("char_id")
    character = char_id if isinstance(char_id, str) else None

    if not any(_changed_target(target, pairs, old, new, character, chars) for target in issue.targets):
        path = f"resolutions[{issue.id}]"

        raise CorrectionError("INVALID_CORRECTION", {"path": path, "reason": "TARGET_UNCHANGED"})
