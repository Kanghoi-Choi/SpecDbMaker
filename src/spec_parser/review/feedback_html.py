"""검수 대조 결과를 외부 자료에 의존하지 않는 HTML 문서로 구성한다."""

from __future__ import annotations

import base64
import hashlib
import json
from dataclasses import fields
from importlib.resources import files

from spec_parser.review.feedback import FeedbackFile
from spec_parser.review.feedback_report import FeedbackReport


def _json_fields(value: object) -> dict[str, object]:
    return {field.name: getattr(value, field.name) for field in fields(value)}


def _file_info(source: FeedbackFile) -> dict[str, object]:
    return {
        "number": source.number, "name": source.path.name, "sha256": source.sha256,
        "scope": source.scope, "bundle": source.bundle, "screen_sha256s": source.screen_sha256s,
        "entry_count": source.entry_count, "problem": source.problem,
    }


def _payload(report: FeedbackReport, notes: tuple[str, ...]) -> str:
    data = {
        "counts": report.counts,
        "files": [_file_info(source) for source in report.files],
        "targets": report.targets,
        "relations": [(*key, members) for key, members in sorted(report.relations.items())],
        "notes": notes,
    }
    text = json.dumps(data, ensure_ascii=False, allow_nan=False, separators=(",", ":"), default=_json_fields)

    # 닫는 태그와 HTML 구문이 되지 않게 JSON 값 안에서만 이스케이프한다.
    for char in "<>&\u2028\u2029":
        text = text.replace(char, f"\\u{ord(char):04x}")

    return text


def _integrity(template: str, tag: str) -> str:
    opening = f"<{tag}>"

    if template.count(opening) != 1:
        raise ValueError(f"보고서의 {tag} 블록 수가 올바르지 않습니다.")

    body, end, _ = template.partition(opening)[2].partition(f"</{tag}>")

    if not end or not body:
        raise ValueError(f"보고서의 {tag} 블록이 비었거나 닫히지 않았습니다.")

    digest = hashlib.sha256(body.encode("utf-8")).digest()

    return base64.b64encode(digest).decode("ascii")


def render_feedback(report: FeedbackReport, notes: tuple[str, ...] = ()) -> str:
    """파일을 쓰지 않고 집계 결과와 안내를 오프라인 HTML로 반환한다."""
    template = files("spec_parser.review").joinpath("feedback_view.html").read_text(encoding="utf-8")

    for marker in ("@@STYLE@@", "@@SCRIPT@@", "@@DATA@@"):
        if template.count(marker) != 1:
            raise ValueError(f"보고서 표시 틀의 {marker} 개수가 올바르지 않습니다.")

    template = template.replace("@@STYLE@@", _integrity(template, "style"))
    template = template.replace("@@SCRIPT@@", _integrity(template, "script"))

    return template.replace("@@DATA@@", _payload(report, notes))
