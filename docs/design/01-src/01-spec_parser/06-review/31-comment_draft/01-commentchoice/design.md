# spec_parser.review.comment_draft.CommentChoice 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 자료형(dataclass)이다.
- 이름은 `spec_parser.review.comment_draft.CommentChoice`이고 구현 위치는 [../../../../../../../src/spec_parser/review/comment_draft.py](../../../../../../../src/spec_parser/review/comment_draft.py)이다.
- 왼쪽부터 모든 글자와 순서를 사람이 대조한 주석 한 줄의 결정을 나타낸다.
- Python 3.12의 dataclass 설정을 적용한다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../30-comment_lines/01-commentline/design.md](../../30-comment_lines/01-commentline/design.md)에서 주석별 원문·지적과 선택 지문 계약을 따른다.
- [../../../01-types/59-recheck_text/design.md](../../../01-types/59-recheck_text/design.md)에서 읽을 수 있는 사유·작업자 이름 계약을 따른다.

## 사용 조건과 보장

- 사용 전 사용자가 각 선택 줄의 실제 인쇄와 문자 순서를 보고 지적마다 별도 수정이 필요하지 않다고 확인했다.
- 왼쪽부터 모든 글자와 순서를 사람이 대조한 주석 한 줄의 결정을 나타낸다.
- 선택·자료·기준 불일치는 전체를 거부한다. 일부만 변경하지 않는다. 잘못된 입력은 CorrectionError, 손상된 기준의 상태 계산 오류는 ReviewError로 전파한다.
- 호출자가 실제 선택·작업자·확인 의사를 확인하고 수정안 바이트와 영향을 사용자에게 보여 준 뒤 별도의 확인을 받아야 한다. 실제 저장은 기존 확인 후 반영 절차를 따른다.

## 선언·생성 설정

```python
@dataclass(frozen=True, slots=True)
class CommentChoice:
    first_issue_id: str
    binding: str
    matches_left_to_right: bool
    reason: str
```

직접 상속한 필드와 별도 메서드는 없다. `init=True, repr=True, eq=True, order=False, unsafe_hash=False`를 적용한다. `frozen=True, slots=True`로 대입을 막고 `weakref_slot=False, kw_only=False, match_args=True`로 선언 순서의 위치 인자와 패턴 대응을 허용한다.

## 필드

각 행은 필수 인스턴스 필드다. 자동 생성자에 위치 또는 이름으로 전달한다. 기본값과 팩터리가 없으며 전달받은 참조를 저장한다. 모든 필드가 생성자·동등 비교·표시·자동 해시 계산에 참여하고 정렬은 제공하지 않는다.

| 필드 | 타입 | 의미·제약 |
| --- | --- | --- |
| `first_issue_id` | `str` | 줄의 첫 문자 방향 지적 ID |
| `binding` | `str` | 당시 본 원문과 모든 지적의 선택 지문 |
| `matches_left_to_right` | `bool` | 왼쪽부터 모든 글자·공백과 배열을 직접 확인했다는 참값 |
| `reason` | `str` | 해당 줄의 방향을 따로 고치지 않아도 되는 근거 |

## 필드 간 제약

- 한 번에 한 줄의 판단만 남기며 확인 여부에 기본값은 없다. 다른 줄과 판본에 같은 확인을 넘겨주지 않는다.
- 내용을 판단할 수 없으면 선택하지 않는다. 개별 지적이나 일부 문자만 지정할 수 없다.

## 생성·변경 규칙

선언 순서로 할당한다. 생성자는 타입이나 필드 관계를 자동 검사하지 않는다. 이 자료를 만드는 함수가 제약을 보장한다. 같은 타입의 필드 전체로 비교하며, 내부 참조도 변경하지 않는다. 해시할 수 없는 필드가 있으면 객체를 키로 사용하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../30-comment_lines/01-commentline/design.md](../../30-comment_lines/01-commentline/design.md) | 주석별 원문·지적과 선택 지문 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/59-recheck_text/design.md](../../../01-types/59-recheck_text/design.md) | 읽을 수 있는 사유·작업자 이름 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 기록 | 한 줄의 원문·순서와 근거 확인 | 불변 필드 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 02 미확인 | 확인값이 거짓이거나 사유에 보이는 글자가 없음 | 수정안에 넣을 수 없다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
