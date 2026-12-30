# spec_parser.review.audit 소스 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 소스 파일이다.
- 이름은 `spec_parser.review.audit`이고 구현 위치는 [../../../../../../src/spec_parser/review/audit.py](../../../../../../src/spec_parser/review/audit.py)이다.
- 현재 지적과 대조 응답을 읽고 먼저 볼 대상부터 정리한다. 한 표의 여러 물리 지적은 표본을 뽑을 때 한 번만 센다.
- 파일은 의존 선언과 이름을 연결하고 개별 처리와 자료 구성을 하위 설계에 맡긴다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 사용한다. 검증한 한 시점의 문서·검수 기록을 읽어 평가한다. 추가 대조나 저장을 요청하지 않는다.

## 참조 계약

- [../01-state/03-explain/design.md](../01-state/03-explain/design.md)에서 현재 상태와 유효한 자동 해소 근거 계약을 따른다.
- [../21-automatic/08-check_results/design.md](../21-automatic/08-check_results/design.md)에서 항목별 대조와 충돌 계약을 따른다.
- [../07-triage/01-reviewcase/design.md](../07-triage/01-reviewcase/design.md)에서 지적을 함께 확인할 원문 위치 계약을 따른다.
- [../../01-types/44-snapshot/design.md](../../01-types/44-snapshot/design.md)에서 문서와 검수 기록 계약을 따른다.
- [../17-handoff/09-_units/design.md](../17-handoff/09-_units/design.md)에서 현재 실패한 단위와 실패 사유 계약을 따른다.

## 사용 조건과 보장

- 사용 전 같은 판의 문서와 기록이 들어 있는 Snapshot을 사용한다. 표본 수는 음수가 아닌 정수이고 추출 순서를 정하는 값은 부호 없는 64비트 정수다.
- 모듈을 읽으면 아래 선언을 사용할 수 있다. 읽기 실패 시 import 예외가 전파되며 파일이나 저장 기록을 변경하지 않는다.
- 실제 오류 수정과 승인에는 현재 버전을 다시 열어 확인한다. 표본은 처리의 정확성을 점검하는 별도 목록이며 자동 승인이나 정확도 추정값으로 사용하지 않는다.

## 공개 인터페이스

| 공개 이름 | 종류·역할 | 정의 위치·계약 | 공개 방식 |
| --- | --- | --- | --- |
| `AuditIssue` | 자료형 · 지적 한 건의 원문 안내와 이 목록에 들어온 이유를 나타낸다. | [01-auditissue/design.md](01-auditissue/design.md) | 직접 정의 |
| `AuditCase` | 자료형 · 함께 대조할 위치와 그 위치에 있는 지적별 사유를 연결한다. | [02-auditcase/design.md](02-auditcase/design.md) | 직접 정의 |
| `AuditMatch` | 자료형 · 자동으로 해소된 지적을 같은 대조 대상별로 모은다. | [03-auditmatch/design.md](03-auditmatch/design.md) | 직접 정의 |
| `ReviewAudit` | 자료형 · 한 판의 현재 상태와 직접 확인·검수 대기·실패·자동 해소·별도 점검 표본을 구분한다. | [04-reviewaudit/design.md](04-reviewaudit/design.md) | 직접 정의 |
| `review_audit` | 함수 · 현재 확인할 항목과 자동 해소 근거·표본을 상태 변경 없이 보고한다. | [10-review_audit/design.md](10-review_audit/design.md) | 직접 정의 |

## import·참조

| 가져오는 대상 | 원본·경로 | 가져오는 조건·시점 | 용도 |
| --- | --- | --- | --- |
| `annotations` | `__future__` | 모듈을 읽을 때 항상 | 타입 표기 지연 |
| `hashlib` | `hashlib` | 모듈을 읽을 때 항상 | 고정값을 반영한 순서 계산 |
| `defaultdict` | `collections` | 모듈을 읽을 때 항상 | 대조 방법별 모음 |
| `dataclass` | `dataclasses` | 모듈을 읽을 때 항상 | 변경할 수 없는 결과 선언 |
| `CheckResult, check_plan, check_results` | [../21-automatic/design.md](../21-automatic/design.md) | 모듈을 읽을 때 항상 | 검수 전 선별과 실제 대조 근거 |
| `HandoffUnit, _units` | [../17-handoff/design.md](../17-handoff/design.md) | 모듈을 읽을 때 항상 | 현재 검수 실패 식별 |
| `PreviewState, _state` | [../14-preview/design.md](../14-preview/design.md) | 모듈을 읽을 때 항상 | 단위 본문을 제외한 현재 상태 |
| `current_issues` | [../13-preview_evidence/design.md](../13-preview_evidence/design.md) | 모듈을 읽을 때 항상 | 현재 구조 지적과 원래 지적 확인 |
| `ReviewEvaluation, explain` | [../01-state/design.md](../01-state/design.md) | 모듈을 읽을 때 항상 | 현재 평가 한 번과 대조 근거 |
| `ReviewCase, group_issues` | [../07-triage/design.md](../07-triage/design.md) | 모듈을 읽을 때 항상 | 위치별 묶음 계산 |
| `DocumentData, DocumentSpec, Issue, ReviewError, Snapshot` | [../../01-types/design.md](../../01-types/design.md) | 모듈을 읽을 때 항상 | 원문 대상·지적과 검수 자료·오류 |

```python
from __future__ import annotations

import hashlib
from collections import defaultdict
from dataclasses import dataclass

from spec_parser.review.automatic import CheckResult, check_plan, check_results
from spec_parser.review.handoff import HandoffUnit, _units
from spec_parser.review.preview import PreviewState, _state
from spec_parser.review.preview_evidence import current_issues
from spec_parser.review.state import ReviewEvaluation, explain
from spec_parser.review.triage import ReviewCase, group_issues
from spec_parser.types import DocumentData, DocumentSpec, Issue, ReviewError, Snapshot
```

