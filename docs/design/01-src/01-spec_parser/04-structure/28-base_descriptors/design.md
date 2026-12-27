# base_descriptors.py 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 소스 파일
- 이름: `spec_parser.structure.base_descriptors`
- 구현 위치: [../../../../../../src/spec_parser/structure/base_descriptors.py](../../../../../../src/spec_parser/structure/base_descriptors.py)
- 역할: Identify의 네임스페이스 식별 기술자에서 바깥 두 열과 안쪽 세 열의 관계를 확인한다.
- 직접 구현하는 범위: 타입 표기의 평가 연기, 표준 모듈·원문 자료형 참조와 함수 선언
- 하위가 담당하는 범위: 원래 셀과 인쇄 격자 및 공백의 대조, 식별자 형식과 쪽 경계의 판정 및 안표의 연결

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경에서 가시 쪽 기준 포인트 좌표와 원문 순서를 사용한다.

## 참조 계약

[../../01-types/design.md](../../01-types/design.md)의 문자와 쪽, 격자와 셀, 병합 계보 및 내용 요소의 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 검출된 후보와 각 쪽의 원본 인쇄선 및 절·쪽의 제외 문자가 주어진다.
- 정상 완료 시 보장: 기술자의 같은 설명에 들어 있는 값·길이·정의와 직접 바이트 필드의 소속을 구분한다.
- 실패 시 보장: 원본·외부 상태를 유지하고 불러오기 실패는 호출자에게 전달한다.
- 사용자 책임: 외부 연결 조건이 맞을 때 바깥 표와 안표를 함께 연결하고 한쪽만 바뀌지 않도록 한다.

## 공개 인터페이스

| 공개 이름 | 종류·역할 | 정의 위치·계약 | 공개 방식 |
| --- | --- | --- | --- |
| `descriptor_page` | 한 쪽에서 완결된 바이트와 값 표를 분리한 쪽을 돌려준다. | [04-descriptor_page/design.md](04-descriptor_page/design.md) | 직접 정의 |
| `descriptor_pair` | 두 쪽의 3h와 4h가 실제로 이어지는 식별 기술자 격자 쌍을 구한다. | [05-descriptor_pair/design.md](05-descriptor_pair/design.md) | 직접 정의 |
| `descriptor_child` | 두 쪽의 값 표를 원래 순서와 병합 계보를 가진 안표로 연결한다. | [06-descriptor_child/design.md](06-descriptor_child/design.md) | 직접 정의 |

## import·참조

| 가져오는 대상 | 원본·경로 | 가져오는 조건·시점 | 용도 |
| --- | --- | --- | --- |
| `from __future__ import annotations` | Python 표준 | 항상·컴파일 시 | 타입 평가를 연기한다. |
| `import hashlib` | Python 표준 | 항상·실행용 | 두 원래 요소 ID에 대응하는 병합 ID를 구한다. |
| `import json` | Python 표준 | 항상·실행용 | 문서와 두 원본 ID를 순서가 일정한 형식으로 직렬화한다. |
| `import re` | Python 표준 | 항상·실행용 | 식별자 설명 끝의 그림 인용을 대조한다. |
| `from dataclasses import replace` | Python 표준 | 항상·실행용 | 입력을 바꾸지 않고 수정한 쪽·셀·표를 구성한다. |
| `from spec_parser.structure.base_tables import framed_chars, framed_tables, framed_values` | [../16-base_tables/design.md](../16-base_tables/design.md) | 항상·실행용 | 표제와 인쇄선·문자 순서를 확인해 칸별 직접 원문을 구한다. |
| `from spec_parser.types import Char, Element, LayoutPage, Merge, TableCandidate, TableContent` | [../../01-types/design.md](../../01-types/design.md) | 항상·실행용 | 배치와 표 및 병합 이력을 표현한다. |

## 초기화·진입점

불러올 때 참조 대상을 준비하고 함수를 선언한다. 직접 실행해도 문서를 처리하지 않는다.

## 하위 설계

| 순서·이름 | 종류 | 역할 | 설계서 | 구현 위치 |
| --- | --- | --- | --- | --- |
| 01 `_nid_values` | 함수 | 길이 열과 식별자별 정의를 대조해 4h의 역할을 구별한다. | [01-_nid_values/design.md](01-_nid_values/design.md) | [../../../../../../src/spec_parser/structure/base_descriptors.py](../../../../../../src/spec_parser/structure/base_descriptors.py) |
| 02 `_nid_rows` | 함수 | 종류별 값 표와 직접 바이트 설명의 문자 순서와 공백을 대조한다. | [02-_nid_rows/design.md](02-_nid_rows/design.md) | [../../../../../../src/spec_parser/structure/base_descriptors.py](../../../../../../src/spec_parser/structure/base_descriptors.py) |
| 03 `_nid_grids` | 함수 | 인쇄한 격자와 표제를 대조하여 같은 00 설명에 속한 두 표를 구한다. | [03-_nid_grids/design.md](03-_nid_grids/design.md) | [../../../../../../src/spec_parser/structure/base_descriptors.py](../../../../../../src/spec_parser/structure/base_descriptors.py) |
| 04 `descriptor_page` | 함수 | 한 쪽에서 완결된 바이트와 값 표를 분리한 쪽을 돌려준다. | [04-descriptor_page/design.md](04-descriptor_page/design.md) | [../../../../../../src/spec_parser/structure/base_descriptors.py](../../../../../../src/spec_parser/structure/base_descriptors.py) |
| 05 `descriptor_pair` | 함수 | 두 쪽의 3h와 4h가 실제로 이어지는 식별 기술자 격자 쌍을 구한다. | [05-descriptor_pair/design.md](05-descriptor_pair/design.md) | [../../../../../../src/spec_parser/structure/base_descriptors.py](../../../../../../src/spec_parser/structure/base_descriptors.py) |
| 06 `descriptor_child` | 함수 | 두 쪽의 값 표를 원래 순서와 병합 계보를 가진 안표로 연결한다. | [06-descriptor_child/design.md](06-descriptor_child/design.md) | [../../../../../../src/spec_parser/structure/base_descriptors.py](../../../../../../src/spec_parser/structure/base_descriptors.py) |
| 07 `_nid_children` | 함수 | 각 쪽 자식 표의 열과 값·원문·절 및 머리를 확인한다. | [07-_nid_children/design.md](07-_nid_children/design.md) | [../../../../../../src/spec_parser/structure/base_descriptors.py](../../../../../../src/spec_parser/structure/base_descriptors.py) |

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
| nid-grid | 하나로 검출된 바이트·식별자 표 | 5행 2열과 6행 또는 7행 3열 | 4h·5h의 구별, 예약 행과 0.48포인트 공백을 대조한다. |
| nid-cross | 두 쪽에서 3h 다음에 4h가 이어지는 안표 | 한 바이트의 종류별 값 표로 병합 | 다른 쪽·열·식별자 및 별도 인용을 거절하는지 대조한다. |
