# spec_parser.review.figure_draft._figure_resolutions 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.review.figure_draft._figure_resolutions`이고 구현 위치는 [../../../../../../../src/spec_parser/review/figure_draft.py](../../../../../../../src/spec_parser/review/figure_draft.py)이다.
- 각 그림의 원래 지적마다 처리 이유와 해당 원문 조각을 보존한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/45-storedsnapshot/design.md](../../../01-types/45-storedsnapshot/design.md)에서 기준 사본·세대와 원문 바이트 계약을 따른다.
- [../01-figurechoice/design.md](../01-figurechoice/design.md)에서 그림 하나에 대한 사용자의 선택 계약을 따른다.
- [../../28-figure_cases/01-figurecase/design.md](../../28-figure_cases/01-figurecase/design.md)에서 한 그림에서 선택할 지적과 원문 계약을 따른다.
- [../../../01-types/41-resolution/design.md](../../../01-types/41-resolution/design.md)에서 개별 지적 처리 계약을 따른다.
- [../../../01-types/54-correctionerror/design.md](../../../01-types/54-correctionerror/design.md)에서 잘못된 선택과 오래된 버전 거부 계약을 따른다.

## 사용 조건과 보장

- 사용 전 같은 사본에 대해 사람이 최신 원문과 지적을 검토했다. 내부 정의에는 검증된 현재 그림만 전달한다.
- 선택한 원래 지적의 ID가 각각 한 번 들어간 처리 목록을 반환한다.
- 선택·자료·기준 불일치는 전체를 거부한다. 일부만 변경하지 않는다. 잘못된 입력은 CorrectionError, 손상된 기준의 상태 계산 오류는 ReviewError로 전파한다.
- 호출자가 실제 선택·작업자·확인 의사를 확인하고 수정안 바이트와 영향을 사용자에게 보여 준 뒤 별도의 확인을 받아야 한다. 실제 저장은 기존 확인 후 반영 절차를 따른다.

## 호출 정의

```python
def _figure_resolutions(
    base: StoredSnapshot, selected: tuple[tuple[FigureCase, FigureChoice], ...],
) -> tuple[Resolution, ...]:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `base` | `StoredSnapshot` | 위치 또는 이름 | 검수용 현재 사본 |
| `selected` | `tuple[tuple[FigureCase, FigureChoice], ...]` | 위치 또는 이름 | 현재 판에서 선택을 다시 검증한 그림과 해당 결정을 하나씩 대응시킨 목록 |

## 반환값

반환 타입은 `tuple[Resolution, ...]`이다. 선택한 원래 지적의 ID가 각각 한 번 들어간 처리 목록을 반환한다.

## 상태·외부 변화

전달된 사본과 선택은 변경하지 않는다. 파일이나 네트워크 접근이 없다. 처리 이력과 사용자 승인·검수 기록을 저장하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/45-storedsnapshot/design.md](../../../01-types/45-storedsnapshot/design.md) | 기준 사본·세대와 원문 바이트 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../01-figurechoice/design.md](../01-figurechoice/design.md) | 그림 하나에 대한 사용자의 선택 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../28-figure_cases/01-figurecase/design.md](../../28-figure_cases/01-figurecase/design.md) | 한 그림에서 선택할 지적과 원문 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/41-resolution/design.md](../../../01-types/41-resolution/design.md) | 개별 지적 처리 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/54-correctionerror/design.md](../../../01-types/54-correctionerror/design.md) | 잘못된 선택과 오래된 버전 거부 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 구조 확정은 실제 요소 변경을 동반한 fixed다. 원래 그림의 영역·모든 내부 문자·캡션 조각 전부를 처리 근거에 보존한다. 종류 확인은 그림 확정과 제외 기록 변경에 연결해 영역을 근거로 fixed를 쓴다.
2. 방향을 확인할 글자가 그림 안으로 이동하면 각 글자에 대한 방향 지적도 각자의 원래 조각과 함께 fixed로 처리한다. 회전이나 한 문자의 원래 행렬을 고쳐 쓰지 않는다. 인쇄 캡션이 실제로 없다는 별도 확인은 CAPTION_MISSING에만 rejected로 남긴다.
3. 사람이 입력한 원문 사유를 지적마다 유지하고, 선언한 처리 설명을 붙여 변경과 부재 확인을 구분한다. 선택한 묶음의 지적 목록과 한 건이라도 다르면 전부 거부한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 내부 문자 | 공백 하나와 다른 기울어진 문자, 종류 및 구조 | 각 원래 ID와 고유 근거로 fixed | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 02 제목 없음 | 인쇄되지 않음을 확인한 누락 지적 | 해당 지적에만 rejected | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
