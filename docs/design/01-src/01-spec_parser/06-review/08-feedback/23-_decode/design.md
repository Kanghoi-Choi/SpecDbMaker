# spec_parser.review.feedback._decode 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.feedback._decode`
- 구현 위치: [../../../../../../../src/spec_parser/review/feedback.py](../../../../../../../src/spec_parser/review/feedback.py)
- 동작: 크기를 확인한 바이트를 엄격한 UTF-8과 중복 없는 JSON으로 읽는다.
- 호출 형태: 모듈의 일반 함수
- 실행 형태: 동기 호출

## 참조 계약

- [../design.md](../design.md)의 ‘답변 파일과 파일 판정표’에서 인코딩과 JSON 검사를 적용한다.
- [../../../01-types/01-jsonvalue/design.md](../../../01-types/01-jsonvalue/design.md)의 JSON 값 범위와 문자열 키를 따른다.
- [../03-feedbackproblem/design.md](../03-feedbackproblem/design.md)의 파일 제외 코드와 초기 위치를 담는다.
- [../22-_unique_object/design.md](../22-_unique_object/design.md)의 중복 키를 발견하면 `ValueError`로 중단한다.
- [../17-_canonical/design.md](../17-_canonical/design.md)의 문자열과 비유한수의 표현 가능성을 검사한다.

## 사용 조건과 보장

- 사용 전 조건: 입력 바이트 전체가 파일당 허용 크기 이하다.
- 정상 완료 시 보장: 해석한 JSON 값 또는 최초 해석 실패를 제공한다.
- 실패 시 보장: 디코딩·문법·값 표현 오류만 파일 문제로 바꾼다. 입력 바이트는 바꾸지 않는다.
- 호출자 책임: 해석 실패를 정상 JSON `null`과 구분하고 파일 지문은 원래 바이트로 기록한다.

## 호출 정의

```python
def _decode(raw: bytes) -> JsonValue | FeedbackProblem:
```

암묵적인 수신 객체가 없다. 모든 인자는 위치 또는 이름으로 한 번씩 전달한다. 기본값과 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미 | 제약 |
| --- | --- | --- | --- | --- |
| `raw` | `bytes` | 위치 또는 이름 | 파일 전체 | BOM을 포함할 수 있으며 길이가 0이어도 해석을 시도한다. |

## 반환값

`JsonValue | FeedbackProblem`을 반환한다. 정상 값의 타입과 문자열을 보존한다. 해석 오류의 행·필드는 `None`이다.

## 외부 형식

[../design.md](../design.md)의 파일 판정표 3·4를 차례로 적용한다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../design.md](../design.md) | ‘답변 파일과 파일 판정표’에서 인코딩과 JSON 검사를 적용한다. | 공통 계약과 필요한 상수 확정 | 함수 구현 전 |
| [../../../01-types/01-jsonvalue/design.md](../../../01-types/01-jsonvalue/design.md) | JSON 값 범위와 문자열 키를 따른다. | 값 계약과 선언 준비 | 함수 구현 전 |
| [../03-feedbackproblem/design.md](../03-feedbackproblem/design.md) | 파일 제외 코드와 초기 위치를 담는다. | 값 계약과 선언 준비 | 함수 구현 전 |
| [../22-_unique_object/design.md](../22-_unique_object/design.md) | 중복 키를 발견하면 `ValueError`로 중단한다. | 호출 계약 확정, 연결할 때 해당 구현 검증 통과 | 호출부 구현 전, 연결 검증 전 |
| [../17-_canonical/design.md](../17-_canonical/design.md) | 문자열과 비유한수의 표현 가능성을 검사한다. | 호출 계약 확정, 연결할 때 해당 구현 검증 통과 | 호출부 구현 전, 연결 검증 전 |

## 상세 동작

1. `utf-8-sig`의 엄격한 디코딩으로 맨 앞 BOM을 최대 한 개 제거한다. `UnicodeDecodeError`면 `ENCODING`을 반환한다.
2. `json.loads`에 위 문자열과 중복 키 검사 함수를 전달한다. 정규 바이트로 한 번 표현해 비유한수·단독 서로게이트가 없는지 확인한다. 이 바이트를 입력 지문이나 결과로 사용하지 않는다.
3. 두 번째 단계의 `ValueError`(문자열 인코딩 오류 포함), `OverflowError`, `RecursionError`는 `JSON`으로 반환한다. 성공하면 원래 해석 값을 반환한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| F23-1 입력 시작 | 정상 BOM 한 개, 두 개, 잘못된 바이트 | 정상·`JSON`·`ENCODING`으로 구분한다. | 세 파일의 지문과 오류를 확인한다. |
| F23-2 숨은 오류 | 중첩 중복 키, `NaN`, `1e400`, 단독 서로게이트, 깊이 초과 | 모두 `JSON`이다. | 유한수와 보충 문자를 대조한다. |
