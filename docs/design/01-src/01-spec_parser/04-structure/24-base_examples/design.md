# base_examples.py 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 소스 파일
- 이름: `spec_parser.structure.base_examples`
- 구현 위치: [../../../../../../src/spec_parser/structure/base_examples.py](../../../../../../src/spec_parser/structure/base_examples.py)
- 역할: 예시의 범위 식별자와 상태 설명이 가지는 안표를 구분한다.
- 직접 구현하는 범위: 타입 표기의 평가 연기, 표준 모듈·원문 자료형 참조와 함수 선언
- 하위가 담당하는 범위: 표제 줄과 개별 주소·길이·바깥 공백을 격자에 대응

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경에서 가시 쪽 기준 포인트 좌표와 원문 순서를 사용한다.

## 참조 계약

[../../01-types/design.md](../../01-types/design.md)의 배치·글자·표 후보 및 [../16-base_tables/design.md](../16-base_tables/design.md)의 실제 인쇄 접점 판정에 따른다.

## 사용 조건과 보장

- 사용 전 조건: 순서를 보존한 쪽과 제외 문자 ID가 준비됐다.
- 정상 완료 시 보장: 원문에서 대응한 상태 예시의 검출 후보만 바뀐다.
- 실패 시 보장: 원본·외부 상태를 유지하고 불러오기 실패는 호출자에게 전달한다.
- 사용자 책임: 같은 표제와 본문·절의 실제 쪽 연결 및 이웃 문단을 확인한다.

## 공개 인터페이스

| 공개 이름 | 종류·역할 | 정의 위치·계약 | 공개 방식 |
| --- | --- | --- | --- |
| `lba_examples` | LBA 예시의 값 칸과 설명을 실제 인쇄 구획대로 나눈다. | [06-lba_examples/design.md](06-lba_examples/design.md) | 직접 정의 |

## import·참조

| 가져오는 대상 | 원본·경로 | 가져오는 조건·시점 | 용도 |
| --- | --- | --- | --- |
| `from __future__ import annotations` | Python 표준 | 항상·컴파일 시 | 타입 평가를 연기한다. |
| `import re` | Python 표준 | 항상·실행용 | 표제 번호와 내부 참조를 구별한다. |
| `from dataclasses import replace` | Python 표준 | 항상·실행용 | 후보를 바꾼 새 배치를 만든다. |
| `from spec_parser.structure.base_tables import framed_tables, framed_values` | [../16-base_tables/design.md](../16-base_tables/design.md) | 항상·실행용 | 인쇄선과 각 칸에 실제로 속한 문자를 구한다. |
| `from spec_parser.types import Char, LayoutPage, Line, TableCandidate` | [../../01-types/design.md](../../01-types/design.md) | 항상·실행용 | 글자와 쪽의 각 줄과 표를 나타낸다. |

## 초기화·진입점

불러올 때 참조 대상을 준비하고 함수를 선언한다. 직접 실행해도 문서를 처리하지 않는다.

## 하위 설계

| 순서·이름 | 종류 | 역할 | 설계서 | 구현 위치 |
| --- | --- | --- | --- | --- |
| 01 `_range_title` | 함수 | 예시의 표제 한 줄 또는 두 줄에서 실제 번호와 내부 인용을 구분한다. | [01-_range_title/design.md](01-_range_title/design.md) | [../../../../../../src/spec_parser/structure/base_examples.py](../../../../../../src/spec_parser/structure/base_examples.py) |
| 02 `_range_chars` | 함수 | 표제와 본문 전체에서 원문 ID·방향과 제외 범위를 확인한다. | [02-_range_chars/design.md](02-_range_chars/design.md) | [../../../../../../src/spec_parser/structure/base_examples.py](../../../../../../src/spec_parser/structure/base_examples.py) |
| 03 `_range_layout` | 함수 | 세 열의 바깥 칸과 두 열의 안표마다 남은 좌우의 검출 조각을 대조한다. | [03-_range_layout/design.md](03-_range_layout/design.md) | [../../../../../../src/spec_parser/structure/base_examples.py](../../../../../../src/spec_parser/structure/base_examples.py) |
| 04 `_range_values` | 함수 | 예시별 바이트·주소·길이·값의 대응을 확인한다. | [04-_range_values/design.md](04-_range_values/design.md) | [../../../../../../src/spec_parser/structure/base_examples.py](../../../../../../src/spec_parser/structure/base_examples.py) |
| 05 `_range_spaces` | 함수 | 안표 뒤의 작은 공백이 바깥 값 칸에 직접 속하는지 확인한다. | [05-_range_spaces/design.md](05-_range_spaces/design.md) | [../../../../../../src/spec_parser/structure/base_examples.py](../../../../../../src/spec_parser/structure/base_examples.py) |
| 06 `lba_examples` | 함수 | LBA 예시의 값 칸과 설명을 실제 인쇄 구획대로 나눈다. | [06-lba_examples/design.md](06-lba_examples/design.md) | [../../../../../../src/spec_parser/structure/base_examples.py](../../../../../../src/spec_parser/structure/base_examples.py) |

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
| range | 두 줄의 표제와 여러 값 안표 | 각 값 열이 참조하는 안표를 구분한다. | 각 표의 실제 열과 값·원문 ID를 비교한다. |
| reject | 값이나 공백이 빠진 예시 | 원래 격자를 남긴다. | 다른 표제와 이웃 예시의 불변성을 확인한다. |
