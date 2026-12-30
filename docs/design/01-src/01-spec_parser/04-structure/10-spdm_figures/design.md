# spdm_figures.py 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 소스 파일
- 이름: `spdm_figures.py` (`spec_parser.structure.spdm_figures`)
- 구현 위치: [../../../../../../src/spec_parser/structure/spdm_figures.py](../../../../../../src/spec_parser/structure/spdm_figures.py)
- 역할: SPDM의 도형과 표 후보가 겹치는 영역에서 표제와 시각적 연결의 근거를 모은다.
- 직접 구현하는 범위: 표준 라이브러리·원문 자료형 import와 자료형·함수 선언
- 하위가 담당하는 범위: 닫힌 외곽, 표제의 위치, 내부 선과 상자·문자의 판정

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경과 가시 쪽의 포인트 좌표계를 사용한다.

## 참조 계약

- [../../01-types/design.md](../../01-types/design.md)의 영역·원문 줄·선·표 후보와 쪽 배치를 사용한다.

## 사용 조건과 보장

- 사용 전 조건: 자료형 모듈과 같은 프로젝트의 배치를 읽을 수 있어야 한다.
- 정상 완료 시 보장: 그림 후보와 판독 함수를 제공한다. import 시 원문을 읽거나 처리하지 않는다.
- 실패 시 보장: import 실패를 호출자에게 알린다. 외부 상태를 변경하지 않는다.
- 호출자 책임: 규격 종류·절 범위와 문자 귀속을 확인한다. 원래 도형과 확인이 필요한 상태는 유지한다.

## 공개 인터페이스

| 공개 이름 | 종류·역할 | 정의 위치·계약 | 공개 방식 |
| --- | --- | --- | --- |
| `Diagram` | 한 도해의 원문 구성 요소 | [01-diagram/design.md](01-diagram/design.md) | 모듈에서 직접 정의하며 패키지에서 재공개하지 않는다. |
| `page_diagram` | 현재 쪽의 그림과 대응 표제를 확인하는 함수 | [07-page_diagram/design.md](07-page_diagram/design.md) | 모듈에서 직접 정의하며 패키지에서 재공개하지 않는다. |

## import·참조

| 가져오는 대상 | 원본·경로 | 가져오는 조건·시점 | 용도 |
| --- | --- | --- | --- |
| annotations | Python 표준 `__future__` | 항상·컴파일 시 | 타입 표기 평가 연기 |
| re | Python 표준 `re` | 항상·실행용 | 표제와 연속 번호 확인 |
| dataclass | Python 표준 `dataclasses` | 항상·실행용 | 확인한 원문 자료의 불변 선언 |
| Box, Edge, LayoutPage, Line, TableCandidate | [../../01-types/design.md](../../01-types/design.md) | 항상·실행용 | 배치, 글자와 선, 셀 후보의 좌표 |

`from __future__ import annotations`, `import re`, `from dataclasses import dataclass`와 `from spec_parser.types import Box, Edge, LayoutPage, Line, TableCandidate` 순서로 가져온다.

## 초기화·진입점

자료형과 함수를 정의한다. 단독 실행 시 추가 동작은 없고 반복 import에는 Python의 모듈 캐시를 사용한다.

## 하위 설계

