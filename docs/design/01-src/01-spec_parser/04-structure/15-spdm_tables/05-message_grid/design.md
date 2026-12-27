# spec_parser.structure.spdm_tables.message_grid 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.spdm_tables.message_grid`
- 구현 위치: [../../../../../../../src/spec_parser/structure/spdm_tables.py](../../../../../../../src/spec_parser/structure/spdm_tables.py)
- 동작: 원래 칸이 문자를 자를 때만 인쇄 경계와 공통 메시지의 원문을 대조해 새 격자를 구한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md)의 Python 3.12 가상환경을 사용한다. 가시 쪽의 길이와 좌표 단위는 포인트다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box`의 원문 위치와 자료 구조를 참조한다.
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate`의 원문 위치와 자료 구조를 참조한다.
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage`의 원문 위치와 자료 구조를 참조한다.
- [../01-_printed_rows/design.md](../01-_printed_rows/design.md)에 따라 후보 전폭과 전고를 잇는 이중선 및 내부 세로선 양 끝의 모서리로 실제 칸을 구한다.
- [../02-_cell_letters/design.md](../02-_cell_letters/design.md)에 따라 모든 문자가 한 칸 안에 있고 행·열 순서로 원문 번호가 연속할 때 칸별 문자열을 반환한다.
- [../03-_field_partitions/design.md](../03-_field_partitions/design.md)에 따라 검출 칸과 인쇄 칸의 대응을 확인하고 세 줄 코드의 양끝 배경이 만든 분할만 허용한다.
- [../04-_message_fields/design.md](../04-_message_fields/design.md)에 따라 요청 뒷부분, 서명 속성 또는 공통 필드의 머리와 각 행의 필드 순서를 대조한다.

## 사용 조건과 보장

- 사용 전 조건: 여백 번호를 사용하는 SPDM의 겹치지 않는 단일 후보를 전달한다.
- 정상 완료 시 보장: 새 외곽과 열 우선의 칸을 함께 돌려준다.
- 실패 시 보장: 회복 근거가 모자라거나 정상인 후보는 None이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 판정 범위 밖의 원래 후보와 검수 근거를 유지한다.

## 호출 정의

```python
def message_grid(
    page: LayoutPage, candidate: TableCandidate, excluded: set[str],
) -> tuple[Box, tuple[Box, ...]] | None:
    ...
```

암묵적인 수신 객체가 없다. 인자는 선언한 순서에 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 대상의 인쇄선·원문 문자·여백 번호를 보존한 한 쪽
- `candidate`
  - 타입: `TableCandidate`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 한 쪽의 원래 검출 후보. 칸 순서와 외곽을 보존한다.
- `excluded`
  - 타입: `set[str]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 표가 사용할 수 없는 머리·꼬리말, 여백 및 절 제목의 문자 ID

## 반환값

- 정확한 타입: `tuple[Box, tuple[Box, ...]] | None`
- 새 외곽과 열 우선의 칸을 함께 돌려준다.
- 회복 근거가 모자라거나 정상인 후보는 None이다.

## 상태·외부 변화

입력과 그 내부 객체를 변경하지 않는다. 호출별 지역 자료만 만들며 파일·네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box`의 원문 위치와 자료 구조 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md) | `TableCandidate`의 원문 위치와 자료 구조 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage`의 원문 위치와 자료 구조 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../01-_printed_rows/design.md](../01-_printed_rows/design.md) | 후보 전폭과 전고를 잇는 이중선 및 내부 세로선 양 끝의 모서리로 실제 칸을 구한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../01-_printed_rows/design.md](../01-_printed_rows/design.md) | 후보 전폭과 전고를 잇는 이중선 및 내부 세로선 양 끝의 모서리로 실제 칸을 구한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../02-_cell_letters/design.md](../02-_cell_letters/design.md) | 모든 문자가 한 칸 안에 있고 행·열 순서로 원문 번호가 연속할 때 칸별 문자열을 반환한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../02-_cell_letters/design.md](../02-_cell_letters/design.md) | 모든 문자가 한 칸 안에 있고 행·열 순서로 원문 번호가 연속할 때 칸별 문자열을 반환한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../03-_field_partitions/design.md](../03-_field_partitions/design.md) | 검출 칸과 인쇄 칸의 대응을 확인하고 세 줄 코드의 양끝 배경이 만든 분할만 허용한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../03-_field_partitions/design.md](../03-_field_partitions/design.md) | 검출 칸과 인쇄 칸의 대응을 확인하고 세 줄 코드의 양끝 배경이 만든 분할만 허용한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../04-_message_fields/design.md](../04-_message_fields/design.md) | 요청 뒷부분, 서명 속성 또는 공통 필드의 머리와 각 행의 필드 순서를 대조한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../04-_message_fields/design.md](../04-_message_fields/design.md) | 요청 뒷부분, 서명 속성 또는 공통 필드의 머리와 각 행의 필드 순서를 대조한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 후보 10·34칸은 다섯 열, 16칸은 네 열, 12칸은 세 열이어야 한다. 실패한 쪽과 누락 칸을 제외한다.
2. 인쇄 격자, 후보 조각의 대응, 행·열 순서의 문자 및 메시지 필드를 차례로 확인한다. 한 칸도 비어 있으면 안 된다.
3. 각 문자의 중심은 원래 열 안에 엄격히 속하며 제외 문자와 겹치지 않아야 한다. 글자 상자가 후보의 열을 하나 이상 벗어났을 때만 보정한다.
4. 인쇄선의 중심으로 내부 경계를 교체한다. 왼쪽 외곽을 보존하고 맨 오른쪽 글자가 잘렸을 때만 오른쪽을 인쇄 외곽으로 확장한다. 호출자는 전체 문자 포함과 주변 충돌을 다시 확인한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| message_grid-01 정상 | 머리만 잘린 Field, B와 오른쪽 끝의 l | 각각 4열·5열·3열 복원 | 원문 ID와 열 번호 및 원래 후보 불변을 대조한다. |
| message_grid-02 보류 | 중심 소속 변경, 제외 문자 혼입, 다른 표 또는 잘림 없는 후보 | None | 문자를 경계에 놓고 머리와 인쇄선을 바꾼다. |
