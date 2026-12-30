# spec_parser.confirmed.correction_bytes 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.confirmed.correction_bytes`이고 구현 위치는 [../../../../../../src/spec_parser/confirmed.py](../../../../../../src/spec_parser/confirmed.py)이다.
- 검수 의견에서 작성한 수정안을 미리보기와 동일한 정규 바이트로 꺼낸다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../06-review/14-preview/design.md](../../06-review/14-preview/design.md)에서 기대 바이트 지문 계약을 따른다.
- [../../06-review/08-feedback/design.md](../../06-review/08-feedback/design.md)에서 정규 JSON 계약을 따른다.
- [../../06-review/15-draft/design.md](../../06-review/15-draft/design.md)에서 의견 기반 수정안 계약을 따른다.

## 사용 조건과 보장

- 사용 전 보존할 원본과 별도 사본의 절대경로, 사본에서 계산한 미리보기와 원래 수정 바이트를 준비한다.
- 수정안의 다섯 필드만 직렬화한 UTF-8 바이트다.
- 잘못된 형태나 지문이면 수정 예외를 낸다.
- 호출자가 사람에게 사본 경로와 수정 전체를 제시한다. 동의 없이 반영하거나 미확인 결과를 자동 재시도하지 않는다.

## 호출 정의

```python
def correction_bytes(preview: CorrectionPreview) -> bytes:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `preview` | `CorrectionPreview` | 위치 또는 이름 | 의견으로 작성한 한 판의 미리보기다. |

## 반환값

반환 타입은 `bytes`이다. 수정안의 다섯 필드만 직렬화한 UTF-8 바이트다.

## 상태·외부 변화

읽기와 저장 없이 메모리에서 변환한다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../06-review/14-preview/design.md](../../06-review/14-preview/design.md) | 기대 바이트 지문 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../06-review/08-feedback/design.md](../../06-review/08-feedback/design.md) | 정규 JSON | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../06-review/15-draft/design.md](../../06-review/15-draft/design.md) | 의견 기반 수정안 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 정확한 미리보기 타입을 요구하고 `corrections`만 의견 기반 수정안과 같은 방식으로 직렬화한다.
2. 원래 지문과 다르면 `INVALID_CORRECTION`의 `FILE_CHANGED`로 거절한다. 파일에서 읽은 비정규 JSON은 실제 파일을 입력으로 사용한다.
3. 같으면 이 바이트를 반환한다. 인코딩할 수 없는 내용은 `INVALID_CORRECTION`의 `SCHEMA`로 전달한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 직접 작성 | 의견에서 만든 두 칸 변경 | 미리보기와 같은 바이트 지문 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 02 원본 공백 | 공백이 들어간 직접 수정 파일 | 정규화해서 저장하지 않고 원래 파일을 요구한다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
