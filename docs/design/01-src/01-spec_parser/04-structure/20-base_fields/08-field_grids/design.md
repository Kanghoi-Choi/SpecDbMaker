# spec_parser.structure.base_fields.field_grids 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.base_fields.field_grids`
- 구현 위치: [../../../../../../../src/spec_parser/structure/base_fields.py](../../../../../../../src/spec_parser/structure/base_fields.py)
- 동작: 이전 쪽의 설명이 이어지는 세 열·다섯 열 격자와 머리 없는 두 형식을 구분한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다. 가시 쪽의 좌표와 거리는 포인트 단위다.

## 참조 계약

- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 계약을 따른다.
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 계약을 따른다.
- [../01-_field_shapes/design.md](../01-_field_shapes/design.md)에 따라 검출 격자와 인쇄 칸의 수, 외곽과 직접 포함 관계를 대조한다.
- [../02-_field_body/design.md](../02-_field_body/design.md)에 따라 한 행으로 쪽을 채운 무제 격자의 직접 문자 ID를 대조한다.
- [../03-_bare_values/design.md](../03-_bare_values/design.md)에 따라 표제 없이 시작하는 ONCS와 SANICAP의 바깥 열과 안표를 대조한다.
- [../07-_field_columns/design.md](../07-_field_columns/design.md)에 따라 반복 머리 아래 빈 칸과 비트 표 바깥의 공백이나 주석을 확인한다.
- [../../16-base_tables/24-framed_tables/design.md](../../16-base_tables/24-framed_tables/design.md)에 따라 같은 외곽선에서 이어지는 행을 모아 안쪽 격자와 바깥 격자를 분리한다.
- [../../16-base_tables/25-framed_chars/design.md](../../16-base_tables/25-framed_chars/design.md)에 따라 표제와 인쇄 본체의 수평 원문과 쪽 내 문자 ID 순서를 대조한다.
- [../../16-base_tables/26-framed_values/design.md](../../16-base_tables/26-framed_values/design.md)에 따라 안쪽 원문까지 포함해 각 격자의 행·열 순서로 칸별 문자열을 대조한다.

## 사용 조건과 보장

- 사용 전 조건: 같은 원문에서 얻은 자료를 원래 순서와 좌표로 전달한다.
- 정상 완료 시 보장: 위치와 원문이 모두 맞는 격자를 바깥부터 위·왼쪽 순서로 반환한다.
- 실패 시 보장: 대상 또는 검증 조건이 맞지 않으면 빈 튜플이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 근거가 부족하면 원래 자료와 지적을 유지한다.

## 호출 정의

```python
def field_grids(page: LayoutPage, excluded: set[str]) -> tuple[TableCandidate, ...]:
    ...
```

암묵적인 수신 객체는 없다. 매개변수는 선언 순서대로 사용하며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 원래 배치와 표 후보가 있는 한 쪽이다.
- `excluded`
  - 타입: `set[str]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 쪽 머리와 제목 등 칸에 넣지 않는 원문 ID다.

## 반환값

- 정확한 타입: `tuple[TableCandidate, ...]`
- 위치와 원문이 모두 맞는 격자를 바깥부터 위·왼쪽 순서로 반환한다.
- 대상 또는 검증 조건이 맞지 않으면 빈 튜플이다.

## 상태·외부 변화

입력과 하위 객체를 변경하지 않는다. 호출별 지역 자료만 사용하고 외부에 저장하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../01-_field_shapes/design.md](../01-_field_shapes/design.md) | 검출 격자와 인쇄 칸의 수, 외곽과 직접 포함 관계를 대조한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../01-_field_shapes/design.md](../01-_field_shapes/design.md) | 검출 격자와 인쇄 칸의 수, 외곽과 직접 포함 관계를 대조한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |
| [../02-_field_body/design.md](../02-_field_body/design.md) | 한 행으로 쪽을 채운 무제 격자의 직접 문자 ID를 대조한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../02-_field_body/design.md](../02-_field_body/design.md) | 한 행으로 쪽을 채운 무제 격자의 직접 문자 ID를 대조한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |
| [../03-_bare_values/design.md](../03-_bare_values/design.md) | 표제 없이 시작하는 ONCS와 SANICAP의 바깥 열과 안표를 대조한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../03-_bare_values/design.md](../03-_bare_values/design.md) | 표제 없이 시작하는 ONCS와 SANICAP의 바깥 열과 안표를 대조한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |
| [../07-_field_columns/design.md](../07-_field_columns/design.md) | 반복 머리 아래 빈 칸과 비트 표 바깥의 공백이나 주석을 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../07-_field_columns/design.md](../07-_field_columns/design.md) | 반복 머리 아래 빈 칸과 비트 표 바깥의 공백이나 주석을 확인한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |
| [../../16-base_tables/24-framed_tables/design.md](../../16-base_tables/24-framed_tables/design.md) | 같은 외곽선에서 이어지는 행을 모아 안쪽 격자와 바깥 격자를 분리한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../16-base_tables/24-framed_tables/design.md](../../16-base_tables/24-framed_tables/design.md) | 같은 외곽선에서 이어지는 행을 모아 안쪽 격자와 바깥 격자를 분리한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../16-base_tables/25-framed_chars/design.md](../../16-base_tables/25-framed_chars/design.md) | 표제와 인쇄 본체의 수평 원문과 쪽 내 문자 ID 순서를 대조한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../16-base_tables/25-framed_chars/design.md](../../16-base_tables/25-framed_chars/design.md) | 표제와 인쇄 본체의 수평 원문과 쪽 내 문자 ID 순서를 대조한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../16-base_tables/26-framed_values/design.md](../../16-base_tables/26-framed_values/design.md) | 안쪽 원문까지 포함해 각 격자의 행·열 순서로 칸별 문자열을 대조한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../16-base_tables/26-framed_values/design.md](../../16-base_tables/26-framed_values/design.md) | 안쪽 원문까지 포함해 각 격자의 행·열 순서로 칸별 문자열을 대조한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 다른 보정과 충돌하지 않는 쪽의 이미지, 표제와 후보 수를 먼저 확인한다. 머리 없는 ONCS와 SANICAP은 후보 수와 칸 수를 구분한다.
2. 인쇄선으로 구한 격자와 후보의 외곽, 직접 포함 관계를 대조한다. 표제가 있으면 머리까지 연속된 문자 순서를, 없으면 한 행의 전체 문자 ID를 확인한다.
3. 각 격자의 원문을 별도로 읽고 바깥 머리와 첫 빈 칸, 비트 열·값 열·설명·주석을 확인한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| field-grids-01 정상 | 두께가 다른 모서리 또는 혼합된 검출 격자에서 이어지는 비트 | 인쇄 경계와 열 순서로 격자를 반환한다. | 원문과 상하위 참조, 인접 쪽 연결과 저장 결과를 대조한다. |
| field-grids-02 경계·실패 | 다른 표제나 실패한 쪽, 제외된 한 글자 | 빈 튜플이다. | 원래 후보를 변경하지 않는지 대조한다. |
