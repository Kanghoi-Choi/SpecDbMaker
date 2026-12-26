# spec_parser.structure.compose._algorithm_continues 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._algorithm_continues`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: SPDM 협상 요청의 앞쪽 마지막 필드와 뒤쪽 첫 행의 바이트 위치, 두 표의 실제 여백을 대조한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md)의 `Element` 앞뒤의 표와 원문 표제
- [../../../01-types/19-textcontent/design.md](../../../01-types/19-textcontent/design.md)의 `TextContent` 표제와 선택 표식
- [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md)의 `TableContent` 표의 열·행·머리글·셀
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 원문 조각과 문자 ID
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 쪽의 배치와 원문 후보
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../413-_page_table/design.md](../413-_page_table/design.md)의 인쇄된 칸과 문자 단위 근거 확인
- [../414-_page_columns/design.md](../414-_page_columns/design.md)의 이중 테두리의 원래 열 좌표 대조
- [../252-_error_rows/design.md](../252-_error_rows/design.md)의 모든 칸의 표시값과 고정 행 읽기
- [../60-_footer_box/design.md](../60-_footer_box/design.md)의 같은 위치의 꼬리말과 인쇄 번호 확인
- [../326-_byte_stride/design.md](../326-_byte_stride/design.md)의 이웃한 바이트 위치와 길이의 연속성 확인

## 사용 조건과 보장

- 사용 전 조건: 양쪽은 같은 절의 판독된 직접 대상 표 두 개다. 다른 연결이 없고 열 위치·반복 머리글 한 행과 양쪽 표의 닫힌 경계가 일치해야 한다.
- 정상 완료 시 보장: 지정한 모든 조건을 만족할 때에만 참이다.
- 실패 시 보장: 근거가 모자라거나 충돌하면 거짓이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 기존 표 병합의 다른 요건과 같은 절인지를 확인하고 앞뒤 두 표의 원문과 뒤쪽 반복 머리행을 보존한다.

## 호출 정의

```python
def _algorithm_continues(
    left: Element, right: Element, previous: LayoutPage, page: LayoutPage, bottom: float, ys: list[float],
) -> bool:
    ...
```

모듈 함수이므로 암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `left`
  - 타입: `Element`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 표제와 일곱 필드가 있는 첫 표
- `right`
  - 타입: `Element`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 반복 머리글과 긴 행부터 시작하는 뒤쪽 표
- `previous`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 앞쪽 원문 배치와 여백 번호
- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 바로 다음 쪽의 원문과 여백 번호
- `bottom`
  - 타입: `float`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 앞쪽 표의 아래 좌표
- `ys`
  - 타입: `list[float]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 뒤쪽 표의 머리 위부터 마지막 행 끝까지 다섯 세로 위치

## 반환값

- 정확한 타입: `bool`
- 지정한 모든 조건을 만족할 때에만 참이다.
- 근거가 모자라거나 충돌하면 거짓이다.

## 상태·외부 변화

입력과 그 내부 자료를 변경하지 않는다. 파일이나 네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md) | `Element` 앞뒤의 표와 원문 표제 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/19-textcontent/design.md](../../../01-types/19-textcontent/design.md) | `TextContent` 표제와 선택 표식 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md) | `TableContent` 표의 열·행·머리글·셀 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 원문 조각과 문자 ID | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage` 쪽의 배치와 원문 후보 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 원문 좌표 네 개로 나타낸 영역 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../413-_page_table/design.md](../413-_page_table/design.md) | 인쇄된 칸과 문자 단위 근거 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../413-_page_table/design.md](../413-_page_table/design.md) | 인쇄된 칸과 문자 단위 근거 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../414-_page_columns/design.md](../414-_page_columns/design.md) | 이중 테두리의 원래 열 좌표 대조 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../414-_page_columns/design.md](../414-_page_columns/design.md) | 이중 테두리의 원래 열 좌표 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../252-_error_rows/design.md](../252-_error_rows/design.md) | 모든 칸의 표시값과 고정 행 읽기 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../252-_error_rows/design.md](../252-_error_rows/design.md) | 모든 칸의 표시값과 고정 행 읽기 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../60-_footer_box/design.md](../60-_footer_box/design.md) | 같은 위치의 꼬리말과 인쇄 번호 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../60-_footer_box/design.md](../60-_footer_box/design.md) | 같은 위치의 꼬리말과 인쇄 번호 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../326-_byte_stride/design.md](../326-_byte_stride/design.md) | 이웃한 바이트 위치와 길이의 연속성 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../326-_byte_stride/design.md](../326-_byte_stride/design.md) | 이웃한 바이트 위치와 길이의 연속성 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 앞 표는 표식 없는 NEGOTIATE_ALGORITHMS request message format이라는 표제가 필요하다. 뒤에는 표제와 여백 번호가 없고 경계 다섯 개가 있어야 한다. 두 쪽은 연속하고 원문 쪽 번호가 인쇄 번호와 같으며 크기는 612×792포인트여야 한다.
2. [../413-_page_table/design.md](../413-_page_table/design.md)에 두 표와 각각의 원문 쪽, Helvetica-Bold를 전달한다. 모든 칸의 인용이 표제 또는 쪽 시작부터 끝까지 이어져야 한다. [../414-_page_columns/design.md](../414-_page_columns/design.md)로 두 표의 실제 열 경계가 있고 모두 같은지 확인한다.
3. [../252-_error_rows/design.md](../252-_error_rows/design.md)로 읽은 두 표는 머리를 포함해 각각 8행과 4행이고, Offset, Field, Size (bytes), Value를 머리행으로 사용해야 한다. [../60-_footer_box/design.md](../60-_footer_box/design.md)에 두 쪽을 각각 전달해 같은 꼬리말 위치를 얻는다.
4. 앞 표 아랫변은 쪽 높이 60% 이상 80% 미만이다. 뒤 표는 위쪽 91.125포인트에서 머리행 높이 21포인트로 시작해 각 행의 높이가 양수이고 꼬리말 위에서 끝나야 한다. 뒤쪽 첫 데이터 행 높이가 앞쪽 남은 높이를 초과해야 한다. 뒤 표 시작과 머리행 높이는 0.01포인트까지 허용한다. 이 두 허용차와 남은 높이 비교에서 10억분의 1포인트까지는 같은 값으로 본다.
5. 두 표에서 반복 머리를 뺀 열 순서대로 아래 열 필드와 바이트 수가 일치해야 한다. 첫 위치가 0이고 둘째 값은 공백을 뺀 `0xE3=NEGOTIATE_ALGORITHMS`여야 한다. [../326-_byte_stride/design.md](../326-_byte_stride/design.md)로 모든 이웃 행 사이의 위치와 길이가 이어지는지 확인한다.

```text
SPDMVersion 1, RequestResponseCode 1, Param1 1, Param2 1
Length 2, MeasurementSpecification 1, Reserved 1
BaseAsymAlgo 4, BaseHashAlgo 4, Reserved 12
```

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| algorithm-continues | 고정된 바이트와 실제 행 높이가 이어지는 협상 요청 표 | 다음 첫 행이 들어가지 않으면 참 | 두 쪽의 머리와 열, 표제·여백 번호 및 끝에서 시작까지의 원문을 대조한다. |
| algorithm-continues-hold | 높이가 충분함, 다른 요청, 위치·열·원문 번호 불일치 | 거짓 | 남은 공간의 경계와 표제의 필드명·길이 및 앞뒤 이중선을 바꿔 확인한다. |
