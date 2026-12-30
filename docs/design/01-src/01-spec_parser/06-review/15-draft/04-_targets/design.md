# spec_parser.review.draft._targets 설계

상위 [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.draft._targets`
- 구현 위치: [../../../../../../../src/spec_parser/review/draft.py](../../../../../../../src/spec_parser/review/draft.py)
- 동작: 현재 판의 의견을 범위와 지적으로 색인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 실행 환경을 따른다. 호출할 때 필요한 값은 아래 매개변수로 받는다.

## 참조 계약

- [../design.md](../design.md) · 사람이 선택한 검수 의견으로 한 판의 수정안 구성
- [../../09-feedback_report/design.md](../../09-feedback_report/design.md) · 한 번의 대조 결과·의견과 전체 출처

## 사용 조건과 보장

- 사용 전 조건: 아래 매개변수에 지정한 값과 참조 계약을 따른다.
- 정상 완료 시 보장: 지정한 판본의 범위와 개별 ID에 대응하는 항목이다.
- 실패 시 보장: 입력·선택·변경 오류는 INVALID_CORRECTION의 경로와 사유를, 버전 차이는 STALE_SNAPSHOT을 전달한다. 부분 초안·게시·실제 승인은 없다.
- 호출자 책임: 검사에 실패한 중간 값을 결과에 포함하지 않는다.

## 호출 정의

```python
def _targets(report: FeedbackReport, slug: str) -> dict[tuple[str, str], FeedbackTarget]:
```

암묵적으로 전달되는 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `report` | `FeedbackReport` | 위치 또는 이름 | 동일한 실행에서 대조한 의견 보고서 |
| `slug` | `str` | 위치 또는 이름 | 보고서에서 명시적으로 선택한 비어 있지 않은 판본 식별자 |

## 반환값

`dict[tuple[str, str], FeedbackTarget]` · 지정한 판본의 범위와 개별 ID에 대응하는 항목이다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../09-feedback_report/design.md](../../09-feedback_report/design.md) | 한 번의 대조 결과·의견과 전체 출처 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |

## 상세 동작

1. 보고서의 대상 중 지정한 판의 항목만 고른다. 범위와 개별 ID로 사전을 만든다. 한 보고서에는 이 키마다 한 묶음만 있다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _targets-1 동일 지적 | 서로 다른 판의 같은 ID | 선택한 판의 의견만 포함한다. | 두 판의 출처를 대조한다. |
