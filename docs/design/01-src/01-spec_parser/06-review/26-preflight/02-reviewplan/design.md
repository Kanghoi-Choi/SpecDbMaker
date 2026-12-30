# spec_parser.review.preflight.ReviewPlan 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 자료형(dataclass)이다.
- 이름은 `spec_parser.review.preflight.ReviewPlan`이고 구현 위치는 [../../../../../../../src/spec_parser/review/preflight.py](../../../../../../../src/spec_parser/review/preflight.py)이다.
- 기존 상태와 선택한 정책의 검수 범위 및 이번 전송량의 한계를 보존한다.
- Python 3.12의 dataclass 설정을 적용한다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/45-storedsnapshot/design.md](../../../01-types/45-storedsnapshot/design.md)에서 선택한 세대와 원문 계약을 따른다.
- [../../../01-types/32-reviewconfig/design.md](../../../01-types/32-reviewconfig/design.md)에서 설정과 전송 상한 계약을 따른다.
- [../../14-preview/01-previewstate/design.md](../../14-preview/01-previewstate/design.md)에서 검수 상태와 유효한 해소·열림 계약을 따른다.
- [../01-plannedunit/design.md](../01-plannedunit/design.md)에서 단위별 측정 결과 계약을 따른다.

## 사용 조건과 보장

- 사용 전 무결성을 확인한 현재 저장본과 선택한 제공자의 실행 설정을 준비한다. 호출 중 설정이나 저장 자료를 직접 변경하지 않는다.
- 기존 상태와 선택한 정책의 검수 범위 및 이번 전송량의 한계를 보존한다.
- 잘못된 설정은 CONFIG, 손상된 문서는 INTEGRITY로 ReviewError를 발생시킨다. 개별 렌더·크기 실패만 단위별 결과에 남기며 계약 밖의 예외는 전파한다.
- 같은 원본·버전·설정·렌더 환경에서 해석한다. 예상량은 사용 허가나 실제 과금 내역으로 쓸 수 없다. 원문 전송 허용 여부와 비용은 호출자가 확인한다.

## 선언·생성 설정

```python
@dataclass(frozen=True, slots=True)
class ReviewPlan:
    snapshot_id: str
    generation: int
    doc_id: str
    version: str
    policy_hash: str
    policy_changed: bool
    before: PreviewState
    selected: PreviewState
    units: tuple[PlannedUnit, ...]
    waiting_issue_ids: tuple[str, ...]
    max_units: int | None
    max_calls: int
    max_request_bytes: int
    max_output_tokens: int
    ready_calls: int
    ready_bytes: int
    ready_pages: tuple[int, ...]
    call_upper_bound: int
    byte_upper_bound: int
    output_token_upper_bound: int
    pending_by_issue: tuple[tuple[str, tuple[str, ...]], ...] = ()
```

직접 상속한 필드와 별도 메서드는 없다. `init=True, repr=True, eq=True, order=False, unsafe_hash=False`를 적용한다. `frozen=True, slots=True`로 대입을 막고 `weakref_slot=False, kw_only=False, match_args=True`로 선언 순서의 위치 인자와 패턴 대응을 허용한다.

## 필드

마지막 필드만 생략할 수 있으며 기본값은 선언 시의 빈 튜플이다. 나머지는 필수다. 모든 필드는 위치 또는 이름으로 전달하며 전달받은 참조를 저장하고 팩터리가 없다. 모든 필드가 생성자·동등 비교·표시·자동 해시 계산에 참여하고 정렬은 제공하지 않는다.

