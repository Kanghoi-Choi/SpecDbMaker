# spec_parser.review.draft.preview_feedback 설계

상위 [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.draft.preview_feedback`
- 구현 위치: [../../../../../../../src/spec_parser/review/draft.py](../../../../../../../src/spec_parser/review/draft.py)
- 동작: 선택 의견을 검증된 미리보기와 출처로 연결한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 실행 환경을 따른다. 호출할 때 필요한 값은 아래 매개변수로 받는다.

## 참조 계약

- [../design.md](../design.md) · 사람이 선택한 검수 의견으로 한 판의 수정안 구성
- [../../09-feedback_report/design.md](../../09-feedback_report/design.md) · 한 번의 대조 결과·의견과 전체 출처
- [../../08-feedback/design.md](../../08-feedback/design.md) · 원문·항목·발행 버전·현재 판정과 정규 JSON
- [../../14-preview/design.md](../../14-preview/design.md) · 한 번의 후보 계산과 영향 확인
- [../01-draftchoice/design.md](../01-draftchoice/design.md) · 원문과 대조해 선택한 의견과 처리 의도
- [../10-draft_corrections/design.md](../10-draft_corrections/design.md) · 선택한 검수 의견으로 표준 수정안 한 개를 만든다.
- [../04-_targets/design.md](../04-_targets/design.md) · 현재 판의 의견을 범위와 지적으로 색인한다.
- [../02-choiceorigin/design.md](../02-choiceorigin/design.md) · 선택한 의견과 근거 자료의 출처
- [../03-feedbackpreview/design.md](../03-feedbackpreview/design.md) · 출처가 보존된 검수 답변의 미리보기
- [../12-_sources/design.md](../12-_sources/design.md) · 선택 의견과 원본 보고서의 파일·행을 대조한다.

## 사용 조건과 보장

- 사용 전 조건: 선택한 파일로 새로 대조한 보고서와 그때의 현재 판본, 직접 정한 수정자·선택·이유·근거를 사용한다.
- 정상 완료 시 보장: 단일 미리보기와 입력 순서대로 연결한 질문·선택·출처를 반환한다.
- 실패 시 보장: 입력·선택·변경 오류는 INVALID_CORRECTION의 경로와 사유를, 버전 차이는 STALE_SNAPSHOT을 전달한다. 부분 초안·게시·실제 승인은 없다.
- 호출자 책임: 사람이 해당 원문 조각과 의견의 의미를 대조한다. 실제 반영은 별도 작업이다. 일반 변경은 필요한 전체 객체와 관련 변경을 직접 제공한다.

## 호출 정의

```python
def preview_feedback(
    base: StoredSnapshot,
    report: FeedbackReport,
    slug: str,
    actor: str,
    choices: tuple[DraftChoice, ...],
    changes: tuple[Change, ...] = (),
) -> FeedbackPreview:
```

암묵적으로 전달되는 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `base` | `StoredSnapshot` | 위치 또는 이름 | read_bundle로 확인한 현재 저장본과 원문 |
| `report` | `FeedbackReport` | 위치 또는 이름 | 동일한 실행에서 대조한 의견 보고서 |
| `slug` | `str` | 위치 또는 이름 | 보고서에서 명시적으로 선택한 비어 있지 않은 판본 식별자 |
| `actor` | `str` | 위치 또는 이름 | 공백만으로 구성되지 않은 실제 수정자 표시 |
| `choices` | `tuple[DraftChoice, ...]` | 위치 또는 이름 | 입력 순서의 개별 의견과 사람의 처리 선택, 한 건 이상 |

### 기본값이 있는 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약·기본값 |
| --- | --- | --- | --- |
| `changes` | `tuple[Change, ...]` | 위치 또는 이름 | 기본값은 빈 튜플이다. fixed에는 사람이 지정한 완전한 변경이 필요하다. |

## 반환값

`FeedbackPreview` · 단일 미리보기와 입력 순서대로 연결한 질문·선택·출처를 반환한다.

## 상태·외부 변화

현재 저장본의 바이트만 사용하며 답변·수정안과 결과를 저장하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../09-feedback_report/design.md](../../09-feedback_report/design.md) | 한 번의 대조 결과·의견과 전체 출처 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../08-feedback/design.md](../../08-feedback/design.md) | 원문·항목·발행 버전·현재 판정과 정규 JSON | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../14-preview/design.md](../../14-preview/design.md) | 한 번의 후보 계산과 영향 확인 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../01-draftchoice/design.md](../01-draftchoice/design.md) | 원문과 대조해 선택한 의견과 처리 의도 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../10-draft_corrections/design.md](../10-draft_corrections/design.md) | 선택한 검수 의견으로 표준 수정안 한 개를 만든다. | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../04-_targets/design.md](../04-_targets/design.md) | 현재 판의 의견을 범위와 지적으로 색인한다. | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../02-choiceorigin/design.md](../02-choiceorigin/design.md) | 선택한 의견과 근거 자료의 출처 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../03-feedbackpreview/design.md](../03-feedbackpreview/design.md) | 출처가 보존된 검수 답변의 미리보기 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../12-_sources/design.md](../12-_sources/design.md) | 선택 의견과 원본 보고서의 파일·행을 대조한다. | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |

## 상세 동작

1. changes를 생략하면 빈 튜플로 둔다. 같은 입력으로 표준 초안을 만들고 정규 바이트를 한 번 미리 본다.
2. 판의 대상별로 선택한 의견의 파일 순번을 원래 파일명과 지문으로 변환한다. 모든 중복 출처와 행 번호를 유지하며 전체 서로 다른 의견 수에서 채택한 한 건을 빼 대안 수를 계산한다. 지문이 없으면 거부한다. 원래 화면의 선택 문구를 사용하며 자유 답변은 ‘직접 답변’으로 표시한다.
3. 같은 판과 선택 순서로 출처를 미리보기에 연결한다. 실제 파일을 재조회하거나 기록하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| preview_feedback-1 출처 | 같은 의견을 중복 제출, 서로 다른 메모도 제출 | 한 선택의 모든 출처와 다른 의견 수가 유지된다. | 집계와 미리보기 간 대응을 확인한다. |
| preview_feedback-2 실패 | 일괄 처리 중 한 건의 유효하지 않은 근거 | 후보 전체 거부 | 파일과 저장 상태의 지문을 대조한다. |
