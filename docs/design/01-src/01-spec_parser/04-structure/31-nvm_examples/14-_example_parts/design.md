# spec_parser.structure.nvm_examples._example_parts 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.structure.nvm_examples._example_parts`이고 구현 위치는 [../../../../../../../src/spec_parser/structure/nvm_examples.py](../../../../../../../src/spec_parser/structure/nvm_examples.py)이다.
- 바깥 세 열의 각 행을 원래 칸과 비교하고 모든 값 칸의 안표를 확인한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)에서 한 페이지의 배치 분석 결과 계약을 따른다.
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)에서 해석 전의 표·셀 후보 계약을 따른다.
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)에서 PDF에서 직접 추출한 문자 계약을 따른다.
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)에서 가시 페이지 위치의 네 좌표 계약을 따른다.
- [../07-_printed_grid/design.md](../07-_printed_grid/design.md)에서 분리할 격자의 모든 축과 위치를 원래 선 및 인쇄 글자의 중심에 대조 계약을 따른다.
- [../08-_box_chars/design.md](../08-_box_chars/design.md)에서 같은 쪽 안의 사각형에 인쇄된 원문 글자를 중심 좌표로 구분 계약을 따른다.
- [../12-_example_child/design.md](../12-_example_child/design.md)에서 값 칸에서 분리할 안표와 이미 별도로 읽은 머리를 구별하고 원래 행의 값과 대조 계약을 따른다.

## 사용 조건과 보장

표제 바로 뒤에서 끊김 없는 원문, 계산한 바깥 격자 및 바로 옆에 겹친 다른 원래 후보를 모두 넘긴다. 계약을 지킨 입력의 판정 근거가 부족하면 보류한다. 입력 계약 위반 등에 따른 예기치 않은 오류는 전파한다.

## 호출 정의

```python
def _example_parts(page: LayoutPage, original: TableCandidate, outer: TableCandidate, extras: tuple[TableCandidate, ...], chars: tuple[Char, ...], rows: tuple[tuple[str, ...], ...]) -> tuple[TableCandidate, ...]:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `page` | `LayoutPage` | 위치 또는 이름 | 원래 표가 있는 물리 쪽 |
| `original` | `TableCandidate` | 위치 또는 이름 | 원문에서 판독한 표와 칸 |
| `outer` | `TableCandidate` | 위치 또는 이름 | 세 열로 구성한 바깥 격자 |
| `extras` | `tuple[TableCandidate, ...]` | 위치 또는 이름 | 바깥 격자에 겹친 다른 원문 표 후보들 |
| `chars` | `tuple[Char, ...]` | 위치 또는 이름 | 원문 ID의 순서로 놓인 실제 문자 |
| `rows` | `tuple[tuple[str, ...], ...]` | 위치 또는 이름 | 해당 쪽의 행별 바이트·설명과 값 또는 안표의 원문 |

## 반환값

반환 타입은 `tuple[TableCandidate, ...]`이다. 첫 원소에 바깥 표를 놓고 그 뒤에 안표를 원문 순서대로 둔다. 일부가 일치하지 않으면 빈 튜플이다.

## 상태·외부 변화

입력과 문자·표시·위치·근거를 수정하지 않는다. 외부 자료를 열지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | 한 페이지의 배치 분석 결과 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md) | 해석 전의 표·셀 후보 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | PDF에서 직접 추출한 문자 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | 가시 페이지 위치의 네 좌표 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../07-_printed_grid/design.md](../07-_printed_grid/design.md) | 분리할 격자의 모든 축과 위치를 원래 선 및 인쇄 글자의 중심에 대조 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../08-_box_chars/design.md](../08-_box_chars/design.md) | 같은 쪽 안의 사각형에 인쇄된 원문 글자를 중심 좌표로 구분 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../12-_example_child/design.md](../12-_example_child/design.md) | 값 칸에서 분리할 안표와 이미 별도로 읽은 머리를 구별하고 원래 행의 값과 대조 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 바깥 후보는 한 행에 세 칸씩 예상한 행 수가 있고 그 인쇄선과 첫 두 열이 확인된 대상이다. 원래 격자의 모든 글자를 세 열의 각 영역에 나눈다. 그 결과를 행·열 순서로 모으면 원문과 같고 겹치거나 누락된 글자가 없어야 한다.
2. 각 행의 처음 두 칸은 바이트 및 설명 문구를 끝 공백까지 확인한다. 세 번째의 원래 칸들이 그 행 안에 있어야 한다. 보통 값은 격자 하나이고 원래 글자와 내용이 같다. 별도 후보로 읽은 55:40 머리 이외에는 바깥 표 영역에 다른 후보가 없어야 한다.
3. 실제 안표가 있는 칸은 인쇄선·원문 순서를 모두 대조한다. 이미 별도로 존재하던 세 칸 머리도 한 번 포함한다. 세 번째 열에 있던 모든 원래 칸이 한 번만 지정되어야 하고 예상하지 않은 다른 표가 남으면 보류한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 원래 행 | 바깥 36개와 안쪽 55개 물리 격자 | 표마다 원본과 대응하는 사본 | 본표 첫 두 열과 모든 값의 인쇄 ID, 총 범위 및 공백을 비교한다. |
| 02 대응 실패 | 바깥 칸·자식·숫자·순서·추가 선이 다름 | 빈 결과 | 각 칸·값에 한 가지씩 변화를 준다. |
