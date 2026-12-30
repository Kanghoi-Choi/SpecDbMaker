# spec_parser.review.feedback_report._target 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.feedback_report._target`
- 구현 위치: [../../../../../../../src/spec_parser/review/feedback_report.py](../../../../../../../src/spec_parser/review/feedback_report.py)
- 동작: 같은 원문 항목을 가리키는 행들의 발행 값과 현재 판정을 확인하고 의견과 표시를 연결한다.
- 호출 형태: 모듈의 일반 함수
- 실행 형태: 동기 호출

## 참조 계약

- [../design.md](../design.md)의 ‘항목별 표시’에서 원래 판정과 집계한 의견을 분리한다.
- [../../08-feedback/05-feedbackmatch/design.md](../../08-feedback/05-feedbackmatch/design.md)의 사용자가 선택한 코드와 원래 서술을 읽는다.
- [../02-feedbacktarget/design.md](../02-feedbacktarget/design.md)의 고유 대상 하나를 만든다.
- [../06-_opinions/design.md](../06-_opinions/design.md)의 모든 출처를 고유 의견으로 정리한다.
- [../07-_flags/design.md](../07-_flags/design.md)의 해당 대상의 표시를 결정한다.
- [../../08-feedback/17-_canonical/design.md](../../08-feedback/17-_canonical/design.md)의 별개 객체인 발행 항목의 정규 바이트를 비교한다.

## 사용 조건과 보장

- 사용 전 조건: 같은 범위·판본·항목 ID에 속하는 유효 행을 받는다.
- 정상 완료 시 보장: 어느 의견도 우선하지 않고 같은 대상의 현재 상태는 한 번만 보유한다.
- 실패 시 보장: 발행 항목, 현재 판정·사유 또는 근거가 다르면 `ValueError`를 발생시킨다. 입력은 유지한다.
- 호출자 책임: 다른 판본이나 다른 호출의 결과를 묶지 않는다.

## 호출 정의

```python
def _target(
    scope: Literal["edition", "cells", "source"],
    rows: list[tuple[int, FeedbackMatch]],
) -> FeedbackTarget:
```

암묵적인 수신 객체가 없다. 모든 인자는 위치 또는 이름으로 한 번씩 전달한다. 기본값과 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미 | 제약 |
| --- | --- | --- | --- | --- |
| `scope` | `Literal["edition", "cells", "source"]` | 위치 또는 이름 | 출발 화면의 범위 | 파일 대조를 통과한 범위다. |
| `rows` | `list[tuple[int, FeedbackMatch]]` | 위치 또는 이름 | 파일 순번과 해당 입력 행 | 한 대상의 행을 입력 순서대로 한 개 이상 제공한다. |

## 반환값

`FeedbackTarget`을 반환한다. 같은 대상을 참조한 행 전체의 고유 의견과 현재 판정을 담는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../design.md](../design.md) | ‘항목별 표시’에서 원래 판정과 집계한 의견을 분리한다. | 공통 계약과 필요한 상수 확정 | 함수 구현 전 |
| [../../08-feedback/05-feedbackmatch/design.md](../../08-feedback/05-feedbackmatch/design.md) | 사용자가 선택한 코드와 원래 서술을 읽는다. | 값 계약과 선언 준비 | 함수 구현 전 |
| [../02-feedbacktarget/design.md](../02-feedbacktarget/design.md) | 고유 대상 하나를 만든다. | 값 계약과 선언 준비 | 함수 구현 전 |
| [../06-_opinions/design.md](../06-_opinions/design.md) | 모든 출처를 고유 의견으로 정리한다. | 호출 계약 확정, 연결할 때 해당 구현 검증 통과 | 호출부 구현 전, 연결 검증 전 |
| [../07-_flags/design.md](../07-_flags/design.md) | 해당 대상의 표시를 결정한다. | 호출 계약 확정, 연결할 때 해당 구현 검증 통과 | 호출부 구현 전, 연결 검증 전 |
| [../../08-feedback/17-_canonical/design.md](../../08-feedback/17-_canonical/design.md) | 별개 객체인 발행 항목의 정규 바이트를 비교한다. | 호출 계약 확정, 연결할 때 해당 구현 검증 통과 | 호출부 구현 전, 연결 검증 전 |

## 상세 동작

1. 첫 행의 `item, status, reasons, current`를 기준으로 둔다. 각 행의 `item`이 같은 객체가 아니면 두 발행 항목을 정규 JSON 바이트로 비교한다. 한 곳이라도 다르면 `ValueError`로 중단한다. 현재 판정·사유·근거가 다를 때도 같은 예외로 중단한다. 의견 세 문구는 이 비교에서 뺀다.
2. 그룹의 전체 행으로 서로 다른 의견들을 구한다. 범위와 확인한 현재 상태, 의견들로 표시를 결정한다.
3. 범위, 공통 값 네 개, 의견들, 표시를 선언 순서로 전달해 반환한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| F08-1 다른 의견 | 한 칸의 서로 다른 선택 두 개 | 항목 하나에 두 의견과 한 충돌 표시가 있다. | 입력 순서를 바꾸어 비교한다. |
| F08-2 모순 | 같은 키에 현재 버전 또는 발행 문구가 다른 결과를 혼합 | `ValueError`다. | 문구·버전·사유를 각각 바꾸고 부분 결과가 없는지 확인한다. |
| F08-3 숫자 표현 | 좌표가 60.0과 60인 두 발행 항목 | 정규 바이트가 달라 `ValueError`다. | 같은 정규 값의 별개 객체와 비교한다. |
