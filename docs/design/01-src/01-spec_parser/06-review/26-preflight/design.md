# spec_parser.review.preflight 소스 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 소스 파일이다.
- 이름은 `spec_parser.review.preflight`이고 구현 위치는 [../../../../../../src/spec_parser/review/preflight.py](../../../../../../src/spec_parser/review/preflight.py)이다.
- 사용자가 검수를 실행하기 전에 요청 범위와 전송량·호출 상한을 현재 작업본으로 확인한다.
- 파일은 의존 선언과 이름을 연결하고 개별 처리와 자료 구성을 하위 설계에 맡긴다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 사용한다. 이미 읽은 저장 세대의 로컬 계산이다. 공급자 기능·통신·인증·비용·판독 정확도는 확인하지 않는다. 검수 기록·수정·승인·게시를 만들지 않는다.

## 참조 계약

- [../../01-types/45-storedsnapshot/design.md](../../01-types/45-storedsnapshot/design.md)에서 선택한 세대와 원문 계약을 따른다.
- [../../01-types/32-reviewconfig/design.md](../../01-types/32-reviewconfig/design.md)에서 설정과 전송 상한 계약을 따른다.
- [../../01-types/33-reviewpolicy/design.md](../../01-types/33-reviewpolicy/design.md)에서 검수 정책과 지침 계약을 따른다.
- [../../01-types/34-unit/design.md](../../01-types/34-unit/design.md)에서 쪽·요소·본문 지문 계약을 따른다.
- [../../01-types/53-reviewerror/design.md](../../01-types/53-reviewerror/design.md)에서 검수 입력 오류 계약을 따른다.
- [../02-inspect/03-_request_policy/design.md](../02-inspect/03-_request_policy/design.md)에서 인증하지 않는 공통 입력 검사 계약을 따른다.
- [../02-inspect/04-_instructions/design.md](../02-inspect/04-_instructions/design.md)에서 전송 지침 계약을 따른다.
- [../02-inspect/06-_request_body/design.md](../02-inspect/06-_request_body/design.md)에서 실제와 같은 요청 바이트 계약을 따른다.
- [../01-state/02-reviewevaluation/design.md](../01-state/02-reviewevaluation/design.md)에서 현재 단위와 성공·대조 목록 계약을 따른다.
- [../01-state/03-explain/design.md](../01-state/03-explain/design.md)에서 준비한 정책의 평가 계약을 따른다.
- [../01-state/01-evaluate/design.md](../01-state/01-evaluate/design.md)에서 원래 정책의 평가 계약을 따른다.
- [../14-preview/01-previewstate/design.md](../14-preview/01-previewstate/design.md)에서 이력과 상태 요약 계약을 따른다.
- [../14-preview/05-_state/design.md](../14-preview/05-_state/design.md)에서 평가 요약 생성 계약을 따른다.
- [../20-protocol/01-check_request/design.md](../20-protocol/01-check_request/design.md)에서 단위별 추가 확인 계약을 따른다.
- [../02-inspect/07-_scope_keys/design.md](../02-inspect/07-_scope_keys/design.md)에서 검수 범위와 확인 목록 지문 계약을 따른다.

## 사용 조건과 보장

- 사용 전 무결성을 확인한 현재 저장본과 선택한 제공자의 실행 설정을 준비한다. 호출 중 설정이나 저장 자료를 직접 변경하지 않는다.
- 모듈을 읽으면 아래 선언을 사용할 수 있다. 읽기 실패 시 import 예외가 전파되며 파일이나 저장 기록을 변경하지 않는다.
- 같은 원본·버전·설정·렌더 환경에서 해석한다. 예상량은 사용 허가나 실제 과금 내역으로 쓸 수 없다. 원문 전송 허용 여부와 비용은 호출자가 확인한다.

## 공개 인터페이스

