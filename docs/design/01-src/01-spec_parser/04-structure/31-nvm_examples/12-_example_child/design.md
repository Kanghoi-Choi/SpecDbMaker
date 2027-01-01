# spec_parser.structure.nvm_examples._example_child 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.structure.nvm_examples._example_child`이고 구현 위치는 [../../../../../../../src/spec_parser/structure/nvm_examples.py](../../../../../../../src/spec_parser/structure/nvm_examples.py)이다.
- 값 칸에서 분리할 안표와 이미 별도로 읽은 머리를 구별하고 원래 행의 값과 대조한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)에서 한 페이지의 배치 분석 결과 계약을 따른다.
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)에서 해석 전의 표·셀 후보 계약을 따른다.
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)에서 가시 페이지 위치의 네 좌표 계약을 따른다.
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)에서 PDF에서 직접 추출한 문자 계약을 따른다.
- [../10-_value_grid/design.md](../10-_value_grid/design.md)에서 같은 값 칸의 좌우 좁은 띠와 그 사이의 안쪽 격자 좌표를 분리 계약을 따른다.
- [../11-_value_source/design.md](../11-_value_source/design.md)에서 원래 안표의 각 문자와 띠 또는 생략 부호에 남은 마지막 공백의 인쇄 순서를 확인 계약을 따른다.

## 사용 조건과 보장

한 행에 안표가 있어야 하며 원래 좌표·글자·근거를 그 행에 한정하여 넘긴다. 별도 후보가 있는 경우는 1.1의 55:40 앞쪽 머리 한 곳뿐이다. 계약을 지킨 입력의 판정 근거가 부족하면 보류한다. 입력 계약 위반 등에 따른 예기치 않은 오류는 전파한다.

## 호출 정의

```python
def _example_child(page: LayoutPage, box: Box, parts: tuple[Box, ...], extras: tuple[TableCandidate, ...], chars: tuple[Char, ...], words: tuple[str, ...]) -> TableCandidate | None:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `page` | `LayoutPage` | 위치 또는 이름 | 원래 표가 있는 물리 쪽 |
| `box` | `Box` | 위치 또는 이름 | 해당 원문 격자의 사각형 |
| `parts` | `tuple[Box, ...]` | 위치 또는 이름 | 하나의 바깥 값 칸에 속한 원래 후보 칸들 |
| `extras` | `tuple[TableCandidate, ...]` | 위치 또는 이름 | 해당 Value 안에 별도 후보로 읽은 원래 격자 |
| `chars` | `tuple[Char, ...]` | 위치 또는 이름 | 원문 ID의 순서로 놓인 실제 문자 |
| `words` | `tuple[str, ...]` | 위치 또는 이름 | 바깥 한 행의 바이트와 설명 뒤에 원래 값 또는 전체 안표 각 칸을 이은 문구 |

## 반환값

반환 타입은 `TableCandidate | None`이다. 확인한 안표 후보 하나다. 다른 행, 다른 후보나 원문과 일치하지 않으면 None이다.

## 상태·외부 변화

입력과 문자·표시·위치·근거를 수정하지 않는다. 외부 자료를 열지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | 한 페이지의 배치 분석 결과 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md) | 해석 전의 표·셀 후보 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | 가시 페이지 위치의 네 좌표 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | PDF에서 직접 추출한 문자 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../10-_value_grid/design.md](../10-_value_grid/design.md) | 같은 값 칸의 좌우 좁은 띠와 그 사이의 안쪽 격자 좌표를 분리 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../11-_value_source/design.md](../11-_value_source/design.md) | 원래 안표의 각 문자와 띠 또는 생략 부호에 남은 마지막 공백의 인쇄 순서를 확인 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 바깥 두 이름을 포함해 다섯 문구가 있으면 55:40 뒤의 별도 표제 없는 머리 세 칸이다. 부모의 원래 값 칸 하나와 그 안의 별도 후보 하나가 있고 후보 외곽은 부모와 닿지 않는다. 세 칸이 모두 한 행에 있고 좌우로 연결된다. 인쇄 순서로 정렬한 사본을 쓴다.
2. 그 외에는 이미 겹치는 표가 없어야 한다. 문구 여덟 개는 구판 3×2의 안표다. 나머지 11개·14개는 각각 3×3과 4×3이다. 좌우 띠를 뺀 안표를 구성한 후 모든 경우의 실제 열과 행 수, 인쇄선과 문자를 확인한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 본문값 | 아홉 판의 54개 안표와 별도 머리 | 55개 물리 격자 | 이미 별도인 후보는 다시 추가하지 않도록 호출부와 대조한다. |
| 02 중첩 오류 | 추가 후보·행이 바뀐 안표·뒤바뀐 열 | None | 직접 값 칸과 내부 후보의 조합을 바꾼다. |
