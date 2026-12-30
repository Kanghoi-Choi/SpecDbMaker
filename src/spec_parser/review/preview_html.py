"""저장 전 변경과 근거를 비교하는 오프라인 보고서."""

from __future__ import annotations

import base64
import hashlib
import json
from dataclasses import asdict, dataclass
from html import escape

from spec_parser.review.draft import FeedbackPreview
from spec_parser.review.preview import CorrectionPreview
from spec_parser.types import Cell, Change, Fragment, TableContent

_STATES = {
    "needs_correction": "지적 처리 필요", "needs_review": "검수 필요",
    "ready_for_approval": "사람의 승인 대기", "approved": "승인 유효",
}
_FIELDS = {"pages": "쪽", "sections": "섹션", "elements": "요소", "asset_requests": "그림 영역"}
_STYLE = """
* { box-sizing: border-box }
body { margin: 0; color: #192f43; background: #f1f5f8; font: 16px/1.65 "Segoe UI", "Malgun Gothic", sans-serif }
main { width: min(1120px, 95%); margin: 30px auto; overflow-wrap: anywhere }
header, details { margin: 0 0 18px; border-radius: 14px; overflow: hidden }
header { padding: 30px; color: white; background: #102e45 }
h1 { margin: 14px 0 4px; line-height: 1.25; font-size: clamp(1.6rem, 4vw, 2.2rem); letter-spacing: -.04em }
header p { margin: 0; color: #d6e8f3; white-space: pre-wrap }
.tag { display: inline-block; padding: 2px 12px; border: 1px solid #669fa5; border-radius: 18px;
       line-height: 1.8; color: #9beedb; font-size: .88rem; font-weight: 700 }
.notice { color: #ffe1a4; margin-top: 9px }
.metrics { margin-top: 22px; display: grid; grid-template-columns: repeat(4,minmax(0,1fr)); gap: 10px }
.metrics div { color: #dbedf5; font-size: .9rem; padding: 12px 16px; border-radius: 8px; background: #20445e }
.metrics span { display: block }
strong { font-weight: 700; font-size: 1.7rem; line-height: 1.4; color: white; margin-right: 4px }
details { background: white; border: 1px solid #d6e0e8 }
summary { color: #123b53; cursor: pointer; font-weight: bold; font-size: 1.1rem; padding: 16px 22px }
summary:hover { background: #f1f9f8 }
summary:focus-visible { outline: 3px solid #138179; outline-offset: -4px }
summary::marker { color: #117064 }
details p { padding: 0 22px 15px; color: #465f72; font-size: .94rem; margin: 0; white-space: pre-wrap }
table { width: 100%; table-layout: fixed; border-collapse: collapse; text-align: left }
th, td { border-top: 1px solid #e1e9ef; padding: 12px 22px; vertical-align: top }
th { color: #3b586e; background: #f5f8fb; font-size: .88rem }
td { font-size: .95rem }
td div { white-space: pre-wrap; unicode-bidi: plaintext }
td:first-child { font-weight: 600 }
td:nth-child(3) { background: #f1faf7; color: #124e4a }
.label { display: none }
footer { color: #4b6073; font-size: .9rem; text-align: center; padding: 12px }
@media (max-width: 720px) {
    main { margin: 12px auto }
    header { padding: 20px 16px }
    .metrics { grid-template-columns: repeat(2,minmax(0,1fr)); gap: 7px }
    .metrics div { padding: 10px 12px }
    summary { padding: 13px }
    details p { padding: 0 13px 12px }
    table, tbody, tr, td { display: block }
    thead { position: absolute; clip-path: inset(100%); width: 1px; height: 1px; overflow: hidden }
    tr { border-top: 2px solid #dbe6ed }
    td { border: 0; padding: 9px 13px }
    .label { display: block; font-size: .82rem; color: #4b6577; font-weight: 600 }
}
@media print {
    body, header, .metrics div { background: white; color: black }
    .metrics span, strong, header p, .notice, .tag { color: black }
    details { overflow: visible }
    tr { break-inside: avoid }
}
"""


@dataclass(frozen=True, slots=True)
class PreviewSection:
    title: str
    headers: tuple[str, ...]
    rows: tuple[tuple[str, ...], ...]
    hint: str
    folded: bool


def _json(value: object) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, allow_nan=False)


