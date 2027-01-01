# nvm_boundaries.py 설계

상위는 [../design.md](../design.md)이다.

## 요약

- 종류는 소스 파일이다.
- 이름은 `spec_parser.structure.nvm_boundaries`이고 구현 위치는 [../../../../../../src/spec_parser/structure/nvm_boundaries.py](../../../../../../src/spec_parser/structure/nvm_boundaries.py)이다.
- NVM Command의 쪽 경계에서 독립된 표와 이어진 표의 인쇄 근거를 확인한다.
- 파일은 타입 평가를 미루고 정규식·지문과 JSON 처리 및 자료 변환 함수와 자료형을 가져와 함수들을 선언한다.
- 하위에서는 비트와 필드 정의의 시작·끝, 컨트롤러·이름공간 정보의 반복 머리와 주석, 각주 순서, 상태 기술자 목록의 본문 구분과 안표를 확인한다. 1.3에서 두 쪽에 이어진 상태 참조 표는 바깥 바이트와 안쪽 비트가 걸쳐 있는 위치를 구분한다.

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다. NVM Command에서 절을 제한하지 않은 입력의 CNS 한 쪽이나 이웃한 두 쪽, 네 쪽의 컨트롤러 정보와 아홉 쪽 또는 열 쪽을 합친 이름공간 정보의 마지막 경계를 다룬다.

## 참조 계약

[../../01-types/design.md](../../01-types/design.md)의 표·셀·글자·조각 및 배치 쪽 계약을 따른다. 인쇄한 쪽의 왼쪽 위에서 잰 포인트 좌표와 0부터 세는 행과 열을 쓴다.

## 사용 조건과 보장

- 호출자는 표 추출 실패와 불명확한 경계·표제를 먼저 제외한다. 컨트롤러 표는 대상 절과 세 열의 축을 확인한 뒤에만 연결한다.
- 확인이 되지 않으면 기존의 쪽 경계 처리를 계속한다. 입력과 인접한 다른 지적, 원문과 매핑을 바꾸지 않는다.
- 가져오기나 호출에서 예상하지 않은 오류가 나면 호출자에게 전달한다.

## 공개 인터페이스

| 공개 이름 | 종류·역할 | 정의 위치·계약 | 공개 방식 |
| --- | --- | --- | --- |
| `separate_bit_tables` | 인접한 두 표의 비트 정의와 표제가 독립인지 확인하는 함수 | [07-separate_bit_tables/design.md](07-separate_bit_tables/design.md) | 직접 정의하고 패키지에서 재공개하지 않는다. |
| `controller_links` | 한 컨트롤러 정보 표의 마지막 행까지 확인한 뒤 쪽별 병합에 필요한 앞쪽 표들의 원래 ID를 제공하는 함수 | [16-controller_links/design.md](16-controller_links/design.md) | 직접 정의하고 패키지에서 재공개하지 않는다. |
| `separate_field_tables` | 코드 값과 범위의 독립된 정의를 확인하는 함수 | [22-separate_field_tables/design.md](22-separate_field_tables/design.md) | 직접 정의하고 패키지에서 재공개하지 않는다. |
| `cns_header` | 일곱 열의 CNS 표에서 각주 1의 원문 순서를 확인하는 함수 | [24-cns_header/design.md](24-cns_header/design.md) | 직접 정의하고 패키지에서 재공개하지 않는다. |
| `descriptor_list` | 상태 기술자 목록의 반복 머리 한 행을 확인하는 함수 | [27-descriptor_list/design.md](27-descriptor_list/design.md) | 직접 정의하고 패키지에서 재공개하지 않는다. |
| `separate_namespace_tables` | 이름공간 정보와 다음 정렬 표의 독립된 경계를 확인하는 함수 | [33-separate_namespace_tables/design.md](33-separate_namespace_tables/design.md) | 직접 정의하고 패키지에서 재공개하지 않는다. |
| `reference_grids` | 상태 참조 표에서 뒤쪽 내부 격자를 구별하는 함수 | [36-reference_grids/design.md](36-reference_grids/design.md) | 직접 정의하고 패키지에서 재공개하지 않는다. |
| `join_reference_bits` | 연속된 바이트 설명의 비트 표를 원문과 대조해 잇는 함수 | [39-join_reference_bits/design.md](39-join_reference_bits/design.md) | 직접 정의하고 패키지에서 재공개하지 않는다. |
| `column_headers` | 한 쪽의 열 이름과 분류 행을 구분하는 함수 | [40-column_headers/design.md](40-column_headers/design.md) | 직접 정의하고 패키지에서 재공개하지 않는다. |

