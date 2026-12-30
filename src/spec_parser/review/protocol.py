"""검수 지적과 항목별 응답을 원래 요청 단위와 대조한다."""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import asdict
from unicodedata import category

from spec_parser.review.targets import CheckTarget
from spec_parser.types import Issue, JsonValue, ReviewError, ReviewRecord, Unit


def check_request(
    unit: Unit,
    policy_hash: str,
    targets: tuple[CheckTarget, ...],
    bindings: dict[str, str],
) -> dict[str, JsonValue]:
    rows = []
    evidence = []

    for index, target in enumerate(targets, 1):
        evidence.append([asdict(target), [bindings[key] for key in target.issue_ids]])
        rows.append({
            "index": index, "code": target.code, "element_ids": list(target.element_ids),
            "locations": [{"page": page, "bbox": list(box)} for page, box in target.locations],
        })

    scope = [3, policy_hash, unit.id, unit.content_hash, evidence]
    encoded = json.dumps(scope, ensure_ascii=False, allow_nan=False, sort_keys=True, separators=(",", ":"))

    return {"check_set": hashlib.sha256(encoded.encode("utf-8")).hexdigest(), "checks": rows}


def validate_checks(
    content: dict[str, JsonValue],
    request: dict[str, JsonValue],
    secret: str | None,
) -> None:
    checks = content["checks"]

    if (
        content["check_set"] != request["check_set"] or type(checks) is not list
        or len(checks) != len(request["checks"])
    ):
        raise ValueError

    for item, answer in zip(request["checks"], checks):
        pages = sorted({location["page"] for location in item["locations"]})

        if (
            type(answer) is not dict or answer.keys() != {"index", "verdict", "pages", "observed", "reason"}
            or type(answer["index"]) is not int or answer["index"] != item["index"]
            or answer["verdict"] not in ("match", "error", "uncertain")
            or answer["pages"] != pages or any(type(number) is not int for number in answer["pages"])
            or type(answer["observed"]) is not list or answer["verdict"] == "match" and not answer["observed"]
        ):
            raise ValueError

        for value in (answer["reason"], *answer["observed"]):
            if (
                type(value) is not str or not any(c.isprintable() and not c.isspace() for c in value)
                or any(c not in "\t\n\r" and category(c) in ("Cf", "Cc") for c in value)
                or secret is not None and secret in value
            ):
                raise ValueError

        if not any(c.isalnum() for c in answer["reason"]):
            raise ValueError


def _location(
    value: JsonValue,
    target: bool,
    identifiers: set[str],
    pages: dict[int, dict[str, JsonValue]],
    secret: str | None,
) -> None:
    if type(value) is not dict:
        raise ValueError

    if target:
        if value.keys() == {"id"}:
            if value["id"] not in identifiers:
                raise ValueError

            return

        if value.keys() != {"page", "bbox"}:
            raise ValueError
    elif (
        value.keys() != {"page", "bbox", "explanation"}
        or type(value["explanation"]) is not str or not value["explanation"].strip()
        or secret is not None and secret in value["explanation"]
    ):
        raise ValueError

    number, box = value["page"], value["bbox"]

    if type(number) is not int or number not in pages:
        raise ValueError

    if target and box is None:
        return

    page = pages[number]

    if (
        type(box) is not list or len(box) != 4
        or any(type(v) not in (int, float) for v in box)
        or not (0 <= box[0] < box[2] <= page["width"] and 0 <= box[1] < box[3] <= page["height"])
    ):
        raise ValueError


def _finding(
    unit: Unit,
    policy_hash: str,
    value: JsonValue,
    identifiers: set[str],
    pages: dict[int, dict[str, JsonValue]],
    secret: str | None,
) -> Issue:
    if (
        type(value) is not dict or value.keys() != {"code", "message", "suggestion", "targets", "evidence"}
        or any(type(value[name]) is not str or secret is not None and secret in value[name]
               for name in ("code", "message", "suggestion"))
        or not value["code"].strip() or not value["message"].strip()
        or any(type(value[name]) is not list or not value[name] for name in ("targets", "evidence"))
    ):
        raise ValueError

    encoder = json.JSONEncoder(ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)
    targets = {}

    for item in value["targets"]:
        _location(item, True, identifiers, pages, secret)
        targets[encoder.encode(item).encode("utf-8")] = item

    for item in value["evidence"]:
        _location(item, False, identifiers, pages, secret)

    evidence = {
        "unit_id": unit.id, "content_hash": unit.content_hash, "policy_hash": policy_hash,
        "category": value["code"], "suggestion": value["suggestion"], "fragments": value["evidence"],
    }
    ordered = tuple(targets[key] for key in sorted(targets))
    seed = {"code": "AI_FINDING", "targets": ordered, "evidence": evidence}
    identifier = hashlib.sha256(encoder.encode(seed).encode("utf-8")).hexdigest()

    return Issue(identifier, "AI_FINDING", ordered, value["message"], evidence)


def decode_findings(
    unit: Unit,
    policy_hash: str,
    items: list[JsonValue],
    secret: str | None,
) -> tuple[Issue, ...]:
    if type(items) is not list:
        raise ValueError

    identifiers = {v["id"] for group in ("elements", "sections") for v in unit.payload[group]}
    pages = {page["number"]: page for page in unit.payload["pages"]}
    result = {}

    for item in items:
        issue = _finding(unit, policy_hash, item, identifiers, pages, secret)

        if result.get(issue.id, issue) != issue:
            raise ValueError

        result[issue.id] = issue

    return tuple(result.values())


def current_response(
    record: ReviewRecord,
    unit: Unit,
    request: dict[str, JsonValue],
) -> bool:
    try:
        content = record.response

        if (
            type(content) is not dict
            or content.keys() != {"unit_id", "content_hash", "complete", "findings", "check_set", "checks"}
            or content["unit_id"] != unit.id or content["content_hash"] != unit.content_hash
            or content["complete"] is not True or not re.fullmatch("[0-9a-f]{64}", content["check_set"])
            or decode_findings(unit, record.policy_hash, content["findings"], None) != record.findings
        ):
            raise ValueError

        if content["check_set"] != request["check_set"]:
            return False

        validate_checks(content, request, None)

        return True
    except (AttributeError, IndexError, KeyError, TypeError, ValueError, OverflowError, RecursionError) as exc:
        raise ReviewError("INTEGRITY", {"path": "review_records"}) from exc
