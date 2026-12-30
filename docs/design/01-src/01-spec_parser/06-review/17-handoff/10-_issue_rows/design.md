# spec_parser.review.handoff._issue_rows 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.review.handoff._issue_rows`이고 구현 위치는 [../../../../../../../src/spec_parser/review/handoff.py](../../../../../../../src/spec_parser/review/handoff.py)이다.
- 열린 ID를 이력과 현행 구조 지적의 원문 위치에 대응시킨다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../13-preview_evidence/design.md](../../13-preview_evidence/design.md)에서 ID별 원문 지적 복원 계약을 따른다.
- [../../07-triage/design.md](../../07-triage/design.md)에서 대상과 쪽 연결 계약을 따른다.
- [../01-handoffissue/design.md](../01-handoffissue/design.md)에서 결과 분류 계약을 따른다.

## 사용 조건과 보장

- 사용 전 원본과 그 작업 사본을 준비한다. 특정 반영의 인계가 필요하면 그 결과의 확인 정보를 그대로 사용한다.
- 같은 지적을 한 번씩 포함한 원문 쪽과 앞뒤 지문 목록이다.
- 출처·세대·자료가 다르거나 평가에 실패하면 불완전한 인계를 만들지 않는다. 기존 파일과 상태는 유지된다.
- 호출자는 필요한 재검수와 최종 승인을 각각 따로 요청한다. 이후 다른 세대가 게시됐다면 다시 확인한다.

## 호출 정의

```python
def _issue_rows(
    snapshot: Snapshot,
    identifiers: set[str],
    before: Assessment,
    after: Assessment,
    closed: bool,
) -> list[HandoffIssue]:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `snapshot` | `Snapshot` | 위치 또는 이름 | 닫힌 항목에는 직전 문서, 열린 항목에는 현재 문서를 사용한다. |
| `identifiers` | `set[str]` | 위치 또는 이름 | 검수 실패 표시를 제외한 대응할 지적들이다. |
| `before` | `Assessment` | 위치 또는 이름 | 비교 기준의 평가다. |
| `after` | `Assessment` | 위치 또는 이름 | 현재 자료의 평가다. |
| `closed` | `bool` | 위치 또는 이름 | 이번에 닫힌 지적만 처리할 때 True다. |

## 반환값

반환 타입은 `list[HandoffIssue]`이다. 같은 지적을 한 번씩 포함한 원문 쪽과 앞뒤 지문 목록이다.

## 상태·외부 변화

기존 묶음을 읽고 호출 중에만 자료를 보유한다. 읽기가 끝나는 즉시 파일을 닫으며 원본·묶음·화면·검수 서비스에 쓰지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../13-preview_evidence/design.md](../../13-preview_evidence/design.md) | ID별 원문 지적 복원 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../07-triage/design.md](../../07-triage/design.md) | 대상과 쪽 연결 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../01-handoffissue/design.md](../01-handoffissue/design.md) | 결과 분류 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 요청이 없으면 빈 목록이다. ID로 저장 이력과 현재 구조 지적을 찾고 누락되면 무결성 오류를 전달한다.
2. `group_issues`를 호출해 조사한 대상별 쪽을 각 지적에 대응시킨다.
3. 닫힌 항목은 `closed`, 두 시점 모두 열렸으면 `remaining`, 직전 지문이 있으면 `reopened`, 그 밖에는 `added`로 기록한다. ID순으로 앞뒤 근거 지문과 원래 코드·메시지를 담는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 기록 외 구조 | 현재만 있는 구조 미확정 | 실제 지적에 지정한 원문 쪽 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 02 이력 | 원래 처리한 대상의 근거 변경 | reopened와 이전·이후 지문 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
