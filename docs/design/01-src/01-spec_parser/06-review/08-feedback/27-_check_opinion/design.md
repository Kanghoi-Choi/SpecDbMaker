# spec_parser.review.feedback._check_opinion 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.feedback._check_opinion`
- 구현 위치: [../../../../../../../src/spec_parser/review/feedback.py](../../../../../../../src/spec_parser/review/feedback.py)
- 동작: 한 의견의 허용 선택지, UTF-16 길이와 빈 응답 여부를 확인한다.
- 호출 형태: 모듈의 일반 함수
- 실행 형태: 동기 호출

## 참조 계약

- [../design.md](../design.md)의 ‘답변 파일과 파일 판정표’의 행별 검사와 ‘결과 형식’의 오류 위치를 사용한다.
- [../03-feedbackproblem/design.md](../03-feedbackproblem/design.md)의 파일 제외 코드와 초기 위치를 담는다.
- [../01-publisheditem/design.md](../01-publisheditem/design.md)의 항목별 허용 코드를 사용한다.

## 사용 조건과 보장

- 사용 전 조건: 입력 문구가 올바른 유니코드 문자열이고 지적·질문 참조가 확인됐다.
- 정상 완료 시 보장: 선택·서술·메모의 원래 값을 유지한다.
- 실패 시 보장: 계약에 없는 예외는 그대로 전달한다. 입력과 외부 자료를 변경하지 않는다.
- 호출자 책임: 행이 유효하면 공백·줄바꿈을 포함한 원본 의견을 사용한다.

## 호출 정의

```python
def _check_opinion(
    row: int,
    item: PublishedItem,
    choice: str,
    text: str,
    memo: str,
) -> FeedbackProblem | None:
```

암묵적인 수신 객체가 없다. 모든 인자는 위치 또는 이름으로 한 번씩 전달한다. 기본값과 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미 | 제약 |
| --- | --- | --- | --- | --- |
| `row` | `int` | 위치 또는 이름 | 파일 내 행 번호 | 1부터 센다. |
| `item` | `PublishedItem` | 위치 또는 이름 | 발행 항목 | 현재 행의 참조 전체와 일치한다. |
| `choice` | `str` | 위치 또는 이름 | 선택한 코드 | 빈 값도 검사한다. |
| `text` | `str` | 위치 또는 이름 | 직접 쓴 답변 | 빈 값도 검사한다. |
| `memo` | `str` | 위치 또는 이름 | 메모 | 빈 값도 검사한다. |

## 반환값

`FeedbackProblem | None`을 반환한다. 문제 없으면 `None`이다. 문제가 있으면 행 번호와 해당 필드 또는 행 자체의 경로를 담는다.

## 외부 형식

[../design.md](../design.md)의 `trim()` 공백 집합과 `_MAX_UNITS`를 사용한다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../design.md](../design.md) | ‘답변 파일과 파일 판정표’의 행별 검사와 ‘결과 형식’의 오류 위치를 사용한다. | 공통 계약과 필요한 상수 확정 | 함수 구현 전 |
| [../03-feedbackproblem/design.md](../03-feedbackproblem/design.md) | 파일 제외 코드와 초기 위치를 담는다. | 값 계약과 선언 준비 | 함수 구현 전 |
| [../01-publisheditem/design.md](../01-publisheditem/design.md) | 항목별 허용 코드를 사용한다. | 값 계약과 선언 준비 | 함수 구현 전 |

## 상세 동작

1. 행 경로를 `entries[row-1]`로 잡는다. 선택이 비어 있지 않고 발행 코드가 아니면 `CHOICE`와 `.choice`를 반환한다.
2. `memo, text` 순으로 BOM 없는 `utf-16-le` 인코딩 바이트 길이가 `_MAX_UNITS`의 두 배를 넘는지 확인한다. 넘으면 `TEXT_LIMIT`과 해당 필드를 반환한다.
3. 선택이 없으면 화면과 같은 공백 집합을 양 끝에서 제거한 답변·메모가 둘 다 비었는지 본다. 둘 다 비면 `EMPTY`와 행 자체의 경로를 반환한다. 그 외에는 `None`이다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| F27-1 선택 | 판본 지적에 칸 전용 코드와 긴 메모 | `CHOICE`가 먼저다. | 문제가 된 경로를 확인한다. |
| F27-2 길이 | 보충 문자 1,000개와 한 단위 추가 | 경계는 통과하고 추가 시 `TEXT_LIMIT`이다. | 메모와 답변을 따로, 함께 바꾼다. |
| F27-3 공백 | 선택 없는 U+FEFF와 U+0085, 메모만 있는 경우 | U+FEFF만 있는 행만 `EMPTY`다. | 화면의 공백 규칙과 비교한다. |