| 공개 이름 | 종류·역할 | 정의 위치·계약 | 공개 방식 |
| --- | --- | --- | --- |
| `PlannedUnit` | 자료형 · 선택한 설정의 단위 하나에서 전송 여부와 측정 결과를 기록한다. | [01-plannedunit/design.md](01-plannedunit/design.md) | 직접 정의 |
| `ReviewPlan` | 자료형 · 기존 상태와 선택한 정책의 검수 범위 및 이번 전송량의 한계를 보존한다. | [02-reviewplan/design.md](02-reviewplan/design.md) | 직접 정의 |
| `preview_review` | 함수 · 검수 전송·기록 없이 현재 저장 세대에서 선택할 정책과 요청 범위를 확인한다. | [04-preview_review/design.md](04-preview_review/design.md) | 직접 정의 |
| `select_review_units` | 함수 · 대기 지적의 원문 대조에 필요한 미검수 단위를 중복 없이 지정한다. | [05-select_review_units/design.md](05-select_review_units/design.md) | 직접 정의 |

## import·참조

| 가져오는 대상 | 원본·경로 | 가져오는 조건·시점 | 용도 |
| --- | --- | --- | --- |
| `annotations` | `__future__` | 모듈을 읽을 때 항상 | 지연 타입 표기 |
| `hashlib, json` | `Python 표준 라이브러리` | 모듈을 읽을 때 항상 | 요청 지문 |
| `Counter` | `collections` | 모듈을 읽을 때 항상 | 쪽의 남은 사용 횟수와 코드별 확인 수 |
| `asdict, dataclass, replace` | `dataclasses` | 모듈을 읽을 때 항상 | 세대의 정책 변경 가정과 결과 자료 |
| `Literal` | `typing` | 모듈을 읽을 때 항상 | 단위별 상태 |
| `_instructions, _request_body, _request_policy, _scope_keys` | [../02-inspect/design.md](../02-inspect/design.md) | 모듈을 읽을 때 항상 | 설정·범위와 본문 준비 |
| `PreviewState, _state` | [../14-preview/design.md](../14-preview/design.md) | 모듈을 읽을 때 항상 | 원본과 선택 정책의 요약 |
| `check_request` | [../20-protocol/design.md](../20-protocol/design.md) | 모듈을 읽을 때 항상 | 대상별 추가 확인 요청 |
| `ReviewEvaluation, evaluate, explain` | [../01-state/design.md](../01-state/design.md) | 모듈을 읽을 때 항상 | 현재 기록과 선택한 검수 설정 평가 |
| `ReviewConfig, ReviewError, ReviewPolicy, StoredSnapshot` | [../../01-types/design.md](../../01-types/design.md) | 모듈을 읽을 때 항상 | 저장 세대·정책과 오류 |

```python
from __future__ import annotations

import hashlib
import json
from collections import Counter
from dataclasses import asdict, dataclass, replace
from typing import Literal

from spec_parser.review.inspect import _instructions, _request_body, _request_policy, _scope_keys
from spec_parser.review.preview import PreviewState, _state
from spec_parser.review.protocol import check_request
from spec_parser.review.state import ReviewEvaluation, evaluate, explain
from spec_parser.types import ReviewConfig, ReviewError, ReviewPolicy, StoredSnapshot
```

## 초기화·진입점

타입 표기는 지연 평가한다. 위 순서로 선언을 불러온 후 하위 정의를 등록한다. 별도 실행 진입점과 호출 간 공유하는 가변 상태가 없다.

## 상태·외부 변화

입력과 저장본을 바꾸지 않는다. 원문과 임시 요청은 호출 중 메모리에서만 다룬다. 지정한 인증 환경 변수를 조회하지 않고 외부 전송·프로세스 실행·파일 쓰기를 하지 않는다.

## 외부 형식

요청 바이트는 검수 실행과 같은 UTF-8 JSON 본문 기준이다. 인증 헤더나 네트워크 부가 자료는 제외한다. 결과에 실제 요청 본문·원문·프롬프트·주소·모델명·인증 값과 사용자 설정 문자열을 넣지 않는다. 이미지 쪽과 함께 전달되는 절 제목의 기준 쪽을 분리해 기록한다.

## 하위 설계

