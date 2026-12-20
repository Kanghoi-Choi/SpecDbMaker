# spec_parser.structure.compose._error_citations 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._error_citations`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 실제 오류 코드 표의 세 인용 번호와 다음 응답 지연 표의 필드 및 설명을 대조한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../259-_error_fields/design.md](../259-_error_fields/design.md)의 반복 머리글을 제외한 오류 응답 표의 전체 필드와 값을 표제별로 확인한다.

## 사용 조건과 보장

- 사용 전 조건: 양쪽의 인쇄된 머리와 셀 값을 행 순서로 정리했으며 반복 머리행은 한 번만 있다.
- 정상 완료 시 보장: 연속된 오류 코드, 세 인용과 응답 지연의 필드가 모두 맞으면 참이다.
- 실패 시 보장: 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _error_citations(
    number: int, codes: tuple[tuple[str, ...], ...], ready: tuple[tuple[str, ...], ...],
) -> bool:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `number`
  - 타입: `int`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 오류 코드 표의 인쇄 번호
- `codes`
  - 타입: `tuple[tuple[str, ...], ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 머리행이 하나인 오류 코드 전체
- `ready`
  - 타입: `tuple[tuple[str, ...], ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 응답 지연 표의 머리행과 첫 세 행 또는 네 행

## 반환값

- 정확한 타입: `bool`
- 연속된 오류 코드, 세 인용과 응답 지연의 필드가 모두 맞으면 참이다.
- 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../259-_error_fields/design.md](../259-_error_fields/design.md) | 반복 머리글을 제외한 오류 응답 표의 전체 필드와 값을 표제별로 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../259-_error_fields/design.md](../259-_error_fields/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 오류 코드 표의 번호는 1~9996이고 전체 머리와 코드의 연속성을 확인한다. 응답 지연 표의 머리는 Byte offset, Field, Size (bytes), Description이다.
2. 0·1·2·3 위치의 RDTExponent, RequestCode, Token, RDTM은 각각 1바이트다. 지수·원래 요청 코드·불투명 핸들·WTMax에 관한 Shall be로 시작하는 해당 설명을 대조한다. 이 중 뒤 표의 첫 부분만 대조할 때는 끝의 RDTM 한 행만 없어도 된다.
3. 0x42 행이 0x00과 바로 다음 번호의 ResponseNotReady extended error data를 인용한다. 0xFF 행의 나머지 두 설명은 그 다음 두 번호의 Registry or standards body ID 및 ExtendedErrorData format for vendor or other standards-defined ERROR response message를 각각 인용해야 한다. 공백·대소문자·줄표·마침표까지 확인한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _error_citations-01 세 인용 | 기관과 공급자 표 번호 및 응답 지연 제목이 연속함 | 전체 필드와 번호도 맞으면 참이다. | SPDM 1.3.1~1.4.1의 0x42·0xFF와 실제 지연 필드를 대조한다. |
| _error_citations-02 단절 | 하나의 인용 누락, 다른 표 번호·잘못된 필드 단위 | 거짓이다. | 번호·설명·위치를 하나씩 바꾼다. |
| _error_citations-03 마지막 행 | 끝의 0xFF를 없애고 그 인용을 직전 코드·예약 범위로 옮김 | 거짓이다. | 0x43부터 마지막 예약 범위까지의 접두 표를 확인한다. |
