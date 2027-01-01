# spec_parser.structure.nvm_boundaries._controller_child 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.structure.nvm_boundaries._controller_child`이고 구현 위치는 [../../../../../../../src/spec_parser/structure/nvm_boundaries.py](../../../../../../../src/spec_parser/structure/nvm_boundaries.py)이다.
- 컨트롤러 설명에 딸린 안표의 실제 범위와 비트 또는 값의 순서를 대조한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md)에서 표 요소와 직접 원문 근거·표제·소속 계약을 따른다.
- [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md)에서 칸의 위치·범위·상태와 안표 계약을 따른다.
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)에서 쪽 번호·크기, 추출 상태와 표제의 원래 줄 계약을 따른다.
- [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md)에서 머리행 및 표 칸의 순서 계약을 따른다.
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)에서 쪽과 원문 ID, 역할별 원문 조각 계약을 따른다.
- [../08-_table_text/design.md](../08-_table_text/design.md)에서 같은 쪽의 모든 표 칸에서 원문 한 글자씩의 ID·방향·표시와 매핑을 확인 계약을 따른다.
- [../17-_grid_source/design.md](../17-_grid_source/design.md)에서 격자 안의 글자와 각 칸의 원문 ID 계약을 따른다.
- [../18-_grid_edges/design.md](../18-_grid_edges/design.md)에서 네 테두리와 인쇄 획의 대응 계약을 따른다.

## 사용 조건과 보장

호출자는 같은 절의 바깥 표에 있는 설명 한 칸과 가리키는 안표를 넘긴다. 계약을 지킨 입력의 판정 근거가 부족하면 보류한다. 입력 계약 위반 등에 따른 예기치 않은 오류는 전파한다.

## 호출 정의

```python
def _controller_child(child: Element, cell: Cell, page: LayoutPage) -> bool:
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

반환 타입은 `bool`이다. 해당 설명 속에 정해진 안표 하나가 온전히 있을 때 참이다.

## 상태·외부 변화

입력과 문자·표시·위치·근거를 수정하지 않는다. 외부 자료를 열지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md) | 표 요소와 직접 원문 근거·표제·소속 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md) | 칸의 위치·범위·상태와 안표 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | 쪽 번호·크기, 추출 상태와 표제의 원래 줄 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md) | 머리행 및 표 칸의 순서 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | 쪽과 원문 ID, 역할별 원문 조각 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../08-_table_text/design.md](../08-_table_text/design.md) | 같은 쪽의 모든 표 칸에서 원문 한 글자씩의 ID·방향·표시와 매핑을 확인 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../17-_grid_source/design.md](../17-_grid_source/design.md) | 격자 안의 글자와 각 칸의 원문 ID | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../18-_grid_edges/design.md](../18-_grid_edges/design.md) | 네 테두리와 인쇄 획의 대응 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 안표는 해당 칸에서만 지칭하는 같은 쪽의 확정된 절 본문 표다. 표제, 표제 매핑, 관련 요소, 앞선 병합이 없고 정방향의 빈 격자 근거 한 개만 있다. 설명의 첫 조각과 마지막 공백 조각 사이에 놓여야 한다. 왼쪽은 설명 왼쪽보다 오른쪽, 오른쪽은 535포인트 이내이고 아래는 마지막 공백 아랫점에서 0.5포인트 이내다.
2. 첫 행을 머리로 삼고 모든 칸이 행·열 순으로 단독 칸이다. 안쪽에 더 작은 표가 없다. KPIOCAP와 RLA는 `Bits `, `Description `과 `7:2 `, `1 `, `0 `의 네 행이다. AOCS는 같은 머리와 `15:01 `, `00 `의 세 행이다.
3. LBAMQF는 `Value `, `Definition `, `Reference `와 `0h `, `1h to BFh `, `C0h to FFh `의 네 행이다. 마지막 두 행의 참조는 각각 공백 하나로 인쇄된다. 모든 칸의 원문 근거와 매핑을 확인한다.
4. 안표 자신의 인쇄된 네 변을 확인한다. 안표의 외곽 안에 인쇄된 글자의 중심을 각 안쪽 칸의 ID 순서와 대조한다. 바깥 표의 격자가 안표의 인쇄 범위를 대신하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 설명과 인쇄 위치 | KPIOCAP·AOCS·LBAMQF·RLA 네 종류 | 참 | 실제 원문에서 안표의 열과 머리·비트 및 공백 칸을 확인한다. |
| 02 구조 파손 | 잘못된 안표·누락된 칸·다른 열·잘못된 매핑 | 거짓 | 참조 자리와 머리, 본문 범위, 셀 폭, 미판독 상태, 조각 위치를 바꾼다. |
