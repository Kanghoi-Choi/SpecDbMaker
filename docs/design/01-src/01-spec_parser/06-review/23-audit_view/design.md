# spec_parser.review.audit_view 소스 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 소스 파일이다.
- 이름은 `spec_parser.review.audit_view`이고 구현 위치는 [../../../../../../src/spec_parser/review/audit_view.py](../../../../../../src/spec_parser/review/audit_view.py)이다.
- 지적을 원문별로 접어 보고 현재 자동 해소 표본의 실제 위치와 파싱 내용·판독 근거를 대조할 수 있게 한다.
- 파일은 의존 선언과 이름을 연결하고 개별 처리와 자료 구성을 하위 설계에 맡긴다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 사용한다. 메모리의 보고서와 선택한 원문 PDF 바이트를 로컬에서만 사용한다.

## 참조 계약

- [../22-audit/04-reviewaudit/design.md](../22-audit/04-reviewaudit/design.md)에서 현재 분류와 표본·판본 정보 계약을 따른다.
- [../21-automatic/01-checkresult/design.md](../21-automatic/01-checkresult/design.md)에서 원문 위치와 판독값·충돌 계약을 따른다.
- [../../03-pdf_source/03-__init__/02-render_regions/design.md](../../03-pdf_source/03-__init__/02-render_regions/design.md)에서 동일한 원문의 PNG 영역 계약을 따른다.
- [../16-preview_html/design.md](../16-preview_html/design.md)에서 기본 상태 표시와 서식 계약을 따른다.
- [../32-conflicts/04-conflict_batches/design.md](../32-conflicts/04-conflict_batches/design.md)에서 현재 직접 확인 목록에 있는 보류의 원인과 연결된 묶음 계약을 따른다.

## 사용 조건과 보장

- 사용 전 review_audit에서 얻은 현재 결과를 사용한다. 원문을 함께 표시할 때는 동일한 판본의 PDF 전체 바이트가 필요하다.
- 모듈을 읽으면 아래 선언을 사용할 수 있다. 읽기 실패 시 import 예외가 전파되며 파일이나 저장 기록을 변경하지 않는다.
- 원문과 검사 사유가 포함될 수 있으므로 보관과 공유는 사용자가 결정한다. 현재 평가가 바뀌면 다시 만든다.

## 공개 인터페이스

| 공개 이름 | 종류·역할 | 정의 위치·계약 | 공개 방식 |
| --- | --- | --- | --- |
| `render_audit` | 함수 · 읽기 전용으로 볼 수 있는 한 판의 예외·자동 해소·표본 보고서를 만든다. | [11-render_audit/design.md](11-render_audit/design.md) | 직접 정의 |

## import·참조

| 가져오는 대상 | 원본·경로 | 가져오는 조건·시점 | 용도 |
| --- | --- | --- | --- |
| `annotations` | `__future__` | 모듈을 읽을 때 항상 | 타입 표기 지연 |
| `base64, hashlib` | `base64, hashlib` | 모듈을 읽을 때 항상 | PNG와 서식 해시 인코딩 및 PDF 지문 비교 |
| `defaultdict` | `collections` | 모듈을 읽을 때 항상 | 우선 사유별 묶음 표시 |
| `escape` | `html` | 모듈을 읽을 때 항상 | 판본·지적·근거 이스케이프 |
| `BytesIO` | `io` | 모듈을 읽을 때 항상 | 메모리 그림 바이트 읽기 |
| `category` | `unicodedata` | 모듈을 읽을 때 항상 | 표시를 바꾸는 제어 문자 명시 |
| `Image` | `PIL` | 모듈을 읽을 때 항상 | 표본 PNG 무결성 검사와 실제 디코딩 |
| `render_regions` | [../../03-pdf_source/03-__init__/design.md](../../03-pdf_source/03-__init__/design.md) | 모듈을 읽을 때 항상 | 점검 표본의 원문 영역 생성 |
| `AuditCase, AuditIssue, AuditMatch, ReviewAudit` | [../22-audit/design.md](../22-audit/design.md) | 모듈을 읽을 때 항상 | 표본·예외·대기와 평가 근거 |
| `CheckResult` | [../21-automatic/design.md](../21-automatic/design.md) | 모듈을 읽을 때 항상 | 기대값과 판독 결과 대조 |
| `ConflictBatch, conflict_batches` | [../32-conflicts/design.md](../32-conflicts/design.md) | 모듈을 읽을 때 항상 | 하나의 이유로 연결된 직접 확인 묶음과 재계산 순서 |
| `_pages` | [../18-handoff_view/design.md](../18-handoff_view/design.md) | 모듈을 읽을 때 항상 | 물리 쪽 표시 |
| `PreviewSection, _section_html, _STATES, _STYLE` | [../16-preview_html/design.md](../16-preview_html/design.md) | 모듈을 읽을 때 항상 | 기본 읽기 전용 표·상태와 화면 서식 |
| `AssetResult, Box, RegionRequest` | [../../01-types/design.md](../../01-types/design.md) | 모듈을 읽을 때 항상 | 원문 대조 위치 지정 |

