# spec_parser.review.preview_evidence 설계

상위 [../design.md](../design.md)

## 요약

- 종류: 소스 파일
- 이름: `spec_parser.review.preview_evidence`
- 구현 위치: [../../../../../../src/spec_parser/review/preview_evidence.py](../../../../../../src/spec_parser/review/preview_evidence.py)
- 역할: 수정 전 원문 조각과 지적별 근거 대조
- 직접 구현하는 범위: import와 선언 배치
- 하위가 담당하는 범위: 현재 지적 복원, 대상 위치 확인, PDF 원문 재대조, 처리 유효성 검사

## 범위·전제·실행 환경

Python 3.12 가상환경에서 사용한다. 기준은 검증된 저장 묶음 한 판이다. 사람의 판독 의도와 근거의 의미는 사용자가 확인한다. 현재 원문 조각이나 영역으로 뒷받침하지 못하는 처리는 보류한다.

## 참조 계약

- [../../01-types/16-fragment/design.md](../../01-types/16-fragment/design.md) · 원문 쪽·위치·문자 ID·전사·역할·회전
- [../../01-types/41-resolution/design.md](../../01-types/41-resolution/design.md) · 지적별 처리 방식과 근거
- [../../01-types/45-storedsnapshot/design.md](../../01-types/45-storedsnapshot/design.md) · 동일 버전의 저장 내용과 원본 바이트
- [../../03-pdf_source/01-read/04-page_transform/design.md](../../03-pdf_source/01-read/04-page_transform/design.md) · 물리 쪽의 표시 좌표 변환
- [../../04-structure/04-__init__/01-validate_document/design.md](../../04-structure/04-__init__/01-validate_document/design.md) · 현재 구조 미확정 지적
- [../01-state/01-evaluate/design.md](../01-state/01-evaluate/design.md) · 열린 지적과 근거·검수 상태
- [../../01-types/04-issue/design.md](../../01-types/04-issue/design.md) · 개별 지적의 대상과 근거
- [../../01-types/21-cell/design.md](../../01-types/21-cell/design.md) · 시작 행·열과 병합 범위·셀 상태
- [../../01-types/27-documentdata/design.md](../../01-types/27-documentdata/design.md) · 판독 문서가 가진 객체와 원문 조각
- [../../01-types/40-change/design.md](../../01-types/40-change/design.md) · 컬렉션·키별 전체 값과 변경 방식
- [../../01-types/44-snapshot/design.md](../../01-types/44-snapshot/design.md) · 기록된 지적과 현재 문서
- [../../03-pdf_source/01-read/02-read_source/design.md](../../03-pdf_source/01-read/02-read_source/design.md) · 원문 문자 ID와 회전 판정

## 사용 조건과 보장

- 사용 전 조건: 저장 묶음과 수정 후보는 해당 판본에서 검증한 값을 사용한다. 지적 식별자는 개별 지적 단위다.
- 정상 완료 시 보장: 수정 전 대상의 조각으로 후보를 한정하고 처리할 각 지적의 의미와 원문 일치 여부를 검사한다.
- 실패 시 보장: 확인할 수 없는 근거는 `CorrectionError`의 `INVALID_CORRECTION`과 해당 위치·사유로 거부한다. 검사 중 일부만 채택하지 않는다.
- 사용자 책임: 검증된 현재 저장본을 사용하고 실제 PDF와 대조한 근거를 선택한다. 일치한다고 해석의 의미까지 자동 확정하지 않는다.

## 공개 인터페이스

| 공개 이름 | 종류·역할 | 정의 위치·계약 | 공개 방식 |
| --- | --- | --- | --- |
| `current_issues` | 함수 · 보존 지적과 평가 때 생긴 구조 지적을 ID로 모은다. | [01-current_issues/design.md](01-current_issues/design.md) | 모듈에서 직접 정의 |
| `evidence_options` | 함수 · 사람이 선택할 수 있는 수정 전 원문 조각을 찾는다. | [07-evidence_options/design.md](07-evidence_options/design.md) | 모듈에서 직접 정의 |
| `change_pairs` | 함수 · 변경을 요청한 객체의 수정 전후 값을 순서대로 연결한다. | [13-change_pairs/design.md](13-change_pairs/design.md) | 모듈에서 직접 정의 |
| `check_resolutions` | 함수 · 모든 처리의 원문과 변경을 한 판 단위로 검사한다. | [15-check_resolutions/design.md](15-check_resolutions/design.md) | 모듈에서 직접 정의 |

