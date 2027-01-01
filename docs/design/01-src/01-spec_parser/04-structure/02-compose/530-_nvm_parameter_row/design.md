# spec_parser.structure.compose._nvm_parameter_row 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.structure.compose._nvm_parameter_row`이고 구현 위치는 [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)이다.
- 정렬된 매개변수 한 행에서 이름과 콜론, 값의 세 시작점과 원문 형식을 대조한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)에서 한 줄의 원문과 표시 및 위치 계약을 따른다.
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)에서 쪽 크기·번호와 실패 상태 계약을 따른다.
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)에서 문자별 글꼴·좌표·방향과 원문 ID 계약을 따른다.
- [../14-_source_sequence/design.md](../14-_source_sequence/design.md)에서 같은 쪽의 끊김 없는 원문 순번 계약을 따른다.
- [../518-_nvm_body_line/design.md](../518-_nvm_body_line/design.md)에서 원문 문자 및 일반 줄의 재구성 계약을 따른다.

## 사용 조건과 보장

호출자는 NVM Command 1.0 매개변수의 인쇄 배열에서 같은 높이인 후보 줄을 제공한다. 계약을 지킨 입력의 판정 근거가 부족하면 보류한다. 입력 계약 위반 등에 따른 예기치 않은 오류는 전파한다.

## 호출 정의

```python
def _nvm_parameter_row(page: LayoutPage, parts: tuple[Line, ...], name: str) -> bool:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `page` | `LayoutPage` | 위치 또는 이름 | 행이 있는 쪽 |
| `parts` | `tuple[Line, ...]` | 위치 또는 이름 | 왼쪽부터 배열한 행의 원래 조각 |
| `name` | `str` | 위치 또는 이름 | 위치상 기대하는 이름 |

## 반환값

반환 타입은 `bool`이다. 인쇄 서식과 조각 및 위치가 모두 확인되면 참이다.

## 상태·외부 변화

입력과 문자·표시·위치·근거를 수정하지 않는다. 외부 자료를 열지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | 한 줄의 원문과 표시 및 위치 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | 쪽 크기·번호와 실패 상태 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | 문자별 글꼴·좌표·방향과 원문 ID | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 같은 쪽의 끊김 없는 원문 순번 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../518-_nvm_body_line/design.md](../518-_nvm_body_line/design.md) | 원문 문자 및 일반 줄의 재구성 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 이름은 Name, Width, Poly, Init, RefIn, RefOut, XorOut, Check 중 하나다. Poly와 Init은 이름과 공백 하나가 첫 줄이고 나머지가 둘째 줄이다. 그 외는 원래 한 줄이다. 각 부분이 원문에서 재구성되는 일반 줄이고 표시가 원문 그대로여야 한다. 전체 문자 번호도 연속해야 한다.
2. 원문은 이름, 공백 하나, 콜론, 공백 하나, 값, 마지막 공백 하나다. Name의 값은 `“NVM Express 64b CRC”`, Width는 `64`, RefIn과 RefOut은 `True` 또는 `False`다. 다른 값은 대문자 16진수 여덟 자리 두 묶음 사이에 밑줄이 있으며 끝에 소문자 h가 붙는다. 값 자체의 계산이나 판정은 하지 않는다.
3. 이름과 콜론과 값 첫 글자의 왼쪽은 각각 216.92·259.40·273.02포인트에서 0.01포인트 이내다. 이 오차에 10⁻⁹포인트를 더한다. 전체 글자는 ArialMT로 위아래 위치가 같고 왼쪽이 순서대로 늘어나며 각 글자의 오른쪽은 왼쪽보다 크고 390포인트 이하다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 원문 행 | 여덟 이름과 인쇄 숫자·문자 | 참 | 원본 한 줄과 두 부분인 경우를 대조한다. |
| 02 보류 | 표시·서식·글꼴·순번·값 형식·인쇄 위치의 변경 | 거짓 | 각 조각 순서와 조건별 경계를 대조한다. |
