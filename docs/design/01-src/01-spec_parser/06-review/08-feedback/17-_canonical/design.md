# spec_parser.review.feedback._canonical 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.feedback._canonical`
- 구현 위치: [../../../../../../../src/spec_parser/review/feedback.py](../../../../../../../src/spec_parser/review/feedback.py)
- 동작: 같은 값의 비교와 지문 계산에 쓸 정규 JSON 바이트를 만든다.
- 호출 형태: 모듈의 일반 함수
- 실행 형태: 동기 호출

## 참조 계약

- [../design.md](../design.md)의 발행 지문과 정규 JSON `C`의 계약을 따른다.
- [../../../01-types/design.md](../../../01-types/design.md)의 자료형 필드를 동일 이름의 JSON 키로 변환한다.
- [../16-_as_fields/design.md](../16-_as_fields/design.md)의 얕은 사전 변환을 인코더의 기본 변환으로 전달한다.

## 사용 조건과 보장

- 사용 전 조건: 문서 전체·발행 항목·목록 계산식 또는 JSON으로 표현할 수 있는 값을 제공한다.
- 정상 완료 시 보장: 배열 순서와 수의 표현을 보존하고 객체 키 순서를 통일한다.
- 실패 시 보장: 비유한수·잘못된 문자열·표현 한계·지원하지 않는 객체의 인코더 예외를 그대로 전달한다.
- 호출자 책임: 지문이 필요하면 반환 바이트 전체의 SHA-256을 구한다.

## 호출 정의

```python
def _canonical(value: object) -> bytes:
```

암묵적인 수신 객체가 없다. 모든 인자는 위치 또는 이름으로 한 번씩 전달한다. 기본값과 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미 | 제약 |
| --- | --- | --- | --- | --- |
| `value` | `object` | 위치 또는 이름 | 정규화할 값 | JSON 값, 튜플 또는 그 안에 허용된 자료형을 포함한다. |

## 반환값

`bytes`을 반환한다. BOM과 끝 줄바꿈이 없는 UTF-8 바이트다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../design.md](../design.md) | 발행 지문과 정규 JSON `C`의 계약을 따른다. | 공통 계약과 필요한 상수 확정 | 함수 구현 전 |
| [../../../01-types/design.md](../../../01-types/design.md) | 자료형 필드를 동일 이름의 JSON 키로 변환한다. | 값 계약과 선언 준비 | 함수 구현 전 |
| [../16-_as_fields/design.md](../16-_as_fields/design.md) | 얕은 사전 변환을 인코더의 기본 변환으로 전달한다. | 호출 계약 확정, 연결할 때 해당 구현 검증 통과 | 호출부 구현 전, 연결 검증 전 |

## 상세 동작

1. `json.dumps`에 `value`, `ensure_ascii=False`, `sort_keys=True`, `separators=(",", ":")`, `allow_nan=False`, `default=_as_fields`를 전달한다.
2. 결과를 엄격한 UTF-8로 인코딩해 반환한다. 문자열을 정규화하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| F17-1 순서와 타입 | 다른 삽입 순서의 같은 사전, 배열의 1·1.0·참 | 앞의 두 사전만 바이트가 같다. | 미리 쓴 정규 JSON과 비교한다. |
| F17-2 표현 불가 | 비유한수와 단독 서로게이트 | 각각 `ValueError`, `UnicodeEncodeError`다. | 부분 바이트를 반환하지 않는지 확인한다. |
