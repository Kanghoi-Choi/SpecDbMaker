# spec_parser.review.figure_cases 소스 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 소스 파일이다.
- 이름은 `spec_parser.review.figure_cases`이고 구현 위치는 [../../../../../../src/spec_parser/review/figure_cases.py](../../../../../../src/spec_parser/review/figure_cases.py)이다.
- 활성 구조가 미확정인 그림의 원래 선·문자·표제와 관련된 지적을 한 판단 단위로 제시할 수 있는지 대조한다.
- 파일은 의존 선언과 이름을 연결하고 개별 처리와 자료 구성을 하위 설계에 맡긴다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 사용한다. 화면에 함께 제시할 후보만 다룬다. 원문을 대신 판독하거나 실제 그림임을 결정하지 않는다. 한 이미지에 함께 그린 표가 독립 표인지 여부와 캡션 부재는 사람이 직접 확인한다. 주석 표식·분리된 표 열·겹쳐 추출된 문자가 의심되면 한 그림으로 처리할 후보에서 제외한다.

## 참조 계약

- [../../01-types/design.md](../../01-types/design.md)에서 원문 조각, 요소·자산·쪽·지적 및 검수 기록 계약을 따른다.
- [../01-state/03-explain/design.md](../01-state/03-explain/design.md)에서 현재 지적과 판단 근거 계약을 따른다.
- [../01-state/02-reviewevaluation/design.md](../01-state/02-reviewevaluation/design.md)에서 현재 구조의 활성 지적 계약을 따른다.
- [../07-triage/07-group_issues/design.md](../07-triage/07-group_issues/design.md)에서 원래 지적의 대상별 묶음 계약을 따른다.
- [../21-automatic/design.md](../21-automatic/design.md)에서 충돌하는 다른 요소·영역 지적 색인 계약을 따른다.
- [../13-preview_evidence/design.md](../13-preview_evidence/design.md)에서 글자 방향·원래 위치 계약을 따른다.
- [../08-feedback/17-_canonical/design.md](../08-feedback/17-_canonical/design.md)에서 정규 JSON 바이트 계약을 따른다.
- [../17-handoff/09-_units/design.md](../17-handoff/09-_units/design.md)에서 미검수와 현재 실패 구분 계약을 따른다.

## 사용 조건과 보장

- 사용 전 한 판의 검수 기록과 문서가 같은 버전이어야 한다. 내부 함수에는 검증된 판의 원문 위치·ID·지적을 넘긴다.
- 모듈을 읽으면 아래 선언을 사용할 수 있다. 읽기 실패 시 import 예외가 전파되며 파일이나 저장 기록을 변경하지 않는다.
- 호출자가 앞뒤 원문 및 캡션과 그림 안의 글자를 모두 보여 주고, 사람이 확인한 각 그림과 판단 근거만 후속 절차에 전달한다.

## 공개 인터페이스

| 공개 이름 | 종류·역할 | 정의 위치·계약 | 공개 방식 |
| --- | --- | --- | --- |
| `FigureCase` | 자료형 · 한 그림이라고 사람이 확인하기 전에 함께 대조할 원문 조각과 지적을 보존한다. | [01-figurecase/design.md](01-figurecase/design.md) | 직접 정의 |
| `figure_cases` | 함수 · 그림 단위로 직접 확인할 수 있는 후보를 기존 검토 묶음 순서로 제공한다. | [16-figure_cases/design.md](16-figure_cases/design.md) | 직접 정의 |

## import·참조

