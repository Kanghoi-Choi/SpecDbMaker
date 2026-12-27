# base_sanitize.py 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 소스 파일
- 이름: `spec_parser.structure.base_sanitize`
- 구현 위치: [../../../../../../src/spec_parser/structure/base_sanitize.py](../../../../../../src/spec_parser/structure/base_sanitize.py)
- 역할: Sanitize Status Log Page의 바이트와 비트 표를 대조하고, 로그에서 쪽을 넘긴 같은 바이트의 안표를 잇는다.
- 직접 구현하는 범위: 타입 표기의 평가 연기, 표준 모듈·원문 자료형 참조와 함수 선언
- 하위가 담당하는 범위: 바깥 바이트의 인쇄 후보, 비트·상태값의 시작과 계속 및 병합 계보 구성

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경에서 가시 쪽 기준 포인트 좌표와 원문 순서를 사용한다.

## 참조 계약

[../../01-types/design.md](../../01-types/design.md)의 배치·셀·표·원문과 계보, [../16-base_tables/design.md](../16-base_tables/design.md)의 인쇄선 및 문자 배정 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 각 쪽의 배치 정보와 표·셀·문자 ID가 준비되어 있다.
- 정상 완료 시 보장: 인쇄선과 원문이 일치하는 경우의 격자와 연속한 안표를 제안한다.
- 실패 시 보장: 원본·외부 상태를 유지하고 불러오기 실패는 호출자에게 전달한다.
- 사용자 책임: 실패한 쪽과 제외 문자를 구분하고 병합 시 바깥 표와 각 안표의 참조 및 근거를 갱신한다.

## 공개 인터페이스

| 공개 이름 | 종류·역할 | 정의 위치·계약 | 공개 방식 |
| --- | --- | --- | --- |
| `sanitize_grids` | 표제를 반복하기 전후의 세 쪽에서 일치하는 인쇄 격자를 구한다. | [05-sanitize_grids/design.md](05-sanitize_grids/design.md) | 직접 정의 |
| `sanitize_children` | 연속된 바이트의 안표를 상태값부터 비트까지 차례로 연결한다. | [08-sanitize_children/design.md](08-sanitize_children/design.md) | 직접 정의 |
| `sanitize_info` | 바이트 36과 비트·상태값 표가 각각 끝나는 인쇄 경계를 대조한다. | [10-sanitize_info/design.md](10-sanitize_info/design.md) | 직접 정의 |
| `log_child` | 로그의 두 쪽에 걸친 한 바이트 설명 안에서 비트 또는 값 표 하나를 잇는다. | [11-log_child/design.md](11-log_child/design.md) | 직접 정의 |

## import·참조

| 가져오는 대상 | 원본·경로 | 가져오는 조건·시점 | 용도 |
| --- | --- | --- | --- |
| `from __future__ import annotations` | Python 표준 | 항상·컴파일 시 | 타입 평가를 연기한다. |
| `import hashlib` | Python 표준 | 항상·실행용 | 병합 식별자를 계산한다. |
| `import json` | Python 표준 | 항상·실행용 | 식별자 입력을 정규화한다. |
| `import re` | Python 표준 | 항상·실행용 | 원문 문자 ID를 확인한다. |
| `from dataclasses import replace` | Python 표준 | 항상·실행용 | 불변 칸과 표를 조립한다. |
| `from spec_parser.structure.base_tables import framed_chars, framed_tables, framed_values` | [../16-base_tables/design.md](../16-base_tables/design.md) | 항상·실행용 | 인쇄 경계·문자 중심·행 순서를 대조한다. |
| `from spec_parser.types import Cell, Char, Element, LayoutPage, Merge, TableCandidate, TableContent` | [../../01-types/design.md](../../01-types/design.md) | 항상·실행용 | 배치와 표 및 연결 자료를 사용한다. |

## 초기화·진입점

불러올 때 참조 대상을 준비하고 함수를 선언한다. 직접 실행해도 문서를 처리하지 않는다.

## 하위 설계

