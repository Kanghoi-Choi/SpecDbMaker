# _word_labels 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._word_labels`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 두 바이트 회전 속도 필드 안의 예외 값과 나머지 값이 순서대로 있는지 확인한다.
- 호출 형태: 모듈 내부 일반 함수
- 실행 형태: 동기 일반 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 쪽에서의 좌표와 영역 크기 계약을 따른다.
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 문자의 번호·영역·방향·크기와 글꼴 계약을 따른다.
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 선의 방향과 범위 계약을 따른다.
- [../132-_field_parts/design.md](../132-_field_parts/design.md)의 상위 행과 내부 표의 문자 분리 계약을 따른다.
- [../89-_byte_cells/design.md](../89-_byte_cells/design.md)의 값 표의 머리행·경계·본문·문자 순서 확인 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 우변을 교정한 단위 격자를 얻었다.
- 정상 완료 시 보장: 두 바이트 필드와 값 표의 행·글자·원문 순서가 모두 맞을 때만 참이다.
- 실패 시 보장: 입력을 수정하지 않는다. 계약 위반 등 예기치 않은 예외는 호출자에게 전달한다.
- 호출자 책임: 다른 칸이나 도형과의 충돌 여부도 확인한다.

## 호출 정의

```python
def _word_labels(
    pair: tuple[Box, ...], rows: tuple[tuple[Box, ...], ...], chars: tuple[Char, ...], edges: tuple[Edge, ...],
) -> bool:
    ...
```

## 매개변수

### 필수 매개변수

- `pair`
  - 타입: `tuple[Box, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미: 외부 표의 대상 행
  - 제약: 바이트 범위와 설명 칸 순서다.
- `rows`
  - 타입: `tuple[tuple[Box, ...], ...]`
  - 전달 방식: 위치 또는 이름
  - 의미: 두 열의 격자
  - 제약: 위에서 아래로 각 행의 왼쪽과 오른쪽 칸을 전달한다.
- `chars`
  - 타입: `tuple[Char, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미: 후보가 속한 쪽의 원문 문자
  - 제약: 쪽의 제목과 제외 문자를 뺀 나머지다.
- `edges`
  - 타입: `tuple[Edge, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미: 쪽의 원래 선들
  - 제약: 해당 쪽 좌표로 추출한 선이다.

## 반환값

필드의 범위와 값 표가 대응하는지 나타내는 bool이다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | 쪽에서의 좌표와 영역 크기 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | 문자의 번호·영역·방향·크기와 글꼴 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | 선의 방향과 범위 | 계약·선언 | 구현 착수 전 |
| [../132-_field_parts/design.md](../132-_field_parts/design.md) | 상위 행과 내부 표의 문자 분리 | 계약·선언 | 구현 착수 전 |
| [../132-_field_parts/design.md](../132-_field_parts/design.md) | 호출 결과 대조 | 구현 완료·개별 검증 통과 | 연결 검증 전 |
| [../89-_byte_cells/design.md](../89-_byte_cells/design.md) | 값 표의 머리행·경계·본문·문자 순서 확인 | 계약·선언 | 구현 착수 전 |
| [../89-_byte_cells/design.md](../89-_byte_cells/design.md) | 호출 결과 대조 | 구현 완료·개별 검증 통과 | 연결 검증 전 |

## 상세 동작

1. [../132-_field_parts/design.md](../132-_field_parts/design.md)로 상위 행의 바이트 범위, 도입부, 내부 표 문자를 구한다. 순서가 맞지 않거나 안쪽 표가 5행 2열이 아니면 보류한다. 작은 끝 공백은 상위 칸에 둔다.
2. 첫 열은 앞쪽이 하나 큰 두 바이트의 역순 범위다. 각각 앞 0이 없는 1~5자리의 십진수로 작은 쪽은 0을 허용한다. 설명 이름은 Nominal Rotational Speed (NRS)와 쌍점이다. 둘 다 수평이며 공백과 안쪽 표까지 읽은 원문 번호가 연속이어야 한다.
3. Value와 Description 아래에 0000h, 0001h, FFFFh, All other values의 네 행이 이 순서대로 있고 각각에 설명이 있어야 한다. 행별 모양·네 변과 실제 글자도 대조한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| word-range | 두 바이트 회전 속도와 불완전한 값 표 | 하나의 온전한 내부 표에만 참이다. | 바이트 수, 설명, 순서와 공백을 바꾸고 1바이트 비트 표 및 다른 필드와 비교한다. |
