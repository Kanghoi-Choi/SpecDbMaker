"""원문 대조의 예외·대기·자동 해소와 별도 표본을 한 판씩 표시한다."""

from __future__ import annotations

import base64
import hashlib
from collections import defaultdict
from html import escape
from io import BytesIO
from unicodedata import category

from PIL import Image

from spec_parser.pdf_source import render_regions
from spec_parser.review.audit import AuditCase, AuditIssue, AuditMatch, ReviewAudit
from spec_parser.review.automatic import CheckResult
from spec_parser.review.conflicts import ConflictBatch, conflict_batches
from spec_parser.review.handoff_view import _pages
from spec_parser.review.preview_html import PreviewSection, _section_html, _STATES, _STYLE
from spec_parser.types import AssetResult, Box, RegionRequest


_REASONS = {
    "required": "구조·자료 확인", "error": "오류 보고", "mismatch": "판독값 불일치", "manual": "사람이 다시 확인",
    "uncertain": "판단 보류", "conflict": "다른 지적과 충돌", "other": "개별 대조 필요",
    "pending": "원문 대조 대기", "automatic": "자동 해소",
}
_METHODS = {
    "bit_ranges": "비트 범위", "byte_ranges": "바이트 범위", "byte_offsets": "바이트 위치와 크기",
    "enum_values": "열거값", "visual": "원문 이미지",
    "math": "수식 분류", "footnote": "각주 분류", "columns": "단 읽기 순서",
    "linked_text": "도입 문단과 목록·수식이 연결된 경계",
    "split_paragraph": "문단 경계", "split_list": "목록 경계", "split_table": "표 경계", "split_mixed": "요소 경계",
}
_AUDIT_STYLE = _STYLE + """
html { scroll-padding-top: 16px }
header { background: linear-gradient(125deg,#102e45 5%,#134d59) }
.metrics div { background: #123146; font-variant-numeric: tabular-nums }
.metrics div:nth-child(1) strong { color: #ffda9c }
.metrics div:nth-child(3) strong { color: #95efdb }
nav { display: flex; flex-wrap: wrap; gap: 6px; margin: 18px 0 24px }
a { color: #125967; font-weight: 600; text-underline-offset: .18em }
nav a { padding: 5px 14px; border: 1px solid #bdcfd9; border-radius: 24px; background: white; text-decoration: none }
nav a:hover, nav a:focus-visible { background: #d9f2ed; border-color: #318574 }
h2 { font-size: 1.36rem; margin: 28px 0 7px; letter-spacing: -.035em }
h2:target { text-decoration: underline; text-underline-offset: 5px; text-decoration-color: #138179 }
h2 + p { margin: 0 0 14px; color: #405d70; font-size: .96rem }
bdi { white-space: pre-wrap }
code { font: .84rem/1.55 Consolas, monospace; unicode-bidi: isolate; color: #345569; user-select: all }
article { border-top: 1px solid #d6e0e8; padding: 15px 22px }
article h3 { margin: 0 0 10px; font-size: 1.04rem; color: #164654 }
article p { margin: 6px 0; padding: 0 }
article p:last-child { margin-bottom: 0 }
article .what { font-size: 1rem; color: #192f43 }
.row { margin: 12px 0 0; border-radius: 8px }
.row summary { padding: 10px 14px; font-size: .95rem; background: #f5f8fb }
.row > p { margin: 0; padding: 6px 14px }
.compare { display: grid; grid-template-columns: repeat(2,minmax(0,1fr)); gap: 10px; padding: 10px 0 }
.compare div { padding: 12px 16px; background: #f1f5f8; border-radius: 8px; white-space: pre-wrap }
.compare div + div { background: #e3f4ee; color: #104944 }
.compare b { display: block; font-size: .89rem; margin-bottom: 5px }
.warn { padding: 10px 14px; background: #fff1d9; color: #764500; border-radius: 8px }
figure { margin: 14px 0 0 }
figcaption { font-size: .9rem; color: #385d71; padding: 5px 0 }
img { display: block; max-width: 100%; height: auto; border: 1px solid #bacbd6 }
details:target { border-color: #178573 }
.order ul { padding-inline-start: 1.4em; margin: 5px 0 14px }
.order li { margin: 6px 0 }
.order h3 { margin-top: 14px }
.order h3:first-child { margin-top: 0 }
.order a, .return { display: inline-block; padding: 3px 0 }
.order a:target, article:target, .what:target { outline: 3px solid #247d72; outline-offset: 2px; background: #f1fbf7 }
.order a:focus-visible, a.return:focus-visible { outline: 3px solid #126354; outline-offset: 2px }
.order + .order { margin-top: 9px }
@media (max-width: 720px) {
    article { padding: 12px 13px }
    .compare { grid-template-columns: 1fr }
    nav a { font-size: .94rem; padding: 4px 10px }
}
@media print {
    header, .metrics div { background: white }
    .metrics div:nth-child(n) strong { color: black }
    nav { display: none }
    img { max-height: 80vh; object-fit: contain }
}
"""


