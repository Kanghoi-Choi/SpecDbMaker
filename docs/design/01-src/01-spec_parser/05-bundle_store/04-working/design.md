# spec_parser.bundle_store.working 소스 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 소스 파일이다.
- 이름은 `spec_parser.bundle_store.working`이고 구현 위치는 [../../../../../../src/spec_parser/bundle_store/working.py](../../../../../../src/spec_parser/bundle_store/working.py)이다.
- 저장 묶음의 확인된 이력을 새 경로로 복사하고 수정 결과와 대조할 다음 세대 ID를 계산한다.
- 파일은 의존 선언과 이름을 연결하고 개별 처리와 자료 구성을 하위 설계에 맡긴다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 사용한다. 원본이 보존되고 작업 사본이 기존 저장소 절차로만 갱신되는 로컬 파일시스템을 전제한다. 잠금과 추가 게시 권한은 저장소에 둔다.

## 참조 계약

- [../../01-types/design.md](../../01-types/design.md)에서 세대·자료와 오류 계약을 따른다.
- [../../01-types/49-envelope/design.md](../../01-types/49-envelope/design.md)에서 정규 세대 바이트와 이전 버전 계약을 따른다.
- [../03-__init__/01-read_bundle/design.md](../03-__init__/01-read_bundle/design.md)에서 검증한 기준 세대 읽기 계약을 따른다.
- [../02-publish/01-publish_bundle/design.md](../02-publish/01-publish_bundle/design.md)에서 자료 배치와 새 세대 지문 계약을 따른다.

## 사용 조건과 보장

- 사용 전 원본과 작업 경로를 분리하고 상위 폴더가 있는 절대경로를 준비한다.
- 모듈을 읽으면 아래 선언을 사용할 수 있다. 읽기 실패 시 import 예외가 전파되며 파일이나 저장 기록을 변경하지 않는다.
- 호출자는 같은 경로의 재사용이나 덮어쓰기를 피하고 실제 게시 전에 원본과 대상 버전을 다시 확인한다.

## 공개 인터페이스

| 공개 이름 | 종류·역할 | 정의 위치·계약 | 공개 방식 |
| --- | --- | --- | --- |
| `create_working_copy` | 함수 · 보존할 묶음을 확인하고 새 작업 사본을 생성해 다시 연다. | [08-create_working_copy/design.md](08-create_working_copy/design.md) | 직접 정의 |
| `read_working_copy` | 함수 · 확인한 원본에서 이어진 별도 작업 사본인지 검사한다. | [09-read_working_copy/design.md](09-read_working_copy/design.md) | 직접 정의 |
| `expected_id` | 함수 · 실제 추가 게시 전에 대조할 정규 세대 ID를 계산한다. | [10-expected_id/design.md](10-expected_id/design.md) | 직접 정의 |

## import·참조

| 가져오는 대상 | 원본·경로 | 가져오는 조건·시점 | 용도 |
| --- | --- | --- | --- |
| `annotations` | `__future__` | 모듈을 읽을 때 항상 | 선언의 타입 평가 지연 |
| `hashlib, json, re, stat` | `Python 표준 라이브러리` | 모듈을 읽을 때 항상 | 정규 바이트·지문·경로 형식 |
| `asdict` | `dataclasses` | 모듈을 읽을 때 항상 | 후보 전체 직렬화 |
| `Path` | `pathlib` | 모듈을 읽을 때 항상 | 절대경로·새 파일 |
| `read_bundle` | [../03-__init__/design.md](../03-__init__/design.md) | 모듈을 읽을 때 항상 | 확인된 현재 세대 |
| `AssetEntry, AssetResult, Snapshot, StoreError, StoredSnapshot` | [../../01-types/design.md](../../01-types/design.md) | 모듈을 읽을 때 항상 | 저장소의 입력과 반환 |

```python
from __future__ import annotations

import hashlib
import json
import re
import stat
from dataclasses import asdict
from pathlib import Path

from spec_parser.bundle_store import read_bundle
from spec_parser.types import AssetEntry, AssetResult, Snapshot, StoreError, StoredSnapshot
```

## 초기화·진입점

타입 표기는 지연 평가한다. 위 순서로 선언을 불러온 후 하위 정의를 등록한다. 별도 실행 진입점과 호출 간 공유하는 가변 상태가 없다.

## 상태·외부 변화

복사 요청만 새 디렉터리에 파일을 만든다. 이력 조회와 예상값 계산은 최신 포인터와 원본에 쓰지 않는다. 파일 핸들은 각 읽기와 쓰기 안에서 닫는다.

## 외부 형식

원본 PDF와 세대별 JSON·자료의 기존 경로와 바이트를 보존한다. 추가 세대는 정규 UTF-8 JSON의 SHA-256을 사용한다. 잠금과 임시 파일은 복제하지 않는다.

## 하위 설계

