# spec_parser.review.draft 설계

상위 [../design.md](../design.md)

## 요약

- 종류: 소스 파일
- 이름: `spec_parser.review.draft`
- 구현 위치: [../../../../../../src/spec_parser/review/draft.py](../../../../../../src/spec_parser/review/draft.py)
- 역할: 사람이 선택한 검수 의견으로 한 판의 수정안 구성
- 직접 구현하는 범위: import와 선언 배치
- 하위가 담당하는 범위: 의견·이유·근거·처리 선택, 표 하나의 여러 빈칸 구성, 완전한 변경과의 병합, 원래 출처 보존

## 범위·전제·실행 환경

Python 3.12 가상환경에서 사용한다. 한 판의 같은 저장 버전에서만 초안을 만든다. 수정 의도는 사람이 결정한다. 의견·메모와 뒤에 읽은 파일에서 자동 결정하지 않는다.

## 참조 계약

- [../09-feedback_report/design.md](../09-feedback_report/design.md) · 한 번의 대조 결과·의견과 전체 출처
- [../08-feedback/design.md](../08-feedback/design.md) · 원문·항목·발행 버전·현재 판정과 정규 JSON
- [../../01-types/42-correctionset/design.md](../../01-types/42-correctionset/design.md) · 한 판의 다섯 필드와 변경·처리 구조
- [../12-correction_io/design.md](../12-correction_io/design.md) · 중첩 변경과 처리 전체 복원
- [../13-preview_evidence/design.md](../13-preview_evidence/design.md) · 현재 지적과 원문 대조
- [../14-preview/design.md](../14-preview/design.md) · 한 번의 후보 계산과 영향 확인
- [../../01-types/45-storedsnapshot/design.md](../../01-types/45-storedsnapshot/design.md) · 기준 저장본의 판본과 원문
- [../../01-types/04-issue/design.md](../../01-types/04-issue/design.md) · 개별 지적의 실제 대상
- [../../01-types/21-cell/design.md](../../01-types/21-cell/design.md) · 미판독·빈칸의 표기와 셀별 원문 조각

## 사용 조건과 보장

- 사용 전 조건: 선택한 파일로 새로 대조한 보고서와 그때의 현재 판본, 직접 정한 수정자·선택·이유·근거를 사용한다.
- 정상 완료 시 보장: 같은 표의 빈칸 변경을 한 객체로 합치며 각 지적별 처리는 독립적으로 기록한다. 근거와 출처는 변형하지 않는다.
- 실패 시 보장: 입력·선택·변경 오류는 INVALID_CORRECTION의 경로와 사유를, 버전 차이는 STALE_SNAPSHOT을 전달한다. 부분 초안·게시·실제 승인은 없다.
- 사용자 책임: 사람이 해당 원문 조각과 의견의 의미를 대조한다. 실제 반영은 별도 작업이다. 일반 변경은 필요한 전체 객체와 관련 변경을 직접 제공한다.

## 공개 인터페이스

| 공개 이름 | 종류·역할 | 정의 위치·계약 | 공개 방식 |
| --- | --- | --- | --- |
| `DraftChoice` | 자료형 · 원문과 대조해 선택한 의견과 처리 의도 | [01-draftchoice/design.md](01-draftchoice/design.md) | 모듈에서 직접 정의 |
| `ChoiceOrigin` | 자료형 · 선택한 의견과 근거 자료의 출처 | [02-choiceorigin/design.md](02-choiceorigin/design.md) | 모듈에서 직접 정의 |
| `FeedbackPreview` | 자료형 · 출처가 보존된 검수 답변의 미리보기 | [03-feedbackpreview/design.md](03-feedbackpreview/design.md) | 모듈에서 직접 정의 |
| `draft_corrections` | 함수 · 선택한 검수 의견으로 표준 수정안 한 개를 만든다. | [10-draft_corrections/design.md](10-draft_corrections/design.md) | 모듈에서 직접 정의 |
| `preview_feedback` | 함수 · 선택 의견을 검증된 미리보기와 출처로 연결한다. | [11-preview_feedback/design.md](11-preview_feedback/design.md) | 모듈에서 직접 정의 |
| `draft_recheck` | 함수 · 자동 해소한 한 항목을 재검토하는 수정안 바이트를 만든다. | [13-draft_recheck/design.md](13-draft_recheck/design.md) | 직접 정의 |

