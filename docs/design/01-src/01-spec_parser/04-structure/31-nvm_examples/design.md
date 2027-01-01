# nvm_examples.py 설계

상위는 [../design.md](../design.md)이다.

## 요약

- 종류는 소스 파일이다.
- 이름은 `spec_parser.structure.nvm_examples`이고 구현 위치는 [../../../../../../src/spec_parser/structure/nvm_examples.py](../../../../../../src/spec_parser/structure/nvm_examples.py)이다.
- NVM Command의 LBA 범위·상태 예시에서 한 장의 격자로 추출된 바깥 표와 작은 표를 구분한다.
- 파일은 타입 표기의 평가를 미루고 원문 확인·병합 ID 계산에 필요한 표준 라이브러리와 자료형을 가져와 아래의 함수를 순서대로 선언한다.
- 하위 함수는 판본과 절의 물리 위치, 인쇄 문구, 원문 번호, 격자선, 바깥 표의 실제 행, 안표의 각 칸과 두 쪽에 걸친 참조를 대조한다.

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경과 원래 좌표를 사용한다. NVM Command 1.0, 1.0a~1.0e와 1.1~1.3에서 판본마다 두 쪽에 있는 세 가지 인쇄 예시를 다룬다.

## 참조 계약

[../../01-types/design.md](../../01-types/design.md)의 추출 문자·선, 각 쪽의 표 후보와 줄, 조립된 표와 근거 및 병합 자료형을 따른다. 위치는 왼쪽 위부터 포인트 단위로 재며, 행과 열은 0부터 센다.

## 사용 조건과 보장

- 호출자는 NVM Command의 전체 범위에서 확정된 절·표제와 원문 후보가 있고 추출에 실패하거나 다른 영역을 잘못 포함하지 않았는지 확인한다.
- 판별하지 못하면 빈 튜플 또는 None을 반환한다. 맞지 않는 요소를 수정하거나 기존 검수 결과를 승인하지 않는다. 실제 표에 인쇄된 명칭과 공백을 보존한다.
- 모듈을 가져오거나 계약을 지키는 입력을 처리하다 예상하지 않은 예외가 생기면 호출자에게 전달한다.

## 공개 인터페이스

| 공개 이름 | 종류·역할 | 정의 위치·계약 | 공개 방식 |
| --- | --- | --- | --- |
| `example_tables` | 바깥 세 열의 실제 행과 각 값에 속하는 인쇄 안표를 대조하는 함수 | [15-example_tables/design.md](15-example_tables/design.md) | 직접 정의하고 패키지에서 재공개하지 않는다. |
| `join_example_entry` | 양쪽 인쇄의 같은 값에 속하는 안표 머리와 본문을 확인한 새 안표를 반환하는 함수 | [18-join_example_entry/design.md](18-join_example_entry/design.md) | 직접 정의하고 패키지에서 재공개하지 않는다. |

## import·참조

| 가져오는 대상 | 원본·경로 | 가져오는 조건·시점 | 용도 |
| --- | --- | --- | --- |
| annotations | Python 3.12의 `__future__` | 항상·선언 전 | 타입 표기 평가 연기 |
| hashlib, json, re | Python 3.12 표준 라이브러리 | 항상·실행용 | 안표 병합 ID와 원문 번호 |
| replace | Python 3.12 표준 라이브러리 dataclasses | 항상·실행용 | 원래 조각과 칸을 보존하는 안표 생성 |
| Box, Char, Edge, Element, LayoutPage, Line, Merge, TableCandidate, TableContent | [../../01-types/design.md](../../01-types/design.md) | 항상·실행용 | 물리 격자, 문서 및 원문 자료형 |

`from __future__ import annotations`, `import hashlib`, `import json`, `import re`, `from dataclasses import replace`, `from spec_parser.types import Box, Char, Edge, Element, LayoutPage, Line, Merge, TableCandidate, TableContent` 순으로 불러온다. 불러올 수 없는 대상이 있으면 예외를 전파한다.

## 초기화·진입점

가져오기와 직접 실행에서 하위 함수를 번호 순으로 선언한다. 직접 원문을 열거나 설정을 변경하는 초기화 및 별도의 실행 경로는 없다.

## 하위 설계

