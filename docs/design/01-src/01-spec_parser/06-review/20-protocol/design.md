# spec_parser.review.protocol 소스 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 소스 파일이다.
- 이름은 `spec_parser.review.protocol`이고 구현 위치는 [../../../../../../src/spec_parser/review/protocol.py](../../../../../../src/spec_parser/review/protocol.py)이다.
- 검수 요청의 확인 범위를 정하고 응답에서 검증된 원문 지적과 항목별 판독값을 읽는다.
- 파일은 의존 선언과 이름을 연결하고 개별 처리와 자료 구성을 하위 설계에 맡긴다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 사용한다. 현재 단위와 근거를 함께 전달받는다. HTTP·JSON 중복 키·응답 크기 제한은 통신 계층에서 적용한다.

## 참조 계약

- [../../01-types/34-unit/design.md](../../01-types/34-unit/design.md)에서 원문과 단위 범위 계약을 따른다.
- [../../01-types/04-issue/design.md](../../01-types/04-issue/design.md)에서 대상·지적·근거 계약을 따른다.
- [../19-targets/01-checktarget/design.md](../19-targets/01-checktarget/design.md)에서 원래 지적과 요청별 위치 계약을 따른다.
- [../../01-types/design.md](../../01-types/design.md)에서 정규 JSON과 해시 계약을 따른다.

## 사용 조건과 보장

- 사용 전 검증한 단위와 같은 정책의 지문, 단위 안에서 검사할 현재 대상과 근거를 준비한다.
- 모듈을 읽으면 아래 선언을 사용할 수 있다. 읽기 실패 시 import 예외가 전파되며 파일이나 저장 기록을 변경하지 않는다.
- 호출자는 전송 시 인증 값의 노출을 확인하고, 평가 때에는 현재 범위로 요청을 재구성해 저장된 응답과 대조한다. 검수 성공만으로 지적을 닫지 않는다.

## 공개 인터페이스

| 공개 이름 | 종류·역할 | 정의 위치·계약 | 공개 방식 |
| --- | --- | --- | --- |
| `check_request` | 함수 · 지침 3·4·5에서 한 번에 보낼 확인 목록과 그 범위의 지문을 만든다. | [01-check_request/design.md](01-check_request/design.md) | 직접 정의 |
| `validate_checks` | 함수 · 요청한 모든 위치가 응답에 한 번씩 들어 있는지 확인한다. | [02-validate_checks/design.md](02-validate_checks/design.md) | 직접 정의 |
| `decode_findings` | 함수 · 검수 지적을 응답 순으로 복원하고 ID 충돌을 검사한다. | [05-decode_findings/design.md](05-decode_findings/design.md) | 직접 정의 |
| `current_response` | 함수 · 지침 3·4·5 성공 기록의 응답을 현재 단위·대상과 다시 대조한다. | [06-current_response/design.md](06-current_response/design.md) | 직접 정의 |

## import·참조

| 가져오는 대상 | 원본·경로 | 가져오는 조건·시점 | 용도 |
| --- | --- | --- | --- |
| `annotations` | `__future__` | 모듈을 읽을 때 항상 | 지연 타입 평가 |
| `hashlib, json, re` | `Python 표준 라이브러리` | 모듈을 읽을 때 항상 | 정규 JSON과 지문 |
| `asdict` | `dataclasses` | 모듈을 읽을 때 항상 | 확인 대상 전체의 지문 |
| `category` | `unicodedata` | 모듈을 읽을 때 항상 | 표시되지 않는 제어 문자 검사 |
| `CheckTarget` | [../19-targets/design.md](../19-targets/design.md) | 모듈을 읽을 때 항상 | 항목별 확인 기준 |
| `Issue, JsonValue, ReviewError, ReviewRecord, Unit` | [../../01-types/design.md](../../01-types/design.md) | 모듈을 읽을 때 항상 | 지적·응답·대조 범위 |

```python
from __future__ import annotations

import hashlib
import json
import re
from dataclasses import asdict
from unicodedata import category

from spec_parser.review.targets import CheckTarget
from spec_parser.types import Issue, JsonValue, ReviewError, ReviewRecord, Unit
```

