# spec_parser.review.feedback_report._flags 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.feedback_report._flags`
- 구현 위치: [../../../../../../../src/spec_parser/review/feedback_report.py](../../../../../../../src/spec_parser/review/feedback_report.py)
- 동작: 한 항목에서 동시에 나타나는 중복·충돌·메모 차이와 의견 종류를 판별한다.
- 호출 형태: 모듈의 일반 함수
- 실행 형태: 동기 호출

## 참조 계약

- [../design.md](../design.md)의 ‘항목별 표시’의 조건과 `_FLAGS` 순서를 적용한다.
- [../01-feedbackopinion/design.md](../01-feedbackopinion/design.md)의 종류와 같은 의견의 모든 출처를 읽는다.
- [../../08-feedback/05-feedbackmatch/design.md](../../08-feedback/05-feedbackmatch/design.md)의 사용자가 선택한 코드와 원래 서술을 읽는다.

## 사용 조건과 보장

- 사용 전 조건: 고유 의견이 하나 이상이고 같은 항목의 현재 판정이 확정됐다.
- 정상 완료 시 보장: 사람이 수정 필요성을 검토할 수 있는 경우만 따로 표시한다.
- 실패 시 보장: 계약에 없는 예외는 그대로 전달한다. 입력과 외부 자료를 변경하지 않는다.
- 호출자 책임: 표시끼리 겹칠 수 있으므로 표시 수를 대상 총수로 사용하지 않는다.

## 호출 정의

```python
def _flags(
    scope: Literal["edition", "cells", "source"],
    status: str,
    opinions: tuple[FeedbackOpinion, ...],
) -> tuple[str, ...]:
```

암묵적인 수신 객체가 없다. 모든 인자는 위치 또는 이름으로 한 번씩 전달한다. 기본값과 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미 | 제약 |
| --- | --- | --- | --- | --- |
| `scope` | `Literal["edition", "cells", "source"]` | 위치 또는 이름 | 출발 화면의 범위 | 파일 대조를 통과한 범위다. |
| `status` | `str` | 위치 또는 이름 | 대조한 항목의 현재 상태 | 네 가지 대조 판정 중 하나다. |
| `opinions` | `tuple[FeedbackOpinion, ...]` | 위치 또는 이름 | 한 대상의 서로 다른 의견 | 원래 문구 세 값으로 묶은 의견이 한 개 이상이다. |

## 반환값

`tuple[str, ...]`을 반환한다. 해당하는 모든 표시를 고정된 순서로 반환한다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../design.md](../design.md) | ‘항목별 표시’의 조건과 `_FLAGS` 순서를 적용한다. | 공통 계약과 필요한 상수 확정 | 함수 구현 전 |
| [../01-feedbackopinion/design.md](../01-feedbackopinion/design.md) | 종류와 같은 의견의 모든 출처를 읽는다. | 값 계약과 선언 준비 | 함수 구현 전 |
| [../../08-feedback/05-feedbackmatch/design.md](../../08-feedback/05-feedbackmatch/design.md) | 사용자가 선택한 코드와 원래 서술을 읽는다. | 값 계약과 선언 준비 | 함수 구현 전 |

## 상세 동작

1. `hold, compare, note, direct` 중 실제 의견에 있는 종류를 모은다. 의견 중 하나라도 출처가 둘 이상이면 `duplicate`를 추가한다.
2. 고유 의견이 둘 이상이면 `conflict`를 추가한다. 그중 `(choice, text)`의 고유 수가 의견 수보다 작으면 `memo_difference`도 추가한다.
3. 의견이 하나뿐이고 범위가 `source` 이외이며 판정이 `matched`이고 의견이 `change` 또는 `direct`이면 `correction_review`를 추가한다.
4. `_FLAGS` 순서로 모은 값만 걸러 튜플로 반환한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| F07-1 중복과 메모 | 같은 선택·서술의 메모 두 가지, 그중 한 의견 두 출처 | 중복·충돌·메모 차이가 모두 표시된다. | 세 표시의 순서와 수정 검토 제외를 확인한다. |
| F07-2 수정 검토 | 같은 판본 지적의 변경 의견 두 번과 독립 질문의 직접 답변 | 지적은 중복과 수정 검토, 질문은 직접 답변만 표시한다. | 현재 상태를 바꿔 `matched` 이외의 제외를 확인한다. |
| F07-3 보류·추가 대조 | 서술이 있는 두 종류의 의견 | 충돌과 두 종류를 모두 유지한다. | 입력 순서를 뒤집어 비교한다. |
