# spec_parser.structure.compose._early_error_rows 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._early_error_rows`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: SPDM 1.1의 오류 응답 표 다섯 개의 필드와 상호 인용을 대조해 기대 표제의 순서를 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../259-_error_fields/design.md](../259-_error_fields/design.md)의 반복 머리글을 제외한 오류 응답 표의 전체 필드와 값을 표제별로 확인한다.
- [../265-_registry_sequence/design.md](../265-_registry_sequence/design.md)의 등록 기관의 실제 머리글과 첫 ID부터 이어지는 기관 이름·길이를 대조한다.

## 사용 조건과 보장

- 사용 전 조건: 한 절의 전체 오류 표를 실제 순서대로 제공한다. 각 행은 같은 표의 머리행과 열 수가 같다.
- 정상 완료 시 보장: 실제 필드와 인용이 모두 맞을 때만 다섯 표제 문구를 표 순서로 반환한다.
- 실패 시 보장: 불일치하면 빈 튜플이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _early_error_rows(tables: tuple[tuple[tuple[str, ...], ...], ...]) -> tuple[str, ...]:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `tables`
  - 타입: `tuple[tuple[tuple[str, ...], ...], ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 각 표의 행과 열 순서로 정리한 문자열. 머리행은 표마다 한 번만 들어 있다.

## 반환값

- 정확한 타입: `tuple[str, ...]`
- 실제 필드와 인용이 모두 맞을 때만 다섯 표제 문구를 표 순서로 반환한다.
- 불일치하면 빈 튜플이다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../259-_error_fields/design.md](../259-_error_fields/design.md) | 반복 머리글을 제외한 오류 응답 표의 전체 필드와 값을 표제별로 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../259-_error_fields/design.md](../259-_error_fields/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../265-_registry_sequence/design.md](../265-_registry_sequence/design.md) | 등록 기관의 실제 머리글과 첫 ID부터 이어지는 기관 이름·길이를 대조한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../265-_registry_sequence/design.md](../265-_registry_sequence/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 비교 순서는 ERROR response message format, Error code and error data, ResponseNotReady extended error data, Registry or standards body ID, ExtendedErrorData format for vendor or other standards-defined ERROR response message다.
2. 첫 표의 머리는 Offset, Field, Size (bytes), Value다. 0부터 4까지 SPDMVersion, RequestResponseCode, Param1, Param2, ExtendedErrorData이고 끝의 크기만 0-32, 나머지는 1이다. 값은 V1.1 = 0x11, 0x7F=ERROR, Error Code, Error Data, Optional extended data이며 마지막 셋에는 마침표와 공백 뒤 See Error code and error data.가 붙는다.
3. 둘째는 머리 포함 18행으로 오류 필드·값의 연속성을 확인한다. 14번째 데이터 행은 ResponseNotReady, 0x42, See the RESPOND_IF_READY request message format., 0x00과 See the 뒤 셋째 표제와 table.이다. 마지막은 Vendor/Other Standards Defined, 0xFF, Vendor or Other Standards defined와 두 인용이다. 넷째 표제 앞뒤에는 Shall indicate the registry or standard body using one of the values in the ID column in the 및 table.이, 다섯째 표제 앞뒤에는 See the 및 table for format definition.이 공백으로 연결된다.
4. 셋째는 첫 표와 머리가 같고 응답 지연 네 행 전체의 위치와 크기가 맞는다. 넷째는 0x0~0x8 또는 0x9까지 각 기관 이름과 길이를 대조한다. 다섯째는 Byte offset, Length, Field name, Description을 머리로 공급자 형식 세 행이 이어지며 마지막 설명은 Defined by the vendor or other standards.다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _early_error_rows-01 연속 | 머리글을 포함한 5개 표, 기관 마지막 ID 0x8 또는 0x9 | 표제 다섯 개다. | 1.1.1, 1.1.2, 1.1.5의 실제 순서와 비교한다. |
| _early_error_rows-02 보류 | 다른 판 형식·다른 코드·인용 변화·필드 누락 | 빈 튜플이다. | 표와 인용·기관을 하나씩 바꾼다. |
