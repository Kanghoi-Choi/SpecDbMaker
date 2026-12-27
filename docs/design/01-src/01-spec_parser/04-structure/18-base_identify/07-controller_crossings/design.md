# spec_parser.structure.base_identify.controller_crossings 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.base_identify.controller_crossings`
- 구현 위치: [../../../../../../../src/spec_parser/structure/base_identify.py](../../../../../../../src/spec_parser/structure/base_identify.py)
- 동작: 바깥 세로선에 닿거나 선을 넘는 설명 칸의 글자를 찾는다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다. 가시 쪽의 좌표와 거리는 포인트 단위다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 계약을 따른다.
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` 계약을 따른다.
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 같은 원문에서 얻은 자료를 원래 순서와 좌표로 전달한다.
- 정상 완료 시 보장: 본표의 오른쪽 선에 걸린 비공백 문자만 반환한다.
- 실패 시 보장: 대상 격자 또는 선 넘김이 없으면 빈 튜플이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 근거가 부족하면 원래 자료와 지적을 유지한다.

## 호출 정의

```python
def controller_crossings(parts: tuple[TableCandidate, ...], box: Box, chars: tuple[Char, ...]) -> tuple[Char, ...]:
    ...
```

암묵적인 수신 객체는 없다. 매개변수는 선언 순서대로 사용하며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `parts`
  - 타입: `tuple[TableCandidate, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 첫 항목이 실제 바깥 인쇄선인 후보들이다.
- `box`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 글자가 속한 현재 격자의 범위다.
- `chars`
  - 타입: `tuple[Char, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 포함된 안표를 합친 해당 격자의 원문 문자다.

## 반환값

- 정확한 타입: `tuple[Char, ...]`
- 본표의 오른쪽 선에 걸린 비공백 문자만 반환한다.
- 대상 격자 또는 선 넘김이 없으면 빈 튜플이다.

## 상태·외부 변화

입력과 하위 객체를 변경하지 않는다. 호출별 지역 자료만 사용하고 외부에 저장하지 않는다.

## 상세 동작

1. 본표보다 7 초과 7.3 미만으로 돌출한 안표만 확인한다.
2. 바깥 세로선 중심에서 두께 절반인 0.24를 뺀 위치보다 오른쪽에 끝나는 비공백 문자를 반환한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| controller-crossings-01 정상 | 바깥 선을 넘은 CTRATT 설명과 공백 | 문자가 걸친 위치만 포함된다. | 원문 ID를 해당 칸의 근거와 대조한다. |
| controller-crossings-02 경계·실패 | 안표가 더 좁거나 공백만 해당함 | 빈 결과 | AVSCC와 APSTA의 오른쪽 선 및 공백을 확인한다. |
