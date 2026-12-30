# spec_parser.review.preflight._plan_units 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.review.preflight._plan_units`이고 구현 위치는 [../../../../../../../src/spec_parser/review/preflight.py](../../../../../../../src/spec_parser/review/preflight.py)이다.
- 재사용·호출 제한·로컬 측정 제한을 구분하면서 실제 전송할 바이트를 계산한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.
- 분해 검토에서 재사용, 실제 호출 한도와 측정 상한, 쪽별 공유 캐시를 한 번의 순회에서 함께 처리한다. 한도와 판독 순서가 실제 실행에서 달라지지 않아야 한다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/45-storedsnapshot/design.md](../../../01-types/45-storedsnapshot/design.md)에서 선택한 세대와 원문 계약을 따른다.
- [../../../01-types/32-reviewconfig/design.md](../../../01-types/32-reviewconfig/design.md)에서 설정과 전송 상한 계약을 따른다.
- [../../../01-types/33-reviewpolicy/design.md](../../../01-types/33-reviewpolicy/design.md)에서 검수 정책과 지침 계약을 따른다.
- [../../../01-types/34-unit/design.md](../../../01-types/34-unit/design.md)에서 쪽·요소·본문 지문 계약을 따른다.
- [../../02-inspect/04-_instructions/design.md](../../02-inspect/04-_instructions/design.md)에서 전송 지침 계약을 따른다.
- [../../02-inspect/06-_request_body/design.md](../../02-inspect/06-_request_body/design.md)에서 실제와 같은 요청 바이트 계약을 따른다.
- [../../01-state/02-reviewevaluation/design.md](../../01-state/02-reviewevaluation/design.md)에서 현재 단위와 성공·대조 목록 계약을 따른다.
- [../../20-protocol/01-check_request/design.md](../../20-protocol/01-check_request/design.md)에서 확인 대상별 판독 형식 계약을 따른다.
- [../01-plannedunit/design.md](../01-plannedunit/design.md)에서 출력 단위 계약을 따른다.
- [../../02-inspect/07-_scope_keys/design.md](../../02-inspect/07-_scope_keys/design.md)에서 검수 범위와 확인 목록 지문 계약을 따른다.

## 사용 조건과 보장

- 사용 전 무결성을 확인한 현재 저장본과 선택한 제공자의 실행 설정을 준비한다. 호출 중 설정이나 저장 자료를 직접 변경하지 않는다.
- 원래 검수 순서에서 모든 단위의 측정값을 가진 튜플이다.
- 잘못된 설정은 CONFIG, 손상된 문서는 INTEGRITY로 ReviewError를 발생시킨다. 개별 렌더·크기 실패만 단위별 결과에 남기며 계약 밖의 예외는 전파한다.
- 같은 원본·버전·설정·렌더 환경에서 해석한다. 예상량은 사용 허가나 실제 과금 내역으로 쓸 수 없다. 원문 전송 허용 여부와 비용은 호출자가 확인한다.

## 호출 정의

