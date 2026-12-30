# spec_parser.review.content_checks 소스 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 소스 파일이다.
- 이름은 `spec_parser.review.content_checks`이고 구현 위치는 [../../../../../../src/spec_parser/review/content_checks.py](../../../../../../src/spec_parser/review/content_checks.py)이다.
- 한 쪽의 수식·각주·여러 단 및 연속한 두 쪽의 분리된 항목부터 원문으로 대조할 수 있는 지적을 선별한다.
- 파일은 의존 선언과 이름을 연결하고 개별 처리와 자료 구성을 하위 설계에 맡긴다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 사용한다. 수식 값을 계산하거나 원문 의미를 확정하지 않는다. 원래 지적에 남은 구조와 현재 원문 사이의 관계를 검사할 수 있는 경우만 다룬다.

## 참조 계약

- [../../01-types/27-documentdata/design.md](../../01-types/27-documentdata/design.md)에서 구조 검증한 문서와 파서 지적 계약을 따른다.
- [../../01-types/04-issue/design.md](../../01-types/04-issue/design.md)에서 원문 후보와 근거 위치 계약을 따른다.
- [../19-targets/01-checktarget/design.md](../19-targets/01-checktarget/design.md)에서 원문별 대조 대상과 내부 판독 기준 계약을 따른다.
- [../../04-structure/02-compose/design.md](../../04-structure/02-compose/design.md)에서 조립 지적의 근거 필드와 배열 순서 계약을 따른다.
- [../12-correction_io/04-_restore/design.md](../12-correction_io/04-_restore/design.md)에서 보존한 줄의 필드 복원 계약을 따른다.
- [../../04-structure/05-text/design.md](../../04-structure/05-text/design.md)에서 원래 줄·글자·매핑의 일치 검사 계약을 따른다.
- [../19-targets/14-_grid/design.md](../19-targets/14-_grid/design.md)에서 셀 범위·내용과 격자에 겹침이 없는지 확인하는 계약을 따른다.

## 사용 조건과 보장

- 사용 전 구조와 지적 ID의 무결성을 확인한 문서를 전달한다. 원래 조립 단계에서 보존한 지적을 사용한다.
- 모듈을 읽으면 아래 선언을 사용할 수 있다. 읽기 실패 시 import 예외가 전파되며 파일이나 저장 기록을 변경하지 않는다.
- 원문과 함께 요청할 수 있는 단위에만 연결한다. 실제 답변·기존 처리·충돌 및 승인은 별도로 검증한다.

## 공개 인터페이스

| 공개 이름 | 종류·역할 | 정의 위치·계약 | 공개 방식 |
| --- | --- | --- | --- |
| `content_checks` | 함수 · 한 쪽의 유형·단 순서와 맞닿은 두 쪽의 분리 여부를 확인할 지적을 찾는다. | [09-content_checks/design.md](09-content_checks/design.md) | 직접 정의 |

## import·참조

| 가져오는 대상 | 원본·경로 | 가져오는 조건·시점 | 용도 |
| --- | --- | --- | --- |
| `annotations` | `__future__` | 모듈을 읽을 때 항상 | 지연 타입 표기 |
| `json` | `Python 표준 라이브러리` | 모듈을 읽을 때 항상 | 줄·후보·근거의 정규 JSON 비교 |
| `Counter` | `collections` | 모듈을 읽을 때 항상 | 중복된 병합 출처 확인 |
| `asdict, replace` | `dataclasses` | 모듈을 읽을 때 항상 | 근거 재구성 |
| `_restore` | [../12-correction_io/04-_restore/design.md](../12-correction_io/04-_restore/design.md) | 모듈을 읽을 때 항상 | 이전 줄 후보 복원 |
| `CheckTarget, _grid, reading` | [../19-targets/design.md](../19-targets/design.md) | 모듈을 읽을 때 항상 | 대조할 원문 위치와 문자열 |
| `build_lines, join_lines` | [../../04-structure/05-text/design.md](../../04-structure/05-text/design.md) | 모듈을 읽을 때 항상 | 원문 문자와 줄 매핑 확인 |
| `DocumentData, Element, Fragment, Issue, Line, StructureError, TableContent, TextContent, TextMap` | [../../01-types/design.md](../../01-types/design.md) | 모듈을 읽을 때 항상 | 지적과 소유자·원문·표·줄 |

