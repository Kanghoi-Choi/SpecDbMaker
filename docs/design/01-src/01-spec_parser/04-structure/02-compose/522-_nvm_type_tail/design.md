# spec_parser.structure.compose._nvm_type_tail 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.structure.compose._nvm_type_tail`이고 구현 위치는 [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)이다.
- 본문에 열거한 보호 유형의 마지막 숫자와 목록 번호를 구별한다.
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

호출자는 NVM Command 1.0 전체 범위의 일반 절에서 직전 문단과 다음 순번 후보의 소속·순번·장애물을 먼저 확인한다. 참이면 표식을 해제하고 앞 문단과 연결한다. 계약을 지킨 입력의 판정 근거가 부족하면 보류한다. 입력 계약 위반 등에 따른 예기치 않은 오류는 전파한다.

## 호출 정의

```python
def _nvm_type_tail(page: LayoutPage, previous: Line, following: Line) -> bool:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `page` | `LayoutPage` | 위치 또는 이름 | 후보가 속한 쪽 |
| `previous` | `Line` | 위치 또는 이름 | 직전 문단 마지막 줄 |
| `following` | `Line` | 위치 또는 이름 | 목록으로 분류된 다음 줄 |

## 반환값

반환 타입은 `bool`이다. 세 번째 보호 유형으로 확인한 경우에만 참이다. 보류는 거짓이다.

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

1. 앞줄에서 오른쪽 공백만 뺀 끝이 `data protection (i.e., Type 1, Type 2, or Type`이고 뒷줄이 `3) is selected when a namespace is formatted `로 시작해야 한다.
2. 두 줄의 왼쪽은 72포인트에서 0.05포인트 이내이고 앞줄의 오른쪽은 539~544포인트다. 뒷줄 위에서 앞줄 아래를 뺀 간격은 3.1~3.3포인트다. 모든 허용차와 경계에 산술 오차 10⁻⁹포인트를 더한다.
3. 두 줄의 본문 서식과 원문 대응을 확인하고 앞줄 끝과 뒷줄 첫 글자의 번호가 이어져야 한다. 모든 원문 글꼴이 ArialMT이며 두 줄 모두 원문 문자 연결과 표시가 같은 경우 참이다. 그 외는 거짓이다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 열거 | 유형 1, 2와 줄 첫머리 3)의 이어진 문맥 | 참 | 줄 단위 자료를 재구성해 대조한다. |
| 02 실제 순번 | 다른 문장 또는 들여쓰기, 불연속 ID, 다른 여백 | 거짓 | 실제 목록과 한 조건씩 바꾼 짝으로 대조한다. |
