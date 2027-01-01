# nvm_lists.py 설계

상위는 [../design.md](../design.md)이다.

## 요약

- 종류는 소스 파일이다.
- 이름은 `spec_parser.structure.nvm_lists`이고 구현 위치는 [../../../../../../src/spec_parser/structure/nvm_lists.py](../../../../../../src/spec_parser/structure/nvm_lists.py)이다.
- NVM 명령 집합에서 원문 기호와 줄의 들여쓰기를 확인해 같은 항목에 속하는 줄을 구한다. 글자처럼 인쇄된 작은 원과 그 옆의 설명, 다음 쪽 첫 두 줄까지 이어지는 조건을 구별한다. 명령 더블워드의 번호와 실제 목록도 구별한다. 작은 원 아래의 인쇄 줄과 다음 쪽에 걸친 조건, 초기 판의 도입 문장과 세부 항목을 확인한다. 본문과 내어쓰기를 대조해 목록과 분리된 줄을 같은 항목에 되돌린다. 최근 세 판에서 두 쪽에 걸친 조건과 쪽 끝의 독립 항목을 구별한다. 다음 항목과 관계없이 이미 끝난 문단과 조건 사이의 접속사도 구분한다.
- 표준 라이브러리와 자료형을 가져온 뒤 일반 함수를 선언한다.

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다. NVM Command 1.0~1.0e의 쓰기·복사·할당과 LBA 상태 조건 및 보호 정보 확인 절, 1.0c~1.2의 명령 더블워드 열거와 1.1~1.3의 작은 원으로 표시된 하위 항목에 해당하는 원문 줄을 사용한다. 같은 쪽의 내어쓰기와 도입 참조 대조는 이 아홉 판의 본문에 적용한다. 런타임에 다른 파일이나 외부 자료를 읽지 않는다.

## 참조 계약

[../../01-types/design.md](../../01-types/design.md)의 쪽 배치·원문 줄·문자별 근거와 조립 요소의 계약을 따른다. 위치는 왼쪽 위에서 잰 포인트, 문자와 묶음의 위치는 각각 원문 ID와 0부터 센 인덱스로 구분한다.

## 사용 조건과 보장

- 호출자는 전체 범위의 해당 판과 원래 줄을 제공한다. 같은 절의 소속·표 추출 결과와 차단 여부를 확인하고 대상 줄의 근거를 그대로 보관한다.
- 원문 줄의 분리·표시를 바꾸지 않는다. 적합한 인쇄 항목이나 위치, 쪽을 넘긴 항목 여부만 돌려준다. 검수 지적과 사용자 결정·승인을 직접 다루지 않는다.
- 인쇄가 다르거나 모호하면 보류하고, 계약 위반 등 예상하지 않은 오류는 호출자에게 전파한다.

## 공개 인터페이스