## import·참조

```python
from __future__ import annotations

import hashlib
from dataclasses import dataclass, replace
from typing import Literal

from spec_parser.review.correction_io import decode_corrections
from spec_parser.review.feedback import _canonical, _is_digest
from spec_parser.review.feedback_report import FeedbackOpinion, FeedbackReport, FeedbackTarget
from spec_parser.review.preview import CorrectionPreview, preview_corrections
from spec_parser.review.preview_evidence import current_issues, evidence_options
from spec_parser.review.state import explain
from spec_parser.types import (
    Change, CorrectionError, CorrectionSet, Element, Fragment, Issue, Resolution, StoredSnapshot, TableContent,
    recheck_text,
)
```

모두 모듈을 읽을 때 사용한다. annotations로 타입 표기의 평가를 늦춘다. 표준 라이브러리로 지문과 불변 자료를 구성한다. 기존 대조 형식과 같은 정규 JSON을 사용하며 선택한 지적만 현재 저장본과 다시 연결한다.

## 초기화·진입점

의존 선언을 불러오고 위 공개 선언과 내부 도우미를 정의한다. 가져오기 실패는 호출자에게 전파한다. 명령줄 진입점과 자동 실행은 없다.

## 외부 형식

수정안은 표준 다섯 필드로만 구성한다. 출처 파일명·행·바이트 지문·의견과 충돌 정보는 결과의 별도 항목이다. 화면의 행·열은 1부터, 저장 셀 좌표는 0부터 센다.

## 하위 설계

