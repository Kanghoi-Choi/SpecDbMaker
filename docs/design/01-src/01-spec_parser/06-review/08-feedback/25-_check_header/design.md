# spec_parser.review.feedback._check_header 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.feedback._check_header`
- 구현 위치: [../../../../../../../src/spec_parser/review/feedback.py](../../../../../../../src/spec_parser/review/feedback.py)
- 동작: 구형 형식을 구분하고 최상위 객체를 검사한다.
- 호출 형태: 모듈의 일반 함수
- 실행 형태: 동기 호출

## 참조 계약

- [../design.md](../design.md)의 ‘답변 파일과 파일 판정표’의 최상위 형식과 오류 순서를 따른다.
- [../../../01-types/01-jsonvalue/design.md](../../../01-types/01-jsonvalue/design.md)의 JSON 값 범위와 문자열 키를 따른다.
- [../03-feedbackproblem/design.md](../03-feedbackproblem/design.md)의 파일 제외 코드와 초기 위치를 담는다.
- [../24-_first_field/design.md](../24-_first_field/design.md)의 문제 필드 하나를 정한다.

## 사용 조건과 보장

- 사용 전 조건: JSON 해석이 끝났다.
- 정상 완료 시 보장: 버전과 최상위 형식이 맞아야 출발 목록 조사로 넘어간다.
- 실패 시 보장: 계약에 없는 예외는 그대로 전달한다. 입력과 외부 자료를 변경하지 않는다.
- 호출자 책임: 문제가 있으면 범위·목록 ID·행 수를 신뢰하지 않는다.

## 호출 정의

```python
def _check_header(value: JsonValue) -> FeedbackProblem | None:
```

암묵적인 수신 객체가 없다. 모든 인자는 위치 또는 이름으로 한 번씩 전달한다. 기본값과 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미 | 제약 |
| --- | --- | --- | --- | --- |
| `value` | `JsonValue` | 위치 또는 이름 | 입력 최상위 값 | 배열·스칼라도 검사한다. |

## 반환값

`FeedbackProblem | None`을 반환한다. 정상이면 `None`, 실패는 행 번호 없는 `LEGACY` 또는 `FORMAT`이다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../design.md](../design.md) | ‘답변 파일과 파일 판정표’의 최상위 형식과 오류 순서를 따른다. | 공통 계약과 필요한 상수 확정 | 함수 구현 전 |
| [../../../01-types/01-jsonvalue/design.md](../../../01-types/01-jsonvalue/design.md) | JSON 값 범위와 문자열 키를 따른다. | 값 계약과 선언 준비 | 함수 구현 전 |
| [../03-feedbackproblem/design.md](../03-feedbackproblem/design.md) | 파일 제외 코드와 초기 위치를 담는다. | 값 계약과 선언 준비 | 함수 구현 전 |
| [../24-_first_field/design.md](../24-_first_field/design.md) | 문제 필드 하나를 정한다. | 호출 계약 확정, 연결할 때 해당 구현 검증 통과 | 호출부 구현 전, 연결 검증 전 |

## 상세 동작

1. 객체가 아니면 필드 없이 `FORMAT`을 반환한다. `format`이 `spec-unread-feedback-1`이면 다른 키보다 먼저 `LEGACY`와 `format`을 반환한다.
2. `format`은 `_FORMAT`, `scope`는 세 문자열 중 하나, `bundle`은 비어 있지 않은 문자열, `entries`는 배열인지 각각 확인한다.
3. 필드 선택 함수에 원본 객체와 네 결과를 전달한다. 문제가 있으면 `FORMAT`과 해당 키를 반환한다. 없으면 `None`이다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| F25-1 최우선 | 구형 형식만 있고 다른 키 없음 | 누락 오류보다 `LEGACY`가 우선한다. | 코드와 필드명을 검사한다. |
| F25-2 값 경계 | 빈 목록 ID, 빈 행 배열과 유효한 목록 ID | 앞의 파일만 `FORMAT`이다. | 행 수를 계산하기 전 결과를 확인한다. |
