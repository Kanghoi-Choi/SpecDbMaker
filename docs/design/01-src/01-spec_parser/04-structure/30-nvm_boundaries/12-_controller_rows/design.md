# spec_parser.structure.nvm_boundaries._controller_rows 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.structure.nvm_boundaries._controller_rows`이고 구현 위치는 [../../../../../../../src/spec_parser/structure/nvm_boundaries.py](../../../../../../../src/spec_parser/structure/nvm_boundaries.py)이다.
- 첫 머리와 쪽별 바이트·설명·안표 및 마지막 O/M 주석의 실제 열 배치를 확인한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)에서 쪽 번호·크기, 추출 상태와 표제의 원래 줄 계약을 따른다.
- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md)에서 표 요소와 직접 원문 근거·표제·소속 계약을 따른다.
- [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md)에서 머리행 및 표 칸의 순서 계약을 따른다.
- [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md)에서 칸의 위치·범위·상태와 안표 계약을 따른다.
- [../08-_table_text/design.md](../08-_table_text/design.md)에서 같은 쪽의 모든 표 칸에서 원문 한 글자씩의 ID·방향·표시와 매핑을 확인 계약을 따른다.
- [../10-_controller_title/design.md](../10-_controller_title/design.md)에서 컨트롤러 정보 표의 인쇄된 제목과 왼쪽 머리칸의 연속성을 확인 계약을 따른다.
- [../11-_controller_fields/design.md](../11-_controller_fields/design.md)에서 바이트·필드·필수 여부·안표 순서 계약을 따른다.

## 사용 조건과 보장

해당 판의 첫 표와 같은 절의 이어지는 쪽을 처음부터 순서대로 넘긴다. 표의 실제 내용과 판독된 쪽을 바꾸지 않는다. 계약을 지킨 입력의 판정 근거가 부족하면 보류한다. 입력 계약 위반 등에 따른 예기치 않은 오류는 전파한다.

## 호출 정의

```python
def _controller_rows(item: Element, page: LayoutPage, version: str, part: int) -> bool:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `item` | `Element` | 위치 또는 이름 | 판독한 한 쪽의 바깥 표 |
| `page` | `LayoutPage` | 위치 또는 이름 | 표가 인쇄된 물리 쪽 |
| `version` | `str` | 위치 또는 이름 | 판본 식별자 |
| `part` | `int` | 위치 또는 이름 | 해당 표에서 0부터 센 물리 쪽 순서 |

## 반환값

반환 타입은 `bool`이다. 현재 쪽에 있어야 할 행과 칸이 각각 일치하면 참이다.

## 상태·외부 변화

입력과 문자·표시·위치·근거를 수정하지 않는다. 외부 자료를 열지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | 쪽 번호·크기, 추출 상태와 표제의 원래 줄 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md) | 표 요소와 직접 원문 근거·표제·소속 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md) | 머리행 및 표 칸의 순서 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md) | 칸의 위치·범위·상태와 안표 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../08-_table_text/design.md](../08-_table_text/design.md) | 같은 쪽의 모든 표 칸에서 원문 한 글자씩의 ID·방향·표시와 매핑을 확인 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../10-_controller_title/design.md](../10-_controller_title/design.md) | 컨트롤러 정보 표의 인쇄된 제목과 왼쪽 머리칸의 연속성을 확인 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../11-_controller_fields/design.md](../11-_controller_fields/design.md) | 바이트·필드·필수 여부·안표 순서 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 첫 쪽만 한 줄의 머리행 0이 있고 세 열 이름은 `Bytes `, `O/M 1 `, `Description `이다. 1.1 이후는 `O/M1 `이다. 첫 쪽만 컨트롤러 제목을 요구하며 다른 쪽에는 제목·제목 매핑이 없어야 한다.
2. 판본별 바이트 정의를 받아 1.0 계열은 처음 3개와 나머지 4개로, 그 뒤 판본은 처음 2개, 다음 3개, 다음 3개, 나머지로 나눈다. 지정된 순서의 쪽에 해당하는지 확인한다. 본문은 한 행에 바이트, O/M, 설명의 세 칸이다. 바이트와 O/M은 끝 공백 한 칸을 포함한다. 설명은 정의된 필드 이름으로 시작하고 끝 공백을 제외하면 마침표로 끝나며 안표가 있으면 끝 공백 두 개, 없으면 하나다. 예약 행의 설명은 `Reserved ` 자체다. 필요한 설명 칸 하나마다 안표 ID가 한 개이며 나머지 칸은 안표가 없다.
3. 마지막 쪽에만 세 열을 합친 주석 한 행이 있고 `NOTES: 1. O/M definition: O = Optional, M = Mandatory. `이다. 1.0c부터는 맨 앞을 `Notes`로 쓴다. 머리와 주석의 표시 전체가 일치해야 한다. 주석을 제외한 각 행은 세 개의 독립 칸이다. 표 전체의 표시·원문·문자별 매핑도 대조한다. 머리와 주석은 안표를 갖지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 전 구간 | 여섯 구판의 2쪽과 세 신판의 4쪽 | 참 | 첫 쪽·중간·마지막의 구분, 필드 수와 주석을 대조한다. |
| 02 부분 오인 | 다른 쪽 행·반복된 열 이름·비트·열을 바꾼 안표 | 거짓 | 번호·값·행 수·순서·주석·매핑을 한 곳씩 교환한다. |
