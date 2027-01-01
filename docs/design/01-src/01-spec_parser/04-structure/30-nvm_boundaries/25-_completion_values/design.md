# spec_parser.structure.nvm_boundaries._completion_values 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.structure.nvm_boundaries._completion_values`이고 구현 위치는 [../../../../../../../src/spec_parser/structure/nvm_boundaries.py](../../../../../../../src/spec_parser/structure/nvm_boundaries.py)이다.
- 완료 조건 칸에 인쇄된 네 가지 값을 안표의 실제 위치 및 글자와 대조한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md)에서 표 요소와 직접 원문 근거·표제·소속 계약을 따른다.
- [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md)에서 칸의 위치·범위·상태와 안표 계약을 따른다.
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)에서 쪽 번호·크기, 추출 상태와 표제의 원래 줄 계약을 따른다.
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)에서 쪽과 원문 ID, 역할별 원문 조각 계약을 따른다.
- [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md)에서 머리행 및 표 칸의 순서 계약을 따른다.
- [../08-_table_text/design.md](../08-_table_text/design.md)에서 같은 쪽의 모든 표 칸에서 원문 한 글자씩의 ID·방향·표시와 매핑을 확인 계약을 따른다.
- [../17-_grid_source/design.md](../17-_grid_source/design.md)에서 격자 안에 실제 인쇄된 글자 전체와 칸의 원문 ID 순서를 대조 계약을 따른다.
- [../18-_grid_edges/design.md](../18-_grid_edges/design.md)에서 실제 인쇄 획의 합집합이 각 표의 네 변을 따라 이어지는지 확인 계약을 따른다.

## 사용 조건과 보장

뒤 표의 04 설명 칸에 들어 있는 같은 절의 안표만 넘긴다. 계약을 지킨 입력의 판정 근거가 부족하면 보류한다. 입력 계약 위반 등에 따른 예기치 않은 오류는 전파한다.

## 호출 정의

```python
def _completion_values(child: Element, cell: Cell, page: LayoutPage) -> bool:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `child` | `Element` | 위치 또는 이름 | 설명 칸이 지정한 하위 표 |
| `cell` | `Cell` | 위치 또는 이름 | 안표를 하나 포함한 바깥 설명 칸 |
| `page` | `LayoutPage` | 위치 또는 이름 | 표가 인쇄된 물리 쪽 |

## 반환값

반환 타입은 `bool`이다. 원문 값과 설명, 머리와 안표의 글자가 맞고 누락된 셀이 없으면 참이다.

## 상태·외부 변화

입력과 문자·표시·위치·근거를 수정하지 않는다. 외부 자료를 열지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md) | 표 요소와 직접 원문 근거·표제·소속 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md) | 칸의 위치·범위·상태와 안표 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | 쪽 번호·크기, 추출 상태와 표제의 원래 줄 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | 쪽과 원문 ID, 역할별 원문 조각 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md) | 머리행 및 표 칸의 순서 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../08-_table_text/design.md](../08-_table_text/design.md) | 같은 쪽의 모든 표 칸에서 원문 한 글자씩의 ID·방향·표시와 매핑을 확인 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../17-_grid_source/design.md](../17-_grid_source/design.md) | 격자 안에 실제 인쇄된 글자 전체와 칸의 원문 ID 순서를 대조 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../18-_grid_edges/design.md](../18-_grid_edges/design.md) | 실제 인쇄 획의 합집합이 각 표의 네 변을 따라 이어지는지 확인 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 설명 칸에 안표 ID가 하나, 원문 조각이 세 개이고 맨 끝은 공백 한 칸이다. 안표는 절 본문의 확정된 독립 표이며 표제·관련 요소·표제 매핑·앞선 병합이 없다. 해당 쪽에 글자가 없는 정방향의 격자 근거만 있고 설명 두 줄 아래에 인쇄된다. 왼쪽은 첫 조각의 왼쪽보다 오른쪽, 오른쪽은 535포인트 이내이고 아래는 끝 공백 아랫점과 0.5포인트 이내다.
2. 머리 한 행 포함 다섯 행 두 열로 한 칸씩 순서대로 있고 별도 안표가 없다. `Value `와 `Definition ` 뒤에 0h·1h·2h·All others 순이다. 0h는 완료 조건 표시가 없다는 한 문장이고 1h는 `INCOMPLETE: `, 2h는 `COMPLETE: `로 시작해 마침표와 공백으로 끝난다. 마지막은 `Reserved `다. 각 값 끝의 공백 하나를 보존한다.
3. 안표에 인쇄된 네 변과 안쪽 칸의 모든 글자, 쪽의 문자 ID 흐름과 칸별 매핑을 대조한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 완료 조건 인쇄 | 값 네 종류가 같은 설명 안에 있는 원문 | 참 | 머리·본문·두 번째 목록을 포함한 설명과 원문 전체를 대조한다. |
| 02 불완전 | 원문 글자 손실, 다른 값·다른 격자·참조 교환 | 거짓 | 바깥 칸과 격자 폭, ID·번호·칸 위치·매핑·테두리를 바꾼다. |
