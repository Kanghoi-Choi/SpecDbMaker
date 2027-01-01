# nvm_figures.py 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 소스 파일
- 이름: `nvm_figures.py` (`spec_parser.structure.nvm_figures`)
- 구현 위치: [../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../src/spec_parser/structure/nvm_figures.py)
- 역할: NVM 명령 집합의 도해에 속하는 인쇄 범위를 판별한다.
- 직접 구현하는 범위: 표준 라이브러리와 원문 자료형 import 및 판독 함수 선언
- 하위가 담당하는 범위: 원문 위치와 글자의 연결, 쓰기 구간, 이름공간과 논리 블록 확대도 및 범례, 보호 정보 형식의 축과 경계, 검사 및 매개변수 표의 제목 배경, 태그 분리 그림의 명칭과 경계, 격자 또는 기울어진 선으로 인쇄된 버퍼 도해의 겹친 글자와 화살표, 복사 도해의 범위명과 아래 설명, 복사 보호 예시의 처리 방식별 영역과 직전 목록 경계 대조

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경과 가시 쪽의 포인트 좌표계를 적용한다.

## 참조 계약

- [../../01-types/design.md](../../01-types/design.md)의 원문 조각·위치·문자·줄·그림 선과 쪽 배치, 조립된 문단·목록·그림를 사용한다.

## 사용 조건과 보장

- 사용 전 조건: 해당 문서의 배치와 원래 그림 후보를 읽을 수 있어야 한다.
- 정상 완료 시 보장: 원문 좌표로 그림 외곽을 구하는 함수를 제공한다.
- 실패 시 보장: import 실패를 호출자에게 알린다. 입력 자료를 변경하지 않는다.
- 호출자는 규격 종류·대상 절과 이웃 후보를 점검하고 원래 근거 및 종류 확인을 보존한다.

## 공개 인터페이스

| 공개 이름 | 종류·역할 | 정의 위치·계약 | 공개 방식 |
| --- | --- | --- | --- |
| `atomic_region` | 쓰기 원자성 예시 도해의 범위를 구하는 함수 | [05-atomic_region/design.md](05-atomic_region/design.md) | 직접 정의하고 패키지에서 재공개하지 않는다. |
| `namespace_region` | 이름공간 정렬 설정의 범례와 본체 범위를 확인하는 함수 | [13-namespace_region/design.md](13-namespace_region/design.md) | 직접 정의하고 패키지에서 재공개하지 않는다. |
| `guard_region` | 보호 정보 그림의 원문 선과 안팎의 글자를 포함한 범위를 확인하는 함수 | [21-guard_region/design.md](21-guard_region/design.md) | 직접 정의하고 패키지에서 재공개하지 않는다. |
| `case_title_frame` | 검사·매개변수·상태 참조 표의 두 겹 제목 배경을 대조하는 함수 | [22-case_title_frame/design.md](22-case_title_frame/design.md) | 직접 정의하고 패키지에서 재공개하지 않는다. |
| `tag_region` | 태그 분리 그림과 바깥 명칭을 포함한 영역을 구하는 함수 | [27-tag_region/design.md](27-tag_region/design.md) | 직접 정의하고 패키지에서 재공개하지 않는다. |
| `metadata_region` | 메타데이터 버퍼의 격자·호스트·화살표와 외곽을 확인하는 함수 | [35-metadata_region/design.md](35-metadata_region/design.md) | 직접 정의하고 패키지에서 재공개하지 않는다. |
| `copy_region` | 복사 도해의 위와 아래 상자·화살표·범위명·내부 표지와 설명을 대조하는 함수 | [42-copy_region/design.md](42-copy_region/design.md) | 직접 정의하고 패키지에서 재공개하지 않는다. |
| `vector_buffer_region` | 미세하게 기울어진 메타데이터 도해의 각 칸과 호스트 및 표제를 대조하는 함수 | [48-vector_buffer_region/design.md](48-vector_buffer_region/design.md) | 직접 정의하고 패키지에서 재공개하지 않는다. |
| `format_region` | 형식 목록의 본체, 양쪽 괄호와 설명이 차지하는 전체 영역을 대조하는 함수 | [67-format_region/design.md](67-format_region/design.md) | 직접 정의하고 패키지에서 재공개하지 않는다. |
| `rate_region` | 포트·속도 제한 예제의 선과 실제 내부 설명의 위치를 확인하는 함수 | [70-rate_region/design.md](70-rate_region/design.md) | 직접 정의하고 패키지에서 재공개하지 않는다. |
| `copy_pi_pair` | 복사 보호 인쇄 그림 두 개의 전체 범위를 확인하는 함수 | [53-copy_pi_pair/design.md](53-copy_pi_pair/design.md) | 직접 정의하고 패키지에서 재공개하지 않는다. |
| `copy_pi_end` | 복사 쓰기 항목의 끝과 바로 다음 쪽의 보호 그림을 구별하는 함수 | [54-copy_pi_end/design.md](54-copy_pi_end/design.md) | 직접 정의하고 패키지에서 재공개하지 않는다. |

