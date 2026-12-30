# spec_parser.review.audit.AuditCase 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 자료형(dataclass)이다.
- 이름은 `spec_parser.review.audit.AuditCase`이고 구현 위치는 [../../../../../../../src/spec_parser/review/audit.py](../../../../../../../src/spec_parser/review/audit.py)이다.
- 함께 대조할 위치와 그 위치에 있는 지적별 사유를 연결한다.
- Python 3.12의 dataclass 설정을 적용한다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../07-triage/01-reviewcase/design.md](../../07-triage/01-reviewcase/design.md)에서 지적별 소유 대상과 위치 계약을 따른다.
- [../01-auditissue/design.md](../01-auditissue/design.md)에서 개별 근거 계약을 따른다.

## 사용 조건과 보장

- 사용 전 같은 판의 문서와 기록이 들어 있는 Snapshot을 사용한다. 표본 수는 음수가 아닌 정수이고 추출 순서를 정하는 값은 부호 없는 64비트 정수다.
- 함께 대조할 위치와 그 위치에 있는 지적별 사유를 연결한다.
- 검사에 실패하면 해당 오류를 전달한다. 불일치가 있는 상태에서 일부만 정상으로 보고하지 않는다.
- 실제 오류 수정과 승인에는 현재 버전을 다시 열어 확인한다. 표본은 처리의 정확성을 점검하는 별도 목록이며 자동 승인이나 정확도 추정값으로 사용하지 않는다.

## 선언·생성 설정

```python
@dataclass(frozen=True, slots=True)
class AuditCase:
    case: ReviewCase
    issues: tuple[AuditIssue, ...]
```

직접 상속한 필드와 별도 메서드는 없다. `init=True, repr=True, eq=True, order=False, unsafe_hash=False`를 적용한다. `frozen=True, slots=True`로 대입을 막고 `weakref_slot=False, kw_only=False, match_args=True`로 선언 순서의 위치 인자와 패턴 대응을 허용한다.

## 필드

각 행은 필수 인스턴스 필드다. 자동 생성자에 위치 또는 이름으로 전달한다. 기본값과 팩터리가 없으며 전달받은 참조를 저장한다. 모든 필드가 생성자·동등 비교·표시·자동 해시 계산에 참여하고 정렬은 제공하지 않는다.

| 필드 | 타입 | 의미·제약 |
| --- | --- | --- |
| `case` | `ReviewCase` | 현재 목록에서 묶은 소유 대상과 원문 위치 |
| `issues` | `tuple[AuditIssue, ...]` | 원래 지적과 각 사유 |

## 필드 간 제약

- 묶음의 ID 순서대로 전체 지적을 한 번씩 갖는다. 같은 대상에서도 다른 목록에 속하는 지적은 별도로 묶는다.

## 생성·변경 규칙

선언 순서로 할당한다. 생성자는 타입이나 필드 관계를 자동 검사하지 않는다. 이 자료를 만드는 함수가 제약을 보장한다. 같은 타입의 필드 전체로 비교하며, 내부 참조도 변경하지 않는다. 해시할 수 없는 필드가 있으면 객체를 키로 사용하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../07-triage/01-reviewcase/design.md](../../07-triage/01-reviewcase/design.md) | 지적별 소유 대상과 위치 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../01-auditissue/design.md](../01-auditissue/design.md) | 개별 근거 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 위치 | 같은 원문에 직접 확인할 지적 둘 | 한 묶음과 지적 두 개 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
