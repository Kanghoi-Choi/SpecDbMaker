# spec_parser.review.feedback_report.FeedbackOpinion 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 자료형(dataclass)
- 이름: `spec_parser.review.feedback_report.FeedbackOpinion`
- 구현 위치: [../../../../../../../src/spec_parser/review/feedback_report.py](../../../../../../../src/spec_parser/review/feedback_report.py)
- 용도: 한 대상에서 완전히 같은 의견의 원문과 모든 파일·행 출처를 나타낸다.
- Python 버전: 3.12 가상환경

## 참조 계약

- [../design.md](../design.md)의 ‘대상과 의견 구분’으로 문구 세 개의 일치와 의견 구분값을 정한다.
- [../../08-feedback/05-feedbackmatch/design.md](../../08-feedback/05-feedbackmatch/design.md)의 입력의 선택·답변·메모와 원래 행 번호를 읽는다.

## 사용 조건과 보장

- 사용 전 조건: 같은 대상에 대해 한 개 이상 유효 행이 있고 세 문구가 각각 완전히 같다.
- 정상 완료 시 보장: 공백, 메모와 원래 선택이 보존되고 같은 파일을 여러 번 지정한 기록도 남는다.
- 실패 시 보장: 필수 인자 누락·중복 등 잘못된 호출은 `TypeError`로 실패한다. 입력과 외부 자료는 그대로다. 타입 주석과 의미 제약을 자동 생성자가 검사하지는 않는다.
- 사용자 책임: `sources`의 순번으로 소속 보고서의 파일과 원래 행을 찾는다.

## 선언·생성 설정

```python
@dataclass(frozen=True, slots=True)
class FeedbackOpinion:
    choice: str
    text: str
    memo: str
    kind: Literal["hold", "compare", "note", "direct", "same", "change"]
    sources: tuple[tuple[int, int], ...]
```

- 생성자: 선언 순서대로 모든 필드를 위치 또는 이름으로 받는 자동 생성자다. `None`을 허용한 자리도 생략하지 않는다.
- 생성 기능: Python 3.12의 `init=True, repr=True, eq=True, order=False, unsafe_hash=False`를 적용한다. 직접 작성한 메서드와 상속 필드는 없다.
- 변경·저장 방식: `frozen=True, slots=True, weakref_slot=False`다. 별도 인스턴스 사전 없이 선언한 슬롯에 보관한다.
- 호출·패턴 대응: `kw_only=False, match_args=True`다. 위치 패턴은 필드 선언 순서를 따른다.

## 필드

모두 인스턴스에 저장하는 필수 인자다. 기본값과 `default_factory`가 없고 고정 상수를 대신 넣지 않는다. 모든 필드가 생성·표시·동등 비교에 참여하고 해시 참여는 비교 설정을 따른다. 정렬 연산은 생성하지 않는다.

| 이름 | 타입 | 의미 | 제약 |
| --- | --- | --- | --- |
| `choice` | `str` | 발행 당시 선택 코드 | 빈 문자열 또는 허용된 코드다. |
| `text` | `str` | 직접 답변 | 줄바꿈과 공백을 유지한다. |
| `memo` | `str` | 메모 | 답변 본문과 분리한 원문이다. |
| `kind` | `Literal["hold", "compare", "note", "direct", "same", "change"]` | 검토 의견의 종류 | 선택과 직접 작성 여부로만 정한다. |
| `sources` | `tuple[tuple[int, int], ...]` | 입력 파일 순번과 행 번호 쌍 | 두 수는 모두 1 이상이다. 한 쌍 이상이며 서로 다르고 오름차순이다. |

## 필드 간 제약

- 모든 출처에서 해당 행의 대상과 세 문구가 같아야 한다. 같은 경로와 지문의 파일도 입력 순번이 다르면 구분한다.
- 구분값이 같아도 서로 다른 문구를 하나로 합치지 않는다. 메모가 다르면 별개 의견이다.

## 생성·변경 규칙

1. 의견 집계자가 동일한 세 문구를 키로 출처를 모아 순서를 확정한 뒤 생성한다. 동일한 출처가 두 의견에 포함돼서는 안 된다.
2. 자동 생성자는 인자를 선언 순서대로 저장한다. 복사·정규화·후처리를 하지 않으므로 같은 객체를 넘긴 경우에만 참조를 공유한다.
3. 생성 후 필드 재대입과 삭제는 `FrozenInstanceError`로 거절한다. 참조한 객체의 내부 값도 변경하지 않는다.
4. 같은 클래스의 모든 필드로 동등성을 비교한다. 모든 필드가 해시 가능하므로 자동 해시를 사용할 수 있다. 해시의 숫자를 영구 식별자로 쓰지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../design.md](../design.md) | ‘대상과 의견 구분’으로 문구 세 개의 일치와 의견 구분값을 정한다. | 형식과 값 계약 확정 | 자료형 구현 전 |
| [../../08-feedback/05-feedbackmatch/design.md](../../08-feedback/05-feedbackmatch/design.md) | 입력의 선택·답변·메모와 원래 행 번호를 읽는다. | 값 계약과 선언 준비 | 필드 선언 전 |

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| BO-1 중복 | 같은 선택·서술·메모를 두 번 지정 | 두 출처를 가진 한 의견이다. | 파일 순번과 행 번호를 원래 입력에 대조한다. |
| BO-2 메모 | 메모 끝 공백만 다름 | 의견 둘을 구분한다. | 공백과 대응하는 입력의 바이트를 비교한다. |
| BO-3 생성·불변 | 최소 유효 인자 전부, 마지막 필드 생략, 생성 후 첫 필드 재대입 | 위치·이름 호출 결과가 같고 생략은 `TypeError`, 재대입은 `FrozenInstanceError`다. 원래 값은 유지된다. | 두 호출 결과와 필드 순서, 예외 전후 값을 비교한다. |
