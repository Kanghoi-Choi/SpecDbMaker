# review 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 폴더
- 이름: `review`
- 구현 위치: [../../../../../src/spec_parser/review](../../../../../src/spec_parser/review)
- 역할: 검수 근거·사람 수정·승인 상태 계산, 열린 지적의 검토 목록 구성 및 사람의 답변 대조
- 책임 경계: 소스의 포함 범위·담당 위치·연결만 정의한다. 실행 처리는 소유 소스 파일과 함수가 담당한다.

## 범위·전제·실행 환경

[../../../design.md](../../../design.md#범위전제실행-환경)의 범위·Python 3.12 가상환경·도구 버전을 적용한다.

## 참조 계약

- [../01-types/design.md](../01-types/design.md): 자료형·정규 JSON·해시.
- [../02-api/design.md](../02-api/design.md): 공개 호출·오류 반환 연결.

## 사용 조건과 보장

- 사용 전 조건: 소속 기능의 자료·환경 계약을 준비하고 각 함수의 입력 조건을 지킨다.
- 보장: 하나의 선언은 실제 소유 소스에서 한 번만 정의하며 소유 구조와 호출 의존 관계를 구분한다.
- 사용자 책임: 진입·호출·저장·자원 정리는 해당 소스·함수 계약을 따른다.
- 완료 조건: 모든 직속 하위의 담당 부분과 그 하위 구현·필수 검증이 끝나고 이 폴더의 구성·연결 검증을 통과해야 한다. 폴더 완료 전에도 준비된 개별 결과는 자신의 사용 조건으로 사용할 수 있다.

## 구성

```text
review/
├─ state.py
├─ inspect.py
├─ correct.py
├─ approve.py
├─ http_worker.py
├─ __init__.py
├─ triage.py
├─ feedback.py
├─ feedback_report.py
├─ feedback_html.py
├─ feedback_view.html
├─ correction_io.py
├─ preview_evidence.py
├─ preview.py
├─ draft.py
├─ preview_html.py
├─ handoff.py
├─ handoff_view.py
├─ targets.py
├─ protocol.py
├─ automatic.py
├─ audit.py
├─ audit_view.py
├─ content_checks.py
├─ extended.py
├─ preflight.py
├─ preflight_view.py
├─ figure_cases.py
├─ figure_draft.py
├─ comment_lines.py
├─ comment_draft.py
├─ conflicts.py
└─ linked.py
```

파일 위치가 선언 소유자를 정한다. 다른 폴더의 호출·재공개·자료형 사용은 소유 관계를 변경하지 않는다.

## 공개 대상·연결 계약

| 공개·연결 대상 | 역할·사용법 | 담당 설계서 |
| --- | --- | --- |
| `spec_parser.review.state_of` | evaluate의 패키지 공개 호출 경계를 제공한다. | [06-__init__/01-state_of/design.md](06-__init__/01-state_of/design.md) |
| `spec_parser.review.inspect` | inspect_units의 패키지 공개 호출 경계를 제공한다. | [06-__init__/02-inspect/design.md](06-__init__/02-inspect/design.md) |
| `spec_parser.review.correct` | apply_changes의 패키지 공개 호출 경계를 제공한다. | [06-__init__/03-correct/design.md](06-__init__/03-correct/design.md) |
| `spec_parser.review.approve` | approve_snapshot의 패키지 공개 호출 경계를 제공한다. | [06-__init__/04-approve/design.md](06-__init__/04-approve/design.md) |
| `spec_parser.review.triage` | `review_cases`로 현재 열린 항목을, `group_issues`로 선택 지적을 `ReviewCase` 단위로 읽는다. | [07-triage/design.md](07-triage/design.md) |
| `spec_parser.review.feedback` | `match_feedback`으로 지정한 파일의 답변을 발행 항목 및 현재 저장본과 대조한다. 파일 제외 사유와 개별 항목의 재확인 사유를 구분한다. | [08-feedback/design.md](08-feedback/design.md) |
| `spec_parser.review.feedback_report` | `summarize_feedback`으로 같은 대상의 의견과 출처를 모으고 중복·충돌을 구분한다. | [09-feedback_report/design.md](09-feedback_report/design.md) |
| `spec_parser.review.feedback_html` | `render_feedback`으로 원문별 의견과 출처를 오프라인 HTML 하나로 구성한다. | [10-feedback_html/design.md](10-feedback_html/design.md) |
| `spec_parser.review.correction_io` | `decode_corrections, render_requests`으로 수정안 JSON 복원과 재생성할 영역 선택 | [12-correction_io/design.md](12-correction_io/design.md) |
| `spec_parser.review.preview_evidence` | `evidence_options, check_resolutions`으로 수정 전 원문 조각과 지적별 근거 대조 | [13-preview_evidence/design.md](13-preview_evidence/design.md) |
| `spec_parser.review.preview` | `preview_corrections, preview_file`으로 한 판의 수정 전후와 검수 영향 계산 | [14-preview/design.md](14-preview/design.md) |
| `spec_parser.review.draft` | `draft_corrections`으로 사람이 선택한 검수 의견으로 한 판의 수정안 구성, `draft_recheck`로 자동 해소 한 건의 재검토 요청 준비 | [15-draft/design.md](15-draft/design.md) |
| `spec_parser.review.preview_html` | `render_preview`으로 저장 전 변경과 근거를 비교하는 오프라인 보고서 | [16-preview_html/design.md](16-preview_html/design.md) |
| `spec_parser.review.handoff` | `review_handoff`로 재개봉한 세대의 지적·검수·승인 조건을 구한다. | [17-handoff/design.md](17-handoff/design.md) |
| `spec_parser.review.handoff_view` | `handoff_sections`와 `render_handoff`로 검수할 위치와 다음 작업을 표시한다. | [18-handoff_view/design.md](18-handoff_view/design.md) |
| `spec_parser.review.targets` | `header_checks`로 현재 표와 확인 요청의 대응을 원문 위치별로 선별한다. | [19-targets/design.md](19-targets/design.md) |
| `spec_parser.review.protocol` | 검수 응답과 현재 확인 목록·판독 근거를 검증한다. | [20-protocol/design.md](20-protocol/design.md) |
| `spec_parser.review.automatic` | 원문 대조가 충분하고 충돌이 없는 지적을 판별한다. | [21-automatic/design.md](21-automatic/design.md) |
| `spec_parser.review.audit` | 현재 지적 중 사람이 볼 묶음·판독 대기와 검수 실패를 분리하고 별도 표본을 뽑는다. | [22-audit/design.md](22-audit/design.md) |
| `spec_parser.review.audit_view` | 원문 영역과 파싱 결과·판독 근거를 나란히 확인하는 오프라인 HTML을 만든다. | [23-audit_view/design.md](23-audit_view/design.md) |
| `spec_parser.review.content_checks` | `content_checks`로 수식·각주·단 순서와 쪽 경계의 대조 근거를 찾는다. | [24-content_checks/design.md](24-content_checks/design.md) |
| `spec_parser.review.extended` | extended_plan으로 기존 단위에 원문 확인을 추가하고 필요한 경계 단위를 준비한다. | [25-extended/design.md](25-extended/design.md) |
| `spec_parser.review.preflight` | preview_review로 전송 전 호출·쪽·요청 크기와 판독 대기 범위를 확인한다. | [26-preflight/design.md](26-preflight/design.md) |
| `spec_parser.review.preflight_view` | preflight_sections와 render_preflight로 같은 계획의 표와 오프라인 HTML을 만든다. | [27-preflight_view/design.md](27-preflight_view/design.md) |
| `spec_parser.review.figure_cases` | 원문 그림 하나를 직접 확인하면 함께 판단할 수 있는 지적을 선별한다. | [28-figure_cases/design.md](28-figure_cases/design.md) |
| `spec_parser.review.figure_draft` | 한 판에서 사람이 직접 확인한 그림들을 수정안으로 만든다. | [29-figure_draft/design.md](29-figure_draft/design.md) |
| `spec_parser.review.comment_lines` | 기울인 주석과 원문 방향 지적의 줄별 대조 | [30-comment_lines/design.md](30-comment_lines/design.md) |
| `spec_parser.review.comment_draft` | 확인한 한 줄의 문자 방향 기각안 | [31-comment_draft/design.md](31-comment_draft/design.md) |
| `spec_parser.review.conflicts` | 충돌로 보류된 지적의 원인과 순서를 구한다. | [32-conflicts/design.md](32-conflicts/design.md) |
| `spec_parser.review.linked` | 같은 쪽의 도입 문단과 설명까지 대조할 경계를 선별한다. | [33-linked/design.md](33-linked/design.md) |

패키지 초기화는 [06-__init__/design.md](06-__init__/design.md)가 담당한다. `triage`, `feedback`, `feedback_report`, `feedback_html`은 각 모듈에서 직접 가져온다. 검토 묶음은 열람용이다. 답변은 개별 지적·질문에 연결하며 대조 결과를 수정·검수·승인 호출에 자동으로 전달하지 않는다.

## 외부 형식

기울인 주석은 원래 문자별 방향 지적과 전단 행렬을 보존한다. 사람이 직접 확인한 한 줄의 방향만 기각할 수 있다. 같은 예시의 미확정 구조·종류, 원래 문구와 코드의 의미 해석은 변경하지 않는다.

한 그림의 공동 확인은 현재 원문과 판단 이력에 결합한 선택을 입력으로 받는다. 그림마다 사용자가 직접 확인한 사항을 수정 파일 형식 1의 바이트로 돌려주며 자동 반영이나 승인에는 사용하지 않는다.

미리보기는 검수 실행과 같은 설정·지침·요청 형식을 사용하며 인증 환경 변수 조회·서버 전송·검수 기록을 생략한다. 실행에서만 다루는 인증과 제공자 호환 여부는 보장하지 않는다.

지침 4·5의 경계 대조는 양쪽 기본 검수와 함께 사용한다. 지침 5에서는 같은 두 쪽에 있어 관련 문구 전체를 확인할 수 있는 경우도 포함한다. 지침 1~3에서 경계 단위나 그 비용을 추가하지 않는다. 요청을 바꾸는 지침 선택과 현재의 승인·자동 해소 판정은 서로 구분한다.

현재 문서에서 유형·순서 또는 두 쪽의 분리 여부를 확인할 원문 위치를 별도로 조회할 수 있다. 판독 대상이 될 수 있는지와 실제 판독의 성공·지적 해소 여부를 구분한다. 조회 자체는 전송 범위와 검수 이력을 바꾸지 않는다.

자동 해소 조건을 선택하지 않은 판본은 적용 가능성만 보여 준다. 검수 전에는 대조 계획에 들어간 지적과 현재 남는 지적을 나누고 실제 해소는 해당 판본의 평가로만 확인한다. 별도 점검 표본은 대조 방법과 반복 쪽 여부에 따라 나누어 고른다. 표본은 재검토 여부를 판단할 때 사용하며 승인 요건을 추가하지 않는다.

지침 1·2는 기존 기록과 승인 해시를 유지한다. 지침 3·4·5는 검수 단위의 원래 내용과 별도로 확인 요청을 보낸다. 응답은 기존 검수 기록 안에 보존한다. 지적별 판단은 평가 때마다 다시 구하며 사람의 처리 기록에 넣지 않는다.

확인 대상은 검증된 문서에서 계산한다. 원래 지적과 근거는 삭제하지 않는다. 대상 선별과 실제 지적 해소, 사람의 수정·최종 승인을 분리한다. 기존 수정안에서 선택한 자동 해소 ID와 원문 근거, 사람의 재검토 사유를 받아 다시 열 수 있다.

답변 파일과 발행 목록은 [08-feedback/design.md](08-feedback/design.md)의 계약을 따른다. [../05-bundle_store/03-__init__/01-read_bundle/design.md](../05-bundle_store/03-__init__/01-read_bundle/design.md)의 저장 묶음과 분리하며 기존 저장 형식을 바꾸지 않는다.

수정안의 다섯 필드는 [../01-types/42-correctionset/design.md](../01-types/42-correctionset/design.md)를 따른다. 출처·선택·검수 영향은 이 파일 밖의 미리보기 정보다. 실제 게시 경로는 [../02-api/03-apply_corrections/design.md](../02-api/03-apply_corrections/design.md)가 소유한다.

이전 세대와 현재 세대의 확인 뒤에 만드는 인계 보고서는 읽기 전용이다. 검수 기록과 승인 여부는 기존 평가 결과를 그대로 따른다. 실제 승인은 사람이 별도로 기준 버전을 명시해 요청한다.

## 하위 설계

| 번호·이름 | 종류 | 담당 범위 | 설계서 | 구현 위치 |
| --- | --- | --- | --- | --- |
| 01 `state.py` | 소스 파일 | state 소스의 선언·import·파일 상태 | [01-state/design.md](01-state/design.md) | [../../../../../src/spec_parser/review/state.py](../../../../../src/spec_parser/review/state.py) |
| 02 `inspect.py` | 소스 파일 | inspect 소스의 선언·import·파일 상태 | [02-inspect/design.md](02-inspect/design.md) | [../../../../../src/spec_parser/review/inspect.py](../../../../../src/spec_parser/review/inspect.py) |
| 03 `correct.py` | 소스 파일 | correct 소스의 선언·import·파일 상태 | [03-correct/design.md](03-correct/design.md) | [../../../../../src/spec_parser/review/correct.py](../../../../../src/spec_parser/review/correct.py) |
| 04 `approve.py` | 소스 파일 | approve 소스의 선언·import·파일 상태 | [04-approve/design.md](04-approve/design.md) | [../../../../../src/spec_parser/review/approve.py](../../../../../src/spec_parser/review/approve.py) |
| 05 `http_worker.py` | 소스 파일 | http_worker 소스의 선언·import·파일 상태 | [05-http_worker/design.md](05-http_worker/design.md) | [../../../../../src/spec_parser/review/http_worker.py](../../../../../src/spec_parser/review/http_worker.py) |
| 06 `__init__.py` | 소스 파일 | __init__ 소스의 선언·import·파일 상태 | [06-__init__/design.md](06-__init__/design.md) | [../../../../../src/spec_parser/review/__init__.py](../../../../../src/spec_parser/review/__init__.py) |
| 07 `triage.py` | 소스 파일 | 원문 근거별 검토 목록의 선언과 연결 | [07-triage/design.md](07-triage/design.md) | [../../../../../src/spec_parser/review/triage.py](../../../../../src/spec_parser/review/triage.py) |
| 08 `feedback.py` | 소스 파일 | 발행 항목과 답변의 대응 및 현재 근거의 읽기 전용 대조 | [08-feedback/design.md](08-feedback/design.md) | [../../../../../src/spec_parser/review/feedback.py](../../../../../src/spec_parser/review/feedback.py) |
| 09 `feedback_report.py` | 소스 파일 | 검수 답변의 항목별 집계와 출처·관련 항목 연결 | [09-feedback_report/design.md](09-feedback_report/design.md) | [../../../../../src/spec_parser/review/feedback_report.py](../../../../../src/spec_parser/review/feedback_report.py) |
| 10 `feedback_html.py` | 소스 파일 | 표시 데이터 준비와 읽기 전용 HTML 생성 | [10-feedback_html/design.md](10-feedback_html/design.md) | [../../../../../src/spec_parser/review/feedback_html.py](../../../../../src/spec_parser/review/feedback_html.py) |
| 11 `feedback_view.html` | 소스 파일 | 오프라인 보고서의 표시 틀과 탐색 동작 | [11-feedback_view/design.md](11-feedback_view/design.md) | [../../../../../src/spec_parser/review/feedback_view.html](../../../../../src/spec_parser/review/feedback_view.html) |
| 12 `correction_io.py` | 소스 파일 | 수정안 JSON 복원과 재생성할 영역 선택 | [12-correction_io/design.md](12-correction_io/design.md) | [../../../../../src/spec_parser/review/correction_io.py](../../../../../src/spec_parser/review/correction_io.py) |
| 13 `preview_evidence.py` | 소스 파일 | 수정 전 원문 조각과 지적별 근거 대조 | [13-preview_evidence/design.md](13-preview_evidence/design.md) | [../../../../../src/spec_parser/review/preview_evidence.py](../../../../../src/spec_parser/review/preview_evidence.py) |
| 14 `preview.py` | 소스 파일 | 한 판의 수정 전후와 검수 영향 계산 | [14-preview/design.md](14-preview/design.md) | [../../../../../src/spec_parser/review/preview.py](../../../../../src/spec_parser/review/preview.py) |
| 15 `draft.py` | 소스 파일 | 사람이 선택한 검수 의견으로 한 판의 수정안 구성 | [15-draft/design.md](15-draft/design.md) | [../../../../../src/spec_parser/review/draft.py](../../../../../src/spec_parser/review/draft.py) |
| 16 `preview_html.py` | 소스 파일 | 저장 전 변경과 근거를 비교하는 오프라인 보고서 | [16-preview_html/design.md](16-preview_html/design.md) | [../../../../../src/spec_parser/review/preview_html.py](../../../../../src/spec_parser/review/preview_html.py) |
| 17 `handoff.py` | 소스 파일 | 지적·검수 단위·원문 질문과 승인 상태의 인계 | [17-handoff/design.md](17-handoff/design.md) | [../../../../../src/spec_parser/review/handoff.py](../../../../../src/spec_parser/review/handoff.py) |
| 18 `handoff_view.py` | 소스 파일 | 검수·승인 인계 표시와 오프라인 보고서 | [18-handoff_view/design.md](18-handoff_view/design.md) | [../../../../../src/spec_parser/review/handoff_view.py](../../../../../src/spec_parser/review/handoff_view.py) |
| 19 `targets.py` | 소스 파일 | 검수 대상 선별과 머리글 대조 근거 | [19-targets/design.md](19-targets/design.md) | [../../../../../src/spec_parser/review/targets.py](../../../../../src/spec_parser/review/targets.py) |
| 20 `protocol.py` | 소스 파일 | 공통 지적 응답 검사와 지침 3·4·5의 대조 형식 | [20-protocol/design.md](20-protocol/design.md) | [../../../../../src/spec_parser/review/protocol.py](../../../../../src/spec_parser/review/protocol.py) |
| 21 `automatic.py` | 소스 파일 | 단위 배정과 자동 해소 근거 계산 | [21-automatic/design.md](21-automatic/design.md) | [../../../../../src/spec_parser/review/automatic.py](../../../../../src/spec_parser/review/automatic.py) |
| 22 `audit.py` | 소스 파일 | 예외와 자동 해소 내역·표본 구성 | [22-audit/design.md](22-audit/design.md) | [../../../../../src/spec_parser/review/audit.py](../../../../../src/spec_parser/review/audit.py) |
| 23 `audit_view.py` | 소스 파일 | 개별 지적·대조 내역·표본의 읽기 전용 표시 | [23-audit_view/design.md](23-audit_view/design.md) | [../../../../../src/spec_parser/review/audit_view.py](../../../../../src/spec_parser/review/audit_view.py) |
| 24 `content_checks.py` | 소스 파일 | 현재 내용과 원문 후보의 대응 및 쪽 경계 판독 기준 | [24-content_checks/design.md](24-content_checks/design.md) | [../../../../../src/spec_parser/review/content_checks.py](../../../../../src/spec_parser/review/content_checks.py) |
| 25 `extended.py` | 소스 파일 | 확장 확인의 소유자와 두 쪽 분리 근거 배정 | [25-extended/design.md](25-extended/design.md) | [../../../../../src/spec_parser/review/extended.py](../../../../../src/spec_parser/review/extended.py) |
| 26 `preflight.py` | 소스 파일 | 선택한 정책의 읽기 전용 요청 구성과 실행 상한 | [26-preflight/design.md](26-preflight/design.md) | [../../../../../src/spec_parser/review/preflight.py](../../../../../src/spec_parser/review/preflight.py) |
| 27 `preflight_view.py` | 소스 파일 | 전송 전 단위별 범위·상한·지문의 로컬 표시 | [27-preflight_view/design.md](27-preflight_view/design.md) | [../../../../../src/spec_parser/review/preflight_view.py](../../../../../src/spec_parser/review/preflight_view.py) |
| 28 `figure_cases.py` | 소스 파일 | 단독 미확정 그림과 내부 문자·캡션의 근거 대조 | [28-figure_cases/design.md](28-figure_cases/design.md) | [../../../../../src/spec_parser/review/figure_cases.py](../../../../../src/spec_parser/review/figure_cases.py) |
| 29 `figure_draft.py` | 소스 파일 | 선택한 그림·쪽의 변경과 각 지적의 원문 처리 근거 | [29-figure_draft/design.md](29-figure_draft/design.md) | [../../../../../src/spec_parser/review/figure_draft.py](../../../../../src/spec_parser/review/figure_draft.py) |
| 30 `comment_lines.py` | 소스 파일 | SPDM 정의 예시의 한 줄 주석과 인쇄 근거 선별 | [30-comment_lines/design.md](30-comment_lines/design.md) | [../../../../../src/spec_parser/review/comment_lines.py](../../../../../src/spec_parser/review/comment_lines.py) |
| 31 `comment_draft.py` | 소스 파일 | 직접 읽은 원문의 지적별 처리와 이전 결정 보존 | [31-comment_draft/design.md](31-comment_draft/design.md) | [../../../../../src/spec_parser/review/comment_draft.py](../../../../../src/spec_parser/review/comment_draft.py) |
| 32 `conflicts.py` | 소스 파일 | 직접 확인 묶음을 원인과 연결하고 목록 밖의 근거 및 다시 계산할 묶음을 구분한다. | [32-conflicts/design.md](32-conflicts/design.md) | [../../../../../src/spec_parser/review/conflicts.py](../../../../../src/spec_parser/review/conflicts.py) |
| 33 `linked.py` | 소스 파일 | 연결된 두 쪽의 문구와 확인 순서 | [33-linked/design.md](33-linked/design.md) | [../../../../../src/spec_parser/review/linked.py](../../../../../src/spec_parser/review/linked.py) |

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| `types.py`: [../01-types/design.md](../01-types/design.md) | 공통 자료형·예외 선언 및 직렬화 계산 계약 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `__init__.py`: [06-__init__/design.md](06-__init__/design.md) | __init__ 소스의 선언·import·파일 상태 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| [../05-bundle_store/03-__init__/01-read_bundle/design.md](../05-bundle_store/03-__init__/01-read_bundle/design.md) · [01-state/01-evaluate/design.md](01-state/01-evaluate/design.md) | `feedback`에서 같은 저장 버전의 원본 식별 정보와 열린 지적·근거를 대조한다. | 두 호출의 계약·선언 준비, 실제 연결에는 해당 구현 검증 통과 | 각각 답변 대조 구현 착수 전, 실제 저장본 연결 검증 전 |
| [08-feedback/design.md](08-feedback/design.md) | `feedback_report`에서 한 번의 파일 대조 결과를 집계한다. | 결과 계약과 자료형 선언 준비, 실제 연결 시 대조 구현 검증 통과 | 집계 구현 전, 연결 검증 전 |
| [09-feedback_report/design.md](09-feedback_report/design.md) · [11-feedback_view/design.md](11-feedback_view/design.md) | `feedback_html`에서 보고서와 패키지의 표시 틀을 결합한다. | 자료형·표식 계약 확정, 연결 시 집계 구현 검증과 표시 틀 준비 | HTML 생성 구현 전, 표시 연결 검증 전 |
| [12-correction_io/design.md](12-correction_io/design.md) · [13-preview_evidence/design.md](13-preview_evidence/design.md) · [14-preview/design.md](14-preview/design.md) | 수정안 복원·근거·예상 영향의 경계 | 공통 계약과 선언 준비, 실제 연결에는 사용 함수 검증 통과 | 각 구현 착수 전, 연결 검증 전 |
| [15-draft/design.md](15-draft/design.md) · [16-preview_html/design.md](16-preview_html/design.md) | 의견 선택과 미리보기 표시 | 입력·출력 계약 확정, 실제 연결에는 대조와 미리보기 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [17-handoff/design.md](17-handoff/design.md) · [18-handoff_view/design.md](18-handoff_view/design.md) | 저장 결과 인계와 읽기 전용 안내 | 결과 계약 확정, 실제 연결에는 저장·평가·표시 검증 | 구현 착수 전, 연결 검증 전 |
| [19-targets/design.md](19-targets/design.md) | 파서 근거에 맞는 확인 대상 선별 | 사용할 선언과 계약 준비, 실제 연결 시 해당 구현 검증 | 착수 전과 연결 검증 전 |
| [20-protocol/design.md](20-protocol/design.md) · [21-automatic/design.md](21-automatic/design.md) | 명시적 확인 요청과 판독값·근거·현재 유효성 대조 | 사용할 선언과 계약 준비, 실제 연결 시 해당 구현 검증 | 착수 전과 연결 검증 전 |
| [22-audit/design.md](22-audit/design.md) · [23-audit_view/design.md](23-audit_view/design.md) | 현재 평가·유효 응답과 사람의 처리, 예외와 별도 표본의 읽기 전용 표시 | 사용할 선언과 계약 준비, 실제 연결 시 해당 구현 검증 | 착수 전과 연결 검증 전 |
| [24-content_checks/design.md](24-content_checks/design.md) | 파서에 보존한 후보와 현재 원문·본문·순서의 일치 | 사용할 선언과 계약 준비, 실제 연결 시 해당 구현 검증 | 착수 전과 연결 검증 전 |
| [25-extended/design.md](25-extended/design.md) | 지침 4·5의 기존 단위 유지와 선택한 경계의 확인 범위 | 사용할 선언과 계약 준비, 실제 연결 시 해당 구현 검증 | 착수 전과 연결 검증 전 |
| [26-preflight/design.md](26-preflight/design.md) · [27-preflight_view/design.md](27-preflight_view/design.md) | 같은 검수 세대와 선택 정책에서의 로컬 전송량 확인 | 사용할 선언과 계약 준비, 실제 연결 시 해당 구현 검증 | 착수 전과 연결 검증 전 |
| [28-figure_cases/design.md](28-figure_cases/design.md) · [29-figure_draft/design.md](29-figure_draft/design.md) | 현재 그림의 선별과 사용자 선택에 따른 수정안 작성 | 사용할 선언과 계약 준비, 실제 연결 시 해당 구현 검증 | 착수 전과 연결 검증 전 |
| [30-comment_lines/design.md](30-comment_lines/design.md) · [31-comment_draft/design.md](31-comment_draft/design.md) | 기울인 주석의 원문 대조와 지적별 처리 | 사용할 선언과 계약 준비, 실제 연결 시 해당 구현 검증 | 착수 전과 연결 검증 전 |
| [32-conflicts/design.md](32-conflicts/design.md) | 보류 사유와 같은 원인에 연결된 묶음의 표시 순서 | 사용할 선언과 계약 준비, 실제 연결 시 해당 구현 검증 | 착수 전과 연결 검증 전 |
| [33-linked/design.md](33-linked/design.md) | 지침 5에서 한 쪽의 직접 관계와 대조에 필요한 원문 전체 선별 | 사용할 선언과 계약 준비, 실제 연결 시 해당 구현 검증 | 착수 전과 연결 검증 전 |

구현 착수를 위해 사용 대상 전체의 구현 완료를 기다리지 않는다. 계약·선언으로 독립 구현하고 실제 연결 검증 시 필요한 구현만 준비한다. 문서 번호는 착수·호출 순서가 아니다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| DIR-01 구성·소유 | 실제 소스 경로·직속 하위 목록 | 하위의 상위는 이 문서 하나; 경로와 선언 소유 일치 | 경로·하위 표·상위 링크 대조 |
| DIR-02 공개·연결 | 공개 함수·파일 import와 계약 | 공개 위치 일치·순환 import 및 구현 선행 조건 순환 없음 | 실행용·타입 검사·동적 사용을 포함한 소스 파일 그래프 검사 |
| DIR-03 완료 조건 | 하위 결과물·검증 기록 | 모든 직속 하위와 폴더 구성·연결이 기준 충족 | 실적은 설계서 밖에서 확인; 하위 내부 알고리즘 검증을 반복하지 않음 |
| DIR-04 답변 대조의 경계 | 같은 묶음에 속하는 두 지적 중 하나에만 답변한 파일과 현재 저장본 | 해당 지적만 대조하며 저장·외부 검수·지적 처리·승인 호출은 0회 | 모듈별 호출 기록과 전후 저장 버전·검수 상태를 대조한다. |
| DIR-05 의견 집계 | 같은 칸에 다른 두 의견과 같은 의견의 복사본 하나 | 세 행과 출처, 두 의견, 한 충돌 대상이 보존된다. | 모듈 연결 후 파일 순서를 바꾸어 비교하고 저장본 재조회·수정 호출이 없는지 확인한다. |
| DIR-06 보고서 제공 | 설치한 패키지에서 합성 집계 결과로 HTML 생성 | 별도 서버 없이 출처와 원문을 읽을 수 있고 기존 작업 API는 그대로다. | 배포 파일과 화면의 데이터·동작, 저장·외부 호출 부재를 확인한다. |
| DIR-07 수정안 | 한 판의 의견과 현재 저장본, 정상·혼합 오류 수정안 | 합의한 선택만 후보에 포함하고 오류 시 전체 실패한다. 게시·렌더링·승인 호출은 없다. | 입력 지문과 호출 기록을 대조하고 변경 내역과 예상 검수 상태를 별도로 산출한다. |