## import·참조

```python
from __future__ import annotations

import copy
import hashlib
import math
from collections import defaultdict
from dataclasses import replace
from io import BytesIO

import pdfplumber
import pypdf

from spec_parser.pdf_source.read import page_transform
from spec_parser.structure import validate_document
from spec_parser.types import (
    Assessment, Box, Cell, Change, CorrectionError, CorrectionSet, DocumentData, Element, Fragment, Issue,
    JsonValue, PageData, RegionRequest, Resolution, Section, Snapshot, StoredSnapshot, TableContent,
)
```

모두 모듈을 읽을 때 사용한다. annotations로 타입 표기의 평가를 늦춘다. copy·BytesIO와 PDF 라이브러리로 해당 물리 쪽만 정규화하고 위치별 문자를 대조한다. hashlib으로 원본 지문을, 구조 검사로 저장 목록에만 의존하지 않는 현재 지적을 확인한다. 나머지는 위치별 분류·불변 값 변환에 사용한다.

## 초기화·진입점

의존 선언을 불러오고 위 공개 선언과 내부 도우미를 정의한다. 가져오기 실패는 호출자에게 전파한다. 명령줄 진입점과 자동 실행은 없다.

## 상태·외부 변화

원본 바이트에서 해당 쪽을 복사해 메모리에서만 추출하고 열었던 모든 리더와 스트림을 닫는다. 저장본·PDF·그림을 변경하거나 외부에 보내지 않는다.

## 외부 형식

원본의 실제 PDF 쪽 번호는 1부터 센다. 문자 참조는 `p{쪽}:c{해당 쪽 추출 인덱스}`다. 저장 셀의 행·열 인덱스는 0부터 센다. 소수 좌표는 자르기와 회전 정규화가 끝난 표시 영역을 기준으로 한다.

## 하위 설계