| 가져오는 대상 | 원본·경로 | 가져오는 조건·시점 | 용도 |
| --- | --- | --- | --- |
| `annotations` | `__future__` | 모듈을 읽을 때 항상 | 지연 타입 표기 |
| `hashlib, math` | `Python 표준 라이브러리` | 모듈을 읽을 때 항상 | 선택 지문과 행렬의 유한 수 확인 |
| `Counter, defaultdict` | `collections` | 모듈을 읽을 때 항상 | 원문 문자·자산 중복 수와 쪽별 참조 |
| `dataclass` | `dataclasses` | 모듈을 읽을 때 항상 | 변경을 막은 후보와 검사 자료 |
| `_conflict_index, _related` | [../21-automatic/design.md](../21-automatic/design.md) | 모듈을 읽을 때 항상 | 겹치는 지적·관계 |
| `_canonical` | [../08-feedback/design.md](../08-feedback/design.md) | 모듈을 읽을 때 항상 | 원문 비교 및 선택 지문 |
| `_units` | [../17-handoff/design.md](../17-handoff/design.md) | 모듈을 읽을 때 항상 | 현재 실패한 쪽 |
| `_parts, _rotation` | [../13-preview_evidence/design.md](../13-preview_evidence/design.md) | 모듈을 읽을 때 항상 | 원문 조각과 방향 |
| `explain` | [../01-state/design.md](../01-state/design.md) | 모듈을 읽을 때 항상 | 현재 검수 상태와 구조 검증 결과 |
| `ReviewCase, group_issues` | [../07-triage/design.md](../07-triage/design.md) | 모듈을 읽을 때 항상 | 원래 검토 대상과 지적 ID |
| `Assessment, Box, DocumentData, Element, FigureContent, Fragment, Issue, JsonValue, RegionRequest, ReviewError, Snapshot` | [../../01-types/design.md](../../01-types/design.md) | 모듈을 읽을 때 항상 | 원문·지적과 현재 판정 |

```python
from __future__ import annotations

import hashlib
import math
from collections import Counter, defaultdict
from dataclasses import dataclass

from spec_parser.review.automatic import _conflict_index, _related
from spec_parser.review.feedback import _canonical
from spec_parser.review.handoff import _units
from spec_parser.review.preview_evidence import _parts, _rotation
from spec_parser.review.state import explain
from spec_parser.review.triage import ReviewCase, group_issues
from spec_parser.types import (
    Assessment, Box, DocumentData, Element, FigureContent, Fragment, Issue, JsonValue, RegionRequest, ReviewError, Snapshot,
)
```

## 초기화·진입점

타입 표기는 지연 평가한다. 위 순서로 선언을 불러온 후 하위 정의를 등록한다. 별도 실행 진입점과 호출 간 공유하는 가변 상태가 없다.

## 상태·외부 변화

문서·원문 조각·지적·지문과 기존 판독 및 승인 기록을 변경하지 않는다. 파일·네트워크 접근이나 AI 호출이 없다.

## 외부 형식

목록 식별자는 원래 검토 묶음의 ID다. 선택 근거 지문은 한 버전에 묶으며 사용자 판단이나 승인 서명으로 사용하지 않는다.

## 하위 설계

