# spec_parser.review.feedback_report.FeedbackTarget 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 자료형(dataclass)
- 이름: `spec_parser.review.feedback_report.FeedbackTarget`
- 구현 위치: [../../../../../../../src/spec_parser/review/feedback_report.py](../../../../../../../src/spec_parser/review/feedback_report.py)
- 용도: 발행 항목 하나에서 확인한 근거와 의견, 중복·충돌 및 검토 표시를 유지한다.
- Python 버전: 3.12 가상환경

## 참조 계약

- [../design.md](../design.md)의 ‘대상과 의견 구분’과 ‘항목별 표시’에 따라 대상과 표식을 정한다.
- [../../08-feedback/01-publisheditem/design.md](../../08-feedback/01-publisheditem/design.md)의 위치·해석과 선택지를 사용한다.
- [../../08-feedback/04-currentevidence/design.md](../../08-feedback/04-currentevidence/design.md)의 현재 읽은 값을 보존한다.
- [../../08-feedback/05-feedbackmatch/design.md](../../08-feedback/05-feedbackmatch/design.md)의 현재 판정과 사유를 사용한다.
- [../01-feedbackopinion/design.md](../01-feedbackopinion/design.md)의 서로 다른 의견과 출처를 담는다.

## 사용 조건과 보장

- 사용 전 조건: 같은 대상 키의 유효 행들이 발행 항목과 현재 결과를 공유한다.
- 정상 완료 시 보장: 서로 다른 의견을 모두 포함하되 지적의 현재 상태는 한 번만 둔다.
- 실패 시 보장: 필수 인자 누락·중복 등 잘못된 호출은 `TypeError`로 실패한다. 입력과 외부 자료는 그대로다. 타입 주석과 의미 제약을 자동 생성자가 검사하지는 않는다.
- 사용자 책임: 공유한 발행 항목·근거에는 쓰지 않는다. 별도 질문은 연결 지적과 따로 집계한다.

## 선언·생성 설정

```python
@dataclass(frozen=True, slots=True)
class FeedbackTarget:
    scope: Literal["edition", "cells", "source"]
    item: PublishedItem
    status: Literal["matched", "recheck", "handled", "blocked"]
    reasons: tuple[str, ...]
    current: CurrentEvidence | None
    opinions: tuple[FeedbackOpinion, ...]
    flags: tuple[str, ...]
```

- 생성자: 선언 순서대로 모든 필드를 위치 또는 이름으로 받는 자동 생성자다. `None`을 허용한 자리도 생략하지 않는다.
- 생성 기능: Python 3.12의 `init=True, repr=True, eq=True, order=False, unsafe_hash=False`를 적용한다. 직접 작성한 메서드와 상속 필드는 없다.
- 변경·저장 방식: `frozen=True, slots=True, weakref_slot=False`다. 별도 인스턴스 사전 없이 선언한 슬롯에 보관한다.
- 호출·패턴 대응: `kw_only=False, match_args=True`다. 위치 패턴은 필드 선언 순서를 따른다.

## 필드

모두 인스턴스에 저장하는 필수 인자다. 기본값과 `default_factory`가 없고 고정 상수를 대신 넣지 않는다. 모든 필드가 생성·표시·동등 비교에 참여하고 해시 참여는 비교 설정을 따른다. 정렬 연산은 생성하지 않는다.

| 이름 | 타입 | 의미 | 제약 |
| --- | --- | --- | --- |
| `scope` | `Literal["edition", "cells", "source"]` | 원래 답변 범위 | 출발 목록이 달라도 범위가 같아야 한다. |
| `item` | `PublishedItem` | 해당 원문 | 같은 판본과 항목의 발행 값이다. |
| `status` | `Literal["matched", "recheck", "handled", "blocked"]` | 현재 근거 판정 | 대조한 행의 판정이다. |
| `reasons` | `tuple[str, ...]` | 현재 사유들 | 대조한 순서를 유지한다. |
| `current` | `CurrentEvidence \| None` | 현재 저장 근거 | 조회 전 차단·읽기 실패에만 `None`이다. |
| `opinions` | `tuple[FeedbackOpinion, ...]` | 고유 의견 전부 | 하나 이상이고 의견 원문 세 값의 사전순이다. |
| `flags` | `tuple[str, ...]` | 검토할 표시 | 상위 `_FLAGS` 순서대로 해당 값만 한 번씩 둔다. 비어도 된다. |

## 필드 간 제약

- `scope, item.ref.slug, item.ref.id`가 대상 키다. 모든 의견 출처에서 동일해야 한다.
- 충돌과 중복은 함께 나타날 수 있다. `correction_review`는 충돌·보류·메모만·추가 대조·현재 재확인·기처리·차단·질문과 함께 있을 수 없다.

## 생성·변경 규칙

1. 집계자가 같은 대상의 발행 값과 현재 근거를 대조하고 의견과 표시를 계산한 뒤 생성한다. 모순된 대조 결과를 섞으면 생성 전에 `ValueError`로 중단한다.
2. 자동 생성자는 인자를 선언 순서대로 저장한다. 복사·정규화·후처리를 하지 않으므로 같은 객체를 넘긴 경우에만 참조를 공유한다.
3. 생성 후 필드 재대입과 삭제는 `FrozenInstanceError`로 거절한다. 참조한 객체의 내부 값도 변경하지 않는다.
4. 같은 클래스의 모든 필드로 동등성을 비교한다. 발행 항목에 사전이 있어 해시 키로 쓰지 않는다. 대상 키로 조회한다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../design.md](../design.md) | ‘대상과 의견 구분’과 ‘항목별 표시’에 따라 대상과 표식을 정한다. | 형식과 값 계약 확정 | 자료형 구현 전 |
| [../../08-feedback/01-publisheditem/design.md](../../08-feedback/01-publisheditem/design.md) | 위치·해석과 선택지를 사용한다. | 값 계약과 선언 준비 | 필드 선언 전 |
| [../../08-feedback/04-currentevidence/design.md](../../08-feedback/04-currentevidence/design.md) | 현재 읽은 값을 보존한다. | 값 계약과 선언 준비 | 필드 선언 전 |
| [../../08-feedback/05-feedbackmatch/design.md](../../08-feedback/05-feedbackmatch/design.md) | 현재 판정과 사유를 사용한다. | 값 계약과 선언 준비 | 필드 선언 전 |
| [../01-feedbackopinion/design.md](../01-feedbackopinion/design.md) | 서로 다른 의견과 출처를 담는다. | 값 계약과 선언 준비 | 필드 선언 전 |

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| BT-1 상충 | A·A·B 세 행에서 두 의견 | 중복과 충돌이 같이 표시되고 수정 검토 표시는 없다. | 출처 3개와 구분값 순서를 검사한다. |
| BT-2 다른 판 | 같은 ID와 같은 선택이 다른 판에 존재 | 서로 다른 대상이다. | 판본별 원문과 의견을 비교한다. |
| BT-3 생성·불변 | 최소 유효 인자 전부, 마지막 필드 생략, 생성 후 첫 필드 재대입 | 위치·이름 호출 결과가 같고 생략은 `TypeError`, 재대입은 `FrozenInstanceError`다. 원래 값은 유지된다. | 두 호출 결과와 필드 순서, 예외 전후 값을 비교한다. |
