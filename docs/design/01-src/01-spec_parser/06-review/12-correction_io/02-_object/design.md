# spec_parser.review.correction_io._object 설계

상위 [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.correction_io._object`
- 구현 위치: [../../../../../../../src/spec_parser/review/correction_io.py](../../../../../../../src/spec_parser/review/correction_io.py)
- 동작: 중복 키를 허용하지 않는 JSON 객체를 구성한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 실행 환경을 따른다. 호출할 때 필요한 값은 아래 매개변수로 받는다.

## 참조 계약

- [../design.md](../design.md) · 수정안 JSON 복원과 재생성할 영역 선택

## 사용 조건과 보장

- 사용 전 조건: 아래 매개변수에 지정한 값과 참조 계약을 따른다.
- 정상 완료 시 보장: 원래 순서와 값을 가진 객체를 반환한다.
- 실패 시 보장: 중복이면 ValueError를 전달하며 상위 복원 함수에서 변환한다.
- 호출자 책임: 검사에 실패한 중간 값을 결과에 포함하지 않는다.

## 호출 정의

```python
def _object(pairs: list[tuple[str, object]]) -> dict[str, object]:
```

암묵적으로 전달되는 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `pairs` | `list[tuple[str, object]]` | 위치 또는 이름 | JSON 해석기가 전달하는 키·값의 전체 순서쌍 |

## 반환값

`dict[str, object]` · 원래 순서와 값을 가진 객체를 반환한다.

## 상세 동작

1. 키·값으로 사전을 만든다.
2. 원본 쌍 개수와 키 개수가 다르면 `ValueError`를 발생시키고 같으면 사전을 반환한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _object-1 키 | 같은 이름의 두 필드 | 값이 같아도 실패한다. | 중첩 JSON에서 예외를 확인한다. |
