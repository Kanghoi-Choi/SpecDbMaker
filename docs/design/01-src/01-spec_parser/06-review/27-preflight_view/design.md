# spec_parser.review.preflight_view 소스 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 소스 파일이다.
- 이름은 `spec_parser.review.preflight_view`이고 구현 위치는 [../../../../../../src/spec_parser/review/preflight_view.py](../../../../../../src/spec_parser/review/preflight_view.py)이다.
- 정책을 선택했을 때 검수 단위와 대기·상한·측정 실패가 어떻게 달라지는지 한 번의 로컬 계산 결과로 보여 준다.
- 파일은 의존 선언과 이름을 연결하고 개별 처리와 자료 구성을 하위 설계에 맡긴다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 사용한다. 입력은 로컬 미리보기 결과 하나다. 설정과 원문을 직접 읽거나 검수 호출을 실행하지 않는다.

## 참조 계약

- [../26-preflight/02-reviewplan/design.md](../26-preflight/02-reviewplan/design.md)에서 동일한 세대의 전송 추산과 비교 계약을 따른다.
- [../26-preflight/01-plannedunit/design.md](../26-preflight/01-plannedunit/design.md)에서 단위별 결과 계약을 따른다.
- [../16-preview_html/design.md](../16-preview_html/design.md)에서 표시 자료형과 보고서 스타일 계약을 따른다.
- [../18-handoff_view/01-_pages/design.md](../18-handoff_view/01-_pages/design.md)에서 원문 물리 쪽 표시 계약을 따른다.

## 사용 조건과 보장

- 사용 전 한 판의 동일한 저장 세대와 정책으로 계산한 로컬 미리보기를 준비한다.
- 모듈을 읽으면 아래 선언을 사용할 수 있다. 읽기 실패 시 import 예외가 전파되며 파일이나 저장 기록을 변경하지 않는다.
- 표시를 실행 결과나 전송 허가로 사용하지 않는다. 실제 검수 전에는 원문 범위, 서비스의 제약과 비용을 별도로 확인한다.

## 공개 인터페이스

| 공개 이름 | 종류·역할 | 정의 위치·계약 | 공개 방식 |
| --- | --- | --- | --- |
| `preflight_sections` | 함수 · 전송 범위 요약과 현재 상태, 상태별 단위, 근거를 화면과 HTML에서 같은 순서로 제공한다. | [04-preflight_sections/design.md](04-preflight_sections/design.md) | 직접 정의 |
| `render_preflight` | 함수 · 전송할 원문과 서비스 설정을 담지 않는 오프라인 HTML을 구성한다. | [05-render_preflight/design.md](05-render_preflight/design.md) | 직접 정의 |

## import·참조

| 가져오는 대상 | 원본·경로 | 가져오는 조건·시점 | 용도 |
| --- | --- | --- | --- |
| `annotations` | `__future__` | 모듈을 읽을 때 항상 | 지연 타입 표기 |
| `base64, hashlib` | `Python 표준 라이브러리` | 모듈을 읽을 때 항상 | 스타일의 보안 정책 지문 |
| `Counter` | `collections` | 모듈을 읽을 때 항상 | 요청 상태·종류별 단위 수 |
| `escape` | `html` | 모듈을 읽을 때 항상 | 머리말 값 이스케이프 |
| `_pages` | [../18-handoff_view/design.md](../18-handoff_view/design.md) | 모듈을 읽을 때 항상 | 원문 쪽 표시 |
| `PlannedUnit, ReviewPlan` | [../26-preflight/design.md](../26-preflight/design.md) | 모듈을 읽을 때 항상 | 로컬 단위별 전송 범위와 상태 |
| `PreviewSection, _section_html, _STATES, _STYLE` | [../16-preview_html/design.md](../16-preview_html/design.md) | 모듈을 읽을 때 항상 | 화면용 표와 보고서 변환 |

```python
from __future__ import annotations

import base64
import hashlib
from collections import Counter
from html import escape

from spec_parser.review.handoff_view import _pages
from spec_parser.review.preflight import PlannedUnit, ReviewPlan
from spec_parser.review.preview_html import PreviewSection, _section_html, _STATES, _STYLE
```

## 초기화·진입점

