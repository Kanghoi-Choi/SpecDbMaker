# spec_parser.confirmed 소스 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 소스 파일이다.
- 이름은 `spec_parser.confirmed`이고 구현 위치는 [../../../../../src/spec_parser/confirmed.py](../../../../../src/spec_parser/confirmed.py)이다.
- 별도 작업 사본에서 사람이 확인한 바이트와 미리보기를 대조하고 한 번 반영한 다음 다시 읽는다.
- 파일은 의존 선언과 이름을 연결하고 개별 처리와 자료 구성을 하위 설계에 맡긴다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 사용한다. 기존 직접 수정 API는 그대로 사용할 수 있다. 이 모듈은 그 경로와 후보·자료 생성·저장을 공유하며 확인, 원본 분리와 재개봉 검사를 더한다.

## 참조 계약

- [../05-bundle_store/04-working/design.md](../05-bundle_store/04-working/design.md)에서 원본 분리와 전체 저장 내용의 예상 ID 계약을 따른다.
- [../06-review/14-preview/10-_preview_candidate/design.md](../06-review/14-preview/10-_preview_candidate/design.md)에서 같은 입력에서 검증한 수정안과 후보 계약을 따른다.
- [../02-api/design.md](../02-api/design.md)에서 오류·자료 생성·저장 계약을 따른다.
- [../01-types/design.md](../01-types/design.md)에서 상태와 공개 작업 결과 계약을 따른다.
- [../05-bundle_store/03-__init__/01-read_bundle/design.md](../05-bundle_store/03-__init__/01-read_bundle/design.md)에서 다시 여는 현재 버전 계약을 따른다.

## 사용 조건과 보장

- 사용 전 보존할 원본과 별도 사본의 절대경로, 사본에서 계산한 미리보기와 원래 수정 바이트를 준비한다.
- 모듈을 읽으면 아래 선언을 사용할 수 있다. 읽기 실패 시 import 예외가 전파되며 파일이나 저장 기록을 변경하지 않는다.
- 호출자가 사람에게 사본 경로와 수정 전체를 제시한다. 동의 없이 반영하거나 미확인 결과를 자동 재시도하지 않는다.

## 공개 인터페이스

| 공개 이름 | 종류·역할 | 정의 위치·계약 | 공개 방식 |
| --- | --- | --- | --- |
| `ApplicationReceipt` | 자료형 · 재실행하지 않고 게시 결과를 다시 확인하는 데 필요한 정보다. | [01-applicationreceipt/design.md](01-applicationreceipt/design.md) | 직접 정의 |
| `ApplicationResult` | 자료형 · 취소·미반영·무변경·예상 세대 일치·확인 불가를 구분한다. | [02-applicationresult/design.md](02-applicationresult/design.md) | 직접 정의 |
| `correction_bytes` | 함수 · 검수 의견에서 작성한 수정안을 미리보기와 동일한 정규 바이트로 꺼낸다. | [03-correction_bytes/design.md](03-correction_bytes/design.md) | 직접 정의 |
| `recheck_application` | 함수 · 저장을 다시 시도하지 않고 현재 세대와 기대한 결과를 비교한다. | [07-recheck_application/design.md](07-recheck_application/design.md) | 직접 정의 |
| `apply_confirmed` | 함수 · 사람이 확인한 한 판의 요청을 동일한 사본과 기준에만 적용한다. | [10-apply_confirmed/design.md](10-apply_confirmed/design.md) | 직접 정의 |
| `create_working_copy` | 검증된 원본에서 작업 사본 생성 | [../05-bundle_store/04-working/08-create_working_copy/design.md](../05-bundle_store/04-working/08-create_working_copy/design.md) | 같은 이름으로 재공개 |

## import·참조

