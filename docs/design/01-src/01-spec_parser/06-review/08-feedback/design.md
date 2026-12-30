# feedback.py 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 소스 파일
- 이름: `spec_parser.review.feedback`의 `feedback.py`
- 구현 위치: [../../../../../../src/spec_parser/review/feedback.py](../../../../../../src/spec_parser/review/feedback.py)
- 역할: 검토자가 내보낸 답변을 발행 당시의 개별 지적·미판독 칸·원문 질문에 연결하고, 현재 저장본에서도 같은 근거를 확인할 수 있는지 알려 준다.
- 직접 구현하는 범위: 모듈 참조, 형식과 입력 상한을 나타내는 상수, 공개 선언의 등록
- 하위가 담당하는 범위: 발행 목록과 대조 결과의 자료형, 파일별 입력 검사, 항목 식별, 판본별 현재 근거 조회와 판정

## 범위·전제·실행 환경

[../../../../design.md](../../../../design.md)의 Python 3.12 가상환경을 사용한다. 입력은 **신뢰할 수 있는 발행 목록**, **검토자가 지정한 답변 파일**, **작업자가 지정한 현재 저장 묶음**으로 나눈다. 답변에 적힌 값으로 발행 목록을 만들거나 파일 경로를 결정하지 않는다.

대조 단위는 한 파일 안의 한 행이다. 여러 파일에 같은 항목이 있어도 각 행과 출처를 그대로 반환한다. 파일 간 중복·충돌 집계와 보고서 표시, 지적 처리, 파서 변경, 외부 검수와 승인은 이 모듈의 범위에서 제외한다.

## 참조 계약

- [../../01-types/design.md](../../01-types/design.md)의 정규 JSON `C`, 값의 해시 `H`, 원본 바이트의 SHA-256과 [../../01-types/01-jsonvalue/design.md](../../01-types/01-jsonvalue/design.md)의 JSON 값 범위를 따른다.
- 규격은 [../../01-types/14-documentspec/design.md](../../01-types/14-documentspec/design.md), 원문과 판독 결과는 [../../01-types/27-documentdata/design.md](../../01-types/27-documentdata/design.md), 개별 지적은 [../../01-types/04-issue/design.md](../../01-types/04-issue/design.md)를 따른다.
- [../../01-types/22-tablecontent/design.md](../../01-types/22-tablecontent/design.md)의 표에서 [../../01-types/21-cell/design.md](../../01-types/21-cell/design.md)의 시작 행·열과 값 상태를 사용한다. 근거의 쪽과 좌표는 [../../01-types/16-fragment/design.md](../../01-types/16-fragment/design.md)를 따른다.
- [../07-triage/01-reviewcase/design.md](../07-triage/01-reviewcase/design.md)의 열람 묶음과 [../../01-types/39-assessment/design.md](../../01-types/39-assessment/design.md)의 개별 지적 근거를 구분한다. 현재 버전은 [../../01-types/45-storedsnapshot/design.md](../../01-types/45-storedsnapshot/design.md)에서 읽는다.

## 사용 조건과 보장

- 사용 전 조건: 호출자는 한 발행 기준에 속한 목록을 제공한다. 답변 파일과 현재 저장 묶음은 작업자가 지정한 로컬 절대경로로만 접근한다. 호출 중에는 입력 파일과 경로의 대응을 유지한다. 저장소가 새 세대를 게시하는 경우는 아래 현재 근거 판정표를 따른다.
- 정상 완료 시 보장: 입력 파일 순서대로 파일당 결과 하나를 반환한다. 발행 근거가 유효한 파일은 빈 파일을 포함해 모든 행을 원래 순서대로 보존한다. 현재 상태는 각 판에서 실제로 읽은 한 버전에 한정한다.
- 실패 시 보장: 발행 당시 근거를 입증하지 못한 파일은 한 행도 채택하지 않는다. 현재 저장본을 읽지 못하면 해당 판의 유효한 과거 의견과 차단 사유를 남긴다. 나머지 파일과 판본은 독립적으로 판정한다.
- 사용자 책임: 화면 발행 자료와 원본의 신뢰 경로를 확보하고, 재확인할 항목은 해당 버전의 원문에서 판단한다. 화면에 있던 해석과 현재 다시 확인한 사실을 구분해 일반 텍스트로 표시한다. 답변과 메모는 수정·승인 요청이나 검수 성공 기록을 만들지 않는다.

## 공개 인터페이스

| 공개 이름 | 종류·역할 | 정의 위치·계약 | 공개 방식 |
| --- | --- | --- | --- |
| `PublishedItem`, `PublishedList` | 자료형. 원문별 발행 근거와 한 화면에서 답할 수 있는 항목의 순서 | 이 파일의 하위 01·02와 아래 발행 자료 계약 | 직접 정의 |
| `FeedbackProblem` | 자료형. 파일 전체를 제외한 이유와 오류 위치 | 하위 03과 파일 판정표 | 직접 정의 |
| `CurrentEvidence`, `FeedbackMatch` | 자료형. 현재 판본에서 확인한 값과 한 행의 원래 의견·대조 결과 | 하위 04·05와 현재 근거 판정표 | 직접 정의 |
| `FeedbackFile` | 자료형. 한 입력의 출처와 행별 결과 또는 제외 사유 | 하위 06과 결과 형식 | 직접 정의 |
| `match_feedback` | 동기 함수. 지정한 파일들을 발행 목록과 대조하고 판본별로 현재 근거를 조회한다. | 하위 07과 아래 연결 계약 | 직접 정의 |

