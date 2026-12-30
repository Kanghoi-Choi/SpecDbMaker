# spec_parser.review.feedback._unique_object 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.feedback._unique_object`
- 구현 위치: [../../../../../../../src/spec_parser/review/feedback.py](../../../../../../../src/spec_parser/review/feedback.py)
- 동작: JSON 객체 하나의 키 중복을 검출한다.
- 호출 형태: 모듈의 일반 함수
- 실행 형태: 동기 호출

## 참조 계약

- [../design.md](../design.md)의 ‘답변 파일과 파일 판정표’에서 인코딩과 JSON 검사를 적용한다.
- [../../../01-types/01-jsonvalue/design.md](../../../01-types/01-jsonvalue/design.md)의 JSON 값 범위와 문자열 키를 따른다.

## 사용 조건과 보장

- 사용 전 조건: JSON 해석기가 같은 객체에 속한 키·값 쌍을 순서대로 전달한다.
- 정상 완료 시 보장: 유일한 문자열 키만 사전에 넣는다.
- 실패 시 보장: 같은 키의 두 번째 등장에 `ValueError`를 발생시킨다. 불완전한 객체를 돌려주지 않는다.
- 호출자 책임: `json.loads`의 `object_pairs_hook`으로 등록해 모든 깊이에 적용한다.

## 호출 정의

```python
def _unique_object(pairs: list[tuple[str, JsonValue]]) -> dict[str, JsonValue]:
```

암묵적인 수신 객체가 없다. 모든 인자는 위치 또는 이름으로 한 번씩 전달한다. 기본값과 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미 | 제약 |
| --- | --- | --- | --- | --- |
| `pairs` | `list[tuple[str, JsonValue]]` | 위치 또는 이름 | 한 객체의 키·값 순서 | 빈 객체는 빈 목록이며 키는 이스케이프 해석을 마친 문자열이다. |

## 반환값

`dict[str, JsonValue]`을 반환한다. 중복이 없다면 주어진 순서와 값을 유지한다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../design.md](../design.md) | ‘답변 파일과 파일 판정표’에서 인코딩과 JSON 검사를 적용한다. | 공통 계약과 필요한 상수 확정 | 함수 구현 전 |
| [../../../01-types/01-jsonvalue/design.md](../../../01-types/01-jsonvalue/design.md) | JSON 값 범위와 문자열 키를 따른다. | 값 계약과 선언 준비 | 함수 구현 전 |

## 상세 동작

1. 빈 사전을 준비한다. 쌍마다 키가 이미 있으면 값의 일치 여부와 무관하게 `ValueError`로 중단한다.
2. 그렇지 않으면 값을 추가한다. 끝까지 성공한 사전을 반환한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| F22-1 중복 | 같은 이름과 같은 값의 쌍 두 개 | 두 번째에서 예외가 발생한다. | 일반 이름과 이스케이프된 같은 이름도 대조한다. |
| F22-2 빈 값 | 빈 배열과 빈 키 하나 | 각각 빈 사전과 빈 키를 보존한 사전이다. | 인자 불변도 확인한다. |
