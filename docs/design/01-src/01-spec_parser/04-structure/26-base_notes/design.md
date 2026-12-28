# base_notes.py 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 소스 파일
- 이름: `spec_parser.structure.base_notes`
- 구현 위치: [../../../../../../src/spec_parser/structure/base_notes.py](../../../../../../src/spec_parser/structure/base_notes.py)
- 역할: 한 셀 안에서 주 번호나 목록 머리가 이동한 경우의 직접 원문을 대조한다.
- 직접 구현하는 범위: 타입 표기의 평가 연기, 표준 모듈·원문 자료형 참조와 함수 선언
- 하위가 담당하는 범위: 표제와 각 열의 표시, 주 번호와 목록 머리의 높이·위치, 문자 ID의 일치 확인

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경에서 가시 쪽 기준 포인트 좌표와 원문 순서를 사용한다.

## 참조 계약

[../../01-types/design.md](../../01-types/design.md)의 셀 조각과 원문 글자로부터 읽은 글자와 근거를 그대로 유지한다.

## 사용 조건과 보장

- 사용 전 조건: 직접 문자들의 원래 순서와 셀의 소속이 준비됐다.
- 정상 완료 시 보장: 원문과 인쇄 위치가 확인된 셀의 주 번호와 목록 머리 경계만 반환한다.
- 실패 시 보장: 원본·외부 상태를 유지하고 불러오기 실패는 호출자에게 전달한다.
- 사용자 책임: 호출자가 명칭을 구성하는 줄과 주 번호를 분리하고 원문 공백을 보존한다.

## 공개 인터페이스

| 공개 이름 | 종류·역할 | 정의 위치·계약 | 공개 방식 |
| --- | --- | --- | --- |
| `note_cuts` | 같은 칸에 직접 인쇄한 주 번호의 글자 순서를 복원할 경계를 구한다. | [03-note_cuts/design.md](03-note_cuts/design.md) | 직접 정의 |
| `event_notes` | 네임스페이스 변경 사건의 네 설명 안에서 그림 인용과 주 번호의 문자 경계를 찾는다. | [05-event_notes/design.md](05-event_notes/design.md) | 직접 정의 |
| `prp_cuts` | 공통 명령 PRP2 설명에서 네 목록 머리의 인쇄 위치와 순서를 확인한다. | [07-prp_cuts/design.md](07-prp_cuts/design.md) | 직접 정의 |
| `related_marks` | 필드와 행, 주 숫자의 인쇄 위치가 일치하면 원문 조각을 복원할 경계를 구한다. | [11-related_marks/design.md](11-related_marks/design.md) | 직접 정의 |

## import·참조

| 가져오는 대상 | 원본·경로 | 가져오는 조건·시점 | 용도 |
| --- | --- | --- | --- |
| `from __future__ import annotations` | Python 표준 | 항상·컴파일 시 | 타입 평가를 연기한다. |
| `import re` | Python 표준 | 항상·실행용 | 문자 ID와 서체, 번호 표제를 대조한다. |
| `from spec_parser.types import Cell, Char` | [../../01-types/design.md](../../01-types/design.md) | 항상·실행용 | 읽은 칸과 인쇄 글자를 나타낸다. |

## 초기화·진입점

불러올 때 참조 대상을 준비하고 함수를 선언한다. 직접 실행해도 문서를 처리하지 않는다.

## 하위 설계

