# spec_parser.review.handoff.HandoffIssue 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 자료형(dataclass)이다.
- 이름은 `spec_parser.review.handoff.HandoffIssue`이고 구현 위치는 [../../../../../../../src/spec_parser/review/handoff.py](../../../../../../../src/spec_parser/review/handoff.py)이다.
- 현재와 직전 세대의 일반 지적 한 건을 구분한다.
- Python 3.12의 dataclass 설정을 적용한다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../07-triage/design.md](../../07-triage/design.md)에서 대상과 원문 쪽 계약을 따른다.
- [../../01-state/design.md](../../01-state/design.md)에서 열린 지적과 근거 계약을 따른다.

## 사용 조건과 보장

- 사용 전 원본과 그 작업 사본을 준비한다. 특정 반영의 인계가 필요하면 그 결과의 확인 정보를 그대로 사용한다.
- 현재와 직전 세대의 일반 지적 한 건을 구분한다.
- 생성 중 실패하면 외부 상태를 변경하지 않는다.
- 호출자는 필요한 재검수와 최종 승인을 각각 따로 요청한다. 이후 다른 세대가 게시됐다면 다시 확인한다.

## 선언·생성 설정

```python
@dataclass(frozen=True, slots=True)
class HandoffIssue:
    id: str
    code: str
    message: str
    pages: tuple[int, ...]
    status: Literal["remaining", "reopened", "added", "closed", "automatic"]
    before_binding: str | None
    binding: str | None
    target_pages: tuple[int, ...] = ()
```

직접 상속한 필드와 별도 메서드는 없다. `init=True, repr=True, eq=True, order=False, unsafe_hash=False`를 적용한다. `frozen=True, slots=True`로 대입을 막고 `weakref_slot=False, kw_only=False, match_args=True`로 선언 순서의 위치 인자와 패턴 대응을 허용한다.

## 필드

각 필드를 자동 생성자에 위치 또는 이름으로 전달한다. 마지막 target_pages의 기본값은 클래스 선언 시 정한 빈 튜플이다. 나머지는 모두 필수다. 기본값 팩터리 없이 전달받은 참조를 저장한다. 모든 필드가 생성자·동등 비교·표시·자동 해시 계산에 참여하고 정렬은 제공하지 않는다.

| 필드 | 타입 | 의미·제약 |
| --- | --- | --- |
| `id` | `str` | 문서 안의 개별 지적 ID다. |
| `code` | `str` | 원래 지적 코드다. |
| `message` | `str` | 지적 자체의 설명이다. |
| `pages` | `tuple[int, ...]` | 해당 대상 묶음의 중복 없는 오름차순 PDF 쪽이다. 확인할 수 없으면 비어 있다. |
| `status` | `Literal["remaining", "reopened", "added", "closed", "automatic"]` | 계속 열림·다시 열림·새 지적·열린 목록에서 빠짐·현재 자동 해소 중 하나다. |
| `before_binding` | `str \| None` | 직전 근거의 지문 또는 없음이다. |
| `binding` | `str \| None` | 현재 근거의 지문 또는 없음이다. |
| `target_pages` | `tuple[int, ...]` | 지적에 직접 기록한 쪽만 중복 없이 오름차순으로 표시한다. 기본값은 빈 튜플이다. |

## 필드 간 제약

- 이전과 현재의 열린 목록 합집합에서 검수 실패 표시를 제외하고 현재 자동 해소된 지적을 추가한다. 한 ID는 한 행이다.
- 직전에만 열린 일반 지적의 설명과 위치는 이전 세대를 쓴다. 현재 열린 지적과 자동 해소 지적에는 현재 자료를 쓴다. 지적이 목록에서 빠졌다는 사실만으로 검수 성공 또는 승인으로 세지 않는다.

## 생성·변경 규칙

선언 순서로 할당한다. 생성자는 타입이나 필드 관계를 자동 검사하지 않는다. 이 자료를 만드는 함수가 제약을 보장한다. 같은 타입의 필드 전체로 비교하며, 내부 참조도 변경하지 않는다. 해시할 수 없는 필드가 있으면 객체를 키로 사용하지 않는다.

## 상태·외부 변화

메모리에서만 보유한다. 생성·비교는 파일에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../07-triage/design.md](../../07-triage/design.md) | 대상과 원문 쪽 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../01-state/design.md](../../01-state/design.md) | 열린 지적과 근거 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 재개 | 직전 근거는 있고 닫혀 있다가 재개 | 이전·현재 근거와 reopened를 함께 보인다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