| 가져오는 대상 | 원본·경로 | 가져오는 조건·시점 | 용도 |
| --- | --- | --- | --- |
| `annotations` | `__future__` | 모듈을 읽을 때 항상 | 선언 타입 평가 지연 |
| `hashlib, re` | `Python 표준 라이브러리` | 모듈을 읽을 때 항상 | 입력 지문과 형식 검사 |
| `dataclass, fields, is_dataclass` | `dataclasses` | 모듈을 읽을 때 항상 | 확인 정보·결과 및 필드 대조 |
| `Path, Literal` | `pathlib, typing` | 모듈을 읽을 때 항상 | 절대경로와 상태 분류 |
| `api, bundle_store, review` | `spec_parser` | 모듈을 읽을 때 항상 | 공통 수정 절차, 읽기, 검수 상태 |
| `_envelope, create_working_copy, expected_id, read_working_copy` | [../05-bundle_store/04-working/design.md](../05-bundle_store/04-working/design.md) | 모듈을 읽을 때 항상 | 새 사본, 기대 지문과 계보 확인 |
| `read_correction_bytes` | [../06-review/12-correction_io/design.md](../06-review/12-correction_io/design.md) | 모듈을 읽을 때 항상 | 수정 파일 한 번 읽기 |
| `_canonical` | [../06-review/08-feedback/design.md](../06-review/08-feedback/design.md) | 모듈을 읽을 때 항상 | 사람이 작성한 정규 수정안 바이트 |
| `CorrectionPreview, _preview_candidate` | [../06-review/14-preview/design.md](../06-review/14-preview/design.md) | 모듈을 읽을 때 항상 | 기준과 동일한 전체 수정 검사 |
| `AssetResult, CorrectionError, DocumentState, Outcome, Snapshot, StoreError, StoredSnapshot` | [../01-types/design.md](../01-types/design.md) | 모듈을 읽을 때 항상 | 입력·오류·저장 결과 |

```python
from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass, fields, is_dataclass
from pathlib import Path
from typing import Literal

from spec_parser import api, bundle_store, review
from spec_parser.bundle_store.working import _envelope, create_working_copy, expected_id, read_working_copy
from spec_parser.review.correction_io import read_correction_bytes
from spec_parser.review.feedback import _canonical
from spec_parser.review.preview import CorrectionPreview, _preview_candidate
from spec_parser.types import AssetResult, CorrectionError, DocumentState, Outcome, Snapshot, StoreError, StoredSnapshot
```

## 초기화·진입점

타입 표기는 지연 평가한다. 위 순서로 선언을 불러온 후 하위 정의를 등록한다. 별도 실행 진입점과 호출 간 공유하는 가변 상태가 없다.

## 상태·외부 변화

검사·복사·추가 저장은 각 공개 작업에서만 실행한다. 저장소가 잠금과 임시 파일을 관리한다. 실제 검수와 사람의 최종 승인을 호출하지 않는다.

## 외부 형식

기존 수정안 JSON과 저장 세대 형식을 유지한다. 결과와 확인 정보는 반환값으로만 제공하며 원문과 인증 정보를 오류 메시지에 덧붙이지 않는다.

## 하위 설계

