# spec_parser.review.handoff 소스 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 소스 파일이다.
- 이름은 `spec_parser.review.handoff`이고 구현 위치는 [../../../../../../src/spec_parser/review/handoff.py](../../../../../../src/spec_parser/review/handoff.py)이다.
- 같은 계보의 두 세대를 확인하고 남은 검수와 승인 조건, 지적과 별도 원문 질문을 분리한다.
- 파일은 의존 선언과 이름을 연결하고 개별 처리와 자료 구성을 하위 설계에 맡긴다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 사용한다. 독립 검수·승인 호출의 준비 상태를 읽는 기능이다. 외부 서비스 연결, 수정, 승인과 보고서 저장을 하지 않는다.

## 참조 계약

- [../../05-bundle_store/04-working/11-_lineage/design.md](../../05-bundle_store/04-working/11-_lineage/design.md)에서 확인한 사본과 직전 세대 계약을 따른다.
- [../../05-bundle_store/01-load/02-_load_version/design.md](../../05-bundle_store/01-load/02-_load_version/design.md)에서 직전 세대 복원 계약을 따른다.
- [../../08-confirmed/design.md](../../08-confirmed/design.md)에서 해당 반영 결과 재확인 계약을 따른다.
- [../01-state/01-evaluate/design.md](../01-state/01-evaluate/design.md)에서 실제 상태·단위·검수 기록과 승인 판정 계약을 따른다.
- [../14-preview/design.md](../14-preview/design.md)에서 근거와 대상·검수 상태 요약 계약을 따른다.
- [../08-feedback/design.md](../08-feedback/design.md)에서 발행한 질문과 원문 기준 계약을 따른다.
- [../../01-types/design.md](../../01-types/design.md)에서 문서와 오류의 공통 정의 계약을 따른다.

## 사용 조건과 보장

- 사용 전 원본과 그 작업 사본을 준비한다. 특정 반영의 인계가 필요하면 그 결과의 확인 정보를 그대로 사용한다.
- 모듈을 읽으면 아래 선언을 사용할 수 있다. 읽기 실패 시 import 예외가 전파되며 파일이나 저장 기록을 변경하지 않는다.
- 호출자는 필요한 재검수와 최종 승인을 각각 따로 요청한다. 이후 다른 세대가 게시됐다면 다시 확인한다.

## 공개 인터페이스

| 공개 이름 | 종류·역할 | 정의 위치·계약 | 공개 방식 |
| --- | --- | --- | --- |
| `HandoffIssue` | 자료형 · 현재와 직전 세대의 일반 지적 한 건을 구분한다. | [01-handoffissue/design.md](01-handoffissue/design.md) | 직접 정의 |
| `HandoffUnit` | 자료형 · 현재 필수 검수 단위의 성공 재사용 여부와 검수 필요 사유를 표시한다. | [02-handoffunit/design.md](02-handoffunit/design.md) | 직접 정의 |
| `HandoffQuestion` | 자료형 · 판본별 원문 질문과 지적의 참고 관계만 전달한다. | [03-handoffquestion/design.md](03-handoffquestion/design.md) | 직접 정의 |
| `ReviewHandoff` | 자료형 · 한 판의 재개봉 시점에 검수·승인을 이어 갈 근거를 제공한다. | [04-reviewhandoff/design.md](04-reviewhandoff/design.md) | 직접 정의 |
| `review_handoff` | 함수 · 실제로 다시 연 결과의 지적·검수·승인·질문을 읽기 전용으로 인계한다. | [15-review_handoff/design.md](15-review_handoff/design.md) | 직접 정의 |

## import·참조

