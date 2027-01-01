# spec_parser.structure.nvm_boundaries._command_field 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.structure.nvm_boundaries._command_field`이고 구현 위치는 [../../../../../../../src/spec_parser/structure/nvm_boundaries.py](../../../../../../../src/spec_parser/structure/nvm_boundaries.py)이다.
- 명령어와 포인터의 표제에서 확인한 비트 폭과 명령 내 필드 순서를 대조한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md)에서 머리행 및 표 칸의 순서 계약을 따른다.
- [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md)에서 칸의 위치·범위·상태와 안표 계약을 따른다.
- [../03-_bit_width/design.md](../03-_bit_width/design.md)에서 한 비트 열에서 빠지거나 겹치는 위치 없이 0까지 이어지는 전체 폭을 구 계약을 따른다.

## 사용 조건과 보장

호출자는 유일한 표제·머리와 원문 칸을 직접 확인한 두 열의 표를 넘긴다. 계약을 지킨 입력의 판정 근거가 부족하면 보류한다. 입력 계약 위반 등에 따른 예기치 않은 오류는 전파한다.

## 호출 정의

```python
def _command_field(title: str, table: TableContent) -> tuple[str, int, int] | None:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `title` | `str` | 위치 또는 이름 | 그림 번호와 뒤 공백을 뺀 표제 |
| `table` | `TableContent` | 위치 또는 이름 | 같은 쪽에 인쇄된 바깥 표 |

## 반환값

반환 타입은 `tuple[str, int, int] | None`이다. 명령 이름과 필드의 첫 번호 및 끝 번호를 포함한 튜플이다. 판별할 수 없으면 None이다.

## 상태·외부 변화

입력과 문자·표시·위치·근거를 수정하지 않는다. 외부 자료를 열지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md) | 머리행 및 표 칸의 순서 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md) | 칸의 위치·범위·상태와 안표 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../03-_bit_width/design.md](../03-_bit_width/design.md) | 한 비트 열에서 빠지거나 겹치는 위치 없이 0까지 이어지는 전체 폭을 구 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 비트 폭을 먼저 구한다. 표제는 명령명과 ` – ` 및 역할로 나눈다. 명령명은 Read, Write, Write Zeroes, Write Uncorrectable, Verify, Get LBA Status, Copy, Dataset Management로 제한한다.
2. Metadata Pointer와 Data Pointer는 각각 한 행의 64·128비트이며 설명이 `Metadata Pointer (MPTR): `, `Data Pointer (DPTR): `로 시작해야 한다. 두 포인터는 명령의 배치 순서를 비교하기 위해 각각 (4,5), (6,9)로 나타낸다. 출력 원문에 번호를 추가하지 않는다.
3. Command Dword 10 and Command Dword 11은 64비트이며 한 행의 설명이 `Starting LBA (SLBA): ` 또는 `Starting Destination LBA (SDLBA): `로 시작한다. 범위는 (10,11)이다. Write Zeroes의 Command Dword 2 and Dword 3은 상위 16비트 Reserved와 하위 48비트 `Logical Block Tags Upper (LBTU): `로 (2,3)이다.
4. 나머지는 단일 Command Dword 10~15의 32비트다. 별도로 하이픈이 들어간 `Verify - Command Dword 13 if CETYPE is non-zero`는 두 구간 31:16, 15:00과 `Reserved `, `Command Extention Value (CEV): ` 또는 `Command Extension Value (CEV): `를 확인해 (13,13)으로 둔다. 인쇄된 철자를 고치지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 경계 | 데이터·메타데이터 포인터, 64비트 명령어 쌍 또는 단일 필드 | 명령 이름과 양 끝 위치 | 위치와 설명을 원문과 대조한다. |
| 02 보류 | 비트 폭 불일치·뒤 번호가 바뀐 합친 명령어·무관한 설명 | None | 포인터와 번호를 교차하고 조건·비트·명칭을 손상시킨다. |
