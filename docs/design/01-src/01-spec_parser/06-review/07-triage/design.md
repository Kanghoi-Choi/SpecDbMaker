# triage.py 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 소스 파일
- 이름: `spec_parser.review.triage`의 `triage.py`
- 구현 위치: [../../../../../../src/spec_parser/review/triage.py](../../../../../../src/spec_parser/review/triage.py)
- 역할: 원문 대조에 쓰는 검토 목록을 구성한다. 기존 검수 단위와 사람의 처리 기록은 그대로 둔다.
- 직접 구현하는 범위: 표준 라이브러리와 구조·상태 계약의 연결 및 선언 등록
- 하위가 담당하는 범위: 검토 묶음과 근거 색인 선언, 소유 대상 식별, 분류, 집계와 현재 유효성 반영

## 범위·전제·실행 환경

[../../../../design.md](../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 의존성 버전을 따른다.

## 참조 계약

- [../../01-types/design.md](../../01-types/design.md)의 정규 JSON과 SHA-256 계산 규칙
- [../../04-structure/04-__init__/01-validate_document/design.md](../../04-structure/04-__init__/01-validate_document/design.md)의 구조 검증과 활성 미확정 지적 생성
- [../01-state/01-evaluate/design.md](../01-state/01-evaluate/design.md)의 검수 상태와 열린 ID 산출

## 사용 조건과 보장

- 사용 전 조건: 선택 지적에는 검증된 문서와 그 문서에서 파생한 유일한 지적 ID가 필요하다. 현재 상태는 한 버전의 스냅숏으로 계산한다.
- 정상 완료 시 보장: 같은 대상을 함께 열람하며 모든 지적의 고유 ID를 보존한다. 검수 실패도 현재 열린 ID에 들어 있으면 추적한다.
- 실패 시 보장: import 오류와 호출별 계약 오류를 전달한다. 묶음 목록 일부를 게시하지 않는다.
- 호출자 책임: 사람이 처리할 때는 개별 지적과 현재 결합 근거를 다시 확인한다. 묶음 수와 미검수 단위 수를 구분한다.

## 공개 인터페이스

| 이름 | 사용법 | 담당 설계서 |
| --- | --- | --- |
| `ReviewCase` | 같은 대상에서 함께 읽을 지적과 원문 위치 | [01-reviewcase/design.md](01-reviewcase/design.md) |
| `group_issues` | 검증된 문서에서 선택한 지적을 빠짐없이 한 번씩 묶는다. | [07-group_issues/design.md](07-group_issues/design.md) |
| `review_cases` | 현재 스냅숏의 열린 지적과 검수 실패만 모아 검토 목록을 반환한다. | [08-review_cases/design.md](08-review_cases/design.md) |

이 모듈에서 직접 가져온다. 패키지 초기화 파일과 기존 파싱·검수·수정·승인 경계의 서명은 유지한다.

## import·참조

- `__future__.annotations`로 타입 평가를 미룬다. `dataclasses.dataclass`는 자료형 생성, `collections.defaultdict`는 지역 색인과 분류, `json`과 `hashlib`는 묶음 식별에 사용한다.
- `spec_parser.types`에서 Box, DocumentData, Issue, ReviewError, Snapshot, TableContent를, `spec_parser.structure`에서 validate_document를, `spec_parser.review.state`에서 evaluate를 가져온다. 실행 시점에 다른 모듈을 추가로 불러오지 않는다.

## 초기화·진입점

모듈을 불러올 때 import와 아래 선언만 수행한다. 직접 실행 진입점과 공유 캐시가 없다. 파일·네트워크·저장소를 열지 않는다.

## 하위 설계

| 번호·이름 | 종류 | 담당 범위 | 설계서 | 구현 위치 |
| --- | --- | --- | --- | --- |
| 01 `ReviewCase` | 자료형(dataclass) | 같은 대상에서 함께 읽을 지적과 원문 위치 | [01-reviewcase/design.md](01-reviewcase/design.md) | [../../../../../../src/spec_parser/review/triage.py](../../../../../../src/spec_parser/review/triage.py) |
| 02 `_EvidenceIndex` | 자료형(dataclass) | 원문 위치와 글자별 소유 대상 및 표 셀의 조회 자료 | [02-_evidenceindex/design.md](02-_evidenceindex/design.md) | [../../../../../../src/spec_parser/review/triage.py](../../../../../../src/spec_parser/review/triage.py) |
| 03 `_index` | 함수 | 섹션·요소·표 셀에서 원문 근거를 색인한다. | [03-_index/design.md](03-_index/design.md) | [../../../../../../src/spec_parser/review/triage.py](../../../../../../src/spec_parser/review/triage.py) |
| 04 `_owners` | 함수 | 한 지적의 모든 대상이 확정된 경우에만 소유 ID 집합을 구한다. | [04-_owners/design.md](04-_owners/design.md) | [../../../../../../src/spec_parser/review/triage.py](../../../../../../src/spec_parser/review/triage.py) |
| 05 `_topic` | 함수 | 지적 코드와 미확정 필드를 검토 주제로 분류한다. | [05-_topic/design.md](05-_topic/design.md) | [../../../../../../src/spec_parser/review/triage.py](../../../../../../src/spec_parser/review/triage.py) |
| 06 `_case` | 함수 | 한 묶음의 지적과 원문 위치에 결정적인 식별자를 붙인다. | [06-_case/design.md](06-_case/design.md) | [../../../../../../src/spec_parser/review/triage.py](../../../../../../src/spec_parser/review/triage.py) |
| 07 `group_issues` | 함수 | 검증된 문서에서 선택한 지적을 빠짐없이 한 번씩 묶는다. | [07-group_issues/design.md](07-group_issues/design.md) | [../../../../../../src/spec_parser/review/triage.py](../../../../../../src/spec_parser/review/triage.py) |
| 08 `review_cases` | 함수 | 현재 스냅숏의 열린 지적과 검수 실패만 모아 검토 목록을 반환한다. | [08-review_cases/design.md](08-review_cases/design.md) | [../../../../../../src/spec_parser/review/triage.py](../../../../../../src/spec_parser/review/triage.py) |

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../01-types/design.md](../../01-types/design.md) | 정규 JSON과 SHA-256 계산 규칙 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../04-structure/04-__init__/01-validate_document/design.md](../../04-structure/04-__init__/01-validate_document/design.md) | 구조 검증과 활성 미확정 지적 생성 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../04-structure/04-__init__/01-validate_document/design.md](../../04-structure/04-__init__/01-validate_document/design.md) | 활성 지적과 저장 항목의 차집합 복원 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../01-state/01-evaluate/design.md](../01-state/01-evaluate/design.md) | 검수 상태와 열린 ID 산출 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../01-state/01-evaluate/design.md](../01-state/01-evaluate/design.md) | 사람 처리·검수 실패의 현재 유효성 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| triage-01 선언과 연결 | Python 3.12에서 모듈 import | 공개 세 대상 접근 가능, 파일 수준 실행과 순환 의존 없음 | 실제 import 및 타입·동적 경로를 포함한 의존 그래프 검사 |
| triage-02 경계 | 초기 파싱의 모든 지적이 열린 스냅숏 | 두 호출의 묶음 동일, 원문과 기록 불변 | 반환값과 호출 전후의 정규 JSON 대조 |
| triage-03 실패 전달 | 저장 기록이 모순된 스냅숏 | 무결성 오류와 원인 유지, 결과 일부 미게시 | 공개 호출의 예외·입력·외부 변경 점검 |
