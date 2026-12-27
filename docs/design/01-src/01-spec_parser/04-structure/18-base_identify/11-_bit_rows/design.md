# spec_parser.structure.base_identify._bit_rows 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.base_identify._bit_rows`
- 구현 위치: [../../../../../../../src/spec_parser/structure/base_identify.py](../../../../../../../src/spec_parser/structure/base_identify.py)
- 동작: 비트와 설명 칸의 순서를 유지하고 이어지는 행을 연결한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다. 가시 쪽의 좌표와 거리는 포인트 단위다.

## 참조 계약

- [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md)의 `TableContent` 계약을 따른다.
- [../09-_controller_turn/design.md](../09-_controller_turn/design.md)에 따라 쪽 경계의 비트 번호와 앞뒤 문장 조각을 대조한다.
- [../10-_bit_text/design.md](../10-_bit_text/design.md)에 따라 쪽을 넘은 한 비트 설명의 문자와 매핑을 잇는다.

## 사용 조건과 보장

- 사용 전 조건: 같은 원문에서 얻은 자료를 원래 순서와 좌표로 전달한다.
- 정상 완료 시 보장: 비트 행 또는 앞 설명의 뒷부분만 이어진 두 열을 반환한다.
- 실패 시 보장: 행이나 머리, 사용한 경계가 불분명하면 None이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 근거가 부족하면 원래 자료와 지적을 유지한다.

## 호출 정의

```python
def _bit_rows(field: str, a: TableContent, b: TableContent) -> TableContent | None:
    ...
```

암묵적인 수신 객체는 없다. 매개변수는 선언 순서대로 사용하며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `field`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 직전 바이트 번호다.
- `a`
  - 타입: `TableContent`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: Bits와 Description 머리가 있는 앞 안표다.
- `b`
  - 타입: `TableContent`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 머리 없는 다음 쪽 안표다.

## 반환값

- 정확한 타입: `TableContent | None`
- 비트 행 또는 앞 설명의 뒷부분만 이어진 두 열을 반환한다.
- 행이나 머리, 사용한 경계가 불분명하면 None이다.

## 상태·외부 변화

입력과 하위 객체를 변경하지 않는다. 호출별 지역 자료만 사용하고 외부에 저장하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../09-_controller_turn/design.md](../09-_controller_turn/design.md) | 쪽 경계의 비트 번호와 앞뒤 문장 조각을 대조한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../09-_controller_turn/design.md](../09-_controller_turn/design.md) | 쪽 경계의 비트 번호와 앞뒤 문장 조각을 대조한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |
| [../10-_bit_text/design.md](../10-_bit_text/design.md) | 쪽을 넘은 한 비트 설명의 문자와 매핑을 잇는다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../10-_bit_text/design.md](../10-_bit_text/design.md) | 쪽을 넘은 한 비트 설명의 문자와 매핑을 잇는다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |

## 상세 동작

1. 앞 표는 머리 한 행, 뒤 표는 머리가 없어야 하며 모두 두 열의 단일 칸으로 빈틈없이 정렬돼야 한다.
2. 끝과 처음 비트 경계를 대조한다. 설명 없이 두 열 이름만 인쇄된 경우 95:92의 Bits와 31로 이어지는지만 허용한다.
3. 빈 비트의 다음 설명은 앞 칸과 합치고 나머지 행 번호를 이동한다. 새 비트로 시작하면 각 행을 따로 둔다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| bit-rows-01 정상 | 비트 14의 설명이 다음 쪽 빈 번호에 이어짐 | 14를 한 번만 사용하고 다음에 13이 온다. | 중복·누락과 매핑을 대조한다. |
| bit-rows-02 경계·실패 | 새 머리가 반복됨 | None | 번호와 열 이름을 바꾼다. |
