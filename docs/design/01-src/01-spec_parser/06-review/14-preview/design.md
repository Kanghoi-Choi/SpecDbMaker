# spec_parser.review.preview 설계

상위 [../design.md](../design.md)

## 요약

- 종류: 소스 파일
- 이름: `spec_parser.review.preview`
- 구현 위치: [../../../../../../src/spec_parser/review/preview.py](../../../../../../src/spec_parser/review/preview.py)
- 역할: 한 판의 수정 전후와 검수 영향 계산
- 직접 구현하는 범위: import와 선언 배치
- 하위가 담당하는 범위: 기준과 입력 고정, 후보 계산, 처리 검증, 검수 단위·지적·승인 변화 계산

## 범위·전제·실행 환경

Python 3.12 가상환경에서 사용한다. 기존 공개 수정 호출의 게시 전 계산을 공유한다. 검수 답변이 있어도 사람의 별도 수정안이 있어야 한다. 결과는 조회 시점 기준이다.

## 참조 계약

- [../../01-types/42-correctionset/design.md](../../01-types/42-correctionset/design.md) · 수정자와 기준 버전·변경·처리 제약
- [../../01-types/39-assessment/design.md](../../01-types/39-assessment/design.md) · 검수 상태와 지적별 근거 지문
- [../../05-bundle_store/03-__init__/01-read_bundle/design.md](../../05-bundle_store/03-__init__/01-read_bundle/design.md) · 현재 저장본·원본의 검증된 읽기
- [../06-__init__/03-correct/design.md](../06-__init__/03-correct/design.md) · 검증된 후보 계산
- [../01-state/01-evaluate/design.md](../01-state/01-evaluate/design.md) · 문서·검수·사람 처리 상태 계산
- [../12-correction_io/design.md](../12-correction_io/design.md) · 수정안 읽기·복원과 자료 재생성 요청 선택
- [../13-preview_evidence/design.md](../13-preview_evidence/design.md) · 수정 전후 객체와 원문 대조
- [../../01-types/45-storedsnapshot/design.md](../../01-types/45-storedsnapshot/design.md) · 묶음의 저장 폴더·원본·기준 버전·세대

## 사용 조건과 보장

- 사용 전 조건: 직접 지정한 현재 묶음과 한 판의 수정안을 준비한다. 경로로 조회할 때는 두 절대경로를 제공한다.
- 정상 완료 시 보장: 동일한 기준에서 확인한 결과 하나만 반환한다. 설명용 메모·미리보기 요청은 실제 처리나 승인 기록을 만들지 않는다.
- 실패 시 보장: 형식·변경·근거 불일치는 CorrectionError, 저장 묶음 읽기 실패는 StoreError, 상태 무결성 오류는 ReviewError로 전달한다. 일부 성공이나 저장은 없다.
- 사용자 책임: 현재 결과를 확정으로 간주하지 않는다. 재확인할 때 처음 본 입력 지문을 넘기고 최신 묶음에서 다시 계산한다.

## 공개 인터페이스

| 공개 이름 | 종류·역할 | 정의 위치·계약 | 공개 방식 |
| --- | --- | --- | --- |
| `PreviewState` | 자료형 · 한 시점의 검수 상태 요약 | [01-previewstate/design.md](01-previewstate/design.md) | 모듈에서 직접 정의 |
| `UnitImpact` | 자료형 · 영향받은 한 검수 단위 | [02-unitimpact/design.md](02-unitimpact/design.md) | 모듈에서 직접 정의 |
| `CorrectionPreview` | 자료형 · 한 판의 게시 전 예상 결과 | [03-correctionpreview/design.md](03-correctionpreview/design.md) | 모듈에서 직접 정의 |
| `preview_corrections` | 함수 · 한 판에 대한 수정안을 바이트에서 전체 검사하고 상태 변화를 예측한다. | [08-preview_corrections/design.md](08-preview_corrections/design.md) | 모듈에서 직접 정의 |
| `preview_file` | 함수 · 직접 지정한 현재 저장 묶음과 수정 파일로 미리 본다. | [09-preview_file/design.md](09-preview_file/design.md) | 모듈에서 직접 정의 |

## import·참조

```python
from __future__ import annotations

import hashlib
from dataclasses import dataclass, replace
from pathlib import Path

from spec_parser.bundle_store import read_bundle
from spec_parser.review import correct
from spec_parser.review.correction_io import decode_corrections, read_correction_bytes, render_requests
from spec_parser.review.preview_evidence import change_pairs, check_resolutions
from spec_parser.review.state import evaluate
from spec_parser.types import (
    Assessment, Change, CorrectionError, CorrectionSet, DocumentSpec, DocumentState, RegionRequest,
    Snapshot, StoredSnapshot,
)
```

모두 모듈을 읽을 때 사용한다. annotations로 타입 표기의 평가를 늦춘다. 경로는 저장 묶음과 수정안에만 사용한다. 동일 바이트를 식별하고 후보와 상태를 계산한 뒤 표시용 불변 값으로 축약한다. 게시·승인·외부 검수·자료 생성 함수는 연결하지 않는다.

## 초기화·진입점

의존 선언을 불러오고 위 공개 선언과 내부 도우미를 정의한다. 가져오기 실패는 호출자에게 전파한다. 명령줄 진입점과 자동 실행은 없다.

## 상태·외부 변화

