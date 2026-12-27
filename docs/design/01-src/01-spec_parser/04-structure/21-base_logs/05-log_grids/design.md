# spec_parser.structure.base_logs.log_grids 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.base_logs.log_grids`
- 구현 위치: [../../../../../../../src/spec_parser/structure/base_logs.py](../../../../../../../src/spec_parser/structure/base_logs.py)
- 동작: 같은 표제의 로그 두 쪽에서 이어지는 비트 표와 값 표를 인쇄선으로 구분한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다. 가시 쪽의 좌표와 거리는 포인트 단위다.

## 참조 계약

- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 계약을 따른다.
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 계약을 따른다.
- [../01-_log_layout/design.md](../01-_log_layout/design.md)에 따라 쪽 끝의 분리 후보와 쪽 첫 혼합 후보에서 바깥 두 열과 안표 두 열을 대조한다.
- [../04-_log_rows/design.md](../04-_log_rows/design.md)에 따라 반복 머리와 다음 첫 행의 직접 공백, 앞뒤 바이트와 안표의 순서를 대조한다.
- [../../16-base_tables/24-framed_tables/design.md](../../16-base_tables/24-framed_tables/design.md)에 따라 같은 외곽선에서 이어지는 행을 모아 안쪽 격자와 바깥 격자를 분리한다.
- [../../16-base_tables/25-framed_chars/design.md](../../16-base_tables/25-framed_chars/design.md)에 따라 표제와 인쇄 본체의 수평 원문과 쪽 내 문자 ID 순서를 대조한다.
- [../../16-base_tables/26-framed_values/design.md](../../16-base_tables/26-framed_values/design.md)에 따라 안쪽 원문까지 포함해 각 격자의 행·열 순서로 칸별 문자열을 대조한다.
- [../07-_lockdown_tail/design.md](../07-_lockdown_tail/design.md)에 따라 확장 잠금 로그의 컨트롤러 식별자 값 표에서 두 쪽에 걸친 마지막 설명을 확인한다.

## 사용 조건과 보장

- 사용 전 조건: 같은 원문에서 얻은 자료를 원래 순서와 좌표로 전달한다.
- 정상 완료 시 보장: 모든 근거가 일치한 경우 두 쪽의 해당 본표 및 안표를 순서대로 반환한다.
- 실패 시 보장: 번호·표제·치수·행·문자·형식 중 하나라도 맞지 않으면 빈 튜플이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 근거가 부족하면 원래 자료와 지적을 유지한다.

## 호출 정의

```python
def log_grids(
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
  - 의미·제약: 표제가 있고 끝에 값 표 또는 비트 표가 있는 쪽이다.
- `right`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 같은 표제를 반복하는 바로 다음 쪽이다.
- `excluded`
  - 타입: `set[str]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 양쪽 제외 구간·여백 번호·제목의 문자 ID다.

## 반환값

- 정확한 타입: `tuple[tuple[TableCandidate, ...], ...]`
- 모든 근거가 일치한 경우 두 쪽의 해당 본표 및 안표를 순서대로 반환한다.
- 번호·표제·치수·행·문자·형식 중 하나라도 맞지 않으면 빈 튜플이다.

## 상태·외부 변화

입력과 하위 객체를 변경하지 않는다. 호출별 지역 자료만 사용하고 외부에 저장하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../01-_log_layout/design.md](../01-_log_layout/design.md) | 쪽 끝의 분리 후보와 쪽 첫 혼합 후보에서 바깥 두 열과 안표 두 열을 대조한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../01-_log_layout/design.md](../01-_log_layout/design.md) | 쪽 끝의 분리 후보와 쪽 첫 혼합 후보에서 바깥 두 열과 안표 두 열을 대조한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |
| [../04-_log_rows/design.md](../04-_log_rows/design.md) | 반복 머리와 다음 첫 행의 직접 공백, 앞뒤 바이트와 안표의 순서를 대조한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../04-_log_rows/design.md](../04-_log_rows/design.md) | 반복 머리와 다음 첫 행의 직접 공백, 앞뒤 바이트와 안표의 순서를 대조한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |
| [../../16-base_tables/24-framed_tables/design.md](../../16-base_tables/24-framed_tables/design.md) | 같은 외곽선에서 이어지는 행을 모아 안쪽 격자와 바깥 격자를 분리한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../16-base_tables/24-framed_tables/design.md](../../16-base_tables/24-framed_tables/design.md) | 같은 외곽선에서 이어지는 행을 모아 안쪽 격자와 바깥 격자를 분리한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../16-base_tables/25-framed_chars/design.md](../../16-base_tables/25-framed_chars/design.md) | 표제와 인쇄 본체의 수평 원문과 쪽 내 문자 ID 순서를 대조한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../16-base_tables/25-framed_chars/design.md](../../16-base_tables/25-framed_chars/design.md) | 표제와 인쇄 본체의 수평 원문과 쪽 내 문자 ID 순서를 대조한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../16-base_tables/26-framed_values/design.md](../../16-base_tables/26-framed_values/design.md) | 안쪽 원문까지 포함해 각 격자의 행·열 순서로 칸별 문자열을 대조한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../16-base_tables/26-framed_values/design.md](../../16-base_tables/26-framed_values/design.md) | 안쪽 원문까지 포함해 각 격자의 행·열 순서로 칸별 문자열을 대조한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../07-_lockdown_tail/design.md](../07-_lockdown_tail/design.md) | 확장 잠금 로그의 컨트롤러 식별자 값 표에서 두 쪽에 걸친 마지막 설명을 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../07-_lockdown_tail/design.md](../07-_lockdown_tail/design.md) | 확장 잠금 로그의 컨트롤러 식별자 값 표에서 두 쪽에 걸친 마지막 설명을 확인한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |

## 상세 동작

1. 연속 쪽·실패 여부·크기와 검출 수를 확인한다. 첫 쪽의 마지막 번호 표제와 뒤쪽의 첫 번호 표제는 원문이 같아야 한다.
   - 확장 잠금 로그는 [../07-_lockdown_tail/design.md](../07-_lockdown_tail/design.md)에서만 다음 쪽 위쪽의 24칸을 바깥 21칸과 안쪽 2칸으로 분리해 대조한다.
2. Predictable Latency, Endurance Group 또는 Reclaim Unit Handle의 두 형식에서 필요한 바깥 후보를 찾아 인쇄 격자·다른 후보와의 관계를 비교한다.
3. 제외 글자와 방향, 표제부터 본체까지 이어지는 ID를 확인한 뒤 각 격자에서 행 우선으로 읽은 실제 열과 쪽 연결 조건을 모두 대조한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| log-grids-01 정상 | 인쇄된 1h 뒤 2h 또는 설명이 나뉜 2h, 내림차순과 오름차순 비트 | 두 쪽의 실제 격자를 별도로 반환한다. | 인접 후보·절과 열, 직접 공백의 원문 ID를 대조한다. |
| log-grids-02 경계·실패 | 다른 번호의 표제·문자 제외·쪽 실패·선 누락 | 기존 후보를 유지한다. | 두 쪽을 따로 바꾸어 대조한다. |
| log-grids-03 확장 | 첫 쪽의 확장 잠금 로그와 두 번째 쪽의 24칸 | 첫 쪽의 다섯 격자와 뒤 두 격자만 반환한다. | 인쇄된 칸 소속과 번호가 같은지 확인한다. |
