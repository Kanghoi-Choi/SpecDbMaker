# spec_parser.review.automatic 소스 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 소스 파일이다.
- 이름은 `spec_parser.review.automatic`이고 구현 위치는 [../../../../../../src/spec_parser/review/automatic.py](../../../../../../src/spec_parser/review/automatic.py)이다.
- 파서와 검수 단위를 연결하고 다른 지적·미완료 범위·명시적 대조 결과를 분리한다.
- 파일은 의존 선언과 이름을 연결하고 개별 처리와 자료 구성을 하위 설계에 맡긴다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 사용한다. 검증한 한 문서의 현재 검수 단위와 선택된 기록으로만 판단한다. 과거 사용자의 판단을 자동 응답으로 대체하지 않는다.

## 참조 계약

- [../19-targets/11-header_checks/design.md](../19-targets/11-header_checks/design.md)에서 현재 머리글 대조 대상 선별 계약을 따른다.
- [../19-targets/01-checktarget/design.md](../19-targets/01-checktarget/design.md)에서 대상 원문과 단위 계약을 따른다.
- [../../01-types/34-unit/design.md](../../01-types/34-unit/design.md)에서 검수할 범위 계약을 따른다.
- [../../01-types/35-reviewrecord/design.md](../../01-types/35-reviewrecord/design.md)에서 현재 유효한 검수 응답 계약을 따른다.
- [../../01-types/04-issue/design.md](../../01-types/04-issue/design.md)에서 충돌과 관련된 원문 계약을 따른다.
- [../../01-types/design.md](../../01-types/design.md)에서 정규 JSON과 지문 계약을 따른다.

## 사용 조건과 보장

- 사용 전 구조 검사와 검수 단위 구성을 마친 같은 문서의 자료를 준다.
- 모듈을 읽으면 아래 선언을 사용할 수 있다. 읽기 실패 시 import 예외가 전파되며 파일이나 저장 기록을 변경하지 않는다.
- 호출자는 일치한 대상 중 현재 열려 있고 사람이 처리한 적 없는 ID만 해소한다. 승인과 실제 수정은 별도 호출에서 수행한다.

## 공개 인터페이스

| 공개 이름 | 종류·역할 | 정의 위치·계약 | 공개 방식 |
| --- | --- | --- | --- |
| `CheckResult` | 자료형 · 한 확인 요청의 현재 결론과 근거, 함께 처리해야 할 지적·검수 단위를 보존한다. | [01-checkresult/design.md](01-checkresult/design.md) | 직접 정의 |
| `check_plan` | 함수 · 원문 위치를 모두 확인할 수 있는 단위에만 대상을 배정한다. | [03-check_plan/design.md](03-check_plan/design.md) | 직접 정의 |
| `check_results` | 함수 · 현재 단위마다 적용 범위 전체와 다른 지적을 확인하고 항목별 결과를 반환한다. | [08-check_results/design.md](08-check_results/design.md) | 직접 정의 |
| `response_bindings` | 함수 · 새로 발견한 불일치와 불확실성이 과거의 기각에 가려지지 않도록 지적 처리 근거를 결합한다. | [10-response_bindings/design.md](10-response_bindings/design.md) | 직접 정의 |

## import·참조

| 가져오는 대상 | 원본·경로 | 가져오는 조건·시점 | 용도 |
| --- | --- | --- | --- |
| `annotations` | `__future__` | 모듈을 읽을 때 항상 | 지연 타입 표기 |
| `hashlib, json` | `Python 표준 라이브러리` | 모듈을 읽을 때 항상 | 다른 판단을 제시한 응답과 처리 근거 결합 |
| `defaultdict` | `collections` | 모듈을 읽을 때 항상 | 쪽별 원문 대조 |
| `dataclass, replace` | `dataclasses` | 모듈을 읽을 때 항상 | 불변 판정값 |
| `CheckTarget, header_checks, reading` | [../19-targets/design.md](../19-targets/design.md) | 모듈을 읽을 때 항상 | 대상·근거·칸 표기 |
| `Box, DocumentData, FigureContent, Issue, JsonValue, ReviewRecord, TableContent, Unit` | [../../01-types/design.md](../../01-types/design.md) | 모듈을 읽을 때 항상 | 표·지적·검수 범위와 성공 기록 |

```python
from __future__ import annotations

import hashlib
import json
from collections import defaultdict
from dataclasses import dataclass, replace

from spec_parser.review.targets import CheckTarget, header_checks, reading
from spec_parser.types import Box, DocumentData, FigureContent, Issue, JsonValue, ReviewRecord, TableContent, Unit
```

## 초기화·진입점

타입 표기는 지연 평가한다. 위 순서로 선언을 불러온 후 하위 정의를 등록한다. 별도 실행 진입점과 호출 간 공유하는 가변 상태가 없다.

## 상태·외부 변화

입력과 저장 내용을 변경하지 않는다. 재구성 가능한 판정과 호출 범위의 색인만 만든다.

## 외부 형식

모든 결과는 메모리에만 둔다. 검수 요청·응답의 저장 계약은 [../20-protocol/design.md](../20-protocol/design.md)가 담당한다.

## 하위 설계

