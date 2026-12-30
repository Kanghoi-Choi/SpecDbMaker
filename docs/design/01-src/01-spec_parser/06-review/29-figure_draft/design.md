# spec_parser.review.figure_draft 소스 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 소스 파일이다.
- 이름은 `spec_parser.review.figure_draft`이고 구현 위치는 [../../../../../../src/spec_parser/review/figure_draft.py](../../../../../../src/spec_parser/review/figure_draft.py)이다.
- 사람이 선택한 그림마다 구조·종류·기울어진 문자 및 캡션 부재를 구분해 원래 지적의 근거와 연결한다.
- 파일은 의존 선언과 이름을 연결하고 개별 처리와 자료 구성을 하위 설계에 맡긴다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 사용한다. 사람이 확인했다고 명시한 같은 사본의 개별 그림만 묶는다. 그림 안에 보이는 격자를 독립 표로 다뤄야 하거나 따로 확인할 문장이 있으면 선택하지 않는다. 캡션을 새로 쓰거나 그림 내용을 다시 판독하지 않는다.

## 참조 계약

- [../../01-types/design.md](../../01-types/design.md)에서 사본·원문 근거·사람의 수정 및 처리 자료 계약을 따른다.
- [../28-figure_cases/16-figure_cases/design.md](../28-figure_cases/16-figure_cases/design.md)에서 현재 단독 그림과 지적에 대한 대조 계약을 따른다.
- [../08-feedback/17-_canonical/design.md](../08-feedback/17-_canonical/design.md)에서 정규 JSON 계약을 따른다.
- [../08-feedback/18-_is_digest/design.md](../08-feedback/18-_is_digest/design.md)에서 소문자 해시 형식 계약을 따른다.
- [../12-correction_io/05-decode_corrections/design.md](../12-correction_io/05-decode_corrections/design.md)에서 기존 수정안 스키마 검사 계약을 따른다.

## 사용 조건과 보장

- 사용 전 같은 사본에 대해 사람이 최신 원문과 지적을 검토했다. 내부 정의에는 검증된 현재 그림만 전달한다.
- 모듈을 읽으면 아래 선언을 사용할 수 있다. 읽기 실패 시 import 예외가 전파되며 파일이나 저장 기록을 변경하지 않는다.
- 호출자가 실제 선택·작업자·확인 의사를 확인하고 수정안 바이트와 영향을 사용자에게 보여 준 뒤 별도의 확인을 받아야 한다. 실제 저장은 기존 확인 후 반영 절차를 따른다.

## 공개 인터페이스

| 공개 이름 | 종류·역할 | 정의 위치·계약 | 공개 방식 |
| --- | --- | --- | --- |
| `FigureChoice` | 자료형 · 현재 원문을 보고 사람이 선택한 그림 한 개의 확인 범위와 이유를 구분한다. | [01-figurechoice/design.md](01-figurechoice/design.md) | 직접 정의 |
| `draft_figures` | 함수 · 원문 확인을 마친 여러 그림을 같은 사본의 단일 수정안 바이트로 준비한다. | [06-draft_figures/design.md](06-draft_figures/design.md) | 직접 정의 |

## import·참조

| 가져오는 대상 | 원본·경로 | 가져오는 조건·시점 | 용도 |
| --- | --- | --- | --- |
| `annotations` | `__future__` | 모듈을 읽을 때 항상 | 지연 타입 표기 |
| `hashlib` | `Python 표준 라이브러리` | 모듈을 읽을 때 항상 | 현재 원문 바이트의 지문 |
| `dataclass, replace` | `dataclasses` | 모듈을 읽을 때 항상 | 선택 정의와 원문을 유지하는 변경 사본 |
| `Literal` | `typing` | 모듈을 읽을 때 항상 | 명시적인 캡션 확인 방식 |
| `decode_corrections` | [../12-correction_io/design.md](../12-correction_io/design.md) | 모듈을 읽을 때 항상 | 수정안 전체 검사 |
| `_canonical, _is_digest` | [../08-feedback/design.md](../08-feedback/design.md) | 모듈을 읽을 때 항상 | 직렬화와 해시 형식 |
| `FigureCase, figure_cases` | [../28-figure_cases/design.md](../28-figure_cases/design.md) | 모듈을 읽을 때 항상 | 기존 그림 묶음 재확인 |
| `Change, CorrectionError, CorrectionSet, Element, Excluded, Resolution, StoredSnapshot, recheck_text` | [../../01-types/design.md](../../01-types/design.md) | 모듈을 읽을 때 항상 | 변경과 처리, 원래 근거, 작업자 및 사유 검사 |

```python
from __future__ import annotations

import hashlib
from dataclasses import dataclass, replace
from typing import Literal

from spec_parser.review.correction_io import decode_corrections
from spec_parser.review.feedback import _canonical, _is_digest
from spec_parser.review.figure_cases import FigureCase, figure_cases
from spec_parser.types import (
    Change, CorrectionError, CorrectionSet, Element, Excluded, Resolution, StoredSnapshot, recheck_text,
)
```

