# spec_parser.review.conflicts.ConflictBatch 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 자료형(dataclass)이다.
- 이름은 `spec_parser.review.conflicts.ConflictBatch`이고 구현 위치는 [../../../../../../../src/spec_parser/review/conflicts.py](../../../../../../../src/spec_parser/review/conflicts.py)이다.
- 충돌 관계로 연결된 원래 검토 묶음과 그 안의 작업 순서를 보존한다.
- Python 3.12의 dataclass 설정을 적용한다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../22-audit/04-reviewaudit/design.md](../../22-audit/04-reviewaudit/design.md)에서 직접 확인과 대기·자동 해소를 구분한 현재 목록 계약을 따른다.

## 사용 조건과 보장

- 사용 전 한 판의 같은 시점에서 구한 직접 확인 목록과 충돌 정보를 사용한다.
- 충돌 관계로 연결된 원래 검토 묶음과 그 안의 작업 순서를 보존한다.
- 원래 지적의 소속이 유일하지 않거나 충돌 사유에 근거가 없으면 잘못된 목록을 생성하지 않는다.
- 사용자는 목록의 순서를 참고해 원문과 실제 근거를 확인한다. 판독·수정·재검토 뒤에는 새 상태로 다시 계산한다.

## 선언·생성 설정

```python
@dataclass(frozen=True, slots=True)
class ConflictBatch:
    first: tuple[str, ...]
    together: tuple[str, ...]
    later: tuple[str, ...]
    issue_ids: tuple[str, ...]
    outside_ids: tuple[str, ...]
```

직접 상속한 필드와 별도 메서드는 없다. `init=True, repr=True, eq=True, order=False, unsafe_hash=False`를 적용한다. `frozen=True, slots=True`로 대입을 막고 `weakref_slot=False, kw_only=False, match_args=True`로 선언 순서의 위치 인자와 패턴 대응을 허용한다.

## 필드

각 행은 필수 인스턴스 필드다. 자동 생성자에 위치 또는 이름으로 전달한다. 기본값과 팩터리가 없으며 전달받은 참조를 저장한다. 모든 필드가 생성자·동등 비교·표시·자동 해시 계산에 참여하고 정렬은 제공하지 않는다.

| 필드 | 타입 | 의미·제약 |
| --- | --- | --- |
| `first` | `tuple[str, ...]` | 다른 대조의 원인이며 자체에 충돌 보류 사유가 없는 묶음 ID |
| `together` | `tuple[str, ...]` | 서로 얽히거나 내부 사유가 섞였거나 목록 밖에 근거가 있는 묶음 ID |
| `later` | `tuple[str, ...]` | 모든 지적이 현재 목록 안의 다른 지적 때문에 보류되고 다른 항목의 원인은 아닌 묶음 ID |
| `issue_ids` | `tuple[str, ...]` | 이 범위에서 충돌로 보류된 지적 ID만 한 번씩 기록 |
| `outside_ids` | `tuple[str, ...]` | 직접 확인 목록 밖에 있는 충돌 원인의 지적 ID |

## 필드 간 제약

- 세 묶음 목록은 겹치지 않고 하나의 연결된 범위를 이룬다. 각 목록의 내부 순서는 현재 입력 목록을 따른다. 연결 범위 안에서 해당 지적 ID와 외부 지적 ID는 정렬된 서로 다른 목록이다.
- 한 범위에서 여러 결정을 해야 할 수 있다. 순서만 정하며 어느 지적도 자동으로 해소하거나 대상에서 빼지 않는다.

## 생성·변경 규칙

선언 순서로 할당한다. 생성자는 타입이나 필드 관계를 자동 검사하지 않는다. 이 자료를 만드는 함수가 제약을 보장한다. 같은 타입의 필드 전체로 비교하며, 내부 참조도 변경하지 않는다. 해시할 수 없는 필드가 있으면 객체를 키로 사용하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../22-audit/04-reviewaudit/design.md](../../22-audit/04-reviewaudit/design.md) | 직접 확인과 대기·자동 해소를 구분한 현재 목록 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 공통 원인 | 세 표가 같은 지적에 막힘 | 한 범위에 원인과 표 묶음들을 한 번씩 보존 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
