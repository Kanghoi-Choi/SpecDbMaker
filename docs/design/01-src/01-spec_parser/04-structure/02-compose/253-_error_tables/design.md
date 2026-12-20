# spec_parser.structure.compose._error_tables 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._error_tables`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 오류 응답 표제 세 종류별로 앞 표의 끝과 다음 표의 열 이름·필드 순서를 대조한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md)의 `TableContent` 표의 의미 구조
- [../252-_error_rows/design.md](../252-_error_rows/design.md)의 오류 응답 표의 모든 칸이 단일 머리행을 둔 직사각형인지 확인하고 실제 행·열 순으로 읽는다.

## 사용 조건과 보장

- 사용 전 조건: 표의 순서와 소속을 확인했다.
- 정상 완료 시 보장: 앞 표가 앞선 주제를 끝내고 다음 표만 해당 제목의 구조를 가지면 참이다.
- 실패 시 보장: 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _error_tables(title: str, previous: TableContent, following: TableContent) -> bool:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `title`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 번호와 줄표를 제외한 원문 표제
- `previous`
  - 타입: `TableContent`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 기존에 제목이 붙은 앞 표
- `following`
  - 타입: `TableContent`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 그 다음 표

## 반환값

- 정확한 타입: `bool`
- 앞 표가 앞선 주제를 끝내고 다음 표만 해당 제목의 구조를 가지면 참이다.
- 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md) | `TableContent` 표의 의미 구조 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../252-_error_rows/design.md](../252-_error_rows/design.md) | 오류 응답 표의 모든 칸이 단일 머리행을 둔 직사각형인지 확인하고 실제 행·열 순으로 읽는다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../252-_error_rows/design.md](../252-_error_rows/design.md) | 머리글·셀 위치의 엄격한 복원과 빈 결과의 보류 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 양쪽 표의 실제 머리글과 셀을 복원한다. 어느 쪽도 빈 결과를 허용하지 않는다. 모든 철자와 순서, 공백, 대소문자를 구별한다.
2. ResponseNotReady extended error data는 앞 표의 첫 머리가 Error code 또는 ErrorCode이고 뒤에 Value, Description, Error data, ExtendedErrorData가 와야 한다. ResponseNotReady와 0x42 한 행 뒤에 Vendor/Other Standards Defined, Vendor or Standard Defined 또는 Vendor or Standards-Defined와 0xFF로 끝난다. 뒤는 Offset, Field, Size (bytes), Value 또는 Byte offset, Field, Size (bytes), Description 머리다. 0부터 각 1바이트인 RDTExponent, RequestCode, Token을 순서대로 확인하고 맨 뒤 RDTM 한 행도 허용한다.
3. Registry or standards body ID는 위 두 머리 중 하나와 위 네 필드 전체 또는 마지막 RDTM만 있는 앞 표를 요구한다. 뒤는 ID, Vendor ID length (bytes), Registry or standards body name, Description 머리이며 0x0, 0, DMTF부터 0x 접두사와 대문자 16진수로 연속하는 첫 열이다.
4. ExtendedErrorData format for vendor or other standards-defined ERROR response message는 등록 기관 머리와 0x9, 0, VESA로 끝나는 1~9개 연속 본문 행을 요구한다. 뒤는 Byte offset, Length, Field name, Description 머리와 Len, VendorID, OpaqueErrorData 순서이거나 Byte offset, Field, Size (bytes), Description 머리와 Len, Vendor ID, OpaqueErrorData 순서다. 오프셋은 0, 1, 1 + Len이고 길이는 1, Len, Variable이다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _error_tables-01 세 제목 | 오류 코드, 응답 지연, 등록 기관, 공급자 필드가 순서대로 놓인 표 | 실제 열·필드·번호가 일치할 때만 참이다. | 각 머리와 첫 세 열의 철자·값·순서를 하나씩 바꾼다. |
| _error_tables-02 다른 표 | 다른 제목, 뒤바뀐 순서, 누락된 응답 코드, 끊긴 번호 | 거짓이다. | 한 조건씩 어긋난 표를 대조한다. |