## 초기화·진입점

타입 표기는 지연 평가한다. 위 순서로 선언을 불러온 후 하위 정의를 등록한다. 별도 실행 진입점과 호출 간 공유하는 가변 상태가 없다.

## 상태·외부 변화

전달받은 단위와 응답을 읽고 지역 값만 만든다. 네트워크·저장소·기존 기록을 변경하지 않는다.

## 외부 형식

지침 3·4·5의 추가 요청과 응답은 [01-check_request/design.md](01-check_request/design.md)와 [02-validate_checks/design.md](02-validate_checks/design.md)를 따른다. 기존 지침 2의 findings와 같은 형식으로 새 오류를 식별한다.

## 하위 설계

| 번호·이름 | 종류 | 담당 범위 | 설계서 | 구현 위치 |
| --- | --- | --- | --- | --- |
| 01 `spec_parser.review.protocol.check_request` | 함수 | 지침 3·4·5에서 한 번에 보낼 확인 목록과 그 범위의 지문을 만든다. | [01-check_request/design.md](01-check_request/design.md) | [../../../../../../src/spec_parser/review/protocol.py](../../../../../../src/spec_parser/review/protocol.py) |
| 02 `spec_parser.review.protocol.validate_checks` | 함수 | 요청한 모든 위치가 응답에 한 번씩 들어 있는지 확인한다. | [02-validate_checks/design.md](02-validate_checks/design.md) | [../../../../../../src/spec_parser/review/protocol.py](../../../../../../src/spec_parser/review/protocol.py) |
| 03 `spec_parser.review.protocol._location` | 함수 | AI 지적의 대상과 위치 설명 한 건을 실제 단위 안에서 확인한다. | [03-_location/design.md](03-_location/design.md) | [../../../../../../src/spec_parser/review/protocol.py](../../../../../../src/spec_parser/review/protocol.py) |
| 04 `spec_parser.review.protocol._finding` | 함수 | 위치와 본문을 검증하고 원래 검수 지적 식별 규칙을 적용한다. | [04-_finding/design.md](04-_finding/design.md) | [../../../../../../src/spec_parser/review/protocol.py](../../../../../../src/spec_parser/review/protocol.py) |
| 05 `spec_parser.review.protocol.decode_findings` | 함수 | 검수 지적을 응답 순으로 복원하고 ID 충돌을 검사한다. | [05-decode_findings/design.md](05-decode_findings/design.md) | [../../../../../../src/spec_parser/review/protocol.py](../../../../../../src/spec_parser/review/protocol.py) |
| 06 `spec_parser.review.protocol.current_response` | 함수 | 지침 3·4·5 성공 기록의 응답을 현재 단위·대상과 다시 대조한다. | [06-current_response/design.md](06-current_response/design.md) | [../../../../../../src/spec_parser/review/protocol.py](../../../../../../src/spec_parser/review/protocol.py) |

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../01-types/34-unit/design.md](../../01-types/34-unit/design.md) | 원문과 단위 범위 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../01-types/04-issue/design.md](../../01-types/04-issue/design.md) | 대상·지적·근거 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../19-targets/01-checktarget/design.md](../19-targets/01-checktarget/design.md) | 원래 지적과 요청별 위치 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../01-types/design.md](../../01-types/design.md) | 정규 JSON과 해시 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 의존 모듈과 선언을 불러온다. 실패하면 초기화를 중단한다.
2. 아래 검증에 필요한 공개 이름을 하위 계약대로 구성한다. 직접 실행해도 사용자 작업을 시작하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 선언과 연결 | 새 프로세스에서 모듈을 읽는다. | 공개 이름이 준비되고 사용자 자료 접근과 외부 호출은 없다. | 실제 경로와 import 그래프 및 호출을 관찰한다. |
| 02 왕복 | 현재 범위와 유효 응답 | 검수 대상이 같고 지적은 정한 순서로 복원된다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 03 위변조 | 단위가 같지만 요청 범위·지적·쪽·인증 값 중 하나가 잘못된 응답 | 일부 사용 없이 전체 거부 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
