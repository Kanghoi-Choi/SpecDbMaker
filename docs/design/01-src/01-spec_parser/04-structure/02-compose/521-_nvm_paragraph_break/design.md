# spec_parser.structure.compose._nvm_paragraph_break 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.structure.compose._nvm_paragraph_break`이고 구현 위치는 [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)이다.
- 세미콜론으로 마친 짧은 줄 뒤의 독립 주석과 목록 도입문을 구분한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)에서 한 줄의 원문과 표시 및 위치 계약을 따른다.
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)에서 쪽 크기·번호와 실패 상태 계약을 따른다.
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)에서 문자별 글꼴·좌표·방향과 원문 ID 계약을 따른다.
- [../14-_source_sequence/design.md](../14-_source_sequence/design.md)에서 같은 쪽의 끊김 없는 원문 순번 계약을 따른다.
- [../../05-text/01-build_lines/design.md](../../05-text/01-build_lines/design.md)에서 원문에서 다시 만든 줄의 표시·식별자·위치와 근거 계약을 따른다.
- [../518-_nvm_body_line/design.md](../518-_nvm_body_line/design.md)에서 본문 줄의 원문·서식 계약을 따른다.

## 사용 조건과 보장

NVM Command 1.0의 전체 범위에서 소속이 같은 확정 일반 문단 두 줄을 대상으로 한다. 호출자는 처음부터 목록인 묶음과 별도 단을 제외한다. 참이면 새 문단을 만들며 뒤따르는 자기 본문은 일반 줄 연결로 처리한다. 계약을 지킨 입력의 판정 근거가 부족하면 보류한다. 입력 계약 위반 등에 따른 예기치 않은 오류는 전파한다.

## 호출 정의

```python
def _nvm_paragraph_break(page: LayoutPage, previous: Line, following: Line) -> bool:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `page` | `LayoutPage` | 위치 또는 이름 | 후보가 속한 쪽 |
| `previous` | `Line` | 위치 또는 이름 | 직전 문단 마지막 줄 |
| `following` | `Line` | 위치 또는 이름 | 바로 뒤의 문단 줄 |

## 반환값

반환 타입은 `bool`이다. 독립 주석이나 조건 도입을 뒷받침하는 인쇄와 문맥이 맞는 경우에만 참이다. 보류는 거짓이다.

## 상태·외부 변화

입력과 문자·표시·위치·근거를 수정하지 않는다. 외부 자료를 열지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | 한 줄의 원문과 표시 및 위치 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | 쪽 크기·번호와 실패 상태 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | 문자별 글꼴·좌표·방향과 원문 ID | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 같은 쪽의 끊김 없는 원문 순번 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../05-text/01-build_lines/design.md](../../05-text/01-build_lines/design.md) | 원문에서 다시 만든 줄의 표시·식별자·위치와 근거 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../518-_nvm_body_line/design.md](../518-_nvm_body_line/design.md) | 본문 줄의 원문·서식 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 앞줄은 뒤쪽 공백을 제외하고 세미콜론으로 끝나고 오른쪽이 쪽 너비의 70% 이하다. 두 줄 모두 왼쪽이 72포인트에서 0.05포인트 이내이며 뒷줄 위에서 앞줄 아래를 뺀 간격은 7~10포인트다. 좌표와 간격 한계에는 10⁻⁹포인트를 더한다.
2. 두 줄 모두 본문 원문 서식을 확인하고 앞줄 마지막과 뒷줄 첫 문자의 번호가 연속이어야 한다. 앞줄 글꼴은 ArialMT다. 뒷줄의 표시는 원문과 같아야 한다.
3. 뒷줄이 `Note:`와 공백 한 칸 및 대문자 영문자로 시작할 때는 처음 다섯 글자만 Arial-BoldMT이고 나머지는 ArialMT인 경우 참이다. 또는 앞줄의 양끝 공백을 제외한 표시가 `the following exception;`이고 뒷줄의 오른쪽 공백을 뺀 표시가 `If all of the following conditions are met:`이며 뒷줄 전체가 ArialMT인 경우 참이다. 그 외는 거짓이다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 주석과 도입문 | 줄 사이 넓은 간격과 굵은 주석 또는 위 조건 도입 | 참 | 행간과 원문 글꼴 및 위치를 대조한다. |
| 02 다른 내용 | 일반 주석, 본문 중간, 조건 문구 차이, 문자 빠짐, 다른 위치 | 거짓 | 한 조건씩 바꾼 짝으로 대조한다. |
