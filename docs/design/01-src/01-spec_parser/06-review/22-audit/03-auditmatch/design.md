# spec_parser.review.audit.AuditMatch 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 자료형(dataclass)이다.
- 이름은 `spec_parser.review.audit.AuditMatch`이고 구현 위치는 [../../../../../../../src/spec_parser/review/audit.py](../../../../../../../src/spec_parser/review/audit.py)이다.
- 자동으로 해소된 지적을 같은 대조 대상별로 모은다.
- Python 3.12의 dataclass 설정을 적용한다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../21-automatic/01-checkresult/design.md](../../21-automatic/01-checkresult/design.md)에서 모든 연관 원문을 대조한 결과 계약을 따른다.
- [../01-auditissue/design.md](../01-auditissue/design.md)에서 필터한 현재 자동 해소 ID 계약을 따른다.

## 사용 조건과 보장

- 사용 전 같은 판의 문서와 기록이 들어 있는 Snapshot을 사용한다. 표본 수는 음수가 아닌 정수이고 추출 순서를 정하는 값은 부호 없는 64비트 정수다.
- 자동으로 해소된 지적을 같은 대조 대상별로 모은다.
- 검사에 실패하면 해당 오류를 전달한다. 불일치가 있는 상태에서 일부만 정상으로 보고하지 않는다.
- 실제 오류 수정과 승인에는 현재 버전을 다시 열어 확인한다. 표본은 처리의 정확성을 점검하는 별도 목록이며 자동 승인이나 정확도 추정값으로 사용하지 않는다.

## 선언·생성 설정

```python
@dataclass(frozen=True, slots=True)
class AuditMatch:
    check: CheckResult
    issues: tuple[AuditIssue, ...]
```

직접 상속한 필드와 별도 메서드는 없다. `init=True, repr=True, eq=True, order=False, unsafe_hash=False`를 적용한다. `frozen=True, slots=True`로 대입을 막고 `weakref_slot=False, kw_only=False, match_args=True`로 선언 순서의 위치 인자와 패턴 대응을 허용한다.

## 필드

각 행은 필수 인스턴스 필드다. 자동 생성자에 위치 또는 이름으로 전달한다. 기본값과 팩터리가 없으며 전달받은 참조를 저장한다. 모든 필드가 생성자·동등 비교·표시·자동 해시 계산에 참여하고 정렬은 제공하지 않는다.

| 필드 | 타입 | 의미·제약 |
| --- | --- | --- |
| `check` | `CheckResult` | 유효한 일치 한 건과 원래 위치 전부 |
| `issues` | `tuple[AuditIssue, ...]` | 현재 유효한 자동 해소 ID에 속한 지적만 원문 순서로 발췌 |

## 필드 간 제약

- 확인 대상의 물리 지적 중 한 건 이상이 실제 자동 해소여야 한다. 사람이 직접 처리한 지적은 이 목록에서 제외한다.
- 반복 쪽은 전부 대조 근거로 유지한다. 표본을 추출할 때는 같은 대조가 한 번만 뽑힌다.

## 생성·변경 규칙

선언 순서로 할당한다. 생성자는 타입이나 필드 관계를 자동 검사하지 않는다. 이 자료를 만드는 함수가 제약을 보장한다. 같은 타입의 필드 전체로 비교하며, 내부 참조도 변경하지 않는다. 해시할 수 없는 필드가 있으면 객체를 키로 사용하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../21-automatic/01-checkresult/design.md](../../21-automatic/01-checkresult/design.md) | 모든 연관 원문을 대조한 결과 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../01-auditissue/design.md](../01-auditissue/design.md) | 필터한 현재 자동 해소 ID | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 반복 | 한 대조가 네 쪽이며 한 지적은 직접 처리 | 해당 자동 해소 세 건과 네 쪽 전부의 근거 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
