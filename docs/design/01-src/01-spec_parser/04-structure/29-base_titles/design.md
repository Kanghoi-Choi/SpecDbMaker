# base_titles.py 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 소스 파일
- 이름: `spec_parser.structure.base_titles`
- 구현 위치: [../../../../../../src/spec_parser/structure/base_titles.py](../../../../../../src/spec_parser/structure/base_titles.py)
- 역할: NVMe Base에서 인접 쪽의 독립된 표제와 필드 경계를 확인한다.
- 직접 구현하는 범위: 타입 평가 연기, 표준 모듈과 자료형 참조 및 함수 선언
- 하위가 담당하는 범위: 표제와 머리의 원문 연결, 행과 끝 값, 비트 폭 및 다음 정의의 첫 값, 완료 큐의 눈금과 LBA 예시의 검증

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다. 입력은 대상 절을 제한하지 않은 NVMe Base의 인접한 두 물리 쪽이다.

## 참조 계약

[../../01-types/design.md](../../01-types/design.md)의 쪽·표·글줄·셀·조각과 병합 계보를 따른다. 원문 문자열은 직접 공백을 포함한 인쇄 순서로 대조한다. 위치는 가시 쪽 왼쪽 위에서 잰 포인트이며 행·열은 0에서 시작한다.

## 사용 조건과 보장

- 사용 전 조건: 조립한 두 대상과 원문 쪽이 주어지며 양쪽 경계가 닫혀 있다.
- 정상 완료 시 보장: 두 표의 번호와 실제 양 끝이 각각 독립적인 경우만 구별한다.
- 실패 시 보장: 입력과 외부 상태를 유지한다. 불러오기 또는 내부 예외를 호출자에게 전달한다.
- 사용자 책임: 구별이 되지 않으면 기존의 쪽 연결 판정을 계속한다. 표제·원문·계보·기존의 다른 검수 지적은 보존한다.

## 공개 인터페이스

| 공개 이름 | 종류·역할 | 정의 위치·계약 | 공개 방식 |
| --- | --- | --- | --- |
| `separate_titles` | 두 쪽에서 서로 다른 표제와 독립된 필드가 확인된 두 표를 구별한다. | [16-separate_titles/design.md](16-separate_titles/design.md) | 직접 정의 |

## import·참조

| 가져오는 대상 | 원본·경로 | 가져오는 조건·시점 | 용도 |
| --- | --- | --- | --- |
| `from __future__ import annotations` | Python 표준 | 항상·컴파일 시 | 타입 평가를 연기한다. |
| `import re` | Python 표준 | 항상·실행용 | 그림 번호·문자 ID·값과 비트 표현을 대조한다. |
| `from spec_parser.types import Element, LayoutPage, Line, TableContent` | [../../01-types/design.md](../../01-types/design.md) | 항상·실행용 | 표제, 쪽과 직접 원문 및 표를 읽는다. |

## 초기화·진입점

참조 모듈을 가져와 함수를 정의한다. 외부 입력이나 파일에 접근하지 않는다.

## 하위 설계

