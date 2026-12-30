# spec_parser.review.feedback_report.FeedbackReport 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 자료형(dataclass)
- 이름: `spec_parser.review.feedback_report.FeedbackReport`
- 구현 위치: [../../../../../../../src/spec_parser/review/feedback_report.py](../../../../../../../src/spec_parser/review/feedback_report.py)
- 용도: 한 차례의 지정 파일 전체와 항목별 의견, 관련 항목의 번호 및 단위별 수치를 보관한다.
- Python 버전: 3.12 가상환경

## 참조 계약

- [../design.md](../design.md)의 ‘관련 항목’과 ‘집계 단위’에 따라 관계 키와 수치의 의미를 정한다.
- [../../08-feedback/06-feedbackfile/design.md](../../08-feedback/06-feedbackfile/design.md)의 모든 파일의 출처와 오류를 유지한다.
- [../02-feedbacktarget/design.md](../02-feedbacktarget/design.md)의 고유 대상별 의견·근거를 순서대로 보존한다.

## 사용 조건과 보장

- 사용 전 조건: 같은 대조 결과의 유효 행에서 모든 대상·출처·관계·수치를 확정했다.
- 정상 완료 시 보장: 원래 파일과 행까지 의견을 역추적할 수 있다. 정상 빈 파일·제외 파일과 행 수를 모르는 파일이 구분된다.
- 실패 시 보장: 필수 인자 누락·중복 등 잘못된 호출은 `TypeError`로 실패한다. 입력과 외부 자료는 그대로다. 타입 주석과 의미 제약을 자동 생성자가 검사하지는 않는다.
- 사용자 책임: 보고서와 그 내부의 사전, 배열과 원래 입력을 읽기 전용으로 사용한다.

## 선언·생성 설정

```python
@dataclass(frozen=True, slots=True)
class FeedbackReport:
    files: tuple[FeedbackFile, ...]
    targets: tuple[FeedbackTarget, ...]
    relations: dict[tuple[str, str, str], tuple[int, ...]]
    counts: dict[str, int]
```

- 생성자: 선언 순서대로 모든 필드를 위치 또는 이름으로 받는 자동 생성자다. `None`을 허용한 자리도 생략하지 않는다.
- 생성 기능: Python 3.12의 `init=True, repr=True, eq=True, order=False, unsafe_hash=False`를 적용한다. 직접 작성한 메서드와 상속 필드는 없다.
- 변경·저장 방식: `frozen=True, slots=True, weakref_slot=False`다. 별도 인스턴스 사전 없이 선언한 슬롯에 보관한다.
- 호출·패턴 대응: `kw_only=False, match_args=True`다. 위치 패턴은 필드 선언 순서를 따른다.

## 필드

모두 인스턴스에 저장하는 필수 인자다. 기본값과 `default_factory`가 없고 고정 상수를 대신 넣지 않는다. 모든 필드가 생성·표시·동등 비교에 참여하고 해시 참여는 비교 설정을 따른다. 정렬 연산은 생성하지 않는다.

| 이름 | 타입 | 의미 | 제약 |
| --- | --- | --- | --- |
| `files` | `tuple[FeedbackFile, ...]` | 원래 대조 결과 전부 | 입력 순번 1부터 연속이다. 빈 튜플도 허용한다. |
| `targets` | `tuple[FeedbackTarget, ...]` | 고유 대상들 | `(scope, slug, id)`의 오름차순으로 정렬한다. 유효 행이 없으면 빈 튜플이다. |
| `relations` | `dict[tuple[str, str, str], tuple[int, ...]]` | 관계 키별 대상 번호 | 종류·판본·ID별로 서로 다른 두 대상 이상의 1 기반 번호를 오름차순으로 둔다. |
| `counts` | `dict[str, int]` | 항목별·단위별 집계 | 상위 표의 모든 키가 있고 값은 0 이상의 정수다. |

## 필드 간 제약

- 의견의 각 출처 `(n, r)`는 `files[n-1].rows[r-1]`에 대응한다. 제외 파일에는 출처를 부여하지 않는다.
- 관계 번호 `t`는 `targets[t-1]`를 가리킨다. 한 대상이 여러 관계에 있더라도 `targets`에서는 한 번 센다.
- `rows`는 모든 출처 수 합이며 `opinions`는 대상별 서로 다른 의견 수 합이다. 미확정 행 수를 0으로 단정하지 않는다.

## 생성·변경 규칙

1. 집계 호출이 파일 순서와 대상 중복·판정 일관성을 확인한다. 모든 대상과 관계, 개수를 구한 다음 보고서를 한 번 생성한다.
2. 자동 생성자는 인자를 선언 순서대로 저장한다. 복사·정규화·후처리를 하지 않으므로 같은 객체를 넘긴 경우에만 참조를 공유한다.
3. 생성 후 필드 재대입과 삭제는 `FrozenInstanceError`로 거절한다. 참조한 객체의 내부 값도 변경하지 않는다.
4. 같은 클래스의 모든 필드로 동등성을 비교한다. 사전이 있어 해시 키로 쓰지 않는다. 파일 순서를 바꾸면 출처의 순번도 바뀌므로 판정과 수치는 해당 필드별로 비교한다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../design.md](../design.md) | ‘관련 항목’과 ‘집계 단위’에 따라 관계 키와 수치의 의미를 정한다. | 형식과 값 계약 확정 | 자료형 구현 전 |
| [../../08-feedback/06-feedbackfile/design.md](../../08-feedback/06-feedbackfile/design.md) | 모든 파일의 출처와 오류를 유지한다. | 값 계약과 선언 준비 | 필드 선언 전 |
| [../02-feedbacktarget/design.md](../02-feedbacktarget/design.md) | 고유 대상별 의견·근거를 순서대로 보존한다. | 값 계약과 선언 준비 | 필드 선언 전 |

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| BR-1 입력 없음 | 빈 결과 튜플 | 빈 파일·대상·관계와 모든 수치 0이다. | 고정 키의 존재도 확인한다. |
| BR-2 가역성 | 같은 칸의 두 파일, 빈 목록과 제외 파일 | 두 출처만 정상 행을 가리키고 전체 네 파일이 남는다. | 모든 출처의 파일·행과 대상 값을 대조한다. |
| BR-3 생성·불변 | 최소 유효 인자 전부, 마지막 필드 생략, 생성 후 첫 필드 재대입 | 위치·이름 호출 결과가 같고 생략은 `TypeError`, 재대입은 `FrozenInstanceError`다. 원래 값은 유지된다. | 두 호출 결과와 필드 순서, 예외 전후 값을 비교한다. |
