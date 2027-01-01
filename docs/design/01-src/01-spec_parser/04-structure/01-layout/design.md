# layout.py 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 소스 파일
- 이름: `layout.py`
- 구현 위치: [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py)
- 역할: layout 소스의 선언·import·파일 상태
- 모듈: `spec_parser.structure.layout`.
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
| `layout_source` | 원문 문자에서 줄·캡션 후보·제외 근거·제목 단서를 구성한다. | [01-layout_source/design.md](01-layout_source/design.md) | 직접 정의 |

layout_source는 SourceDocument·DocumentSpec·ParsingRules를 받아 Layout을 반환한다. 설정은 파서가 제공하고 방향별 줄 생성과 문장 안 식별자의 이웃 확인은 text.build_lines와 text.inline_neighbors를 사용한다. 같은 인쇄 기준선의 전체 공백 폭은 text.has_wide_space로 검사한다.

## import·참조

| 가져오는 대상 | 원본·경로 | 가져오는 조건·시점 | 용도 |
| --- | --- | --- | --- |
| re; math; statistics; unicodedata | Python 표준 라이브러리 | 항상·실행용 | 문자·좌표·정규화 계산 |
| datetime.date | Python 표준 라이브러리 | 항상·실행용 | SIIS 꼬리말의 실제 발행일 확인 |
| json; hashlib; dataclasses.asdict, replace | Python 표준 라이브러리 | C·H 계산 또는 불변 값 구성에 사용하는 실행용 선언 | 해당 함수의 정규 JSON·해시·새 값 구성 |
| Box, Char, DocumentSpec, Edge, Excluded, Fragment, HeadingHint, Hint, ImageBox, Issue, Layout, LayoutPage, Line, Page, ParsingRules, SourceDocument, StructureError, TableCandidate | `spec_parser.types`: [../../01-types/design.md](../../01-types/design.md) | 항상·실행용 | 계약·선언 또는 실제 하위 호출 |

표의 프로젝트 선언은 원본 모듈에서 같은 이름으로 가져온다. 별칭·TYPE_CHECKING 전용·함수 내부 지연 import로 순환을 숨기지 않는다. 타입 표기는 `from __future__ import annotations`로 지연 평가하되 의존 검사에는 포함한다.

| 가져오는 대상 | 원본·경로 | 가져오는 조건·시점 | 용도 |
| --- | --- | --- | --- |
| ParsingRules | [../../01-types/design.md](../../01-types/design.md) | 항상·실행용 | 규격별 설정 입력 |
| build_lines, has_wide_space, inline_neighbors | [../05-text/design.md](../05-text/design.md) | 항상·실행용 | 방향별 줄, 연속 공백 폭과 식별자의 이웃 판독 |
| cell_frame | [../07-grid/design.md](../07-grid/design.md) | 항상·실행용 | `from spec_parser.structure.grid import cell_frame`으로 격자 칸에 대응하는 원문 선을 확인한다. |
| number_image | [../08-headings/design.md](../08-headings/design.md) | 항상·실행용 | `from spec_parser.structure.headings import number_image`로 제목 바로 앞의 이미지 위치를 대조한다. |

## 하위 설계

