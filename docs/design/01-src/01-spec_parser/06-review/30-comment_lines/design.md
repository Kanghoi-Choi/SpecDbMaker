# spec_parser.review.comment_lines 소스 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 소스 파일이다.
- 이름은 `spec_parser.review.comment_lines`이고 구현 위치는 [../../../../../../src/spec_parser/review/comment_lines.py](../../../../../../src/spec_parser/review/comment_lines.py)이다.
- SPDM 정의 예시의 기울인 주석에서 모든 문자와 지적이 한 줄에 정확히 대응할 때만 직접 확인할 줄로 제시한다.
- 파일은 의존 선언과 이름을 연결하고 개별 처리와 자료 구성을 하위 설계에 맡긴다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 사용한다. otherName 정의 예시의 기울인 주석을 대상으로 한다. 원래 기울기를 회전으로 확정하거나 코드를 교정하지 않는다. 미확정 그림과 본문 구조를 결정하지 않는다. 인쇄된 두 하이픈 사이의 한 줄 주석만 구별한다.

## 참조 계약

- [../../01-types/design.md](../../01-types/design.md)에서 판과 근거·원문 자료형 계약을 따른다.
- [../28-figure_cases/design.md](../28-figure_cases/design.md)에서 원문 위치와 지적, 소유·충돌과 방향 판별 계약을 따른다.
- [../08-feedback/17-_canonical/design.md](../08-feedback/17-_canonical/design.md)에서 원문 비교와 선택 지문 계약을 따른다.
- [../01-state/03-explain/design.md](../01-state/03-explain/design.md)에서 현재 검수 상태와 구조 지적 계약을 따른다.
- [../07-triage/07-group_issues/design.md](../07-triage/07-group_issues/design.md)에서 같은 대상의 원래 지적을 빠짐없이 묶는 절차 계약을 따른다.

## 사용 조건과 보장

- 사용 전 현재 판의 검수 기록과 문서 및 원문 지적이 일치한다. 내부 함수에는 검증된 판의 자료를 전달한다.
- 모듈을 읽으면 아래 선언을 사용할 수 있다. 읽기 실패 시 import 예외가 전파되며 파일이나 저장 기록을 변경하지 않는다.
- 호출자가 원문 쪽·제목·상자·해당 줄과 공백을 포함한 내용을 보여 주고 한 줄마다 사람이 확인하도록 한다. 사람이 판단할 수 없는 줄은 기존 검수에서 따로 확인한다.

## 공개 인터페이스

| 공개 이름 | 종류·역할 | 정의 위치·계약 | 공개 방식 |
| --- | --- | --- | --- |
| `CommentLine` | 자료형 · 기울인 주석 한 줄과 원래 문자 방향 지적의 대응을 유지한다. | [01-commentline/design.md](01-commentline/design.md) | 직접 정의 |
| `comment_lines` | 함수 · SPDM에서 직접 확인할 수 있는 기울인 주석과 문자별 지적을 찾는다. | [06-comment_lines/design.md](06-comment_lines/design.md) | 직접 정의 |

## import·참조

| 가져오는 대상 | 원본·경로 | 가져오는 조건·시점 | 용도 |
| --- | --- | --- | --- |
| `annotations` | `__future__` | 모듈을 읽을 때 항상 | 타입 표기 지연 |
| `hashlib` | `Python 표준 라이브러리` | 모듈을 읽을 때 항상 | 선택 지문 |
| `dataclass, replace` | `dataclasses` | 모듈을 읽을 때 항상 | 불변 자료형과 이전 결정의 구분 |
| `_canonical` | [../08-feedback/design.md](../08-feedback/design.md) | 모듈을 읽을 때 항상 | 정규 바이트 |
| `_FigureIndex, _drawing, _figure_index, _inside, _orientations, _separate` | [../28-figure_cases/design.md](../28-figure_cases/design.md) | 모듈을 읽을 때 항상 | 원래 근거의 유일성과 문자·지적 대응 |
| `explain` | [../01-state/design.md](../01-state/design.md) | 모듈을 읽을 때 항상 | 구조 검사와 최신 상태 |
| `ReviewCase, group_issues` | [../07-triage/design.md](../07-triage/design.md) | 모듈을 읽을 때 항상 | 한 대상에 속한 모든 지적 |
| `Assessment, Box, Element, FigureContent, Fragment, Issue, ReviewError, Snapshot` | [../../01-types/design.md](../../01-types/design.md) | 모듈을 읽을 때 항상 | 입력·상태·원문 조각·오류 |

```python
from __future__ import annotations

import hashlib
from dataclasses import dataclass, replace

from spec_parser.review.feedback import _canonical
from spec_parser.review.figure_cases import (
    _FigureIndex, _drawing, _figure_index, _inside, _orientations, _separate,
)
from spec_parser.review.state import explain
from spec_parser.review.triage import ReviewCase, group_issues
from spec_parser.types import Assessment, Box, Element, FigureContent, Fragment, Issue, ReviewError, Snapshot
```