def _fields(pairs: tuple[tuple[Change, Change], ...]) -> PreviewSection:
    rows = []
    missing = object()

    for old, new in pairs:
        path = f"{new.collection}[{_json(new.key)}]"
        left = asdict(old.value) if old.value is not None else missing
        right = asdict(new.value) if new.value is not None else missing
        pending = [(path, left, right)]

        while pending:
            name, before, after = pending.pop()

            if isinstance(before, dict) and isinstance(after, dict):
                for key in sorted(before.keys() | after.keys(), reverse=True):
                    pending.append((f"{name}[{_json(key)}]", before.get(key, missing), after.get(key, missing)))
            elif isinstance(before, (list, tuple)) and isinstance(after, (list, tuple)):
                for i in reversed(range(max(len(before), len(after)))):
                    pending.append((f"{name}[{i}]", before[i] if i < len(before) else missing,
                                    after[i] if i < len(after) else missing))
            else:
                current = "값 없음" if before is missing else _json(before)
                forecast = "값 없음" if after is missing else _json(after)

                if current != forecast:
                    rows.append((name, current, forecast))

    return PreviewSection("필드별 변경 내역", ("저장 경로", "현재", "수정안"), tuple(rows),
                          "배열 위치와 저장한 셀의 행·열 번호는 0부터 셉니다. 따옴표는 문자열을 뜻합니다.", True)


def _cell_text(cell: Cell | None) -> str:
    if cell is None:
        return "시작 칸 없음"

    state = {"empty": "빈칸", "unread": "미판독", "present": "내용 있음"}[cell.value_state]
    size = f"{cell.rowspan}행 × {cell.colspan}열"
    nested = "\n내부 표 " + ", ".join(cell.nested_table_ids) if cell.nested_table_ids else ""

    return f"{state} · {size}\n값 {_json(cell.text)}{nested}"


def _cell_rows(pairs: tuple[tuple[Change, Change], ...]) -> PreviewSection:
    rows = []

    for old, new in pairs:
        if new.collection != "elements":
            continue

        before = old.value.content if old.value else None
        after = new.value.content if new.value else None
        left = {(c.row, c.column): c for c in before.cells} if isinstance(before, TableContent) else {}
        right = {(c.row, c.column): c for c in after.cells} if isinstance(after, TableContent) else {}

        for position in sorted(left.keys() | right.keys()):
            a, b = left.get(position), right.get(position)

            if a != b or a and b and _json(asdict(a)) != _json(asdict(b)):
                row, column = position
                label = f"{row + 1}행 {column + 1}열\n{new.key}"
                rows.append((label, _cell_text(a), _cell_text(b)))

    return PreviewSection("바뀌는 칸", ("표 안의 위치", "현재", "수정안"), tuple(rows),
                          "행·열은 1부터 셉니다. 표시 값이 같으면 필드별 변경 내역에서 원문 위치와 연결을 확인하세요.", False)


def _fragment(fragment: Fragment) -> str:
    rotation = "방향 미지정" if fragment.rotation is None else f"{fragment.rotation}°"
    ids = ", ".join(fragment.char_ids) or "문자 ID 없음"

    return f"{fragment.page}쪽 · {_json(fragment.bbox)} · {rotation}\n{ids}\n전사 {_json(fragment.raw_text)}"


def _origins(source: FeedbackPreview) -> PreviewSection:
    rows = []

    for item in source.origins:
        opinion = item.choice.opinion
        label = f"{item.choice_label} ({opinion.choice})" if opinion.choice else item.choice_label
        text = f"선택 {label}\n답변 {opinion.text or '없음'}\n메모 {opinion.memo or '없음'}"
        refs = "\n".join(f"{name} · {row}행\n{digest}" for name, digest, row in item.sources)
        rows.append((f"{item.question}\n{item.choice.issue_id}", text, f"다른 의견 {item.alternatives}개\n{refs}"))

    return PreviewSection("선택한 검수 의견", ("질문과 지적", "의견 원문", "출처와 지문"), tuple(rows),
                          f"{source.slug} · 같은 의견의 출처를 모두 남겼습니다. 메모와 처리 이유는 별개입니다.", False)


