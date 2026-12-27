# spec_parser.structure.mi_tables._vendor_fields 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.mi_tables._vendor_fields`
- 구현 위치: [../../../../../../../src/spec_parser/structure/mi_tables.py](../../../../../../../src/spec_parser/structure/mi_tables.py)
- 동작: 업체별 ID의 비트 범위와 형식별 값, 두 작은 공백의 소속을 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md)의 Python 3.12 가상환경을 사용한다. 길이와 좌표의 단위는 포인트이다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 읽은 문자와 배치
- [../06-_written_fields/design.md](../06-_written_fields/design.md)의 칸별 문자와 원문 순서 판독

## 사용 조건과 보장

- 사용 전 조건: 모든 원문 자료는 한 문서의 한 쪽에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: 모든 조건이 맞을 때만 참을 돌려준다.
- 실패 시 보장: 근거가 모자라거나 충돌하면 거짓이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 입력 자료를 보존하고 판독을 보류하면 기존 후보를 사용한다.

## 호출 정의

```python
def _vendor_fields(grids: tuple[tuple[Box, ...], ...], chars: tuple[Char, ...]) -> bool:
    ...
```

암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `grids`
  - 타입: `tuple[tuple[Box, ...], ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 바깥에서 안쪽 순으로 나열한 격자의 행 우선 칸
- `chars`
  - 타입: `tuple[Char, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 작은 공백까지 포함한 원문 문자 전체를 식별자 순으로 나열한 튜플

## 반환값

- 정확한 타입: `bool`
- 모든 조건이 맞을 때만 참을 돌려준다.
- 근거가 모자라거나 충돌하면 거짓이다.

## 상태·외부 변화

입력과 그 내부 자료를 변경하지 않는다. 파일이나 네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 원문 좌표 네 개로 나타낸 영역 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 읽은 문자와 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../06-_written_fields/design.md](../06-_written_fields/design.md) | 칸별 문자와 원문 순서 판독 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../06-_written_fields/design.md](../06-_written_fields/design.md) | 칸별 문자와 원문 순서 판독 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 6·6·10칸의 세 격자에서 각각 3열·2열·2열로 원문을 읽는다. 바깥 표의 모든 칸을 이으면 전체 원문과 같아야 한다. 아래의 칸별 표기는 끝에 공백 하나를 포함한다.
2. 바깥 머리는 Bits, Field, Description이며 31:00과 Vendor Specific ID가 뒤따른다. 설명은 `This field ensures all UDIDs `로 시작하며 `NVMe Enclosure.` 뒤 공백 두 개와 비트 표 원문 전체로 끝난다.
3. 비트 표는 Bits, Description, 31:30, 형식 설명, 29:00, 장치 설명 순이다. 형식 설명은 `UDID Type: This field distinguishes `로 시작하고 `values 1h and 3h. ` 뒤에 값 표 원문과 작은 공백이 따른다. 장치 설명은 `UDID Device ID: This field `로 시작하고 마침표와 공백으로 끝난다.
4. 값 표의 머리는 Value, Description이다. 0h부터 3h까지 FRU Information Device, SMBus/I2C Mux, Management Endpoint, Vendor Specific Devices 순서와 공백을 대조한다.
5. 9포인트 외에는 ArialMT 0.48포인트 공백 두 개만 허용한다. 크기 허용치는 0.001에 수치 오차 10억분의 1을 더한다. 첫 공백은 비트 표 바로 앞이며 바깥 설명 안에서 그 표의 왼쪽 위에 있다. 비트 표 전체는 바깥 설명 안에 있어야 한다.
6. 두 번째 공백은 29:00 바로 전이다. 31:30 설명 안에서 값 표보다 왼쪽이며 아래 끝은 값 표 밑변과 설명 밑변 사이에 있어야 한다. 값 표의 왼쪽과 위쪽 시작선도 설명 칸 안에 있어야 한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| vendor-fields 판본별 설명 | 31:30과 29:00의 문구가 다른 원문 | 각 문구를 바꾸지 않고 계층 확인 | 두 판의 칸별 번호와 작은 공백의 소속을 비교한다. |
| vendor-fields 반례 | 값 이름이나 순서를 교환하거나 작은 공백을 값 안으로 이동 | 거짓 | 원본과 한 조건씩 다른 입력을 대조한다. |
