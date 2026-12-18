# grid.py 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 소스 파일
- 이름: `grid.py` (`spec_parser.structure.grid`)
- 구현 위치: [../../../../../../src/spec_parser/structure/grid.py](../../../../../../src/spec_parser/structure/grid.py)
- 역할: 배치와 문서 구성에서 공유하는 표 칸 경계의 원문 근거를 제공한다.
- 직접 구현하는 범위: 자료형 import와 함수 선언
- 하위가 담당하는 범위: 한 칸에 대응하는 독립된 테두리 검사

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경과 가시 페이지의 포인트 좌표계를 사용한다.

## 참조 계약

- [../../01-types/02-box/design.md](../../01-types/02-box/design.md)의 좌표 순서를 사용한다.
- [../../01-types/06-edge/design.md](../../01-types/06-edge/design.md)의 선 방향과 위치를 사용한다.

## 사용 조건과 보장

- 사용 전 조건: 프로젝트 소스와 자료형 모듈을 불러올 수 있어야 한다.
- 정상 완료 시 보장: 좌표 검사 함수를 가져올 수 있으며 파일을 읽거나 판독 결과를 바꾸지 않는다.
- 실패 시 보장: import 실패를 호출자에게 전달한다. 외부 상태를 변경하지 않는다.
- 호출자 책임: 행과 열 경계 및 글자 배정, 지적 생성과 검토 상태는 호출자가 처리한다.

## 공개 인터페이스

| 공개 이름 | 종류·역할 | 정의 위치·계약 | 공개 방식 |
| --- | --- | --- | --- |
| `cell_frame` | 격자와 일치하는 실제 선의 사각형을 확인하는 함수 | [01-cell_frame/design.md](01-cell_frame/design.md) | 모듈에서 직접 정의하며 패키지 진입점에서는 재공개하지 않는다. |

## import·참조

| 가져오는 대상 | 원본·경로 | 가져오는 조건·시점 | 용도 |
| --- | --- | --- | --- |
| annotations | Python 표준 `__future__` | 항상·컴파일 시 | 타입 표기 평가 연기 |
| Box, Edge | [../../01-types/design.md](../../01-types/design.md) | 항상·실행용 | 원문 좌표와 선의 방향·구간 |

`from __future__ import annotations`, `from spec_parser.types import Box, Edge` 순으로 가져온다. 자료형 정의가 없으면 import에 실패한다.

## 초기화·진입점

import하면 자료형을 참조하고 함수를 선언한다. 단독 실행에 따른 추가 처리는 없으며 반복 import는 Python 모듈 캐시를 따른다.

## 하위 설계

| 대상 | 종류 | 역할 | 설계 | 구현 위치 |
| --- | --- | --- | --- | --- |
| 01 `spec_parser.structure.grid.cell_frame` | 함수 | 독립된 원문 테두리 좌표 확인 | [01-cell_frame/design.md](01-cell_frame/design.md) | [../../../../../../src/spec_parser/structure/grid.py](../../../../../../src/spec_parser/structure/grid.py) |

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../01-types/design.md](../../01-types/design.md) | Box·Edge의 좌표와 선 | 계약·선언 | 구현 착수 전 |

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| grid-import | 새 프로세스와 두 번째 import | 외부 자원 접근 없이 같은 함수를 제공 | import와 순환 의존, 실제 선언과 하위 문서 링크를 확인한다. |
| grid-call | 배치와 문서 구성에서 같은 칸을 확인 | 같은 경계 근거 | 양쪽 호출과 원문 선의 좌표를 비교한다. |
