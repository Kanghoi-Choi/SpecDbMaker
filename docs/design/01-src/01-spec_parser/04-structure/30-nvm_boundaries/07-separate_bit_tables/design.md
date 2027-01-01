# spec_parser.structure.nvm_boundaries.separate_bit_tables 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.structure.nvm_boundaries.separate_bit_tables`이고 구현 위치는 [../../../../../../../src/spec_parser/structure/nvm_boundaries.py](../../../../../../../src/spec_parser/structure/nvm_boundaries.py)이다.
- 인접 쪽의 두 비트 표에서 독립적인 번호 표제와 완전한 필드 정의를 확인한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md)에서 표 요소와 직접 원문 근거·표제·소속 계약을 따른다.
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)에서 쪽 번호·크기, 추출 상태와 표제의 원래 줄 계약을 따른다.
- [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md)에서 머리행 및 표 칸의 순서 계약을 따른다.
- [../01-_table_title/design.md](../01-_table_title/design.md)에서 한 표의 고유한 번호 표제와 첫 칸이 바로 이어지는 원문인지 확인 계약을 따른다.
- [../02-_bit_cells/design.md](../02-_bit_cells/design.md)에서 비트 표의 두 열과 칸별 글자, 안표의 위치 및 원문 근거를 대조 계약을 따른다.
- [../06-_bit_pair/design.md](../06-_bit_pair/design.md)에서 두 명령 필드가 따로 완결되거나 동일 비트의 조건과 역할이 다른 경우를 확인 계약을 따른다.

## 사용 조건과 보장

호출자는 NVM Command 전체 범위의 인접한 쪽에서 양쪽 경계가 닫히고 표 추출과 후보 선택에 모호함이 없는 한 쌍을 넘긴다. 계약을 지킨 입력의 판정 근거가 부족하면 보류한다. 입력 계약 위반 등에 따른 예기치 않은 오류는 전파한다.

## 호출 정의

```python
def separate_bit_tables(left: Element, right: Element, before: LayoutPage, after: LayoutPage) -> bool:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `left` | `Element` | 위치 또는 이름 | 앞쪽 마지막 표 |
| `right` | `Element` | 위치 또는 이름 | 뒷쪽 첫 표 |
| `before` | `LayoutPage` | 위치 또는 이름 | 앞의 물리 쪽 |
| `after` | `LayoutPage` | 위치 또는 이름 | 뒤의 물리 쪽 |

## 반환값

반환 타입은 `bool`이다. 연결 확인이 필요 없는 독립된 두 표일 때만 참이다.

## 상태·외부 변화

입력과 문자·표시·위치·근거를 수정하지 않는다. 외부 자료를 열지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md) | 표 요소와 직접 원문 근거·표제·소속 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | 쪽 번호·크기, 추출 상태와 표제의 원래 줄 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md) | 머리행 및 표 칸의 순서 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../01-_table_title/design.md](../01-_table_title/design.md) | 한 표의 고유한 번호 표제와 첫 칸이 바로 이어지는 원문인지 확인 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../02-_bit_cells/design.md](../02-_bit_cells/design.md) | 비트 표의 두 열과 칸별 글자, 안표의 위치 및 원문 근거를 대조 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../06-_bit_pair/design.md](../06-_bit_pair/design.md) | 두 명령 필드가 따로 완결되거나 동일 비트의 조건과 역할이 다른 경우를 확인 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 물리 쪽이 바로 이어지고 두 요소의 ID가 다르며 같은 절 소속이어야 한다. 앞뒤 제목을 원래 쪽에서 확인한다. 모두 유효하고 뒤 번호가 앞보다 정확히 1 커야 한다.
2. 앞뒤 순으로 두 표의 실제 두 열과 각 칸의 근거가 온전한지 검사한다. 그때에만 두 제목과 내용에 맞는 필드의 독립성을 확인해 반환한다. 식별자, 안표 귀속과 머리행 지적은 호출자에게 그대로 남긴다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 두 쪽 | 같은 절에서 번호가 연속하는 비트 표 | 참 | 서로 다른 쪽 번호, 표의 ID와 필드의 별도 원문을 확인한다. |
| 02 연장 | 같은 번호, 다른 절·같은 ID·건너뛴 번호·손상 근거 | 거짓 | 단일 표가 다음 쪽에서 계속되는 경우와 인쇄된 역할을 서로 바꿔 비교한다. |
