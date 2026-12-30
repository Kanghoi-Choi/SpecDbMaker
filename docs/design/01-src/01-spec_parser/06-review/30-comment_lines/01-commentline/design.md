# spec_parser.review.comment_lines.CommentLine 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 자료형(dataclass)이다.
- 이름은 `spec_parser.review.comment_lines.CommentLine`이고 구현 위치는 [../../../../../../../src/spec_parser/review/comment_lines.py](../../../../../../../src/spec_parser/review/comment_lines.py)이다.
- 기울인 주석 한 줄과 원래 문자 방향 지적의 대응을 유지한다.
- Python 3.12의 dataclass 설정을 적용한다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)에서 보존할 원문 조각 계약을 따른다.
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)에서 가시 쪽 좌표 계약을 따른다.

## 사용 조건과 보장

- 사용 전 현재 판의 검수 기록과 문서 및 원문 지적이 일치한다. 내부 함수에는 검증된 판의 자료를 전달한다.
- 기울인 주석 한 줄과 원래 문자 방향 지적의 대응을 유지한다.
- 후보의 위치·번호·소유나 지적과 일치하지 않으면 해당 범위를 보류한다. 판의 무결성 오류는 ReviewError로 전파한다.
- 호출자가 원문 쪽·제목·상자·해당 줄과 공백을 포함한 내용을 보여 주고 한 줄마다 사람이 확인하도록 한다. 사람이 판단할 수 없는 줄은 기존 검수에서 따로 확인한다.

## 선언·생성 설정

```python
@dataclass(frozen=True, slots=True)
class CommentLine:
    case_id: str
    owner_id: str
    region: Fragment
    caption: Fragment
    bbox: Box
    text: str
    letters: tuple[tuple[str, Fragment], ...]
    binding: str
```

직접 상속한 필드와 별도 메서드는 없다. `init=True, repr=True, eq=True, order=False, unsafe_hash=False`를 적용한다. `frozen=True, slots=True`로 대입을 막고 `weakref_slot=False, kw_only=False, match_args=True`로 선언 순서의 위치 인자와 패턴 대응을 허용한다.

## 필드

각 행은 필수 인스턴스 필드다. 자동 생성자에 위치 또는 이름으로 전달한다. 기본값과 팩터리가 없으며 전달받은 참조를 저장한다. 모든 필드가 생성자·동등 비교·표시·자동 해시 계산에 참여하고 정렬은 제공하지 않는다.

| 필드 | 타입 | 의미·제약 |
| --- | --- | --- |
| `case_id` | `str` | 지적 처리 전후에 대조할 전체 묶음의 ID |
| `owner_id` | `str` | 코드 예시를 가진 미확정 요소의 ID |
| `region` | `Fragment` | 원래 자산의 전체 영역 |
| `caption` | `Fragment` | 같은 쪽에 인쇄된 정의 예시의 제목 |
| `bbox` | `Box` | 모든 문자를 포함하는 한 줄의 외곽 |
| `text` | `str` | 원래 공백과 문자를 왼쪽부터 그대로 연결한 한 줄 |
| `letters` | `tuple[tuple[str, Fragment], ...]` | 왼쪽부터 각 문자에 해당하는 지적 ID와 원래 조각 |
| `binding` | `str` | 현재 근거·묶음·위치와 지적의 선택 지문 |

## 필드 간 제약

- 문자별 지적은 중복 없이 한 번씩 들어간다. 맨 앞의 지적 ID로 줄을 고르고 그때 본 지문을 함께 확인한다.
- 문자 위치·원문 번호·행렬은 원문 근거다. 읽는 순서를 사람이 확인하기 전에는 처리를 만들지 않는다.

## 생성·변경 규칙

선언 순서로 할당한다. 생성자는 타입이나 필드 관계를 자동 검사하지 않는다. 이 자료를 만드는 함수가 제약을 보장한다. 같은 타입의 필드 전체로 비교하며, 내부 참조도 변경하지 않는다. 해시할 수 없는 필드가 있으면 객체를 키로 사용하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | 보존할 원문 조각 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | 가시 쪽 좌표 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 공백 | 주석 끝 두 칸 | 두 칸 모두 보존 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 02 불변성 | 담긴 문자열 필드에 대입 | 거부 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
