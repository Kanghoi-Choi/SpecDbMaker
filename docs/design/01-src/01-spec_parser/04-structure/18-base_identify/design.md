# base_identify.py 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 소스 파일
- 이름: `spec_parser.structure.base_identify`
- 구현 위치: [../../../../../../src/spec_parser/structure/base_identify.py](../../../../../../src/spec_parser/structure/base_identify.py)
- 역할: Identify Controller의 안표와 연속된 비트 설명을 대조한다.
- 직접 구현하는 범위: 타입 표기의 평가 연기, 표준 모듈·원문 자료형 참조와 함수 선언
- 하위가 담당하는 범위: 안표 포함 관계, 겹선에 닿는 문자, 바이트 필드와 안표의 쪽 연결 판정

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경에서 가시 쪽 기준 포인트 좌표와 원문 순서를 사용한다.

## 참조 계약

[../../01-types/design.md](../../01-types/design.md)의 표·셀·글자·원문 위치와 병합 계보, [../16-base_tables/design.md](../16-base_tables/design.md)의 가로·세로 인쇄선과 원문 배정 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 원문 배치와 해당 표·셀 계약이 준비되어 있다.
- 정상 완료 시 보장: 표제·열과 인쇄선이 뒷받침하는 격자와 연결만 제안한다.
- 실패 시 보장: 원본·외부 상태를 유지하고 불러오기 실패는 호출자에게 전달한다.
- 사용자 책임: 제외 문자를 넘기고 검수 근거와 하위 표 참조를 유지한다.

## 공개 인터페이스

| 공개 이름 | 종류·역할 | 정의 위치·계약 | 공개 방식 |
| --- | --- | --- | --- |
| `controller_area` | 바깥 다섯 열을 유지하면서 안표 끝까지 글자를 담는 영역을 구한다. | [02-controller_area/design.md](02-controller_area/design.md) | 직접 정의 |
| `controller_grids` | Identify Controller의 겹친 격자를 필드와 원문 근거에 따라 분리한다. | [06-controller_grids/design.md](06-controller_grids/design.md) | 직접 정의 |
| `controller_crossings` | 바깥 세로선에 닿거나 선을 넘는 설명 칸의 글자를 찾는다. | [07-controller_crossings/design.md](07-controller_crossings/design.md) | 직접 정의 |
| `controller_field` | 표제가 생략된 단일 바이트 행이 직전 표의 다음 필드인지 확인한다. | [08-controller_field/design.md](08-controller_field/design.md) | 직접 정의 |
| `controller_bits` | 같은 바이트 안의 비트 표 조각을 계보와 함께 연결한다. | [12-controller_bits/design.md](12-controller_bits/design.md) | 직접 정의 |

## import·참조

| 가져오는 대상 | 원본·경로 | 가져오는 조건·시점 | 용도 |
| --- | --- | --- | --- |
| `from __future__ import annotations` | Python 표준 | 항상·컴파일 시 | 타입 평가를 연기한다. |
| `import hashlib` | Python 표준 | 항상·실행용 | 병합 식별자를 계산한다. |
| `import json` | Python 표준 | 항상·실행용 | 식별자 입력을 정규화한다. |
| `import re` | Python 표준 | 항상·실행용 | 전체 번호 표제를 확인한다. |
| `from dataclasses import replace` | Python 표준 | 항상·실행용 | 불변 칸과 표를 조립한다. |
| `from spec_parser.structure.base_tables import framed_chars, framed_tables, framed_values` | [../16-base_tables/design.md](../16-base_tables/design.md) | 항상·실행용 | 인쇄 경계·문자 중심·행 순서를 대조한다. |
| `from spec_parser.types import Box, Cell, Char, Element, LayoutPage, Merge, TableCandidate, TableContent` | [../../01-types/design.md](../../01-types/design.md) | 항상·실행용 | 배치와 표 및 연결 자료를 사용한다. |

## 초기화·진입점

불러올 때 참조 대상을 준비하고 함수를 선언한다. 직접 실행해도 문서를 처리하지 않는다.

## 하위 설계