`match_feedback(files: tuple[Path, ...], publications: tuple[PublishedList, ...], current_dirs: dict[str, Path]) -> tuple[FeedbackFile, ...]`를 이 모듈에서 직접 가져온다. `current_dirs`의 키는 발행 자료의 판본 식별자 `slug`다. 기존 패키지 초기화 파일과 `api.py`에서 재공개하지 않는다.

## import·참조

모든 참조는 모듈을 불러올 때 아래 순서로 수행한다. 별칭, 조건부·동적 import, 타입 검사에서만 필요한 별도 의존성은 없다.

```python
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, fields, replace
from pathlib import Path
from typing import Literal

from spec_parser.bundle_store import read_bundle
from spec_parser.review.state import evaluate
from spec_parser.types import (
    Assessment, DocumentData, DocumentSpec, JsonValue, ReviewError, StoreError, StoredSnapshot, TableContent,
)
```

| 가져오는 대상 | 원본·경로 | 가져오는 조건·시점 | 용도 |
| --- | --- | --- | --- |
| `annotations`, `dataclass`, `fields`, `replace`, `Literal` | 위 표준 라이브러리 | 항상, 선언 전 | 타입 평가 연기, 불변 결과 선언과 문서 필드 열람·근거별 사본 생성 |
| `hashlib`, `json`, `Path` | 위 표준 라이브러리 | 항상, 선언 전 | 파일 읽기, JSON 검사와 지문 계산 |
| 자료형과 예외 | [../../01-types/design.md](../../01-types/design.md) | 항상, 선언 전 | 규격·판독 문서·표·버전·검수 결과·오류 구분 |
| `read_bundle` | [../../05-bundle_store/03-__init__/01-read_bundle/design.md](../../05-bundle_store/03-__init__/01-read_bundle/design.md) | 항상, 선언 전 | 원본과 자산을 검증한 현재 버전 조회 |
| `evaluate` | [../01-state/01-evaluate/design.md](../01-state/01-evaluate/design.md) | 항상, 선언 전 | 문서 지문, 열린 지적과 유효 근거 계산 |

## 상수·파일 수준 상태

| 이름 | 타입 | 고정값 | 의미 |
| --- | --- | --- | --- |
| `_FORMAT` | `str` | `"spec-review-feedback-2"` | 허용하는 답변 형식 |
| `_MAX_BYTES` | `int` | `80_000_000` | 파일당 허용 바이트 수 |
| `_MAX_UNITS` | `int` | `2_000` | 답변·메모 각각의 UTF-16 코드 단위 수 |

세 값은 import 직후 이 모듈에서만 정의해 읽는다. 호출 간 변경하거나 별도로 해제할 상태가 없다.

## 초기화·진입점

직접 실행 진입점과 공유 캐시가 없다. 모듈을 불러올 때는 답변·저장본을 열거나 외부 서비스를 호출하지 않는다.

## 상태·외부 변화

호출자가 소유하는 목록·경로·입력 파일과 조회한 저장본을 바꾸지 않는다. 지정한 답변 파일을 입력 순번마다 한 번 열고, 같은 바이트로 지문 계산과 해석을 수행한다. 성공·실패에 관계없이 연 파일을 닫는다. 브라우저 저장소·클립보드·다운로드 폴더를 검색하지 않는다. 화면 스크립트 실행, 원본 재파싱, 작업 사본 생성, 잠금·게시·외부 검수·승인 호출은 없다. 대조 결과에는 원본 PDF 바이트, 전체 스냅숏, 검수 단위 본문을 보관하지 않는다.

## 외부 형식

### 발행 자료의 출처

발행 자료 제공자는 신뢰하는 기록에 고정된 원본 PDF·판독 문서·저장 버전과 화면 파일의 지문을 먼저 확인한다. 기존 HTML은 화면마다 아래의 `application/json` 블록 하나만 읽는다. 판본 화면은 `id="source"`, 미판독·별도 질문 화면은 `id="data"`다. 같은 발행에서 별도로 보존한 동일 항목 목록도 사용할 수 있다. `match_feedback`은 이 확인을 거친 목록만 입력으로 받으며 화면 생성기·로컬 폴더 배치·HTML 파일명에 의존하지 않는다.

| 발행 값 | 정하는 기준 | 구분할 값 |
| --- | --- | --- |
| `spec`, `slug` | 판본 기록의 `DocumentSpec`과 그 판의 식별 문자열 | 화면 제목·파일명·표시용 규격명만으로 판본을 추정하지 않는다. |
| `source` | 원본 PDF 바이트의 SHA-256인 `document.doc_id` | 이미지·판독 결과의 지문과 다르다. |
| `parsed` | 지적 배열까지 포함한 `H(snapshot.document)` | 스냅숏 전체나 압축 파일의 지문을 쓰지 않는다. |
| `doc` | `evaluate(snapshot).document_hash` | 문서에서 `issues` 필드를 제외한다. 검수 이력의 `evidence_hash`와 구분한다. |
| `revision` | 발행 근거로 사용한 파싱 커밋의 전체 문자열 | 대조 도구를 실행하는 현재 커밋을 대입하지 않는다. |
| `snapshot_id` | 발행에 사용한 `StoredSnapshot.snapshot_id` | 발행 자료에서 별도로 제공한다. 답변 파일에 추가하거나 `bundle`로 대신하지 않는다. |

`PublishedList`는 `scope, bundle, screen_sha256, items`를 가진다. `screen_sha256`은 검증한 발행 화면의 바이트 지문이다. `items`는 화면에서 답할 수 있는 `PublishedItem`만 발행 순서로 담은 튜플이다. 빈 목록도 보존한다.

