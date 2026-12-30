# spec_parser.review.figure_cases.FigureCase 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 자료형(dataclass)이다.
- 이름은 `spec_parser.review.figure_cases.FigureCase`이고 구현 위치는 [../../../../../../../src/spec_parser/review/figure_cases.py](../../../../../../../src/spec_parser/review/figure_cases.py)이다.
- 한 그림이라고 사람이 확인하기 전에 함께 대조할 원문 조각과 지적을 보존한다.
- Python 3.12의 dataclass 설정을 적용한다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../07-triage/01-reviewcase/design.md](../../07-triage/01-reviewcase/design.md)에서 원래 검수 묶음 계약을 따른다.
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)에서 원래 글자와 위치 계약을 따른다.

## 사용 조건과 보장

- 사용 전 한 판의 검수 기록과 문서가 같은 버전이어야 한다. 내부 함수에는 검증된 판의 원문 위치·ID·지적을 넘긴다.
- 한 그림이라고 사람이 확인하기 전에 함께 대조할 원문 조각과 지적을 보존한다.
- 하나의 그림에 귀속할 수 없으면 해당 후보를 제외한다. 입력 무결성 오류는 ReviewError로 전파한다.
- 호출자가 앞뒤 원문 및 캡션과 그림 안의 글자를 모두 보여 주고, 사람이 확인한 각 그림과 판단 근거만 후속 절차에 전달한다.

## 선언·생성 설정

```python
@dataclass(frozen=True, slots=True)
class FigureCase:
    case: ReviewCase
    asset_id: str
    region: Fragment
    caption: str | None
    captions: tuple[Fragment, ...]
    interior: tuple[Fragment, ...]
    grid_count: int
    structure_id: str
    kind_id: str
    missing_id: str | None
    orientations: tuple[tuple[str, Fragment], ...]
    binding: str
```

직접 상속한 필드와 별도 메서드는 없다. `init=True, repr=True, eq=True, order=False, unsafe_hash=False`를 적용한다. `frozen=True, slots=True`로 대입을 막고 `weakref_slot=False, kw_only=False, match_args=True`로 선언 순서의 위치 인자와 패턴 대응을 허용한다.

## 필드

각 행은 필수 인스턴스 필드다. 자동 생성자에 위치 또는 이름으로 전달한다. 기본값과 팩터리가 없으며 전달받은 참조를 저장한다. 모든 필드가 생성자·동등 비교·표시·자동 해시 계산에 참여하고 정렬은 제공하지 않는다.

| 필드 | 타입 | 의미·제약 |
| --- | --- | --- |
| `case` | `ReviewCase` | 현재 열려 있는 같은 그림의 검토 묶음. object_ids에 그림 하나만 있다. |
| `asset_id` | `str` | 그림 영역에 하나만 대응하는 사본의 자산 요청 ID |
| `region` | `Fragment` | 쪽과 경계. 글자와 방향이 없는 첫 근거 조각 |
| `caption` | `str \| None` | 인쇄된 캡션의 현재 표시 문구. 없으면 None |
| `captions` | `tuple[Fragment, ...]` | 그림과 같은 쪽 또는 바로 옆 쪽에 붙은 캡션 원문 |
| `interior` | `tuple[Fragment, ...]` | 그림 내부의 글자 조각. 공백을 포함해 현재 순서와 방향 유지 |
| `grid_count` | `int` | 도형 안에서 별개 표로도 인식한 후보 수. 0 이상이며 독립 표 여부를 직접 확인한다. |
| `structure_id` | `str` | 현재 요소 미확정 지적 ID |
| `kind_id` | `str` | 종류 확인 지적 ID |
| `missing_id` | `str \| None` | 캡션 없는 경우 사용자가 부재를 확인할 지적 ID |
| `orientations` | `tuple[tuple[str, Fragment], ...]` | 기울어진 한 글자에 대응하는 원래 지적 ID와 글자 조각의 쌍 |
| `binding` | `str` | 이 묶음의 현재 문서·검수 근거·지적별 지문을 포함한 선택용 SHA-256 |

## 필드 간 제약

- 그림이 차지하는 위치와 원래 캡션·내부 조각을 분리한다. 모든 지적은 원래 묶음에 한 번씩만 등장한다. 기존 해결 여부나 사용자의 동의를 나타내지 않는다.
- 인쇄 캡션이 있는 경우에만 captions에 조각이 있다. 캡션이 없으면 missing_id가 있어야 하며 부재를 자동으로 확정하지 않는다.
- orientations에는 방향 미상 내부 문자가 빠짐없이 하나씩 들어간다. 다른 문자는 넣지 않는다. 내부 문자와 행렬은 원래 지적에도 남아 있다.

## 생성·변경 규칙

선언 순서로 할당한다. 생성자는 타입이나 필드 관계를 자동 검사하지 않는다. 이 자료를 만드는 함수가 제약을 보장한다. 같은 타입의 필드 전체로 비교하며, 내부 참조도 변경하지 않는다. 해시할 수 없는 필드가 있으면 객체를 키로 사용하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../07-triage/01-reviewcase/design.md](../../07-triage/01-reviewcase/design.md) | 원래 검수 묶음 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | 원래 글자와 위치 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 하나의 그림 | 불확실한 그림과 기울어진 글자 다수 | 같은 그림의 근거를 원래 순서로 조회 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 02 불변 | 필드 재할당 시도 | 거부 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
