# spec_parser.structure.compose._nvm_split_fractions 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.structure.compose._nvm_split_fractions`이고 구현 위치는 [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)이다.
- 1.0a의 수식 네 개와 여섯 분수선을 인쇄 화면에서 확인한 네 위치에 대응시킨다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)에서 한 줄의 원문과 표시 및 위치 계약을 따른다.
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)에서 쪽 크기·번호와 실패 상태 계약을 따른다.
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)에서 글자와 선의 원래 위치 계약을 따른다.
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)에서 후보의 가로·세로 획 계약을 따른다.
- [../526-_nvm_fraction_bars/design.md](../526-_nvm_fraction_bars/design.md)에서 두 상자와 원문 분수선 대조 계약을 따른다.
- [../534-_nvm_split_runs/design.md](../534-_nvm_split_runs/design.md)에서 윗글자와 분모를 포함한 조각 계약을 따른다.

## 사용 조건과 보장

호출자가 원문과 소속을 확인한 네 수식 및 여섯 단독 그림 후보를 모았다. 계약을 지킨 입력의 판정 근거가 부족하면 보류한다. 입력 계약 위반 등에 따른 예기치 않은 오류는 전파한다.

## 호출 정의

```python
def _nvm_split_fractions(page: LayoutPage, lines: tuple[Line, ...], marks: tuple[tuple[Box, tuple[Edge, ...]], ...]) -> tuple[tuple[tuple[Line, ...], tuple[Box, ...]], ...]:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `page` | `LayoutPage` | 위치 또는 이름 | 실제 1.0a 80쪽의 원문 배치 |
| `lines` | `tuple[Line, ...]` | 위치 또는 이름 | 인쇄와 소속을 확인한 36줄 |
| `marks` | `tuple[tuple[Box, tuple[Edge, ...]], ...]` | 위치 또는 이름 | 위에서 아래, 같은 높이에서는 왼쪽에서 오른쪽 순으로 둔 원래 분수선과 후보의 획 |

## 반환값

반환 타입은 `tuple[tuple[tuple[Line, ...], tuple[Box, ...]], ...]`이다. 각 식의 문자 조각과 위치 근거로 쓸 사각형을 담은 네 묶음이다. 하나라도 불확실하면 빈 튜플이다.

## 상태·외부 변화

입력과 문자·표시·위치·근거를 수정하지 않는다. 외부 자료를 열지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | 한 줄의 원문과 표시 및 위치 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | 쪽 크기·번호와 실패 상태 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | 글자와 선의 원래 위치 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | 후보의 가로·세로 획 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../526-_nvm_fraction_bars/design.md](../526-_nvm_fraction_bars/design.md) | 두 상자와 원문 분수선 대조 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../534-_nvm_split_runs/design.md](../534-_nvm_split_runs/design.md) | 윗글자와 분모를 포함한 조각 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 각각 네 변인 여섯 후보에서 인접한 둘씩을 한 쌍으로 둔다. 세 쌍 모두 원래 획과 모서리 및 크기·간격을 확인한다. 원래 식의 조각도 모두 분리할 수 있어야 한다.
2. 각 식의 원문 확인 영역은 순서대로 (240, 239, 373, 270), (243, 327, 368, 343), (236, 449, 376, 478), (252, 536, 360, 565)포인트다. 인쇄 화면에서 잉크 경계를 정수로 바깥쪽에 맞추고 사방으로 한 포인트씩 넓혔다. 별도 추출 좌표는 고치지 않는다. 둘째 식을 제외한 각 식에는 두 분수선의 원래 사각형도 보존한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 영역 | 원본 선과 대응하는 후보 여섯 개 및 식 네 개 | 3·1·3·3개 위치 | 각 영역에서 분모·윗글자와 이웃 문장을 확인한다. |
| 02 일괄 보류 | 다른 쌍의 획이나 한쪽 선만 제시 | 빈 튜플 | 일부만 복원되지 않음을 확인한다. |
