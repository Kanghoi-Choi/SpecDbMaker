# spec_parser.review.linked 소스 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 소스 파일이다.
- 이름은 `spec_parser.review.linked`이고 구현 위치는 [../../../../../../src/spec_parser/review/linked.py](../../../../../../src/spec_parser/review/linked.py)이다.
- 문단과 목록·수식이 같은 쪽에서 직접 연결된 경계에 한해 필요한 원문 전체로 대조 범위를 넓힌다.
- 파일은 의존 선언과 이름을 연결하고 개별 처리와 자료 구성을 하위 설계에 맡긴다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 사용한다. 지침 5의 쪽 경계 선별만 맡는다. 주변 내용을 추정·수정하거나 사용자를 대신해 판정하지 않는다.

## 참조 계약

- [../../01-types/27-documentdata/design.md](../../01-types/27-documentdata/design.md)에서 현재 문서의 본문과 소속 계약을 따른다.
- [../../01-types/25-element/design.md](../../01-types/25-element/design.md)에서 문단·목록·수식과 연결 계약을 따른다.
- [../19-targets/01-checktarget/design.md](../19-targets/01-checktarget/design.md)에서 두 쪽 대조 후보와 위치·순서 계약을 따른다.
- [../24-content_checks/02-_text_values/design.md](../24-content_checks/02-_text_values/design.md)에서 표식과 전체 본문·원문 문자 검증 계약을 따른다.
- [../24-content_checks/08-_index/design.md](../24-content_checks/08-_index/design.md)에서 현재의 확정된 물리 요소와 원문 소유자 계약을 따른다.
- [../../01-types/22-tablecontent/design.md](../../01-types/22-tablecontent/design.md)에서 제외할 중첩 구조 계약을 따른다.
- [../../01-types/16-fragment/design.md](../../01-types/16-fragment/design.md)에서 보이는 원문과 쪽·위치 계약을 따른다.
- [../../01-types/26-pagedata/design.md](../../01-types/26-pagedata/design.md)에서 여백 번호와 제외 문자 계약을 따른다.
- [../../01-types/24-section/design.md](../../01-types/24-section/design.md)에서 절 제목의 문자 계약을 따른다.
- [../../01-types/19-textcontent/design.md](../../01-types/19-textcontent/design.md)에서 문자열과 실제 목록 표식 계약을 따른다.

## 사용 조건과 보장

- 사용 전 현재 검증한 문서와 그 문서의 본문 대조 후보를 사용한다. 중복 ID와 원문 손상은 입력 검증에서 다룬다.
- 모듈을 읽으면 아래 선언을 사용할 수 있다. 읽기 실패 시 import 예외가 전파되며 파일이나 저장 기록을 변경하지 않는다.
- 해당 원문 쪽과 위치에 실제 단위가 있고 그 소유자가 하나인지 확인하고 배정·충돌·결과를 판정하는 일은 호출자가 맡는다.

## 공개 인터페이스

| 공개 이름 | 종류·역할 | 정의 위치·계약 | 공개 방식 |
| --- | --- | --- | --- |
| `linked_targets` | 함수 · 지침 5에서만 연결된 두 쪽의 대조 범위를 확정하고 기존 독립 대조를 유지한다. | [04-linked_targets/design.md](04-linked_targets/design.md) | 직접 정의 |

## import·참조

| 가져오는 대상 | 원본·경로 | 가져오는 조건·시점 | 용도 |
| --- | --- | --- | --- |
| `annotations` | `__future__` | 모듈을 읽을 때 항상 | 지연 타입 표기 |
| `re` | `Python 표준 라이브러리` | 모듈을 읽을 때 항상 | 목록 표식과 원문 쪽별 문자 번호 |
| `defaultdict` | `collections` | 모듈을 읽을 때 항상 | 양방향 연결 색인 |
| `replace` | `dataclasses` | 모듈을 읽을 때 항상 | 원래 경계의 대조 범위 확장 |
| `_index, _text_values` | [../24-content_checks/design.md](../24-content_checks/design.md) | 모듈을 읽을 때 항상 | 원문 전체와 소유자 검사 |
| `CheckTarget` | [../19-targets/design.md](../19-targets/design.md) | 모듈을 읽을 때 항상 | 현재 대조 후보 |
| `DocumentData, Element, Fragment, TableContent` | [../../01-types/design.md](../../01-types/design.md) | 모듈을 읽을 때 항상 | 문서·연결·문자·중첩 표 |

```python
from __future__ import annotations

import re
from collections import defaultdict
from dataclasses import replace

from spec_parser.review.content_checks import _index, _text_values
from spec_parser.review.targets import CheckTarget
from spec_parser.types import DocumentData, Element, Fragment, TableContent
```

## 초기화·진입점

타입 표기는 지연 평가한다. 위 순서로 선언을 불러온 후 하위 정의를 등록한다. 별도 실행 진입점과 호출 간 공유하는 가변 상태가 없다.

