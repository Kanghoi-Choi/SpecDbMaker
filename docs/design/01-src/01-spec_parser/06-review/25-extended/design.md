# spec_parser.review.extended 소스 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 소스 파일이다.
- 이름은 `spec_parser.review.extended`이고 구현 위치는 [../../../../../../src/spec_parser/review/extended.py](../../../../../../src/spec_parser/review/extended.py)이다.
- 기존 검수 단위를 유지하면서 한 쪽의 추가 대조와 연속한 두 쪽의 경계 대조를 각 위치에 한 번씩 배정한다.
- 파일은 의존 선언과 이름을 연결하고 개별 처리와 자료 구성을 하위 설계에 맡긴다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 사용한다. 추가 확인을 명시적으로 허용한 검수에서만 사용한다. 실제 판독·검수 상태 변경이나 승인 처리는 맡지 않는다.

## 참조 계약

- [../../01-types/34-unit/design.md](../../01-types/34-unit/design.md)에서 단위 구성과 본문 지문 계약을 따른다.
- [../../01-types/27-documentdata/design.md](../../01-types/27-documentdata/design.md)에서 현재 문서와 위치 계약을 따른다.
- [../24-content_checks/09-content_checks/design.md](../24-content_checks/09-content_checks/design.md)에서 확장할 원문 대조 후보 계약을 따른다.
- [../21-automatic/03-check_plan/design.md](../21-automatic/03-check_plan/design.md)에서 기존 머리글 배정 계약을 따른다.
- [../21-automatic/02-_owners/design.md](../21-automatic/02-_owners/design.md)에서 위치별 소유자 계약을 따른다.
- [../19-targets/01-checktarget/design.md](../19-targets/01-checktarget/design.md)에서 대조 범위와 원문 확인 자료 계약을 따른다.
- [../33-linked/04-linked_targets/design.md](../33-linked/04-linked_targets/design.md)에서 연결된 경계의 원문 범위와 대조 순서 계약을 따른다.

## 사용 조건과 보장

- 사용 전 현재 문서와 대상을 검사하고 전체 쪽·병합 단위를 기존 방식으로 준비한다. 이미 배정한 경계 단위를 중복 입력하지 않는다.
- 모듈을 읽으면 아래 선언을 사용할 수 있다. 읽기 실패 시 import 예외가 전파되며 파일이나 저장 기록을 변경하지 않는다.
- 검수 정책 선택과 성공·오류·현재 응답의 유효성, 상태와 승인 판단은 호출자가 담당한다.

## 공개 인터페이스

| 공개 이름 | 종류·역할 | 정의 위치·계약 | 공개 방식 |
| --- | --- | --- | --- |
| `extended_plan` | 함수 · 머리글과 한 쪽의 추가 확인, 인접한 두 쪽의 경계 확인을 한 번씩 배정한다. | [03-extended_plan/design.md](03-extended_plan/design.md) | 직접 정의 |

## import·참조

| 가져오는 대상 | 원본·경로 | 가져오는 조건·시점 | 용도 |
| --- | --- | --- | --- |
| `annotations` | `__future__` | 모듈을 읽을 때 항상 | 지연 타입 표기 |
| `hashlib, json` | `Python 표준 라이브러리` | 모듈을 읽을 때 항상 | 정규 JSON의 지문 |
| `defaultdict` | `collections` | 모듈을 읽을 때 항상 | 시작 쪽에 따른 묶음 |
| `_owners, check_plan` | [../21-automatic/design.md](../21-automatic/design.md) | 모듈을 읽을 때 항상 | 위치의 소유자와 머리글 계획 |
| `content_checks` | [../24-content_checks/design.md](../24-content_checks/design.md) | 모듈을 읽을 때 항상 | 본문·경계 대조 후보 |
| `linked_targets` | [../33-linked/design.md](../33-linked/design.md) | 모듈을 읽을 때 항상 | 같은 쪽의 도입과 설명까지 확인할 경계 |
| `CheckTarget` | [../19-targets/design.md](../19-targets/design.md) | 모듈을 읽을 때 항상 | 하나의 판독 대상 |
| `DocumentData, TableContent, Unit` | [../../01-types/design.md](../../01-types/design.md) | 모듈을 읽을 때 항상 | 문서·중첩 관계와 단위 |

