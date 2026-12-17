# _capsule_bounds 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._capsule_bounds`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 한 캡션에 속한 한두 개의 캡슐 도해와 치수선을 한 영역으로 묶는다.
- 호출 형태: 모듈 내부 일반 함수
- 실행 형태: 동기 일반 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 쪽에서의 좌표와 영역 크기 계약을 따른다.
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 선의 방향과 범위 계약을 따른다.
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 문자의 번호·영역·방향·크기와 글꼴 계약을 따른다.
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 줄의 글자 크기·본문·방향과 위치 계약을 따른다.
- [../96-_dimension_span/design.md](../96-_dimension_span/design.md)의 아래 치수선과 도해 폭 대조 계약을 따른다.
- [../101-_capsule_labels/design.md](../101-_capsule_labels/design.md)의 눈금·대기열·크기 표기 대조 계약을 따른다.
- [../100-_offset_pointer/design.md](../100-_offset_pointer/design.md)의 두 묶음 사이 화살표와 식 대조 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 캡션 아래에서 원문으로 확인된 선 도형들과 주위 문자를 모은다.
- 정상 완료 시 보장: 한 그림을 완전히 확인한 경우에만 문자와 선의 전체 외곽을 반환한다.
- 실패 시 보장: 입력을 수정하지 않는다. 계약 위반 등 예기치 않은 예외는 호출자에게 전달한다.
- 호출자 책임: 다른 표와 그림·절 제목의 간섭을 확인하고 최초 영역과 선을 근거로 남긴다.

## 호출 정의

```python
def _capsule_bounds(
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

반환형은 `Box | None`이다. 불확실하면 None이다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | 쪽에서의 좌표와 영역 크기 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | 선의 방향과 범위 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | 문자의 번호·영역·방향·크기와 글꼴 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | 줄의 글자 크기·본문·방향과 위치 | 계약·선언 | 구현 착수 전 |
| [../96-_dimension_span/design.md](../96-_dimension_span/design.md) | 아래 치수선과 도해 폭 대조 | 계약·선언 | 구현 착수 전 |
| [../96-_dimension_span/design.md](../96-_dimension_span/design.md) | 호출 결과 대조 | 구현 완료·개별 검증 통과 | 연결 검증 전 |
| [../101-_capsule_labels/design.md](../101-_capsule_labels/design.md) | 눈금·대기열·크기 표기 대조 | 계약·선언 | 구현 착수 전 |
| [../101-_capsule_labels/design.md](../101-_capsule_labels/design.md) | 호출 결과 대조 | 구현 완료·개별 검증 통과 | 연결 검증 전 |
| [../100-_offset_pointer/design.md](../100-_offset_pointer/design.md) | 두 묶음 사이 화살표와 식 대조 | 계약·선언 | 구현 착수 전 |
| [../100-_offset_pointer/design.md](../100-_offset_pointer/design.md) | 호출 결과 대조 | 구현 완료·개별 검증 통과 | 연결 검증 전 |

## 상세 동작

1. 한 줄의 번호 캡션에서 Command 또는 Response Capsule 및 선택적인 Format을 확인한다. Data and SGL Locations within a Command Capsule은 두 묶음이다. 각각 블록과 치수선이 한 쌍씩이어야 한다.
2. 첫 치수선 아래에서 그 높이의 1.5배 미만까지를 첫 그림으로 확인한다. 단일 그림에는 그 이후 문자가 없어야 한다.
3. 이중 그림에서 양쪽 블록 왼쪽 위치 차이가 0.1배 이내이며 아래 그림 위쪽에 화살표 위치 식이 있어야 한다. 식과 화살표, 다음 눈금도 각각 확인한다.
4. 문자와 모든 영역의 좌우 끝 및 문자 위아래를 모은다. 캡션 좌우가 외곽 안이고 아래 간격은 양수이며 글자 크기의 3배 이하여야 한다. 가로 위치 차이와 간격에 실수 오차 10⁻⁹포인트를 허용한다. 캡션 아래에서 범위에 닿는 다른 선이 있으면 보류한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| capsule | 단일 두 종류와 이중 도해, 빠진 화살표나 별도 선과 간섭 | 모든 부분이 일치해야 한 범위로 반환한다. | Base 33·94·95·97쪽 다섯 그림과 캡션·눈금·문자·선·그림 경계 및 인접 요소를 대조한다. |
