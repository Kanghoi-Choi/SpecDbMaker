# spec_parser.structure.compose._message_continues 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._message_continues`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 인쇄된 첫 두 행과 바이트 계열을 대조해 쪽 끝보다 위에서 나뉜 SPDM 표의 연결을 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md)의 `TableContent` 표의 의미 구조
- [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md)의 `Cell` 병합·중첩을 표현하는 표 셀
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 출력과 연결하는 원문 조각
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 한 페이지의 배치 분석 결과
- [../252-_error_rows/design.md](../252-_error_rows/design.md)의 양쪽 표에서 완전한 단일 머리와 병합되지 않은 칸을 열 순서대로 대조한다.
- [../307-_turn_fields/design.md](../307-_turn_fields/design.md)의 뒤쪽 머리와 첫 행 원문자를 실제 순번대로 비교한다.
- [../327-_message_series/design.md](../327-_message_series/design.md)의 같은 바이트 머리 아래 메시지의 첫 네 필드 또는 구조의 모든 필드가 이어지는지 확인한다.

## 사용 조건과 보장

- 사용 전 조건: 호출자가 쪽 순서, 추출 성공, 표 소속, 반복 머리와 양쪽 닫힌 선 및 열 정렬을 확인한다.
- 정상 완료 시 보장: 첫 데이터 행까지 원문과 대조하고 위치와 앞뒤 필드가 맞는 경우만 참이다.
- 실패 시 보장: 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _message_continues(
    left: TableContent, right: TableContent, title: str | None, bottom: float, page: LayoutPage, ys: list[float],
) -> bool:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `left`
  - 타입: `TableContent`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 앞쪽에서 끝나는 표
- `right`
  - 타입: `TableContent`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 다음 쪽 머리부터 시작하는 표
- `title`
  - 타입: `str | None`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 정규화한 앞 표제 또는 없음
- `bottom`
  - 타입: `float`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 앞 표 끝의 세로 좌표
- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 뒤 표가 있는 원문 쪽
- `ys`
  - 타입: `list[float]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 뒤 표의 행 경계 좌표

## 반환값

- 정확한 타입: `bool`
- 첫 데이터 행까지 원문과 대조하고 위치와 앞뒤 필드가 맞는 경우만 참이다.
- 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md) | `TableContent` 표의 의미 구조 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md) | `Cell` 병합·중첩을 표현하는 표 셀 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 출력과 연결하는 원문 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage` 한 페이지의 배치 분석 결과 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../252-_error_rows/design.md](../252-_error_rows/design.md) | 양쪽 표에서 완전한 단일 머리와 병합되지 않은 칸을 열 순서대로 대조한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../252-_error_rows/design.md](../252-_error_rows/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../307-_turn_fields/design.md](../307-_turn_fields/design.md) | 뒤쪽 머리와 첫 행 원문자를 실제 순번대로 비교한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../307-_turn_fields/design.md](../307-_turn_fields/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../327-_message_series/design.md](../327-_message_series/design.md) | 같은 바이트 머리 아래 메시지의 첫 네 필드 또는 구조의 모든 필드가 이어지는지 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../327-_message_series/design.md](../327-_message_series/design.md) | 반복 머리와 연속 필드, 제목을 대조한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 인쇄 번호가 물리 번호와 같은 612×792pt 쪽에서 뒤의 4열 표는 91.125pt에서 시작하고 머리 높이는 21 또는 32.25pt다. 길이 오차 0.01pt와 여유 1e-9pt를 적용한다. 각 셀에 수평 0도 원문자가 있어야 한다.
2. 앞 표의 아래는 쪽 높이의 2/3 이상 0.8 미만이다. 뒤 머리와 첫 데이터 행을 더하면 쪽 높이 0.88에 1e-9pt를 더한 값보다 커야 한다. 뒤 경계 개수는 실제 행 수보다 하나 많고 첫 두 행 경계는 쪽 안에서 순증가한다.
3. _error_rows로 두 표 전체를 단일 머리의 직사각형으로 확인하고 _message_series로 필드와 위치를 비교한다.
4. _turn_fields에 byte_header=True를 전달하여 뒤 표의 첫 두 행을 쪽 시작부터 대조한다. 공백을 제외한 인쇄 문자열이 각 셀과 일치해야 한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _message_continues-01 physical | 반복 머리·긴 첫 행·연속 바이트 | 참 | 실물의 인쇄 위치와 내용·쪽 번호 확인 |
| _message_continues-02 hold | 열 누락, 서식과 순번 훼손, 앞쪽 잔여 공간, 미판독 셀 | 거짓 | 높이 직전·직후 및 칸의 실제 변형 비교 |