## 상태·외부 변화

순수하게 새 선별 결과만 만든다. 입력 문서와 지적을 바꾸지 않으며 파일·환경 변수·외부 서비스에 접근하지 않는다.

## 외부 형식

원래 두 요소 뒤에 관련 요소를 앞쪽부터 더한다. 지적 ID는 그대로 한 개다. 비교할 원래 판독값 뒤에 추가 문구마다 관계·종류·본문을 붙인다. 지침 내용과 요청 부호화는 호출 경로에서 별도로 정의한다.

## 하위 설계

| 번호·이름 | 종류 | 담당 범위 | 설계서 | 구현 위치 |
| --- | --- | --- | --- | --- |
| 01 `spec_parser.review.linked._links` | 함수 | 참조의 방향에 관계없이 경계에서 함께 확인할 모든 이웃을 식별한다. | [01-_links/design.md](01-_links/design.md) | [../../../../../../src/spec_parser/review/linked.py](../../../../../../src/spec_parser/review/linked.py) |
| 02 `spec_parser.review.linked._neighbor` | 함수 | 경계 한쪽의 연결 문구와 실제 인쇄 순서 및 관계 방향을 확인한다. | [02-_neighbor/design.md](02-_neighbor/design.md) | [../../../../../../src/spec_parser/review/linked.py](../../../../../../src/spec_parser/review/linked.py) |
| 03 `spec_parser.review.linked._expand` | 함수 | 원래 두 요소와 직접 연결된 문구의 범위와 전체 판독 순서를 하나의 확인 항목에 담는다. | [03-_expand/design.md](03-_expand/design.md) | [../../../../../../src/spec_parser/review/linked.py](../../../../../../src/spec_parser/review/linked.py) |
| 04 `spec_parser.review.linked.linked_targets` | 함수 | 지침 5에서만 연결된 두 쪽의 대조 범위를 확정하고 기존 독립 대조를 유지한다. | [04-linked_targets/design.md](04-linked_targets/design.md) | [../../../../../../src/spec_parser/review/linked.py](../../../../../../src/spec_parser/review/linked.py) |
| 05 `spec_parser.review.linked._printed` | 함수 | 목록의 첫 단어를 잘못 표식으로 삼거나 다른 쪽의 문자 증거를 사용한 경계를 거른다. | [05-_printed/design.md](05-_printed/design.md) | [../../../../../../src/spec_parser/review/linked.py](../../../../../../src/spec_parser/review/linked.py) |
| 06 `spec_parser.review.linked._shared` | 함수 | 다른 원문 근거에 같은 문자가 있는 연결 대조를 식별한다. | [06-_shared/design.md](06-_shared/design.md) | [../../../../../../src/spec_parser/review/linked.py](../../../../../../src/spec_parser/review/linked.py) |

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../01-types/27-documentdata/design.md](../../01-types/27-documentdata/design.md) | 현재 문서의 본문과 소속 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../01-types/25-element/design.md](../../01-types/25-element/design.md) | 문단·목록·수식과 연결 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../19-targets/01-checktarget/design.md](../19-targets/01-checktarget/design.md) | 두 쪽 대조 후보와 위치·순서 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../24-content_checks/02-_text_values/design.md](../24-content_checks/02-_text_values/design.md) | 표식과 전체 본문·원문 문자 검증 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../24-content_checks/08-_index/design.md](../24-content_checks/08-_index/design.md) | 현재의 확정된 물리 요소와 원문 소유자 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../01-types/22-tablecontent/design.md](../../01-types/22-tablecontent/design.md) | 제외할 중첩 구조 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../01-types/16-fragment/design.md](../../01-types/16-fragment/design.md) | 보이는 원문과 쪽·위치 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../01-types/26-pagedata/design.md](../../01-types/26-pagedata/design.md) | 여백 번호와 제외 문자 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../01-types/24-section/design.md](../../01-types/24-section/design.md) | 절 제목의 문자 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../01-types/19-textcontent/design.md](../../01-types/19-textcontent/design.md) | 문자열과 실제 목록 표식 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 의존 모듈과 선언을 불러온다. 실패하면 초기화를 중단한다.
2. 아래 검증에 필요한 공개 이름을 하위 계약대로 구성한다. 직접 실행해도 사용자 작업을 시작하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 선언과 연결 | 새 프로세스에서 모듈을 읽는다. | 공개 이름이 준비되고 사용자 자료 접근과 외부 호출은 없다. | 실제 경로와 import 그래프 및 호출을 관찰한다. |
| 02 보존 | 원래 독립 경계와 한 쪽의 확인 후보 | 원래 순서와 대조 범위 유지 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 03 연결 보류 | 추가 관계·다른 절·외부 원문 또는 중첩 표 | 해당 경계를 배정하지 않는다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
