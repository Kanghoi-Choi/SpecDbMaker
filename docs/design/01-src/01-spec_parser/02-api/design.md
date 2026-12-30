# api.py 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 소스 파일
- 이름: `api.py`
- 구현 위치: [../../../../../src/spec_parser/api.py](../../../../../src/spec_parser/api.py)
- 역할: 파싱·검수·수정·승인 공개 함수 연결
- 모듈: `spec_parser.api`.
- 직접 구현하는 범위: 하위 선언의 배치·import·파일 계약.
- 하위가 담당하는 범위: 아래 함수·자료형·클래스의 계약과 내부 처리.

## 범위·전제·실행 환경

[../../../design.md](../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 지정 도구 버전을 따른다. 구현 경로는 예정 위치이며 소스·실행 검증 실적은 이 설계서에서 판정하지 않는다.

## 참조 계약

- [../../../design.md](../../../design.md): 전체 범위·실행 환경.
- [../01-types/design.md](../01-types/design.md): 자료 선언·정규 JSON·해시·불변 취급.

- [../04-structure/06-parsers/09-resolve_profile/design.md](../04-structure/06-parsers/09-resolve_profile/design.md): structure가 재공개하는 등록 버전별 규칙·처리 범위 조회.

## 사용 조건과 보장

- 사용 전 조건: 참조 모듈의 계약·선언과 적용 라이브러리를 준비한다.
- 정상 완료 시 보장: 아래 공개 선언을 한 곳에서 제공한다. import만으로 PDF·저장·API 작업을 시작하지 않는다.
- 실패 시 보장: import 실패를 전파하며 입력 원문·게시 파일·외부 API를 변경하지 않는다.
- 사용자 책임: 실제 호출·자원 정리의 담당 계약은 각 하위 설계서를 따른다.

### 공개 오류 변환 계약

공통으로 operation은 호출 순서대로 parse/review/correct/approve다. 함수 진입 시 인자 타입·절대경로와 spec·approval의 필드 계약을 검사하며 실패는 stage=input,INVALID_INPUT이다. config의 필드와 인증 환경변수의 값 검사는 review 단계이며 실패는 REVIEW_CONFIG_ERROR다. 각 하위 호출 직전에 stage를 해당 이름으로 설정한다. no-op 반환도 해당 operation과 현재 평가 상태로 Outcome을 만들며, review의 partial은 미검수·열린 지적, parse·correct는 열린 지적 유무로 계산한다. stage=store의 STALE_SNAPSHOT은 같은 공개 코드, 다른 StoreError는 STORE_FAILED로 변환한다. SourceError는 source 단계에서 SOURCE_FAILED, assets 단계에서 ASSET_FAILED다. StructureError는 stage=input이고 code="INVALID_INPUT"이면 INVALID_INPUT, 나머지는 STRUCTURE_FAILED로 변환한다. CorrectionError는 STALE_SNAPSHOT 또는 INVALID_CORRECTION, ApprovalError는 STALE_SNAPSHOT/NOT_READY/INVALID_INPUT 또는 STRUCTURE_FAILED, ReviewError는 CONFIG이면 REVIEW_CONFIG_ERROR이고 INTEGRITY이면 STRUCTURE_FAILED다.

| 상황 | 처리·반환 |
| --- | --- |
| 잘못된 공개 인자 | INVALID_INPUT. 외부 API·결과 저장 없음 |
| 원문 전체를 열 수 없음 | SOURCE_FAILED. 결과 묶음 생성 없음 |
| 페이지·요소 일부 추출 실패 | 지적과 정상 결과를 함께 저장. partial |
| 파싱 계약 위반 | STRUCTURE_FAILED. 새 스냅숏 저장 없음 |
| 검수 설정·인증 없음 | REVIEW_CONFIG_ERROR. 외부 API 요청 없음 |
| API 시간 초과·잘못된 응답 | 해당 단위 실패 기록. 자동 재시도 없음. 정상 기록과 함께 partial |
| API 호출 수·요청 크기 상한 | 미처리 단위를 남김. 분량을 몰래 버리거나 무제한 호출하지 않음 |
| 오래된 수정·승인·저장 기준 | STALE_SNAPSHOT. 최신 결과 유지 |
| 잘못된 수정 파일·참조 | INVALID_CORRECTION. 해당 파일 전체 미반영 |
| 수정에 필요한 영역 자료 생성 실패 | ASSET_FAILED. 수정 전체 미반영 |
| 승인 조건 미충족 | NOT_READY. 기존 결과 유지 |
| 저장 권한·용량·잠금·자료 무결성 | STORE_FAILED. 새 상태를 성공으로 반환하지 않음 |
| 저장 결과 재확인 불가 | STORE_FAILED, commit_state="unknown", 스냅숏·문서·상태=null |
| 예상하지 못한 예외 | INTERNAL_ERROR. 추가 저장 없음; 저장 결과 확인은 위 계약 적용 |

## 공개 인터페이스

| 공개 이름 | 종류·역할 | 정의 위치·계약 | 공개 방식 |
| --- | --- | --- | --- |
| `parse_pdf` | parse_pdf 공개 작업의 검사·하위 호출·저장·반환을 조정한다. | [01-parse_pdf/design.md](01-parse_pdf/design.md) | 직접 정의 |
| `review_pdf` | review_pdf 공개 작업의 검사·하위 호출·저장·반환을 조정한다. | [02-review_pdf/design.md](02-review_pdf/design.md) | 직접 정의 |
| `apply_corrections` | apply_corrections 공개 작업의 검사·하위 호출·저장·반환을 조정한다. | [03-apply_corrections/design.md](03-apply_corrections/design.md) | 직접 정의 |
| `approve_pdf` | approve_pdf 공개 작업의 검사·하위 호출·저장·반환을 조정한다. | [04-approve_pdf/design.md](04-approve_pdf/design.md) | 직접 정의 |

## import·참조

| 가져오는 대상 | 원본·경로 | 가져오는 조건·시점 | 용도 |
| --- | --- | --- | --- |
| pdf_source, structure, bundle_store, review | from . import pdf_source, structure, bundle_store, review | 항상·실행용 | 공개 작업 연결 |
| pathlib.Path | Python 3.12 표준 라이브러리 | 항상·실행용 | 경로 타입·입력 검사 |
| re | Python 3.12 표준 라이브러리 | 항상·실행용 | 승인 대상 버전 ID 형식 검사 |
| decode_corrections, read_correction_bytes, render_requests | [../06-review/12-correction_io/design.md](../06-review/12-correction_io/design.md) | 항상·실행용 | 미리보기와 공유하는 수정 파일 읽기·복원·영역 선택 |
| json, dataclasses.asdict, replace | Python 3.12 표준 라이브러리 | 항상·실행용 | 검수 정책의 정규 JSON 비교·새 후보 구성 |
| DocumentSpec, Snapshot, StoredSnapshot, RegionRequest, AssetResult, Outcome, Error, ReviewConfig, ApprovalRequest, StructureError, StoreError, ReviewError, CorrectionError, ApprovalError | `spec_parser.types` [../01-types/design.md](../01-types/design.md) | 항상·실행용 | 계약·선언 또는 실제 하위 호출 |
| read_pdf, render_regions | `spec_parser.pdf_source`: [../03-pdf_source/03-__init__/design.md](../03-pdf_source/03-__init__/design.md) | 항상·실행용 | 계약·선언 또는 실제 하위 호출 |
| parse_document, resolve_profile | `spec_parser.structure`: [../04-structure/04-__init__/design.md](../04-structure/04-__init__/design.md) | 항상·실행용 | 계약·선언 또는 실제 하위 호출 |
| create_bundle, read_bundle, commit_snapshot | `spec_parser.bundle_store`: [../05-bundle_store/03-__init__/design.md](../05-bundle_store/03-__init__/design.md) | 항상·실행용 | 계약·선언 또는 실제 하위 호출 |
| state_of, inspect, correct, approve | `spec_parser.review`: [../06-review/06-__init__/design.md](../06-review/06-__init__/design.md) | 항상·실행용 | 계약·선언 또는 실제 하위 호출 |
| SourceError | `spec_parser.pdf_source.read`: [../03-pdf_source/01-read/design.md](../03-pdf_source/01-read/design.md) | 항상·실행용 | 계약·선언 또는 실제 하위 호출 |

표의 프로젝트 선언은 원본 모듈에서 같은 이름으로 가져온다. 별칭·TYPE_CHECKING 전용·함수 내부 지연 import로 순환을 숨기지 않는다. 타입 표기는 `from __future__ import annotations`로 지연 평가하되 의존 검사에는 포함한다.

## 하위 설계

| 번호·이름 | 종류 | 담당 범위 | 설계서 | 구현 위치 |
| --- | --- | --- | --- | --- |
| 01 `spec_parser.api.parse_pdf` | 함수 | parse_pdf 공개 작업의 검사·하위 호출·저장·반환을 조정한다. | [01-parse_pdf/design.md](01-parse_pdf/design.md) | [../../../../../src/spec_parser/api.py](../../../../../src/spec_parser/api.py) |
| 02 `spec_parser.api.review_pdf` | 함수 | review_pdf 공개 작업의 검사·하위 호출·저장·반환을 조정한다. | [02-review_pdf/design.md](02-review_pdf/design.md) | [../../../../../src/spec_parser/api.py](../../../../../src/spec_parser/api.py) |
| 03 `spec_parser.api.apply_corrections` | 함수 | apply_corrections 공개 작업의 검사·하위 호출·저장·반환을 조정한다. | [03-apply_corrections/design.md](03-apply_corrections/design.md) | [../../../../../src/spec_parser/api.py](../../../../../src/spec_parser/api.py) |
| 04 `spec_parser.api.approve_pdf` | 함수 | approve_pdf 공개 작업의 검사·하위 호출·저장·반환을 조정한다. | [04-approve_pdf/design.md](04-approve_pdf/design.md) | [../../../../../src/spec_parser/api.py](../../../../../src/spec_parser/api.py) |
| 05 `spec_parser.api._error_outcome` | 함수 | 공통 오류 변환 계약에 따라 실패 결과를 구성한다. | [05-_error_outcome/design.md](05-_error_outcome/design.md) | [../../../../../src/spec_parser/api.py](../../../../../src/spec_parser/api.py) |
| 06 `spec_parser.api._render_corrections` | 함수 | 후보에 필요한 PDF·PNG를 순서대로 한 번 생성하고 전체 성공을 검사한다. | [06-_render_corrections/design.md](06-_render_corrections/design.md) | [../../../../../src/spec_parser/api.py](../../../../../src/spec_parser/api.py) |
| 07 `spec_parser.api._commit_corrections` | 함수 | 새 세대가 필요한 수정만 기준 버전과 함께 저장소에 넘긴다. | [07-_commit_corrections/design.md](07-_commit_corrections/design.md) | [../../../../../src/spec_parser/api.py](../../../../../src/spec_parser/api.py) |

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| `spec_parser.types.DocumentSpec`: [../01-types/14-documentspec/design.md](../01-types/14-documentspec/design.md) | 호출자가 선언한 규격 정보 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.Snapshot`: [../01-types/44-snapshot/design.md](../01-types/44-snapshot/design.md) | 한 버전의 문서와 검수 근거 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.Outcome`: [../01-types/47-outcome/design.md](../01-types/47-outcome/design.md) | 공개 작업의 구조화된 반환값 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.pdf_source.read_pdf`: [../03-pdf_source/03-__init__/01-read_pdf/design.md](../03-pdf_source/03-__init__/01-read_pdf/design.md) | read_source의 패키지 공개 호출 경계를 제공한다. | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.pdf_source.read_pdf`: [../03-pdf_source/03-__init__/01-read_pdf/design.md](../03-pdf_source/03-__init__/01-read_pdf/design.md) | 실제 호출의 반환·오류·외부 변화 대조 | 해당 대상 구현 완료·검증 통과 | 실제 대상을 연결한 검증 전 |
| `spec_parser.structure.resolve_profile`: [../04-structure/06-parsers/09-resolve_profile/design.md](../04-structure/06-parsers/09-resolve_profile/design.md) | 입력 단계의 등록 버전·범위 조회 | 계약 확정·선언 준비 | 구현 착수 전 |
| `spec_parser.structure.parse_document`: [../04-structure/04-__init__/02-parse_document/design.md](../04-structure/04-__init__/02-parse_document/design.md) | 배치·구성·무결성 검사를 연결해 유효 문서를 반환한다. | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.structure.parse_document`: [../04-structure/04-__init__/02-parse_document/design.md](../04-structure/04-__init__/02-parse_document/design.md) | 실제 호출의 반환·오류·외부 변화 대조 | 해당 대상 구현 완료·검증 통과 | 실제 대상을 연결한 검증 전 |
| `spec_parser.pdf_source.render_regions`: [../03-pdf_source/03-__init__/02-render_regions/design.md](../03-pdf_source/03-__init__/02-render_regions/design.md) | render_assets의 패키지 공개 호출 경계를 제공한다. | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.pdf_source.render_regions`: [../03-pdf_source/03-__init__/02-render_regions/design.md](../03-pdf_source/03-__init__/02-render_regions/design.md) | 실제 호출의 반환·오류·외부 변화 대조 | 해당 대상 구현 완료·검증 통과 | 실제 대상을 연결한 검증 전 |
| `spec_parser.review.state_of`: [../06-review/06-__init__/01-state_of/design.md](../06-review/06-__init__/01-state_of/design.md) | evaluate의 패키지 공개 호출 경계를 제공한다. | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.review.state_of`: [../06-review/06-__init__/01-state_of/design.md](../06-review/06-__init__/01-state_of/design.md) | 실제 호출의 반환·오류·외부 변화 대조 | 해당 대상 구현 완료·검증 통과 | 실제 대상을 연결한 검증 전 |
| `spec_parser.bundle_store.create_bundle`: [../05-bundle_store/03-__init__/03-create_bundle/design.md](../05-bundle_store/03-__init__/03-create_bundle/design.md) | 원본 일치 여부를 확인하고 첫 저장을 연결한다. | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.bundle_store.create_bundle`: [../05-bundle_store/03-__init__/03-create_bundle/design.md](../05-bundle_store/03-__init__/03-create_bundle/design.md) | 실제 호출의 반환·오류·외부 변화 대조 | 해당 대상 구현 완료·검증 통과 | 실제 대상을 연결한 검증 전 |
| `spec_parser.types.Error`: [../01-types/46-error/design.md](../01-types/46-error/design.md) | 공개 작업 실패 정보 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `types.py`: [../01-types/design.md](../01-types/design.md) | 공통 자료형·예외 선언 및 직렬화 계산 계약 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.ReviewConfig`: [../01-types/32-reviewconfig/design.md](../01-types/32-reviewconfig/design.md) | 호출자가 지정한 AI 검수 설정 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.bundle_store.read_bundle`: [../05-bundle_store/03-__init__/01-read_bundle/design.md](../05-bundle_store/03-__init__/01-read_bundle/design.md) | load_bundle의 패키지 공개 호출 경계를 제공한다. | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.bundle_store.read_bundle`: [../05-bundle_store/03-__init__/01-read_bundle/design.md](../05-bundle_store/03-__init__/01-read_bundle/design.md) | 실제 호출의 반환·오류·외부 변화 대조 | 해당 대상 구현 완료·검증 통과 | 실제 대상을 연결한 검증 전 |
| `spec_parser.review.inspect`: [../06-review/06-__init__/02-inspect/design.md](../06-review/06-__init__/02-inspect/design.md) | inspect_units의 패키지 공개 호출 경계를 제공한다. | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.review.inspect`: [../06-review/06-__init__/02-inspect/design.md](../06-review/06-__init__/02-inspect/design.md) | 실제 호출의 반환·오류·외부 변화 대조 | 해당 대상 구현 완료·검증 통과 | 실제 대상을 연결한 검증 전 |
| `spec_parser.bundle_store.commit_snapshot`: [../05-bundle_store/03-__init__/02-commit_snapshot/design.md](../05-bundle_store/03-__init__/02-commit_snapshot/design.md) | publish_bundle의 패키지 공개 호출 경계를 제공한다. | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.bundle_store.commit_snapshot`: [../05-bundle_store/03-__init__/02-commit_snapshot/design.md](../05-bundle_store/03-__init__/02-commit_snapshot/design.md) | 실제 호출의 반환·오류·외부 변화 대조 | 해당 대상 구현 완료·검증 통과 | 실제 대상을 연결한 검증 전 |
| `spec_parser.review.correct`: [../06-review/06-__init__/03-correct/design.md](../06-review/06-__init__/03-correct/design.md) | apply_changes의 패키지 공개 호출 경계를 제공한다. | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.review.correct`: [../06-review/06-__init__/03-correct/design.md](../06-review/06-__init__/03-correct/design.md) | 실제 호출의 반환·오류·외부 변화 대조 | 해당 대상 구현 완료·검증 통과 | 실제 대상을 연결한 검증 전 |
| `spec_parser.types.ApprovalRequest`: [../01-types/43-approvalrequest/design.md](../01-types/43-approvalrequest/design.md) | 실제 사람이 전달한 승인 요청 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.review.approve`: [../06-review/06-__init__/04-approve/design.md](../06-review/06-__init__/04-approve/design.md) | approve_snapshot의 패키지 공개 호출 경계를 제공한다. | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.review.approve`: [../06-review/06-__init__/04-approve/design.md](../06-review/06-__init__/04-approve/design.md) | 실제 호출의 반환·오류·외부 변화 대조 | 해당 대상 구현 완료·검증 통과 | 실제 대상을 연결한 검증 전 |
| `spec_parser.types.ScopePolicy`: [../01-types/15-scopepolicy/design.md](../01-types/15-scopepolicy/design.md) | 규격 파싱 범위 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| [../06-review/12-correction_io/design.md](../06-review/12-correction_io/design.md) | 한 번 읽은 수정 파일 복원과 재생성 영역 선택 | 계약과 선언 준비, 실제 연결 시 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| `SourceError`: [../03-pdf_source/01-read/01-sourceerror/design.md](../03-pdf_source/01-read/01-sourceerror/design.md) | code·details로 전달하는 SourceError 예외 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `StructureError`: [../01-types/51-structureerror/design.md](../01-types/51-structureerror/design.md) | code·details로 전달하는 StructureError 예외 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `StoreError`: [../01-types/52-storeerror/design.md](../01-types/52-storeerror/design.md) | code·details로 전달하는 StoreError 예외 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `ReviewError`: [../01-types/53-reviewerror/design.md](../01-types/53-reviewerror/design.md) | code·details로 전달하는 ReviewError 예외 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `CorrectionError`: [../01-types/54-correctionerror/design.md](../01-types/54-correctionerror/design.md) | code·details로 전달하는 CorrectionError 예외 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `ApprovalError`: [../01-types/55-approvalerror/design.md](../01-types/55-approvalerror/design.md) | code·details로 전달하는 ApprovalError 예외 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |

구현 착수를 위해 사용 대상 전체의 구현 완료를 기다리지 않는다. 계약·선언으로 독립 구현하고 실제 연결 검증 시 필요한 구현만 준비한다. 문서 번호는 착수·호출 순서가 아니다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| FILE-01 공개·소유 | 파일 선언과 하위 설계 | 직접 선언은 직속 하위 한 곳에 대응 | AST 선언·경로·문서 목록을 대조한다. |
| FILE-02 import·부작용 | 새 프로세스에서 import | 선언 준비; PDF·결과 저장·외부 API 호출 0회 | 자원 접근 관찰과 실제 소스 import 그래프 검사 |
| FILE-03 완료 조건 | 직속 하위 결과와 파일 연결 | 모든 하위와 파일 자체 구성·연결 검증 충족 | 실적은 설계서 밖에서 확인하며 하위 내부 검증을 중복 작성하지 않는다. |
