# spec_parser.structure.base_logs._lockdown_tail 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.base_logs._lockdown_tail`
- 구현 위치: [../../../../../../../src/spec_parser/structure/base_logs.py](../../../../../../../src/spec_parser/structure/base_logs.py)
- 동작: 확장 잠금 로그의 컨트롤러 식별자 값 표에서 두 쪽에 걸친 마지막 설명을 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출
- 분해 검토: 두 쪽을 한 묶음으로 반환하는 데 필요한 검출선·인쇄선·공백과 뒤쪽의 열 순서를 한 번씩 대조한다. 전체 형식 확인이 끝나기 전에 일부 후보가 전달되지 않도록 같은 함수에 둔다.

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다. 가시 쪽의 좌표와 거리는 포인트 단위다.

## 참조 계약

- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 계약을 따른다.
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 계약을 따른다.
- [../../16-base_tables/24-framed_tables/design.md](../../16-base_tables/24-framed_tables/design.md)에 따라 같은 외곽선에서 이어지는 행을 모아 안쪽 격자와 바깥 격자를 분리한다.
- [../../16-base_tables/25-framed_chars/design.md](../../16-base_tables/25-framed_chars/design.md)에 따라 표제와 인쇄 본체의 수평 원문과 쪽 내 문자 ID 순서를 대조한다.
- [../../16-base_tables/26-framed_values/design.md](../../16-base_tables/26-framed_values/design.md)에 따라 안쪽 원문까지 포함해 각 격자의 행·열 순서로 칸별 문자열을 대조한다.
- [../../16-base_tables/32-inset_grids/design.md](../../16-base_tables/32-inset_grids/design.md)에 따라 겹쳐 검출된 설명 칸과 그 안의 표를 인쇄 격자와 원문으로 분리한다.

## 사용 조건과 보장

- 사용 전 조건: 길이가 같은 연속 두 쪽에서 앞쪽 마지막 표제와 뒤쪽 첫 표제를 같은 확장 형식으로 확인하고 전달한다.
- 정상 완료 시 보장: 앞쪽 다섯 격자와 뒤 본표 및 안표를 그대로 반환한다.
- 실패 시 보장: 쪽·머리·선 또는 문자 배치가 다르면 빈 튜플이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 근거가 부족하면 원래 자료와 지적을 유지한다.

## 호출 정의

```python
def _lockdown_tail(
    left: LayoutPage, right: LayoutPage, excluded: set[str],
) -> tuple[tuple[TableCandidate, ...], ...]:
    ...
```

암묵적인 수신 객체는 없다. 매개변수는 선언 순서대로 사용하며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `left`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 기본 머리와 3:2가 있는 앞쪽이다.
- `right`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 같은 표제를 반복하고 7:4 앞에 번호 없는 행이 있는 다음 쪽이다.
- `excluded`
  - 타입: `set[str]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 다른 역할로 이미 배정되어 표로 가져올 수 없는 문자다.

## 반환값

- 정확한 타입: `tuple[tuple[TableCandidate, ...], ...]`
- 앞쪽 다섯 격자와 뒤 본표 및 안표를 그대로 반환한다.
- 쪽·머리·선 또는 문자 배치가 다르면 빈 튜플이다.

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
| [../../16-base_tables/32-inset_grids/design.md](../../16-base_tables/32-inset_grids/design.md) | 겹쳐 검출된 설명 칸과 그 안의 표를 인쇄 격자와 원문으로 분리한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../16-base_tables/32-inset_grids/design.md](../../16-base_tables/32-inset_grids/design.md) | 겹쳐 검출된 설명 칸과 그 안의 표를 인쇄 격자와 원문으로 분리한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 앞쪽 다섯 격자를 인쇄선으로 복원하고 아래쪽 24칸 검출 후보를 21칸과 2칸으로 나눈다. 다음 쪽의 나머지 후보와 겹치면 거절한다.
2. 바깥 경계와 마지막 값 설명의 두 쪽 가로 위치를 각각 대조한다. 같은 두 열 안표의 아래쪽 첫 칸은 비어 있어야 한다.
3. Selected (SS)로 시작하는 문장 끝과 바깥의 0.48포인트 공백 한 자를 확인한다. 7:4부터 15:12 및 다음 전폭 구획과 목록의 열 순서까지 대조한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| lockdown-tail-01 정상 | 컨트롤러 식별자의 안표가 and Scope에서 끊김 | 양쪽의 안쪽 두 열과 다음 구획이 보존된다. | 첫 행의 공백·후속 번호·인용·표제 및 원문 ID의 소속을 확인한다. |
| lockdown-tail-02 경계·실패 | 번호 없는 첫 설명에 다른 값이 있음 | 빈 튜플이다. | 마지막 값과 첫 설명을 바꾸고 다른 쪽·제외 ID도 대조한다. |
