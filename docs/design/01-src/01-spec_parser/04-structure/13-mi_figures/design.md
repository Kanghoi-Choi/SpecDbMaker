# mi_figures.py 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 소스 파일
- 이름: `mi_figures.py` (`spec_parser.structure.mi_figures`)
- 구현 위치: [../../../../../../src/spec_parser/structure/mi_figures.py](../../../../../../src/spec_parser/structure/mi_figures.py)
- 역할: NVMe-MI 도해에 속하는 글자·선·표제의 관계를 확인한다.
- 직접 구현하는 범위: 표준 라이브러리와 원문 자료형 import 및 판독 함수 선언
- 하위가 담당하는 범위: 가동 시간 그림의 전원 표시와 범례·축 및 괄호와 시점 구분선 판정, 알림 시간축의 사건 번호와 상태 및 재시도 구간 확인 및 고정 길이 메시지의 비트·바이트 표기와 필드 배치

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경과 가시 쪽의 포인트 좌표계를 적용한다.

## 참조 계약

- [../../01-types/design.md](../../01-types/design.md)의 원문 위치·문자·그림 선·원문 조각을 사용한다.

## 사용 조건과 보장

- 사용 전 조건: 해당 문서의 배치와 원래 그림 후보를 읽을 수 있어야 한다.
- 정상 완료 시 보장: 원문 좌표와 표제에 맞는 그림의 문자를 구하는 함수를 제공한다.
- 실패 시 보장: import 실패를 호출자에게 알린다. 입력 자료를 변경하지 않는다.
- 호출자 책임: 규격 종류·대상 절과 이웃 후보를 점검하고 원래 근거 및 종류 확인을 보존한다.

## 공개 인터페이스

| 공개 이름 | 종류·역할 | 정의 위치·계약 | 공개 방식 |
| --- | --- | --- | --- |
| `timing_example` | 전원과 범례가 떨어진 가동 시간 그림의 인쇄 위치 대조 | [06-timing_example/design.md](06-timing_example/design.md) | 직접 정의하고 패키지에서 재공개하지 않는다. |
| `event_example` | 알림 시간축의 표 후보와 사건 번호·설명 대조 | [15-event_example/design.md](15-event_example/design.md) | 직접 정의하고 패키지에서 재공개하지 않는다. |
| `fixed_message` | 고정 길이 다섯 메시지의 필드와 오른쪽 바이트 위치 대조 | [20-fixed_message/design.md](20-fixed_message/design.md) | 직접 정의하고 패키지에서 재공개하지 않는다. |

## import·참조

| 가져오는 대상 | 원본·경로 | 가져오는 조건·시점 | 용도 |
| --- | --- | --- | --- |
| annotations | Python 표준 `__future__` | 항상·컴파일 시 | 타입 표기 평가 연기 |
| re | Python 표준 `re` | 항상·실행용 | 그림 번호 및 제목 비교 |
| Box, Char, Edge, Fragment | [../../01-types/design.md](../../01-types/design.md) | 항상·실행용 | 도해의 인쇄 범위와 글자 및 선의 위치, 원문 줄 근거 |

`from __future__ import annotations`, `import re`, `from spec_parser.types import Box, Char, Edge, Fragment` 순서로 가져온다.

## 초기화·진입점

모듈 함수만 정의한다. 단독 실행 시 별도 처리가 없고 반복 import에는 Python의 모듈 캐시를 사용한다.

## 하위 설계

