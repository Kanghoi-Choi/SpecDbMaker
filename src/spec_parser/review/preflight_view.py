"""검수 전송량 미리보기의 화면 표와 정적 보고서"""

from __future__ import annotations

import base64
import hashlib
from collections import Counter
from html import escape

from spec_parser.review.handoff_view import _pages
from spec_parser.review.preflight import PlannedUnit, ReviewPlan
from spec_parser.review.preview_html import PreviewSection, _section_html, _STATES, _STYLE


_STATUS = {
    "REQUEST_SIZE": ("크기 초과", "한도보다 큰 요청입니다. 실행하면 전송 없이 실패가 기록됩니다."),
    "RENDER": ("이미지 생성 실패", "실행 환경과 원문 쪽을 확인하세요. 일부 이미지만 보내지 않습니다."),
    "ready": ("전송 준비", "현재 한도 안에서 구성한 요청입니다. 인증과 서비스의 처리 결과는 확인하지 않았습니다."),
    "unmeasured": ("크기 미측정", "미리보기의 측정 상한에 도달했습니다. 전송이 가능할지는 아직 알 수 없습니다."),
    "limit": ("호출 한도 이후", "이번 검수에서 호출할 수 있는 횟수에 도달한 뒤에 남은 미검수 단위입니다."),
    "reused": ("성공 재사용", "현재 정책과 원문·내용에 유효한 성공 기록이 있어 요청을 만들지 않습니다."),
    "outside": ("선택 범위 밖", "이번 검수에서 요청하지 않습니다. 이미 받은 성공과 남은 검수는 판본 전체에서 판단합니다."),
}
_KINDS = {"page": "쪽", "merge": "병합", "boundary": "두 쪽 경계"}
_CODES = {
    "TABLE_HEADER_CONFIRM": "표 머리글", "TYPE_CONFIRM": "수식·각주", "COLUMN_LAYOUT": "단 순서",
    "PARAGRAPH_CONTINUATION": "문단 경계", "TABLE_CONTINUATION": "표 경계", "CONTINUATION_CONFIRM": "요소 경계",
}


def _summary(plan: ReviewPlan) -> PreviewSection:
    counts = Counter(row.status for row in plan.units)
    images = sum(len(row.pages) for row in plan.units if row.status == "ready")
    cap = "별도 제한 없음" if plan.max_units is None else f"{plan.max_units:,}단위"
    pages = _pages(plan.ready_pages) if plan.ready_pages else "없음"
    prepared = [row for row in plan.units if row.status == "ready"]
    ready = {row.unit_id for row in prepared}
    anchors = {page for row in prepared for page in row.section_anchor_pages or ()}
    extra = tuple(sorted(anchors.difference(plan.ready_pages)))
    unknown = sum(row.section_anchor_pages is None for row in prepared)
    covered = sum(bool(ids) and ready.issuperset(ids) for _, ids in plan.pending_by_issue)
    rows = (
        ("이번 전송 준비", f"{plan.ready_calls:,}건 · 본문 {plan.ready_bytes:,}바이트"),
        ("포함할 원문", f"{len(plan.ready_pages):,}쪽 · 중복 포함 이미지 {images:,}장\n{pages}"),
        ("실행 설정", f"최대 {plan.max_calls:,}회 · 요청당 {plan.max_request_bytes:,}바이트 · 응답당 {plan.max_output_tokens:,}토큰"),
        ("로컬 측정 한도", cap),
        ("미측정 포함 상한", f"{plan.call_upper_bound:,}회 · 본문 {plan.byte_upper_bound:,}바이트 · 출력 {plan.output_token_upper_bound:,}토큰"),
        ("상태별 단위", "\n".join(f"{label} {counts[key]:,}개" for key, (label, _) in _STATUS.items()
                                if key != "outside" or counts[key])),
    )

    if extra:
        rows += (("준비한 이미지 밖의 절 제목", f"{_pages(extra)}의 절 제목과 위치 정보도 포함합니다."),)

    if unknown:
        rows += (("절 제목 위치 미확인", f"전송 준비 {unknown:,}건의 절 제목 위치를 다시 확인하세요."),)

    if counts["outside"]:
        rows += (("대기 중 필요한 요청이 모두 준비된 지적",
                  f"전체 {len(plan.waiting_issue_ids):,}건 중 {covered:,}건 · 원문 판독과 해소 전"),)

    return PreviewSection(
        "요청 수와 전송량", ("항목", "선택한 설정"), rows,
        "측정한 요청의 JSON 본문을 셉니다. 같은 쪽도 요청마다 이미지가 포함됩니다. "
        "원문 쪽은 이미지 기준입니다. 관련 절의 제목과 위치는 다른 쪽에서 올 수 있습니다. "
        "인증과 모델 지원, 입력 토큰과 실제 요금은 제공자에게 따로 확인해야 합니다.", False,
    )


