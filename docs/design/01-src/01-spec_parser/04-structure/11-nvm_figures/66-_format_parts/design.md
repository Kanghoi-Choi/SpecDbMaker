# spec_parser.structure.nvm_figures._format_parts 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.structure.nvm_figures._format_parts`이고 구현 위치는 [../../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../../src/spec_parser/structure/nvm_figures.py)이다.
- 형식 목록의 좌우 괄호와 가운데의 선 또는 격자를 세 후보의 원래 위치에 대응시킨다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)에서 원래 도형 외곽 계약을 따른다.
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)에서 원문 획·방향 계약을 따른다.
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)에서 가운데의 원래 격자 계약을 따른다.
- [../65-_format_grid/design.md](../65-_format_grid/design.md)에서 격자 칸과 선의 대조 계약을 따른다.

## 사용 조건과 보장

원문과 일치한 판과 해당 쪽의 세 후보를 좌우 순으로 받는다. 계약을 지킨 입력의 판정 근거가 부족하면 보류한다. 입력 계약 위반 등에 따른 예기치 않은 오류는 전파한다.

## 호출 정의

```python
def _format_parts(boxes: tuple[Box, ...], strokes: tuple[tuple[Edge, ...], ...], edges: tuple[Edge, ...], grid: TableCandidate | None) -> bool:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `boxes` | `tuple[Box, ...]` | 위치 또는 이름 | 왼쪽·가운데·오른쪽 후보의 원래 영역 |
| `strokes` | `tuple[tuple[Edge, ...], ...]` | 위치 또는 이름 | 각 후보의 선. 격자는 빈 튜플로 표시한다. |
| `edges` | `tuple[Edge, ...]` | 위치 또는 이름 | 제목 아래 같은 영역의 원문 모든 획 |
| `grid` | `TableCandidate | None` | 위치 또는 이름 | 1.2에서 가운데를 차지한 원문 격자 |

## 반환값

반환 타입은 `bool`이다. 세 후보의 모든 획과 영역이 확인됐을 때만 참이다.

## 상태·외부 변화

입력과 문자·표시·위치·근거를 수정하지 않는다. 외부 자료를 열지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | 원래 도형 외곽 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | 원문 획·방향 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md) | 가운데의 원래 격자 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../65-_format_grid/design.md](../65-_format_grid/design.md) | 격자 칸과 선의 대조 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 원문의 모든 획을 시작 가로 좌표 195 미만, 195 이상 433 이하, 433 초과 세 묶음으로 나눈다. 왼쪽 16획, 가운데 64획, 오른쪽 15획이다. 순서가 달라도 같은 획의 반복 수와 방향 및 원본 위치까지 같아야 한다.
2. 선 묶음마다 외곽을 후보와 대조한다. 1.2의 가운데는 후보의 격자 위치와 칸·원문 획을 별도로 확인한다. 격자에 다른 선 후보가 있으면 보류한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 세 위치 | 괄호와 선 세 묶음 및 가운데만 격자인 배치 | 참 | 그림을 그린 순서가 달라도 원래 좌우 순서로 대응한다. |
| 02 다른 위치 | 묶음의 선을 교환하거나 격자와 선이 중복 | 거짓 | 겉 모서리만 일치하는 경우도 보류한다. |
