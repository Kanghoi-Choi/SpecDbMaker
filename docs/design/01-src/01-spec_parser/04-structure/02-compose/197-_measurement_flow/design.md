# _measurement_flow 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._measurement_flow`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 표 참조 뒤의 측정 조건과 필드부터 시작한 행, 다음 요청 문장이 이어지는지 판정한다.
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

- 사용 전 조건: 같은 절에서 배경 위치를 제외하면 단과 소속·영역 경계를 통과한 본문 두 줄이다.
- 정상 완료 시 보장: 측정 필드의 여백만큼 위치가 바뀌어도 같은 문장으로 읽는 두 줄인지 판정한다.
- 실패 시 보장: 입력을 수정하지 않는다. 계약 위반 등 예기치 않은 예외는 호출자에게 전달한다.
- 호출자 책임: 같은 쪽이며 앞뒤 문단·목록과 다른 장애물의 조건을 별도로 확인한다.

## 호출 정의

```python
def _measurement_flow(
    previous: Line, following: Line, width: float, backgrounds: list[tuple[Box, set[str]]], edges: tuple[Edge, ...],
) -> bool:
    ...
```

## 매개변수

### 필수 매개변수

- `previous`
  - 타입: `Line`
  - 전달 방식: 위치 또는 이름
  - 의미: 위쪽 줄
  - 제약: 원문 순서의 첫 줄
- `following`
  - 타입: `Line`
  - 전달 방식: 위치 또는 이름
  - 의미: 아래쪽 줄
  - 제약: 바로 다음 줄
- `width`
  - 타입: `float`
  - 전달 방식: 위치 또는 이름
  - 의미: 원문 쪽의 폭
  - 제약: 양수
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

bool 값이다. 같은 설명의 경계이면 True이며 근거가 부족하면 False다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | 표시와 줄 방향·위치 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | 쪽 번호와 문자 순서 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | 서체·크기와 위치 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | 영역 좌표 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | 원래 획의 위치 | 계약·선언 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 두 줄 전체의 원문 연속성 확인 | 계약·선언 | 호출부 작성 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 두 줄 전체의 원문 연속성 확인 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../196-_measurement_line/design.md](../196-_measurement_line/design.md) | 비트 필드와 비교값의 배경 대조 | 계약·선언 | 호출부 작성 전 |
| [../196-_measurement_line/design.md](../196-_measurement_line/design.md) | 비트 필드와 비교값의 배경 대조 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../66-_inline_gap/design.md](../66-_inline_gap/design.md) | 배경과 행 사이에 끼어든 선 검사 | 계약·선언 | 호출부 작성 전 |
| [../66-_inline_gap/design.md](../66-_inline_gap/design.md) | 배경과 행 사이에 끼어든 선 검사 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |

## 상세 동작

1. 수평 보통체 비캡션이며 문자가 있는 두 줄을 확인한다. 앞줄 폭은 쪽 너비 50% 이상, 오른쪽은 63% 이상이고 세로 간격은 0 초과 5.4포인트 미만이어야 한다. _source_sequence에 두 줄의 문자를 차례로 합쳐 전달한다. 비율과 세로 간격의 경계 차이가 10⁻⁹포인트 이내이면 같은 값으로 본다.
2. 앞줄 전체가 0으로 시작하지 않는 ASCII 숫자 한 자리에서 네 자리와 ‘ — ’, 한 글자 이상의 제목 및 ‘ describes, a measurement with a’이면 뒷줄이 측정 조건이고 앞줄 마지막 문자를 확인한다. 그 밖에는 앞줄이 ‘ If a Requester specifies a’로 끝나고 오른쪽이 68% 이상이며 뒷줄이 ‘measurement index ’로 시작해야 한다. 이때 앞줄이 측정 조건이고 뒷줄 첫 문자를 확인한다.
3. 확인할 문자는 같은 쪽의 수평 9포인트로 부분 글꼴 접두사인 대문자 여섯 자와 더하기 기호를 허용한 SegoeUI·ArialMT·Helvetica다. 두 조각의 쪽 번호와 접점 문자의 ID 앞쪽 p번호가 같고 일반 본문 줄의 조각 방향은 0이고 문자 ID와 원문이 조각에 일치하며 ASCII 공백을 뺀 원문과 표시가 같아야 한다.
4. 측정 조건 줄과 배경·선은 _measurement_line을 통과해야 한다. 측정 조건 첫 문자에 대응한 배경 왼쪽과 다른 본문 줄 왼쪽이 맞고 _inline_gap에 두 줄과 배경·선을 전달해 차단선이 없을 때만 참이다. 크기와 위치의 허용차는 0.001포인트와 10⁻⁹포인트의 표현 오차다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| measurement-join | 표의 인용과 필드 선택 및 요청자 설명, 들여쓰기·쪽·선·크기 경계 | 원문이 이어지고 왼쪽이 맞는 조합만 참 | 숫자 제목과 별도 측정 목록, 정상 입력을 각 경곗값 양쪽과 대조한다. |
