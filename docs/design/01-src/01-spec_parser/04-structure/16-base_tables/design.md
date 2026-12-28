# base_tables.py 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 소스 파일
- 이름: `spec_parser.structure.base_tables`
- 구현 위치: [../../../../../../src/spec_parser/structure/base_tables.py](../../../../../../src/spec_parser/structure/base_tables.py)
- 역할: NVMe Base의 인쇄 격자와 필드 순서로 검출 후보의 누락과 중첩을 구별한다.
- 직접 구현하는 범위: 타입 표기의 평가 연기, 표준 모듈·원문 자료형 참조와 함수 선언
- 하위가 담당하는 범위: 겹선과 머리 배경, 문자 순서, 표제와 칸 및 원래 후보의 대응

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경에서 가시 쪽 기준 포인트 좌표와 원문 순서를 사용한다.

## 참조 계약

[../../01-types/design.md](../../01-types/design.md)의 배치 쪽, 검출 후보, 선과 문자, 조합한 표 요소를 사용한다.

## 사용 조건과 보장

- 사용 전 조건: NVMe Base의 전체 범위에서 표 후보 추출에 성공한 쪽만 전달한다.
- 정상 완료 시 보장: 근거가 완전한 경우에 한해 조합용 사본에 인쇄 격자를 반영한다.
- 실패 시 보장: 원본·외부 상태를 유지하고 불러오기 실패는 호출자에게 전달한다.
- 사용자 책임: 규격과 절 범위, 머리·꼬리말 및 제목 제외 집합을 준비하고 소속·쪽 연결·검수 상태를 별도로 결정한다.

## 공개 인터페이스

| 공개 이름 | 종류·역할 | 정의 위치·계약 | 공개 방식 |
| --- | --- | --- | --- |
| `ruled_fields` | 누락된 두 열 표나 왼쪽 열과 표제의 관계를 복구한다. | [08-ruled_fields/design.md](08-ruled_fields/design.md) | 직접 정의 |
| `separate_fields` | 독립적으로 끝나고 다시 시작하는 명령과 예약 표를 구별한다. | [11-separate_fields/design.md](11-separate_fields/design.md) | 직접 정의 |
| `speed_columns` | 회전 속도 값 표의 왼쪽 겹선과 설명 끝 공백을 확인한다. | [14-speed_columns/design.md](14-speed_columns/design.md) | 직접 정의 |
| `limit_parts` | 첫 전력 제한 예시의 양쪽 칸과 문자를 확인한다. | [19-limit_parts/design.md](19-limit_parts/design.md) | 직접 정의 |
| `limit_rows` | 뒤쪽의 상태 행과 양쪽의 세로 병합을 연결한다. | [20-limit_rows/design.md](20-limit_rows/design.md) | 직접 정의 |
| `framed_tables` | 외곽 세로선별로 인쇄 격자를 얻는다. | [24-framed_tables/design.md](24-framed_tables/design.md) | 직접 정의 |
| `framed_chars` | 표제 뒤의 연속 문자 ID를 대조한다. | [25-framed_chars/design.md](25-framed_chars/design.md) | 직접 정의 |
| `framed_values` | 인쇄 격자별로 행·열 순서와 문자 소속을 대조한다. | [26-framed_values/design.md](26-framed_values/design.md) | 직접 정의 |
| `inset_grids` | 필드 설명 안에 섞인 격자를 분리한다. | [32-inset_grids/design.md](32-inset_grids/design.md) | 직접 정의 |
| `log_note_boxes` | 표제를 반복하지 않은 로그 식별자 주석의 앞뒤 두 쪽 인쇄 범위를 확인한다. | [53-log_note_boxes/design.md](53-log_note_boxes/design.md) | 직접 정의 |
| `log_note_parent` | 조립된 로그 식별자 표의 마지막 두 행과 뒤쪽 원문 주석의 소속을 확인한다. | [54-log_note_parent/design.md](54-log_note_parent/design.md) | 직접 정의 |
| `log_header_tip` | NVM 명령 집합별 로그 표의 오른쪽 윗선 끝이 독립 그림으로 검출됐는지 확인한다. | [57-log_header_tip/design.md](57-log_header_tip/design.md) | 직접 정의 |
| `buffer_list_frame` | 호스트 메모리 기술자 목록의 양쪽 세로선과 격자를 확인해 인쇄된 바깥 범위를 반환한다. | [61-buffer_list_frame/design.md](61-buffer_list_frame/design.md) | 직접 정의 |
| `buffer_attribute_marks` | 호스트 메모리 속성 표에서 목록과 항목의 반복 인용이 있는 칸을 인쇄선으로 확인한다. | [62-buffer_attribute_marks/design.md](62-buffer_attribute_marks/design.md) | 직접 정의 |

