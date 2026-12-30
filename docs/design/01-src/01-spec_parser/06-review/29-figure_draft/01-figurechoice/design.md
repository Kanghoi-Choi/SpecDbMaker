# spec_parser.review.figure_draft.FigureChoice 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 자료형(dataclass)이다.
- 이름은 `spec_parser.review.figure_draft.FigureChoice`이고 구현 위치는 [../../../../../../../src/spec_parser/review/figure_draft.py](../../../../../../../src/spec_parser/review/figure_draft.py)이다.
- 현재 원문을 보고 사람이 선택한 그림 한 개의 확인 범위와 이유를 구분한다.
- Python 3.12의 dataclass 설정을 적용한다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../28-figure_cases/01-figurecase/design.md](../../28-figure_cases/01-figurecase/design.md)에서 한 그림에서 선택할 지적과 원문 계약을 따른다.
- [../../../01-types/59-recheck_text/design.md](../../../01-types/59-recheck_text/design.md)에서 읽을 수 있는 입력 계약을 따른다.

## 사용 조건과 보장

- 사용 전 같은 사본에 대해 사람이 최신 원문과 지적을 검토했다. 내부 정의에는 검증된 현재 그림만 전달한다.
- 현재 원문을 보고 사람이 선택한 그림 한 개의 확인 범위와 이유를 구분한다.
- 선택·자료·기준 불일치는 전체를 거부한다. 일부만 변경하지 않는다. 잘못된 입력은 CorrectionError, 손상된 기준의 상태 계산 오류는 ReviewError로 전파한다.
- 호출자가 실제 선택·작업자·확인 의사를 확인하고 수정안 바이트와 영향을 사용자에게 보여 준 뒤 별도의 확인을 받아야 한다. 실제 저장은 기존 확인 후 반영 절차를 따른다.

## 선언·생성 설정

```python
@dataclass(frozen=True, slots=True)
class FigureChoice:
    case_id: str
    binding: str
    as_figure: bool
    caption: Literal["printed", "absent"]
    grids_checked: bool
    reason: str
```

직접 상속한 필드와 별도 메서드는 없다. `init=True, repr=True, eq=True, order=False, unsafe_hash=False`를 적용한다. `frozen=True, slots=True`로 대입을 막고 `weakref_slot=False, kw_only=False, match_args=True`로 선언 순서의 위치 인자와 패턴 대응을 허용한다.

## 필드

각 행은 필수 인스턴스 필드다. 자동 생성자에 위치 또는 이름으로 전달한다. 기본값과 팩터리가 없으며 전달받은 참조를 저장한다. 모든 필드가 생성자·동등 비교·표시·자동 해시 계산에 참여하고 정렬은 제공하지 않는다.

| 필드 | 타입 | 의미·제약 |
| --- | --- | --- |
| `case_id` | `str` | 현재 원문 검토 묶음 ID |
| `binding` | `str` | 검수할 때 본 그림의 선택 지문 |
| `as_figure` | `bool` | 이 영역은 독립된 그림 하나이며 내부 문자는 그림에 포함된다는 명시적 확인 |
| `caption` | `Literal["printed", "absent"]` | 인쇄 캡션이 현재 표시와 같으면 printed, 정말 없으면 absent |
| `grids_checked` | `bool` | 표 후보가 있을 때 원문에 본문으로 복원해야 할 독립 표가 없음을 확인한 경우만 참 |
| `reason` | `str` | 원문에서 확인한 판단 근거. 읽을 수 있는 글자가 필수 |

## 필드 간 제약

- 선택은 한 번에 한 그림에만 부여한다. 다른 판이나 다른 그림에 대한 판단을 추정하거나 최초 선택 상태를 자동 지정하지 않는다.
- as_figure는 참이어야 한다. 원래 캡션이 있는 경우 printed, 누락 지적이 있는 경우 absent만 받는다. grids_checked는 표 후보가 있는 경우에만 참이어야 한다.
- 처리할 지적 일부를 사용자가 임의로 바꾸거나 빠뜨릴 수 없다. 한 지적이라도 동의하지 않으면 그림 전체를 이 절차에서 제외한다.

## 생성·변경 규칙

선언 순서로 할당한다. 생성자는 타입이나 필드 관계를 자동 검사하지 않는다. 이 자료를 만드는 함수가 제약을 보장한다. 같은 타입의 필드 전체로 비교하며, 내부 참조도 변경하지 않는다. 해시할 수 없는 필드가 있으면 객체를 키로 사용하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../28-figure_cases/01-figurecase/design.md](../../28-figure_cases/01-figurecase/design.md) | 한 그림에서 선택할 지적과 원문 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/59-recheck_text/design.md](../../../01-types/59-recheck_text/design.md) | 읽을 수 있는 입력 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 선택 | 표가 따로 없는 것을 확인한 한 그림 | 원문과 같은 범위·사유를 유지 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 02 불변성 | 직접 필드 변경 | 거부 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
