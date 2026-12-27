# spec_parser.structure.base_sanitize._status_chars 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.base_sanitize._status_chars`
- 구현 위치: [../../../../../../../src/spec_parser/structure/base_sanitize.py](../../../../../../../src/spec_parser/structure/base_sanitize.py)
- 동작: 표제 없는 한 행의 인쇄 범위와 원문 문자 순서를 대조한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다. 가시 쪽의 좌표와 거리는 포인트 단위다.

## 참조 계약

- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` 계약을 따른다.
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 계약을 따른다.
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 같은 원문에서 얻은 자료를 원래 순서와 좌표로 전달한다.
- 정상 완료 시 보장: 바깥 두 열 안의 수평 문자들을 원문 ID 순서로 반환한다.
- 실패 시 보장: 위치·방향·순서가 맞지 않으면 빈 튜플을 반환한다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 근거가 부족하면 원래 자료와 지적을 유지한다.

## 호출 정의

```python
def _status_chars(page: LayoutPage, grid: TableCandidate, excluded: set[str]) -> tuple[Char, ...]:
    ...
```

암묵적인 수신 객체는 없다. 매개변수는 선언 순서대로 사용하며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 혼자 한 쪽을 차지하는 03:02 후보가 있는 쪽이다.
- `grid`
  - 타입: `TableCandidate`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 해당 본체의 인쇄 격자다.
- `excluded`
  - 타입: `set[str]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 쪽 번호·절 등 배정하면 안 되는 문자 ID다.

## 반환값

- 정확한 타입: `tuple[Char, ...]`
- 바깥 두 열 안의 수평 문자들을 원문 ID 순서로 반환한다.
- 위치·방향·순서가 맞지 않으면 빈 튜플을 반환한다.

## 상태·외부 변화

입력과 하위 객체를 변경하지 않는다. 호출별 지역 자료만 사용하고 외부에 저장하지 않는다.

## 상세 동작

1. 그림이나 별도 표제가 없고 표가 쪽 높이의 12% 이내에서 시작해 85% 이후에 끝나는지 본다.
2. 표와 같은 높이의 문자 모두가 표 안쪽의 대상 원문이어야 한다. 금지된 문자·회전·여러 글자 묶음을 거른다.
3. 쪽 문자 번호 순서로 정렬한 뒤 시작 번호부터 하나씩 증가하는지 확인한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| status-chars-01 정상 | 머리 없는 03:02 한 행과 설명의 안표 | 높이 안에 인쇄된 모든 글자를 반환한다. | 원문 문자 ID와 순서를 독립 대조한다. |
| status-chars-02 경계·실패 | 중간 문자를 제외하거나 옆 문단을 추가한 경우 | 빈 결과다. | 위치와 제외 ID를 하나씩 바꾼다. |
