# feedback_report.py 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 소스 파일
- 이름: `spec_parser.review.feedback_report`의 `feedback_report.py`
- 구현 위치: [../../../../../../src/spec_parser/review/feedback_report.py](../../../../../../src/spec_parser/review/feedback_report.py)
- 역할: 한 번에 대조한 모든 검토자의 의견을 원문 항목별로 모으고 중복·충돌과 다음에 확인할 항목을 알려 준다.
- 직접 구현하는 범위: 모듈 참조와 선언, 집계 구분의 고정 순서
- 하위가 담당하는 범위: 출처·의견·대상·보고서 자료형, 분류와 관련 항목 연결, 전체 집계

## 범위·전제·실행 환경

[../../../../design.md](../../../../design.md)의 Python 3.12 가상환경에서 동작한다. 출처는 파일과 행까지 확인한다. 작성자 추정, 최신 파일 선택, 의견의 타당성 판단, 실제 수정·검수·승인은 하지 않는다. 결론이 같은지 의미를 추론하거나 메모를 승인 근거로 쓰지 않는다.

## 참조 계약

- [../08-feedback/design.md](../08-feedback/design.md)의 ‘결과 형식’과 ‘현재 근거 판정표’를 따른다.
- [../08-feedback/01-publisheditem/design.md](../08-feedback/01-publisheditem/design.md)의 발행 당시 원문 위치와 항목 참조를 그대로 유지한다.
- [../08-feedback/07-match_feedback/design.md](../08-feedback/07-match_feedback/design.md)에서 파일 전체를 검사하고 한 판당 하나의 현재 저장 버전을 조회한 결과를 사용한다.

## 사용 조건과 보장

- 사용 전 조건: 한 번의 `match_feedback`에서 받은 전체 튜플을 전달한다. 정상 빈 파일과 제외 파일도 포함한다.
- 정상 완료 시 보장: 모든 입력을 원래 순번으로 보존한다. 유효 행마다 한 의견의 출처에 정확히 한 번 나타난다. 같은 파일을 두 번 지정해도 두 입력 순번을 별도로 남긴다.
- 실패 시 보장: 서로 다른 대조 결과를 섞어 순번·같은 대상의 상태가 모순되면 `ValueError`를 전달한다. 일부만 집계한 보고서를 반환하거나 파일을 변경하지 않는다.
- 사용자 책임: 발행 당시 해석·현재 근거·직접 작성한 의견을 구별해 표시한다. 판별 단일 수정과 여러 판에 적용할 파서 개선은 후속 작업에서 별도 검토한다.

## 공개 인터페이스

| 공개 이름 | 종류·역할 | 정의 위치·계약 | 공개 방식 |
| --- | --- | --- | --- |
| `FeedbackOpinion` | 동일한 의견 하나와 출처 목록 | 하위 01과 아래 의견 구분 | 직접 정의 |
| `FeedbackTarget` | 한 항목과 그 항목에 대한 서로 다른 의견·현재 판정 | 하위 02와 아래 항목별 표시 | 직접 정의 |
| `FeedbackReport` | 파일, 대상, 관계, 수치 | 하위 03과 아래 집계 단위 | 직접 정의 |
| `summarize_feedback` | 대조 결과 전체를 입력받아 보고서 구성 | 하위 04 | 직접 정의 |

`summarize_feedback(files: tuple[FeedbackFile, ...]) -> FeedbackReport`를 이 파일에서 직접 가져온다. 패키지 초기화나 기존 변경 API에 연결하지 않는다.

## import·참조

```python
from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

from spec_parser.review.feedback import CurrentEvidence, FeedbackFile, FeedbackMatch, PublishedItem, _canonical
```

| 가져오는 대상 | 원본·경로 | 가져오는 조건·시점 | 용도 |
| --- | --- | --- | --- |
| `annotations`, `dataclass`, `Literal` | 위 표준 라이브러리 | 항상 선언 전 | 타입 평가 연기, 읽기 전용 자료형과 구분값 |
| `CurrentEvidence, FeedbackFile, FeedbackMatch, PublishedItem, _canonical` | [../08-feedback/design.md](../08-feedback/design.md) | 항상 선언 전 | 한 번의 대조 결과와 발행·현재 근거 읽기, 발행 값 정규 비교 |

## 상수·파일 수준 상태

아래 두 `tuple[str, ...]`은 선언 전에 초기화한다. 이 모듈 안에서만 읽으며 호출 간 바꾸지 않는다.

```python
_FLAGS = ("duplicate", "conflict", "memo_difference", "hold", "compare", "note", "direct", "correction_review")
_GROUPS = ("edition", "cells", "source", "matched", "recheck", "handled", "blocked", *_FLAGS)
```

## 초기화·진입점

모듈을 불러올 때 집계를 시작하지 않는다. 직접 실행 진입점과 호출 간 공유하는 보고서가 없다.

## 상태·외부 변화

파일을 다시 열거나 저장본을 조회하지 않는다. 입력과 내부 사전·배열을 읽기 전용으로 취급한다. 집계 중 새로 구성한 값은 보고서가 보유한다. 답변이 없는 항목은 집계에 넣지 않고 원래 미결 상태를 유지한다.

