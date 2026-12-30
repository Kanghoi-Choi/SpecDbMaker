# spec_parser.review.feedback._check_rows 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.feedback._check_rows`
- 구현 위치: [../../../../../../../src/spec_parser/review/feedback.py](../../../../../../../src/spec_parser/review/feedback.py)
- 동작: 행 수 상한부터 검사하고 각 행이 통과했을 때만 파일의 전체 행을 확정한다.
- 호출 형태: 모듈의 일반 함수
- 실행 형태: 동기 호출

## 참조 계약

- [../design.md](../design.md)의 ‘답변 파일과 파일 판정표’의 행별 검사와 ‘결과 형식’의 오류 위치를 사용한다.
- [../03-feedbackproblem/design.md](../03-feedbackproblem/design.md)의 파일 제외 코드와 초기 위치를 담는다.
- [../13-_origin/design.md](../13-_origin/design.md)의 허용 행 수와 출발 항목을 사용한다.
- [../14-_entry/design.md](../14-_entry/design.md)의 성공한 행을 순서대로 모은다.
- [../10-_check_entry/design.md](../10-_check_entry/design.md)의 한 행과 이미 본 키를 전달한다.

## 사용 조건과 보장

- 사용 전 조건: 최상위 형식과 출발 목록이 확정됐다.
- 정상 완료 시 보장: 성공하면 원래 순서와 수가 그대로다.
- 실패 시 보장: 첫 문제를 반환하고 앞선 정상 행을 외부에 전달하지 않는다.
- 호출자 책임: 반환 타입을 구분하고 빈 튜플을 정상 결과로 처리한다.

## 호출 정의

```python
def _check_rows(
    number: int,
    scope: Literal["edition", "cells", "source"],
    entries: list[JsonValue],
    origin: _Origin,
) -> tuple[_Entry, ...] | FeedbackProblem:
```

암묵적인 수신 객체가 없다. 모든 인자는 위치 또는 이름으로 한 번씩 전달한다. 기본값과 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미 | 제약 |
| --- | --- | --- | --- | --- |
| `number` | `int` | 위치 또는 이름 | 입력 파일 순번 | 1부터 센다. 같은 파일도 지정한 순번을 사용한다. |
| `scope` | `Literal["edition", "cells", "source"]` | 위치 또는 이름 | 출발 화면 범위 | 최상위 검사를 통과한 값이다. |
| `entries` | `list[JsonValue]` | 위치 또는 이름 | 파일의 입력 행 | 비어 있을 수 있다. |
| `origin` | `_Origin` | 위치 또는 이름 | 확정한 출발 목록 | 같은 범위와 목록 ID로 찾은 결과다. |

## 반환값

`tuple[_Entry, ...] | FeedbackProblem`을 반환한다. 모두 유효한 경우에만 행 튜플이다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../design.md](../design.md) | ‘답변 파일과 파일 판정표’의 행별 검사와 ‘결과 형식’의 오류 위치를 사용한다. | 공통 계약과 필요한 상수 확정 | 함수 구현 전 |
| [../03-feedbackproblem/design.md](../03-feedbackproblem/design.md) | 파일 제외 코드와 초기 위치를 담는다. | 값 계약과 선언 준비 | 함수 구현 전 |
| [../13-_origin/design.md](../13-_origin/design.md) | 허용 행 수와 출발 항목을 사용한다. | 값 계약과 선언 준비 | 함수 구현 전 |
| [../14-_entry/design.md](../14-_entry/design.md) | 성공한 행을 순서대로 모은다. | 값 계약과 선언 준비 | 함수 구현 전 |
| [../10-_check_entry/design.md](../10-_check_entry/design.md) | 한 행과 이미 본 키를 전달한다. | 호출 계약 확정, 연결할 때 해당 구현 검증 통과 | 호출부 구현 전, 연결 검증 전 |

## 상세 동작

1. 행 수가 출발 목록 항목 수를 넘으면 행 번호 없이 `ENTRY_LIMIT`과 `entries`를 반환한다.
2. 빈 키 집합과 결과 배열을 만든다. 1부터 번호를 붙여 행 검사에 파일 순번·범위·행 번호·값·출발 목록·앞선 키를 전달한다. 첫 문제에서 즉시 중단하고 오류만 반환한다.
3. 통과한 항목의 `(slug, id)`를 집합에 넣고 행을 배열 끝에 추가한다. 순회가 끝나면 튜플로 반환한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| F26-1 상한 | 한 항목 목록에 잘못된 두 행 | 행 검사 전 `ENTRY_LIMIT`이다. | 행 검사 호출 횟수를 기록한다. |
| F26-2 중단 | 마지막 행 변조와 빈 배열 | 첫 입력은 오류 하나, 빈 입력은 빈 튜플이다. | 유효 행의 일부 반환이 없는지 확인한다. |
