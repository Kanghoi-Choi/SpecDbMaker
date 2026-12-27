# base_support.py 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 소스 파일
- 이름: `spec_parser.structure.base_support`
- 구현 위치: [../../../../../../src/spec_parser/structure/base_support.py](../../../../../../src/spec_parser/structure/base_support.py)
- 역할: Controller Support Requirements의 세 하위 열과 위첨자, 표제와 표 사이의 관계를 확인한다.
- 직접 구현하는 범위: 타입 표기의 평가 연기, 표준 모듈·원문 자료형 참조와 함수 선언
- 하위가 담당하는 범위: 실제 인쇄한 표제, 지원 구분 및 주석과 명령 열을 대조

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경에서 가시 쪽 기준 포인트 좌표와 원문 순서를 사용한다.

## 참조 계약

[../../01-types/design.md](../../01-types/design.md)의 기존 줄과 셀의 글자·원문 조각 및 표의 소속과 위치를 따른다.

## 사용 조건과 보장

- 사용 전 조건: 인쇄된 표와 판단할 두 행, 같은 쪽의 원문과 편집하지 않은 획이 준비됐다.
- 정상 완료 시 보장: 표제 배경과 열 머리 및 두 표의 구분을 독립적으로 확인한다.
- 실패 시 보장: 원본·외부 상태를 유지하고 불러오기 실패는 호출자에게 전달한다.
- 사용자 책임: 직접 글자와 위치는 보존하고 하위 표와 다른 형식은 변경하지 않는다.

## 공개 인터페이스

| 공개 이름 | 종류·역할 | 정의 위치·계약 | 공개 방식 |
| --- | --- | --- | --- |
| `support_frame` | 표제의 인쇄 폭과 위치가 맞는 두 사각형을 확인한다. | [01-support_frame/design.md](01-support_frame/design.md) | 직접 정의 |
| `support_header` | 지원 구분 위첨자와 명령 이름 및 원문 순서를 확인한다. | [03-support_header/design.md](03-support_header/design.md) | 직접 정의 |
| `separate_support` | 연속 번호의 서로 다른 두 지원 표와 그 끝의 주석을 확인한다. | [04-separate_support/design.md](04-separate_support/design.md) | 직접 정의 |

## import·참조

| 가져오는 대상 | 원본·경로 | 가져오는 조건·시점 | 용도 |
| --- | --- | --- | --- |
| `from __future__ import annotations` | Python 표준 | 항상·컴파일 시 | 타입 평가를 연기한다. |
| `import re` | Python 표준 | 항상·실행용 | 표제 번호와 원문 문자 ID를 구분한다. |
| `from spec_parser.types import Box, Cell, Char, Edge, Element, LayoutPage, Line` | [../../01-types/design.md](../../01-types/design.md) | 항상·실행용 | 원문·지원 표의 병합 위치와 표제 및 도형을 나타낸다. |

## 초기화·진입점

불러올 때 참조 대상을 준비하고 함수를 선언한다. 직접 실행해도 문서를 처리하지 않는다.

## 하위 설계

| 순서·이름 | 종류 | 역할 | 설계서 | 구현 위치 |
| --- | --- | --- | --- | --- |
| 01 `support_frame` | 함수 | 표제의 인쇄 폭과 위치가 맞는 두 사각형을 확인한다. | [01-support_frame/design.md](01-support_frame/design.md) | [../../../../../../src/spec_parser/structure/base_support.py](../../../../../../src/spec_parser/structure/base_support.py) |
| 02 `_support_labels` | 함수 | 양옆의 세로 병합과 세 열의 지원 머리를 대조한다. | [02-_support_labels/design.md](02-_support_labels/design.md) | [../../../../../../src/spec_parser/structure/base_support.py](../../../../../../src/spec_parser/structure/base_support.py) |
| 03 `support_header` | 함수 | 지원 구분 위첨자와 명령 이름 및 원문 순서를 확인한다. | [03-support_header/design.md](03-support_header/design.md) | [../../../../../../src/spec_parser/structure/base_support.py](../../../../../../src/spec_parser/structure/base_support.py) |
| 04 `separate_support` | 함수 | 연속 번호의 서로 다른 두 지원 표와 그 끝의 주석을 확인한다. | [04-separate_support/design.md](04-separate_support/design.md) | [../../../../../../src/spec_parser/structure/base_support.py](../../../../../../src/spec_parser/structure/base_support.py) |
| 05 `_support_edges` | 함수 | 원본 표제의 여덟 획과 후보에 남은 가로·세로선을 대조한다. | [05-_support_edges/design.md](05-_support_edges/design.md) | [../../../../../../src/spec_parser/structure/base_support.py](../../../../../../src/spec_parser/structure/base_support.py) |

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
| heading | 지원 구분과 실제 명령, 아랫머리 | 두 층의 머리와 명령 목록을 구분한다. | 배경·위첨자·7Fh 병합과 주석을 확인한다. |
| other | 별개 표제나 다른 복합 머리 | 미적용 | 구판과 다른 명령 표에서 기존 판독의 불변성을 확인한다. |
