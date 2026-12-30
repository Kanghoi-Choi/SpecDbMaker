# spec_parser.review.correction_io 설계

상위 [../design.md](../design.md)

## 요약

- 종류: 소스 파일
- 이름: `spec_parser.review.correction_io`
- 구현 위치: [../../../../../../src/spec_parser/review/correction_io.py](../../../../../../src/spec_parser/review/correction_io.py)
- 역할: 수정안 JSON 복원과 재생성할 영역 선택
- 직접 구현하는 범위: import와 선언 배치
- 하위가 담당하는 범위: 파일 읽기, 엄격한 JSON 복원, 자료 재생성 요청 선택

## 범위·전제·실행 환경

Python 3.12 가상환경에서 사용한다. 호출자가 제공한 바이트만 복원한다. 파일을 여는 함수와 후보에서 요청을 고르는 함수를 독립적으로 호출할 수 있다.

## 참조 계약

- [../../01-types/42-correctionset/design.md](../../01-types/42-correctionset/design.md) · 수정 파일과 중첩 값의 제약
- [../../01-types/design.md](../../01-types/design.md) · 변경·요소·영역·스냅숏과 오류의 선언

## 사용 조건과 보장

- 사용 전 조건: 타입 선언을 준비하고 경로 또는 바이트와 해당 함수의 필수 인자를 제공한다.
- 정상 완료 시 보장: 수정안 복원 및 영역 선택을 같은 규칙으로 수행한다. 문서의 유효성은 후보 계산에서 확인한다.
- 실패 시 보장: 읽기·복원 실패는 공개 경계에서 `CorrectionError`의 `INVALID_CORRECTION`과 `path=corrections`, `reason=SCHEMA`로 전달한다. 파일·저장본은 그대로다.
- 사용자 책임: 문서 버전과 변경 의미를 검사한 뒤에만 재생성 요청을 선택한다.

## 공개 인터페이스

| 공개 이름 | 종류·역할 | 정의 위치·계약 | 공개 방식 |
| --- | --- | --- | --- |
| `read_correction_bytes` | 함수 · 지정한 수정 파일을 한 번 읽는다. | [01-read_correction_bytes/design.md](01-read_correction_bytes/design.md) | 모듈에서 직접 정의 |
| `decode_corrections` | 함수 · 파일 전체를 엄격하게 복원한다. | [05-decode_corrections/design.md](05-decode_corrections/design.md) | 모듈에서 직접 정의 |
| `render_requests` | 함수 · 재생성할 영역을 후보 순서로 고른다. | [06-render_requests/design.md](06-render_requests/design.md) | 모듈에서 직접 정의 |

## import·참조

```python
from __future__ import annotations

import json
from dataclasses import is_dataclass
from pathlib import Path
from types import UnionType
from typing import Literal, TypeAliasType, Union, get_args, get_origin, get_type_hints

from spec_parser.types import (
    Change, CorrectionError, CorrectionSet, Element, FigureContent, PageData, RegionRequest,
    Section, Snapshot, TableContent, TextContent,
)
```

모두 모듈을 읽을 때 사용한다. annotations로 타입 표기의 평가를 늦춘다. 표준 라이브러리로 파일·JSON과 선언 타입을 확인한다. 프로젝트 자료형은 중첩 객체 생성, 영역 비교, 수정 오류 전달에 사용한다.

## 초기화·진입점

의존 선언을 불러오고 위 공개 선언과 내부 도우미를 정의한다. 가져오기 실패는 호출자에게 전파한다. 명령줄 진입점과 자동 실행은 없다.

## 상태·외부 변화

경로를 읽는 동안만 파일을 연다. 선언 캐시는 한 번의 복원에만 사용한다. 렌더러·저장 작업을 호출하지 않는다.

## 외부 형식

UTF-8 JSON 객체 한 개에 `schema_version`, `expected_snapshot_id`, `actor`, `changes`, `resolutions`를 전부 제공한다. 모든 깊이에서 중복 키·비유한 수·잘못된 유니코드를 거절한다. 배열·객체, 논리형·정수를 구분한다.

## 하위 설계

| 번호·이름 | 종류 | 담당 범위 | 설계서 | 구현 위치 |
| --- | --- | --- | --- | --- |
| 01 `read_correction_bytes` | 함수 | 지정한 수정 파일을 한 번 읽는다. | [01-read_correction_bytes/design.md](01-read_correction_bytes/design.md) | [../../../../../../src/spec_parser/review/correction_io.py](../../../../../../src/spec_parser/review/correction_io.py) |
| 02 `_object` | 함수 | 중복 키를 허용하지 않는 JSON 객체를 구성한다. | [02-_object/design.md](02-_object/design.md) | [../../../../../../src/spec_parser/review/correction_io.py](../../../../../../src/spec_parser/review/correction_io.py) |
| 03 `_field_type` | 함수 | 변경 또는 요소의 판별 필드로 중첩 선언을 선택한다. | [03-_field_type/design.md](03-_field_type/design.md) | [../../../../../../src/spec_parser/review/correction_io.py](../../../../../../src/spec_parser/review/correction_io.py) |
| 04 `_restore` | 함수 | 선언에 맞춘 한 값의 전체 하위 트리를 복원한다. | [04-_restore/design.md](04-_restore/design.md) | [../../../../../../src/spec_parser/review/correction_io.py](../../../../../../src/spec_parser/review/correction_io.py) |
| 05 `decode_corrections` | 함수 | 파일 전체를 엄격하게 복원한다. | [05-decode_corrections/design.md](05-decode_corrections/design.md) | [../../../../../../src/spec_parser/review/correction_io.py](../../../../../../src/spec_parser/review/correction_io.py) |
| 06 `render_requests` | 함수 | 재생성할 영역을 후보 순서로 고른다. | [06-render_requests/design.md](06-render_requests/design.md) | [../../../../../../src/spec_parser/review/correction_io.py](../../../../../../src/spec_parser/review/correction_io.py) |

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../01-types/42-correctionset/design.md](../../01-types/42-correctionset/design.md) | 수정 파일과 중첩 값의 제약 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../01-types/design.md](../../01-types/design.md) | 변경·요소·영역·스냅숏과 오류의 선언 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| correction_io-1 공유 | 같은 기준본과 수정 바이트 | 미리보기·반영에서 복원 값과 예정 영역 순서가 같다. | 두 경로의 후보와 렌더러 인자를 대조한다. |
| correction_io-2 복원 실패 | 중복 필드 또는 읽기 실패 | 후보 계산과 렌더링 전에 종료한다. | 호출 단계와 예외·저장 횟수를 확인한다. |