| 공개 이름 | 종류·역할 | 정의 위치·계약 | 공개 방식 |
| --- | --- | --- | --- |
| `tag_items` | 글머리표별 원래 줄을 구하는 함수 | [07-tag_items/design.md](07-tag_items/design.md) | 직접 정의하고 패키지에서 재공개하지 않는다. |
| `item_slots` | 인쇄 항목을 배치할 기존 묶음의 위치를 찾는 함수 | [08-item_slots/design.md](08-item_slots/design.md) | 직접 정의하고 패키지에서 재공개하지 않는다. |
| `tag_turn` | 쪽이 바뀌며 이어진 참조 태그 항목을 확인하는 함수 | [10-tag_turn/design.md](10-tag_turn/design.md) | 직접 정의하고 패키지에서 재공개하지 않는다. |
| `dword_lines` | 명령 더블워드 14를 목록으로 오인할 수 있는 두 쪽의 원문을 확인한다. | [14-dword_lines/design.md](14-dword_lines/design.md) | 직접 정의하고 패키지에서 재공개하지 않는다. |
| `dword_turn` | 명령 더블워드 본문의 다섯 줄과 세 줄이 하나의 문단으로 이어지는지 확인한다. | [15-dword_turn/design.md](15-dword_turn/design.md) | 직접 정의하고 패키지에서 재공개하지 않는다. |
| `ring_items` | 판본과 쪽에 해당하는 작은 원의 원문 항목을 모두 구한다. | [20-ring_items/design.md](20-ring_items/design.md) | 직접 정의하고 패키지에서 재공개하지 않는다. |
| `ring_turn` | 작은 원이 걸린 쪽 경계에서 앞 항목이 끝나는지 나머지 두 줄이 이어지는지 판별한다. | [22-ring_turn/design.md](22-ring_turn/design.md) | 직접 정의하고 패키지에서 재공개하지 않는다. |
| `early_items` | 설명과 항목을 잘못 이어 읽은 초기 개정판의 인쇄 줄을 구분한다. | [25-early_items/design.md](25-early_items/design.md) | 직접 정의하고 패키지에서 재공개하지 않는다. |
| `early_turn` | 초기 여섯 판에서 새 조건과 앞 항목이 다음 쪽으로 이어지는 경우를 구분한다. | [29-early_turn/design.md](29-early_turn/design.md) | 직접 정의하고 패키지에서 재공개하지 않는다. |
| `indented_item` | 원문 기호 한 줄과 그 뒤에 독립 문단으로 나뉜 같은 항목의 뒷줄을 확인한다. | [35-indented_item/design.md](35-indented_item/design.md) | 직접 정의하고 패키지에서 재공개하지 않는다. |
| `recent_turn` | 최근 세 판에서 서로 다른 항목과 쪽을 넘겨 이어진 저장 속성의 설명을 구별한다. | [40-recent_turn/design.md](40-recent_turn/design.md) | 직접 정의하고 패키지에서 재공개하지 않는다. |
| `separate_lead` | 다음 항목의 도입으로 연결하면 안 되는 독립 접속사와 앞 항목의 설명을 확인한다. | [44-separate_lead/design.md](44-separate_lead/design.md) | 직접 정의하고 패키지에서 재공개하지 않는다. |

## import·참조

| 가져오는 대상 | 원본·경로 | 가져오는 조건·시점 | 용도 |
| --- | --- | --- | --- |
| annotations | Python 3.12의 `__future__` | 항상·선언 전 | 타입 표기 평가 연기 |
| hashlib, re | Python 3.12 표준 라이브러리 | 항상·실행용 | 인쇄 지문과 글머리표의 글꼴 대조 |
| Box, Element, Fragment, LayoutPage, Line, TextContent, TextMap | [../../01-types/design.md](../../01-types/design.md) | 항상·실행용 | 쪽 배치·인쇄 줄·본문 조립의 원문 근거와 직접 대응 |

`from __future__ import annotations`, `import hashlib`, `import re`, `from spec_parser.types import Box, Element, Fragment, LayoutPage, Line, TextContent, TextMap` 순으로 불러온다. 불러오지 못하면 예외를 전파한다.

## 초기화·진입점

가져오기와 직접 실행에서 하위 함수를 번호 순으로 선언한다. 원문이나 사용자 설정을 별도로 읽거나 쓰는 진입점이 없다.

## 하위 설계

