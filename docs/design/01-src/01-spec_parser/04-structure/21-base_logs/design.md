# base_logs.py 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 소스 파일
- 이름: `spec_parser.structure.base_logs`
- 구현 위치: [../../../../../../src/spec_parser/structure/base_logs.py](../../../../../../src/spec_parser/structure/base_logs.py)
- 역할: 로그에서 두 쪽에 걸친 바이트와 그 아래 비트 또는 값의 순서를 구분한다.
- 직접 구현하는 범위: 타입 표기의 평가 연기, 표준 모듈·원문 자료형 참조와 함수 선언
- 하위가 담당하는 범위: 두 쪽의 표제와 실제 인쇄 격자, 비트나 값의 끝·첫 설명과 바깥 열 대조

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경에서 가시 쪽 기준 포인트 좌표와 원문 순서를 사용한다.

## 참조 계약

[../../01-types/design.md](../../01-types/design.md)의 쪽 배치와 표 후보, [../16-base_tables/design.md](../16-base_tables/design.md)의 인쇄선 및 문자 배정 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 이어진 원래 두 쪽과 제외 문자 ID가 준비됐다.
- 정상 완료 시 보장: 순서와 접점이 모두 맞는 앞뒤 격자만 반환한다.
- 실패 시 보장: 원본·외부 상태를 유지하고 불러오기 실패는 호출자에게 전달한다.
- 사용자 책임: 실패한 쪽과 다른 후보를 구분하고 같은 절의 안표를 연결한 뒤 본표를 갱신한다.

## 공개 인터페이스

| 공개 이름 | 종류·역할 | 정의 위치·계약 | 공개 방식 |
| --- | --- | --- | --- |
| `log_grids` | 같은 표제의 로그 두 쪽에서 이어지는 비트 표와 값 표를 인쇄선으로 구분한다. | [05-log_grids/design.md](05-log_grids/design.md) | 직접 정의 |
| `telemetry_note` | 원격 측정 로그의 382 설명과 다음 쪽 번호 없는 예약 문장을 대조한다. | [06-telemetry_note/design.md](06-telemetry_note/design.md) | 직접 정의 |

## import·참조

| 가져오는 대상 | 원본·경로 | 가져오는 조건·시점 | 용도 |
| --- | --- | --- | --- |
| `from __future__ import annotations` | Python 표준 | 항상·컴파일 시 | 타입 평가를 연기한다. |
| `from spec_parser.structure.base_tables import framed_chars, framed_tables, framed_values, inset_grids` | [../16-base_tables/design.md](../16-base_tables/design.md) | 항상·실행용 | 인쇄 경계·문자 중심·행 순서를 대조한다. |
| `from spec_parser.types import Element, LayoutPage, TableCandidate, TableContent` | [../../01-types/design.md](../../01-types/design.md) | 항상·실행용 | 쪽 배치와 격자 및 조립된 표의 내용을 표현한다. |

## 초기화·진입점

불러올 때 참조 대상을 준비하고 함수를 선언한다. 직접 실행해도 문서를 처리하지 않는다.

## 하위 설계

| 순서·이름 | 종류 | 역할 | 설계서 | 구현 위치 |
| --- | --- | --- | --- | --- |
| 01 `_log_layout` | 함수 | 쪽 끝의 분리 후보와 쪽 첫 혼합 후보에서 바깥 두 열과 안표 두 열을 대조한다. | [01-_log_layout/design.md](01-_log_layout/design.md) | [../../../../../../src/spec_parser/structure/base_logs.py](../../../../../../src/spec_parser/structure/base_logs.py) |
| 02 `_reclaim_values` | 함수 | Reclaim Unit Handle의 유형과 속성을 구분해 2h 설명이 시작하거나 계속되는지 판단한다. | [02-_reclaim_values/design.md](02-_reclaim_values/design.md) | [../../../../../../src/spec_parser/structure/base_logs.py](../../../../../../src/spec_parser/structure/base_logs.py) |
| 03 `_latency_rows` | 함수 | 상태값과 사건의 비트 순서 및 두 전폭 분류 행을 대조한다. | [03-_latency_rows/design.md](03-_latency_rows/design.md) | [../../../../../../src/spec_parser/structure/base_logs.py](../../../../../../src/spec_parser/structure/base_logs.py) |
| 04 `_log_rows` | 함수 | 반복 머리와 다음 첫 행의 직접 공백, 앞뒤 바이트와 안표의 순서를 대조한다. | [04-_log_rows/design.md](04-_log_rows/design.md) | [../../../../../../src/spec_parser/structure/base_logs.py](../../../../../../src/spec_parser/structure/base_logs.py) |
| 05 `log_grids` | 함수 | 같은 표제의 로그 두 쪽에서 이어지는 비트 표와 값 표를 인쇄선으로 구분한다. | [05-log_grids/design.md](05-log_grids/design.md) | [../../../../../../src/spec_parser/structure/base_logs.py](../../../../../../src/spec_parser/structure/base_logs.py) |
| 06 `telemetry_note` | 함수 | 원격 측정 로그의 382 설명과 다음 쪽 번호 없는 예약 문장을 대조한다. | [06-telemetry_note/design.md](06-telemetry_note/design.md) | [../../../../../../src/spec_parser/structure/base_logs.py](../../../../../../src/spec_parser/structure/base_logs.py) |
| 07 `_lockdown_tail` | 함수 | 확장 잠금 로그의 컨트롤러 식별자 값 표에서 두 쪽에 걸친 마지막 설명을 확인한다. | [07-_lockdown_tail/design.md](07-_lockdown_tail/design.md) | [../../../../../../src/spec_parser/structure/base_logs.py](../../../../../../src/spec_parser/structure/base_logs.py) |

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
| log-join | 두 쪽에 나뉜 00과 03:02 및 반복 머리 | 본표와 안표가 같은 번호를 가리킨다. | 인쇄 위치, 번호와 직접 설명의 ID 순서를 대조한다. |
| log-separate | 비슷한 표제의 별도 후보나 문장 순서를 바꾼 자료 | 격자를 제안하지 않는다. | 원래 후보와 실패 경로를 확인한다. |
