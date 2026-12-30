# spec_parser.review.audit._checks 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.review.audit._checks`이고 구현 위치는 [../../../../../../../src/spec_parser/review/audit.py](../../../../../../../src/spec_parser/review/audit.py)이다.
- 현재 정책의 대조 결과 또는 지침 3을 적용할 때의 대조 계획을 구한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../01-state/02-reviewevaluation/design.md](../../01-state/02-reviewevaluation/design.md)에서 현재 근거 계약을 따른다.
- [../../21-automatic/03-check_plan/design.md](../../21-automatic/03-check_plan/design.md)에서 물리 근거의 배정 계약을 따른다.
- [../../21-automatic/08-check_results/design.md](../../21-automatic/08-check_results/design.md)에서 대기·충돌 계산 계약을 따른다.

## 사용 조건과 보장

- 사용 전 같은 판의 문서와 기록이 들어 있는 Snapshot을 사용한다. 표본 수는 음수가 아닌 정수이고 추출 순서를 정하는 값은 부호 없는 64비트 정수다.
- 지침 3·4·5의 현재 결과 또는 성공 기록을 비워 계산한 대기와 충돌이다.
- 검사에 실패하면 해당 오류를 전달한다. 불일치가 있는 상태에서 일부만 정상으로 보고하지 않는다.
- 실제 오류 수정과 승인에는 현재 버전을 다시 열어 확인한다. 표본은 처리의 정확성을 점검하는 별도 목록이며 자동 승인이나 정확도 추정값으로 사용하지 않는다.

## 호출 정의

```python
def _checks(
    snapshot: Snapshot,
    context: ReviewEvaluation,
    issues: tuple[Issue, ...],
    held: set[str],
) -> tuple[CheckResult, ...]:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `snapshot` | `Snapshot` | 위치 또는 이름 | 현재 검수 기록 |
| `context` | `ReviewEvaluation` | 위치 또는 이름 | 현재 평가와 원문 판독 대조 |
| `issues` | `tuple[Issue, ...]` | 위치 또는 이름 | 실제 열린 일반 지적 |
| `held` | `set[str]` | 위치 또는 이름 | 사람의 이력이 있고 지금 열린 ID |

## 반환값

반환 타입은 `tuple[CheckResult, ...]`이다. 지침 3·4·5의 현재 결과 또는 성공 기록을 비워 계산한 대기와 충돌이다.

## 상태·외부 변화

현재 입력을 읽어 별도 보고서 값만 만든다. 파일·검수 서비스·PDF·사람의 결정·승인 상태는 변경하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../01-state/02-reviewevaluation/design.md](../../01-state/02-reviewevaluation/design.md) | 현재 근거 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../21-automatic/03-check_plan/design.md](../../21-automatic/03-check_plan/design.md) | 물리 근거의 배정 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../21-automatic/08-check_results/design.md](../../21-automatic/08-check_results/design.md) | 대기·충돌 계산 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 지침 3·4·5이면 이미 평가한 현재 대조 근거를 쓴다. 지침 1·2이거나 미설정이면 기존처럼 지침 3의 머리글 후보만 다시 찾는다. 선택하지 않은 지침 4·5의 추가 대상과 단위 수는 현재 상태에 섞지 않는다.
2. 이전 정책의 응답은 새 확인의 근거로 사용하지 않는다. 성공 기록을 넣지 않고 현재 미해결 지적 및 사람의 이전 처리를 고려해 충돌과 대기를 구분한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 기존 성공 | 지침 2에서 지적 없는 검수 | 자동 해소 없이 대기 또는 충돌만 계산한다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
