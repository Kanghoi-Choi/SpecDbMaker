# spec_parser.structure.base_fields.power_states 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.base_fields.power_states`
- 구현 위치: [../../../../../../../src/spec_parser/structure/base_fields.py](../../../../../../../src/spec_parser/structure/base_fields.py)
- 동작: 전력 상태 0·1·2·31의 마지막 설명과 다음 전폭 분류를 인쇄선으로 구분한다.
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
- 정상 완료 시 보장: DCTYPE와 값 표, 전력 상태 설명·인용, 분류 행·주가 모두 맞으면 두 인쇄 격자를 반환한다.
- 실패 시 보장: 외곽·번호·인용의 차이 또는 문자 순서 불일치 때는 빈 튜플이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 근거가 부족하면 원래 자료와 지적을 유지한다.

## 호출 정의

```python
def power_states(page: LayoutPage, excluded: set[str]) -> tuple[TableCandidate, ...]:
    ...
```

암묵적인 수신 객체는 없다. 매개변수는 선언 순서대로 사용하며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 바깥 표와 첫 설명의 값 표가 검출된 쪽이다.
- `excluded`
  - 타입: `set[str]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 표제나 표가 가져갈 수 없는 ID다.

## 반환값

- 정확한 타입: `tuple[TableCandidate, ...]`
- DCTYPE와 값 표, 전력 상태 설명·인용, 분류 행·주가 모두 맞으면 두 인쇄 격자를 반환한다.
- 외곽·번호·인용의 차이 또는 문자 순서 불일치 때는 빈 튜플이다.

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

1. 49칸 본표와 10칸 안표의 인쇄선을 확인하고 검출 외곽과 0.5 이내인지 대조한다.
2. 1806의 지원 열과 DCTYPE의 직접 설명·끝 공백·상태 값 및 다음 두 바이트, 전폭 분류·줄임표·마지막 주석을 대조한다.
3. 0·1·2·31의 32바이트 구간을 계산하고 각 설명에 한 번호가 두 번 연속 인쇄되고 마침표 뒤에 공백이 한 자 또는 두 자 있는지 확인한다. 취소선과 밑줄의 소속은 호출자가 해당 칸에서 확인한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| power-states-01 정상 | 31번 설명의 밑줄이 검출 하단을 조금 넘지만 실제 가로선 안에 있다. | 인쇄 경계에 맞는 두 표를 반환한다. | 설명의 두 참조와 독립된 여백선, 마지막 주석·빈 줄 ID를 대조한다. |
| power-states-02 경계·실패 | 전폭 분류 위치나 인용 번호가 다르다. | 빈 튜플이다. | 비슷한 조건의 다른 판본과 비교한다. |
