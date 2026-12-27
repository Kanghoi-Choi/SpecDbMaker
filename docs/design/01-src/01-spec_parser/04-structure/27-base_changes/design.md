# base_changes.py 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 소스 파일
- 이름: `spec_parser.structure.base_changes`
- 구현 위치: [../../../../../../src/spec_parser/structure/base_changes.py](../../../../../../src/spec_parser/structure/base_changes.py)
- 역할: 두 열의 명칭과 인용이 있는 설명의 실제 위치를 확인한다.
- 직접 구현하는 범위: 타입 표기의 평가 연기, 표준 모듈·원문 자료형 참조와 함수 선언
- 하위가 담당하는 범위: 표제·상위 칸·비트 및 바이트, 값 표와 변경 막대 간격의 대조

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경에서 가시 쪽 기준 포인트 좌표와 원문 순서를 사용한다.

## 참조 계약

[../../01-types/design.md](../../01-types/design.md)의 원문 쪽과 문자·표시 근거를 따른다.

## 사용 조건과 보장

- 사용 전 조건: 같은 표제의 칸과 중첩 소속이 정해졌다.
- 정상 완료 시 보장: 명칭에 맞는 변경 인용과 아래 값 표 앞의 문단 간격만 허용한다.
- 실패 시 보장: 원본·외부 상태를 유지하고 불러오기 실패는 호출자에게 전달한다.
- 사용자 책임: 호출자가 두 인용 문자의 실제 근거와 변경 획, 해당 쪽의 나머지 영역을 검증한다.

## 공개 인터페이스

| 공개 이름 | 종류·역할 | 정의 위치·계약 | 공개 방식 |
| --- | --- | --- | --- |
| `change_label` | 직접 인용이 있는 칸의 표제·위치와 안표의 행 수 및 명칭을 대조한다. | [02-change_label/design.md](02-change_label/design.md) | 직접 정의 |
| `value_interval` | 인용과 그 아래 값 표 머리 사이의 실제 간격을 확인한다. | [03-value_interval/design.md](03-value_interval/design.md) | 직접 정의 |

## import·참조

| 가져오는 대상 | 원본·경로 | 가져오는 조건·시점 | 용도 |
| --- | --- | --- | --- |
| `from __future__ import annotations` | Python 표준 | 항상·컴파일 시 | 타입 평가를 연기한다. |
| `import re` | Python 표준 | 항상·실행용 | 번호 표제와 확인할 대상을 구분한다. |
| `from spec_parser.types import Box, Fragment, LayoutPage` | [../../01-types/design.md](../../01-types/design.md) | 항상·실행용 | 셀과 변경 표시의 경계 및 본문 글자를 나타낸다. |

## 초기화·진입점

불러올 때 참조 대상을 준비하고 함수를 선언한다. 직접 실행해도 문서를 처리하지 않는다.

## 하위 설계

| 순서·이름 | 종류 | 역할 | 설계서 | 구현 위치 |
| --- | --- | --- | --- | --- |
| 01 `_inner_label` | 함수 | 두 열짜리 안표에서 값·비트 항목의 명칭을 확인한다. | [01-_inner_label/design.md](01-_inner_label/design.md) | [../../../../../../src/spec_parser/structure/base_changes.py](../../../../../../src/spec_parser/structure/base_changes.py) |
| 02 `change_label` | 함수 | 직접 인용이 있는 칸의 표제·위치와 안표의 행 수 및 명칭을 대조한다. | [02-change_label/design.md](02-change_label/design.md) | [../../../../../../src/spec_parser/structure/base_changes.py](../../../../../../src/spec_parser/structure/base_changes.py) |
| 03 `value_interval` | 함수 | 인용과 그 아래 값 표 머리 사이의 실제 간격을 확인한다. | [03-value_interval/design.md](03-value_interval/design.md) | [../../../../../../src/spec_parser/structure/base_changes.py](../../../../../../src/spec_parser/structure/base_changes.py) |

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
| labels | 안표를 포함하는 칸 또는 안표의 명칭과 비트·바이트 번호 | 표제와 칸이 모두 일치할 때만 검사한다. | 부모와 안쪽 표제, 칸의 행·열을 바꾸어 대조한다. |
| negative | 값 표의 위치나 간격이 다른 경우 | 원래 판정을 유지한다. | 표 바로 위의 글자와 겹친 선을 대조한다. |
