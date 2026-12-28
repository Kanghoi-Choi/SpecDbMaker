# spec_parser.structure.base_titles._command_ends 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.base_titles._command_ends`
- 구현 위치: [../../../../../../../src/spec_parser/structure/base_titles.py](../../../../../../../src/spec_parser/structure/base_titles.py)
- 동작: 명령의 마지막 비트와 대응하는 데이터의 첫 바이트를 구분한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다. 가시 쪽의 좌표와 거리는 포인트 단위다.

## 참조 계약

[../design.md](../design.md)의 원문 문자열·위치 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 두 표의 실제 표제와 경계에 놓인 행을 확인했다. 각 행을 단위·위치·설명 순서로 전달한다. 앞은 Bits, 뒤는 Bytes다.
- 정상 완료 시 보장: 정의된 명령과 데이터 경계이면 참이다.
- 실패 시 보장: 확인하지 않은 명령이나 값이면 거짓이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 근거가 부족하면 원래 자료와 지적을 유지한다.

## 호출 정의

```python
def _command_ends(left: str, right: str, tail: tuple[str, ...], head: tuple[str, ...]) -> bool:
    ...
```

암묵적인 수신 객체는 없다. 매개변수는 선언 순서대로 사용하며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `left`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 번호를 뺀 앞 표제다.
- `right`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 번호를 뺀 뒤 표제다.
- `tail`
  - 타입: `tuple[str, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 앞 표 끝 행의 단위와 위치 및 설명이다.
- `head`
  - 타입: `tuple[str, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 뒤 표 첫 데이터 행의 단위와 위치 및 설명이다.

## 반환값

- 정확한 타입: `bool`
- 정의된 명령과 데이터 경계이면 참이다.
- 확인하지 않은 명령이나 값이면 거짓이다.

## 상태·외부 변화

입력과 하위 객체를 변경하지 않는다. 호출별 지역 자료만 사용하고 외부에 저장하지 않는다.

## 상세 동작

1. Host Identifier의 EXHID 00과 HOSTID 15:00을 대조한다.
2. Discovery 정보 관리의 TAS 비트와 TDL 바이트는 같은 03:00이므로 이름을 함께 확인한다.
3. Reservation Register와 Release는 각각 02:00의 RREGA·RRELA와 첫 CRKEY의 07:00·7:0이 대응해야 한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| command-ends-01 정상 | Reservation Release 명령과 해제 자료 구조 | 참이다. | RRELA·CRKEY와 바이트 표기를 확인한다. |
| command-ends-02 경계·실패 | 두 동작의 약호를 바꾼 경우 | 거짓이다. | 제목이 같아도 다른 위치와 이름을 거절하는지 확인한다. |
