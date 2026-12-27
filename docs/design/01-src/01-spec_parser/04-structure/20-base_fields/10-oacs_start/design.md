# spec_parser.structure.base_fields.oacs_start 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.base_fields.oacs_start`
- 구현 위치: [../../../../../../../src/spec_parser/structure/base_fields.py](../../../../../../../src/spec_parser/structure/base_fields.py)
- 동작: 앞선 세 비트 표보다 좁게 인쇄된 OACS의 두 행을 원래 선으로 구분한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다. 가시 쪽의 좌표와 거리는 포인트 단위다.

## 참조 계약

- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 계약을 따른다.
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 계약을 따른다.
- [../../16-base_tables/24-framed_tables/design.md](../../16-base_tables/24-framed_tables/design.md)에 따라 같은 외곽선에서 이어지는 행을 모아 안쪽 격자와 바깥 격자를 분리한다.
- [../../16-base_tables/25-framed_chars/design.md](../../16-base_tables/25-framed_chars/design.md)에 따라 표제와 인쇄 본체의 수평 원문과 쪽 내 문자 ID 순서를 대조한다.
- [../../16-base_tables/26-framed_values/design.md](../../16-base_tables/26-framed_values/design.md)에 따라 안쪽 원문까지 포함해 각 격자의 행·열 순서로 칸별 문자열을 대조한다.

## 사용 조건과 보장

- 사용 전 조건: 같은 원문에서 얻은 자료를 원래 순서와 좌표로 전달한다.
- 정상 완료 시 보장: 5열의 253~255와 전폭 분류명 및 257:256 아래의 네 번째 안표가 일치하면 그 인쇄 격자를 반환한다.
- 실패 시 보장: 표제·연속 원문·칸 수·포함 위치 또는 열 순서가 다르면 None이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 근거가 부족하면 원래 자료와 지적을 유지한다.

## 호출 정의

```python
def oacs_start(page: LayoutPage, excluded: set[str]) -> TableCandidate | None:
    ...
```

암묵적인 수신 객체는 없다. 매개변수는 선언 순서대로 사용하며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 표제와 네 비트 표를 포함하는 배치 쪽이다.
- `excluded`
  - 타입: `set[str]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 바깥 표와 안표에서 뺄 ID다.

## 반환값

- 정확한 타입: `TableCandidate | None`
- 5열의 253~255와 전폭 분류명 및 257:256 아래의 네 번째 안표가 일치하면 그 인쇄 격자를 반환한다.
- 표제·연속 원문·칸 수·포함 위치 또는 열 순서가 다르면 None이다.

## 상태·외부 변화

입력과 하위 객체를 변경하지 않는다. 호출별 지역 자료만 사용하고 외부에 저장하지 않는다.
## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../16-base_tables/24-framed_tables/design.md](../../16-base_tables/24-framed_tables/design.md) | 같은 외곽선에서 이어지는 행을 모아 안쪽 격자와 바깥 격자를 분리한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../16-base_tables/24-framed_tables/design.md](../../16-base_tables/24-framed_tables/design.md) | 같은 외곽선에서 이어지는 행을 모아 안쪽 격자와 바깥 격자를 분리한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../16-base_tables/25-framed_chars/design.md](../../16-base_tables/25-framed_chars/design.md) | 표제와 인쇄 본체의 수평 원문과 쪽 내 문자 ID 순서를 대조한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../16-base_tables/25-framed_chars/design.md](../../16-base_tables/25-framed_chars/design.md) | 표제와 인쇄 본체의 수평 원문과 쪽 내 문자 ID 순서를 대조한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../16-base_tables/26-framed_values/design.md](../../16-base_tables/26-framed_values/design.md) | 안쪽 원문까지 포함해 각 격자의 행·열 순서로 칸별 문자열을 대조한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../16-base_tables/26-framed_values/design.md](../../16-base_tables/26-framed_values/design.md) | 안쪽 원문까지 포함해 각 격자의 행·열 순서로 칸별 문자열을 대조한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 같은 표제 아래 26칸의 바깥 표와 8·6·8·4칸의 비트 표를 확인한다.
2. 격자별 외곽과 후보 외곽의 차이가 1.8 이내이고 9·14·19·25번 칸 안에 각각 한 격자가 있는지 대조한다. 마지막 비트 표는 다른 세 격자보다 양쪽으로 좁다.
3. 표제부터 본체 끝까지 ID 순서, 지원 열과 분류 행, 257:256과 OACS의 설명, 마지막 격자의 Bits·Description과 15:12·Reserved를 대조한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| oacs-start-01 정상 | 같은 너비로 검출된 네 표에서 마지막 양끝 인쇄선만 안쪽에 있다. | OACS의 두 행을 인쇄선 위치로 반환한다. | 다음 쪽의 11과 경계 및 ID를 비교한다. |
| oacs-start-02 경계·실패 | 전폭 분류명 누락 또는 비트 번호가 다르다. | 원래 후보를 유지한다. | 두 쪽이 잘못 이어지지 않는지 확인한다. |