| 순서·이름 | 종류 | 역할 | 설계서 | 구현 위치 |
| --- | --- | --- | --- | --- |
| 01 `_field_note` | 함수 | 열과 표시 이름에 대응하는 원문 주 번호를 확인한다. | [01-_field_note/design.md](01-_field_note/design.md) | [../../../../../../src/spec_parser/structure/base_notes.py](../../../../../../src/spec_parser/structure/base_notes.py) |
| 02 `_note_height` | 함수 | 명칭·주 번호와 줄 끝 공백의 기준선을 대조한다. | [02-_note_height/design.md](02-_note_height/design.md) | [../../../../../../src/spec_parser/structure/base_notes.py](../../../../../../src/spec_parser/structure/base_notes.py) |
| 03 `note_cuts` | 함수 | 같은 칸에 직접 인쇄한 주 번호의 글자 순서를 복원할 경계를 구한다. | [03-note_cuts/design.md](03-note_cuts/design.md) | [../../../../../../src/spec_parser/structure/base_notes.py](../../../../../../src/spec_parser/structure/base_notes.py) |
| 04 `_event_marker` | 함수 | 변경 사건의 그림 인용 끝과 괄호 사이에 든 주 1을 글자 크기·간격·높이로 구분한다. | [04-_event_marker/design.md](04-_event_marker/design.md) | [../../../../../../src/spec_parser/structure/base_notes.py](../../../../../../src/spec_parser/structure/base_notes.py) |
| 05 `event_notes` | 함수 | 네임스페이스 변경 사건의 네 설명 안에서 그림 인용과 주 번호의 문자 경계를 찾는다. | [05-event_notes/design.md](05-event_notes/design.md) | [../../../../../../src/spec_parser/structure/base_notes.py](../../../../../../src/spec_parser/structure/base_notes.py) |
| 06 `_ordered_cuts` | 함수 | 한 칸 안의 지정한 글자만 순서를 달리 읽은 경우 원문 차례의 조각 경계를 구한다. | [06-_ordered_cuts/design.md](06-_ordered_cuts/design.md) | [../../../../../../src/spec_parser/structure/base_notes.py](../../../../../../src/spec_parser/structure/base_notes.py) |
| 07 `prp_cuts` | 함수 | 공통 명령 PRP2 설명에서 네 목록 머리의 인쇄 위치와 순서를 확인한다. | [07-prp_cuts/design.md](07-prp_cuts/design.md) | [../../../../../../src/spec_parser/structure/base_notes.py](../../../../../../src/spec_parser/structure/base_notes.py) |
| 08 `_command_marks` | 함수 | 명령과 상태 설명에서 주 번호에 해당하는 반열린 위치 구간을 찾는다. | [08-_command_marks/design.md](08-_command_marks/design.md) | [../../../../../../src/spec_parser/structure/base_notes.py](../../../../../../src/spec_parser/structure/base_notes.py) |
| 09 `_row_marks` | 함수 | 명령·로그·지원 요건의 같은 행을 대조해 주가 붙은 원문 구간을 찾는다. | [09-_row_marks/design.md](09-_row_marks/design.md) | [../../../../../../src/spec_parser/structure/base_notes.py](../../../../../../src/spec_parser/structure/base_notes.py) |
| 10 `_raised_span` | 함수 | 주 구간 전체의 글꼴과 높이, 바로 앞뒤 글자와의 간격을 대조한다. | [10-_raised_span/design.md](10-_raised_span/design.md) | [../../../../../../src/spec_parser/structure/base_notes.py](../../../../../../src/spec_parser/structure/base_notes.py) |
| 11 `related_marks` | 함수 | 필드와 행, 주 숫자의 인쇄 위치가 일치하면 원문 조각을 복원할 경계를 구한다. | [11-related_marks/design.md](11-related_marks/design.md) | [../../../../../../src/spec_parser/structure/base_notes.py](../../../../../../src/spec_parser/structure/base_notes.py) |
| 12 `_zone_note` | 함수 | 영역 설명자 변경 통지에서 주 2와 함께 이동한 큰 공백을 기준선으로 판정한다. | [12-_zone_note/design.md](12-_zone_note/design.md) | [../../../../../../src/spec_parser/structure/base_notes.py](../../../../../../src/spec_parser/structure/base_notes.py) |
| 13 `_idle_marks` | 함수 | 호스트 요청 뒤의 주 3과 유휴 시간 뒤의 주 4가 같은 크기와 높이인지 함께 확인한다. | [13-_idle_marks/design.md](13-_idle_marks/design.md) | [../../../../../../src/spec_parser/structure/base_notes.py](../../../../../../src/spec_parser/structure/base_notes.py) |

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../01-types/design.md](../../01-types/design.md) | 원문 순서와 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../01-types/design.md](../../01-types/design.md) | 배치 입력과 후보 | 구현 완료·필수 검증 통과 | 연결 검증 전 |

## 상세 동작

1. 타입 표기 평가를 연기하고 표준 모듈, 자료형을 선언 순서로 가져온다. 불러오기 실패는 그대로 전달한다.
2. 함수를 정의한다. 입력을 읽거나 처리 결과를 공유 상태에 저장하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| note | 지원 여부 뒤 주 번호, 오프셋 두 줄 머리 및 안표 이름 | 인쇄된 번호와 앞뒤 명칭의 실제 경계를 구한다. | 명칭과 공백, 위첨자 위치를 대조한다. |
| wrong | 다른 표나 열·서체, 중복된 ID | 수정할 경계가 없다. | 동일한 약호가 다른 문맥에서 나올 때를 함께 확인한다. |