`PublishedItem`에는 원래의 `ref`, 그 판의 `spec, snapshot_id`, 질문과 해석을 나타내는 `question, current, reason`, 선택 코드와 표시 문구의 대응표 `choices`, 아래의 `location`, 참고 관계 `related_issue_id, related_binding`을 둔다. 참고 관계는 두 값이 함께 있거나 둘 다 `None`이다.

- 같은 `slug`에 속한 모든 항목에서 규격·원본·파싱 커밋·두 문서 지문·저장 버전이 같아야 한다. 한 판의 값이 모순되면 그 판을 포함하는 목록을 신뢰하지 않는다.
- `edition`과 `cells`의 지적은 발행 당시 `open_issue_ids`에 있고 `issue_bindings`에 해당 지문이 있어야 한다. 발행된 묶음의 `issue_ids`에 그 지적이 정확히 한 번 속하고 묶음 ID가 `ref.group`과 일치해야 한다. 미검수 단위나 개별 지적 근거가 없는 검수 실패 ID를 답변 대상으로 만들지 않는다.
- 파일에 없는 질문·선택지·위치는 발행 자료에서만 가져온다. 누락·모순이 있는 화면은 입력 목록에서 제외하고 해당 목록을 가리키는 파일에 `PUBLICATION`을 보고한다. 다른 화면의 항목으로 대신하지 않는다.

### 화면별 항목과 목록

조회 키는 `(scope, ref.slug, ref.id)`다. 한 목록 안에서는 고유해야 한다. 조회 후에는 반드시 `ref` 전체의 키·타입·값과 허용 선택지를 대조한다. 모든 화면의 `ref`에는 다음 여덟 문자열 필드가 있다. `source, parsed, doc, binding`은 64자리 소문자 16진수 문자열이다.

```text
slug  id  source  parsed  doc  revision  group  binding
```

| 범위 | 항목과 참조의 근거 | 추가 필드 | 선택 코드 |
| --- | --- | --- | --- |
| `edition` | 판본별 개별 지적 ID. 미판독 칸은 제외한다. `group`은 해당 지적을 포함한 열람 묶음 ID, `binding`은 발행 당시 `issue_bindings[id]`다. | 추가 키를 허용하지 않는다. | `same`, `change`, `hold` |
| `cells` | 미판독 지적 ID와 해당 묶음·지적 근거. 발행 항목의 `cells`에는 한 칸만 있으며 그 `issue`가 `id`와 같다. | `owner`는 표 요소 ID 문자열, `row, col`은 1부터 시작하는 정수다. | 그 칸의 `choices`에 있는 코드만 허용한다. |
| `source` | `question:`으로 시작하는 개별 질문 ID. `binding`은 발행된 질문의 근거 지문이다. `group`은 항상 빈 문자열이다. | `owner`는 발행된 문자열이며 빈 값도 허용한다. `row, col`은 모두 JSON `null`이다. | `hold` |

세 범위 모두 빈 선택 코드 `""`로 직접 답변하거나 메모만 남길 수 있다. 화면에 표시된 문구는 해당 발행의 것을 보존한다.

**판본별 지적**　발행 데이터의 `stats`에서 `slug, source, parsed, document, revision`을 읽고 `document`를 `doc`에 대응시킨다. `rows[].items[]`의 순서는 아래와 같다.

```text
[id, code, message, field, boxes, targets, count, info]
```

`field="cell.value_state"`를 빼고 행의 `id`를 `group`으로, `info.binding`을 개별 근거로 쓴다. `location`에는 `boxes, targets, parts`를 둔다. `boxes`의 각 원소는 PDF 물리 쪽 번호와 좌표 또는 쪽 전체를 뜻하는 `null`의 쌍이다. `info.parts`의 위치 번호는 이 배열의 0 기반 인덱스다. 첫 위치만 남기거나 묶음의 다른 지적에 복사하지 않는다.

**미판독 칸과 별도 질문의 공통 규칙**　발행 데이터의 `items`에서 항목별 참조 값·선택지·문구를 읽는다. 모든 화면의 원문 쪽 번호는 1부터 센 PDF 물리 쪽이다. `owner` 값이 비어 있으면 빈 문자열로 둔다. `cells` 배열의 첫 원소가 있으면 거기서 `group, row, col`을 가져온다.

**미판독 칸**　발행 당시 열린 `UNRESOLVED_STRUCTURE` 지적의 `evidence.field="cell.value_state"`, `evidence.value="unread"`, 단일 대상 `(owner, row-1, col-1)`과 표의 같은 시작 칸을 확인한다. 저장 필드명은 `row, column`이고 칸의 `value_state`도 `unread`여야 한다. 병합 칸 안의 임의 좌표를 시작 칸으로 치환하지 않는다.

`location`은 `page, cellBox, shots`다. 셀 조각이 비어 있으면 지적의 `evidence.fragments`에 보존된 표 영역을 사용한다. 표시용 강조 영역과 근거의 경계는 다를 수 있다. 문자 ID가 없는 자리에 인접 글자를 배정하지 않는다.

**별도 원문 질문**　발행 질문 색인의 판본·질문 ID·지문·제목·쪽 순서를 화면과 대조한다. `location`은 `title, shots`다. 질문의 `cells`는 빈 배열이므로 내보내는 `ref.group`은 빈 문자열이며 `ref.row, ref.col`은 모두 `null`이다.