| 순서·이름 | 종류 | 역할 | 설계서 | 구현 위치 |
| --- | --- | --- | --- | --- |
| 01 `_status_chars` | 함수 | 표제 없는 한 행의 인쇄 범위와 원문 문자 순서를 대조한다. | [01-_status_chars/design.md](01-_status_chars/design.md) | [../../../../../../src/spec_parser/structure/base_sanitize.py](../../../../../../src/spec_parser/structure/base_sanitize.py) |
| 02 `_status_shape` | 함수 | 세 쪽의 바이트·비트·상태값 격자와 위아래 설명 칸을 대조한다. | [02-_status_shape/design.md](02-_status_shape/design.md) | [../../../../../../src/spec_parser/structure/base_sanitize.py](../../../../../../src/spec_parser/structure/base_sanitize.py) |
| 03 `_state_turn` | 함수 | 마지막 상태값이 다음 쪽으로 이어지는지 번호와 조건문으로 확인한다. | [03-_state_turn/design.md](03-_state_turn/design.md) | [../../../../../../src/spec_parser/structure/base_sanitize.py](../../../../../../src/spec_parser/structure/base_sanitize.py) |
| 04 `_status_columns` | 함수 | 각 쪽의 바이트·비트·상태값 및 설명 순서를 확인한다. | [04-_status_columns/design.md](04-_status_columns/design.md) | [../../../../../../src/spec_parser/structure/base_sanitize.py](../../../../../../src/spec_parser/structure/base_sanitize.py) |
| 05 `sanitize_grids` | 함수 | 표제를 반복하기 전후의 세 쪽에서 일치하는 인쇄 격자를 구한다. | [05-sanitize_grids/design.md](05-sanitize_grids/design.md) | [../../../../../../src/spec_parser/structure/base_sanitize.py](../../../../../../src/spec_parser/structure/base_sanitize.py) |
| 06 `_status_pair` | 함수 | 같은 설명을 구성하는 두 안표의 참조와 쪽별 근거를 확인한다. | [06-_status_pair/design.md](06-_status_pair/design.md) | [../../../../../../src/spec_parser/structure/base_sanitize.py](../../../../../../src/spec_parser/structure/base_sanitize.py) |
| 07 `_join_status` | 함수 | 상태 또는 비트의 두 조각을 문자 매핑과 계보를 유지해 잇는다. | [07-_join_status/design.md](07-_join_status/design.md) | [../../../../../../src/spec_parser/structure/base_sanitize.py](../../../../../../src/spec_parser/structure/base_sanitize.py) |
| 08 `sanitize_children` | 함수 | 연속된 바이트의 안표를 상태값부터 비트까지 차례로 연결한다. | [08-sanitize_children/design.md](08-sanitize_children/design.md) | [../../../../../../src/spec_parser/structure/base_sanitize.py](../../../../../../src/spec_parser/structure/base_sanitize.py) |
| 09 `_info_columns` | 함수 | 바이트 36과 비트·상태·참조의 순서와 각 설명의 끝 공백을 대조한다. | [09-_info_columns/design.md](09-_info_columns/design.md) | [../../../../../../src/spec_parser/structure/base_sanitize.py](../../../../../../src/spec_parser/structure/base_sanitize.py) |
| 10 `sanitize_info` | 함수 | 바이트 36과 비트·상태값 표가 각각 끝나는 인쇄 경계를 대조한다. | [10-sanitize_info/design.md](10-sanitize_info/design.md) | [../../../../../../src/spec_parser/structure/base_sanitize.py](../../../../../../src/spec_parser/structure/base_sanitize.py) |
| 11 `log_child` | 함수 | 로그의 두 쪽에 걸친 한 바이트 설명 안에서 비트 또는 값 표 하나를 잇는다. | [11-log_child/design.md](11-log_child/design.md) | [../../../../../../src/spec_parser/structure/base_sanitize.py](../../../../../../src/spec_parser/structure/base_sanitize.py) |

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
| sanitize-01 | 비트와 상태값이 다른 쪽에서 이어지는 03:02 | 번호·값에 맞는 행의 소속과 새 번호의 경계를 구분한다. | 각 쪽 열 순서·문자 소속·계보와 연결을 대조한다. |
| sanitize-02 | 비트 설명을 문단으로 쓴 판본·중간 쪽 소실·다른 번호 표제 | 격자와 연결을 제안하지 않는다. | 실패 경로와 원래 입력을 대조한다. |
| log-child | 두 쪽에 이어지는 상태·종류·사건 표 | 같은 바이트의 마지막 안표만 연결한다. | 번호·문장·공백과 참조 및 저장 계보를 확인한다. |