## 초기화·진입점

타입 표기는 지연 평가한다. 위 순서로 선언을 불러온 후 하위 정의를 등록한다. 별도 실행 진입점과 호출 간 공유하는 가변 상태가 없다.

## 상태·외부 변화

현재 입력을 읽어 별도 보고서 값만 만든다. 파일·검수 서비스·PDF·사람의 결정·승인 상태는 변경하지 않는다.

## 외부 형식

구조화한 메모리 값이다. 원래 검수 기록의 비밀 설정·원본 바이트·전체 요청을 복사하지 않는다.

## 하위 설계

| 번호·이름 | 종류 | 담당 범위 | 설계서 | 구현 위치 |
| --- | --- | --- | --- | --- |
| 01 `spec_parser.review.audit.AuditIssue` | 자료형 | 지적 한 건의 원문 안내와 이 목록에 들어온 이유를 나타낸다. | [01-auditissue/design.md](01-auditissue/design.md) | [../../../../../../src/spec_parser/review/audit.py](../../../../../../src/spec_parser/review/audit.py) |
| 02 `spec_parser.review.audit.AuditCase` | 자료형 | 함께 대조할 위치와 그 위치에 있는 지적별 사유를 연결한다. | [02-auditcase/design.md](02-auditcase/design.md) | [../../../../../../src/spec_parser/review/audit.py](../../../../../../src/spec_parser/review/audit.py) |
| 03 `spec_parser.review.audit.AuditMatch` | 자료형 | 자동으로 해소된 지적을 같은 대조 대상별로 모은다. | [03-auditmatch/design.md](03-auditmatch/design.md) | [../../../../../../src/spec_parser/review/audit.py](../../../../../../src/spec_parser/review/audit.py) |
| 04 `spec_parser.review.audit.ReviewAudit` | 자료형 | 한 판의 현재 상태와 직접 확인·검수 대기·실패·자동 해소·별도 점검 표본을 구분한다. | [04-reviewaudit/design.md](04-reviewaudit/design.md) | [../../../../../../src/spec_parser/review/audit.py](../../../../../../src/spec_parser/review/audit.py) |
| 05 `spec_parser.review.audit._checks` | 함수 | 현재 정책의 대조 결과 또는 지침 3을 적용할 때의 대조 계획을 구한다. | [05-_checks/design.md](05-_checks/design.md) | [../../../../../../src/spec_parser/review/audit.py](../../../../../../src/spec_parser/review/audit.py) |
| 06 `spec_parser.review.audit._reason` | 함수 | 현재 열린 지적이 직접 확인 또는 대기에 속하는 이유를 구분한다. | [06-_reason/design.md](06-_reason/design.md) | [../../../../../../src/spec_parser/review/audit.py](../../../../../../src/spec_parser/review/audit.py) |
| 07 `spec_parser.review.audit._cases` | 함수 | 한 목록의 지적을 현재 원문 위치와 대조 사유별로 정리한다. | [07-_cases/design.md](07-_cases/design.md) | [../../../../../../src/spec_parser/review/audit.py](../../../../../../src/spec_parser/review/audit.py) |
| 08 `spec_parser.review.audit._partition` | 함수 | 직접 확인·대기와 이미 해소된 ID를 현재 평가와 대조한다. | [08-_partition/design.md](08-_partition/design.md) | [../../../../../../src/spec_parser/review/audit.py](../../../../../../src/spec_parser/review/audit.py) |
| 09 `spec_parser.review.audit._sample` | 함수 | 확인 방법과 반복 위치에 따라 나눈 대상에서 순환하여 표본을 추출한다. | [09-_sample/design.md](09-_sample/design.md) | [../../../../../../src/spec_parser/review/audit.py](../../../../../../src/spec_parser/review/audit.py) |
| 10 `spec_parser.review.audit.review_audit` | 함수 | 현재 확인할 항목과 자동 해소 근거·표본을 상태 변경 없이 보고한다. | [10-review_audit/design.md](10-review_audit/design.md) | [../../../../../../src/spec_parser/review/audit.py](../../../../../../src/spec_parser/review/audit.py) |

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../01-state/03-explain/design.md](../01-state/03-explain/design.md) | 현재 상태와 유효한 자동 해소 근거 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../21-automatic/08-check_results/design.md](../21-automatic/08-check_results/design.md) | 항목별 대조와 충돌 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../07-triage/01-reviewcase/design.md](../07-triage/01-reviewcase/design.md) | 지적을 함께 확인할 원문 위치 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../01-types/44-snapshot/design.md](../../01-types/44-snapshot/design.md) | 문서와 검수 기록 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../17-handoff/09-_units/design.md](../17-handoff/09-_units/design.md) | 현재 실패한 단위와 실패 사유 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 의존 모듈과 선언을 불러온다. 실패하면 초기화를 중단한다.
2. 아래 검증에 필요한 공개 이름을 하위 계약대로 구성한다. 직접 실행해도 사용자 작업을 시작하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 선언과 연결 | 새 프로세스에서 모듈을 읽는다. | 공개 이름이 준비되고 사용자 자료 접근과 외부 호출은 없다. | 실제 경로와 import 그래프 및 호출을 관찰한다. |
| 02 분할 | 대기·오류·실패·자동 해소가 공존 | 현재 열린 ID가 직접 확인·대기·실패로 빠짐없이 나뉘고 표본·자동 해소와 겹치지 않는다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 03 승인 | 현재 승인이 유효한 표와 표본 | 승인 상태 그대로 별도 점검 대상을 볼 수 있다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