발행 항목의 `item.group`에 값이 있으면 **그 판의 관련 지적 ID**다. 발행 당시 열린 지적과 묶음 소속·개별 지문을 확인하고, 질문의 원문 쪽과 지적의 표시 위치에 공통 쪽이 있는지 확인한다. 지적 근거에 문자 ID가 있으면 해당 문자 쪽과도 교집합이 있어야 한다. 확인한 ID와 지문을 `related_issue_id, related_binding`으로 보존한다. 명시된 관계가 모순되면 독립 질문으로 바꿔 받아들이지 않는다.

`ref.group`이나 질문 색인만으로는 관계를 복원할 수 없다. `owner` 유무로 연결을 추정하지 않는다. 지적의 답과 질문의 답을 합치거나 질문을 열린 지적으로 세지 않는다.

`shots`는 발행 순서를 유지하며 표시 경로와 보기 영역인 `src, full, view`를 제외한 위치 정보다. 쪽·좌표·문자나 도형 ID·전사·설명을 보존한다. `comparison=true`인 대조용 위치는 답변 대상을 늘리지 않는다. 질문 ID는 발행 당시 서명에 `question:`을 붙인 값이다. 원래 위치 표현을 모르면 화면 문구로 서명을 다시 만들지 않고 검증한 발행 색인의 ID를 사용한다.

```text
서명 = H([slug, title, 발행할 때 지정한 위치 배열, question])
질문 지문 = H([source, parsed, 서명, shots, current, reason])
```

### 목록 식별과 포함 관계

다음 식에서 배열은 화면 발행 순서다. `c`는 한 칸의 발행 값 `{row, col, issue, group}`이다. 판본 화면은 `stats`의 `slug, document`를 사용하고, 다른 두 화면은 아래 식으로 발행 데이터의 `id`를 확인한다. 파일 저장 시각에 따라 목록을 선택하지 않는다.

| `scope` | 기존 발행 목록의 `bundle` |
| --- | --- |
| `edition` | `slug + "-" + doc` |
| `cells` | `H(["cells", [[slug, doc, binding, [c]], …]])` |
| `source` | `H([[slug, binding], …])` |

- 파일의 `(scope, bundle)`로 확인한 **출발 목록**에 모든 행이 속해야 한다. 같은 판의 같은 항목이라도 알 수 없는 목록, 확인할 수 없는 발행 근거, 출발 목록에 없는 행은 허용하지 않는다.
- 규격별·통합 미판독 목록의 `bundle`이 달라도 같은 키의 `PublishedItem` 전체가 같으면 한 대상을 가리킨다. 목록 사이의 항목 동등성은 `C`로 표현한 전체 값으로 비교한다. 같은 키의 내용이 다르면 상충하는 항목이 든 각 출발 목록에 `PUBLICATION`을 적용한다. 여러 파일의 같은 의견을 한 파일 안의 중복으로 처리하지 않는다.
- 한 발행 기준에서 같은 `(scope, bundle)`의 순서 있는 항목들이 모두 같으면 목록 하나로 조회하고 해당 화면 지문을 모두 보존한다. 예를 들어 빈 미판독 목록은 모두 `H(["cells", []])`다. 항목이나 순서가 다르면 해당 목록의 출처가 모호하다. `bundle`에는 모든 질문·선택지 문구와 화면 지문이 들어 있지 않으므로 일치만으로 작성자나 실제 내보낸 화면을 증명하지 않는다.

### 답변 파일과 파일 판정표

답변 파일은 UTF-8 JSON 객체다. 아래는 빈 미판독 목록에서 내보낸 파일의 형식 예시다.

```json
{
  "format": "spec-review-feedback-2",
  "scope": "cells",
  "bundle": "5ad67417036cbe329d0cff97110befa38d6df97ba38af0d1082384a39c635841",
  "entries": []
}
```

최상위 키는 문자열 `format, scope, bundle`과 배열 `entries`다. `format`은 `_FORMAT`, `scope`는 위 세 범위 중 하나이며 `bundle`은 비어 있지 않아야 한다. 각 행은 객체 `ref`와 문자열 `choice, text, memo`로 구성한다. 최상위·행·참조 모두 지정한 키만 빠짐없이 갖는다. 객체의 키 순서는 무관하다. 문자열의 대소문자·공백·줄바꿈·유니코드 정규화를 바꾸지 않는다. 정수 필드에는 불리언·실수·문자열을 허용하지 않는다.

한 파일의 첫 실패를 다음 우선순위로 보고한다. 1~8을 통과하면 각 행을 입력 순서대로 검사하되 한 행 안에서는 9~14를 순서대로 적용한다. 하나라도 오류가 있으면 그 파일의 정상 행도 현재 저장본 조회와 집계에서 제외한다. 원본을 이동하거나 다시 쓰지 않는다.

| 우선순위 | 조건 | 파일 제외 코드 |
| --- | --- | --- |
| 1 | 지정한 파일을 열거나 읽을 수 없음 | `FILE_IO` |
| 2 | 원본 크기가 상한을 초과함. 상한보다 한 바이트 더 읽은 시점에 중단한다. | `FILE_SIZE` |
| 3 | 맨 앞의 UTF-8 BOM 한 개를 허용한 뒤 엄격한 UTF-8 해석 실패 | `ENCODING` |
| 4 | JSON 문법 오류, 중복 키, 비유한수, 짝이 없는 서로게이트 또는 해석 한계 초과 | `JSON` |
| 5 | 구형 영역 단위 `spec-unread-feedback-1` | `LEGACY`. 여러 칸에 복제하지 않는다. |
| 6 | 최상위 키·타입·형식 버전·범위 불일치나 빈 `bundle` | `FORMAT` |
| 7 | 출발 목록 미확인·모호함, 발행 자료의 지문·내용 모순 | `PUBLICATION` |
| 8 | 행 수가 출발 목록의 항목 수보다 많음 | `ENTRY_LIMIT` |
| 9 | 행 자체의 키·타입 오류, 객체가 아닌 `ref`, `ref.slug` 또는 `ref.id`가 누락되거나 문자열이 아님 | `ENTRY` |
| 10 | 출발 목록에 없는 키, `ref`의 필드 집합·타입·값 불일치 | `REFERENCE` |
| 11 | 같은 파일에 같은 조회 키가 두 번 나옴 | `DUPLICATE` |
| 12 | 빈 문자열도 해당 항목의 선택 코드도 아닌 값 | `CHOICE` |
| 13 | `text`나 `memo`가 각각의 상한을 초과함. 보충 문자는 두 단위다. | `TEXT_LIMIT` |
| 14 | 선택이 없고 답변과 메모가 모두 빈 값 또는 공백뿐임 | `EMPTY` |