| 번호·이름 | 종류 | 담당 범위 | 설계서 | 구현 위치 |
| --- | --- | --- | --- | --- |
| 01 `current_issues` | 함수 | 보존 지적과 평가 때 생긴 구조 지적을 ID로 모은다. | [01-current_issues/design.md](01-current_issues/design.md) | [../../../../../../src/spec_parser/review/preview_evidence.py](../../../../../../src/spec_parser/review/preview_evidence.py) |
| 02 `_cells` | 함수 | 문서의 모든 표를 시작 행·열 기준으로 색인한다. | [02-_cells/design.md](02-_cells/design.md) | [../../../../../../src/spec_parser/review/preview_evidence.py](../../../../../../src/spec_parser/review/preview_evidence.py) |
| 03 `_parts` | 함수 | 변경 대상 한 개가 실제로 보유한 원문 위치를 모은다. | [03-_parts/design.md](03-_parts/design.md) | [../../../../../../src/spec_parser/review/preview_evidence.py](../../../../../../src/spec_parser/review/preview_evidence.py) |
| 04 `_locations` | 함수 | 지적 유형에 맞춰 수정 전의 대상 위치를 색인한다. | [04-_locations/design.md](04-_locations/design.md) | [../../../../../../src/spec_parser/review/preview_evidence.py](../../../../../../src/spec_parser/review/preview_evidence.py) |
| 05 `_in_target` | 함수 | 쪽과 사각형에 속하는 조각을 구분한다. | [05-_in_target/design.md](05-_in_target/design.md) | [../../../../../../src/spec_parser/review/preview_evidence.py](../../../../../../src/spec_parser/review/preview_evidence.py) |
| 06 `_options` | 함수 | 해당 지적의 수정 전 근거 후보를 정한다. | [06-_options/design.md](06-_options/design.md) | [../../../../../../src/spec_parser/review/preview_evidence.py](../../../../../../src/spec_parser/review/preview_evidence.py) |
| 07 `evidence_options` | 함수 | 사람이 선택할 수 있는 수정 전 원문 조각을 찾는다. | [07-evidence_options/design.md](07-evidence_options/design.md) | [../../../../../../src/spec_parser/review/preview_evidence.py](../../../../../../src/spec_parser/review/preview_evidence.py) |
| 08 `_page_chars` | 함수 | 기준 PDF의 한 물리 쪽에서 문자와 좌표를 다시 읽는다. | [08-_page_chars/design.md](08-_page_chars/design.md) | [../../../../../../src/spec_parser/review/preview_evidence.py](../../../../../../src/spec_parser/review/preview_evidence.py) |
| 09 `_check_fragment` | 함수 | 선택한 조각의 문자와 빈칸 영역을 실제 원문과 대조한다. | [09-_check_fragment/design.md](09-_check_fragment/design.md) | [../../../../../../src/spec_parser/review/preview_evidence.py](../../../../../../src/spec_parser/review/preview_evidence.py) |
| 10 `_check_pdf` | 함수 | 수정 근거가 있는 쪽을 한 번씩 읽어 대조한다. | [10-_check_pdf/design.md](10-_check_pdf/design.md) | [../../../../../../src/spec_parser/review/preview_evidence.py](../../../../../../src/spec_parser/review/preview_evidence.py) |
| 11 `_empty_fragments` | 함수 | 빈칸으로 바뀌는 기존 미판독 셀의 근거 보존을 확인한다. | [11-_empty_fragments/design.md](11-_empty_fragments/design.md) | [../../../../../../src/spec_parser/review/preview_evidence.py](../../../../../../src/spec_parser/review/preview_evidence.py) |
| 12 `_changed_target` | 함수 | 처리할 지적의 실제 대상에 변경이 있는지 가린다. | [12-_changed_target/design.md](12-_changed_target/design.md) | [../../../../../../src/spec_parser/review/preview_evidence.py](../../../../../../src/spec_parser/review/preview_evidence.py) |
| 13 `change_pairs` | 함수 | 변경을 요청한 객체의 수정 전후 값을 순서대로 연결한다. | [13-change_pairs/design.md](13-change_pairs/design.md) | [../../../../../../src/spec_parser/review/preview_evidence.py](../../../../../../src/spec_parser/review/preview_evidence.py) |
| 14 `_check_one` | 함수 | 지적별 근거와 처리 결과를 한 건 대조한다. | [14-_check_one/design.md](14-_check_one/design.md) | [../../../../../../src/spec_parser/review/preview_evidence.py](../../../../../../src/spec_parser/review/preview_evidence.py) |
| 15 `check_resolutions` | 함수 | 모든 처리의 원문과 변경을 한 판 단위로 검사한다. | [15-check_resolutions/design.md](15-check_resolutions/design.md) | [../../../../../../src/spec_parser/review/preview_evidence.py](../../../../../../src/spec_parser/review/preview_evidence.py) |
| 16 `_rotation` | 함수 | 문자 행렬에서 직각 회전 여부를 계산한다. | [16-_rotation/design.md](16-_rotation/design.md) | [../../../../../../src/spec_parser/review/preview_evidence.py](../../../../../../src/spec_parser/review/preview_evidence.py) |
| 17 `_same_position` | 함수 | 다른 식별자로 옮긴 미확정의 원문 위치를 비교한다. | [17-_same_position/design.md](17-_same_position/design.md) | [../../../../../../src/spec_parser/review/preview_evidence.py](../../../../../../src/spec_parser/review/preview_evidence.py) |
| 18 `_same_problem` | 함수 | 활성 미확정의 대상과 병합 뒤의 범위를 비교한다. | [18-_same_problem/design.md](18-_same_problem/design.md) | [../../../../../../src/spec_parser/review/preview_evidence.py](../../../../../../src/spec_parser/review/preview_evidence.py) |
| 19 `_check_unresolved` | 함수 | 원래 활성 미확정이 같은 위치에서 실제로 사라졌는지 확인한다. | [19-_check_unresolved/design.md](19-_check_unresolved/design.md) | [../../../../../../src/spec_parser/review/preview_evidence.py](../../../../../../src/spec_parser/review/preview_evidence.py) |
| 20 `_changed_parts` | 함수 | 특정 위치의 변경으로 볼 수 있는 원문 조각만 추린다. | [20-_changed_parts/design.md](20-_changed_parts/design.md) | [../../../../../../src/spec_parser/review/preview_evidence.py](../../../../../../src/spec_parser/review/preview_evidence.py) |
| 21 `_new_text` | 함수 | 명시 변경에서 추가되거나 달라진 문자·전사를 찾는다. | [21-_new_text/design.md](21-_new_text/design.md) | [../../../../../../src/spec_parser/review/preview_evidence.py](../../../../../../src/spec_parser/review/preview_evidence.py) |
| 22 `_source_delta` | 함수 | 한 요소나 셀 안에서 실제 원문 위치 또는 전사 연결이 바뀐 조각을 찾는다. | [22-_source_delta/design.md](22-_source_delta/design.md) | [../../../../../../src/spec_parser/review/preview_evidence.py](../../../../../../src/spec_parser/review/preview_evidence.py) |
| 23 `_mapped_letters` | 함수 | 구간 분할과 무관한 실제 원문 글자별 출력 위치를 계산한다. | [23-_mapped_letters/design.md](23-_mapped_letters/design.md) | [../../../../../../src/spec_parser/review/preview_evidence.py](../../../../../../src/spec_parser/review/preview_evidence.py) |
| 24 `_check_fixed` | 함수 | 수정 처리와 실제로 달라진 대상을 연결한다. | [24-_check_fixed/design.md](24-_check_fixed/design.md) | [../../../../../../src/spec_parser/review/preview_evidence.py](../../../../../../src/spec_parser/review/preview_evidence.py) |

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../01-types/16-fragment/design.md](../../01-types/16-fragment/design.md) | 원문 쪽·위치·문자 ID·전사·역할·회전 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../01-types/41-resolution/design.md](../../01-types/41-resolution/design.md) | 지적별 처리 방식과 근거 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../01-types/45-storedsnapshot/design.md](../../01-types/45-storedsnapshot/design.md) | 동일 버전의 저장 내용과 원본 바이트 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../03-pdf_source/01-read/04-page_transform/design.md](../../03-pdf_source/01-read/04-page_transform/design.md) | 물리 쪽의 표시 좌표 변환 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../04-structure/04-__init__/01-validate_document/design.md](../../04-structure/04-__init__/01-validate_document/design.md) | 현재 구조 미확정 지적 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../01-state/01-evaluate/design.md](../01-state/01-evaluate/design.md) | 열린 지적과 근거·검수 상태 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../01-types/04-issue/design.md](../../01-types/04-issue/design.md) | 개별 지적의 대상과 근거 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../01-types/21-cell/design.md](../../01-types/21-cell/design.md) | 시작 행·열과 병합 범위·셀 상태 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../01-types/27-documentdata/design.md](../../01-types/27-documentdata/design.md) | 판독 문서가 가진 객체와 원문 조각 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../01-types/40-change/design.md](../../01-types/40-change/design.md) | 컬렉션·키별 전체 값과 변경 방식 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../01-types/44-snapshot/design.md](../../01-types/44-snapshot/design.md) | 기록된 지적과 현재 문서 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../03-pdf_source/01-read/02-read_source/design.md](../../03-pdf_source/01-read/02-read_source/design.md) | 원문 문자 ID와 회전 판정 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| preview_evidence-1 대상 위치 | 같은 표의 다른 두 미판독 칸 | 해당 행·열의 근거만 허용한다. | 기준 칸과 근거를 바꿔 대조한다. |
| preview_evidence-2 진위 | 전사와 ID가 맞지 않는 원본 | 전체 후보를 거절한다. | 저장된 값과 PDF의 알려진 원문을 따로 구성한다. |
| preview_evidence-3 복구 | PDF 열기 실패 | 수정 불가 사유를 전달하고 저장하지 않는다. | 예외 주입 후 호출과 파일 지문을 대조한다. |