## import·참조

| 가져오는 대상 | 원본·경로 | 가져오는 조건·시점 | 용도 |
| --- | --- | --- | --- |
| `from __future__ import annotations` | Python 표준 | 항상·컴파일 시 | 타입 표기 평가 연기 |
| `import re` | Python 표준 | 항상·실행용 | 표제와 원문 번호 판정 |
| `from dataclasses import replace` | Python 표준 | 항상·실행용 | 배치 사본 생성 |
| `from spec_parser.types import Box, Char, Edge, Element, LayoutPage, Line, TableCandidate, TableContent` | [../../01-types/design.md](../../01-types/design.md) | 항상·실행용 | 인쇄 근거, 표 후보와 조합 요소 |

## 초기화·진입점

불러올 때 참조 대상을 준비하고 함수를 선언한다. 직접 실행해도 문서를 처리하지 않는다.

## 하위 설계

| 번호·이름 | 종류 | 담당 범위 | 설계서 | 구현 위치 |
| --- | --- | --- | --- | --- |
| 01 `_printed_boxes` | 함수 | 원문 순서의 선 네 개를 닫힌 사각형 하나로 대조한다. | [01-_printed_boxes/design.md](01-_printed_boxes/design.md) | [../../../../../../src/spec_parser/structure/base_tables.py](../../../../../../src/spec_parser/structure/base_tables.py) |
| 02 `_field_band` | 함수 | 표제 아래에서 이어지는 첫 격자의 사각형을 모은다. | [02-_field_band/design.md](02-_field_band/design.md) | [../../../../../../src/spec_parser/structure/base_tables.py](../../../../../../src/spec_parser/structure/base_tables.py) |
| 03 `_field_axes` | 함수 | 각 행에 반복되는 세 세로선과 두 가로선을 대조해 열과 행 경계를 구한다. | [03-_field_axes/design.md](03-_field_axes/design.md) | [../../../../../../src/spec_parser/structure/base_tables.py](../../../../../../src/spec_parser/structure/base_tables.py) |
| 04 `_field_cells` | 함수 | 두 열의 머리 배경과 선 접점을 확인하고 열 우선으로 칸을 구성한다. | [04-_field_cells/design.md](04-_field_cells/design.md) | [../../../../../../src/spec_parser/structure/base_tables.py](../../../../../../src/spec_parser/structure/base_tables.py) |
| 05 `_field_names` | 함수 | 표제에 대응하는 머리와 각 행의 범위 및 필드명을 대조한다. | [05-_field_names/design.md](05-_field_names/design.md) | [../../../../../../src/spec_parser/structure/base_tables.py](../../../../../../src/spec_parser/structure/base_tables.py) |
| 06 `_field_letters` | 함수 | 표제 다음의 연속된 원문을 행·열 순서로 확인한다. | [06-_field_letters/design.md](06-_field_letters/design.md) | [../../../../../../src/spec_parser/structure/base_tables.py](../../../../../../src/spec_parser/structure/base_tables.py) |
| 07 `_field_candidate` | 함수 | 다른 요소와 충돌하지 않는 두 열 표와 대체할 후보를 결정한다. | [07-_field_candidate/design.md](07-_field_candidate/design.md) | [../../../../../../src/spec_parser/structure/base_tables.py](../../../../../../src/spec_parser/structure/base_tables.py) |
| 08 `ruled_fields` | 함수 | 두 열 표의 누락을 복구하고 칸 안의 잘못된 표제 표시를 해제한다. | [08-ruled_fields/design.md](08-ruled_fields/design.md) | [../../../../../../src/spec_parser/structure/base_tables.py](../../../../../../src/spec_parser/structure/base_tables.py) |
| 09 `_complete_fields` | 함수 | 호스트 메모리 버퍼 및 예약의 독립된 표에 대응하는 머리와 필드 순서를 확인한다. | [09-_complete_fields/design.md](09-_complete_fields/design.md) | [../../../../../../src/spec_parser/structure/base_tables.py](../../../../../../src/spec_parser/structure/base_tables.py) |
| 10 `_numbered_fields` | 함수 | 제자리에서 닫힌 독립 표가 갖춰야 할 표제와 원문, 두 열의 구조를 확인한다. | [10-_numbered_fields/design.md](10-_numbered_fields/design.md) | [../../../../../../src/spec_parser/structure/base_tables.py](../../../../../../src/spec_parser/structure/base_tables.py) |
| 11 `separate_fields` | 함수 | 호스트 메모리 버퍼와 예약의 서로 다른 두 표를 쪽 경계에서 구별한다. | [11-separate_fields/design.md](11-separate_fields/design.md) | [../../../../../../src/spec_parser/structure/base_tables.py](../../../../../../src/spec_parser/structure/base_tables.py) |
| 12 `_speed_start` | 함수 | 회전 속도 값 표의 왼쪽 겹선과 각 행의 가로 접점을 대조한다. | [12-_speed_start/design.md](12-_speed_start/design.md) | [../../../../../../src/spec_parser/structure/base_tables.py](../../../../../../src/spec_parser/structure/base_tables.py) |
| 13 `_speed_space` | 함수 | Spinup Count의 쉼표 뒤 공백이 다음 줄의 첫 단어에 이어지는지 확인한다. | [13-_speed_space/design.md](13-_speed_space/design.md) | [../../../../../../src/spec_parser/structure/base_tables.py](../../../../../../src/spec_parser/structure/base_tables.py) |
| 14 `speed_columns` | 함수 | 회전식 매체 정보 로그의 안쪽 왼쪽 열과 바깥 설명의 줄 끝 공백을 대조한다. | [14-speed_columns/design.md](14-speed_columns/design.md) | [../../../../../../src/spec_parser/structure/base_tables.py](../../../../../../src/spec_parser/structure/base_tables.py) |
| 15 `_limit_columns` | 함수 | 인접 쪽의 상태 행과 여덟 열의 위치에서 전력 제한 표의 위아래 칸을 구한다. | [15-_limit_columns/design.md](15-_limit_columns/design.md) | [../../../../../../src/spec_parser/structure/base_tables.py](../../../../../../src/spec_parser/structure/base_tables.py) |
| 16 `_limit_middle` | 함수 | 호스트 설정과 그 아래 빈 영역을 감싼 사각형을 대조한다. | [16-_limit_middle/design.md](16-_limit_middle/design.md) | [../../../../../../src/spec_parser/structure/base_tables.py](../../../../../../src/spec_parser/structure/base_tables.py) |
| 17 `_limit_part` | 함수 | 한 쪽에 인쇄된 전력 설정·상태·결과 열의 칸별 원문을 확인한다. | [17-_limit_part/design.md](17-_limit_part/design.md) | [../../../../../../src/spec_parser/structure/base_tables.py](../../../../../../src/spec_parser/structure/base_tables.py) |
| 18 `_limit_neighbors` | 함수 | 첫 전력 제한 예시와 다음 쪽의 주석·두 번째 표제를 대조한다. | [18-_limit_neighbors/design.md](18-_limit_neighbors/design.md) | [../../../../../../src/spec_parser/structure/base_tables.py](../../../../../../src/spec_parser/structure/base_tables.py) |
| 19 `limit_parts` | 함수 | 쪽 경계에 나뉜 첫 전력 제한 예시의 칸과 각 쪽의 연속 문자 ID를 확인한다. | [19-limit_parts/design.md](19-limit_parts/design.md) | [../../../../../../src/spec_parser/structure/base_tables.py](../../../../../../src/spec_parser/structure/base_tables.py) |
| 20 `limit_rows` | 함수 | 쪽 사이에 이어진 세로 병합 열을 보존하며 상태별 행을 연결한다. | [20-limit_rows/design.md](20-limit_rows/design.md) | [../../../../../../src/spec_parser/structure/base_tables.py](../../../../../../src/spec_parser/structure/base_tables.py) |
| 21 `_frame_bars` | 함수 | 표 주변에서 길게 인쇄된 가는 사각형의 네 변을 확인한다. | [21-_frame_bars/design.md](21-_frame_bars/design.md) | [../../../../../../src/spec_parser/structure/base_tables.py](../../../../../../src/spec_parser/structure/base_tables.py) |
| 22 `_frame_edge` | 함수 | 두 세로선 사이에 가로선들이 연속해 닿는지 확인한다. | [22-_frame_edge/design.md](22-_frame_edge/design.md) | [../../../../../../src/spec_parser/structure/base_tables.py](../../../../../../src/spec_parser/structure/base_tables.py) |
| 23 `_frame_row` | 함수 | 같은 높이로 인쇄된 세로선의 중심과 가로 접점을 맞춰 한 행의 칸을 구한다. | [23-_frame_row/design.md](23-_frame_row/design.md) | [../../../../../../src/spec_parser/structure/base_tables.py](../../../../../../src/spec_parser/structure/base_tables.py) |
| 24 `framed_tables` | 함수 | 같은 외곽선에서 이어지는 행을 모아 안쪽 격자와 바깥 격자를 분리한다. | [24-framed_tables/design.md](24-framed_tables/design.md) | [../../../../../../src/spec_parser/structure/base_tables.py](../../../../../../src/spec_parser/structure/base_tables.py) |
| 25 `framed_chars` | 함수 | 표제와 인쇄 본체의 수평 원문과 쪽 내 문자 ID 순서를 대조한다. | [25-framed_chars/design.md](25-framed_chars/design.md) | [../../../../../../src/spec_parser/structure/base_tables.py](../../../../../../src/spec_parser/structure/base_tables.py) |
| 26 `framed_values` | 함수 | 안쪽 원문까지 포함해 각 격자의 행·열 순서로 칸별 문자열을 대조한다. | [26-framed_values/design.md](26-framed_values/design.md) | [../../../../../../src/spec_parser/structure/base_tables.py](../../../../../../src/spec_parser/structure/base_tables.py) |
| 27 `_inset_positions` | 함수 | 검출 조각과 원문에서 대응하는 행·열의 양끝을 대조한다. | [27-_inset_positions/design.md](27-_inset_positions/design.md) | [../../../../../../src/spec_parser/structure/base_tables.py](../../../../../../src/spec_parser/structure/base_tables.py) |
| 28 `_inset_shape` | 함수 | 검출 격자와 인쇄 격자 사이의 개수·위치 및 설명 칸의 포함 관계를 대조한다. | [28-_inset_shape/design.md](28-_inset_shape/design.md) | [../../../../../../src/spec_parser/structure/base_tables.py](../../../../../../src/spec_parser/structure/base_tables.py) |
| 29 `_connect_columns` | 함수 | Connect 응답의 상태별 바이트·비트 열과 설명을 대조한다. | [29-_connect_columns/design.md](29-_connect_columns/design.md) | [../../../../../../src/spec_parser/structure/base_tables.py](../../../../../../src/spec_parser/structure/base_tables.py) |
| 30 `_inset_columns` | 함수 | 바깥 필드와 그 안의 비트·값 열이 원문에서 기대하는 순서인지 확인한다. | [30-_inset_columns/design.md](30-_inset_columns/design.md) | [../../../../../../src/spec_parser/structure/base_tables.py](../../../../../../src/spec_parser/structure/base_tables.py) |
| 31 `_inset_spaces` | 함수 | 안표 주변의 작은 공백이 올바른 바깥 칸에 남는지 확인한다. | [31-_inset_spaces/design.md](31-_inset_spaces/design.md) | [../../../../../../src/spec_parser/structure/base_tables.py](../../../../../../src/spec_parser/structure/base_tables.py) |
| 32 `inset_grids` | 함수 | 겹쳐 검출된 설명 칸과 그 안의 표를 인쇄 격자와 원문으로 분리한다. | [32-inset_grids/design.md](32-inset_grids/design.md) | [../../../../../../src/spec_parser/structure/base_tables.py](../../../../../../src/spec_parser/structure/base_tables.py) |
| 33 `_frame_contact` | 함수 | 짧은 인쇄 조각이 모든 세로선과 위 가로선 사이를 채우는지 대조한다. | [33-_frame_contact/design.md](33-_frame_contact/design.md) | [../../../../../../src/spec_parser/structure/base_tables.py](../../../../../../src/spec_parser/structure/base_tables.py) |
| 34 `_ana_shape` | 함수 | 구판에서 비트 양옆에 검출된 조각과 전체 번호·설명 칸, 안쪽 세 열의 위치를 확인한다. | [34-_ana_shape/design.md](34-_ana_shape/design.md) | [../../../../../../src/spec_parser/structure/base_tables.py](../../../../../../src/spec_parser/structure/base_tables.py) |
| 35 `_ana_columns` | 함수 | ANA의 바이트 16과 비트 03:00, 값 및 참조 열과 끝 공백의 순서를 대조한다. | [35-_ana_columns/design.md](35-_ana_columns/design.md) | [../../../../../../src/spec_parser/structure/base_tables.py](../../../../../../src/spec_parser/structure/base_tables.py) |
| 36 `_ana_sections` | 함수 | 전폭 구획이 있는 ANA 표에서 두 설명의 하위 격자와 끝 공백의 경계를 확인한다. | [36-_ana_sections/design.md](36-_ana_sections/design.md) | [../../../../../../src/spec_parser/structure/base_tables.py](../../../../../../src/spec_parser/structure/base_tables.py) |
| 37 `_resource_grid` | 함수 | 자원 종류 비트가 끝난 뒤의 작은 공백을 바이트 04의 설명에 남긴다. | [37-_resource_grid/design.md](37-_resource_grid/design.md) | [../../../../../../src/spec_parser/structure/base_tables.py](../../../../../../src/spec_parser/structure/base_tables.py) |
| 38 `_lockdown_values` | 함수 | 명령 및 기능 잠금 로그의 비트·값·설명과 바이트의 위치를 확인한다. | [38-_lockdown_values/design.md](38-_lockdown_values/design.md) | [../../../../../../src/spec_parser/structure/base_tables.py](../../../../../../src/spec_parser/structure/base_tables.py) |
| 39 `_discovery_values` | 함수 | Discovery 항목의 02·03 안표와 05:04의 시작을 구별한다. | [39-_discovery_values/design.md](39-_discovery_values/design.md) | [../../../../../../src/spec_parser/structure/base_tables.py](../../../../../../src/spec_parser/structure/base_tables.py) |
| 40 `_log_spaces` | 함수 | 각 비트·값 표 바로 뒤의 작은 공백을 상위 설명별로 확인한다. | [40-_log_spaces/design.md](40-_log_spaces/design.md) | [../../../../../../src/spec_parser/structure/base_tables.py](../../../../../../src/spec_parser/structure/base_tables.py) |
| 41 `_log_columns` | 함수 | 세 단계 로그의 인쇄선과 필드별 문자 및 끝 공백의 소속을 확인한다. | [41-_log_columns/design.md](41-_log_columns/design.md) | [../../../../../../src/spec_parser/structure/base_tables.py](../../../../../../src/spec_parser/structure/base_tables.py) |
| 42 `_sdlp_columns` | 함수 | 요청한 로그의 10b와 11b 사이 인쇄선 및 상위 비트 설명의 범위를 확인한다. | [42-_sdlp_columns/design.md](42-_sdlp_columns/design.md) | [../../../../../../src/spec_parser/structure/base_tables.py](../../../../../../src/spec_parser/structure/base_tables.py) |
| 43 `_event_values` | 함수 | 전압 임계 사건과 예측 지연 로그의 상태·값·사건 표를 원문 순서로 구별한다. | [43-_event_values/design.md](43-_event_values/design.md) | [../../../../../../src/spec_parser/structure/base_tables.py](../../../../../../src/spec_parser/structure/base_tables.py) |
| 44 `_event_columns` | 함수 | 전압 사건과 예측 지연 로그에서 안표에 닿는 경계와 설명 끝의 공백을 확인한다. | [44-_event_columns/design.md](44-_event_columns/design.md) | [../../../../../../src/spec_parser/structure/base_tables.py](../../../../../../src/spec_parser/structure/base_tables.py) |
| 45 `_wide_fabrics` | 함수 | 제출 큐의 04 설명 안에서 굵은 인쇄선의 비트 세 행과 값 다섯 행을 복원한다. | [45-_wide_fabrics/design.md](45-_wide_fabrics/design.md) | [../../../../../../src/spec_parser/structure/base_tables.py](../../../../../../src/spec_parser/structure/base_tables.py) |
| 46 `_fabrics_fields` | 함수 | 제출 큐의 전송 방향과 Dword 0의 전송 방식을 각 열과 값 설명으로 구별한다. | [46-_fabrics_fields/design.md](46-_fabrics_fields/design.md) | [../../../../../../src/spec_parser/structure/base_tables.py](../../../../../../src/spec_parser/structure/base_tables.py) |
| 47 `_fabrics_columns` | 함수 | 다른 열이나 행에 들어간 Fabrics 명령의 설명 끝 공백을 원문 격자와 대조한다. | [47-_fabrics_columns/design.md](47-_fabrics_columns/design.md) | [../../../../../../src/spec_parser/structure/base_tables.py](../../../../../../src/spec_parser/structure/base_tables.py) |
| 48 `_legend_end` | 함수 | 로그 식별자 표에서 안쪽 테두리와 더 긴 바깥 밑선을 대조한다. | [48-_legend_end/design.md](48-_legend_end/design.md) | [../../../../../../src/spec_parser/structure/base_tables.py](../../../../../../src/spec_parser/structure/base_tables.py) |
| 49 `_legend_first` | 함수 | 로그 식별자 표제와 첫 쪽의 네 열·범례·주석의 순서를 확인한다. | [49-_legend_first/design.md](49-_legend_first/design.md) | [../../../../../../src/spec_parser/structure/base_tables.py](../../../../../../src/spec_parser/structure/base_tables.py) |
| 50 `_legend_text` | 함수 | 범례의 여섯 명칭과 주 1~5의 인용을 보고 다음에 이어질 주를 정한다. | [50-_legend_text/design.md](50-_legend_text/design.md) | [../../../../../../src/spec_parser/structure/base_tables.py](../../../../../../src/spec_parser/structure/base_tables.py) |
| 51 `_legend_frame` | 함수 | 다음 쪽 단일 주석 칸의 안쪽 테두리와 긴 밑선을 앞 표와 대조한다. | [51-_legend_frame/design.md](51-_legend_frame/design.md) | [../../../../../../src/spec_parser/structure/base_tables.py](../../../../../../src/spec_parser/structure/base_tables.py) |
| 52 `_legend_tail` | 함수 | 뒤쪽 주석의 직접 문자와 바깥 문단에 속한 독립 공백을 확인한다. | [52-_legend_tail/design.md](52-_legend_tail/design.md) | [../../../../../../src/spec_parser/structure/base_tables.py](../../../../../../src/spec_parser/structure/base_tables.py) |
| 53 `log_note_boxes` | 함수 | 표제를 반복하지 않은 로그 식별자 주석의 앞뒤 두 쪽 인쇄 범위를 확인한다. | [53-log_note_boxes/design.md](53-log_note_boxes/design.md) | [../../../../../../src/spec_parser/structure/base_tables.py](../../../../../../src/spec_parser/structure/base_tables.py) |
| 54 `log_note_parent` | 함수 | 조립된 로그 식별자 표의 마지막 두 행과 뒤쪽 원문 주석의 소속을 확인한다. | [54-log_note_parent/design.md](54-log_note_parent/design.md) | [../../../../../../src/spec_parser/structure/base_tables.py](../../../../../../src/spec_parser/structure/base_tables.py) |
| 55 `_log_specific_grid` | 함수 | NVM 명령 집합별 로그 표의 머리와 원문을 확인해 마지막 열 머리의 범위를 구한다. | [55-_log_specific_grid/design.md](55-_log_specific_grid/design.md) | [../../../../../../src/spec_parser/structure/base_tables.py](../../../../../../src/spec_parser/structure/base_tables.py) |
| 56 `_log_tip_frame` | 함수 | 마지막 열의 윗선과 모서리 및 오른쪽 세로선의 접합을 확인한다. | [56-_log_tip_frame/design.md](56-_log_tip_frame/design.md) | [../../../../../../src/spec_parser/structure/base_tables.py](../../../../../../src/spec_parser/structure/base_tables.py) |
| 57 `log_header_tip` | 함수 | NVM 명령 집합별 로그 표의 오른쪽 윗선 끝이 독립 그림으로 검출됐는지 확인한다. | [57-log_header_tip/design.md](57-log_header_tip/design.md) | [../../../../../../src/spec_parser/structure/base_tables.py](../../../../../../src/spec_parser/structure/base_tables.py) |
| 58 `_buffer_list_values` | 함수 | 호스트 메모리 기술자 목록의 네 항목·생략 행·마지막 항목과 인용 형태를 확인한다. | [58-_buffer_list_values/design.md](58-_buffer_list_values/design.md) | [../../../../../../src/spec_parser/structure/base_tables.py](../../../../../../src/spec_parser/structure/base_tables.py) |
| 59 `_buffer_list_cells` | 함수 | 검출된 호스트 메모리 목록과 실제 인쇄선에서 읽은 13칸의 위치와 소속을 확인한다. | [59-_buffer_list_cells/design.md](59-_buffer_list_cells/design.md) | [../../../../../../src/spec_parser/structure/base_tables.py](../../../../../../src/spec_parser/structure/base_tables.py) |
| 60 `_buffer_list_sides` | 함수 | 목록 양쪽의 세로선에 사용된 사각형과 그림으로 남은 세 변씩을 확인한다. | [60-_buffer_list_sides/design.md](60-_buffer_list_sides/design.md) | [../../../../../../src/spec_parser/structure/base_tables.py](../../../../../../src/spec_parser/structure/base_tables.py) |
| 61 `buffer_list_frame` | 함수 | 호스트 메모리 기술자 목록의 양쪽 세로선과 격자를 확인해 인쇄된 바깥 범위를 반환한다. | [61-buffer_list_frame/design.md](61-buffer_list_frame/design.md) | [../../../../../../src/spec_parser/structure/base_tables.py](../../../../../../src/spec_parser/structure/base_tables.py) |
| 62 `buffer_attribute_marks` | 함수 | 호스트 메모리 속성 표에서 목록과 항목의 반복 인용이 있는 칸을 인쇄선으로 확인한다. | [62-buffer_attribute_marks/design.md](62-buffer_attribute_marks/design.md) | [../../../../../../src/spec_parser/structure/base_tables.py](../../../../../../src/spec_parser/structure/base_tables.py) |

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../01-types/design.md](../../01-types/design.md) | 원문 순서·배치와 사본 생성 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../01-types/design.md](../../01-types/design.md) | 배치 입력과 후보 생성 | 구현 완료·필수 검증 통과 | 연결 검증 전 |

## 상세 동작

1. 타입 표기 평가를 연기하고 표준 모듈, 자료형을 선언 순서로 가져온다. 불러오기 실패는 그대로 전달한다.
2. 함수를 정의한다. 입력을 읽거나 처리 결과를 공유 상태에 저장하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| BASE-TABLE-01 선언 | 새 프로세스에서 모듈을 두 번 불러온다. | 공개 함수·소유 관계가 일치하고 순환 참조가 없다. | 선언과 참조 그래프를 대조한다. |
| BASE-TABLE-02 연결 | 인쇄 표와 도해가 섞인 원문 | 복구 대상만 달라지고 그림, 표제와 원문은 각자 한 번 보존된다. | 입력과 결과의 문자 ID·칸·영역을 대조한다. |
