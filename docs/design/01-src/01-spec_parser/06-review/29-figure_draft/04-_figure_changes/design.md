# spec_parser.review.figure_draft._figure_changes 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.review.figure_draft._figure_changes`이고 구현 위치는 [../../../../../../../src/spec_parser/review/figure_draft.py](../../../../../../../src/spec_parser/review/figure_draft.py)이다.
- 한 쪽에 있는 여러 선택을 함께 보존하며 그림 내부 제외 근거를 한 번만 추가한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/45-storedsnapshot/design.md](../../../01-types/45-storedsnapshot/design.md)에서 기준 사본·세대와 원문 바이트 계약을 따른다.
- [../01-figurechoice/design.md](../01-figurechoice/design.md)에서 그림 하나에 대한 사용자의 선택 계약을 따른다.
- [../../28-figure_cases/01-figurecase/design.md](../../28-figure_cases/01-figurecase/design.md)에서 한 그림에서 선택할 지적과 원문 계약을 따른다.
- [../../../01-types/40-change/design.md](../../../01-types/40-change/design.md)에서 요소와 쪽의 전체 교체 계약을 따른다.
- [../../../01-types/17-excluded/design.md](../../../01-types/17-excluded/design.md)에서 그림 내부 제외 표시 계약을 따른다.
- [../03-_confirmed_figure/design.md](../03-_confirmed_figure/design.md)에서 그림 확정과 캡션 색인 이동 계약을 따른다.

## 사용 조건과 보장

- 사용 전 같은 사본에 대해 사람이 최신 원문과 지적을 검토했다. 내부 정의에는 검증된 현재 그림만 전달한다.
- 그림 영역이 있는 각 쪽을 쪽 번호순으로 한 번씩, 뒤이어 각 그림의 새 전체 값을 선택 순서대로 반환한다.
- 선택·자료·기준 불일치는 전체를 거부한다. 일부만 변경하지 않는다. 잘못된 입력은 CorrectionError, 손상된 기준의 상태 계산 오류는 ReviewError로 전파한다.
- 호출자가 실제 선택·작업자·확인 의사를 확인하고 수정안 바이트와 영향을 사용자에게 보여 준 뒤 별도의 확인을 받아야 한다. 실제 저장은 기존 확인 후 반영 절차를 따른다.

## 호출 정의

```python
def _figure_changes(
    base: StoredSnapshot, selected: tuple[tuple[FigureCase, FigureChoice], ...],
) -> tuple[Change, ...]:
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

반환 타입은 `tuple[Change, ...]`이다. 그림 영역이 있는 각 쪽을 쪽 번호순으로 한 번씩, 뒤이어 각 그림의 새 전체 값을 선택 순서대로 반환한다.

## 상태·외부 변화

전달된 사본과 선택은 변경하지 않는다. 파일이나 네트워크 접근이 없다. 처리 이력과 사용자 승인·검수 기록을 저장하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/45-storedsnapshot/design.md](../../../01-types/45-storedsnapshot/design.md) | 기준 사본·세대와 원문 바이트 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../01-figurechoice/design.md](../01-figurechoice/design.md) | 그림 하나에 대한 사용자의 선택 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../28-figure_cases/01-figurecase/design.md](../../28-figure_cases/01-figurecase/design.md) | 한 그림에서 선택할 지적과 원문 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/40-change/design.md](../../../01-types/40-change/design.md) | 요소와 쪽의 전체 교체 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/17-excluded/design.md](../../../01-types/17-excluded/design.md) | 그림 내부 제외 표시 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../03-_confirmed_figure/design.md](../03-_confirmed_figure/design.md) | 그림 확정과 캡션 색인 이동 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 현재 문서의 그림과 쪽을 ID로 찾고 선택된 그림마다 확정 요소와 figure_internal 제외 조각을 만든다.
2. 같은 쪽이면 원래 제외 기록 뒤에 모든 선택 영역을 문서 순서로 추가해 쪽 전체 교체 한 건만 만든다. 캡션이 앞쪽에 따로 있으면 그 쪽에 제외 근거를 추가하지 않는다.
3. 자산 요청을 삭제하거나 새 요소 ID를 만들지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 같은 쪽 | 독립 그림 두 개와 먼저 있던 제외 기록 | 쪽 하나와 요소 두 개 교체 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 02 두 쪽 | 이전 쪽에 캡션만 있는 그림 | 도해 쪽만 바꾸고 표제 위치를 보존 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
