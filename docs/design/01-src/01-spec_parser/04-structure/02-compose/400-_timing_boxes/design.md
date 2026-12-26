# spec_parser.structure.compose._timing_boxes 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._timing_boxes`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 높은 지수가 있는 SPDM 시간 표에서 다른 열의 코드 배경 후보를 독립적으로 확인할 수 있는지 판정한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 읽은 문자와 배치
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선 조각과 방향
- [../188-_monospace_cells/design.md](../188-_monospace_cells/design.md)의 상위 표 전체의 글자와 칸 경계 대조
- [../87-_plain_rows/design.md](../87-_plain_rows/design.md)의 누락과 병합이 없는 행렬 확인
- [../51-_script_positions/design.md](../51-_script_positions/design.md)의 밑과 위첨자 및 원문 순서 확인
- [../401-_printed_grid/design.md](../401-_printed_grid/design.md)의 실제 모든 행과 열의 이중 테두리 검사
- [../14-_source_sequence/design.md](../14-_source_sequence/design.md)의 전체 칸의 원문 순서 확인

## 사용 조건과 보장

- 사용 전 조건: 모든 원문 자료는 한 문서에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: 지정한 모든 조건을 만족할 때에만 참이다.
- 실패 시 보장: 근거가 모자라거나 충돌하면 거짓이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 높은 지수 배경 검사를 통과한 경우에만 사용한다. 칸을 보정하지 않고 다른 모든 일반 격자 검사를 유지한다.

## 호출 정의

```python
def _timing_boxes(
    box: Box, cells: tuple[Box | None, ...], powers: tuple[tuple[Box, tuple[Char, ...]], ...],
    children: tuple[Box, ...], chars: tuple[Char, ...], edges: tuple[Edge, ...],
) -> bool:
    ...
```

모듈 함수이므로 암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `box`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 상위 표의 원래 외곽
- `cells`
  - 타입: `tuple[Box | None, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 확인할 상위 표의 원래 칸 전체
- `powers`
  - 타입: `tuple[tuple[Box, tuple[Char, ...]], ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 높은 밑과 지수로 확인한 배경별 외곽과 실제 문자 순서
- `children`
  - 타입: `tuple[Box, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 같은 표와 겹치는 하위 후보 전체 외곽
- `chars`
  - 타입: `tuple[Char, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 제외 번호를 뺀 쪽의 낱글자와 원래 위치
- `edges`
  - 타입: `tuple[Edge, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 현재 쪽의 원래 선 전체

## 반환값

- 정확한 타입: `bool`
- 지정한 모든 조건을 만족할 때에만 참이다.
- 근거가 모자라거나 충돌하면 거짓이다.

## 상태·외부 변화

입력과 그 내부 자료를 변경하지 않는다. 파일이나 네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 원문 좌표 네 개로 나타낸 영역 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 읽은 문자와 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge` 선 조각과 방향 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../188-_monospace_cells/design.md](../188-_monospace_cells/design.md) | 상위 표 전체의 글자와 칸 경계 대조 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../188-_monospace_cells/design.md](../188-_monospace_cells/design.md) | 상위 표 전체의 글자와 칸 경계 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../87-_plain_rows/design.md](../87-_plain_rows/design.md) | 누락과 병합이 없는 행렬 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../87-_plain_rows/design.md](../87-_plain_rows/design.md) | 누락과 병합이 없는 행렬 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../51-_script_positions/design.md](../51-_script_positions/design.md) | 밑과 위첨자 및 원문 순서 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../51-_script_positions/design.md](../51-_script_positions/design.md) | 밑과 위첨자 및 원문 순서 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../401-_printed_grid/design.md](../401-_printed_grid/design.md) | 실제 모든 행과 열의 이중 테두리 검사 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../401-_printed_grid/design.md](../401-_printed_grid/design.md) | 실제 모든 행과 열의 이중 테두리 검사 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 전체 칸의 원문 순서 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 전체 칸의 원문 순서 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 높은 지수 한 묶음과 한 개 이상의 작은 후보가 필요하다. [../188-_monospace_cells/design.md](../188-_monospace_cells/design.md)와 [../87-_plain_rows/design.md](../87-_plain_rows/design.md)로 원래 글자를 자르지 않는 2행 이상 5열의 병합 없는 격자를 확인한다. 열·행별 모든 경계와 원래 선을 [../401-_printed_grid/design.md](../401-_printed_grid/design.md)에 전달해 전체 이중 테두리와 교차점을 확인한다.
2. 칸의 경계 안에 중심이 있는 글자를 원문 ID 길이와 사전순으로 정렬한다. 칸마다 수평 글자가 있어야 하며 첫 행은 모두 굵은 Timing parameter, Ownership, Value, Units, Description이고 단위는 모두 µs여야 한다. 모든 칸에 한 글자씩 인쇄된 문자가 있어야 한다. 머리행과 설명 이외의 본문 칸에서는 왼쪽 좌표가 증가하고 이웃 글자의 간격이 −0.6~5포인트여야 한다. 간격에 10억분의 1포인트의 오차를 허용한다. 글꼴의 자간과 지수 앞의 빈자리를 포함한 폭이다. [../14-_source_sequence/design.md](../14-_source_sequence/design.md)로 모든 행과 열을 차례대로 읽은 원문 순서를 확인한다.
3. 지수 외곽은 끝 행의 Value 칸 안에만 있고 글자가 그 칸 전체와 일치해야 한다. CT와 Requester and Responder 또는 RDT와 Responder의 조합에서 2 다음에 매개변수 이름과 Exponent가 있으며 Description에도 같은 지수 이름이 있어야 한다. [../51-_script_positions/design.md](../51-_script_positions/design.md)로 첫 글자 이후 모두 위첨자인지 확인한다.
4. 모든 하위 후보는 본문 Description 한 칸 안에서 왼쪽만 닿을 수 있다. 이 함수가 허용한 뒤에도 배경과 나머지 모든 선, 실제 원문에 대한 일반 확인이 필요하다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| timing-boxes | 높은 CTExponent 또는 RDTExponent와 설명 열의 2~3칸 후보 | 실제 지수와 코드 영역이 분리된 경우만 참 | 머리행·단위와 끝 행 설명, 겹치는 작은 후보의 열과 위치를 대조한다. |
| timing-boxes-hold | 다른 열·빈 칸·잘린 글자·여러 지수·잘못된 위첨자 | 거짓 | 여백·크기·원문 ID·위치와 이름을 바꿔 확인한다. |
| timing-grid-hold | 전체 테두리 누락·겹친 머리글, 읽는 순서가 바뀐 이름 | 거짓 | 실제 이중 테두리와 문자 순번, 왼쪽 위치를 하나씩 바꾼다. |
