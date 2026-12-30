# correct.py 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 소스 파일
- 이름: `correct.py`
- 구현 위치: [../../../../../../src/spec_parser/review/correct.py](../../../../../../src/spec_parser/review/correct.py)
- 역할: correct 소스의 선언·import·파일 상태
- 모듈: `spec_parser.review.correct`.
- 직접 구현하는 범위: 하위 선언의 배치·import·파일 계약.
- 하위가 담당하는 범위: 아래 함수·자료형·클래스의 계약과 내부 처리.

## 범위·전제·실행 환경

[../../../../design.md](../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 지정 도구 버전을 따른다. 구현 경로는 예정 위치이며 소스·실행 검증 실적은 이 설계서에서 판정하지 않는다.

## 참조 계약

- [../../../../design.md](../../../../design.md): 전체 범위·실행 환경.
- [../../01-types/design.md](../../01-types/design.md): 자료 선언·정규 JSON·해시·불변 취급.

## 사용 조건과 보장

재검토 작업은 [../../01-types/41-resolution/design.md](../../01-types/41-resolution/design.md)의 확인 대상과 범위를 따른다.

- 사용 전 조건: 참조 모듈의 계약·선언과 적용 라이브러리를 준비한다.
- 정상 완료 시 보장: 아래 공개 선언을 한 곳에서 제공한다. import만으로 PDF·저장·API 작업을 시작하지 않는다.
- 실패 시 보장: import 실패를 전파하며 입력 원문·게시 파일·외부 API를 변경하지 않는다.
- 사용자 책임: 실제 호출·자원 정리의 담당 계약은 각 하위 설계서를 따른다.

## 공개 인터페이스

| 공개 이름 | 종류·역할 | 정의 위치·계약 | 공개 방식 |
| --- | --- | --- | --- |
| `apply_changes` | 수정·지적 처리 전체를 검증하고 메모리 후보를 만든다. | [01-apply_changes/design.md](01-apply_changes/design.md) | 직접 정의 |

## import·참조

| 가져오는 대상 | 원본·경로 | 가져오는 조건·시점 | 용도 |
| --- | --- | --- | --- |
| copy | Python 표준 라이브러리 | 항상·실행용 | 깊은 복사로 입력 보존 |
| math, re | Python 표준 라이브러리 | 항상·실행용 | 좌표와 기준 해시 검사 |
| types.UnionType, typing.Literal, TypeAliasType, Union, get_args, get_origin, get_type_hints | Python 3.12 표준 라이브러리 | 항상·실행용 | 직접 전달한 중첩 자료형과 필드 선언 대조 |
| JsonValue | [../../01-types/design.md](../../01-types/design.md) | 항상·실행용 | 열린 근거 사전의 값과 문자열 키 검사 |
| recheck_text, PageData, RegionRequest, FigureContent, TableContent, Fragment, StructureError, ReviewError | [../../01-types/design.md](../../01-types/design.md) | 항상·실행용 | 수정 대상·원문 근거 검사와 오류 변환 |
| json, hashlib, dataclasses.asdict, is_dataclass, replace | Python 표준 라이브러리 | 항상·실행용 | 해당 함수의 정규 JSON·해시·새 값 구성 |
| evaluate | `spec_parser.review.state`: [../01-state/design.md](../01-state/design.md) | 항상·실행용 | 계약·선언 또는 실제 하위 호출 |
| validate_document | `spec_parser.structure`: [../../04-structure/04-__init__/design.md](../../04-structure/04-__init__/design.md) | 항상·실행용 | 계약·선언 또는 실제 하위 호출 |
| Section, Element, Resolution, CorrectionSet, Snapshot, CorrectionError, Change, HumanDecision | `spec_parser.types`: [../../01-types/design.md](../../01-types/design.md) | 항상·실행용 | 계약·선언 또는 실제 하위 호출 |

표의 프로젝트 선언은 원본 모듈에서 같은 이름으로 가져온다. 별칭·TYPE_CHECKING 전용·함수 내부 지연 import로 순환을 숨기지 않는다. 타입 표기는 `from __future__ import annotations`로 지연 평가하되 의존 검사에는 포함한다.

## 하위 설계

| 번호·이름 | 종류 | 담당 범위 | 설계서 | 구현 위치 |
| --- | --- | --- | --- | --- |
| 01 `spec_parser.review.correct.apply_changes` | 함수 | 수정·지적 처리 전체를 검증하고 메모리 후보를 만든다. | [01-apply_changes/design.md](01-apply_changes/design.md) | [../../../../../../src/spec_parser/review/correct.py](../../../../../../src/spec_parser/review/correct.py) |

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| `spec_parser.types.Section`: [../../01-types/24-section/design.md](../../01-types/24-section/design.md) | 문서 섹션과 전체 경로 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.Element`: [../../01-types/25-element/design.md](../../01-types/25-element/design.md) | 파싱한 문단·그림·표 등 요소 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.DocumentData`: [../../01-types/27-documentdata/design.md](../../01-types/27-documentdata/design.md) | 원문 대응을 가진 파싱 문서 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.Resolution`: [../../01-types/41-resolution/design.md](../../01-types/41-resolution/design.md) | 수정 파일의 지적 처리 요청 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.CorrectionSet`: [../../01-types/42-correctionset/design.md](../../01-types/42-correctionset/design.md) | 사람이 제출하는 수정 파일 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.Snapshot`: [../../01-types/44-snapshot/design.md](../../01-types/44-snapshot/design.md) | 한 버전의 문서와 검수 근거 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `CorrectionError`: [../../01-types/54-correctionerror/design.md](../../01-types/54-correctionerror/design.md) | code·details로 전달하는 CorrectionError 예외 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.review.state.evaluate`: [../01-state/01-evaluate/design.md](../01-state/01-evaluate/design.md) | 검수 단위·기록 유효성·영향 해시·현재 상태를 계산한다. | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.review.state.evaluate`: [../01-state/01-evaluate/design.md](../01-state/01-evaluate/design.md) | 실제 호출의 반환·오류·외부 변화 대조 | 해당 대상 구현 완료·검증 통과 | 실제 대상을 연결한 검증 전 |
| `spec_parser.structure.validate_document`: [../../04-structure/04-__init__/01-validate_document/design.md](../../04-structure/04-__init__/01-validate_document/design.md) | check_document의 패키지 공개 호출 경계를 제공한다. | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.structure.validate_document`: [../../04-structure/04-__init__/01-validate_document/design.md](../../04-structure/04-__init__/01-validate_document/design.md) | 실제 호출의 반환·오류·외부 변화 대조 | 해당 대상 구현 완료·검증 통과 | 실제 대상을 연결한 검증 전 |
| `spec_parser.types.Change`: [../../01-types/40-change/design.md](../../01-types/40-change/design.md) | 사람의 변경 한 건 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.HumanDecision`: [../../01-types/36-humandecision/design.md](../../01-types/36-humandecision/design.md) | 사람의 지적 처리 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| [../../01-types/59-recheck_text/design.md](../../01-types/59-recheck_text/design.md) | 재검토의 요청자와 사유에 판독 가능한 글자가 있는지 확인 | 선언·계약 확정, 연결 검증 전 구현 준비 | 착수 전과 연결 검증 전 |
| `types.py`: [../../01-types/design.md](../../01-types/design.md) | 공통 자료형·예외 선언 및 직렬화 계산 계약 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |

구현 착수를 위해 사용 대상 전체의 구현 완료를 기다리지 않는다. 계약·선언으로 독립 구현하고 실제 연결 검증 시 필요한 구현만 준비한다. 문서 번호는 착수·호출 순서가 아니다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| FILE-01 공개·소유 | 파일 선언과 하위 설계 | 직접 선언은 직속 하위 한 곳에 대응 | AST 선언·경로·문서 목록을 대조한다. |
| FILE-02 import·부작용 | 새 프로세스에서 import | 선언 준비; PDF·결과 저장·외부 API 호출 0회 | 자원 접근 관찰과 실제 소스 import 그래프 검사 |
| FILE-03 완료 조건 | 직속 하위 결과와 파일 연결 | 모든 하위와 파일 자체 구성·연결 검증 충족 | 실적은 설계서 밖에서 확인하며 하위 내부 검증을 중복 작성하지 않는다. |
