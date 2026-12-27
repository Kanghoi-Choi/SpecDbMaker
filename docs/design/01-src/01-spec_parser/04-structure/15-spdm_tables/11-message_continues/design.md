# spec_parser.structure.spdm_tables.message_continues 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.spdm_tables.message_continues`
- 구현 위치: [../../../../../../../src/spec_parser/structure/spdm_tables.py](../../../../../../../src/spec_parser/structure/spdm_tables.py)
- 동작: 같은 절의 메시지·기능 표가 쪽 아래 여백과 무관하게 인쇄 열과 필드 순서로 이어지는지 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md)의 Python 3.12 가상환경을 사용한다. 가시 쪽의 길이와 좌표 단위는 포인트다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box`의 원문 위치와 자료 구조를 참조한다.
- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md)의 `Element`의 원문 위치와 자료 구조를 참조한다.
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage`의 원문 위치와 자료 구조를 참조한다.
- [../07-_page_columns/design.md](../07-_page_columns/design.md)에 따라 반복 머리글과 셀별 인용이 인쇄 격자 안의 원문과 같은 경우에만 실제 가로 위치를 돌려준다.
- [../06-_fields/design.md](../06-_fields/design.md)에 따라 병합이나 미판독이 없는 표의 원문과 표시 문자열을 공백 외의 순서까지 대조한다.
- [../09-_measurement_rows/design.md](../09-_measurement_rows/design.md)에 따라 측정 요청의 고정 오프셋과 응답의 가변 길이 뒤 서명 위치를 식별한다.
- [../10-responder_start/design.md](../10-responder_start/design.md)에 따라 Responder 기능 표가 바이트 0의 처음 세 비트와 해당 역할의 설명으로 시작하는지 본다.

## 사용 조건과 보장

- 사용 전 조건: 정상적으로 닫힌 두 표에서 머리가 한 행 반복됨을 확인하고 전달한다.
- 정상 완료 시 보장: 인쇄된 열과 필드가 이어질 때 쪽 끝의 위치 조건을 보완한다.
- 실패 시 보장: 표제·소속·인쇄선이나 행이 다르면 거짓이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 판정 범위 밖의 원래 후보와 검수 근거를 유지한다.

## 호출 정의

```python
def message_continues(
    left: Element, right: Element, previous: LayoutPage, page: LayoutPage, end: Box, start: Box,
) -> bool:
    ...
```

암묵적인 수신 객체가 없다. 인자는 선언한 순서에 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `left`
  - 타입: `Element`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 앞쪽 끝의 논리 표
- `right`
  - 타입: `Element`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 뒤쪽 첫 표
- `previous`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 경계 직전 쪽의 배치
- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 대상의 인쇄선·원문 문자·여백 번호를 보존한 한 쪽
- `end`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 앞쪽에 나타난 표의 마지막 외곽
- `start`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 다음 쪽 첫 표의 외곽

## 반환값

- 정확한 타입: `bool`
- 인쇄된 열과 필드가 이어질 때 쪽 끝의 위치 조건을 보완한다.
- 표제·소속·인쇄선이나 행이 다르면 거짓이다.

## 상태·외부 변화

입력과 그 내부 객체를 변경하지 않는다. 호출별 지역 자료만 만들며 파일·네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box`의 원문 위치와 자료 구조 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md) | `Element`의 원문 위치와 자료 구조 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage`의 원문 위치와 자료 구조 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../07-_page_columns/design.md](../07-_page_columns/design.md) | 반복 머리글과 셀별 인용이 인쇄 격자 안의 원문과 같은 경우에만 실제 가로 위치를 돌려준다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../07-_page_columns/design.md](../07-_page_columns/design.md) | 반복 머리글과 셀별 인용이 인쇄 격자 안의 원문과 같은 경우에만 실제 가로 위치를 돌려준다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../06-_fields/design.md](../06-_fields/design.md) | 병합이나 미판독이 없는 표의 원문과 표시 문자열을 공백 외의 순서까지 대조한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../06-_fields/design.md](../06-_fields/design.md) | 병합이나 미판독이 없는 표의 원문과 표시 문자열을 공백 외의 순서까지 대조한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../09-_measurement_rows/design.md](../09-_measurement_rows/design.md) | 측정 요청의 고정 오프셋과 응답의 가변 길이 뒤 서명 위치를 식별한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../09-_measurement_rows/design.md](../09-_measurement_rows/design.md) | 측정 요청의 고정 오프셋과 응답의 가변 길이 뒤 서명 위치를 식별한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../10-responder_start/design.md](../10-responder_start/design.md) | Responder 기능 표가 바이트 0의 처음 세 비트와 해당 역할의 설명으로 시작하는지 본다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../10-responder_start/design.md](../10-responder_start/design.md) | Responder 기능 표가 바이트 0의 처음 세 비트와 해당 역할의 설명으로 시작하는지 본다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 연속 쪽의 같은 대상 절이어야 하며 앞 표에만 무번호 표제가 있어야 한다. 뒤쪽 병합, 상호 참조, 미확정을 제외한다. 앞 표의 끝은 쪽 높이 60% 이상, 뒤쪽 머리는 20% 이내이며 중간 본문을 허용하지 않는다.
2. 모든 칸에 읽은 값이 있고 양쪽 머리가 같아야 한다. Responder flag fields definitions는 바이트 0 비트 2 뒤에 4:3의 MEAS_CAP이 오고 7행 중 마지막은 바이트 1 비트 1의 KEY_EX_CAP이다. 다른 경우는 측정 메시지 필드를 대조한다.
3. 두 쪽의 인쇄 머리와 셀별 원문이 일치하고 모든 인쇄 열 위치가 0.001 이내로 같아야 연결한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| message_continues-01 정상 | 기능 표와 측정 요청·응답의 긴 본문 시작 | 참 | 쪽 아래에 여백이 남은 원문을 사용한다. |
| message_continues-02 보류 | 머리는 같고 역할·쪽·열 중 하나가 다름 | 거짓 | 앞뒤 관계와 제목 및 실제 선을 바꾼다. |