## import·참조

| 가져오는 대상 | 원본·경로 | 가져오는 조건·시점 | 용도 |
| --- | --- | --- | --- |
| annotations | Python 표준 `__future__` | 항상·컴파일 시 | 타입 표기 평가 연기 |
| hashlib | Python 표준 `hashlib` | 항상·실행용 | 그림의 선·글자 및 앞쪽 도입·목록과 다음 첫 표제의 인쇄 지문 대조 |
| re | Python 표준 `re` | 항상·실행용 | 표제와 원문 문자 번호 확인 |
| Counter | Python 표준 `collections` | 항상·실행용 | 원문 선분과 인쇄 사각형의 중복 횟수 확인 |
| Box, Char, Edge, Element, Fragment, ImageBox, LayoutPage, Line, TableCandidate, TextContent, TextMap | [../../01-types/design.md](../../01-types/design.md) | 항상·실행용 | 범위·선·줄·문단·목록·그림과 원문 조각의 대응 |

`from __future__ import annotations`, `import hashlib`, `import re`, `from collections import Counter`, `from spec_parser.types import Box, Char, Edge, Element, Fragment, ImageBox, LayoutPage, Line, TableCandidate, TextContent, TextMap` 순서로 가져온다.

## 초기화·진입점

모듈 함수만 정의한다. 단독 실행 시 별도 처리가 없고 반복 import에는 Python의 모듈 캐시를 사용한다.

## 하위 설계