| 필드 | 타입 | 의미·제약 |
| --- | --- | --- |
| `snapshot_id` | `str` | 현재 저장 세대 ID |
| `generation` | `int` | 현재 저장 세대 번호 |
| `doc_id` | `str` | 원본 PDF의 SHA-256 |
| `version` | `str` | 선택한 검수 지침 |
| `policy_hash` | `str` | 실제 검수에 쓰는 정책의 SHA-256 |
| `policy_changed` | `bool` | 기존 정책이 없거나 정책의 정규 JSON이 다르면 참 |
| `before` | `PreviewState` | 저장 세대의 실제 평가 |
| `selected` | `PreviewState` | 새 응답 없이 선택한 설정과 기존 기록만으로 평가한 상태 |
| `units` | `tuple[PlannedUnit, ...]` | 선택한 설정에서 모든 단위의 원래 순서 |
| `waiting_issue_ids` | `tuple[str, ...]` | 해소를 위해 판독을 기다리는 열린 지적 ID의 정렬된 목록 |
| `max_units` | `int \| None` | 크기를 실제로 측정할 미검수 단위 개수 한도. None은 별도 제한 없음 |
| `max_calls` | `int` | 검수 실행에서 설정한 호출 수 상한 |
| `max_request_bytes` | `int` | 한 요청의 본문 바이트 상한 |
| `max_output_tokens` | `int` | 한 요청의 응답 토큰 상한 |
| `ready_calls` | `int` | 이번 실행의 한도 안에서 전송 준비가 확인된 요청 수 |
| `ready_bytes` | `int` | 준비가 확인된 요청의 본문 바이트 합계 |
| `ready_pages` | `tuple[int, ...]` | 준비된 요청이 실제로 포함한 물리 쪽 번호의 오름차순 합집합 |
| `call_upper_bound` | `int` | 미측정 단위를 고려한 이번 호출 수의 상한 |
| `byte_upper_bound` | `int` | 미측정분의 가능한 최대 전송량을 더한 본문 바이트 상한 |
| `output_token_upper_bound` | `int` | 이번 호출 수 상한과 단위별 출력 토큰 설정의 곱 |
| `pending_by_issue` | `tuple[tuple[str, tuple[str, ...]], ...]` | 대기 지적 ID별 미검수 단위 ID 전체. 지적과 각 단위는 오름차순으로 중복 없이 둔다. |

## 필드 간 제약

- 같은 세대에서 기존 평가와 선택한 정책의 평가를 만들고 후자와 같은 순서로 모든 단위를 기록한다. 정책이 바뀌면 이전 승인을 적용하지 않는다. 실제 세대에는 영향이 없다.
- 판독 대기는 현재 선택한 지침에서 근거가 모두 대응하고 충돌이 없어 추가 응답이 필요한 열린 지적만 포함한다. 사람이 다룬 지적은 제외한다. 대기 건수만큼 자동 해소를 보장하지 않는다.
- 준비된 호출 수와 본문 크기는 ready만 더한다. 전송할 쪽은 그 요청들의 합집합이다. 같은 쪽이 여러 요청에 있으면 크기 산출 시 각각 센다. 응답·헤더·인증·입력 토큰과 실제 요금은 산출 범위 밖이다.
- 미측정이 남으면 준비한 요청 외에 남은 호출 한도와 미측정 개수 중 작은 값만큼을 최대치로 더한다. 미측정 단위 하나의 크기는 전송이 허용되는 요청 상한으로 잡는다. 이미 초과한 단위와 렌더 실패는 전송되지 않는다.
- 대기 목록과 대기에 필요한 단위는 판본 전체다. 전송 범위를 좁혀도 목록을 버리지 않는다. 바깥 단위는 호출 상한과 준비·미측정에 포함하지 않는다.

## 생성·변경 규칙

선언 순서로 할당한다. 생성자는 타입이나 필드 관계를 자동 검사하지 않는다. 이 자료를 만드는 함수가 제약을 보장한다. 같은 타입의 필드 전체로 비교하며, 내부 참조도 변경하지 않는다. 해시할 수 없는 필드가 있으면 객체를 키로 사용하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/45-storedsnapshot/design.md](../../../01-types/45-storedsnapshot/design.md) | 선택한 세대와 원문 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/32-reviewconfig/design.md](../../../01-types/32-reviewconfig/design.md) | 설정과 전송 상한 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../14-preview/01-previewstate/design.md](../../14-preview/01-previewstate/design.md) | 검수 상태와 유효한 해소·열림 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../01-plannedunit/design.md](../01-plannedunit/design.md) | 단위별 측정 결과 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 같은 쪽 | 두 요청이 한 쪽을 공유 | 쪽 번호 합집합은 중복이 없고 바이트에는 두 요청의 내용이 모두 반영된다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 02 측정 전 | 기존 성공과 연속된 미검수 세 건, 호출 상한 두 건 | 성공을 제외한 호출 상한 2와 가능한 최대 전송량이다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