## 외부 형식

보고서는 메모리 자료형이다. 아래 이름은 보고서와 표시 도구 사이의 고정 계약이다. 입력 파일의 형식·화면·저장본 스키마에 필드를 추가하지 않는다.

### 대상과 의견 구분

대상 키는 `(scope, slug, id)`다. 파일의 `bundle`, 열람 묶음, 쪽과 문구는 대상 키에 쓰지 않는다. 한 대상의 `(choice, text, memo)`가 모두 같을 때만 의견을 합친다. 문자열을 자르거나 공백·정규화·대소문자를 바꾸지 않는다. 의견과 대상은 코드 포인트 순으로 정렬하고 출처는 파일 순번과 행 번호 순으로 유지한다.

| 적용 순서 | 조건 | 의견 구분 |
| --- | --- | --- |
| 1 | `choice="hold"` | `hold` · 서술이 있어도 보류 |
| 2 | `choice="compare"` | `compare` · 추가 대조 필요 |
| 3 | 선택이 없고 화면의 공백을 제외한 답변이 없음 | `note` · 메모만 있어 미결 |
| 4 | 선택이 없고 직접 쓴 답변이 있음 | `direct` · 직접 답변 |
| 5 | `choice="same"` | `same` · 발행 당시 해석과 일치한다는 의견 |
| 6 | 그 밖의 유효한 선택 | `change` · 다른 해석 요청 또는 미판독 칸에 대한 구체적 선택 |

### 항목별 표시

한 대상에 여러 표시가 함께 붙을 수 있다. `status, reasons, current`는 대조 결과를 유지한다. 화면의 선택과 서술이 뜻하는 바가 일치하는지는 사람이 확인한다.

| 표시 | 조건 | 검토할 내용 |
| --- | --- | --- |
| `duplicate` | 같은 의견의 출처가 둘 이상 | 의견은 한 번 세고 모든 출처를 남긴다. |
| `conflict` | 서로 다른 의견이 둘 이상 | 한 항목에 한 건이다. 선택·서술·메모 어느 하나만 달라도 나란히 표시한다. |
| `memo_difference` | 선택과 답변이 같은데 메모가 다른 의견 쌍이 존재 | 충돌 중 메모만 다른 쌍을 별도로 찾는다. |
| `hold, compare, note, direct` | 그 종류의 의견이 하나 이상 | 다른 의견에 가려지지 않게 각각 표시한다. |
| `correction_review` | 판본 지적 또는 칸에서 현재 `matched`, 서로 다른 의견 한 개, 구분이 `change` 또는 `direct` | 사람이 수정 필요성을 확인할 대상이다. 답변으로 변경 명령을 만들지 않는다. |

보류·메모·대조 요청이나 독립 질문에 대한 서술만으로 판본 수정 대상으로 분류하지 않는다. 질문이 지적을 명시한 경우에도 그 질문과 원래 지적의 의견은 따로 유지한다.

### 관련 항목

같은 판에서 명시한 지적·소유 객체만 관계 키로 사용한다. `("issue", slug, 지적 ID)`에는 개별 지적·칸과 그 ID를 명시한 질문이 속한다. `("object", slug, 객체 ID)`에는 판본 항목의 `location.targets`에 있는 각 대상 배열의 첫 ID와 칸·질문의 비어 있지 않은 `ref.owner`를 사용한다. 관계의 구성원이 둘 이상일 때만 보고한다. 같은 표의 서로 다른 칸이 이 관계를 가질 수 있다. 관계는 항목 수나 충돌 여부에 영향을 주지 않는다.

### 집계 단위

| 키 | 단위와 의미 |
| --- | --- |
| `files, accepted_files, empty_files, excluded_files` | 전체 지정 횟수, 정상 파일 수, 그중 입력 0행인 파일 수, 제외 파일 수 |
| `known_rows, unknown_files, excluded_rows` | 행 수 확인이 가능한 모든 파일의 행 수 합, 행 수 미확정 파일 수, 행 수가 확인된 제외 파일의 행 수 합 |
| `rows, targets, opinions, duplicate_rows` | 정상 파일의 전체 행 수, 고유 대상 수, 대상별 고유 의견 수의 합, 같은 의견의 첫 출처를 뺀 나머지 행 수 |
| `_GROUPS`의 각 키 | 해당 범위·현재 판정·항목별 표시가 있는 고유 대상 수 |

`known_rows = rows + excluded_rows`이고 `rows = opinions + duplicate_rows`다. 범위별 대상 합과 현재 판정별 대상 합은 각각 `targets`다. 별도 질문을 지적 수에 더하지 않는다. 서로 다른 의견 두 개를 같은 칸에서 읽으면 2행·1칸·2의견·충돌 1건이다. 같은 의견 한 행이 더 있으면 3행·1칸·2의견·중복 1행·충돌 1건이다.

## 하위 설계

모든 선언은 파일 최상위에 있다. 자료형은 `frozen=True, slots=True`인 dataclass다.

