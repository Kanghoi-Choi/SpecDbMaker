# spec_parser.structure.nvm_boundaries._status_fields 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.structure.nvm_boundaries._status_fields`이고 구현 위치는 [../../../../../../../src/spec_parser/structure/nvm_boundaries.py](../../../../../../../src/spec_parser/structure/nvm_boundaries.py)이다.
- 명령별 상태 코드의 마지막 예약 구간과 다른 종류로 다시 시작한 미디어 오류를 구분한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md)에서 머리행 및 표 칸의 순서 계약을 따른다.
- [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md)에서 칸의 위치·범위·상태와 안표 계약을 따른다.

## 사용 조건과 보장

NVM Command 1.1~1.3의 실제 제목과 위치를 확인해 칸이 순서대로 놓인 두 표를 넘긴다. 계약을 지킨 입력의 판정 근거가 부족하면 보류한다. 입력 계약 위반 등에 따른 예기치 않은 오류는 전파한다.

## 호출 정의

```python
def _status_fields(left: TableContent, right: TableContent, version: str) -> bool:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `left` | `TableContent` | 위치 또는 이름 | 앞 표의 칸과 머리행 |
| `right` | `TableContent` | 위치 또는 이름 | 뒤 표의 칸과 머리행 |
| `version` | `str` | 위치 또는 이름 | 판본 식별자 |

## 반환값

반환 타입은 `bool`이다. 명령과 오류 상태가 각각의 열 수·설명·코드 순서대로 모두 나타나면 참이다.

## 상태·외부 변화

입력과 문자·표시·위치·근거를 수정하지 않는다. 외부 자료를 열지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md) | 머리행 및 표 칸의 순서 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md) | 칸의 위치·범위·상태와 안표 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 앞은 머리 한 행과 본문 아홉 행, 세 열 `Value`, `Definition`, `Commands Affected`다. 80h·81h·82h·83h·85h·86h·87h·89h 다음 8Ah to BFh에서 끝난다. 마지막 Reserved는 뒤 두 칸을 합친다. 각 칸에는 끝 공백 하나가 있다.
2. 앞 네 행은 Conflicting Attributes, Invalid Protection Information, Attempted Write to Read Only Range, Command Size Limit Exceeded 순이다. 명령은 각각 Dataset Management·Read·Write, Compare·Copy·Read·Verify·Write·Write Zeroes, Copy·Dataset Management·Flush·Format NVM·Write·Write Uncorrectable·Write Zeroes, Copy·Dataset Management 순으로 쉼표와 공백 한 칸으로 구분한다. 다음 네 행의 명령은 Copy이며 이름은 Incompatible Namespace or Format, Fast Copy Not Possible, Overlapping I/O Range, Insufficient Resrouces다. 1.3에서만 마지막 단어는 Resources다.
3. 뒤는 머리 한 행을 포함하여 세 행 두 열 `Value`, `Definition`이다. 85h는 Compare Failure, 87h는 Deallocated or Unwritten Logical Block으로 각각 콜론과 공백이 붙은 설명으로 시작하고 마침표와 공백으로 끝난다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 같은 값을 따로 정의 | 1.1~1.3의 85h와 87h | 참 | 앞뒤에서 같은 숫자의 열 의미와 판본마다 다른 철자를 대조한다. |
| 02 손상 | 남은 구간, 명령 순서 변경이나 같은 의미의 값 | 거짓 | 예약 구간·상태 값·열과 머리행·명령 열거·오탈자의 위치를 바꾼다. |
