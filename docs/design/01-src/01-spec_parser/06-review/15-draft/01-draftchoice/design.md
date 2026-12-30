# spec_parser.review.draft.DraftChoice 설계

상위 [../design.md](../design.md)

## 요약

- 종류: 자료형(dataclass)
- 이름: `spec_parser.review.draft.DraftChoice`
- 구현 위치: [../../../../../../../src/spec_parser/review/draft.py](../../../../../../../src/spec_parser/review/draft.py)
- 용도: 원문과 대조해 선택한 의견과 처리 의도
- Python 버전: 3.12

## 범위·전제·실행 환경

[../design.md](../design.md)의 실행 환경을 따른다. 별도의 파일이나 실행 상태를 요구하지 않는다.

## 참조 계약

- [../design.md](../design.md) · 사람이 선택한 검수 의견으로 한 판의 수정안 구성
- [../../09-feedback_report/design.md](../../09-feedback_report/design.md) · 한 번의 대조 결과·의견과 전체 출처
- [../../../01-types/42-correctionset/design.md](../../../01-types/42-correctionset/design.md) · 한 판의 다섯 필드와 변경·처리 구조

## 사용 조건과 보장

- 사용 전 조건: 아래 선언의 필수 필드와 해당 값의 제약을 확인한다.
- 정상 완료 시 보장: 선택한 의견은 같은 판본·범위·지적의 의견이어야 한다. empty는 cells 전용이며 fixed에는 전체 변경이 필요하다.
- 실패 시 보장: 인자가 누락되면 객체를 만들 수 없다. 생성 실패로 파일이나 전달된 값을 변경하지 않는다.
- 사용자 책임: 생성한 필드와 내부 자료는 읽기 전용으로 취급한다.

## 선언·생성 설정

```python
@dataclass(frozen=True, slots=True)
class DraftChoice:
    scope: Literal["edition", "cells"]
    issue_id: str
    opinion: FeedbackOpinion
    action: Literal["empty", "fixed", "rejected"]
    reason: str
    evidence: tuple[Fragment, ...]
```

- 생성자: 자동 생성한다. 모든 필드를 선언 순서대로 위치 또는 이름으로 제공한다.
- 생성 기능: init·repr·eq는 True, order·unsafe_hash는 False다. 모든 필드가 생성·표시·동등 비교에 참여하고 해시는 비교 필드를 따른다.
- 변경·저장 방식: frozen·slots는 True, weakref_slot은 False다. 직접 작성한 메서드나 상속 필드는 없다.
- 호출·패턴 대응: kw_only는 False, match_args는 True다. 선언 순서대로 위치 패턴에 대응한다.

## 필드

| 필드 | 타입 | 의미와 제약 | 제공·접근 |
| --- | --- | --- | --- |
| `scope` | `Literal["edition", "cells"]` | 판별 지적 또는 미판독 셀 | 필수 · 위치 또는 이름 |
| `issue_id` | `str` | 질문과 구분되는 개별 지적 ID | 필수 · 위치 또는 이름 |
| `opinion` | `FeedbackOpinion` | 대조 보고서에서 고른 의견 한 개와 해당 출처 | 필수 · 위치 또는 이름 |
| `action` | `Literal["empty", "fixed", "rejected"]` | 빈칸으로 확정, 직접 지정한 변경, 근거 있는 오판 기각 중 한 개 | 필수 · 위치 또는 이름 |
| `reason` | `str` | 사람이 별도로 입력한 비어 있지 않은 처리 이유 | 필수 · 위치 또는 이름 |
| `evidence` | `tuple[Fragment, ...]` | 직접 선택한 원문 위치 한 개 이상 | 필수 · 위치 또는 이름 |

모든 행은 인스턴스 필드이며 기본값·팩터리가 없다. 생성자가 전달받은 값을 그대로 보관한다. 생성 기능은 위 공통 설정을 따른다.

## 필드 간 제약

선택한 의견은 같은 판본·범위·지적의 의견이어야 한다. empty는 cells 전용이며 fixed에는 전체 변경이 필요하다.

## 생성·변경 규칙

생성자는 의미를 검사하지 않는다. draft_corrections와 미리보기에서 입력 관계와 근거를 차례로 확인한다. 생성 뒤 필드 재대입과 내부 컨테이너 수정을 금한다. 동등 비교는 모든 필드에 적용한다. 정렬과 해시 가능성은 보장하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../09-feedback_report/design.md](../../09-feedback_report/design.md) | 한 번의 대조 결과·의견과 전체 출처 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../../01-types/42-correctionset/design.md](../../../01-types/42-correctionset/design.md) | 한 판의 다섯 필드와 변경·처리 구조 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| DraftChoice-1 의도 | 메모만 있는 응답 | 처리를 만들 수 없다. | 표시한 선택과 구성 결과를 대조한다. |
