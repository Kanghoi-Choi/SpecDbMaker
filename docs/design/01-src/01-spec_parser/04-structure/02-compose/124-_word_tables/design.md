# _word_tables 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._word_tables`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 추출 중 한 경계로 묶인 바이트 표와 두 바이트 값 표를 분리한다.
- 호출 형태: 모듈 내부 일반 함수
- 실행 형태: 동기 일반 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 쪽에서의 좌표와 영역 크기 계약을 따른다.
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 문자의 번호·영역·방향·크기와 글꼴 계약을 따른다.
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 선의 방향과 범위 계약을 따른다.
- [../87-_plain_rows/design.md](../87-_plain_rows/design.md)의 병합 없는 단위 격자 확인 계약을 따른다.
- [../88-_bit_border/design.md](../88-_bit_border/design.md)의 대상 행 이외의 변과 내부 구분선 대조 계약을 따른다.
- [../121-_right_frame/design.md](../121-_right_frame/design.md)의 각 표의 오른쪽 두 선 확인 계약을 따른다.
- [../122-_word_labels/design.md](../122-_word_labels/design.md)의 두 바이트 범위와 값 표 대조 계약을 따른다.
- [../123-_word_margins/design.md](../123-_word_margins/design.md)의 머리 칸과 우측 여백 확인 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 같은 쪽에 확인된 표 후보 하나를 받는다.
- 정상 완료 시 보장: 보정한 바깥 표와 안쪽 표를 순서대로 반환한다. 하나라도 불확실하면 빈 사전이다.
- 실패 시 보장: 입력을 수정하지 않는다. 계약 위반 등 예기치 않은 예외는 호출자에게 전달한다.
- 호출자 책임: 다른 영역과 겹치지 않을 때만 바꿔 쓰고 최초 추출 근거를 보존한다.

## 호출 정의

```python
def _word_tables(
    box: Box, cells: tuple[Box | None, ...], chars: tuple[Char, ...], edges: tuple[Edge, ...],
) -> dict[Box, tuple[Box, ...]]:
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
  - 의미: 한 후보에 들어온 모든 칸
  - 제약: 첫 격자 검사 전의 추출 좌표다.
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

바깥 표와 안쪽 표 순으로 각 영역과 단위 칸 전체를 담은 dict[Box, tuple[Box, ...]]이다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | 쪽에서의 좌표와 영역 크기 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | 문자의 번호·영역·방향·크기와 글꼴 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | 선의 방향과 범위 | 계약·선언 | 구현 착수 전 |
| [../87-_plain_rows/design.md](../87-_plain_rows/design.md) | 병합 없는 단위 격자 확인 | 계약·선언 | 구현 착수 전 |
| [../87-_plain_rows/design.md](../87-_plain_rows/design.md) | 호출 결과 대조 | 구현 완료·개별 검증 통과 | 연결 검증 전 |
| [../88-_bit_border/design.md](../88-_bit_border/design.md) | 대상 행 이외의 변과 내부 구분선 대조 | 계약·선언 | 구현 착수 전 |
| [../88-_bit_border/design.md](../88-_bit_border/design.md) | 호출 결과 대조 | 구현 완료·개별 검증 통과 | 연결 검증 전 |
| [../121-_right_frame/design.md](../121-_right_frame/design.md) | 각 표의 오른쪽 두 선 확인 | 계약·선언 | 구현 착수 전 |
| [../121-_right_frame/design.md](../121-_right_frame/design.md) | 호출 결과 대조 | 구현 완료·개별 검증 통과 | 연결 검증 전 |
| [../122-_word_labels/design.md](../122-_word_labels/design.md) | 두 바이트 범위와 값 표 대조 | 계약·선언 | 구현 착수 전 |
| [../122-_word_labels/design.md](../122-_word_labels/design.md) | 호출 결과 대조 | 구현 완료·개별 검증 통과 | 연결 검증 전 |
| [../123-_word_margins/design.md](../123-_word_margins/design.md) | 머리 칸과 우측 여백 확인 | 계약·선언 | 구현 착수 전 |
| [../123-_word_margins/design.md](../123-_word_margins/design.md) | 호출 결과 대조 | 구현 완료·개별 검증 통과 | 연결 검증 전 |

## 상세 동작

1. 16칸 이상이고 누락 칸이 없으며 머리행이 두 칸이어야 한다. 설명 열의 시작보다 오른쪽에서 시작하는 10칸과 나머지를 나누어 각각 완전한 두 열인지 확인한다.
2. 안쪽 표는 외부 설명 칸의 왼쪽에서 5~6포인트, 위에서 3포인트를 넘어 시작한다. 아래 경계는 1포인트 이내로 일치하고 바깥 행을 넘어가지 않는다. 이 조건에 맞는 행이 하나여야 한다.
3. 안팎 표의 오른쪽 선을 찾고 두 중심 차이가 5~6포인트이면 각 표의 오른쪽 칸만 그 표의 새 경계로 수정한 후보를 만든다.
4. 바깥 제목과 여백, 두 바이트 범위와 안쪽 값 표를 대조한다. 안쪽 표를 담은 설명 칸을 제외한 바깥 각 칸의 변을 확인한다. 모두 맞을 때만 두 격자를 반환한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| word-grid | 경계를 하나로 인식한 두 격자와 일반 표·비트 표 | 근거가 모두 갖춰진 바이트 표와 값 표만 분리한다. | Base 243~244쪽의 문자와 부모·자식 영역을 대조하고 7종의 원문 표 후보와 비교한다. |
