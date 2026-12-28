# spec_parser.structure.base_titles._value_ends 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.base_titles._value_ends`
- 구현 위치: [../../../../../../../src/spec_parser/structure/base_titles.py](../../../../../../../src/spec_parser/structure/base_titles.py)
- 동작: FFh까지 끝난 값 목록과 다른 상태·사건 정의의 시작을 구분한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다. 가시 쪽의 좌표와 거리는 포인트 단위다.

## 참조 계약

[../design.md](../design.md)의 원문 문자열·위치 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 두 표의 실제 표제와 경계에 놓인 행을 확인했다. 각 행을 단위·위치·설명 순서로 전달한다. 앞 표는 Value다.
- 정상 완료 시 보장: 끝 값·설명과 새 범위의 첫 값·정의가 표제에 맞으면 참이다.
- 실패 시 보장: 완결된 값 범위나 정의가 다르면 거짓이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 근거가 부족하면 원래 자료와 지적을 유지한다.

## 호출 정의

```python
def _value_ends(left: str, right: str, tail: tuple[str, ...], head: tuple[str, ...]) -> bool:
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
- 끝 값·설명과 새 범위의 첫 값·정의가 표제에 맞으면 참이다.
- 완결된 값 범위나 정의가 다르면 거짓이다.

## 상태·외부 변화

입력과 하위 객체를 변경하지 않는다. 호출별 지역 자료만 사용하고 외부에 저장하지 않는다.

## 상세 동작

1. 왼쪽 범위가 FFh로 끝나야 한다. 하드웨어 오류 코드의 0Ch부터 예약한 마지막 행은 전력 손실 정보의 첫 바이트 15:0과 대조한다.
2. 일반 명령 상태의 C0h 이후 공급업체 정의는 NVM 명령 집합의 80h로 시작하는 LBA 범위 오류와 구분한다.
3. 비동기 사건의 뒤 표의 값은 00h부터 시작한다. 앞 표가 Error Status, SMART / Health Status, Notice, I/O Command Specific Status, Immediate인 경우 각각 06h·03h·F0h·03h·02h의 끝 구간 및 다음 사건의 첫 이름을 확인한다. Notice 끝은 Fabrics 규격을 가리킨다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| value-ends-01 정상 | SMART / Health Status의 03h 이후 예약과 Notice의 00h | 참이다. | 두 판본에서 Namespace와 Attached Namespace를 대조한다. |
| value-ends-02 경계·실패 | FFh 이전에 끝나거나 다음 첫 코드가 잘못됨 | 거짓이다. | 마지막 값과 첫 정의를 바꾼다. |