```python
from __future__ import annotations

import base64
import hashlib
from collections import defaultdict
from html import escape
from io import BytesIO
from unicodedata import category

from PIL import Image

from spec_parser.pdf_source import render_regions
from spec_parser.review.audit import AuditCase, AuditIssue, AuditMatch, ReviewAudit
from spec_parser.review.automatic import CheckResult
from spec_parser.review.conflicts import ConflictBatch, conflict_batches
from spec_parser.review.handoff_view import _pages
from spec_parser.review.preview_html import PreviewSection, _section_html, _STATES, _STYLE
from spec_parser.types import AssetResult, Box, RegionRequest
```

## 초기화·진입점

타입 표기는 지연 평가한다. 위 순서로 선언을 불러온 후 하위 정의를 등록한다. 별도 실행 진입점과 호출 간 공유하는 가변 상태가 없다. _REASONS와 _METHODS는 화면에 쓸 사유와 대조 방법의 한글 표기다. _AUDIT_STYLE은 기존 미리보기의 기본 서식을 확장해 표본 원문과 두 판독값을 작은 화면에서도 비교하도록 한다. 이 세 상수는 설정한 뒤 수정하지 않는다. 충돌 관계가 있을 때만 우선순위와 해당 묶음을 연결하는 내부 링크를 추가한다.

## 상태·외부 변화

메모리에서 문자열을 생성한다. 추가 검수, 저장·승인·수정 또는 원문 전송을 실행하지 않는다.

## 외부 형식

네트워크 요청과 실행 스크립트가 없는 한국어 HTML이다. 원문 대조 그림은 표본만 포함할 수 있다. 인라인 스타일은 고정 서식의 해시로 제한한다.

## 하위 설계

