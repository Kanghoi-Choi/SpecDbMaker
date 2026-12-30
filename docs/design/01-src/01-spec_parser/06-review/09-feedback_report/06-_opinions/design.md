# spec_parser.review.feedback_report._opinions 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.feedback_report._opinions`
- 구현 위치: [../../../../../../../src/spec_parser/review/feedback_report.py](../../../../../../../src/spec_parser/review/feedback_report.py)
- 동작: 세 문구가 모두 같은 의견을 한 번만 만들고 모든 입력 위치를 남긴다.
- 호출 형태: 모듈의 일반 함수
- 실행 형태: 동기 호출

## 참조 계약

- [../design.md](../design.md)의 ‘대상과 의견 구분’의 정확한 문자열 비교와 선택 해석을 따른다.
- [../../08-feedback/05-feedbackmatch/design.md](../../08-feedback/05-feedbackmatch/design.md)의 사용자가 선택한 코드와 원래 서술을 읽는다.
- [../01-feedbackopinion/design.md](../01-feedbackopinion/design.md)의 선택·답변·메모와 출처를 한 의견으로 구성한다.
- [../05-_opinion_kind/design.md](../05-_opinion_kind/design.md)의 선택과 답변을 의견 구분으로 변환한다.

## 사용 조건과 보장

- 사용 전 조건: 한 대상의 모든 행과 각 행이 속한 파일 순번을 받는다.
- 정상 완료 시 보장: 입력 행 수와 의견별 출처 수 합이 일치한다.
- 실패 시 보장: 계약에 없는 예외는 그대로 전달한다. 입력과 외부 자료를 변경하지 않는다.
- 호출자 책임: 파일 지문과 경로는 원래 보고서의 해당 파일에서 읽는다.

## 호출 정의

```python
def _opinions(rows: list[tuple[int, FeedbackMatch]]) -> tuple[FeedbackOpinion, ...]:
```

암묵적인 수신 객체가 없다. 모든 인자는 위치 또는 이름으로 한 번씩 전달한다. 기본값과 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미 | 제약 |
| --- | --- | --- | --- | --- |
| `rows` | `list[tuple[int, FeedbackMatch]]` | 위치 또는 이름 | 파일 순번과 해당 입력 행 | 한 대상의 행을 입력 순서대로 한 개 이상 제공한다. |

## 반환값

`tuple[FeedbackOpinion, ...]`을 반환한다. `(choice, text, memo)`의 오름차순으로 정렬한 의견이다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../design.md](../design.md) | ‘대상과 의견 구분’의 정확한 문자열 비교와 선택 해석을 따른다. | 공통 계약과 필요한 상수 확정 | 함수 구현 전 |
| [../../08-feedback/05-feedbackmatch/design.md](../../08-feedback/05-feedbackmatch/design.md) | 사용자가 선택한 코드와 원래 서술을 읽는다. | 값 계약과 선언 준비 | 함수 구현 전 |
| [../01-feedbackopinion/design.md](../01-feedbackopinion/design.md) | 선택·답변·메모와 출처를 한 의견으로 구성한다. | 값 계약과 선언 준비 | 함수 구현 전 |
| [../05-_opinion_kind/design.md](../05-_opinion_kind/design.md) | 선택과 답변을 의견 구분으로 변환한다. | 호출 계약 확정, 연결할 때 해당 구현 검증 통과 | 호출부 구현 전, 연결 검증 전 |

## 상세 동작

1. 빈 사전을 만든다. 입력 순서대로 `(choice, text, memo)` 키에 `(파일 순번, 행 번호)`를 추가한다. 같은 파일 경로와 같은 지문도 별개 출처다.
2. 키를 오름차순으로 순회하며 선택과 답변으로 종류를 정한다. 해당 키의 출처를 오름차순 튜플로 바꾼다.
3. 원문과 종류, 출처 튜플로 생성한 의견을 정렬한 키 순서의 튜플로 반환한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| F06-1 완전 중복 | 같은 파일을 세 번 지정 | 동일 의견 하나에 출처 3개다. | 순번과 행 번호를 확인한다. |
| F06-2 한 글자 차이 | 메모 공백, 줄바꿈, 정규화 형식만 다르게 구성 | 원문이 다른 만큼 의견이 나뉜다. | 반대 순서로 지정해 문구별 출처와 순서를 비교한다. |
