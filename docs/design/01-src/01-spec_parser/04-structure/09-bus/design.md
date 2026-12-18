# bus.py 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 소스 파일
- 이름: `bus.py` (`spec_parser.structure.bus`)
- 구현 위치: [../../../../../../src/spec_parser/structure/bus.py](../../../../../../src/spec_parser/structure/bus.py)
- 역할: 버스 전송 신호를 그린 도해와 그 표식의 범위를 확인한다.
- 직접 구현하는 범위: 표준 라이브러리·자료형 import와 함수 선언
- 하위가 담당하는 범위: 세로 신호·가로 바이트 값·테두리·캡션 및 영역 주위의 원문 확인

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경과 가시 페이지의 포인트 좌표계를 사용한다.

## 참조 계약

- [../../01-types/29-line/design.md](../../01-types/29-line/design.md)의 회전된 신호와 수평 표제 줄을 사용한다.
- [../../01-types/30-layoutpage/design.md](../../01-types/30-layoutpage/design.md)의 쪽·원문 선·후보 영역을 사용한다.

## 사용 조건과 보장

- 사용 전 조건: 프로젝트 소스와 자료형 모듈을 불러올 수 있어야 한다.
- 정상 완료 시 보장: 좌표 검사 함수를 가져올 수 있으며 파일을 읽거나 판독 결과를 바꾸지 않는다.
- 실패 시 보장: import 실패를 호출자에게 전달한다. 외부 상태를 변경하지 않는다.
- 호출자 책임: 표 판독 성공 및 다른 요소와의 충돌 확인, 원래 그림 보존과 캡션 연결을 호출자가 처리한다.

## 공개 인터페이스

| 공개 이름 | 종류·역할 | 정의 위치·계약 | 공개 방식 |
| --- | --- | --- | --- |
| `mux_region` | 쓰기와 읽기 도해 범위를 구하는 함수 | [04-mux_region/design.md](04-mux_region/design.md) | 모듈에서 직접 정의하며 패키지 진입점에서는 재공개하지 않는다. |
| `example_region` | 전송 예제 한 건의 범위를 확인하는 함수 | [07-example_region/design.md](07-example_region/design.md) | 모듈에서 직접 정의하며 패키지 진입점에서는 재공개하지 않는다. |

## import·참조

| 가져오는 대상 | 원본·경로 | 가져오는 조건·시점 | 용도 |
| --- | --- | --- | --- |
| annotations | Python 표준 `__future__` | 항상·컴파일 시 | 타입 표기 평가 연기 |
| re | Python 표준 `re` | 항상·실행용 | 제목·바이트 값·원문 ID 형식 확인 |
| Box, LayoutPage, Line | [../../01-types/design.md](../../01-types/design.md) | 항상·실행용 | 쪽 원문과 선·표·도해 영역의 위치 |

`from __future__ import annotations`, `import re`, `from spec_parser.types import Box, LayoutPage, Line` 순으로 가져온다. 자료형 정의가 없으면 import에 실패한다.

## 초기화·진입점

import하면 자료형을 참조하고 함수를 선언한다. 단독 실행에 따른 추가 처리는 없으며 반복 import는 Python 모듈 캐시를 따른다.

## 하위 설계

