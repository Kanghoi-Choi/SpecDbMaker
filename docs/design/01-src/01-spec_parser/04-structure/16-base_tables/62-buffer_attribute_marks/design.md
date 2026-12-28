# spec_parser.structure.base_tables.buffer_attribute_marks 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.base_tables.buffer_attribute_marks`
- 구현 위치: [../../../../../../../src/spec_parser/structure/base_tables.py](../../../../../../../src/spec_parser/structure/base_tables.py)
- 동작: 호스트 메모리 속성 표에서 목록과 항목의 반복 인용이 있는 칸을 인쇄선으로 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다. 가시 쪽의 좌표와 거리는 포인트 단위다.

## 참조 계약

- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` 계약을 따른다.
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 계약을 따른다.
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 계약을 따른다.
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 계약을 따른다.
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: NVMe Base 전체 범위의 한 절에 속하고 안표가 없는 6행 2열 표에 대해 여백선 후보가 있을 때 호출한다.
- 정상 완료 시 보장: 네 쌍의 인용과 12칸의 원문이 모두 대응하면 변경 표시를 대조할 인쇄 격자 하나를 담은 튜플이다.
- 실패 시 보장: 표제·원문이나 인용이 다르면 빈 튜플이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 근거가 부족하면 원래 자료와 지적을 유지한다.

## 호출 정의

```python
def buffer_attribute_marks(
    page: LayoutPage, label: Line, box: Box, chars: tuple[Char, ...], excluded: set[str],
) -> tuple[TableCandidate, ...]:
    ...
```

암묵적인 수신 객체는 없다. 매개변수는 선언 순서대로 사용하며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 명령 속성 표가 있는 원문 쪽이다.
- `label`
  - 타입: `Line`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 같은 표에만 연결된 단일 표제다.
- `box`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 두 열로 검출한 표의 외곽이다.
- `chars`
  - 타입: `tuple[Char, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 원문 ID 순으로 정렬한 표의 직접 문자다.
- `excluded`
  - 타입: `set[str]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 이 표에 배정할 수 없는 원문 글자의 ID다.

## 반환값

- 정확한 타입: `tuple[TableCandidate, ...]`
- 네 쌍의 인용과 12칸의 원문이 모두 대응하면 변경 표시를 대조할 인쇄 격자 하나를 담은 튜플이다.
- 표제·원문이나 인용이 다르면 빈 튜플이다.

## 상태·외부 변화

입력과 하위 객체를 변경하지 않는다. 호출별 지역 자료만 사용하고 외부에 저장하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../24-framed_tables/design.md](../24-framed_tables/design.md) | 원문 세로선과 가로선으로 행을 묶어 격자를 얻는다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../24-framed_tables/design.md](../24-framed_tables/design.md) | 원문 세로선과 가로선으로 행을 묶어 격자를 얻는다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../25-framed_chars/design.md](../25-framed_chars/design.md) | 표제 뒤의 연속 문자 ID와 원문 소속을 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../25-framed_chars/design.md](../25-framed_chars/design.md) | 표제 뒤의 연속 문자 ID와 원문 소속을 확인한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../26-framed_values/design.md](../26-framed_values/design.md) | 직접 문자를 격자의 행과 열 순서로 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../26-framed_values/design.md](../26-framed_values/design.md) | 직접 문자를 격자의 행과 열 순서로 확인한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 표제와 인쇄된 쪽이 일치하는지 확인한다. 표제와 인쇄선에서 얻은 한 표의 직접 문자 전부가 원래 후보의 ID·글자와 일치해야 한다.
2. Bytes와 Description, 3:0부터 4095:16까지 다섯 범위, 네 필드의 이름과 마지막 Reserved를 확인한다. 두 주소의 설명에서 목록을 두 번씩 인용해야 한다.
3. 15:12는 먼저 항목을, 뒤에서 목록을 각각 두 번씩 인용해야 한다. 목록과 항목은 속성 표 번호에서 각각 3과 2를 뺀 인쇄 번호다. 네 쌍 이외의 인용이 있으면 보류한다. 칸의 문자를 옮기거나 두 벌 중 한 벌을 고르지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| buffer-attribute-marks-01 정상 | 주소에 각각 한 쌍, 항목 수에 두 쌍의 인용이 있는 6행 표 | 한 격자다. | 머리와 바이트·설명·예약 칸의 직접 문자 및 실제 밑선을 대조한다. |
| buffer-attribute-marks-02 경계·실패 | 단일 인용이 있는 구판 또는 인용 순서가 다른 설명 | 빈 튜플이다. | 순서와 인용 수, 원문 ID·표제 및 외곽선의 일치를 확인한다. |
