# spec_parser.structure.nvm_boundaries._guard_examples 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.structure.nvm_boundaries._guard_examples`이고 구현 위치는 [../../../../../../../src/spec_parser/structure/nvm_boundaries.py](../../../../../../../src/spec_parser/structure/nvm_boundaries.py)이다.
- 쓰기·읽기의 보호 정보 예시에서 따로 시작한 세 명령어와 끝의 참조 태그를 구분한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md)에서 머리행 및 표 칸의 순서 계약을 따른다.
- [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md)에서 칸의 위치·범위·상태와 안표 계약을 따른다.

## 사용 조건과 보장

양쪽의 서로 다른 표제와 두 열의 인쇄된 원문을 확인한 뒤 호출한다. 계약을 지킨 입력의 판정 근거가 부족하면 보류한다. 입력 계약 위반 등에 따른 예기치 않은 오류는 전파한다.

## 호출 정의

```python
def _guard_examples(first: str, last: str, left: TableContent, right: TableContent) -> bool:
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

반환 타입은 `bool`이다. 쓰기·읽기 순서의 완전한 예시일 때만 참이다.

## 상태·외부 변화

입력과 문자·표시·위치·근거를 수정하지 않는다. 외부 자료를 열지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md) | 머리행 및 표 칸의 순서 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md) | 칸의 위치·범위·상태와 안표 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 표제는 앞쪽 `16b Guard Protection Information Write Command Example`, 뒤쪽 `16b Guard Protection Information Read Command Example`이어야 한다.
2. 각각 머리 뒤에 세 번의 구분 행과 값 행이 있으며 안표는 없다. 구분 행은 두 열을 합쳐 Command Dword 2, 3, 14 순이고 값은 각각 15:00과 Ignored, 31:00과 Ignored, 31:00과 참조 태그다. 참조 태그는 쓰기 `ILBRT `, 읽기 `EILBRT `다. 모든 칸의 끝에는 공백이 하나 있다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 예시 | 쓰기 뒤에 읽기 예시 | 참 | 세 구분 행과 각 값·두 열의 양 끝을 확인한다. |
| 02 태그 교환 | 예시 순서 역전 또는 한쪽의 참조 이름·명령어·빈칸 변경 | 거짓 | 세 구분 행과 예시의 본문을 교차한다. |
