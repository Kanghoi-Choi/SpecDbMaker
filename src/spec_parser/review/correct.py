"""사람의 수정 요청과 원문 근거를 검사해 게시 전 후보를 만든다."""

from __future__ import annotations

import copy
import hashlib
import json
import math
import re
from dataclasses import asdict, is_dataclass, replace
from types import UnionType
from typing import Literal, TypeAliasType, Union, get_args, get_origin, get_type_hints

from spec_parser.review.state import evaluate
from spec_parser.structure import validate_document
from spec_parser.types import (
    Change, CorrectionError, CorrectionSet, Element, FigureContent, Fragment,
    HumanDecision, JsonValue, PageData, RegionRequest, Resolution, ReviewError, Section,
    Snapshot, StructureError, TableContent,
    recheck_text,
)


def apply_changes(snapshot: Snapshot, current_id: str, corrections: CorrectionSet) -> Snapshot:
    """한 파일의 변경과 지적 처리를 함께 적용하고 원래 버전은 유지한다."""
    digest = re.compile("[0-9a-f]{64}")

    if (
        type(corrections) is not CorrectionSet or type(current_id) is not str or not digest.fullmatch(current_id)
        or type(corrections.expected_snapshot_id) is not str or not digest.fullmatch(corrections.expected_snapshot_id)
    ):
        raise CorrectionError("INVALID_CORRECTION", {"path": "expected_snapshot_id", "reason": "SCHEMA"})

    if current_id != corrections.expected_snapshot_id:
        raise CorrectionError("STALE_SNAPSHOT", {})

    paths = {"pages": PageData, "sections": Section, "elements": Element, "asset_requests": RegionRequest}
    path = "corrections"
    reason = "SCHEMA"
    encoder = json.JSONEncoder(ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)

    try:
        if (
            type(corrections.schema_version) is not int or corrections.schema_version != 1
            or type(corrections.actor) is not str or not corrections.actor.strip()
            or type(corrections.changes) is not tuple or type(corrections.resolutions) is not tuple
        ):
            raise ValueError

        corrections.actor.encode("utf-8")
        changes = {name: {} for name in paths}
        locations = {}
        resolutions = {}
        duplicates = []

        for index, change in enumerate(corrections.changes):
            path = f"changes[{index}]"

            if (
                type(change) is not Change or type(change.collection) is not str or change.collection not in paths
                or type(change.op) is not str or change.op not in ("put", "delete")
                or type(change.key) is not (int if change.collection == "pages" else str)
                or type(change.key) is str and not change.key
                or type(change.value) is not (paths[change.collection] if change.op == "put" else type(None))
            ):
                raise ValueError

            if type(change.key) is str:
                change.key.encode("utf-8")

            if change.key in changes[change.collection]:
                duplicates.append(path)

            if change.collection == "asset_requests" and change.op == "put" and change.value.formats != ("pdf", "png"):
                raise ValueError

            changes[change.collection][change.key] = change
            locations[change.collection, change.key] = path

        for index, resolution in enumerate(corrections.resolutions):
            path = f"resolutions[{index}]"

            if (
                type(resolution) is not Resolution or type(resolution.issue_id) is not str
                or not digest.fullmatch(resolution.issue_id)
                or type(resolution.action) is not str or resolution.action not in ("fixed", "rejected", "reopen")
                or type(resolution.reason) is not str or type(resolution.evidence) is not tuple
                or any(type(item) is not Fragment for item in resolution.evidence)
            ):
                raise ValueError

            if resolution.issue_id in resolutions:
                duplicates.append(path)

            resolutions[resolution.issue_id] = resolution

        if not corrections.changes and not resolutions:
            return snapshot

        # 직접 호출도 파일 입력과 같은 중첩 필드 타입을 요구한다. 참조 검사는 전체 교체 뒤에 한다.
        schemas = {}
        pending = [(change.value, type(change.value), f"changes[{i}].value")
                   for i, change in enumerate(corrections.changes) if change.op == "put"]
        pending.extend((resolution, Resolution, f"resolutions[{i}]")
                       for i, resolution in enumerate(corrections.resolutions))

        while pending:
            value, expected, path = pending.pop()

            if expected is JsonValue:
                if type(value) is list:
                    pending.extend((item, JsonValue, path) for item in value)
                    continue

                if type(value) not in (str, int, float, bool, dict, type(None)):
                    raise ValueError

                expected = dict[str, JsonValue] if type(value) is dict else type(value)

            if isinstance(expected, TypeAliasType):
                expected = expected.__value__

            if get_origin(expected) in (Union, UnionType):
                options = get_args(expected)

                if type(None) in options:
                    if value is None:
                        continue

                    expected, = (part for part in options if part is not type(None))
                elif type(value) in options:
                    expected = type(value)
                else:
                    raise ValueError

            origin = get_origin(expected)
            args = get_args(expected)

            if is_dataclass(expected):
                if type(value) is not expected:
                    raise ValueError

                if expected not in schemas:
                    schemas[expected] = get_type_hints(expected)

                pending.extend((getattr(value, name), field, f"{path}.{name}")
                               for name, field in schemas[expected].items())
            elif origin is tuple:
                repeated = args[-1] is Ellipsis

                if type(value) is not tuple or not repeated and len(value) != len(args):
                    raise ValueError

                pending.extend((item, args[0] if repeated else args[i], f"{path}[{i}]")
                               for i, item in enumerate(value))
            elif origin is dict:
                if type(value) is not dict or any(type(key) is not str for key in value):
                    raise ValueError

                # 순환 참조·비유한 값·잘못된 유니코드는 순회 전에 거른다.
                encoder.encode(value).encode("utf-8")
                pending.extend((item, JsonValue, path) for item in value.values())
            elif origin is Literal:
                if not any(type(value) is type(option) and value == option for option in args):
                    raise ValueError
            elif type(value) is not expected and not (expected is float and type(value) is int):
                raise ValueError
            elif expected is str:
                value.encode("utf-8")
            elif expected is float and not math.isfinite(value):
                raise ValueError

        before = evaluate(snapshot)
        bindings = before.issue_bindings
        automatic = set(before.automatic_issue_ids)
        original_hash = before.document_hash
        del before

        if duplicates:
            raise CorrectionError("INVALID_CORRECTION", {"path": duplicates[0], "reason": "DUPLICATE"})

        if any(item.action == "reopen" for item in resolutions.values()) and (
            corrections.changes or any(item.action != "reopen" for item in resolutions.values())
        ):
            raise CorrectionError("INVALID_CORRECTION", {"path": "resolutions", "reason": "RESOLUTION"})

        candidate = copy.deepcopy(snapshot)
        document = candidate.document
        objects = {
            "pages": {page.number: page for page in document.pages},
            "sections": {section.id: section for section in document.sections},
            "elements": {element.id: element for element in document.elements},
            "asset_requests": {request.asset_id: request for request in document.asset_requests},
        }
        originals = objects["elements"].copy()
        deleted = {key for key, change in changes["elements"].items() if change.op == "delete"}
        regenerate = {key for key, change in changes["asset_requests"].items() if change.op == "put"}

        # 컬렉션 순서보다 오류 종류의 우선순위가 앞선다.
        for name, group in changes.items():
            for key, change in sorted(group.items()):
                if key not in objects[name] and (change.op == "delete" or name == "pages"):
                    raise CorrectionError("INVALID_CORRECTION", {"path": locations[name, key], "reason": "NOT_FOUND"})

        for name, group in changes.items():
            for key, change in sorted(group.items()):
                old = objects[name].get(key)
                value = change.value

                if old is None or change.op == "delete" and name != "pages":
                    continue

                if name == "pages":
                    valid = value is not None and type(value.number) is int and (
                        value.number, value.width, value.height) == (key, old.width, old.height)
                elif name == "asset_requests":
                    valid = (value.asset_id, value.page, value.bbox) == (key, old.page, old.bbox)
                else:
                    valid = value.id == key

                if not valid:
                    raise CorrectionError("INVALID_CORRECTION", {"path": locations[name, key], "reason": "IMMUTABLE"})

        # 참조는 모든 교체와 삭제가 끝난 뒤 한 번에 검사한다.
        new_positions = set()

        for name, group in changes.items():
            for key, change in sorted(group.items()):
                path = locations[name, key]

                if change.op == "delete":
                    del objects[name][key]
                    continue

                value = copy.deepcopy(change.value)

                if key not in objects[name]:
                    reason = "NEW_ID"

                    if name == "asset_requests":
                        seed = {"doc_id": document.doc_id, "page": value.page, "bbox": value.bbox}
                        identifier = value.asset_id
                        prefix = "region:"
                    else:
                        if name == "sections":
                            fields = {"number": value.number, "anchor": asdict(value.anchor)}
                            position = ("section", value.anchor.page, value.anchor.bbox)
                        else:
                            fields = {"kind": value.kind, "first_fragment": asdict(value.fragments[0])}
                            position = (value.kind, value.fragments[0].page, value.fragments[0].bbox)

                        if position in new_positions:
                            raise ValueError

                        new_positions.add(position)

                        seed = {"expected_snapshot_id": current_id, "collection": name, "key_seed": fields}
                        identifier = value.id
                        prefix = "manual:"

                    if identifier != key or key != prefix + hashlib.sha256(encoder.encode(seed).encode("utf-8")).hexdigest():
                        raise ValueError

                objects[name][key] = value

        path = "document"
        reason = "REFERENCE"
        document = replace(
            document,
            pages=tuple(objects["pages"][number] for number in sorted(objects["pages"])),
            sections=tuple(sorted(objects["sections"].values(), key=lambda s: (
                s.anchor.page, s.anchor.bbox[1], s.anchor.bbox[0], s.id))),
            elements=tuple(sorted(objects["elements"].values(), key=lambda e: (
                e.fragments[0].page, e.fragments[0].bbox[1], e.fragments[0].bbox[0], e.id))),
            asset_requests=tuple(sorted(objects["asset_requests"].values(), key=lambda r: (r.page, r.bbox, r.asset_id))),
        )
        active_issues = validate_document(document)

        # 새 ID가 달라도 같은 위치에 남긴 객체의 복제본은 허용하지 않는다.
        if new_positions:
            for name, existing in (("sections", snapshot.document.sections), ("elements", snapshot.document.elements)):
                for item in existing:
                    retained = objects[name].get(item.id)

                    if retained is None:
                        continue

                    if name == "sections":
                        position = ("section", retained.anchor.page, retained.anchor.bbox)
                    else:
                        first = retained.fragments[0]
                        position = (retained.kind, first.page, first.bbox)

                    if position in new_positions:
                        raise ValueError

        # 페이지와 그림 중 한쪽만 바뀌어도 같은 위치의 제외 근거를 다시 확인한다.
        old_requests = {request.asset_id: request for request in snapshot.document.asset_requests}
        touched = set()
        previous = {}
        excluded = {}

        for pages, index in ((snapshot.document.pages, previous), (document.pages, excluded)):
            for page in pages:
                for item in page.excluded:
                    if item.reason == "figure_internal":
                        fragment = item.fragment
                        index.setdefault((fragment.page, fragment.bbox), []).append(fragment)

        touched.update(place for place in previous.keys() | excluded.keys() if previous.get(place) != excluded.get(place))
        figures = {}

        for versions, requests in ((originals, old_requests), (objects["elements"], objects["asset_requests"])):
            for element in versions.values():
                if not isinstance(element.content, FigureContent):
                    continue

                if not element.content.assets and element.id in changes["elements"]:
                    raise ValueError

                for asset_id in element.content.assets:
                    request = requests[asset_id]
                    place = (request.page, request.bbox)

                    if element.id in changes["elements"]:
                        touched.add(place)

                    if versions is not originals:
                        figures.setdefault(place, []).append(element)

        for place in sorted(touched):
            records = excluded.get(place, [])
            owners = figures.get(place, [])

            if records and (
                len(records) != 1 or records[0].char_ids or records[0].raw_text or not owners
                or records != previous.get(place) and all(owner.uncertain for owner in owners)
            ):
                raise ValueError

            for owner in owners:
                internal = any((f.char_ids or f.raw_text) for f in owner.fragments if f.role != "caption")

                if not owner.uncertain and not records or records and internal:
                    raise ValueError

        # 표의 원문은 셀에도 들어 있다. 삭제되거나 교체되는 요소의 문자 소속을 보존한다.
        used_sources = set()
        removed = [element for element in snapshot.document.elements if element.id in deleted]
        origins = {}
        fragments = {}
        split_parts = {}
        transfers = []

        for original, elements in ((True, snapshot.document.elements), (False, document.elements)):
            for element in elements:
                if element.id not in changes["elements"]:
                    continue

                parts = list(element.fragments)

                if isinstance(element.content, TableContent):
                    parts.extend(f for cell in element.content.cells for f in cell.fragments)

                fragments[original, element.id] = parts

                if original:
                    for fragment in parts:
                        for char_id in fragment.char_ids:
                            origins.setdefault(char_id, set()).add(element.id)

        for key, change in sorted(changes["elements"].items()):
            if change.op == "delete":
                continue

            path = locations["elements", key]
            element = objects["elements"][key]
            old = originals.get(key)
            captions = tuple(f for f in element.fragments if f.role == "caption")

            if old is not None and {element.kind, old.kind} == {"figure", "table"}:
                if old.caption != element.caption or captions != tuple(f for f in old.fragments if f.role == "caption"):
                    raise ValueError

            participants = {origin for f in fragments[False, key] for c in f.char_ids for origin in origins.get(c, ())}

            if old is not None:
                if old.merge != element.merge or participants.intersection(deleted):
                    raise ValueError

                continue

            # 원문 순으로 삭제한 요소의 계보를 펴고, 병합과 분리의 근거를 구별한다.
            if element.merge is None:
                if len(participants) > 1 or participants - deleted:
                    raise ValueError

                for origin in participants:
                    split_parts.setdefault(origin, set()).add(key)

                continue

            source_ids = element.merge.source_ids
            sources = [source for source in removed if source.id in source_ids or source.merge is not None
                       and set(source.merge.source_ids) & set(source_ids)]
            expected = tuple(original for source in sources
                             for original in (source.merge.source_ids if source.merge else (source.id,)))

            if (
                len(sources) < 2 or source_ids != expected or len(set(source_ids)) != len(source_ids)
                or used_sources.intersection(source_ids) or "human_merge" not in element.merge.evidence
                or not participants.issubset({source.id for source in sources})
            ):
                raise ValueError

            transfers.append((sources, [element]))
            used_sources.update(source_ids)

        for origin, ids in split_parts.items():
            if len(ids) > 1:
                transfers.append(([originals[origin]], [e for e in document.elements if e.id in ids]))

        # 잘못된 제목을 본문으로 돌릴 때는 삭제된 섹션과 해제된 제외 양쪽의 원문이 일치해야 한다.
        released = {section.anchor for section in snapshot.document.sections if section.id not in objects["sections"]}
        still_excluded = {c for page in document.pages if page.number in changes["pages"]
                          for item in page.excluded for c in item.fragment.char_ids}
        restored = {item.fragment for page in snapshot.document.pages if page.number in changes["pages"]
                    for item in page.excluded if item.reason == "section_heading" and item.fragment in released
                    and item.fragment.char_ids and still_excluded.isdisjoint(item.fragment.char_ids)}

        # 조각을 나누어도 글자·방향·원문 순서는 유지한다. 통째로 옮긴 조각은 위치도 유지한다.
        for sources, targets in transfers:
            before_parts = [f for item in sources for f in fragments[True, item.id]]
            after_parts = [f for item in targets for f in fragments[False, item.id]]
            recovered = list(dict.fromkeys(f for f in after_parts if f in restored))

            # 한 줄 안에서 글꼴별 위쪽 좌표가 다르면 왼쪽부터 읽은 조각 순서도 원문 순서다.
            row = [*before_parts, *recovered]

            if (
                len(sources) > 1 and all(item.kind == "paragraph" for item in (*sources, *targets))
                and all(f.page == row[0].page and f.rotation == 0 and f.role == "content" for f in row)
                and max(f.bbox[1] for f in row) < min(f.bbox[3] for f in row)
                and after_parts == sorted(row, key=lambda f: f.bbox[0])
            ):
                restored.difference_update(recovered)
                continue

            bounds = {f.char_ids: f.bbox for f in before_parts if f.char_ids}

            if any(f.char_ids in bounds and f.bbox != bounds[f.char_ids] for f in after_parts):
                raise ValueError

            for field in ("char_ids", "raw_text"):
                expected = [(f.page, f.rotation, c) for f in before_parts for c in getattr(f, field)]
                actual = [(f.page, f.rotation, c) for f in after_parts for c in getattr(f, field)]

                if expected != actual:
                    raise ValueError

        # 이전 평가에서만 만들어진 지적도 수정 뒤의 근거 해시와 함께 처리할 수 있어야 한다.
        path = "issues"
        prior = {issue.id: issue for issue in candidate.issues}
        history = {issue.id: issue for issue in document.issues}

        if bindings.keys() - prior.keys():
            for issue in validate_document(snapshot.document):
                prior[issue.id] = issue
                history[issue.id] = issue

        issues = prior.copy()

        for issue in active_issues:
            if issue.id in issues and issues[issue.id] != issue:
                raise ValueError

            history[issue.id] = issue
            issues[issue.id] = issue

        document = replace(document, issues=tuple(history[key] for key in sorted(history)))
        candidate = replace(candidate, document=document, issues=tuple(issues[key] for key in sorted(issues)))
        after = evaluate(candidate)
        decisions = list(candidate.human_decisions)
        active = {issue.id for issue in active_issues}
        reason = "RESOLUTION"

        for issue_id, resolution in sorted(resolutions.items()):
            path = f"resolutions[{issue_id}]"
            issue = prior.get(issue_id)

            if issue is None or not resolution.reason.strip() or not resolution.evidence:
                raise ValueError

            resolution.reason.encode("utf-8")

            for fragment in resolution.evidence:
                page = objects["pages"][fragment.page]
                box = fragment.bbox

                if (
                    type(fragment.page) is not int or type(box) is not tuple or len(box) != 4
                    or any(type(number) not in (int, float) or not math.isfinite(number) for number in box)
                    or not (0 <= box[0] < box[2] <= page.width and 0 <= box[1] < box[3] <= page.height)
                    or type(fragment.char_ids) is not tuple
                    or any(type(c) is not str or not c for c in fragment.char_ids)
                    or len(set(fragment.char_ids)) != len(fragment.char_ids)
                    or type(fragment.raw_text) is not str
                    or fragment.role not in ("content", "caption", "repeated_header", "evidence")
                    or fragment.rotation is not None and (
                        not fragment.char_ids or type(fragment.rotation) is not int
                        or fragment.rotation not in (0, 90, 180, 270)
                    )
                ):
                    raise ValueError

            if resolution.action == "reopen":
                if (
                    issue_id not in automatic or not recheck_text(corrections.actor)
                    or not recheck_text(resolution.reason)
                ):
                    raise ValueError

                source = {encoder.encode(f) for f in issue.evidence["fragments"]}

                if any(encoder.encode(asdict(replace(f, role="evidence"))) not in source for f in resolution.evidence):
                    raise ValueError
            elif resolution.action == "rejected":
                if issue_id in active or issue.code == "ASSET_FAILED":
                    raise ValueError
            elif issue.code == "ASSET_FAILED":
                if not any(target.get("id") in regenerate for target in issue.targets):
                    raise ValueError
            elif bindings[issue_id] == after.issue_bindings[issue_id]:
                raise ValueError

            decision = HumanDecision(issue_id, resolution.action, corrections.actor, resolution.reason,
                                     after.issue_bindings[issue_id], copy.deepcopy(resolution.evidence))

            if decision not in decisions:
                decisions.append(decision)

        if after.document_hash != original_hash or len(decisions) != len(candidate.human_decisions):
            candidate = replace(candidate, approval=None, human_decisions=tuple(decisions))

        del after
        evaluate(candidate)

        return candidate
    except (StructureError, ReviewError) as exc:
        raise CorrectionError("INVALID_CORRECTION", {
            "path": exc.details.get("path", path), "reason": "REFERENCE",
        }) from exc
    except (AttributeError, IndexError, KeyError, TypeError, ValueError, OverflowError, RecursionError) as exc:
        raise CorrectionError("INVALID_CORRECTION", {"path": path, "reason": reason}) from exc
