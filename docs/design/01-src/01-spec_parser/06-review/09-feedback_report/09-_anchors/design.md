# spec_parser.review.feedback_report._anchors 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.feedback_report._anchors`
- 구현 위치: [../../../../../../../src/spec_parser/review/feedback_report.py](../../../../../../../src/spec_parser/review/feedback_report.py)
- 동작: 하나의 대상에 대해 명시된 지적과 소유 객체를 판본 안에서 찾는다.
- 호출 형태: 모듈의 일반 함수
- 실행 형태: 동기 호출

## 참조 계약

- [../design.md](../design.md)의 ‘관련 항목’의 판본별 지적·객체 구분을 따른다.
- [../02-feedbacktarget/design.md](../02-feedbacktarget/design.md)의 대상별 판본·발행 값과 의견을 읽는다.
- [../../08-feedback/01-publisheditem/design.md](../../08-feedback/01-publisheditem/design.md)의 범위별 `owner`와 `targets`, 명시된 관련 지적을 읽는다.

## 사용 조건과 보장

- 사용 전 조건: 발행 시 확정한 위치와 관계가 있는 집계 대상이다.
- 정상 완료 시 보장: 답변 내용과 문구·좌표 유사성으로 새 관계를 만들지 않는다.
- 실패 시 보장: 계약에 없는 예외는 그대로 전달한다. 입력과 외부 자료를 변경하지 않는다.
- 호출자 책임: 여러 대상을 연결할 때만 같은 관계 키를 묶고 의견을 합치지 않는다.

## 호출 정의

```python
def _anchors(target: FeedbackTarget) -> set[tuple[str, str, str]]:
```

암묵적인 수신 객체가 없다. 모든 인자는 위치 또는 이름으로 한 번씩 전달한다. 기본값과 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미 | 제약 |
| --- | --- | --- | --- | --- |
| `target` | `FeedbackTarget` | 위치 또는 이름 | 항목 하나 | 세 범위 모두 가능하다. |

## 반환값

`set[tuple[str, str, str]]`을 반환한다. 종류·판본·ID 순서의 관계 키 집합이다. 독립 질문은 빈 집합일 수 있다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../design.md](../design.md) | ‘관련 항목’의 판본별 지적·객체 구분을 따른다. | 공통 계약과 필요한 상수 확정 | 함수 구현 전 |
| [../02-feedbacktarget/design.md](../02-feedbacktarget/design.md) | 대상별 판본·발행 값과 의견을 읽는다. | 값 계약과 선언 준비 | 함수 구현 전 |
| [../../08-feedback/01-publisheditem/design.md](../../08-feedback/01-publisheditem/design.md) | 범위별 `owner`와 `targets`, 명시된 관련 지적을 읽는다. | 값 계약과 선언 준비 | 함수 구현 전 |

## 상세 동작

1. 원문 참조의 `slug`를 판본으로 정한다. 원문 질문이면 `related_issue_id`, 아니면 `ref.id`가 비지 않았을 때 `issue` 키를 추가한다.
2. 판본 지적이면 `location.targets`의 각 비어 있지 않은 대상 배열 첫 값을 읽는다. 그 밖에는 `ref.owner` 하나를 읽는다.
3. 읽은 값 중 비어 있지 않은 문자열에 한해 `object` 키를 추가하고 중복을 제거한 집합을 반환한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| F09-1 소유자와 지적 | 빈 소유자에 연결된 질문과 소유자가 있는 독립 질문 | 앞은 지적 관계, 뒤는 객체 관계만 남는다. | 각 집합의 키를 비교한다. |
| F09-2 위치만 있음 | 대상 ID 없이 같은 쪽에 지적 두 개 | 각각 다른 지적 키만 있다. | 좌표가 같아도 객체 관계가 추가되지 않는지 확인한다. |