| 번호·이름 | 종류 | 담당 범위 | 설계서 | 구현 위치 |
| --- | --- | --- | --- | --- |
| 01 `spec_parser.structure.nvm_lists._item_line` | 함수 | 목록의 한 줄이 원문 글자·위치·표시와 직접 대응하는지 확인한다. | [01-_item_line/design.md](01-_item_line/design.md) | [../../../../../../src/spec_parser/structure/nvm_lists.py](../../../../../../src/spec_parser/structure/nvm_lists.py) |
| 02 `spec_parser.structure.nvm_lists._item_imprint` | 함수 | 목록 구간의 원문 순번·서체·인쇄 배치를 판별 원문과 비교한다. | [02-_item_imprint/design.md](02-_item_imprint/design.md) | [../../../../../../src/spec_parser/structure/nvm_lists.py](../../../../../../src/spec_parser/structure/nvm_lists.py) |
| 03 `spec_parser.structure.nvm_lists._item_rows` | 함수 | 원문 구간의 모든 글자를 번호순으로 모으고 주변의 다른 인쇄와 겹치지 않는지 확인한다. | [03-_item_rows/design.md](03-_item_rows/design.md) | [../../../../../../src/spec_parser/structure/nvm_lists.py](../../../../../../src/spec_parser/structure/nvm_lists.py) |
| 04 `spec_parser.structure.nvm_lists._tag_ranges` | 함수 | Write Zeroes와 참조 태그 목록에서 판과 쪽별로 직접 확인한 인쇄 구간을 구한다. | [04-_tag_ranges/design.md](04-_tag_ranges/design.md) | [../../../../../../src/spec_parser/structure/nvm_lists.py](../../../../../../src/spec_parser/structure/nvm_lists.py) |
| 05 `spec_parser.structure.nvm_lists._tag_marker` | 함수 | 항목의 머리표와 첫 글자 간격 및 다음 줄의 실제 들여쓰기를 확인한다. | [05-_tag_marker/design.md](05-_tag_marker/design.md) | [../../../../../../src/spec_parser/structure/nvm_lists.py](../../../../../../src/spec_parser/structure/nvm_lists.py) |
| 06 `spec_parser.structure.nvm_lists._tag_groups` | 함수 | 참조 태그의 위계와 실제 줄 수로 한 쪽의 글머리 항목을 나눈다. | [06-_tag_groups/design.md](06-_tag_groups/design.md) | [../../../../../../src/spec_parser/structure/nvm_lists.py](../../../../../../src/spec_parser/structure/nvm_lists.py) |
| 07 `spec_parser.structure.nvm_lists.tag_items` | 함수 | Write Zeroes 명령과 참조 태그 확인 절에서 글머리표별 인쇄 줄을 대조한다. | [07-tag_items/design.md](07-tag_items/design.md) | [../../../../../../src/spec_parser/structure/nvm_lists.py](../../../../../../src/spec_parser/structure/nvm_lists.py) |
| 08 `spec_parser.structure.nvm_lists.item_slots` | 함수 | 기존 묶음에서 같은 항목에 해당하는 인쇄 줄과 되돌려 놓을 우선 위치를 찾는다. | [08-item_slots/design.md](08-item_slots/design.md) | [../../../../../../src/spec_parser/structure/nvm_lists.py](../../../../../../src/spec_parser/structure/nvm_lists.py) |
| 09 `spec_parser.structure.nvm_lists._tag_entry` | 함수 | 조립된 항목과 쪽을 넘어 이어진 설명의 표시 및 원문 근거를 확인한다. | [09-_tag_entry/design.md](09-_tag_entry/design.md) | [../../../../../../src/spec_parser/structure/nvm_lists.py](../../../../../../src/spec_parser/structure/nvm_lists.py) |
| 10 `spec_parser.structure.nvm_lists.tag_turn` | 함수 | 앞쪽에서 시작한 참조 태그 항목이 뒤쪽 첫 두 줄에서 끝나는지 확인한다. | [10-tag_turn/design.md](10-tag_turn/design.md) | [../../../../../../src/spec_parser/structure/nvm_lists.py](../../../../../../src/spec_parser/structure/nvm_lists.py) |
| 11 `spec_parser.structure.nvm_lists._dword_title` | 함수 | 명령 더블워드 번호 뒤에서 인용하는 바로 다음 표의 표제를 대조한다. | [11-_dword_title/design.md](11-_dword_title/design.md) | [../../../../../../src/spec_parser/structure/nvm_lists.py](../../../../../../src/spec_parser/structure/nvm_lists.py) |
| 12 `spec_parser.structure.nvm_lists._item_space` | 함수 | 앞쪽 끝과 뒤쪽 첫 줄의 반복 꼬리선 및 쪽 사이 여백을 확인한다. | [12-_item_space/design.md](12-_item_space/design.md) | [../../../../../../src/spec_parser/structure/nvm_lists.py](../../../../../../src/spec_parser/structure/nvm_lists.py) |
| 13 `spec_parser.structure.nvm_lists._dword_case` | 함수 | 명령 더블워드 14 앞에서 쪽이 바뀐 판과 절별 인쇄 근거를 구한다. | [13-_dword_case/design.md](13-_dword_case/design.md) | [../../../../../../src/spec_parser/structure/nvm_lists.py](../../../../../../src/spec_parser/structure/nvm_lists.py) |
| 14 `spec_parser.structure.nvm_lists.dword_lines` | 함수 | 명령 더블워드 14를 목록으로 오인할 수 있는 두 쪽의 원문을 확인한다. | [14-dword_lines/design.md](14-dword_lines/design.md) | [../../../../../../src/spec_parser/structure/nvm_lists.py](../../../../../../src/spec_parser/structure/nvm_lists.py) |
| 15 `spec_parser.structure.nvm_lists.dword_turn` | 함수 | 명령 더블워드 본문의 다섯 줄과 세 줄이 하나의 문단으로 이어지는지 확인한다. | [15-dword_turn/design.md](15-dword_turn/design.md) | [../../../../../../src/spec_parser/structure/nvm_lists.py](../../../../../../src/spec_parser/structure/nvm_lists.py) |
| 16 `spec_parser.structure.nvm_lists._dword_table` | 함수 | 명령 번호 다음에 나오는 표의 25칸과 첫 가로획 및 열 이름을 확인한다. | [16-_dword_table/design.md](16-_dword_table/design.md) | [../../../../../../src/spec_parser/structure/nvm_lists.py](../../../../../../src/spec_parser/structure/nvm_lists.py) |
| 17 `spec_parser.structure.nvm_lists._copy_marks` | 함수 | 원자성과 복사 명령의 작은 원이 인쇄된 쪽과 항목별 줄 수를 대조한다. | [17-_copy_marks/design.md](17-_copy_marks/design.md) | [../../../../../../src/spec_parser/structure/nvm_lists.py](../../../../../../src/spec_parser/structure/nvm_lists.py) |
| 18 `spec_parser.structure.nvm_lists._feature_marks` | 함수 | 이름공간·보호 정보·마이그레이션과 매체 동작의 작은 원이 인쇄된 쪽과 항목별 줄 수를 대조한다. | [18-_feature_marks/design.md](18-_feature_marks/design.md) | [../../../../../../src/spec_parser/structure/nvm_lists.py](../../../../../../src/spec_parser/structure/nvm_lists.py) |
| 19 `spec_parser.structure.nvm_lists._ring_block` | 함수 | 작은 원이 시작하는 하위 항목의 각 줄과 외곽, 들여쓰기와 원문 순번을 확인한다. | [19-_ring_block/design.md](19-_ring_block/design.md) | [../../../../../../src/spec_parser/structure/nvm_lists.py](../../../../../../src/spec_parser/structure/nvm_lists.py) |
| 20 `spec_parser.structure.nvm_lists.ring_items` | 함수 | 판본과 쪽에 해당하는 작은 원의 원문 항목을 모두 구한다. | [20-ring_items/design.md](20-ring_items/design.md) | [../../../../../../src/spec_parser/structure/nvm_lists.py](../../../../../../src/spec_parser/structure/nvm_lists.py) |
| 21 `spec_parser.structure.nvm_lists._ring_case` | 함수 | 작은 원이 쪽 앞뒤에 있는 여덟 경계의 판과 절, 구간별 인쇄 근거를 구한다. | [21-_ring_case/design.md](21-_ring_case/design.md) | [../../../../../../src/spec_parser/structure/nvm_lists.py](../../../../../../src/spec_parser/structure/nvm_lists.py) |
| 22 `spec_parser.structure.nvm_lists.ring_turn` | 함수 | 작은 원이 걸린 쪽 경계에서 앞 항목이 끝나는지 나머지 두 줄이 이어지는지 판별한다. | [22-ring_turn/design.md](22-ring_turn/design.md) | [../../../../../../src/spec_parser/structure/nvm_lists.py](../../../../../../src/spec_parser/structure/nvm_lists.py) |
| 23 `spec_parser.structure.nvm_lists._early_span` | 함수 | 초기 개정판의 같은 쪽에서 다시 묶을 인쇄 구간을 찾는다. | [23-_early_span/design.md](23-_early_span/design.md) | [../../../../../../src/spec_parser/structure/nvm_lists.py](../../../../../../src/spec_parser/structure/nvm_lists.py) |
| 24 `spec_parser.structure.nvm_lists._early_parts` | 함수 | 초기 목록의 원문 순서에 따라 한 쪽의 도입·항목별 기호와 줄 수를 구한다. | [24-_early_parts/design.md](24-_early_parts/design.md) | [../../../../../../src/spec_parser/structure/nvm_lists.py](../../../../../../src/spec_parser/structure/nvm_lists.py) |
| 25 `spec_parser.structure.nvm_lists.early_items` | 함수 | 설명과 항목을 잘못 이어 읽은 초기 개정판의 인쇄 줄을 구분한다. | [25-early_items/design.md](25-early_items/design.md) | [../../../../../../src/spec_parser/structure/nvm_lists.py](../../../../../../src/spec_parser/structure/nvm_lists.py) |
| 26 `spec_parser.structure.nvm_lists._write_edges` | 함수 | 논리 블록의 할당과 비휘발성 쓰기 조건 및 Write Zeroes 한도의 판별 경계 양쪽 인쇄 근거를 구한다. | [26-_write_edges/design.md](26-_write_edges/design.md) | [../../../../../../src/spec_parser/structure/nvm_lists.py](../../../../../../src/spec_parser/structure/nvm_lists.py) |
| 27 `spec_parser.structure.nvm_lists._command_edges` | 함수 | 복사·데이터셋 관리와 보호 정보 명령의 판별 경계 양쪽 인쇄 근거를 구한다. | [27-_command_edges/design.md](27-_command_edges/design.md) | [../../../../../../src/spec_parser/structure/nvm_lists.py](../../../../../../src/spec_parser/structure/nvm_lists.py) |
| 28 `spec_parser.structure.nvm_lists._status_edges` | 함수 | LBA 범위와 상태 경보 및 상태 기록의 판별 경계 양쪽 인쇄 근거를 구한다. | [28-_status_edges/design.md](28-_status_edges/design.md) | [../../../../../../src/spec_parser/structure/nvm_lists.py](../../../../../../src/spec_parser/structure/nvm_lists.py) |
| 29 `spec_parser.structure.nvm_lists.early_turn` | 함수 | 초기 여섯 판에서 새 조건과 앞 항목이 다음 쪽으로 이어지는 경우를 구분한다. | [29-early_turn/design.md](29-early_turn/design.md) | [../../../../../../src/spec_parser/structure/nvm_lists.py](../../../../../../src/spec_parser/structure/nvm_lists.py) |
| 30 `spec_parser.structure.nvm_lists._printed_line` | 함수 | 주표제 여부와 별개로 한 줄의 원문 글자·외곽과 직접 대응을 확인한다. | [30-_printed_line/design.md](30-_printed_line/design.md) | [../../../../../../src/spec_parser/structure/nvm_lists.py](../../../../../../src/spec_parser/structure/nvm_lists.py) |
| 31 `spec_parser.structure.nvm_lists._clear_run` | 함수 | 같은 쪽의 항목을 구성하는 글자 순서와 이웃 인쇄의 간섭을 확인한다. | [31-_clear_run/design.md](31-_clear_run/design.md) | [../../../../../../src/spec_parser/structure/nvm_lists.py](../../../../../../src/spec_parser/structure/nvm_lists.py) |
| 32 `spec_parser.structure.nvm_lists._wide_marker` | 함수 | 내어쓴 기호의 서체와 뒤 본문의 실제 가로 위치를 대조한다. | [32-_wide_marker/design.md](32-_wide_marker/design.md) | [../../../../../../src/spec_parser/structure/nvm_lists.py](../../../../../../src/spec_parser/structure/nvm_lists.py) |
| 33 `spec_parser.structure.nvm_lists._wide_print` | 함수 | 같은 쪽에서 이어지는 내어쓰기 항목의 서체와 표시·인쇄 대응을 확인한다. | [33-_wide_print/design.md](33-_wide_print/design.md) | [../../../../../../src/spec_parser/structure/nvm_lists.py](../../../../../../src/spec_parser/structure/nvm_lists.py) |
| 34 `spec_parser.structure.nvm_lists._wide_breaks` | 함수 | 내어쓰기 뒤의 줄 간격과 어절의 끝을 확인한다. | [34-_wide_breaks/design.md](34-_wide_breaks/design.md) | [../../../../../../src/spec_parser/structure/nvm_lists.py](../../../../../../src/spec_parser/structure/nvm_lists.py) |
| 35 `spec_parser.structure.nvm_lists.indented_item` | 함수 | 원문 기호 한 줄과 그 뒤에 독립 문단으로 나뉜 같은 항목의 뒷줄을 확인한다. | [35-indented_item/design.md](35-indented_item/design.md) | [../../../../../../src/spec_parser/structure/nvm_lists.py](../../../../../../src/spec_parser/structure/nvm_lists.py) |
| 36 `spec_parser.structure.nvm_lists._command_print` | 함수 | 앞부분 정의와 복사·쓰기 명령의 쪽 경계에 있는 실제 줄 수와 인쇄 지문을 구한다. | [36-_command_print/design.md](36-_command_print/design.md) | [../../../../../../src/spec_parser/structure/nvm_lists.py](../../../../../../src/spec_parser/structure/nvm_lists.py) |
| 37 `spec_parser.structure.nvm_lists._feature_print` | 함수 | 상태 경보와 기능·속성 및 식별 명령의 쪽 경계에 있는 실제 줄 수와 인쇄 지문을 구한다. | [37-_feature_print/design.md](37-_feature_print/design.md) | [../../../../../../src/spec_parser/structure/nvm_lists.py](../../../../../../src/spec_parser/structure/nvm_lists.py) |
| 38 `spec_parser.structure.nvm_lists._action_print` | 함수 | 상태 보고·복구와 내보내기 및 매체 동작의 쪽 경계에 있는 실제 줄 수와 인쇄 지문을 구한다. | [38-_action_print/design.md](38-_action_print/design.md) | [../../../../../../src/spec_parser/structure/nvm_lists.py](../../../../../../src/spec_parser/structure/nvm_lists.py) |
| 39 `spec_parser.structure.nvm_lists._recent_entry` | 함수 | 최근 세 판의 쪽 경계에서 한 요소가 차지한 원래 줄을 대조한다. | [39-_recent_entry/design.md](39-_recent_entry/design.md) | [../../../../../../src/spec_parser/structure/nvm_lists.py](../../../../../../src/spec_parser/structure/nvm_lists.py) |
| 40 `spec_parser.structure.nvm_lists.recent_turn` | 함수 | 최근 세 판에서 독립한 항목과 다음 쪽에 두 줄 더 이어지는 설명을 구별한다. | [40-recent_turn/design.md](40-recent_turn/design.md) | [../../../../../../src/spec_parser/structure/nvm_lists.py](../../../../../../src/spec_parser/structure/nvm_lists.py) |
| 41 `spec_parser.structure.nvm_lists._early_lead` | 함수 | 초기 여섯 판에서 다음 항목을 도입하지 않는 접속사의 실제 인쇄 지문을 구한다. | [41-_early_lead/design.md](41-_early_lead/design.md) | [../../../../../../src/spec_parser/structure/nvm_lists.py](../../../../../../src/spec_parser/structure/nvm_lists.py) |
| 42 `spec_parser.structure.nvm_lists._command_lead` | 함수 | 최근 세 판의 명령과 상태 경보·기능 설명에서 항목 사이 접속사의 인쇄 지문을 구한다. | [42-_command_lead/design.md](42-_command_lead/design.md) | [../../../../../../src/spec_parser/structure/nvm_lists.py](../../../../../../src/spec_parser/structure/nvm_lists.py) |
| 43 `spec_parser.structure.nvm_lists._action_lead` | 함수 | 최근 세 판의 식별·배치·보호·매체 항목 앞에서 이미 끝난 설명과 접속사의 인쇄 지문을 구한다. | [43-_action_lead/design.md](43-_action_lead/design.md) | [../../../../../../src/spec_parser/structure/nvm_lists.py](../../../../../../src/spec_parser/structure/nvm_lists.py) |
| 44 `spec_parser.structure.nvm_lists.separate_lead` | 함수 | 다음 항목의 도입으로 연결하면 안 되는 독립 접속사와 앞 항목의 설명을 확인한다. | [44-separate_lead/design.md](44-separate_lead/design.md) | [../../../../../../src/spec_parser/structure/nvm_lists.py](../../../../../../src/spec_parser/structure/nvm_lists.py) |

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../01-types/design.md](../../01-types/design.md) | 원문과 조립 자료형을 참조한다. | 계약 확정·선언 준비 | 구현 착수 전 |

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| nvm-lists-load | 모듈 가져오기 및 직접 실행 | 선언만 이루어짐 | 의존 방향·예외 전파 및 파일 접근 여부를 비교한다. |
| nvm-lists-markers | 개정판 작은 원과 큰 점·네모 및 줄의 소속 | 원래 글머리표별로 나눈 항목 | 실제 41쪽의 독립한 두 묶음, 5.2.3절의 주석과 주변 항목 및 서체·획·합성 손상 사례를 대조한다. |
| nvm-lists-reference | 두 쪽의 항목, 그 아래의 설명 | 두 쪽에 걸친 참조 태그 한 항목과 독립 하위 항목 | 여섯 판의 원문 순서·마침표·누락·매핑·공백과 되읽기를 대조한다. |
| nvm-lists-dword | 쪽과 함께 나뉜 명령 번호 및 뒤 표제 | 확인된 다섯 판의 여덟 줄 본문 | 기호·문자·방해물·꼬리선·판별 지문과 절별 소속을 대조한다. |
| nvm-lists-rings | 원자성·복사·이름공간과 보호 등에서 작은 원이 인쇄된 쪽 | 세 판의 139항목 및 8곳 경계 복원 | 원문과 회전·공백·들여쓰기·인쇄 위치, 차단 및 재개봉을 비교한다. |
| nvm-lists-early | 초기 여섯 판의 조건별 항목과 쪽을 넘긴 명령 설명 | 18쪽의 73개 요소, 별개 33곳과 512자 한 항목 | 원래 도입의 끝, 항목별 기호와 끝 공백, 절·위치·주변 차단·손상과 재개봉을 대조한다. |
| nvm-lists-indent | 기호의 실제 본문 시작점과 긴 설명, 별도의 단·주석·접속어 | 독립 문단으로 나뉜 387항목의 뒷줄 보존 | 원래 1,015줄의 문자, 글꼴, 좌표, 줄 끝과 다음 항목 소속, 그림·표·원문 번호 방해를 비교한다. |
| nvm-lists-recent | 최근 세 판의 쪽을 걸친 목록과 문단 | 양쪽의 별개 항목과 두 쪽에 걸친 다섯 항목 | 원래 49곳과 기존에 이은 네 곳의 두 쪽 및 다음 문단, 인쇄 글자의 근거와 끝 공백·매핑·차단을 대조한다. |
| nvm-lists-lead | 접속사와 접근 대상·배치 핸들 결론·Type 1 주석을 뒤따르는 독립한 항목 | 65쌍의 도입 참조만 보류 | 49쪽의 실제 앞 문단과 목록 위치, 주석 두 쪽과 동일한 물리 쪽의 다른 절을 대조한다. |
