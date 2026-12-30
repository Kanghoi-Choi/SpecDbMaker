# spec_parser.review.comment_draft.draft_comments 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.review.comment_draft.draft_comments`이고 구현 위치는 [../../../../../../../src/spec_parser/review/comment_draft.py](../../../../../../../src/spec_parser/review/comment_draft.py)이다.
- 직접 확인한 기울인 주석의 문자 방향 지적만 기각하는 수정안 바이트를 만든다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/45-storedsnapshot/design.md](../../../01-types/45-storedsnapshot/design.md)에서 원문 바이트와 사본의 세대·버전 계약을 따른다.
- [../01-commentchoice/design.md](../01-commentchoice/design.md)에서 주석 한 줄에 대한 결정 계약을 따른다.
- [../../../01-types/59-recheck_text/design.md](../../../01-types/59-recheck_text/design.md)에서 읽을 수 있는 사유·작업자 이름 계약을 따른다.
- [../../../01-types/54-correctionerror/design.md](../../../01-types/54-correctionerror/design.md)에서 잘못된 자료와 선택 거부 계약을 따른다.
- [../../08-feedback/18-_is_digest/design.md](../../08-feedback/18-_is_digest/design.md)에서 소문자 SHA-256 형식 계약을 따른다.
- [../../../01-types/42-correctionset/design.md](../../../01-types/42-correctionset/design.md)에서 지적별 결정이 있는 전체 수정안 계약을 따른다.
- [../02-_comment_resolutions/design.md](../02-_comment_resolutions/design.md)에서 원래 지적별 기각 내역 계약을 따른다.
- [../../08-feedback/17-_canonical/design.md](../../08-feedback/17-_canonical/design.md)에서 정규 바이트 계약을 따른다.
- [../../12-correction_io/05-decode_corrections/design.md](../../12-correction_io/05-decode_corrections/design.md)에서 수정안 형식 검사 계약을 따른다.

## 사용 조건과 보장

- 사용 전 사용자가 각 선택 줄의 실제 인쇄와 문자 순서를 보고 지적마다 별도 수정이 필요하지 않다고 확인했다.
- 기존 수정안 확인 도구에 그대로 전달할 UTF-8 JSON 바이트다. 사본 자체를 변경하지 않는다.
- 선택·자료·기준 불일치는 전체를 거부한다. 일부만 변경하지 않는다. 잘못된 입력은 CorrectionError, 손상된 기준의 상태 계산 오류는 ReviewError로 전파한다.
- 호출자가 실제 선택·작업자·확인 의사를 확인하고 수정안 바이트와 영향을 사용자에게 보여 준 뒤 별도의 확인을 받아야 한다. 실제 저장은 기존 확인 후 반영 절차를 따른다.

## 호출 정의

```python
def draft_comments(
    base: StoredSnapshot, choices: tuple[CommentChoice, ...], *, expected_snapshot_id: str,
    expected_generation: int, actor: str,
) -> bytes:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `base` | `StoredSnapshot` | 위치 또는 이름 | 사람이 본 현재 사본 |
| `choices` | `tuple[CommentChoice, ...]` | 위치 또는 이름 | 직접 확인한 각 줄의 명시적인 근거 |
| `expected_snapshot_id` | `str` | 이름 전용 | 확인한 기준 사본의 지문 |
| `expected_generation` | `int` | 이름 전용 | 선택 당시 사본의 양의 세대 번호 |
| `actor` | `str` | 이름 전용 | 확인한 작업자 |

## 반환값

반환 타입은 `bytes`이다. 기존 수정안 확인 도구에 그대로 전달할 UTF-8 JSON 바이트다. 사본 자체를 변경하지 않는다.

## 상태·외부 변화

전달된 사본과 선택은 변경하지 않는다. 파일이나 네트워크 접근이 없다. 처리 이력과 사용자 승인·검수 기록을 저장하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/45-storedsnapshot/design.md](../../../01-types/45-storedsnapshot/design.md) | 원문 바이트와 사본의 세대·버전 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../01-commentchoice/design.md](../01-commentchoice/design.md) | 주석 한 줄에 대한 결정 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/59-recheck_text/design.md](../../../01-types/59-recheck_text/design.md) | 읽을 수 있는 사유·작업자 이름 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/54-correctionerror/design.md](../../../01-types/54-correctionerror/design.md) | 잘못된 자료와 선택 거부 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../08-feedback/18-_is_digest/design.md](../../08-feedback/18-_is_digest/design.md) | 소문자 SHA-256 형식 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/42-correctionset/design.md](../../../01-types/42-correctionset/design.md) | 지적별 결정이 있는 전체 수정안 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../02-_comment_resolutions/design.md](../02-_comment_resolutions/design.md) | 원래 지적별 기각 내역 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../08-feedback/17-_canonical/design.md](../../08-feedback/17-_canonical/design.md) | 정규 바이트 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../12-correction_io/05-decode_corrections/design.md](../../12-correction_io/05-decode_corrections/design.md) | 수정안 형식 검사 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 현재 저장 사본과 기준 지문·세대, 원문 바이트의 지문, 선택과 작업자를 대조한다. 다른 사본의 결정을 옮기지 않는다.
2. 문자별 기각 내역 외의 변경을 만들지 않는다. 정규 바이트로 직렬화한 결과를 다시 해석해 기존 형식을 확인한다. 오류가 있으면 부분 결과를 주지 않는다.
3. 문자 근거의 실제 일치와 승인·검수 상태 영향은 같은 바이트의 미리보기와 반영 확인에서 대조한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 한 줄 | 원래 번호와 원문 공백을 직접 확인 | 한 줄의 문자 수만큼 기각한다. 원래 방향은 바뀌지 않는다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 02 오래된 선택 | 세대 번호만 달라짐 | STALE_SNAPSHOT | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 03 불일치 | 문서 바이트나 판별 지문이 달라짐 | 전체 실패 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
