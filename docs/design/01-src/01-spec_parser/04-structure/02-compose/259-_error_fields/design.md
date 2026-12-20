# spec_parser.structure.compose._error_fields 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._error_fields`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 반복 머리글을 제외한 오류 응답 표의 전체 필드와 값을 표제별로 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../258-_error_values/design.md](../258-_error_values/design.md)의 오류 코드 열의 이름·단일 값·예약 범위가 0부터 연속인지 확인한다.
- [../265-_registry_sequence/design.md](../265-_registry_sequence/design.md)에서 머리글과 각 기관 값의 순서를 대조한다.

## 사용 조건과 보장

- 사용 전 조건: 양쪽 표의 열이 같고 머리글과 각 데이터 행의 셀이 모두 복원됐다.
- 정상 완료 시 보장: 지정한 오류 표제 및 머리글과 두 쪽의 모든 필드 순서가 맞으면 참이다.
- 실패 시 보장: 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _error_fields(title: str, rows: tuple[tuple[str, ...], ...]) -> bool:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `title`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 번호를 걷어 낸 앞 표의 이름
- `rows`
  - 타입: `tuple[tuple[str, ...], ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 머리행 한 개와 두 표의 본문 행

## 반환값

- 정확한 타입: `bool`
- 지정한 오류 표제 및 머리글과 두 쪽의 모든 필드 순서가 맞으면 참이다.
- 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../258-_error_values/design.md](../258-_error_values/design.md) | 오류 코드 열의 이름·단일 값·예약 범위가 0부터 연속인지 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../258-_error_values/design.md](../258-_error_values/design.md) | 오류 코드와 예약 범위의 연속성 및 다른 값 보류 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../265-_registry_sequence/design.md](../265-_registry_sequence/design.md) | 등록 기관의 실제 머리글과 첫 ID부터 이어지는 기관 이름·길이를 대조한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../265-_registry_sequence/design.md](../265-_registry_sequence/design.md) | 머리행과 기관 ID, 이름 및 길이의 순서 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 세 행 미만이면 거짓이다. Error code and error data는 Error code 또는 ErrorCode에 Value, Description, Error data, ExtendedErrorData가 이어지는 머리와 연속한 본문 코드를 요구한다.
2. ResponseNotReady extended error data는 Offset, Field, Size (bytes), Value 또는 Byte offset, Field, Size (bytes), Description 머리다. 0부터 1바이트씩 RDTExponent, RequestCode, Token, RDTM이 차례로 놓인다.
3. Registry or standards body ID는 ID, Vendor ID length (bytes), Registry or standards body name, Description 머리다. ID는 0x0부터 한 자리 대문자 16진수다. DMTF, TCG, USB, PCI-SIG, IANA, HDBaseT, MIPI, CXL, JEDEC, VESA, IANA CBOR, DMTF-DSP의 순서로 10~12개가 있어야 한다. 길이는 차례로 0, 2, 2, 2, 4, 4, 2, 2, 2, 0, Variable, 2다. PCI-SIG·MIPI·CXL·JEDEC·VESA 뒤 ®와 HDBaseT 뒤 ™도 허용한다.
   - 머리와 모든 행은 [../265-_registry_sequence/design.md](../265-_registry_sequence/design.md)에 함께 전달한다. 전체 표 판정 시에는 위의 기관 10개 이상 조건도 유지한다.
4. ExtendedErrorData format for vendor or other standards-defined ERROR response message는 Byte offset, Length, Field name, Description 머리 또는 위의 Byte offset, Field, Size (bytes), Description 머리다. 0, 1, 1 + Len과 길이 1, Len, Variable 및 이름 Len, VendorID, OpaqueErrorData가 각 열의 순서와 맞아야 한다. 두 번째 머리는 Vendor ID도 허용한다. 나머지 표제는 보류한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _error_fields-01 연속 | 머리행과 오류 코드·응답 지연·기관·공급자 각 행 | 해당 판본의 모든 필드가 맞을 때 참이다. | 네 표제의 이름, 각 필드와 오프셋·길이를 대조한다. |
| _error_fields-02 불일치 | 다른 머리, 잘못된 단위·번호·길이, 순서 교환, 빈 표 | 거짓이다. | 한 곳씩 바꿔 확인한다. |