```python
from __future__ import annotations

import json
from collections import Counter
from dataclasses import asdict, replace

from spec_parser.review.correction_io import _restore
from spec_parser.review.targets import CheckTarget, _grid, reading
from spec_parser.structure.text import build_lines, join_lines
from spec_parser.types import DocumentData, Element, Fragment, Issue, Line, StructureError, TableContent, TextContent, TextMap
```

## 초기화·진입점

타입 표기는 지연 평가한다. 위 순서로 선언을 불러온 후 하위 정의를 등록한다. 별도 실행 진입점과 호출 간 공유하는 가변 상태가 없다.

## 상태·외부 변화

호출 중의 원문 위치와 문서 순서 색인만 사용한다. 입력·저장본·파일·외부 서비스를 변경하거나 호출하지 않는다.

## 외부 형식

파서의 원래 조립 지적에 있는 candidates와 fragments 및 targets를 현재 원문에서 재구성해 비교한다. 필드와 순서, 숫자 자료형까지 정규 JSON으로 대조한다. 판독 예상값은 내부 검증에만 사용한다.

## 하위 설계

| 번호·이름 | 종류 | 담당 범위 | 설계서 | 구현 위치 |
| --- | --- | --- | --- | --- |
| 01 `spec_parser.review.content_checks._locations` | 함수 | 지적의 원래 대상과 근거에 같은 조각이 하나도 빠지지 않았는지 확인한다. | [01-_locations/design.md](01-_locations/design.md) | [../../../../../../src/spec_parser/review/content_checks.py](../../../../../../src/spec_parser/review/content_checks.py) |
| 02 `spec_parser.review.content_checks._text_values` | 함수 | 원문 조각과 출력 문자를 한 방향으로 빠짐없이 대조하고 형태와 본문을 얻는다. | [02-_text_values/design.md](02-_text_values/design.md) | [../../../../../../src/spec_parser/review/content_checks.py](../../../../../../src/spec_parser/review/content_checks.py) |
| 03 `spec_parser.review.content_checks._table_values` | 함수 | 독립된 표의 양끝에 있는 인쇄값과 크기를 원문 대조의 단서로 얻는다. | [03-_table_values/design.md](03-_table_values/design.md) | [../../../../../../src/spec_parser/review/content_checks.py](../../../../../../src/spec_parser/review/content_checks.py) |
| 04 `spec_parser.review.content_checks._elements` | 함수 | 현재 요소와 보존한 조립 후보가 같고 쪽과 섹션 순서가 맞는지 대조한다. | [04-_elements/design.md](04-_elements/design.md) | [../../../../../../src/spec_parser/review/content_checks.py](../../../../../../src/spec_parser/review/content_checks.py) |
| 05 `spec_parser.review.content_checks._comparison` | 함수 | 수식·각주 또는 쪽 경계의 유형별 원문 판독 기준을 만든다. | [05-_comparison/design.md](05-_comparison/design.md) | [../../../../../../src/spec_parser/review/content_checks.py](../../../../../../src/spec_parser/review/content_checks.py) |
| 06 `spec_parser.review.content_checks._columns` | 함수 | 한 쪽의 여러 단에서 원문에 보이는 줄과 현재 본문의 순서를 대응한다. | [06-_columns/design.md](06-_columns/design.md) | [../../../../../../src/spec_parser/review/content_checks.py](../../../../../../src/spec_parser/review/content_checks.py) |
| 07 `spec_parser.review.content_checks._parallel` | 함수 | 한 쪽에서 좌우로 읽기 순서를 확인해야 할 한 묶음인지 검사한다. | [07-_parallel/design.md](07-_parallel/design.md) | [../../../../../../src/spec_parser/review/content_checks.py](../../../../../../src/spec_parser/review/content_checks.py) |
| 08 `spec_parser.review.content_checks._index` | 함수 | 한 쪽짜리 현재 요소와 원문 조각의 소유자를 문서 순서대로 색인한다. | [08-_index/design.md](08-_index/design.md) | [../../../../../../src/spec_parser/review/content_checks.py](../../../../../../src/spec_parser/review/content_checks.py) |
| 09 `spec_parser.review.content_checks.content_checks` | 함수 | 한 쪽의 유형·단 순서와 맞닿은 두 쪽의 분리 여부를 확인할 지적을 찾는다. | [09-content_checks/design.md](09-content_checks/design.md) | [../../../../../../src/spec_parser/review/content_checks.py](../../../../../../src/spec_parser/review/content_checks.py) |
| 10 `spec_parser.review.content_checks._mapped_text` | 함수 | 본문 또는 한 칸의 전체 원문이 내용으로 정확히 한 번 이어지는지 검사한다. | [10-_mapped_text/design.md](10-_mapped_text/design.md) | [../../../../../../src/spec_parser/review/content_checks.py](../../../../../../src/spec_parser/review/content_checks.py) |
| 11 `spec_parser.review.content_checks._edges` | 함수 | 현재 문서에서 실제로 쪽의 끝과 다음 쪽의 처음에 위치한 두 요소를 찾는다. | [11-_edges/design.md](11-_edges/design.md) | [../../../../../../src/spec_parser/review/content_checks.py](../../../../../../src/spec_parser/review/content_checks.py) |

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../01-types/27-documentdata/design.md](../../01-types/27-documentdata/design.md) | 구조 검증한 문서와 파서 지적 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../01-types/04-issue/design.md](../../01-types/04-issue/design.md) | 원문 후보와 근거 위치 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../19-targets/01-checktarget/design.md](../19-targets/01-checktarget/design.md) | 원문별 대조 대상과 내부 판독 기준 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../04-structure/02-compose/design.md](../../04-structure/02-compose/design.md) | 조립 지적의 근거 필드와 배열 순서 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../12-correction_io/04-_restore/design.md](../12-correction_io/04-_restore/design.md) | 보존한 줄의 필드 복원 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../04-structure/05-text/design.md](../../04-structure/05-text/design.md) | 원래 줄·글자·매핑의 일치 검사 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../19-targets/14-_grid/design.md](../19-targets/14-_grid/design.md) | 셀 범위·내용과 격자에 겹침이 없는지 확인하는 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 의존 모듈과 선언을 불러온다. 실패하면 초기화를 중단한다.
2. 아래 검증에 필요한 공개 이름을 하위 계약대로 구성한다. 직접 실행해도 사용자 작업을 시작하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 선언과 연결 | 새 프로세스에서 모듈을 읽는다. | 공개 이름이 준비되고 사용자 자료 접근과 외부 호출은 없다. | 실제 경로와 import 그래프 및 호출을 관찰한다. |
| 02 직접 대조 | 수식·각주 또는 단 순서와 유일한 현재 요소 | 원문과 내용이 정확히 대응하는 지적만 한 쪽에 배정한다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 03 경계 | 서로 이어질 수 있어 두 쪽을 확인해야 하는 문단·목록·표 | 같은 절의 두 현재 대상과 양쪽 증거가 갖춰진 경우에만 쪽 경계를 배정한다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 04 보류 | 이전 병합·원문 변경·중복 소유·대상 이탈·매핑 훼손 | 근거가 약해진 지적은 제외하고 다른 지적은 그대로다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
