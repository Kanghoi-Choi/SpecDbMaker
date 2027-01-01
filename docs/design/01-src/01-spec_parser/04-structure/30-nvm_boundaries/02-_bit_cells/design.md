# spec_parser.structure.nvm_boundaries._bit_cells 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.structure.nvm_boundaries._bit_cells`이고 구현 위치는 [../../../../../../../src/spec_parser/structure/nvm_boundaries.py](../../../../../../../src/spec_parser/structure/nvm_boundaries.py)이다.
- 비트 표의 두 열과 칸별 글자, 안표의 위치 및 원문 근거를 대조한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)에서 쪽 번호·크기, 추출 상태와 표제의 원래 줄 계약을 따른다.
- [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md)에서 머리행 및 표 칸의 순서 계약을 따른다.
- [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md)에서 칸의 위치·범위·상태와 안표 계약을 따른다.
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)에서 쪽과 원문 ID, 역할별 원문 조각 계약을 따른다.
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)에서 글꼴, 줄의 문자와 캡션 후보 표시 계약을 따른다.
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)에서 문자별 인쇄 위치와 방향·식별자 계약을 따른다.
- [../08-_table_text/design.md](../08-_table_text/design.md)에서 표 전체의 글자 원문·매핑·위치 대조 계약을 따른다.

## 사용 조건과 보장

조립한 단일 표와 같은 쪽의 원문 줄들을 넘긴다. 계약을 지킨 입력의 판정 근거가 부족하면 보류한다. 입력 계약 위반 등에 따른 예기치 않은 오류는 전파한다.

## 호출 정의

```python
def _bit_cells(table: TableContent, page: LayoutPage) -> bool:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `table` | `TableContent` | 위치 또는 이름 | 같은 쪽에 인쇄된 바깥 표 |
| `page` | `LayoutPage` | 위치 또는 이름 | 원래 표의 글자를 보존한 쪽 |

## 반환값

반환 타입은 `bool`이다. 실제 인쇄한 두 머리와 본문 근거가 일치할 때 참이다.

## 상태·외부 변화

입력과 문자·표시·위치·근거를 수정하지 않는다. 외부 자료를 열지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | 쪽 번호·크기, 추출 상태와 표제의 원래 줄 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md) | 머리행 및 표 칸의 순서 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md) | 칸의 위치·범위·상태와 안표 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | 쪽과 원문 ID, 역할별 원문 조각 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | 글꼴, 줄의 문자와 캡션 후보 표시 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | 문자별 인쇄 위치와 방향·식별자 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../08-_table_text/design.md](../08-_table_text/design.md) | 표 전체의 글자 원문·매핑·위치 대조 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 두 열과 2행 이상이고 첫 행만 머리이며 앞 두 칸의 표시가 차례로 `Bits `, `Description `이다. 각 행에는 왼쪽, 오른쪽 칸이 차례로 하나씩 있거나 본문에 한해 두 열을 합친 칸 하나가 있다. 세로 병합은 없다. 모든 칸을 정확히 한 번 소비한다.
2. 각 칸의 원문과 표시 매핑은 공통 대조를 통과해야 한다. 본문 오른쪽 설명에만 안표를 허용한다.
3. 머리·왼쪽 열·두 열을 합친 칸은 원문 한 조각이어야 한다. 그 외에는 모든 줄을 순서대로 이어 표시와 비교한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 글자와 열 | 안표가 있는 설명·한 줄 머리와 중간 구분 행 | 참 | 실제 판의 격자와 글자를 대조한다. |
| 02 손상 | 칸의 순번·폭·글자·조각 역할을 바꾸거나 같은 ID를 재사용 | 거짓 | 모든 열과 병합 예외·미판독 상태를 확인한다. 여러 줄 설명에서 접두부만 남기는 경우도 확인한다. |
