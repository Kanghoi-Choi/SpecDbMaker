# spec_parser.review.feedback_html._json_fields 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.feedback_html._json_fields`
- 구현 위치: [../../../../../../../src/spec_parser/review/feedback_html.py](../../../../../../../src/spec_parser/review/feedback_html.py)
- 동작: 표시 데이터 안의 dataclass를 한 수준의 이름·값 사전으로 전달한다.
- 호출 형태: 모듈의 일반 함수
- 실행 형태: 동기 호출

## 참조 계약

- [../design.md](../design.md)의 ‘표시 데이터’에 맞춰 보고서 값을 표현한다.
- [../../09-feedback_report/03-feedbackreport/design.md](../../09-feedback_report/03-feedbackreport/design.md)의 대상·관계·수치와 모든 파일을 읽는다.

## 사용 조건과 보장

- 사용 전 조건: 정해진 보고서 또는 파일 문제의 자료형 인스턴스를 JSON 인코더가 넘긴다.
- 정상 완료 시 보장: 원래 이름·값을 보존한다.
- 실패 시 보장: 지원하지 않는 객체를 전달하면 `TypeError`를 전파한다.
- 호출자 책임: 이 함수에 원본 파일이나 `Path`가 들어 있는 파일 객체 전체를 전달하지 않는다.

## 호출 정의

```python
def _json_fields(value: object) -> dict[str, object]:
```

암묵적인 수신 객체가 없다. 모든 인자는 위치 또는 이름으로 한 번씩 전달한다. 기본값과 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미 | 제약 |
| --- | --- | --- | --- | --- |
| `value` | `object` | 위치 또는 이름 | 표시할 자료형 | 대상과 중첩된 자료형 또는 파일 문제다. |

## 반환값

`dict[str, object]`을 반환한다. 필드 사전이며 중첩 값은 그대로 참조한다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../design.md](../design.md) | ‘표시 데이터’에 맞춰 보고서 값을 표현한다. | 공통 계약과 필요한 상수 확정 | 함수 구현 전 |
| [../../09-feedback_report/03-feedbackreport/design.md](../../09-feedback_report/03-feedbackreport/design.md) | 대상·관계·수치와 모든 파일을 읽는다. | 값 계약과 선언 준비 | 함수 구현 전 |

## 상세 동작

1. `fields`의 선언 순서대로 이름을 키로 사용하고 각 값을 `getattr`로 읽어 새 사전을 반환한다. 내부 값의 재귀 변환은 JSON 인코더에서 계속한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| F02-1 열람 | 여러 의견이 있는 대상 | 모든 필드가 선언 순서이며 하위 의견은 같은 객체다. | 항목과 의견을 비교한다. |
| F02-2 잘못된 타입 | 지원하지 않는 객체 | `TypeError`다. | 호출 전후 값이 바뀌지 않는지 본다. |