공백 여부는 화면의 ECMAScript `trim()`과 맞춘다. 대상은 U+0009~000D, 0020, 00A0, 1680, 2000~200A, 2028, 2029, 202F, 205F, 3000, FEFF다. 이 판정 때문에 저장할 문자열을 잘라 내지 않는다. 메모만 있는 행, `hold`와 서술이 함께 있는 행, 선택 없이 직접 쓴 답변은 모두 그대로 반환한다.

### 현재 근거 판정표

유효한 파일의 행에서 참조한 판을 `slug` 오름차순으로 한 판씩 조회한다. 같은 호출의 여러 파일에 걸쳐 판당 `read_bundle`을 최대 한 번 수행한다. 현재 경로가 없으면 발행 경로로 대체하지 않는다. 원본과 규격이 일치하는 경우에만 반환된 동일 버전으로 `evaluate`를 한 번 수행한다. 조회 중 다른 세대가 게시돼도 이미 읽은 버전을 표시하며 재시도하거나 서로 다른 세대의 값을 조합하지 않는다.

- `edition`과 `cells`의 조회 대상은 `ref.id`다. 현재 `issue_bindings`에 없으면 `missing`, 있으면 열린 ID `open`, 자동 해소 ID `automatic`, 그 외 `closed`로 구분한다. 저장된 지적 배열만 보고 판정하지 않는다. 열람 묶음의 변경만으로 다른 지적에 옮기지 않는다.
- `cells`는 현재 표 요소에서 같은 시작 행과 열을 다시 찾는다. 셀을 찾지 못한 경우와 `unread`에서 `empty` 또는 `present`로 달라진 경우를 구별한다.
- `source`는 질문 ID로 `issue_bindings`를 조회하지 않는다. 명시된 `related_issue_id`가 있을 때만 그 지적의 현재 상태와 지문을 `related_binding`에 대조한다. 지적이 처리됐더라도 질문을 처리한 것으로 간주하지 않는다. 독립 질문은 `none`으로 두고 원문과 발행 버전·문서의 변화만 대조한다. 질문의 `binding`을 현재 지적 지문으로 덮어쓰지 않는다.

위의 확인 결과에 아래 표를 순서대로 적용한다. 처음 해당하는 행이 주 판정이다. 판정과 별개로 확인 가능한 차이와 원래 의견을 모두 보존한다.

| 순서 | 조건 | `status`와 사유 |
| --- | --- | --- |
| 1 | 판본 경로가 없거나 `read_bundle` 실패 | `blocked` · `NO_CURRENT` 또는 `StoreError.code` |
| 2 | 발행 당시와 `spec.kind, spec.version` 또는 원본 `doc_id`가 다름 | `blocked` · 해당하는 `SPEC_MISMATCH`, `SOURCE_MISMATCH`를 이 순서대로 기록한다. 같은 쪽·문구·ID로 대체하지 않는다. |
| 3 | `evaluate` 실패 또는 같은 `snapshot_id`인데 발행 당시 문서·개별 근거·열린 상태·미판독 위치와 모순 | `blocked` · `ReviewError.code` 또는 `INCONSISTENT` |
| 4 | 개별 지적이나 미판독 칸의 현재 지적이 `closed` | `handled` · `ALREADY_HANDLED`. 과거 의견만 보존하며 다시 닫지 않는다. |
| 5 | 아래 차이가 하나 이상 있음 | `recheck` · 차이별 사유를 함께 제시한다. |
| 6 | 위 조건에 해당하지 않음 | `matched` · 빈 사유 목록. 현재 기준에 연결됨을 뜻하며 답의 타당성을 판정하지 않는다. |

1~2번과 `evaluate` 실패에서는 위 차단 사유만 기록한다. 그 외에는 아래 순서로 확인된 차이를 모두 남긴다. 같은 버전에서의 모순은 `INCONSISTENT`, 처리된 지적은 `ALREADY_HANDLED` 뒤에 차이를 덧붙인다. 확인하지 못한 값은 불일치로 추정하지 않는다.

| 비교 대상 | 차이 사유 |
| --- | --- |
| 발행 버전과 현재 `snapshot_id` | `VERSION_CHANGED`. 이것만 달라져도 새 버전에서 재확인한다. |
| 지적 포함 `parsed`, 지적 제외 `doc` | 각각 `PARSED_CHANGED`, `DOCUMENT_CHANGED` |
| 대상 지적 또는 명시된 관련 지적 | `ISSUE_MISSING` 또는 지문이 존재하나 다르면 `BINDING_CHANGED`. 자동 해소 상태에는 `AUTOMATIC_RECHECK`를 붙여 사람이 남긴 의견이 기처리로 묻히지 않게 한다. 질문에 연결된 지적이 닫혔으면 `RELATED_CLOSED`도 남긴다. |
| 미판독 칸 | `CELL_MISSING` 또는 `CELL_CHANGED` |