| 순서·이름 | 종류 | 역할 | 설계서 | 구현 위치 |
| --- | --- | --- | --- | --- |
| 01 `_title_lines` | 함수 | 해당 쪽에 인쇄된 한 줄 또는 두 줄의 표제를 순서대로 찾는다. | [01-_title_lines/design.md](01-_title_lines/design.md) | [../../../../../../src/spec_parser/structure/base_titles.py](../../../../../../src/spec_parser/structure/base_titles.py) |
| 02 `_direct_title` | 함수 | 표제의 원문 ID가 바로 다음 열 이름의 첫 글자까지 이어지는지 확인한다. | [02-_direct_title/design.md](02-_direct_title/design.md) | [../../../../../../src/spec_parser/structure/base_titles.py](../../../../../../src/spec_parser/structure/base_titles.py) |
| 03 `_boundary_title` | 함수 | 물리 쪽에서 표제·격자·첫 열의 소속이 확인된 표의 번호와 이름을 구한다. | [03-_boundary_title/design.md](03-_boundary_title/design.md) | [../../../../../../src/spec_parser/structure/base_titles.py](../../../../../../src/spec_parser/structure/base_titles.py) |
| 04 `_bits_width` | 함수 | 두 열의 비트 범위를 확인해 0까지 연속하는 전체 폭을 구한다. | [04-_bits_width/design.md](04-_bits_width/design.md) | [../../../../../../src/spec_parser/structure/base_titles.py](../../../../../../src/spec_parser/structure/base_titles.py) |
| 05 `_word_field` | 함수 | 비트 폭과 표제에서 명령과 포인터 종류 또는 명령어 번호를 구한다. | [05-_word_field/design.md](05-_word_field/design.md) | [../../../../../../src/spec_parser/structure/base_titles.py](../../../../../../src/spec_parser/structure/base_titles.py) |
| 06 `_separate_words` | 함수 | 두 표가 같은 명령에서 서로 다른 완전한 비트 필드를 설명하는지 판별한다. | [06-_separate_words/design.md](06-_separate_words/design.md) | [../../../../../../src/spec_parser/structure/base_titles.py](../../../../../../src/spec_parser/structure/base_titles.py) |
| 07 `_column_unit` | 함수 | 첫 행의 실제 너비와 이름으로 위치·값·상태 열의 단위를 판정한다. | [07-_column_unit/design.md](07-_column_unit/design.md) | [../../../../../../src/spec_parser/structure/base_titles.py](../../../../../../src/spec_parser/structure/base_titles.py) |
| 08 `_boundary_row` | 함수 | 경계를 마주하는 끝 행과 첫 데이터 행에서 원문과 단위를 확인한다. | [08-_boundary_row/design.md](08-_boundary_row/design.md) | [../../../../../../src/spec_parser/structure/base_titles.py](../../../../../../src/spec_parser/structure/base_titles.py) |
| 09 `_value_ends` | 함수 | FFh까지 끝난 값 목록과 다른 상태·사건 정의의 시작을 구분한다. | [09-_value_ends/design.md](09-_value_ends/design.md) | [../../../../../../src/spec_parser/structure/base_titles.py](../../../../../../src/spec_parser/structure/base_titles.py) |
| 10 `_parameter_ends` | 함수 | 명령 비트의 끝과 로그·자료 구조·사건 값의 시작을 확인한다. | [10-_parameter_ends/design.md](10-_parameter_ends/design.md) | [../../../../../../src/spec_parser/structure/base_titles.py](../../../../../../src/spec_parser/structure/base_titles.py) |
| 11 `_command_ends` | 함수 | 명령의 마지막 비트와 대응하는 데이터의 첫 바이트를 구분한다. | [11-_command_ends/design.md](11-_command_ends/design.md) | [../../../../../../src/spec_parser/structure/base_titles.py](../../../../../../src/spec_parser/structure/base_titles.py) |
| 12 `_detail_start` | 함수 | 바이트 목록이 끝난 뒤의 독립 비트 필드와 상태별 응답 정의를 확인한다. | [12-_detail_start/design.md](12-_detail_start/design.md) | [../../../../../../src/spec_parser/structure/base_titles.py](../../../../../../src/spec_parser/structure/base_titles.py) |
| 13 `_entry_start` | 함수 | 목록·로그·오류 정보 뒤의 독립 항목과 기술자 시작을 확인한다. | [13-_entry_start/design.md](13-_entry_start/design.md) | [../../../../../../src/spec_parser/structure/base_titles.py](../../../../../../src/spec_parser/structure/base_titles.py) |
| 14 `_discovery_start` | 함수 | 검색 로그 한 항목과 전체 로그 또는 확장 속성의 시작을 대조한다. | [14-_discovery_start/design.md](14-_discovery_start/design.md) | [../../../../../../src/spec_parser/structure/base_titles.py](../../../../../../src/spec_parser/structure/base_titles.py) |
| 15 `_distinct_fields` | 함수 | 단위와 표제에 맞는 두 독립 필드의 경계인지 판정한다. | [15-_distinct_fields/design.md](15-_distinct_fields/design.md) | [../../../../../../src/spec_parser/structure/base_titles.py](../../../../../../src/spec_parser/structure/base_titles.py) |
| 16 `separate_titles` | 함수 | 두 쪽에서 서로 다른 표제와 독립된 필드가 확인된 두 표를 구별한다. | [16-separate_titles/design.md](16-separate_titles/design.md) | [../../../../../../src/spec_parser/structure/base_titles.py](../../../../../../src/spec_parser/structure/base_titles.py) |
| 17 `_queue_body` | 함수 | 완료 큐의 본문 글자가 인쇄한 각 행과 열 안에 들어가는지 확인한다. | [17-_queue_body/design.md](17-_queue_body/design.md) | [../../../../../../src/spec_parser/structure/base_titles.py](../../../../../../src/spec_parser/structure/base_titles.py) |
| 18 `_queue_ruler` | 함수 | 완료 큐 배치도의 비트 눈금과 네 행의 열·이름·인쇄선을 확인한다. | [18-_queue_ruler/design.md](18-_queue_ruler/design.md) | [../../../../../../src/spec_parser/structure/base_titles.py](../../../../../../src/spec_parser/structure/base_titles.py) |
| 19 `_range_fields` | 함수 | LBA 범위와 상태 예시에서 첫 필드 및 각 기술자의 안표 소속을 대조한다. | [19-_range_fields/design.md](19-_range_fields/design.md) | [../../../../../../src/spec_parser/structure/base_titles.py](../../../../../../src/spec_parser/structure/base_titles.py) |

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../01-types/design.md](../../01-types/design.md) | 배치와 표, 문자와 머리의 계약 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../01-types/design.md](../../01-types/design.md) | 병합 계보와 실제 격자 및 셀 | 구현 완료·필수 검증 통과 | 연결 검증 전 |

## 상세 동작

1. 타입 평가를 연기하고 표준 모듈과 자료형을 가져온다. 실패를 호출자에게 전달한다.
2. 함수들을 정의한다. 호출 간에 상태를 공유하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| title-next | 완결된 명령·로그 다음에 오는 새 정의와 독립된 표제 | 선언된 공개 함수가 두 표를 구별한다. | 각 판의 표제 ID, 경계 비트·값·설명과 반복 머리 원문을 비교한다. |
| title-cont | 표제가 달라도 필드가 연장되거나 쪽마다 새 표제와 머리가 확인되지 않음 | 거짓을 반환해 기존 판정에 맡긴다. | 실제 이어지는 표, 제목 속 인용, 같은 번호 및 행 경계를 넘은 글자를 대조한다. |
