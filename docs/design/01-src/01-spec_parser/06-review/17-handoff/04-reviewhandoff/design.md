# spec_parser.review.handoff.ReviewHandoff 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 자료형(dataclass)이다.
- 이름은 `spec_parser.review.handoff.ReviewHandoff`이고 구현 위치는 [../../../../../../../src/spec_parser/review/handoff.py](../../../../../../../src/spec_parser/review/handoff.py)이다.
- 한 판의 재개봉 시점에 검수·승인을 이어 갈 근거를 제공한다.
- Python 3.12의 dataclass 설정을 적용한다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../01-handoffissue/design.md](../01-handoffissue/design.md)에서 일반 지적 상태 계약을 따른다.
- [../02-handoffunit/design.md](../02-handoffunit/design.md)에서 검수 결과 계약을 따른다.
- [../03-handoffquestion/design.md](../03-handoffquestion/design.md)에서 별도 질문 계약을 따른다.
- [../../14-preview/01-previewstate/design.md](../../14-preview/01-previewstate/design.md)에서 평가 요약 계약을 따른다.
- [../../../01-types/14-documentspec/design.md](../../../01-types/14-documentspec/design.md)에서 판본 계약을 따른다.

## 사용 조건과 보장

- 사용 전 원본과 그 작업 사본을 준비한다. 특정 반영의 인계가 필요하면 그 결과의 확인 정보를 그대로 사용한다.
- 한 판의 재개봉 시점에 검수·승인을 이어 갈 근거를 제공한다.
- 생성 중 실패하면 외부 상태를 변경하지 않는다.
- 호출자는 필요한 재검수와 최종 승인을 각각 따로 요청한다. 이후 다른 세대가 게시됐다면 다시 확인한다.

## 선언·생성 설정

```python
@dataclass(frozen=True, slots=True)
class ReviewHandoff:
    bundle_dir: Path
    spec: DocumentSpec
    source: str
    snapshot_id: str
    generation: int
    baseline_id: str
    baseline_generation: int
    before: PreviewState
    current: PreviewState
    issues: tuple[HandoffIssue, ...]
    units: tuple[HandoffUnit, ...]
    expired_failures: tuple[str, ...]
    policy_hash: str | None
    policy_changed: bool
    approved_by: str | None
    approval_cleared: bool
    questions: tuple[HandoffQuestion, ...] | None
```

직접 상속한 필드와 별도 메서드는 없다. `init=True, repr=True, eq=True, order=False, unsafe_hash=False`를 적용한다. `frozen=True, slots=True`로 대입을 막고 `weakref_slot=False, kw_only=False, match_args=True`로 선언 순서의 위치 인자와 패턴 대응을 허용한다.

## 필드

각 행은 필수 인스턴스 필드다. 자동 생성자에 위치 또는 이름으로 전달한다. 기본값과 팩터리가 없으며 전달받은 참조를 저장한다. 모든 필드가 생성자·동등 비교·표시·자동 해시 계산에 참여하고 정렬은 제공하지 않는다.

| 필드 | 타입 | 의미·제약 |
| --- | --- | --- |
| `bundle_dir` | `Path` | 읽은 실제 작업 사본의 절대경로다. 공개 HTML에서는 제외한다. |
| `spec` | `DocumentSpec` | 사본의 규격과 판본이다. |
| `source` | `str` | PDF 원본 지문이다. |
| `snapshot_id` | `str` | 현재 세대의 ID다. |
| `generation` | `int` | 현재 양의 세대 번호다. |
| `baseline_id` | `str` | 직전 세대 또는 비교할 현재 세대의 ID다. |
| `baseline_generation` | `int` | 현재와 같거나 하나 작은 세대다. |
| `before` | `PreviewState` | 기준 세대에서 실제로 계산한 상태다. |
| `current` | `PreviewState` | 현재 세대에서 실제로 계산한 상태다. |
| `issues` | `tuple[HandoffIssue, ...]` | 두 세대에서 한 번이라도 열린 일반 지적과 현재 자동 해소된 지적이다. |
| `units` | `tuple[HandoffUnit, ...]` | 모든 현재 필수 검수 단위다. |
| `expired_failures` | `tuple[str, ...]` | 현재 열린 목록에 남지 않은 직전 검수 실패 표시다. |
| `policy_hash` | `str \| None` | 현재 검수 정책 지문이다. 미설정은 None이다. |
| `policy_changed` | `bool` | 기준과 정책 지문이 다르다. 정책을 지정하거나 없앤 경우도 포함한다. |
| `approved_by` | `str \| None` | 현재 상태가 approved인 경우에만 유효한 승인자다. |
| `approval_cleared` | `bool` | 기준에서 유효하던 승인이 현재 유효하지 않다. |
| `questions` | `tuple[HandoffQuestion, ...] \| None` | 미대조는 None이고 제공한 목록에서 대조한 질문이 없으면 빈 튜플이다. |

## 필드 간 제약

- 승인과 의무 검수는 현재 실제 평가로 결정한다. 원문 질문과 검수 실패를 일반 지적에 중복해서 더하지 않는다.
- 변경이 없는 확인 결과와 사본의 최초 시점은 현재끼리 비교한다. 나머지는 검증된 바로 앞 세대를 사용한다.
- 현재 일반 지적과 실패 표시의 합은 현재 열린 ID 수다. 승인 준비는 현재 상태가 ready_for_approval인 경우에만 안내한다.

## 생성·변경 규칙

선언 순서로 할당한다. 생성자는 타입이나 필드 관계를 자동 검사하지 않는다. 이 자료를 만드는 함수가 제약을 보장한다. 같은 타입의 필드 전체로 비교하며, 내부 참조도 변경하지 않는다. 해시할 수 없는 필드가 있으면 객체를 키로 사용하지 않는다.

## 상태·외부 변화

메모리에서만 보유한다. 생성·비교는 파일에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../01-handoffissue/design.md](../01-handoffissue/design.md) | 일반 지적 상태 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../02-handoffunit/design.md](../02-handoffunit/design.md) | 검수 결과 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../03-handoffquestion/design.md](../03-handoffquestion/design.md) | 별도 질문 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../14-preview/01-previewstate/design.md](../../14-preview/01-previewstate/design.md) | 평가 요약 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/14-documentspec/design.md](../../../01-types/14-documentspec/design.md) | 판본 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 기준 그대로 | 복사 직후 사본 | 같은 세대의 실제 평가를 한 번 사용한다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 02 실패 | 새 정책 아래 두 단위 검수 실패 | 미검수 두 단위에 실패가 포함되고 별도 질문은 그대로다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