def _status(result: CorrectionPreview) -> PreviewSection:
    a, b = result.before, result.after
    approval = "기존 승인 해제 예정" if result.approval_cleared else "승인 기록 변경 없음"
    publication = "새 버전 필요" if result.would_publish else "새 버전 불필요"
    hint = f"{publication} · {approval}. 실제로 저장하거나 승인하지 않았습니다."

    if result.render_requests:
        hint += " 예상 상태는 모든 PDF·PNG 재생성에 성공한 경우입니다."

    rows = (
        ("검수 상태", _STATES[a.state], _STATES[b.state]),
        ("열린 지적과 검수 실패", f"{len(a.open_issue_ids):,}건", f"{len(b.open_issue_ids):,}건"),
        ("전체 검수 단위", f"{a.unit_count:,}개", f"{b.unit_count:,}개"),
        ("검수가 필요한 단위", f"{len(a.missing_unit_ids):,}개", f"{len(b.missing_unit_ids):,}개"),
    )

    if a.automatic_issue_ids or b.automatic_issue_ids:
        rows += (("자동 해소", f"{len(a.automatic_issue_ids):,}건", f"{len(b.automatic_issue_ids):,}건"),)

    return PreviewSection("상태 변화", ("항목", "현재", "반영 성공 시 예상"), rows, hint, False)


def _issues(result: CorrectionPreview) -> PreviewSection:
    groups = (
        ("해결 예정", result.resolved), ("다시 열림", result.reopened), ("새 지적", result.added),
        ("자료 생성 성공 대기", result.pending_assets), ("이전 검수 실패 표시 만료", result.expired_failures),
        ("계속 열림", result.remaining),
    )
    rows = tuple((label, f"{len(ids):,}건", "\n".join(ids) or "—") for label, ids in groups)

    return PreviewSection("지적별 예상 결과", ("구분", "건수", "지적 ID"), rows,
                          "자료 생성 성공 대기와 이전 검수 실패 표시 만료는 해결 예정 수에 넣지 않았습니다.", True)


def _impact(result: CorrectionPreview) -> PreviewSection:
    rows = []

    for unit in result.units:
        current = "검수 필요" if unit.before_missing else "기존 성공 유효"
        forecast = "검수 필요" if unit.after_missing else "기존 성공 유효"

        if not unit.before_missing and unit.before_hash and unit.after_missing:
            forecast = "재검수 필요"

        left = f"{current} · {', '.join(map(str, unit.before_pages))}쪽\n{unit.before_hash}"
        right = f"{forecast} · {', '.join(map(str, unit.after_pages))}쪽\n{unit.after_hash}"
        rows.append((unit.id, left if unit.before_hash else "단위 없음", right if unit.after_hash else "단위 없음"))

    return PreviewSection("검수에 영향받는 단위", ("단위", "현재", "수정안"), tuple(rows),
                          "연결된 다른 쪽도 영향을 받을 수 있습니다. 유효한 성공 기록을 기준으로 계산했습니다.", False)


def _identity(result: CorrectionPreview) -> PreviewSection:
    rows = (
        ("규격과 판본", f"{result.spec.name} · {result.spec.version} ({result.spec.kind})"),
        ("수정자", result.corrections.actor), ("현재 세대", str(result.generation)), ("기준 버전", result.snapshot_id),
        ("원본 PDF", result.source), ("수정안 바이트", result.sha256),
        ("현재 문서", result.before.document_hash), ("예상 문서", result.after.document_hash),
        ("현재 검수 근거", result.before.evidence_hash), ("예상 검수 근거", result.after.evidence_hash),
    )

    return PreviewSection("기준 버전과 지문", ("구분", "값"), rows,
                          "같은 파일명이라도 지문이나 현재 버전이 달라지면 다시 미리 보세요.", True)


