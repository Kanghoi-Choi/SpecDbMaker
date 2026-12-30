# spec_parser.confirmed._publish 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.confirmed._publish`이고 구현 위치는 [../../../../../../src/spec_parser/confirmed.py](../../../../../../src/spec_parser/confirmed.py)이다.
- 저장소를 한 번 호출하고 예상 결과를 다시 읽어 확정한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../02-api/07-_commit_corrections/design.md](../../02-api/07-_commit_corrections/design.md)에서 추가 저장 또는 생략 계약을 따른다.
- [../07-recheck_application/design.md](../07-recheck_application/design.md)에서 읽기 전용 재대조 계약을 따른다.
- [../04-_same/design.md](../04-_same/design.md)에서 저장소 반환 필드 계약을 따른다.
- [../06-_uncertain/design.md](../06-_uncertain/design.md)에서 불명 판정 계약을 따른다.
- [../../02-api/05-_error_outcome/design.md](../../02-api/05-_error_outcome/design.md)에서 저장 오류 반환 계약을 따른다.

## 사용 조건과 보장

- 사용 전 보존할 원본과 별도 사본의 절대경로, 사본에서 계산한 미리보기와 원래 수정 바이트를 준비한다.
- 저장 호출의 전체 반환과 읽기 전용 재확인을 대조한 결과다.
- 게시 전에 멈추면 기존 세대를 유지한다. 게시 여부가 불확실할 때는 기대한 내용이 확인되기 전까지 성공으로 알리지 않는다.
- 호출자가 사람에게 사본 경로와 수정 전체를 제시한다. 동의 없이 반영하거나 미확인 결과를 자동 재시도하지 않는다.

## 호출 정의

```python
def _publish(
    base: StoredSnapshot,
    candidate: Snapshot,
    assets: tuple[AssetResult, ...],
    receipt: ApplicationReceipt,
) -> ApplicationResult:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `base` | `StoredSnapshot` | 위치 또는 이름 | 검증한 작업 사본의 이전 버전이다. |
| `candidate` | `Snapshot` | 위치 또는 이름 | 같은 바이트에 대응하는 검사된 후보다. |
| `assets` | `tuple[AssetResult, ...]` | 위치 또는 이름 | 성공한 자료 전체다. 재생성이 없으면 비어 있다. |
| `receipt` | `ApplicationReceipt` | 위치 또는 이름 | 판본과 예상 세대의 정보다. |

## 반환값

반환 타입은 `ApplicationResult`이다. 저장 호출의 전체 반환과 읽기 전용 재확인을 대조한 결과다.

## 상태·외부 변화

발행 중 파일과 잠금은 저장소가 관리한다. 직접 파일을 변경하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../02-api/07-_commit_corrections/design.md](../../02-api/07-_commit_corrections/design.md) | 추가 저장 또는 생략 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../07-recheck_application/design.md](../07-recheck_application/design.md) | 읽기 전용 재대조 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../04-_same/design.md](../04-_same/design.md) | 저장소 반환 필드 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../06-_uncertain/design.md](../06-_uncertain/design.md) | 불명 판정 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../02-api/05-_error_outcome/design.md](../../02-api/05-_error_outcome/design.md) | 저장 오류 반환 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 공통 저장 처리를 사본 경로·기준·후보·자료와 함께 한 번만 호출한다. 무변경이면 실제 저장은 없다.
2. 명시적인 저장 실패는 미반영 오류로 반환한다. 저장소의 게시 불명과 예상하지 못한 예외에서는 동일한 정보로 현재 세대를 한 번만 재확인한다.
3. 성공 반환의 경로·세대·ID·스냅숏·원본을 기대값과 대조한 뒤 읽기 전용 확인을 수행한다. 반환값 자체가 맞지 않으면 불명으로 남긴다.
4. 무변경 요청에서 기준이 다른 세대로 교체된 경우 실제 저장이 없었으므로 버전 오류를 반환한다. 나머지는 재확인 결과를 반환한다.

### 재시도·복구

게시 시도는 최대 한 번이다. 불명일 때도 재개봉만 하며 다시 저장하지 않는다.

### 동시 실행

기준 ID를 잠금 안에서 다시 검사한다. 저장 완료와 재조회 사이에 다른 세대가 보이면 이번 결과를 단정하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 저장 경합 | 먼저 다른 작업이 저장함 | STALE_SNAPSHOT과 not_published | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 02 게시 불명 | CURRENT 교체 후 실패, 재개봉 정상 | 한 번의 게시와 결과 복구 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 03 반환 불일치 | 저장소의 ID와 예상 ID가 다름 | 성공으로 안내하지 않는다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