def _text(value: str) -> str:
    return f"<bdi>{escape(_visible(value))}</bdi>"


def _images(report: ReviewAudit, source_bytes: bytes | None) -> dict[tuple[int, Box], str]:
    if source_bytes is None:
        return {}

    if type(source_bytes) is not bytes or hashlib.sha256(source_bytes).hexdigest() != report.doc_id:
        raise ValueError("source_bytes")

    positions = dict.fromkeys(location for item in report.sample for location in item.check.target.locations)

    if not positions:
        return {}

    requests = tuple(
        RegionRequest(f"audit-{index}", page, box, ("png",)) for index, (page, box) in enumerate(positions)
    )
    assets = render_regions(source_bytes, requests)
    images = {}

    for request, asset in zip(requests, assets, strict=True):
        if type(asset) is not AssetResult or asset.asset_id != request.asset_id or asset.format != "png":
            raise ValueError("assets")

        if asset.issue is not None and asset.data is None:
            images[request.page, request.bbox] = ""
        elif asset.issue is None:
            images[request.page, request.bbox] = _png(asset.data)
        else:
            raise ValueError("assets")

    return images


def _header(report: ReviewAudit) -> str:
    current = report.current
    direct = sum(len(case.issues) for case in report.direct)
    waiting = sum(len(case.issues) for case in report.waiting)
    version = "지침 " + report.policy_version if report.policy_version else "정책 미설정"
    enabled = report.policy_version in ("3", "4", "5")
    note = (
        "지금 유효한 판독만 반영합니다. 최종 승인은 사람이 별도로 결정합니다." if enabled else
        "지침 3을 사용할 경우의 선별 결과입니다. 현재 검수 기록과 승인 상태는 그대로입니다."
    )
    conflicts = sum(row.reason == "conflict" for case in report.direct for row in case.issues)
    label = "직접 확인·보류" if conflicts else "직접 확인"
    metrics = (
        (label, f"{direct:,}건"), ("판독 대기" if enabled else "대조 후보", f"{waiting:,}건"),
        ("자동 해소", f"{len(current.automatic_issue_ids):,}건"), ("검수 실패", f"{len(report.failures):,}단위"),
    )
    counts = "".join(f"<div><span>{name}</span><strong>{value}</strong></div>" for name, value in metrics)
    spec = _text(f"{report.spec.name} · {report.spec.version}")
    missing = len(current.missing_unit_ids)
    links = (("direct", "직접 확인"), ("waiting", "대조 대상"), ("sample", "표본 점검"),
             ("automatic", "자동 해소 내역"), ("records", "실패와 근거"))

    if conflicts:
        note += f" 직접 확인 목록에는 다른 지적 때문에 보류된 {conflicts:,}건도 들어 있습니다."
        links = (("priority", "충돌 확인 순서"),) + links

    return (
        f'<header><div class="tag">읽기 전용 · {_text(version)}</div><h1>원문 검수 목록</h1>'
        f'<p>{spec} · {_STATES[current.state]}</p><div class="metrics">{counts}</div>'
        f'<p class="notice">{note}</p><p>전체 {current.unit_count:,}단위 중 {missing:,}단위 미검수'
        f' · 실패는 미검수에 포함됩니다.</p></header><nav aria-label="보고서 이동">'
        + "".join(f'<a href="#{key}">{label}</a>' for key, label in links) + '</nav>'
    )