예를 들어 한 파일에 두 칸의 답변이 있을 때, 두 번째 행의 열 번호가 발행 기록과 다르면 `REFERENCE`로 **파일 전체를 제외**한다. 두 행 모두 발행 기록과 일치하고 이후 새 버전에서 두 번째 칸만 읽혔다면 **두 의견 모두 보존**한다. 첫 번째 지적의 근거가 그대로여도 버전이 바뀌었으므로 `recheck`다. 두 번째 지적은 유효한 처리 기록으로 닫혔으면 `handled`, 계속 열려 있으면 `recheck`이며 양쪽 모두 `CELL_CHANGED`를 기록한다.

### 결과 형식

- `FeedbackFile`은 입력 순번(1부터), 경로, 파일 바이트 지문, `scope, bundle`, 해당 화면 지문들, 입력 행 수, `rows`와 `problem`을 갖는다. 파일 지문은 BOM을 포함해 읽은 원본 바이트 전체에서 구한다. 읽기 실패·크기 초과로 전체를 검사하지 못하면 `None`이다. 최상위 형식 검사 전에는 범위·목록·행 수를 `None`으로 둔다. 출발 목록을 확인하기 전에는 화면 지문들이 빈 튜플이며, 확인 후에는 중복을 제거하고 오름차순으로 둔다.
- 정상 파일은 `problem=None`이고 `rows`에 입력 행마다 `FeedbackMatch` 하나가 있다. 정상 빈 파일은 행 수가 0이며 삭제 지시가 아니다. 제외 파일은 `rows=()`이며 `FeedbackProblem`에 코드, 1부터 센 행 번호와 필드 경로를 둔다. 행이나 필드를 특정할 수 없으면 각각 `None`이다. 첫 행의 행 번호는 1이고 필드 경로는 `entries[0].ref.row`처럼 0 기반 인덱스를 쓴다. 같은 우선순위에서는 누락 키, 추가 키, 값 오류 순으로 고르고 동률이면 키의 유니코드 코드 포인트 오름차순을 따른다.
- `FeedbackMatch`는 행 번호, 원본과 일치한 `PublishedItem`, `choice, text, memo` 원문, `status`, 사유 튜플, `CurrentEvidence`를 갖는다. 현재 버전을 읽지 못한 경우에만 현재 근거 전체가 `None`이다.
- `CurrentEvidence`는 읽은 버전 ID·세대, 규격, 원본 지문, 현재 `parsed, doc`, 대조한 지적의 상태·지문과 해당 칸의 값 상태를 담는다. 지적 상태는 대조 전 `unknown`, 대조 후 `open, closed, automatic, missing, none` 중 하나다. 해당하지 않거나 확인할 수 없는 나머지 선택 필드는 `None`이다. 발행 당시 해석을 변경 후의 새 해석으로 표시하지 않는다.

### 파일·판본·행 사이의 연결

| 순서 | 입력과 담당 범위 | 보장 |
| --- | --- | --- |
| 1 | 발행 목록과 지정한 파일 목록 | 조회 가능한 목록과 모호한 목록을 구분한다. 입력 파일이 없으면 빈 튜플을 반환한다. |
| 2 | 파일별 발행 대조 | 모든 행이 유효한 파일의 행만 현재 상태 조회에 사용한다. 제외한 파일도 결과에서 위치를 유지한다. |
| 3 | 통과한 파일에 포함된 판본별 조회와 행별 대조 | 조회할 수 없는 판의 행에도 결과를 둔다. 한 판의 큰 자료를 해제한 뒤 다음 판으로 넘어간다. |
| 4 | 파일별 반환 | 원래 파일·행 순서를 지킨다. 파일 간 선택·덮어쓰기 없이 정상 빈 파일과 제외 파일을 구분한다. 계약에 없는 예외는 전파하고 부분 결과를 반환하지 않는다. |

## 하위 설계

모든 하위 대상은 이 파일의 최상위에 선언한다. 자료형은 `frozen=True, slots=True`인 dataclass로 두고 내부 사전과 배열도 읽기 전용으로 취급한다. 번호는 설계서의 정렬 순서다.

