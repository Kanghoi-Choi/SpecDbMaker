# spec_parser.structure.text 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 소스 파일
- 이름: `spec_parser.structure.text`
- 구현 위치: [../../../../../../src/spec_parser/structure/text.py](../../../../../../src/spec_parser/structure/text.py)
- 역할: 규격 독립적인 방향별 줄 구성·연결

- 직접 구현하는 범위: import·선언·불변 상수 연결.
- 하위가 담당하는 범위: 함수·클래스·메서드 처리.

## 참조 계약

- [../../01-types/design.md](../../01-types/design.md): 공통 자료·H.
- [../../01-types/05-char/design.md](../../01-types/05-char/design.md): 문자.
- [../../01-types/29-line/design.md](../../01-types/29-line/design.md): 줄.
- [../../01-types/57-textrun/design.md](../../01-types/57-textrun/design.md): TextRun.
- [../../01-types/16-fragment/design.md](../../01-types/16-fragment/design.md): Fragment.
- [../../01-types/18-textmap/design.md](../../01-types/18-textmap/design.md): TextMap.
- [../../01-types/51-structureerror/design.md](../../01-types/51-structureerror/design.md): StructureError.

## 사용 조건과 보장

- 사용 전 조건: Python 3.12와 참조 선언을 준비한다.
- 정상 완료 시 보장: 아래 공개 선언을 제공한다.
- 실패 시 보장: 파일·API 상태를 변경하지 않는다.
- 사용자 책임: 각 하위의 호출·검증 계약을 따른다.

## 공개 인터페이스

| 공개 이름 | 종류·역할 | 정의 위치·계약 | 공개 방식 |
| --- | --- | --- | --- |
| `build_lines` | 문자 방향을 보존한 줄·원문 매핑을 생성한다. | [01-build_lines/design.md](01-build_lines/design.md) | 직접 정의 |
| `join_lines` | 읽기 순서의 줄을 공백으로 연결하고 원문 매핑을 보존한다. | [02-join_lines/design.md](02-join_lines/design.md) | 직접 정의 |
| `inline_neighbors` | 고정폭 식별자의 앞뒤 공백을 제공하는 본문 줄을 찾는다. | [03-inline_neighbors/design.md](03-inline_neighbors/design.md) | 직접 정의 |
| `has_wide_space` | 수평 행 안에서 단 경계보다 넓은 연속 공백을 찾는다. | [04-has_wide_space/design.md](04-has_wide_space/design.md) | 직접 정의 |

## import·참조

| 가져오는 대상 | 원본·경로 | 가져오는 조건·시점 | 용도 |
| --- | --- | --- | --- |
| Char, Line, Fragment, TextMap, TextRun, StructureError | [../../01-types/design.md](../../01-types/design.md) | 항상·실행용 | 공통 자료 |
| median / replace / Literal / json, hashlib, math, re | statistics / dataclasses / typing / 표준 라이브러리 | 항상·실행용 | 중앙값·불변 값·타입·C/H 계산·유한성·식별자 판정 |

`from __future__ import annotations`를 사용한다. parsers·layout·compose·structure.__init__를 import하지 않는다.

## 초기화·진입점

import 시 선언과 불변 상수만 준비한다. 파일 직접 실행의 별도 진입 동작은 없다.

## 하위 설계

| 번호·이름 | 종류 | 담당 범위 | 설계서 | 구현 위치 |
| --- | --- | --- | --- | --- |
| 01 `build_lines` | 함수 | 문자 방향을 보존한 줄·원문 매핑을 생성한다. | [01-build_lines/design.md](01-build_lines/design.md) | [../../../../../../src/spec_parser/structure/text.py](../../../../../../src/spec_parser/structure/text.py) |
| 02 `join_lines` | 함수 | 읽기 순서의 줄을 공백으로 연결하고 원문 매핑을 보존한다. | [02-join_lines/design.md](02-join_lines/design.md) | [../../../../../../src/spec_parser/structure/text.py](../../../../../../src/spec_parser/structure/text.py) |
| 03 `inline_neighbors` | 함수 | 한 행에서 고정폭 식별자 양쪽의 본문 줄을 확인한다. | [03-inline_neighbors/design.md](03-inline_neighbors/design.md) | [../../../../../../src/spec_parser/structure/text.py](../../../../../../src/spec_parser/structure/text.py) |
| 04 `has_wide_space` | 함수 | 단일·복수 식별자 경로의 연속 공백 폭을 같은 기준으로 검사한다. | [04-has_wide_space/design.md](04-has_wide_space/design.md) | [../../../../../../src/spec_parser/structure/text.py](../../../../../../src/spec_parser/structure/text.py) |

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../01-types/design.md](../../01-types/design.md) | 공통 자료·H | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../01-types/05-char/design.md](../../01-types/05-char/design.md) | 문자 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../01-types/29-line/design.md](../../01-types/29-line/design.md) | 줄 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../01-types/57-textrun/design.md](../../01-types/57-textrun/design.md) | TextRun | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../01-types/16-fragment/design.md](../../01-types/16-fragment/design.md) | Fragment | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../01-types/18-textmap/design.md](../../01-types/18-textmap/design.md) | TextMap | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../01-types/51-structureerror/design.md](../../01-types/51-structureerror/design.md) | StructureError | 계약 확정·선언 준비 | 구현 착수 전 |

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| source-01 선언·참조 | 공개 선언과 import 경로 | 선언 소유 일치·순환 import 없음·import 시 외부 I/O 없음 | 선언·연결·실제 import를 검사한다. |
