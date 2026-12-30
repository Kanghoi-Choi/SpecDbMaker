# spec_parser.confirmed.recheck_application 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.confirmed.recheck_application`이고 구현 위치는 [../../../../../../src/spec_parser/confirmed.py](../../../../../../src/spec_parser/confirmed.py)이다.
- 저장을 다시 시도하지 않고 현재 세대와 기대한 결과를 비교한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../05-_validate_receipt/design.md](../05-_validate_receipt/design.md)에서 형식 검사 계약을 따른다.
- [../../05-bundle_store/03-__init__/01-read_bundle/design.md](../../05-bundle_store/03-__init__/01-read_bundle/design.md)에서 현재 포인터·원본·자료 검사 계약을 따른다.
- [../../06-review/06-__init__/01-state_of/design.md](../../06-review/06-__init__/01-state_of/design.md)에서 실제 검수 상태 계약을 따른다.
- [../06-_uncertain/design.md](../06-_uncertain/design.md)에서 불확실한 결과 계약을 따른다.
- [../02-applicationresult/design.md](../02-applicationresult/design.md)에서 확인 결과 계약을 따른다.
- [../../02-api/05-_error_outcome/design.md](../../02-api/05-_error_outcome/design.md)에서 미반영 단계 오류 계약을 따른다.
- [../../05-bundle_store/04-working/03-_envelope/design.md](../../05-bundle_store/04-working/03-_envelope/design.md)에서 추가 세대의 부모 확인 계약을 따른다.

## 사용 조건과 보장

- 사용 전 같은 요청의 반환값에 있는 정보를 그대로 준비한다.
- 예상 세대가 보이면 `published` 또는 `unchanged`, 직전 기준이면 `not_published`, 나머지는 `unknown`으로 구분한다.
- 잘못된 확인 정보에는 입력 예외를 낸다. 유효한 정보로 현재 결과를 읽지 못하면 unknown을 반환한다.
- 호출자가 사람에게 사본 경로와 수정 전체를 제시한다. 동의 없이 반영하거나 미확인 결과를 자동 재시도하지 않는다.

## 호출 정의

```python
def recheck_application(receipt: ApplicationReceipt) -> ApplicationResult:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `receipt` | `ApplicationReceipt` | 위치 또는 이름 | 반영 요청 도중 계산해 보관한 신뢰 가능한 정보다. |

## 반환값

반환 타입은 `ApplicationResult`이다. 예상 세대가 보이면 `published` 또는 `unchanged`, 직전 기준이면 `not_published`, 나머지는 `unknown`으로 구분한다.

## 상태·외부 변화

저장소를 읽을 뿐이며 변경·생성·승인·검수를 실행하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../05-_validate_receipt/design.md](../05-_validate_receipt/design.md) | 형식 검사 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../05-bundle_store/03-__init__/01-read_bundle/design.md](../../05-bundle_store/03-__init__/01-read_bundle/design.md) | 현재 포인터·원본·자료 검사 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../06-review/06-__init__/01-state_of/design.md](../../06-review/06-__init__/01-state_of/design.md) | 실제 검수 상태 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../06-_uncertain/design.md](../06-_uncertain/design.md) | 불확실한 결과 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../02-applicationresult/design.md](../02-applicationresult/design.md) | 확인 결과 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../02-api/05-_error_outcome/design.md](../../02-api/05-_error_outcome/design.md) | 미반영 단계 오류 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../05-bundle_store/04-working/03-_envelope/design.md](../../05-bundle_store/04-working/03-_envelope/design.md) | 추가 세대의 부모 확인 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 입력 형식을 검사한다. `read_bundle`로 지정한 사본을 한 번 열고 원본·현재 세대·문서·자료 무결성과 ID를 확인한다.
2. 예상과 다르지만 새 게시가 필요했고 직전 ID와 세대 번호·원본이 일치하면 미반영을 반환한다. 그 밖의 다른 ID는 저장 불명이다.
3. 예상 ID와 같아도 실제 경로·세대·원본·변경 시 부모 ID·검수 상태가 다르면 저장 불명이다. 읽기나 상태 확인에 실패해도 다시 쓰지 않는다.
4. 일치한 상태에서 `needs_correction`이면 `partial`, 나머지는 `ok`로 문서·버전과 상태를 전달한다. 이전 ID와 같으면 `unchanged`다.

### 재시도·복구

같은 정보로 여러 번 확인할 수 있다. 잠긴 묶음의 재게시나 이전 세대로의 되돌림은 수행하지 않는다.

### 동시 실행

해당 읽기가 확인한 포인터를 기준으로 판정한다. 다른 작업의 후속 버전만 보일 때 이전 요청의 성공을 추정하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 성공 | 기대 세대와 저장 자료가 일치 | 현재 값이 published로 반환된다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 02 기준 그대로 | 예상된 새 세대가 없고 직전 기준 유지 | not_published | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 03 불확실 | 다른 세대 또는 손상된 자료 | unknown, 저장 호출 0회 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 04 부모 불일치 | 실제 ID는 같고 확인 정보의 기존 ID만 다름 | unknown이며 게시하지 않는다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
