# spec_parser.structure.compose._turn_pair 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._turn_pair`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: SPDM 문단의 표제를 다음 쪽에서 시작하는 같은 절의 표에 연결한 사본을 만든다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md)의 `Element` 파싱한 문단·그림·표 등 요소
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 한 페이지의 배치 분석 결과
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 배치 분석의 줄
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 출력과 연결하는 원문 조각
- [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md)의 `TableContent` 표의 의미 구조
- [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md)의 `Cell` 병합·중첩을 표현하는 표 셀
- [../../../01-types/19-textcontent/design.md](../../../01-types/19-textcontent/design.md)의 `TextContent` 출력 텍스트
- [../../../01-types/57-textrun/design.md](../../../01-types/57-textrun/design.md)의 `TextRun` 공통 줄 연결이 생성하는 문자열·원문 조각·매핑
- [../../../01-types/18-textmap/design.md](../../../01-types/18-textmap/design.md)의 `TextMap` 출력 문자와 원문의 대응
- [../269-_printed_table_label/design.md](../269-_printed_table_label/design.md)의 표제 문단이 굵게 인쇄한 원문 한 줄과 글자 단위로 대응하는지 확인한다.
- [../307-_turn_fields/design.md](../307-_turn_fields/design.md)의 다음 쪽 첫 글자부터 실제 행의 셀 내용과 원문 근거가 같은 순서로 이어지는지 확인한다.
- [../308-_turn_title/design.md](../308-_turn_title/design.md)의 쪽 경계를 사이에 둔 SPDM 무번호 표제와 첫 행의 명칭·형식·내용을 대조한다.
- [../309-_turn_position/design.md](../309-_turn_position/design.md)의 무번호 SPDM 표제 아래 남은 빈 본문과 다음 쪽 위에 이어진 표의 위치를 확인한다.
- [../../05-text/02-join_lines/design.md](../../05-text/02-join_lines/design.md)의 표제 원문 한 줄을 캡션으로 연결

## 사용 조건과 보장

- 사용 전 조건: 실패하지 않은 표 추출과 소속, 다른 요소 및 캡션과의 경쟁을 호출자가 확인한다.
- 정상 완료 시 보장: 표의 ID와 원래 내용 및 표 근거를 유지하고 확인한 표제와 문자 매핑만 더한다.
- 실패 시 보장: 근거가 부족하면 None이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _turn_pair(label: Element, table: Element, line: Line, first: LayoutPage, last: LayoutPage) -> Element | None:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `label`
  - 타입: `Element`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 표 직전에 남은 단일 줄 문단
- `table`
  - 타입: `Element`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 다음 쪽에서 시작하는 확정된 표
- `line`
  - 타입: `Line`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 표제에 대응하는 원래 한 줄
- `first`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 표제 쪽
- `last`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 표 쪽

## 반환값

- 정확한 타입: `Element | None`
- 표의 ID와 원래 내용 및 표 근거를 유지하고 확인한 표제와 문자 매핑만 더한다.
- 근거가 부족하면 None이다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md) | `Element` 파싱한 문단·그림·표 등 요소 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage` 한 페이지의 배치 분석 결과 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 배치 분석의 줄 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 출력과 연결하는 원문 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md) | `TableContent` 표의 의미 구조 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md) | `Cell` 병합·중첩을 표현하는 표 셀 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/19-textcontent/design.md](../../../01-types/19-textcontent/design.md) | `TextContent` 출력 텍스트 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/57-textrun/design.md](../../../01-types/57-textrun/design.md) | `TextRun` 공통 줄 연결이 생성하는 문자열·원문 조각·매핑 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/18-textmap/design.md](../../../01-types/18-textmap/design.md) | `TextMap` 출력 문자와 원문의 대응 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../269-_printed_table_label/design.md](../269-_printed_table_label/design.md) | 표제 문단이 굵게 인쇄한 원문 한 줄과 글자 단위로 대응하는지 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../269-_printed_table_label/design.md](../269-_printed_table_label/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../307-_turn_fields/design.md](../307-_turn_fields/design.md) | 다음 쪽 첫 글자부터 실제 행의 셀 내용과 원문 근거가 같은 순서로 이어지는지 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../307-_turn_fields/design.md](../307-_turn_fields/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../308-_turn_title/design.md](../308-_turn_title/design.md) | 쪽 경계를 사이에 둔 SPDM 무번호 표제와 첫 행의 명칭·형식·내용을 대조한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../308-_turn_title/design.md](../308-_turn_title/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../309-_turn_position/design.md](../309-_turn_position/design.md) | 무번호 SPDM 표제 아래 남은 빈 본문과 다음 쪽 위에 이어진 표의 위치를 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../309-_turn_position/design.md](../309-_turn_position/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../05-text/02-join_lines/design.md](../../05-text/02-join_lines/design.md) | 표제 원문 한 줄을 캡션으로 연결 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../05-text/02-join_lines/design.md](../../05-text/02-join_lines/design.md) | 조각 역할과 매핑 필드의 보존 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 소속이 같은 대상 절로 확정돼 있고 관련 요소나 병합이 없다. 표에는 표제·원소 매핑이 없고 근거 조각이 하나이며 내포·미판독 칸이 없다. 문단은 원문 표제와 일대일로 일치하고 그 조각은 역할·회전을 포함해 원래 한 줄의 조각과 같아야 한다.
2. 표의 조각은 다음 쪽의 evidence다. 첫 쪽에 같은 이름으로 인쇄된 굵은 캡션 후보는 하나다. 쪽 경계의 표제·표 위치를 확인한다. SPDM data types이면 네 행, 제목이 공백과 message format으로 끝나면 머리 포함 세 행, 그 밖에는 두 행을 대조해 인쇄 제목과 내용이 맞아야 한다.
3. join_lines에 원문 한 줄을 튜플로 넘겨 caption 역할과 caption.text 필드로 읽는다. 문구가 원문 그대로이고 조각은 역할만, 매핑은 필드만 달라야 한다. 표의 근거 뒤에 표제 조각을 붙이고 매핑의 조각 번호를 그 위치로 옮긴 표 사본을 반환한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _turn_pair-01 정상 | 앞쪽 마지막 제목과 다음 쪽 바로 이어지는 표 | 표제와 근거가 추가된 사본이다. | 자료형과 메시지·구조·속성 12쌍의 쪽과 셀·소속·순서 및 원래 매핑을 대조한다. |
| _turn_pair-02 보류 | 다른 절·표 내포·관련 항목·이중 표제·근거 불일치·원문 역할과 회전 변조·추출 실패 | None이다. | 판정 조건을 하나씩 바꾸고 원래 요소를 유지하는지 확인한다. |
