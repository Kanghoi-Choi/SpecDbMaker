# spec_parser.confirmed._uncertain 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.confirmed._uncertain`이고 구현 위치는 [../../../../../../src/spec_parser/confirmed.py](../../../../../../src/spec_parser/confirmed.py)이다.
- 확인할 수 없는 게시 결과를 무조건 재시도하는 일을 막는다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../02-api/05-_error_outcome/design.md](../../02-api/05-_error_outcome/design.md)에서 오류 변환 계약을 따른다.
- [../02-applicationresult/design.md](../02-applicationresult/design.md)에서 저장 불명 표시 계약을 따른다.

## 사용 조건과 보장

- 사용 전 보존할 원본과 별도 사본의 절대경로, 사본에서 계산한 미리보기와 원래 수정 바이트를 준비한다.
- `unknown`과 저장 단계 오류를 담은 반환값이다.
- 게시 전에 멈추면 기존 세대를 유지한다. 게시 여부가 불확실할 때는 기대한 내용이 확인되기 전까지 성공으로 알리지 않는다.
- 호출자가 사람에게 사본 경로와 수정 전체를 제시한다. 동의 없이 반영하거나 미확인 결과를 자동 재시도하지 않는다.

## 호출 정의

```python
def _uncertain(
    receipt: ApplicationReceipt,
    observed: str | None,
    reason: str,
) -> ApplicationResult:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `receipt` | `ApplicationReceipt` | 위치 또는 이름 | 한 번 요청된 결과의 기대값이다. |
| `observed` | `str \| None` | 위치 또는 이름 | 열 수 있었으면 확인한 ID다. |
| `reason` | `str` | 위치 또는 이름 | 재개봉 실패, 반환 불일치 등 내부에서 정한 진단 코드다. |

## 반환값

반환 타입은 `ApplicationResult`이다. `unknown`과 저장 단계 오류를 담은 반환값이다.

## 상태·외부 변화

이미 진행한 요청의 결과만 조립한다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../02-api/05-_error_outcome/design.md](../../02-api/05-_error_outcome/design.md) | 오류 변환 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../02-applicationresult/design.md](../02-applicationresult/design.md) | 저장 불명 표시 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 원문을 포함하지 않는 코드와 `commit_state=unknown`으로 저장 오류를 구성한다.
2. 공개 수정 오류 변환을 거쳐 관찰값·확인 정보를 보존한 결과를 만든다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 읽기 실패 | 관찰값이 없음 | 성공 버전을 주지 않고 unknown을 유지한다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