| 번호·이름 | 종류 | 담당 범위 | 설계서 | 구현 위치 |
| --- | --- | --- | --- | --- |
| 01 `DraftChoice` | 자료형(dataclass) | 원문과 대조해 선택한 의견과 처리 의도 | [01-draftchoice/design.md](01-draftchoice/design.md) | [../../../../../../src/spec_parser/review/draft.py](../../../../../../src/spec_parser/review/draft.py) |
| 02 `ChoiceOrigin` | 자료형(dataclass) | 선택한 의견과 근거 자료의 출처 | [02-choiceorigin/design.md](02-choiceorigin/design.md) | [../../../../../../src/spec_parser/review/draft.py](../../../../../../src/spec_parser/review/draft.py) |
| 03 `FeedbackPreview` | 자료형(dataclass) | 출처가 보존된 검수 답변의 미리보기 | [03-feedbackpreview/design.md](03-feedbackpreview/design.md) | [../../../../../../src/spec_parser/review/draft.py](../../../../../../src/spec_parser/review/draft.py) |
| 04 `_targets` | 함수 | 현재 판의 의견을 범위와 지적으로 색인한다. | [04-_targets/design.md](04-_targets/design.md) | [../../../../../../src/spec_parser/review/draft.py](../../../../../../src/spec_parser/review/draft.py) |
| 05 `_check_choice` | 함수 | 한 의견과 처리 선택이 현재 판에서 유효한지 검사한다. | [05-_check_choice/design.md](05-_check_choice/design.md) | [../../../../../../src/spec_parser/review/draft.py](../../../../../../src/spec_parser/review/draft.py) |
| 06 `_cell_key` | 함수 | 화면의 칸과 실제 지적의 셀 위치를 대조한다. | [06-_cell_key/design.md](06-_cell_key/design.md) | [../../../../../../src/spec_parser/review/draft.py](../../../../../../src/spec_parser/review/draft.py) |
| 07 `_empty_change` | 함수 | 한 표에서 명시적으로 고른 칸만 빈칸으로 바꾼다. | [07-_empty_change/design.md](07-_empty_change/design.md) | [../../../../../../src/spec_parser/review/draft.py](../../../../../../src/spec_parser/review/draft.py) |
| 08 `_combine` | 함수 | 사람의 전체 변경과 자동 구성한 빈칸을 충돌 없이 결합한다. | [08-_combine/design.md](08-_combine/design.md) | [../../../../../../src/spec_parser/review/draft.py](../../../../../../src/spec_parser/review/draft.py) |
| 09 `_select` | 함수 | 하나의 판본에서 개별 지적을 명시한 처리로 변환한다. | [09-_select/design.md](09-_select/design.md) | [../../../../../../src/spec_parser/review/draft.py](../../../../../../src/spec_parser/review/draft.py) |
| 10 `draft_corrections` | 함수 | 선택한 검수 의견으로 표준 수정안 한 개를 만든다. | [10-draft_corrections/design.md](10-draft_corrections/design.md) | [../../../../../../src/spec_parser/review/draft.py](../../../../../../src/spec_parser/review/draft.py) |
| 11 `preview_feedback` | 함수 | 선택 의견을 검증된 미리보기와 출처로 연결한다. | [11-preview_feedback/design.md](11-preview_feedback/design.md) | [../../../../../../src/spec_parser/review/draft.py](../../../../../../src/spec_parser/review/draft.py) |
| 12 `_sources` | 함수 | 선택 의견과 원본 보고서의 파일·행을 대조한다. | [12-_sources/design.md](12-_sources/design.md) | [../../../../../../src/spec_parser/review/draft.py](../../../../../../src/spec_parser/review/draft.py) |
| 13 `spec_parser.review.draft.draft_recheck` | 함수 | 자동 해소된 지적 하나를 다시 열기 위한 검토용 수정안 바이트를 만든다. | [13-draft_recheck/design.md](13-draft_recheck/design.md) | [../../../../../../src/spec_parser/review/draft.py](../../../../../../src/spec_parser/review/draft.py) |

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../09-feedback_report/design.md](../09-feedback_report/design.md) | 한 번의 대조 결과·의견과 전체 출처 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../08-feedback/design.md](../08-feedback/design.md) | 원문·항목·발행 버전·현재 판정과 정규 JSON | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../01-types/42-correctionset/design.md](../../01-types/42-correctionset/design.md) | 한 판의 다섯 필드와 변경·처리 구조 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../12-correction_io/design.md](../12-correction_io/design.md) | 중첩 변경과 처리 전체 복원 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../13-preview_evidence/design.md](../13-preview_evidence/design.md) | 현재 지적과 원문 대조 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../01-state/03-explain/design.md](../01-state/03-explain/design.md) | 현재 자동 해소 지적과 위치 | 계약·선언 준비와 실제 연결 시험 | 구현 전과 연동 검증 전 |
| [../14-preview/design.md](../14-preview/design.md) | 한 번의 후보 계산과 영향 확인 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../01-types/45-storedsnapshot/design.md](../../01-types/45-storedsnapshot/design.md) | 기준 저장본의 판본과 원문 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../01-types/04-issue/design.md](../../01-types/04-issue/design.md) | 개별 지적의 실제 대상 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../01-types/21-cell/design.md](../../01-types/21-cell/design.md) | 미판독·빈칸의 표기와 셀별 원문 조각 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../01-types/59-recheck_text/design.md](../../01-types/59-recheck_text/design.md) | 재검토의 요청자와 사유에 판독 가능한 글자가 있는지 확인 | 선언·계약 확정, 연결 검증 전 구현 준비 | 착수 전과 연결 검증 전 |

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| draft-1 동시 편집 | 한 표의 서로 다른 두 미판독 칸 | 표 교체 한 번에 처리 두 건이다. | 선택 순서를 바꿔도 위치·기존 셀·문자 ID가 보존되는지 본다. |
| draft-2 격리 | 다른 판에 같은 지적 ID가 있음 | 판과 의견이 다르면 차단한다. | 한 판의 선택을 다른 판의 기준과 조합한다. |
| draft-3 선택 | 중복·상충하는 의견과 보류 | 직접 지정한 유효 의견만 사용하고 모든 같은 출처를 보존한다. | 원본과 최종 초안·출처를 대조한다. |
