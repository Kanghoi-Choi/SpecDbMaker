# spec_parser.review.audit.AuditIssue 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 자료형(dataclass)이다.
- 이름은 `spec_parser.review.audit.AuditIssue`이고 구현 위치는 [../../../../../../../src/spec_parser/review/audit.py](../../../../../../../src/spec_parser/review/audit.py)이다.
- 지적 한 건의 원문 안내와 이 목록에 들어온 이유를 나타낸다.
- Python 3.12의 dataclass 설정을 적용한다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/04-issue/design.md](../../../01-types/04-issue/design.md)에서 원래 지적 계약을 따른다.
- [../../21-automatic/01-checkresult/design.md](../../21-automatic/01-checkresult/design.md)에서 대조 결과 계약을 따른다.

## 사용 조건과 보장

- 사용 전 같은 판의 문서와 기록이 들어 있는 Snapshot을 사용한다. 표본 수는 음수가 아닌 정수이고 추출 순서를 정하는 값은 부호 없는 64비트 정수다.
- 지적 한 건의 원문 안내와 이 목록에 들어온 이유를 나타낸다.
- 검사에 실패하면 해당 오류를 전달한다. 불일치가 있는 상태에서 일부만 정상으로 보고하지 않는다.
- 실제 오류 수정과 승인에는 현재 버전을 다시 열어 확인한다. 표본은 처리의 정확성을 점검하는 별도 목록이며 자동 승인이나 정확도 추정값으로 사용하지 않는다.

## 선언·생성 설정

```python
@dataclass(frozen=True, slots=True)
class AuditIssue:
    id: str
    code: str
    message: str
    pages: tuple[int, ...]
    reason: str
    check: CheckResult | None
```

직접 상속한 필드와 별도 메서드는 없다. `init=True, repr=True, eq=True, order=False, unsafe_hash=False`를 적용한다. `frozen=True, slots=True`로 대입을 막고 `weakref_slot=False, kw_only=False, match_args=True`로 선언 순서의 위치 인자와 패턴 대응을 허용한다.

## 필드

각 행은 필수 인스턴스 필드다. 자동 생성자에 위치 또는 이름으로 전달한다. 기본값과 팩터리가 없으며 전달받은 참조를 저장한다. 모든 필드가 생성자·동등 비교·표시·자동 해시 계산에 참여하고 정렬은 제공하지 않는다.

| 필드 | 타입 | 의미·제약 |
| --- | --- | --- |
| `id` | `str` | 원래 지적 ID |
| `code` | `str` | 지적 코드 |
| `message` | `str` | 원래 설명 |
| `pages` | `tuple[int, ...]` | 대상에 직접 기록된 쪽 번호의 오름차순 집합 |
| `reason` | `str` | 목록에 포함한 근거 분류 |
| `check` | `CheckResult \| None` | 해당 대조가 있으면 원문 위치·기대값과 판독 결과 |

## 필드 간 제약

- 대조가 없는 지적은 check가 None이다. 직접 기록된 쪽이 없으면 소유 대상의 위치를 묶음에서 확인한다.
- 자동 해소와 대기, 사람의 이전 처리, 오류·불확실·불일치·충돌, 구조 등 필수 조치와 미지원 지적을 구별한다.

## 생성·변경 규칙

선언 순서로 할당한다. 생성자는 타입이나 필드 관계를 자동 검사하지 않는다. 이 자료를 만드는 함수가 제약을 보장한다. 같은 타입의 필드 전체로 비교하며, 내부 참조도 변경하지 않는다. 해시할 수 없는 필드가 있으면 객체를 키로 사용하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/04-issue/design.md](../../../01-types/04-issue/design.md) | 원래 지적 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../21-automatic/01-checkresult/design.md](../../21-automatic/01-checkresult/design.md) | 대조 결과 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 보호 | 사람이 다시 연 지적의 대조 응답이 일치 | 판독 근거와 별개로 수동 확인 사유가 남는다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
