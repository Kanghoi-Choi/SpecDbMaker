# base_drawings.py 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 소스 파일
- 이름: `spec_parser.structure.base_drawings`
- 구현 위치: [../../../../../../src/spec_parser/structure/base_drawings.py](../../../../../../src/spec_parser/structure/base_drawings.py)
- 역할: NVMe Base의 표제·원문 표식과 벡터 도형, 그 안에 검출된 표 조각을 대조해 그림의 범위를 정한다. 전송 방식의 절 번호와 표제가 없는 그림을 구별한다.
- 직접 구현하는 범위: 타입 표기의 평가 연기, 표준 모듈·원문 자료형 참조와 함수 선언
- 하위가 담당하는 범위: 눈금과 분할, 큐와 서브시스템 등의 표식·방향, 원문 문자·외곽선과 인접 요소의 충돌 판정 및 전송 방식 절의 제목과 번호 대조

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경에서 가시 쪽 기준 포인트 좌표와 원문 순서를 사용한다.

## 참조 계약

[../10-spdm_figures/01-diagram/design.md](../10-spdm_figures/01-diagram/design.md)의 `Diagram`은 쪽의 표제와 원문을 묶는 공용 자료형으로 사용한다. 표제는 같은 쪽 위에 있어야 한다. SPDM의 판독 함수는 호출하지 않는다.

[../../01-types/design.md](../../01-types/design.md)의 배치 쪽과 줄, 글자와 검출 후보, 선의 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: NVMe Base 전체 범위에서 원문 쪽과 제외할 문자 ID를 준비한다.
- 정상 완료 시 보장: 그림별 표제·줄·선·표 후보의 읽기 전용 근거를 반환한다. 절 번호는 두 제목과 PDF 책갈피에 대응하는 이미지로 반환한다.
- 실패 시 보장: 원본·외부 상태를 유지하고 불러오기 실패는 호출자에게 전달한다.
- 사용자 책임: 대상 원문을 중복 소비하지 않고 검수 상태와 자산을 조합한다.

## 공개 인터페이스

| 공개 이름 | 종류·역할 | 정의 위치·계약 | 공개 방식 |
| --- | --- | --- | --- |
| `printed_drawings` | 표 조각과 본문에 나뉜 도해의 전체 범위 및 근거를 모은다. | [10-printed_drawings/design.md](10-printed_drawings/design.md) | 직접 정의 |
| `scale_number` | 비트 눈금 절의 번호 이미지를 확인한다. | [11-scale_number/design.md](11-scale_number/design.md) | 직접 정의 |
| `panel_boundary` | 독립된 도해 인접 문단·목록의 전환을 확인한다. | [12-panel_boundary/design.md](12-panel_boundary/design.md) | 직접 정의 |
| `transport_numbers` | Identify 명령 아래의 PCIe·Fabrics 두 절에 대응하는 번호 이미지를 함께 찾는다. | [15-transport_numbers/design.md](15-transport_numbers/design.md) | 직접 정의 |

## import·참조

| 가져오는 대상 | 원본·경로 | 가져오는 조건·시점 | 용도 |
| --- | --- | --- | --- |
| `from __future__ import annotations` | Python 표준 | 항상·컴파일 시 | 타입 표기 평가 연기 |
| `import re` | Python 표준 | 항상·실행용 | 번호 표제와 문자 ID 대조 |
| `from spec_parser.structure.spdm_figures import Diagram` | [../10-spdm_figures/01-diagram/design.md](../10-spdm_figures/01-diagram/design.md) | 항상·실행용 | 원문 그림 자료 구성 |
| `from spec_parser.types import Box, Char, Edge, Element, ImageBox, Layout, LayoutPage, Line, Section, TableCandidate` | [../../01-types/design.md](../../01-types/design.md) | 항상·실행용 | 원문 배치와 검출 근거 |

## 초기화·진입점

불러올 때 참조 대상을 준비하고 함수를 선언한다. 직접 실행해도 문서를 처리하지 않는다.

## 하위 설계

