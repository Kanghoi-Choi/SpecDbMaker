# spdm_tables.py 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 소스 파일
- 이름: `spec_parser.structure.spdm_tables`
- 구현 위치: [../../../../../../src/spec_parser/structure/spdm_tables.py](../../../../../../src/spec_parser/structure/spdm_tables.py)
- 역할: SPDM의 인쇄 격자, 칸별 문자 순서와 인접 쪽 필드를 대조한다.
- 직접 구현하는 범위: 타입 표기의 평가 연기, 정규식·자료형·dataclasses 참조와 자료형·함수 선언
- 하위가 담당하는 범위: 검출 열 보정, 무번호 표제의 소속, 안내문과 번호 표제를 다음 쪽의 칸에 연결할 근거, 쪽마다 반복되는 머리와 행 분할 및 연속성 판정

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경 및 가시 쪽의 포인트 좌표계를 사용한다.

## 참조 계약

[../../01-types/design.md](../../01-types/design.md)의 원문 문자와 선, 표 후보 및 연결 전 요소를 사용한다.

## 사용 조건과 보장

- 사용 전 조건: 후보와 원문은 같은 배치에서 온 자료여야 한다.
- 정상 완료 시 보장: 원래 후보를 보존하며 인쇄 근거가 확인된 열 또는 연결 여부를 제공한다.
- 실패 시 보장: 모듈 import 실패를 호출자에게 전달한다. 외부 상태를 바꾸지 않는다.
- 사용자 책임: 규격·절·추출 실패와 주변 충돌을 확인하고 병합 후에도 원문 ID와 반복 머리 근거를 보존한다.

## 공개 인터페이스

| 공개 이름 | 종류·역할 | 정의 위치·계약 | 공개 방식 |
| --- | --- | --- | --- |
| `attribute_turn` | 요청 뒤의 속성 표제가 바로 다음 쪽의 세 열과 비트 값에 대응하는지 확인한다. | [08-attribute_turn/design.md](08-attribute_turn/design.md) | 직접 정의 |
| `encapsulated_turn` | 최적화 도해 뒤에 남은 요청 표제와 다음 쪽의 네 필드 및 후속 응답 표제를 확인한다. | [21-encapsulated_turn/design.md](21-encapsulated_turn/design.md) | 직접 정의 |
| `reference_number` | 안내문과 다음 쪽 표에서 대응 관계를 검사할 수 있는 번호 표제만 고른다. | [22-reference_number/design.md](22-reference_number/design.md) | 직접 정의 |
| `reference_turn` | 같은 절의 안내와 한 줄 표제를 다음 쪽 첫 표의 실제 인쇄 근거까지 대조한다. | [28-reference_turn/design.md](28-reference_turn/design.md) | 직접 정의 |
| `message_continues` | 같은 절의 메시지·기능 표가 쪽 아래 여백과 무관하게 인쇄 열과 필드 순서로 이어지는지 확인한다. | [11-message_continues/design.md](11-message_continues/design.md) | 직접 정의 |
| `message_grid` | 원래 칸이 문자를 자를 때만 인쇄 경계와 공통 메시지의 원문을 대조해 새 격자를 구한다. | [05-message_grid/design.md](05-message_grid/design.md) | 직접 정의 |
| `responder_start` | Responder 기능 표가 바이트 0의 처음 세 비트와 해당 역할의 설명으로 시작하는지 본다. | [10-responder_start/design.md](10-responder_start/design.md) | 직접 정의 |
| `TablePart` | 원래 표 후보와 쪽별 인쇄 근거를 보관한다. | [12-tablepart/design.md](12-tablepart/design.md) | 직접 정의 |
| `continued_parts` | 시간표나 알고리즘 요청의 실제 표제부터 마지막 필드까지 인쇄 증거가 완전한 구획을 모은다. | [19-continued_parts/design.md](19-continued_parts/design.md) | 직접 정의 |
| `part_links` | 실제 칸의 원문과 일치하는 연속된 절 내 표에 한해 다음 쪽과 행을 합칠지 기록한다. | [20-part_links/design.md](20-part_links/design.md) | 직접 정의 |

## import·참조

| 가져오는 대상 | 원본·경로 | 가져오는 조건·시점 | 용도 |
| --- | --- | --- | --- |
| annotations | Python 표준 __future__ | 항상·컴파일 시 | 타입 표기 평가 연기 |
| re | Python 표준 라이브러리 | 항상·실행용 | 문자 ID와 여백 번호 확인 |
| dataclass, replace | Python 표준 dataclasses | 항상·실행용 | 쪽별 구획 선언과 분할 여부 사본 생성 |
| Box, Char, Element, Fragment, LayoutPage, Line, TableCandidate, TableContent, TextMap | [../../01-types/design.md](../../01-types/design.md) | 항상·실행용 | 쪽과 원문 칸, 인용 구조 |