| 번호·이름 | 종류 | 담당 범위 | 설계서 | 구현 위치 |
| --- | --- | --- | --- | --- |
| 01 `PublishedItem` | 자료형(dataclass) | 발행한 항목 하나의 참조·원문 위치·선택지·관련 지적 | [01-publisheditem/design.md](01-publisheditem/design.md) | `feedback.py` |
| 02 `PublishedList` | 자료형(dataclass) | 한 화면의 발행 근거와 순서 있는 항목 | [02-publishedlist/design.md](02-publishedlist/design.md) | `feedback.py` |
| 03 `FeedbackProblem` | 자료형(dataclass) | 파일 단위의 제외 코드와 오류 위치 | [03-feedbackproblem/design.md](03-feedbackproblem/design.md) | `feedback.py` |
| 04 `CurrentEvidence` | 자료형(dataclass) | 조회한 버전의 지문·지적·칸 상태 | [04-currentevidence/design.md](04-currentevidence/design.md) | `feedback.py` |
| 05 `FeedbackMatch` | 자료형(dataclass) | 유효 행 하나의 발행 항목·의견과 현재 판정 | [05-feedbackmatch/design.md](05-feedbackmatch/design.md) | `feedback.py` |
| 06 `FeedbackFile` | 자료형(dataclass) | 입력별 출처·행 수와 대조 결과 또는 제외 사유 | [06-feedbackfile/design.md](06-feedbackfile/design.md) | `feedback.py` |
| 07 `match_feedback` | 함수 | 파일 판정과 판본별 조회의 연결, 입력 순서에 맞춘 반환 | [07-match_feedback/design.md](07-match_feedback/design.md) | `feedback.py` |
| 08 `_index_publications` | 함수 | 발행 목록의 식별과 항목 일치·모호성 구분 | [08-_index_publications/design.md](08-_index_publications/design.md) | `feedback.py` |
| 09 `_read_feedback` | 함수 | 단일 파일의 제한 읽기·지문·JSON·행 전체 검사 | [09-_read_feedback/design.md](09-_read_feedback/design.md) | `feedback.py` |
| 10 `_check_entry` | 함수 | 참조·포함 관계·파일 안의 중복과 선택·서술 검사 | [10-_check_entry/design.md](10-_check_entry/design.md) | `feedback.py` |
| 11 `_current_evidence` | 함수 | 한 판의 현재 저장본을 열어 필요한 행의 근거만 추출 | [11-_current_evidence/design.md](11-_current_evidence/design.md) | `feedback.py` |
| 12 `_compare_item` | 함수 | 발행 당시와 현재 근거의 차이 및 판정 사유 결정 | [12-_compare_item/design.md](12-_compare_item/design.md) | `feedback.py` |
| 13 `_Origin` | 자료형(dataclass) | 검증된 한 출발 목록의 항목 색인과 화면 지문 | [13-_origin/design.md](13-_origin/design.md) | `feedback.py` |
| 14 `_Entry` | 자료형(dataclass) | 발행 자료와 일치한 행 및 파일 내 위치 | [14-_entry/design.md](14-_entry/design.md) | `feedback.py` |
| 15 `_Accepted` | 자료형(dataclass) | 파일 전체의 발행 대조를 통과한 출처와 행 | [15-_accepted/design.md](15-_accepted/design.md) | `feedback.py` |
| 16 `_as_fields` | 함수 | 정규 JSON으로 인코딩할 자료형의 필드 열람 | [16-_as_fields/design.md](16-_as_fields/design.md) | `feedback.py` |
| 17 `_canonical` | 함수 | 발행 항목의 전체 비교와 지문 계산용 정규 바이트 | [17-_canonical/design.md](17-_canonical/design.md) | `feedback.py` |
| 18 `_is_digest` | 함수 | 소문자 SHA-256 지문의 형식 확인 | [18-_is_digest/design.md](18-_is_digest/design.md) | `feedback.py` |
| 19 `_valid_item` | 함수 | 발행 항목의 참조·문구·관계·위치 확인 | [19-_valid_item/design.md](19-_valid_item/design.md) | `feedback.py` |
| 20 `_valid_detail` | 함수 | 범위별 위치·선택지와 질문 지문 확인 | [20-_valid_detail/design.md](20-_valid_detail/design.md) | `feedback.py` |
| 21 `_valid_bundle` | 함수 | 발행 순서로 목록 식별자 대조 | [21-_valid_bundle/design.md](21-_valid_bundle/design.md) | `feedback.py` |
| 22 `_unique_object` | 함수 | 중복 JSON 키 거절 | [22-_unique_object/design.md](22-_unique_object/design.md) | `feedback.py` |
| 23 `_decode` | 함수 | UTF-8 및 JSON 값 검사 | [23-_decode/design.md](23-_decode/design.md) | `feedback.py` |
| 24 `_first_field` | 함수 | 누락·추가·잘못된 필드의 우선순위 결정 | [24-_first_field/design.md](24-_first_field/design.md) | `feedback.py` |
| 25 `_check_header` | 함수 | 형식 버전 및 최상위 값 검사 | [25-_check_header/design.md](25-_check_header/design.md) | `feedback.py` |
| 26 `_check_rows` | 함수 | 목록 내 행 수와 파일 전체 검증 | [26-_check_rows/design.md](26-_check_rows/design.md) | `feedback.py` |
| 27 `_check_opinion` | 함수 | 선택 코드와 텍스트 길이·공백 확인 | [27-_check_opinion/design.md](27-_check_opinion/design.md) | `feedback.py` |
| 28 `_find_evidence` | 함수 | 현재 개별 지적·표의 시작 칸 조회 | [28-_find_evidence/design.md](28-_find_evidence/design.md) | `feedback.py` |
| 29 `_differences` | 함수 | 확인한 항목의 차이를 정해진 순서로 수집 | [29-_differences/design.md](29-_differences/design.md) | `feedback.py` |
| 30 `_publication_conflicts` | 함수 | 같은 판본과 같은 항목에 서로 다른 발행 값이 있는 목록 식별 | [30-_publication_conflicts/design.md](30-_publication_conflicts/design.md) | `feedback.py` |
| 31 `_entry_field` | 함수 | 행 구조와 조회 키의 필수 이름·값 타입 검사 | [31-_entry_field/design.md](31-_entry_field/design.md) | `feedback.py` |
| 32 `_review_current` | 함수 | 같은 저장 버전의 규격·원본 확인과 검수 상태 계산 | [32-_review_current/design.md](32-_review_current/design.md) | `feedback.py` |

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../01-types/design.md](../../01-types/design.md) | 정규 JSON, 문서·원본 지문, 판본·표·검수 자료형과 오류 | 해당 선언과 계산 계약 확정 | 모듈의 선언·참조 구현 전 |
| 이 문서의 하위 01~06 | 입력과 반환, 자료형 사이의 필드 참조 | 개별 선언 계약 확정, 참조하는 선언 준비 | 해당 자료형을 생성하는 함수 구현 전 |
| 이 문서의 하위 08~12 | 하위 07에서 사용할 파일·항목·판본별 처리 | 각 호출 계약 확정, 실제 연결에는 해당 함수의 구현과 필수 검증 통과 | 각각 호출부 구현 전, 실제 연결 검증 전 |
| 이 문서의 하위 13~32 | 내부 자료형과 발행·입력·현재 근거 검사의 세부 연산 | 사용할 선언과 계약 확정, 연결 시 해당 구현과 검증 | 해당 호출부 작성 전, 연결 검증 전 |
| [../../05-bundle_store/03-__init__/01-read_bundle/design.md](../../05-bundle_store/03-__init__/01-read_bundle/design.md) | 지정한 기존 묶음의 현재 세대와 원본을 한 번에 읽는다. | 호출·오류 계약과 선언 준비, 실제 조회에는 해당 구현 검증 통과 | 각각 하위 11 구현 전, 실제 묶음 연결 검증 전 |
| [../01-state/01-evaluate/design.md](../01-state/01-evaluate/design.md) | 동일 스냅숏의 문서 해시·열린 ID·근거 지문을 얻는다. | 호출·오류 계약과 선언 준비, 실제 계산에는 해당 구현 검증 통과 | 각각 하위 11 구현 전, 상태 계산 연결 검증 전 |
| 발행 자료 제공자 | 검증한 원문·화면·발행 버전에서 이 문서의 입력을 준비한다. | 합성 목록은 입력 계약만 필요하다. 실제 발행 자료에는 판본별 대응 근거가 필요하다. | 각각 독립 시험 전, 기존 발행 자료와의 호환성 확인 전 |