def _comparison(check: CheckResult, anchors: dict[str, int] | None = None) -> str:
    target = check.target
    method = _text(_METHODS.get(target.method, target.method))
    locations = " · ".join(f"{page}쪽 {box}" for page, box in target.locations)
    titles = (("파싱 결과", target.expected), ("원문 판독", check.observed))
    columns = []
    guide = ""

    if target.code == "TYPE_CONFIRM":
        guide = "<p>첫 줄은 종류이고 다음은 원문입니다. math는 수식, footnote는 각주입니다.</p>"
    elif target.code == "COLUMN_LAYOUT":
        guide = "<p>각 줄을 원문에서 읽는 순서로 비교하세요.</p>"
    elif target.method == "linked_text":
        guide = (
            "<p>separate 뒤에 앞쪽 끝과 다음 쪽 처음의 종류·본문을 표시합니다. "
            "intro는 앞쪽의 도입 문단, detail은 다음 쪽의 목록이나 수식입니다. "
            "각 관계 뒤의 종류와 원문 전체, 연결 방향을 함께 확인하세요.</p>"
        )
    elif target.method.startswith("split_"):
        guide = (
            "<p>separate는 앞뒤가 나뉜다는 뜻입니다. 앞쪽부터 종류와 내용을 차례로 표시합니다. "
            "표는 행 수, 열 수, 처음과 마지막으로 내용이 있는 칸 순입니다.</p>"
        )

    for title, values in titles:
        if not values:
            body = "판독값 없음"
        elif target.code == "TABLE_HEADER_CONFIRM":
            body = f"머리행 {_text(values[0])}개\n" + " ｜ ".join(_text(value) for value in values[1:])
        else:
            body = "\n".join(_text(value) for value in values)

        columns.append(f"<div><b>{title}</b>{body}</div>")

    details = [f"대조 단위 <code>{_text(target.unit_id)}</code>", _text(locations)]
    details.extend(f"대조 대상 <code>{_text(key)}</code>" for key in target.element_ids)

    for key in check.conflicts:
        link = f'<a href="#issue-{anchors[key]}">원인 보기</a>　' if anchors and key in anchors else ""
        details.append(f"{link}충돌 지적 <code>{_text(key)}</code>")

    details.extend(f"대기 단위 <code>{_text(key)}</code>" for key in check.pending)
    reason = _text(check.reason) if check.reason else "아직 유효한 판독 근거가 없습니다."
    summary = f"원문 위치와 근거 · 충돌 {len(check.conflicts):,}건 · 대기 {len(check.pending):,}단위"

    return (
        f'{guide}<div class="compare">{"".join(columns)}</div><p>대조 방법 · {method}</p>'
        f'<p class="what">{reason}</p><details class="row"><summary>{summary}</summary>'
        + "".join(f"<p>{line}</p>" for line in details) + "</details>"
    )


def _issue(item: AuditIssue, anchor: int | None = None) -> str:
    page = _pages(item.pages) if item.pages else "묶음 위치 참조"
    reason = _text(_REASONS.get(item.reason, item.reason))

    location = f' id="issue-{anchor}" tabindex="-1"' if anchor is not None else ""

    return (
        f'<p class="what"{location}><b>{page} · {reason}</b>　{_text(item.code)}</p>'
        f'<p>{_text(item.message)}</p><p>지적 ID　<code>{_text(item.id)}</code></p>'
    )


def _case(item: AuditCase, position: int | None = None, anchors: dict[str, int] | None = None) -> str:
    group = item.case
    title = f"{_pages(group.pages)} · {_text(' · '.join(group.topics))} · {len(item.issues):,}건"
    checks = dict.fromkeys(row.check for row in item.issues if row.check is not None)
    numbers = anchors or {}
    issues = "".join(_issue(row, numbers.get(row.id)) for row in item.issues)
    detail = "".join(_comparison(check, numbers) for check in checks)
    objects = "".join(f"<p>대상　<code>{_text(key)}</code></p>" for key in group.object_ids)
    anchor = back = ""

    if position is not None:
        title = f"묶음 {position} · {title}"
        anchor = f' id="linked-{position}" tabindex="-1"'
        back = f'<a class="return" href="#order-{position}">묶음 {position}의 확인 순서로 돌아가기</a>'

    return (
        f'<details class="row"><summary>{title}</summary><article{anchor}>{back}{issues}{detail}{objects}'
        f'<p>묶음　<code>{_text(group.id)}</code></p></article></details>'
    )


def _queue(
    cases: tuple[AuditCase, ...], waiting: bool, positions: dict[str, int] | None = None,
) -> str:
    section, title = ("waiting", "원문 대조 대상") if waiting else ("direct", "직접 확인할 묶음")
    count = sum(len(case.issues) for case in cases)
    note = (
        "이 지적은 원문 판독이 필요합니다. 아직 자동 해소로 세지 않습니다." if waiting else
        "먼저 확인할 사유별로 묶었습니다. 같은 위치의 지적은 함께 보세요. 판독이나 수정 후 목록은 달라질 수 있습니다."
    )
    entries = positions or {}
    anchors = {}

    if entries:
        anchors = {key: i for i, key in enumerate((row.id for item in cases for row in item.issues), start=1)}
        title = "직접 확인과 보류"
        note += " 다른 지적과 충돌하면 확인 순서를 먼저 보고, 처리 후 다시 계산할 수 있습니다."

    groups = defaultdict(list)
    order = tuple(_REASONS)

    for case in cases:
        key = min((item.reason for item in case.issues), key=order.index)
        groups[key].append(case)

    output = [f'<h2 id="{section}">{title} · {len(cases):,}묶음 / {count:,}건</h2><p>{note}</p>']

    for key, items in groups.items():
        size = sum(len(item.issues) for item in items)
        summary = f"{_REASONS[key]} · {len(items):,}묶음 / {size:,}건"
        output.append(f"<details><summary>{summary}</summary><article>")
        output.extend(_case(item, entries.get(item.case.id), anchors) for item in items)
        output.append("</article></details>")

    return "".join(output)


