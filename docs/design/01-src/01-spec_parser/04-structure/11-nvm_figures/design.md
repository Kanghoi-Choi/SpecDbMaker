# nvm_figures.py 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 소스 파일
- 이름: `nvm_figures.py` (`spec_parser.structure.nvm_figures`)
- 구현 위치: [../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../src/spec_parser/structure/nvm_figures.py)
- 역할: NVM 명령 집합의 도해에 속하는 인쇄 범위를 판별한다.
- 직접 구현하는 범위: 표준 라이브러리와 원문 자료형 import 및 판독 함수 선언
- 하위가 담당하는 범위: 원문 위치와 글자의 연결, 경계와 쓰기 구간 및 표식 대조

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경과 가시 쪽의 포인트 좌표계를 적용한다.

## 참조 계약

- [../../01-types/design.md](../../01-types/design.md)의 원문 조각·위치·문자·줄·그림 선과 쪽 배치를 사용한다.

## 사용 조건과 보장

- 사용 전 조건: 해당 문서의 배치와 원래 그림 후보를 읽을 수 있어야 한다.
- 정상 완료 시 보장: 원문 좌표로 그림 외곽을 구하는 함수를 제공한다.
- 실패 시 보장: import 실패를 호출자에게 알린다. 입력 자료를 변경하지 않는다.
- 호출자 책임: 규격 종류·대상 절과 이웃 후보를 점검하고 원래 근거 및 종류 확인을 보존한다.

## 공개 인터페이스

| 공개 이름 | 종류·역할 | 정의 위치·계약 | 공개 방식 |
| --- | --- | --- | --- |
| `atomic_region` | 쓰기 원자성 예시 도해의 범위를 구하는 함수 | [05-atomic_region/design.md](05-atomic_region/design.md) | 직접 정의하고 패키지에서 재공개하지 않는다. |

## import·참조

| 가져오는 대상 | 원본·경로 | 가져오는 조건·시점 | 용도 |
| --- | --- | --- | --- |
| annotations | Python 표준 `__future__` | 항상·컴파일 시 | 타입 표기 평가 연기 |
| re | Python 표준 `re` | 항상·실행용 | 표제와 원문 문자 번호 확인 |
| Box, Edge, Fragment, LayoutPage, Line, TextMap | [../../01-types/design.md](../../01-types/design.md) | 항상·실행용 | 범위·선·줄과 원문 조각과의 대응 |

`from __future__ import annotations`, `import re`, `from spec_parser.types import Box, Edge, Fragment, LayoutPage, Line, TextMap` 순서로 가져온다.

## 초기화·진입점

모듈 함수만 정의한다. 단독 실행 시 별도 처리가 없고 반복 import에는 Python의 모듈 캐시를 사용한다.

## 하위 설계

| 번호·이름 | 종류 | 담당 범위 | 설계서 | 구현 위치 |
| --- | --- | --- | --- | --- |
| 01 `spec_parser.structure.nvm_figures._printed_block` | 함수 | 그림의 인쇄 묶음에서 각 줄과 원래 문자의 대응, 쪽과 연속된 번호를 대조한다. | [01-_printed_block/design.md](01-_printed_block/design.md) | [../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../src/spec_parser/structure/nvm_figures.py) |
| 02 `spec_parser.structure.nvm_figures._atomic_brace` | 함수 | 쓰기 범위와 원자성 경계를 잇는 여섯 획의 위 또는 아래 괄호를 확인한다. | [02-_atomic_brace/design.md](02-_atomic_brace/design.md) | [../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../src/spec_parser/structure/nvm_figures.py) |
| 03 `spec_parser.structure.nvm_figures._atomic_bars` | 함수 | 세 쓰기 영역과 아래쪽 단일 쓰기 영역의 직사각형 쌍 및 경계 정렬을 확인한다. | [03-_atomic_bars/design.md](03-_atomic_bars/design.md) | [../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../src/spec_parser/structure/nvm_figures.py) |
| 04 `spec_parser.structure.nvm_figures._atomic_labels` | 함수 | 인쇄된 29줄의 위아래 경계 이름과 쓰기·구간 표기를 대응하는 선과 막대에 맞춘다. | [04-_atomic_labels/design.md](04-_atomic_labels/design.md) | [../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../src/spec_parser/structure/nvm_figures.py) |
| 05 `spec_parser.structure.nvm_figures.atomic_region` | 함수 | 원자성 예시의 단독 표제와 여섯 이름을 대조하여 쓰기 영역과 모든 경계 문구의 범위를 구한다. | [05-atomic_region/design.md](05-atomic_region/design.md) | [../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../src/spec_parser/structure/nvm_figures.py) |
| 06 `spec_parser.structure.nvm_figures._atomic_strokes` | 함수 | 원자성 그림의 네 세로선에 막대와 위아래 괄호 및 줄을 맞춘다. | [06-_atomic_strokes/design.md](06-_atomic_strokes/design.md) | [../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../src/spec_parser/structure/nvm_figures.py) |

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../01-types/design.md](../../01-types/design.md) | 쪽 배치와 원문 대응 | 계약·선언 준비 | 구현 착수 전 |

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| nvm-import | 단독 실행 및 반복 import | 같은 함수 제공과 외부 변화 없음 | 파일 경로와 공개 이름, 의존 방향과 순환을 대조한다. |
| nvm-region | 문자 표 후보와 겹친 쓰기 구간 | 모든 근거가 대응할 때만 한 그림의 범위 | 표제가 다른 쪽 위치에 있고 쓰기 배치가 같은 경우와 선·문자가 불완전한 경우를 대조한다. |
