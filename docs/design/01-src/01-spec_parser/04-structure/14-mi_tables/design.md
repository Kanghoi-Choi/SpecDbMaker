# mi_tables.py 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 소스 파일
- 이름: `mi_tables.py` (`spec_parser.structure.mi_tables`)
- 구현 위치: [../../../../../../src/spec_parser/structure/mi_tables.py](../../../../../../src/spec_parser/structure/mi_tables.py)
- 역할: NVMe-MI의 중첩 표·분리된 비트 열과 원래 후보를 칸별로 대조한다.
- 직접 구현하는 범위: 타입 표기의 평가 연기와 원문 자료형 import 및 판독 함수 선언
- 하위가 담당하는 범위: UDID, 비동기 사건과 2-Wire 주파수 응답의 인쇄 경계, 비트·바이트·형식별 값 및 격자 후보 대조 및 잘린 관리 응답 표의 비트 열 확인

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경과 가시 쪽의 포인트 좌표계를 적용한다.

## 참조 계약

- [../../01-types/design.md](../../01-types/design.md)의 원문 위치·문자·선·표 후보를 사용한다.

## 사용 조건과 보장

- 사용 전 조건: 해당 문서의 배치와 원래 표 후보를 읽을 수 있어야 한다.
- 정상 완료 시 보장: 인쇄 경계와 원문에 맞는 안팎 표의 칸을 구하는 함수를 제공한다.
- 실패 시 보장: import 실패를 호출자에게 알린다. 입력 자료를 변경하지 않는다.
- 호출자 책임: 규격 종류·대상 절과 이웃 후보를 점검하고 원래 근거와 표의 중첩 관계를 보존한다.

## 공개 인터페이스

| 공개 이름 | 종류·역할 | 정의 위치·계약 | 공개 방식 |
| --- | --- | --- | --- |
| `udid_bits` | UDID와 안쪽 세 비트 표의 격자 판독 | [08-udid_bits/design.md](08-udid_bits/design.md) | 직접 정의하고 패키지에서 재공개하지 않는다. |
| `udid_vendor` | 업체별 ID의 비트 표와 형식 값 표 판독 | [11-udid_vendor/design.md](11-udid_vendor/design.md) | 직접 정의하고 패키지에서 재공개하지 않는다. |
| `event_tables` | 비동기 사건별 정보 표의 격자 판독 | [19-event_tables/design.md](19-event_tables/design.md) | 직접 정의하고 패키지에서 재공개하지 않는다. |
| `frequency_tables` | 2-Wire 주파수 응답과 값 표 판독 | [21-frequency_tables/design.md](21-frequency_tables/design.md) | 직접 정의하고 패키지에서 재공개하지 않는다. |
| `response_bits` | 설명 열과 분리된 응답 비트 열의 한 표 복원 | [25-response_bits/design.md](25-response_bits/design.md) | 직접 정의하고 패키지에서 재공개하지 않는다. |

## import·참조

| 가져오는 대상 | 원본·경로 | 가져오는 조건·시점 | 용도 |
| --- | --- | --- | --- |
| annotations | Python 표준 `__future__` | 항상·컴파일 시 | 타입 표기 평가 연기 |
| Box, Char, Edge, TableCandidate | [../../01-types/design.md](../../01-types/design.md) | 항상·실행용 | 칸 경계·원문·선과 원래 표 후보 |

`from __future__ import annotations`, `from spec_parser.types import Box, Char, Edge, TableCandidate` 순서로 가져온다.

## 초기화·진입점

모듈 함수만 정의한다. 단독 실행 시 별도 처리가 없고 반복 import에는 Python의 모듈 캐시를 사용한다.

## 하위 설계