```python
from __future__ import annotations

import hashlib
import json
from collections import defaultdict

from spec_parser.review.automatic import _owners, check_plan
from spec_parser.review.content_checks import content_checks
from spec_parser.review.linked import linked_targets
from spec_parser.review.targets import CheckTarget
from spec_parser.types import DocumentData, TableContent, Unit
```

## 초기화·진입점

타입 표기는 지연 평가한다. 위 순서로 선언을 불러온 후 하위 정의를 등록한다. 별도 실행 진입점과 호출 간 공유하는 가변 상태가 없다.

## 상태·외부 변화

새 목록을 만든다. 원래 단위의 읽기 전용 JSON 값을 참조하며 입력을 변경하지 않는다. 파일·환경 변수·네트워크에 접근하지 않는다.

## 외부 형식

경계 단위의 ID는 boundary와 시작 쪽 번호를 콜론 하나로 잇는다. 검수기에 전달하는 두 쪽·섹션·대상 요소 자료는 현재 문서의 보존 순서를 유지한다. 지적과 비교값은 단위 본문에 삽입하지 않는다.

## 하위 설계

| 번호·이름 | 종류 | 담당 범위 | 설계서 | 구현 위치 |
| --- | --- | --- | --- | --- |
| 01 `spec_parser.review.extended._attached` | 함수 | 다른 요소와 이어져 독립적인 두 요소만으로 표현할 수 없는 경계 후보를 식별한다. | [01-_attached/design.md](01-_attached/design.md) | [../../../../../../src/spec_parser/review/extended.py](../../../../../../src/spec_parser/review/extended.py) |
| 02 `spec_parser.review.extended._boundary` | 함수 | 같은 쪽 경계의 현재 요소와 두 물리 쪽을 한 요청으로 대조할 단위를 만든다. | [02-_boundary/design.md](02-_boundary/design.md) | [../../../../../../src/spec_parser/review/extended.py](../../../../../../src/spec_parser/review/extended.py) |
| 03 `spec_parser.review.extended.extended_plan` | 함수 | 머리글과 한 쪽의 추가 확인, 인접한 두 쪽의 경계 확인을 한 번씩 배정한다. | [03-extended_plan/design.md](03-extended_plan/design.md) | [../../../../../../src/spec_parser/review/extended.py](../../../../../../src/spec_parser/review/extended.py) |

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../01-types/34-unit/design.md](../../01-types/34-unit/design.md) | 단위 구성과 본문 지문 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../01-types/27-documentdata/design.md](../../01-types/27-documentdata/design.md) | 현재 문서와 위치 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../24-content_checks/09-content_checks/design.md](../24-content_checks/09-content_checks/design.md) | 확장할 원문 대조 후보 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../21-automatic/03-check_plan/design.md](../21-automatic/03-check_plan/design.md) | 기존 머리글 배정 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../21-automatic/02-_owners/design.md](../21-automatic/02-_owners/design.md) | 위치별 소유자 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../19-targets/01-checktarget/design.md](../19-targets/01-checktarget/design.md) | 대조 범위와 원문 확인 자료 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../33-linked/04-linked_targets/design.md](../33-linked/04-linked_targets/design.md) | 연결된 경계의 원문 범위와 대조 순서 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 의존 모듈과 선언을 불러온다. 실패하면 초기화를 중단한다.
2. 아래 검증에 필요한 공개 이름을 하위 계약대로 구성한다. 직접 실행해도 사용자 작업을 시작하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 선언과 연결 | 새 프로세스에서 모듈을 읽는다. | 공개 이름이 준비되고 사용자 자료 접근과 외부 호출은 없다. | 실제 경로와 import 그래프 및 호출을 관찰한다. |
| 02 기본 단위 보존 | 기존 쪽·병합 단위에 문단 경계가 있다. | 기존 단위는 변경하지 않고 별도 단위와 계획만 돌려준다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 03 전송 범위 | 다른 쪽과 연결된 자료, 모호한 위치, 머리글과 함께 있는 단일 쪽 대조 | 독립 대조가 가능한 범위만 배정한다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
