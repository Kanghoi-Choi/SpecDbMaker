"""작업 사본의 검수 현황과 다음 작업을 읽기 전용으로 표시한다."""

from __future__ import annotations

import base64
import hashlib
from html import escape

from spec_parser.review.handoff import HandoffQuestion, HandoffUnit, ReviewHandoff
from spec_parser.review.preview_html import PreviewSection, _section_html, _STATES, _STYLE


def _pages(pages: tuple[int, ...]) -> str:
    return ", ".join(str(page) for page in pages) + "쪽" if pages else "쪽 미지정"


def _next_steps(report: ReviewHandoff) -> PreviewSection:
    rows = []
    opened = sum(item.status not in ("closed", "automatic") for item in report.issues)
    failed = sum(unit.status == "failed" for unit in report.units)
    pending = sum(unit.status == "missing" for unit in report.units)

    if opened:
        rows.append((f"일반 지적 {opened:,}건", "먼저 검수 대기와 직접 확인할 항목을 구분하고, 남은 지적만 원문과 대조하세요."))

    if report.current.automatic_issue_ids:
        rows.append(("자동 해소", "표본에서 원문과 판독 근거를 확인하고 이의가 있는 항목만 다시 여세요."))

    if failed:
        rows.append((f"검수 실패 {failed:,}단위", "실패 코드를 확인하고 원인을 해결한 뒤 해당 단위를 별도로 재검수하세요."))

    if report.policy_hash is None:
        rows.append(("검수 정책 미설정", "정책을 정하고 해당 정책으로 검수를 요청하세요."))
    elif pending:
        rows.append((f"검수 필요 {pending:,}단위", "자료 전송 범위를 확인한 뒤 아직 검수가 필요한 단위를 대조하세요."))

    if report.questions is None:
        rows.append(("원문 질문 미대조", "이 판본의 발행 목록을 연결하면 별도 질문을 볼 수 있습니다."))
    elif report.questions:
        rows.append((f"원문 질문 {len(report.questions):,}건", "발행 당시의 해석을 원문과 대조하세요. 질문은 승인 조건에 더하지 않습니다."))

    if report.approved_by is not None:
        rows.append(("승인 유효", f"{report.approved_by} 님의 승인이 현재 문서와 근거에 일치합니다."))
    elif report.current.state == "ready_for_approval":
        rows.append(("사람의 승인 대기", "현재 판본과 근거를 확인하고, 승인하기로 결정한 경우에만 별도로 최종 승인을 요청하세요."))
    else:
        rows.append(("최종 승인 보류", "열린 지적을 모두 처리하고 현재 정책으로 모든 단위의 검수를 마쳐야 합니다."))

    return PreviewSection("다음 작업", ("항목", "할 일"), tuple(rows),
                          "조회만으로 재검수나 승인이 실행되지 않습니다.", False)


def _counts(report: ReviewHandoff) -> PreviewSection:
    old, new = report.before, report.current
    prior = sum(key.startswith("review_failed:") for key in old.open_issue_ids)
    failed = sum(key.startswith("review_failed:") for key in new.open_issue_ids)
    rows = (
        ("세대", str(report.baseline_generation), str(report.generation)),
        ("상태", _STATES[old.state], _STATES[new.state]),
        ("열린 지적 전체", str(len(old.open_issue_ids)), str(len(new.open_issue_ids))),
        ("일반 지적", str(len(old.open_issue_ids) - prior), str(len(new.open_issue_ids) - failed)),
        ("검수 실패", str(prior), str(failed)),
        ("미검수 단위", str(len(old.missing_unit_ids)), str(len(new.missing_unit_ids))),
        ("전체 단위", str(old.unit_count), str(new.unit_count)),
        ("문서 지문", old.document_hash, new.document_hash),
        ("검수 근거 지문", old.evidence_hash, new.evidence_hash),
        ("저장 ID", report.baseline_id, report.snapshot_id),
    )

    if old.automatic_issue_ids or new.automatic_issue_ids:
        rows += (("자동 해소", str(len(old.automatic_issue_ids)), str(len(new.automatic_issue_ids))),)

    same = report.baseline_id == report.snapshot_id
    hint = "같은 세대의 현황입니다." if same else "현재 세대와 바로 앞 세대를 대조했습니다."

    return PreviewSection("저장된 검수 현황", ("항목", "비교 기준", "현재"), rows,
                          hint + " 검수 실패는 열린 지적과 미검수 단위에 모두 포함됩니다.", False)


