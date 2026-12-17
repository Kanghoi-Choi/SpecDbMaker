# _inline_return 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._inline_return`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 코드로 시작한 미완 문장이 본문 왼쪽 위치에서 이어지는지 확인한다.
- 호출 형태: 모듈 내부 일반 함수
- 실행 형태: 동기 일반 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다.

## 참조 계약

- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 표식·크기·굵기·방향·영역 계약을 따른다.
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 문자와 좌표 계약을 따른다.
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 원문 쪽과 문자 순서 계약을 따른다.
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 쪽에서의 좌표와 영역 크기 계약을 따른다.
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 선의 방향과 범위 계약을 따른다.
- [../14-_source_sequence/design.md](../14-_source_sequence/design.md)의 같은 쪽 연속 문자 번호 확인 계약을 따른다.
- [../66-_inline_gap/design.md](../66-_inline_gap/design.md)의 행 사이의 장애물 판정 계약을 따른다.
- [../67-_split_code/design.md](../67-_split_code/design.md)의 줄 경계에서 나뉜 복합 명칭의 판정 계약을 따른다.
- [../78-_message_noun/design.md](../78-_message_noun/design.md)의 명칭·설명 연속성 판정 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 소속과 단 및 문단 간 장애물 판정을 마치고 앞줄 시작 위치가 뒷줄보다 3포인트를 넘게 오른쪽이다.
- 정상 완료 시 보장: 앞줄 코드 배경 위치와 뒷줄 본문이 정렬되고 원문이 이어지는 경우에만 참이다.
- 실패 시 보장: 입력을 수정하지 않는다. 계약 위반 등 예기치 않은 예외는 호출자에게 전달한다.
- 호출자 책임: 기존 문단 시작 또는 목록 경계를 보존하고 참인 경우의 첫 줄 위치 차이만 완화한다.

## 호출 정의

```python
def _inline_return(
    previous: Line, following: Line, width: float, backgrounds: list[tuple[Box, set[str]]],
    edges: tuple[Edge, ...], forms: set[str],
) -> bool:
    ...
```

## 매개변수

### 필수 매개변수

- `previous`
  - 타입: `Line`
  - 전달 방식: 위치 또는 이름
  - 의미: 앞의 일반 문단 끝 줄
  - 제약: 같은 확정 절에 속한다.
- `following`
  - 타입: `Line`
  - 전달 방식: 위치 또는 이름
  - 의미: 뒤따르는 줄
  - 제약: 앞줄과 같은 쪽 및 소속이다.
- `width`
  - 타입: `float`
  - 전달 방식: 위치 또는 이름
  - 의미: 해당 쪽 너비
  - 제약: 양수다.
- `backgrounds`
  - 타입: `list[tuple[Box, set[str]]]`
  - 전달 방식: 위치 또는 이름
  - 의미: 현재 쪽에서 확인한 코드 배경
  - 제약: 배경의 범위와 배경 안의 비공백 문자 ID를 전달한다.
