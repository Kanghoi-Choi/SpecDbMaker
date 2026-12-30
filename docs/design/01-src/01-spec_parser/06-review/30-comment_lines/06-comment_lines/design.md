# spec_parser.review.comment_lines.comment_lines 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.review.comment_lines.comment_lines`이고 구현 위치는 [../../../../../../../src/spec_parser/review/comment_lines.py](../../../../../../../src/spec_parser/review/comment_lines.py)이다.
- SPDM에서 직접 확인할 수 있는 기울인 주석과 문자별 지적을 찾는다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../01-commentline/design.md](../01-commentline/design.md)에서 하나의 원문 주석과 모든 지적 계약을 따른다.
- [../../../01-types/44-snapshot/design.md](../../../01-types/44-snapshot/design.md)에서 현재 판의 입력 계약을 따른다.
- [../../../01-types/53-reviewerror/design.md](../../../01-types/53-reviewerror/design.md)에서 무결성 오류 계약을 따른다.
- [../../01-state/03-explain/design.md](../../01-state/03-explain/design.md)에서 구조 지적과 현재 상태 계약을 따른다.
- [../../01-state/02-reviewevaluation/design.md](../../01-state/02-reviewevaluation/design.md)에서 같은 호출의 검수 결과 계약을 따른다.
- [../../28-figure_cases/03-_figure_index/design.md](../../28-figure_cases/03-_figure_index/design.md)에서 자산·지적·원문 사용과 검수 실패 계약을 따른다.
- [../../07-triage/07-group_issues/design.md](../../07-triage/07-group_issues/design.md)에서 한 대상의 모든 지적 계약을 따른다.
- [../05-_comment_group/design.md](../05-_comment_group/design.md)에서 원문 주석 줄 선별 계약을 따른다.

## 사용 조건과 보장

- 사용 전 현재 판의 검수 기록과 문서 및 원문 지적이 일치한다. 내부 함수에는 검증된 판의 자료를 전달한다.
- 원래 쪽과 전체 묶음의 순서대로, 한 상자에서는 줄 순서로 반환한다. 대상이 없거나 다른 규격이면 빈 튜플이다.
- 후보의 위치·번호·소유나 지적과 일치하지 않으면 해당 범위를 보류한다. 판의 무결성 오류는 ReviewError로 전파한다.
- 호출자가 원문 쪽·제목·상자·해당 줄과 공백을 포함한 내용을 보여 주고 한 줄마다 사람이 확인하도록 한다. 사람이 판단할 수 없는 줄은 기존 검수에서 따로 확인한다.

## 호출 정의

```python
def comment_lines(snapshot: Snapshot) -> tuple[CommentLine, ...]:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `snapshot` | `Snapshot` | 위치 또는 이름 | 원문 지적과 판독·사람의 결정이 함께 든 현재 판 |

## 반환값

반환 타입은 `tuple[CommentLine, ...]`이다. 원래 쪽과 전체 묶음의 순서대로, 한 상자에서는 줄 순서로 반환한다. 대상이 없거나 다른 규격이면 빈 튜플이다.

## 상태·외부 변화

판독이나 수정·승인을 실행하지 않는다. 읽은 문서와 검수 상태를 바꾸지 않고 파일·네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../01-commentline/design.md](../01-commentline/design.md) | 하나의 원문 주석과 모든 지적 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/44-snapshot/design.md](../../../01-types/44-snapshot/design.md) | 현재 판의 입력 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/53-reviewerror/design.md](../../../01-types/53-reviewerror/design.md) | 무결성 오류 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../01-state/03-explain/design.md](../../01-state/03-explain/design.md) | 구조 지적과 현재 상태 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../01-state/02-reviewevaluation/design.md](../../01-state/02-reviewevaluation/design.md) | 같은 호출의 검수 결과 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../28-figure_cases/03-_figure_index/design.md](../../28-figure_cases/03-_figure_index/design.md) | 자산·지적·원문 사용과 검수 실패 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../07-triage/07-group_issues/design.md](../../07-triage/07-group_issues/design.md) | 한 대상의 모든 지적 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../05-_comment_group/design.md](../05-_comment_group/design.md) | 원문 주석 줄 선별 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 현재 판의 무결성 및 활성 구조와 지문을 한 번 계산한다. SPDM에서 한 개의 미확정 그림에 속하는 지적을 찾는다.
2. 전체 원문 번호와 이력을 사용하기 위해 이전에 처리한 문자도 대조에 포함한다. 상자와 주석의 근거가 모두 확인된 줄만 모아 반환한다. 그림 확정 후보와 혼동하지 않도록 제목이 있는 해당 코드 예시만 허용한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 한 판 | 여러 기울인 주석과 관련 없는 본문 | 대상 줄만 제시하고 모든 상태 불변 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 02 다른 규격 | 같은 글꼴과 동일한 그림 제목 | 빈 튜플 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 03 입력 손상 | 무결성이 맞지 않는 판 | ReviewError | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
