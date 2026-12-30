# spec_parser.review.preview_html.preview_sections 설계

상위 [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.preview_html.preview_sections`
- 구현 위치: [../../../../../../../src/spec_parser/review/preview_html.py](../../../../../../../src/spec_parser/review/preview_html.py)
- 동작: 각 화면에서 사용할 비교 표를 순서대로 만든다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 실행 환경을 따른다. 호출할 때 필요한 값은 아래 매개변수로 받는다.

## 참조 계약

- [../design.md](../design.md) · 저장 전 변경과 근거를 비교하는 오프라인 보고서
- [../../14-preview/design.md](../../14-preview/design.md) · 게시 전 한 판의 결과와 검수 단위·근거 지문
- [../../15-draft/design.md](../../15-draft/design.md) · 채택한 의견의 질문과 출처
- [../12-_requests/design.md](../12-_requests/design.md) · 변경 대상·지적 처리 근거와 영역 재생성 계획을 분리한다.
- [../08-_status/design.md](../08-_status/design.md) · 검수 상태·미검수 수·승인 변화를 비교한다.
- [../05-_cell_rows/design.md](../05-_cell_rows/design.md) · 표에서 바뀐 칸만 읽기 쉬운 위치로 나타낸다.
- [../07-_origins/design.md](../07-_origins/design.md) · 사용자가 선택한 의견과 그 출처를 표시한다.
- [../09-_issues/design.md](../09-_issues/design.md) · 지적이 해결·잔존·추가·재개·유보되는 경우를 나눈다.
- [../10-_impact/design.md](../10-_impact/design.md) · 검수할 단위와 변경 이유를 비교한다.
- [../03-_fields/design.md](../03-_fields/design.md) · 요청별 변경 전후에 차이가 있는 경로를 찾는다.
- [../11-_identity/design.md](../11-_identity/design.md) · 판본과 현재 세대, 변경 전후의 지문을 표시한다.
- [../01-previewsection/design.md](../01-previewsection/design.md) · 서로 다른 화면에서 공유하는 표시용 표

## 사용 조건과 보장

- 사용 전 조건: 동일한 미리보기에서 계산한 결과를 수정하지 않고 전달한다.
- 정상 완료 시 보장: 상태·셀·대상·처리·출처·지적·단위·자료·세부 차이·지문 정보 순으로 필요한 표를 반환한다.
- 실패 시 보장: 잘못된 입력과 변환 오류를 호출자에게 전달한다. 파일을 쓰거나 내용을 전송하지 않는다.
- 호출자 책임: 보고서에는 판독 내용과 의견이 들어갈 수 있다. 로컬에서 취급하며 현재 기준이 바뀌면 다시 미리 본다.

## 호출 정의

```python
def preview_sections(source: CorrectionPreview | FeedbackPreview) -> tuple[PreviewSection, ...]:
```

암묵적으로 전달되는 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `source` | `CorrectionPreview \| FeedbackPreview` | 위치 또는 이름 | 직접 검사 결과 또는 의견 출처를 포함한 결과 |

## 반환값

`tuple[PreviewSection, ...]` · 상태·셀·대상·처리·출처·지적·단위·자료·세부 차이·지문 정보 순으로 필요한 표를 반환한다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../14-preview/design.md](../../14-preview/design.md) | 게시 전 한 판의 결과와 검수 단위·근거 지문 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../15-draft/design.md](../../15-draft/design.md) | 채택한 의견의 질문과 출처 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../12-_requests/design.md](../12-_requests/design.md) | 변경 대상·지적 처리 근거와 영역 재생성 계획을 분리한다. | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../08-_status/design.md](../08-_status/design.md) | 검수 상태·미검수 수·승인 변화를 비교한다. | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../05-_cell_rows/design.md](../05-_cell_rows/design.md) | 표에서 바뀐 칸만 읽기 쉬운 위치로 나타낸다. | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../07-_origins/design.md](../07-_origins/design.md) | 사용자가 선택한 의견과 그 출처를 표시한다. | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../09-_issues/design.md](../09-_issues/design.md) | 지적이 해결·잔존·추가·재개·유보되는 경우를 나눈다. | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../10-_impact/design.md](../10-_impact/design.md) | 검수할 단위와 변경 이유를 비교한다. | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../03-_fields/design.md](../03-_fields/design.md) | 요청별 변경 전후에 차이가 있는 경로를 찾는다. | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../11-_identity/design.md](../11-_identity/design.md) | 판본과 현재 세대, 변경 전후의 지문을 표시한다. | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../01-previewsection/design.md](../01-previewsection/design.md) | 서로 다른 화면에서 공유하는 표시용 표 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |

## 상세 동작

1. 출처 있는 결과인지 확인하고 공통 미리보기를 고른다. 상태와 셀·대상·처리 표를 만들고 출처가 있으면 추가한다.
2. 지적·단위·재생성 예정·필드별 변경 표와 지문이 바뀐 지적의 전후 비교, 판본 식별 표를 덧붙인다.
3. 실제 행이 하나 이상인 표만 반환한다. 미해결이나 미검수 내역을 저장된 결과로 표시하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| preview_sections-1 직접 입력 | 검수 의견과 연결하지 않은 수정 JSON | 출처 표가 생기지 않는다. | 의견 입력의 순서와 비교한다. |
