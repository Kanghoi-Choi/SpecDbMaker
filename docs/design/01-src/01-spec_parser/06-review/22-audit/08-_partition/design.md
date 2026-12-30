# spec_parser.review.audit._partition 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.review.audit._partition`이고 구현 위치는 [../../../../../../../src/spec_parser/review/audit.py](../../../../../../../src/spec_parser/review/audit.py)이다.
- 직접 확인·대기와 이미 해소된 ID를 현재 평가와 대조한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../13-preview_evidence/01-current_issues/design.md](../../13-preview_evidence/01-current_issues/design.md)에서 열린 원래 지적과 계산한 구조 지적 계약을 따른다.
- [../05-_checks/design.md](../05-_checks/design.md)에서 대조 결과 계약을 따른다.
- [../06-_reason/design.md](../06-_reason/design.md)에서 목록 구분 계약을 따른다.
- [../07-_cases/design.md](../07-_cases/design.md)에서 위치별 묶음 계약을 따른다.
- [../03-auditmatch/design.md](../03-auditmatch/design.md)에서 현재 자동 해소 연결 계약을 따른다.
- [../01-auditissue/design.md](../01-auditissue/design.md)에서 판정에 따른 표시 자료 생성 계약을 따른다.
- [../02-auditcase/design.md](../02-auditcase/design.md)에서 두 목록의 반환 항목 계약을 따른다.

## 사용 조건과 보장

- 사용 전 같은 판의 문서와 기록이 들어 있는 Snapshot을 사용한다. 표본 수는 음수가 아닌 정수이고 추출 순서를 정하는 값은 부호 없는 64비트 정수다.
- 직접 확인 묶음·판독 대기 묶음·자동 해소 대상 순서다.
- 검사에 실패하면 해당 오류를 전달한다. 불일치가 있는 상태에서 일부만 정상으로 보고하지 않는다.
- 실제 오류 수정과 승인에는 현재 버전을 다시 열어 확인한다. 표본은 처리의 정확성을 점검하는 별도 목록이며 자동 승인이나 정확도 추정값으로 사용하지 않는다.

## 호출 정의

```python
def _partition(
    snapshot: Snapshot,
    context: ReviewEvaluation,
) -> tuple[tuple[AuditCase, ...], tuple[AuditCase, ...], tuple[AuditMatch, ...]]:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `snapshot` | `Snapshot` | 위치 또는 이름 | 현재 판 |
| `context` | `ReviewEvaluation` | 위치 또는 이름 | 현재 근거와 평가 |

## 반환값

반환 타입은 `tuple[tuple[AuditCase, ...], tuple[AuditCase, ...], tuple[AuditMatch, ...]]`이다. 직접 확인 묶음·판독 대기 묶음·자동 해소 대상 순서다.

## 상태·외부 변화

현재 입력을 읽어 별도 보고서 값만 만든다. 파일·검수 서비스·PDF·사람의 결정·승인 상태는 변경하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../13-preview_evidence/01-current_issues/design.md](../../13-preview_evidence/01-current_issues/design.md) | 열린 원래 지적과 계산한 구조 지적 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../05-_checks/design.md](../05-_checks/design.md) | 대조 결과 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../06-_reason/design.md](../06-_reason/design.md) | 목록 구분 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../07-_cases/design.md](../07-_cases/design.md) | 위치별 묶음 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../03-auditmatch/design.md](../03-auditmatch/design.md) | 현재 자동 해소 연결 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../01-auditissue/design.md](../01-auditissue/design.md) | 판정에 따른 표시 자료 생성 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../02-auditcase/design.md](../02-auditcase/design.md) | 두 목록의 반환 항목 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 현재 검수 실패를 제외한 열린 ID와 유효한 자동 해소 ID를 실제 지적으로 복원한다. 계산 중 만들어진 구조 지적도 포함하고 누락을 거부한다.
2. 사람이 다룬 열린 건과 대조 목록을 구한다. 대조 대상 하나에 속하는 지적을 두 번 배정하지 않는다. 지적별 사유·위치와 판독 근거를 연결한다.
3. 현재 자동 해소 ID만 일치 결과와 원문 순서로 연결한다. 원래 평가와 다른 결과는 거부한다. 나머지는 사유에 따라 대기와 직접 확인으로 분리해 각각 묶는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 보호 | 한 표를 이룬 두 지적 중 하나만 사람이 다시 연 경우 | 다시 연 건만 직접 확인이며 나머지는 현재 자동 해소로 남는다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 02 무결성 | ID 누락 또는 대조 중복 | ReviewError의 INTEGRITY | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
