# _byte_cells 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._byte_cells`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 두 열의 단위 셀마다 원문 순서·서체·문자 위치와 네 변을 확인한다.
- 호출 형태: 모듈 내부 일반 함수
- 실행 형태: 동기 일반 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 쪽에서의 좌표와 영역 크기 계약을 따른다.
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 문자의 번호·영역·방향·크기와 글꼴 계약을 따른다.
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 선의 방향과 범위 계약을 따른다.
- [../88-_bit_border/design.md](../88-_bit_border/design.md)의 단위 셀의 네 변과 내부 선 검사 계약을 따른다.
- [../14-_source_sequence/design.md](../14-_source_sequence/design.md)의 같은 쪽 연속 문자 번호 확인 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 문자 중심이 표에 있는 모든 문자를 경계까지 전달한다.
- 정상 완료 시 보장: 모든 칸의 원문을 한 번씩 읽을 수 있는 수평 표만 반환한다.
- 실패 시 보장: 입력을 수정하지 않는다. 계약 위반 등 예기치 않은 예외는 호출자에게 전달한다.
- 호출자 책임: 첫 열 숫자의 범위와 머리행의 의미는 따로 확인한다.

## 호출 정의

```python
def _byte_cells(
    rows: tuple[tuple[Box, ...], ...], chars: tuple[Char, ...], edges: tuple[Edge, ...],
) -> tuple[tuple[str, str], ...]:
    ...
```

## 매개변수

### 필수 매개변수

- `rows`
  - 타입: `tuple[tuple[Box, ...], ...]`
  - 전달 방식: 위치 또는 이름
  - 의미: 표의 행렬
  - 제약: 빈 입력이거나 단위 셀로 완성된 행렬이다.
- `chars`
  - 타입: `tuple[Char, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미: 원문 문자
  - 제약: 같은 쪽의 영역 안에서 수평 문자를 원문 읽기 순서대로 확인할 수 있어야 한다.
- `edges`
  - 타입: `tuple[Edge, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미: 쪽의 원래 선들
  - 제약: 해당 쪽 좌표로 추출한 선이다.

## 반환값

위에서 아래로 두 칸을 짝지은 `tuple[tuple[str, str], ...]`이다. 근거가 부족하면 빈 튜플이다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | 쪽에서의 좌표와 영역 크기 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | 문자의 번호·영역·방향·크기와 글꼴 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | 선의 방향과 범위 | 계약·선언 | 구현 착수 전 |
| [../88-_bit_border/design.md](../88-_bit_border/design.md) | 단위 셀의 네 변과 내부 선 검사 | 계약·선언 | 구현 착수 전 |
| [../88-_bit_border/design.md](../88-_bit_border/design.md) | 호출 결과 대조 | 구현 완료·개별 검증 통과 | 연결 검증 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 같은 쪽 연속 문자 번호 확인 | 계약·선언 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 호출 결과 대조 | 구현 완료·개별 검증 통과 | 연결 검증 전 |

## 상세 동작

1. 각 행이 두 칸인 세 행 이상 행렬을 확인한다. 각 칸의 안쪽에 중심이 있는 글자를 순서대로 모아 양끝 공백을 정리한다.
2. 모든 셀에서 수평인 원문과 닫힌 네 변을 확인한다. 첫 행에서만 머리 칸의 음영을 허용한다. 공백만 있거나 머리행에 공백이 아닌 보통체가 있으면 보류한다.
3. 첫 행부터 왼쪽과 오른쪽을 이어 읽은 문자의 총수가 입력과 일치하며 같은 쪽의 문자 번호가 연속이어야 한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| byte-cells | 경계 위 글자, 방향 혼합, 보통체 머리, 사이 글자 빠짐과 완전한 두 열 | 온전히 읽히는 두 열만 반환한다. | 원문 7개 표와 문자·방향·경계 반례를 대조한다. |
