# spec_parser.structure.nvm_boundaries._namespace_end 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.structure.nvm_boundaries._namespace_end`이고 구현 위치는 [../../../../../../../src/spec_parser/structure/nvm_boundaries.py](../../../../../../../src/spec_parser/structure/nvm_boundaries.py)이다.
- 마지막 이름공간 정보에서 LBA 형식과 공급업체 바이트 및 필수 여부 주석이 완결되었는지 확인한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md)에서 표 요소와 직접 원문 근거·표제·소속 계약을 따른다.
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)에서 쪽 번호·크기, 추출 상태와 표제의 원래 줄 계약을 따른다.
- [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md)에서 머리행 및 표 칸의 순서 계약을 따른다.
- [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md)에서 칸의 위치·범위·상태와 안표 계약을 따른다.
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)에서 쪽과 원문 ID, 역할별 원문 조각 계약을 따른다.
- [../08-_table_text/design.md](../08-_table_text/design.md)에서 같은 쪽의 모든 표 칸에서 원문 한 글자씩의 ID·방향·표시와 매핑을 확인 계약을 따른다.
- [../17-_grid_source/design.md](../17-_grid_source/design.md)에서 격자 안에 실제 인쇄된 글자 전체와 칸의 원문 ID 순서를 대조 계약을 따른다.

## 사용 조건과 보장

1.1·1.2 또는 1.3의 병합 전 마지막 쪽에서 제목과 원래 첫 머리의 위치를 대조한 뒤 사용한다. 계약을 지킨 입력의 판정 근거가 부족하면 보류한다. 입력 계약 위반 등에 따른 예기치 않은 오류는 전파한다.

## 호출 정의

```python
def _namespace_end(item: Element, page: LayoutPage, version: str) -> bool:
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

## 반환값

반환 타입은 `bool`이다. 네 열 표의 나머지 바이트 정의와 두 주석까지 확인한 경우 참이다.

## 상태·외부 변화

입력과 문자·표시·위치·근거를 수정하지 않는다. 외부 자료를 열지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md) | 표 요소와 직접 원문 근거·표제·소속 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | 쪽 번호·크기, 추출 상태와 표제의 원래 줄 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md) | 머리행 및 표 칸의 순서 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md) | 칸의 위치·범위·상태와 안표 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | 쪽과 원문 ID, 역할별 원문 조각 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../08-_table_text/design.md](../08-_table_text/design.md) | 같은 쪽의 모든 표 칸에서 원문 한 글자씩의 ID·방향·표시와 매핑을 확인 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../17-_grid_source/design.md](../17-_grid_source/design.md) | 격자 안에 실제 인쇄된 글자 전체와 칸의 원문 ID 순서를 대조 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 10행 4열, 34칸으로 머리 한 행에 Bytes·O/M1·Description·Reported2가 있고 1.3에서 마지막은 Common2이다. 행 3과 9는 각각 네 열을 합쳤고 나머지 칸은 한 행 한 열이다. 각 셀은 안표가 없다. 생략 부호가 있는 행 6의 뒤 세 칸은 각각 원래 공백 하나다. 안쪽 글자와 표시·매핑·행 순서를 모두 대조한다.
2. 119:104와 127:120에 각각 O·No와 NGUID·EUI64의 전체 이름, 마침표가 있는 설명을 확인한다. 1.1과 1.2는 5.5절, 1.3은 5.6절을 가리키는 LBA Formats 구분 행 다음에 131:128, 135:132, 생략 부호, 383:380의 LBA 형식이 있다. 0만 M, 1과 63은 O이고 셋 모두 Yes다. 형식 설명의 번호와 ELBAF 인용은 각각 116·118 또는 125·127이다.
3. 4095:384, O, `Vendor Specific (VS)`, No로 끝난다. 마지막 전폭 Notes는 선택·필수 기호와 LBA 형식 기능을 조회할 때 정보를 보고하는 필드에 관한 주석 1·2가 함께 있다. 각 이름·기호·값·문장 뒤의 원래 끝 공백을 포함한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 완결된 본문 | 7개 필드와 형식 구분·주석 | 참 | 세 판에서 바이트·선택·보고 여부·보존된 생략 행과 번호를 비교한다. |
| 02 손상 | 빈칸 유실·주석 미완·필드 위치 및 바이트 변경 | 거짓 | 개별 표기 및 해당 출력의 원문·매핑을 바꿔 본다. |
