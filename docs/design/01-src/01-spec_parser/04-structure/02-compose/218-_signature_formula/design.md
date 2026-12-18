# _signature_formula 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._signature_formula`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 높은 고정폭 배경에 인쇄된 서명 생성·검증 및 연결 식을 확인한다.
- 호출 형태: 모듈 내부 일반 함수
- 실행 형태: 동기 일반 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다.

## 참조 계약

- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 한 행의 표시 문자열과 원문 계약을 따른다.
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 배경의 외접 영역 계약을 따른다.
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 고정폭 글꼴과 원문 순번 계약을 따른다.
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 배경의 모서리와 변 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 실제 표나 표제와 겹치지 않으며 글자가 있는 넓은 배경을 확인했다.
- 정상 완료 시 보장: 여백·글자와 전체 식의 구문을 대조해 독립된 수식인지 판정한다.
- 실패 시 보장: 입력을 수정하지 않는다. 계약 위반 등 예기치 않은 예외는 호출자에게 전달한다.
- 호출자 책임: 사용한 원문과 배경의 위치를 보존하고 앞뒤 문단과 경계를 구분한다.

## 호출 정의

```python
def _signature_formula(
    box: Box, lines: tuple[Line, ...], edges: tuple[Edge, ...], excluded: set[str],
) -> bool:
    ...
```

## 매개변수

### 필수 매개변수

- `box`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름
  - 의미: 넓은 배경의 외곽
  - 제약: 현재 쪽의 실제 선에서 얻은 위치다.
- `lines`
  - 타입: `tuple[Line, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미: 배경 안의 원문 행
  - 제약: 위에서 아래 순서다.
- `edges`
  - 타입: `tuple[Edge, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미: 해당 배경을 이룬 획
  - 제약: 모든 모서리와 변을 포함한다.
- `excluded`
  - 타입: `set[str]`
  - 전달 방식: 위치 또는 이름
  - 의미: 제외 문자 ID
  - 제약: 이미 다른 역할이 확인된 원문이다.

## 반환값

독립 식일 때 True이며 일치하지 않으면 False다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | 한 행의 표시 문자열과 원문 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | 배경의 외접 영역 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | 고정폭 글꼴과 원문 순번 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | 배경의 모서리와 변 | 계약·선언 | 구현 착수 전 |
| [../73-_rounded_frame/design.md](../73-_rounded_frame/design.md) | 넓은 배경의 여덟 획 확인 | 계약·선언 | 호출부 작성 전 |
| [../73-_rounded_frame/design.md](../73-_rounded_frame/design.md) | 넓은 배경의 여덟 획 확인 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 배경의 모든 글자가 원문에서 이어지는지 확인 | 계약·선언 | 호출부 작성 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 배경의 모든 글자가 원문에서 이어지는지 확인 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../217-_formula_print/design.md](../217-_formula_print/design.md) | 별도 공백과 글자 위치 확인 | 계약·선언 | 호출부 작성 전 |
| [../217-_formula_print/design.md](../217-_formula_print/design.md) | 별도 공백과 글자 위치 확인 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../74-_function_lines/design.md](../74-_function_lines/design.md) | 메시지 연결식의 인수와 줄바꿈 검사 | 계약·선언 | 호출부 작성 전 |
| [../74-_function_lines/design.md](../74-_function_lines/design.md) | 메시지 연결식의 인수와 줄바꿈 검사 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |

## 상세 동작

1. 한 줄에서 네 줄까지 허용하며 모든 줄에 문자가 있다. _rounded_frame으로 확인한 배경에 Menlo-Regular 또는 DejaVuSansMono의 식이 있어야 한다. 대문자 여섯 자와 더하기 기호의 부분 글꼴 접두사를 허용한다. 모두 합친 원문 문자가 _source_sequence에서 연속해야 한다.
2. 기준 크기 S는 7.65포인트다. 왼쪽에는 12 또는 50.25포인트, 위아래에는 각각 1.875S, 1.7125S의 여백이 있다. 연속한 행의 위쪽 차이는 1.45S다. 위치 허용차는 0.01포인트와 10⁻⁹포인트다. 각 행에 배경·서체와 제외 ID를 넘겨 _formula_print가 모두 참이어야 한다.
3. 표시를 한 칸으로 잇는다. L1/L2 또는 IL1/IL2에 Concatenate의 반환값을 대입하고 첫 인수가 VCA이며 뒤 인수가 이어지면 _function_lines에서 모든 행을 확인한다.
4. 나머지는 한 줄 또는 둘째 줄이 왼쪽에서 12포인트 비우고 signing과 닫는 큰따옴표 및 괄호로 시작한 두 줄만 허용한다. Signature에 SPDMsign의 PrivKey·로그 1·서명 문자열을 대입하거나 result에 SPDMsignatureVerify의 PubKey·Signature·로그 2·서명 문자열을 대입한다. 로그 M·L·IL은 각각 challenge_auth·measurements·endpoint_info 뒤 한 칸과 signing이 이어지는 큰따옴표 문자열과 대응한다. 등호 양쪽과 쉼표 뒤에 한 칸이 있으며 마지막 세미콜론만 생략할 수 있다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| expression-tall | 생성·검증과 여러 줄의 연결식, 잘못된 로그·날짜·설명 문장 | 배경과 부호, 호출 인수가 맞는 독립 식만 참 | SPDM 1.3.0 110·127·128·214쪽의 여덟 배경과 같은 그림 및 위아래 여백의 경계를 대조한다. |