발행 자료를 읽는 쪽이 이 모듈의 선언을 사용한다. 이 모듈은 화면 생성기나 보고서 구현을 참조하지 않는다. 검토 묶음은 발행 당시 값으로 대조하며 현재 묶음을 다시 생성하지 않는다.

## 상세 동작

1. 위 import를 마친 뒤 상수를 표 순서로 바인딩한다. 자료형을 하위 01~06 순서로 선언한다.
2. 내부 자료형 13~15를 선언한다. 비공개 함수는 하위 번호순으로 정의하고 마지막에 `match_feedback`을 정의한다. 모듈 초기화 중에는 파일 검사·저장본 조회·대조 함수를 호출하지 않는다. import·선언 오류는 그대로 전달한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| FB-01 선언과 경계 | Python 3.12에서 모듈 import, 다시 불러오기 | 공개 선언과 상수 동일, 답변·저장본 조회와 외부 호출 0회 | 선언·import 및 구현 선행 관계의 순환을 검사하고 입출력 호출을 기록한다. |
| FB-02 판본별 지적 | 판본 두 개에 같은 지적 ID·쪽·좌표, 서로 다른 근거 | 올바른 답변은 한 판에만 연결된다. 다른 판의 지문을 섞은 파일은 `REFERENCE`다. | 화면에서 독립적으로 뽑은 `ref`와 연결된 판본·지적·위치를 대조한다. |
| FB-03 미판독 칸 | 한 표의 두 칸 중 한 칸을 규격별·통합 목록에서 각각 내보낸 경우와 별도 표의 문자 없는 5행 3열 | 첫 사례는 대상 한 칸과 출처 두 곳을 보존한다. 두 번째는 내부 (4, 2)에 연결하며 가상 문자를 만들지 않는다. | 저장한 표의 시작 행·열과 지적 근거를 대조한다. 표시 상자와 대조용 쪽을 따로 확인한다. |
| FB-04 별도 질문 | 빈 `owner`에 관련 지적이 있는 질문, `owner`만 있는 질문, 같은 지적에 대한 두 질문 | 명시된 관계만 복원한다. 질문 ID·의견은 각각 보존되고 지적 수는 그대로다. | 질문 색인·발행 항목·지적 지문과 관련 지적이 닫힌 경우를 대조한다. |
| FB-05 발행 목록 | 같은 빈 목록 ID인 두 화면, 같은 목록 ID에 내용이 다른 경우, 행 수 상한 이내지만 출발 목록 밖인 칸 | 차례로 정상 0행과 두 화면 지문, `PUBLICATION`, `REFERENCE` | 각 경우를 분리해 목록 입력 순서를 뒤집어 비교한다. |
| FB-06 파일 경계 | 상한과 상한+1바이트, 보충 문자 포함 2,000·2,001단위, 잘못된 UTF-8, 중복 JSON 키·행, 구형 파일과 정상 파일 | 경계값은 허용한다. 위반 파일 전체만 제외하고 파일별 위치와 코드를 반환한다. | 마지막 행만 잘못된 파일에서 앞선 행의 현재 조회가 없는지 확인한다. |
| FB-07 현재 판본 | 같은 판의 두 파일, 버전만 교체·근거 변경·지적 소실·기처리·표의 칸 변경 | 한 버전의 증거를 공유한다. `matched`, `recheck`, `handled`와 개별 사유가 판정표에 맞는다. | 고정된 판본별 저장 세대와 검수 응답으로 `read_bundle`, `evaluate` 호출 수 및 전후 지문을 확인한다. |
| FB-08 조회 차단 | 한 파일 안에 서로 다른 판의 미판독 칸, 한 판은 경로 없음·다른 PDF·읽기 실패·상태 오류 중 하나 | 해당 판만 `blocked`다. 다른 판의 결과와 원래 의견을 모두 보존한다. | 오류를 하나씩 주입하고 다른 판의 정상 대조와 저장·외부 검수·승인 호출 0회를 확인한다. |