| 번호·이름 | 종류 | 담당 범위 | 설계서 | 구현 위치 |
| --- | --- | --- | --- | --- |
| 01 `_scale_boxes` | 함수 | 비트 눈금과 워드·바이트 폭을 나타내는 여섯 격자의 정렬을 대조한다. | [01-_scale_boxes/design.md](01-_scale_boxes/design.md) | [../../../../../../src/spec_parser/structure/base_drawings.py](../../../../../../src/spec_parser/structure/base_drawings.py) |
| 02 `_scale_labels` | 함수 | 각 칸 위의 번호와 오른쪽 단위, 아래쪽의 워드·바이트 번호를 확인한다. | [02-_scale_labels/design.md](02-_scale_labels/design.md) | [../../../../../../src/spec_parser/structure/base_drawings.py](../../../../../../src/spec_parser/structure/base_drawings.py) |
| 03 `_drawing_keys` | 함수 | 도해 인쇄 양식별로 획과 검출 조각의 대조 기준을 제공한다. | [03-_drawing_keys/design.md](03-_drawing_keys/design.md) | [../../../../../../src/spec_parser/structure/base_drawings.py](../../../../../../src/spec_parser/structure/base_drawings.py) |
| 04 `_queue_names` | 함수 | 두 큐 배치에 대응하는 코어와 큐 표식의 원문 순서를 준비한다. | [04-_queue_names/design.md](04-_queue_names/design.md) | [../../../../../../src/spec_parser/structure/base_drawings.py](../../../../../../src/spec_parser/structure/base_drawings.py) |
| 05 `_panel_names` | 함수 | 도해마다 도형 안팎의 표식을 원문 순서로 구성한다. | [05-_panel_names/design.md](05-_panel_names/design.md) | [../../../../../../src/spec_parser/structure/base_drawings.py](../../../../../../src/spec_parser/structure/base_drawings.py) |
| 06 `_panel_positions` | 함수 | 도해 표식의 전체 순서와 주요 표식의 상대 위치를 대조한다. | [06-_panel_positions/design.md](06-_panel_positions/design.md) | [../../../../../../src/spec_parser/structure/base_drawings.py](../../../../../../src/spec_parser/structure/base_drawings.py) |
| 07 `_print_frame` | 함수 | 표제 아래 선 묶음과 내부 격자의 인쇄 양식을 확인한다. | [07-_print_frame/design.md](07-_print_frame/design.md) | [../../../../../../src/spec_parser/structure/base_drawings.py](../../../../../../src/spec_parser/structure/base_drawings.py) |
| 08 `_print_lines` | 함수 | 도해의 원문 줄과 비교용 비공백 문자를 분리한다. | [08-_print_lines/design.md](08-_print_lines/design.md) | [../../../../../../src/spec_parser/structure/base_drawings.py](../../../../../../src/spec_parser/structure/base_drawings.py) |
| 09 `_print_crop` | 함수 | 표식과 획을 빠짐없이 포함하며 외부와 겹치지 않는 그림 범위를 정한다. | [09-_print_crop/design.md](09-_print_crop/design.md) | [../../../../../../src/spec_parser/structure/base_drawings.py](../../../../../../src/spec_parser/structure/base_drawings.py) |
| 10 `printed_drawings` | 함수 | 표제와 원문, 격자와 선이 일치하는 그림의 조합 근거를 쪽 안에서 모은다. | [10-printed_drawings/design.md](10-printed_drawings/design.md) | [../../../../../../src/spec_parser/structure/base_drawings.py](../../../../../../src/spec_parser/structure/base_drawings.py) |
| 11 `scale_number` | 함수 | 비트 눈금 절의 번호 자리 이미지를 같은 쪽의 다른 절과 대조한다. | [11-scale_number/design.md](11-scale_number/design.md) | [../../../../../../src/spec_parser/structure/base_drawings.py](../../../../../../src/spec_parser/structure/base_drawings.py) |
| 12 `panel_boundary` | 함수 | 도해 인접 문단과 기호로 새로 시작하는 목록 항목의 경계를 구별한다. | [12-panel_boundary/design.md](12-panel_boundary/design.md) | [../../../../../../src/spec_parser/structure/base_drawings.py](../../../../../../src/spec_parser/structure/base_drawings.py) |
| 13 `_transport_rows` | 함수 | 전송 방식 절 제목과 도입 문장의 원문 문자 차례 및 PDF 책갈피 근거를 대조한다. | [13-_transport_rows/design.md](13-_transport_rows/design.md) | [../../../../../../src/spec_parser/structure/base_drawings.py](../../../../../../src/spec_parser/structure/base_drawings.py) |
| 14 `_transport_image` | 함수 | 전송 방식 제목 왼쪽의 번호 이미지와 본문의 상대 위치 및 주변의 여백을 확인한다. | [14-_transport_image/design.md](14-_transport_image/design.md) | [../../../../../../src/spec_parser/structure/base_drawings.py](../../../../../../src/spec_parser/structure/base_drawings.py) |
| 15 `transport_numbers` | 함수 | Identify 명령 아래의 PCIe·Fabrics 두 절에 대응하는 번호 이미지를 함께 찾는다. | [15-transport_numbers/design.md](15-transport_numbers/design.md) | [../../../../../../src/spec_parser/structure/base_drawings.py](../../../../../../src/spec_parser/structure/base_drawings.py) |

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../01-types/design.md](../../01-types/design.md) | 원문 순서와 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../01-types/design.md](../../01-types/design.md) | 배치 입력과 후보 | 구현 완료·필수 검증 통과 | 연결 검증 전 |
| [../10-spdm_figures/01-diagram/design.md](../10-spdm_figures/01-diagram/design.md) | 원문을 보관하는 다섯 필드 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../10-spdm_figures/01-diagram/design.md](../10-spdm_figures/01-diagram/design.md) | 그림 근거 구성 | 구현 완료·필수 검증 통과 | 연결 검증 전 |

## 상세 동작

1. 타입 표기 평가를 연기하고 표준 모듈, 자료형을 선언 순서로 가져온다. 불러오기 실패는 그대로 전달한다.
2. 함수를 정의한다. 입력을 읽거나 처리 결과를 공유 상태에 저장하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| BASE-DRAW-01 선언 | 새 프로세스에서 두 번 가져온 모듈 | 공개 함수의 소유 관계와 선언이 같고 순환 참조가 없다. | 함수 선언과 참조 그래프를 대조한다. |
| BASE-DRAW-02 연결 | 그림 여러 개와 일반 표, 내부 후보가 없는 대조판 | 글자·표제·선이 맞는 그림만 분리하고 이웃 표를 유지한다. | 원문 ID와 영역·그림 파일·검수 상태의 변화를 대조한다. |
| BASE-DRAW-03 연결 | Identify 아래 PCIe·Fabrics 제목과 두 번호 그림 | 둘을 함께 확인한 경우만 절의 근거가 된다. | 2.1~2.4와 대응하는 구판 절, 하위 절의 인쇄 번호 중복, 다른 표와 그림의 소속을 대조한다. |