| 번호·이름 | 종류 | 담당 범위 | 설계서 | 구현 위치 |
| --- | --- | --- | --- | --- |
| 01 `spec_parser.structure.nvm_examples._example_title` | 함수 | LBA 상태 예시 제목에서 판본별 번호와 인용, 시작·길이 표기를 대조할 문구를 정한다. | [01-_example_title/design.md](01-_example_title/design.md) | [../../../../../../src/spec_parser/structure/nvm_examples.py](../../../../../../src/spec_parser/structure/nvm_examples.py) |
| 02 `spec_parser.structure.nvm_examples._entry_words` | 함수 | 시작·길이 및 각 칸의 예상 문자와 작은 표의 머리·생략 행을 정한다. | [02-_entry_words/design.md](02-_entry_words/design.md) | [../../../../../../src/spec_parser/structure/nvm_examples.py](../../../../../../src/spec_parser/structure/nvm_examples.py) |
| 03 `spec_parser.structure.nvm_examples._example_rows` | 함수 | 원래 쪽에 놓인 세 열의 행과 그 값 안에 들어 있는 칸 순서를 판본에 맞게 정한다. | [03-_example_rows/design.md](03-_example_rows/design.md) | [../../../../../../src/spec_parser/structure/nvm_examples.py](../../../../../../src/spec_parser/structure/nvm_examples.py) |
| 04 `spec_parser.structure.nvm_examples._printed_slot` | 함수 | 물리 쪽과 표제의 인쇄 줄에서 같은 제목이 반복된 위치까지 구분한다. | [04-_printed_slot/design.md](04-_printed_slot/design.md) | [../../../../../../src/spec_parser/structure/nvm_examples.py](../../../../../../src/spec_parser/structure/nvm_examples.py) |
| 05 `spec_parser.structure.nvm_examples._caption_end` | 함수 | 쪽 안 표제의 위치·실제 인쇄 순서와 원문 매핑에서 다음에 올 첫 글자 번호를 확인한다. | [05-_caption_end/design.md](05-_caption_end/design.md) | [../../../../../../src/spec_parser/structure/nvm_examples.py](../../../../../../src/spec_parser/structure/nvm_examples.py) |
| 06 `spec_parser.structure.nvm_examples._ruled_axis` | 함수 | 가로와 세로의 각 격자선이 실제 인쇄 획으로 충분히 이어지는지 대조한다. | [06-_ruled_axis/design.md](06-_ruled_axis/design.md) | [../../../../../../src/spec_parser/structure/nvm_examples.py](../../../../../../src/spec_parser/structure/nvm_examples.py) |
| 07 `spec_parser.structure.nvm_examples._printed_grid` | 함수 | 분리할 격자의 모든 축과 위치를 원래 선 및 인쇄 글자의 중심에 대조한다. | [07-_printed_grid/design.md](07-_printed_grid/design.md) | [../../../../../../src/spec_parser/structure/nvm_examples.py](../../../../../../src/spec_parser/structure/nvm_examples.py) |
| 08 `spec_parser.structure.nvm_examples._box_chars` | 함수 | 같은 쪽 안의 사각형에 인쇄된 원문 글자를 중심 좌표로 구분한다. | [08-_box_chars/design.md](08-_box_chars/design.md) | [../../../../../../src/spec_parser/structure/nvm_examples.py](../../../../../../src/spec_parser/structure/nvm_examples.py) |
| 09 `spec_parser.structure.nvm_examples._outer_grid` | 함수 | 원래 첫 두 열의 공통 행과 머리칸 세 개에서 바깥의 실제 세 열을 찾는다. | [09-_outer_grid/design.md](09-_outer_grid/design.md) | [../../../../../../src/spec_parser/structure/nvm_examples.py](../../../../../../src/spec_parser/structure/nvm_examples.py) |
| 10 `spec_parser.structure.nvm_examples._value_grid` | 함수 | 같은 값 칸의 좌우 좁은 띠와 그 사이의 안쪽 격자 좌표를 분리한다. | [10-_value_grid/design.md](10-_value_grid/design.md) | [../../../../../../src/spec_parser/structure/nvm_examples.py](../../../../../../src/spec_parser/structure/nvm_examples.py) |
| 11 `spec_parser.structure.nvm_examples._value_source` | 함수 | 원래 안표의 각 문자와 띠 또는 생략 부호에 남은 마지막 공백의 인쇄 순서를 확인한다. | [11-_value_source/design.md](11-_value_source/design.md) | [../../../../../../src/spec_parser/structure/nvm_examples.py](../../../../../../src/spec_parser/structure/nvm_examples.py) |
| 12 `spec_parser.structure.nvm_examples._example_child` | 함수 | 값 칸에서 분리할 안표와 이미 별도로 읽은 머리를 구별하고 원래 행의 값과 대조한다. | [12-_example_child/design.md](12-_example_child/design.md) | [../../../../../../src/spec_parser/structure/nvm_examples.py](../../../../../../src/spec_parser/structure/nvm_examples.py) |
| 13 `spec_parser.structure.nvm_examples._grid_letters` | 함수 | 표제 다음의 첫 글자부터 격자 끝 공백까지 중복·누락 없이 이어지는 원문을 고른다. | [13-_grid_letters/design.md](13-_grid_letters/design.md) | [../../../../../../src/spec_parser/structure/nvm_examples.py](../../../../../../src/spec_parser/structure/nvm_examples.py) |
| 14 `spec_parser.structure.nvm_examples._example_parts` | 함수 | 바깥 세 열의 각 행을 원래 칸과 비교하고 모든 값 칸의 안표를 확인한다. | [14-_example_parts/design.md](14-_example_parts/design.md) | [../../../../../../src/spec_parser/structure/nvm_examples.py](../../../../../../src/spec_parser/structure/nvm_examples.py) |
| 15 `spec_parser.structure.nvm_examples.example_tables` | 함수 | 범위와 상태 예시의 판본·위치·표제·원래 격자·값을 확인하고 실제 세 열과 하위 표를 구분한다. | [15-example_tables/design.md](15-example_tables/design.md) | [../../../../../../src/spec_parser/structure/nvm_examples.py](../../../../../../src/spec_parser/structure/nvm_examples.py) |
| 16 `spec_parser.structure.nvm_examples._entry_source` | 함수 | 두 쪽으로 갈린 55:40 안표의 머리 또는 본문에서 모든 칸의 조각과 원문을 대조한다. | [16-_entry_source/design.md](16-_entry_source/design.md) | [../../../../../../src/spec_parser/structure/nvm_examples.py](../../../../../../src/spec_parser/structure/nvm_examples.py) |
| 17 `spec_parser.structure.nvm_examples._example_turn` | 함수 | 1.1의 바깥 두 쪽에서 55:40과 그 다음 두 빈 칸의 실제 연결을 확인한다. | [17-_example_turn/design.md](17-_example_turn/design.md) | [../../../../../../src/spec_parser/structure/nvm_examples.py](../../../../../../src/spec_parser/structure/nvm_examples.py) |
| 18 `spec_parser.structure.nvm_examples.join_example_entry` | 함수 | 1.1의 55:40 값이 두 쪽에 걸칠 때 안표 머리와 세 행을 하나의 표로 연결한다. | [18-join_example_entry/design.md](18-join_example_entry/design.md) | [../../../../../../src/spec_parser/structure/nvm_examples.py](../../../../../../src/spec_parser/structure/nvm_examples.py) |
| 19 `spec_parser.structure.nvm_examples._grid_line` | 함수 | 인쇄한 표에 속한 줄에서 글자와 조각·표시의 원래 순서를 대조한다. | [19-_grid_line/design.md](19-_grid_line/design.md) | [../../../../../../src/spec_parser/structure/nvm_examples.py](../../../../../../src/spec_parser/structure/nvm_examples.py) |

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../01-types/design.md](../../01-types/design.md) | 원문과 조립 자료형을 참조한다. | 계약 확정·선언 준비 | 구현 착수 전 |

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| nvm-examples-load | 모듈 가져오기와 직접 실행 | 선언 완료, 외부 상태 변경 없음 | 가상환경에서 공개 이름과 참조·순환 및 예외 전파를 확인한다. |
| nvm-examples-grid | 9판 36개 표의 실제 인쇄 구간 | 바깥 세 열과 각 값의 안표를 원문대로 배정 | 바깥 177행과 안표 55개 구간의 원문·빈칸 및 인쇄 획을 확인하고 축·표제·문자와 값이 손상되면 제외한다. |
| nvm-examples-merge | 서로 다른 두 표나 쪽 사이의 안표 | 1.1판의 55:40만 두 쪽 안표를 연결 | 바로 앞뒤 항목, 머리와 세 행의 위치·ID·원문 보존을 저장본과 재개봉 결과에서 대조한다. |
