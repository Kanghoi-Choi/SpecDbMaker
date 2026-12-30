# spec_parser.review.figure_cases._FigureIndex 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 자료형(dataclass)이다.
- 이름은 `spec_parser.review.figure_cases._FigureIndex`이고 구현 위치는 [../../../../../../../src/spec_parser/review/figure_cases.py](../../../../../../../src/spec_parser/review/figure_cases.py)이다.
- 한 판에서 같은 원문이나 자산을 함께 쓰는 대상과 기존 판단을 찾아낸다.
- Python 3.12의 dataclass 설정을 적용한다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/04-issue/design.md](../../../01-types/04-issue/design.md)에서 지적의 대상과 근거 계약을 따른다.
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)에서 영역 좌표 계약을 따른다.
- [../../../01-types/12-regionrequest/design.md](../../../01-types/12-regionrequest/design.md)에서 개별 자산 요청 계약을 따른다.

## 사용 조건과 보장

- 사용 전 한 판의 검수 기록과 문서가 같은 버전이어야 한다. 내부 함수에는 검증된 판의 원문 위치·ID·지적을 넘긴다.
- 한 판에서 같은 원문이나 자산을 함께 쓰는 대상과 기존 판단을 찾아낸다.
- 하나의 그림에 귀속할 수 없으면 해당 후보를 제외한다. 입력 무결성 오류는 ReviewError로 전파한다.
- 호출자가 앞뒤 원문 및 캡션과 그림 안의 글자를 모두 보여 주고, 사람이 확인한 각 그림과 판단 근거만 후속 절차에 전달한다.

## 선언·생성 설정

```python
@dataclass(frozen=True, slots=True)
class _FigureIndex:
    issues: dict[str, Issue]
    active: set[str]
    protected: set[str]
    requests: dict[str, RegionRequest]
    assets: Counter[str]
    related: dict[str, set[str]]
    blocked: dict[str, set[str]]
    risks: dict[int, list[tuple[Box | None, str]]]
    sources: dict[int, list[tuple[str | None, Box]]]
    letters: Counter[str]
    invalid: set[str]
    unavailable: set[int]
    unbound: set[int]
```

직접 상속한 필드와 별도 메서드는 없다. `init=True, repr=True, eq=True, order=False, unsafe_hash=False`를 적용한다. `frozen=True, slots=True`로 대입을 막고 `weakref_slot=False, kw_only=False, match_args=True`로 선언 순서의 위치 인자와 패턴 대응을 허용한다.

## 필드

각 행은 필수 인스턴스 필드다. 자동 생성자에 위치 또는 이름으로 전달한다. 기본값과 팩터리가 없으며 전달받은 참조를 저장한다. 모든 필드가 생성자·동등 비교·표시·자동 해시 계산에 참여하고 정렬은 제공하지 않는다.

| 필드 | 타입 | 의미·제약 |
| --- | --- | --- |
| `issues` | `dict[str, Issue]` | 판에 기록된 지적과 현재 활성 구조 지적 |
| `active` | `set[str]` | 현재 구조 검증에서 새로 계산한 ID |
| `protected` | `set[str]` | 사용자가 한 번이라도 직접 결정했던 지적 ID |
| `requests` | `dict[str, RegionRequest]` | 원래 자산 요청 |
| `assets` | `Counter[str]` | 각 자산 ID의 그림 참조 횟수 |
| `related` | `dict[str, set[str]]` | 대상과 연결된 요소·절 경로·자산 ID |
| `blocked` | `dict[str, set[str]]` | 대상 ID와 관계가 있는 지적 ID |
| `risks` | `dict[int, list[tuple[Box \| None, str]]]` | 쪽별 지적의 원문 위치와 ID. None은 쪽 전체 |
| `sources` | `dict[int, list[tuple[str \| None, Box]]]` | 문서와 페이지 원문 조각의 소유자 및 위치 |
| `letters` | `Counter[str]` | 그림의 글자를 다른 대상에서도 사용하는지 확인할 수 있는 참조 수 |
| `invalid` | `set[str]` | 명확한 소속 절의 경로를 가질 수 없거나 다른 구조에 연결된 요소 ID |
| `unavailable` | `set[int]` | 대상 밖, 읽기 또는 검수 실패 쪽 |
| `unbound` | `set[int]` | 인접한 캡션의 존재를 별도로 판단해야 할 쪽 |

## 필드 간 제약

- 판과 동시에 만든 색인이다. 다른 판에서 나온 항목은 함께 쓰지 않는다.
- 다른 대상과 공유하는 글자나 자산은 지적이 없어도 확인한다. 같은 위치를 가진 한 요소 안의 다른 글자에 대해서도 ID 중복을 허용하지 않는다.

## 생성·변경 규칙

선언 순서로 할당한다. 생성자는 타입이나 필드 관계를 자동 검사하지 않는다. 이 자료를 만드는 함수가 제약을 보장한다. 같은 타입의 필드 전체로 비교하며, 내부 참조도 변경하지 않는다. 해시할 수 없는 필드가 있으면 객체를 키로 사용하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/04-issue/design.md](../../../01-types/04-issue/design.md) | 지적의 대상과 근거 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | 영역 좌표 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/12-regionrequest/design.md](../../../01-types/12-regionrequest/design.md) | 개별 자산 요청 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 겹침 | 둘이 공유하는 자산과 한 문자 ID | 각 횟수 2 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 02 이력 | 현재 지적과 오래된 사용자 처리 공존 | 현재 대상과 기처리 ID를 구분해 조회 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
