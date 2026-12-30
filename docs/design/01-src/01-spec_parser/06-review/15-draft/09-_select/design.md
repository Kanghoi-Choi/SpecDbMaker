# spec_parser.review.draft._select 설계

상위 [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.draft._select`
- 구현 위치: [../../../../../../../src/spec_parser/review/draft.py](../../../../../../../src/spec_parser/review/draft.py)
- 동작: 하나의 판본에서 개별 지적을 명시한 처리로 변환한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 실행 환경을 따른다. 호출할 때 필요한 값은 아래 매개변수로 받는다.

## 참조 계약

- [../design.md](../design.md) · 사람이 선택한 검수 의견으로 한 판의 수정안 구성
- [../../09-feedback_report/design.md](../../09-feedback_report/design.md) · 한 번의 대조 결과·의견과 전체 출처
- [../../08-feedback/design.md](../../08-feedback/design.md) · 원문·항목·발행 버전·현재 판정과 정규 JSON
- [../../../01-types/42-correctionset/design.md](../../../01-types/42-correctionset/design.md) · 한 판의 다섯 필드와 변경·처리 구조
- [../../13-preview_evidence/design.md](../../13-preview_evidence/design.md) · 현재 지적과 원문 대조
- [../05-_check_choice/design.md](../05-_check_choice/design.md) · 한 의견과 처리 선택이 현재 판에서 유효한지 검사한다.
- [../06-_cell_key/design.md](../06-_cell_key/design.md) · 화면의 칸과 실제 지적의 셀 위치를 대조한다.
- [../01-draftchoice/design.md](../01-draftchoice/design.md) · 원문과 대조해 선택한 의견과 처리 의도
- [../12-_sources/design.md](../12-_sources/design.md) · 선택 의견과 원본 보고서의 파일·행을 대조한다.

## 사용 조건과 보장

- 사용 전 조건: 아래 매개변수에 지정한 값과 참조 계약을 따른다.
- 정상 완료 시 보장: 표별 빈칸 위치와 입력 순서의 처리 목록이다.
- 실패 시 보장: 입력·선택·변경 오류는 INVALID_CORRECTION의 경로와 사유를, 버전 차이는 STALE_SNAPSHOT을 전달한다. 부분 초안·게시·실제 승인은 없다.
- 호출자 책임: 검사에 실패한 중간 값을 결과에 포함하지 않는다.

## 호출 정의

```python
def _select(
    base: StoredSnapshot,
    report: FeedbackReport,
    targets: dict[tuple[str, str], FeedbackTarget],
    choices: tuple[DraftChoice, ...],
) -> tuple[dict[str, set[tuple[int, int]]], tuple[Resolution, ...]]:
```

암묵적으로 전달되는 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `base` | `StoredSnapshot` | 위치 또는 이름 | read_bundle로 확인한 현재 저장본과 원문 |
| `report` | `FeedbackReport` | 위치 또는 이름 | 동일한 실행에서 대조한 의견 보고서 |
| `targets` | `dict[tuple[str, str], FeedbackTarget]` | 위치 또는 이름 | 한 판만 선택한 항목 |
| `choices` | `tuple[DraftChoice, ...]` | 위치 또는 이름 | 입력 순서의 개별 의견과 사람의 처리 선택, 한 건 이상 |

## 반환값

`tuple[dict[str, set[tuple[int, int]]], tuple[Resolution, ...]]` · 표별 빈칸 위치와 입력 순서의 처리 목록이다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../09-feedback_report/design.md](../../09-feedback_report/design.md) | 한 번의 대조 결과·의견과 전체 출처 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../08-feedback/design.md](../../08-feedback/design.md) | 원문·항목·발행 버전·현재 판정과 정규 JSON | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../../01-types/42-correctionset/design.md](../../../01-types/42-correctionset/design.md) | 한 판의 다섯 필드와 변경·처리 구조 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../13-preview_evidence/design.md](../../13-preview_evidence/design.md) | 현재 지적과 원문 대조 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../05-_check_choice/design.md](../05-_check_choice/design.md) | 한 의견과 처리 선택이 현재 판에서 유효한지 검사한다. | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../06-_cell_key/design.md](../06-_cell_key/design.md) | 화면의 칸과 실제 지적의 셀 위치를 대조한다. | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../01-draftchoice/design.md](../01-draftchoice/design.md) | 원문과 대조해 선택한 의견과 처리 의도 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../12-_sources/design.md](../12-_sources/design.md) | 선택 의견과 원본 보고서의 파일·행을 대조한다. | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |

## 상세 동작

1. 요청한 지적과 현재 판독 문서 지문을 한 번 준비한다. 선택 입력 순으로 범위와 개별 ID를 확인한다. 질문은 대상이 아니며 없는 대상·중복된 지적은 거절한다.
2. 선택한 의견의 실제 출처에서 파일과 행을 대조한다. 각 의견과 처리 의도를 검사한다. 셀의 실제 위치를 대조하고, empty일 때만 그 표의 위치를 추가한다. 같은 칸의 재선택을 거절한다.
3. empty는 fixed 처리로 변환하고 나머지 처리는 유지한다. 이유와 근거를 그대로 보존한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _select-1 질문 | 지적과 연결된 원문 질문 | 질문 ID는 처리하지 않는다. | 직접 지적을 선택한 경우와 비교한다. |
| _select-2 중복 | 범위가 다르더라도 한 지적을 두 번 지정 | DUPLICATE | 처리의 순서를 바꾼다. |
