# spec_parser.confirmed._read_candidate 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.confirmed._read_candidate`이고 구현 위치는 [../../../../../../src/spec_parser/confirmed.py](../../../../../../src/spec_parser/confirmed.py)이다.
- 원래 바이트와 다시 계산한 미리보기 전체가 일치한 후보만 통과시킨다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../06-review/14-preview/10-_preview_candidate/design.md](../../06-review/14-preview/10-_preview_candidate/design.md)에서 후보를 포함한 재검사 계약을 따른다.
- [../../06-review/12-correction_io/design.md](../../06-review/12-correction_io/design.md)에서 파일 바이트 읽기 계약을 따른다.
- [../04-_same/design.md](../04-_same/design.md)에서 필드별 엄격 대조 계약을 따른다.

## 사용 조건과 보장

- 사용 전 보존할 원본과 별도 사본의 절대경로, 사본에서 계산한 미리보기와 원래 수정 바이트를 준비한다.
- 입력 파일을 다시 열지 않고 사용할 새 미리보기와 그때 검증한 후보를 반환한다.
- 게시 전에 멈추면 기존 세대를 유지한다. 게시 여부가 불확실할 때는 기대한 내용이 확인되기 전까지 성공으로 알리지 않는다.
- 호출자가 사람에게 사본 경로와 수정 전체를 제시한다. 동의 없이 반영하거나 미확인 결과를 자동 재시도하지 않는다.

## 호출 정의

```python
def _read_candidate(
    base: StoredSnapshot,
    correction: Path | bytes,
    preview: CorrectionPreview,
) -> tuple[CorrectionPreview, Snapshot]:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `base` | `StoredSnapshot` | 위치 또는 이름 | 원본과 이력을 대조한 사본이다. |
| `correction` | `Path \| bytes` | 위치 또는 이름 | 확인한 수정 파일의 절대경로 또는 의견으로 작성한 전체 불변 바이트다. |
| `preview` | `CorrectionPreview` | 위치 또는 이름 | 변경과 지적별 영향까지 사람이 확인한 사본의 결과다. |

## 반환값

반환 타입은 `tuple[CorrectionPreview, Snapshot]`이다. 입력 파일을 다시 열지 않고 사용할 새 미리보기와 그때 검증한 후보를 반환한다.

## 상태·외부 변화

경로로 요청한 경우에만 파일 한 번을 열어 읽는다. 후보를 게시하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../06-review/14-preview/10-_preview_candidate/design.md](../../06-review/14-preview/10-_preview_candidate/design.md) | 후보를 포함한 재검사 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../06-review/12-correction_io/design.md](../../06-review/12-correction_io/design.md) | 파일 바이트 읽기 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../04-_same/design.md](../04-_same/design.md) | 필드별 엄격 대조 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 실제 사본의 절대경로가 일치하는지 검사한다. 다른 경로는 `TARGET_MISMATCH`, 이전 ID나 세대는 `STALE_SNAPSHOT`으로 중단한다.
2. 기대 SHA-256의 문자열 형식을 확인한다. 경로 입력이면 전체를 한 번만 읽고 메모리 입력은 정확히 bytes만 허용한다.
3. 이 바이트와 이전 지문으로 `_preview_candidate`를 호출해 원문·선택·변경·검수 영향을 다시 구한다.
4. 새 결과와 원래 미리보기를 엄격히 비교한다. 다른 내용은 `PREVIEW_CHANGED`로 거절하고 일치하면 새 결과와 후보만 반환한다.

### 동시 실행

읽은 뒤 바뀐 파일은 사용하지 않는다. 이후 단계도 같은 요청에서 나온 후보·자료 요청만 사용한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 파일 교체 | 공백 하나라도 변경 | FILE_CHANGED, 게시 0건 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 02 맞바꿈 | 같은 내용의 다른 폴더 | TARGET_MISMATCH | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 03 내용 조작 | 후보의 사유나 예상 상태 필드만 변경 | 거부 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
