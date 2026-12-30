# spec_parser.confirmed._validate_receipt 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.confirmed._validate_receipt`이고 구현 위치는 [../../../../../../src/spec_parser/confirmed.py](../../../../../../src/spec_parser/confirmed.py)이다.
- 재확인에 필요한 경로·세대·기대값이 온전한지 검사한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../01-applicationreceipt/design.md](../01-applicationreceipt/design.md)에서 재확인 입력 범위 계약을 따른다.

## 사용 조건과 보장

- 사용 전 보존할 원본과 별도 사본의 절대경로, 사본에서 계산한 미리보기와 원래 수정 바이트를 준비한다.
- 요구 필드를 만족하면 None을 반환한다.
- 부적합한 요청에서 저장소를 호출하지 않는다.
- 호출자가 사람에게 사본 경로와 수정 전체를 제시한다. 동의 없이 반영하거나 미확인 결과를 자동 재시도하지 않는다.

## 호출 정의

```python
def _validate_receipt(receipt: ApplicationReceipt) -> None:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `receipt` | `ApplicationReceipt` | 위치 또는 이름 | 호출자가 같은 요청에서 보관한 확인 정보다. |

## 반환값

반환 타입은 `None`이다. 요구 필드를 만족하면 None을 반환한다.

## 상태·외부 변화

경로 문자열과 반환 필드만 읽는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../01-applicationreceipt/design.md](../01-applicationreceipt/design.md) | 재확인 입력 범위 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 정확한 자료형, 절대경로와 경로 성분, 세대의 정수 타입과 최솟값을 확인한다.
2. 공개 상태와 네 지문의 형식·타입을 검사한다. 위반하면 `CorrectionError`의 `INVALID_INPUT`으로 즉시 실패한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 잘못된 번호 | 정수 대신 True | 읽기 없이 INVALID_INPUT | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 02 신설 | 다른 ID와 세대 2 | 통과 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
