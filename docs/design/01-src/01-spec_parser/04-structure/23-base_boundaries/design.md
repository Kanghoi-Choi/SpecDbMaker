# base_boundaries.py 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 소스 파일
- 이름: `spec_parser.structure.base_boundaries`
- 구현 위치: [../../../../../../src/spec_parser/structure/base_boundaries.py](../../../../../../src/spec_parser/structure/base_boundaries.py)
- 역할: 인접한 두 쪽에 걸친 필드의 순서 및 실제 열 위치를 대조한다.
- 직접 구현하는 범위: 타입 표기의 평가 연기, 표준 모듈·원문 자료형 참조와 함수 선언
- 하위가 담당하는 범위: 레지스터의 비트·단위와 다섯 세로선 및 표제 대조

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경에서 가시 쪽 기준 포인트 좌표와 원문 순서를 사용한다.

## 참조 계약

[../../01-types/design.md](../../01-types/design.md)의 요소와 표 내용, 물리 쪽 배치와 원문 근거를 사용한다.

## 사용 조건과 보장

- 사용 전 조건: 쪽 순서와 양쪽 표, 실제 글자와 선 자료를 준비했다.
- 정상 완료 시 보장: 정확한 열과 안표 및 필드의 연속을 확인할 때만 연결 조건을 충족한다.
- 실패 시 보장: 원본·외부 상태를 유지하고 불러오기 실패는 호출자에게 전달한다.
- 사용자 책임: 대상 규격, 제외 범위와 페이지별 실패, 앞뒤 표제와 다른 쪽 연결을 확인한다.

## 공개 인터페이스

| 공개 이름 | 종류·역할 | 정의 위치·계약 | 공개 방식 |
| --- | --- | --- | --- |
| `register_bits` | 앞쪽 머리 뒤에 다음 쪽의 무제 필드와 단위 표가 이어지는지 대조한다. | [03-register_bits/design.md](03-register_bits/design.md) | 직접 정의 |
| `segment_start` | 구간 6에만 세로로 인쇄한 표시를 보존하며 앞쪽의 첫 열을 다음 쪽 공통 너비에 맞춘다. | [05-segment_start/design.md](05-segment_start/design.md) | 직접 정의 |

## import·참조

| 가져오는 대상 | 원본·경로 | 가져오는 조건·시점 | 용도 |
| --- | --- | --- | --- |
| `from __future__ import annotations` | Python 표준 | 항상·컴파일 시 | 타입 평가를 연기한다. |
| `import re` | Python 표준 | 항상·실행용 | 레지스터 표제의 번호와 항목 도입부를 확인한다. |
| `from dataclasses import replace` | Python 표준 | 항상·실행용 | 구간 표의 같은 칸을 공통 열 너비로 나타낸다. |
| `from spec_parser.types import Element, LayoutPage, TableContent` | [../../01-types/design.md](../../01-types/design.md) | 항상·실행용 | 쪽과 표 및 필드의 내용을 표현한다. |

## 초기화·진입점

불러올 때 참조 대상을 준비하고 함수를 선언한다. 직접 실행해도 문서를 처리하지 않는다.

## 하위 설계

| 순서·이름 | 종류 | 역할 | 설계서 | 구현 위치 |
| --- | --- | --- | --- | --- |
| 01 `_register_lines` | 함수 | 네 열을 이루는 다섯 세로선의 실제 두께와 중심을 계산한다. | [01-_register_lines/design.md](01-_register_lines/design.md) | [../../../../../../src/spec_parser/structure/base_boundaries.py](../../../../../../src/spec_parser/structure/base_boundaries.py) |
| 02 `_register_rows` | 함수 | 두 레지스터의 비트·읽기 유형·초기값·설명 및 단위값의 순서를 대조한다. | [02-_register_rows/design.md](02-_register_rows/design.md) | [../../../../../../src/spec_parser/structure/base_boundaries.py](../../../../../../src/spec_parser/structure/base_boundaries.py) |
| 03 `register_bits` | 함수 | 앞쪽 머리 뒤에 다음 쪽의 무제 필드와 단위 표가 이어지는지 대조한다. | [03-register_bits/design.md](03-register_bits/design.md) | [../../../../../../src/spec_parser/structure/base_boundaries.py](../../../../../../src/spec_parser/structure/base_boundaries.py) |
| 04 `_segment_rows` | 함수 | 자가 시험 예시의 구간 번호와 각 칸의 폭 및 세로 표식의 방향을 확인한다. | [04-_segment_rows/design.md](04-_segment_rows/design.md) | [../../../../../../src/spec_parser/structure/base_boundaries.py](../../../../../../src/spec_parser/structure/base_boundaries.py) |
| 05 `segment_start` | 함수 | 구간 6에만 세로로 인쇄한 표시를 보존하며 앞쪽의 첫 열을 다음 쪽 공통 너비에 맞춘다. | [05-segment_start/design.md](05-segment_start/design.md) | [../../../../../../src/spec_parser/structure/base_boundaries.py](../../../../../../src/spec_parser/structure/base_boundaries.py) |

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../01-types/design.md](../../01-types/design.md) | 원문 순서와 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../01-types/design.md](../../01-types/design.md) | 배치 입력과 후보 | 구현 완료·필수 검증 통과 | 연결 검증 전 |

## 상세 동작

1. 타입 표기 평가를 연기하고 표준 모듈, 자료형을 선언 순서로 가져온다. 불러오기 실패는 그대로 전달한다.
2. 함수를 정의한다. 입력을 읽거나 처리 결과를 공유 상태에 저장하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| offset | 같은 레지스터의 읽기 전용 비트와 단위 표 | 네 열의 한 표로 이어진다. | 각 비트의 설명과 안표의 단위를 확인한다. |
| different | 이웃 레지스터나 다른 단위의 안표 | 거짓이다. | 독립 제목과 열 위치를 대조한다. |
