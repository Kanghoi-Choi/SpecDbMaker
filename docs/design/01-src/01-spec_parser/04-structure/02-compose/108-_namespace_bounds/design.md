# _namespace_bounds 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._namespace_bounds`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: NSID 유형의 막대와 중괄호, 상태 관계도가 차지하는 영역을 확인한다.
- 호출 형태: 모듈 내부 일반 함수
- 실행 형태: 동기 일반 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다.

## 참조 계약

- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 줄의 글자 크기·본문·방향과 위치 계약을 따른다.
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 쪽에서의 좌표와 영역 크기 계약을 따른다.
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 문자의 번호·영역·방향·크기와 글꼴 계약을 따른다.
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 선의 방향과 범위 계약을 따른다.
- [../103-_namespace_bar/design.md](../103-_namespace_bar/design.md)의 네 구간과 중괄호 확인 계약을 따른다.
- [../104-_namespace_rows/design.md](../104-_namespace_rows/design.md)의 상태도 안의 두 행 확인 계약을 따른다.
- [../105-_namespace_arrows/design.md](../105-_namespace_arrows/design.md)의 남은 모든 외곽과 연결 확인 계약을 따른다.
- [../107-_namespace_labels/design.md](../107-_namespace_labels/design.md)의 각 구간과 상태의 원문 표기 확인 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 같은 쪽의 번호 있는 그림 캡션과 아래의 세 후보가 있다.
- 정상 완료 시 보장: 모든 표기와 획을 확인한 뒤 영역 양쪽과 위아래에 재단 여유를 준다.
- 실패 시 보장: 입력을 수정하지 않는다. 계약 위반 등 예기치 않은 예외는 호출자에게 전달한다.
- 호출자 책임: 쪽 안에 포함되며 다른 후보·절 제목·본문과 겹치지 않는지 확인한다.

## 호출 정의

```python
def _namespace_bounds(
    caption: Line, boxes: tuple[Box, ...], chars: tuple[Char, ...], edges: tuple[Edge, ...],
) -> Box | None:
    ...
```

## 매개변수

### 필수 매개변수

- `caption`
  - 타입: `Line`
  - 전달 방식: 위치 또는 이름
  - 의미: 도해의 한 줄짜리 캡션
  - 제약: 그림 번호가 있고 수평이다.
- `boxes`
  - 타입: `tuple[Box, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미: 도해 구성 영역
  - 제약: 위치가 확인된 원래 후보들을 위에서부터 정렬한다.
- `chars`
  - 타입: `tuple[Char, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미: 도해 안 원문 문자
  - 제약: 캡션과 공백만 있는 줄을 뺀 나머지 문자다.
- `edges`
  - 타입: `tuple[Edge, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미: 쪽의 원래 선들
  - 제약: 해당 쪽 좌표로 추출한 선이다.

## 반환값

전체 도해의 Box | None이다. 불완전한 경우 None이다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | 줄의 글자 크기·본문·방향과 위치 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | 쪽에서의 좌표와 영역 크기 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | 문자의 번호·영역·방향·크기와 글꼴 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | 선의 방향과 범위 | 계약·선언 | 구현 착수 전 |
| [../103-_namespace_bar/design.md](../103-_namespace_bar/design.md) | 네 구간과 중괄호 확인 | 계약·선언 | 구현 착수 전 |
| [../103-_namespace_bar/design.md](../103-_namespace_bar/design.md) | 호출 결과 대조 | 구현 완료·개별 검증 통과 | 연결 검증 전 |
| [../104-_namespace_rows/design.md](../104-_namespace_rows/design.md) | 상태도 안의 두 행 확인 | 계약·선언 | 구현 착수 전 |
| [../104-_namespace_rows/design.md](../104-_namespace_rows/design.md) | 호출 결과 대조 | 구현 완료·개별 검증 통과 | 연결 검증 전 |
| [../105-_namespace_arrows/design.md](../105-_namespace_arrows/design.md) | 남은 모든 외곽과 연결 확인 | 계약·선언 | 구현 착수 전 |
| [../105-_namespace_arrows/design.md](../105-_namespace_arrows/design.md) | 호출 결과 대조 | 구현 완료·개별 검증 통과 | 연결 검증 전 |
| [../107-_namespace_labels/design.md](../107-_namespace_labels/design.md) | 각 구간과 상태의 원문 표기 확인 | 계약·선언 | 구현 착수 전 |
| [../107-_namespace_labels/design.md](../107-_namespace_labels/design.md) | 호출 결과 대조 | 구현 완료·개별 검증 통과 | 연결 검증 전 |

## 상세 동작

1. 공백을 다듬은 수평 캡션이 Figure와 십진 번호 뒤 콜론 및 NSID Types로 이루어져야 한다. 막대·중괄호·상태도 세 영역과 원문 글자가 있어야 한다. 비율 경계에서는 10⁻⁹포인트의 실수 오차를 고려한다.
2. 막대 높이는 캡션 글자 크기의 2~3배다. 왼쪽과 오른쪽은 모든 선과 문자, 위는 가장 위의 문자, 아래는 상태도의 끝을 기준으로 각각 2포인트 바깥으로 넓힌다. 캡션보다 아래에 있고 세로 간격은 글자 크기의 3배 이내이며 캡션의 폭을 포함해야 한다. 중괄호에서 상태도까지는 막대 높이의 0.25~0.4배다. 상태도보다 아래에 있는 글자는 허용하지 않는다.
3. 캡션 아래에서 그림의 끝까지 걸친 선은 하나도 빠짐없이 세 영역 중 하나에 속해야 한다. 막대와 중괄호, 두 행, 확대선과 세 화살표, 모든 원문 표기까지 차례로 확인한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| bounds | 유사한 제목, 외부 선, 불완전한 상태도와 완전한 도해 | 온전한 하나의 도해에서만 여백 있는 범위를 얻는다. | 실제 각 후보의 범위와 결과 PDF·PNG의 가장자리 잉크를 대조한다. |