| 가져오는 대상 | 원본·경로 | 가져오는 조건·시점 | 용도 |
| --- | --- | --- | --- |
| `annotations` | `__future__` | 모듈을 읽을 때 항상 | 타입 표기 지연 |
| `hashlib` | `hashlib` | 모듈을 읽을 때 항상 | 검수 정책·실패 표시·원문 지문 |
| `dataclass` | `dataclasses` | 모듈을 읽을 때 항상 | 결과 자료형 |
| `Path, Literal` | `pathlib, typing` | 모듈을 읽을 때 항상 | 입력 경로와 분류 |
| `_load_version` | [../../05-bundle_store/01-load/design.md](../../05-bundle_store/01-load/design.md) | 모듈을 읽을 때 항상 | 원본과 직전 세대 대조 |
| `_lineage` | [../../05-bundle_store/04-working/design.md](../../05-bundle_store/04-working/design.md) | 모듈을 읽을 때 항상 | 현재 사본의 계보 |
| `ApplicationReceipt, recheck_application` | [../../08-confirmed/design.md](../../08-confirmed/design.md) | 모듈을 읽을 때 항상 | 현재 반영 결과 재확인 |
| `PublishedItem, PublishedList, _canonical, _index_publications` | [../08-feedback/design.md](../08-feedback/design.md) | 모듈을 읽을 때 항상 | 발행 목록과 질문의 형식·중복·바이트 대조 |
| `PreviewState, _assessment, _state` | [../14-preview/design.md](../14-preview/design.md) | 모듈을 읽을 때 항상 | 전체 평가에서 필요한 지표만 유지 |
| `current_issues` | [../13-preview_evidence/design.md](../13-preview_evidence/design.md) | 모듈을 읽을 때 항상 | 이력과 현재 구조 지적 복원 |
| `group_issues` | [../07-triage/design.md](../07-triage/design.md) | 모듈을 읽을 때 항상 | 실제 지적과 쪽 연결 |
| `Assessment, DocumentSpec, ReviewError, Snapshot, StoreError, StoredSnapshot, Unit` | [../../01-types/design.md](../../01-types/design.md) | 모듈을 읽을 때 항상 | 문서·평가·저장 오류 처리 |

```python
from __future__ import annotations

import hashlib
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from spec_parser.bundle_store.load import _load_version
from spec_parser.bundle_store.working import _lineage
from spec_parser.confirmed import ApplicationReceipt, recheck_application
from spec_parser.review.feedback import PublishedItem, PublishedList, _canonical, _index_publications
from spec_parser.review.preview import PreviewState, _assessment, _state
from spec_parser.review.preview_evidence import current_issues
from spec_parser.review.triage import group_issues
from spec_parser.types import Assessment, DocumentSpec, ReviewError, Snapshot, StoreError, StoredSnapshot, Unit
```

## 초기화·진입점

타입 표기는 지연 평가한다. 위 순서로 선언을 불러온 후 하위 정의를 등록한다. 별도 실행 진입점과 호출 간 공유하는 가변 상태가 없다.

## 상태·외부 변화

기존 묶음을 읽고 호출 중에만 자료를 보유한다. 읽기가 끝나는 즉시 파일을 닫으며 원본·묶음·화면·검수 서비스에 쓰지 않는다.

## 외부 형식

기존 저장 세대·승인과 발행 목록의 형식을 유지한다. 본문이나 검수 응답 전체는 인계에 담지 않는다.

## 하위 설계

