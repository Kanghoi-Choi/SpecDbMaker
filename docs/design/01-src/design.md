# src 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 폴더
- 이름: `src`
- 구현 위치: [../../../src](../../../src)
- 역할: Python 소스 루트를 제공한다.
- 책임 경계: 소스의 포함 범위·담당 위치·연결만 정의한다. 실행 처리는 소유 소스 파일과 함수가 담당한다.

## 범위·전제·실행 환경

[../design.md](../design.md#범위전제실행-환경)의 범위·Python 3.12 가상환경·도구 버전을 적용한다.

## 참조 계약

- [01-spec_parser/01-types/design.md](01-spec_parser/01-types/design.md): 자료형·정규 JSON·해시.
- [01-spec_parser/02-api/design.md](01-spec_parser/02-api/design.md): 공개 호출·오류 반환 연결.

## 사용 조건과 보장

- 사용 전 조건: 소속 기능의 자료·환경 계약을 준비하고 각 함수의 입력 조건을 지킨다.
- 보장: 하나의 선언은 실제 소유 소스에서 한 번만 정의하며 소유 구조와 호출 의존 관계를 구분한다.
- 사용자 책임: 진입·호출·저장·자원 정리는 해당 소스·함수 계약을 따른다.
- 완료 조건: 모든 직속 하위의 담당 부분과 그 하위 구현·필수 검증이 끝나고 이 폴더의 구성·연결 검증을 통과해야 한다. 폴더 완료 전에도 준비된 개별 결과는 자신의 사용 조건으로 사용할 수 있다.

## 구성

```text
src/
├─ spec_parser/
```

파일 위치가 선언 소유자를 정한다. 다른 폴더의 호출·재공개·자료형 사용은 소유 관계를 변경하지 않는다.

## 공개 대상·연결 계약

| 공개·연결 대상 | 역할·사용법 | 담당 설계서 |
| --- | --- | --- |
| `spec_parser.api.parse_pdf` | parse_pdf 공개 작업의 검사·하위 호출·저장·반환을 조정한다. | [01-spec_parser/02-api/01-parse_pdf/design.md](01-spec_parser/02-api/01-parse_pdf/design.md) |
| `spec_parser.api.review_pdf` | review_pdf 공개 작업의 검사·하위 호출·저장·반환을 조정한다. | [01-spec_parser/02-api/02-review_pdf/design.md](01-spec_parser/02-api/02-review_pdf/design.md) |
| `spec_parser.api.apply_corrections` | apply_corrections 공개 작업의 검사·하위 호출·저장·반환을 조정한다. | [01-spec_parser/02-api/03-apply_corrections/design.md](01-spec_parser/02-api/03-apply_corrections/design.md) |
| `spec_parser.confirmed` | 작업 사본 준비·명시적 확인 후 반영·재개봉 결과 조회 | [01-spec_parser/08-confirmed/design.md](01-spec_parser/08-confirmed/design.md) |
| `spec_parser.review.handoff` | 저장 후 남은 검수와 별도 승인에 필요한 근거 인계 | [01-spec_parser/06-review/17-handoff/design.md](01-spec_parser/06-review/17-handoff/design.md) |
| `spec_parser.review.audit`와 `spec_parser.review.audit_view` | 현재 예외와 대조 대기, 자동 해소와 별도 표본 표시 | [01-spec_parser/06-review/design.md](01-spec_parser/06-review/design.md) |
| `spec_parser.review.targets` | 물리 표와 현재 구조의 근거를 연결해 확인할 머리글을 선별한다. | [01-spec_parser/06-review/19-targets/design.md](01-spec_parser/06-review/19-targets/design.md) |
| `spec_parser.api.approve_pdf` | approve_pdf 공개 작업의 검사·하위 호출·저장·반환을 조정한다. | [01-spec_parser/02-api/04-approve_pdf/design.md](01-spec_parser/02-api/04-approve_pdf/design.md) |

초기화·선언 연결은 [01-spec_parser/02-api/design.md](01-spec_parser/02-api/design.md)가 담당한다. 이 폴더 자체에 함수 처리 단계를 부여하지 않는다.

## 하위 설계

| 번호·이름 | 종류 | 담당 범위 | 설계서 | 구현 위치 |
| --- | --- | --- | --- | --- |
| 01 `spec_parser` | 폴더 | 공개 API·공통 자료·원문·구조·저장·검수 패키지를 연결한다. | [01-spec_parser/design.md](01-spec_parser/design.md) | [../../../src/spec_parser](../../../src/spec_parser) |

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| `types.py`: [01-spec_parser/01-types/design.md](01-spec_parser/01-types/design.md) | 공통 자료형·예외 선언 및 직렬화 계산 계약 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `api.py`: [01-spec_parser/02-api/design.md](01-spec_parser/02-api/design.md) | 파싱·검수·수정·승인 공개 함수 연결 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |

구현 착수를 위해 사용 대상 전체의 구현 완료를 기다리지 않는다. 계약·선언으로 독립 구현하고 실제 연결 검증 시 필요한 구현만 준비한다. 문서 번호는 착수·호출 순서가 아니다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| DIR-01 구성·소유 | 실제 소스 경로·직속 하위 목록 | 하위의 상위는 이 문서 하나; 경로와 선언 소유 일치 | 경로·하위 표·상위 링크 대조 |
| DIR-02 공개·연결 | 공개 함수·파일 import와 계약 | 공개 위치 일치·순환 import 및 구현 선행 조건 순환 없음 | 실행용·타입 검사·동적 사용을 포함한 소스 파일 그래프 검사 |
| DIR-03 완료 조건 | 하위 결과물·검증 기록 | 모든 직속 하위와 폴더 구성·연결이 기준 충족 | 실적은 설계서 밖에서 확인; 하위 내부 알고리즘 검증을 반복하지 않음 |
