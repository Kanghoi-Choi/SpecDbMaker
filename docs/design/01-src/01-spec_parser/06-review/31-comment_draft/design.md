# spec_parser.review.comment_draft 소스 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 소스 파일이다.
- 이름은 `spec_parser.review.comment_draft`이고 구현 위치는 [../../../../../../src/spec_parser/review/comment_draft.py](../../../../../../src/spec_parser/review/comment_draft.py)이다.
- 확인한 완전한 줄의 원문·문자 지적만 사람의 한 줄별 결정에 연결한다.
- 파일은 의존 선언과 이름을 연결하고 개별 처리와 자료 구성을 하위 설계에 맡긴다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 사용한다. 코드 예시에서 사람이 왼쪽부터 실제로 읽고 공백을 포함한 원문 순서가 일치한다고 확인한 주석만 다룬다. 글자를 돌리거나 본문·코드·미확정 구조를 수정하지 않는다. 전체 상자나 모든 줄을 선택하는 명령은 없다.

## 참조 계약

- [../../01-types/design.md](../../01-types/design.md)에서 사본·판정과 오류 계약을 따른다.
- [../30-comment_lines/06-comment_lines/design.md](../30-comment_lines/06-comment_lines/design.md)에서 현재 확인할 원문 줄과 지문 계약을 따른다.
- [../08-feedback/17-_canonical/design.md](../08-feedback/17-_canonical/design.md)에서 정규 JSON 계약을 따른다.
- [../08-feedback/18-_is_digest/design.md](../08-feedback/18-_is_digest/design.md)에서 소문자 해시 형식 계약을 따른다.
- [../12-correction_io/05-decode_corrections/design.md](../12-correction_io/05-decode_corrections/design.md)에서 기존 수정안 스키마 검사 계약을 따른다.

## 사용 조건과 보장

- 사용 전 사용자가 각 선택 줄의 실제 인쇄와 문자 순서를 보고 지적마다 별도 수정이 필요하지 않다고 확인했다.
- 모듈을 읽으면 아래 선언을 사용할 수 있다. 읽기 실패 시 import 예외가 전파되며 파일이나 저장 기록을 변경하지 않는다.
- 호출자가 실제 선택·작업자·확인 의사를 확인하고 수정안 바이트와 영향을 사용자에게 보여 준 뒤 별도의 확인을 받아야 한다. 실제 저장은 기존 확인 후 반영 절차를 따른다.

## 공개 인터페이스

| 공개 이름 | 종류·역할 | 정의 위치·계약 | 공개 방식 |
| --- | --- | --- | --- |
| `CommentChoice` | 자료형 · 왼쪽부터 모든 글자와 순서를 사람이 대조한 주석 한 줄의 결정을 나타낸다. | [01-commentchoice/design.md](01-commentchoice/design.md) | 직접 정의 |
| `draft_comments` | 함수 · 직접 확인한 기울인 주석의 문자 방향 지적만 기각하는 수정안 바이트를 만든다. | [03-draft_comments/design.md](03-draft_comments/design.md) | 직접 정의 |

## import·참조

| 가져오는 대상 | 원본·경로 | 가져오는 조건·시점 | 용도 |
| --- | --- | --- | --- |
| `annotations` | `__future__` | 모듈을 읽을 때 항상 | 지연 타입 표기 |
| `hashlib` | `Python 표준 라이브러리` | 모듈을 읽을 때 항상 | 현재 원문 바이트의 지문 |
| `dataclass` | `dataclasses` | 모듈을 읽을 때 항상 | 사용자의 명시적 선택 |
| `comment_lines` | [../30-comment_lines/design.md](../30-comment_lines/design.md) | 모듈을 읽을 때 항상 | 같은 사본에서 직접 보았던 원문 줄 |
| `decode_corrections` | [../12-correction_io/design.md](../12-correction_io/design.md) | 모듈을 읽을 때 항상 | 수정안 전체 검사 |
| `_canonical, _is_digest` | [../08-feedback/design.md](../08-feedback/design.md) | 모듈을 읽을 때 항상 | 직렬화와 해시 형식 |
| `CorrectionError, CorrectionSet, Resolution, StoredSnapshot, recheck_text` | [../../01-types/design.md](../../01-types/design.md) | 모듈을 읽을 때 항상 | 사본·처리 내역과 입력 검사 |

```python
from __future__ import annotations

import hashlib
from dataclasses import dataclass

from spec_parser.review.comment_lines import comment_lines
from spec_parser.review.correction_io import decode_corrections
from spec_parser.review.feedback import _canonical, _is_digest
from spec_parser.types import CorrectionError, CorrectionSet, Resolution, StoredSnapshot, recheck_text
```

## 초기화·진입점

타입 표기는 지연 평가한다. 위 순서로 선언을 불러온 후 하위 정의를 등록한다. 별도 실행 진입점과 호출 간 공유하는 가변 상태가 없다.

## 상태·외부 변화

전달된 사본과 선택은 변경하지 않는다. 파일이나 네트워크 접근이 없다. 처리 이력과 사용자 승인·검수 기록을 저장하지 않는다.

## 외부 형식

수정안은 changes가 비어 있는 기존 스키마 1의 정규 UTF-8 JSON이다. 문자 방향 지적별 근거와 rejected만 포함한다.

## 하위 설계

| 번호·이름 | 종류 | 담당 범위 | 설계서 | 구현 위치 |
| --- | --- | --- | --- | --- |
| 01 `spec_parser.review.comment_draft.CommentChoice` | 자료형 | 왼쪽부터 모든 글자와 순서를 사람이 대조한 주석 한 줄의 결정을 나타낸다. | [01-commentchoice/design.md](01-commentchoice/design.md) | [../../../../../../src/spec_parser/review/comment_draft.py](../../../../../../src/spec_parser/review/comment_draft.py) |
| 02 `spec_parser.review.comment_draft._comment_resolutions` | 함수 | 현재 한 줄의 원문과 선택을 대조하고 원래 지적별로 판단 근거를 남긴다. | [02-_comment_resolutions/design.md](02-_comment_resolutions/design.md) | [../../../../../../src/spec_parser/review/comment_draft.py](../../../../../../src/spec_parser/review/comment_draft.py) |
| 03 `spec_parser.review.comment_draft.draft_comments` | 함수 | 직접 확인한 기울인 주석의 문자 방향 지적만 기각하는 수정안 바이트를 만든다. | [03-draft_comments/design.md](03-draft_comments/design.md) | [../../../../../../src/spec_parser/review/comment_draft.py](../../../../../../src/spec_parser/review/comment_draft.py) |

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../01-types/design.md](../../01-types/design.md) | 사본·판정과 오류 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../30-comment_lines/06-comment_lines/design.md](../30-comment_lines/06-comment_lines/design.md) | 현재 확인할 원문 줄과 지문 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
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
| 02 같은 사본 | 확인한 줄 두 개와 아직 확인하지 않은 줄 하나 | 선택한 두 줄의 문자 원문과 ID만 처리 대상이다. 코드·구조·종류는 바뀌지 않는다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 03 입력 오류 | 실제 확인을 표시하지 않거나 한 줄이라도 지문이 다름 | 전체 거부, 원문과 사본 보존 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
