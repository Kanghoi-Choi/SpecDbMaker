# _capsule_blocks 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._capsule_blocks`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 캡슐 각 구간에서 대기열과 데이터·미정 영역의 이름을 대조한다.
- 호출 형태: 모듈 내부 일반 함수
- 실행 형태: 동기 일반 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 쪽에서의 좌표와 영역 크기 계약을 따른다.
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 선의 방향과 범위 계약을 따른다.
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 문자의 번호·영역·방향·크기와 글꼴 계약을 따른다.
- [../98-_panel_sides/design.md](../98-_panel_sides/design.md)의 도해 블록의 각 경계 확인 계약을 따른다.
- [../14-_source_sequence/design.md](../14-_source_sequence/design.md)의 같은 쪽 연속 문자 번호 확인 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 치수선 아래위와 겹치지 않게 블록과 눈금 문자를 구분했다.
- 정상 완료 시 보장: 경계 양쪽 이름의 순서와 문자 범위가 일치한 경우만 참이다.
- 실패 시 보장: 입력을 수정하지 않는다. 계약 위반 등 예기치 않은 예외는 호출자에게 전달한다.
- 호출자 책임: 눈금과 치수선 아래 표기도 확인한다.

## 호출 정의

```python
def _capsule_blocks(
    panel: Box, edges: tuple[Edge, ...], body: tuple[Char, ...], ticks: tuple[Char, ...], mode: str, size: float,
) -> bool:
    ...
```

## 매개변수

### 필수 매개변수

- `panel`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름
  - 의미: 캡슐 블록의 전체 영역
  - 제약: 두 번째 묶음의 위쪽 화살표는 포함하고 치수선은 제외한다.
- `edges`
  - 타입: `tuple[Edge, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미: 쪽의 원래 선들
  - 제약: 해당 쪽 좌표로 추출한 선이다.
- `body`
  - 타입: `tuple[Char, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미: 블록 안의 글자
  - 제약: 방향과 서체가 확인된 원문이다.
- `ticks`
  - 타입: `tuple[Char, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미: 캡슐 눈금
  - 제약: 왼쪽부터 정렬한 바이트 표시다.
- `mode`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름
  - 의미: 캡슐 종류
  - 제약: Command 또는 Response다.
- `size`
  - 타입: `float`
  - 전달 방식: 위치 또는 이름
  - 의미: 치수선 전체 높이
  - 제약: 양수이며 원문 포인트 단위다.

## 반환값

반환형은 `bool`이다. 단위 구간의 경계와 이름이 불분명하면 False다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | 쪽에서의 좌표와 영역 크기 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | 선의 방향과 범위 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | 문자의 번호·영역·방향·크기와 글꼴 | 계약·선언 | 구현 착수 전 |
| [../98-_panel_sides/design.md](../98-_panel_sides/design.md) | 도해 블록의 각 경계 확인 | 계약·선언 | 구현 착수 전 |
| [../98-_panel_sides/design.md](../98-_panel_sides/design.md) | 호출 결과 대조 | 구현 완료·개별 검증 통과 | 연결 검증 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 같은 쪽 연속 문자 번호 확인 | 계약·선언 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 호출 결과 대조 | 구현 완료·개별 검증 통과 | 연결 검증 전 |

## 상세 동작

1. 구간이 두 개이면 눈금은 15자, 나머지는 20자다. 첫 구간 오른쪽과 둘째 구간 왼쪽은 눈금 여덟 번째와 아홉 번째 문자 사이에 있어야 한다.
2. 문자 중심으로 각 구간에 배정하고 쪽의 문자 번호 순서로 정렬한다. 각 구간 안에서 문자 번호가 이어지고 모든 문자 수와 문자열 길이 합이 일치해야 한다.
3. 첫 구간은 Command의 Submission 또는 Response의 Completion 뒤에 Queue Entry가 오는 이름이다. 두 구간이면 뒤쪽은 명령의 Data or SGLs 또는 응답의 Data에 조건 표기가 붙는다.
4. 세 구간과 네 구간은 Command이며 마지막은 Undefined다. 높이가 치수선 높이의 5배 미만인 세 구간은 추가 SGL 표기, 6배가 넘는 네 구간은 ICDOFF 조건부 미정 표기와 조건부 Data가 순서대로 있어야 한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| capsule-parts | 영역 순서, 대기열 명칭과 내부 문자 끊김 | 종류별 구간 순서와 원문이 맞아야 한다. | 구간 누락·이동과 비슷한 다른 표기를 대조한다. |