| 번호·이름 | 종류 | 담당 범위 | 설계서 | 구현 위치 |
| --- | --- | --- | --- | --- |
| 01 `spec_parser.structure.mi_figures._timing_braces` | 함수 | 가동 시간과 전원 상태를 표시한 괄호 여덟 개를 양쪽 끝과 가운데의 위치로 확인한다. | [01-_timing_braces/design.md](01-_timing_braces/design.md) | [../../../../../../src/spec_parser/structure/mi_figures.py](../../../../../../src/spec_parser/structure/mi_figures.py) |
| 02 `spec_parser.structure.mi_figures._timing_marks` | 함수 | 전원과 상태를 구분하는 여덟 시점에서 숫자 둘레를 두 번 그린 획을 확인한다. | [02-_timing_marks/design.md](02-_timing_marks/design.md) | [../../../../../../src/spec_parser/structure/mi_figures.py](../../../../../../src/spec_parser/structure/mi_figures.py) |
| 03 `spec_parser.structure.mi_figures._timing_axis` | 함수 | 가동 시간 그림의 전원 표시와 세로 구분선 및 가로축의 위치를 대조한다. | [03-_timing_axis/design.md](03-_timing_axis/design.md) | [../../../../../../src/spec_parser/structure/mi_figures.py](../../../../../../src/spec_parser/structure/mi_figures.py) |
| 04 `spec_parser.structure.mi_figures._timing_words` | 함수 | 전원을 켜고 끄는 양쪽의 글자, 여덟 시점, 시간 설명과 범례까지 27줄을 대조한다. | [04-_timing_words/design.md](04-_timing_words/design.md) | [../../../../../../src/spec_parser/structure/mi_figures.py](../../../../../../src/spec_parser/structure/mi_figures.py) |
| 05 `spec_parser.structure.mi_figures._power_cells` | 함수 | 전원 두 이름의 정렬에서 만들어진 네 칸의 출처와 위치를 확인한다. | [05-_power_cells/design.md](05-_power_cells/design.md) | [../../../../../../src/spec_parser/structure/mi_figures.py](../../../../../../src/spec_parser/structure/mi_figures.py) |
| 06 `spec_parser.structure.mi_figures.timing_example` | 함수 | 전원 표시 두 줄이 표로 검출된 가동 시간 예시에서 상태와 범례까지 원문 문자를 구한다. | [06-timing_example/design.md](06-timing_example/design.md) | [../../../../../../src/spec_parser/structure/mi_figures.py](../../../../../../src/spec_parser/structure/mi_figures.py) |
| 07 `spec_parser.structure.mi_figures._event_braces` | 함수 | 사건 알림 예시 두 형식에서 위아래 구간의 괄호를 확인한다. | [07-_event_braces/design.md](07-_event_braces/design.md) | [../../../../../../src/spec_parser/structure/mi_figures.py](../../../../../../src/spec_parser/structure/mi_figures.py) |
| 08 `spec_parser.structure.mi_figures._event_marks` | 함수 | 시간축 위에 사건 번호를 감싸는 표시가 열 개나 아홉 개 있는지 확인한다. | [08-_event_marks/design.md](08-_event_marks/design.md) | [../../../../../../src/spec_parser/structure/mi_figures.py](../../../../../../src/spec_parser/structure/mi_figures.py) |
| 09 `spec_parser.structure.mi_figures._event_lines` | 함수 | 각 사건의 시간축과 설명, 상태의 세로 경계를 잇는 원래 선을 확인한다. | [09-_event_lines/design.md](09-_event_lines/design.md) | [../../../../../../src/spec_parser/structure/mi_figures.py](../../../../../../src/spec_parser/structure/mi_figures.py) |
| 10 `spec_parser.structure.mi_figures._event_arrows` | 함수 | 오른쪽 상태 표시와 시간축 아래의 지연 구간에 인쇄한 화살촉의 방향과 위치를 대조한다. | [10-_event_arrows/design.md](10-_event_arrows/design.md) | [../../../../../../src/spec_parser/structure/mi_figures.py](../../../../../../src/spec_parser/structure/mi_figures.py) |
| 11 `spec_parser.structure.mi_figures._event_bar` | 함수 | 시간축의 두 겹 가로선과 교차한 위치의 세 칸 또는 네 칸을 대조한다. | [11-_event_bar/design.md](11-_event_bar/design.md) | [../../../../../../src/spec_parser/structure/mi_figures.py](../../../../../../src/spec_parser/structure/mi_figures.py) |
| 12 `spec_parser.structure.mi_figures._event_acknowledgement` | 함수 | 세 사건의 수신 확인 예시에서 상태·번호·사건 설명의 원문과 위치를 구한다. | [12-_event_acknowledgement/design.md](12-_event_acknowledgement/design.md) | [../../../../../../src/spec_parser/structure/mi_figures.py](../../../../../../src/spec_parser/structure/mi_figures.py) |
| 13 `spec_parser.structure.mi_figures._event_attempts` | 함수 | 재전송 시도 예시에서 상태·번호·사건 설명의 원문과 위치를 구한다. | [13-_event_attempts/design.md](13-_event_attempts/design.md) | [../../../../../../src/spec_parser/structure/mi_figures.py](../../../../../../src/spec_parser/structure/mi_figures.py) |
| 14 `spec_parser.structure.mi_figures._event_words` | 함수 | 알림 예시의 실제 문자와 상태·번호·설명의 인쇄 위치를 확인한다. | [14-_event_words/design.md](14-_event_words/design.md) | [../../../../../../src/spec_parser/structure/mi_figures.py](../../../../../../src/spec_parser/structure/mi_figures.py) |
| 15 `spec_parser.structure.mi_figures.event_example` | 함수 | 두 알림 시간축에서 사건 번호를 잇는 한 줄의 표 후보와 실제 구간·설명의 관계를 확인한다. | [15-event_example/design.md](15-event_example/design.md) | [../../../../../../src/spec_parser/structure/mi_figures.py](../../../../../../src/spec_parser/structure/mi_figures.py) |
| 16 `spec_parser.structure.mi_figures._field_borders` | 함수 | 인쇄된 눈금을 기준으로 고정 세 행의 칸 테두리와 전체 테두리를 중복 수까지 구성한다. | [16-_field_borders/design.md](16-_field_borders/design.md) | [../../../../../../src/spec_parser/structure/mi_figures.py](../../../../../../src/spec_parser/structure/mi_figures.py) |
| 17 `spec_parser.structure.mi_figures._message_strokes` | 함수 | 바이트·비트 눈금과 각 행의 테두리가 전부 일치하는지 확인한다. | [17-_message_strokes/design.md](17-_message_strokes/design.md) | [../../../../../../src/spec_parser/structure/mi_figures.py](../../../../../../src/spec_parser/structure/mi_figures.py) |
| 18 `spec_parser.structure.mi_figures._message_labels` | 함수 | 정식 제목에서 세 행의 원문 문자 순서와 각 표기의 중심 위치를 정한다. | [18-_message_labels/design.md](18-_message_labels/design.md) | [../../../../../../src/spec_parser/structure/mi_figures.py](../../../../../../src/spec_parser/structure/mi_figures.py) |
| 19 `spec_parser.structure.mi_figures._message_words` | 함수 | 원문 문자열과 모든 표기의 인쇄 위치를 각 비트·바이트 위치에 대조한다. | [19-_message_words/design.md](19-_message_words/design.md) | [../../../../../../src/spec_parser/structure/mi_figures.py](../../../../../../src/spec_parser/structure/mi_figures.py) |
| 20 `spec_parser.structure.mi_figures.fixed_message` | 함수 | NVMe-MI 고정 길이 메시지의 윗눈금부터 오른쪽 바이트 표기까지 글자를 구한다. | [20-fixed_message/design.md](20-fixed_message/design.md) | [../../../../../../src/spec_parser/structure/mi_figures.py](../../../../../../src/spec_parser/structure/mi_figures.py) |

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../01-types/design.md](../../01-types/design.md) | 원문 문자·사각형·선·원문 조각 | 계약·선언 준비 | 구현 착수 전 |

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| mi-figures-import | 단독 실행 및 반복 import | 같은 함수 제공과 외부 변화 없음 | 파일 경로와 공개 이름, 의존 방향과 순환을 대조한다. |
| mi-figures-timing | 전원 이름으로 격자가 잡힌 시간 예시 | 정렬을 만든 원문과 그림을 함께 확인한다. | 세 판본의 외곽과 시점 구분선, 그림 이름과 범례 및 이웃 절을 대조한다. |
| mi-figures-event | 가로축이 한 줄의 표로 검출된 두 AEM 예시 | 상단 상태와 오른쪽 설명까지 확인한 문자 | 세 판본의 사건 번호 및 띠와 화살표, 지연 구간의 위치와 마지막 공백을 비교한다. |
| mi-figures-fixed | 고정 메시지의 세 행·테두리·바이트 이름 | 눈금과 원문이 맞을 때만 실제 글자 반환 | 같은 칸 수의 다른 응답, 가변 본문, 빠진 선과 원문 표기의 위치를 바꿔 비교한다. |
