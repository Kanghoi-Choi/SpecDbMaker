# spec_parser.review.handoff_view 소스 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 소스 파일이다.
- 이름은 `spec_parser.review.handoff_view`이고 구현 위치는 [../../../../../../src/spec_parser/review/handoff_view.py](../../../../../../src/spec_parser/review/handoff_view.py)이다.
- 재개봉한 세대의 상태를 화면과 오프라인 HTML에 같은 내용으로 전달한다.
- 파일은 의존 선언과 이름을 연결하고 개별 처리와 자료 구성을 하위 설계에 맡긴다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 사용한다. 저장된 현황만 제시한다. 질문과 검수 실패를 중복 집계하지 않는다.

## 참조 계약

- [../17-handoff/04-reviewhandoff/design.md](../17-handoff/04-reviewhandoff/design.md)에서 현재 결과와 비교 기준 계약을 따른다.
- [../16-preview_html/design.md](../16-preview_html/design.md)에서 접을 수 있는 오프라인 표 서식과 이스케이프 계약을 따른다.

## 사용 조건과 보장

- 사용 전 같은 계보의 세대를 확인한 `ReviewHandoff`를 준비한다.
- 모듈을 읽으면 아래 선언을 사용할 수 있다. 읽기 실패 시 import 예외가 전파되며 파일이나 저장 기록을 변경하지 않는다.
- 호출자는 조회 시점과 버전을 표시하고 재검수·최종 승인 요청을 이 조회와 분리한다.

## 공개 인터페이스

| 공개 이름 | 종류·역할 | 정의 위치·계약 | 공개 방식 |
| --- | --- | --- | --- |
| `handoff_sections` | 함수 · 대조한 현황, 다음 행동과 판정 근거를 같은 순서의 표로 묶는다. | [08-handoff_sections/design.md](08-handoff_sections/design.md) | 직접 정의 |
| `render_handoff` | 함수 · 네트워크와 입력 양식이 없는 인계 HTML 한 편을 만든다. | [09-render_handoff/design.md](09-render_handoff/design.md) | 직접 정의 |

## import·참조

| 가져오는 대상 | 원본·경로 | 가져오는 조건·시점 | 용도 |
| --- | --- | --- | --- |
| `annotations` | `__future__` | 모듈을 읽을 때 항상 | 지연 타입 표기 |
| `base64, hashlib` | `Python 표준 라이브러리` | 모듈을 읽을 때 항상 | 스타일의 콘텐츠 보안 정책 지문 |
| `escape` | `html` | 모듈을 읽을 때 항상 | 표제와 주석 이스케이프 |
| `HandoffQuestion, HandoffUnit, ReviewHandoff` | [../17-handoff/design.md](../17-handoff/design.md) | 모듈을 읽을 때 항상 | 실제 검수·질문 결과 |
| `PreviewSection, _section_html, _STATES, _STYLE` | [../16-preview_html/design.md](../16-preview_html/design.md) | 모듈을 읽을 때 항상 | 화면과 공통인 항목·상태명·스타일과 HTML 변환 |

```python
from __future__ import annotations

import base64
import hashlib
from html import escape

from spec_parser.review.handoff import HandoffQuestion, HandoffUnit, ReviewHandoff
from spec_parser.review.preview_html import PreviewSection, _section_html, _STATES, _STYLE
```

## 초기화·진입점

타입 표기는 지연 평가한다. 위 순서로 선언을 불러온 후 하위 정의를 등록한다. 별도 실행 진입점과 호출 간 공유하는 가변 상태가 없다.

## 상태·외부 변화

호출에 전달한 값과 정적 표시 서식만 사용한다. 파일·네트워크·외부 프로세스·브라우저 저장소에 접근하지 않는다.

## 외부 형식

보고서와 섹션은 메모리 값이다. 표시 내용은 한글 일반 텍스트이고 HTML에 넣을 때 이스케이프한다. 작업 폴더 절대경로와 검수 응답 본문·서비스 설정값은 별도 항목으로 넣지 않는다.

## 하위 설계