```python
def _plan_units(
    base: StoredSnapshot, config: ReviewConfig, policy: ReviewPolicy, policy_hash: str,
    context: ReviewEvaluation, max_units: int | None,
) -> tuple[PlannedUnit, ...]:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `base` | `StoredSnapshot` | 위치 또는 이름 | 원문과 검수 세대 |
| `config` | `ReviewConfig` | 위치 또는 이름 | 실행 한도와 설정 |
| `policy` | `ReviewPolicy` | 위치 또는 이름 | 확인한 검수 정책 |
| `policy_hash` | `str` | 위치 또는 이름 | 현재 선택한 정책 지문 |
| `context` | `ReviewEvaluation` | 위치 또는 이름 | 해당 정책의 평가 |
| `max_units` | `int \| None` | 위치 또는 이름 | 요청을 구성해 볼 미검수 단위 개수의 제한 또는 None |

## 반환값

반환 타입은 `tuple[PlannedUnit, ...]`이다. 원래 검수 순서에서 모든 단위의 측정값을 가진 튜플이다.

## 상태·외부 변화

입력과 저장본을 바꾸지 않는다. 원문과 임시 요청은 호출 중 메모리에서만 다룬다. 지정한 인증 환경 변수를 조회하지 않고 외부 전송·프로세스 실행·파일 쓰기를 하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/45-storedsnapshot/design.md](../../../01-types/45-storedsnapshot/design.md) | 선택한 세대와 원문 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/32-reviewconfig/design.md](../../../01-types/32-reviewconfig/design.md) | 설정과 전송 상한 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/33-reviewpolicy/design.md](../../../01-types/33-reviewpolicy/design.md) | 검수 정책과 지침 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/34-unit/design.md](../../../01-types/34-unit/design.md) | 쪽·요소·본문 지문 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../02-inspect/04-_instructions/design.md](../../02-inspect/04-_instructions/design.md) | 전송 지침 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../02-inspect/06-_request_body/design.md](../../02-inspect/06-_request_body/design.md) | 실제와 같은 요청 바이트 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../01-state/02-reviewevaluation/design.md](../../01-state/02-reviewevaluation/design.md) | 현재 단위와 성공·대조 목록 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../20-protocol/01-check_request/design.md](../../20-protocol/01-check_request/design.md) | 확인 대상별 판독 형식 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../01-plannedunit/design.md](../01-plannedunit/design.md) | 출력 단위 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../02-inspect/07-_scope_keys/design.md](../../02-inspect/07-_scope_keys/design.md) | 검수 범위와 확인 목록 지문 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 단위와 정책·근거의 지문을 먼저 확인한다. 검수 범위 안의 미검수 단위만 쪽별 사용 횟수를 센다. 범위 밖은 outside, 선택한 기존 성공은 reused로 두고 두 경우 모두 측정 횟수와 호출을 사용하지 않는다. 실제 검수와 같은 지침을 한 번만 준비한다.
2. 미검수 단위 중 전송 준비가 끝난 요청이 호출 한도에 닿으면 limit, 그 전에 측정 상한에 닿으면 unmeasured다. 상한 뒤에도 기존 성공은 계속 reused다. 어느 경우에도 추가 이미지를 만들지 않는다.
3. 측정할 때만 원문 이미지와 확인 목록을 포함하는 실제 요청 본문을 구성한다. 렌더에 실패하거나 크기가 초과해도 측정은 한 번 사용하고 호출은 차감하지 않는다. 본문 바이트와 페이지를 유지하지 않고 크기와 SHA-256만 기록한다.
4. 전송 가능 여부와 관계없이 원래 단위 종류·쪽·요소 수와 배정된 판독 코드별 수, 연결 지적 수를 남긴다. 캐시는 해당 계산에서만 사용한다. 범위 안이면 계산한 선택 지문을 남긴다.
5. 단위 자료의 `sections`에서 절 제목 기준 위치인 `anchor.page`를 읽고 중복을 없애 오름차순으로 기록한다. 측정하지 않는 단위에도 적용하며 절 제목 문자열이나 본문을 결과에 담지 않는다. 별도 원문 조회나 추가 이미지 생성 없이 같은 단위의 속성만 사용한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 성공 건너뛰기 | 앞·중간·뒤에 재사용할 기록, max_calls=1 | 새 요청 1건만 준비하고 모든 재사용을 표시한다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 02 실패와 한도 | 렌더 실패·초과·정상 순서, 측정 상한 2 | 세 번째 요청은 미측정이며 호출 한도가 남는다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 03 전송 대조 | 동일 자료로 실행 직전 전달 바이트 기록 | 본문 SHA-256·크기·순서가 일치한다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 04 절 범위 | 쪽·병합·경계와 미측정·범위 밖의 단위 | 각 단위에 실제로 든 절의 기준 쪽만 기록한다. 요청 바이트와 선택은 보존한다. | 격리한 자료의 요청과 대조한다. |