| 대상 | 종류 | 역할 | 설계 | 구현 위치 |
| --- | --- | --- | --- | --- |
| 01 `spec_parser.structure.bus._signal_frame` | 함수 | 세로로 인쇄한 신호 표식 하나마다 구획의 양옆과 위·아래 선을 대조한다. | [01-_signal_frame/design.md](01-_signal_frame/design.md) | [../../../../../../src/spec_parser/structure/bus.py](../../../../../../src/spec_parser/structure/bus.py) |
| 02 `spec_parser.structure.bus._signal_row` | 함수 | 버스 전송 도해 한 행에서 세로로 쓴 신호와 굵은 바이트 값의 순서를 대조한다. | [02-_signal_row/design.md](02-_signal_row/design.md) | [../../../../../../src/spec_parser/structure/bus.py](../../../../../../src/spec_parser/structure/bus.py) |
| 03 `spec_parser.structure.bus._transfer_bounds` | 함수 | 원래 도해 획의 바깥까지 포함하되 주변의 표나 문자·도형과 충돌하지 않는 영역을 구한다. | [03-_transfer_bounds/design.md](03-_transfer_bounds/design.md) | [../../../../../../src/spec_parser/structure/bus.py](../../../../../../src/spec_parser/structure/bus.py) |
| 04 `spec_parser.structure.bus.mux_region` | 함수 | 한 표제 아래 좌우에 놓인 SMBus/I2C 다중화기 쓰기와 읽기의 영역을 함께 구한다. | [04-mux_region/design.md](04-mux_region/design.md) | [../../../../../../src/spec_parser/structure/bus.py](../../../../../../src/spec_parser/structure/bus.py) |
| 05 `spec_parser.structure.bus._example_title` | 함수 | 버스 전송 예제에서 굵은 번호와 보통체 표제가 이어진 줄을 구별한다. | [05-_example_title/design.md](05-_example_title/design.md) | [../../../../../../src/spec_parser/structure/bus.py](../../../../../../src/spec_parser/structure/bus.py) |
| 06 `spec_parser.structure.bus._example_sequence` | 함수 | 전송 예제별 시작과 끝, 응답 순서 및 길이 바이트가 가리키는 개수를 확인한다. | [06-_example_sequence/design.md](06-_example_sequence/design.md) | [../../../../../../src/spec_parser/structure/bus.py](../../../../../../src/spec_parser/structure/bus.py) |
| 07 `spec_parser.structure.bus.example_region` | 함수 | 표제와 위치·크기·신호 순서가 일치하는 한 행 또는 세 행의 버스 전송 그림을 확인한다. | [07-example_region/design.md](07-example_region/design.md) | [../../../../../../src/spec_parser/structure/bus.py](../../../../../../src/spec_parser/structure/bus.py) |
| 08 `spec_parser.structure.bus._signal_corners` | 함수 | 잘린 모서리에 대응하는 세로선과 가로선이 정해진 방향으로 하나씩 이어지는지 확인한다. | [08-_signal_corners/design.md](08-_signal_corners/design.md) | [../../../../../../src/spec_parser/structure/bus.py](../../../../../../src/spec_parser/structure/bus.py) |
| 09 `spec_parser.structure.bus._signal_grid` | 함수 | 첫 번째 읽기 예제의 바이트와 세로 신호를 그린 단일 격자를 확인한다. | [09-_signal_grid/design.md](09-_signal_grid/design.md) | [../../../../../../src/spec_parser/structure/bus.py](../../../../../../src/spec_parser/structure/bus.py) |
| 10 `spec_parser.structure.bus._grid_ink` | 함수 | 첫 번째 읽기 예제에서 선을 두 번씩 그린 구획과 원래 바탕 이미지를 대조한다. | [10-_grid_ink/design.md](10-_grid_ink/design.md) | [../../../../../../src/spec_parser/structure/bus.py](../../../../../../src/spec_parser/structure/bus.py) |

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../01-types/design.md](../../01-types/design.md) | 원문 줄·이미지·선·표 | 계약·선언 | 구현 착수 전 |

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| bus-import | 새 프로세스와 두 번째 import | 외부 자원 접근 없이 같은 함수를 제공 | import와 순환 의존, 실제 선언과 하위 문서 링크를 확인한다. |
| bus-call | 쓰기와 읽기 두 그림 조각의 합성 | 일치하는 신호와 표식만 같은 그림에 포함 | 인접한 본문·표와 그림 영역을 대조하고 불일치 때 후보를 보존하는지 확인한다. |
| bus-example | 한 행과 세 행짜리 전송 | 예제별 한 영역 | 버스 전송 예제의 문자·응답 순서·이웃 도해와 저장 범위를 확인한다. |
