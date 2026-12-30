# spec_parser.review.figure_draft.draft_figures 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.review.figure_draft.draft_figures`이고 구현 위치는 [../../../../../../../src/spec_parser/review/figure_draft.py](../../../../../../../src/spec_parser/review/figure_draft.py)이다.
- 원문 확인을 마친 여러 그림을 같은 사본의 단일 수정안 바이트로 준비한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/45-storedsnapshot/design.md](../../../01-types/45-storedsnapshot/design.md)에서 기준 사본·세대와 원문 바이트 계약을 따른다.
- [../01-figurechoice/design.md](../01-figurechoice/design.md)에서 그림 하나에 대한 사용자의 선택 계약을 따른다.
- [../../../01-types/42-correctionset/design.md](../../../01-types/42-correctionset/design.md)에서 사람이 선택한 수정안 전체 계약을 따른다.
- [../../../01-types/54-correctionerror/design.md](../../../01-types/54-correctionerror/design.md)에서 잘못된 선택과 오래된 버전 거부 계약을 따른다.
- [../../08-feedback/17-_canonical/design.md](../../08-feedback/17-_canonical/design.md)에서 정규 JSON 계약을 따른다.
- [../../08-feedback/18-_is_digest/design.md](../../08-feedback/18-_is_digest/design.md)에서 소문자 SHA-256 유효성 계약을 따른다.
- [../../../01-types/59-recheck_text/design.md](../../../01-types/59-recheck_text/design.md)에서 읽을 수 있는 입력 계약을 따른다.
- [../02-_selected/design.md](../02-_selected/design.md)에서 선택 대조 계약을 따른다.
- [../04-_figure_changes/design.md](../04-_figure_changes/design.md)에서 같은 쪽 합산 계약을 따른다.
- [../05-_figure_resolutions/design.md](../05-_figure_resolutions/design.md)에서 지적별 원래 근거 보존 계약을 따른다.
- [../../12-correction_io/05-decode_corrections/design.md](../../12-correction_io/05-decode_corrections/design.md)에서 스키마·값 검사 계약을 따른다.

## 사용 조건과 보장

- 사용 전 같은 사본에 대해 사람이 최신 원문과 지적을 검토했다. 내부 정의에는 검증된 현재 그림만 전달한다.
- 미리보기에서 다시 검사할 기존 스키마의 UTF-8 JSON 바이트다. 해당 사본에 반영하지 않는다.
- 선택·자료·기준 불일치는 전체를 거부한다. 일부만 변경하지 않는다. 잘못된 입력은 CorrectionError, 손상된 기준의 상태 계산 오류는 ReviewError로 전파한다.
- 호출자가 실제 선택·작업자·확인 의사를 확인하고 수정안 바이트와 영향을 사용자에게 보여 준 뒤 별도의 확인을 받아야 한다. 실제 저장은 기존 확인 후 반영 절차를 따른다.

## 호출 정의

```python
def draft_figures(
    base: StoredSnapshot, choices: tuple[FigureChoice, ...], *, expected_snapshot_id: str,
    expected_generation: int, actor: str,
) -> bytes:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `base` | `StoredSnapshot` | 위치 또는 이름 | 검수용 현재 사본 |
| `choices` | `tuple[FigureChoice, ...]` | 위치 또는 이름 | 한 판에서 직접 확인한 서로 다른 그림에 대한 선택 목록. 한 건 이상 |
| `expected_snapshot_id` | `str` | 이름 전용 | 선택 당시 기준의 소문자 SHA-256 지문 |
| `expected_generation` | `int` | 이름 전용 | 선택한 사본의 양의 세대 번호 |
| `actor` | `str` | 이름 전용 | 판독 가능한 작업자 이름 |

## 반환값

반환 타입은 `bytes`이다. 미리보기에서 다시 검사할 기존 스키마의 UTF-8 JSON 바이트다. 해당 사본에 반영하지 않는다.

## 상태·외부 변화

전달된 사본과 선택은 변경하지 않는다. 파일이나 네트워크 접근이 없다. 처리 이력과 사용자 승인·검수 기록을 저장하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/45-storedsnapshot/design.md](../../../01-types/45-storedsnapshot/design.md) | 기준 사본·세대와 원문 바이트 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../01-figurechoice/design.md](../01-figurechoice/design.md) | 그림 하나에 대한 사용자의 선택 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/42-correctionset/design.md](../../../01-types/42-correctionset/design.md) | 사람이 선택한 수정안 전체 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/54-correctionerror/design.md](../../../01-types/54-correctionerror/design.md) | 잘못된 선택과 오래된 버전 거부 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../08-feedback/17-_canonical/design.md](../../08-feedback/17-_canonical/design.md) | 정규 JSON | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../08-feedback/18-_is_digest/design.md](../../08-feedback/18-_is_digest/design.md) | 소문자 SHA-256 유효성 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/59-recheck_text/design.md](../../../01-types/59-recheck_text/design.md) | 읽을 수 있는 입력 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../02-_selected/design.md](../02-_selected/design.md) | 선택 대조 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../04-_figure_changes/design.md](../04-_figure_changes/design.md) | 같은 쪽 합산 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../05-_figure_resolutions/design.md](../05-_figure_resolutions/design.md) | 지적별 원래 근거 보존 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../12-correction_io/05-decode_corrections/design.md](../../12-correction_io/05-decode_corrections/design.md) | 스키마·값 검사 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 작업자와 빈 선택·기준 자료형을 검사한다. 눈에 보이지 않는 작업자·사유, 불리언 세대 번호 등은 허용하지 않는다. 선택 당시의 세대·버전 및 현재 원문 PDF 바이트의 지문이 맞는지 대조한다.
2. 그림별 선택을 재확인하고 쪽·그림 전체 교체, 지적별 처리 목록을 순서대로 만든다. 하나라도 실패하면 전체를 거부한다.
3. 기존 수정안 자료를 만들고 정규 바이트를 다시 복원해 유효성을 검사한다. 원문 문자와 영향, 새로 열리는 지적은 같은 바이트를 기존 미리보기에 전달해 확인한다. 이 호출은 원본과 저장 사본을 변경하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 한 번의 선택 | 두 그림과 그 안의 여러 방향 지적 | 선택 순서에 독립적인 같은 바이트, 원문 및 사본 불변 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 02 예전 상태 | 다른 세대, 교체된 PDF 바이트, 선택 당시와 달라진 지적 | 전체 실패 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 03 검수와 승인 | 기존 모의 검수 성공 및 다른 판단이 있는 쪽 | 미리보기와 합성 사본 반영의 새로 열린 지적·재검수 상태가 맞고 최종 승인은 별개 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