| 번호·이름 | 종류 | 담당 범위 | 설계서 | 구현 위치 |
| --- | --- | --- | --- | --- |
| 01 `spec_parser.review.audit_view._text` | 함수 | 외부 입력을 실행되지 않는 독립된 텍스트로 표시한다. | [01-_text/design.md](01-_text/design.md) | [../../../../../../src/spec_parser/review/audit_view.py](../../../../../../src/spec_parser/review/audit_view.py) |
| 02 `spec_parser.review.audit_view._images` | 함수 | 같은 원문임을 먼저 확인한 다음 표본 위치의 그림만 만든다. | [02-_images/design.md](02-_images/design.md) | [../../../../../../src/spec_parser/review/audit_view.py](../../../../../../src/spec_parser/review/audit_view.py) |
| 03 `spec_parser.review.audit_view._header` | 함수 | 현재 판본과 검수 상태, 직접 확인·대기·실패·자동 해소 규모를 구분한다. | [03-_header/design.md](03-_header/design.md) | [../../../../../../src/spec_parser/review/audit_view.py](../../../../../../src/spec_parser/review/audit_view.py) |
| 04 `spec_parser.review.audit_view._comparison` | 함수 | 원문을 판독한 결과와 파싱 결과, 충돌 및 미검수 근거를 같이 표시한다. | [04-_comparison/design.md](04-_comparison/design.md) | [../../../../../../src/spec_parser/review/audit_view.py](../../../../../../src/spec_parser/review/audit_view.py) |
| 05 `spec_parser.review.audit_view._issue` | 함수 | 개별 지적의 고유 ID와 직접 지적된 쪽·사유를 표시한다. | [05-_issue/design.md](05-_issue/design.md) | [../../../../../../src/spec_parser/review/audit_view.py](../../../../../../src/spec_parser/review/audit_view.py) |
| 06 `spec_parser.review.audit_view._case` | 함수 | 같은 원문에서 확인할 지적과 대조 근거를 한 번에 펼칠 수 있도록 한다. | [06-_case/design.md](06-_case/design.md) | [../../../../../../src/spec_parser/review/audit_view.py](../../../../../../src/spec_parser/review/audit_view.py) |
| 07 `spec_parser.review.audit_view._queue` | 함수 | 직접 확인 또는 대기 묶음을 우선 사유별로 나누어 표시한다. | [07-_queue/design.md](07-_queue/design.md) | [../../../../../../src/spec_parser/review/audit_view.py](../../../../../../src/spec_parser/review/audit_view.py) |
| 08 `spec_parser.review.audit_view._match` | 함수 | 자동 해소 한 대상의 상세와 선택한 표본의 원문을 제공한다. | [08-_match/design.md](08-_match/design.md) | [../../../../../../src/spec_parser/review/audit_view.py](../../../../../../src/spec_parser/review/audit_view.py) |
| 09 `spec_parser.review.audit_view._matches` | 함수 | 표본과 전체 자동 해소 내역을 각각 한 구역에 정리한다. | [09-_matches/design.md](09-_matches/design.md) | [../../../../../../src/spec_parser/review/audit_view.py](../../../../../../src/spec_parser/review/audit_view.py) |
| 10 `spec_parser.review.audit_view._records` | 함수 | 현재 검수 실패와 원문·문서·근거 지문을 표시한다. | [10-_records/design.md](10-_records/design.md) | [../../../../../../src/spec_parser/review/audit_view.py](../../../../../../src/spec_parser/review/audit_view.py) |
| 11 `spec_parser.review.audit_view.render_audit` | 함수 | 읽기 전용으로 볼 수 있는 한 판의 예외·자동 해소·표본 보고서를 만든다. | [11-render_audit/design.md](11-render_audit/design.md) | [../../../../../../src/spec_parser/review/audit_view.py](../../../../../../src/spec_parser/review/audit_view.py) |
| 12 `spec_parser.review.audit_view._png` | 함수 | 잘못된 그림이 정상적인 표본처럼 보이지 않도록 PNG의 형식과 내용을 확인한다. | [12-_png/design.md](12-_png/design.md) | [../../../../../../src/spec_parser/review/audit_view.py](../../../../../../src/spec_parser/review/audit_view.py) |
| 13 `spec_parser.review.audit_view._visible` | 함수 | 제어 문자와 표시 방향을 바꾸는 서식을 코드 포인트로 보여 준다. | [13-_visible/design.md](13-_visible/design.md) | [../../../../../../src/spec_parser/review/audit_view.py](../../../../../../src/spec_parser/review/audit_view.py) |
| 14 `spec_parser.review.audit_view._batch_links` | 함수 | 한 원인에 함께 연결된 묶음의 위치와 실제 대조 내용을 연결한다. | [14-_batch_links/design.md](14-_batch_links/design.md) | [../../../../../../src/spec_parser/review/audit_view.py](../../../../../../src/spec_parser/review/audit_view.py) |
| 15 `spec_parser.review.audit_view._priority` | 함수 | 보류의 실제 원인을 한 곳에서 찾도록 판별 확인 순서와 이동 번호를 만든다. | [15-_priority/design.md](15-_priority/design.md) | [../../../../../../src/spec_parser/review/audit_view.py](../../../../../../src/spec_parser/review/audit_view.py) |

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../22-audit/04-reviewaudit/design.md](../22-audit/04-reviewaudit/design.md) | 현재 분류와 표본·판본 정보 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../21-automatic/01-checkresult/design.md](../21-automatic/01-checkresult/design.md) | 원문 위치와 판독값·충돌 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../03-pdf_source/03-__init__/02-render_regions/design.md](../../03-pdf_source/03-__init__/02-render_regions/design.md) | 동일한 원문의 PNG 영역 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../16-preview_html/design.md](../16-preview_html/design.md) | 기본 상태 표시와 서식 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../32-conflicts/04-conflict_batches/design.md](../32-conflicts/04-conflict_batches/design.md) | 현재 직접 확인 목록에 있는 보류의 원인과 연결된 묶음 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 의존 모듈과 선언을 불러온다. 실패하면 초기화를 중단한다.
2. 아래 검증에 필요한 공개 이름을 하위 계약대로 구성한다. 직접 실행해도 사용자 작업을 시작하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 선언과 연결 | 새 프로세스에서 모듈을 읽는다. | 공개 이름이 준비되고 사용자 자료 접근과 외부 호출은 없다. | 실제 경로와 import 그래프 및 호출을 관찰한다. |
| 02 화면 | 오류와 대기, 표본이 공존하는 보고서 | 각 건수와 쪽·원래 ID·판독 근거를 확인할 수 있다. | 화면 크기를 바꿔 접근성과 위치·수 및 표본 원문을 대조한다. |
| 03 원문 | PDF 지문이 다르거나 그림을 만들지 못함 | 다른 원문은 거부하고 개별 생성 실패는 위치와 함께 표시한다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