| 번호·이름 | 종류 | 담당 범위 | 설계서 | 구현 위치 |
| --- | --- | --- | --- | --- |
| 01 `FeedbackOpinion` | 자료형(dataclass) | 동일 의견 하나와 파일·행별 모든 출처 | [01-feedbackopinion/design.md](01-feedbackopinion/design.md) | `feedback_report.py` |
| 02 `FeedbackTarget` | 자료형(dataclass) | 원문 한 항목의 판정·위치·서로 다른 의견과 검토 구분 | [02-feedbacktarget/design.md](02-feedbacktarget/design.md) | `feedback_report.py` |
| 03 `FeedbackReport` | 자료형(dataclass) | 전체 입력과 대상별 집계, 관련 항목과 수치 | [03-feedbackreport/design.md](03-feedbackreport/design.md) | `feedback_report.py` |
| 04 `summarize_feedback` | 함수 | 파일·행 출처를 보존하는 항목별 집계 | [04-summarize_feedback/design.md](04-summarize_feedback/design.md) | `feedback_report.py` |
| 05 `_opinion_kind` | 함수 | 선택과 서술을 이용한 의견 구분 | [05-_opinion_kind/design.md](05-_opinion_kind/design.md) | `feedback_report.py` |
| 06 `_opinions` | 함수 | 같은 선택·서술·메모를 공유하는 출처 결합 | [06-_opinions/design.md](06-_opinions/design.md) | `feedback_report.py` |
| 07 `_flags` | 함수 | 중복·충돌·메모 차이와 검토할 내용 구분 | [07-_flags/design.md](07-_flags/design.md) | `feedback_report.py` |
| 08 `_target` | 함수 | 같은 판본·범위·ID의 한 항목으로 결합 | [08-_target/design.md](08-_target/design.md) | `feedback_report.py` |
| 09 `_anchors` | 함수 | 명시된 지적·대상 객체의 관계 키 추출 | [09-_anchors/design.md](09-_anchors/design.md) | `feedback_report.py` |
| 10 `_relations` | 함수 | 같은 판본에서만 관련 항목 연결 | [10-_relations/design.md](10-_relations/design.md) | `feedback_report.py` |
| 11 `_counts` | 함수 | 파일·행·의견·검토 대상별 집계 | [11-_counts/design.md](11-_counts/design.md) | `feedback_report.py` |

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../08-feedback/design.md](../08-feedback/design.md) | 판별로 한 버전에서 나온 결과 전체를 받는다. | 자료형과 결과 계약 확정, 실제 연결에는 대조 구현 검증 통과 | 각각 집계 선언 전, 실제 입력 연결 시험 전 |
| [../08-feedback/17-_canonical/design.md](../08-feedback/17-_canonical/design.md) | 동일 키로 받은 발행 항목이 다른 객체이면 전체 표현을 비교한다. | 호출 계약 확정, 연결 시 구현 검증 | 대상 결합 구현 전, 연결 검증 전 |
| 하위 01~03 | 출처와 원문·판정을 읽기 전용으로 공유한다. | 필드 계약과 선언 준비 | 해당 함수 구현 전 |
| 하위 05~11 | 항목별로 분류한 뒤 관계와 단위별 합계를 얻는다. | 호출 계약 확정, 연결 시 개별 구현 검증 통과 | 해당 호출부 작성 전, 연결 시험 전 |

## 상세 동작

1. 위 순서로 import한 뒤 두 상수를 차례로 바인딩한다. 오류는 그대로 전달한다.
2. 하위 01~03을 순서대로 선언하고 05~11, 04 순으로 함수를 정의한다. 불러오는 동안 외부 입출력은 하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| BR-1 원문 구분 | 같은 ID의 두 판, 규격별·통합 화면에 있는 한 칸, 그 표의 다른 칸 | 다른 판과 다른 칸은 분리하고 같은 칸의 의견만 합친다. | 합성 화면 원본과 항목 키·의견·출처를 대조한다. |
| BR-2 여러 의견 | 같은 파일 두 번, 메모만 다른 의견과 보류·추가 대조·직접 답변 | 중복 행과 충돌 대상 수를 구별하고 원문과 출처를 잃지 않는다. | 파일 순서를 바꾸어 집계와 출처별 결과를 대조한다. |
| BR-3 현재 상태 | 같은 의견이지만 판별 상태가 재확인·기처리·차단인 경우 | 원래 판정과 사유가 남고 수정 검토 대상에 포함되지 않는다. | 상태별 개수와 항목 표시 조건을 검사한다. |
| BR-4 질문과 지적 | 두 질문이 한 지적을 명시하고 별도 질문 하나가 추가됨 | 서로 다른 대상이다. 관계를 기록하되 지적 수는 그대로다. | 관계의 대상 번호와 구분별 합을 확인한다. |
| BR-5 빈 입력과 실패 | 입력 없음, 정상 빈 파일, 제외 파일, 서로 다른 호출의 자료 혼합 | 수치가 0인 집계와 제외·미확정 수를 구분한다. 순번·같은 대상의 모순은 거절한다. | 전체 출처 추적, 이전 입력 불변 및 외부 호출 0회를 확인한다. |
