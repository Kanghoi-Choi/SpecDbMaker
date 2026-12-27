# base_fields.py 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 소스 파일
- 이름: `spec_parser.structure.base_fields`
- 구현 위치: [../../../../../../src/spec_parser/structure/base_fields.py](../../../../../../src/spec_parser/structure/base_fields.py)
- 역할: Identify Controller의 반복 머리와 쪽 첫 설명, 이어지는 바이트의 인쇄 경계를 확인한다.
- 직접 구현하는 범위: 타입 표기의 평가 연기, 표준 모듈·원문 자료형 참조와 함수 선언
- 하위가 담당하는 범위: 세 열과 다섯 열, 빈 번호의 비트 표, 머리가 생략된 필드와 ONCS의 다음 설명 대조

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경에서 가시 쪽 기준 포인트 좌표와 원문 순서를 사용한다.

## 참조 계약

[../../01-types/design.md](../../01-types/design.md)의 배치·셀·표·원문과 계보, [../16-base_tables/design.md](../16-base_tables/design.md)의 인쇄선 및 문자 배정 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 원래 격자와 쪽별 배치, 칸 자료를 확보했다.
- 정상 완료 시 보장: 근거가 일치하는 인쇄 격자와 바깥 설명의 계속 여부를 반환한다.
- 실패 시 보장: 원본·외부 상태를 유지하고 불러오기 실패는 호출자에게 전달한다.
- 사용자 책임: 제외 문자·실패한 쪽·원래 지적을 구분하고 같은 절의 쪽 연결과 참조 갱신을 맡는다.

## 공개 인터페이스

| 공개 이름 | 종류·역할 | 정의 위치·계약 | 공개 방식 |
| --- | --- | --- | --- |
| `field_grids` | 이전 쪽의 설명이 이어지는 세 열·다섯 열 격자와 머리 없는 두 형식을 구분한다. | [08-field_grids/design.md](08-field_grids/design.md) | 직접 정의 |
| `oncs_note` | ONCS 끝의 비트 설명 문단이나 주석이 바깥 칸에 이어지는지 확인한다. | [09-oncs_note/design.md](09-oncs_note/design.md) | 직접 정의 |
| `oacs_start` | 앞선 세 비트 표보다 좁게 인쇄된 OACS의 두 행을 원래 선으로 구분한다. | [10-oacs_start/design.md](10-oacs_start/design.md) | 직접 정의 |
| `power_states` | 전력 상태 0·1·2·31의 마지막 설명과 다음 전폭 분류를 인쇄선으로 구분한다. | [11-power_states/design.md](11-power_states/design.md) | 직접 정의 |
| `voltage_boundary` | 컨트롤러 자료의 마지막 바이트와 주석 뒤에 시작하는 전압 센서 표를 구분한다. | [12-voltage_boundary/design.md](12-voltage_boundary/design.md) | 직접 정의 |

## import·참조

| 가져오는 대상 | 원본·경로 | 가져오는 조건·시점 | 용도 |
| --- | --- | --- | --- |
| `from __future__ import annotations` | Python 표준 | 항상·컴파일 시 | 타입 평가를 연기한다. |
| `import re` | Python 표준 | 항상·실행용 | 원문 문자 ID를 확인한다. |
| `from spec_parser.structure.base_tables import framed_chars, framed_tables, framed_values` | [../16-base_tables/design.md](../16-base_tables/design.md) | 항상·실행용 | 인쇄 경계·문자 중심·행 순서를 대조한다. |
| `from spec_parser.types import Cell, Char, Element, LayoutPage, TableCandidate, TableContent` | [../../01-types/design.md](../../01-types/design.md) | 항상·실행용 | 문자·배치와 격자 및 칸·표 요소를 사용한다. |

## 초기화·진입점

불러올 때 참조 대상을 준비하고 함수를 선언한다. 직접 실행해도 문서를 처리하지 않는다.

## 하위 설계

