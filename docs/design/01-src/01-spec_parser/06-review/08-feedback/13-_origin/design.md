# spec_parser.review.feedback._Origin 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 자료형(dataclass)
- 이름: `spec_parser.review.feedback._Origin`
- 구현 위치: [../../../../../../../src/spec_parser/review/feedback.py](../../../../../../../src/spec_parser/review/feedback.py)
- 용도: 조회 가능한 한 발행 목록의 항목과 가능한 모든 화면 출처를 제공한다.
- Python 버전: 3.12 가상환경

## 참조 계약

- [../design.md](../design.md)의 ‘목록 식별과 포함 관계’에 따라 하나의 `(scope, bundle)`만 다룬다.
- [../01-publisheditem/design.md](../01-publisheditem/design.md)의 전체 값이 일치한 원문 항목을 사용한다.
- [../02-publishedlist/design.md](../02-publishedlist/design.md)의 화면 지문과 발행 순서를 사용한다.

## 사용 조건과 보장

- 사용 전 조건: 한 목록 키에 속하는 모든 화면의 순서와 값이 일치하고 다른 목록과의 모순이 없다.
- 정상 완료 시 보장: 한 출발 목록에서만 `(slug, id)`로 항목을 찾을 수 있다.
- 실패 시 보장: 필수 인자 누락·중복 등 잘못된 호출은 `TypeError`로 실패한다. 입력과 외부 자료는 그대로다. 타입 주석과 의미 제약을 자동 생성자가 검사하지는 않는다.
- 사용자 책임: 외부 색인의 키로 범위와 목록을 유지하고 사전을 변경하지 않는다.

## 선언·생성 설정

```python
@dataclass(frozen=True, slots=True)
class _Origin:
    items: dict[tuple[str, str], PublishedItem]
    screens: tuple[str, ...]
```

- 생성자: 선언 순서대로 모든 필드를 위치 또는 이름으로 받는 자동 생성자다. `None`을 허용한 자리도 생략하지 않는다.
- 생성 기능: Python 3.12의 `init=True, repr=True, eq=True, order=False, unsafe_hash=False`를 적용한다. 직접 작성한 메서드와 상속 필드는 없다.
- 변경·저장 방식: `frozen=True, slots=True, weakref_slot=False`다. 별도 인스턴스 사전 없이 선언한 슬롯에 보관한다.
- 호출·패턴 대응: `kw_only=False, match_args=True`다. 위치 패턴은 필드 선언 순서를 따른다.

## 필드

모두 인스턴스에 저장하는 필수 인자다. 기본값과 `default_factory`가 없고 고정 상수를 대신 넣지 않는다. 모든 필드가 생성·표시·동등 비교에 참여하고 해시 참여는 비교 설정을 따른다. 정렬 연산은 생성하지 않는다.

| 이름 | 타입 | 의미 | 제약 |
| --- | --- | --- | --- |
| `items` | `dict[tuple[str, str], PublishedItem]` | 판본과 항목 ID별 발행 항목 | 빈 화면은 빈 사전이다. 삽입 순서는 발행 순서다. |
| `screens` | `tuple[str, ...]` | 출처가 될 수 있는 모든 화면 지문 | 중복을 제거한 오름차순이며 하나 이상이다. |

## 필드 간 제약

- 각 키는 값의 `ref.slug, ref.id`와 같다. 빈 화면도 지문을 유지한다.

## 생성·변경 규칙

1. 발행 색인을 만드는 쪽에서 키 중복과 항목 모순을 모두 검사한다. 모호하면 이 객체를 외부 색인에 넣지 않는다.
2. 자동 생성자는 인자를 선언 순서대로 저장한다. 복사·정규화·후처리를 하지 않으므로 같은 객체를 넘긴 경우에만 참조를 공유한다.
3. 생성 후 필드 재대입과 삭제는 `FrozenInstanceError`로 거절한다. 참조한 객체의 내부 값도 변경하지 않는다.
4. 같은 클래스의 모든 필드로 동등성을 비교한다. 사전을 포함하므로 해시 키로 사용하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../design.md](../design.md) | ‘목록 식별과 포함 관계’에 따라 하나의 `(scope, bundle)`만 다룬다. | 형식과 값 계약 확정 | 자료형 구현 전 |
| [../01-publisheditem/design.md](../01-publisheditem/design.md) | 전체 값이 일치한 원문 항목을 사용한다. | 값 계약과 선언 준비 | 필드 선언 전 |
| [../02-publishedlist/design.md](../02-publishedlist/design.md) | 화면 지문과 발행 순서를 사용한다. | 값 계약과 선언 준비 | 필드 선언 전 |

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| OR-1 출처 합치기 | 빈 목록의 화면 둘에 중복 입력 한 개 | 항목은 없고 서로 다른 화면 지문 둘만 남는다. | 항목 수와 화면 지문 순서를 대조한다. |
| OR-2 생성·불변 | 최소 유효 인자 전부, 마지막 필드 생략, 생성 후 첫 필드 재대입 | 위치·이름 호출 결과가 같고 생략은 `TypeError`, 재대입은 `FrozenInstanceError`다. 원래 값은 유지된다. | 두 호출 결과와 필드 순서, 예외 전후 값을 비교한다. |
