# spec_parser.review.feedback._Entry 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 자료형(dataclass)
- 이름: `spec_parser.review.feedback._Entry`
- 구현 위치: [../../../../../../../src/spec_parser/review/feedback.py](../../../../../../../src/spec_parser/review/feedback.py)
- 용도: 발행 대조에 성공한 행을 현재 버전 조회 전까지 보관한다.
- Python 버전: 3.12 가상환경

## 참조 계약

- [../design.md](../design.md)의 ‘답변 파일과 파일 판정표’에서 한 행의 선택·문구를 확인한다.
- [../01-publisheditem/design.md](../01-publisheditem/design.md)의 발행 항목을 그대로 참조한다.

## 사용 조건과 보장

- 사용 전 조건: 해당 행까지 유효하며 출발 목록이 확정됐다.
- 정상 완료 시 보장: 출처와 의견이 보존된다. 파일 전체 통과 여부와 현재 상태는 미정이다.
- 실패 시 보장: 필수 인자 누락·중복 등 잘못된 호출은 `TypeError`로 실패한다. 입력과 외부 자료는 그대로다. 타입 주석과 의미 제약을 자동 생성자가 검사하지는 않는다.
- 사용자 책임: 같은 파일의 후속 행이 실패하면 앞서 만든 행도 모두 폐기한다.

## 선언·생성 설정

```python
@dataclass(frozen=True, slots=True)
class _Entry:
    number: int
    row: int
    scope: Literal["edition", "cells", "source"]
    item: PublishedItem
    choice: str
    text: str
    memo: str
```

- 생성자: 선언 순서대로 모든 필드를 위치 또는 이름으로 받는 자동 생성자다. `None`을 허용한 자리도 생략하지 않는다.
- 생성 기능: Python 3.12의 `init=True, repr=True, eq=True, order=False, unsafe_hash=False`를 적용한다. 직접 작성한 메서드와 상속 필드는 없다.
- 변경·저장 방식: `frozen=True, slots=True, weakref_slot=False`다. 별도 인스턴스 사전 없이 선언한 슬롯에 보관한다.
- 호출·패턴 대응: `kw_only=False, match_args=True`다. 위치 패턴은 필드 선언 순서를 따른다.

## 필드

모두 인스턴스에 저장하는 필수 인자다. 기본값과 `default_factory`가 없고 고정 상수를 대신 넣지 않는다. 모든 필드가 생성·표시·동등 비교에 참여하고 해시 참여는 비교 설정을 따른다. 정렬 연산은 생성하지 않는다.

| 이름 | 타입 | 의미 | 제약 |
| --- | --- | --- | --- |
| `number` | `int` | 입력 파일 순번 | 1 이상이다. |
| `row` | `int` | 파일 안의 행 번호 | 1 이상이다. |
| `scope` | `Literal["edition", "cells", "source"]` | 검증된 출발 화면 범위 | 소속 파일의 값이다. |
| `item` | `PublishedItem` | 출발 목록의 일치 항목 | 해당 범위의 참조 전체가 일치한다. |
| `choice` | `str` | 선택 | 빈 값 또는 항목이 허용하는 코드다. |
| `text` | `str` | 서술 | 입력의 공백을 포함한다. |
| `memo` | `str` | 메모 | 빈 값도 보존한다. |

## 필드 간 제약

- `number, row`는 한 호출 안에서 유일하다. 동일한 대상·의견도 파일 순번이 다르면 별도 행이다.

## 생성·변경 규칙

1. 행 검사자가 세 문자열의 길이·내용을 검사하고 원문을 그대로 저장한다.
2. 자동 생성자는 인자를 선언 순서대로 저장한다. 복사·정규화·후처리를 하지 않으므로 같은 객체를 넘긴 경우에만 참조를 공유한다.
3. 생성 후 필드 재대입과 삭제는 `FrozenInstanceError`로 거절한다. 참조한 객체의 내부 값도 변경하지 않는다.
4. 같은 클래스의 모든 필드로 동등성을 비교한다. 항목이 사전을 포함하므로 해시에는 파일 순번과 행 번호 쌍을 사용한다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../design.md](../design.md) | ‘답변 파일과 파일 판정표’에서 한 행의 선택·문구를 확인한다. | 형식과 값 계약 확정 | 자료형 구현 전 |
| [../01-publisheditem/design.md](../01-publisheditem/design.md) | 발행 항목을 그대로 참조한다. | 값 계약과 선언 준비 | 필드 선언 전 |

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| EN-1 동일한 의견 | 다른 파일에서 같은 참조와 의견을 읽음 | 두 객체는 파일 순번이 다르다. | 대상 키와 출처를 분리해 비교한다. |
| EN-2 생성·불변 | 최소 유효 인자 전부, 마지막 필드 생략, 생성 후 첫 필드 재대입 | 위치·이름 호출 결과가 같고 생략은 `TypeError`, 재대입은 `FrozenInstanceError`다. 원래 값은 유지된다. | 두 호출 결과와 필드 순서, 예외 전후 값을 비교한다. |