| 번호·이름 | 종류 | 담당 범위 | 설계서 | 구현 위치 |
| --- | --- | --- | --- | --- |
| 01 `spec_parser.structure.layout.layout_source` | 함수 | 원문 문자에서 줄·캡션 후보·제외 근거·제목 단서를 구성한다. | [01-layout_source/design.md](01-layout_source/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 02 `spec_parser.structure.layout._embedded_title` | 함수 | 번호 없는 제목 후보가 표 셀이나 문장 안에 놓였는지 판정한다. | [02-_embedded_title/design.md](02-_embedded_title/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 03 `spec_parser.structure.layout._shifted_margins` | 함수 | 앞부분에서 함께 이동한 머리말과 꼬리말을 확인한다. | [03-_shifted_margins/design.md](03-_shifted_margins/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 04 `spec_parser.structure.layout._margin_chain` | 함수 | 여러 쪽에 걸친 두 확정 구간 사이의 여백 번호를 대조한다. | [04-_margin_chain/design.md](04-_margin_chain/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 05 `spec_parser.structure.layout._margin_font` | 함수 | 여백 숫자의 서체를 비교하고 부분 글꼴 이름을 대조한다. | [05-_margin_font/design.md](05-_margin_font/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 06 `spec_parser.structure.layout._article_clause` | 함수 | 크기만으로 제목처럼 보이는 영문 요청자·응답자 문장과 용어 정의를 식별한다. | [06-_article_clause/design.md](06-_article_clause/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 07 `spec_parser.structure.layout._inset_number` | 함수 | 목록과 함께 들여쓴 세 자리 숫자의 본문 위치를 대조한다. | [07-_inset_number/design.md](07-_inset_number/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 08 `spec_parser.structure.layout._inset_columns` | 함수 | 표식이 붙은 줄과 단독 숫자 줄이 함께 반복되는 열을 확인한다. | [08-_inset_columns/design.md](08-_inset_columns/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 09 `spec_parser.structure.layout._margin_tail` | 함수 | 마지막 쪽에서 제목과 첫 문단에 대응하는 두 숫자를 확인한다. | [09-_margin_tail/design.md](09-_margin_tail/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 10 `spec_parser.structure.layout._series_digits` | 함수 | 여백 숫자 세 글자가 같은 크기와 글꼴로 나란히 찍혔는지 확인한다. | [10-_series_digits/design.md](10-_series_digits/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 11 `spec_parser.structure.layout._margin_series` | 함수 | 문서 전반의 반복 번호에서 확정한 구간 사이의 누락을 찾는다. | [11-_margin_series/design.md](11-_margin_series/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 12 `spec_parser.structure.layout._number_barrier` | 함수 | 번호와 본문 사이의 수직선에서 코드 배경의 변을 구별한다. | [12-_number_barrier/design.md](12-_number_barrier/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 13 `spec_parser.structure.layout._axis_ticks` | 함수 | 도해의 연속한 두 눈금과 양쪽 윗변·모서리·세로선을 함께 확인한다. | [13-_axis_ticks/design.md](13-_axis_ticks/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 14 `spec_parser.structure.layout._boxed_indices` | 함수 | 같은 기호와 연속한 아래첨자가 각각 별도 상자 안에 있는지 확인한다. | [14-_boxed_indices/design.md](14-_boxed_indices/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 15 `spec_parser.structure.layout._prose_gaps` | 함수 | 본문 한 행에서 문자 간격과 양쪽 맞춤 공백을 확인한다. | [15-_prose_gaps/design.md](15-_prose_gaps/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 16 `spec_parser.structure.layout._prose_row` | 함수 | 인쇄 기준선과 연속한 원문 번호로 본문 한 행의 문자를 구한다. | [16-_prose_row/design.md](16-_prose_row/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 17 `spec_parser.structure.layout._prose_title` | 함수 | 한 행이나 두 행의 본문에서 제목과 같은 이름의 문맥을 대조한다. | [17-_prose_title/design.md](17-_prose_title/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 18 `spec_parser.structure.layout._title_wrap` | 함수 | 앞 행이 오른쪽 여백까지 차고 다음 행이 같은 왼쪽 여백에서 이어지는지 확인한다. | [18-_title_wrap/design.md](18-_title_wrap/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 19 `spec_parser.structure.layout._wrapped_title` | 함수 | 행 끝과 다음 행 처음에 걸친 본문에서 제목과 같은 식별자를 구분한다. | [19-_wrapped_title/design.md](19-_wrapped_title/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 20 `spec_parser.structure.layout._padded_cell_name` | 함수 | 셀 이름 뒤의 공백만 같은 행 오른쪽 빈칸에 놓였는지 확인한다. | [20-_padded_cell_name/design.md](20-_padded_cell_name/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 21 `spec_parser.structure.layout._repeated_space` | 함수 | 한 행에서 같은 일반 글꼴의 어절 간격이 세 곳 이상 반복되는지 찾는다. | [21-_repeated_space/design.md](21-_repeated_space/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 22 `spec_parser.structure.layout._spaced_name` | 함수 | 구분 공백까지 고정폭으로 인쇄된 식별자의 양쪽 문장을 대조한다. | [22-_spaced_name/design.md](22-_spaced_name/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 23 `spec_parser.structure.layout._numbered_titles` | 함수 | 같은 제목의 각 북마크에 고유한 인쇄 번호가 있고 나머지 줄은 공유하는 이름인지 확인한다. | [23-_numbered_titles/design.md](23-_numbered_titles/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 24 `spec_parser.structure.layout._neighbor_text` | 함수 | 후보 행과 원문 번호가 이어지는 앞뒤 행을 찾는다. | [24-_neighbor_text/design.md](24-_neighbor_text/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 25 `spec_parser.structure.layout._prose_subject` | 함수 | 고정폭 이름으로 새 문단을 시작한 뒤 한 행 안에서 문장이 끝나는지 확인한다. | [25-_prose_subject/design.md](25-_prose_subject/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 26 `spec_parser.structure.layout._prose_symbol` | 함수 | 고정폭 이름에 바로 붙은 쉼표·마침표·논릿값 대입·정수 덧셈이 문장 안에 있는지 확인한다. | [26-_prose_symbol/design.md](26-_prose_symbol/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 27 `spec_parser.structure.layout._prose_list` | 함수 | 연속한 두 행의 괄호 목록에서 첫 이름과 마지막 이름을 구분한다. | [27-_prose_list/design.md](27-_prose_list/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 28 `spec_parser.structure.layout._name_slot` | 함수 | 문자 중심 위치에서 이웃 행·열로 검증할 수 있는 누락 칸의 격자 좌표를 찾는다. | [28-_name_slot/design.md](28-_name_slot/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 29 `spec_parser.structure.layout._framed_cell_name` | 함수 | 후보 셀이 빠진 표에서 이름 또는 바로 옆의 공백을 네 변과 원문으로 확인한다. | [29-_framed_cell_name/design.md](29-_framed_cell_name/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 30 `spec_parser.structure.layout._plain_number_line` | 함수 | 번호 뒤에 여백이 있고 같은 글꼴의 문장이 아래에서 시작하는 보통체 제목을 찾는다. | [30-_plain_number_line/design.md](30-_plain_number_line/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 31 `spec_parser.structure.layout._plain_title_family` | 함수 | 상위 제목과 같은 깊이의 정렬된 번호 제목 셋 이상을 대조한다. | [31-_plain_title_family/design.md](31-_plain_title_family/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 32 `spec_parser.structure.layout._plain_table_title` | 함수 | 반복된 보통체 번호 제목과 그 위의 표에만 놓인 이름을 구별한다. | [32-_plain_table_title/design.md](32-_plain_table_title/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 33 `spec_parser.structure.layout._table_caption_title` | 함수 | 굵은 번호 제목과 동명인 작은 표 제목을 본문의 참조 문장과 바로 아래 격자로 확인한다. | [33-_table_caption_title/design.md](33-_table_caption_title/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 34 `spec_parser.structure.layout._packet_edge` | 함수 | 도해 옆에 두 줄이 놓인 열의 세로 변과 행·칸의 양쪽 가로선을 확인한다. | [34-_packet_edge/design.md](34-_packet_edge/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 35 `spec_parser.structure.layout._packet_title` | 함수 | 패킷 형식 그림의 오른쪽 머리부 표식과 본문에 인쇄된 같은 이름의 절 제목을 구분한다. | [35-_packet_title/design.md](35-_packet_title/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 36 `spec_parser.structure.layout._chapter_boundary` | 함수 | 한 쪽의 동명 하위 절 사이에 놓인 다음 상위 제목을 북마크 순서와 대조한다. | [36-_chapter_boundary/design.md](36-_chapter_boundary/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 37 `spec_parser.structure.layout._twin_titles` | 함수 | 직속 상위 제목을 사이에 둔 같은 이름의 두 하위 절과 각 북마크를 일대일로 대응시킨다. | [37-_twin_titles/design.md](37-_twin_titles/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 38 `spec_parser.structure.layout._image_table_title` | 함수 | 이미지 형태의 절 번호 옆 제목과 표의 첫 행에 반복된 같은 문구를 구분한다. | [38-_image_table_title/design.md](38-_image_table_title/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 39 `spec_parser.structure.layout._contents_rows` | 함수 | 갈라진 목차 줄의 가로 위치를 원문 문자 순서와 대조해 실제 행을 모은다. | [39-_contents_rows/design.md](39-_contents_rows/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 40 `spec_parser.structure.layout._contents_match` | 함수 | 목차 한 행의 문구와 문자 또는 이미지 번호 근거를 대상 쪽의 북마크와 대조한다. | [40-_contents_match/design.md](40-_contents_match/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 41 `spec_parser.structure.layout._mixed_contents` | 함수 | 직전 절 목차에 이어지는 혼합 번호나 부록 목차의 모든 행을 대조한다. | [41-_mixed_contents/design.md](41-_mixed_contents/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 42 `spec_parser.structure.layout._phase_words` | 함수 | 도해 왼쪽 칸 아래에서 줄바꿈한 두 단어가 연속된 원문 표식인지 확인한다. | [42-_phase_words/design.md](42-_phase_words/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 43 `spec_parser.structure.layout._phase_label` | 함수 | 세션 단계 그림 안의 두 줄 표식과 같은 문구의 절 제목을 구분한다. | [43-_phase_label/design.md](43-_phase_label/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 44 `spec_parser.structure.layout._appendix_marker` | 함수 | 같은 번호의 본문 문장과 구별할 수 있도록 부록 A의 실제 큰 글자 제목을 대조한다. | [44-_appendix_marker/design.md](44-_appendix_marker/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 45 `spec_parser.structure.layout._annex_article` | 함수 | 실제 부록 A 앞에 있는 보통체 문장의 관사와 목록 도입을 인쇄 제목에서 구별한다. | [45-_annex_article/design.md](45-_annex_article/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 46 `spec_parser.structure.layout._split_indices` | 함수 | 두 S 기호의 아래첨자 2와 3이 서로 다른 한 글자 줄로 나뉜 경우 원문 순서를 대조한다. | [46-_split_indices/design.md](46-_split_indices/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 47 `spec_parser.structure.layout._byte_grid` | 함수 | 바이트마다 머리 칸 하나와 비트 칸 여덟 개에 인쇄된 순서를 확인한다. | [47-_byte_grid/design.md](47-_byte_grid/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 48 `spec_parser.structure.layout._byte_example` | 함수 | Example 아래의 비트 배치 설명이 새 부록 제목으로 읽히는 것을 막는다. | [48-_byte_example/design.md](48-_byte_example/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 49 `spec_parser.structure.layout._byte_reference` | 함수 | 실제 비트 지도 캡션이 별도로 있는 쪽에서 같은 번호로 시작한 참조문을 본문에 둔다. | [49-_byte_reference/design.md](49-_byte_reference/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 50 `spec_parser.structure.layout._caption_sentence` | 함수 | 거듭 인용한 번호 제목과 설명 동사가 한 문장을 이룰 때 본문을 구분한다. | [50-_caption_sentence/design.md](50-_caption_sentence/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 51 `spec_parser.structure.layout._event_list` | 함수 | 동일 들여쓰기의 사건 목록에서 긴 C 항목을 부록 제목과 구별한다. | [51-_event_list/design.md](51-_event_list/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 52 `spec_parser.structure.layout._wrapped_reference` | 함수 | 윗줄에서 시작한 표·그림 참조를 독립된 번호 제목과 구분한다. | [52-_wrapped_reference/design.md](52-_wrapped_reference/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 53 `spec_parser.structure.layout._procedure_mark` | 함수 | 번호와 점 뒤에서 첫 단어가 시작하는 목록 들여쓰기를 대조한다. | [53-_procedure_mark/design.md](53-_procedure_mark/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 54 `spec_parser.structure.layout._procedure_span` | 함수 | 절차 설명과 항목이 원문에서 연속하고 다른 영역과 분리되는지 확인한다. | [54-_procedure_span/design.md](54-_procedure_span/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 55 `spec_parser.structure.layout._procedure_item` | 함수 | 번호를 붙인 절차와 서명 목록의 항목을 절 제목과 구별한다. | [55-_procedure_item/design.md](55-_procedure_item/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 56 `spec_parser.structure.layout._offset_marker` | 함수 | 세 자리 번호의 원문 직전에서 목록 표식의 위치와 글꼴을 확인한다. | [56-_offset_marker/design.md](56-_offset_marker/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 57 `spec_parser.structure.layout._offset_number` | 함수 | 목록의 세 자리 숫자와 본문 서체별 간격을 대조해 추가 여백 번호 후보를 찾는다. | [57-_offset_number/design.md](57-_offset_number/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 58 `spec_parser.structure.layout._offset_frame` | 함수 | 목록의 숫자 뒤에 있는 높은 코드 배경과 별도 구분선을 구별한다. | [58-_offset_frame/design.md](58-_offset_frame/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 59 `spec_parser.structure.layout._contents_image` | 함수 | 절 목차 첫 공백과 제목·작은 이미지의 크기 및 간격으로 번호 이미지 하나와 번호 표기 길이를 확인한다. | [59-_contents_image/design.md](59-_contents_image/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 60 `spec_parser.structure.layout._outer_number` | 함수 | 여백 숫자의 원문 순서·글자 폭과 나란히 인쇄된 두 1의 자간을 확인한다. | [60-_outer_number/design.md](60-_outer_number/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 61 `spec_parser.structure.layout._folio_border` | 함수 | 인쇄 번호보다 위에 놓인 독립 구분선의 네 변과 아래쪽 간격을 대조한다. | [61-_folio_border/design.md](61-_folio_border/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 62 `spec_parser.structure.layout._raised_folios` | 함수 | 일반 꼬리말보다 조금 높은 중앙에서 구분선과 함께 반복되는 인쇄 쪽 번호를 확인한다. | [62-_raised_folios/design.md](62-_raised_folios/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 63 `spec_parser.structure.layout._closing_line` | 함수 | 개정 판본 제목 또는 참고문헌 첫 두 줄과 같은 높이의 여백 번호를 대조한다. | [63-_closing_line/design.md](63-_closing_line/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 64 `spec_parser.structure.layout._closing_numbers` | 함수 | 개정 이력의 세 확정 번호에서 마지막 참고문헌에 이르는 줄 번호의 연속성을 확인한다. | [64-_closing_numbers/design.md](64-_closing_numbers/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 65 `spec_parser.structure.layout._appendix_contents` | 함수 | 앞쪽 목차 맨 끝 두 부록에서 다음 쪽의 독립된 부록 제목 전체가 이어지는지 대조한다. | [65-_appendix_contents/design.md](65-_appendix_contents/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 66 `spec_parser.structure.layout._table_margin` | 함수 | 한 줄 표제에 정렬된 여백 숫자와 그 바로 아래의 표 외곽을 대조한다. | [66-_table_margin/design.md](66-_table_margin/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 67 `spec_parser.structure.layout._sparse_numbers` | 함수 | 긴 표 구간에서 한 쪽에만 있는 표제 옆의 번호를 양쪽 세 번호와 대조한다. | [67-_sparse_numbers/design.md](67-_sparse_numbers/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 68 `spec_parser.structure.layout._table_top` | 함수 | 표제와 표 사이의 간섭을 제외하고 표 윗변의 두 획과 첫 행의 칸을 대조한다. | [68-_table_top/design.md](68-_table_top/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 69 `spec_parser.structure.layout._copyright_folio` | 함수 | 쪽 번호와 저작권이 한 줄로 합쳐진 SIIS·Opal 꼬리말을 이전 두 쪽 원문과 대조한다. | [69-_copyright_folio/design.md](69-_copyright_folio/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 70 `spec_parser.structure.layout._code_columns` | 함수 | SPDM 요청·응답 코드 표의 작은 표제와 네 열의 실제 머리글을 대조한다. | [70-_code_columns/design.md](70-_code_columns/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 71 `spec_parser.structure.layout._wrapped_words` | 함수 | NVMe의 문장이 줄을 넘기며 절처럼 보이는 숫자 양쪽의 문구를 대조한다. | [71-_wrapped_words/design.md](71-_wrapped_words/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 72 `spec_parser.structure.layout._running_type` | 함수 | NVMe 두 줄 본문의 서체와 행간, 원문 문자 번호의 연속성을 대조한다. | [72-_running_type/design.md](72-_running_type/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 73 `spec_parser.structure.layout._number_in_prose` | 함수 | 절 단서로 오인한 NVMe 보통체 줄에서 앞줄과 문구·인쇄가 이어진 숫자를 구분한다. | [73-_number_in_prose/design.md](73-_number_in_prose/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 74 `spec_parser.structure.layout._step_type` | 함수 | 처리 단계 번호의 보통체와 설명의 굵은체, 인접 줄 문자 순서를 확인한다. | [74-_step_type/design.md](74-_step_type/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 75 `spec_parser.structure.layout._step_rows` | 함수 | NVMe 재설정 절차 한 쪽에서 번호 순서와 앞 동작의 끝을 원문으로 확인한다. | [75-_step_rows/design.md](75-_step_rows/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 76 `spec_parser.structure.layout._operation_steps` | 함수 | NVMe Base에서 두 쪽에 걸친 재설정 다섯 단계와 실제 절 제목을 구분한다. | [76-_operation_steps/design.md](76-_operation_steps/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 77 `spec_parser.structure.layout._field_reference` | 함수 | NVMe에서 절 번호에 없는 그림·필드·크기·판본 번호의 앞뒤 문맥을 대조한다. | [77-_field_reference/design.md](77-_field_reference/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 78 `spec_parser.structure.layout._parent_title` | 함수 | 동명 절의 상위 책갈피와 번호가 인쇄되거나 이미지인 제목 줄을 하나씩 대응한다. | [78-_parent_title/design.md](78-_parent_title/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 79 `spec_parser.structure.layout._twin_alignment` | 함수 | 동명 절 두 개와 사이에 놓인 상위 절의 번호 위치가 같은 여백을 따르는지 확인한다. | [79-_twin_alignment/design.md](79-_twin_alignment/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 80 `spec_parser.structure.layout._type_cells` | 함수 | 다음 쪽 첫 표의 원문 머리·자료형·해설을 두 열 네 행의 배치와 대조한다. | [80-_type_cells/design.md](80-_type_cells/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 81 `spec_parser.structure.layout._type_label` | 함수 | 자료형 절 다음 두 줄의 표 참조와 여백 번호로 쪽 끝의 동명 표제를 확인한다. | [81-_type_label/design.md](81-_type_label/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 82 `spec_parser.structure.layout._cited_label` | 함수 | 다른 위치의 같은 번호 제목을 그대로 인용한 SPDM 설명문을 확인한다. | [82-_cited_label/design.md](82-_cited_label/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 83 `spec_parser.structure.layout._condition_rows` | 함수 | 쪽 아래와 다음 쪽 위의 본문에서 조건 목록의 들여쓰기와 줄 간격, 원문 연속성을 대조한다. | [83-_condition_rows/design.md](83-_condition_rows/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 84 `spec_parser.structure.layout._event_conditions` | 함수 | NVMe Base의 장치 설정 변경 조건 두 개와 하위 항목을 실제 절 번호와 구분한다. | [84-_event_conditions/design.md](84-_event_conditions/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 85 `spec_parser.structure.layout._condition_boundary` | 함수 | 번호 제목과 다음 문단까지의 두 경계가 원본 문자 및 영역과 일치하는지 확인한다. | [85-_condition_boundary/design.md](85-_condition_boundary/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |
| 86 `spec_parser.structure.layout._fused_header` | 함수 | 1.0a의 2.1.3 번호 그림과 그림 3의 동명 머리칸이 있는 인쇄 구간을 대조한다. | [86-_fused_header/design.md](86-_fused_header/design.md) | [../../../../../../src/spec_parser/structure/layout.py](../../../../../../src/spec_parser/structure/layout.py) |

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| `spec_parser.types.Char`: [../../01-types/05-char/design.md](../../01-types/05-char/design.md) | PDF에서 직접 추출한 문자 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.SourceDocument`: [../../01-types/11-sourcedocument/design.md](../../01-types/11-sourcedocument/design.md) | PDF 한 개의 닫힌 값 결과 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.DocumentSpec`: [../../01-types/14-documentspec/design.md](../../01-types/14-documentspec/design.md) | 호출자가 선언한 규격 정보 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.Hint`: [../../01-types/28-hint/design.md](../../01-types/28-hint/design.md) | 배치 분석의 제목 단서 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.Line`: [../../01-types/29-line/design.md](../../01-types/29-line/design.md) | 배치 분석의 줄 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.Layout`: [../../01-types/31-layout/design.md](../../01-types/31-layout/design.md) | 구조 구성에 전달하는 배치 자료 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `StructureError`: [../../01-types/51-structureerror/design.md](../../01-types/51-structureerror/design.md) | code·details로 전달하는 StructureError 예외 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.Box`: [../../01-types/02-box/design.md](../../01-types/02-box/design.md) | 가시 페이지 위치의 네 좌표 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `types.py`: [../../01-types/design.md](../../01-types/design.md) | 공통 자료형·예외 선언 및 직렬화 계산 계약 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.LayoutPage`: [../../01-types/30-layoutpage/design.md](../../01-types/30-layoutpage/design.md) | 한 페이지의 배치 분석 결과 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.Excluded`: [../../01-types/17-excluded/design.md](../../01-types/17-excluded/design.md) | 본문 제외의 원문 근거 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.Fragment`: [../../01-types/16-fragment/design.md](../../01-types/16-fragment/design.md) | 출력과 연결하는 원문 조각 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.TextMap`: [../../01-types/18-textmap/design.md](../../01-types/18-textmap/design.md) | 출력 문자와 원문의 대응 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |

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