파일 경로 진입점만 묶음과 수정 파일을 읽는다. 기준 원본은 읽은 바이트를 사용한다. 모든 계산은 호출 안에서 이루어지며 결과를 버리면 취소된다. 잠금·임시 파일·저장·네트워크는 사용하지 않는다.

## 외부 형식

수정 JSON은 공통 복원 계약을 따른다. `sha256`은 개행과 공백을 포함한 입력 원본 바이트의 SHA-256 소문자 64자리다. `expected_sha256`이 있으면 복원 전에 대조한다. 기준 버전은 별도로 `expected_snapshot_id`와 대조한다.

## 하위 설계

| 번호·이름 | 종류 | 담당 범위 | 설계서 | 구현 위치 |
| --- | --- | --- | --- | --- |
| 01 `PreviewState` | 자료형(dataclass) | 한 시점의 검수 상태 요약 | [01-previewstate/design.md](01-previewstate/design.md) | [../../../../../../src/spec_parser/review/preview.py](../../../../../../src/spec_parser/review/preview.py) |
| 02 `UnitImpact` | 자료형(dataclass) | 영향받은 한 검수 단위 | [02-unitimpact/design.md](02-unitimpact/design.md) | [../../../../../../src/spec_parser/review/preview.py](../../../../../../src/spec_parser/review/preview.py) |
| 03 `CorrectionPreview` | 자료형(dataclass) | 한 판의 게시 전 예상 결과 | [03-correctionpreview/design.md](03-correctionpreview/design.md) | [../../../../../../src/spec_parser/review/preview.py](../../../../../../src/spec_parser/review/preview.py) |
| 04 `_assessment` | 함수 | 큰 검수 본문을 남기지 않고 평가 결과를 유지한다. | [04-_assessment/design.md](04-_assessment/design.md) | [../../../../../../src/spec_parser/review/preview.py](../../../../../../src/spec_parser/review/preview.py) |
| 05 `_state` | 함수 | 한 번의 평가에서 표시할 상태를 옮긴다. | [05-_state/design.md](05-_state/design.md) | [../../../../../../src/spec_parser/review/preview.py](../../../../../../src/spec_parser/review/preview.py) |
| 06 `_units` | 함수 | 변경의 영향을 받는 검수 단위를 찾는다. | [06-_units/design.md](06-_units/design.md) | [../../../../../../src/spec_parser/review/preview.py](../../../../../../src/spec_parser/review/preview.py) |
| 07 `_bindings` | 함수 | 전후 근거가 달라진 지문을 쌍으로 묶는다. | [07-_bindings/design.md](07-_bindings/design.md) | [../../../../../../src/spec_parser/review/preview.py](../../../../../../src/spec_parser/review/preview.py) |
| 08 `preview_corrections` | 함수 | 한 판에 대한 수정안을 바이트에서 전체 검사하고 상태 변화를 예측한다. | [08-preview_corrections/design.md](08-preview_corrections/design.md) | [../../../../../../src/spec_parser/review/preview.py](../../../../../../src/spec_parser/review/preview.py) |
| 09 `preview_file` | 함수 | 직접 지정한 현재 저장 묶음과 수정 파일로 미리 본다. | [09-preview_file/design.md](09-preview_file/design.md) | [../../../../../../src/spec_parser/review/preview.py](../../../../../../src/spec_parser/review/preview.py) |
| 10 `_preview_candidate` | 함수 | 같은 입력에서 검사한 후보와 예상 보고서를 함께 전달한다. | [10-_preview_candidate/design.md](10-_preview_candidate/design.md) | [../../../../../../src/spec_parser/review/preview.py](../../../../../../src/spec_parser/review/preview.py) |

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../01-types/42-correctionset/design.md](../../01-types/42-correctionset/design.md) | 수정자와 기준 버전·변경·처리 제약 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../01-types/39-assessment/design.md](../../01-types/39-assessment/design.md) | 검수 상태와 지적별 근거 지문 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../05-bundle_store/03-__init__/01-read_bundle/design.md](../../05-bundle_store/03-__init__/01-read_bundle/design.md) | 현재 저장본·원본의 검증된 읽기 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../06-__init__/03-correct/design.md](../06-__init__/03-correct/design.md) | 검증된 후보 계산 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../01-state/01-evaluate/design.md](../01-state/01-evaluate/design.md) | 문서·검수·사람 처리 상태 계산 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../12-correction_io/design.md](../12-correction_io/design.md) | 수정안 읽기·복원과 자료 재생성 요청 선택 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../13-preview_evidence/design.md](../13-preview_evidence/design.md) | 수정 전후 객체와 원문 대조 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../01-types/45-storedsnapshot/design.md](../../01-types/45-storedsnapshot/design.md) | 묶음의 저장 폴더·원본·기준 버전·세대 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| preview-1 동등성 | 한 판의 유효한 변경과 명시적 재생성 | 전후 값과 요청 순서가 기존 후보와 같다. | 게시 전 계산 결과와 예상 변경을 독립적으로 대조한다. |
| preview-2 무저장 | 잘못된 변경 하나와 정상 변경, 취소, 구버전 | 저장·렌더링 호출 0회, 원래 자료 보존 | 호출 차단과 원본 트리 지문을 함께 확인한다. |
| preview-3 영향 | 승인과 이전 검수 기록, 재개되는 지적 | 영향받은 단위·지적과 승인 해제가 일치한다. | 합성 판본의 단위별 정답과 비교한다. |