| 번호·이름 | 종류 | 담당 범위 | 설계서 | 구현 위치 |
| --- | --- | --- | --- | --- |
| 01 `spec_parser.review.figure_cases.FigureCase` | 자료형 | 한 그림이라고 사람이 확인하기 전에 함께 대조할 원문 조각과 지적을 보존한다. | [01-figurecase/design.md](01-figurecase/design.md) | [../../../../../../src/spec_parser/review/figure_cases.py](../../../../../../src/spec_parser/review/figure_cases.py) |
| 02 `spec_parser.review.figure_cases._FigureIndex` | 자료형 | 한 판에서 같은 원문이나 자산을 함께 쓰는 대상과 기존 판단을 찾아낸다. | [02-_figureindex/design.md](02-_figureindex/design.md) | [../../../../../../src/spec_parser/review/figure_cases.py](../../../../../../src/spec_parser/review/figure_cases.py) |
| 03 `spec_parser.review.figure_cases._figure_index` | 함수 | 현재 구조와 지적, 실패 쪽 및 다른 원문 소유자의 위치를 함께 색인한다. | [03-_figure_index/design.md](03-_figure_index/design.md) | [../../../../../../src/spec_parser/review/figure_cases.py](../../../../../../src/spec_parser/review/figure_cases.py) |
| 04 `spec_parser.review.figure_cases._source_index` | 함수 | 절 제목·쪽 제외 항목·표 셀까지 같은 글자나 위치를 공유하는 근거를 찾는다. | [04-_source_index/design.md](04-_source_index/design.md) | [../../../../../../src/spec_parser/review/figure_cases.py](../../../../../../src/spec_parser/review/figure_cases.py) |
| 05 `spec_parser.review.figure_cases._inside` | 함수 | 양의 면적을 가진 원문 조각이 한 직사각형 안에 있는지 비교한다. | [05-_inside/design.md](05-_inside/design.md) | [../../../../../../src/spec_parser/review/figure_cases.py](../../../../../../src/spec_parser/review/figure_cases.py) |
| 06 `spec_parser.review.figure_cases._touches` | 함수 | 두 영역에 공통 면적이 있는지 확인한다. | [06-_touches/design.md](06-_touches/design.md) | [../../../../../../src/spec_parser/review/figure_cases.py](../../../../../../src/spec_parser/review/figure_cases.py) |
| 07 `spec_parser.review.figure_cases._separate` | 함수 | 그림의 원문 영역과 캡션에 독립된 대상·문자·기존 판단·다른 지적이 겹치지 않는지 확인한다. | [07-_separate/design.md](07-_separate/design.md) | [../../../../../../src/spec_parser/review/figure_cases.py](../../../../../../src/spec_parser/review/figure_cases.py) |
| 08 `spec_parser.review.figure_cases._figure_parts` | 함수 | 그림 자산의 원래 경계, 안쪽 문자와 기존 캡션의 위치를 검사한다. | [08-_figure_parts/design.md](08-_figure_parts/design.md) | [../../../../../../src/spec_parser/review/figure_cases.py](../../../../../../src/spec_parser/review/figure_cases.py) |
| 09 `spec_parser.review.figure_cases._candidate_boxes` | 함수 | 종류 확인에 남은 선·이미지·표 후보의 위치와 그림 경계가 일치하는지 확인한다. | [09-_candidate_boxes/design.md](09-_candidate_boxes/design.md) | [../../../../../../src/spec_parser/review/figure_cases.py](../../../../../../src/spec_parser/review/figure_cases.py) |
| 10 `spec_parser.review.figure_cases._box` | 함수 | 원문 후보의 네 좌표가 수치이고 경계를 넘지 않는지 확인한다. | [10-_box/design.md](10-_box/design.md) | [../../../../../../src/spec_parser/review/figure_cases.py](../../../../../../src/spec_parser/review/figure_cases.py) |
| 11 `spec_parser.review.figure_cases._drawing` | 함수 | 원래 도형 후보의 선과 이미지 참조를 검사한다. | [11-_drawing/design.md](11-_drawing/design.md) | [../../../../../../src/spec_parser/review/figure_cases.py](../../../../../../src/spec_parser/review/figure_cases.py) |
| 12 `spec_parser.review.figure_cases._direction` | 함수 | 방향 미상인 글자 한 개의 행렬·위치·조각과 원래 지적을 비교한다. | [12-_direction/design.md](12-_direction/design.md) | [../../../../../../src/spec_parser/review/figure_cases.py](../../../../../../src/spec_parser/review/figure_cases.py) |
| 13 `spec_parser.review.figure_cases._orientations` | 함수 | 모든 방향 미상 글자와 경고가 빠짐없이 일대일로 대응하는지 확인한다. | [13-_orientations/design.md](13-_orientations/design.md) | [../../../../../../src/spec_parser/review/figure_cases.py](../../../../../../src/spec_parser/review/figure_cases.py) |
| 14 `spec_parser.review.figure_cases._figure_evidence` | 함수 | 종류 확인과 캡션 부재의 근거가 현재 활성 구조 및 원래 그림에서 왔는지 확인한다. | [14-_figure_evidence/design.md](14-_figure_evidence/design.md) | [../../../../../../src/spec_parser/review/figure_cases.py](../../../../../../src/spec_parser/review/figure_cases.py) |
| 15 `spec_parser.review.figure_cases._figure_case` | 함수 | 단일 그림의 지적·구조·원문이 모두 일치할 때만 선택할 수 있는 후보를 만든다. | [15-_figure_case/design.md](15-_figure_case/design.md) | [../../../../../../src/spec_parser/review/figure_cases.py](../../../../../../src/spec_parser/review/figure_cases.py) |
| 16 `spec_parser.review.figure_cases.figure_cases` | 함수 | 그림 단위로 직접 확인할 수 있는 후보를 기존 검토 묶음 순서로 제공한다. | [16-figure_cases/design.md](16-figure_cases/design.md) | [../../../../../../src/spec_parser/review/figure_cases.py](../../../../../../src/spec_parser/review/figure_cases.py) |
| 17 `spec_parser.review.figure_cases._example_text` | 함수 | 그림과 구분해야 하는 정의문·정보문·주석·분리된 표 열과 겹친 글자 단서를 확인한다. | [17-_example_text/design.md](17-_example_text/design.md) | [../../../../../../src/spec_parser/review/figure_cases.py](../../../../../../src/spec_parser/review/figure_cases.py) |
| 18 `spec_parser.review.figure_cases._overprinted` | 함수 | 그림 안에서 서로 다른 원문 번호가 교차하며 여러 겹으로 추출된 글자의 단서를 찾는다. | [18-_overprinted/design.md](18-_overprinted/design.md) | [../../../../../../src/spec_parser/review/figure_cases.py](../../../../../../src/spec_parser/review/figure_cases.py) |

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../01-types/design.md](../../01-types/design.md) | 원문 조각, 요소·자산·쪽·지적 및 검수 기록 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../01-state/03-explain/design.md](../01-state/03-explain/design.md) | 현재 지적과 판단 근거 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../01-state/02-reviewevaluation/design.md](../01-state/02-reviewevaluation/design.md) | 현재 구조의 활성 지적 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../07-triage/07-group_issues/design.md](../07-triage/07-group_issues/design.md) | 원래 지적의 대상별 묶음 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../21-automatic/design.md](../21-automatic/design.md) | 충돌하는 다른 요소·영역 지적 색인 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../13-preview_evidence/design.md](../13-preview_evidence/design.md) | 글자 방향·원래 위치 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../08-feedback/17-_canonical/design.md](../08-feedback/17-_canonical/design.md) | 정규 JSON 바이트 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../17-handoff/09-_units/design.md](../17-handoff/09-_units/design.md) | 미검수와 현재 실패 구분 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 의존 모듈과 선언을 불러온다. 실패하면 초기화를 중단한다.
2. 아래 검증에 필요한 공개 이름을 하위 계약대로 구성한다. 직접 실행해도 사용자 작업을 시작하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 선언과 연결 | 새 프로세스에서 모듈을 읽는다. | 공개 이름이 준비되고 사용자 자료 접근과 외부 호출은 없다. | 실제 경로와 import 그래프 및 호출을 관찰한다. |
| 02 후보 | 사진 안에 여러 방향 경고가 있는 한 미확정 그림 | 원래 검토 묶음과 각 지적 ID·문자 근거가 보존된 후보 하나 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 03 경계 | 실제 표적 중복, 다른 본문, 불분명한 제목, 기처리한 지적과 관련 검수 실패 | 해당 대상은 제외한다. 미처리 상태는 그대로다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 04 그림과 구분 | 도해와 같은 자산으로 추출된 주석·설명 열과 분리된 표의 첫 열, 원문 번호가 교차하는 겹친 문자 | 다른 판본에서 어떤 결정을 내렸는지에 관계없이 별도 확인으로 남긴다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
