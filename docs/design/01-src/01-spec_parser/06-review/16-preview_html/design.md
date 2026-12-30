# spec_parser.review.preview_html 설계

상위 [../design.md](../design.md)

## 요약

- 종류: 소스 파일
- 이름: `spec_parser.review.preview_html`
- 구현 위치: [../../../../../../src/spec_parser/review/preview_html.py](../../../../../../src/spec_parser/review/preview_html.py)
- 역할: 저장 전 변경과 근거를 비교하는 오프라인 보고서
- 직접 구현하는 범위: import와 선언 배치 및 공통 상수
- 하위가 담당하는 범위: 공통 표시 행, 셀·객체 전후 차이, 처리·근거·출처, 검수 영향, HTML 구성

## 범위·전제·실행 환경

Python 3.12 가상환경에서 사용한다. 읽기 전용 결과 한 개를 표시한다. 페이지는 동작 코드와 외부 참조 없이 브라우저의 기본 표·펼침 기능을 사용한다.

## 참조 계약

- [../14-preview/design.md](../14-preview/design.md) · 게시 전 한 판의 결과와 검수 단위·근거 지문
- [../15-draft/design.md](../15-draft/design.md) · 채택한 의견의 질문과 출처
- [../../01-types/40-change/design.md](../../01-types/40-change/design.md) · 전체 객체 교체와 삭제
- [../../01-types/21-cell/design.md](../../01-types/21-cell/design.md) · 표 시작 행·열과 값·조각
- [../../01-types/16-fragment/design.md](../../01-types/16-fragment/design.md) · 원문 위치와 문자

## 사용 조건과 보장

- 사용 전 조건: 동일한 미리보기에서 계산한 결과를 수정하지 않고 전달한다.
- 정상 완료 시 보장: 사람이 읽는 표시 행과 HTML은 같은 자료를 사용한다. 저장 성공이나 최종 승인으로 표시하지 않는다.
- 실패 시 보장: 잘못된 입력과 변환 오류를 호출자에게 전달한다. 파일을 쓰거나 내용을 전송하지 않는다.
- 사용자 책임: 보고서에는 판독 내용과 의견이 들어갈 수 있다. 로컬에서 취급하며 현재 기준이 바뀌면 다시 미리 본다.

## 공개 인터페이스

| 공개 이름 | 종류·역할 | 정의 위치·계약 | 공개 방식 |
| --- | --- | --- | --- |
| `PreviewSection` | 자료형 · 서로 다른 화면에서 공유하는 표시용 표 | [01-previewsection/design.md](01-previewsection/design.md) | 모듈에서 직접 정의 |
| `preview_sections` | 함수 · 각 화면에서 사용할 비교 표를 순서대로 만든다. | [13-preview_sections/design.md](13-preview_sections/design.md) | 모듈에서 직접 정의 |
| `render_preview` | 함수 · 외부 자원과 저장 기능 없이 전체 비교 표를 표시하는 HTML을 구성한다. | [15-render_preview/design.md](15-render_preview/design.md) | 모듈에서 직접 정의 |

## import·참조

```python
from __future__ import annotations

import base64
import hashlib
import json
from dataclasses import asdict, dataclass
from html import escape

from spec_parser.review.draft import FeedbackPreview
from spec_parser.review.preview import CorrectionPreview
from spec_parser.types import Cell, Change, Fragment, TableContent
```

모두 모듈을 읽을 때 사용한다. annotations로 타입 표기의 평가를 늦춘다. 표준 라이브러리로 원래 값을 JSON에 표시하고 HTML 문자와 고정 스타일 지문을 처리한다. 결과 자료형은 표시할 값의 출처다.

## 상수·파일 수준 상태

`_STYLE`은 항상 같은 CSS를 담은 모듈 전용 문자열이다. `_STATES`는 기준·예상 상태 네 가지, `_FIELDS`는 컬렉션 이름 네 가지의 한글 표시 사전이다. 모듈 초기화 때 생성하고 호출 중에는 수정하지 않는다. 화면 너비가 좁으면 비교 행도 한 열로 배치한다.

| 값 | 표시 문구 |
| --- | --- |
| `needs_correction` | 지적 처리 필요 |
| `needs_review` | 검수 필요 |
| `ready_for_approval` | 사람의 승인 대기 |
| `approved` | 승인 유효 |
| `pages` | 쪽 |
| `sections` | 섹션 |
| `elements` | 요소 |
| `asset_requests` | 그림 영역 |

## 초기화·진입점

의존 선언을 불러오고 위 공개 선언과 내부 도우미를 정의한다. 가져오기 실패는 호출자에게 전파한다. 명령줄 진입점과 자동 실행은 없다.

## 상태·외부 변화

전달받은 결과와 모듈의 읽기 전용 문구만 사용한다. 원문·수정 파일·저장 묶음을 열지 않고 외부 작업을 시작하지 않는다.

## 외부 형식

UTF-8로 표시하는 독립 HTML 문자열이다. 모든 동적 문자열은 본문에서 HTML 이스케이프한다. 스타일 블록은 SHA-256으로 고정하며 스크립트·폼·외부 자원·기본 주소 변경을 허용하지 않는다. 사용자가 지정하지 않은 절대경로를 삽입하지 않는다.

## 하위 설계

