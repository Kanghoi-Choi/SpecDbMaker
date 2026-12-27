# spec_parser.structure.base_tables._field_names 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.base_tables._field_names`
- 구현 위치: [../../../../../../../src/spec_parser/structure/base_tables.py](../../../../../../../src/spec_parser/structure/base_tables.py)
- 동작: 표제에 대응하는 머리와 각 행의 범위 및 필드명을 대조한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다. 가시 쪽의 좌표와 거리는 포인트 단위다.

## 사용 조건과 보장

- 사용 전 조건: 같은 원문에서 얻은 자료를 원래 순서와 좌표로 전달한다.
- 정상 완료 시 보장: 표제·두 머리·범위와 각 설명 첫 필드가 일치하면 `True`다.
- 실패 시 보장: 정의되지 않은 표제, 다른 열 또는 행은 `False`다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 근거가 부족하면 원래 자료와 지적을 유지한다.

## 호출 정의

```python
def _field_names(name: str, values: tuple[str, ...]) -> bool:
    ...
```

암묵적인 수신 객체는 없다. 매개변수는 선언 순서대로 사용하며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `name`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 번호를 뺀 원래의 표제 본문
- `values`
  - 타입: `tuple[str, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 행 우선의 칸별 문자열. 양끝 여백을 제외하고 원문을 유지한다.

## 반환값

- 정확한 타입: `bool`
- 표제·두 머리·범위와 각 설명 첫 필드가 일치하면 `True`다.
- 정의되지 않은 표제, 다른 열 또는 행은 `False`다.

## 상태·외부 변화

입력과 하위 객체를 변경하지 않는다. 호출별 지역 자료만 사용하고 외부에 저장하지 않는다.

## 상세 동작

1. 예약 표의 머리는 Bytes, 나머지는 Bits이며 둘째 열은 Description이다. 정의된 행을 빠짐없이 확인하고 설명은 지정 문자열로 시작해야 한다.
2. Fabric Zoning Receive (FZR)·Send (FZS)의 Data Pointer는 127:00 및 Data Pointer (DPTR), Receive의 Command Dword 10은 31:00 및 Zoning Data Key (ZDK)를 대조한다. 구분 기호는 양쪽에 공백이 있는 en dash다.
3. Boot Partition Log Specific Parameter Field는 08 및 Boot Partition Identifier, Host Memory Buffer의 Command Dword 15는 31:00 및 Host Memory Descriptor List Entry Count (HMDLEC)다.
4. Host Memory Buffer의 Host Memory Buffer Descriptor Entry는 127:96 Reserved, 95:64 Buffer Size (BSIZE), 선택적인 63:00 Buffer Address (BADD) 순서다.
5. Reservation Acquire·Register Data Structure는 07:00 Current Reservation Key (CRKEY)를 확인한다. 15:08은 Acquire에서 Preempt Reservation Key (PRKEY), Register에서 New Reservation Key (NRKEY)다. Acquire는 첫 행만 있는 경우도 허용하며 Register는 두 행이 필요하다. Reserved를 제외한 필드명 뒤에는 콜론과 공백이 있어야 한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| field-names-01 정상 | 2행부터 4행까지의 표제와 범위 | 해당 조합에만 참 | 첫 열과 설명 접두부를 차례로 대조 |
| field-names-02 경계·실패 | PRKEY와 NRKEY 또는 열 순서 교환 | 거짓 | 동일 격자에 서로 다른 필드 입력 |