- `edges`
  - 타입: `tuple[Edge, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미: 쪽의 원래 선들
  - 제약: 해당 쪽 좌표로 추출한 선이다.
- `forms`
  - 타입: `set[str]`
  - 전달 방식: 위치 또는 이름
  - 의미: 온전한 명칭 모음
  - 제약: 방향을 확인한 줄에서 추린 하이픈 또는 밑줄이 들어간 전체 표기와 수평 원문에서 추린 슬래시 약어 쌍이다.

## 반환값

두 줄이 같은 문장으로 이어지는지 나타내는 `bool`이다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | 표식·크기·굵기·방향·영역 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | 문자와 좌표 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | 원문 쪽과 문자 순서 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | 쪽에서의 좌표와 영역 크기 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | 선의 방향과 범위 | 계약·선언 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 같은 쪽 연속 문자 번호 확인 | 계약·선언 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 호출 결과 대조 | 구현 완료·개별 검증 통과 | 연결 검증 전 |
| [../66-_inline_gap/design.md](../66-_inline_gap/design.md) | 행 사이의 장애물 판정 | 계약·선언 | 구현 착수 전 |
| [../66-_inline_gap/design.md](../66-_inline_gap/design.md) | 호출 결과 대조 | 구현 완료·개별 검증 통과 | 연결 검증 전 |
| [../67-_split_code/design.md](../67-_split_code/design.md) | 줄 경계에서 나뉜 복합 명칭의 판정 | 계약·선언 | 구현 착수 전 |
| [../67-_split_code/design.md](../67-_split_code/design.md) | 호출 결과 대조 | 구현 완료·개별 검증 통과 | 연결 검증 전 |
| [../78-_message_noun/design.md](../78-_message_noun/design.md) | 관사 및 명칭 뒤 문장 연속성 확인 | 계약·선언 | 구현 착수 전 |
| [../78-_message_noun/design.md](../78-_message_noun/design.md) | 호출 결과 대조 | 구현 완료·개별 검증 통과 | 연결 검증 전 |

## 상세 동작

1. 두 줄은 문자가 있는 수평 비캡션 보통체다. 앞줄 너비는 쪽 너비 55% 이상이고 오른쪽은 68% 이상이다. 앞줄 첫 글꼴은 Consolas다. 글꼴은 대문자 여섯 자와 더하기 기호가 붙은 부분 글꼴을 허용한다.
2. 앞줄 마지막과 뒷줄 첫 원문 문자가 수평으로 이어져야 하며 _inline_gap으로 두 줄 사이에 다른 선이 없는지 확인한다.
3. 두 부분이 _split_code에서 확인한 복합 명칭이거나 _message_noun으로 확인한 메시지 이름과 설명이면 다음의 글꼴과 문장 끝 조건은 적용하지 않는다. 그 밖에 경계 두 글자는 같은 SegoeUI 서체여야 하며 크기 차이가 0.01포인트 이하다. 첫 코드 크기는 앞줄 끝 크기의 0.75~0.95배이고 두 줄 간격은 0~0.65배다.
4. 앞줄은 영문자 또는 그 직후 쉼표로 끝나고 뒷줄은 영문 소문자로 시작해야 한다. 단 앞줄이 단어 the·a·an·with·and·or·of·for 중 하나로 끝나면 다음 글자가 영문 대문자여도 허용한다.
5. 앞줄 첫 문자에 속한 코드 배경의 왼쪽은 뒷줄 왼쪽과 같고 안쪽 여백은 코드 크기의 0.4배다. 차이는 각각 0.001포인트까지 허용한다. 배경의 문자는 모두 같은 글꼴이며 수평이고 크기 차이는 0.01포인트 이하다. 원문 번호가 이어지고 한 줄의 맨 앞에서 모두 확인돼야 하며 그 뒤에도 문자가 있어야 한다. 같은 코드 글꼴의 영문자·숫자·밑줄 또는 여는 소괄호가 그 직후에 남는 불완전한 배경은 허용하지 않는다.
6. 이 코드는 영문 대문자 뒤에 영문·숫자·밑줄이 하나 이상 붙는 이름이다. 끝에 인자가 없는 소괄호가 붙어도 된다. 포함 경계는 실수 표현 오차 10⁻⁹포인트만 허용한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| inline-return | 앞줄 첫 글자는 들여써져 있으나 코드 배경 왼쪽과 뒤 본문이 맞는 줄 | 확인된 열 곳의 문장과 62쪽의 도입 문단 참조를 복원한다. | SPDM 본문과 원문 문자 및 코드 위치, 참조 대상을 대조한다. |
| inline-stop | 종결부호·넓은 틈·여분 선·분리 단·누락된 문자 및 명칭의 원문 공백 | 문장 또는 공백을 보류한다. | 문장이 끝난 실제 열한 곳과 다른 6종의 구조·매핑 및 합성 반례를 비교한다. |