def _match(item: AuditMatch, images: dict[tuple[int, Box], str], sampled: bool) -> str:
    pages = _pages(tuple(dict.fromkeys(page for page, _ in item.check.target.locations)))
    method = _text(_METHODS.get(item.check.target.method, item.check.target.method))
    title = f"{pages} · {method} · 자동 해소 {len(item.issues):,}건"
    issues = "".join(_issue(row) for row in item.issues)
    figures = []

    if sampled:
        for page, box in item.check.target.locations:
            data = images.get((page, box))

            if data is None:
                message = "<p>원문 그림을 포함하지 않았습니다.</p>"
            elif not data:
                message = '<p class="warn">이 위치의 그림 생성에 실패했습니다. 원본에서 확인하세요.</p>'
            else:
                message = f'<img alt="PDF {page}쪽의 대조 영역" src="data:image/png;base64,{data}">'

            caption = f"원문 {page}쪽 · {_text(str(box))}"
            figures.append(f"<figure><figcaption>{caption}</figcaption>{message}</figure>")

    opened = " open" if sampled else ""

    return (
        f"<details{opened}><summary>{title}</summary><article>{_comparison(item.check)}"
        f'{"".join(figures)}{issues}</article></details>'
    )


def _matches(report: ReviewAudit, images: dict[tuple[int, Box], str]) -> str:
    size = len(report.current.automatic_issue_ids)
    explanation = (
        "대조 방법과 반복 위치를 나눠 한 대상씩 골랐습니다. 표본은 선택 사항이며 전체 정확도를 보장하지 않습니다."
        " 이의가 있으면 원문의 해당 쪽과 지적 ID를 확인한 뒤 재검토를 요청하세요."
        if report.sample else "현재 선택한 자동 해소 표본이 없습니다."
    )
    sample = "".join(_match(item, images, True) for item in report.sample)
    details = "".join(_match(item, {}, False) for item in report.automatic)

    return (
        f'<h2 id="sample">별도 표본 점검 · {len(report.sample):,}개</h2>'
        f'<p>추출 기준값 {report.seed} · {explanation}</p>{sample}'
        f'<h2 id="automatic">자동 해소 내역 · {len(report.automatic):,}대상 / {size:,}건</h2>'
        f'<p>표본을 포함한 전체 내역입니다. 같은 표의 여러 쪽은 한 대상에 모았습니다.</p>{details}'
    )


def _records(report: ReviewAudit) -> str:
    rows = tuple(
        (f"{_pages(unit.pages)} · {_visible(unit.id)}", _visible(unit.failure_code or ""), _visible(unit.failure_id or ""))
        for unit in report.failures
    )
    failed = PreviewSection(
        f"검수 실패 · {len(rows):,}단위", ("위치와 단위", "실패 사유", "실패 ID"), rows,
        "실패한 단위는 미검수에도 포함됩니다. 원인을 확인한 뒤 재검수하세요." if rows else "현재 실패가 없습니다.",
        not rows,
    )
    hashes = PreviewSection(
        "현재 판본 확인", ("자료", "SHA-256"),
        (("원본 PDF", report.doc_id), ("문서", report.current.document_hash), ("검수 근거", report.current.evidence_hash)),
        "내용이나 검수 결과가 바뀌면 새 보고서에서 대조하세요.", True,
    )

    return '<h2 id="records">검수 실패와 근거</h2>' + _section_html(failed) + _section_html(hashes)