def _requests(result: CorrectionPreview) -> tuple[PreviewSection, ...]:
    objects = []

    for old, new in result.changes:
        operation = "추가" if old.value is None else "삭제" if new.value is None else "전체 교체"
        objects.append((_FIELDS[new.collection], str(new.key), operation))

    decisions = []
    pending = set(result.pending_assets)

    for item in result.corrections.resolutions:
        action = {"reopen": "자동 해소 재검토", "rejected": "오판으로 기각", "fixed": "수정"}[item.action]

        if item.issue_id in pending:
            action = "자료 생성 성공 대기"

        evidence = "\n\n".join(_fragment(part) for part in item.evidence)
        decisions.append((f"{action}\n{item.issue_id}", item.reason, evidence))

    assets = tuple((req.asset_id, f"{req.page}쪽 · {_json(req.bbox)}", " · ".join(req.formats).upper())
                   for req in result.render_requests)

    return (
        PreviewSection("변경 대상", ("종류", "대상", "요청"), tuple(objects),
                       "같은 값을 다시 지정한 요청도 포함합니다. 이전과 같은 표라도 지적 이력이 달라질 수 있습니다.", False),
        PreviewSection("사람이 정한 처리", ("처리와 지적", "이유", "선택한 원문 근거"), tuple(decisions),
                       f"수정자 {result.corrections.actor} · 실제 처리 기록은 만들지 않았습니다.", False),
        PreviewSection("다시 만들 자료", ("영역 ID", "위치", "예정 형식"), assets,
                       "생성 예정인 자료입니다. 이 미리보기는 그림이나 PDF를 만들지 않습니다.", False),
    )


def preview_sections(source: CorrectionPreview | FeedbackPreview) -> tuple[PreviewSection, ...]:
    """작성 화면과 오프라인 보고서에서 같은 수치와 원문을 표시한다."""
    result = source.preview if isinstance(source, FeedbackPreview) else source
    objects, decisions, assets = _requests(result)
    sections = [_status(result), _cell_rows(result.changes), objects, decisions]

    if isinstance(source, FeedbackPreview):
        sections.append(_origins(source))

    sections.extend((_issues(result), _impact(result), assets, _fields(result.changes)))
    rows = tuple((key, left or "없음", right or "없음") for key, (left, right) in result.bindings.items())
    sections.append(PreviewSection("근거 지문 변화", ("지적 ID", "현재", "수정안"), rows,
                                   "관련 단위가 달라져도 지문이 바뀔 수 있습니다.", True))
    sections.append(_identity(result))

    return tuple(section for section in sections if section.rows)


def _section_html(section: PreviewSection) -> str:
    heading = "".join(f'<th scope="col">{escape(name)}</th>' for name in section.headers)
    rows = []

    for row in section.rows:
        cells = "".join(
            f'<td><span class="label" aria-hidden="true">{escape(name)}</span><div>{escape(value)}</div></td>'
            for name, value in zip(section.headers, row, strict=True)
        )
        rows.append(f"<tr>{cells}</tr>")

    opened = "" if section.folded else " open"

    return (
        f'<details{opened}><summary>{escape(section.title)}</summary><p>{escape(section.hint)}</p>'
        f'<table aria-label="{escape(section.title)}"><thead><tr>{heading}</tr></thead>'
        f'<tbody>{"".join(rows)}</tbody></table></details>'
    )


def render_preview(source: CorrectionPreview | FeedbackPreview, *, note: str = "") -> str:
    """원래 저장본과 결과를 바꾸지 않는 정적 HTML 한 편을 반환한다."""
    result = source.preview if isinstance(source, FeedbackPreview) else source
    sections = "".join(_section_html(section) for section in preview_sections(source))
    digest = base64.b64encode(hashlib.sha256(_STYLE.encode("utf-8")).digest()).decode("ascii")
    policy = f"default-src 'none'; style-src 'sha256-{digest}'; base-uri 'none'; form-action 'none'"
    metrics = (
        ("지적 처리 요청", len(result.corrections.resolutions), "건"), ("해결 예정", len(result.resolved), "건"),
        ("다시 열림", len(result.reopened), "건"), ("검수 영향", len(result.units), "단위"),
    )
    summary = "".join(f"<div><span>{name}</span><strong>{count:,}</strong>{unit}</div>" for name, count, unit in metrics)
    notice = f'<p class="notice">{escape(note)}</p>' if note else ""

    return (
        '<!doctype html><html lang="ko"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        f'<meta http-equiv="Content-Security-Policy" content="{policy}">'
        f'<title>수정 전후 미리보기</title><style>{_STYLE}</style></head><body><main>'
        '<header><div class="tag">읽기 전용 · 저장되지 않음</div><h1>수정 전후 미리보기</h1>'
        f'<p>{escape(result.spec.name)} · {escape(result.spec.version)} · {result.generation}세대 기준</p>'
        f'{notice}<div class="metrics">{summary}</div></header>{sections}'
        '<footer>조회 시점의 예상 결과입니다. 원문과 수정안, 검수 기록을 바꾸지 않았습니다.</footer>'
        '</main></body></html>'
    )
