# spec_parser.review.figure_cases.figure_cases 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.review.figure_cases.figure_cases`이고 구현 위치는 [../../../../../../../src/spec_parser/review/figure_cases.py](../../../../../../../src/spec_parser/review/figure_cases.py)이다.
- 그림 단위로 직접 확인할 수 있는 후보를 기존 검토 묶음 순서로 제공한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../01-figurecase/design.md](../01-figurecase/design.md)에서 화면에 제시할 지적과 근거 계약을 따른다.
- [../../../01-types/44-snapshot/design.md](../../../01-types/44-snapshot/design.md)에서 검수 기록과 문서 계약을 따른다.
- [../../01-state/03-explain/design.md](../../01-state/03-explain/design.md)에서 검수 상태 계약을 따른다.
- [../../01-state/02-reviewevaluation/design.md](../../01-state/02-reviewevaluation/design.md)에서 활성 구조 지적 계약을 따른다.
- [../../07-triage/07-group_issues/design.md](../../07-triage/07-group_issues/design.md)에서 열린 지적 묶음 계약을 따른다.
- [../../../01-types/53-reviewerror/design.md](../../../01-types/53-reviewerror/design.md)에서 입력 무결성 오류 계약을 따른다.
- [../03-_figure_index/design.md](../03-_figure_index/design.md)에서 공유·위치 색인 계약을 따른다.
- [../15-_figure_case/design.md](../15-_figure_case/design.md)에서 한 그림의 판별 계약을 따른다.

## 사용 조건과 보장

- 사용 전 한 판의 검수 기록과 문서가 같은 버전이어야 한다. 내부 함수에는 검증된 판의 원문 위치·ID·지적을 넘긴다.
- 제시할 수 있는 후보의 튜플이다. 해당하지 않으면 비어 있다. 제외된 지적은 기존 검수 흐름에 그대로 남는다.
- 하나의 그림에 귀속할 수 없으면 해당 후보를 제외한다. 입력 무결성 오류는 ReviewError로 전파한다.
- 호출자가 앞뒤 원문 및 캡션과 그림 안의 글자를 모두 보여 주고, 사람이 확인한 각 그림과 판단 근거만 후속 절차에 전달한다.

## 호출 정의

```python
def figure_cases(snapshot: Snapshot) -> tuple[FigureCase, ...]:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `snapshot` | `Snapshot` | 위치 또는 이름 | 한 판의 검수 기록과 현재 문서 |

## 반환값

반환 타입은 `tuple[FigureCase, ...]`이다. 제시할 수 있는 후보의 튜플이다. 해당하지 않으면 비어 있다. 제외된 지적은 기존 검수 흐름에 그대로 남는다.

## 상태·외부 변화

문서·원문 조각·지적·지문과 기존 판독 및 승인 기록을 변경하지 않는다. 파일·네트워크 접근이나 AI 호출이 없다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../01-figurecase/design.md](../01-figurecase/design.md) | 화면에 제시할 지적과 근거 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/44-snapshot/design.md](../../../01-types/44-snapshot/design.md) | 검수 기록과 문서 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../01-state/03-explain/design.md](../../01-state/03-explain/design.md) | 검수 상태 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../01-state/02-reviewevaluation/design.md](../../01-state/02-reviewevaluation/design.md) | 활성 구조 지적 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../07-triage/07-group_issues/design.md](../../07-triage/07-group_issues/design.md) | 열린 지적 묶음 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/53-reviewerror/design.md](../../../01-types/53-reviewerror/design.md) | 입력 무결성 오류 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../03-_figure_index/design.md](../03-_figure_index/design.md) | 공유·위치 색인 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../15-_figure_case/design.md](../15-_figure_case/design.md) | 한 그림의 판별 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 현재 검수 상태·구조를 한 번에 평가하고 같은 호출의 활성 구조 지적을 재사용한다. 검수 실패는 별도 상태에서 다루고 원문 지적은 열린 항목 전체로 묶는다. 지적 ID가 없거나 자료가 잘못되면 무결성 오류로 중단한다.
2. 검증된 현재 구조와 지적·색인을 이용해 원래 묶음이 그림 하나만 가리키는 경우를 조사한다. 현재 구조와 원래 종류 확인이 모두 있고 앞선 보류 사유가 없는 경우만 남긴다.
3. 반환 순서는 원래의 쪽·묶음 순서다. 오직 사람이 검토할 선택지이며 해소·수정이나 승인 기록을 만들지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 한 판 | 겹치는 사례와 독립 그림이 섞여 있고 검수 실패가 있는 판 | 독립된 유효 후보만 반환 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 02 빈 입력 | 그림이 없는 문서 또는 모든 지적이 처리된 버전 | 빈 튜플 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 03 손상 | 잘못된 검수 상태나 지적 | 무결성 오류 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 04 검증 부담 | 열린 구조 지적과 과거 처리 기록이 함께 있는 문서 | 현재 구조 검증은 한 번, 과거 지적은 활성 목록에 다시 넣지 않음 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
