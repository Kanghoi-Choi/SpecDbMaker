# spec_parser.review.comment_draft._comment_resolutions 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.review.comment_draft._comment_resolutions`이고 구현 위치는 [../../../../../../../src/spec_parser/review/comment_draft.py](../../../../../../../src/spec_parser/review/comment_draft.py)이다.
- 현재 한 줄의 원문과 선택을 대조하고 원래 지적별로 판단 근거를 남긴다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/45-storedsnapshot/design.md](../../../01-types/45-storedsnapshot/design.md)에서 원문 바이트와 사본의 세대·버전 계약을 따른다.
- [../01-commentchoice/design.md](../01-commentchoice/design.md)에서 주석 한 줄에 대한 결정 계약을 따른다.
- [../../../01-types/41-resolution/design.md](../../../01-types/41-resolution/design.md)에서 원래 지적과 처리 사유·증거 계약을 따른다.
- [../../30-comment_lines/01-commentline/design.md](../../30-comment_lines/01-commentline/design.md)에서 주석별 원문·지적과 선택 지문 계약을 따른다.
- [../../30-comment_lines/06-comment_lines/design.md](../../30-comment_lines/06-comment_lines/design.md)에서 현재 원문 줄 다시 대조 계약을 따른다.
- [../../08-feedback/18-_is_digest/design.md](../../08-feedback/18-_is_digest/design.md)에서 소문자 SHA-256 형식 계약을 따른다.
- [../../../01-types/59-recheck_text/design.md](../../../01-types/59-recheck_text/design.md)에서 읽을 수 있는 사유·작업자 이름 계약을 따른다.
- [../../../01-types/54-correctionerror/design.md](../../../01-types/54-correctionerror/design.md)에서 잘못된 자료와 선택 거부 계약을 따른다.

## 사용 조건과 보장

- 사용 전 사용자가 각 선택 줄의 실제 인쇄와 문자 순서를 보고 지적마다 별도 수정이 필요하지 않다고 확인했다.
- 입력 순서와 관계없이 원래 쪽과 인쇄 순으로 정렬한 문자별 기각 내역이다.
- 선택·자료·기준 불일치는 전체를 거부한다. 일부만 변경하지 않는다. 잘못된 입력은 CorrectionError, 손상된 기준의 상태 계산 오류는 ReviewError로 전파한다.
- 호출자가 실제 선택·작업자·확인 의사를 확인하고 수정안 바이트와 영향을 사용자에게 보여 준 뒤 별도의 확인을 받아야 한다. 실제 저장은 기존 확인 후 반영 절차를 따른다.

## 호출 정의

```python
def _comment_resolutions(
    base: StoredSnapshot, choices: tuple[CommentChoice, ...],
) -> tuple[Resolution, ...]:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `base` | `StoredSnapshot` | 위치 또는 이름 | 사용자가 확인한 현재의 사본 |
| `choices` | `tuple[CommentChoice, ...]` | 위치 또는 이름 | 직접 확인한 줄의 선택 한 개 이상 |

## 반환값

반환 타입은 `tuple[Resolution, ...]`이다. 입력 순서와 관계없이 원래 쪽과 인쇄 순으로 정렬한 문자별 기각 내역이다.

## 상태·외부 변화

전달된 사본과 선택은 변경하지 않는다. 파일이나 네트워크 접근이 없다. 처리 이력과 사용자 승인·검수 기록을 저장하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/45-storedsnapshot/design.md](../../../01-types/45-storedsnapshot/design.md) | 원문 바이트와 사본의 세대·버전 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../01-commentchoice/design.md](../01-commentchoice/design.md) | 주석 한 줄에 대한 결정 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/41-resolution/design.md](../../../01-types/41-resolution/design.md) | 원래 지적과 처리 사유·증거 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../30-comment_lines/01-commentline/design.md](../../30-comment_lines/01-commentline/design.md) | 주석별 원문·지적과 선택 지문 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../30-comment_lines/06-comment_lines/design.md](../../30-comment_lines/06-comment_lines/design.md) | 현재 원문 줄 다시 대조 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../08-feedback/18-_is_digest/design.md](../../08-feedback/18-_is_digest/design.md) | 소문자 SHA-256 형식 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/59-recheck_text/design.md](../../../01-types/59-recheck_text/design.md) | 읽을 수 있는 사유·작업자 이름 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/54-correctionerror/design.md](../../../01-types/54-correctionerror/design.md) | 잘못된 자료와 선택 거부 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 중복 선택이나 지문·첫 지적 ID·사유·확인값 오류가 있으면 전부 거부한다.
2. 현재 사본의 줄을 다시 계산하고 첫 문자의 지적 ID와 지문이 같은 줄만 선택한다. 요청한 줄이 빠지거나 지문이 바뀌면 전부 거부한다.
3. 선택한 줄의 지적마다 사용자가 왼쪽부터 확인한 이유와 원래 해당 문자 조각을 남긴다. 기존 처리나 미선택 지적은 포함하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 순서 | 두 줄을 반대로 선택 | 원래 순서의 같은 근거 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 02 변경 | 다른 판의 선택·변경된 지문·문자 ID·겹치는 선택 | 모두 거부 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