| 번호·이름 | 종류 | 담당 범위 | 설계서 | 구현 위치 |
| --- | --- | --- | --- | --- |
| 01 `spec_parser.review.automatic.CheckResult` | 자료형 | 한 확인 요청의 현재 결론과 근거, 함께 처리해야 할 지적·검수 단위를 보존한다. | [01-checkresult/design.md](01-checkresult/design.md) | [../../../../../../src/spec_parser/review/automatic.py](../../../../../../src/spec_parser/review/automatic.py) |
| 02 `spec_parser.review.automatic._owners` | 함수 | 절·요소·표의 칸에서 정확히 한 소유자에 속한 원문 위치를 찾는다. | [02-_owners/design.md](02-_owners/design.md) | [../../../../../../src/spec_parser/review/automatic.py](../../../../../../src/spec_parser/review/automatic.py) |
| 03 `spec_parser.review.automatic.check_plan` | 함수 | 원문 위치를 모두 확인할 수 있는 단위에만 대상을 배정한다. | [03-check_plan/design.md](03-check_plan/design.md) | [../../../../../../src/spec_parser/review/automatic.py](../../../../../../src/spec_parser/review/automatic.py) |
| 04 `spec_parser.review.automatic._related` | 함수 | 지적을 함께 대조해야 하는 소속과 요소 연결을 구한다. | [04-_related/design.md](04-_related/design.md) | [../../../../../../src/spec_parser/review/automatic.py](../../../../../../src/spec_parser/review/automatic.py) |
| 05 `spec_parser.review.automatic._conflict_index` | 함수 | 같은 표를 언급하거나 원문 영역을 공유하는 다른 지적을 찾기 위한 색인을 만든다. | [05-_conflict_index/design.md](05-_conflict_index/design.md) | [../../../../../../src/spec_parser/review/automatic.py](../../../../../../src/spec_parser/review/automatic.py) |
| 06 `spec_parser.review.automatic._conflicts` | 함수 | 현재 대상과 연결된 다른 지적 ID를 중복 없이 모은다. | [06-_conflicts/design.md](06-_conflicts/design.md) | [../../../../../../src/spec_parser/review/automatic.py](../../../../../../src/spec_parser/review/automatic.py) |
| 07 `spec_parser.review.automatic._result` | 함수 | 검수자의 명시적 응답과 실제 판독값, 남은 위험을 구분한다. | [07-_result/design.md](07-_result/design.md) | [../../../../../../src/spec_parser/review/automatic.py](../../../../../../src/spec_parser/review/automatic.py) |
| 08 `spec_parser.review.automatic.check_results` | 함수 | 현재 단위마다 적용 범위 전체와 다른 지적을 확인하고 항목별 결과를 반환한다. | [08-check_results/design.md](08-check_results/design.md) | [../../../../../../src/spec_parser/review/automatic.py](../../../../../../src/spec_parser/review/automatic.py) |
| 09 `spec_parser.review.automatic._coordinate` | 함수 | 같은 요소나 연결된 대상을 모두 각각 확인했을 때에만 서로의 경고를 해소할 수 있게 한다. | [09-_coordinate/design.md](09-_coordinate/design.md) | [../../../../../../src/spec_parser/review/automatic.py](../../../../../../src/spec_parser/review/automatic.py) |
| 10 `spec_parser.review.automatic.response_bindings` | 함수 | 새로 발견한 불일치와 불확실성이 과거의 기각에 가려지지 않도록 지적 처리 근거를 결합한다. | [10-response_bindings/design.md](10-response_bindings/design.md) | [../../../../../../src/spec_parser/review/automatic.py](../../../../../../src/spec_parser/review/automatic.py) |
| 11 `spec_parser.review.automatic._peer_groups` | 함수 | 같은 요소나 연결된 요소를 대조하는 결과의 위치를 함께 묶는다. | [11-_peer_groups/design.md](11-_peer_groups/design.md) | [../../../../../../src/spec_parser/review/automatic.py](../../../../../../src/spec_parser/review/automatic.py) |

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../19-targets/11-header_checks/design.md](../19-targets/11-header_checks/design.md) | 현재 머리글 대조 대상 선별 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../19-targets/01-checktarget/design.md](../19-targets/01-checktarget/design.md) | 대상 원문과 단위 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../01-types/34-unit/design.md](../../01-types/34-unit/design.md) | 검수할 범위 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../01-types/35-reviewrecord/design.md](../../01-types/35-reviewrecord/design.md) | 현재 유효한 검수 응답 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../01-types/04-issue/design.md](../../01-types/04-issue/design.md) | 충돌과 관련된 원문 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../01-types/design.md](../../01-types/design.md) | 정규 JSON과 지문 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 의존 모듈과 선언을 불러온다. 실패하면 초기화를 중단한다.
2. 아래 검증에 필요한 공개 이름을 하위 계약대로 구성한다. 직접 실행해도 사용자 작업을 시작하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 선언과 연결 | 새 프로세스에서 모듈을 읽는다. | 공개 이름이 준비되고 사용자 자료 접근과 외부 호출은 없다. | 실제 경로와 import 그래프 및 호출을 관찰한다. |
| 02 정상 | 완전한 일치·영향 단위 모두 성공 | 자동 해소에 사용할 수 있는 match | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 03 근거 부족 | 모순·미검수·판독값 차이·잘못된 원문 연결 | 원래 지적 유지 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
