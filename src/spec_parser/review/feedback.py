"""검토자가 지정한 답변을 발행 항목과 현재 저장본에 읽기 전용으로 대조한다."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, fields, replace
from pathlib import Path
from typing import Literal

from spec_parser.bundle_store import read_bundle
from spec_parser.review.state import evaluate
from spec_parser.types import (
    Assessment, DocumentData, DocumentSpec, JsonValue, ReviewError, StoreError, StoredSnapshot, TableContent,
)

_FORMAT = "spec-review-feedback-2"
_MAX_BYTES = 80_000_000
_MAX_UNITS = 2_000


@dataclass(frozen=True, slots=True)
class PublishedItem:
    ref: dict[str, str | int | None]
    spec: DocumentSpec
    snapshot_id: str
    question: str
    current: str
    reason: str
    choices: dict[str, str]
    location: dict[str, JsonValue]
    related_issue_id: str | None
    related_binding: str | None


@dataclass(frozen=True, slots=True)
class PublishedList:
    scope: Literal["edition", "cells", "source"]
    bundle: str
    screen_sha256: str
    items: tuple[PublishedItem, ...]


@dataclass(frozen=True, slots=True)
class FeedbackProblem:
    code: str
    row: int | None
    field: str | None


@dataclass(frozen=True, slots=True)
class CurrentEvidence:
    snapshot_id: str
    generation: int
    spec: DocumentSpec
    source: str
    parsed: str | None
    doc: str | None
    issue_status: Literal["unknown", "open", "closed", "automatic", "missing", "none"]
    binding: str | None
    cell_state: Literal["present", "empty", "unread"] | None


@dataclass(frozen=True, slots=True)
class FeedbackMatch:
    row: int
    item: PublishedItem
    choice: str
    text: str
    memo: str
    status: Literal["matched", "recheck", "handled", "blocked"]
    reasons: tuple[str, ...]
    current: CurrentEvidence | None


@dataclass(frozen=True, slots=True)
class FeedbackFile:
    number: int
    path: Path
    sha256: str | None
    scope: Literal["edition", "cells", "source"] | None
    bundle: str | None
    screen_sha256s: tuple[str, ...]
    entry_count: int | None
    rows: tuple[FeedbackMatch, ...]
    problem: FeedbackProblem | None


@dataclass(frozen=True, slots=True)
class _Origin:
    items: dict[tuple[str, str], PublishedItem]
    screens: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class _Entry:
    number: int
    row: int
    scope: Literal["edition", "cells", "source"]
    item: PublishedItem
    choice: str
    text: str
    memo: str


@dataclass(frozen=True, slots=True)
class _Accepted:
    number: int
    path: Path
    sha256: str
    scope: Literal["edition", "cells", "source"]
    bundle: str
    screen_sha256s: tuple[str, ...]
    entries: tuple[_Entry, ...]


def _index_publications(publications: tuple[PublishedList, ...]) -> dict[tuple[str, str], _Origin]:
    excluded = _publication_conflicts(publications)
    catalog = {}
    screens = {}

    for publication in publications:
        scope = publication.scope
        key = (scope, publication.bundle)

        if key in excluded:
            continue

        if (
            scope not in ("edition", "cells", "source") or not _is_digest(publication.screen_sha256)
            or not all(_valid_item(scope, item) for item in publication.items) or not _valid_bundle(publication)
        ):
            excluded.add(key)
            continue

        items = {(item.ref["slug"], item.ref["id"]): item for item in publication.items}

        if len(items) != len(publication.items) or (key in catalog and tuple(catalog[key]) != tuple(items)):
            excluded.add(key)
            continue

        catalog.setdefault(key, items)
        screens.setdefault(key, set()).add(publication.screen_sha256)

    return {
        key: _Origin(items, tuple(sorted(screens[key])))
        for key, items in catalog.items() if key not in excluded
    }


def _read_feedback(
    number: int,
    path: Path,
    catalog: dict[tuple[str, str], _Origin],
) -> _Accepted | FeedbackFile:
    try:
        with path.open("rb") as stream:
            raw = stream.read(_MAX_BYTES + 1)
    except (OSError, ValueError):
        problem = FeedbackProblem("FILE_IO", None, None)

        return FeedbackFile(number, path, None, None, None, (), None, (), problem)

    if len(raw) > _MAX_BYTES:
        problem = FeedbackProblem("FILE_SIZE", None, None)

        return FeedbackFile(number, path, None, None, None, (), None, (), problem)

    digest = hashlib.sha256(raw).hexdigest()
    data = _decode(raw)
    problem = data if isinstance(data, FeedbackProblem) else _check_header(data)

    if problem is not None:
        return FeedbackFile(number, path, digest, None, None, (), None, (), problem)

    scope, bundle, entries = data["scope"], data["bundle"], data["entries"]
    origin = catalog.get((scope, bundle))

    if origin is None:
        problem = FeedbackProblem("PUBLICATION", None, "bundle")

        return FeedbackFile(number, path, digest, scope, bundle, (), len(entries), (), problem)

    checked = _check_rows(number, scope, entries, origin)

    if isinstance(checked, FeedbackProblem):
        return FeedbackFile(number, path, digest, scope, bundle, origin.screens, len(entries), (), checked)

    return _Accepted(number, path, digest, scope, bundle, origin.screens, checked)


def _check_entry(
    number: int,
    scope: Literal["edition", "cells", "source"],
    row: int,
    value: JsonValue,
    origin: _Origin,
    seen: set[tuple[str, str]],
) -> _Entry | FeedbackProblem:
    path = f"entries[{row - 1}]"

    if not isinstance(value, dict):
        return FeedbackProblem("ENTRY", row, path)

    field = _entry_field(value)

    if field is not None:
        return FeedbackProblem("ENTRY", row, f"{path}.{field}")

    ref = value["ref"]
    key = (ref["slug"], ref["id"])
    item = origin.items.get(key)

    if item is None:
        return FeedbackProblem("REFERENCE", row, f"{path}.ref")

    checks = {k: type(ref.get(k)) is type(v) and ref.get(k) == v for k, v in item.ref.items()}
    field = _first_field(ref, checks)

    if field is not None:
        return FeedbackProblem("REFERENCE", row, f"{path}.ref.{field}")

    if key in seen:
        return FeedbackProblem("DUPLICATE", row, f"{path}.ref")

    choice, text, memo = value["choice"], value["text"], value["memo"]
    problem = _check_opinion(row, item, choice, text, memo)

    if problem is not None:
        return problem

    return _Entry(number, row, scope, item, choice, text, memo)


def _current_evidence(
    directory: Path | None,
    entries: list[_Entry],
) -> dict[tuple[int, int], FeedbackMatch]:
    base = assessment = None
    blocked = ("NO_CURRENT",)

    if directory is not None:
        try:
            stored = read_bundle(directory)
        except StoreError as exc:
            blocked = (exc.code,)
        else:
            base, assessment, blocked = _review_current(stored, entries[0].item)

    if assessment is not None:
        opened = set(assessment.open_issue_ids)
        tables = {
            element.id: element.content for element in stored.snapshot.document.elements
            if isinstance(element.content, TableContent)
        }

    matches = {}

    for entry in entries:
        current = base

        if assessment is not None:
            current = _find_evidence(entry, base, assessment, opened, tables)

        matches[entry.number, entry.row] = _compare_item(entry, current, blocked)

    return matches


def _compare_item(
    entry: _Entry,
    current: CurrentEvidence | None,
    blocked: tuple[str, ...],
) -> FeedbackMatch:
    if current is None or blocked:
        status, reasons = "blocked", blocked
    else:
        reasons = _differences(entry, current)
        closed = current.issue_status == "closed"

        if current.snapshot_id == entry.item.snapshot_id and (reasons or closed):
            status = "blocked"
            reasons = ("INCONSISTENT", *reasons)
        elif entry.scope != "source" and closed:
            status = "handled"
            reasons = ("ALREADY_HANDLED", *reasons)
        else:
            status = "recheck" if reasons else "matched"

    return FeedbackMatch(entry.row, entry.item, entry.choice, entry.text, entry.memo, status, reasons, current)


def _as_fields(value: object) -> dict[str, object]:
    return {field.name: getattr(value, field.name) for field in fields(value)}


def _canonical(value: object) -> bytes:
    return json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False, default=_as_fields,
    ).encode("utf-8")


def _is_digest(value: object) -> bool:
    return isinstance(value, str) and len(value) == 64 and all(c in "0123456789abcdef" for c in value)


def _valid_item(scope: str, item: PublishedItem) -> bool:
    ref = item.ref
    keys = {"slug", "id", "source", "parsed", "doc", "revision", "group", "binding"}

    if scope != "edition":
        keys.update(("owner", "row", "col"))

    if ref.keys() != keys or not all(isinstance(ref[k], str) and ref[k] for k in ("slug", "id", "revision")):
        return False

    if not _is_digest(item.snapshot_id) or not all(_is_digest(ref[k]) for k in ("source", "parsed", "doc", "binding")):
        return False

    if not item.question or not all(isinstance(v, str) for v in (item.question, item.current, item.reason)):
        return False

    if not item.choices or not all(isinstance(v, str) and v for pair in item.choices.items() for v in pair):
        return False

    related = item.related_issue_id

    if scope == "source":
        if ref["group"] != "" or not isinstance(ref["owner"], str) or ref["row"] is not None or ref["col"] is not None:
            return False

        if related is None:
            if item.related_binding is not None:
                return False
        elif not isinstance(related, str) or not related or not _is_digest(item.related_binding):
            return False
    else:
        if not isinstance(ref["group"], str) or not ref["group"] or related is not None or item.related_binding is not None:
            return False

        if scope == "cells":
            if not isinstance(ref["owner"], str) or not ref["owner"]:
                return False

            if not all(type(ref[k]) is int and ref[k] > 0 for k in ("row", "col")):
                return False

    return _valid_detail(scope, item)


def _valid_detail(scope: str, item: PublishedItem) -> bool:
    loc = item.location

    if scope == "edition":
        if item.choices.keys() != {"same", "change", "hold"} or loc.keys() != {"boxes", "targets", "parts"}:
            return False

        if not all(isinstance(v, list) for v in loc.values()) or not loc["boxes"]:
            return False

        return all(
            isinstance(part, list) and part and type(part[0]) is int and 0 <= part[0] < len(loc["boxes"])
            for part in loc["parts"]
        )

    shots = loc.get("shots")

    if not isinstance(shots, list) or not shots:
        return False

    for shot in shots:
        if not isinstance(shot, dict) or type(shot.get("page")) is not int or shot["page"] < 1:
            return False

        if shot.keys() & {"src", "full", "view"}:
            return False

    if scope == "cells":
        return (
            loc.keys() == {"page", "cellBox", "shots"} and type(loc["page"]) is int and loc["page"] > 0
            and isinstance(loc["cellBox"], list) and len(loc["cellBox"]) == 4
        )

    if loc.keys() != {"title", "shots"} or not isinstance(loc["title"], str) or not loc["title"]:
        return False

    ref = item.ref
    prefix, _, signature = ref["id"].partition(":")

    if item.choices.keys() != {"hold"} or prefix != "question" or not _is_digest(signature):
        return False

    data = [ref["source"], ref["parsed"], signature, shots, item.current, item.reason]

    return hashlib.sha256(_canonical(data)).hexdigest() == ref["binding"]


def _valid_bundle(publication: PublishedList) -> bool:
    if publication.scope == "edition":
        slug, _, doc = publication.bundle.rpartition("-")

        return bool(slug) and _is_digest(doc) and all(
            item.ref["slug"] == slug and item.ref["doc"] == doc for item in publication.items
        )

    rows = []

    for item in publication.items:
        ref = item.ref

        if publication.scope == "cells":
            cell = {"row": ref["row"], "col": ref["col"], "issue": ref["id"], "group": ref["group"]}
            rows.append([ref["slug"], ref["doc"], ref["binding"], [cell]])
        else:
            rows.append([ref["slug"], ref["binding"]])

    data = ["cells", rows] if publication.scope == "cells" else rows

    return hashlib.sha256(_canonical(data)).hexdigest() == publication.bundle


def _unique_object(pairs: list[tuple[str, JsonValue]]) -> dict[str, JsonValue]:
    data = {}

    for key, value in pairs:
        if key in data:
            raise ValueError("JSON 객체에 중복된 키가 있습니다.")

        data[key] = value

    return data


def _decode(raw: bytes) -> JsonValue | FeedbackProblem:
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        return FeedbackProblem("ENCODING", None, None)

    try:
        value = json.loads(text, object_pairs_hook=_unique_object)

        # 이스케이프한 단독 서로게이트와 무한대로 해석된 숫자도 제외한다.
        _canonical(value)
    except (ValueError, OverflowError, RecursionError):
        return FeedbackProblem("JSON", None, None)

    return value


def _first_field(data: dict[str, JsonValue], checks: dict[str, bool]) -> str | None:
    missing = checks.keys() - data.keys()

    if missing:
        return min(missing)

    extra = data.keys() - checks.keys()

    if extra:
        return min(extra)

    return min((key for key, valid in checks.items() if not valid), default=None)


def _check_header(value: JsonValue) -> FeedbackProblem | None:
    if not isinstance(value, dict):
        return FeedbackProblem("FORMAT", None, None)

    if value.get("format") == "spec-unread-feedback-1":
        return FeedbackProblem("LEGACY", None, "format")

    bundle = value.get("bundle")
    field = _first_field(value, {
        "format": value.get("format") == _FORMAT,
        "scope": value.get("scope") in ("edition", "cells", "source"),
        "bundle": isinstance(bundle, str) and bool(bundle),
        "entries": isinstance(value.get("entries"), list),
    })

    return FeedbackProblem("FORMAT", None, field) if field is not None else None


def _check_rows(
    number: int,
    scope: Literal["edition", "cells", "source"],
    entries: list[JsonValue],
    origin: _Origin,
) -> tuple[_Entry, ...] | FeedbackProblem:
    if len(entries) > len(origin.items):
        return FeedbackProblem("ENTRY_LIMIT", None, "entries")

    seen = set()
    checked = []

    for row, value in enumerate(entries, 1):
        entry = _check_entry(number, scope, row, value, origin, seen)

        if isinstance(entry, FeedbackProblem):
            return entry

        seen.add((entry.item.ref["slug"], entry.item.ref["id"]))
        checked.append(entry)

    return tuple(checked)


def _check_opinion(
    row: int,
    item: PublishedItem,
    choice: str,
    text: str,
    memo: str,
) -> FeedbackProblem | None:
    path = f"entries[{row - 1}]"

    if choice and choice not in item.choices:
        return FeedbackProblem("CHOICE", row, f"{path}.choice")

    for field, value in (("memo", memo), ("text", text)):
        if len(value.encode("utf-16-le")) > 2 * _MAX_UNITS:
            return FeedbackProblem("TEXT_LIMIT", row, f"{path}.{field}")

    # Python 기본 공백과 화면의 trim()이 다르므로 화면에서 지우는 문자만 지정한다.
    spaces = (
        "\t\n\v\f\r \u00a0\u1680\u2000\u2001\u2002\u2003\u2004\u2005\u2006"
        "\u2007\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000\ufeff"
    )

    if not choice and not text.strip(spaces) and not memo.strip(spaces):
        return FeedbackProblem("EMPTY", row, path)

    return None


def _find_evidence(
    entry: _Entry,
    base: CurrentEvidence,
    assessment: Assessment,
    opened: set[str],
    tables: dict[str, TableContent],
) -> CurrentEvidence:
    ref = entry.item.ref
    identifier = entry.item.related_issue_id if entry.scope == "source" else ref["id"]
    binding = None

    if identifier is None:
        state = "none"
    else:
        binding = assessment.issue_bindings.get(identifier)

        if binding is None:
            state = "missing"
        else:
            if identifier in opened:
                state = "open"
            elif identifier in assessment.automatic_issue_ids:
                state = "automatic"
            else:
                state = "closed"

    cell_state = None

    if entry.scope == "cells" and (table := tables.get(ref["owner"])) is not None:
        start = (ref["row"] - 1, ref["col"] - 1)

        for cell in table.cells:
            if (cell.row, cell.column) == start:
                cell_state = cell.value_state
                break

    return replace(base, issue_status=state, binding=binding, cell_state=cell_state)


def _differences(entry: _Entry, current: CurrentEvidence) -> tuple[str, ...]:
    item = entry.item
    ref = item.ref
    reasons = []

    if current.snapshot_id != item.snapshot_id:
        reasons.append("VERSION_CHANGED")

    if current.parsed != ref["parsed"]:
        reasons.append("PARSED_CHANGED")

    if current.doc != ref["doc"]:
        reasons.append("DOCUMENT_CHANGED")

    expected = item.related_binding if entry.scope == "source" else ref["binding"]

    if current.issue_status == "missing":
        reasons.append("ISSUE_MISSING")
    elif current.binding is not None and current.binding != expected:
        reasons.append("BINDING_CHANGED")

    if current.issue_status == "automatic":
        reasons.append("AUTOMATIC_RECHECK")
    elif entry.scope == "source" and current.issue_status == "closed":
        reasons.append("RELATED_CLOSED")

    if entry.scope == "cells":
        if current.cell_state is None:
            reasons.append("CELL_MISSING")
        elif current.cell_state != "unread":
            reasons.append("CELL_CHANGED")

    return tuple(reasons)


def _publication_conflicts(publications: tuple[PublishedList, ...]) -> set[tuple[str, str]]:
    editions = {}
    first = {}
    bad_editions = set()
    bad_items = set()
    excluded = set()

    for publication in publications:
        for item in publication.items:
            ref = item.ref
            slug, identifier = ref.get("slug"), ref.get("id")

            if not isinstance(slug, str) or not slug or not isinstance(identifier, str) or not identifier:
                excluded.add((publication.scope, publication.bundle))
                continue

            version = (item.spec, item.snapshot_id, ref.get("source"), ref.get("parsed"),
                       ref.get("doc"), ref.get("revision"))

            if editions.setdefault(slug, version) != version:
                bad_editions.add(slug)

            key = (publication.scope, slug, identifier)
            original = first.setdefault(key, item)

            if original is not item and _canonical(original) != _canonical(item):
                bad_items.add(key)

    for publication in publications:
        name = (publication.scope, publication.bundle)

        if name in excluded:
            continue

        for item in publication.items:
            slug = item.ref["slug"]

            if slug in bad_editions or (publication.scope, slug, item.ref["id"]) in bad_items:
                excluded.add(name)
                break

    return excluded


def _entry_field(value: dict[str, JsonValue]) -> str | None:
    keys = {"choice", "text", "memo", "ref"}
    ref = value.get("ref")
    missing = keys - value.keys()

    if isinstance(ref, dict):
        missing.update(f"ref.{key}" for key in {"slug", "id"} - ref.keys())

    if missing:
        return min(missing)

    extra = value.keys() - keys

    if extra:
        return min(extra)

    invalid = {key for key in ("choice", "text", "memo") if not isinstance(value[key], str)}

    if isinstance(ref, dict):
        invalid.update(f"ref.{key}" for key in ("slug", "id") if not isinstance(ref[key], str))
    else:
        invalid.add("ref")

    return min(invalid, default=None)


def _review_current(
    stored: StoredSnapshot,
    item: PublishedItem,
) -> tuple[CurrentEvidence, Assessment | None, tuple[str, ...]]:
    document: DocumentData = stored.snapshot.document
    base = CurrentEvidence(
        stored.snapshot_id, stored.generation, document.spec, document.doc_id, None, None, "unknown", None, None,
    )
    blocked = []

    if (document.spec.kind, document.spec.version) != (item.spec.kind, item.spec.version):
        blocked.append("SPEC_MISMATCH")

    if document.doc_id != item.ref["source"]:
        blocked.append("SOURCE_MISMATCH")

    if blocked:
        return base, None, tuple(blocked)

    try:
        assessment = evaluate(stored.snapshot)
    except ReviewError as exc:
        return base, None, (exc.code,)

    parsed = hashlib.sha256(_canonical(document)).hexdigest()
    base = replace(base, parsed=parsed, doc=assessment.document_hash)

    return base, assessment, ()


def match_feedback(
    files: tuple[Path, ...],
    publications: tuple[PublishedList, ...],
    current_dirs: dict[str, Path],
) -> tuple[FeedbackFile, ...]:
    """지정한 답변과 발행 목록을 대조하고 판별 한 버전에서 확인한 근거를 반환한다."""
    if not files:
        return ()

    catalog = _index_publications(publications)
    inputs = [_read_feedback(number, path, catalog) for number, path in enumerate(files, 1)]
    editions: dict[str, list[_Entry]] = {}

    for source in inputs:
        if isinstance(source, _Accepted):
            for entry in source.entries:
                editions.setdefault(entry.item.ref["slug"], []).append(entry)

    matches = {}

    for slug in sorted(editions):
        matches.update(_current_evidence(current_dirs.get(slug), editions[slug]))

    results = []

    for source in inputs:
        if isinstance(source, FeedbackFile):
            results.append(source)
            continue

        rows = tuple(matches[source.number, entry.row] for entry in source.entries)
        results.append(FeedbackFile(
            source.number, source.path, source.sha256, source.scope, source.bundle, source.screen_sha256s,
            len(source.entries), rows, None,
        ))

    return tuple(results)
