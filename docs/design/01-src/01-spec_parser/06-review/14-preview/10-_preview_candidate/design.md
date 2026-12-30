# spec_parser.review.preview._preview_candidate 설계

상위 [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.preview._preview_candidate`
- 구현 위치: [../../../../../../../src/spec_parser/review/preview.py](../../../../../../../src/spec_parser/review/preview.py)
- 동작: 한 판에 대한 수정안을 바이트에서 전체 검사하고 예상 결과와 그 계산에 사용한 후보를 함께 제공한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 실행 환경을 따른다. 호출할 때 필요한 값은 아래 매개변수로 받는다.

## 참조 계약

- [../../../01-types/44-snapshot/design.md](../../../01-types/44-snapshot/design.md) · 검증한 후보와 이력

- [../design.md](../design.md) · 한 판의 수정 전후와 검수 영향 계산
- [../../../01-types/42-correctionset/design.md](../../../01-types/42-correctionset/design.md) · 수정자와 기준 버전·변경·처리 제약
- [../../../01-types/39-assessment/design.md](../../../01-types/39-assessment/design.md) · 검수 상태와 지적별 근거 지문
- [../../06-__init__/03-correct/design.md](../../06-__init__/03-correct/design.md) · 검증된 후보 계산
- [../../01-state/01-evaluate/design.md](../../01-state/01-evaluate/design.md) · 문서·검수·사람 처리 상태 계산
- [../../12-correction_io/design.md](../../12-correction_io/design.md) · 수정안 읽기·복원과 자료 재생성 요청 선택
- [../../13-preview_evidence/design.md](../../13-preview_evidence/design.md) · 수정 전후 객체와 원문 대조
- [../../../01-types/45-storedsnapshot/design.md](../../../01-types/45-storedsnapshot/design.md) · 묶음의 저장 폴더·원본·기준 버전·세대
- [../03-correctionpreview/design.md](../03-correctionpreview/design.md) · 한 판의 게시 전 예상 결과
- [../04-_assessment/design.md](../04-_assessment/design.md) · 큰 검수 본문을 남기지 않고 평가 결과를 유지한다.
- [../05-_state/design.md](../05-_state/design.md) · 한 번의 평가에서 표시할 상태를 옮긴다.
- [../06-_units/design.md](../06-_units/design.md) · 변경의 영향을 받는 검수 단위를 찾는다.
- [../07-_bindings/design.md](../07-_bindings/design.md) · 전후 근거가 달라진 지문을 쌍으로 묶는다.

## 사용 조건과 보장

- 사용 전 조건: 직접 지정한 현재 묶음과 한 판의 수정안을 준비한다. 경로로 조회할 때는 두 절대경로를 제공한다.
- 정상 완료 시 보장: 기준 버전과 입력 지문, 실제 변경·재생성 대상과 지적·검수·승인의 예상 영향이다.
- 실패 시 보장: 형식·변경·근거 불일치는 CorrectionError, 저장 묶음 읽기 실패는 StoreError, 상태 무결성 오류는 ReviewError로 전달한다. 일부 성공이나 저장은 없다.
- 호출자 책임: 현재 결과를 확정으로 간주하지 않는다. 재확인할 때 처음 본 입력 지문을 넘기고 최신 묶음에서 다시 계산한다.

## 호출 정의

```python
def _preview_candidate(
    base: StoredSnapshot,
    data: bytes,
    *,
    expected_sha256: str | None = None,
) -> tuple[CorrectionPreview, Snapshot]:
```

암묵적으로 전달되는 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `base` | `StoredSnapshot` | 위치 또는 이름 | read_bundle로 확인한 현재 저장본과 원문 |
| `data` | `bytes` | 위치 또는 이름 | 수정 파일의 원래 UTF-8 바이트 또는 사람이 작성한 같은 형식의 전체 바이트 |

### 기본값이 있는 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약·기본값 |
| --- | --- | --- | --- |
| `expected_sha256` | `str \| None` | 이름 전용 | 기본값 None이면 입력 지문 대조를 생략한다. 지정하면 이전 결과와 같은 소문자 64자리여야 한다. |

## 반환값

`tuple[CorrectionPreview, Snapshot]`의 첫째는 영향 보고서이고 둘째는 같은 호출에서 검증한 전체 후보다. 미리보기는 첫째만 내보내고 확인 후 반영은 둘째도 사용한다.

## 상태·외부 변화

호출이 소유한 메모리만 사용한다. 실제 PDF·PNG 생성, 검수, 저장, 승인과 잠금은 수행하지 않는다.

## 외부 형식

상위 문서의 원본 수정 파일 바이트·지문을 사용한다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/44-snapshot/design.md](../../../01-types/44-snapshot/design.md) | 검증한 후보와 이력 | 선언과 계약 준비 | 구현 착수 전 |
| [../../../01-types/42-correctionset/design.md](../../../01-types/42-correctionset/design.md) | 수정자와 기준 버전·변경·처리 제약 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../../01-types/39-assessment/design.md](../../../01-types/39-assessment/design.md) | 검수 상태와 지적별 근거 지문 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../06-__init__/03-correct/design.md](../../06-__init__/03-correct/design.md) | 검증된 후보 계산 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../01-state/01-evaluate/design.md](../../01-state/01-evaluate/design.md) | 문서·검수·사람 처리 상태 계산 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../12-correction_io/design.md](../../12-correction_io/design.md) | 수정안 읽기·복원과 자료 재생성 요청 선택 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../13-preview_evidence/design.md](../../13-preview_evidence/design.md) | 수정 전후 객체와 원문 대조 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../../01-types/45-storedsnapshot/design.md](../../../01-types/45-storedsnapshot/design.md) | 묶음의 저장 폴더·원본·기준 버전·세대 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../03-correctionpreview/design.md](../03-correctionpreview/design.md) | 한 판의 게시 전 예상 결과 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../04-_assessment/design.md](../04-_assessment/design.md) | 큰 검수 본문을 남기지 않고 평가 결과를 유지한다. | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../05-_state/design.md](../05-_state/design.md) | 한 번의 평가에서 표시할 상태를 옮긴다. | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../06-_units/design.md](../06-_units/design.md) | 변경의 영향을 받는 검수 단위를 찾는다. | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../07-_bindings/design.md](../07-_bindings/design.md) | 전후 근거가 달라진 지문을 쌍으로 묶는다. | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |

## 상세 동작

1. 현재 저장본과 bytes 타입을 검사한다. 입력 SHA-256을 계산하고 expected_sha256이 None이 아니면서 다르면 FILE_CHANGED로 거절한다.
2. 같은 바이트를 복원한 뒤 현재 버전과 함께 correct에 전달한다. 오래된 버전은 STALE_SNAPSHOT으로 전달한다. 재생성 요청과 각 변경 전후의 쌍을 얻는다.
3. 기준과 후보를 각각 평가하고 동일 객체면 평가를 재사용한다. 모든 지적의 원문과 처리 조건을 검사해 재생성에 달린 지적을 유보한다.
4. 후보가 기준과 동등하고 재생성 요청도 없는데 정규 문서 또는 근거 지문만 달라지면 UNPUBLISHED_DIFFERENCE로 거절한다. 예를 들어 300.0을 300으로만 바꾸면 실제 게시 경로가 생략될 수 있다. 저장되지 않는 영향을 실제 변경으로 안내하지 않는다.
5. 전후 모두 열린 ID는 잔존이다. 새로 열린 ID 중 이전 지문이 있던 항목은 재개, 나머지는 추가다. 열린 목록에서 사라진 review_failed: 표시는 만료로 따로 구분한다. 사라진 나머지 중 유보가 아닌 항목을 해결 예정으로 분류한다.
6. 단위·지문 차이와 전후 평가 요약을 만든다. 기존 승인 기록이 후보에서 없어질 때 승인 해제, 요청 영역이 있거나 스냅숏 값이 다르면 게시 필요로 표시한다. 예상 결과와 그 후보를 순서대로 반환한다. 평가 본문을 저장하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _preview_candidate-1 승인 | 유효한 승인·검수와 관련 단위가 있는 변경 | 승인 해제·미검수·재개 지적만 정확히 보고한다. | 독립 상태 계산과 대조한다. |
| _preview_candidate-2 지문 | 같은 JSON의 공백만 변경하고 이전 지문 지정 | FILE_CHANGED | 후보 호출 전 실패를 확인한다. |
| _preview_candidate-3 무변경 | 빈 요청과 기존 버전 | 게시 예정이 없고 이전·이후가 같다. | 세대·상태와 저장 횟수를 확인한다. |
| _preview_candidate-4 표현 차이 | 내용 지문은 다른데 동등 비교로 게시되지 않는 300.0과 300 | UNPUBLISHED_DIFFERENCE, 저장 없음 | 승인 없는 합성본과 승인 해제가 발생하는 기준을 나눠 비교한다. |
