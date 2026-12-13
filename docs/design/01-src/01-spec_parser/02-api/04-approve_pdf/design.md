# spec_parser.api.approve_pdf 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.api.approve_pdf`
- 구현 위치: [../../../../../../src/spec_parser/api.py](../../../../../../src/spec_parser/api.py)
- 동작: approve_pdf 공개 작업의 검사·하위 호출·저장·반환을 조정한다.
- 호출 형태: 일반 함수.
- 실행 형태: 동기 일반 호출; 제너레이터가 아니다.
- 분해 검토: 원문·구조·저장·검수 처리는 이미 하위 함수로 분리했다. 이 함수에는 작업의 호출 순서·오류 변환·게시 여부만 유지한다.

## 범위·전제·실행 환경

- [../../../../design.md](../../../../design.md#범위전제실행-환경): Python 3.12 가상환경과 고정 도구 버전을 적용한다.

## 참조 계약

- [../../01-types/43-approvalrequest/design.md](../../01-types/43-approvalrequest/design.md): 실제 사람이 전달한 승인 요청
- [../../01-types/47-outcome/design.md](../../01-types/47-outcome/design.md): 공개 작업의 구조화된 반환값
- [../../05-bundle_store/03-__init__/01-read_bundle/design.md](../../05-bundle_store/03-__init__/01-read_bundle/design.md): load_bundle의 패키지 공개 호출 경계를 제공한다.
- [../../06-review/06-__init__/04-approve/design.md](../../06-review/06-__init__/04-approve/design.md): approve_snapshot의 패키지 공개 호출 경계를 제공한다.
- [../../06-review/06-__init__/01-state_of/design.md](../../06-review/06-__init__/01-state_of/design.md): evaluate의 패키지 공개 호출 경계를 제공한다.
- [../../05-bundle_store/03-__init__/02-commit_snapshot/design.md](../../05-bundle_store/03-__init__/02-commit_snapshot/design.md): publish_bundle의 패키지 공개 호출 경계를 제공한다.
- [../design.md](../design.md): 파싱·검수·수정·승인 공개 함수 연결
- [../../01-types/46-error/design.md](../../01-types/46-error/design.md): 공개 작업 실패 정보
- [../../01-types/design.md](../../01-types/design.md): 공통 자료형·예외 선언 및 직렬화 계산 계약

## 사용 조건과 보장

- 사용 전 조건: 지정 Python 가상환경·입력 경로·자료 계약을 준비한다.
- 정상 완료 시 보장: Outcome이 나타내는 메모리·저장 완료 범위를 보장한다. ok를 최종 approved와 혼동하지 않는다.
- 실패 시 보장: 읽은 base가 있으면 반환할 수 있으나 최신 보장은 하지 않는다. 저장 결과 확인 불가이면 버전·상태·문서는 None이다.
- 호출자 책임: 사람의 수정·승인과 재검수는 각각 명시적으로 요청한다. 공개 오류와 partial의 남은 항목을 확인한다.

## 호출 정의

```python
def approve_pdf(bundle_dir: Path, approval: ApprovalRequest) -> Outcome:
    ...
```

암묵적인 수신 객체는 없다. 모든 인자는 선언 순서의 위치 또는 이름으로 전달하며 기본값·가변 인자는 없다. None 허용 인자도 반드시 제공한다.

## 매개변수

### 필수 매개변수

- `bundle_dir`
  - 타입: `Path`.
  - 전달 방식: 위치 또는 이름. 선언 순서대로 제공하는 필수 인자다.
  - 의미·제약: 기존 저장 묶음의 절대경로. 참조 자료형의 필드·관계 제약을 함께 적용한다.
- `approval`
  - 타입: `ApprovalRequest`.
  - 전달 방식: 위치 또는 이름. 선언 순서대로 제공하는 필수 인자다.
  - 의미·제약: 사람의 승인 입력. 참조 자료형의 필드·관계 제약을 함께 적용한다.

## 반환값

- 정확한 타입: `Outcome`.
- Outcome이 나타내는 메모리·저장 완료 범위를 보장한다. ok를 최종 approved와 혼동하지 않는다.
- 읽은 base가 있으면 반환할 수 있으나 최신 보장은 하지 않는다. 저장 결과 확인 불가이면 버전·상태·문서는 None이다.

## 상태·외부 변화

원본과 이전 게시 버전은 불변이다. 지역 후보·바이트만 보유하고 열린 자원은 소유한 하위 함수가 정리한다. 외부 저장·API 효과는 호출한 하위 계약에 따른다.

## 외부 형식

JSON·파일·요청·반환은 참조한 자료형과 담당 저장·검수 계약을 따른다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| `spec_parser.types.ApprovalRequest`: [../../01-types/43-approvalrequest/design.md](../../01-types/43-approvalrequest/design.md) | 실제 사람이 전달한 승인 요청 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.Outcome`: [../../01-types/47-outcome/design.md](../../01-types/47-outcome/design.md) | 공개 작업의 구조화된 반환값 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.bundle_store.read_bundle`: [../../05-bundle_store/03-__init__/01-read_bundle/design.md](../../05-bundle_store/03-__init__/01-read_bundle/design.md) | load_bundle의 패키지 공개 호출 경계를 제공한다. | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.bundle_store.read_bundle`: [../../05-bundle_store/03-__init__/01-read_bundle/design.md](../../05-bundle_store/03-__init__/01-read_bundle/design.md) | 실제 호출의 반환·오류·외부 변화 대조 | 해당 대상 구현 완료·검증 통과 | 실제 대상을 연결한 검증 전 |
| `spec_parser.review.approve`: [../../06-review/06-__init__/04-approve/design.md](../../06-review/06-__init__/04-approve/design.md) | approve_snapshot의 패키지 공개 호출 경계를 제공한다. | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.review.approve`: [../../06-review/06-__init__/04-approve/design.md](../../06-review/06-__init__/04-approve/design.md) | 실제 호출의 반환·오류·외부 변화 대조 | 해당 대상 구현 완료·검증 통과 | 실제 대상을 연결한 검증 전 |
| `spec_parser.review.state_of`: [../../06-review/06-__init__/01-state_of/design.md](../../06-review/06-__init__/01-state_of/design.md) | evaluate의 패키지 공개 호출 경계를 제공한다. | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.review.state_of`: [../../06-review/06-__init__/01-state_of/design.md](../../06-review/06-__init__/01-state_of/design.md) | 실제 호출의 반환·오류·외부 변화 대조 | 해당 대상 구현 완료·검증 통과 | 실제 대상을 연결한 검증 전 |
| `spec_parser.bundle_store.commit_snapshot`: [../../05-bundle_store/03-__init__/02-commit_snapshot/design.md](../../05-bundle_store/03-__init__/02-commit_snapshot/design.md) | publish_bundle의 패키지 공개 호출 경계를 제공한다. | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.bundle_store.commit_snapshot`: [../../05-bundle_store/03-__init__/02-commit_snapshot/design.md](../../05-bundle_store/03-__init__/02-commit_snapshot/design.md) | 실제 호출의 반환·오류·외부 변화 대조 | 해당 대상 구현 완료·검증 통과 | 실제 대상을 연결한 검증 전 |
| `api.py`: [../design.md](../design.md) | 파싱·검수·수정·승인 공개 함수 연결 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.Error`: [../../01-types/46-error/design.md](../../01-types/46-error/design.md) | 공개 작업 실패 정보 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `types.py`: [../../01-types/design.md](../../01-types/design.md) | 공통 자료형·예외 선언 및 직렬화 계산 계약 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| [../05-_error_outcome/design.md](../05-_error_outcome/design.md) | 하위 예외를 공개 실패 결과로 변환 | 계약과 선언 | 구현 착수 전 |
| [../05-_error_outcome/design.md](../05-_error_outcome/design.md) | 오류 단계·공개 코드·저장 불명 표시 대조 | 구현 완료·검증 통과 | 실제 연결 검증 전 |

구현 착수를 위해 사용 대상 전체의 구현 완료를 기다리지 않는다. 계약·선언으로 독립 구현하고 실제 연결 검증 시 필요한 구현만 준비한다. 문서 번호는 착수·호출 순서가 아니다.

## 상세 동작

### 진입·오류 변환

1. 인자 타입·절대경로와 해당 spec·approval 필드를 검사한다. 계약 위반은 stage=input·INVALID_INPUT의 Outcome으로 반환한다.
2. 아래 작업 순서를 실행하며 하위 호출 직전 stage를 설정한다. 실패 시 이 소스 파일의 공개 오류 변환 계약에 따라 Outcome을 만들고 추가 저장을 하지 않는다.

### 작업 순서

1. bundle_store.read_bundle(bundle_dir)로 base를 읽는다.
2. stage=approve에서 approval.expected_snapshot_id가 base.snapshot_id와 다르면 STALE_SNAPSHOT으로 반환한다. 이미 승인된 현재 버전의 상태 계산보다 앞선다.
3. stage=review에서 review.state_of(base.snapshot)를 호출한다. 현재 상태가 approved이면 base를 그대로 반환한다.
4. review.approve(base.snapshot, base.snapshot_id, approval)를 호출한다. 미해결 지적·미검수·무효 기록이 있으면 NOT_READY로 반환한다.
5. bundle_store.commit_snapshot(bundle_dir, base.snapshot_id, 승인 snapshot, ())을 호출한다.
6. state=approved, outcome=ok로 반환한다.

### 공통 오류 처리·자원 정리

- PDF·페이지·비트맵·파일·HTTP 연결은 소유한 하위 작업의 finally에서 닫는다. 부모는 열린 자원 대신 값과 바이트를 전달한다.
- 부모의 base·source·document·delta·candidate는 호출 지역 상태이며 다른 호출과 공유하지 않는다.
- 프로세스 강제 종료 후에는 마지막으로 완료된 CURRENT만 유효하다. CURRENT 교체 후의 실패는 다시 읽어 커밋 여부를 판정한다. 저장되지 않은 외부 API 응답의 성공 여부를 추정하지 않으며 사용자가 검수를 다시 요청한다.
- 시각·난수·파일 열거 순서를 식별자나 처리 순서의 숨은 입력으로 사용하지 않는다. 같은 입력·기존 저장 상태·외부 응답에서 같은 호출·저장·반환을 만들도록 하위 계약을 고정한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| approve_pdf-01 작업 순서 2 | 오래된 expected_snapshot_id | 이미 승인됐어도 STALE_SNAPSHOT | 고정 하위 반환·실패를 주입하고 호출 순서·인자·게시 여부·최종 값을 대조한다. |
| approve_pdf-02 작업 순서 3 | 현재 상태 approved | 기존 버전 반환·approve와 commit 호출 0회 | 고정 하위 반환·실패를 주입하고 호출 순서·인자·게시 여부·최종 값을 대조한다. |
| approve_pdf-03 작업 순서 4 | 열린 지적 0·미검수 단위 있음 | NOT_READY·게시 없음 | 고정 하위 반환·실패를 주입하고 호출 순서·인자·게시 여부·최종 값을 대조한다. |
| approve_pdf-04 작업 순서 4~6 | 검수·사람 처리 완료·실제 사람 승인 | 승인 후보를 새 버전으로 게시한 뒤 approved·ok | 고정 하위 반환·실패를 주입하고 호출 순서·인자·게시 여부·최종 값을 대조한다. |
| approve_pdf-05 작업 순서 5 | 후보 생성 후 다른 버전 게시 | STALE_SNAPSHOT; 새 현재 버전에 승인 추가 없음 | 고정 하위 반환·실패를 주입하고 호출 순서·인자·게시 여부·최종 값을 대조한다. |
| approve_pdf-06 승인 이후 | 동일 영역 재생성, 실제 내용·지적 처리·정책 변경 | 승인 해시 두 값이 모두 유효한 동안만 승인 유지 | 각 세대를 다시 읽어 내용·근거 해시와 승인 기록을 확인한다. |