| 순서·이름 | 종류 | 역할 | 설계서 | 구현 위치 |
| --- | --- | --- | --- | --- |
| 01 `_controller_shape` | 함수 | 원래 검출한 격자와 인쇄선에서 구한 바깥 표·안표의 개수와 위치를 대조한다. | [01-_controller_shape/design.md](01-_controller_shape/design.md) | [../../../../../../src/spec_parser/structure/base_identify.py](../../../../../../src/spec_parser/structure/base_identify.py) |
| 02 `controller_area` | 함수 | 바깥 다섯 열을 유지하면서 안표 끝까지 글자를 담는 영역을 구한다. | [02-controller_area/design.md](02-controller_area/design.md) | [../../../../../../src/spec_parser/structure/base_identify.py](../../../../../../src/spec_parser/structure/base_identify.py) |
| 03 `_controller_hosts` | 함수 | 바깥 설명과 그 안의 비트·값 표가 한 칸에만 속하는지 대조한다. | [03-_controller_hosts/design.md](03-_controller_hosts/design.md) | [../../../../../../src/spec_parser/structure/base_identify.py](../../../../../../src/spec_parser/structure/base_identify.py) |
| 04 `_controller_middle` | 함수 | 바이트 값이 반복되지 않은 쪽의 비트 순서와 문장 단서를 확인한다. | [04-_controller_middle/design.md](04-_controller_middle/design.md) | [../../../../../../src/spec_parser/structure/base_identify.py](../../../../../../src/spec_parser/structure/base_identify.py) |
| 05 `_controller_columns` | 함수 | 머리와 뒤따르는 바이트·비트·값 열을 원문 순서로 확인한다. | [05-_controller_columns/design.md](05-_controller_columns/design.md) | [../../../../../../src/spec_parser/structure/base_identify.py](../../../../../../src/spec_parser/structure/base_identify.py) |
| 06 `controller_grids` | 함수 | Identify Controller의 겹친 격자를 필드와 원문 근거에 따라 분리한다. | [06-controller_grids/design.md](06-controller_grids/design.md) | [../../../../../../src/spec_parser/structure/base_identify.py](../../../../../../src/spec_parser/structure/base_identify.py) |
| 07 `controller_crossings` | 함수 | 바깥 세로선에 닿거나 선을 넘는 설명 칸의 글자를 찾는다. | [07-controller_crossings/design.md](07-controller_crossings/design.md) | [../../../../../../src/spec_parser/structure/base_identify.py](../../../../../../src/spec_parser/structure/base_identify.py) |
| 08 `controller_field` | 함수 | 표제가 생략된 단일 바이트 행이 직전 표의 다음 필드인지 확인한다. | [08-controller_field/design.md](08-controller_field/design.md) | [../../../../../../src/spec_parser/structure/base_identify.py](../../../../../../src/spec_parser/structure/base_identify.py) |
| 09 `_controller_turn` | 함수 | 쪽 경계의 비트 번호와 앞뒤 문장 조각을 대조한다. | [09-_controller_turn/design.md](09-_controller_turn/design.md) | [../../../../../../src/spec_parser/structure/base_identify.py](../../../../../../src/spec_parser/structure/base_identify.py) |
| 10 `_bit_text` | 함수 | 쪽을 넘은 한 비트 설명의 문자와 매핑을 잇는다. | [10-_bit_text/design.md](10-_bit_text/design.md) | [../../../../../../src/spec_parser/structure/base_identify.py](../../../../../../src/spec_parser/structure/base_identify.py) |
| 11 `_bit_rows` | 함수 | 비트와 설명 칸의 순서를 유지하고 이어지는 행을 연결한다. | [11-_bit_rows/design.md](11-_bit_rows/design.md) | [../../../../../../src/spec_parser/structure/base_identify.py](../../../../../../src/spec_parser/structure/base_identify.py) |
| 12 `controller_bits` | 함수 | 같은 바이트 안의 비트 표 조각을 계보와 함께 연결한다. | [12-controller_bits/design.md](12-controller_bits/design.md) | [../../../../../../src/spec_parser/structure/base_identify.py](../../../../../../src/spec_parser/structure/base_identify.py) |
| 13 `_field_labels` | 함수 | 머리가 생략되는 두 바이트 사이의 지원 열과 필드 이름, 안표 수를 확인한다. | [13-_field_labels/design.md](13-_field_labels/design.md) | [../../../../../../src/spec_parser/structure/base_identify.py](../../../../../../src/spec_parser/structure/base_identify.py) |

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../01-types/design.md](../../01-types/design.md) | 원문 순서와 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../01-types/design.md](../../01-types/design.md) | 배치 입력과 후보 | 구현 완료·필수 검증 통과 | 연결 검증 전 |
| [../16-base_tables/design.md](../16-base_tables/design.md) | 인쇄 격자와 문자 ID 순서 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../16-base_tables/design.md](../16-base_tables/design.md) | 인쇄 격자와 문자 ID 순서 | 구현 완료·필수 검증 통과 | 연결 검증 전 |

## 상세 동작

1. 타입 표기 평가를 연기하고 표준 모듈, 자료형을 선언 순서로 가져온다. 불러오기 실패는 그대로 전달한다.
2. 함수를 정의한다. 입력을 읽거나 처리 결과를 공유 상태에 저장하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| identify-01 | 표제 뒤의 다섯 열과 다른 폭의 비트 표 | 안표로 분리하고 필요시 원문 근거를 유지한다. | 글자·인쇄선과 열 순서를 대조한다. |
| identify-02 | 경계 문장이 맞지 않는 비트 표 | 비트와 행을 임의로 합치지 않는다. | 오류 흐름과 이웃을 대조한다. |
