# inspect.py 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 소스 파일
- 이름: `inspect.py`
- 구현 위치: [../../../../../../src/spec_parser/review/inspect.py](../../../../../../src/spec_parser/review/inspect.py)
- 역할: inspect 소스의 선언·import·파일 상태
- 모듈: `spec_parser.review.inspect`.
- 직접 구현하는 범위: 하위 선언의 배치·import·파일 계약.
- 하위가 담당하는 범위: 아래 함수·자료형·클래스의 계약과 내부 처리.

## 범위·전제·실행 환경

[../../../../design.md](../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 지정 도구 버전을 따른다. 구현 경로는 예정 위치이며 소스·실행 검증 실적은 이 설계서에서 판정하지 않는다.

## 참조 계약

- [../../../../design.md](../../../../design.md): 전체 범위·실행 환경.
- [../../01-types/design.md](../../01-types/design.md): 자료 선언·정규 JSON·해시·불변 취급.

## 사용 조건과 보장

- 사용 전 조건: 참조 모듈의 계약·선언과 적용 라이브러리를 준비한다.
- 정상 완료 시 보장: 아래 공개 선언을 한 곳에서 제공한다. import만으로 PDF·저장·API 작업을 시작하지 않는다.
- 실패 시 보장: import 실패를 전파하며 입력 원문·게시 파일·외부 API를 변경하지 않는다.
- 사용자 책임: 실제 호출·자원 정리의 담당 계약은 각 하위 설계서를 따른다.

## 공개 인터페이스

| 공개 이름 | 종류·역할 | 정의 위치·계약 | 공개 방식 |
| --- | --- | --- | --- |
| `inspect_units` | 검수 단위를 원문 이미지와 API로 대조하여 지적과 확인 근거를 반환한다. | [01-inspect_units/design.md](01-inspect_units/design.md) | 직접 정의 |

## import·참조

| 가져오는 대상 | 원본·경로 | 가져오는 조건·시점 | 용도 |
| --- | --- | --- | --- |
| subprocess, sys, time, os, base64, urllib.parse.urlsplit, math | Python 표준 라이브러리 | 항상·실행용 | 검수 프로세스·파이프·설정 검사 |
| copy, collections.Counter, json, hashlib, dataclasses.asdict, replace | Python 표준 라이브러리 | 항상·실행용 | 정책 복사, 페이지 재사용, 정규 JSON·해시·후보 생성 |
| SourceError | [../../03-pdf_source/01-read/01-sourceerror/design.md](../../03-pdf_source/01-read/01-sourceerror/design.md) | 항상·실행용 | 페이지 생성 실패를 검수 단위에 기록 |
| render_regions | `spec_parser.pdf_source`: [../../03-pdf_source/03-__init__/design.md](../../03-pdf_source/03-__init__/design.md) | 항상·실행용 | 계약·선언 또는 실제 하위 호출 |
| spec_parser.review.http_worker | `spec_parser.review.http_worker`: [../05-http_worker/design.md](../05-http_worker/design.md) | -m 프로세스 실행; 직접 import하지 않음 | 계약·선언 또는 실제 하위 호출 |
| ReviewEvaluation, evaluate, explain | `spec_parser.review.state`: [../01-state/design.md](../01-state/design.md) | 항상·실행용 | 계약·선언 또는 실제 하위 호출 |
| check_request, decode_findings, validate_checks | [../20-protocol/design.md](../20-protocol/design.md) | 항상·실행용 | 확인 요청과 응답 지적·추가 근거 검사 |
| DocumentData, JsonValue, PageData, RegionRequest, ReviewConfig, ReviewDelta, ReviewError, ReviewPolicy, ReviewRecord, Snapshot, Unit | `spec_parser.types`: [../../01-types/design.md](../../01-types/design.md) | 항상·실행용 | 입력·페이지 요청·검수 정책·지적과 증분 |

표의 프로젝트 선언은 원본 모듈에서 같은 이름으로 가져온다. 별칭·TYPE_CHECKING 전용·함수 내부 지연 import로 순환을 숨기지 않는다. 타입 표기는 `from __future__ import annotations`로 지연 평가하되 의존 검사에는 포함한다.

## 하위 설계

| 번호·이름 | 종류 | 담당 범위 | 설계서 | 구현 위치 |
| --- | --- | --- | --- | --- |
| 01 `spec_parser.review.inspect.inspect_units` | 함수 | 검수 단위를 원문 이미지와 API로 대조하여 지적과 확인 근거를 반환한다. | [01-inspect_units/design.md](01-inspect_units/design.md) | [../../../../../../src/spec_parser/review/inspect.py](../../../../../../src/spec_parser/review/inspect.py) |
| 02 `spec_parser.review.inspect._review_options` | 함수 | 공급자에게 전달할 모델 옵션의 재귀 구조와 실제 인증 값의 혼입을 검사한다. | [02-_review_options/design.md](02-_review_options/design.md) | [../../../../../../src/spec_parser/review/inspect.py](../../../../../../src/spec_parser/review/inspect.py) |
| 03 `spec_parser.review.inspect._request_policy` | 함수 | 실제 검수와 로컬 전송 예측에 같은 설정·원문·정책 검사를 적용한다. | [03-_request_policy/design.md](03-_request_policy/design.md) | [../../../../../../src/spec_parser/review/inspect.py](../../../../../../src/spec_parser/review/inspect.py) |
| 04 `spec_parser.review.inspect._instructions` | 함수 | 실제 검수와 로컬 예측에 사용할 지침 문구를 같은 순서로 만든다. | [04-_instructions/design.md](04-_instructions/design.md) | [../../../../../../src/spec_parser/review/inspect.py](../../../../../../src/spec_parser/review/inspect.py) |
| 05 `spec_parser.review.inspect._page_image` | 함수 | 공통 페이지 렌더러의 결과가 요청과 일치할 때만 검수용 PNG의 Base64 표기를 준비한다. | [05-_page_image/design.md](05-_page_image/design.md) | [../../../../../../src/spec_parser/review/inspect.py](../../../../../../src/spec_parser/review/inspect.py) |
| 06 `spec_parser.review.inspect._request_body` | 함수 | 현재 단위에 필요한 원문·검수 자료·지침을 실제 HTTP 요청 본문과 같은 바이트로 직렬화한다. | [06-_request_body/design.md](06-_request_body/design.md) | [../../../../../../src/spec_parser/review/inspect.py](../../../../../../src/spec_parser/review/inspect.py) |
| 07 `spec_parser.review.inspect._scope_keys` | 함수 | 선택한 단위마다 현재 자료·정책·대조 근거의 지문을 검사해 이번 검수 범위를 확정한다. | [07-_scope_keys/design.md](07-_scope_keys/design.md) | [../../../../../../src/spec_parser/review/inspect.py](../../../../../../src/spec_parser/review/inspect.py) |

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| `spec_parser.types.Fragment`: [../../01-types/16-fragment/design.md](../../01-types/16-fragment/design.md) | 출력과 연결하는 원문 조각 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.ReviewConfig`: [../../01-types/32-reviewconfig/design.md](../../01-types/32-reviewconfig/design.md) | 호출자가 지정한 AI 검수 설정 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.Unit`: [../../01-types/34-unit/design.md](../../01-types/34-unit/design.md) | 원문과 결과를 대조할 단위 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.ReviewDelta`: [../../01-types/38-reviewdelta/design.md](../../01-types/38-reviewdelta/design.md) | 문서를 변경하지 않은 검수 증분 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.Snapshot`: [../../01-types/44-snapshot/design.md](../../01-types/44-snapshot/design.md) | 한 버전의 문서와 검수 근거 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `ReviewError`: [../../01-types/53-reviewerror/design.md](../../01-types/53-reviewerror/design.md) | code·details로 전달하는 ReviewError 예외 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.review.state.evaluate`: [../01-state/01-evaluate/design.md](../01-state/01-evaluate/design.md) | 검수 단위·기록 유효성·영향 해시·현재 상태를 계산한다. | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.review.state.evaluate`: [../01-state/01-evaluate/design.md](../01-state/01-evaluate/design.md) | 실제 호출의 반환·오류·외부 변화 대조 | 해당 대상 구현 완료·검증 통과 | 실제 대상을 연결한 검증 전 |
| `spec_parser.pdf_source.render_regions`: [../../03-pdf_source/03-__init__/02-render_regions/design.md](../../03-pdf_source/03-__init__/02-render_regions/design.md) | render_assets의 패키지 공개 호출 경계를 제공한다. | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.pdf_source.render_regions`: [../../03-pdf_source/03-__init__/02-render_regions/design.md](../../03-pdf_source/03-__init__/02-render_regions/design.md) | 실제 호출의 반환·오류·외부 변화 대조 | 해당 대상 구현 완료·검증 통과 | 실제 대상을 연결한 검증 전 |
| `http_worker.py`: [../05-http_worker/design.md](../05-http_worker/design.md) | http_worker 소스의 선언·import·파일 상태 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `http_worker.py`: [../05-http_worker/design.md](../05-http_worker/design.md) | 실제 호출의 반환·오류·외부 변화 대조 | 해당 대상 구현 완료·검증 통과 | 실제 대상을 연결한 검증 전 |
| `spec_parser.types.ReviewPolicy`: [../../01-types/33-reviewpolicy/design.md](../../01-types/33-reviewpolicy/design.md) | 재사용을 판정하는 검수 정책 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.ReviewRecord`: [../../01-types/35-reviewrecord/design.md](../../01-types/35-reviewrecord/design.md) | 검수 한 번의 근거 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `types.py`: [../../01-types/design.md](../../01-types/design.md) | 공통 자료형·예외 선언 및 직렬화 계산 계약 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| [../01-state/03-explain/design.md](../01-state/03-explain/design.md) | 현재 상태와 같은 확인 목록 | 사용할 계약 확정 및 선언 준비, 연결 시 해당 구현 검증 | 구현 착수 전과 연결 검증 전 |
| [../20-protocol/design.md](../20-protocol/design.md) | 확인 요청과 응답 지적·추가 근거 검사 | 사용할 계약 확정 및 선언 준비, 연결 시 해당 구현 검증 | 구현 착수 전과 연결 검증 전 |

구현 착수를 위해 사용 대상 전체의 구현 완료를 기다리지 않는다. 계약·선언으로 독립 구현하고 실제 연결 검증 시 필요한 구현만 준비한다. 문서 번호는 착수·호출 순서가 아니다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| FILE-01 공개·소유 | 파일 선언과 하위 설계 | 직접 선언은 직속 하위 한 곳에 대응 | AST 선언·경로·문서 목록을 대조한다. |
| FILE-02 import·부작용 | 새 프로세스에서 import | 선언 준비; PDF·결과 저장·외부 API 호출 0회 | 자원 접근 관찰과 실제 소스 import 그래프 검사 |
| FILE-03 완료 조건 | 직속 하위 결과와 파일 연결 | 모든 하위와 파일 자체 구성·연결 검증 충족 | 실적은 설계서 밖에서 확인하며 하위 내부 검증을 중복 작성하지 않는다. |
