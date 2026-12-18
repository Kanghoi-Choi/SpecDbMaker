# compose.py 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 소스 파일
- 이름: `compose.py`
- 구현 위치: [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py)
- 역할: compose 소스의 선언·import·파일 상태
- 모듈: `spec_parser.structure.compose`.
- 직접 구현하는 범위: 하위 선언의 배치·import·파일 계약.
- 하위가 담당하는 범위: 아래 함수·자료형·클래스의 계약과 내부 처리.

## 범위·전제·실행 환경

[../../../../design.md](../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 지정 도구 버전을 따른다. 구현 경로는 예정 위치이며 소스·실행 검증 실적은 이 설계서에서 판정하지 않는다.

## 참조 계약

- [../../../../design.md](../../../../design.md): 전체 범위·실행 환경.
- [../../01-types/design.md](../../01-types/design.md): 자료 선언·정규 JSON·해시·불변 취급.

- [../../01-types/56-parsingrules/design.md](../../01-types/56-parsingrules/design.md): 판독 설정.

- [../05-text/design.md](../05-text/design.md): 방향별 공통 텍스트 처리.
- [../07-grid/design.md](../07-grid/design.md)의 독립된 원문 테두리 판정을 사용한다.
- [../08-headings/design.md](../08-headings/design.md)의 이미지 형태인 절 번호 위치 판정을 사용한다.

## 사용 조건과 보장

- 사용 전 조건: 참조 모듈의 계약·선언과 적용 라이브러리를 준비한다.
- 정상 완료 시 보장: 아래 공개 선언을 한 곳에서 제공한다. import만으로 PDF·저장·API 작업을 시작하지 않는다.
- 실패 시 보장: import 실패를 전파하며 입력 원문·게시 파일·외부 API를 변경하지 않는다.
- 사용자 책임: 실제 호출·자원 정리의 담당 계약은 각 하위 설계서를 따른다.

## 공개 인터페이스

| 공개 이름 | 종류·역할 | 정의 위치·계약 | 공개 방식 |
| --- | --- | --- | --- |
| `compose_document` | 섹션·요소·캡션 소유권·원문 매핑·페이지 간 병합을 구성한다. | [01-compose_document/design.md](01-compose_document/design.md) | 직접 정의 |

compose_document는 Layout·DocumentSpec·ScopePolicy·ParsingRules를 받아 DocumentData를 반환한다. 셀별로 text.build_lines·join_lines를 사용하고 본문의 고정폭 식별자는 text.inline_neighbors로 이웃을 확인한다. 원문 bbox와 Fragment.rotation을 보존한다.

## import·참조

| 가져오는 대상 | 원본·경로 | 가져오는 조건·시점 | 용도 |
| --- | --- | --- | --- |
| re, unicodedata, math, statistics.median | Python 표준 라이브러리 | 항상·실행용 | 문자·표식 대조, 좌표 검사, 글자 크기와 행의 중앙값 계산 |
| datetime.date | Python 표준 라이브러리 | 항상·실행용 | 발행일의 실재 여부와 시간 순서 비교 |
| copy, json, hashlib, dataclasses.asdict·fields·is_dataclass·replace | Python 표준 라이브러리 | 항상·실행용 | 후보의 독립 사본, 정규 JSON, 해시와 불변 값 구성 |
| types.UnionType, typing.Literal·TypeAliasType·Union·get_args·get_origin·get_type_hints | Python 표준 라이브러리 | 항상·실행용 | 중첩 입력 타입 해석과 검사 |
| Box, Char, Edge, DocumentSpec, ScopePolicy, Fragment, Element, PageData, DocumentData, HeadingHint, Hint, ImageBox, Issue, Line, LayoutPage, Layout, StructureError, RegionRequest, Section, TextContent, FigureContent, TableContent, Cell, TextMap, TextRun, Excluded, Merge | `spec_parser.types`: [../../01-types/design.md](../../01-types/design.md) | 항상·실행용 | 계약·선언 또는 실제 하위 호출 |

표의 프로젝트 선언은 원본 모듈에서 같은 이름으로 가져온다. 별칭·TYPE_CHECKING 전용·함수 내부 지연 import로 순환을 숨기지 않는다. 타입 표기는 `from __future__ import annotations`로 지연 평가하되 의존 검사에는 포함한다.

| 가져오는 대상 | 원본·경로 | 가져오는 조건·시점 | 용도 |
| --- | --- | --- | --- |
| ParsingRules | [../../01-types/design.md](../../01-types/design.md) | 항상·실행용 | 규격별 설정 입력 |
| build_lines, has_wide_space, inline_neighbors, join_lines | [../05-text/design.md](../05-text/design.md) | 항상·실행용 | 공통 문자·매핑 처리와 식별자 위치 검사 |
| cell_frame | [../07-grid/design.md](../07-grid/design.md) | 항상·실행용 | `from spec_parser.structure.grid import cell_frame`으로 격자 칸에 대응하는 원문 선을 확인한다. |
| number_image | [../08-headings/design.md](../08-headings/design.md) | 항상·실행용 | `from spec_parser.structure.headings import number_image`로 제목 바로 앞의 이미지 위치를 대조한다. |
| Box, Char, Edge | [../../01-types/design.md](../../01-types/design.md) | 항상·실행용 | 누락 칸과 본문 밑줄의 좌표·원문 문자·선 대조 |

## 하위 설계

| 번호·이름 | 종류 | 담당 범위 | 설계서 | 구현 위치 |
| --- | --- | --- | --- | --- |
| 01 `spec_parser.structure.compose.compose_document` | 함수 | 섹션·요소·캡션 소유권·원문 매핑·페이지 간 병합을 구성한다. | [01-compose_document/design.md](01-compose_document/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 02 `spec_parser.structure.compose._has_cell_border` | 함수 | 누락 칸을 뒷받침하는 원문 직사각형과 문자를 대조한다. | [02-_has_cell_border/design.md](02-_has_cell_border/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 03 `spec_parser.structure.compose._text_underline` | 함수 | 얇은 직사각형과 같은 줄의 본문 글자를 대조해 밑줄 위치와 문자 ID를 반환한다. | [03-_text_underline/design.md](03-_text_underline/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 04 `spec_parser.structure.compose._restore_row` | 함수 | 같은 물리 행으로 확인된 줄의 문자를 가로 위치순으로 복원한다. | [04-_restore_row/design.md](04-_restore_row/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 05 `spec_parser.structure.compose._value_continues` | 함수 | 등호 뒤의 값이나 숫자별 설명에 이어지는 한 줄을 판독한다. | [05-_value_continues/design.md](05-_value_continues/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 06 `spec_parser.structure.compose._assignment_rows` | 함수 | 나란히 반복되는 목록의 항목명과 값을 같은 항목으로 연결한다. | [06-_assignment_rows/design.md](06-_assignment_rows/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 07 `spec_parser.structure.compose._option_marker` | 함수 | 들여쓴 숫자 설명 앞의 작은 원 표식을 공백과 대조한다. | [07-_option_marker/design.md](07-_option_marker/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 08 `spec_parser.structure.compose._option_rows` | 함수 | 상위 항목 아래 반복되는 숫자별 하위 목록을 확인한다. | [08-_option_rows/design.md](08-_option_rows/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 09 `spec_parser.structure.compose._identifier_sequence` | 함수 | 가로순 문자 ID와 글꼴·간격이 같은 행의 식별자 순서를 지지하는지 확인한다. | [09-_identifier_sequence/design.md](09-_identifier_sequence/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 10 `spec_parser.structure.compose._identifier_row` | 함수 | 다른 줄과 섞이지 않는 한 행의 본문·식별자·공백 조각을 모은다. | [10-_identifier_row/design.md](10-_identifier_row/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 11 `spec_parser.structure.compose._identifier_spacing` | 함수 | 양쪽 맞춤의 반복 간격과 실제 공백이 긴 단 경계를 이루는지 대조한다. | [11-_identifier_spacing/design.md](11-_identifier_spacing/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 12 `spec_parser.structure.compose._explanatory_equality` | 함수 | 등호가 긴 주석이나 괄호 속 값의 일부이고 다음 줄까지 설명이 이어지는지 확인한다. | [12-_explanatory_equality/design.md](12-_explanatory_equality/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 13 `spec_parser.structure.compose._region_identifier_lines` | 함수 | 한 셀이나 한 그림에서 원문 순서가 뒤바뀐 식별자 행을 복원한다. | [13-_region_identifier_lines/design.md](13-_region_identifier_lines/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 14 `spec_parser.structure.compose._source_sequence` | 함수 | 한 페이지 안에서 실제 원문 문자 번호의 연속성을 검사한다. | [14-_source_sequence/design.md](14-_source_sequence/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 15 `spec_parser.structure.compose._tabbed_line` | 함수 | 항목명 뒤에 공백으로 나타나는 탭 위치와 같은 행의 조각을 모은다. | [15-_tabbed_line/design.md](15-_tabbed_line/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 16 `spec_parser.structure.compose._tabbed_assignments` | 함수 | 앞뒤 항목의 실제 공백 위치와 맞는 단독 등호 설명을 연결한다. | [16-_tabbed_assignments/design.md](16-_tabbed_assignments/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 17 `spec_parser.structure.compose._field_continues` | 함수 | 목록 이름 뒤의 If와 다음 쪽의 같은 이름으로 시작하는 조건문을 확인한다. | [17-_field_continues/design.md](17-_field_continues/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 18 `spec_parser.structure.compose._cover_groups` | 함수 | 첫 쪽에서 서로 다른 굵기와 반복된 빈 줄로 구분된 발행 정보의 시작점을 찾는다. | [18-_cover_groups/design.md](18-_cover_groups/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 19 `spec_parser.structure.compose._plain_frame` | 함수 | 글자 영역의 테두리에 네 변이 있고 내부의 다른 획이 없는지 확인한다. | [19-_plain_frame/design.md](19-_plain_frame/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 20 `spec_parser.structure.compose._frame_identifier_lines` | 함수 | 단순한 그림 테두리 안에서 반복된 식별자의 글자 순서를 복원한다. | [20-_frame_identifier_lines/design.md](20-_frame_identifier_lines/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 21 `spec_parser.structure.compose._cell_note` | 함수 | 숫자·UID·PIN 값에 붙은 작은 주석 번호 한 글자를 찾는다. | [21-_cell_note/design.md](21-_cell_note/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 22 `spec_parser.structure.compose._closed_row_continues` | 함수 | 반복 머리행이 있는 표에서 닫힌 쪽 경계의 UID와 열 목록을 대조한다. | [22-_closed_row_continues/design.md](22-_closed_row_continues/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 23 `spec_parser.structure.compose._wrapped_token` | 함수 | 줄 끝과 다음 줄 첫 부분이 하나의 이름을 이루는지 다른 표기와 대조한다. | [23-_wrapped_token/design.md](23-_wrapped_token/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 24 `spec_parser.structure.compose._join_content` | 함수 | 문장과 셀을 연결한 뒤 낱말 내부의 합성 공백만 매핑과 함께 제거한다. | [24-_join_content/design.md](24-_join_content/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 25 `spec_parser.structure.compose._flow_continues` | 함수 | 한 쪽의 연속한 문장과 들여 쓴 항목을 확인한다. | [25-_flow_continues/design.md](25-_flow_continues/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 26 `spec_parser.structure.compose._item_continues` | 함수 | 쪽을 넘긴 항목과 다음 표식의 정렬을 확인한다. | [26-_item_continues/design.md](26-_item_continues/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 27 `spec_parser.structure.compose._row_overflows` | 함수 | 반복된 세로 열 이름 아래의 데이터 행이 앞쪽에 들어가는지 판정한다. | [27-_row_overflows/design.md](27-_row_overflows/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 28 `spec_parser.structure.compose._bit_header` | 함수 | 바이트 순번과 비트 위치를 쓰는 표의 첫 행을 확인한다. | [28-_bit_header/design.md](28-_bit_header/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 29 `spec_parser.structure.compose._revision_history` | 함수 | 두 개정 이력 표의 판본과 실제 날짜 순서를 확인한다. | [29-_revision_history/design.md](29-_revision_history/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 30 `spec_parser.structure.compose._legend_bounds` | 함수 | 선 표본과 설명이 맞는 오른쪽 범례의 영역을 확인한다. | [30-_legend_bounds/design.md](30-_legend_bounds/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 31 `spec_parser.structure.compose._fixed_token` | 함수 | 고정폭 이름과 16진수의 표기 및 양쪽 구분자를 확인한다. | [31-_fixed_token/design.md](31-_fixed_token/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 32 `spec_parser.structure.compose._hex_spacing` | 함수 | 고정폭 16진수 옆의 공백과 순번 탭을 확인한다. | [32-_hex_spacing/design.md](32-_hex_spacing/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 33 `spec_parser.structure.compose._numbered_tail` | 함수 | 앞 문장이 숫자와 마침표에서 이어지는지 검사한다. | [33-_numbered_tail/design.md](33-_numbered_tail/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 34 `spec_parser.structure.compose._separate_item` | 함수 | 같은 글머리표 문구에서 다음 순번이 시작하는지 확인한다. | [34-_separate_item/design.md](34-_separate_item/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 35 `spec_parser.structure.compose._distinct_paragraphs` | 함수 | 앞부분과 문서 안의 확정된 문단 간격을 대조한다. | [35-_distinct_paragraphs/design.md](35-_distinct_paragraphs/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 36 `spec_parser.structure.compose._separate_assignments` | 함수 | 별도 글머리표의 수치와 괄호 설명을 확인한다. | [36-_separate_assignments/design.md](36-_separate_assignments/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 37 `spec_parser.structure.compose._roman_successor` | 함수 | 소문자 로마 순번의 연속과 내어쓰기를 검사한다. | [37-_roman_successor/design.md](37-_roman_successor/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 38 `spec_parser.structure.compose._nested_lead` | 함수 | 상위 항목이 다음 쪽에서 하위 목록을 도입하는지 확인한다. | [38-_nested_lead/design.md](38-_nested_lead/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 39 `spec_parser.structure.compose._reference_labels` | 함수 | 대괄호 번호가 연속인 참고문헌을 구분한다. | [39-_reference_labels/design.md](39-_reference_labels/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 40 `spec_parser.structure.compose._uid_wrap` | 함수 | 두 줄로 갈린 UID와 마지막 공백을 확인한다. | [40-_uid_wrap/design.md](40-_uid_wrap/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 41 `spec_parser.structure.compose._inline_reference` | 함수 | 본문 속에서 줄을 바꾼 표·그림 번호를 구분한다. | [41-_inline_reference/design.md](41-_inline_reference/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 42 `spec_parser.structure.compose._exchange_arrows` | 함수 | 두 참여자 쪽의 화살촉 접점 높이를 구한다. | [42-_exchange_arrows/design.md](42-_exchange_arrows/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 43 `spec_parser.structure.compose._session_phases` | 함수 | 양방향 화살표와 세션 단계별 범례를 확인한다. | [43-_session_phases/design.md](43-_session_phases/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 44 `spec_parser.structure.compose._message_flow` | 함수 | 참여자 사이의 요청과 응답 또는 단계 도해를 구분한다. | [44-_message_flow/design.md](44-_message_flow/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 45 `spec_parser.structure.compose._flow_bounds` | 함수 | 흐름도 안쪽 제목의 잘리는 글자 범위를 구한다. | [45-_flow_bounds/design.md](45-_flow_bounds/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 46 `spec_parser.structure.compose._integer_range` | 함수 | 줄 경계의 정수 범위와 상한을 확인한다. | [46-_integer_range/design.md](46-_integer_range/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 47 `spec_parser.structure.compose._split_term` | 함수 | 쪽 경계에서 대문자로 이어지는 명칭을 대조한다. | [47-_split_term/design.md](47-_split_term/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 48 `spec_parser.structure.compose._paired_borders` | 함수 | 가로선과 세로선의 교차 범위를 확인한다. | [48-_paired_borders/design.md](48-_paired_borders/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 49 `spec_parser.structure.compose._ruled_columns` | 함수 | 두 줄 테두리로 어긋난 열의 위치를 복원한다. | [49-_ruled_columns/design.md](49-_ruled_columns/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 50 `spec_parser.structure.compose._rounded_frames` | 함수 | 서로 붙은 첨자 배경에서 모서리와 직선이 닫힌 상자를 찾는다. | [50-_rounded_frames/design.md](50-_rounded_frames/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 51 `spec_parser.structure.compose._script_positions` | 함수 | 크기·글꼴·높이와 표기를 대조하여 밑과 첨자의 경계를 찾는다. | [51-_script_positions/design.md](51-_script_positions/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 52 `spec_parser.structure.compose._script_frames` | 함수 | 붙어 있는 배경과 첨자 표기의 각 부분을 대조한다. | [52-_script_frames/design.md](52-_script_frames/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 53 `spec_parser.structure.compose._frame_candidate` | 함수 | 밑과 지수의 배경을 중첩 표로 중복 추정한 경우를 식별한다. | [53-_frame_candidate/design.md](53-_frame_candidate/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 54 `spec_parser.structure.compose._script_text` | 함수 | 첨자와 밑의 좌표를 나누어 보존하면서 표 셀의 본문과 매핑을 만든다. | [54-_script_text/design.md](54-_script_text/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 55 `spec_parser.structure.compose._script_cell` | 함수 | 한 셀의 원문 문자 순서와 첨자·줄바꿈 위치를 함께 복원한다. | [55-_script_cell/design.md](55-_script_cell/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 56 `spec_parser.structure.compose._script_grid` | 함수 | 온전한 격자의 한 본문 셀에서 첨자 배경과 원문 전체를 대조한다. | [56-_script_grid/design.md](56-_script_grid/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 57 `spec_parser.structure.compose._field_example` | 함수 | 서술문에 포함된 필드의 선택 값이나 고정된 설정 예시를 구별한다. | [57-_field_example/design.md](57-_field_example/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 58 `spec_parser.structure.compose._field_description` | 함수 | 고정 값을 지정하는 설명이 같은 쪽의 인접한 한 줄과 이어지는지 확인한다. | [58-_field_description/design.md](58-_field_description/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 59 `spec_parser.structure.compose._footer_rules` | 함수 | 쪽 번호 위의 같은 자리에 반복되는 꼬리말 구분선의 네 변을 확인한다. | [59-_footer_rules/design.md](59-_footer_rules/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 60 `spec_parser.structure.compose._footer_box` | 함수 | 한 쪽에서 인쇄 번호 위의 얇은 사각형이 독립된 구분선인지 확인한다. | [60-_footer_box/design.md](60-_footer_box/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 61 `spec_parser.structure.compose._cut_spaces` | 함수 | 확정한 합성 공백을 표시 문자열과 위치 대응에서 함께 뺀다. | [61-_cut_spaces/design.md](61-_cut_spaces/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 62 `spec_parser.structure.compose._inline_spacing` | 함수 | 본문과 표 셀의 코드 배경과 문장부호 사이에 삽입된 공백을 확인한다. | [62-_inline_spacing/design.md](62-_inline_spacing/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 63 `spec_parser.structure.compose._inline_flow` | 함수 | 다음 줄의 코드 배경이 앞줄 왼쪽에 맞춰진 미완 문장을 확인한다. | [63-_inline_flow/design.md](63-_inline_flow/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 64 `spec_parser.structure.compose._inset_item` | 함수 | 여백 번호가 끼어 있는 목록 표식을 앞 항목의 설명과 구별한다. | [64-_inset_item/design.md](64-_inset_item/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 65 `spec_parser.structure.compose._distinct_algorithms` | 함수 | 표제와 첫 필드가 서로 다른 알고리즘을 나타내는 구조 표를 구분한다. | [65-_distinct_algorithms/design.md](65-_distinct_algorithms/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 66 `spec_parser.structure.compose._inline_gap` | 함수 | 양쪽 줄의 코드 배경을 포함해 두 행 사이에 별도 선이 있는지 확인한다. | [66-_inline_gap/design.md](66-_inline_gap/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 67 `spec_parser.structure.compose._split_code` | 함수 | 줄 경계에 걸친 고정폭 복합 명칭을 다른 온전한 표기와 대조한다. | [67-_split_code/design.md](67-_split_code/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 68 `spec_parser.structure.compose._inline_return` | 함수 | 코드로 시작한 미완 문장이 본문 왼쪽 위치에서 이어지는지 확인한다. | [68-_inline_return/design.md](68-_inline_return/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 69 `spec_parser.structure.compose._item_number` | 함수 | 목록 표식 바로 뒤에 있는 여백 숫자의 문자 순서와 위치를 확인한다. | [69-_item_number/design.md](69-_item_number/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 70 `spec_parser.structure.compose._reference_url` | 함수 | 글머리표가 있는 참고문헌에서 다음 줄로 나뉜 PDF 주소를 확인한다. | [70-_reference_url/design.md](70-_reference_url/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 71 `spec_parser.structure.compose._hanging_item` | 함수 | 글머리표나 번호 뒤의 본문에 맞춰 줄을 바꾼 미완 목록을 확인한다. | [71-_hanging_item/design.md](71-_hanging_item/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 72 `spec_parser.structure.compose._numbered_example` | 함수 | 명시된 항목 수만큼 순번이 끝난 뒤 예시 도해로 넘어가는지 확인한다. | [72-_numbered_example/design.md](72-_numbered_example/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 73 `spec_parser.structure.compose._rounded_frame` | 함수 | 네 변과 둥근 모서리가 하나의 사각형을 이루는지 확인한다. | [73-_rounded_frame/design.md](73-_rounded_frame/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 74 `spec_parser.structure.compose._function_lines` | 함수 | 한 식의 이어지는 인수와 개별 함수 호출의 구문을 확인한다. | [74-_function_lines/design.md](74-_function_lines/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 75 `spec_parser.structure.compose._framed_formula` | 함수 | 둥근 배경에 놓인 독립 식의 원문과 글꼴·위치·구문을 확인한다. | [75-_framed_formula/design.md](75-_framed_formula/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 76 `spec_parser.structure.compose._formula_intro` | 함수 | 번호가 있는 도입 항목과 식 및 변수 설명의 경계를 확인한다. | [76-_formula_intro/design.md](76-_formula_intro/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 77 `spec_parser.structure.compose._inline_field` | 함수 | 본문 중간에 배경으로 구별한 필드 값이나 비교와 독립 수식을 구분한다. | [77-_inline_field/design.md](77-_inline_field/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 78 `spec_parser.structure.compose._message_noun` | 함수 | 앞줄의 관사와 메시지 이름 뒤에 필드를 포함한 메시지 설명이 이어지는지 대조한다. | [78-_message_noun/design.md](78-_message_noun/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 79 `spec_parser.structure.compose._list_subscript` | 함수 | 괄호 안에서 별도 줄로 떨어진 목록의 아래첨자를 복원한다. | [79-_list_subscript/design.md](79-_list_subscript/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 80 `spec_parser.structure.compose._word_boundary` | 함수 | 줄을 바꾼 낱말 두 부분의 전체 원문을 대조한다. | [80-_word_boundary/design.md](80-_word_boundary/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 81 `spec_parser.structure.compose._slash_token` | 함수 | 슬래시 다음 행으로 넘어간 약어 쌍이나 웹 주소를 확인한다. | [81-_slash_token/design.md](81-_slash_token/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 82 `spec_parser.structure.compose._compound_parts` | 함수 | 하이픈에 이어지는 반복 단위·접두어와 복합 수식어를 구분한다. | [82-_compound_parts/design.md](82-_compound_parts/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 83 `spec_parser.structure.compose._split_compound` | 함수 | 같은 서체의 두 줄에서 나뉜 약어·주소와 복합어를 판정한다. | [83-_split_compound/design.md](83-_split_compound/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 84 `spec_parser.structure.compose._band_frame` | 함수 | 쪽 위아래에 맞닿은 한 줄 배경의 네 변과 공유 경계를 확인한다. | [84-_band_frame/design.md](84-_band_frame/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 85 `spec_parser.structure.compose._band_lines` | 함수 | 연속 배경 안에서 한 줄씩 원문과 일반 서체, 여백을 대조한다. | [85-_band_lines/design.md](85-_band_lines/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 86 `spec_parser.structure.compose._band_pairs` | 함수 | 조건절과 같은 주어를 다음 쪽에서 반복하는 전폭 배경의 쌍을 확인한다. | [86-_band_pairs/design.md](86-_band_pairs/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 87 `spec_parser.structure.compose._plain_rows` | 함수 | 경계와 셀로 병합이나 누락이 없는 행렬을 확인한다. | [87-_plain_rows/design.md](87-_plain_rows/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 88 `spec_parser.structure.compose._bit_border` | 함수 | 비트 표 단위 셀의 네 변에 해당하는 수평선과 수직선을 확인한다. | [88-_bit_border/design.md](88-_bit_border/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 89 `spec_parser.structure.compose._byte_cells` | 함수 | 두 열의 단위 셀마다 원문 순서·서체·문자 위치와 네 변을 확인한다. | [89-_byte_cells/design.md](89-_byte_cells/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 90 `spec_parser.structure.compose._bit_labels` | 함수 | 비트별 설명에서 7부터 0까지 배정이 이어지는지 확인한다. | [90-_bit_labels/design.md](90-_bit_labels/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 91 `spec_parser.structure.compose._byte_offset` | 함수 | 해당 설명 칸의 행에서 단일 바이트 위치를 확인한다. | [91-_byte_offset/design.md](91-_byte_offset/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 92 `spec_parser.structure.compose._nested_bits` | 함수 | 설명 칸과 같은 오른쪽·아래쪽 경계를 갖는 비트 표를 구분한다. | [92-_nested_bits/design.md](92-_nested_bits/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 93 `spec_parser.structure.compose._byte_definition` | 함수 | 별도 형제 표가 한 바이트의 모든 비트 또는 값을 설명하는지 확인한다. | [93-_byte_definition/design.md](93-_byte_definition/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 94 `spec_parser.structure.compose._cell_dividers` | 함수 | 같은 위치의 수평·수직 선분을 이어 셀을 관통하는 내부 선을 찾는다. | [94-_cell_dividers/design.md](94-_cell_dividers/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 95 `spec_parser.structure.compose._timing_continues` | 함수 | 시간 매개변수 표의 최대 대기 시간 행이 다음 쪽으로 넘어간 근거를 확인한다. | [95-_timing_continues/design.md](95-_timing_continues/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 96 `spec_parser.structure.compose._dimension_span` | 함수 | 캡슐 아래 치수선의 길이와 양 끝 및 중심을 확인한다. | [96-_dimension_span/design.md](96-_dimension_span/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 97 `spec_parser.structure.compose._block_outlines` | 함수 | 구간마다 둥근 모서리 네 개와 네 변을 대조한다. | [97-_block_outlines/design.md](97-_block_outlines/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 98 `spec_parser.structure.compose._panel_sides` | 함수 | 캡슐을 이루는 모든 구간의 좌우 경계와 외곽을 확인한다. | [98-_panel_sides/design.md](98-_panel_sides/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 99 `spec_parser.structure.compose._capsule_blocks` | 함수 | 캡슐 각 구간에서 대기열과 데이터·미정 영역의 이름을 대조한다. | [99-_capsule_blocks/design.md](99-_capsule_blocks/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 100 `spec_parser.structure.compose._offset_pointer` | 함수 | 데이터 시작 위치 식 아래의 수직 화살표와 세 모서리의 대응을 확인한다. | [100-_offset_pointer/design.md](100-_offset_pointer/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 101 `spec_parser.structure.compose._capsule_labels` | 함수 | 캡슐의 바이트 번호·구간명·치수선 아래 표기를 대조한다. | [101-_capsule_labels/design.md](101-_capsule_labels/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 102 `spec_parser.structure.compose._capsule_bounds` | 함수 | 한 캡션에 속한 한두 개의 캡슐 도해와 치수선을 한 영역으로 묶는다. | [102-_capsule_bounds/design.md](102-_capsule_bounds/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 103 `spec_parser.structure.compose._namespace_bar` | 함수 | NSID 막대의 네 구간과 유효 구간을 나타내는 중괄호를 확인한다. | [103-_namespace_bar/design.md](103-_namespace_bar/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 104 `spec_parser.structure.compose._namespace_rows` | 함수 | 두 상태도 테두리와 각 행에 있는 두 상자의 위치를 구한다. | [104-_namespace_rows/design.md](104-_namespace_rows/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 105 `spec_parser.structure.compose._namespace_arrows` | 함수 | 두 확대선과 상태 사이 세 화살표 및 상자 외곽을 확인한다. | [105-_namespace_arrows/design.md](105-_namespace_arrows/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 106 `spec_parser.structure.compose._namespace_tokens` | 함수 | NSID 표기의 글자와 위치가 기대한 항목에 한 번씩 대응하는지 확인한다. | [106-_namespace_tokens/design.md](106-_namespace_tokens/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 107 `spec_parser.structure.compose._namespace_labels` | 함수 | NSID 유형의 눈금과 경계, 상태 상자의 표기 위치를 대조한다. | [107-_namespace_labels/design.md](107-_namespace_labels/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 108 `spec_parser.structure.compose._namespace_bounds` | 함수 | NSID 유형의 막대와 중괄호, 상태 관계도가 차지하는 영역을 확인한다. | [108-_namespace_bounds/design.md](108-_namespace_bounds/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 109 `spec_parser.structure.compose._raised_digit` | 함수 | 머리글에서 숫자가 앞 문자와 다음 공백 사이에 솟아 있는지 확인한다. | [109-_raised_digit/design.md](109-_raised_digit/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 110 `spec_parser.structure.compose._header_text` | 함수 | 위첨자 위치와 실제 공백을 보존한 머리글의 조각과 문자 매핑을 만든다. | [110-_header_text/design.md](110-_header_text/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 111 `spec_parser.structure.compose._header_cell` | 함수 | 머리행의 다른 줄로 빠진 위첨자 숫자를 원래 글자 사이로 되돌린다. | [111-_header_cell/design.md](111-_header_cell/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 112 `spec_parser.structure.compose._justified_block` | 함수 | 양쪽을 맞춰 조판한 본문과 짧은 마지막 줄의 원문을 대조한다. | [112-_justified_block/design.md](112-_justified_block/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 113 `spec_parser.structure.compose._page_paragraphs` | 함수 | 반복 구분선과 남은 줄 폭으로 쪽 경계의 두 문단이 독립인지 확인한다. | [113-_page_paragraphs/design.md](113-_page_paragraphs/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 114 `spec_parser.structure.compose._group_headings` | 함수 | 전체 열에 걸친 분류 행과 실제 열 이름을 구분한다. | [114-_group_headings/design.md](114-_group_headings/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 115 `spec_parser.structure.compose._table_baseline` | 함수 | 표 아래에서 마지막 한 칸의 테두리와 맞닿은 가로선을 대조한다. | [115-_table_baseline/design.md](115-_table_baseline/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 116 `spec_parser.structure.compose._padded_heading` | 함수 | Bits 머리 칸에서 이중으로 칠한 배경의 네 변과 여백을 확인한다. | [116-_padded_heading/design.md](116-_padded_heading/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 117 `spec_parser.structure.compose._note_label` | 함수 | 영문 표기와 열의 용도를 대조해 숫자가 달린 단위나 식을 구분한다. | [117-_note_label/design.md](117-_note_label/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 118 `spec_parser.structure.compose._raised_note` | 함수 | 표 본문의 명칭 끝에 올라간 번호를 원문 순서로 복원한다. | [118-_raised_note/design.md](118-_raised_note/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 119 `spec_parser.structure.compose._column_spaces` | 함수 | 세로 제목의 원문 끝 공백이 다음 분류 행에 배정되었는지 확인한다. | [119-_column_spaces/design.md](119-_column_spaces/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 120 `spec_parser.structure.compose._reservation_header` | 함수 | 예약별 명령 처리 표의 두 머리행과 본문의 명령 분류를 구분한다. | [120-_reservation_header/design.md](120-_reservation_header/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 121 `spec_parser.structure.compose._right_frame` | 함수 | 안팎 표 각각의 모든 행을 잇는 오른쪽 두 선의 중심을 찾는다. | [121-_right_frame/design.md](121-_right_frame/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 122 `spec_parser.structure.compose._word_labels` | 함수 | 두 바이트 회전 속도 필드 안의 예외 값과 나머지 값이 순서대로 있는지 확인한다. | [122-_word_labels/design.md](122-_word_labels/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 123 `spec_parser.structure.compose._word_margins` | 함수 | 바깥 표의 머리 칸과 안쪽 표의 여백에 다른 내용이 없는지 확인한다. | [123-_word_margins/design.md](123-_word_margins/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 124 `spec_parser.structure.compose._word_tables` | 함수 | 추출 중 한 경계로 묶인 바이트 표와 두 바이트 값 표를 분리한다. | [124-_word_tables/design.md](124-_word_tables/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 125 `spec_parser.structure.compose._scale_frame` | 함수 | 두 행의 눈금 그림 오른쪽에서 격자가 놓친 닫힌 테두리를 확인한다. | [125-_scale_frame/design.md](125-_scale_frame/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 126 `spec_parser.structure.compose._ruled_side` | 함수 | 끝 칸 바깥의 두 세로선과 행별 가로 획이 같은 테두리인지 판정한다. | [126-_ruled_side/design.md](126-_ruled_side/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 127 `spec_parser.structure.compose._grid_sides` | 함수 | 완전한 격자의 양끝을 두른 선만 별도 도형 후보에서 가려낸다. | [127-_grid_sides/design.md](127-_grid_sides/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 128 `spec_parser.structure.compose._inset_rows` | 함수 | 각 칸이 이중선으로 닫힌 3행 또는 4행의 안쪽 윤곽을 찾는다. | [128-_inset_rows/design.md](128-_inset_rows/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 129 `spec_parser.structure.compose._atom_fields` | 함수 | Short Atom과 Medium Atom의 필드별 폭과 원문 기호를 확인한다. | [129-_atom_fields/design.md](129-_atom_fields/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 130 `spec_parser.structure.compose._atom_grid` | 함수 | 비트 행의 열과 각 필드의 병합 범위를 대조해 Atom 표의 칸 경계를 복원한다. | [130-_atom_grid/design.md](130-_atom_grid/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 131 `spec_parser.structure.compose._framed_end` | 함수 | 지정한 범위에서 모든 행을 잇는 이중 세로선과 가로선의 접점을 확인한다. | [131-_framed_end/design.md](131-_framed_end/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 132 `spec_parser.structure.compose._field_parts` | 함수 | 상위 바이트 범위·설명 도입부와 내부 표, 끝 공백의 원문 순서를 확인한다. | [132-_field_parts/design.md](132-_field_parts/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 133 `spec_parser.structure.compose._range_labels` | 함수 | 바이트 범위와 안쪽 표의 모든 비트 번호 및 설명을 대조한다. | [133-_range_labels/design.md](133-_range_labels/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 134 `spec_parser.structure.compose._bit_column` | 함수 | 별도 후보에 비트 번호만 남은 중첩 표에서 오른쪽 설명 열을 복원한다. | [134-_bit_column/design.md](134-_bit_column/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 135 `spec_parser.structure.compose._command_axis` | 함수 | 32비트 명령 도해의 바이트 오프셋과 눈금 및 구분선을 대조한다. | [135-_command_axis/design.md](135-_command_axis/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 136 `spec_parser.structure.compose._command_offsets` | 함수 | 명령 도해의 요청·응답 표시와 가변 데이터 및 바이트 위치의 연속성을 확인한다. | [136-_command_offsets/design.md](136-_command_offsets/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 137 `spec_parser.structure.compose._command_diagram` | 함수 | 위쪽 눈금과 오른쪽 바이트 끝 표기까지 포함한 명령 도해의 경계를 정한다. | [137-_command_diagram/design.md](137-_command_diagram/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 138 `spec_parser.structure.compose._drawing_space` | 함수 | 도해가 판면 안에 있고 위쪽 단독 표제까지 다른 내용과 충돌하지 않는지 확인한다. | [138-_drawing_space/design.md](138-_drawing_space/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 139 `spec_parser.structure.compose._drawing_extent` | 함수 | 그림 후보와 원문 글자를 모두 담고 주변 문자와 획을 자르지 않는 영역을 정한다. | [139-_drawing_extent/design.md](139-_drawing_extent/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 140 `spec_parser.structure.compose._component_edges` | 함수 | 구성도에 분포하는 모서리 획과 세로 연결선을 확인한다. | [140-_component_edges/design.md](140-_component_edges/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 141 `spec_parser.structure.compose._device_labels` | 함수 | NVMe 관리 장치 그림의 캡션과 계층·장치·슬롯·서비스 관계를 대조한다. | [141-_device_labels/design.md](141-_device_labels/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 142 `spec_parser.structure.compose._device_diagram` | 함수 | 계층도와 장치 구성도에서 전체 원문 글자와 외곽선을 포함한 그림 좌표를 구한다. | [142-_device_diagram/design.md](142-_device_diagram/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 143 `spec_parser.structure.compose._port_heads` | 함수 | 포트 이름의 가로 위치와 바로 아래 위쪽 화살촉의 대응을 확인한다. | [143-_port_heads/design.md](143-_port_heads/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 144 `spec_parser.structure.compose._port_labels` | 함수 | 포트 구성도의 캡션, 컨트롤러 수와 네임스페이스 식별 정보를 대조한다. | [144-_port_labels/design.md](144-_port_labels/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 145 `spec_parser.structure.compose._port_diagram` | 함수 | 포트 구성도에서 위쪽 이름과 도메인의 통신 경계 범례까지 포함한 영역을 구한다. | [145-_port_diagram/design.md](145-_port_diagram/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 146 `spec_parser.structure.compose._drawing_label` | 함수 | 확인된 구성도 안에서 굵은 장치명과 기능 이름을 별도 표제와 구별한다. | [146-_drawing_label/design.md](146-_drawing_label/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 147 `spec_parser.structure.compose._queue_pairs` | 함수 | 호스트와 컨트롤러 사이 큐 이름과 반환 화살촉의 대응을 확인한다. | [147-_queue_pairs/design.md](147-_queue_pairs/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 148 `spec_parser.structure.compose._thermal_levels` | 함수 | 열 관리 예시에서 세 온도 표기와 대응하는 두 축의 수평선을 확인한다. | [148-_thermal_levels/design.md](148-_thermal_levels/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 149 `spec_parser.structure.compose._example_chart` | 함수 | 큐 대응과 온도 변화의 두 예시 그림에서 도해 전체를 담는 영역을 확인한다. | [149-_example_chart/design.md](149-_example_chart/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 150 `spec_parser.structure.compose._telemetry_ranges` | 함수 | 텔레메트리 예시에서 데이터 영역과 블록 번호 및 주석의 범위를 대조한다. | [150-_telemetry_ranges/design.md](150-_telemetry_ranges/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 151 `spec_parser.structure.compose._telemetry_axis` | 함수 | 텔레메트리 그림의 머리 칸 위쪽 경계와 블록 방향 화살표를 확인한다. | [151-_telemetry_axis/design.md](151-_telemetry_axis/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 152 `spec_parser.structure.compose._telemetry_area` | 함수 | 테두리에 포함된 텔레메트리 표제를 분리하고 주석을 포함한 그림을 확인한다. | [152-_telemetry_area/design.md](152-_telemetry_area/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 153 `spec_parser.structure.compose._telemetry_rows` | 함수 | 블록 번호와 영역 표기, 주석의 글자 순서와 열·행 위치를 확인한다. | [153-_telemetry_rows/design.md](153-_telemetry_rows/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 154 `spec_parser.structure.compose._paragraph_pair` | 함수 | 쪽 경계 두 문단의 행 배치와 서체를 대조하고 비교용 문자열을 만든다. | [154-_paragraph_pair/design.md](154-_paragraph_pair/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 155 `spec_parser.structure.compose._split_reference` | 함수 | 두 쪽에서 나뉜 괄호 속 절 참조가 고유한 본문 제목을 가리키는지 확인한다. | [155-_split_reference/design.md](155-_split_reference/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 156 `spec_parser.structure.compose._listed_figure` | 함수 | 완결된 목록의 네임스페이스 이름과 바로 다음 쪽에 예고된 그림을 대조한다. | [156-_listed_figure/design.md](156-_listed_figure/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 157 `spec_parser.structure.compose._layer_axis` | 함수 | 계층을 나누는 눈금 다섯 개와 그 사이 양방향 화살표의 획을 대조한다. | [157-_layer_axis/design.md](157-_layer_axis/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 158 `spec_parser.structure.compose._layer_text` | 함수 | 양방향 화살표마다 두 줄인 층 이름과 전송 경로 세 열의 실제 위치를 대조한다. | [158-_layer_text/design.md](158-_layer_text/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 159 `spec_parser.structure.compose._layer_area` | 함수 | 오른쪽에 별도로 떨어진 계층 화살표와 글자를 본체에 포함한다. | [159-_layer_area/design.md](159-_layer_area/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 160 `spec_parser.structure.compose._port_frame` | 함수 | 겹친 두 사각형의 네 면을 확인하고 그 안의 첫 포트 화살촉 높이를 찾는다. | [160-_port_frame/design.md](160-_port_frame/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 161 `spec_parser.structure.compose._framed_ports` | 함수 | 겹친 외곽선 안에 포트와 범례가 있는 도메인 및 네임스페이스 그림을 확인한다. | [161-_framed_ports/design.md](161-_framed_ports/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 162 `spec_parser.structure.compose._message_grid` | 함수 | PCIe 요청 표에서 32비트의 필드 두 행과 이어지는 전체 폭 다섯 행을 확인한다. | [162-_message_grid/design.md](162-_message_grid/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 163 `spec_parser.structure.compose._message_frame` | 함수 | 판독된 요청 표의 위쪽 비트 눈금과 오른쪽 바이트 표기를 포함한 바깥 범위를 구한다. | [163-_message_frame/design.md](163-_message_frame/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 164 `spec_parser.structure.compose._queue_tips` | 함수 | 큐 이름과 컨트롤러 사이의 화살촉 위치를 구한다. | [164-_queue_tips/design.md](164-_queue_tips/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 165 `spec_parser.structure.compose._shared_queues` | 함수 | 제출 큐 셋과 완료 큐 하나를 공유하는 구성의 위치와 방향을 확인한다. | [165-_shared_queues/design.md](165-_shared_queues/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 166 `spec_parser.structure.compose._reclaim_names` | 함수 | 논리 배치도의 원문에서 그룹·단위·핸들 이름과 말줄임표의 범위를 구한다. | [166-_reclaim_names/design.md](166-_reclaim_names/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 167 `spec_parser.structure.compose._reclaim_grid` | 함수 | 그룹 이름과 생략 위치를 기준으로 단위 열을 구분한다. | [167-_reclaim_grid/design.md](167-_reclaim_grid/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 168 `spec_parser.structure.compose._reclaim_links` | 함수 | 세 핸들에서 네 그룹으로 향하는 열두 연결선과 화살촉을 확인한다. | [168-_reclaim_links/design.md](168-_reclaim_links/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 169 `spec_parser.structure.compose._placement_diagram` | 함수 | 단위 위치와 핸들의 연결선을 대조해 데이터 배치도 전체 범위를 정한다. | [169-_placement_diagram/design.md](169-_placement_diagram/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 170 `spec_parser.structure.compose._inline_literal` | 함수 | 본문 중간의 고정폭 이름에 바로 붙은 기호와 구두점이 포함된 열거값, 두 묶음의 16진수를 구분한다. | [170-_inline_literal/design.md](170-_inline_literal/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 171 `spec_parser.structure.compose._enum_spaces` | 함수 | 고정폭 열거값과 접속사, 문장 끝에 붙은 실제 구분 공백의 ID를 모은다. | [171-_enum_spaces/design.md](171-_enum_spaces/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 172 `spec_parser.structure.compose._fixed_notation` | 함수 | 본문 안의 별표로 끝나는 명칭, 논릿값 지정 및 별도 고정폭 마침표를 구분한다. | [172-_fixed_notation/design.md](172-_fixed_notation/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 173 `spec_parser.structure.compose._isolated_space_row` | 함수 | 고정폭 공백만 다른 줄로 판독된 일반 본문 행을 확인한다. | [173-_isolated_space_row/design.md](173-_isolated_space_row/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 174 `spec_parser.structure.compose._numbered_anchor` | 함수 | 같은 기준선에서 큰 여백을 사이에 두고 분리된 절 번호와 제목을 한 원문 근거로 묶는다. | [174-_numbered_anchor/design.md](174-_numbered_anchor/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 175 `spec_parser.structure.compose._tiled_figure` | 함수 | 공통 캡션과 본문 참조 아래 나란히 맞닿은 두 이미지가 한 그림을 이루는 범위를 구한다. | [175-_tiled_figure/design.md](175-_tiled_figure/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 176 `spec_parser.structure.compose._contents_bookmark` | 함수 | 행 끝 쪽 번호가 있는 목차 북마크와 실제 본문 장 제목을 가리키는 북마크 한 쌍을 구별한다. | [176-_contents_bookmark/design.md](176-_contents_bookmark/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 177 `spec_parser.structure.compose._qualified_name` | 함수 | 일반 본문에서 마침표나 빗금으로 연결된 고정폭 이름과 논릿값의 문맥을 확인한다. | [177-_qualified_name/design.md](177-_qualified_name/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 178 `spec_parser.structure.compose._hex_notation` | 함수 | 일반 문장에서 밑줄로 이은 4자리씩의 16진수 또는 증가하는 바이트 범위가 하나의 값인지 확인한다. | [178-_hex_notation/design.md](178-_hex_notation/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 179 `spec_parser.structure.compose._word_spacing` | 함수 | 고정폭 이름 옆의 공백 한 칸이 반복되는 일반 단어 간격을 따르는지 확인한다. | [179-_word_spacing/design.md](179-_word_spacing/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 180 `spec_parser.structure.compose._byte_expression` | 함수 | 본문에 있는 따옴표 속 수치·바이트 집합·UID 지정 구간의 전체 표기와 원문 글꼴을 확인한다. | [180-_byte_expression/design.md](180-_byte_expression/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 181 `spec_parser.structure.compose._linked_names` | 함수 | 일반 부호 사이의 고정폭 이름, 별표 또는 소유격이 붙은 이름을 주변 본문에서 구별한다. | [181-_linked_names/design.md](181-_linked_names/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 182 `spec_parser.structure.compose._numbered_indent` | 함수 | 고정폭 이름이 있는 문장에서 숫자 순번 뒤의 실제 내어쓰기 간격을 확인한다. | [182-_numbered_indent/design.md](182-_numbered_indent/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 183 `spec_parser.structure.compose._emphasized_input` | 함수 | 본문과 고정폭 식별자가 섞인 행에서 매개변수나 입력 이름 하나의 굵은 서식을 확인한다. | [183-_emphasized_input/design.md](183-_emphasized_input/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 184 `spec_parser.structure.compose._repeated_headers` | 함수 | 쪽을 넘는 표에서 세로 병합 칸이 끝나는 경계까지 두 머리글을 대조해 제거할 반복 행 수를 구한다. | [184-_repeated_headers/design.md](184-_repeated_headers/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 185 `spec_parser.structure.compose._image_family` | 함수 | 절 번호 위치의 이미지와 제목 첫 글자가 다른 두 쪽 이상에서 같은 서식으로 정렬되는지 확인한다. | [185-_image_family/design.md](185-_image_family/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 186 `spec_parser.structure.compose._heading_images` | 함수 | 유일한 북마크와 확정된 절 경로, 여러 쪽의 반복된 위치로 절 번호 이미지를 구별한다. | [186-_heading_images/design.md](186-_heading_images/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 187 `spec_parser.structure.compose._monospace_frame` | 함수 | Menlo와 DejaVu의 높은 코드 배경을 글자 폭·실제 여백 및 네 변과 대조한다. | [187-_monospace_frame/design.md](187-_monospace_frame/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 188 `spec_parser.structure.compose._monospace_cells` | 함수 | 코드 배경 때문에 가려진 격자에서 원문과 맞지 않는 칸이나 빈자리를 먼저 확인한다. | [188-_monospace_cells/design.md](188-_monospace_cells/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 189 `spec_parser.structure.compose._code_boxes` | 함수 | 한 행이나 여러 셀에 인쇄된 코드 배경을 원래 모서리와 변에서 대조한다. | [189-_code_boxes/design.md](189-_code_boxes/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 190 `spec_parser.structure.compose._code_role` | 함수 | 고정폭 이름이 들어간 그림·표 제목, 참조문 및 목록의 도입구를 구분한다. | [190-_code_role/design.md](190-_code_role/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 191 `spec_parser.structure.compose._code_row` | 함수 | 여백 번호와 코드 배경이 확인된 한 줄의 표제나 소개 문장을 조합한다. | [191-_code_row/design.md](191-_code_row/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 192 `spec_parser.structure.compose._stacked_boxes` | 함수 | 여러 줄에 놓인 고정폭 코드 배경과 중첩 표 후보를 대조한다. | [192-_stacked_boxes/design.md](192-_stacked_boxes/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 193 `spec_parser.structure.compose._code_bridge` | 함수 | 설명 행에 이어서 나온 코드 두 개와 연결 표현을 세 칸짜리 표와 구별한다. | [193-_code_bridge/design.md](193-_code_bridge/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |
| 194 `spec_parser.structure.compose._transcript_items` | 함수 | 인증 목록의 첫 항목과 도입구가 같은 쪽 또는 바로 뒤쪽에서 이어지는지 대조한다. | [194-_transcript_items/design.md](194-_transcript_items/design.md) | [../../../../../../src/spec_parser/structure/compose.py](../../../../../../src/spec_parser/structure/compose.py) |

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| `spec_parser.types.DocumentSpec`: [../../01-types/14-documentspec/design.md](../../01-types/14-documentspec/design.md) | 호출자가 선언한 규격 정보 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| [../../01-types/02-box/design.md](../../01-types/02-box/design.md) | 격자 칸과 선의 좌표 | 계약·선언 | 구현 착수 전 |
| [../../01-types/05-char/design.md](../../01-types/05-char/design.md) | 원문 문자 중심·방향 | 계약·선언 | 구현 착수 전 |
| [../../01-types/06-edge/design.md](../../01-types/06-edge/design.md) | 수평·수직선과 분할선 | 계약·선언 | 구현 착수 전 |
| `spec_parser.types.ScopePolicy`: [../../01-types/15-scopepolicy/design.md](../../01-types/15-scopepolicy/design.md) | 규격 파싱 범위 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.Fragment`: [../../01-types/16-fragment/design.md](../../01-types/16-fragment/design.md) | 출력과 연결하는 원문 조각 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.Element`: [../../01-types/25-element/design.md](../../01-types/25-element/design.md) | 파싱한 문단·그림·표 등 요소 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.PageData`: [../../01-types/26-pagedata/design.md](../../01-types/26-pagedata/design.md) | 구조화한 페이지 근거 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.DocumentData`: [../../01-types/27-documentdata/design.md](../../01-types/27-documentdata/design.md) | 원문 대응을 가진 파싱 문서 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.HeadingHint`: [../../01-types/09-headinghint/design.md](../../01-types/09-headinghint/design.md) | 북마크의 번호·문구와 대상 쪽 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.Hint`: [../../01-types/28-hint/design.md](../../01-types/28-hint/design.md) | 배치 분석의 제목 단서 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.ImageBox`: [../../01-types/07-imagebox/design.md](../../01-types/07-imagebox/design.md) | 원문 이미지의 ID와 영역 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.Line`: [../../01-types/29-line/design.md](../../01-types/29-line/design.md) | 배치 분석의 줄 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| [../../01-types/04-issue/design.md](../../01-types/04-issue/design.md) | 원문·배치 단계의 지적과 구조 판독 근거 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../01-types/30-layoutpage/design.md](../../01-types/30-layoutpage/design.md) | 쪽별 줄·선·이미지·제외 영역 | 계약 확정·선언 준비 | 구현 착수 전 |
| `spec_parser.types.Layout`: [../../01-types/31-layout/design.md](../../01-types/31-layout/design.md) | 구조 구성에 전달하는 배치 자료 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `StructureError`: [../../01-types/51-structureerror/design.md](../../01-types/51-structureerror/design.md) | code·details로 전달하는 StructureError 예외 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.structure.layout.layout_source`: [../01-layout/01-layout_source/design.md](../01-layout/01-layout_source/design.md) | 원문 문자에서 줄·캡션 후보·제외 근거·제목 단서를 구성한다. | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.structure.layout.layout_source`: [../01-layout/01-layout_source/design.md](../01-layout/01-layout_source/design.md) | 실제 호출의 반환·오류·외부 변화 대조 | 해당 대상 구현 완료·검증 통과 | 실제 대상을 연결한 검증 전 |
| `spec_parser.types.RegionRequest`: [../../01-types/12-regionrequest/design.md](../../01-types/12-regionrequest/design.md) | 영역 PDF·PNG 생성 요청 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `types.py`: [../../01-types/design.md](../../01-types/design.md) | 공통 자료형·예외 선언 및 직렬화 계산 계약 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.Section`: [../../01-types/24-section/design.md](../../01-types/24-section/design.md) | 문서 섹션과 전체 경로 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.TextContent`: [../../01-types/19-textcontent/design.md](../../01-types/19-textcontent/design.md) | 출력 텍스트 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.FigureContent`: [../../01-types/20-figurecontent/design.md](../../01-types/20-figurecontent/design.md) | 그림의 원본 영역 자료 참조 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.TableContent`: [../../01-types/22-tablecontent/design.md](../../01-types/22-tablecontent/design.md) | 표의 의미 구조 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.Cell`: [../../01-types/21-cell/design.md](../../01-types/21-cell/design.md) | 병합·중첩을 표현하는 표 셀 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.TextMap`: [../../01-types/18-textmap/design.md](../../01-types/18-textmap/design.md) | 출력 문자와 원문의 대응 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| [../../01-types/57-textrun/design.md](../../01-types/57-textrun/design.md) | 줄을 연결한 본문·원문 조각·출력 매핑 | 계약 확정·선언 준비 | 구현 착수 전 |
| `spec_parser.types.Excluded`: [../../01-types/17-excluded/design.md](../../01-types/17-excluded/design.md) | 본문 제외의 원문 근거 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.Merge`: [../../01-types/23-merge/design.md](../../01-types/23-merge/design.md) | 페이지·사람 병합의 계보 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |

구현 착수를 위해 사용 대상 전체의 구현 완료를 기다리지 않는다. 계약·선언으로 독립 구현하고 실제 연결 검증 시 필요한 구현만 준비한다. 문서 번호는 착수·호출 순서가 아니다.

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../01-types/56-parsingrules/design.md](../../01-types/56-parsingrules/design.md) | 판독 설정 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../05-text/design.md](../05-text/design.md) | 방향별 공통 텍스트 처리 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../07-grid/design.md](../07-grid/design.md) | 표 칸의 원문 테두리 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../08-headings/design.md](../08-headings/design.md) | 절 번호와 이미지 위치 | 계약 확정·선언 준비 | 구현 착수 전 |

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| FILE-01 공개·소유 | 파일 선언과 하위 설계 | 직접 선언은 직속 하위 한 곳에 대응 | AST 선언·경로·문서 목록을 대조한다. |
| FILE-02 import·부작용 | 새 프로세스에서 import | 선언 준비; PDF·결과 저장·외부 API 호출 0회 | 자원 접근 관찰과 실제 소스 import 그래프 검사 |
| FILE-03 완료 조건 | 직속 하위 결과와 파일 연결 | 모든 하위와 파일 자체 구성·연결 검증 충족 | 실적은 설계서 밖에서 확인하며 하위 내부 검증을 중복 작성하지 않는다. |
