# spec_parser.structure.nvm_boundaries.descriptor_list 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.structure.nvm_boundaries.descriptor_list`이고 구현 위치는 [../../../../../../../src/spec_parser/structure/nvm_boundaries.py](../../../../../../../src/spec_parser/structure/nvm_boundaries.py)이다.
- LBA 상태 기술자 목록에서 두 이름만 반복되고 Header는 첫 쪽에만 있는 연결을 확인한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md)에서 표 요소와 직접 원문 근거·표제·소속 계약을 따른다.
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)에서 쪽 번호·크기, 추출 상태와 표제의 원래 줄 계약을 따른다.
- [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md)에서 머리행 및 표 칸의 순서 계약을 따른다.
- [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md)에서 칸의 위치·범위·상태와 안표 계약을 따른다.
- [../19-_field_source/design.md](../19-_field_source/design.md)에서 상태 값과 범위 정의의 표제부터 마지막 칸까지 인쇄 순서와 각 원문 글자를 대조 계약을 따른다.
- [../26-_descriptor_tail/design.md](../26-_descriptor_tail/design.md)에서 뒤 표의 완료 조건과 항목 목록을 끝까지 읽고 설명 안표를 포함한 원문 순서를 대조 계약을 따른다.

## 사용 조건과 보장

호출자는 NVM Command 1.2의 113~114쪽 또는 1.3의 116~117쪽을 포함한 전체 범위에서 열 위치가 일치하고 추출 실패와 혼동이 없는 4.2.1.2절의 두 경계 표를 넘긴다. 계약을 지킨 입력의 판정 근거가 부족하면 보류한다. 입력 계약 위반 등에 따른 예기치 않은 오류는 전파한다.

## 호출 정의

```python
def descriptor_list(left: Element, right: Element, before: LayoutPage, after: LayoutPage, elements: list[Element]) -> bool:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `left` | `Element` | 위치 또는 이름 | 앞쪽 마지막 표 |
| `right` | `Element` | 위치 또는 이름 | 뒤쪽 첫 표 |
| `before` | `LayoutPage` | 위치 또는 이름 | 앞의 물리 쪽 |
| `after` | `LayoutPage` | 위치 또는 이름 | 뒤의 물리 쪽 |
| `elements` | `list[Element]` | 위치 또는 이름 | 해당 경계까지 조립한 문서의 원래 요소들 |

## 반환값

반환 타입은 `bool`이다. 같은 표의 두 칸 머리만 반복되고 목록은 빠짐없이 이어지는 경우 참이다.

## 상태·외부 변화

입력과 문자·표시·위치·근거를 수정하지 않는다. 외부 자료를 열지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md) | 표 요소와 직접 원문 근거·표제·소속 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | 쪽 번호·크기, 추출 상태와 표제의 원래 줄 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md) | 머리행 및 표 칸의 순서 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md) | 칸의 위치·범위·상태와 안표 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../19-_field_source/design.md](../19-_field_source/design.md) | 상태 값과 범위 정의의 표제부터 마지막 칸까지 인쇄 순서와 각 원문 글자를 대조 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../26-_descriptor_tail/design.md](../26-_descriptor_tail/design.md) | 뒤 표의 완료 조건과 항목 목록을 끝까지 읽고 설명 안표를 포함한 원문 순서를 대조 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 같은 절의 서로 다른 표이고 실제 쪽이 연속한다. 양쪽 표제는 113~114쪽에서 `Figure 131: LBA Status Descriptor List `, 116~117쪽에서 `Figure 139: LBA Status Descriptor List `로 같다. 앞 표는 3행 2열에 머리로 추정한 첫 두 행이 있고 열 이름은 `Bytes `와 `Description `이다. 다음은 두 열 전체에 걸쳐 `Header `가 인쇄된 한 행이다. 바이트 03:00은 `Number of LBA Status Descriptors (NLSD): `로 시작하며 마침표와 공백으로 끝나는 설명이 있다.
2. 앞 표의 표제·표·격자 및 원문 연결을 확인한다. 전달된 양쪽 표의 ID로 목록에서 해당 표를 각각 하나만 찾을 수 있고 원소 내용 전체가 일치해야 한다. 뒤 표는 고유한 안표 ID 하나만 한 번 참조해야 하고 다른 칸에서 그 ID를 참조하지 않는다. 원래 목록과 안표 끝까지 확인한 때에만 반복 머리 한 행을 인정한다. 이 함수에서 표를 합치거나 지적을 변경하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 두 물리 쪽 | 실제 131번·139번 앞뒤와 안표 | 참 | 앞 머리·구분 행·03:00, 뒤 머리와 04부터 실제 인쇄된 순서를 대조한다. |
| 02 다른 정의 | 다른 절, 표제 불일치 또는 중복·누락된 참조 | 거짓 | 표제·구분 행·참조 수·인쇄 표와 안표의 대응을 바꾼다. |
| 03 실제 요소와 대조 | 전달된 표가 원래 목록에서 빠지거나 같은 ID가 중복되고 안표 ID만 동일한 경우 | 거짓 | 앞·뒤 표의 누락·복제·ID 교환과 같은 ID의 다른 내용을 확인한다. |
