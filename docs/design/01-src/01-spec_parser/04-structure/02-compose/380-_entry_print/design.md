# spec_parser.structure.compose._entry_print 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._entry_print`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 측정 로그 항목 표의 머리글과 모든 셀을 실제 쪽의 연속된 원문 문자와 대조한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.
- 분해 검토: 원문을 표제·셀 순서대로 모으는 과정과 양끝 문자 경계 확인이 같은 문자 순서를 사용한다. 머리글 서체와 순번 대조는 별도 함수에 맡긴다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md)의 `Element` 표와 표제·원문 조각
- [../../../01-types/19-textcontent/design.md](../../../01-types/19-textcontent/design.md)의 `TextContent` 표제 문구
- [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md)의 `TableContent` 표의 열·행·머리글·셀
- [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md)의 `Cell` 셀의 원문·판독 결과
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 원문 조각과 문자 ID
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 읽은 문자와 배치
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 쪽의 배치와 원문 후보
- [../../../01-types/17-excluded/design.md](../../../01-types/17-excluded/design.md)의 `Excluded` 본문에서 분리한 인쇄 머리말
- [../14-_source_sequence/design.md](../14-_source_sequence/design.md)의 한 쪽의 문자 번호 연속성 대조
- [../333-_byte_heading/design.md](../333-_byte_heading/design.md)의 쪽 맨 위의 반복 머리 39자와 서체 확인

## 사용 조건과 보장

- 사용 전 조건: 두 쪽의 판독된 표에서 중첩과 병합이 없는 모든 칸이 행·열 순서로 존재하는지 별도로 확인한다.
- 정상 완료 시 보장: 지정한 모든 조건을 만족할 때에만 참이다.
- 실패 시 보장: 근거가 모자라거나 충돌하면 거짓이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 입력 자료를 보존하고 보류 시 기존 후보를 사용한다.

## 호출 정의

```python
def _entry_print(element: Element, page: LayoutPage, first: bool) -> bool:
    ...
```

모듈 함수이므로 암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `element`
  - 타입: `Element`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 앞쪽 또는 뒤쪽의 표와 그 표제
- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 표가 인쇄된 쪽의 배치
- `first`
  - 타입: `bool`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 표제가 있는 첫 쪽은 참, 표제를 생략한 다음 쪽은 거짓

## 반환값

- 정확한 타입: `bool`
- 지정한 모든 조건을 만족할 때에만 참이다.
- 근거가 모자라거나 충돌하면 거짓이다.

## 상태·외부 변화

입력과 그 내부 자료를 변경하지 않는다. 파일이나 네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md) | `Element` 표와 표제·원문 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/19-textcontent/design.md](../../../01-types/19-textcontent/design.md) | `TextContent` 표제 문구 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md) | `TableContent` 표의 열·행·머리글·셀 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md) | `Cell` 셀의 원문·판독 결과 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 원문 조각과 문자 ID | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 읽은 문자와 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage` 쪽의 배치와 원문 후보 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/17-excluded/design.md](../../../01-types/17-excluded/design.md) | `Excluded` 본문에서 분리한 인쇄 머리말 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 한 쪽의 문자 번호 연속성 대조 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 한 쪽의 문자 번호 연속성 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../333-_byte_heading/design.md](../333-_byte_heading/design.md) | 쪽 맨 위의 반복 머리 39자와 서체 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../333-_byte_heading/design.md](../333-_byte_heading/design.md) | 쪽 맨 위의 반복 머리 39자와 서체 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 네 열인 표만 처리한다. 첫 쪽의 표제 조각을 먼저 모으고 셀은 원래의 행·열 순서로 모든 본문 조각을 모은다. 쪽 전체에 같은 문자 번호가 두 개 있으면 보류한다.
2. 각 표제와 칸에 같은 쪽의 수평 인쇄가 있어야 한다. 공백을 제외한 인쇄 내용과 출력이 일치해야 한다. 실제 원문 문자는 한 글자씩 수평으로 인쇄되고 조각의 문자 번호와 원문은 공백까지 그대로 일치해야 한다.
3. 첫 쪽에서는 표제부터, 다음 쪽에서는 문자 번호 0부터 [../14-_source_sequence/design.md](../14-_source_sequence/design.md)의 연속성을 대조한다. 다음 쪽은 [../333-_byte_heading/design.md](../333-_byte_heading/design.md)으로 첫 네 칸의 실제 서체와 바이트 머리까지 확인한다.
4. 각 표의 끝 문자는 마침표다. 앞쪽의 마지막 문자 다음 번호는 제외한 머리말의 첫 문자여야 한다. 뒤쪽의 마지막 문자 뒤로 첫 여백 번호 세 글자가 번호 순서대로 이어져야 한다. 마지막 줄 전체가 사라져도 이 양끝 검사를 적용한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| entry-print | 앞 표제·머리글과 두 쪽에 걸친 칸 | 원문과 같은 경우 참 | 행·열 순서와 공백 및 글자별 원문을 비교한다. |
| entry-print-gap | 잘못된 쪽·손상·번호 누락·부적합한 서체 | 거짓 | 첫 번호 변경, 잘못된 글자 및 셀과 중복 번호를 대조한다. |
| entry-end | 마지막 설명의 끝 또는 줄 전체의 문자 누락 | 거짓 | 마침표와 다음 문자 번호 경계, 분리된 머리말·여백 번호의 위치를 바꿔 확인한다. |
