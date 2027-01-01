# nvm_boundaries.py 설계

상위는 [../design.md](../design.md)이다.

## 요약

- 종류는 소스 파일이다.
- 이름은 `spec_parser.structure.nvm_boundaries`이고 구현 위치는 [../../../../../../src/spec_parser/structure/nvm_boundaries.py](../../../../../../src/spec_parser/structure/nvm_boundaries.py)이다.
- NVM Command의 쪽 경계에서 독립된 두 표의 인쇄 근거를 확인한다.
- 파일은 타입 평가를 미루고 정규식과 자료형을 가져와 함수들을 선언한다.
- 하위에서는 원문 표제와 머리, 비트 열과 설명, 명령어·포인터·조건과 예시의 끝을 확인한다.

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다. NVM Command에서 절을 제한하지 않은 입력의 연속된 두 물리 쪽을 다룬다.

## 참조 계약

[../../01-types/design.md](../../01-types/design.md)의 표·셀·글자·조각 및 배치 쪽 계약을 따른다. 인쇄한 쪽의 왼쪽 위에서 잰 포인트 좌표와 0부터 세는 행과 열을 쓴다.

## 사용 조건과 보장

- 호출자는 표 추출 실패와 불명확한 경계·표제를 먼저 제외한다.
- 확인이 되지 않으면 기존의 쪽 경계 처리를 계속한다. 입력과 인접한 다른 지적, 원문과 매핑을 바꾸지 않는다.
- 가져오기나 호출에서 예상하지 않은 오류가 나면 호출자에게 전달한다.

## 공개 인터페이스

| 공개 이름 | 종류·역할 | 정의 위치·계약 | 공개 방식 |
| --- | --- | --- | --- |
| `separate_bit_tables` | 인접한 두 표의 비트 정의와 표제가 독립인지 확인하는 함수 | [07-separate_bit_tables/design.md](07-separate_bit_tables/design.md) | 직접 정의하고 패키지에서 재공개하지 않는다. |

## import·참조

| 가져오는 대상 | 원본·경로 | 가져오는 조건·시점 | 용도 |
| --- | --- | --- | --- |
| annotations | Python 3.12의 `__future__` | 항상·선언 전 | 타입 표기의 평가 연기 |
| re | Python 3.12 표준 라이브러리 | 항상·실행용 | 표제·번호·비트 구간·문자 ID |
| Element, LayoutPage, Line, TableContent | [../../01-types/design.md](../../01-types/design.md) | 항상·실행용 | 문서 요소·쪽 배치·원문 줄과 표의 내용 |

`from __future__ import annotations`, `import re`, `from spec_parser.types import Element, LayoutPage, Line, TableContent` 순으로 불러온다. 선언에 필요한 타입을 가져오지 못하면 오류를 전파한다.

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

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../01-types/design.md](../../01-types/design.md) | 원문과 조립 자료형을 참조한다. | 계약 확정·선언 준비 | 구현 착수 전 |

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| nvm-boundaries-load | 모듈 가져오기와 직접 실행 | 선언 완료, 별도 출력이나 외부 상태 변경 없음 | 공개 이름·참조·순환·모듈 초기화 예외를 확인한다. |
| nvm-boundaries-bits | 같은 절의 양쪽 인쇄와 실제 조립 표 | 독립된 필드만 참이고 이어지는 필드는 거짓 | 실제 두 표와 한 표의 계속 부분 및 변형본에서 각 호출의 입력과 불변성을 대조한다. |