| 순서·이름 | 종류 | 역할 | 설계서 | 구현 위치 |
| --- | --- | --- | --- | --- |
| 01 `_field_shapes` | 함수 | 검출 격자와 인쇄 칸의 수, 외곽과 직접 포함 관계를 대조한다. | [01-_field_shapes/design.md](01-_field_shapes/design.md) | [../../../../../../src/spec_parser/structure/base_fields.py](../../../../../../src/spec_parser/structure/base_fields.py) |
| 02 `_field_body` | 함수 | 한 행으로 쪽을 채운 무제 격자의 직접 문자 ID를 대조한다. | [02-_field_body/design.md](02-_field_body/design.md) | [../../../../../../src/spec_parser/structure/base_fields.py](../../../../../../src/spec_parser/structure/base_fields.py) |
| 03 `_bare_values` | 함수 | 표제 없이 시작하는 ONCS와 SANICAP의 바깥 열과 안표를 대조한다. | [03-_bare_values/design.md](03-_bare_values/design.md) | [../../../../../../src/spec_parser/structure/base_fields.py](../../../../../../src/spec_parser/structure/base_fields.py) |
| 04 `_middle_bits` | 함수 | 바이트 번호가 반복되지 않는 비트 표의 중간 순서를 확인한다. | [04-_middle_bits/design.md](04-_middle_bits/design.md) | [../../../../../../src/spec_parser/structure/base_fields.py](../../../../../../src/spec_parser/structure/base_fields.py) |
| 05 `_recovery_fields` | 함수 | CTRATT 뒤의 RRLS 열과 비트 오름차순·내림차순을 확인한다. | [05-_recovery_fields/design.md](05-_recovery_fields/design.md) | [../../../../../../src/spec_parser/structure/base_fields.py](../../../../../../src/spec_parser/structure/base_fields.py) |
| 06 `_following_fields` | 함수 | 비트 열의 끝과 후속 바이트 및 다음 안표의 순서를 대조한다. | [06-_following_fields/design.md](06-_following_fields/design.md) | [../../../../../../src/spec_parser/structure/base_fields.py](../../../../../../src/spec_parser/structure/base_fields.py) |
| 07 `_field_columns` | 함수 | 반복 머리 아래 빈 칸과 비트 표 바깥의 공백이나 주석을 확인한다. | [07-_field_columns/design.md](07-_field_columns/design.md) | [../../../../../../src/spec_parser/structure/base_fields.py](../../../../../../src/spec_parser/structure/base_fields.py) |
| 08 `field_grids` | 함수 | 이전 쪽의 설명이 이어지는 세 열·다섯 열 격자와 머리 없는 두 형식을 구분한다. | [08-field_grids/design.md](08-field_grids/design.md) | [../../../../../../src/spec_parser/structure/base_fields.py](../../../../../../src/spec_parser/structure/base_fields.py) |
| 09 `oncs_note` | 함수 | ONCS 끝의 비트 설명 문단이나 주석이 바깥 칸에 이어지는지 확인한다. | [09-oncs_note/design.md](09-oncs_note/design.md) | [../../../../../../src/spec_parser/structure/base_fields.py](../../../../../../src/spec_parser/structure/base_fields.py) |
| 10 `oacs_start` | 함수 | 앞선 세 비트 표보다 좁게 인쇄된 OACS의 두 행을 원래 선으로 구분한다. | [10-oacs_start/design.md](10-oacs_start/design.md) | [../../../../../../src/spec_parser/structure/base_fields.py](../../../../../../src/spec_parser/structure/base_fields.py) |
| 11 `power_states` | 함수 | 전력 상태 0·1·2·31의 마지막 설명과 다음 전폭 분류를 인쇄선으로 구분한다. | [11-power_states/design.md](11-power_states/design.md) | [../../../../../../src/spec_parser/structure/base_fields.py](../../../../../../src/spec_parser/structure/base_fields.py) |
| 12 `voltage_boundary` | 함수 | 컨트롤러 자료의 마지막 바이트와 주석 뒤에 시작하는 전압 센서 표를 구분한다. | [12-voltage_boundary/design.md](12-voltage_boundary/design.md) | [../../../../../../src/spec_parser/structure/base_fields.py](../../../../../../src/spec_parser/structure/base_fields.py) |

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../01-types/design.md](../../01-types/design.md) | 원문 순서와 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../01-types/design.md](../../01-types/design.md) | 배치 입력과 후보 | 구현 완료·필수 검증 통과 | 연결 검증 전 |
| [../16-base_tables/design.md](../16-base_tables/design.md) | 인쇄 격자와 문자 ID 순서 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../16-base_tables/design.md](../16-base_tables/design.md) | 인쇄 격자와 문자 ID 순서 | 구현 완료·필수 검증 통과 | 연결 검증 전 |

## 상세 동작

1. 타입 표기 평가를 연기하고 표준 모듈, 자료형을 선언 순서로 가져온다. 불러오기 실패는 그대로 전달한다.
2. 함수를 정의한다. 입력을 읽거나 처리 결과를 공유 상태에 저장하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| fields-grid | 반복된 세 열 또는 다섯 열과 빈 첫 행, 별도 안표·같은 열과 연속한 문장 | 인쇄된 각 층의 격자와 이어지는 바깥 주석을 보존한다. | 칸별 직접 원문·주석의 ID와 다음 필드의 위치를 확인한다. |
| fields-reject | 형식이 다른 입력, 실제 접점 없음, 다른 필드나 비트 순서 | 추정 격자와 설명 연결을 제안하지 않는다. | 원래 자료 및 검수 근거와 비교한다. |
