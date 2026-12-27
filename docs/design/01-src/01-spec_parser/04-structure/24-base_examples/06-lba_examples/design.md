# spec_parser.structure.base_examples.lba_examples 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.base_examples.lba_examples`
- 구현 위치: [../../../../../../../src/spec_parser/structure/base_examples.py](../../../../../../../src/spec_parser/structure/base_examples.py)
- 동작: LBA 예시의 값 칸과 설명을 실제 인쇄 구획대로 나눈다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다. 가시 쪽의 좌표와 거리는 포인트 단위다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 계약을 따른다.
- [../02-_range_chars/design.md](../02-_range_chars/design.md)에 따라 표제와 본문 전체에서 원문 ID·방향과 제외 범위를 확인한다.
- [../03-_range_layout/design.md](../03-_range_layout/design.md)에 따라 세 열의 바깥 칸과 두 열의 안표마다 남은 좌우의 검출 조각을 대조한다.
- [../04-_range_values/design.md](../04-_range_values/design.md)에 따라 예시별 바이트·주소·길이·값의 대응을 확인한다.
- [../05-_range_spaces/design.md](../05-_range_spaces/design.md)에 따라 안표 뒤의 작은 공백이 바깥 값 칸에 직접 속하는지 확인한다.
- [../../16-base_tables/24-framed_tables/design.md](../../16-base_tables/24-framed_tables/design.md)에 따라 같은 외곽선에서 이어지는 행을 모아 안쪽 격자와 바깥 격자를 분리한다.
- [../../16-base_tables/26-framed_values/design.md](../../16-base_tables/26-framed_values/design.md)에 따라 안쪽 원문까지 포함해 각 격자의 행·열 순서로 칸별 문자열을 대조한다.

## 사용 조건과 보장

- 사용 전 조건: 같은 원문에서 얻은 자료를 원래 순서와 좌표로 전달한다.
- 정상 완료 시 보장: 전체 예시의 판독이 일치하면 격자만 교체한 새 쪽이다.
- 실패 시 보장: 다른 후보·실패·근거 부족이면 원본 쪽을 유지한다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 근거가 부족하면 원래 자료와 지적을 유지한다.

## 호출 정의

```python
def lba_examples(page: LayoutPage, excluded: set[str]) -> LayoutPage:
    ...
```

암묵적인 수신 객체는 없다. 매개변수는 선언 순서대로 사용하며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 표제·실제 선과 표 후보를 보존한 쪽이다.
- `excluded`
  - 타입: `set[str]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 표제와 본문으로 쓸 수 없는 문자 ID다.

## 반환값

- 정확한 타입: `LayoutPage`
- 전체 예시의 판독이 일치하면 격자만 교체한 새 쪽이다.
- 다른 후보·실패·근거 부족이면 원본 쪽을 유지한다.

## 상태·외부 변화

입력과 하위 객체를 변경하지 않는다. 호출별 지역 자료만 사용하고 외부에 저장하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../02-_range_chars/design.md](../02-_range_chars/design.md) | 표제와 본문 전체에서 원문 ID·방향과 제외 범위를 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../02-_range_chars/design.md](../02-_range_chars/design.md) | 표제와 본문 전체에서 원문 ID·방향과 제외 범위를 확인한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |
| [../03-_range_layout/design.md](../03-_range_layout/design.md) | 세 열의 바깥 칸과 두 열의 안표마다 남은 좌우의 검출 조각을 대조한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../03-_range_layout/design.md](../03-_range_layout/design.md) | 세 열의 바깥 칸과 두 열의 안표마다 남은 좌우의 검출 조각을 대조한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |
| [../04-_range_values/design.md](../04-_range_values/design.md) | 예시별 바이트·주소·길이·값의 대응을 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../04-_range_values/design.md](../04-_range_values/design.md) | 예시별 바이트·주소·길이·값의 대응을 확인한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |
| [../05-_range_spaces/design.md](../05-_range_spaces/design.md) | 안표 뒤의 작은 공백이 바깥 값 칸에 직접 속하는지 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../05-_range_spaces/design.md](../05-_range_spaces/design.md) | 안표 뒤의 작은 공백이 바깥 값 칸에 직접 속하는지 확인한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |
| [../../16-base_tables/24-framed_tables/design.md](../../16-base_tables/24-framed_tables/design.md) | 같은 외곽선에서 이어지는 행을 모아 안쪽 격자와 바깥 격자를 분리한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../16-base_tables/24-framed_tables/design.md](../../16-base_tables/24-framed_tables/design.md) | 같은 외곽선에서 이어지는 행을 모아 안쪽 격자와 바깥 격자를 분리한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../16-base_tables/26-framed_values/design.md](../../16-base_tables/26-framed_values/design.md) | 안쪽 원문까지 포함해 각 격자의 행·열 순서로 칸별 문자열을 대조한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../16-base_tables/26-framed_values/design.md](../../16-base_tables/26-framed_values/design.md) | 안쪽 원문까지 포함해 각 격자의 행·열 순서로 칸별 문자열을 대조한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 검출 후보와 원문 표제를 확인한다. 예시 한 쪽에 함께 있는 원래 후보 전체를 대조한다.
2. 끝 선과 안쪽 선의 두께를 구분해 바깥 세 열 및 Value 아래 두 열을 별도 격자로 나눈다.
3. 격자의 일치와 매 표의 표제, 원문 글자 및 상태 설명에 해당하는 값을 확인한다. 독립 공백과 이웃 표가 맞으면 순서대로 교체한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| lba-examples-01 정상 | 범위와 상태 예시가 한 쪽에 있고 다음 쪽에서 이어진다. | 각 바깥 값에 속한 안표가 구분된다. | 1.4~1.4c의 12표와 이웃 쪽의 실제 표제·원문·분류 행을 비교한다. |
| lba-examples-02 경계·실패 | 마지막 안표의 공백이나 첫 표의 제목이 누락됨 | 원래 후보가 유지된다. | 일부만 바뀌지 않는지 확인한다. |
