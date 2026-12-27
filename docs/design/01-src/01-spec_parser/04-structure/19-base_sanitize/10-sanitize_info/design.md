# spec_parser.structure.base_sanitize.sanitize_info 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.base_sanitize.sanitize_info`
- 구현 위치: [../../../../../../../src/spec_parser/structure/base_sanitize.py](../../../../../../../src/spec_parser/structure/base_sanitize.py)
- 동작: 바이트 36과 비트·상태값 표가 각각 끝나는 인쇄 경계를 대조한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다. 가시 쪽의 좌표와 거리는 포인트 단위다.

## 참조 계약

- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 계약을 따른다.
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 계약을 따른다.
- [../09-_info_columns/design.md](../09-_info_columns/design.md)에 따라 바이트 36과 비트·상태·참조의 순서와 각 설명의 끝 공백을 대조한다.
- [../../16-base_tables/24-framed_tables/design.md](../../16-base_tables/24-framed_tables/design.md)에 따라 같은 외곽선에서 이어지는 행을 모아 안쪽 격자와 바깥 격자를 분리한다.
- [../../16-base_tables/25-framed_chars/design.md](../../16-base_tables/25-framed_chars/design.md)에 따라 표제와 인쇄 본체의 수평 원문과 쪽 내 문자 ID 순서를 대조한다.
- [../../16-base_tables/26-framed_values/design.md](../../16-base_tables/26-framed_values/design.md)에 따라 안쪽 원문까지 포함해 각 격자의 행·열 순서로 칸별 문자열을 대조한다.

## 사용 조건과 보장

- 사용 전 조건: 같은 원문에서 얻은 자료를 원래 순서와 좌표로 전달한다.
- 정상 완료 시 보장: 세 격자의 인쇄 경계와 원문이 대응하면 바깥 표부터 세 표를 반환한다. 원래 근거는 바꾸지 않는다.
- 실패 시 보장: 본문·안표·그 안의 상태 열이나 인용 문자 근거가 다르면 빈 튜플이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 근거가 부족하면 원래 자료와 지적을 유지한다.

## 호출 정의

```python
def sanitize_info(page: LayoutPage, excluded: set[str]) -> tuple[TableCandidate, ...]:
    ...
```

암묵적인 수신 객체는 없다. 매개변수는 선언 순서대로 사용하며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: NVMe Base에서 표 추출이 정상인 한 쪽이다.
- `excluded`
  - 타입: `set[str]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 쪽 여백·절 제목 등 표에 넣지 않을 원문 ID다.

## 반환값

- 정확한 타입: `tuple[TableCandidate, ...]`
- 세 격자의 인쇄 경계와 원문이 대응하면 바깥 표부터 세 표를 반환한다. 원래 근거는 바꾸지 않는다.
- 본문·안표·그 안의 상태 열이나 인용 문자 근거가 다르면 빈 튜플이다.

## 상태·외부 변화

입력과 하위 객체를 변경하지 않는다. 호출별 지역 자료만 사용하고 외부에 저장하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../09-_info_columns/design.md](../09-_info_columns/design.md) | 바이트 36과 비트·상태·참조의 순서와 각 설명의 끝 공백을 대조한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../09-_info_columns/design.md](../09-_info_columns/design.md) | 바이트 36과 비트·상태·참조의 순서와 각 설명의 끝 공백을 대조한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |
| [../../16-base_tables/24-framed_tables/design.md](../../16-base_tables/24-framed_tables/design.md) | 같은 외곽선에서 이어지는 행을 모아 안쪽 격자와 바깥 격자를 분리한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../16-base_tables/24-framed_tables/design.md](../../16-base_tables/24-framed_tables/design.md) | 같은 외곽선에서 이어지는 행을 모아 안쪽 격자와 바깥 격자를 분리한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../16-base_tables/25-framed_chars/design.md](../../16-base_tables/25-framed_chars/design.md) | 표제와 인쇄 본체의 수평 원문과 쪽 내 문자 ID 순서를 대조한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../16-base_tables/25-framed_chars/design.md](../../16-base_tables/25-framed_chars/design.md) | 표제와 인쇄 본체의 수평 원문과 쪽 내 문자 ID 순서를 대조한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../16-base_tables/26-framed_values/design.md](../../16-base_tables/26-framed_values/design.md) | 안쪽 원문까지 포함해 각 격자의 행·열 순서로 칸별 문자열을 대조한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../16-base_tables/26-framed_values/design.md](../../16-base_tables/26-framed_values/design.md) | 안쪽 원문까지 포함해 각 격자의 행·열 순서로 칸별 문자열을 대조한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. Sanitize Status Log Page와 세 격자의 칸 수를 확인하고 인쇄선으로 다시 구한 각 표를 원래 후보의 외곽 및 열 수와 비교한다.
2. 원문 문자 ID와 칸 순서, 36 아래의 비트 및 상태·참조 열과 인용을 대조한다.
3. 36의 설명 안에 비트 표, 3:0 안에 상태 표가 모두 포함돼야 한다. 호출자가 밑줄·취소선 및 여백의 실제 인쇄선을 따로 대조한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| sanitize-info-01 정상 | 바이트 36의 FAILS·SANS와 참조 번호, 9행의 상태·참조 표 | 인쇄선이 다른 세 하단을 구분한다. | 실제 글자·끝 공백의 ID와 칸 위치, 값 표·머리 및 여백 표시를 대조한다. |
| sanitize-info-02 경계·실패 | 다른 번호, 다른 상태값 순서, 참조 열과 비트 설명 경계가 겹치는 경우 | 빈 튜플로 원래 격자와 지적을 유지한다. | 원래 자료와 비교한다. |