| 번호·이름 | 종류 | 담당 범위 | 설계서 | 구현 위치 |
| --- | --- | --- | --- | --- |
| 01 `spec_parser.review.preflight.PlannedUnit` | 자료형 | 선택한 설정의 단위 하나에서 전송 여부와 측정 결과를 기록한다. | [01-plannedunit/design.md](01-plannedunit/design.md) | [../../../../../../src/spec_parser/review/preflight.py](../../../../../../src/spec_parser/review/preflight.py) |
| 02 `spec_parser.review.preflight.ReviewPlan` | 자료형 | 기존 상태와 선택한 정책의 검수 범위 및 이번 전송량의 한계를 보존한다. | [02-reviewplan/design.md](02-reviewplan/design.md) | [../../../../../../src/spec_parser/review/preflight.py](../../../../../../src/spec_parser/review/preflight.py) |
| 03 `spec_parser.review.preflight._plan_units` | 함수 | 재사용·호출 제한·로컬 측정 제한을 구분하면서 실제 전송할 바이트를 계산한다. | [03-_plan_units/design.md](03-_plan_units/design.md) | [../../../../../../src/spec_parser/review/preflight.py](../../../../../../src/spec_parser/review/preflight.py) |
| 04 `spec_parser.review.preflight.preview_review` | 함수 | 검수 전송·기록 없이 현재 저장 세대에서 선택할 정책과 요청 범위를 확인한다. | [04-preview_review/design.md](04-preview_review/design.md) | [../../../../../../src/spec_parser/review/preflight.py](../../../../../../src/spec_parser/review/preflight.py) |
| 05 `spec_parser.review.preflight.select_review_units` | 함수 | 대기 지적의 원문 대조에 필요한 미검수 단위를 중복 없이 지정한다. | [05-select_review_units/design.md](05-select_review_units/design.md) | [../../../../../../src/spec_parser/review/preflight.py](../../../../../../src/spec_parser/review/preflight.py) |

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../01-types/45-storedsnapshot/design.md](../../01-types/45-storedsnapshot/design.md) | 선택한 세대와 원문 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../01-types/32-reviewconfig/design.md](../../01-types/32-reviewconfig/design.md) | 설정과 전송 상한 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../01-types/33-reviewpolicy/design.md](../../01-types/33-reviewpolicy/design.md) | 검수 정책과 지침 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../01-types/34-unit/design.md](../../01-types/34-unit/design.md) | 쪽·요소·본문 지문 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../01-types/53-reviewerror/design.md](../../01-types/53-reviewerror/design.md) | 검수 입력 오류 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../02-inspect/03-_request_policy/design.md](../02-inspect/03-_request_policy/design.md) | 인증하지 않는 공통 입력 검사 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../02-inspect/04-_instructions/design.md](../02-inspect/04-_instructions/design.md) | 전송 지침 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../02-inspect/06-_request_body/design.md](../02-inspect/06-_request_body/design.md) | 실제와 같은 요청 바이트 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../01-state/02-reviewevaluation/design.md](../01-state/02-reviewevaluation/design.md) | 현재 단위와 성공·대조 목록 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../01-state/03-explain/design.md](../01-state/03-explain/design.md) | 준비한 정책의 평가 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../01-state/01-evaluate/design.md](../01-state/01-evaluate/design.md) | 원래 정책의 평가 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../14-preview/01-previewstate/design.md](../14-preview/01-previewstate/design.md) | 이력과 상태 요약 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../14-preview/05-_state/design.md](../14-preview/05-_state/design.md) | 평가 요약 생성 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../20-protocol/01-check_request/design.md](../20-protocol/01-check_request/design.md) | 단위별 추가 확인 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../02-inspect/07-_scope_keys/design.md](../02-inspect/07-_scope_keys/design.md) | 검수 범위와 확인 목록 지문 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 의존 모듈과 선언을 불러온다. 실패하면 초기화를 중단한다.
2. 아래 검증에 필요한 공개 이름을 하위 계약대로 구성한다. 직접 실행해도 사용자 작업을 시작하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 선언과 연결 | 새 프로세스에서 모듈을 읽는다. | 공개 이름이 준비되고 사용자 자료 접근과 외부 호출은 없다. | 실제 경로와 import 그래프 및 호출을 관찰한다. |
| 02 공통 전송 형식 | 같은 원문·설정·이력으로 미리보기와 외부 통신을 차단한 실행 | 전송 직전의 단위 번호·순서·지문·바이트와 실패 위치가 일치한다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 03 격리 | 가짜 인증 값, 미측정과 실제 크기 측정 | 인증 조회·프로세스 실행·외부 전송·파일 기록이 없다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
