# spec_parser.structure.compose._entry_series 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._entry_series`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 측정 로그 항목 표의 번호 표제, 반복 머리글과 네 필드의 바이트 위치·길이를 대조한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md)의 `TableContent` 표의 열·행·머리글·셀
- [../252-_error_rows/design.md](../252-_error_rows/design.md)의 단일 머리와 단위 칸이 있는 모든 행 확인
- [../326-_byte_stride/design.md](../326-_byte_stride/design.md)의 쪽 경계의 두 필드 사이 위치 차이 확인

## 사용 조건과 보장

- 사용 전 조건: 모든 원문 자료는 한 문서에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: 지정한 모든 조건을 만족할 때에만 참이다.
- 실패 시 보장: 근거가 모자라거나 충돌하면 거짓이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 입력 자료를 보존하고 보류 시 기존 후보를 사용한다.

## 호출 정의

```python
def _entry_series(title: str, left: TableContent, right: TableContent) -> bool:
    ...
```

모듈 함수이므로 암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `title`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 공백을 정리한 앞쪽 표의 표제
- `left`
  - 타입: `TableContent`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 앞쪽 표의 머리행과 한 데이터 행
- `right`
  - 타입: `TableContent`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 다음 쪽의 반복 머리행과 세 데이터 행

## 반환값

- 정확한 타입: `bool`
- 지정한 모든 조건을 만족할 때에만 참이다.
- 근거가 모자라거나 충돌하면 거짓이다.

## 상태·외부 변화

입력과 그 내부 자료를 변경하지 않는다. 파일이나 네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md) | `TableContent` 표의 열·행·머리글·셀 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../252-_error_rows/design.md](../252-_error_rows/design.md) | 단일 머리와 단위 칸이 있는 모든 행 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../252-_error_rows/design.md](../252-_error_rows/design.md) | 단일 머리와 단위 칸이 있는 모든 행 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../326-_byte_stride/design.md](../326-_byte_stride/design.md) | 쪽 경계의 두 필드 사이 위치 차이 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../326-_byte_stride/design.md](../326-_byte_stride/design.md) | 쪽 경계의 두 필드 사이 위치 차이 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 양의 번호가 있는 DMTF Measurement Extension Log Entry Format 표제와 대시가 맞아야 한다. 로그 전체를 설명하는 앞 표는 제외한다.
2. [../252-_error_rows/design.md](../252-_error_rows/design.md)에서 두 표의 모든 칸을 검사하고 두 행과 네 행에 같은 Byte offset, Field, Size (bytes), Description 머리글이 재현되는지 본다.
3. MELIndex, MeasIndex, Reserved, Entry의 순서와 바이트 위치 0·4·5·8, 길이 4·1·3·DMTFSpecMeasurementValueSize + 3을 대조한다. [../326-_byte_stride/design.md](../326-_byte_stride/design.md)로 쪽 사이의 길이와 다음 위치를 확인하고 예약 행의 설명은 Reserved.여야 한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| entry-order | 대응하는 앞뒤 표의 두 행과 네 행 | 인쇄된 네 필드가 이어지면 참 | 실제 표의 바이트 위치와 마지막 길이 항을 대조한다. |
| entry-wrong | 로그 전체 표제·열 이름 변경·빈칸·순서 변경 | 거짓 | 이웃 표의 이름과 다른 행의 수치·문구를 대조한다. |
