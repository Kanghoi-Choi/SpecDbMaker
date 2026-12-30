# spec_parser.confirmed.apply_confirmed 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.confirmed.apply_confirmed`이고 구현 위치는 [../../../../../../src/spec_parser/confirmed.py](../../../../../../src/spec_parser/confirmed.py)이다.
- 사람이 확인한 한 판의 요청을 동일한 사본과 기준에만 적용한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../05-bundle_store/04-working/09-read_working_copy/design.md](../../05-bundle_store/04-working/09-read_working_copy/design.md)에서 원본과 사본 분리 계약을 따른다.
- [../08-_read_candidate/design.md](../08-_read_candidate/design.md)에서 바이트와 전체 영향 재확인 계약을 따른다.
- [../../02-api/06-_render_corrections/design.md](../../02-api/06-_render_corrections/design.md)에서 자료 전체 성공 계약을 따른다.
- [../../05-bundle_store/04-working/10-expected_id/design.md](../../05-bundle_store/04-working/10-expected_id/design.md)에서 독립적인 기대값 계약을 따른다.
- [../01-applicationreceipt/design.md](../01-applicationreceipt/design.md)에서 재개봉용 정보 계약을 따른다.
- [../09-_publish/design.md](../09-_publish/design.md)에서 한 번 반영하고 재확인 계약을 따른다.
- [../../02-api/05-_error_outcome/design.md](../../02-api/05-_error_outcome/design.md)에서 실패 단계 계약을 따른다.
- [../06-_uncertain/design.md](../06-_uncertain/design.md)에서 확인 불가 표시 계약을 따른다.

## 사용 조건과 보장

- 사용 전 보존할 원본과 별도 사본의 절대경로, 사본에서 계산한 미리보기와 원래 수정 바이트를 준비한다.
- 변경 여부와 공개 작업 결과를 포함한 확인 결과다. 실패 단계는 공개 오류에 남긴다.
- 게시 전에 멈추면 기존 세대를 유지한다. 게시 여부가 불확실할 때는 기대한 내용이 확인되기 전까지 성공으로 알리지 않는다.
- 호출자가 사람에게 사본 경로와 수정 전체를 제시한다. 동의 없이 반영하거나 미확인 결과를 자동 재시도하지 않는다.

## 호출 정의

```python
def apply_confirmed(
    bundle_dir: Path,
    correction: Path | bytes,
    preview: CorrectionPreview,
    *,
    original_dir: Path,
    confirmed: bool,
) -> ApplicationResult:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `bundle_dir` | `Path` | 위치 또는 이름 | 미리 본 작업 사본의 별도 절대경로다. |
| `correction` | `Path \| bytes` | 위치 또는 이름 | 직접 지정한 수정 파일의 절대경로 또는 확인한 초안의 정규 바이트다. |
| `preview` | `CorrectionPreview` | 위치 또는 이름 | 사용자에게 제시한 작업 사본의 결과 전체다. |
| `original_dir` | `Path` | 이름 전용 | 변경하지 않을 원본의 절대경로다. |
| `confirmed` | `bool` | 이름 전용 | 이 경로·버전·입력 전체에 대한 사람의 명시적 요청만 True다. False는 취소한다. |

## 반환값

반환 타입은 `ApplicationResult`이다. 변경 여부와 공개 작업 결과를 포함한 확인 결과다. 실패 단계는 공개 오류에 남긴다.

## 상태·외부 변화

검사·복사·추가 저장은 각 공개 작업에서만 실행한다. 저장소가 잠금과 임시 파일을 관리한다. 실제 검수와 사람의 최종 승인을 호출하지 않는다.

## 외부 형식

사용자가 제공한 바이트를 그대로 검증한다. 저장 묶음은 기존 형식만 사용한다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../05-bundle_store/04-working/09-read_working_copy/design.md](../../05-bundle_store/04-working/09-read_working_copy/design.md) | 원본과 사본 분리 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../08-_read_candidate/design.md](../08-_read_candidate/design.md) | 바이트와 전체 영향 재확인 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../02-api/06-_render_corrections/design.md](../../02-api/06-_render_corrections/design.md) | 자료 전체 성공 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../05-bundle_store/04-working/10-expected_id/design.md](../../05-bundle_store/04-working/10-expected_id/design.md) | 독립적인 기대값 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../01-applicationreceipt/design.md](../01-applicationreceipt/design.md) | 재개봉용 정보 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../09-_publish/design.md](../09-_publish/design.md) | 한 번 반영하고 재확인 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../02-api/05-_error_outcome/design.md](../../02-api/05-_error_outcome/design.md) | 실패 단계 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../06-_uncertain/design.md](../06-_uncertain/design.md) | 확인 불가 표시 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 정확히 False이면 경로 조회도 하지 않고 취소한다. 정확히 True인 요청만 허용한다. 절대경로와 수정 입력·미리보기 타입을 확인한다.
2. 원본에서 이어진 작업 사본을 읽는다. 해당 사본·기준·수정안과 이전 예상 전체가 일치하는지 다시 확인한다.
3. 이번에 계산한 자료 요청만 원본에서 생성한다. 실패하면 저장하지 않는다. 전체 후보와 성공 자료로 다음 세대 ID와 세대 번호를 계산한다.
4. 원래 작업 사본 경로와 직전 ID·예상 ID·세대·원본·수정안 지문·상태로 재확인 정보를 만들고 `_publish`를 호출한다.
5. 호출 전 오류는 해당 단계의 공개 오류와 미반영 결과로 반환한다. 게시 시도 뒤 예상하지 못한 오류는 불명으로 처리한다. 일부 요청만 선택해 다시 저장하지 않는다.

### 재시도·복구

수정이나 자료 생성은 자동으로 반복하지 않는다. 재개봉 전에는 불명 결과를 다음 요청으로 넘기지 않는다.

### 동시 실행

같은 기준을 읽은 요청 중 한 번만 같은 세대에 쓸 수 있다. 경합과 버전 불일치는 새 미리보기가 필요한 실패다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 취소 | False 및 잘못된 입력 | 경로 접근·게시 없이 취소 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 02 잘못된 동의 | True와 숫자 비교가 같은 1 | INVALID_INPUT | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 03 직접 반영 | 한 표에서 두 칸 확정 | 한 세대 증가와 두 처리 이력 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 04 생성 오류 | 영역 자료 일부만 성공 | ASSET_FAILED, 이전 세대 불변 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 05 명시적 재생성 | 내용은 그대로 재생성 요청 | 새 세대를 검증하고 기존 지적은 자동으로 닫지 않는다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
