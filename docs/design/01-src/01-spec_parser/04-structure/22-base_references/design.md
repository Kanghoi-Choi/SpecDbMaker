# base_references.py 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 소스 파일
- 이름: `spec_parser.structure.base_references`
- 구현 위치: [../../../../../../src/spec_parser/structure/base_references.py](../../../../../../src/spec_parser/structure/base_references.py)
- 역할: 앞 문장이 참조한 Figure 번호와 실제 표제를 구분한다.
- 직접 구현하는 범위: 타입 표기의 평가 연기, 표준 모듈·원문 자료형 참조와 함수 선언
- 하위가 담당하는 범위: 같은 쪽의 인용 문장과 두 쪽의 Host Metadata 문단 대조

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경에서 가시 쪽 기준 포인트 좌표와 원문 순서를 사용한다.

## 참조 계약

[../../01-types/design.md](../../01-types/design.md)의 쪽, 한 줄과 실제 문자 근거를 따른다.

## 사용 조건과 보장

- 사용 전 조건: 앞뒤 줄 또는 이웃 두 쪽을 원래 순서대로 준비했다.
- 정상 완료 시 보장: 본문 인용을 구분하고 실제 표제의 문자 근거는 보존한다.
- 실패 시 보장: 원본·외부 상태를 유지하고 불러오기 실패는 호출자에게 전달한다.
- 사용자 책임: 표제 후보의 다른 소속과 문단을 연결할 수 있는 배치 및 절을 확인한다.

## 공개 인터페이스

| 공개 이름 | 종류·역할 | 정의 위치·계약 | 공개 방식 |
| --- | --- | --- | --- |
| `body_reference` | 목록과 일반 본문에서 한 문장의 도중에 시작한 Figure 인용을 대조한다. | [03-body_reference/design.md](03-body_reference/design.md) | 직접 정의 |
| `metadata_lines` | 두 쪽에 나뉜 Host Metadata 문단의 인용과 이어지는 실제 표제를 구분한다. | [04-metadata_lines/design.md](04-metadata_lines/design.md) | 직접 정의 |
| `event_tail` | 초기화 목록의 마지막 알림 요청과 다음 문단의 시작을 대조한다. | [05-event_tail/design.md](05-event_tail/design.md) | 직접 정의 |
| `marked_item` | 목록의 주 문장과 들여 쓴 줄에서 같은 번호가 두 번 인쇄된 인용의 문자를 찾는다. | [06-marked_item/design.md](06-marked_item/design.md) | 직접 정의 |

## import·참조

| 가져오는 대상 | 원본·경로 | 가져오는 조건·시점 | 용도 |
| --- | --- | --- | --- |
| `from __future__ import annotations` | Python 표준 | 항상·컴파일 시 | 타입 평가를 연기한다. |
| `import re` | Python 표준 | 항상·실행용 | 줄의 Figure 번호와 원문 ID를 구분한다. |
| `from spec_parser.types import Char, LayoutPage, Line` | [../../01-types/design.md](../../01-types/design.md) | 항상·실행용 | 쪽 배치와 문장의 원문 줄 및 실제 문자를 표현한다. |

## 초기화·진입점

불러올 때 참조 대상을 준비하고 함수를 선언한다. 직접 실행해도 문서를 처리하지 않는다.

## 하위 설계

| 순서·이름 | 종류 | 역할 | 설계서 | 구현 위치 |
| --- | --- | --- | --- | --- |
| 01 `_source_lines` | 함수 | 호출자가 고른 한 쪽 안의 줄들이 실제 문자와 같은 순서로 이어지는지 대조한다. | [01-_source_lines/design.md](01-_source_lines/design.md) | [../../../../../../src/spec_parser/structure/base_references.py](../../../../../../src/spec_parser/structure/base_references.py) |
| 02 `_reference_words` | 함수 | 줄 끝의 열린 참조와 다음 줄 Figure 번호 뒤의 실제 구문을 확인한다. | [02-_reference_words/design.md](02-_reference_words/design.md) | [../../../../../../src/spec_parser/structure/base_references.py](../../../../../../src/spec_parser/structure/base_references.py) |
| 03 `body_reference` | 함수 | 목록과 일반 본문에서 한 문장의 도중에 시작한 Figure 인용을 대조한다. | [03-body_reference/design.md](03-body_reference/design.md) | [../../../../../../src/spec_parser/structure/base_references.py](../../../../../../src/spec_parser/structure/base_references.py) |
| 04 `metadata_lines` | 함수 | 두 쪽에 나뉜 Host Metadata 문단의 인용과 이어지는 실제 표제를 구분한다. | [04-metadata_lines/design.md](04-metadata_lines/design.md) | [../../../../../../src/spec_parser/structure/base_references.py](../../../../../../src/spec_parser/structure/base_references.py) |
| 05 `event_tail` | 함수 | 초기화 목록의 마지막 알림 요청과 다음 문단의 시작을 대조한다. | [05-event_tail/design.md](05-event_tail/design.md) | [../../../../../../src/spec_parser/structure/base_references.py](../../../../../../src/spec_parser/structure/base_references.py) |
| 06 `marked_item` | 함수 | 목록의 주 문장과 들여 쓴 줄에서 같은 번호가 두 번 인쇄된 인용의 문자를 찾는다. | [06-marked_item/design.md](06-marked_item/design.md) | [../../../../../../src/spec_parser/structure/base_references.py](../../../../../../src/spec_parser/structure/base_references.py) |
| 07 `_buffer_reply` | 함수 | 호스트 메모리 버퍼의 응답 항목에서 첫 줄에 시작한 인용과 다음 줄의 관계를 확인한다. | [07-_buffer_reply/design.md](07-_buffer_reply/design.md) | [../../../../../../src/spec_parser/structure/base_references.py](../../../../../../src/spec_parser/structure/base_references.py) |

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
| reference | 괄호 안에서 시작한 Figure 참조와 목록 항목 | 독립 표제와 구분된다. | 글꼴과 들여쓰기 및 문자 ID 순서를 확인한다. |
| metadata | 첫 줄 인용 뒤 같은 번호의 별도 표제 | 실제 표제와 인용을 각각 보존한다. | 같은 절에서 문단이 연결되는지와 다른 번호·끼어든 글자 반례를 확인한다. |
