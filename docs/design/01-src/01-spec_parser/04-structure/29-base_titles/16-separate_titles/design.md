# spec_parser.structure.base_titles.separate_titles 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.base_titles.separate_titles`
- 구현 위치: [../../../../../../../src/spec_parser/structure/base_titles.py](../../../../../../../src/spec_parser/structure/base_titles.py)
- 동작: 두 쪽에서 서로 다른 표제와 독립된 필드가 확인된 두 표를 구별한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다. 가시 쪽의 좌표와 거리는 포인트 단위다.

## 참조 계약

- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md)의 `Element` 계약을 따른다.
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 호출자가 같은 크기의 NVMe Base 전체 범위에서 양쪽 쪽에 검출 실패가 없고 경계선이 닫혔으며 표제가 모호하지 않은 두 후보를 전달한다.
- 정상 완료 시 보장: 독립된 두 인쇄 표로 확인될 때만 참이다.
- 실패 시 보장: 양쪽 근거가 일치하지 않거나 연장 가능성이 있으면 거짓이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 근거가 부족하면 원래 자료와 지적을 유지한다.

## 호출 정의

```python
def separate_titles(left: Element, right: Element, before: LayoutPage, after: LayoutPage) -> bool:
    ...
```

암묵적인 수신 객체는 없다. 매개변수는 선언 순서대로 사용하며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `left`
  - 타입: `Element`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 앞 쪽에서 끝나는 대상 표다.
- `right`
  - 타입: `Element`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 뒤 쪽에서 시작하는 새 표다.
- `before`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 앞 표의 마지막 물리 쪽이다.
- `after`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 뒤 표의 첫 물리 쪽이다.

## 반환값

- 정확한 타입: `bool`
- 독립된 두 인쇄 표로 확인될 때만 참이다.
- 양쪽 근거가 일치하지 않거나 연장 가능성이 있으면 거짓이다.

## 상태·외부 변화

입력과 하위 객체를 변경하지 않는다. 호출별 지역 자료만 사용하고 외부에 저장하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../03-_boundary_title/design.md](../03-_boundary_title/design.md) | 물리 쪽에서 표제·격자·첫 열의 소속이 확인된 표의 번호와 이름을 구한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../03-_boundary_title/design.md](../03-_boundary_title/design.md) | 물리 쪽에서 표제·격자·첫 열의 소속이 확인된 표의 번호와 이름을 구한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../04-_bits_width/design.md](../04-_bits_width/design.md) | 두 열의 비트 범위를 확인해 0까지 연속하는 전체 폭을 구한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../04-_bits_width/design.md](../04-_bits_width/design.md) | 두 열의 비트 범위를 확인해 0까지 연속하는 전체 폭을 구한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../17-_queue_body/design.md](../17-_queue_body/design.md) | 완료 큐의 본문 글자가 인쇄한 각 행과 열 안에 들어가는지 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../17-_queue_body/design.md](../17-_queue_body/design.md) | 완료 큐의 본문 글자가 인쇄한 각 행과 열 안에 들어가는지 확인한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../19-_range_fields/design.md](../19-_range_fields/design.md) | LBA 범위와 상태 예시에서 첫 필드 및 각 기술자의 안표 소속을 대조한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../19-_range_fields/design.md](../19-_range_fields/design.md) | LBA 범위와 상태 예시에서 첫 필드 및 각 기술자의 안표 소속을 대조한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../06-_separate_words/design.md](../06-_separate_words/design.md) | 두 표가 같은 명령에서 서로 다른 완전한 비트 필드를 설명하는지 판별한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../06-_separate_words/design.md](../06-_separate_words/design.md) | 두 표가 같은 명령에서 서로 다른 완전한 비트 필드를 설명하는지 판별한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../08-_boundary_row/design.md](../08-_boundary_row/design.md) | 경계를 마주하는 끝 행과 첫 데이터 행에서 원문과 단위를 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../08-_boundary_row/design.md](../08-_boundary_row/design.md) | 경계를 마주하는 끝 행과 첫 데이터 행에서 원문과 단위를 확인한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../15-_distinct_fields/design.md](../15-_distinct_fields/design.md) | 단위와 표제에 맞는 두 독립 필드의 경계인지 판정한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../15-_distinct_fields/design.md](../15-_distinct_fields/design.md) | 단위와 표제에 맞는 두 독립 필드의 경계인지 판정한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 인접 쪽과 같은 절, 다른 요소 ID, 병합 전인 뒤 표를 요구한다. 두 표제가 순서대로 연속한 Figure 번호이면서 서로 다른 이름이어야 한다.
2. 완료 큐 배치 뒤의 DW 2는 두 비트 범위·명칭·실제 글자와 행 경계를 대조한다. LBA 범위와 상태 예시라면 뒤쪽의 인용이 앞 표의 번호와 일치하며 두 예시가 별개 격자와 값 표를 가져야 한다.
3. 둘 다 Bits이면 병합되지 않은 앞 표와 다음 표에서 완결된 두 필드를 찾는다. 나머지는 왼쪽 마지막 행과 오른쪽 첫 데이터 행의 값과 단위가 서로 다른 정의의 경계일 때만 인정한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| separate-titles-01 정상 | 상태 값이 다른 첫 코드로 다시 시작하고 두 표제가 연속함 | 참이다. | 양쪽 표제의 처음과 끝 및 직후의 열 머리를 대조한다. |
| separate-titles-02 경계·실패 | 번호가 달라도 다음 표가 식별자 필드를 이어 표시함 | 거짓이다. | 연장 표기·미판독·구획·번호·좌표·표제 및 글자 손실을 바꾼다. |