| 번호·이름 | 종류 | 담당 범위 | 설계서 | 구현 위치 |
| --- | --- | --- | --- | --- |
| 01 `spec_parser.structure.nvm_figures._printed_block` | 함수 | 그림의 인쇄 묶음에서 각 줄과 원래 문자의 대응, 쪽과 연속된 번호를 대조한다. | [01-_printed_block/design.md](01-_printed_block/design.md) | [../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../src/spec_parser/structure/nvm_figures.py) |
| 02 `spec_parser.structure.nvm_figures._atomic_brace` | 함수 | 쓰기 범위와 원자성 경계를 잇는 여섯 획의 위 또는 아래 괄호를 확인한다. | [02-_atomic_brace/design.md](02-_atomic_brace/design.md) | [../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../src/spec_parser/structure/nvm_figures.py) |
| 03 `spec_parser.structure.nvm_figures._atomic_bars` | 함수 | 세 쓰기 영역과 아래쪽 단일 쓰기 영역의 직사각형 쌍 및 경계 정렬을 확인한다. | [03-_atomic_bars/design.md](03-_atomic_bars/design.md) | [../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../src/spec_parser/structure/nvm_figures.py) |
| 04 `spec_parser.structure.nvm_figures._atomic_labels` | 함수 | 인쇄된 29줄의 위아래 경계 이름과 쓰기·구간 표기를 대응하는 선과 막대에 맞춘다. | [04-_atomic_labels/design.md](04-_atomic_labels/design.md) | [../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../src/spec_parser/structure/nvm_figures.py) |
| 05 `spec_parser.structure.nvm_figures.atomic_region` | 함수 | 원자성 예시의 단독 표제와 여섯 이름을 대조하여 쓰기 영역과 모든 경계 문구의 범위를 구한다. | [05-atomic_region/design.md](05-atomic_region/design.md) | [../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../src/spec_parser/structure/nvm_figures.py) |
| 06 `spec_parser.structure.nvm_figures._atomic_strokes` | 함수 | 원자성 그림의 네 세로선에 막대와 위아래 괄호 및 줄을 맞춘다. | [06-_atomic_strokes/design.md](06-_atomic_strokes/design.md) | [../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../src/spec_parser/structure/nvm_figures.py) |
| 07 `spec_parser.structure.nvm_figures._match_strokes` | 함수 | 인쇄 순서대로 판별에 필요한 각 획의 실제 외곽을 대조한다. | [07-_match_strokes/design.md](07-_match_strokes/design.md) | [../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../src/spec_parser/structure/nvm_figures.py) |
| 08 `spec_parser.structure.nvm_figures._logical_blocks` | 함수 | 논리 블록 여덟 개의 테두리와 가운데 경계를 확인하고 선택적으로 검출된 일곱 칸과 대조한다. | [08-_logical_blocks/design.md](08-_logical_blocks/design.md) | [../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../src/spec_parser/structure/nvm_figures.py) |
| 09 `spec_parser.structure.nvm_figures._namespace_scale` | 함수 | 위 이름 상자와 41개 눈금, 6개 구간 상자 및 두 쌍의 확대선을 확인한다. | [09-_namespace_scale/design.md](09-_namespace_scale/design.md) | [../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../src/spec_parser/structure/nvm_figures.py) |
| 10 `spec_parser.structure.nvm_figures._setting_braces` | 함수 | 네 확대 괄호의 여섯 획이 각각 한 배경 이미지 및 이름에 대응하는지 확인한다. | [10-_setting_braces/design.md](10-_setting_braces/design.md) | [../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../src/spec_parser/structure/nvm_figures.py) |
| 11 `spec_parser.structure.nvm_figures._settings_legend` | 함수 | 그림의 다섯 행 범례에서 표제와 호응하는 설정 약어 및 각 표식의 위치를 확인한다. | [11-_settings_legend/design.md](11-_settings_legend/design.md) | [../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../src/spec_parser/structure/nvm_figures.py) |
| 12 `spec_parser.structure.nvm_figures._settings_body` | 함수 | 네임스페이스 설정 그림의 본체에서 이름과 읽기·쓰기 약어 및 블록 확대 구성을 확인한다. | [12-_settings_body/design.md](12-_settings_body/design.md) | [../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../src/spec_parser/structure/nvm_figures.py) |
| 13 `spec_parser.structure.nvm_figures.namespace_region` | 함수 | 이름공간 정렬 예시에서 읽기·쓰기 표제, 본체와 범례를 함께 저장할 범위를 확인한다. | [13-namespace_region/design.md](13-namespace_region/design.md) | [../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../src/spec_parser/structure/nvm_figures.py) |
| 14 `spec_parser.structure.nvm_figures._setting_mark` | 함수 | 실선과 점선의 모든 조각 및 양 끝 표시의 네 변과 간격을 확인한다. | [14-_setting_mark/design.md](14-_setting_mark/design.md) | [../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../src/spec_parser/structure/nvm_figures.py) |
| 15 `spec_parser.structure.nvm_figures._settings_ink` | 함수 | 상단과 가운데 여덟 상자의 안쪽 모서리 및 본체의 실선·점선 여섯 구간을 대조한다. | [15-_settings_ink/design.md](15-_settings_ink/design.md) | [../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../src/spec_parser/structure/nvm_figures.py) |
| 16 `spec_parser.structure.nvm_figures._printed_rectangles` | 함수 | 가로·세로 획의 방향과 중복 개수를 지키며 모두 닫힌 사각형으로 짝지을 수 있는지 확인한다. | [16-_printed_rectangles/design.md](16-_printed_rectangles/design.md) | [../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../src/spec_parser/structure/nvm_figures.py) |
| 17 `spec_parser.structure.nvm_figures._guard_joints` | 함수 | 보호 정보 배치도의 양옆 세로획과 눈금 사이에 인쇄된 짧은 연결부를 대조한다. | [17-_guard_joints/design.md](17-_guard_joints/design.md) | [../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../src/spec_parser/structure/nvm_figures.py) |
| 18 `spec_parser.structure.nvm_figures._guard_bands` | 함수 | 여덟 비트 눈금과 바이트별 표시, 세 구간을 가르는 획의 폭과 높이를 대조한다. | [18-_guard_bands/design.md](18-_guard_bands/design.md) | [../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../src/spec_parser/structure/nvm_figures.py) |
| 19 `spec_parser.structure.nvm_figures._guard_frame` | 함수 | 보호 정보 그림의 잉크 외곽과 격자 세 칸의 분할 위치가 서로 맞는지 확인한다. | [19-_guard_frame/design.md](19-_guard_frame/design.md) | [../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../src/spec_parser/structure/nvm_figures.py) |
| 20 `spec_parser.structure.nvm_figures._guard_words` | 함수 | 보호 정보 그림의 축 이름·비트와 바이트 번호·영역 이름·양끝 문구를 인쇄 위치별로 확인한다. | [20-_guard_words/design.md](20-_guard_words/design.md) | [../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../src/spec_parser/structure/nvm_figures.py) |
| 21 `spec_parser.structure.nvm_figures.guard_region` | 함수 | 보호 정보 배치도의 표제와 세 구간 및 바깥 눈금을 한 원문 영역으로 묶는다. | [21-guard_region/design.md](21-guard_region/design.md) | [../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../src/spec_parser/structure/nvm_figures.py) |
| 22 `spec_parser.structure.nvm_figures.case_title_frame` | 함수 | 검사·매개변수·상태 참조 표 제목의 두 겹 배경을 표제와 원본 여덟 변으로 대조한다. | [22-case_title_frame/design.md](22-case_title_frame/design.md) | [../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../src/spec_parser/structure/nvm_figures.py) |
| 23 `spec_parser.structure.nvm_figures._case_top` | 함수 | 원본 배경 경계 안에 걸친 표 윗변을 일곱 가로선과 양 끝의 세로선으로 대조한다. | [23-_case_top/design.md](23-_case_top/design.md) | [../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../src/spec_parser/structure/nvm_figures.py) |
| 24 `spec_parser.structure.nvm_figures._tag_bands` | 함수 | 태그 분리 그림의 겹친 바탕 사각형과 중앙 띠 가장자리의 원문 획을 대조한다. | [24-_tag_bands/design.md](24-_tag_bands/design.md) | [../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../src/spec_parser/structure/nvm_figures.py) |
| 25 `spec_parser.structure.nvm_figures._tag_braces` | 함수 | 태그 폭과 유효 비트를 나타내는 세 괄호를 뒤쪽 이미지의 위치와 대조한다. | [25-_tag_braces/design.md](25-_tag_braces/design.md) | [../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../src/spec_parser/structure/nvm_figures.py) |
| 26 `spec_parser.structure.nvm_figures._tag_words` | 함수 | 태그 분리 그림의 여섯 명칭과 바깥 공백을 원래 문자 순서와 위치로 대조한다. | [26-_tag_words/design.md](26-_tag_words/design.md) | [../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../src/spec_parser/structure/nvm_figures.py) |
| 27 `spec_parser.structure.nvm_figures.tag_region` | 함수 | 태그 분리 그림과 두 줄 표제를 대조해 괄호 위의 이름과 바깥 공백까지 포함한 외곽을 구한다. | [27-tag_region/design.md](27-tag_region/design.md) | [../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../src/spec_parser/structure/nvm_figures.py) |
| 28 `spec_parser.structure.nvm_figures._ink_loop` | 함수 | 선분 범위의 양 끝점을 따라 인쇄 순서대로 닫힌 경로가 존재하는지 확인한다. | [28-_ink_loop/design.md](28-_ink_loop/design.md) | [../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../src/spec_parser/structure/nvm_figures.py) |
| 29 `spec_parser.structure.nvm_figures._metadata_grid` | 함수 | 버퍼 도해의 격자가 하나인 경우와 위아래로 나뉜 경우의 폭과 높이를 대조한다. | [29-_metadata_grid/design.md](29-_metadata_grid/design.md) | [../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../src/spec_parser/structure/nvm_figures.py) |
| 30 `spec_parser.structure.nvm_figures._metadata_boxes` | 함수 | 겹쳐 인쇄한 버퍼 칸과 호스트 및 화살표 축의 사각형을 위치·순서별로 대조한다. | [30-_metadata_boxes/design.md](30-_metadata_boxes/design.md) | [../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../src/spec_parser/structure/nvm_figures.py) |
| 31 `spec_parser.structure.nvm_figures._metadata_loops` | 함수 | 겹친 테두리와 화살표의 닫힌 경로와 인쇄 범위를 대조한다. | [31-_metadata_loops/design.md](31-_metadata_loops/design.md) | [../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../src/spec_parser/structure/nvm_figures.py) |
| 32 `spec_parser.structure.nvm_figures._metadata_text` | 함수 | 버퍼 칸에 반복 인쇄된 문자열과 칸 밖의 명칭을 원래 글자 순서대로 구별한다. | [32-_metadata_text/design.md](32-_metadata_text/design.md) | [../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../src/spec_parser/structure/nvm_figures.py) |
| 33 `spec_parser.structure.nvm_figures._metadata_print` | 함수 | 메타데이터 버퍼 도해의 한 칸 공백과 따로 그린 문자들의 인쇄 행렬 및 원문 순번을 확인한다. | [33-_metadata_print/design.md](33-_metadata_print/design.md) | [../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../src/spec_parser/structure/nvm_figures.py) |
| 34 `spec_parser.structure.nvm_figures._metadata_labels` | 함수 | 호스트 표시와 버퍼 이름, 생략부호 및 그림 바깥 공백의 원문 위치를 확인한다. | [34-_metadata_labels/design.md](34-_metadata_labels/design.md) | [../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../src/spec_parser/structure/nvm_figures.py) |
| 35 `spec_parser.structure.nvm_figures.metadata_region` | 함수 | 연속형과 분리형 메타데이터 도해의 표제·호스트·격자·각 화살표와 겹친 문자의 인쇄 위치를 대조한다. | [35-metadata_region/design.md](35-metadata_region/design.md) | [../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../src/spec_parser/structure/nvm_figures.py) |
| 36 `spec_parser.structure.nvm_figures._copy_panels` | 함수 | 복사 도해에서 두 겹으로 인쇄한 둥근 상자의 모서리와 획 순서 및 위치를 확인한다. | [36-_copy_panels/design.md](36-_copy_panels/design.md) | [../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../src/spec_parser/structure/nvm_figures.py) |
| 37 `spec_parser.structure.nvm_figures._range_arrows` | 함수 | 원본 범위 네 칸에서 목적 칸으로 이어진 네 화살표의 줄기와 화살촉을 대조한다. | [37-_range_arrows/design.md](37-_range_arrows/design.md) | [../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../src/spec_parser/structure/nvm_figures.py) |
| 38 `spec_parser.structure.nvm_figures._transfer_arrows` | 함수 | 복사 처리 그림의 세 가로 화살표와 짧은 가로선 및 두 연결 띠를 대조한다. | [38-_transfer_arrows/design.md](38-_transfer_arrows/design.md) | [../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../src/spec_parser/structure/nvm_figures.py) |
| 39 `spec_parser.structure.nvm_figures._transfer_braces` | 함수 | 복사 처리 그림의 두 설명 상자를 양쪽에서 감싼 네 괄호를 대조한다. | [39-_transfer_braces/design.md](39-_transfer_braces/design.md) | [../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../src/spec_parser/structure/nvm_figures.py) |
| 40 `spec_parser.structure.nvm_figures._copy_words` | 함수 | 복사 그림의 각 이름·범위·설명을 원래 문구와 인쇄 위치에 맞춰 확인한다. | [40-_copy_words/design.md](40-_copy_words/design.md) | [../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../src/spec_parser/structure/nvm_figures.py) |
| 41 `spec_parser.structure.nvm_figures._copy_print` | 함수 | 복사 도해의 줄에 쓰인 원문 문자의 방향·순번과 글꼴 및 인쇄 행렬을 대조한다. | [41-_copy_print/design.md](41-_copy_print/design.md) | [../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../src/spec_parser/structure/nvm_figures.py) |
| 42 `spec_parser.structure.nvm_figures.copy_region` | 함수 | 복사 범위·보호 정보 처리 도해의 원문 제목과 선·글자를 대조해 그림 전체 위치를 구한다. | [42-copy_region/design.md](42-copy_region/design.md) | [../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../src/spec_parser/structure/nvm_figures.py) |
| 43 `spec_parser.structure.nvm_figures._buffer_arrows` | 함수 | 양쪽 화살촉과 두 축을 인쇄 위치 순으로 확인하고 겹쳐 그린 경로에 각 끝점이 맞는지 대조한다. | [43-_buffer_arrows/design.md](43-_buffer_arrows/design.md) | [../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../src/spec_parser/structure/nvm_figures.py) |
| 44 `spec_parser.structure.nvm_figures._buffer_outline` | 함수 | 기울어진 버퍼 한 칸의 바탕과 반복한 테두리 및 모서리의 인쇄 순서를 대조한다. | [44-_buffer_outline/design.md](44-_buffer_outline/design.md) | [../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../src/spec_parser/structure/nvm_figures.py) |
| 45 `spec_parser.structure.nvm_figures._buffer_cells` | 함수 | 표 후보가 없는 그림에서 칸과 호스트의 겹친 외곽들을 확인하고 원문 칸 위치를 구한다. | [45-_buffer_cells/design.md](45-_buffer_cells/design.md) | [../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../src/spec_parser/structure/nvm_figures.py) |
| 46 `spec_parser.structure.nvm_figures._buffer_vectors` | 함수 | 미세하게 기울어진 도해에서 칸과 호스트에 이어진 양방향 화살표 및 남은 선까지 대조한다. | [46-_buffer_vectors/design.md](46-_buffer_vectors/design.md) | [../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../src/spec_parser/structure/nvm_figures.py) |
| 47 `spec_parser.structure.nvm_figures._buffer_groups` | 함수 | 기울어진 그림에서 버퍼 줄과 호스트의 각 원문 획이 독립 후보와 같은지 대조한다. | [47-_buffer_groups/design.md](47-_buffer_groups/design.md) | [../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../src/spec_parser/structure/nvm_figures.py) |
| 48 `spec_parser.structure.nvm_figures.vector_buffer_region` | 함수 | 격자 없이 선으로만 그려진 두 종류의 메타데이터 버퍼와 표제 전체를 원문에 대조한다. | [48-vector_buffer_region/design.md](48-vector_buffer_region/design.md) | [../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../src/spec_parser/structure/nvm_figures.py) |
| 49 `spec_parser.structure.nvm_figures._pi_imprint` | 함수 | 복사 보호 도해의 모든 획과 글자 배치를 판별 원문 지문과 대조한다. | [49-_pi_imprint/design.md](49-_pi_imprint/design.md) | [../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../src/spec_parser/structure/nvm_figures.py) |
| 50 `spec_parser.structure.nvm_figures._pi_words` | 함수 | 각 복사 처리 예시의 제목과 아래 설명, 원본·목적지 이름의 순서를 대조한다. | [50-_pi_words/design.md](50-_pi_words/design.md) | [../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../src/spec_parser/structure/nvm_figures.py) |
| 51 `spec_parser.structure.nvm_figures._pi_print` | 함수 | 번호 표제와 도해 내부 인쇄 줄의 글자 순서 및 끝 공백을 대조한다. | [51-_pi_print/design.md](51-_pi_print/design.md) | [../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../src/spec_parser/structure/nvm_figures.py) |
| 52 `spec_parser.structure.nvm_figures._pi_panel` | 함수 | 복사 보호 그림 한 개의 원래 외곽과 아래 설명까지 포함한 인쇄 영역을 구한다. | [52-_pi_panel/design.md](52-_pi_panel/design.md) | [../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../src/spec_parser/structure/nvm_figures.py) |
| 53 `spec_parser.structure.nvm_figures.copy_pi_pair` | 함수 | 한 쪽의 두 복사 보호 도해를 함께 판독해 각 번호 제목 아래의 인쇄 영역을 돌려준다. | [53-copy_pi_pair/design.md](53-copy_pi_pair/design.md) | [../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../src/spec_parser/structure/nvm_figures.py) |
| 54 `spec_parser.structure.nvm_figures.copy_pi_end` | 함수 | 복사 쓰기 처리의 두 항목이 끝나고 다음 쪽에 독립한 도해가 시작되는지 확인한다. | [54-copy_pi_end/design.md](54-copy_pi_end/design.md) | [../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../src/spec_parser/structure/nvm_figures.py) |
| 55 `spec_parser.structure.nvm_figures._pi_entry` | 함수 | 복사 쓰기 도입 한 문단이나 목록 한 항목이 원래 줄을 그대로 나타내는지 확인한다. | [55-_pi_entry/design.md](55-_pi_entry/design.md) | [../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../src/spec_parser/structure/nvm_figures.py) |
| 56 `spec_parser.structure.nvm_figures._pi_digest` | 함수 | 복사 범위·복사 보호 처리·보호 정보·태그·메타데이터·형식 목록·속도 제한 도해와 도입·항목, 검사·매개변수·상태 참조 표제의 글자·선분 지문을 구한다. | [56-_pi_digest/design.md](56-_pi_digest/design.md) | [../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../src/spec_parser/structure/nvm_figures.py) |
| 57 `spec_parser.structure.nvm_figures._case_imprint` | 함수 | 개정판의 32·64비트 검사와 매개변수 표제, 겹친 사각형과 표 윗변의 인쇄 지문을 구한다. | [57-_case_imprint/design.md](57-_case_imprint/design.md) | [../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../src/spec_parser/structure/nvm_figures.py) |
| 58 `spec_parser.structure.nvm_figures._revised_frame` | 함수 | 개정판 검사·매개변수·상태 참조 표에 겹친 제목 배경을 인쇄 지문과 격자에 맞춰 확인한다. | [58-_revised_frame/design.md](58-_revised_frame/design.md) | [../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../src/spec_parser/structure/nvm_figures.py) |
| 59 `spec_parser.structure.nvm_figures._guard_imprint` | 함수 | 개정판의 보호 정보 배치도 표제와 눈금·안쪽 글자·획의 전체 지문을 구한다. | [59-_guard_imprint/design.md](59-_guard_imprint/design.md) | [../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../src/spec_parser/structure/nvm_figures.py) |
| 60 `spec_parser.structure.nvm_figures._revised_guard` | 함수 | 개정판 보호 정보 배치도의 원문과 세 칸의 높이를 대조해 인쇄선 범위를 구한다. | [60-_revised_guard/design.md](60-_revised_guard/design.md) | [../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../src/spec_parser/structure/nvm_figures.py) |
| 61 `spec_parser.structure.nvm_figures._revised_tags` | 함수 | 개정판 저장 태그 그림의 여섯 명칭과 바깥 공백·다섯 이미지 및 원래 획을 대조한다. | [61-_revised_tags/design.md](61-_revised_tags/design.md) | [../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../src/spec_parser/structure/nvm_figures.py) |
| 62 `spec_parser.structure.nvm_figures._revised_copy` | 함수 | 개정판 복사 그림의 화살표와 전체 인쇄 및 떨어져 있는 이름·설명의 대응을 확인한다. | [62-_revised_copy/design.md](62-_revised_copy/design.md) | [../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../src/spec_parser/structure/nvm_figures.py) |
| 63 `spec_parser.structure.nvm_figures._copy_imprint` | 함수 | 개정판의 복사 범위·보호 정보 처리 그림을 대조할 인쇄 지문을 구한다. | [63-_copy_imprint/design.md](63-_copy_imprint/design.md) | [../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../src/spec_parser/structure/nvm_figures.py) |
| 64 `spec_parser.structure.nvm_figures._revised_buffers` | 함수 | 1.0a 버퍼 그림 두 곳의 호스트 외곽과 중첩된 인쇄 및 화살표를 확인한다. | [64-_revised_buffers/design.md](64-_revised_buffers/design.md) | [../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../src/spec_parser/structure/nvm_figures.py) |
| 65 `spec_parser.structure.nvm_figures._format_grid` | 함수 | 1.2의 형식 목록 한가운데에 격자로 검출된 네모 아홉 칸을 대조한다. | [65-_format_grid/design.md](65-_format_grid/design.md) | [../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../src/spec_parser/structure/nvm_figures.py) |
| 66 `spec_parser.structure.nvm_figures._format_parts` | 함수 | 형식 목록의 좌우 괄호와 가운데의 선 또는 격자를 세 후보의 원래 위치에 대응시킨다. | [66-_format_parts/design.md](66-_format_parts/design.md) | [../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../src/spec_parser/structure/nvm_figures.py) |
| 67 `spec_parser.structure.nvm_figures.format_region` | 함수 | 형식 목록 한 장의 제목과 양쪽 괄호·설명까지 들어간 인쇄 영역을 대조한다. | [67-format_region/design.md](67-format_region/design.md) | [../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../src/spec_parser/structure/nvm_figures.py) |
| 68 `spec_parser.structure.nvm_figures._frame_layout` | 함수 | 검사·매개변수·상태 참조 표의 배경을 대조할 인쇄 지문과 격자 기준을 구한다. | [68-_frame_layout/design.md](68-_frame_layout/design.md) | [../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../src/spec_parser/structure/nvm_figures.py) |
| 69 `spec_parser.structure.nvm_figures._example_print` | 함수 | 형식 목록과 포트·속도 제한 그림의 내부 원문과 끝 공백을 따로 대조한다. | [69-_example_print/design.md](69-_example_print/design.md) | [../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../src/spec_parser/structure/nvm_figures.py) |
| 70 `spec_parser.structure.nvm_figures.rate_region` | 함수 | 1.3의 포트 그래프와 이중 포트 예제 및 토큰 버킷 그림의 설명과 선을 한 영역으로 확인한다. | [70-rate_region/design.md](70-rate_region/design.md) | [../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../src/spec_parser/structure/nvm_figures.py) |

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../01-types/design.md](../../01-types/design.md) | 쪽 배치와 원문 대응 | 계약·선언 준비 | 구현 착수 전 |

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| nvm-import | 단독 실행 및 반복 import | 같은 함수 제공과 외부 변화 없음 | 파일 경로와 공개 이름, 의존 방향과 순환을 대조한다. |
| nvm-region | 문자 표 후보와 겹친 쓰기 구간 | 모든 근거가 대응할 때만 한 그림의 범위 | 표제가 다른 쪽 위치에 있고 쓰기 배치가 같은 경우와 선·문자가 불완전한 경우를 대조한다. |
| nvm-settings | 이름공간 예시의 읽기·쓰기 본체와 범례 | 각각 한 영역과 검토 근거를 얻는다. | 실제 혼합 이미지와 일곱 칸 후보, 두 범례와 잘림 경계를 비교한다. |
| nvm-guard | 아홉 판의 8·16바이트 그림과 굵은 한 줄·두 줄의 표제 | 눈금과 세 구간이 모두 맞을 때만 외곽을 돌려준다. | 중복 획과 누락된 연결부, 개정판 인쇄 지문, 숫자·문구·위치와 대조한다. |
| nvm-case-frame | 검사·매개변수·상태 참조 표 제목과 여섯 잔여 획 | 두 사각형이 원문의 여덟 변과 일치할 때만 두 위치를 돌려준다. | 표제·격자·문자·획의 위치와 누락 및 중복을 확인한다. |
| nvm-tags | 아홉 판의 양쪽 배경과 띠, 세 괄호 및 여섯 명칭 | 그림 위 명칭과 바깥 공백까지 포함해 돌려준다. | 변의 중복 수와 이미지·글꼴·제목·원문 ID 및 위치를 대조한다. |
| nvm-buffers | 1.0·1.0a에서 메타데이터를 함께 실은 그림과 따로 실은 그림 | 인쇄 순서와 호스트, 칸과 화살표가 맞으면 원래 도해 전체를 돌려준다. | 격자·화살표·중첩 문자·이웃 제목 등 각각의 반례로 대조한다. |
| nvm-copy | 아홉 판 복사 명령의 원본·목적 범위와 보호 정보 처리 | 화살표 및 각 테두리, 이름과 내부 문구가 일치하면 선과 글자의 전체 외곽을 반환한다. | 이중 인쇄와 명칭, 공백 및 안팎의 제목 간섭을 각각 변경해 대조한다. |
| nvm-buffer-vectors | 표 없이 기울어진 선만 있는 연속형 및 분리형 메타데이터 도해 | 모든 겹침·문구·후보가 맞으면 각 그림 전체의 외곽을 반환한다. | 두 종류의 표제와 첫 공백 서식·화살표 대체·경쟁·개별 원문 획을 대조한다. |
| nvm-copy-pi | 복사 보호 처리 여섯 가지의 각 표제와 도해, 첫 쪽 직전의 글머리표 | 세 판의 그림 열여덟 개와 독립한 목록 세 곳 | 선·문자·설명·내부 명칭·공백, 경쟁 제목, 절과 도입 및 원래 항목의 글자 근거를 대조한다. |
| nvm-format | 양옆 설명과 괄호를 포함한 세 판의 형식 목록 | 판마다 한 도해 | 가운데 격자 여부, 양옆 설명과 후보 세 개 및 실제 칸 근거를 대조한다. |
| nvm-rate | 포트 그래프와 이중 포트, 토큰 버킷 예제 | 번호 제목과 내부 설명 및 선을 한 영역에 보존 | 양옆 글자와 공백, 원문 번호·방향·위치와 획에 대한 반례를 대조한다. |
