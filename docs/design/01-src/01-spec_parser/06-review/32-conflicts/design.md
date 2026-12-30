# spec_parser.review.conflicts 소스 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 소스 파일이다.
- 이름은 `spec_parser.review.conflicts`이고 구현 위치는 [../../../../../../src/spec_parser/review/conflicts.py](../../../../../../src/spec_parser/review/conflicts.py)이다.
- 직접 확인할 지적 중 서로의 대조를 보류하게 한 항목을 원래 묶음과 연결한다.
- 파일은 의존 선언과 이름을 연결하고 개별 처리와 자료 구성을 하위 설계에 맡긴다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 사용한다. 같은 시점의 보고서에서 실제 보류 근거만 사용한다. 비슷한 문구나 같은 쪽에 있다는 이유로 다른 묶음을 합치지 않는다.

## 참조 계약

- [../22-audit/04-reviewaudit/design.md](../22-audit/04-reviewaudit/design.md)에서 직접 확인과 대기·자동 해소를 구분한 현재 목록 계약을 따른다.
- [../21-automatic/01-checkresult/design.md](../21-automatic/01-checkresult/design.md)에서 보류 상태와 관련된 다른 지적 계약을 따른다.
- [../../01-types/53-reviewerror/design.md](../../01-types/53-reviewerror/design.md)에서 현재 목록의 지적·묶음이 중복되거나 보류 근거가 없는 오류 계약을 따른다.

## 사용 조건과 보장

- 사용 전 한 판의 같은 시점에서 구한 직접 확인 목록과 충돌 정보를 사용한다.
- 모듈을 읽으면 아래 선언을 사용할 수 있다. 읽기 실패 시 import 예외가 전파되며 파일이나 저장 기록을 변경하지 않는다.
- 사용자는 목록의 순서를 참고해 원문과 실제 근거를 확인한다. 판독·수정·재검토 뒤에는 새 상태로 다시 계산한다.

## 공개 인터페이스

| 공개 이름 | 종류·역할 | 정의 위치·계약 | 공개 방식 |
| --- | --- | --- | --- |
| `ConflictBatch` | 자료형 · 충돌 관계로 연결된 원래 검토 묶음과 그 안의 작업 순서를 보존한다. | [01-conflictbatch/design.md](01-conflictbatch/design.md) | 직접 정의 |
| `conflict_batches` | 함수 · 사람이 볼 현재 목록에서 관련 지적 때문에 보류되는 원문 위치와 먼저 볼 묶음을 찾는다. | [04-conflict_batches/design.md](04-conflict_batches/design.md) | 직접 정의 |

## import·참조

| 가져오는 대상 | 원본·경로 | 가져오는 조건·시점 | 용도 |
| --- | --- | --- | --- |
| `annotations` | `__future__` | 모듈을 읽을 때 항상 | 타입 표기 지연 |
| `defaultdict` | `collections` | 모듈을 읽을 때 항상 | 한 원문에 대응하는 인접 묶음과 지적 |
| `dataclass` | `dataclasses` | 모듈을 읽을 때 항상 | 불변의 확인 순서 |
| `ReviewAudit` | [../22-audit/design.md](../22-audit/design.md) | 모듈을 읽을 때 항상 | 현재 검수 목록 |
| `ReviewError` | [../../01-types/design.md](../../01-types/design.md) | 모듈을 읽을 때 항상 | 현재 목록의 근거 불일치 |

```python
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass

from spec_parser.review.audit import ReviewAudit
from spec_parser.types import ReviewError
```

## 초기화·진입점

타입 표기는 지연 평가한다. 위 순서로 선언을 불러온 후 하위 정의를 등록한다. 별도 실행 진입점과 호출 간 공유하는 가변 상태가 없다.

## 상태·외부 변화

표시 자료만 생성하고 검수·원문·사용자의 판단과 외부 상태를 변경하지 않는다.

## 외부 형식

판 안의 원래 묶음 ID와 지적 ID를 구분해 사용한다. 여러 판의 지적을 섞거나 판 간에 결정을 복제하지 않는다.

## 하위 설계

| 번호·이름 | 종류 | 담당 범위 | 설계서 | 구현 위치 |
| --- | --- | --- | --- | --- |
| 01 `spec_parser.review.conflicts.ConflictBatch` | 자료형 | 충돌 관계로 연결된 원래 검토 묶음과 그 안의 작업 순서를 보존한다. | [01-conflictbatch/design.md](01-conflictbatch/design.md) | [../../../../../../src/spec_parser/review/conflicts.py](../../../../../../src/spec_parser/review/conflicts.py) |
| 02 `spec_parser.review.conflicts._batches` | 함수 | 보류별로 실제 원인과 원래 묶음을 연결하고 서로 겹치지 않는 범위를 찾는다. | [02-_batches/design.md](02-_batches/design.md) | [../../../../../../src/spec_parser/review/conflicts.py](../../../../../../src/spec_parser/review/conflicts.py) |
| 03 `spec_parser.review.conflicts._batch` | 함수 | 한 연결 범위에서 원인, 함께 볼 항목, 다시 계산할 항목을 중복 없이 구분한다. | [03-_batch/design.md](03-_batch/design.md) | [../../../../../../src/spec_parser/review/conflicts.py](../../../../../../src/spec_parser/review/conflicts.py) |
| 04 `spec_parser.review.conflicts.conflict_batches` | 함수 | 사람이 볼 현재 목록에서 관련 지적 때문에 보류되는 원문 위치와 먼저 볼 묶음을 찾는다. | [04-conflict_batches/design.md](04-conflict_batches/design.md) | [../../../../../../src/spec_parser/review/conflicts.py](../../../../../../src/spec_parser/review/conflicts.py) |

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../22-audit/04-reviewaudit/design.md](../22-audit/04-reviewaudit/design.md) | 직접 확인과 대기·자동 해소를 구분한 현재 목록 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../21-automatic/01-checkresult/design.md](../21-automatic/01-checkresult/design.md) | 보류 상태와 관련된 다른 지적 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../01-types/53-reviewerror/design.md](../../01-types/53-reviewerror/design.md) | 현재 목록의 지적·묶음이 중복되거나 보류 근거가 없는 오류 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 의존 모듈과 선언을 불러온다. 실패하면 초기화를 중단한다.
2. 아래 검증에 필요한 공개 이름을 하위 계약대로 구성한다. 직접 실행해도 사용자 작업을 시작하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 선언과 연결 | 새 프로세스에서 모듈을 읽는다. | 공개 이름이 준비되고 사용자 자료 접근과 외부 호출은 없다. | 실제 경로와 import 그래프 및 호출을 관찰한다. |
| 02 묶음 | 다대다 관계와 순환, 직접 확인 대상 밖의 근거 | 연결된 범위가 겹치지 않고 보류된 지적·원인과 외부 근거가 보존된다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