## 초기화·진입점

타입 표기는 지연 평가한다. 위 순서로 선언을 불러온 후 하위 정의를 등록한다. 별도 실행 진입점과 호출 간 공유하는 가변 상태가 없다.

## 상태·외부 변화

전달된 사본과 선택은 변경하지 않는다. 파일이나 네트워크 접근이 없다. 처리 이력과 사용자 승인·검수 기록을 저장하지 않는다.

## 외부 형식

수정안은 기존 스키마 1의 CorrectionSet을 정규 UTF-8 JSON으로 직렬화한 바이트다. 선택 지문은 승인 지문과 구분한다.

## 하위 설계

| 번호·이름 | 종류 | 담당 범위 | 설계서 | 구현 위치 |
| --- | --- | --- | --- | --- |
| 01 `spec_parser.review.figure_draft.FigureChoice` | 자료형 | 현재 원문을 보고 사람이 선택한 그림 한 개의 확인 범위와 이유를 구분한다. | [01-figurechoice/design.md](01-figurechoice/design.md) | [../../../../../../src/spec_parser/review/figure_draft.py](../../../../../../src/spec_parser/review/figure_draft.py) |
| 02 `spec_parser.review.figure_draft._selected` | 함수 | 같은 판본과 근거를 보고 선택한 그림만 다시 찾아 중복 없이 정렬한다. | [02-_selected/design.md](02-_selected/design.md) | [../../../../../../src/spec_parser/review/figure_draft.py](../../../../../../src/spec_parser/review/figure_draft.py) |
| 03 `spec_parser.review.figure_draft._confirmed_figure` | 함수 | 기존 캡션과 원래 자산을 유지하며 확정된 그림에서 내부 글자를 분리한다. | [03-_confirmed_figure/design.md](03-_confirmed_figure/design.md) | [../../../../../../src/spec_parser/review/figure_draft.py](../../../../../../src/spec_parser/review/figure_draft.py) |
| 04 `spec_parser.review.figure_draft._figure_changes` | 함수 | 한 쪽에 있는 여러 선택을 함께 보존하며 그림 내부 제외 근거를 한 번만 추가한다. | [04-_figure_changes/design.md](04-_figure_changes/design.md) | [../../../../../../src/spec_parser/review/figure_draft.py](../../../../../../src/spec_parser/review/figure_draft.py) |
| 05 `spec_parser.review.figure_draft._figure_resolutions` | 함수 | 각 그림의 원래 지적마다 처리 이유와 해당 원문 조각을 보존한다. | [05-_figure_resolutions/design.md](05-_figure_resolutions/design.md) | [../../../../../../src/spec_parser/review/figure_draft.py](../../../../../../src/spec_parser/review/figure_draft.py) |
| 06 `spec_parser.review.figure_draft.draft_figures` | 함수 | 원문 확인을 마친 여러 그림을 같은 사본의 단일 수정안 바이트로 준비한다. | [06-draft_figures/design.md](06-draft_figures/design.md) | [../../../../../../src/spec_parser/review/figure_draft.py](../../../../../../src/spec_parser/review/figure_draft.py) |

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../01-types/design.md](../../01-types/design.md) | 사본·원문 근거·사람의 수정 및 처리 자료 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../28-figure_cases/16-figure_cases/design.md](../28-figure_cases/16-figure_cases/design.md) | 현재 단독 그림과 지적에 대한 대조 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../08-feedback/17-_canonical/design.md](../08-feedback/17-_canonical/design.md) | 정규 JSON | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../08-feedback/18-_is_digest/design.md](../08-feedback/18-_is_digest/design.md) | 소문자 해시 형식 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../12-correction_io/05-decode_corrections/design.md](../12-correction_io/05-decode_corrections/design.md) | 기존 수정안 스키마 검사 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 의존 모듈과 선언을 불러온다. 실패하면 초기화를 중단한다.
2. 아래 검증에 필요한 공개 이름을 하위 계약대로 구성한다. 직접 실행해도 사용자 작업을 시작하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 선언과 연결 | 새 프로세스에서 모듈을 읽는다. | 공개 이름이 준비되고 사용자 자료 접근과 외부 호출은 없다. | 실제 경로와 import 그래프 및 호출을 관찰한다. |
| 02 같은 쪽 | 원문에서 선택한 그림 두 개와 기존 캡션 | 쪽 변경은 하나다. 두 그림의 원래 자산·매핑과 지적 근거를 각각 보존한다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 03 수정 불가 | 오래된 선택, 표 확인 누락, 그림 안 본문 또는 부재 확인 누락 | 수정안 전체 거부, 원래 사본 유지 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
