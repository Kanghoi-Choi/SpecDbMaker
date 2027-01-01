# spec_parser.structure.nvm_boundaries._descriptor_tail 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.structure.nvm_boundaries._descriptor_tail`이고 구현 위치는 [../../../../../../../src/spec_parser/structure/nvm_boundaries.py](../../../../../../../src/spec_parser/structure/nvm_boundaries.py)이다.
- 뒤 표의 완료 조건과 항목 목록을 끝까지 읽고 설명 안표를 포함한 원문 순서를 대조한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md)에서 표 요소와 직접 원문 근거·표제·소속 계약을 따른다.
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)에서 쪽 번호·크기, 추출 상태와 표제의 원래 줄 계약을 따른다.
- [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md)에서 머리행 및 표 칸의 순서 계약을 따른다.
- [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md)에서 칸의 위치·범위·상태와 안표 계약을 따른다.
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)에서 쪽과 원문 ID, 역할별 원문 조각 계약을 따른다.
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)에서 글꼴, 줄의 문자와 캡션 후보 표시 계약을 따른다.
- [../08-_table_text/design.md](../08-_table_text/design.md)에서 같은 쪽의 모든 표 칸에서 원문 한 글자씩의 ID·방향·표시와 매핑을 확인 계약을 따른다.
- [../09-_title_source/design.md](../09-_title_source/design.md)에서 표제 한 줄의 인쇄 문자와 매핑을 첫 머리칸까지 대조 계약을 따른다.
- [../17-_grid_source/design.md](../17-_grid_source/design.md)에서 격자 안에 실제 인쇄된 글자 전체와 칸의 원문 ID 순서를 대조 계약을 따른다.
- [../18-_grid_edges/design.md](../18-_grid_edges/design.md)에서 실제 인쇄 획의 합집합이 각 표의 네 변을 따라 이어지는지 확인 계약을 따른다.
- [../25-_completion_values/design.md](../25-_completion_values/design.md)에서 완료 조건 칸에 인쇄된 네 가지 값을 안표의 실제 위치 및 글자와 대조 계약을 따른다.

## 사용 조건과 보장

한 줄로 반복된 제목과 같은 131번 또는 139번의 두 번째 표 및 해당 쪽, 그 안에 있는 표 하나를 넘긴다. 계약을 지킨 입력의 판정 근거가 부족하면 보류한다. 입력 계약 위반 등에 따른 예기치 않은 오류는 전파한다.

## 호출 정의

```python
def _descriptor_tail(item: Element, page: LayoutPage, child: Element) -> bool:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `item` | `Element` | 위치 또는 이름 | 판독한 한 쪽의 바깥 표 |
| `page` | `LayoutPage` | 위치 또는 이름 | 표가 인쇄된 물리 쪽 |
| `child` | `Element` | 위치 또는 이름 | 설명 칸이 지정한 하위 표 |

## 반환값

반환 타입은 `bool`이다. 앞의 03:00 뒤에서 시작하는 04와 그 이후 목록 전체가 맞을 때 참이다.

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
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | 글꼴, 줄의 문자와 캡션 후보 표시 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../08-_table_text/design.md](../08-_table_text/design.md) | 같은 쪽의 모든 표 칸에서 원문 한 글자씩의 ID·방향·표시와 매핑을 확인 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../09-_title_source/design.md](../09-_title_source/design.md) | 표제 한 줄의 인쇄 문자와 매핑을 첫 머리칸까지 대조 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../17-_grid_source/design.md](../17-_grid_source/design.md) | 격자 안에 실제 인쇄된 글자 전체와 칸의 원문 ID 순서를 대조 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../18-_grid_edges/design.md](../18-_grid_edges/design.md) | 실제 인쇄 획의 합집합이 각 표의 네 변을 따라 이어지는지 확인 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../25-_completion_values/design.md](../25-_completion_values/design.md) | 완료 조건 칸에 인쇄된 네 가지 값을 안표의 실제 위치 및 글자와 대조 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 정방향의 612×792포인트 쪽에 여백 번호, 추출 실패가 없으며 확정된 절 본문 표로 판독한 근거와 표제 두 조각뿐이다. 관련 요소·앞선 병합이 없다. 1.2의 114쪽은 131번, 1.3의 117쪽은 139번 표제 줄이 하나이고 9.94~10.04포인트다. 제목은 격자 좌우 안에 있고 간격은 각각 7.97~8.43포인트와 6.30~6.72포인트다. 격자 폭은 460~475포인트, 높이는 265~275포인트다. 닫힌 수치 구간은 10⁻⁹포인트 오차를 허용한다. 글자를 첫 머리까지 확인한다.
2. 8행 2열이며 첫 행만 머리다. 행 3의 `LBA Status Descriptor Entry List `는 전폭 한 칸이고 모든 다른 행은 두 독립 칸이다. 첫 행 `Bytes `와 `Description `에 이어 04의 `Completion Condition (CMPC): ` 설명과 07:05의 Reserved가 있다. 04의 설명만 안표를 가지며 끝은 마침표와 공백 두 개다.
3. 23:08, 39:24, …, `(NLSD*16+23): (NLSD*16+8)`가 순서대로 있다. 항목 0, 1, NLSD-1은 `LBA Status Descriptor Entry ` 뒤에 각각 번호를 붙이고 콜론·공백 다음의 설명이 `, if present. `로 끝난다. 생략 부호는 양쪽이 같다. 각 값 끝에 공백이 있다.
4. 해당 설명 안표를 같은 절에서 확인하고 모든 칸과 각 변을 대조한다. 04 설명의 맨 끝 공백 앞에 안표의 글자를 넣어 뒤 표 격자 전체의 인쇄 순서를 확인한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 목록 전체 | 04부터 NLSD-1까지의 쪽 | 참 | 같은 번호와 머리의 원문 ID, 실제 안표와 바이트 및 끝 공백을 대조한다. |
| 02 잘못된 목록 | 04가 없거나 중간·마지막 항목이 빠짐 | 거짓 | 표제·격자·행 순서·범위식·셀의 중첩 위치를 바꾼다. |
