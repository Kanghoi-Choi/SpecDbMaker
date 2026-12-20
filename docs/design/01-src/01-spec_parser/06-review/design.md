# review 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 폴더
- 이름: `review`
- 구현 위치: [../../../../../src/spec_parser/review](../../../../../src/spec_parser/review)
- 역할: 검수 근거·사람 수정·승인 상태 계산과 열린 지적의 검토 목록 구성
- 책임 경계: 소스의 포함 범위·담당 위치·연결만 정의한다. 실행 처리는 소유 소스 파일과 함수가 담당한다.

## 범위·전제·실행 환경

[../../../design.md](../../../design.md#범위전제실행-환경)의 범위·Python 3.12 가상환경·도구 버전을 적용한다.

## 참조 계약

- [../01-types/design.md](../01-types/design.md): 자료형·정규 JSON·해시.
- [../02-api/design.md](../02-api/design.md): 공개 호출·오류 반환 연결.

## 사용 조건과 보장

- 사용 전 조건: 소속 기능의 자료·환경 계약을 준비하고 각 함수의 입력 조건을 지킨다.
- 보장: 하나의 선언은 실제 소유 소스에서 한 번만 정의하며 소유 구조와 호출 의존 관계를 구분한다.
- 사용자 책임: 진입·호출·저장·자원 정리는 해당 소스·함수 계약을 따른다.
- 완료 조건: 모든 직속 하위의 담당 부분과 그 하위 구현·필수 검증이 끝나고 이 폴더의 구성·연결 검증을 통과해야 한다. 폴더 완료 전에도 준비된 개별 결과는 자신의 사용 조건으로 사용할 수 있다.

## 구성

```text
review/
├─ state.py
├─ inspect.py
├─ correct.py
├─ approve.py
├─ http_worker.py
├─ __init__.py
└─ triage.py
```

파일 위치가 선언 소유자를 정한다. 다른 폴더의 호출·재공개·자료형 사용은 소유 관계를 변경하지 않는다.

## 공개 대상·연결 계약

| 공개·연결 대상 | 역할·사용법 | 담당 설계서 |
| --- | --- | --- |
| `spec_parser.review.state_of` | evaluate의 패키지 공개 호출 경계를 제공한다. | [06-__init__/01-state_of/design.md](06-__init__/01-state_of/design.md) |
| `spec_parser.review.inspect` | inspect_units의 패키지 공개 호출 경계를 제공한다. | [06-__init__/02-inspect/design.md](06-__init__/02-inspect/design.md) |
| `spec_parser.review.correct` | apply_changes의 패키지 공개 호출 경계를 제공한다. | [06-__init__/03-correct/design.md](06-__init__/03-correct/design.md) |
| `spec_parser.review.approve` | approve_snapshot의 패키지 공개 호출 경계를 제공한다. | [06-__init__/04-approve/design.md](06-__init__/04-approve/design.md) |
| `spec_parser.review.triage` | `review_cases`로 현재 열린 항목을, `group_issues`로 선택 지적을 `ReviewCase` 단위로 읽는다. | [07-triage/design.md](07-triage/design.md) |

초기화·선언 연결은 [06-__init__/design.md](06-__init__/design.md)가 담당한다. 이 폴더 자체에 함수 처리 단계를 부여하지 않는다.

## 하위 설계

| 번호·이름 | 종류 | 담당 범위 | 설계서 | 구현 위치 |
| --- | --- | --- | --- | --- |
| 01 `state.py` | 소스 파일 | state 소스의 선언·import·파일 상태 | [01-state/design.md](01-state/design.md) | [../../../../../src/spec_parser/review/state.py](../../../../../src/spec_parser/review/state.py) |
| 02 `inspect.py` | 소스 파일 | inspect 소스의 선언·import·파일 상태 | [02-inspect/design.md](02-inspect/design.md) | [../../../../../src/spec_parser/review/inspect.py](../../../../../src/spec_parser/review/inspect.py) |
| 03 `correct.py` | 소스 파일 | correct 소스의 선언·import·파일 상태 | [03-correct/design.md](03-correct/design.md) | [../../../../../src/spec_parser/review/correct.py](../../../../../src/spec_parser/review/correct.py) |
| 04 `approve.py` | 소스 파일 | approve 소스의 선언·import·파일 상태 | [04-approve/design.md](04-approve/design.md) | [../../../../../src/spec_parser/review/approve.py](../../../../../src/spec_parser/review/approve.py) |
| 05 `http_worker.py` | 소스 파일 | http_worker 소스의 선언·import·파일 상태 | [05-http_worker/design.md](05-http_worker/design.md) | [../../../../../src/spec_parser/review/http_worker.py](../../../../../src/spec_parser/review/http_worker.py) |
| 06 `__init__.py` | 소스 파일 | __init__ 소스의 선언·import·파일 상태 | [06-__init__/design.md](06-__init__/design.md) | [../../../../../src/spec_parser/review/__init__.py](../../../../../src/spec_parser/review/__init__.py) |
| 07 `triage.py` | 소스 파일 | 원문 근거별 검토 목록의 선언과 연결 | [07-triage/design.md](07-triage/design.md) | [../../../../../src/spec_parser/review/triage.py](../../../../../src/spec_parser/review/triage.py) |

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| `types.py`: [../01-types/design.md](../01-types/design.md) | 공통 자료형·예외 선언 및 직렬화 계산 계약 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `__init__.py`: [06-__init__/design.md](06-__init__/design.md) | __init__ 소스의 선언·import·파일 상태 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |

구현 착수를 위해 사용 대상 전체의 구현 완료를 기다리지 않는다. 계약·선언으로 독립 구현하고 실제 연결 검증 시 필요한 구현만 준비한다. 문서 번호는 착수·호출 순서가 아니다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| DIR-01 구성·소유 | 실제 소스 경로·직속 하위 목록 | 하위의 상위는 이 문서 하나; 경로와 선언 소유 일치 | 경로·하위 표·상위 링크 대조 |
| DIR-02 공개·연결 | 공개 함수·파일 import와 계약 | 공개 위치 일치·순환 import 및 구현 선행 조건 순환 없음 | 실행용·타입 검사·동적 사용을 포함한 소스 파일 그래프 검사 |
| DIR-03 완료 조건 | 하위 결과물·검증 기록 | 모든 직속 하위와 폴더 구성·연결이 기준 충족 | 실적은 설계서 밖에서 확인; 하위 내부 알고리즘 검증을 반복하지 않음 |
