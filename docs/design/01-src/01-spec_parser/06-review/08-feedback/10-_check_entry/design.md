# spec_parser.review.feedback._check_entry 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.feedback._check_entry`
- 구현 위치: [../../../../../../../src/spec_parser/review/feedback.py](../../../../../../../src/spec_parser/review/feedback.py)
- 동작: 행 형식·목록 소속·참조 전체와 중복 여부를 검사하고 유효한 의견을 발행 항목에 연결한다.
- 호출 형태: 모듈의 일반 함수
- 실행 형태: 동기 호출

## 참조 계약

- [../design.md](../design.md)의 ‘답변 파일과 파일 판정표’의 행별 검사와 ‘결과 형식’의 오류 위치를 사용한다.
- [../../../01-types/01-jsonvalue/design.md](../../../01-types/01-jsonvalue/design.md)의 JSON 값 범위와 문자열 키를 따른다.
- [../03-feedbackproblem/design.md](../03-feedbackproblem/design.md)의 파일 제외 코드와 초기 위치를 담는다.
- [../13-_origin/design.md](../13-_origin/design.md)의 해당 목록에서만 원문 항목을 조회한다.
- [../14-_entry/design.md](../14-_entry/design.md)의 형식과 값이 검증된 행을 만든다.
- [../24-_first_field/design.md](../24-_first_field/design.md)의 누락·추가·값 오류를 구분한다.
- [../27-_check_opinion/design.md](../27-_check_opinion/design.md)의 의견 내용을 검사한다.
- [../31-_entry_field/design.md](../31-_entry_field/design.md)의 행과 조회에 필요한 키의 오류 경로를 고른다.

## 사용 조건과 보장

- 사용 전 조건: 파일의 목록·행 수를 확인하고 앞 행의 키만 기록했다.
- 정상 완료 시 보장: 통과한 한 행에 출발 목록의 항목을 연결한다.
- 실패 시 보장: 규약 위반은 첫 `FeedbackProblem`으로 반환한다. 키 집합과 입력을 변경하지 않는다.
- 호출자 책임: 성공한 경우에만 키를 기록한다. 오류가 있으면 파일 전체를 제외한다.

## 호출 정의

```python
def _check_entry(
    number: int,
    scope: Literal["edition", "cells", "source"],
    row: int,
    value: JsonValue,
    origin: _Origin,
    seen: set[tuple[str, str]],
) -> _Entry | FeedbackProblem:
```

암묵적인 수신 객체가 없다. 모든 인자는 위치 또는 이름으로 한 번씩 전달한다. 기본값과 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미 | 제약 |
| --- | --- | --- | --- | --- |
| `number` | `int` | 위치 또는 이름 | 입력 파일 순번 | 1부터 센다. 같은 파일도 지정한 순번을 사용한다. |
| `scope` | `Literal["edition", "cells", "source"]` | 위치 또는 이름 | 출발 화면 범위 | 최상위 검사를 통과한 값이다. |
| `row` | `int` | 위치 또는 이름 | 파일 내 행 번호 | 1부터 센다. |
| `value` | `JsonValue` | 위치 또는 이름 | 현재 행 | 잘못된 비객체도 검사한다. |
| `origin` | `_Origin` | 위치 또는 이름 | 확정한 출발 목록 | 같은 범위와 목록 ID로 찾은 결과다. |
| `seen` | `set[tuple[str, str]]` | 위치 또는 이름 | 앞 행의 판본·항목 키들 | 같은 파일에서 통과한 키만 포함한다. |

## 반환값

`_Entry | FeedbackProblem`을 반환한다. 통과한 행 또는 `entries[row-1]`에서 시작하는 문제 위치를 가진 첫 오류다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../design.md](../design.md) | ‘답변 파일과 파일 판정표’의 행별 검사와 ‘결과 형식’의 오류 위치를 사용한다. | 공통 계약과 필요한 상수 확정 | 함수 구현 전 |
| [../../../01-types/01-jsonvalue/design.md](../../../01-types/01-jsonvalue/design.md) | JSON 값 범위와 문자열 키를 따른다. | 값 계약과 선언 준비 | 함수 구현 전 |
| [../03-feedbackproblem/design.md](../03-feedbackproblem/design.md) | 파일 제외 코드와 초기 위치를 담는다. | 값 계약과 선언 준비 | 함수 구현 전 |
| [../13-_origin/design.md](../13-_origin/design.md) | 해당 목록에서만 원문 항목을 조회한다. | 값 계약과 선언 준비 | 함수 구현 전 |
| [../14-_entry/design.md](../14-_entry/design.md) | 형식과 값이 검증된 행을 만든다. | 값 계약과 선언 준비 | 함수 구현 전 |
| [../24-_first_field/design.md](../24-_first_field/design.md) | 누락·추가·값 오류를 구분한다. | 호출 계약 확정, 연결할 때 해당 구현 검증 통과 | 호출부 구현 전, 연결 검증 전 |
| [../27-_check_opinion/design.md](../27-_check_opinion/design.md) | 의견 내용을 검사한다. | 호출 계약 확정, 연결할 때 해당 구현 검증 통과 | 호출부 구현 전, 연결 검증 전 |
| [../31-_entry_field/design.md](../31-_entry_field/design.md) | 행과 조회에 필요한 키의 오류 경로를 고른다. | 호출 계약 확정, 연결할 때 해당 구현 검증 통과 | 호출부 구현 전, 연결 검증 전 |

## 상세 동작

1. 행이 객체가 아니면 행 자체를 `ENTRY`로 반환한다. 객체이면 행 필드 검사 함수에 전달한다. 오류 필드가 있으면 행 경로에 마침표와 해당 경로를 이어 `ENTRY`로 반환한다.
2. 출발 목록에서 `(slug, id)`로 찾지 못하면 `REFERENCE`와 `.ref`를 반환한다. 찾았다면 발행 참조의 모든 키마다 실제 타입이 동일하고 값이 같은지 확인한다. 필드 선택 함수로 누락·추가·값 오류를 골라 `REFERENCE`와 `.ref.키`를 반환한다.
3. 이미 검사한 키이면 `DUPLICATE`와 `.ref`를 반환한다. 이어 의견 검사 함수에 행 번호·항목·선택·답변·메모를 전달한다. 문제가 있으면 그것을 반환한다.
4. 통과한 경우 입력 순번, 행 번호, 범위, 확인한 항목, 세 문구 순으로 `_Entry`를 생성해 반환한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| F10-1 형식 | 잘못된 값과 `ref.id` 누락, 추가 필드 | 누락된 `ref.id`부터 알린다. | 키 순서를 바꾼다. |
| F10-2 타입 | 행 번호 1을 참 또는 실수로 바꿈 | `REFERENCE`이고 변경한 키를 가리킨다. | 선택지도 잘못된 행과 대조한다. |
| F10-3 중복 | 앞서 통과한 키에 다른 선택과 긴 답변 | `DUPLICATE`로 거절한다. | 파일 사이에는 집합을 공유하지 않는지 확인한다. |