## 초기화·진입점

불러올 때 참조를 연결하고 선언을 준비한다. 별도 실행 경로나 가변 공유 상태가 없다.

## 하위 설계

| 번호·이름 | 종류 | 담당 범위 | 설계서 | 구현 위치 |
| --- | --- | --- | --- | --- |
| 01 `spec_parser.structure.spdm_tables._printed_rows` | 함수 | 후보 전폭과 전고를 잇는 이중선 및 내부 세로선 양 끝의 모서리로 실제 칸을 구한다. | [01-_printed_rows/design.md](01-_printed_rows/design.md) | [../../../../../../src/spec_parser/structure/spdm_tables.py](../../../../../../src/spec_parser/structure/spdm_tables.py) |
| 02 `spec_parser.structure.spdm_tables._cell_letters` | 함수 | 모든 문자가 한 칸 안에 있고 행·열 순서로 원문 번호가 연속할 때 칸별 문자열을 반환한다. | [02-_cell_letters/design.md](02-_cell_letters/design.md) | [../../../../../../src/spec_parser/structure/spdm_tables.py](../../../../../../src/spec_parser/structure/spdm_tables.py) |
| 03 `spec_parser.structure.spdm_tables._field_partitions` | 함수 | 검출 칸과 인쇄 칸의 대응을 확인하고 세 줄 코드의 양끝 배경이 만든 분할만 허용한다. | [03-_field_partitions/design.md](03-_field_partitions/design.md) | [../../../../../../src/spec_parser/structure/spdm_tables.py](../../../../../../src/spec_parser/structure/spdm_tables.py) |
| 04 `spec_parser.structure.spdm_tables._message_fields` | 함수 | 요청 뒷부분, 서명 속성 또는 공통 필드의 머리와 각 행의 필드 순서를 대조한다. | [04-_message_fields/design.md](04-_message_fields/design.md) | [../../../../../../src/spec_parser/structure/spdm_tables.py](../../../../../../src/spec_parser/structure/spdm_tables.py) |
| 05 `spec_parser.structure.spdm_tables.message_grid` | 함수 | 원래 칸이 문자를 자를 때만 인쇄 경계와 공통 메시지의 원문을 대조해 새 격자를 구한다. | [05-message_grid/design.md](05-message_grid/design.md) | [../../../../../../src/spec_parser/structure/spdm_tables.py](../../../../../../src/spec_parser/structure/spdm_tables.py) |
| 06 `spec_parser.structure.spdm_tables._fields` | 함수 | 병합이나 미판독이 없는 표의 원문과 표시 문자열을 공백 외의 순서까지 대조한다. | [06-_fields/design.md](06-_fields/design.md) | [../../../../../../src/spec_parser/structure/spdm_tables.py](../../../../../../src/spec_parser/structure/spdm_tables.py) |
| 07 `spec_parser.structure.spdm_tables._page_columns` | 함수 | 반복 머리글과 셀별 인용이 인쇄 격자 안의 원문과 같은 경우에만 실제 가로 위치를 돌려준다. | [07-_page_columns/design.md](07-_page_columns/design.md) | [../../../../../../src/spec_parser/structure/spdm_tables.py](../../../../../../src/spec_parser/structure/spdm_tables.py) |
| 08 `spec_parser.structure.spdm_tables.attribute_turn` | 함수 | 요청 뒤의 속성 표제가 바로 다음 쪽의 세 열과 비트 값에 대응하는지 확인한다. | [08-attribute_turn/design.md](08-attribute_turn/design.md) | [../../../../../../src/spec_parser/structure/spdm_tables.py](../../../../../../src/spec_parser/structure/spdm_tables.py) |
| 09 `spec_parser.structure.spdm_tables._measurement_rows` | 함수 | 측정 요청의 고정 오프셋과 응답의 가변 길이 뒤 서명 위치를 식별한다. | [09-_measurement_rows/design.md](09-_measurement_rows/design.md) | [../../../../../../src/spec_parser/structure/spdm_tables.py](../../../../../../src/spec_parser/structure/spdm_tables.py) |
| 10 `spec_parser.structure.spdm_tables.responder_start` | 함수 | Responder 기능 표가 바이트 0의 처음 세 비트와 해당 역할의 설명으로 시작하는지 본다. | [10-responder_start/design.md](10-responder_start/design.md) | [../../../../../../src/spec_parser/structure/spdm_tables.py](../../../../../../src/spec_parser/structure/spdm_tables.py) |
| 11 `spec_parser.structure.spdm_tables.message_continues` | 함수 | 같은 절의 메시지·기능 표가 쪽 아래 여백과 무관하게 인쇄 열과 필드 순서로 이어지는지 확인한다. | [11-message_continues/design.md](11-message_continues/design.md) | [../../../../../../src/spec_parser/structure/spdm_tables.py](../../../../../../src/spec_parser/structure/spdm_tables.py) |
| 12 `spec_parser.structure.spdm_tables.TablePart` | 자료형(dataclass) | 한 쪽의 후보와 인쇄 근거 및 분할을 유지한다. | [12-tablepart/design.md](12-tablepart/design.md) | [../../../../../../src/spec_parser/structure/spdm_tables.py](../../../../../../src/spec_parser/structure/spdm_tables.py) |
| 13 `spec_parser.structure.spdm_tables._filled_cells` | 함수 | 세로선 끝까지 같은 높이로 채워진 머리와 본문 각 칸의 배경 네 변을 확인한다. | [13-_filled_cells/design.md](13-_filled_cells/design.md) | [../../../../../../src/spec_parser/structure/spdm_tables.py](../../../../../../src/spec_parser/structure/spdm_tables.py) |
| 14 `spec_parser.structure.spdm_tables._open_rows` | 함수 | 전폭 아래선이 없는 한 행에서 세로선 쌍의 짧은 끝선과 칸 배경을 대조한다. | [14-_open_rows/design.md](14-_open_rows/design.md) | [../../../../../../src/spec_parser/structure/spdm_tables.py](../../../../../../src/spec_parser/structure/spdm_tables.py) |
| 15 `spec_parser.structure.spdm_tables._table_part` | 함수 | 표제 바로 뒤 또는 쪽 맨 위의 한 후보에서 이웃 개체와 충돌하지 않는 인쇄 칸만 채택한다. | [15-_table_part/design.md](15-_table_part/design.md) | [../../../../../../src/spec_parser/structure/spdm_tables.py](../../../../../../src/spec_parser/structure/spdm_tables.py) |
| 16 `spec_parser.structure.spdm_tables._timing_sequence` | 함수 | 시간 매개변수의 담당 주체·식·단위와 두 설명이 끊기는 위치를 확인한다. | [16-_timing_sequence/design.md](16-_timing_sequence/design.md) | [../../../../../../src/spec_parser/structure/spdm_tables.py](../../../../../../src/spec_parser/structure/spdm_tables.py) |
| 17 `spec_parser.structure.spdm_tables._algorithm_sequence` | 함수 | 알고리즘 요청의 오프셋과 크기, 분할된 비트 설명과 마지막 가변 필드까지 확인한다. | [17-_algorithm_sequence/design.md](17-_algorithm_sequence/design.md) | [../../../../../../src/spec_parser/structure/spdm_tables.py](../../../../../../src/spec_parser/structure/spdm_tables.py) |
| 18 `spec_parser.structure.spdm_tables._part_sequence` | 함수 | 반복 머리와 각 열을 확인하고 새로 시작하는 행과 설명만 계속되는 행을 구분한다. | [18-_part_sequence/design.md](18-_part_sequence/design.md) | [../../../../../../src/spec_parser/structure/spdm_tables.py](../../../../../../src/spec_parser/structure/spdm_tables.py) |
| 19 `spec_parser.structure.spdm_tables.continued_parts` | 함수 | 시간표나 알고리즘 요청의 실제 표제부터 마지막 필드까지 인쇄 증거가 완전한 구획을 모은다. | [19-continued_parts/design.md](19-continued_parts/design.md) | [../../../../../../src/spec_parser/structure/spdm_tables.py](../../../../../../src/spec_parser/structure/spdm_tables.py) |
| 20 `spec_parser.structure.spdm_tables.part_links` | 함수 | 실제 칸의 원문과 일치하는 연속된 절 내 표에 한해 다음 쪽과 행을 합칠지 기록한다. | [20-part_links/design.md](20-part_links/design.md) | [../../../../../../src/spec_parser/structure/spdm_tables.py](../../../../../../src/spec_parser/structure/spdm_tables.py) |
| 21 `spec_parser.structure.spdm_tables.encapsulated_turn` | 함수 | 최적화 도해 뒤에 남은 요청 표제와 다음 쪽의 네 필드 및 후속 응답 표제를 확인한다. | [21-encapsulated_turn/design.md](21-encapsulated_turn/design.md) | [../../../../../../src/spec_parser/structure/spdm_tables.py](../../../../../../src/spec_parser/structure/spdm_tables.py) |
| 22 `spec_parser.structure.spdm_tables.reference_number` | 함수 | 안내문과 다음 쪽 표에서 대응 관계를 검사할 수 있는 번호 표제만 고른다. | [22-reference_number/design.md](22-reference_number/design.md) | [../../../../../../src/spec_parser/structure/spdm_tables.py](../../../../../../src/spec_parser/structure/spdm_tables.py) |
| 23 `spec_parser.structure.spdm_tables._reference_label` | 함수 | 굵은 한 줄의 표제와 그 원문 문자·위치·표시 매핑이 일치하는지 확인한다. | [23-_reference_label/design.md](23-_reference_label/design.md) | [../../../../../../src/spec_parser/structure/spdm_tables.py](../../../../../../src/spec_parser/structure/spdm_tables.py) |
| 24 `spec_parser.structure.spdm_tables._reference_intro` | 함수 | 안내 문단·표제 앞의 여백 번호와 다음 쪽 번호가 같은 인쇄 순서로 이어지는지 확인한다. | [24-_reference_intro/design.md](24-_reference_intro/design.md) | [../../../../../../src/spec_parser/structure/spdm_tables.py](../../../../../../src/spec_parser/structure/spdm_tables.py) |
| 25 `spec_parser.structure.spdm_tables._reference_grid` | 함수 | 새 쪽의 첫 원문부터 바로 다음 여백 번호까지 네 열의 모든 문자와 인쇄 경계를 확인한다. | [25-_reference_grid/design.md](25-_reference_grid/design.md) | [../../../../../../src/spec_parser/structure/spdm_tables.py](../../../../../../src/spec_parser/structure/spdm_tables.py) |
| 26 `spec_parser.structure.spdm_tables._reference_measurement` | 함수 | 안내 문구의 표 번호·이벤트와 다음 쪽의 측정 필드 배열을 대조한다. | [26-_reference_measurement/design.md](26-_reference_measurement/design.md) | [../../../../../../src/spec_parser/structure/spdm_tables.py](../../../../../../src/spec_parser/structure/spdm_tables.py) |
| 27 `spec_parser.structure.spdm_tables._reference_message` | 함수 | 안내 문장의 메시지 이름과 실제 요청·응답의 고정 필드와 코드 및 매개변수를 확인한다. | [27-_reference_message/design.md](27-_reference_message/design.md) | [../../../../../../src/spec_parser/structure/spdm_tables.py](../../../../../../src/spec_parser/structure/spdm_tables.py) |
| 28 `spec_parser.structure.spdm_tables.reference_turn` | 함수 | 같은 절의 안내와 한 줄 표제를 다음 쪽 첫 표의 실제 인쇄 근거까지 대조한다. | [28-reference_turn/design.md](28-reference_turn/design.md) | [../../../../../../src/spec_parser/structure/spdm_tables.py](../../../../../../src/spec_parser/structure/spdm_tables.py) |
| 29 `spec_parser.structure.spdm_tables._reference_ink` | 함수 | 인용한 문자가 한 번씩만 인쇄됐고 조각의 실제 영역과 방향이 일치하는지 확인한다. | [29-_reference_ink/design.md](29-_reference_ink/design.md) | [../../../../../../src/spec_parser/structure/spdm_tables.py](../../../../../../src/spec_parser/structure/spdm_tables.py) |
| 30 `spec_parser.structure.spdm_tables._reference_edges` | 함수 | 칠해진 칸의 테두리와 별도로 안쪽을 가르는 선이나 다른 칸 분할이 있는지 확인한다. | [30-_reference_edges/design.md](30-_reference_edges/design.md) | [../../../../../../src/spec_parser/structure/spdm_tables.py](../../../../../../src/spec_parser/structure/spdm_tables.py) |

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../01-types/design.md](../../01-types/design.md) | 좌표, 문자와 표의 선언 | 계약 확정·선언 준비 | 구현 착수 전 |

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| spdm-tables-load | 별도 가상환경과 조합기 | 순환 없이 모듈과 공개 함수 사용 가능 | import 방향과 선언, 소유 문서를 확인한다. |
| spdm-tables-join | 미판독 메시지 표와 같은 머리의 다른 표 | 같은 원문인 경우만 복원·연결 | 쪽별 격자·표제와 조합 결과의 인용을 대조한다. |
| spdm-tables-parts | 시간표와 알고리즘 요청, 누락 쪽과 잘못된 머리 | 전체 구획이 확인될 때만 적용 | 실제 인쇄 열, 설명의 분할과 인접 표를 대조한다. |
| spdm-tables-ref | 미연결 번호 표제와 앞 문단 및 다음 쪽 표, 위치와 필드를 바꾼 사본 | 인쇄 근거를 갖춘 해당 표제만 확인 | 모든 문자의 번호·위치, 여백 순서, 필드 대조와 머리 검수 유지를 확인한다. |
