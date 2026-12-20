# spec_parser.structure.compose._turn_title 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._turn_title`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 쪽 경계를 사이에 둔 SPDM 무번호 표제와 첫 행의 명칭·형식·내용을 대조한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../302-_format_title/design.md](../302-_format_title/design.md)의 SPDM 형식 표의 필드와 숫자 코드에서 표제의 이름과 요청·응답 방향을 확인한다.
- [../304-_attribute_title/design.md](../304-_attribute_title/design.md)의 SPDM 구조·속성 표의 실제 머리와 첫 데이터로 인쇄된 표제의 대응을 확인한다.

## 사용 조건과 보장

- 사용 전 조건: 쪽 시작에서 원문 순번으로 구한 머리글과 자료 행을 사용한다.
- 정상 완료 시 보장: 헤더와 첫 필드가 제목이 가리키는 표의 종류와 일치하면 참이다.
- 실패 시 보장: 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _turn_title(title: str, rows: tuple[tuple[str, ...], ...]) -> bool:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `title`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 앞쪽에 남은 원래 표제
- `rows`
  - 타입: `tuple[tuple[str, ...], ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 검증된 첫 두 행 또는 세 행, 자료형 표는 네 행 전체

## 반환값

- 정확한 타입: `bool`
- 헤더와 첫 필드가 제목이 가리키는 표의 종류와 일치하면 참이다.
- 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../302-_format_title/design.md](../302-_format_title/design.md) | SPDM 형식 표의 필드와 숫자 코드에서 표제의 이름과 요청·응답 방향을 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../302-_format_title/design.md](../302-_format_title/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../304-_attribute_title/design.md](../304-_attribute_title/design.md) | SPDM 구조·속성 표의 실제 머리와 첫 데이터로 인쇄된 표제의 대응을 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../304-_attribute_title/design.md](../304-_attribute_title/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 메시지 형식 표는 버전과 요청 응답 코드 등을 확인한다. END_SESSION request message format은 Offset, Value, Field, Description의 인쇄 머리를 유지하고 첫 값의 V1.1 및 다음 값의 0xEC = END_SESSION과 위치·필드·크기까지 대조한다.
2. AEAD 및 ReqBaseAsymAlg 구조는 인쇄 머리와 AlgType의 대응을 사용한다. CHALLENGE_AUTH 속성은 BitOffset, Field Name, Description과 [3:0], SlotID 및 해당 슬롯 문구가 있어야 한다. KEY_UPDATE 작업은 Value, Operation, Description과 0, Reserved, Reserved다.
3. 나머지는 Offset, Field, Size (bytes), Value 네 칸이다. Response AlgStructure 필드는 0, AlgType, 1과 DHE·AEAD를 설명한 종류 문구다. DMTF 측정 필드는 0, DMTFSpecMeasurementValueType, 1과 비트 7 설명을 대조한다.
4. SPDM data types의 경우 두 열 머리인 Data type·Interpretation과 ver8·bitfield8·bitfield16의 순서, 각 칸의 버전 번호와 비트 필드 해설 전체를 인쇄 문자열로 대조한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _turn_title-01 정상 | 앞쪽에 남은 제목 | 근거가 맞는 경우만 참이다. | 자료형의 네 행과 메시지·구조·속성의 실제 첫 2~3행을 확인한다. |
| _turn_title-02 보류 | 유사 표와 바꾼 이름·열 순서·방향·필드 | 거짓이다. | 코드와 머리 문구 및 속성 순서를 바꾼다. |
