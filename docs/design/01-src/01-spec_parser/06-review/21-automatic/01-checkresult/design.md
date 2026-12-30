# spec_parser.review.automatic.CheckResult 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 자료형(dataclass)이다.
- 이름은 `spec_parser.review.automatic.CheckResult`이고 구현 위치는 [../../../../../../../src/spec_parser/review/automatic.py](../../../../../../../src/spec_parser/review/automatic.py)이다.
- 한 확인 요청의 현재 결론과 근거, 함께 처리해야 할 지적·검수 단위를 보존한다.
- Python 3.12의 dataclass 설정을 적용한다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../19-targets/01-checktarget/design.md](../../19-targets/01-checktarget/design.md)에서 현재 원문 대조 대상 계약을 따른다.
- [../../../01-types/35-reviewrecord/design.md](../../../01-types/35-reviewrecord/design.md)에서 검증한 응답의 확인값 계약을 따른다.

## 사용 조건과 보장

- 사용 전 구조 검사와 검수 단위 구성을 마친 같은 문서의 자료를 준다.
- 한 확인 요청의 현재 결론과 근거, 함께 처리해야 할 지적·검수 단위를 보존한다.
- 요청할 단위를 확정하지 못한 지적은 자동 처리에서 제외한다. 유효 기록으로 분류되기 전인 응답을 직접 넘기지 않는다.
- 호출자는 일치한 대상 중 현재 열려 있고 사람이 처리한 적 없는 ID만 해소한다. 승인과 실제 수정은 별도 호출에서 수행한다.

## 선언·생성 설정

```python
@dataclass(frozen=True, slots=True)
class CheckResult:
    target: CheckTarget
    status: str
    observed: tuple[str, ...]
    reason: str
    conflicts: tuple[str, ...]
    pending: tuple[str, ...]
```

직접 상속한 필드와 별도 메서드는 없다. `init=True, repr=True, eq=True, order=False, unsafe_hash=False`를 적용한다. `frozen=True, slots=True`로 대입을 막고 `weakref_slot=False, kw_only=False, match_args=True`로 선언 순서의 위치 인자와 패턴 대응을 허용한다.

## 필드

각 행은 필수 인스턴스 필드다. 자동 생성자에 위치 또는 이름으로 전달한다. 기본값과 팩터리가 없으며 전달받은 참조를 저장한다. 모든 필드가 생성자·동등 비교·표시·자동 해시 계산에 참여하고 정렬은 제공하지 않는다.

| 필드 | 타입 | 의미·제약 |
| --- | --- | --- |
| `target` | `CheckTarget` | 현재 단위에 배정한 대상 |
| `status` | `str` | error, uncertain, mismatch, conflict, pending, match 중 하나 |
| `observed` | `tuple[str, ...]` | 응답의 원래 판독값. 응답이 없으면 빈 튜플 |
| `reason` | `str` | 응답의 비교 설명. 유효 응답이 없으면 빈 문자열 |
| `conflicts` | `tuple[str, ...]` | 다른 관련 지적 ID를 중복 없이 오름차순으로 정리한 값 |
| `pending` | `tuple[str, ...]` | 영향을 미치는 미검수 단위 ID 오름차순 |

## 필드 간 제약

- 명시적 오류, 판단 불가, 일치라고 답했으나 다른 값, 충돌, 검수 대기, 일치 순으로 우선한다. 충돌과 대기 목록은 다른 상태에서도 보존한다.
- match만 자동 해소의 근거로 사용할 수 있다. 사람이 이미 다룬 지적은 이후 상태 계산에서 제외한다.

## 생성·변경 규칙

선언 순서로 할당한다. 생성자는 타입이나 필드 관계를 자동 검사하지 않는다. 이 자료를 만드는 함수가 제약을 보장한다. 같은 타입의 필드 전체로 비교하며, 내부 참조도 변경하지 않는다. 해시할 수 없는 필드가 있으면 객체를 키로 사용하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../19-targets/01-checktarget/design.md](../../19-targets/01-checktarget/design.md) | 현재 원문 대조 대상 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/35-reviewrecord/design.md](../../../01-types/35-reviewrecord/design.md) | 검증한 응답의 확인값 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 동시 | 오류·미검수·충돌 동시 | error이며 대기와 충돌도 보존 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