| 번호·이름 | 종류 | 담당 범위 | 설계서 | 구현 위치 |
| --- | --- | --- | --- | --- |
| 01 `spec_parser.bundle_store.working._encode` | 함수 | 저장소의 정규 JSON과 같은 바이트를 만든다. | [01-_encode/design.md](01-_encode/design.md) | [../../../../../../src/spec_parser/bundle_store/working.py](../../../../../../src/spec_parser/bundle_store/working.py) |
| 02 `spec_parser.bundle_store.working._read_file` | 함수 | 기존 세대와 자료를 지정된 지문으로만 읽는다. | [02-_read_file/design.md](02-_read_file/design.md) | [../../../../../../src/spec_parser/bundle_store/working.py](../../../../../../src/spec_parser/bundle_store/working.py) |
| 03 `spec_parser.bundle_store.working._envelope` | 함수 | 부모 ID를 따라갈 수 있는 정규 세대와 자료 목록을 복원한다. | [03-_envelope/design.md](03-_envelope/design.md) | [../../../../../../src/spec_parser/bundle_store/working.py](../../../../../../src/spec_parser/bundle_store/working.py) |
| 04 `spec_parser.bundle_store.working._separate` | 함수 | 원본과 작업 경로의 중첩·별칭 및 잘못된 상위 경로를 거부한다. | [04-_separate/design.md](04-_separate/design.md) | [../../../../../../src/spec_parser/bundle_store/working.py](../../../../../../src/spec_parser/bundle_store/working.py) |
| 05 `spec_parser.bundle_store.working._write_new` | 함수 | 사본의 한 파일을 배타적으로 만들고 내용까지 확인한다. | [05-_write_new/design.md](05-_write_new/design.md) | [../../../../../../src/spec_parser/bundle_store/working.py](../../../../../../src/spec_parser/bundle_store/working.py) |
| 06 `spec_parser.bundle_store.working._copy_assets` | 함수 | 이력에서 참조하는 성공 자료만 한 번씩 복사한다. | [06-_copy_assets/design.md](06-_copy_assets/design.md) | [../../../../../../src/spec_parser/bundle_store/working.py](../../../../../../src/spec_parser/bundle_store/working.py) |
| 07 `spec_parser.bundle_store.working._copy_history` | 함수 | 확인한 세대부터 첫 세대까지 원본과 참조 자료·기록을 옮긴다. | [07-_copy_history/design.md](07-_copy_history/design.md) | [../../../../../../src/spec_parser/bundle_store/working.py](../../../../../../src/spec_parser/bundle_store/working.py) |
| 08 `spec_parser.bundle_store.working.create_working_copy` | 함수 | 보존할 묶음을 확인하고 새 작업 사본을 생성해 다시 연다. | [08-create_working_copy/design.md](08-create_working_copy/design.md) | [../../../../../../src/spec_parser/bundle_store/working.py](../../../../../../src/spec_parser/bundle_store/working.py) |
| 09 `spec_parser.bundle_store.working.read_working_copy` | 함수 | 확인한 원본에서 이어진 별도 작업 사본인지 검사한다. | [09-read_working_copy/design.md](09-read_working_copy/design.md) | [../../../../../../src/spec_parser/bundle_store/working.py](../../../../../../src/spec_parser/bundle_store/working.py) |
| 10 `spec_parser.bundle_store.working.expected_id` | 함수 | 실제 추가 게시 전에 대조할 정규 세대 ID를 계산한다. | [10-expected_id/design.md](10-expected_id/design.md) | [../../../../../../src/spec_parser/bundle_store/working.py](../../../../../../src/spec_parser/bundle_store/working.py) |
| 11 `spec_parser.bundle_store.working._lineage` | 함수 | 작업 사본의 현재 세대와 원본 세대·ID, 그 사이에 있는 직전 버전의 ID를 구한다. | [11-_lineage/design.md](11-_lineage/design.md) | [../../../../../../src/spec_parser/bundle_store/working.py](../../../../../../src/spec_parser/bundle_store/working.py) |

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../01-types/design.md](../../01-types/design.md) | 세대·자료와 오류 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../01-types/49-envelope/design.md](../../01-types/49-envelope/design.md) | 정규 세대 바이트와 이전 버전 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../03-__init__/01-read_bundle/design.md](../03-__init__/01-read_bundle/design.md) | 검증한 기준 세대 읽기 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../02-publish/01-publish_bundle/design.md](../02-publish/01-publish_bundle/design.md) | 자료 배치와 새 세대 지문 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 의존 모듈과 선언을 불러온다. 실패하면 초기화를 중단한다.
2. 아래 검증에 필요한 공개 이름을 하위 계약대로 구성한다. 직접 실행해도 사용자 작업을 시작하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 선언과 연결 | 새 프로세스에서 모듈을 읽는다. | 공개 이름이 준비되고 사용자 자료 접근과 외부 호출은 없다. | 실제 경로와 import 그래프 및 호출을 관찰한다. |
| 02 경로와 이력 | 두 세대를 가진 합성 원본과 새 작업 폴더 | 이전 세대 자료까지 동일하고 복사 후 새 변경은 작업 사본에만 남는다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 03 예상값 대조 | 동일 영역 자료를 다시 생성하는 요청 | 원본을 변경하지 않고 다음 세대 ID를 실제 저장소와 똑같이 계산한다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
