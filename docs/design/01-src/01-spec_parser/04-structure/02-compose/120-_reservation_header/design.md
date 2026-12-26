# _reservation_header 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._reservation_header`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 예약별 명령 처리 표의 두 머리행과 본문의 명령 분류를 구분한다.
- 호출 형태: 모듈 내부 일반 함수
- 실행 형태: 동기 일반 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다.

## 참조 계약

- [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md)의 칸의 범위·표시 문자열과 판독 상태 계약을 따른다.
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 원문 쪽·위치와 문자 순서 계약을 따른다.
- [../411-_reservation_titles/design.md](../411-_reservation_titles/design.md)의 5칸 예약 머리글 비교를 따른다.

## 사용 조건과 보장

- 사용 전 조건: 9열 표의 첫 세 행에 굵은 글자가 있고 자식 표가 없다.
- 정상 완료 시 보장: 두 머리행과 시작 분류에 따른 명령 행이 모두 확인될 때만 참이다.
- 실패 시 보장: 입력을 수정하지 않는다. 계약 위반 등 예기치 않은 예외는 호출자에게 전달한다.
- 호출자 책임: 처음 두 행만 머리글로 지정하고 나머지 분류 행을 그대로 둔다.

## 호출 정의

```python
def _reservation_header(cells: list[Cell], start: str = "Copy") -> bool:
    ...
```

## 매개변수

### 필수 매개변수

- `cells`
  - 타입: `list[Cell]`
  - 전달 방식: 위치 또는 이름
  - 의미: 표에 배정된 셀 전체
  - 제약: 머리행 후보와 셀 판독 결과가 정해진 격자다.

### 선택 매개변수

- `start`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름
  - 기본값: `"Copy"`
  - 의미·제약: 기존 표는 Copy이고, 분할된 표는 전체 명령 행과 표제를 확인한 Read 또는 Write다.

## 반환값

예약별 공통 머리행과 명령 분류의 구성이 맞으면 참인 bool이다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md) | 칸의 범위·표시 문자열과 판독 상태 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | 원문 쪽·위치와 문자 순서 | 계약·선언 | 구현 착수 전 |
| [../411-_reservation_titles/design.md](../411-_reservation_titles/design.md) | 예약별 명령 처리 표의 다섯 머리글이 인쇄한 순서와 일치하는지 대조한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../411-_reservation_titles/design.md](../411-_reservation_titles/design.md) | 예약별 명령 처리 표의 다섯 머리글이 인쇄한 순서와 일치하는지 대조한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 0행은 첫 열이 두 행에 걸친 NVMe Command이며 그 뒤에 두 열씩 합친 네 종류의 예약 제목이 순서대로 있어야 한다. Write Exclusive와 Exclusive Access를 먼저 두고 이어서 각각 Registrants Only와 All Registrants를 함께 나타낸다.
   - [../411-_reservation_titles/design.md](../411-_reservation_titles/design.md)에 왼쪽부터 다섯 칸의 문구를 전달해 순서와 공백을 정리한 원문을 확인한다.
2. 1행은 두 번째 열부터 세로 270도 한 칸씩 Non-Registrant와 Registrant가 네 번 반복해야 한다. 다른 확인 대상 칸은 모두 수평이고 각 칸에 읽을 수 있는 원문 내용이 있어야 한다.
3. Copy로 시작하는 표에서 0부터 센 2·4·6행은 각각 Copy Command Group, Read Command Group, Write Command Group 하나가 전체 폭에 놓여야 한다. 각 제목의 행·열 범위와 공백을 정리한 문구를 대조한다.
4. 시작 분류가 Read이면 23칸 중 2행이 Read Command Group, Write이면 53칸 중 2·4·7행이 각각 Write Command Group, Reservation Command Groups, All Other Commands Group이어야 한다. 분류 행마다 전체 폭의 한 칸만 있어야 한다. 시작 분류가 세 종류 외이면 거짓이다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| groups | 두 머리행 아래에 복사·읽기·쓰기 분류가 있는 표와 다른 다단 표 | 전체 구성이 맞는 표의 세 번째 행은 분류명이다. | Base 423쪽과 NVM Command 95쪽에서 제목과 분류의 병합 범위와 내용을 각각 바꾸어 대조한다. |
| groups-split | 23칸 읽기 표와 53칸 쓰기 표 | 첫 두 행이 공통이고 각 분류가 제 위치에 있어야 참 | 분류 행의 회전·빈 칸·병합·글자와 머리 순서 및 개별 판정 행을 대조한다. |