| 번호·이름 | 종류 | 담당 범위 | 설계서 | 구현 위치 |
| --- | --- | --- | --- | --- |
| 01 `PreviewSection` | 자료형(dataclass) | 서로 다른 화면에서 공유하는 표시용 표 | [01-previewsection/design.md](01-previewsection/design.md) | [../../../../../../src/spec_parser/review/preview_html.py](../../../../../../src/spec_parser/review/preview_html.py) |
| 02 `_json` | 함수 | 필드의 실제 값과 타입을 읽을 수 있는 JSON으로 표시한다. | [02-_json/design.md](02-_json/design.md) | [../../../../../../src/spec_parser/review/preview_html.py](../../../../../../src/spec_parser/review/preview_html.py) |
| 03 `_fields` | 함수 | 요청별 변경 전후에 차이가 있는 경로를 찾는다. | [03-_fields/design.md](03-_fields/design.md) | [../../../../../../src/spec_parser/review/preview_html.py](../../../../../../src/spec_parser/review/preview_html.py) |
| 04 `_cell_text` | 함수 | 표의 한 셀을 상태와 실제 값으로 표현한다. | [04-_cell_text/design.md](04-_cell_text/design.md) | [../../../../../../src/spec_parser/review/preview_html.py](../../../../../../src/spec_parser/review/preview_html.py) |
| 05 `_cell_rows` | 함수 | 표에서 바뀐 칸만 읽기 쉬운 위치로 나타낸다. | [05-_cell_rows/design.md](05-_cell_rows/design.md) | [../../../../../../src/spec_parser/review/preview_html.py](../../../../../../src/spec_parser/review/preview_html.py) |
| 06 `_fragment` | 함수 | 원문 위치와 전사를 표시한다. | [06-_fragment/design.md](06-_fragment/design.md) | [../../../../../../src/spec_parser/review/preview_html.py](../../../../../../src/spec_parser/review/preview_html.py) |
| 07 `_origins` | 함수 | 사용자가 선택한 의견과 그 출처를 표시한다. | [07-_origins/design.md](07-_origins/design.md) | [../../../../../../src/spec_parser/review/preview_html.py](../../../../../../src/spec_parser/review/preview_html.py) |
| 08 `_status` | 함수 | 검수 상태·미검수 수·승인 변화를 비교한다. | [08-_status/design.md](08-_status/design.md) | [../../../../../../src/spec_parser/review/preview_html.py](../../../../../../src/spec_parser/review/preview_html.py) |
| 09 `_issues` | 함수 | 지적이 해결·잔존·추가·재개·유보되는 경우를 나눈다. | [09-_issues/design.md](09-_issues/design.md) | [../../../../../../src/spec_parser/review/preview_html.py](../../../../../../src/spec_parser/review/preview_html.py) |
| 10 `_impact` | 함수 | 검수할 단위와 변경 이유를 비교한다. | [10-_impact/design.md](10-_impact/design.md) | [../../../../../../src/spec_parser/review/preview_html.py](../../../../../../src/spec_parser/review/preview_html.py) |
| 11 `_identity` | 함수 | 판본과 현재 세대, 변경 전후의 지문을 표시한다. | [11-_identity/design.md](11-_identity/design.md) | [../../../../../../src/spec_parser/review/preview_html.py](../../../../../../src/spec_parser/review/preview_html.py) |
| 12 `_requests` | 함수 | 변경 대상·지적 처리 근거와 영역 재생성 계획을 분리한다. | [12-_requests/design.md](12-_requests/design.md) | [../../../../../../src/spec_parser/review/preview_html.py](../../../../../../src/spec_parser/review/preview_html.py) |
| 13 `preview_sections` | 함수 | 각 화면에서 사용할 비교 표를 순서대로 만든다. | [13-preview_sections/design.md](13-preview_sections/design.md) | [../../../../../../src/spec_parser/review/preview_html.py](../../../../../../src/spec_parser/review/preview_html.py) |
| 14 `_section_html` | 함수 | 표 제목과 각 셀을 실행되지 않는 HTML로 감싼다. | [14-_section_html/design.md](14-_section_html/design.md) | [../../../../../../src/spec_parser/review/preview_html.py](../../../../../../src/spec_parser/review/preview_html.py) |
| 15 `render_preview` | 함수 | 외부 자원과 저장 기능 없이 전체 비교 표를 표시하는 HTML을 구성한다. | [15-render_preview/design.md](15-render_preview/design.md) | [../../../../../../src/spec_parser/review/preview_html.py](../../../../../../src/spec_parser/review/preview_html.py) |

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../14-preview/design.md](../14-preview/design.md) | 게시 전 한 판의 결과와 검수 단위·근거 지문 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../15-draft/design.md](../15-draft/design.md) | 채택한 의견의 질문과 출처 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../01-types/40-change/design.md](../../01-types/40-change/design.md) | 전체 객체 교체와 삭제 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../01-types/21-cell/design.md](../../01-types/21-cell/design.md) | 표 시작 행·열과 값·조각 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../01-types/16-fragment/design.md](../../01-types/16-fragment/design.md) | 원문 위치와 문자 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| preview_html-1 표시 | 두 셀과 지적별 의견 | 원래 위치와 미리보기의 변경·근거·영향 수가 일치한다. | 공통 행과 렌더링된 표를 대조한다. |
| preview_html-2 격리 | 태그·스크립트·외부 주소가 포함된 입력 | 일반 텍스트로만 보이고 외부 요청·저장이 없다. | 격리 브라우저에서 네트워크와 DOM을 검사한다. |
| preview_html-3 경계 | 긴 지문과 작은 화면 | 본문과 전후 값을 모두 읽을 수 있다. | 창 너비별 가로 넘침과 펼침 동작을 확인한다. |