def _unit_reason(unit: HandoffUnit) -> str:
    if unit.status == "reused":
        return "이전 성공 기록 유효"

    if unit.status == "reviewed":
        return "이번 세대의 검수 성공"

    if unit.status == "failed":
        return f"검수 실패 · {unit.failure_code or '코드 없음'}\n{unit.failure_id}"

    return {
        "no_policy": "검수 정책 미설정", "new_unit": "새로 추가된 단위", "content": "단위 내용 변경",
        "policy": "검수 정책 변경", "unreviewed": "유효한 성공 기록 없음",
    }[unit.reason]


def _relation(item: HandoffQuestion) -> str:
    if item.relation == "independent":
        return "독립 질문"

    meaning = {
        "automatic": "관련 지적 자동 해소",
        "open": "관련 지적 열림", "closed": "관련 지적 닫힘",
        "changed": "근거 변경 · 원문 위치 재확인 필요", "missing": "현재 근거 없음 · 원문 위치 재확인 필요",
    }[item.relation]

    return f"{meaning}\n{item.related_issue_id}"


def _open_sections(report: ReviewHandoff) -> tuple[PreviewSection, ...]:
    sections = []
    groups = (
        ("reopened", "다시 열린 지적"), ("remaining", "계속 열린 지적"),
        ("added", "새로 열린 지적"), ("closed", "현재 열려 있지 않은 이전 지적"),
        ("automatic", "자동 해소된 지적"),
    )

    for status, title in groups:
        rows = tuple(
            ((f"지적 {_pages(item.target_pages)} · 전체 {_pages(item.pages)}"
              if item.target_pages and item.target_pages != item.pages else _pages(item.pages))
             + f" · {item.code}\n{item.id}", item.message,
             f"이전 · {item.before_binding or '없음'}\n현재 · {item.binding or '없음'}")
            for item in report.issues if item.status == status
        )

        if rows:
            hint = "이 목록은 검수 성공을 뜻하지 않습니다." if status == "closed" else "각 지적의 위치와 설명을 확인하세요."

            if status == "automatic":
                hint = "원문 대조와 판독값 검사를 통과했습니다. 사람의 결정이나 최종 승인과 구분합니다."

            sections.append(PreviewSection(f"{title} · {len(rows):,}건", ("위치와 지적", "내용", "근거 지문"),
                                           rows, hint, status in ("closed", "automatic")))

    return tuple(sections)


def _review_sections(report: ReviewHandoff) -> tuple[PreviewSection, ...]:
    sections = []
    groups = (
        (("failed",), "검수 실패", "현재도 유효한 실패입니다. 미검수 수에 포함됩니다."),
        (("missing",), "그 밖의 미검수", "현재 정책과 내용에 맞는 성공 기록이 없습니다."),
        (("reused", "reviewed"), "검수 성공", "현재 단위와 정책에 일치하는 검수 기록입니다."),
    )

    for statuses, title, hint in groups:
        rows = tuple(
            (f"{_pages(unit.pages)}\n{unit.id}", _unit_reason(unit), unit.content_hash)
            for unit in report.units if unit.status in statuses
        )

        if rows:
            sections.append(PreviewSection(f"{title} · {len(rows):,}단위", ("위치와 단위", "판정 근거", "내용 지문"),
                                           rows, hint, "reused" in statuses))

    if report.expired_failures:
        rows = tuple((key,) for key in report.expired_failures)
        sections.append(PreviewSection("현재 유효하지 않은 이전 실패", ("이전 실패 ID",), rows,
                                       "이전 실패가 사라져도 새 검수가 성공했다는 뜻은 아닙니다.", True))

    return tuple(sections)