## 초기화·진입점

타입 표기는 지연 평가한다. 위 순서로 선언을 불러온 후 하위 정의를 등록한다. 별도 실행 진입점과 호출 간 공유하는 가변 상태가 없다.

## 상태·외부 변화

판독이나 수정·승인을 실행하지 않는다. 읽은 문서와 검수 상태를 바꾸지 않고 파일·네트워크에 접근하지 않는다.

## 외부 형식

줄 식별에는 첫 지적 ID와 현재 근거를 묶은 선택 지문을 사용한다. 지문은 사람의 승인이나 검수 완료 상태로 사용하지 않는다.

## 하위 설계

| 번호·이름 | 종류 | 담당 범위 | 설계서 | 구현 위치 |
| --- | --- | --- | --- | --- |
| 01 `spec_parser.review.comment_lines.CommentLine` | 자료형 | 기울인 주석 한 줄과 원래 문자 방향 지적의 대응을 유지한다. | [01-commentline/design.md](01-commentline/design.md) | [../../../../../../src/spec_parser/review/comment_lines.py](../../../../../../src/spec_parser/review/comment_lines.py) |
| 02 `spec_parser.review.comment_lines._comment_box` | 함수 | 한 쪽에 인쇄된 정의 예시의 표제와 미확정 자산, 경계·종류 및 구조 지적을 대조한다. | [02-_comment_box/design.md](02-_comment_box/design.md) | [../../../../../../src/spec_parser/review/comment_lines.py](../../../../../../src/spec_parser/review/comment_lines.py) |
| 03 `spec_parser.review.comment_lines._comment_text` | 함수 | 한 줄의 모든 원문 번호·위치와 전단 행렬이 같은 왼쪽부터의 인쇄 순서를 나타내는지 확인한다. | [03-_comment_text/design.md](03-_comment_text/design.md) | [../../../../../../src/spec_parser/review/comment_lines.py](../../../../../../src/spec_parser/review/comment_lines.py) |
| 04 `spec_parser.review.comment_lines._comment_rows` | 함수 | 기울인 원문 문자를 줄 단위로 구분하고 공간을 함께 쓰는 다른 인쇄가 있는지 확인한다. | [04-_comment_rows/design.md](04-_comment_rows/design.md) | [../../../../../../src/spec_parser/review/comment_lines.py](../../../../../../src/spec_parser/review/comment_lines.py) |
| 05 `spec_parser.review.comment_lines._comment_group` | 함수 | 한 상자 안의 주석 중 다른 판단을 침범하지 않는 완전한 줄만 제시한다. | [05-_comment_group/design.md](05-_comment_group/design.md) | [../../../../../../src/spec_parser/review/comment_lines.py](../../../../../../src/spec_parser/review/comment_lines.py) |
| 06 `spec_parser.review.comment_lines.comment_lines` | 함수 | SPDM에서 직접 확인할 수 있는 기울인 주석과 문자별 지적을 찾는다. | [06-comment_lines/design.md](06-comment_lines/design.md) | [../../../../../../src/spec_parser/review/comment_lines.py](../../../../../../src/spec_parser/review/comment_lines.py) |
| 07 `spec_parser.review.comment_lines._comment_border` | 함수 | 주석이 속한 정의 상자의 네 변과 네 모서리가 각각 한 번씩 있는지 확인한다. | [07-_comment_border/design.md](07-_comment_border/design.md) | [../../../../../../src/spec_parser/review/comment_lines.py](../../../../../../src/spec_parser/review/comment_lines.py) |

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../01-types/design.md](../../01-types/design.md) | 판과 근거·원문 자료형 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../28-figure_cases/design.md](../28-figure_cases/design.md) | 원문 위치와 지적, 소유·충돌과 방향 판별 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../08-feedback/17-_canonical/design.md](../08-feedback/17-_canonical/design.md) | 원문 비교와 선택 지문 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../01-state/03-explain/design.md](../01-state/03-explain/design.md) | 현재 검수 상태와 구조 지적 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../07-triage/07-group_issues/design.md](../07-triage/07-group_issues/design.md) | 같은 대상의 원래 지적을 빠짐없이 묶는 절차 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 의존 모듈과 선언을 불러온다. 실패하면 초기화를 중단한다.
2. 아래 검증에 필요한 공개 이름을 하위 계약대로 구성한다. 직접 실행해도 사용자 작업을 시작하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 선언과 연결 | 새 프로세스에서 모듈을 읽는다. | 공개 이름이 준비되고 사용자 자료 접근과 외부 호출은 없다. | 실제 경로와 import 그래프 및 호출을 관찰한다. |
| 02 판별 | 코드와 주석 및 기울기 미상의 원래 문자 지적 | 줄별 표시와 원문, 문자와 지적 번호가 각각 일치한다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 03 불일치 | 줄 일부의 기존 결정, 이웃 본문과 겹침, 뒤섞인 문자 ID, 다른 도해 | 근거가 부족한 줄이나 상자 전체를 보류한다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
