# _message_noun 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._message_noun`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 앞줄의 관사와 메시지 이름 뒤에 필드를 포함한 메시지 설명이 이어지는지 대조한다.
- 호출 형태: 모듈 내부 일반 함수
- 실행 형태: 동기 일반 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다.

## 참조 계약

- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 표식·크기·굵기·방향·영역 계약을 따른다.
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 문자와 좌표 계약을 따른다.
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 원문 쪽과 문자 순서 계약을 따른다.
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 쪽에서의 좌표와 영역 크기 계약을 따른다.
- [../14-_source_sequence/design.md](../14-_source_sequence/design.md)의 같은 쪽 연속 문자 번호 확인 계약을 따른다.
- [../77-_inline_field/design.md](../77-_inline_field/design.md)의 등호를 포함한 필드 설명 판별 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 양쪽은 같은 쪽의 같은 소속에 있으며 별도 단이나 장애물이 없다.
- 정상 완료 시 보장: 관사와 한 배경 안의 메시지 이름이 뒤의 명사와 같은 설명을 이루는 경우만 참이다.
- 실패 시 보장: 입력을 수정하지 않는다. 계약 위반 등 예기치 않은 예외는 호출자에게 전달한다.
- 호출자 책임: 앞줄 시작의 코드 배경·문장 경계와 소속·원래 들여쓰기는 별도로 확인한다.

## 호출 정의

```python
def _message_noun(previous: Line, following: Line, width: float, backgrounds: list[tuple[Box, set[str]]]) -> bool:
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

## 반환값

문장의 끝 명칭과 뒤 명사가 이어지는지 나타내는 `bool`이다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | 표식·크기·굵기·방향·영역 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | 문자와 좌표 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | 원문 쪽과 문자 순서 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | 쪽에서의 좌표와 영역 크기 | 계약·선언 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 같은 쪽 연속 문자 번호 확인 | 계약·선언 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 호출 결과 대조 | 구현 완료·개별 검증 통과 | 연결 검증 전 |
| [../77-_inline_field/design.md](../77-_inline_field/design.md) | 등호를 포함한 필드 설명 판별 | 계약·선언 | 구현 착수 전 |
| [../77-_inline_field/design.md](../77-_inline_field/design.md) | 호출 결과 대조 | 구현 완료·개별 검증 통과 | 연결 검증 전 |

## 상세 동작

1. 앞줄은 단어 a·an·the 중 하나와 공백 및 대문자로 시작한 메시지명으로 끝난다. 메시지명은 대문자와 숫자로 이루어진 두 부분 이상을 밑줄로 연결한다. 뒤 문장은 request·response·message 중 하나로 시작하며 _inline_field에서 필드에 대한 설명으로 확인돼야 한다.
2. 명칭은 원문과 같고 명칭부터 뒷줄 첫 글자까지 순번이 이어져야 한다. 뒷줄 첫 글꼴은 SegoeUI이고 명칭은 Consolas다. 여섯 대문자와 더하기 기호로 된 부분 글꼴 접두사도 허용한다.
3. 명칭 문자들은 수평인 같은 글꼴이고 크기 차이가 0.01포인트 이하다. 명칭 첫 글자 크기가 뒤 첫 글자 크기의 0.75~0.95배이고 두 줄 간격은 0~0.65배다. 크기와 간격의 상하한에는 10⁻⁹포인트 실수 오차를 반영하며 줄 간격은 음수를 허용하지 않는다.
4. 명칭의 모든 문자 ID가 하나의 배경 안 비공백 ID 전체와 같아야 한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| noun-request | 관사와 메시지 이름을 끝으로 줄이 바뀌고 뒤 문장에 필드 이름이 있는 경우 | 메시지와 설명을 한 문장으로 읽는다. | SPDM 90쪽 메시지의 이름부터 91쪽 설명까지 실제 문자와 참조를 확인한다. |
| noun-stop | 관사·명사·코드 배경·실제 문자·연속 순번·필드 설명이 어긋난 경우 | 연결하지 않는다. | 각 조건을 개별적으로 바꾼다. |
