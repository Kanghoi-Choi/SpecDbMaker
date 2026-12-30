# spec_parser.review.draft._sources 설계

상위 [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.draft._sources`
- 구현 위치: [../../../../../../../src/spec_parser/review/draft.py](../../../../../../../src/spec_parser/review/draft.py)
- 동작: 선택 의견과 원본 보고서의 파일·행을 대조한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 실행 환경을 따른다. 호출할 때 필요한 값은 아래 매개변수로 받는다.

## 참조 계약

- [../design.md](../design.md) · 사람이 선택한 검수 의견으로 한 판의 수정안 구성
- [../../09-feedback_report/design.md](../../09-feedback_report/design.md) · 한 번의 대조 결과·의견과 전체 출처
- [../../08-feedback/design.md](../../08-feedback/design.md) · 원문·항목·발행 버전·현재 판정과 정규 JSON
- [../01-draftchoice/design.md](../01-draftchoice/design.md) · 원문과 대조해 선택한 의견과 처리 의도

## 사용 조건과 보장

- 사용 전 조건: 아래 매개변수에 지정한 값과 참조 계약을 따른다.
- 정상 완료 시 보장: 대조된 출처만 의견의 원래 순서로 넘긴다.
- 실패 시 보장: 입력·선택·변경 오류는 INVALID_CORRECTION의 경로와 사유를, 버전 차이는 STALE_SNAPSHOT을 전달한다. 부분 초안·게시·실제 승인은 없다.
- 호출자 책임: 검사에 실패한 중간 값을 결과에 포함하지 않는다.

## 호출 정의

```python
def _sources(
    report: FeedbackReport,
    target: FeedbackTarget,
    choice: DraftChoice,
) -> tuple[tuple[str, str, int], ...]:
```

암묵적으로 전달되는 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `report` | `FeedbackReport` | 위치 또는 이름 | 동일한 실행에서 대조한 의견 보고서 |
| `target` | `FeedbackTarget` | 위치 또는 이름 | 요청한 판·범위·지적에 대응한 대조 항목 |
| `choice` | `DraftChoice` | 위치 또는 이름 | 사람이 직접 지정한 의견과 처리 근거 |

## 반환값

`tuple[tuple[str, str, int], ...]` · 파일명, SHA-256, 1부터 센 행 번호의 튜플이다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../09-feedback_report/design.md](../../09-feedback_report/design.md) | 한 번의 대조 결과·의견과 전체 출처 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../08-feedback/design.md](../../08-feedback/design.md) | 원문·항목·발행 버전·현재 판정과 정규 JSON | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../01-draftchoice/design.md](../01-draftchoice/design.md) | 원문과 대조해 선택한 의견과 처리 의도 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |

## 상세 동작

1. 출처 순서를 확인한다. 파일·행 번호는 각각 1부터 실제 크기 안의 정수만 허용한다.
2. 해당 번호와 파일의 번호·범위·행 수·정상 여부와 지문을 확인한다. 실제 행의 번호·발행 항목·현재 근거·의견과 메모를 요청과 대조한다.
3. 중복 번호나 불일치가 있으면 SOURCE_MISMATCH로 거부한다. 정상 파일만 이름과 지문, 행을 원래 순서로 돌려준다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _sources-1 경계 | 논리값·실수·0·범위 밖 번호 | 출처로 인정하지 않는다. | 실제 번호와 각 변조를 비교한다. |
| _sources-2 행 | 다른 판의 같은 지적이나 파일 순서 변조 | 불일치로 거부한다. | 원본 파일·행 및 출처 목록을 교차한다. |
