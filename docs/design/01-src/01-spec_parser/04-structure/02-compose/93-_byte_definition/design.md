# _byte_definition 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._byte_definition`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 별도 형제 표가 한 바이트의 모든 비트 또는 값을 설명하는지 확인한다.
- 호출 형태: 모듈 내부 일반 함수
- 실행 형태: 동기 일반 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 쪽에서의 좌표와 영역 크기 계약을 따른다.
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 문자의 번호·영역·방향·크기와 글꼴 계약을 따른다.
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 선의 방향과 범위 계약을 따른다.
- [../87-_plain_rows/design.md](../87-_plain_rows/design.md)의 기존 내부 표의 격자 대조 계약을 따른다.
- [../90-_bit_labels/design.md](../90-_bit_labels/design.md)의 비트가 7부터 0까지 이어지는지 확인 계약을 따른다.
- [../89-_byte_cells/design.md](../89-_byte_cells/design.md)의 원문과 두 열의 경계·문자·머리행 대조 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 다른 설명 칸에 속하는 별도 표 후보 하나를 검사한다.
- 정상 완료 시 보장: 기존의 표도 칸과 의미가 확인될 때만 새 비트 표와 함께 둔다.
- 실패 시 보장: 입력을 수정하지 않는다. 계약 위반 등 예기치 않은 예외는 호출자에게 전달한다.
- 호출자 책임: 별도 표마다 부모 칸을 유일하게 정할 수 있는지 확인한다.

## 호출 정의

```python
def _byte_definition(
    box: Box, cells: tuple[Box | None, ...], chars: tuple[Char, ...], edges: tuple[Edge, ...],
) -> bool:
    ...
```

## 매개변수

### 필수 매개변수

- `box`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름
  - 의미: 확인할 표의 외곽
  - 제약: 폭과 높이가 양수다.
- `cells`
  - 타입: `tuple[Box | None, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미: 대상 표의 셀 범위
  - 제약: 실측 보정 뒤의 쪽 좌표다. 빈 칸 후보는 None이다.
- `chars`
  - 타입: `tuple[Char, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미: 쪽의 원문 문자
  - 제약: 제목과 제외한 문자를 뺀 같은 쪽의 원문이다.
- `edges`
  - 타입: `tuple[Edge, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미: 쪽의 원래 선들
  - 제약: 해당 쪽 좌표로 추출한 선이다.

## 반환값

반환형은 `bool`이다. 다른 종류의 표나 불분명한 후보는 False다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | 쪽에서의 좌표와 영역 크기 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | 문자의 번호·영역·방향·크기와 글꼴 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | 선의 방향과 범위 | 계약·선언 | 구현 착수 전 |
| [../87-_plain_rows/design.md](../87-_plain_rows/design.md) | 기존 내부 표의 격자 대조 | 계약·선언 | 구현 착수 전 |
| [../87-_plain_rows/design.md](../87-_plain_rows/design.md) | 호출 결과 대조 | 구현 완료·개별 검증 통과 | 연결 검증 전 |
| [../90-_bit_labels/design.md](../90-_bit_labels/design.md) | 비트가 7부터 0까지 이어지는지 확인 | 계약·선언 | 구현 착수 전 |
| [../90-_bit_labels/design.md](../90-_bit_labels/design.md) | 호출 결과 대조 | 구현 완료·개별 검증 통과 | 연결 검증 전 |
| [../89-_byte_cells/design.md](../89-_byte_cells/design.md) | 원문과 두 열의 경계·문자·머리행 대조 | 계약·선언 | 구현 착수 전 |
| [../89-_byte_cells/design.md](../89-_byte_cells/design.md) | 호출 결과 대조 | 구현 완료·개별 검증 통과 | 연결 검증 전 |

## 상세 동작

1. 누락이 없고 칸이 모두 단위 셀인 3행 이상 2열 표인지 확인한다. 원문 범위에 중심이 있는 문자를 경계까지 모은다.
2. 한 바이트의 비트 7부터 0까지를 설명하는 표이면 참이다. 아니면 같은 기준으로 원문 대응과 네 변이 확인된 Value와 Definition 두 열을 찾는다.
3. 첫 열은 0~255 숫자 또는 작은 값과 큰 값을 공백·to·공백으로 이은 범위다. 앞자리 불필요한 0은 허용하지 않는다. 첫 행의 시작은 0이며 바로 전 마지막보다 1 큰 값이 다음 행에서 시작해 255로 끝나야 한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| byte-neighbor | 기존 Bits 표, 0~255의 Value 표, 누락·겹침, 다른 표 | 한 바이트 전체를 설명하는 표만 채택한다. | MI 132~133쪽 기존 세 표와 같은 칸에 추가한 임시 표를 대조한다. |