def _policies(plan: ReviewPlan) -> PreviewSection:
    before, selected = plan.before, plan.selected
    kinds = Counter(row.kind for row in plan.units)
    details = " · ".join(f"{title} {kinds[key]:,}개" for key, title in _KINDS.items())
    change = "새 정책" if plan.policy_changed else "기존과 같은 정책"
    rows = (
        ("검수 상태", _STATES[before.state], _STATES[selected.state]),
        ("전체 단위", f"{before.unit_count:,}", f"{selected.unit_count:,}"),
        ("미검수 단위", f"{len(before.missing_unit_ids):,}", f"{len(selected.missing_unit_ids):,}"),
        ("열린 지적", f"{len(before.open_issue_ids):,}", f"{len(selected.open_issue_ids):,}"),
        ("자동 해소 지적", f"{len(before.automatic_issue_ids):,}", f"{len(selected.automatic_issue_ids):,}"),
    )

    return PreviewSection(
        "기존 상태와 정책 선택", ("비교 항목", "현재 저장본", "설정만 적용한 경우"), rows,
        f"지침 {plan.version} · {change}\n{details}\n선택한 설정에서 판독 대기 {len(plan.waiting_issue_ids):,}건입니다. "
        "새 검수 성공이나 자동 해소를 가정하지 않았습니다. 정책이 바뀌면 이전 승인도 다시 확인해야 합니다.", False,
    )


def _row(unit: PlannedUnit) -> tuple[str, ...]:
    checks = [f"{_CODES.get(code, code)} {amount:,}개" for code, amount in unit.checks]
    fields = f"요소 {unit.element_count:,}개 · 연결 지적 {unit.issue_count:,}건"

    if checks:
        fields += "\n" + " · ".join(checks)

    source = f"{_KINDS[unit.kind]} · {unit.unit_id}\n{_pages(unit.pages)}"

    if unit.section_anchor_pages is None:
        source += "\n절 제목 위치 미확인"
    else:
        extra = tuple(page for page in unit.section_anchor_pages if page not in unit.pages)

        if extra:
            source += f"\n이 단위의 이미지 밖에 있는 절 제목 · {_pages(extra)}"

    body = "측정하지 않음"

    if unit.request_bytes is not None:
        body = f"{unit.request_bytes:,}바이트\n요청 SHA-256\n{unit.request_sha256}"

    return (
        source, fields, body,
        "단위 자료 SHA-256\n" + unit.content_hash,
    )


def preflight_sections(plan: ReviewPlan) -> tuple[PreviewSection, ...]:
    """세대와 지침을 고정한 한 번의 로컬 측정 결과를 화면과 보고서에 공통으로 제공한다."""
    sections = [_summary(plan), _policies(plan)]

    for key, (name, hint) in _STATUS.items():
        rows = tuple(_row(unit) for unit in plan.units if unit.status == key)

        if rows:
            sections.append(PreviewSection(
                f"{name} · {len(rows):,}단위",
                ("단위와 원문 쪽", "구성 및 판독 대상", "요청 본문", "내용 지문"), rows, hint, True,
            ))

    identity = (
        ("저장 세대", f"{plan.generation}세대\n{plan.snapshot_id}"),
        ("원본 PDF의 SHA-256", plan.doc_id),
        ("선택한 정책의 SHA-256", plan.policy_hash),
    )
    sections.append(PreviewSection(
        "조회 기준", ("항목", "확인한 값"), identity,
        "사본의 세대나 모델·설정이 바뀌면 실제 전송 전에 다시 계산하세요.", True,
    ))

    return tuple(sections)


def render_preflight(plan: ReviewPlan, *, example: bool = False) -> str:
    """화면과 같은 표를 외부 자원이 없는 HTML 한 편으로 반환한다."""
    sections = "".join(_section_html(section) for section in preflight_sections(plan))
    digest = base64.b64encode(hashlib.sha256(_STYLE.encode("utf-8")).digest()).decode("ascii")
    policy = f"default-src 'none'; style-src 'sha256-{digest}'; base-uri 'none'; form-action 'none'"
    unknown = sum(row.status == "unmeasured" for row in plan.units)
    metrics = (
        ("판독 대기", f"{len(plan.waiting_issue_ids):,}건"), ("전송 준비", f"{plan.ready_calls:,}건"),
        ("크기 미측정", f"{unknown:,}단위"), ("호출 상한", f"{plan.call_upper_bound:,}회"),
    )
    cards = "".join(f"<div><span>{title}</span><strong>{value}</strong></div>" for title, value in metrics)
    caption = escape(f"{plan.generation}세대 · 지침 {plan.version}")

    if example:
        caption += " · 예시 제공자 설정입니다. 실제 설정으로 다시 계산하세요."

    return (
        '<!doctype html><html lang="ko"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        f'<meta http-equiv="Content-Security-Policy" content="{policy}">'
        f'<title>검수 전송 미리보기</title><style>{_STYLE}</style></head><body><main>'
        '<header><div class="tag">로컬 계산 · 전송 0건</div><h1>검수 전송 미리보기</h1>'
        f'<p>{caption}</p><p class="notice">검수와 승인을 실행하지 않았습니다. 인증과 실제 요금은 별도입니다.</p>'
        f'<div class="metrics">{cards}</div></header>{sections}'
        '<footer>요청 본문과 원문 이미지는 보고서에 포함되지 않습니다.</footer></main></body></html>'
    )