| 번호·이름 | 종류 | 담당 범위 | 설계서 | 구현 위치 |
| --- | --- | --- | --- | --- |
| 01 `spec_parser.review.handoff.HandoffIssue` | 자료형 | 현재와 직전 세대의 일반 지적 한 건을 구분한다. | [01-handoffissue/design.md](01-handoffissue/design.md) | [../../../../../../src/spec_parser/review/handoff.py](../../../../../../src/spec_parser/review/handoff.py) |
| 02 `spec_parser.review.handoff.HandoffUnit` | 자료형 | 현재 필수 검수 단위의 성공 재사용 여부와 검수 필요 사유를 표시한다. | [02-handoffunit/design.md](02-handoffunit/design.md) | [../../../../../../src/spec_parser/review/handoff.py](../../../../../../src/spec_parser/review/handoff.py) |
| 03 `spec_parser.review.handoff.HandoffQuestion` | 자료형 | 판본별 원문 질문과 지적의 참고 관계만 전달한다. | [03-handoffquestion/design.md](03-handoffquestion/design.md) | [../../../../../../src/spec_parser/review/handoff.py](../../../../../../src/spec_parser/review/handoff.py) |
| 04 `spec_parser.review.handoff.ReviewHandoff` | 자료형 | 한 판의 재개봉 시점에 검수·승인을 이어 갈 근거를 제공한다. | [04-reviewhandoff/design.md](04-reviewhandoff/design.md) | [../../../../../../src/spec_parser/review/handoff.py](../../../../../../src/spec_parser/review/handoff.py) |
| 05 `spec_parser.review.handoff._versions` | 함수 | 작업 사본의 현재 세대와 대조할 직전 세대를 확인한다. | [05-_versions/design.md](05-_versions/design.md) | [../../../../../../src/spec_parser/review/handoff.py](../../../../../../src/spec_parser/review/handoff.py) |
| 06 `spec_parser.review.handoff._policy` | 함수 | 검수 기록과 대조할 정책 지문을 구한다. | [06-_policy/design.md](06-_policy/design.md) | [../../../../../../src/spec_parser/review/handoff.py](../../../../../../src/spec_parser/review/handoff.py) |
| 07 `spec_parser.review.handoff._failure_id` | 함수 | 현재 검수에 실패한 표시를 기존 평가와 같은 단위에 연결한다. | [07-_failure_id/design.md](07-_failure_id/design.md) | [../../../../../../src/spec_parser/review/handoff.py](../../../../../../src/spec_parser/review/handoff.py) |
| 08 `spec_parser.review.handoff._missing_reason` | 함수 | 성공과 현재 실패 기록이 모두 없는 단위의 미검수 사유를 분류한다. | [08-_missing_reason/design.md](08-_missing_reason/design.md) | [../../../../../../src/spec_parser/review/handoff.py](../../../../../../src/spec_parser/review/handoff.py) |
| 09 `spec_parser.review.handoff._units` | 함수 | 현재 요청에 필요한 단위마다 재사용 가능한 성공과 실패·미검수를 대조한다. | [09-_units/design.md](09-_units/design.md) | [../../../../../../src/spec_parser/review/handoff.py](../../../../../../src/spec_parser/review/handoff.py) |
| 10 `spec_parser.review.handoff._issue_rows` | 함수 | 열린 ID를 이력과 현행 구조 지적의 원문 위치에 대응시킨다. | [10-_issue_rows/design.md](10-_issue_rows/design.md) | [../../../../../../src/spec_parser/review/handoff.py](../../../../../../src/spec_parser/review/handoff.py) |
| 11 `spec_parser.review.handoff._issues` | 함수 | 일반 지적의 변화와 검수 실패 신호가 수치에 중복되지 않도록 분리한다. | [11-_issues/design.md](11-_issues/design.md) | [../../../../../../src/spec_parser/review/handoff.py](../../../../../../src/spec_parser/review/handoff.py) |
| 12 `spec_parser.review.handoff._question` | 함수 | 한 원문 질문의 발행 위치와 현재 관련 지적을 대조한다. | [12-_question/design.md](12-_question/design.md) | [../../../../../../src/spec_parser/review/handoff.py](../../../../../../src/spec_parser/review/handoff.py) |
| 13 `spec_parser.review.handoff._published` | 함수 | 발행 화면에서 선택한 판과 원본 기준을 대조한 뒤 별도 질문을 한 번씩 고른다. | [13-_published/design.md](13-_published/design.md) | [../../../../../../src/spec_parser/review/handoff.py](../../../../../../src/spec_parser/review/handoff.py) |
| 14 `spec_parser.review.handoff._questions` | 함수 | 원본 기준의 발행 질문과 현재 자료의 상태를 분리해 보존한다. | [14-_questions/design.md](14-_questions/design.md) | [../../../../../../src/spec_parser/review/handoff.py](../../../../../../src/spec_parser/review/handoff.py) |
| 15 `spec_parser.review.handoff.review_handoff` | 함수 | 실제로 다시 연 결과의 지적·검수·승인·질문을 읽기 전용으로 인계한다. | [15-review_handoff/design.md](15-review_handoff/design.md) | [../../../../../../src/spec_parser/review/handoff.py](../../../../../../src/spec_parser/review/handoff.py) |

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../05-bundle_store/04-working/11-_lineage/design.md](../../05-bundle_store/04-working/11-_lineage/design.md) | 확인한 사본과 직전 세대 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../05-bundle_store/01-load/02-_load_version/design.md](../../05-bundle_store/01-load/02-_load_version/design.md) | 직전 세대 복원 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../08-confirmed/design.md](../../08-confirmed/design.md) | 해당 반영 결과 재확인 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../01-state/01-evaluate/design.md](../01-state/01-evaluate/design.md) | 실제 상태·단위·검수 기록과 승인 판정 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../14-preview/design.md](../14-preview/design.md) | 근거와 대상·검수 상태 요약 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../08-feedback/design.md](../08-feedback/design.md) | 발행한 질문과 원문 기준 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../01-types/design.md](../../01-types/design.md) | 문서와 오류의 공통 정의 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 의존 모듈과 선언을 불러온다. 실패하면 초기화를 중단한다.
2. 아래 검증에 필요한 공개 이름을 하위 계약대로 구성한다. 직접 실행해도 사용자 작업을 시작하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 선언과 연결 | 새 프로세스에서 모듈을 읽는다. | 공개 이름이 준비되고 사용자 자료 접근과 외부 호출은 없다. | 실제 경로와 import 그래프 및 호출을 관찰한다. |
| 02 재개봉 결과 | 서로 다른 두 세대의 사본 | 이전과 현재의 열린 지적 및 검수 단위를 구별한다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 03 종료 조건 | 미검수·검수 실패·정책 없음·승인 대기·승인 유지 | 기존 평가와 상태가 같고 실제 처리 없이 다음 작업을 알 수 있다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
