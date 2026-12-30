# spec_parser.review.targets 소스 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 소스 파일이다.
- 이름은 `spec_parser.review.targets`이고 구현 위치는 [../../../../../../src/spec_parser/review/targets.py](../../../../../../src/spec_parser/review/targets.py)이다.
- 파서가 보존한 머리글 근거와 현재 표가 일치하는 대상만 쪽별 위치와 함께 선별한다.
- 파일은 의존 선언과 이름을 연결하고 개별 처리와 자료 구성을 하위 설계에 맡긴다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 사용한다. 한 번의 원문 대조로 다룰 수 있는 위치를 찾는다. 확인 대상에서 빠진 지적도 원래 상태로 남는다.

## 참조 계약

- [../../01-types/27-documentdata/design.md](../../01-types/27-documentdata/design.md)에서 검증한 문서와 원래 지적 계약을 따른다.
- [../../01-types/25-element/design.md](../../01-types/25-element/design.md)에서 표와 병합 출처 계약을 따른다.
- [../../01-types/22-tablecontent/design.md](../../01-types/22-tablecontent/design.md)에서 표의 행·열과 머리글 계약을 따른다.
- [../../01-types/04-issue/design.md](../../01-types/04-issue/design.md)에서 위치와 후보 계약을 따른다.
- [../../04-structure/02-compose/design.md](../../04-structure/02-compose/design.md)에서 물리 표의 후보·반복 머리글을 남기는 규칙 계약을 따른다.
- [../12-correction_io/04-_restore/design.md](../12-correction_io/04-_restore/design.md)에서 병합 전 표의 JSON 필드 엄격 복원 계약을 따른다.

## 사용 조건과 보장

- 사용 전 구조와 지적 기록 검사가 끝난 한 문서를 사용한다. 자유 JSON으로 보존한 후보 내부는 아직 신뢰하지 않는다.
- 모듈을 읽으면 아래 선언을 사용할 수 있다. 읽기 실패 시 import 예외가 전파되며 파일이나 저장 기록을 변경하지 않는다.
- 확인 대상은 해소 근거의 일부다. 검수 정책과 현재 성공 여부, 남은 충돌, 사람의 처리와 승인은 상태 계산에서 별도로 확인한다.

## 공개 인터페이스

| 공개 이름 | 종류·역할 | 정의 위치·계약 | 공개 방식 |
| --- | --- | --- | --- |
| `CheckTarget` | 자료형 · 한 검수 단위에서 함께 확인하는 원래 지적과 원문 위치·대조 기준을 담는다. | [01-checktarget/design.md](01-checktarget/design.md) | 직접 정의 |
| `reading` | 함수 · 판독값 비교를 위해 유니코드 조합과 공백만 통일한다. | [02-reading/design.md](02-reading/design.md) | 직접 정의 |
| `header_checks` | 함수 · 표마다 보존된 근거가 충분한 머리글 확인 대상을 선별한다. | [11-header_checks/design.md](11-header_checks/design.md) | 직접 정의 |

## import·참조

| 가져오는 대상 | 원본·경로 | 가져오는 조건·시점 | 용도 |
| --- | --- | --- | --- |
| `annotations` | `__future__` | 모듈을 읽을 때 항상 | 지연 타입 표기 |
| `json` | `Python 표준 라이브러리` | 모듈을 읽을 때 항상 | 물리 후보와 같은 배열 형식으로 비교 |
| `re` | `Python 표준 라이브러리` | 모듈을 읽을 때 항상 | 십진 주소 범위 |
| `Counter, defaultdict` | `collections` | 모듈을 읽을 때 항상 | 중복 출처와 물리 지적 색인 |
| `asdict, dataclass, replace` | `dataclasses` | 모듈을 읽을 때 항상 | 후보 비교와 불변 대상 |
| `normalize` | `unicodedata` | 모듈을 읽을 때 항상 | 머리글의 정규 조합 |
| `_restore` | [../12-correction_io/04-_restore/design.md](../12-correction_io/04-_restore/design.md) | 모듈을 읽을 때 항상 | 보존한 물리 표의 필드·타입 검사 |
| `Box, Cell, DocumentData, Element, Fragment, Issue, JsonValue, TableContent, TextContent` | [../../01-types/design.md](../../01-types/design.md) | 모듈을 읽을 때 항상 | 원문 위치와 문서·지적 |

