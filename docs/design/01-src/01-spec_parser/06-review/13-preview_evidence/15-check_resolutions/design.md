# spec_parser.review.preview_evidence.check_resolutions 설계

상위 [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.preview_evidence.check_resolutions`
- 구현 위치: [../../../../../../../src/spec_parser/review/preview_evidence.py](../../../../../../../src/spec_parser/review/preview_evidence.py)
- 동작: 모든 처리의 원문과 변경을 한 판 단위로 검사한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 실행 환경을 따른다. 호출할 때 필요한 값은 아래 매개변수로 받는다.

## 참조 계약

- [../design.md](../design.md) · 수정 전 원문 조각과 지적별 근거 대조
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) · 원문 쪽·위치·문자 ID·전사·역할·회전
- [../../../01-types/41-resolution/design.md](../../../01-types/41-resolution/design.md) · 지적별 처리 방식과 근거
- [../../../01-types/45-storedsnapshot/design.md](../../../01-types/45-storedsnapshot/design.md) · 동일 버전의 저장 내용과 원본 바이트
- [../../../04-structure/04-__init__/01-validate_document/design.md](../../../04-structure/04-__init__/01-validate_document/design.md) · 현재 구조 미확정 지적
- [../../01-state/01-evaluate/design.md](../../01-state/01-evaluate/design.md) · 열린 지적과 근거·검수 상태
- [../../../01-types/40-change/design.md](../../../01-types/40-change/design.md) · 컬렉션·키별 전체 값과 변경 방식
- [../01-current_issues/design.md](../01-current_issues/design.md) · 보존 지적과 평가 때 생긴 구조 지적을 ID로 모은다.
- [../04-_locations/design.md](../04-_locations/design.md) · 지적 유형에 맞춰 수정 전의 대상 위치를 색인한다.
- [../02-_cells/design.md](../02-_cells/design.md) · 문서의 모든 표를 시작 행·열 기준으로 색인한다.
- [../14-_check_one/design.md](../14-_check_one/design.md) · 지적별 근거와 처리 결과를 한 건 대조한다.
- [../10-_check_pdf/design.md](../10-_check_pdf/design.md) · 수정 근거가 있는 쪽을 한 번씩 읽어 대조한다.
- [../11-_empty_fragments/design.md](../11-_empty_fragments/design.md) · 빈칸으로 바뀌는 기존 미판독 셀의 근거 보존을 확인한다.
- [../19-_check_unresolved/design.md](../19-_check_unresolved/design.md) · 원래 활성 미확정이 같은 위치에서 실제로 사라졌는지 확인한다.
- [../21-_new_text/design.md](../21-_new_text/design.md) · 명시 변경에서 추가되거나 달라진 문자·전사를 찾는다.
- [../24-_check_fixed/design.md](../24-_check_fixed/design.md) · 수정 처리와 실제로 달라진 대상을 연결한다.

## 사용 조건과 보장

- 사용 전 조건: 저장 묶음과 수정 후보는 해당 판본에서 검증한 값을 사용한다. 지적 식별자는 개별 지적 단위다.
- 정상 완료 시 보장: 재생성 성공을 기다려야 하는 ASSET_FAILED 처리 요청의 ID를 정렬해 반환한다. 오류가 있으면 결과가 없다.
- 실패 시 보장: 확인할 수 없는 근거는 `CorrectionError`의 `INVALID_CORRECTION`과 해당 위치·사유로 거부한다. 검사 중 일부만 채택하지 않는다.
- 호출자 책임: 검증된 현재 저장본을 사용하고 실제 PDF와 대조한 근거를 선택한다. 일치한다고 해석의 의미까지 자동 확정하지 않는다.

## 호출 정의

```python
def check_resolutions(
    base: StoredSnapshot,
    candidate: Snapshot,
    before: Assessment,
    after: Assessment,
    corrections: CorrectionSet,
    pairs: tuple[tuple[Change, Change], ...],
) -> tuple[str, ...]:
```

암묵적으로 전달되는 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `base` | `StoredSnapshot` | 위치 또는 이름 | 현재 버전의 스냅숏과 검증된 PDF |
| `candidate` | `Snapshot` | 위치 또는 이름 | 전체 수정안의 검증된 후보 |
| `before` | `Assessment` | 위치 또는 이름 | 수정 전 상태 |
| `after` | `Assessment` | 위치 또는 이름 | 수정 후 예측 상태 |
| `corrections` | `CorrectionSet` | 위치 또는 이름 | 검사한 수정안 전체 |
| `pairs` | `tuple[tuple[Change, Change], ...]` | 위치 또는 이름 | 수정 요청 순서의 객체별 이전 값과 요청 값 |

## 반환값

`tuple[str, ...]` · 재생성 성공을 기다려야 하는 ASSET_FAILED 처리 요청의 ID를 정렬해 반환한다. 오류가 있으면 결과가 없다.

## 상태·외부 변화

현재 묶음의 원본과 내용만 읽는다. 확인이 끝나도 수정 후보를 저장하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | 원문 쪽·위치·문자 ID·전사·역할·회전 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../../01-types/41-resolution/design.md](../../../01-types/41-resolution/design.md) | 지적별 처리 방식과 근거 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../../01-types/45-storedsnapshot/design.md](../../../01-types/45-storedsnapshot/design.md) | 동일 버전의 저장 내용과 원본 바이트 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../../04-structure/04-__init__/01-validate_document/design.md](../../../04-structure/04-__init__/01-validate_document/design.md) | 현재 구조 미확정 지적 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../01-state/01-evaluate/design.md](../../01-state/01-evaluate/design.md) | 열린 지적과 근거·검수 상태 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../../01-types/40-change/design.md](../../../01-types/40-change/design.md) | 컬렉션·키별 전체 값과 변경 방식 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../01-current_issues/design.md](../01-current_issues/design.md) | 보존 지적과 평가 때 생긴 구조 지적을 ID로 모은다. | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../04-_locations/design.md](../04-_locations/design.md) | 지적 유형에 맞춰 수정 전의 대상 위치를 색인한다. | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../02-_cells/design.md](../02-_cells/design.md) | 문서의 모든 표를 시작 행·열 기준으로 색인한다. | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../14-_check_one/design.md](../14-_check_one/design.md) | 지적별 근거와 처리 결과를 한 건 대조한다. | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../10-_check_pdf/design.md](../10-_check_pdf/design.md) | 수정 근거가 있는 쪽을 한 번씩 읽어 대조한다. | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../11-_empty_fragments/design.md](../11-_empty_fragments/design.md) | 빈칸으로 바뀌는 기존 미판독 셀의 근거 보존을 확인한다. | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../19-_check_unresolved/design.md](../19-_check_unresolved/design.md) | 원래 활성 미확정이 같은 위치에서 실제로 사라졌는지 확인한다. | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../21-_new_text/design.md](../21-_new_text/design.md) | 명시 변경에서 추가되거나 달라진 문자·전사를 찾는다. | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../24-_check_fixed/design.md](../24-_check_fixed/design.md) | 수정 처리와 실제로 달라진 대상을 연결한다. | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |

## 상세 동작

1. 변경에 포함된 새 원문 조각을 찾는다. 처리 요청이나 셀 수정이 없더라도 새 문자·전사가 있으면 PDF를 대조한다. 그 밖에는 요청된 원래 지적과 쪽별 근거, 전후 셀 색인을 준비한다. reopen은 이전 판의 자동 해소 지적에만 허용한다. 나머지는 이전 판의 열린 지적만 처리한다. 찾을 수 없거나 이미 닫힌 지적은 NOT_OPEN이다.
2. 입력 순으로 각 지적의 처리와 근거를 검사한다. ASSET_FAILED는 렌더링 성공 전까지 유보하고 모든 선택 근거를 모은다.
3. 이전과 후보의 활성 구조 지적을 한 번씩 대조한다. 활성 미확정의 기각과 위치나 식별자를 바꾸어 같은 문제가 남은 처리를 허용하지 않는다.
4. 빈칸 전환 근거를 검사하고 선택 조각, 변경 전에는 없었던 문자·전사 조각을 함께 원본 PDF와 대조한다. 대조한 PDF의 글자 색인으로 자료 생성 이외의 fixed 요청을 입력 순서대로 다시 검사한다. 성공하면 유보 목록을 반환한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| check_resolutions-1 활성 | 이미 기각된 지적 | NOT_OPEN | 두 시점의 지적과 사람 처리 기록을 비교한다. |
| check_resolutions-2 재생성 | 같은 영역을 명시적으로 재요청한 ASSET_FAILED | 유보 목록에만 포함한다. | 렌더러와 저장 호출 없이 ID를 대조한다. |
