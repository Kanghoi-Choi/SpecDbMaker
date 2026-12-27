# spec_parser.structure.base_boundaries.register_bits 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.base_boundaries.register_bits`
- 구현 위치: [../../../../../../../src/spec_parser/structure/base_boundaries.py](../../../../../../../src/spec_parser/structure/base_boundaries.py)
- 동작: 앞쪽 머리 뒤에 다음 쪽의 무제 필드와 단위 표가 이어지는지 대조한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다. 가시 쪽의 좌표와 거리는 포인트 단위다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 계약을 따른다.
- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md)의 `Element` 계약을 따른다.
- [../01-_register_lines/design.md](../01-_register_lines/design.md)에 따라 네 열을 이루는 다섯 세로선의 실제 두께와 중심을 계산한다.
- [../02-_register_rows/design.md](../02-_register_rows/design.md)에 따라 두 레지스터의 비트·읽기 유형·초기값·설명 및 단위값의 순서를 대조한다.

## 사용 조건과 보장

- 사용 전 조건: 호출자는 가시 범위·대상 종류와 닫힌 선, 같은 쪽 크기와 네 열 경계가 맞는지 확인한다.
- 정상 완료 시 보장: 두 표가 원문대로 한 레지스터를 이루면 참이다.
- 실패 시 보장: 판정할 소속·표제·비트·단위 또는 인쇄선이 어긋나면 거짓이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 근거가 부족하면 원래 자료와 지적을 유지한다.

## 호출 정의

```python
def register_bits(
    left: Element, right: Element, elements: list[Element], first: LayoutPage, last: LayoutPage,
    before: tuple[float, ...], after: tuple[float, ...],
) -> bool:
    ...
```

암묵적인 수신 객체는 없다. 매개변수는 선언 순서대로 사용하며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `left`
  - 타입: `Element`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 앞쪽의 번호 표제와 머리가 있는 본표다.
- `right`
  - 타입: `Element`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 다음 쪽 시작의 표제와 머리가 없는 본표다.
- `elements`
  - 타입: `list[Element]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 두 본표와 연결을 확인할 안표를 포함한 조립 중의 요소 목록이다.
- `first`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 앞쪽의 배치와 인쇄선이다.
- `last`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 이어지는 다음 쪽의 배치와 인쇄선이다.
- `before`
  - 타입: `tuple[float, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 앞쪽의 네 열을 이루는 검출 경계다.
- `after`
  - 타입: `tuple[float, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 다음 쪽의 네 열을 이루는 검출 경계다.

## 반환값

- 정확한 타입: `bool`
- 두 표가 원문대로 한 레지스터를 이루면 참이다.
- 판정할 소속·표제·비트·단위 또는 인쇄선이 어긋나면 거짓이다.

## 상태·외부 변화

입력과 하위 객체를 변경하지 않는다. 호출별 지역 자료만 사용하고 외부에 저장하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../01-_register_lines/design.md](../01-_register_lines/design.md) | 네 열을 이루는 다섯 세로선의 실제 두께와 중심을 계산한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../01-_register_lines/design.md](../01-_register_lines/design.md) | 네 열을 이루는 다섯 세로선의 실제 두께와 중심을 계산한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |
| [../02-_register_rows/design.md](../02-_register_rows/design.md) | 두 레지스터의 비트·읽기 유형·초기값·설명 및 단위값의 순서를 대조한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../02-_register_rows/design.md](../02-_register_rows/design.md) | 두 레지스터의 비트·읽기 유형·초기값·설명 및 단위값의 순서를 대조한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |

## 상세 동작

1. 둘째 쪽의 마지막 설명에서 단 하나의 단위 표를 찾는다. 모두 같은 절의 확정된 본문 표여야 한다.
2. 양쪽의 한 줄 머리와 무제 본문, 두 열의 안표 6행을 구분한다. 겹치거나 빠진 칸이나 다른 쪽의 근거가 없어야 한다.
3. 앞쪽 밑변에서 위로 5, 다음 쪽 윗변에서 아래로 5인 위치의 실제 세로선 중심이 각각 0.025 미만 차이로 대응해야 한다. 필드와 단위의 문구를 대조한다.
   - 양쪽 중심의 최대 차이도 10⁻⁹ 이내의 연산 오차를 고려해 경계값을 제외한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| register-bits-01 정상 | CMBSWTP 또는 CMBEBS의 제목이 없는 마지막 단위 필드 | 앞의 비트와 이어진다. | 일곱 경계의 실제 세로선, 필드 및 값 표와 다음 독립 레지스터를 대조한다. |
| register-bits-02 경계·실패 | 단위 표 누락이나 이웃 레지스터의 안표가 붙은 반례 | 거짓이다. | 다른 표제·행·절·사용 유형과 참조를 확인한다. |