| 번호·이름 | 종류 | 담당 범위 | 설계서 | 구현 위치 |
| --- | --- | --- | --- | --- |
| 01 `spec_parser.structure.spdm_figures.Diagram` | 자료형(dataclass) | 한 그림과 대응하는 표제·선·줄·표 후보의 묶음 | [01-diagram/design.md](01-diagram/design.md) | [../../../../../../src/spec_parser/structure/spdm_figures.py](../../../../../../src/spec_parser/structure/spdm_figures.py) |
| 02 `spec_parser.structure.spdm_figures._rectangles` | 함수 | 수평·수직 원문 선의 끝점 네 개가 일치하는 닫힌 사각형을 찾는다. | [02-_rectangles/design.md](02-_rectangles/design.md) | [../../../../../../src/spec_parser/structure/spdm_figures.py](../../../../../../src/spec_parser/structure/spdm_figures.py) |
| 03 `spec_parser.structure.spdm_figures._chain_arrows` | 함수 | 한 열의 상자 사이에서 구분선과 아래로 향하는 화살표를 확인한다. | [03-_chain_arrows/design.md](03-_chain_arrows/design.md) | [../../../../../../src/spec_parser/structure/spdm_figures.py](../../../../../../src/spec_parser/structure/spdm_figures.py) |
| 04 `spec_parser.structure.spdm_figures._certificate_models` | 함수 | 서로 다른 세 인증서 모델의 상자와 이름, 화살표의 순서를 확인한다. | [04-_certificate_models/design.md](04-_certificate_models/design.md) | [../../../../../../src/spec_parser/structure/spdm_figures.py](../../../../../../src/spec_parser/structure/spdm_figures.py) |
| 05 `spec_parser.structure.spdm_figures._caption_position` | 함수 | 그림과 같은 쪽의 위·아래 또는 직전 쪽의 표제를 여백 번호와 함께 확인한다. | [05-_caption_position/design.md](05-_caption_position/design.md) | [../../../../../../src/spec_parser/structure/spdm_figures.py](../../../../../../src/spec_parser/structure/spdm_figures.py) |
| 06 `spec_parser.structure.spdm_figures._panel` | 함수 | 닫힌 도해 외곽에 속한 문자·선·표 후보를 한 그림의 근거로 모은다. | [06-_panel/design.md](06-_panel/design.md) | [../../../../../../src/spec_parser/structure/spdm_figures.py](../../../../../../src/spec_parser/structure/spdm_figures.py) |
| 07 `spec_parser.structure.spdm_figures.page_diagram` | 함수 | SPDM의 한 도해와 대응하는 표제·영역 및 원본 자료를 확인한다. | [07-page_diagram/design.md](07-page_diagram/design.md) | [../../../../../../src/spec_parser/structure/spdm_figures.py](../../../../../../src/spec_parser/structure/spdm_figures.py) |
| 08 `spec_parser.structure.spdm_figures._log_indices` | 함수 | 격자의 첫 열에서 원문 머리글과 번호 순서를 확인한다. | [08-_log_indices/design.md](08-_log_indices/design.md) | [../../../../../../src/spec_parser/structure/spdm_figures.py](../../../../../../src/spec_parser/structure/spdm_figures.py) |
| 09 `spec_parser.structure.spdm_figures._measurement_log` | 함수 | SPDM 측정 응답과 로그 표의 열과 행을 연결하는 그림을 확인한다. | [09-_measurement_log/design.md](09-_measurement_log/design.md) | [../../../../../../src/spec_parser/structure/spdm_figures.py](../../../../../../src/spec_parser/structure/spdm_figures.py) |
| 10 `spec_parser.structure.spdm_figures._inset_arrow` | 함수 | 위의 큰 상자에서 아래의 작은 상자로 내려오는 한 개의 화살표를 확인한다. | [10-_inset_arrow/design.md](10-_inset_arrow/design.md) | [../../../../../../src/spec_parser/structure/spdm_figures.py](../../../../../../src/spec_parser/structure/spdm_figures.py) |
| 11 `spec_parser.structure.spdm_figures._inset_sequence` | 함수 | 한 열에서 큰 상자와 안쪽의 작은 상자, 밑의 비교 줄과 주석을 확인한다. | [11-_inset_sequence/design.md](11-_inset_sequence/design.md) | [../../../../../../src/spec_parser/structure/spdm_figures.py](../../../../../../src/spec_parser/structure/spdm_figures.py) |
| 12 `spec_parser.structure.spdm_figures._log_example` | 함수 | 측정 로그 확인 예시의 두 열과 표처럼 탐지된 안쪽 상자들을 함께 확인한다. | [12-_log_example/design.md](12-_log_example/design.md) | [../../../../../../src/spec_parser/structure/spdm_figures.py](../../../../../../src/spec_parser/structure/spdm_figures.py) |
| 13 `spec_parser.structure.spdm_figures._inset_grid` | 함수 | 큰 상자에 대응하는 가로 세 칸과 화살표가 닿은 내부 상자의 위치를 대조한다. | [13-_inset_grid/design.md](13-_inset_grid/design.md) | [../../../../../../src/spec_parser/structure/spdm_figures.py](../../../../../../src/spec_parser/structure/spdm_figures.py) |
| 14 `spec_parser.structure.spdm_figures._event_marks` | 함수 | 세션 띠의 기울어진 문자와 세로로 인쇄된 말줄임표를 원문 위치와 대조한다. | [14-_event_marks/design.md](14-_event_marks/design.md) | [../../../../../../src/spec_parser/structure/spdm_figures.py](../../../../../../src/spec_parser/structure/spdm_figures.py) |
| 15 `spec_parser.structure.spdm_figures._event_arrows` | 함수 | 이벤트 메시지 여덟 개에 대응하는 양쪽의 화살촉과 세로선을 확인한다. | [15-_event_arrows/design.md](15-_event_arrows/design.md) | [../../../../../../src/spec_parser/structure/spdm_figures.py](../../../../../../src/spec_parser/structure/spdm_figures.py) |
| 16 `spec_parser.structure.spdm_figures._event_flow` | 함수 | 두 참여자 사이의 이벤트 흐름과 세션 범례를 한 그림으로 확인한다. | [16-_event_flow/design.md](16-_event_flow/design.md) | [../../../../../../src/spec_parser/structure/spdm_figures.py](../../../../../../src/spec_parser/structure/spdm_figures.py) |
| 17 `spec_parser.structure.spdm_figures._event_notes` | 함수 | 두 이벤트의 설명과 응답 번호 위치가 모두 해당 메시지와 일치하는지 확인한다. | [17-_event_notes/design.md](17-_event_notes/design.md) | [../../../../../../src/spec_parser/structure/spdm_figures.py](../../../../../../src/spec_parser/structure/spdm_figures.py) |
| 18 `spec_parser.structure.spdm_figures._ready_lanes` | 함수 | 응답 준비 그림의 두 참여자와 번갈아 놓인 활동 구간을 인쇄된 상자·세로선과 대조한다. | [18-_ready_lanes/design.md](18-_ready_lanes/design.md) | [../../../../../../src/spec_parser/structure/spdm_figures.py](../../../../../../src/spec_parser/structure/spdm_figures.py) |
| 19 `spec_parser.structure.spdm_figures._ready_arrows` | 함수 | 응답 준비 흐름도에 인쇄된 네 메시지와 해당 화살표의 방향·끝점을 대조한다. | [19-_ready_arrows/design.md](19-_ready_arrows/design.md) | [../../../../../../src/spec_parser/structure/spdm_figures.py](../../../../../../src/spec_parser/structure/spdm_figures.py) |
| 20 `spec_parser.structure.spdm_figures._ready_flow` | 함수 | 응답 준비 요청과 응답이 오가는 네 화살표와 대기 조건이 같은 그림에 속하는지 확인한다. | [20-_ready_flow/design.md](20-_ready_flow/design.md) | [../../../../../../src/spec_parser/structure/spdm_figures.py](../../../../../../src/spec_parser/structure/spdm_figures.py) |
| 21 `spec_parser.structure.spdm_figures._exchange_position` | 함수 | 상호 인증 도해 위의 표제와 쪽 끝에 남은 최적화 예제의 표제를 여백 번호로 구분한다. | [21-_exchange_position/design.md](21-_exchange_position/design.md) | [../../../../../../src/spec_parser/structure/spdm_figures.py](../../../../../../src/spec_parser/structure/spdm_figures.py) |
| 22 `spec_parser.structure.spdm_figures._exchange_lanes` | 함수 | 참여자 상자 두 개의 세로선이 인증 구간의 안쪽 열 경계를 통과하는지 확인한다. | [22-_exchange_lanes/design.md](22-_exchange_lanes/design.md) | [../../../../../../src/spec_parser/structure/spdm_figures.py](../../../../../../src/spec_parser/structure/spdm_figures.py) |
| 23 `spec_parser.structure.spdm_figures._exchange_flow` | 함수 | 상호 인증의 일반·최적화 그림에서 메시지 순서, 가로 경로와 양쪽 주석을 확인한다. | [23-_exchange_flow/design.md](23-_exchange_flow/design.md) | [../../../../../../src/spec_parser/structure/spdm_figures.py](../../../../../../src/spec_parser/structure/spdm_figures.py) |
| 24 `spec_parser.structure.spdm_figures._key_schedule` | 함수 | 키 일정 그림의 독립 상자 여덟 개와 바깥쪽 이름을 구분하고 아래 동명 표를 제외한다. | [24-_key_schedule/design.md](24-_key_schedule/design.md) | [../../../../../../src/spec_parser/structure/spdm_figures.py](../../../../../../src/spec_parser/structure/spdm_figures.py) |
| 25 `spec_parser.structure.spdm_figures._flow_intro` | 함수 | 직전 쪽 표제 앞의 설명에서 같은 그림 번호·이름과 이어지는 여백 번호·문자 순서를 맞춘다. | [25-_flow_intro/design.md](25-_flow_intro/design.md) | [../../../../../../src/spec_parser/structure/spdm_figures.py](../../../../../../src/spec_parser/structure/spdm_figures.py) |
| 26 `spec_parser.structure.spdm_figures._update_inset` | 함수 | 작은 이름표의 테두리와 안쪽 선을 겹쳐 읽은 세 가지 격자 및 두 칸 격자를 확인한다. | [26-_update_inset/design.md](26-_update_inset/design.md) | [../../../../../../src/spec_parser/structure/spdm_figures.py](../../../../../../src/spec_parser/structure/spdm_figures.py) |
| 27 `spec_parser.structure.spdm_figures._update_lanes` | 함수 | 두 세로선과 여섯 칸 격자에서 중앙 열을 찾고 작은 이름표 셋의 배치를 확인한다. | [27-_update_lanes/design.md](27-_update_lanes/design.md) | [../../../../../../src/spec_parser/structure/spdm_figures.py](../../../../../../src/spec_parser/structure/spdm_figures.py) |
| 28 `spec_parser.structure.spdm_figures._update_marks` | 함수 | 기울어진 한 글자씩의 줄과 두 세로 말줄임표가 중앙 표기 사이의 원래 위치에 있는지 확인한다. | [28-_update_marks/design.md](28-_update_marks/design.md) | [../../../../../../src/spec_parser/structure/spdm_figures.py](../../../../../../src/spec_parser/structure/spdm_figures.py) |
| 29 `spec_parser.structure.spdm_figures._update_labels` | 함수 | 두 흐름도에서 구분되는 인쇄 행과 아래첨자·태그·명칭의 원래 순서를 대조한다. | [29-_update_labels/design.md](29-_update_labels/design.md) | [../../../../../../src/spec_parser/structure/spdm_figures.py](../../../../../../src/spec_parser/structure/spdm_figures.py) |
| 30 `spec_parser.structure.spdm_figures._update_flow` | 함수 | 상단의 두 참여자, 중앙 이름표와 범례를 대조해 직전 쪽의 유사한 두 표제를 구분한다. | [30-_update_flow/design.md](30-_update_flow/design.md) | [../../../../../../src/spec_parser/structure/spdm_figures.py](../../../../../../src/spec_parser/structure/spdm_figures.py) |
| 31 `spec_parser.structure.spdm_figures._flow_sequence` | 함수 | 여백 번호가 각 문단 앞에 있는 판과 표제 뒤에 모여 있는 판에서 설명과 제목의 문자 순서를 확인한다. | [31-_flow_sequence/design.md](31-_flow_sequence/design.md) | [../../../../../../src/spec_parser/structure/spdm_figures.py](../../../../../../src/spec_parser/structure/spdm_figures.py) |
| 32 `spec_parser.structure.spdm_figures._flow_edges` | 함수 | 도해에서 격자에 포함된 획과 밖으로 이어지는 획을 구분해 외부 선만 대조 대상으로 돌려준다. | [32-_flow_edges/design.md](32-_flow_edges/design.md) | [../../../../../../src/spec_parser/structure/spdm_figures.py](../../../../../../src/spec_parser/structure/spdm_figures.py) |
| 33 `spec_parser.structure.spdm_figures._participant_axes` | 함수 | 두 상단 이름표의 셀, 이름과 실제로 아래로 이어지는 선을 대조한다. | [33-_participant_axes/design.md](33-_participant_axes/design.md) | [../../../../../../src/spec_parser/structure/spdm_figures.py](../../../../../../src/spec_parser/structure/spdm_figures.py) |
| 34 `spec_parser.structure.spdm_figures._short_arrows` | 함수 | 짧은 문답의 두 화살표가 메시지와 같은 높이에 서로 반대 방향으로 있는지 판정한다. | [34-_short_arrows/design.md](34-_short_arrows/design.md) | [../../../../../../src/spec_parser/structure/spdm_figures.py](../../../../../../src/spec_parser/structure/spdm_figures.py) |
| 35 `spec_parser.structure.spdm_figures._short_flow` | 함수 | 높이가 같은 두 짧은 그림에서 가운데 요청·응답, 좌우 설명과 두 칸 격자를 맞춘다. | [35-_short_flow/design.md](35-_short_flow/design.md) | [../../../../../../src/spec_parser/structure/spdm_figures.py](../../../../../../src/spec_parser/structure/spdm_figures.py) |
| 36 `spec_parser.structure.spdm_figures._basic_flow` | 함수 | 기본 상호 인증 예제의 안내와 아래쪽 세 열, 서로 이어진 인쇄 행을 맞춘다. | [36-_basic_flow/design.md](36-_basic_flow/design.md) | [../../../../../../src/spec_parser/structure/spdm_figures.py](../../../../../../src/spec_parser/structure/spdm_figures.py) |
| 37 `spec_parser.structure.spdm_figures._flow_columns` | 함수 | 독립된 참여자 이름을 제외한 좌우 설명과 중앙 열을 분리한다. | [37-_flow_columns/design.md](37-_flow_columns/design.md) | [../../../../../../src/spec_parser/structure/spdm_figures.py](../../../../../../src/spec_parser/structure/spdm_figures.py) |
| 38 `spec_parser.structure.spdm_figures._short_corners` | 함수 | 짧은 문답의 가로·세로 획 수와 격자에서 삐져나온 접힌 모서리를 대조한다. | [38-_short_corners/design.md](38-_short_corners/design.md) | [../../../../../../src/spec_parser/structure/spdm_figures.py](../../../../../../src/spec_parser/structure/spdm_figures.py) |

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../01-types/design.md](../../01-types/design.md) | 배치와 원문 자료 | 계약·선언 준비 | 구현 착수 전 |

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| spdm-import | 첫 실행과 반복 import | 같은 자료형과 함수를 제공한다. | 공개 경로와 사용 모듈, 소유 관계 및 import와 선행 조건의 순환을 확인한다. |
| spdm-page | 한 쪽과 앞 쪽을 함께 제공 | 근거가 모두 일치하는 도해 한 개만 반환한다. | 인쇄 표제 위치가 다른 판본과 래스터·표·해당 없음의 결과를 대조한다. |
| exchange-drawings | 상호 인증과 Key schedule의 그림·표제 및 인접 표 | 원래 문자와 선이 일치할 때만 한 그림, 표는 별도 | 같은 쪽 앞뒤와 직전 쪽 표제를 각각 대조한다. |
