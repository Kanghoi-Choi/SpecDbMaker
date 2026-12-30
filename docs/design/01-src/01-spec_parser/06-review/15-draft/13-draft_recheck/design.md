# spec_parser.review.draft.draft_recheck 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.review.draft.draft_recheck`이고 구현 위치는 [../../../../../../../src/spec_parser/review/draft.py](../../../../../../../src/spec_parser/review/draft.py)이다.
- 자동 해소된 지적 하나를 다시 열기 위한 검토용 수정안 바이트를 만든다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/45-storedsnapshot/design.md](../../../01-types/45-storedsnapshot/design.md)에서 기준판과 현재 저장 ID 계약을 따른다.
- [../../01-state/03-explain/design.md](../../01-state/03-explain/design.md)에서 자동 해소 근거와 원문 위치 계약을 따른다.
- [../../13-preview_evidence/01-current_issues/design.md](../../13-preview_evidence/01-current_issues/design.md)에서 해당 지적 확인 계약을 따른다.
- [../../13-preview_evidence/07-evidence_options/design.md](../../13-preview_evidence/07-evidence_options/design.md)에서 판별 당시의 원문 조각 계약을 따른다.
- [../../../01-types/41-resolution/design.md](../../../01-types/41-resolution/design.md)에서 사람의 재검토 요청 계약을 따른다.
- [../../../01-types/42-correctionset/design.md](../../../01-types/42-correctionset/design.md)에서 변경이 없는 처리 파일 계약을 따른다.
- [../../08-feedback/design.md](../../08-feedback/design.md)에서 정규 JSON과 저장 ID 검사 계약을 따른다.
- [../../12-correction_io/design.md](../../12-correction_io/design.md)에서 수정안 역변환 계약을 따른다.
- [../../../01-types/59-recheck_text/design.md](../../../01-types/59-recheck_text/design.md)에서 재검토 문구 검사 계약을 따른다.

## 사용 조건과 보장

- 사용 전 실제 저장본과 직접 재검토할 자동 해소 지적 ID 한 개, 요청한 사람과 사유를 지정한다.
- 재검토 작업 하나만 담은 UTF-8 정규 JSON이다.
- 입력 불일치나 대응할 원문이 없으면 CorrectionError의 INVALID_CORRECTION을 전달한다. 평가 무결성 오류는 그대로 전달한다.
- 해당 지적과 원문 위치를 먼저 확인한다. 반환 바이트를 미리 본 뒤 사람이 확인한 사본에만 반영한다.

## 호출 정의

```python
def draft_recheck(base: StoredSnapshot, issue_id: str, *, actor: str, reason: str) -> bytes:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `base` | `StoredSnapshot` | 위치 또는 이름 | 사람이 확인한 저장 버전 |
| `issue_id` | `str` | 위치 또는 이름 | 해당 원래 지적 하나의 ID |
| `actor` | `str` | 이름 전용 | 재검토 요청자 |
| `reason` | `str` | 이름 전용 | 원문을 대조한 뒤 남긴 사유 |

## 반환값

반환 타입은 `bytes`이다. 재검토 작업 하나만 담은 UTF-8 정규 JSON이다.

## 상태·외부 변화

주어진 한 시점의 자료만 읽는다. 문서·검수 결과·승인·저장본을 바꾸지 않는다.

## 외부 형식

기존 schema_version 1의 수정안 JSON을 사용하며 처리 종류는 reopen이다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/45-storedsnapshot/design.md](../../../01-types/45-storedsnapshot/design.md) | 기준판과 현재 저장 ID | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../01-state/03-explain/design.md](../../01-state/03-explain/design.md) | 자동 해소 근거와 원문 위치 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../13-preview_evidence/01-current_issues/design.md](../../13-preview_evidence/01-current_issues/design.md) | 해당 지적 확인 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../13-preview_evidence/07-evidence_options/design.md](../../13-preview_evidence/07-evidence_options/design.md) | 판별 당시의 원문 조각 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/41-resolution/design.md](../../../01-types/41-resolution/design.md) | 사람의 재검토 요청 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/42-correctionset/design.md](../../../01-types/42-correctionset/design.md) | 변경이 없는 처리 파일 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../08-feedback/design.md](../../08-feedback/design.md) | 정규 JSON과 저장 ID 검사 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../12-correction_io/design.md](../../12-correction_io/design.md) | 수정안 역변환 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/59-recheck_text/design.md](../../../01-types/59-recheck_text/design.md) | 재검토 문구 검사 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 저장 자료형·ID와 판독 가능한 요청자·사유를 확인한다. 현재 평가에서 자동 해소된 지적이어야 한다.
2. 그 지적의 확인 대상 위치와 원문 조각 후보를 대조한다. 역할은 evidence로 통일하고 원래 지적의 근거 조각과 정확히 같은 위치의 조각을 선택한다. 해당하지 않는 쪽의 근거로 바꾸지 않는다.
3. 해당 저장 ID와 비어 있는 변경 배열, 선택한 위치·지적과 요청자가 지정한 사유를 담은 reopen 처리 하나로 정규 JSON을 만든다. 같은 바이트를 표준 복원 경로에 전달해 형식을 확인한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 재확인 | 병합된 네 쪽 중 셋째 쪽의 한 지적 | 셋째 쪽의 위치·원래 ID만 있는 수정안 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 02 경계 | 이미 기각했거나 열린 지적, 요청자·사유 누락 | 거부 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 03 안전 | 정상 요청 | 입력과 저장본은 불변 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 04 글자 | 방향 제어 문자나 보이지 않는 채움 문자만 있는 요청자 또는 사유 | 거부 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