| 번호·이름 | 종류 | 담당 범위 | 설계서 | 구현 위치 |
| --- | --- | --- | --- | --- |
| 01 `spec_parser.review.handoff_view._pages` | 함수 | 여러 PDF 쪽을 한 위치 표기로 만든다. | [01-_pages/design.md](01-_pages/design.md) | [../../../../../../src/spec_parser/review/handoff_view.py](../../../../../../src/spec_parser/review/handoff_view.py) |
| 02 `spec_parser.review.handoff_view._next_steps` | 함수 | 남은 의무별로 실행할 사람의 다음 행동을 제시한다. | [02-_next_steps/design.md](02-_next_steps/design.md) | [../../../../../../src/spec_parser/review/handoff_view.py](../../../../../../src/spec_parser/review/handoff_view.py) |
| 03 `spec_parser.review.handoff_view._counts` | 함수 | 직전과 현재의 실제 상태를 같은 기준으로 표시한다. | [03-_counts/design.md](03-_counts/design.md) | [../../../../../../src/spec_parser/review/handoff_view.py](../../../../../../src/spec_parser/review/handoff_view.py) |
| 04 `spec_parser.review.handoff_view._unit_reason` | 함수 | 단위별로 검수 필요 사유와 이전 성공의 유효성을 해석한다. | [04-_unit_reason/design.md](04-_unit_reason/design.md) | [../../../../../../src/spec_parser/review/handoff_view.py](../../../../../../src/spec_parser/review/handoff_view.py) |
| 05 `spec_parser.review.handoff_view._relation` | 함수 | 질문에 연결된 지적의 확인 범위를 표시한다. | [05-_relation/design.md](05-_relation/design.md) | [../../../../../../src/spec_parser/review/handoff_view.py](../../../../../../src/spec_parser/review/handoff_view.py) |
| 06 `spec_parser.review.handoff_view._open_sections` | 함수 | 일반 지적을 진행 상태별로 분리해 원문과 근거를 보인다. | [06-_open_sections/design.md](06-_open_sections/design.md) | [../../../../../../src/spec_parser/review/handoff_view.py](../../../../../../src/spec_parser/review/handoff_view.py) |
| 07 `spec_parser.review.handoff_view._review_sections` | 함수 | 필수 단위의 검수 상태와 만료된 실패 표시를 분리한다. | [07-_review_sections/design.md](07-_review_sections/design.md) | [../../../../../../src/spec_parser/review/handoff_view.py](../../../../../../src/spec_parser/review/handoff_view.py) |
| 08 `spec_parser.review.handoff_view.handoff_sections` | 함수 | 대조한 현황, 다음 행동과 판정 근거를 같은 순서의 표로 묶는다. | [08-handoff_sections/design.md](08-handoff_sections/design.md) | [../../../../../../src/spec_parser/review/handoff_view.py](../../../../../../src/spec_parser/review/handoff_view.py) |
| 09 `spec_parser.review.handoff_view.render_handoff` | 함수 | 네트워크와 입력 양식이 없는 인계 HTML 한 편을 만든다. | [09-render_handoff/design.md](09-render_handoff/design.md) | [../../../../../../src/spec_parser/review/handoff_view.py](../../../../../../src/spec_parser/review/handoff_view.py) |

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../17-handoff/04-reviewhandoff/design.md](../17-handoff/04-reviewhandoff/design.md) | 현재 결과와 비교 기준 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../16-preview_html/design.md](../16-preview_html/design.md) | 접을 수 있는 오프라인 표 서식과 이스케이프 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 의존 모듈과 선언을 불러온다. 실패하면 초기화를 중단한다.
2. 아래 검증에 필요한 공개 이름을 하위 계약대로 구성한다. 직접 실행해도 사용자 작업을 시작하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 선언과 연결 | 새 프로세스에서 모듈을 읽는다. | 공개 이름이 준비되고 사용자 자료 접근과 외부 호출은 없다. | 실제 경로와 import 그래프 및 호출을 관찰한다. |
| 02 같은 입력 | 실패한 단위와 독립 질문이 같이 있는 결과 | 같은 개수와 이유를 표시한다. 자동 실행 없이 열 수 있다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 03 위치·표현 | 제목과 사유에 HTML 태그 모양 문구 | 일반 텍스트로만 표시한다. 원격 자원 요청은 없다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