| 번호·이름 | 종류 | 담당 범위 | 설계서 | 구현 위치 |
| --- | --- | --- | --- | --- |
| 01 `spec_parser.structure.mi_tables._inset_rules` | 함수 | 두 열 또는 세 열의 바깥 표와 두 열의 안쪽 표에서 모서리와 연결 획의 인쇄 순서를 구한다. | [01-_inset_rules/design.md](01-_inset_rules/design.md) | [../../../../../../src/spec_parser/structure/mi_tables.py](../../../../../../src/spec_parser/structure/mi_tables.py) |
| 02 `spec_parser.structure.mi_tables._inset_fills` | 함수 | 중첩된 각 표에서 열 이름을 받치는 두 겹의 사각형과 실제 머리행을 대조한다. | [02-_inset_fills/design.md](02-_inset_fills/design.md) | [../../../../../../src/spec_parser/structure/mi_tables.py](../../../../../../src/spec_parser/structure/mi_tables.py) |
| 03 `spec_parser.structure.mi_tables._inset_cells` | 함수 | 안팎 표 각각에서 독립적인 행과 열의 중심선을 찾아 원래 인쇄된 칸을 구한다. | [03-_inset_cells/design.md](03-_inset_cells/design.md) | [../../../../../../src/spec_parser/structure/mi_tables.py](../../../../../../src/spec_parser/structure/mi_tables.py) |
| 04 `spec_parser.structure.mi_tables._candidate_axis` | 함수 | 한 점으로 합쳐진 경계가 각 선분의 기여를 반영한 평균과 맞는지 확인한다. | [04-_candidate_axis/design.md](04-_candidate_axis/design.md) | [../../../../../../src/spec_parser/structure/mi_tables.py](../../../../../../src/spec_parser/structure/mi_tables.py) |
| 05 `spec_parser.structure.mi_tables._projected_tables` | 함수 | 여러 인쇄 격자를 다시 합쳐 기존 후보의 외곽 및 전체 칸과 일대일로 대조한다. | [05-_projected_tables/design.md](05-_projected_tables/design.md) | [../../../../../../src/spec_parser/structure/mi_tables.py](../../../../../../src/spec_parser/structure/mi_tables.py) |
| 06 `spec_parser.structure.mi_tables._written_fields` | 함수 | 한 격자에서 실제 문자 순서와 굵은 열 이름, 각 칸의 끝 공백을 확인한다. | [06-_written_fields/design.md](06-_written_fields/design.md) | [../../../../../../src/spec_parser/structure/mi_tables.py](../../../../../../src/spec_parser/structure/mi_tables.py) |
| 07 `spec_parser.structure.mi_tables._udid_labels` | 함수 | UDID의 일곱 비트 범위 및 세 설명의 작은 공백과 하위 표의 대응을 확인한다. | [07-_udid_labels/design.md](07-_udid_labels/design.md) | [../../../../../../src/spec_parser/structure/mi_tables.py](../../../../../../src/spec_parser/structure/mi_tables.py) |
| 08 `spec_parser.structure.mi_tables.udid_bits` | 함수 | UDID의 두 격자 후보에서 일곱 필드의 상위 표와 세 비트 표를 구한다. | [08-udid_bits/design.md](08-udid_bits/design.md) | [../../../../../../src/spec_parser/structure/mi_tables.py](../../../../../../src/spec_parser/structure/mi_tables.py) |
| 09 `spec_parser.structure.mi_tables._vendor_fills` | 함수 | UDID 형식 설명과 값 표 본문의 배경을 격자와 대조한다. | [09-_vendor_fills/design.md](09-_vendor_fills/design.md) | [../../../../../../src/spec_parser/structure/mi_tables.py](../../../../../../src/spec_parser/structure/mi_tables.py) |
| 10 `spec_parser.structure.mi_tables._vendor_fields` | 함수 | 업체별 ID의 비트 범위와 형식별 값, 두 작은 공백의 소속을 확인한다. | [10-_vendor_fields/design.md](10-_vendor_fields/design.md) | [../../../../../../src/spec_parser/structure/mi_tables.py](../../../../../../src/spec_parser/structure/mi_tables.py) |
| 11 `spec_parser.structure.mi_tables.udid_vendor` | 함수 | UDID의 업체별 ID 안에서 비트 표와 형식 값 표의 겹친 경계를 복원한다. | [11-udid_vendor/design.md](11-udid_vendor/design.md) | [../../../../../../src/spec_parser/structure/mi_tables.py](../../../../../../src/spec_parser/structure/mi_tables.py) |
| 12 `spec_parser.structure.mi_tables._ruled_cells` | 함수 | 배경을 제외한 모서리와 선에서 인쇄된 행·열 중심과 칸을 판독한다. | [12-_ruled_cells/design.md](12-_ruled_cells/design.md) | [../../../../../../src/spec_parser/structure/mi_tables.py](../../../../../../src/spec_parser/structure/mi_tables.py) |
| 13 `spec_parser.structure.mi_tables._snapped_columns` | 함수 | 쪽 안의 세로획 양변을 가까운 순서로 묶어 각 인쇄 중심에 대응하는 검출 열을 구한다. | [13-_snapped_columns/design.md](13-_snapped_columns/design.md) | [../../../../../../src/spec_parser/structure/mi_tables.py](../../../../../../src/spec_parser/structure/mi_tables.py) |
| 14 `spec_parser.structure.mi_tables._response_projection` | 함수 | 여러 표가 같은 열이나 밑변을 공유해 잘린 검출 칸을 인쇄 격자에서 재현한다. | [14-_response_projection/design.md](14-_response_projection/design.md) | [../../../../../../src/spec_parser/structure/mi_tables.py](../../../../../../src/spec_parser/structure/mi_tables.py) |
| 15 `spec_parser.structure.mi_tables._event_header` | 함수 | 비동기 사건 ID 두 줄과 설명 한 줄에 해당하는 다섯 배경을 확인한다. | [15-_event_header/design.md](15-_event_header/design.md) | [../../../../../../src/spec_parser/structure/mi_tables.py](../../../../../../src/spec_parser/structure/mi_tables.py) |
| 16 `spec_parser.structure.mi_tables._event_grids` | 함수 | 비동기 사건별 설명에 먼저 인쇄된 하위 표와 바깥 표를 순서대로 분리한다. | [16-_event_grids/design.md](16-_event_grids/design.md) | [../../../../../../src/spec_parser/structure/mi_tables.py](../../../../../../src/spec_parser/structure/mi_tables.py) |
| 17 `spec_parser.structure.mi_tables._event_values` | 함수 | 사건별 비트·바이트 범위와 값 설명의 이름을 대조한다. | [17-_event_values/design.md](17-_event_values/design.md) | [../../../../../../src/spec_parser/structure/mi_tables.py](../../../../../../src/spec_parser/structure/mi_tables.py) |
| 18 `spec_parser.structure.mi_tables._event_fields` | 함수 | 사건 ID와 해당 설명의 작은 공백 및 하위 표가 차례로 대응하는지 확인한다. | [18-_event_fields/design.md](18-_event_fields/design.md) | [../../../../../../src/spec_parser/structure/mi_tables.py](../../../../../../src/spec_parser/structure/mi_tables.py) |
| 19 `spec_parser.structure.mi_tables.event_tables` | 함수 | 비동기 사건 정보 표의 첫 쪽에서 본표와 사건별 비트·바이트 표를 구한다. | [19-event_tables/design.md](19-event_tables/design.md) | [../../../../../../src/spec_parser/structure/mi_tables.py](../../../../../../src/spec_parser/structure/mi_tables.py) |
| 20 `spec_parser.structure.mi_tables._frequency_fields` | 함수 | 2-Wire 주파수 응답의 비트 설명과 형식별 값, 끝 공백의 소속을 확인한다. | [20-_frequency_fields/design.md](20-_frequency_fields/design.md) | [../../../../../../src/spec_parser/structure/mi_tables.py](../../../../../../src/spec_parser/structure/mi_tables.py) |
| 21 `spec_parser.structure.mi_tables.frequency_tables` | 함수 | 2-Wire 주파수 응답의 서로 다른 선 두께와 열 경계를 대조해 본표와 값 표를 복원한다. | [21-frequency_tables/design.md](21-frequency_tables/design.md) | [../../../../../../src/spec_parser/structure/mi_tables.py](../../../../../../src/spec_parser/structure/mi_tables.py) |
| 22 `spec_parser.structure.mi_tables._bit_outline` | 함수 | 설명 열의 네 경계 높이와 비트 열의 좌우 끝에서 인쇄된 선의 예상 범위를 구한다. | [22-_bit_outline/design.md](22-_bit_outline/design.md) | [../../../../../../src/spec_parser/structure/mi_tables.py](../../../../../../src/spec_parser/structure/mi_tables.py) |
| 23 `spec_parser.structure.mi_tables._bit_strokes` | 함수 | 분리된 왼쪽 열의 선과 모서리·배경을 빠짐없이 대조한다. | [23-_bit_strokes/design.md](23-_bit_strokes/design.md) | [../../../../../../src/spec_parser/structure/mi_tables.py](../../../../../../src/spec_parser/structure/mi_tables.py) |
| 24 `spec_parser.structure.mi_tables._bit_labels` | 함수 | 표제 뒤의 여섯 인쇄 문구를 각 칸 안쪽의 한 줄과 대조한다. | [24-_bit_labels/design.md](24-_bit_labels/design.md) | [../../../../../../src/spec_parser/structure/mi_tables.py](../../../../../../src/spec_parser/structure/mi_tables.py) |
| 25 `spec_parser.structure.mi_tables.response_bits` | 함수 | 관리 응답의 설명 열과 따로 인쇄된 비트 열을 세 행 두 열의 한 표로 복원한다. | [25-response_bits/design.md](25-response_bits/design.md) | [../../../../../../src/spec_parser/structure/mi_tables.py](../../../../../../src/spec_parser/structure/mi_tables.py) |
| 26 `spec_parser.structure.mi_tables._description_space` | 함수 | 원래 설명 열 안쪽의 실제 선이 다른 칸이나 그림을 나타낼 가능성을 확인한다. | [26-_description_space/design.md](26-_description_space/design.md) | [../../../../../../src/spec_parser/structure/mi_tables.py](../../../../../../src/spec_parser/structure/mi_tables.py) |

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../01-types/design.md](../../01-types/design.md) | 원문 문자·사각형·표 후보 | 계약·선언 준비 | 구현 착수 전 |

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| mi-tables-import | 단독 실행 및 반복 import | 같은 함수 제공과 외부 변화 없음 | 파일 경로와 공개 이름, 의존 방향과 순환을 대조한다. |
| mi-tables-udid | UDID의 바깥 표와 안쪽 표의 경계가 합쳐짐 | 기존 검출 후보와 각 칸에 맞게 표를 분리 | 1.2 계열 판본에서 앞의 세 비트 표와 뒤의 업체별 ID에 속하는 비트 표·값 표의 원문과 공백을 대조한다. |
| mi-tables-events | 사건 ID별 하위 표의 왼쪽 열이나 설명이 잘린 후보 | 인쇄한 두 열 복원 | 이웃 세로선이 합쳐진 두 판형과 하위 표가 없는 설명 두 곳을 대조한다. |
| mi-tables-frequency | 선 두께가 다른 응답과 값 표 | 03:00 설명의 값 표와 공백 소속 보존 | 앞뒤 두 표의 열과 안쪽 표의 위치를 대조한다. |
| mi-tables-bits | 왼쪽 그림과 오른쪽 세 칸으로 분리된 관리 응답 | 원래 인쇄 위치의 세 행 두 열 | 모든 획과 여섯 문구·원래 번호, 같은 표제의 정상 여섯 칸과 변형한 반례를 대조한다. |