## import·참조

| 가져오는 대상 | 원본·경로 | 가져오는 조건·시점 | 용도 |
| --- | --- | --- | --- |
| annotations | Python 3.12의 `__future__` | 항상·선언 전 | 타입 표기의 평가 연기 |
| hashlib, json | Python 3.12 표준 라이브러리 | 항상·실행용 | 인쇄 구역 대조와 병합 ID 계산 |
| re | Python 3.12 표준 라이브러리 | 항상·실행용 | 표제·번호·비트 구간·문자 ID |
| asdict, replace | Python 3.12 표준 라이브러리 dataclasses | 항상·실행용 | 쪽 배치의 원문 사전 및 바이트·비트 칸과 매핑·참조의 사본 |
| Cell, Element, LayoutPage, Line, Merge, TableCandidate, TableContent | [../../01-types/design.md](../../01-types/design.md) | 항상·실행용 | 문서 요소·쪽 배치·원문 줄·격자와 표의 내용·병합 근거 |

`from __future__ import annotations`, `import hashlib`, `import json`, `import re`, `from dataclasses import asdict, replace`, `from spec_parser.types import Cell, Element, LayoutPage, Line, Merge, TableCandidate, TableContent` 순으로 불러온다. 선언에 필요한 타입을 가져오지 못하면 오류를 전파한다.

## 초기화·진입점

모듈을 불러오거나 직접 실행하면 위 참조 뒤에 하위 함수를 문서 번호 순으로 선언한다. 함수 호출이나 별도의 입출력 없이 끝낸다.

## 하위 설계

