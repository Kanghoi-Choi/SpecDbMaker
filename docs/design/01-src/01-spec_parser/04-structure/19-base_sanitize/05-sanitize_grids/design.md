# spec_parser.structure.base_sanitize.sanitize_grids 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.base_sanitize.sanitize_grids`
- 구현 위치: [../../../../../../../src/spec_parser/structure/base_sanitize.py](../../../../../../../src/spec_parser/structure/base_sanitize.py)
- 동작: 표제를 반복하기 전후의 세 쪽에서 일치하는 인쇄 격자를 구한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다. 가시 쪽의 좌표와 거리는 포인트 단위다.

## 참조 계약

- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 계약을 따른다.
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 계약을 따른다.
- [../01-_status_chars/design.md](../01-_status_chars/design.md)에 따라 표제 없는 한 행의 인쇄 범위와 원문 문자 순서를 대조한다.
- [../02-_status_shape/design.md](../02-_status_shape/design.md)에 따라 세 쪽의 바이트·비트·상태값 격자와 위아래 설명 칸을 대조한다.
- [../04-_status_columns/design.md](../04-_status_columns/design.md)에 따라 각 쪽의 바이트·비트·상태값 및 설명 순서를 확인한다.
- [../../16-base_tables/24-framed_tables/design.md](../../16-base_tables/24-framed_tables/design.md)에 따라 같은 외곽선에서 이어지는 행을 모아 안쪽 격자와 바깥 격자를 분리한다.
- [../../16-base_tables/25-framed_chars/design.md](../../16-base_tables/25-framed_chars/design.md)에 따라 표제와 인쇄 본체의 수평 원문과 쪽 내 문자 ID 순서를 대조한다.
- [../../16-base_tables/26-framed_values/design.md](../../16-base_tables/26-framed_values/design.md)에 따라 안쪽 원문까지 포함해 각 격자의 행·열 순서로 칸별 문자열을 대조한다.

## 사용 조건과 보장

- 사용 전 조건: 같은 원문에서 얻은 자료를 원래 순서와 좌표로 전달한다.
- 정상 완료 시 보장: 세 쪽의 인쇄 격자를 바깥부터 계층 순서로 돌려준다.
- 실패 시 보장: 세 쪽을 함께 확정할 수 없으면 빈 튜플이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 근거가 부족하면 원래 자료와 지적을 유지한다.

## 호출 정의

```python
def sanitize_grids(
    first: LayoutPage, middle: LayoutPage, last: LayoutPage, excluded: set[str],
) -> tuple[tuple[TableCandidate, ...], ...]:
    ...
```

암묵적인 수신 객체는 없다. 매개변수는 선언 순서대로 사용하며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `first`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: SPROG가 마지막에 있는 쪽이다.
- `middle`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 표제·반복 머리 없는 단일 SSTAT 후보 쪽이다.
- `last`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 같은 표제를 반복하고 다음 바이트가 나오는 쪽이다.
- `excluded`
  - 타입: `set[str]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 대상에서 빠질 원문 문자 ID 집합이다.

## 반환값

- 정확한 타입: `tuple[tuple[TableCandidate, ...], ...]`
- 세 쪽의 인쇄 격자를 바깥부터 계층 순서로 돌려준다.
- 세 쪽을 함께 확정할 수 없으면 빈 튜플이다.

## 상태·외부 변화

입력과 하위 객체를 변경하지 않는다. 호출별 지역 자료만 사용하고 외부에 저장하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../01-_status_chars/design.md](../01-_status_chars/design.md) | 표제 없는 한 행의 인쇄 범위와 원문 문자 순서를 대조한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../01-_status_chars/design.md](../01-_status_chars/design.md) | 표제 없는 한 행의 인쇄 범위와 원문 문자 순서를 대조한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |
| [../02-_status_shape/design.md](../02-_status_shape/design.md) | 세 쪽의 바이트·비트·상태값 격자와 위아래 설명 칸을 대조한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../02-_status_shape/design.md](../02-_status_shape/design.md) | 세 쪽의 바이트·비트·상태값 격자와 위아래 설명 칸을 대조한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |
| [../04-_status_columns/design.md](../04-_status_columns/design.md) | 각 쪽의 바이트·비트·상태값 및 설명 순서를 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../04-_status_columns/design.md](../04-_status_columns/design.md) | 각 쪽의 바이트·비트·상태값 및 설명 순서를 확인한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |
| [../../16-base_tables/24-framed_tables/design.md](../../16-base_tables/24-framed_tables/design.md) | 같은 외곽선에서 이어지는 행을 모아 안쪽 격자와 바깥 격자를 분리한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../16-base_tables/24-framed_tables/design.md](../../16-base_tables/24-framed_tables/design.md) | 같은 외곽선에서 이어지는 행을 모아 안쪽 격자와 바깥 격자를 분리한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../16-base_tables/25-framed_chars/design.md](../../16-base_tables/25-framed_chars/design.md) | 표제와 인쇄 본체의 수평 원문과 쪽 내 문자 ID 순서를 대조한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../16-base_tables/25-framed_chars/design.md](../../16-base_tables/25-framed_chars/design.md) | 표제와 인쇄 본체의 수평 원문과 쪽 내 문자 ID 순서를 대조한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../16-base_tables/26-framed_values/design.md](../../16-base_tables/26-framed_values/design.md) | 안쪽 원문까지 포함해 각 격자의 행·열 순서로 칸별 문자열을 대조한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../16-base_tables/26-framed_values/design.md](../../16-base_tables/26-framed_values/design.md) | 안쪽 원문까지 포함해 각 격자의 행·열 순서로 칸별 문자열을 대조한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 연속한 같은 크기 세 쪽과 표 후보의 칸 수를 확인한다. 앞뒤 원문 표제가 같은 번호의 Sanitize Status Log Page여야 한다.
2. 검출된 첫 쪽 마지막 표와 다음 두 쪽의 본체 영역에서 인쇄 격자를 구한다. 기존 후보 영역과 각 면의 차이가 1.3포인트 이내여야 하고 첫 쪽의 앞선 표와 겹치지 않아야 한다.
3. 두 표제와 그 사이 표제 없는 한 행의 문자를 대조한다. 각 격자가 그 안의 모든 문자와 행 우선 순서로 일치할 때만 세 쪽의 바이트·비트·상태값을 비교한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| sanitize-grids-01 정상 | 03:02를 비트·상태값으로 나누는 세 쪽 | 쪽별 바깥 격자와 해당 안표만 돌려준다. | 원래 앞 표와 직접 글자 및 자식 문자 순서를 확인한다. |
| sanitize-grids-02 경계·실패 | 문단 형태의 비트, 표제 번호 변경·중간 쪽 누락 | 빈 튜플이다. | 구판과 인접한 다른 표로 대조한다. |
