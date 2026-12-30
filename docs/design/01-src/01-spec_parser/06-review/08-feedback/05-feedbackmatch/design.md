# spec_parser.review.feedback.FeedbackMatch 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 자료형(dataclass)
- 이름: `spec_parser.review.feedback.FeedbackMatch`
- 구현 위치: [../../../../../../../src/spec_parser/review/feedback.py](../../../../../../../src/spec_parser/review/feedback.py)
- 용도: 유효한 답변 행 하나의 원문과 발행 항목, 현재 판정 및 확인한 근거를 연결한다.
- Python 버전: 3.12 가상환경

## 참조 계약

- [../design.md](../design.md)의 ‘답변 파일과 파일 판정표’, ‘현재 근거 판정표’와 ‘결과 형식’을 따른다.
- [../01-publisheditem/design.md](../01-publisheditem/design.md)의 원문 위치와 발행 당시 해석을 읽는다.
- [../04-currentevidence/design.md](../04-currentevidence/design.md)의 현재 확인한 값과 지적·칸 상태를 참조한다.

## 사용 조건과 보장

- 사용 전 조건: 한 파일의 모든 행이 발행 기준에 맞고 해당 판의 현재 조회를 마쳤거나 차단 사유가 확정됐다.
- 정상 완료 시 보장: 차단·기처리도 원래 의견과 발행 항목을 잃지 않는다. 다른 파일과의 중복 여부를 결정하지 않는다.
- 실패 시 보장: 필수 인자 누락·중복 등 잘못된 호출은 `TypeError`로 실패한다. 입력과 외부 자료는 그대로다. 타입 주석과 의미 제약을 자동 생성자가 검사하지는 않는다.
- 사용자 책임: 소속 파일의 범위와 행 번호를 함께 사용하고, 대조 성공을 답변 승인으로 표시하지 않는다.

## 선언·생성 설정

```python
@dataclass(frozen=True, slots=True)
class FeedbackMatch:
    row: int
    item: PublishedItem
    choice: str
    text: str
    memo: str
    status: Literal["matched", "recheck", "handled", "blocked"]
    reasons: tuple[str, ...]
    current: CurrentEvidence | None
```

- 생성자: 선언 순서대로 모든 필드를 위치 또는 이름으로 받는 자동 생성자다. `None`을 허용한 자리도 생략하지 않는다.
- 생성 기능: Python 3.12의 `init=True, repr=True, eq=True, order=False, unsafe_hash=False`를 적용한다. 직접 작성한 메서드와 상속 필드는 없다.
- 변경·저장 방식: `frozen=True, slots=True, weakref_slot=False`다. 별도 인스턴스 사전 없이 선언한 슬롯에 보관한다.
- 호출·패턴 대응: `kw_only=False, match_args=True`다. 위치 패턴은 필드 선언 순서를 따른다.

## 필드

모두 인스턴스에 저장하는 필수 인자다. 기본값과 `default_factory`가 없고 고정 상수를 대신 넣지 않는다. 모든 필드가 생성·표시·동등 비교에 참여하고 해시 참여는 비교 설정을 따른다. 정렬 연산은 생성하지 않는다.

| 이름 | 타입 | 의미 | 제약 |
| --- | --- | --- | --- |
| `row` | `int` | 원래 행 번호 | 1부터 센다. `bool`은 제외한다. |
| `item` | `PublishedItem` | 일치한 발행 항목 | 출발 목록에서 참조 전체가 일치한 값이다. |
| `choice` | `str` | 선택한 코드 | 해당 항목의 선택지 또는 빈 문자열이다. |
| `text` | `str` | 직접 작성한 답변 | UTF-16 코드 단위 2,000 이하다. 빈 값도 허용한다. |
| `memo` | `str` | 원문 메모 | 답변과 독립적으로 같은 길이 제한을 적용한다. |
| `status` | `Literal["matched", "recheck", "handled", "blocked"]` | 현재 근거 판정 | 차례로 일치, 재확인, 기처리, 차단이다. |
| `reasons` | `tuple[str, ...]` | 판정 사유 | 상위 표의 적용 순서를 유지한다. |
| `current` | `CurrentEvidence \| None` | 현재 판본에서 읽은 근거 | 저장본 읽기 전 차단 또는 읽기 실패에만 `None`이다. |

## 필드 간 제약

- 선택이 없으면 답변과 메모 중 하나는 화면 공백을 제외하고 내용이 있어야 한다. 원래 앞뒤 공백과 줄바꿈은 남긴다.
- `matched`일 때만 사유가 비어 있다. `handled`의 첫 사유는 `ALREADY_HANDLED`다. 관련 지적만 닫힌 질문은 기처리가 될 수 없다.
- `current=None`이면 `blocked`다. 읽은 뒤의 차단은 확인한 현재 버전을 함께 남긴다.

## 생성·변경 규칙

1. 행 대조자가 발행 대조를 통과한 입력과 같은 판에서 조회한 근거를 사용해 사유를 결정한다. 파일에서 제외한 행으로 객체를 만들지 않는다.
2. 자동 생성자는 인자를 선언 순서대로 저장한다. 복사·정규화·후처리를 하지 않으므로 같은 객체를 넘긴 경우에만 참조를 공유한다.
3. 생성 후 필드 재대입과 삭제는 `FrozenInstanceError`로 거절한다. 참조한 객체의 내부 값도 변경하지 않는다.
4. 같은 클래스의 모든 필드로 동등성을 비교한다. 발행 항목의 사전 때문에 해시 키로 사용할 수 없다. 행 위치와 대상 키를 구분해 사용한다.

## 외부 형식

[../design.md](../design.md)의 `entries[row-1]`과 `item.ref, choice, text, memo`가 각각 대응한다. `status, reasons, current`는 계산 결과다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../design.md](../design.md) | ‘답변 파일과 파일 판정표’, ‘현재 근거 판정표’와 ‘결과 형식’을 따른다. | 형식과 값 계약 확정 | 자료형 구현 전 |
| [../01-publisheditem/design.md](../01-publisheditem/design.md) | 원문 위치와 발행 당시 해석을 읽는다. | 값 계약과 선언 준비 | 필드 선언 전 |
| [../04-currentevidence/design.md](../04-currentevidence/design.md) | 현재 확인한 값과 지적·칸 상태를 참조한다. | 값 계약과 선언 준비 | 필드 선언 전 |

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| FM-1 보류 | `hold`와 줄바꿈을 포함한 답변·메모 | 세 문자열을 원래대로 돌려준다. | UTF-8로 인코딩한 의견을 대조한다. |
| FM-2 기처리 | 새 버전에서 개별 지적이 닫히고 내용도 달라짐 | 기처리 사유 다음에 변경 사유가 남는다. | 원문과 사유 튜플 순서를 살핀다. |
| FM-3 조회 불가 | 경로가 없는 판의 메모만 있는 행 | `blocked`, `NO_CURRENT`, 현재 근거 `None`이다. | 행 번호·메모와 판정 필드를 확인한다. |
| FM-4 생성·불변 | 최소 유효 인자 전부, 마지막 필드 생략, 생성 후 첫 필드 재대입 | 위치·이름 호출 결과가 같고 생략은 `TypeError`, 재대입은 `FrozenInstanceError`다. 원래 값은 유지된다. | 두 호출 결과와 필드 순서, 예외 전후 값을 비교한다. |