| 번호·이름 | 종류 | 담당 범위 | 설계서 | 구현 위치 |
| --- | --- | --- | --- | --- |
| 01 `spec_parser.structure.nvm_boundaries._table_title` | 함수 | 한 표의 고유한 번호 표제와 첫 칸이 바로 이어지는 원문인지 확인한다. | [01-_table_title/design.md](01-_table_title/design.md) | [../../../../../../src/spec_parser/structure/nvm_boundaries.py](../../../../../../src/spec_parser/structure/nvm_boundaries.py) |
| 02 `spec_parser.structure.nvm_boundaries._bit_cells` | 함수 | 비트 표의 두 열과 칸별 글자, 안표의 위치 및 원문 근거를 대조한다. | [02-_bit_cells/design.md](02-_bit_cells/design.md) | [../../../../../../src/spec_parser/structure/nvm_boundaries.py](../../../../../../src/spec_parser/structure/nvm_boundaries.py) |
| 03 `spec_parser.structure.nvm_boundaries._bit_width` | 함수 | 한 비트 열에서 빠지거나 겹치는 위치 없이 0까지 이어지는 전체 폭을 구한다. | [03-_bit_width/design.md](03-_bit_width/design.md) | [../../../../../../src/spec_parser/structure/nvm_boundaries.py](../../../../../../src/spec_parser/structure/nvm_boundaries.py) |
| 04 `spec_parser.structure.nvm_boundaries._command_field` | 함수 | 명령어와 포인터의 표제에서 확인한 비트 폭과 명령 내 필드 순서를 대조한다. | [04-_command_field/design.md](04-_command_field/design.md) | [../../../../../../src/spec_parser/structure/nvm_boundaries.py](../../../../../../src/spec_parser/structure/nvm_boundaries.py) |
| 05 `spec_parser.structure.nvm_boundaries._guard_examples` | 함수 | 쓰기·읽기의 보호 정보 예시에서 따로 시작한 세 명령어와 끝의 참조 태그를 구분한다. | [05-_guard_examples/design.md](05-_guard_examples/design.md) | [../../../../../../src/spec_parser/structure/nvm_boundaries.py](../../../../../../src/spec_parser/structure/nvm_boundaries.py) |
| 06 `spec_parser.structure.nvm_boundaries._bit_pair` | 함수 | 두 명령 필드가 따로 완결되거나 동일 비트의 조건과 역할이 다른 경우를 확인한다. | [06-_bit_pair/design.md](06-_bit_pair/design.md) | [../../../../../../src/spec_parser/structure/nvm_boundaries.py](../../../../../../src/spec_parser/structure/nvm_boundaries.py) |
| 07 `spec_parser.structure.nvm_boundaries.separate_bit_tables` | 함수 | 인접 쪽의 두 비트 표에서 독립적인 번호 표제와 완전한 필드 정의를 확인한다. | [07-separate_bit_tables/design.md](07-separate_bit_tables/design.md) | [../../../../../../src/spec_parser/structure/nvm_boundaries.py](../../../../../../src/spec_parser/structure/nvm_boundaries.py) |
| 08 `spec_parser.structure.nvm_boundaries._table_text` | 함수 | 같은 쪽의 모든 표 칸에서 원문 한 글자씩의 ID·방향·표시와 매핑을 확인한다. | [08-_table_text/design.md](08-_table_text/design.md) | [../../../../../../src/spec_parser/structure/nvm_boundaries.py](../../../../../../src/spec_parser/structure/nvm_boundaries.py) |
| 09 `spec_parser.structure.nvm_boundaries._title_source` | 함수 | 표제 한 줄의 인쇄 문자와 매핑을 첫 머리칸까지 대조한다. | [09-_title_source/design.md](09-_title_source/design.md) | [../../../../../../src/spec_parser/structure/nvm_boundaries.py](../../../../../../src/spec_parser/structure/nvm_boundaries.py) |
| 10 `spec_parser.structure.nvm_boundaries._controller_title` | 함수 | 컨트롤러 정보 표의 인쇄된 제목과 왼쪽 머리칸의 연속성을 확인한다. | [10-_controller_title/design.md](10-_controller_title/design.md) | [../../../../../../src/spec_parser/structure/nvm_boundaries.py](../../../../../../src/spec_parser/structure/nvm_boundaries.py) |
| 11 `spec_parser.structure.nvm_boundaries._controller_fields` | 함수 | 판본별로 첫째 바이트부터 4095까지의 필드 이름·O/M과 안표 유무를 정한다. | [11-_controller_fields/design.md](11-_controller_fields/design.md) | [../../../../../../src/spec_parser/structure/nvm_boundaries.py](../../../../../../src/spec_parser/structure/nvm_boundaries.py) |
| 12 `spec_parser.structure.nvm_boundaries._controller_rows` | 함수 | 첫 머리와 쪽별 바이트·설명·안표 및 마지막 O/M 주석의 실제 열 배치를 확인한다. | [12-_controller_rows/design.md](12-_controller_rows/design.md) | [../../../../../../src/spec_parser/structure/nvm_boundaries.py](../../../../../../src/spec_parser/structure/nvm_boundaries.py) |
| 13 `spec_parser.structure.nvm_boundaries._controller_grid` | 함수 | 세 열의 원래 경계와 윗선·아랫선의 실제 가로 인쇄 범위를 쪽별로 대조한다. | [13-_controller_grid/design.md](13-_controller_grid/design.md) | [../../../../../../src/spec_parser/structure/nvm_boundaries.py](../../../../../../src/spec_parser/structure/nvm_boundaries.py) |
| 14 `spec_parser.structure.nvm_boundaries._controller_child` | 함수 | 컨트롤러 설명에 딸린 안표의 실제 범위와 비트 또는 값의 순서를 대조한다. | [14-_controller_child/design.md](14-_controller_child/design.md) | [../../../../../../src/spec_parser/structure/nvm_boundaries.py](../../../../../../src/spec_parser/structure/nvm_boundaries.py) |
| 15 `spec_parser.structure.nvm_boundaries._controller_source` | 함수 | 바깥 칸과 설명 속 안표를 원문 순서에 넣어 쪽에 인쇄된 모든 표 문자를 대조한다. | [15-_controller_source/design.md](15-_controller_source/design.md) | [../../../../../../src/spec_parser/structure/nvm_boundaries.py](../../../../../../src/spec_parser/structure/nvm_boundaries.py) |
| 16 `spec_parser.structure.nvm_boundaries.controller_links` | 함수 | 컨트롤러 정보 표가 마지막 주석까지 모두 맞을 때 각 연결의 앞쪽 표 ID 순서를 제공한다. | [16-controller_links/design.md](16-controller_links/design.md) | [../../../../../../src/spec_parser/structure/nvm_boundaries.py](../../../../../../src/spec_parser/structure/nvm_boundaries.py) |
| 17 `spec_parser.structure.nvm_boundaries._grid_source` | 함수 | 격자 안에 실제 인쇄된 글자 전체와 칸의 원문 ID 순서를 대조한다. | [17-_grid_source/design.md](17-_grid_source/design.md) | [../../../../../../src/spec_parser/structure/nvm_boundaries.py](../../../../../../src/spec_parser/structure/nvm_boundaries.py) |
| 18 `spec_parser.structure.nvm_boundaries._grid_edges` | 함수 | 실제 인쇄 획의 합집합이 각 표의 네 변을 따라 이어지는지 확인한다. | [18-_grid_edges/design.md](18-_grid_edges/design.md) | [../../../../../../src/spec_parser/structure/nvm_boundaries.py](../../../../../../src/spec_parser/structure/nvm_boundaries.py) |
| 19 `spec_parser.structure.nvm_boundaries._field_source` | 함수 | 상태 값과 범위 정의의 표제부터 마지막 칸까지 인쇄 순서와 각 원문 글자를 대조한다. | [19-_field_source/design.md](19-_field_source/design.md) | [../../../../../../src/spec_parser/structure/nvm_boundaries.py](../../../../../../src/spec_parser/structure/nvm_boundaries.py) |
| 20 `spec_parser.structure.nvm_boundaries._status_fields` | 함수 | 명령별 상태 코드의 마지막 예약 구간과 다른 종류로 다시 시작한 미디어 오류를 구분한다. | [20-_status_fields/design.md](20-_status_fields/design.md) | [../../../../../../src/spec_parser/structure/nvm_boundaries.py](../../../../../../src/spec_parser/structure/nvm_boundaries.py) |
| 21 `spec_parser.structure.nvm_boundaries._range_fields` | 함수 | 상태 로그의 이름공간 원소 목록과 새로 정의하는 단일 LBA 범위 기술자를 구분한다. | [21-_range_fields/design.md](21-_range_fields/design.md) | [../../../../../../src/spec_parser/structure/nvm_boundaries.py](../../../../../../src/spec_parser/structure/nvm_boundaries.py) |
| 22 `spec_parser.structure.nvm_boundaries.separate_field_tables` | 함수 | 연속된 두 쪽에서 다른 번호의 상태 코드 표나 LBA 범위 표가 새로 시작되는지 확인한다. | [22-separate_field_tables/design.md](22-separate_field_tables/design.md) | [../../../../../../src/spec_parser/structure/nvm_boundaries.py](../../../../../../src/spec_parser/structure/nvm_boundaries.py) |
| 23 `spec_parser.structure.nvm_boundaries._cns_digit` | 함수 | O/M과 두 공백 사이에 인쇄된 위 첨자 1의 실제 기준선·글꼴·문자 순서를 확인한다. | [23-_cns_digit/design.md](23-_cns_digit/design.md) | [../../../../../../src/spec_parser/structure/nvm_boundaries.py](../../../../../../src/spec_parser/structure/nvm_boundaries.py) |
| 24 `spec_parser.structure.nvm_boundaries.cns_header` | 함수 | 1.0a의 CNS 값 표와 반복 열 이름에서 O/M의 위 첨자를 되돌릴 근거를 확인한다. | [24-cns_header/design.md](24-cns_header/design.md) | [../../../../../../src/spec_parser/structure/nvm_boundaries.py](../../../../../../src/spec_parser/structure/nvm_boundaries.py) |
| 25 `spec_parser.structure.nvm_boundaries._completion_values` | 함수 | 완료 조건 칸에 인쇄된 네 가지 값을 안표의 실제 위치 및 글자와 대조한다. | [25-_completion_values/design.md](25-_completion_values/design.md) | [../../../../../../src/spec_parser/structure/nvm_boundaries.py](../../../../../../src/spec_parser/structure/nvm_boundaries.py) |
| 26 `spec_parser.structure.nvm_boundaries._descriptor_tail` | 함수 | 뒤 표의 완료 조건과 항목 목록을 끝까지 읽고 설명 안표를 포함한 원문 순서를 대조한다. | [26-_descriptor_tail/design.md](26-_descriptor_tail/design.md) | [../../../../../../src/spec_parser/structure/nvm_boundaries.py](../../../../../../src/spec_parser/structure/nvm_boundaries.py) |
| 27 `spec_parser.structure.nvm_boundaries.descriptor_list` | 함수 | LBA 상태 기술자 목록에서 두 이름만 반복되고 Header는 첫 쪽에만 있는 연결을 확인한다. | [27-descriptor_list/design.md](27-descriptor_list/design.md) | [../../../../../../src/spec_parser/structure/nvm_boundaries.py](../../../../../../src/spec_parser/structure/nvm_boundaries.py) |
| 28 `spec_parser.structure.nvm_boundaries._caption_letters` | 함수 | 한 줄에 인쇄된 번호 표제의 실제 글자·원문 순서와 이중 매핑을 대조한다. | [28-_caption_letters/design.md](28-_caption_letters/design.md) | [../../../../../../src/spec_parser/structure/nvm_boundaries.py](../../../../../../src/spec_parser/structure/nvm_boundaries.py) |
| 29 `spec_parser.structure.nvm_boundaries._namespace_face` | 함수 | 이름공간 표 끝 또는 정렬 표 첫머리에서 별도 공백과 두 줄짜리 머리의 원래 위치를 대조한다. | [29-_namespace_face/design.md](29-_namespace_face/design.md) | [../../../../../../src/spec_parser/structure/nvm_boundaries.py](../../../../../../src/spec_parser/structure/nvm_boundaries.py) |
| 30 `spec_parser.structure.nvm_boundaries._namespace_end` | 함수 | 마지막 이름공간 정보에서 LBA 형식과 공급업체 바이트 및 필수 여부 주석이 완결되었는지 확인한다. | [30-_namespace_end/design.md](30-_namespace_end/design.md) | [../../../../../../src/spec_parser/structure/nvm_boundaries.py](../../../../../../src/spec_parser/structure/nvm_boundaries.py) |
| 31 `spec_parser.structure.nvm_boundaries._alignment_values` | 함수 | 지원 필드와 최적 쓰기 성능 값 네 가지의 조합 및 마지막 절 인용을 확인한다. | [31-_alignment_values/design.md](31-_alignment_values/design.md) | [../../../../../../src/spec_parser/structure/nvm_boundaries.py](../../../../../../src/spec_parser/structure/nvm_boundaries.py) |
| 32 `spec_parser.structure.nvm_boundaries._namespace_history` | 함수 | 쪽마다 읽은 표의 원래 순서와 병합본에 보존된 제목·머리 및 끝 행을 대조한다. | [32-_namespace_history/design.md](32-_namespace_history/design.md) | [../../../../../../src/spec_parser/structure/nvm_boundaries.py](../../../../../../src/spec_parser/structure/nvm_boundaries.py) |
| 33 `spec_parser.structure.nvm_boundaries.separate_namespace_tables` | 함수 | 여러 쪽의 이름공간 정보 표가 끝나고 새 정렬·세분도 표가 시작한 경계를 구분한다. | [33-separate_namespace_tables/design.md](33-separate_namespace_tables/design.md) | [../../../../../../src/spec_parser/structure/nvm_boundaries.py](../../../../../../src/spec_parser/structure/nvm_boundaries.py) |
| 34 `spec_parser.structure.nvm_boundaries._namespace_space` | 함수 | 이름공간 제목 오른쪽에 따로 인쇄된 한 글자 공백의 원래 위치와 매핑을 확인한다. | [34-_namespace_space/design.md](34-_namespace_space/design.md) | [../../../../../../src/spec_parser/structure/nvm_boundaries.py](../../../../../../src/spec_parser/structure/nvm_boundaries.py) |
| 35 `spec_parser.structure.nvm_boundaries._reference_print` | 함수 | 1.3의 경계에 걸린 참조 표 두 개에서 네 인쇄 구역의 줄·원문·선과 격자를 대조한다. | [35-_reference_print/design.md](35-_reference_print/design.md) | [../../../../../../src/spec_parser/structure/nvm_boundaries.py](../../../../../../src/spec_parser/structure/nvm_boundaries.py) |
| 36 `spec_parser.structure.nvm_boundaries.reference_grids` | 함수 | 1.3의 참조 표를 넘긴 쪽에서 다섯 열로 검출한 후보를 바깥 바이트 두 열과 비트 두 열로 복원한다. | [36-reference_grids/design.md](36-reference_grids/design.md) | [../../../../../../src/spec_parser/structure/nvm_boundaries.py](../../../../../../src/spec_parser/structure/nvm_boundaries.py) |
| 37 `spec_parser.structure.nvm_boundaries._reference_cells` | 함수 | 두 상태 참조 표의 바이트·비트 칸마다 줄과 문자 순번을 따라 첫 칸부터 끝 칸까지의 직접 대응을 확인한다. | [37-_reference_cells/design.md](37-_reference_cells/design.md) | [../../../../../../src/spec_parser/structure/nvm_boundaries.py](../../../../../../src/spec_parser/structure/nvm_boundaries.py) |
| 38 `spec_parser.structure.nvm_boundaries._reference_part` | 함수 | 1.3의 연속된 참조 상태 표 한 쪽에서 유일한 바깥 설명 칸과 그 안의 비트 표를 확인한다. | [38-_reference_part/design.md](38-_reference_part/design.md) | [../../../../../../src/spec_parser/structure/nvm_boundaries.py](../../../../../../src/spec_parser/structure/nvm_boundaries.py) |
| 39 `spec_parser.structure.nvm_boundaries.join_reference_bits` | 함수 | 1.3의 상태 참조 표 189와 190에서 다음 쪽으로 이어진 비트 설명과 비트 행을 구분해 안표를 연결한다. | [39-join_reference_bits/design.md](39-join_reference_bits/design.md) | [../../../../../../src/spec_parser/structure/nvm_boundaries.py](../../../../../../src/spec_parser/structure/nvm_boundaries.py) |
| 40 `spec_parser.structure.nvm_boundaries.column_headers` | 함수 | 한 쪽에서 완결된 목록과 예약 표에서 열 이름과 뒤따르는 분류 행을 구분한다. | [40-column_headers/design.md](40-column_headers/design.md) | [../../../../../../src/spec_parser/structure/nvm_boundaries.py](../../../../../../src/spec_parser/structure/nvm_boundaries.py) |

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../01-types/design.md](../../01-types/design.md) | 원문과 조립 자료형을 참조한다. | 계약 확정·선언 준비 | 구현 착수 전 |

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| nvm-boundaries-load | 모듈 가져오기와 직접 실행 | 선언 완료, 별도 출력이나 외부 상태 변경 없음 | 공개 이름·참조·순환·모듈 초기화 예외를 확인한다. |
| nvm-boundaries-bits | 같은 절의 양쪽 인쇄와 실제 조립 표 | 독립된 필드만 참이고 이어지는 필드는 거짓 | 실제 두 표와 한 표의 계속 부분 및 변형본에서 각 호출의 입력과 불변성을 대조한다. |
| nvm-boundaries-controller | 쪽마다 머리를 반복하지 않은 표 | 머리부터 끝까지 모두 맞을 때만 순서대로 앞 표 ID 반환 | 아홉 판의 해당 쪽에서 안표와 변형된 마지막 행·누락된 쪽 및 중복 참조를 대조한다. |
| nvm-boundaries-fields | 명령별 상태 값과 미디어 오류, 이름공간 원소와 기술자 | 각 표가 완결된 경우에만 독립된 표 | 여덟 표와 번호·글자·열과 순서가 달라진 사례를 대조한다. |
| nvm-boundaries-cns | 분리된 위 첨자와 두 머리 | 정해진 원문만 참 | 인쇄된 두 머리와 다른 글꼴·순서·기준선·위치 및 판본을 대조한다. |
| nvm-boundaries-descriptors | 같은 목록과 서로 다른 기술자 표 | 전체가 같은 목록일 때만 참 | 앞뒤 머리와 구분, 안표 및 마지막 식을 변경해 대조한다. |
| nvm-boundaries-namespace | 긴 병합 이력과 두 독립된 마지막·다음 표 | 실제 경계 세 곳만 참 | 각 원본의 순서와 반복 머리, 두 표의 열·값·쪽·글자와 매핑을 개별 변경해 비교한다. |
| nvm-boundaries-reference | 1.3 157~159쪽의 상태 표와 그 안의 비트 두 표 | 바이트와 비트가 각 두 쪽에 걸쳐 이어짐 | 안표가 끝난 다음에 시작한 별개 행과 앞 비트의 설명이 계속되는 행을 대조한다. |
