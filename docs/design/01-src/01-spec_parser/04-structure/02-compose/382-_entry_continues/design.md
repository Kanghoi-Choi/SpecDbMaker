# spec_parser.structure.compose._entry_continues 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._entry_continues`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 측정 로그 항목의 첫 데이터 행이 긴 뒤쪽 표를 앞의 표제와 원문·여백·인쇄 구분선으로 연결할지 판정한다.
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
- [../381-_entry_series/design.md](../381-_entry_series/design.md)의 두 표의 필드·표제와 바이트 위치 확인
- [../60-_footer_box/design.md](../60-_footer_box/design.md)의 꼬리말 구분선과 쪽 번호 확인
- [../380-_entry_print/design.md](../380-_entry_print/design.md)의 양쪽 표의 원문과 문자 번호 대조
- [../254-_error_margin/design.md](../254-_error_margin/design.md)의 표제와 인쇄된 왼쪽 여백 번호의 문자·위치 대조

## 사용 조건과 보장

- 사용 전 조건: 양쪽은 같은 절의 판독된 직접 대상 표 두 개다. 다른 연결이 없고 열 위치·반복 머리글 한 행과 양쪽 표의 닫힌 경계가 일치해야 한다.
- 정상 완료 시 보장: 지정한 모든 조건을 만족할 때에만 참이다.
- 실패 시 보장: 근거가 모자라거나 충돌하면 거짓이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 입력 자료를 보존하고 보류 시 기존 후보를 사용한다.

## 호출 정의

```python
def _entry_continues(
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
  - 의미·제약: 한 행의 데이터와 표제가 있는 앞쪽 표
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
| [../381-_entry_series/design.md](../381-_entry_series/design.md) | 두 표의 필드·표제와 바이트 위치 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../381-_entry_series/design.md](../381-_entry_series/design.md) | 두 표의 필드·표제와 바이트 위치 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../60-_footer_box/design.md](../60-_footer_box/design.md) | 꼬리말 구분선과 쪽 번호 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../60-_footer_box/design.md](../60-_footer_box/design.md) | 꼬리말 구분선과 쪽 번호 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../380-_entry_print/design.md](../380-_entry_print/design.md) | 양쪽 표의 원문과 문자 번호 대조 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../380-_entry_print/design.md](../380-_entry_print/design.md) | 양쪽 표의 원문과 문자 번호 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../254-_error_margin/design.md](../254-_error_margin/design.md) | 표제와 인쇄된 왼쪽 여백 번호의 문자·위치 대조 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../254-_error_margin/design.md](../254-_error_margin/design.md) | 표제와 인쇄된 왼쪽 여백 번호의 문자·위치 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 병합되지 않은 두 표 중 앞쪽에만 별도 표식 없는 표제가 있어야 한다. 두 쪽은 연속한 정상 612×792포인트 쪽으로, 인쇄 쪽 번호와 실제 번호가 같고 여백 번호가 있어야 한다. 공백을 정리한 표제와 두 표에 대해 [../381-_entry_series/design.md](../381-_entry_series/design.md)에서 필드 순서를 확인한다.
2. [../60-_footer_box/design.md](../60-_footer_box/design.md)에서 인쇄 쪽 번호 위의 독립된 구분선이 양쪽에서 같은 위치인지 확인한다. 앞 표가 쪽 높이의 60% 이상 80% 미만에서 끝나야 한다. 뒤쪽 표는 91.125포인트에서 시작하고 머리 높이가 21포인트다. 길이 차이는 0.01포인트 이내다. 다섯 위치가 순증가하며 표 전체가 구분선 위에 있어야 한다.
3. 반복 머리글을 제외한 첫 데이터 행의 높이를 앞의 남은 공간과 비교한다. 앞의 마지막 행 바로 다음에 놓으면 실제 구분선 위쪽을 넘어야 한다. 수치 허용 범위와 넘침 조건에서 표현 오차 0.000000001포인트를 고려한다.
4. 앞의 마지막 여백 번호는 한 줄짜리 표제와 높이가 겹치고 표의 아랫끝보다 위여야 한다. [../254-_error_margin/design.md](../254-_error_margin/design.md)에서 표제 직전의 세 글자가 맞아야 한다. 0으로 시작하지 않는 세 자리 정수 뒤에 이어지는 번호가 다음 쪽 표 아래 첫 여백 세 자리 번호여야 한다. 두 번호가 수평이고 앞의 좌우 위치가 35.25와 51.513포인트에 맞으며 서로 정렬되어야 한다. 가로 위치는 0.01포인트까지 허용한다. [../380-_entry_print/design.md](../380-_entry_print/design.md)로 각 쪽의 문자 순서를 확인한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| entry-overflow | 앞에 데이터 한 행, 뒤에 머리와 긴 세부 설명이 있는 세 행 | 실제 인쇄 구분선을 넘는 경우 참 | 양쪽 표·표제·여백 번호·인쇄 근거와 남은 높이를 대조한다. |
| entry-no-overflow | 여유가 있거나 정확히 맞음·다른 표제·번호·병합·위치·글자 | 거짓 | 경계값과 표제 누락·다른 판면·인쇄 구분선 및 글자 변경을 비교한다. |
| entry-margin | 본문과 중복한 여백 문자, 여백 위치 이동, 잘못된 방향 | 거짓 | 양쪽 원문 여백 번호의 문자 번호·각도·가로 위치를 바꾸어 확인한다. |
