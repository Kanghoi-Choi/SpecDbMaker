# spec_parser.structure.base_identify.controller_grids 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.base_identify.controller_grids`
- 구현 위치: [../../../../../../../src/spec_parser/structure/base_identify.py](../../../../../../../src/spec_parser/structure/base_identify.py)
- 동작: Identify Controller의 겹친 격자를 필드와 원문 근거에 따라 분리한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다. 가시 쪽의 좌표와 거리는 포인트 단위다.

## 참조 계약

- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 계약을 따른다.
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 계약을 따른다.
- [../01-_controller_shape/design.md](../01-_controller_shape/design.md)에 따라 원래 검출한 격자와 인쇄선에서 구한 바깥 표·안표의 개수와 위치를 대조한다.
- [../02-controller_area/design.md](../02-controller_area/design.md)에 따라 바깥 다섯 열을 유지하면서 안표 끝까지 글자를 담는 영역을 구한다.
- [../03-_controller_hosts/design.md](../03-_controller_hosts/design.md)에 따라 바깥 설명과 그 안의 비트·값 표가 한 칸에만 속하는지 대조한다.
- [../05-_controller_columns/design.md](../05-_controller_columns/design.md)에 따라 머리와 뒤따르는 바이트·비트·값 열을 원문 순서로 확인한다.
- [../../16-base_tables/24-framed_tables/design.md](../../16-base_tables/24-framed_tables/design.md)에 따라 같은 외곽선에서 이어지는 행을 모아 안쪽 격자와 바깥 격자를 분리한다.
- [../../16-base_tables/25-framed_chars/design.md](../../16-base_tables/25-framed_chars/design.md)에 따라 표제와 인쇄 본체의 수평 원문과 쪽 내 문자 ID 순서를 대조한다.
- [../../16-base_tables/26-framed_values/design.md](../../16-base_tables/26-framed_values/design.md)에 따라 안쪽 원문까지 포함해 각 격자의 행·열 순서로 칸별 문자열을 대조한다.

## 사용 조건과 보장

- 사용 전 조건: 같은 원문에서 얻은 자료를 원래 순서와 좌표로 전달한다.
- 정상 완료 시 보장: 인쇄 외곽선을 유지한 본표와 안표를 순서대로 반환한다.
- 실패 시 보장: 배치나 문자 단서가 모자라면 빈 튜플을 반환한다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 근거가 부족하면 원래 자료와 지적을 유지한다.

## 호출 정의

```python
def controller_grids(page: LayoutPage, excluded: set[str]) -> tuple[TableCandidate, ...]:
    ...
```

암묵적인 수신 객체는 없다. 매개변수는 선언 순서대로 사용하며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 원문 선과 번호 표제를 가진 쪽이다.
- `excluded`
  - 타입: `set[str]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 표 안에 있어서는 안 되는 문자 ID다.

## 반환값

- 정확한 타입: `tuple[TableCandidate, ...]`
- 인쇄 외곽선을 유지한 본표와 안표를 순서대로 반환한다.
- 배치나 문자 단서가 모자라면 빈 튜플을 반환한다.

## 상태·외부 변화

입력과 하위 객체를 변경하지 않는다. 호출별 지역 자료만 사용하고 외부에 저장하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../01-_controller_shape/design.md](../01-_controller_shape/design.md) | 원래 검출한 격자와 인쇄선에서 구한 바깥 표·안표의 개수와 위치를 대조한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../01-_controller_shape/design.md](../01-_controller_shape/design.md) | 원래 검출한 격자와 인쇄선에서 구한 바깥 표·안표의 개수와 위치를 대조한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |
| [../02-controller_area/design.md](../02-controller_area/design.md) | 바깥 다섯 열을 유지하면서 안표 끝까지 글자를 담는 영역을 구한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../02-controller_area/design.md](../02-controller_area/design.md) | 바깥 다섯 열을 유지하면서 안표 끝까지 글자를 담는 영역을 구한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |
| [../03-_controller_hosts/design.md](../03-_controller_hosts/design.md) | 바깥 설명과 그 안의 비트·값 표가 한 칸에만 속하는지 대조한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../03-_controller_hosts/design.md](../03-_controller_hosts/design.md) | 바깥 설명과 그 안의 비트·값 표가 한 칸에만 속하는지 대조한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |
| [../05-_controller_columns/design.md](../05-_controller_columns/design.md) | 머리와 뒤따르는 바이트·비트·값 열을 원문 순서로 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../05-_controller_columns/design.md](../05-_controller_columns/design.md) | 머리와 뒤따르는 바이트·비트·값 열을 원문 순서로 확인한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |
| [../../16-base_tables/24-framed_tables/design.md](../../16-base_tables/24-framed_tables/design.md) | 같은 외곽선에서 이어지는 행을 모아 안쪽 격자와 바깥 격자를 분리한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../16-base_tables/24-framed_tables/design.md](../../16-base_tables/24-framed_tables/design.md) | 같은 외곽선에서 이어지는 행을 모아 안쪽 격자와 바깥 격자를 분리한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../16-base_tables/25-framed_chars/design.md](../../16-base_tables/25-framed_chars/design.md) | 표제와 인쇄 본체의 수평 원문과 쪽 내 문자 ID 순서를 대조한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../16-base_tables/25-framed_chars/design.md](../../16-base_tables/25-framed_chars/design.md) | 표제와 인쇄 본체의 수평 원문과 쪽 내 문자 ID 순서를 대조한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../16-base_tables/26-framed_values/design.md](../../16-base_tables/26-framed_values/design.md) | 안쪽 원문까지 포함해 각 격자의 행·열 순서로 칸별 문자열을 대조한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../16-base_tables/26-framed_values/design.md](../../16-base_tables/26-framed_values/design.md) | 안쪽 원문까지 포함해 각 격자의 행·열 순서로 칸별 문자열을 대조한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 실패하지 않았고 이미지가 없으며 검출 격자 조합과 Identify Controller 번호 표제 하나가 맞는 쪽만 본다.
2. 인쇄선에서 얻은 격자를 위에서 아래로 정렬하여 원래 검출 범위와 각 단계 소속을 대조한다.
3. 설명 칸의 배정 영역에서 원문 전부를 ID 순으로 수집한 뒤 각 격자 안에서 행 순서로 재결합한다.
4. 비트·값 열과 각 머리, 다음 바이트를 대조한다. 각 안표에서 첫 번호 이외의 빈 칸은 허용하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| controller-grids-01 정상 | 오른쪽 선에 걸친 속성 표, 별도 값 표 | 각각 원래 인쇄 범위로 분리한다. | 바깥 영역의 원문 글자와 하위 표의 포함 관계를 확인한다. |
| controller-grids-02 경계·실패 | 다른 이름의 표제나 제외 문자 | 빈 결과 | 쪽을 그대로 두는지 확인한다. |
