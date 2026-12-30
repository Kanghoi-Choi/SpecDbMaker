# spec_parser.review.feedback_report._opinion_kind 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.feedback_report._opinion_kind`
- 구현 위치: [../../../../../../../src/spec_parser/review/feedback_report.py](../../../../../../../src/spec_parser/review/feedback_report.py)
- 동작: 허용된 선택 코드와 직접 쓴 답변을 보고 의견 종류 하나를 결정한다.
- 호출 형태: 모듈의 일반 함수
- 실행 형태: 동기 호출

## 참조 계약

- [../design.md](../design.md)의 ‘대상과 의견 구분’의 정확한 문자열 비교와 선택 해석을 따른다.
- [../../08-feedback/05-feedbackmatch/design.md](../../08-feedback/05-feedbackmatch/design.md)의 사용자가 선택한 코드와 원래 서술을 읽는다.
- [../../08-feedback/27-_check_opinion/design.md](../../08-feedback/27-_check_opinion/design.md)의 보류와 화면 공백의 정의만 공유한다.

## 사용 조건과 보장

- 사용 전 조건: 해당 선택과 직접 입력이 파일 대조를 통과했다.
- 정상 완료 시 보장: 메모의 내용·작성자·시각에 의존하지 않는다.
- 실패 시 보장: 계약에 없는 예외는 그대로 전달한다. 입력과 외부 자료를 변경하지 않는다.
- 호출자 책임: 선택과 서술의 의미가 일치하는지는 사람이 판단한다.

## 호출 정의

```python
def _opinion_kind(choice: str, text: str) -> Literal["hold", "compare", "note", "direct", "same", "change"]:
```

암묵적인 수신 객체가 없다. 모든 인자는 위치 또는 이름으로 한 번씩 전달한다. 기본값과 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미 | 제약 |
| --- | --- | --- | --- | --- |
| `choice` | `str` | 위치 또는 이름 | 선택한 코드 | 선택이 없으면 빈 문자열이다. |
| `text` | `str` | 위치 또는 이름 | 직접 답변 | 메모만 작성한 경우 공백뿐일 수 있다. |

## 반환값

`Literal["hold", "compare", "note", "direct", "same", "change"]`을 반환한다. 표에 정한 여섯 문자열 중 하나다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../design.md](../design.md) | ‘대상과 의견 구분’의 정확한 문자열 비교와 선택 해석을 따른다. | 공통 계약과 필요한 상수 확정 | 함수 구현 전 |
| [../../08-feedback/05-feedbackmatch/design.md](../../08-feedback/05-feedbackmatch/design.md) | 사용자가 선택한 코드와 원래 서술을 읽는다. | 값 계약과 선언 준비 | 함수 구현 전 |
| [../../08-feedback/27-_check_opinion/design.md](../../08-feedback/27-_check_opinion/design.md) | 보류와 화면 공백의 정의만 공유한다. | 값 계약과 선언 준비 | 함수 구현 전 |

## 상세 동작

1. `hold, compare`는 해당 선택을 그대로 반환한다. 서술을 먼저 검사하지 않는다.
2. 선택이 없으면 화면의 `trim()`과 같은 공백 집합으로 답변 양끝을 검사해 내용이 남을 때 `direct`, 아니면 `note`를 반환한다. 원문 자체는 변경하지 않는다.
3. `same`이면 `same`, 그 외에는 `change`를 반환한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| F05-1 보류 | 보류 선택과 구체적인 서술 | `hold`를 유지한다. | 서술 유무를 바꿔 비교한다. |
| F05-2 직접 답변 | 선택 없이 U+FEFF만 있거나 U+0085만 있는 답변 | 각각 `note`, `direct`다. | 화면 허용 공백과 대조한다. |
| F05-3 선택지 | `compare, same, change, join` | 차례로 `compare, same, change, change`다. | 허용된 각 코드의 결과를 확인한다. |
