# spec_parser.review.handoff._versions 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.review.handoff._versions`이고 구현 위치는 [../../../../../../../src/spec_parser/review/handoff.py](../../../../../../../src/spec_parser/review/handoff.py)이다.
- 작업 사본의 현재 세대와 대조할 직전 세대를 확인한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../05-bundle_store/04-working/11-_lineage/design.md](../../../05-bundle_store/04-working/11-_lineage/design.md)에서 원본 계보 계약을 따른다.
- [../../../08-confirmed/07-recheck_application/design.md](../../../08-confirmed/07-recheck_application/design.md)에서 별도 반영 결과 확인 계약을 따른다.
- [../../../05-bundle_store/01-load/02-_load_version/design.md](../../../05-bundle_store/01-load/02-_load_version/design.md)에서 직전 부모 ID로 복원 계약을 따른다.

## 사용 조건과 보장

- 사용 전 원본과 그 작업 사본을 준비한다. 특정 반영의 인계가 필요하면 그 결과의 확인 정보를 그대로 사용한다.
- 현재 사본·비교 기준·원본 세대 번호·원본 ID 순서다.
- 출처·세대·자료가 다르거나 평가에 실패하면 불완전한 인계를 만들지 않는다. 기존 파일과 상태는 유지된다.
- 호출자는 필요한 재검수와 최종 승인을 각각 따로 요청한다. 이후 다른 세대가 게시됐다면 다시 확인한다.

## 호출 정의

```python
def _versions(
    original_dir: Path,
    bundle_dir: Path,
    receipt: ApplicationReceipt | None,
) -> tuple[StoredSnapshot, StoredSnapshot, int, str]:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `original_dir` | `Path` | 위치 또는 이름 | 보호할 원본 묶음의 절대경로다. |
| `bundle_dir` | `Path` | 위치 또는 이름 | 작업 사본의 절대경로다. |
| `receipt` | `ApplicationReceipt \| None` | 위치 또는 이름 | 특정 반영에 대한 확인 정보다. 생략하지 않고 없으면 None이다. |

## 반환값

반환 타입은 `tuple[StoredSnapshot, StoredSnapshot, int, str]`이다. 현재 사본·비교 기준·원본 세대 번호·원본 ID 순서다.

## 상태·외부 변화

기존 묶음을 읽고 호출 중에만 자료를 보유한다. 읽기가 끝나는 즉시 파일을 닫으며 원본·묶음·화면·검수 서비스에 쓰지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../05-bundle_store/04-working/11-_lineage/design.md](../../../05-bundle_store/04-working/11-_lineage/design.md) | 원본 계보 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../08-confirmed/07-recheck_application/design.md](../../../08-confirmed/07-recheck_application/design.md) | 별도 반영 결과 확인 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../05-bundle_store/01-load/02-_load_version/design.md](../../../05-bundle_store/01-load/02-_load_version/design.md) | 직전 부모 ID로 복원 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 원본 계보 검사로 현재 사본, 원본의 세대·ID, 사본 내 직전 부모 ID를 얻는다.
2. 확인 정보가 있으면 같은 폴더와 예상 ID를 요구한다. 다른 경로나 잘못된 정보는 무결성 오류, 낡은 ID는 `STALE_SNAPSHOT`이다. 읽기 전용 결과가 게시 확인 또는 무변경일 때만 계속한다.
3. 무변경 결과나 사본 첫 세대는 현재 객체를 비교 기준으로 한다. 추가 세대의 확인 정보에서 직전 ID는 사본의 실제 부모와 같아야 한다.
4. 나머지는 부모 ID와 현재보다 1 작은 번호로 이전 세대를 읽는다. 현재 포인터를 변경하지 않으며 손상된 과거 자료는 저장 오류로 중단한다.

### 동시 실행

판정은 읽은 현재 ID에 한정한다. 도중 다른 작업으로 지정한 결과가 바뀌면 확인된 세대로 처리하지 않는다. 재게시하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 낡은 확인 | 이전 요청 뒤 다른 세대가 추가됨 | STALE_SNAPSHOT 후 종료 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 02 무변경 | 사본에서 변경 없이 확인 | 현재와 현재를 비교한다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 03 수정 후 | 원본보다 두 세대 앞선 사본 | 현재보다 1 작은 세대를 비교한다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
