# spec_parser.structure.compose._numbered_error_fields 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._numbered_error_fields`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 번호가 있는 오류 표제 양쪽의 실제 행과 원문이 인용한 표 번호를 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md)의 `TableContent` 표의 의미 구조
- [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md)의 `Cell` 병합·중첩을 표현하는 표 셀
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 출력과 연결하는 원문 조각
- [../252-_error_rows/design.md](../252-_error_rows/design.md)의 오류 응답 표의 모든 칸이 단일 머리행을 둔 직사각형인지 확인하고 실제 행·열 순으로 읽는다.
- [../253-_error_tables/design.md](../253-_error_tables/design.md)의 오류 응답 표제 세 종류별로 앞 표의 끝과 다음 표의 열 이름·필드 순서를 대조한다.
- [../259-_error_fields/design.md](../259-_error_fields/design.md)의 반복 머리글을 제외한 오류 응답 표의 전체 필드와 값을 표제별로 확인한다.
- [../265-_registry_sequence/design.md](../265-_registry_sequence/design.md)의 등록 기관의 실제 머리글과 첫 ID부터 이어지는 기관 이름·길이를 대조한다.

## 사용 조건과 보장

- 사용 전 조건: 양쪽의 실제 표가 복원됐으며 표제 원문은 한 줄이다.
- 정상 완료 시 보장: 정해진 두 표의 행과 인용이 현재 제목 및 번호와 맞으면 참이다.
- 실패 시 보장: 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _numbered_error_fields(
    number: int, name: str, left: TableContent, right: TableContent,
) -> bool:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `number`
  - 타입: `int`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 현재 표제의 양의 정수 번호
- `name`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: Table 번호와 줄표를 제외한 제목
- `left`
  - 타입: `TableContent`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 이전 표의 해당 쪽 내용
- `right`
  - 타입: `TableContent`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 표제가 가리킬 표의 첫 부분

## 반환값

- 정확한 타입: `bool`
- 정해진 두 표의 행과 인용이 현재 제목 및 번호와 맞으면 참이다.
- 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md) | `TableContent` 표의 의미 구조 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md) | `Cell` 병합·중첩을 표현하는 표 셀 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 출력과 연결하는 원문 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../252-_error_rows/design.md](../252-_error_rows/design.md) | 오류 응답 표의 모든 칸이 단일 머리행을 둔 직사각형인지 확인하고 실제 행·열 순으로 읽는다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../252-_error_rows/design.md](../252-_error_rows/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../253-_error_tables/design.md](../253-_error_tables/design.md) | 오류 응답 표제 세 종류별로 앞 표의 끝과 다음 표의 열 이름·필드 순서를 대조한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../253-_error_tables/design.md](../253-_error_tables/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../259-_error_fields/design.md](../259-_error_fields/design.md) | 반복 머리글을 제외한 오류 응답 표의 전체 필드와 값을 표제별로 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../259-_error_fields/design.md](../259-_error_fields/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../265-_registry_sequence/design.md](../265-_registry_sequence/design.md) | 등록 기관의 실제 머리글과 첫 ID부터 이어지는 기관 이름·길이를 대조한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../265-_registry_sequence/design.md](../265-_registry_sequence/design.md) | 기관 표의 첫 행과 연속성 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 두 표 모두 머리행이 하나이고 각 칸에 수평 글자 근거가 있는 일반 표여야 한다.
2. 등록 기관 표제이면 앞 표의 응답 지연 필드와 뒤 표의 처음부터 인쇄한 모든 등록 기관 순서를 대조한다.
3. ResponseNotReady extended error data의 앞은 Error code, Value, Description, Error data, ExtendedErrorData 머리다. 마지막 두 행은 Reserved 0x44 - 0xFE, Vendor or Standard Defined 0xFF이며 그 앞에 RequestResynch 0x43만 있을 수 있다. 끝 행 설명이 다음 번호의 기관 표와 그 다음 공급자 표를 인용하고 실제 다음 표의 응답 지연 필드가 완전해야 한다.
4. 공급자 오류 데이터 표제는 ExtendedErrorData format for vendor or other standards-defined ERROR response message다. 이전 표는 JEDEC까지 아홉 기관이다. 뒤 표는 Byte offset, Field, Size (bytes), Description 머리에 0·1·Len과 1·Len·VendorID 행을 둔다. 설명은 각각 VendorID의 길이와 Vendor ID 지정으로 시작하며 둘 다 바로 앞 번호의 기관 표제를 인용해야 한다. 끝에 1 + Len·Variable·OpaqueErrorData 한 행이 더 있어도 된다. 머리와 값 순서는 인쇄된 대로 두고 열 또는 의미를 바꾸지 않는다.
   - 두 종류의 기관 표제 인용은 표 번호 앞의 Table과 마지막 ID가 각각 단어 경계에 있어야 한다. 한 글자라도 다른 이름의 일부라면 해당 인용을 쓰지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _numbered_error_fields-01 인용 | 오류 코드의 끝 두세 행, 응답 지연, 등록 기관, 공급자 표 | 실제 순서와 인용이 맞으면 참이다. | 1.2.0~1.2.1의 응답 세 종류와 새 판본의 기관 일부를 대조한다. |
| _numbered_error_fields-02 다른 제목 | 인용 번호, 필드, 열, 원문 방향이 어긋난 표 | 거짓이다. | 이름만 같은 반례와 대조한다. |
| _numbered_error_fields-03 인용 경계 | NoiseTable 또는 IDs처럼 앞뒤에 단어 문자가 있음 | 해당 인용을 무시한다. | 양끝의 문자와 구두점, 숫자 및 밑줄을 바꿔 확인한다. |
