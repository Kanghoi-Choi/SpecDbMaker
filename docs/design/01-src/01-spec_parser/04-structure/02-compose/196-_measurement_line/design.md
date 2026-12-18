# _measurement_line 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._measurement_line`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 비트 범위와 한두 비교값이 있는 측정 설명 행의 원문과 코드 배경을 대조한다.
- 호출 형태: 모듈 내부 일반 함수
- 실행 형태: 동기 일반 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다.

## 참조 계약

- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 표시와 줄 방향·위치 계약을 따른다.
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 쪽 번호와 문자 순서 계약을 따른다.
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 서체·크기와 위치 계약을 따른다.
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 영역 좌표 계약을 따른다.
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 원래 획의 위치 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 본문에서 필드로 시작하는 줄과 배경의 확인된 문자 집합을 얻었다.
- 정상 완료 시 보장: 비트 범위에 맞는 값과 모든 코드의 배경 및 원문 근거가 동시에 맞을 때 참이다.
- 실패 시 보장: 입력을 수정하지 않는다. 계약 위반 등 예기치 않은 예외는 호출자에게 전달한다.
- 호출자 책임: 앞뒤 줄 경계와 본문에서 연속하는 두 줄인지 확인한다.

## 호출 정의

```python
def _measurement_line(
    line: Line, backgrounds: list[tuple[Box, set[str]]], edges: tuple[Edge, ...],
) -> bool:
    ...
```

## 매개변수

### 필수 매개변수

- `line`
  - 타입: `Line`
  - 전달 방식: 위치 또는 이름
  - 의미: 측정 조건을 기술한 한 줄
  - 제약: 같은 쪽 배경과 대조할 본문 줄이다.
- `backgrounds`
  - 타입: `list[tuple[Box, set[str]]]`
  - 전달 방식: 위치 또는 이름
  - 의미: 본문 코드 배경과 비공백 문자 ID
  - 제약: 현재 쪽의 확인된 배경과 실제 위치다.
- `edges`
  - 타입: `tuple[Edge, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미: 원문 선
  - 제약: 같은 쪽의 모든 선을 포함한다.

## 반환값

bool 값이다. 모든 조건이 맞으면 True이며 나머지는 False다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | 표시와 줄 방향·위치 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | 쪽 번호와 문자 순서 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | 서체·크기와 위치 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | 영역 좌표 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | 원래 획의 위치 | 계약·선언 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 비트 필드에서 측정 설명까지 문자 순번 확인 | 계약·선언 | 호출부 작성 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 비트 필드에서 측정 설명까지 문자 순번 확인 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../187-_monospace_frame/design.md](../187-_monospace_frame/design.md) | 높은 배경의 원문 문자와 여덟 획 확인 | 계약·선언 | 호출부 작성 전 |
| [../187-_monospace_frame/design.md](../187-_monospace_frame/design.md) | 높은 배경의 원문 문자와 여덟 획 확인 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |

## 상세 동작

1. 표시 전체가 필드·‘ equal to ’·값·‘ is the measurement manifest.’를 이은 형식이고 끝에 ‘ If a Requester specifies a’가 있어도 된다. 필드는 ASCII 대문자로 시작한 영숫자나 밑줄 두 자 이상의 이름에 대괄호 안 1~7 중 하나와 :0을 붙인다. 값은 0x 뒤 두 자리 대문자 16진수 하나 또는 ‘either 값 or 값’이다.
2. 수평 보통체 비캡션 줄이고 _source_sequence에서 연속하는 문자들의 원문·ID와 조각이 같아야 한다. 조각 방향은 0이고 ASCII 공백을 뺀 원문과 표시가 같아야 한다. 필드와 값은 중복이 없고 각 정숫값은 상위 비트 번호에 1을 더한 자릿수로 표현할 수 있어야 한다.
3. 비어 있지 않고 현재 조각에 전부 속한 배경을 위치 순으로 정렬한다. 개수가 필드 및 비교값 개수의 합과 같다. 첫 글자는 7.65포인트의 Menlo-Regular 또는 DejaVuSansMono이며 대문자 여섯 자와 더하기 기호의 부분 글꼴 접두사를 허용한다.
4. 각 배경 ID와 일치하는 원문을 행 순서대로 모아 필드와 값에 차례로 대조한다. 첫 문자와 같은 서체이며 배경에서 0.001포인트 이내에 닿거나 겹치는 모든 선과 실제 문자를 _monospace_frame에서 확인한다.
5. 모든 문자는 0도이고 한 글자다. 배경 문자는 7.65포인트, 그 밖은 부분 글꼴 접두사를 허용한 SegoeUI·ArialMT·Helvetica 9포인트다. 크기의 허용차는 0.001포인트와 실수 표시 오차 10⁻⁹포인트다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| measurement-field | 하나 또는 둘인 비교값과 실제 비트 필드 | 위치와 값이 맞는 한 행만 참 | 1.2.2 99쪽과 1.3.0 118쪽의 값·비트 번호·중복·배경·경계 글자와 순서를 변형한다. |