| 번호·이름 | 종류 | 담당 범위 | 설계서 | 구현 위치 |
| --- | --- | --- | --- | --- |
| 01 `spec_parser.confirmed.ApplicationReceipt` | 자료형 | 재실행하지 않고 게시 결과를 다시 확인하는 데 필요한 정보다. | [01-applicationreceipt/design.md](01-applicationreceipt/design.md) | [../../../../../src/spec_parser/confirmed.py](../../../../../src/spec_parser/confirmed.py) |
| 02 `spec_parser.confirmed.ApplicationResult` | 자료형 | 취소·미반영·무변경·예상 세대 일치·확인 불가를 구분한다. | [02-applicationresult/design.md](02-applicationresult/design.md) | [../../../../../src/spec_parser/confirmed.py](../../../../../src/spec_parser/confirmed.py) |
| 03 `spec_parser.confirmed.correction_bytes` | 함수 | 검수 의견에서 작성한 수정안을 미리보기와 동일한 정규 바이트로 꺼낸다. | [03-correction_bytes/design.md](03-correction_bytes/design.md) | [../../../../../src/spec_parser/confirmed.py](../../../../../src/spec_parser/confirmed.py) |
| 04 `spec_parser.confirmed._same` | 함수 | 미리보기와 재계산한 값의 중첩 자료형과 실제 값을 모두 비교한다. | [04-_same/design.md](04-_same/design.md) | [../../../../../src/spec_parser/confirmed.py](../../../../../src/spec_parser/confirmed.py) |
| 05 `spec_parser.confirmed._validate_receipt` | 함수 | 재확인에 필요한 경로·세대·기대값이 온전한지 검사한다. | [05-_validate_receipt/design.md](05-_validate_receipt/design.md) | [../../../../../src/spec_parser/confirmed.py](../../../../../src/spec_parser/confirmed.py) |
| 06 `spec_parser.confirmed._uncertain` | 함수 | 확인할 수 없는 게시 결과를 무조건 재시도하는 일을 막는다. | [06-_uncertain/design.md](06-_uncertain/design.md) | [../../../../../src/spec_parser/confirmed.py](../../../../../src/spec_parser/confirmed.py) |
| 07 `spec_parser.confirmed.recheck_application` | 함수 | 저장을 다시 시도하지 않고 현재 세대와 기대한 결과를 비교한다. | [07-recheck_application/design.md](07-recheck_application/design.md) | [../../../../../src/spec_parser/confirmed.py](../../../../../src/spec_parser/confirmed.py) |
| 08 `spec_parser.confirmed._read_candidate` | 함수 | 원래 바이트와 다시 계산한 미리보기 전체가 일치한 후보만 통과시킨다. | [08-_read_candidate/design.md](08-_read_candidate/design.md) | [../../../../../src/spec_parser/confirmed.py](../../../../../src/spec_parser/confirmed.py) |
| 09 `spec_parser.confirmed._publish` | 함수 | 저장소를 한 번 호출하고 예상 결과를 다시 읽어 확정한다. | [09-_publish/design.md](09-_publish/design.md) | [../../../../../src/spec_parser/confirmed.py](../../../../../src/spec_parser/confirmed.py) |
| 10 `spec_parser.confirmed.apply_confirmed` | 함수 | 사람이 확인한 한 판의 요청을 동일한 사본과 기준에만 적용한다. | [10-apply_confirmed/design.md](10-apply_confirmed/design.md) | [../../../../../src/spec_parser/confirmed.py](../../../../../src/spec_parser/confirmed.py) |

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../05-bundle_store/04-working/design.md](../05-bundle_store/04-working/design.md) | 원본 분리와 전체 저장 내용의 예상 ID | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../06-review/14-preview/10-_preview_candidate/design.md](../06-review/14-preview/10-_preview_candidate/design.md) | 같은 입력에서 검증한 수정안과 후보 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../02-api/design.md](../02-api/design.md) | 오류·자료 생성·저장 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../01-types/design.md](../01-types/design.md) | 상태와 공개 작업 결과 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../05-bundle_store/03-__init__/01-read_bundle/design.md](../05-bundle_store/03-__init__/01-read_bundle/design.md) | 다시 여는 현재 버전 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 의존 모듈과 선언을 불러온다. 실패하면 초기화를 중단한다.
2. 아래 검증에 필요한 공개 이름을 하위 계약대로 구성한다. 직접 실행해도 사용자 작업을 시작하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 선언과 연결 | 새 프로세스에서 모듈을 읽는다. | 공개 이름이 준비되고 사용자 자료 접근과 외부 호출은 없다. | 실제 경로와 import 그래프 및 호출을 관찰한다. |
| 02 저장 결과 | 합성 사본과 그 사본에서 확인한 한 판의 수정안 | 한 번 게시하고 전체 내용과 자료가 같은 세대를 다시 연다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 03 실패 | 입력 교체, 새 세대 경합, 재개봉 오류 | 다른 입력을 게시하지 않고 저장 불명도 재시도 없이 확인한다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
