# spec_parser.structure.nvm_boundaries._bit_pair 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.structure.nvm_boundaries._bit_pair`이고 구현 위치는 [../../../../../../../src/spec_parser/structure/nvm_boundaries.py](../../../../../../../src/spec_parser/structure/nvm_boundaries.py)이다.
- 두 명령 필드가 따로 완결되거나 동일 비트의 조건과 역할이 다른 경우를 확인한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md)에서 머리행 및 표 칸의 순서 계약을 따른다.
- [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md)에서 칸의 위치·범위·상태와 안표 계약을 따른다.
- [../03-_bit_width/design.md](../03-_bit_width/design.md)에서 한 비트 열에서 빠지거나 겹치는 위치 없이 0까지 이어지는 전체 폭을 구 계약을 따른다.
- [../04-_command_field/design.md](../04-_command_field/design.md)에서 명령어와 포인터의 표제에서 확인한 비트 폭과 명령 내 필드 순서를 대조 계약을 따른다.
- [../05-_guard_examples/design.md](../05-_guard_examples/design.md)에서 쓰기·읽기의 보호 정보 예시에서 따로 시작한 세 명령어와 끝의 참조 태그를 구분 계약을 따른다.

## 사용 조건과 보장

양쪽의 연속한 그림 번호와 머리·셀의 원문을 확인한 다음 호출한다. 계약을 지킨 입력의 판정 근거가 부족하면 보류한다. 입력 계약 위반 등에 따른 예기치 않은 오류는 전파한다.

## 호출 정의

```python
def _bit_pair(first: str, last: str, left: TableContent, right: TableContent) -> bool:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `first` | `str` | 위치 또는 이름 | 앞 표의 번호와 마지막 공백을 뺀 표제 |
| `last` | `str` | 위치 또는 이름 | 뒤 표의 번호와 마지막 공백을 뺀 표제 |
| `left` | `TableContent` | 위치 또는 이름 | 앞 표의 인쇄 순서대로 대조한 칸 |
| `right` | `TableContent` | 위치 또는 이름 | 뒤 표의 인쇄 순서대로 대조한 칸 |

## 반환값

반환 타입은 `bool`이다. 두 표의 정의가 독립적일 때 참이다.

## 상태·외부 변화

입력과 문자·표시·위치·근거를 수정하지 않는다. 외부 자료를 열지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md) | 머리행 및 표 칸의 순서 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md) | 칸의 위치·범위·상태와 안표 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../03-_bit_width/design.md](../03-_bit_width/design.md) | 한 비트 열에서 빠지거나 겹치는 위치 없이 0까지 이어지는 전체 폭을 구 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../04-_command_field/design.md](../04-_command_field/design.md) | 명령어와 포인터의 표제에서 확인한 비트 폭과 명령 내 필드 순서를 대조 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../05-_guard_examples/design.md](../05-_guard_examples/design.md) | 쓰기·읽기의 보호 정보 예시에서 따로 시작한 세 명령어와 끝의 참조 태그를 구분 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 양쪽의 제목이 다르고 셀 표시 전체가 같지 않아야 한다. 쓰기·읽기 예시 제목이면 별도로 예시 순서를 확인하고 그 결과를 따른다.
2. 앞 제목이 `Protection Information Field Definition`이고 뒤 제목이 `Storage Tag Check Definition`이면 비트 폭 4, 1과 03·02:00, 00을 확인한다. 앞 설명은 `Protection Information Action (PRACT): `, `Protection Information Check (PRCHK): `로, 뒤 설명은 `Storage Tag Check: `로 시작한다.
3. Write Zeroes의 Command Dword 13에서 `if CETYPE is cleared to 0h` 뒤 `if CETYPE is non-zero`이면 31:16은 모두 `Directive Specific (DSPEC): `로 시작하고 15:00은 앞에서 `Reserved `, 뒤에서 `Command Extension Value (CEV): `로 시작해야 한다.
4. `LBA Range Type – Command Dword 11` 다음의 `LBA Range Type – Completion Queue Entry Dword 0`은 각각 31:06의 `Reserved `와 05:00의 `Number of LBA Ranges (NUM): `를 요구한다. 앞 설명은 `This field specifies the number of LBA ranges`, 뒤 설명은 `This field indicates the number of valid LBA ranges`로 이어진다. 이 경우와 앞의 조건별 13번은 각각 32비트다.
5. 그 외에는 두 표 모두 포인터 또는 명령어의 인쇄된 폭과 범위가 확인되며 명령 이름이 같고 앞 필드의 마지막 번호가 뒤의 시작보다 작을 때만 별개다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 별개 표 | 필드·포인터, 서로 배타적인 CETYPE 조건, 역할별 LBA 개수와 보호 예시 | 참 | 명령 수와 인쇄된 조건·역할 이름을 대조한다. |
| 02 그대로 보류 | 중간부터 이어지는 표, 범위 중복과 같은 본문 또는 조건과 실제 설명이 다름 | 거짓 | 반복 번호·누락 열·교차한 필드와 안표를 비교한다. |