def render_audit(report: ReviewAudit, *, source_bytes: bytes | None = None) -> str:
    """동일한 원문의 표본 그림을 선택해 함께 볼 수 있는 독립 문서를 반환한다."""
    images = _images(report, source_bytes)
    priority, positions = _priority(report)
    digest = base64.b64encode(hashlib.sha256(_AUDIT_STYLE.encode("utf-8")).digest()).decode("ascii")
    policy = (
        f"default-src 'none'; style-src 'sha256-{digest}'; img-src data:; base-uri 'none'; form-action 'none'"
    )

    return (
        '<!doctype html><html lang="ko"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        f'<meta http-equiv="Content-Security-Policy" content="{policy}">'
        f'<title>원문 검수 목록</title><style>{_AUDIT_STYLE}</style></head><body><main>{_header(report)}'
        f'{priority}{_queue(report.direct, False, positions)}{_queue(report.waiting, True)}'
        f'{_matches(report, images)}{_records(report)}'
        '<footer><a href="#">맨 위로</a> · 이 보고서는 검수 요청이나 수정·승인을 실행하지 않습니다.</footer>'
        '</main></body></html>'
    )


def _png(data: bytes | None) -> str:
    if type(data) is not bytes or not data.endswith(bytes.fromhex("0000000049454e44ae426082")):
        raise ValueError("assets")

    try:
        with Image.open(BytesIO(data), formats=("PNG",)) as image:
            image.verify()

        with Image.open(BytesIO(data), formats=("PNG",)) as image:
            if image.n_frames != 1:
                raise ValueError

            image.load()
    except (OSError, SyntaxError, ValueError, Image.DecompressionBombError) as exc:
        raise ValueError("assets") from exc

    return base64.b64encode(data).decode("ascii")


def _visible(value: str) -> str:
    return "".join(
        f"⟦U+{ord(c):04X}⟧" if c not in "\t\r\n" and category(c) in ("Cf", "Cc", "Cs") else c
        for c in value
    )


def _batch_links(
    batch: ConflictBatch, by_id: dict[str, AuditCase], positions: dict[str, int],
) -> str:
    """원인과 연결된 확인 순서에서만 각 지적 묶음의 세부 근거로 이동한다."""

    output = []
    steps = (("먼저 확인", batch.first), ("함께 확인", batch.together), ("처리 후 다시 계산", batch.later))

    for title, keys in steps:
        if not keys:
            continue

        output.append(f"<h3>{title} · {len(keys):,}묶음</h3><ul>")

        for key in keys:
            item = by_id[key]
            n = positions[key]
            topics = _text(" · ".join(item.case.topics))
            pages = _pages(item.case.pages)
            output.append(
                f'<li><a id="order-{n}" href="#linked-{n}">묶음 {n} · {pages} · {topics} · {len(item.issues):,}건</a></li>'
            )

        output.append("</ul>")

    if batch.outside_ids:
        output.append('<p class="warn">직접 확인 목록 밖의 근거도 있습니다. 판독 기록과 함께 확인하세요.</p>')
        output.extend(f"<p>관련 지적　<code>{_text(key)}</code></p>" for key in batch.outside_ids)

    return "".join(output)


def _priority(report: ReviewAudit) -> tuple[str, dict[str, int]]:
    """여러 지적에 영향을 주는 공통 원인부터 관련 묶음을 차례로 살펴볼 수 있게 한다."""

    batches = conflict_batches(report)

    if not batches:
        return "", {}

    by_id = {item.case.id: item for item in report.direct}
    positions = {}
    later = sum(len(batch.later) for batch in batches)
    output = [
        f'<h2 id="priority">충돌 확인 순서 · {len(batches):,}곳</h2>',
        '<p>같은 지적에 연결된 원문을 모았습니다. 먼저 원인을 확인하고 다른 사유가 섞인 묶음도 함께 보세요. '
        f'처리 후 다시 계산할 묶음은 {later:,}개입니다. 수정이나 검수 뒤에는 새 보고서를 열어 보세요. '
        '각 지적은 그대로 남아 있으며, 원인을 처리해도 대조 결과에 따라 더 확인할 수 있습니다.</p>',
    ]

    for i, batch in enumerate(batches, start=1):
        keys = batch.first + batch.together + batch.later
        pages = sorted({page for key in keys for page in by_id[key].case.pages})
        place = _pages(tuple(pages)) if len(pages) <= 3 else f"{pages[0]}쪽 외 {len(pages) - 1}쪽"

        for key in keys:
            positions[key] = len(positions) + 1

        output.append(
            f'<details class="order"><summary>{i}. {place} · 보류 {len(batch.issue_ids):,}건'
            f' · 먼저 {len(batch.first):,} / 함께 {len(batch.together):,} / 재계산 {len(batch.later):,}묶음</summary>'
            f'<article>{_batch_links(batch, by_id, positions)}</article></details>'
        )

    return "".join(output), positions