def handoff_sections(report: ReviewHandoff) -> tuple[PreviewSection, ...]:
    """저장된 판정과 원문 질문을 구분해 화면과 HTML에서 함께 쓸 표를 만든다."""
    sections = [_next_steps(report), _counts(report), *_open_sections(report), *_review_sections(report)]

    if report.questions:
        rows = tuple(
            (f"{_pages(item.pages)} · {item.title}\n{item.id}", item.question,
             f"발행 당시 · {item.current}\n확인 사유 · {item.reason}", _relation(item))
            for item in report.questions
        )
        sections.append(PreviewSection("별도 원문 질문", ("위치와 질문 ID", "질문", "해석과 사유", "관련 지적"),
                                       rows, "발행 당시 질문입니다. 관련 지적의 처리와 답변 여부는 별개입니다.", False))

    questions = "미대조" if report.questions is None else f"대조한 판본에 {len(report.questions):,}건"
    policy = report.policy_hash or "미설정"
    approval = report.approved_by or "유효한 승인 없음"
    details = (
        ("판본", f"{report.spec.name} · {report.spec.version}"),
        ("원본 지문", report.source),
        ("원문 질문", questions),
        ("검수 정책 지문", policy),
        ("비교 기준과 정책 대조", "변경됨" if report.policy_changed else "같음"),
        ("현재 승인자", approval),
        ("기존 승인 해제", "해제됨" if report.approval_cleared else "해당 없음"),
        ("최종 승인", "현재 승인 유효" if report.approved_by else "별도 결정 필요"),
    )
    sections.append(PreviewSection("판본과 승인 근거", ("항목", "현재"), details,
                                   "문서나 검수 근거가 달라지면 승인 상태를 다시 확인하세요.", True))

    return tuple(sections)


def render_handoff(report: ReviewHandoff, *, note: str = "") -> str:
    """현재 현황을 정적 HTML로 반환한다. 읽은 자료를 저장하거나 전송하지 않는다."""
    sections = "".join(_section_html(section) for section in handoff_sections(report))
    digest = base64.b64encode(hashlib.sha256(_STYLE.encode("utf-8")).digest()).decode("ascii")
    policy = f"default-src 'none'; style-src 'sha256-{digest}'; base-uri 'none'; form-action 'none'"
    questions = "미대조" if report.questions is None else f"{len(report.questions):,}건"
    opened = sum(item.status not in ("closed", "automatic") for item in report.issues)
    reopened = sum(item.status == "reopened" for item in report.issues)
    metrics = (
        ("열린 일반 지적", f"{opened:,}건"), ("그중 다시 열림", f"{reopened:,}건"),
        ("미검수", f"{len(report.current.missing_unit_ids):,}단위"), ("원문 질문", questions),
    )
    summary = "".join(f"<div><span>{name}</span><strong>{value}</strong></div>" for name, value in metrics)
    notice = f'<p class="notice">{escape(note)}</p>' if note else ""
    spec = f"{report.spec.name} · {report.spec.version} · {report.generation}세대"

    return (
        '<!doctype html><html lang="ko"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        f'<meta http-equiv="Content-Security-Policy" content="{policy}">'
        f'<title>검수 현황과 다음 작업</title><style>{_STYLE}</style></head><body><main>'
        '<header><div class="tag">읽기 전용</div><h1>검수 현황과 다음 작업</h1>'
        f'<p>{escape(spec)} · {escape(_STATES[report.current.state])}</p>'
        f'{notice}<div class="metrics">{summary}</div></header>{sections}'
        '<footer>조회한 세대의 기록입니다. 재검수와 최종 승인은 별도로 요청해야 합니다.</footer>'
        '</main></body></html>'
    )
