# spec_parser.review.audit.ReviewAudit 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 자료형(dataclass)이다.
- 이름은 `spec_parser.review.audit.ReviewAudit`이고 구현 위치는 [../../../../../../../src/spec_parser/review/audit.py](../../../../../../../src/spec_parser/review/audit.py)이다.
- 한 판의 현재 상태와 직접 확인·검수 대기·실패·자동 해소·별도 점검 표본을 구분한다.
- Python 3.12의 dataclass 설정을 적용한다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/14-documentspec/design.md](../../../01-types/14-documentspec/design.md)에서 판본 계약을 따른다.
- [../../14-preview/01-previewstate/design.md](../../14-preview/01-previewstate/design.md)에서 현재 평가 요약 계약을 따른다.
- [../02-auditcase/design.md](../02-auditcase/design.md)에서 목록 묶음 계약을 따른다.
- [../../17-handoff/02-handoffunit/design.md](../../17-handoff/02-handoffunit/design.md)에서 검수 실패 단위 계약을 따른다.
- [../03-auditmatch/design.md](../03-auditmatch/design.md)에서 원문 대조와 자동 해소 계약을 따른다.

## 사용 조건과 보장

- 사용 전 같은 판의 문서와 기록이 들어 있는 Snapshot을 사용한다. 표본 수는 음수가 아닌 정수이고 추출 순서를 정하는 값은 부호 없는 64비트 정수다.
- 한 판의 현재 상태와 직접 확인·검수 대기·실패·자동 해소·별도 점검 표본을 구분한다.
- 검사에 실패하면 해당 오류를 전달한다. 불일치가 있는 상태에서 일부만 정상으로 보고하지 않는다.
- 실제 오류 수정과 승인에는 현재 버전을 다시 열어 확인한다. 표본은 처리의 정확성을 점검하는 별도 목록이며 자동 승인이나 정확도 추정값으로 사용하지 않는다.

## 선언·생성 설정

```python
@dataclass(frozen=True, slots=True)
class ReviewAudit:
    doc_id: str
    spec: DocumentSpec
    policy_version: str | None
    current: PreviewState
    direct: tuple[AuditCase, ...]
    waiting: tuple[AuditCase, ...]
    failures: tuple[HandoffUnit, ...]
    automatic: tuple[AuditMatch, ...]
    sample: tuple[AuditMatch, ...]
    seed: int
```

직접 상속한 필드와 별도 메서드는 없다. `init=True, repr=True, eq=True, order=False, unsafe_hash=False`를 적용한다. `frozen=True, slots=True`로 대입을 막고 `weakref_slot=False, kw_only=False, match_args=True`로 선언 순서의 위치 인자와 패턴 대응을 허용한다.

## 필드

각 행은 필수 인스턴스 필드다. 자동 생성자에 위치 또는 이름으로 전달한다. 기본값과 팩터리가 없으며 전달받은 참조를 저장한다. 모든 필드가 생성자·동등 비교·표시·자동 해시 계산에 참여하고 정렬은 제공하지 않는다.

| 필드 | 타입 | 의미·제약 |
| --- | --- | --- |
| `doc_id` | `str` | 원본 PDF의 SHA-256 |
| `spec` | `DocumentSpec` | 판본 정보 |
| `policy_version` | `str \| None` | 검수 지침 버전, 미설정이면 None |
| `current` | `PreviewState` | 현재 평가의 상태와 지문·ID 및 단위 수 |
| `direct` | `tuple[AuditCase, ...]` | 사람의 확인이 필요한 예외 묶음 |
| `waiting` | `tuple[AuditCase, ...]` | 대조를 기다리는 지적의 묶음, 지침 3·4·5 미사용 시 적용 가능 범위 |
| `failures` | `tuple[HandoffUnit, ...]` | 현재 실패한 단위와 오류 코드 |
| `automatic` | `tuple[AuditMatch, ...]` | 현재 자동 해소만 포함한 대조 결과 |
| `sample` | `tuple[AuditMatch, ...]` | 추출 순서에 따른 자동 해소 표본 |
| `seed` | `int` | 표본 재현에 사용한 정수 |

## 필드 간 제약

- 직접 확인할 지적과 대기 지적, 검수 실패 ID는 서로 겹치지 않고 합이 열린 지적 전체와 같다. 실패한 단위는 이미 미검수 단위에 들어 있다.
- 직접 확인할 지적에는 이후 파서 개선이나 새 대조 방식이 필요한 지적도 포함된다. 예상 인력이나 최종 작업량을 확정하지 않는다.
- 현재 평가에서 자동 해소한 지적은 모든 대조 결과에 걸쳐 정확히 한 번만 나타난다. 표본은 이 중에서 고른다. 활성 정책이 없거나 이전 정책이면 자동 해소와 표본은 비어 있다.

## 생성·변경 규칙

선언 순서로 할당한다. 생성자는 타입이나 필드 관계를 자동 검사하지 않는다. 이 자료를 만드는 함수가 제약을 보장한다. 같은 타입의 필드 전체로 비교하며, 내부 참조도 변경하지 않는다. 해시할 수 없는 필드가 있으면 객체를 키로 사용하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/14-documentspec/design.md](../../../01-types/14-documentspec/design.md) | 판본 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../14-preview/01-previewstate/design.md](../../14-preview/01-previewstate/design.md) | 현재 평가 요약 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../02-auditcase/design.md](../02-auditcase/design.md) | 목록 묶음 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../17-handoff/02-handoffunit/design.md](../../17-handoff/02-handoffunit/design.md) | 검수 실패 단위 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../03-auditmatch/design.md](../03-auditmatch/design.md) | 원문 대조와 자동 해소 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 미설정 | 자동 대조 후보만 있는 미검수 판 | 대기만 있고 자동 해소는 없다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 02 실패 | 검수 실패 한 건과 관련 대기 항목 | 실패·대기 각각 한 건이며 실패 자체는 미검수 한 단위에 포함 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