타입 표기는 지연 평가한다. 위 순서로 선언을 불러온 후 하위 정의를 등록한다. 별도 실행 진입점과 호출 간 공유하는 가변 상태가 없다. 상태 순서와 한국어 안내, 단위·대조 종류를 표시하는 사전만 파일에서 정한다. 실행 중에는 바꾸지 않는다.

## 상태·외부 변화

주어진 값만 읽는다. 호출 사이에 가변 정보를 공유하지 않는다. 인증 정보·파일·네트워크에 접근하지 않는다.

## 외부 형식

사용자가 입력한 모델·주소·인증 값과 원문 이미지를 받지 않는다. 지문과 ID, 물리 쪽, 검수 상태, 요청 수·바이트와 상한을 UTF-8 HTML 문자열과 표에 표시한다. 준비된 이미지 밖의 절 제목 위치와 단위마다 해당 이미지 밖에 있는 절 제목 위치를 별도로 표시한다.

## 하위 설계

| 번호·이름 | 종류 | 담당 범위 | 설계서 | 구현 위치 |
| --- | --- | --- | --- | --- |
| 01 `spec_parser.review.preflight_view._summary` | 함수 | 준비된 요청과 미측정분을 고려한 호출·전송량 상한을 구분한다. | [01-_summary/design.md](01-_summary/design.md) | [../../../../../../src/spec_parser/review/preflight_view.py](../../../../../../src/spec_parser/review/preflight_view.py) |
| 02 `spec_parser.review.preflight_view._policies` | 함수 | 현재 실제 상태와 설정만 바꾼 평가를 같은 기준으로 비교한다. | [02-_policies/design.md](02-_policies/design.md) | [../../../../../../src/spec_parser/review/preflight_view.py](../../../../../../src/spec_parser/review/preflight_view.py) |
| 03 `spec_parser.review.preflight_view._row` | 함수 | 선택한 단위에서 원문 쪽과 항목 수·측정 결과·지문을 표시할 값을 만든다. | [03-_row/design.md](03-_row/design.md) | [../../../../../../src/spec_parser/review/preflight_view.py](../../../../../../src/spec_parser/review/preflight_view.py) |
| 04 `spec_parser.review.preflight_view.preflight_sections` | 함수 | 전송 범위 요약과 현재 상태, 상태별 단위, 근거를 화면과 HTML에서 같은 순서로 제공한다. | [04-preflight_sections/design.md](04-preflight_sections/design.md) | [../../../../../../src/spec_parser/review/preflight_view.py](../../../../../../src/spec_parser/review/preflight_view.py) |
| 05 `spec_parser.review.preflight_view.render_preflight` | 함수 | 전송할 원문과 서비스 설정을 담지 않는 오프라인 HTML을 구성한다. | [05-render_preflight/design.md](05-render_preflight/design.md) | [../../../../../../src/spec_parser/review/preflight_view.py](../../../../../../src/spec_parser/review/preflight_view.py) |

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../26-preflight/02-reviewplan/design.md](../26-preflight/02-reviewplan/design.md) | 동일한 세대의 전송 추산과 비교 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../26-preflight/01-plannedunit/design.md](../26-preflight/01-plannedunit/design.md) | 단위별 결과 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../16-preview_html/design.md](../16-preview_html/design.md) | 표시 자료형과 보고서 스타일 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../18-handoff_view/01-_pages/design.md](../18-handoff_view/01-_pages/design.md) | 원문 물리 쪽 표시 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 의존 모듈과 선언을 불러온다. 실패하면 초기화를 중단한다.
2. 아래 검증에 필요한 공개 이름을 하위 계약대로 구성한다. 직접 실행해도 사용자 작업을 시작하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 선언과 연결 | 새 프로세스에서 모듈을 읽는다. | 공개 이름이 준비되고 사용자 자료 접근과 외부 호출은 없다. | 실제 경로와 import 그래프 및 호출을 관찰한다. |
| 02 공통 표시 | 현재 판본 한 개의 계획 | 표와 HTML의 순서·지문·집계가 같다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 03 로컬 열람 | 비한글 ID·HTML 기호·여러 쪽과 미측정 | 실행 코드·외부 자료 없이 한글과 줄바꿈 및 긴 값을 읽을 수 있다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
