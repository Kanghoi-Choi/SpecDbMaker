# spec_parser.structure.base_fields._field_body 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.base_fields._field_body`
- 구현 위치: [../../../../../../../src/spec_parser/structure/base_fields.py](../../../../../../../src/spec_parser/structure/base_fields.py)
- 동작: 한 행으로 쪽을 채운 무제 격자의 직접 문자 ID를 대조한다.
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
- 정상 완료 시 보장: 모든 본문이 한 행에 있고 수평이며 연속할 때 문자 ID 순으로 반환한다.
- 실패 시 보장: 격자를 벗어난 글자, 중간에 빠진 글자나 회전이 있으면 빈 튜플이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 근거가 부족하면 원래 자료와 지적을 유지한다.

## 호출 정의

```python
def _field_body(page: LayoutPage, outer: TableCandidate, excluded: set[str]) -> tuple[Char, ...]:
    ...
```

암묵적인 수신 객체는 없다. 매개변수는 선언 순서대로 사용하며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 표제를 반복하지 않은 한 쪽이다.
- `outer`
  - 타입: `TableCandidate`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 세로로 쪽을 채우는 바깥 격자다.
- `excluded`
  - 타입: `set[str]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 배정하지 않을 원문 ID다.

## 반환값

- 정확한 타입: `tuple[Char, ...]`
- 모든 본문이 한 행에 있고 수평이며 연속할 때 문자 ID 순으로 반환한다.
- 격자를 벗어난 글자, 중간에 빠진 글자나 회전이 있으면 빈 튜플이다.

## 상태·외부 변화

입력과 하위 객체를 변경하지 않는다. 호출별 지역 자료만 사용하고 외부에 저장하지 않는다.

## 상세 동작

1. 바깥 선이 쪽 높이의 12% 위에서 시작해 85% 아래에서 끝나는지 확인한다.
2. 제외 원문이 안쪽에 없는지 대조한 뒤 남은 글자가 모두 경계 안에 있는지 확인한다.
3. 현재 쪽의 첫 직접 문자부터 끊기지 않는 ID와 방향을 대조한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| field-body-01 정상 | 한 행이 쪽의 본문을 모두 채우는 ONCS | 연속된 직접 문자를 반환한다. | 원문 ID와 쪽의 다른 요소를 비교한다. |
| field-body-02 경계·실패 | 바깥에 본문 한 글자가 있거나 안에 제외 문자가 있다. | 빈 튜플이다. | 제외 순서와 경계를 바꿔 본다. |