```python
from __future__ import annotations

import json
import re
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass, replace
from unicodedata import normalize

from spec_parser.review.correction_io import _restore
from spec_parser.types import Box, Cell, DocumentData, Element, Fragment, Issue, JsonValue, TableContent, TextContent
```

## 초기화·진입점

타입 표기는 지연 평가한다. 위 순서로 선언을 불러온 후 하위 정의를 등록한다. 별도 실행 진입점과 호출 간 공유하는 가변 상태가 없다.

## 상태·외부 변화

호출 안에서 만든 색인과 결과만 사용한다. PDF·저장본·네트워크·공유 캐시를 읽거나 쓰지 않는다.

## 외부 형식

입력 지적의 후보 JSON을 읽는다. 새 저장 필드나 외부 호출을 만들지 않는다. 지적과 확인 대상의 수가 달라도 원래 ID 전체를 보존한다.

## 하위 설계

| 번호·이름 | 종류 | 담당 범위 | 설계서 | 구현 위치 |
| --- | --- | --- | --- | --- |
| 01 `spec_parser.review.targets.CheckTarget` | 자료형 | 한 검수 단위에서 함께 확인하는 원래 지적과 원문 위치·대조 기준을 담는다. | [01-checktarget/design.md](01-checktarget/design.md) | [../../../../../../src/spec_parser/review/targets.py](../../../../../../src/spec_parser/review/targets.py) |
| 02 `spec_parser.review.targets.reading` | 함수 | 판독값 비교를 위해 유니코드 조합과 공백만 통일한다. | [02-reading/design.md](02-reading/design.md) | [../../../../../../src/spec_parser/review/targets.py](../../../../../../src/spec_parser/review/targets.py) |
| 03 `spec_parser.review.targets._sequence` | 함수 | 첫 열 전체가 표 머리글에 맞는 엄격한 연속 수열인지 판별한다. | [03-_sequence/design.md](03-_sequence/design.md) | [../../../../../../src/spec_parser/review/targets.py](../../../../../../src/spec_parser/review/targets.py) |
| 04 `spec_parser.review.targets._range_method` | 함수 | 주소 열과 설명 열이 독립적으로 머리글의 의미를 입증하는지 검사한다. | [04-_range_method/design.md](04-_range_method/design.md) | [../../../../../../src/spec_parser/review/targets.py](../../../../../../src/spec_parser/review/targets.py) |
| 05 `spec_parser.review.targets._proof` | 함수 | 보존한 조각을 역할 차이를 제외하고 대조할 값으로 만든다. | [05-_proof/design.md](05-_proof/design.md) | [../../../../../../src/spec_parser/review/targets.py](../../../../../../src/spec_parser/review/targets.py) |
| 06 `spec_parser.review.targets._location` | 함수 | 물리 후보와 지적의 조각·대상이 정확히 같은지 확인한다. | [06-_location/design.md](06-_location/design.md) | [../../../../../../src/spec_parser/review/targets.py](../../../../../../src/spec_parser/review/targets.py) |
| 07 `spec_parser.review.targets._header_values` | 함수 | 신뢰할 수 있는 연속 머리행의 칸을 행과 열 순으로 가져온다. | [07-_header_values/design.md](07-_header_values/design.md) | [../../../../../../src/spec_parser/review/targets.py](../../../../../../src/spec_parser/review/targets.py) |
| 08 `spec_parser.review.targets._same_columns` | 함수 | 머리행에서 같은 칸끼리 행과 열, 범위, 판독값이 대응하는지 비교한다. | [08-_same_columns/design.md](08-_same_columns/design.md) | [../../../../../../src/spec_parser/review/targets.py](../../../../../../src/spec_parser/review/targets.py) |
| 09 `spec_parser.review.targets._physical` | 함수 | 물리 쪽의 머리행과 현재 표에 똑같이 남은 조각을 대조한다. | [09-_physical/design.md](09-_physical/design.md) | [../../../../../../src/spec_parser/review/targets.py](../../../../../../src/spec_parser/review/targets.py) |
| 10 `spec_parser.review.targets._target` | 함수 | 단일 표 또는 병합 표의 물리 지적 전체를 확인 대상 하나로 구성한다. | [10-_target/design.md](10-_target/design.md) | [../../../../../../src/spec_parser/review/targets.py](../../../../../../src/spec_parser/review/targets.py) |
| 11 `spec_parser.review.targets.header_checks` | 함수 | 표마다 보존된 근거가 충분한 머리글 확인 대상을 선별한다. | [11-header_checks/design.md](11-header_checks/design.md) | [../../../../../../src/spec_parser/review/targets.py](../../../../../../src/spec_parser/review/targets.py) |
| 12 `spec_parser.review.targets._offsets` | 함수 | 필드 시작 위치와 길이가 모두 맞물리는지 검사한다. | [12-_offsets/design.md](12-_offsets/design.md) | [../../../../../../src/spec_parser/review/targets.py](../../../../../../src/spec_parser/review/targets.py) |
| 13 `spec_parser.review.targets._cell_maps` | 함수 | 병합 전 셀에서 순서와 구간을 따라 원문을 복원할 수 있는지 확인한다. | [13-_cell_maps/design.md](13-_cell_maps/design.md) | [../../../../../../src/spec_parser/review/targets.py](../../../../../../src/spec_parser/review/targets.py) |
| 14 `spec_parser.review.targets._grid` | 함수 | 병합 전 물리 표의 행·열과 본문 원문을 현재 표에 대조한다. | [14-_grid/design.md](14-_grid/design.md) | [../../../../../../src/spec_parser/review/targets.py](../../../../../../src/spec_parser/review/targets.py) |
| 15 `spec_parser.review.targets._verify_source` | 함수 | 보존된 물리 표의 필드와 실제 표 영역을 대조한다. | [15-_verify_source/design.md](15-_verify_source/design.md) | [../../../../../../src/spec_parser/review/targets.py](../../../../../../src/spec_parser/review/targets.py) |

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../01-types/27-documentdata/design.md](../../01-types/27-documentdata/design.md) | 검증한 문서와 원래 지적 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../01-types/25-element/design.md](../../01-types/25-element/design.md) | 표와 병합 출처 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../01-types/22-tablecontent/design.md](../../01-types/22-tablecontent/design.md) | 표의 행·열과 머리글 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../01-types/04-issue/design.md](../../01-types/04-issue/design.md) | 위치와 후보 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../04-structure/02-compose/design.md](../../04-structure/02-compose/design.md) | 물리 표의 후보·반복 머리글을 남기는 규칙 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../12-correction_io/04-_restore/design.md](../12-correction_io/04-_restore/design.md) | 병합 전 표의 JSON 필드 엄격 복원 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 의존 모듈과 선언을 불러온다. 실패하면 초기화를 중단한다.
2. 아래 검증에 필요한 공개 이름을 하위 계약대로 구성한다. 직접 실행해도 사용자 작업을 시작하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 선언과 연결 | 새 프로세스에서 모듈을 읽는다. | 공개 이름이 준비되고 사용자 자료 접근과 외부 호출은 없다. | 실제 경로와 import 그래프 및 호출을 관찰한다. |
| 02 단일·반복 | 한 쪽과 여러 쪽의 같은 표 | 각 표의 모든 물리 지적과 위치가 한 대상씩 연결된다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 03 반례 | 후속 쪽 증거가 다르거나 물리 지적이 중복 | 일부만 선택하지 않고 모호한 표를 제외한다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
