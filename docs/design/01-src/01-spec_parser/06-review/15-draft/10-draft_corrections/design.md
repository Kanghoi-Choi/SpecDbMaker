# spec_parser.review.draft.draft_corrections 설계

상위 [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.draft.draft_corrections`
- 구현 위치: [../../../../../../../src/spec_parser/review/draft.py](../../../../../../../src/spec_parser/review/draft.py)
- 동작: 선택한 검수 의견으로 표준 수정안 한 개를 만든다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 실행 환경을 따른다. 호출할 때 필요한 값은 아래 매개변수로 받는다.

## 참조 계약

- [../design.md](../design.md) · 사람이 선택한 검수 의견으로 한 판의 수정안 구성
- [../../09-feedback_report/design.md](../../09-feedback_report/design.md) · 한 번의 대조 결과·의견과 전체 출처
- [../../08-feedback/design.md](../../08-feedback/design.md) · 원문·항목·발행 버전·현재 판정과 정규 JSON
- [../../../01-types/42-correctionset/design.md](../../../01-types/42-correctionset/design.md) · 한 판의 다섯 필드와 변경·처리 구조
- [../../12-correction_io/design.md](../../12-correction_io/design.md) · 중첩 변경과 처리 전체 복원
- [../01-draftchoice/design.md](../01-draftchoice/design.md) · 원문과 대조해 선택한 의견과 처리 의도
- [../04-_targets/design.md](../04-_targets/design.md) · 현재 판의 의견을 범위와 지적으로 색인한다.
- [../09-_select/design.md](../09-_select/design.md) · 하나의 판본에서 개별 지적을 명시한 처리로 변환한다.
- [../08-_combine/design.md](../08-_combine/design.md) · 사람의 전체 변경과 자동 구성한 빈칸을 충돌 없이 결합한다.

## 사용 조건과 보장

- 사용 전 조건: 선택한 파일로 새로 대조한 보고서와 그때의 현재 판본, 직접 정한 수정자·선택·이유·근거를 사용한다.
- 정상 완료 시 보장: 사람이 선택한 처리와 전체 변경이 들어 있는 표준 다섯 필드의 초안이다. 실제 유효성 확인은 preview_corrections가 맡는다.
- 실패 시 보장: 입력·선택·변경 오류는 INVALID_CORRECTION의 경로와 사유를, 버전 차이는 STALE_SNAPSHOT을 전달한다. 부분 초안·게시·실제 승인은 없다.
- 호출자 책임: 사람이 해당 원문 조각과 의견의 의미를 대조한다. 실제 반영은 별도 작업이다. 일반 변경은 필요한 전체 객체와 관련 변경을 직접 제공한다.

## 호출 정의

```python
def draft_corrections(
    base: StoredSnapshot,
    report: FeedbackReport,
    slug: str,
    actor: str,
    choices: tuple[DraftChoice, ...],
    changes: tuple[Change, ...] = (),
) -> CorrectionSet:
```

암묵적으로 전달되는 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `base` | `StoredSnapshot` | 위치 또는 이름 | read_bundle로 확인한 현재 저장본과 원문 |
| `report` | `FeedbackReport` | 위치 또는 이름 | 동일한 실행에서 대조한 의견 보고서 |
| `slug` | `str` | 위치 또는 이름 | 보고서에서 명시적으로 선택한 비어 있지 않은 판본 식별자 |
| `actor` | `str` | 위치 또는 이름 | 공백만으로 구성되지 않은 실제 수정자 표시 |
| `choices` | `tuple[DraftChoice, ...]` | 위치 또는 이름 | 입력 순서의 개별 의견과 사람의 처리 선택, 한 건 이상 |

### 기본값이 있는 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약·기본값 |
| --- | --- | --- | --- |
| `changes` | `tuple[Change, ...]` | 위치 또는 이름 | 기본값은 빈 튜플이다. fixed에는 사람이 지정한 완전한 변경이 필요하다. |

## 반환값

`CorrectionSet` · 사람이 선택한 처리와 전체 변경이 들어 있는 표준 다섯 필드의 초안이다. 실제 유효성 확인은 preview_corrections가 맡는다.

## 외부 형식

표준 수정 형식만 사용한다. 선택과 원래 파일 출처는 넣지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../09-feedback_report/design.md](../../09-feedback_report/design.md) | 한 번의 대조 결과·의견과 전체 출처 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../08-feedback/design.md](../../08-feedback/design.md) | 원문·항목·발행 버전·현재 판정과 정규 JSON | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../../01-types/42-correctionset/design.md](../../../01-types/42-correctionset/design.md) | 한 판의 다섯 필드와 변경·처리 구조 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../12-correction_io/design.md](../../12-correction_io/design.md) | 중첩 변경과 처리 전체 복원 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../01-draftchoice/design.md](../01-draftchoice/design.md) | 원문과 대조해 선택한 의견과 처리 의도 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../04-_targets/design.md](../04-_targets/design.md) | 현재 판의 의견을 범위와 지적으로 색인한다. | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../09-_select/design.md](../09-_select/design.md) | 하나의 판본에서 개별 지적을 명시한 처리로 변환한다. | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../08-_combine/design.md](../08-_combine/design.md) | 사람의 전체 변경과 자동 구성한 빈칸을 충돌 없이 결합한다. | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |

## 상세 동작

1. 수정자와 판본이 공백뿐이거나 선택이 비어 있으면 거절한다. 선택과 변경은 지정한 자료형의 튜플이어야 한다. changes를 생략하면 빈 튜플이다.
2. 한 판으로 대상을 좁혀 처리와 빈칸을 구성한다. 직접 변경을 뜻하는 fixed에 변경이 없으면 COMPLETE_CHANGE_REQUIRED를 반환한다.
3. 변경을 결합하고 버전 1과 현재 저장 ID·수정자를 사용해 수정안을 만든다. 정규 JSON과 공통 복원 경계를 통과한 초안만 반환한다. 잘못된 입력 형식은 SCHEMA로 변환한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| draft_corrections-1 의도 | 같은 의견을 골라도 다른 수정자·이유 | 사람이 지정한 값으로만 작성한다. | 의견 메모와 별도 작성 값을 확인한다. |
| draft_corrections-2 자료 | 수정 의견만 있고 전체 변경 없음 | 완전한 변경 요구 | 빈칸으로 명시한 요청과 비교한다. |
