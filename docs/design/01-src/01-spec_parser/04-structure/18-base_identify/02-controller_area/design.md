# spec_parser.structure.base_identify.controller_area 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.base_identify.controller_area`
- 구현 위치: [../../../../../../../src/spec_parser/structure/base_identify.py](../../../../../../../src/spec_parser/structure/base_identify.py)
- 동작: 바깥 다섯 열을 유지하면서 안표 끝까지 글자를 담는 영역을 구한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다. 가시 쪽의 좌표와 거리는 포인트 단위다.

## 참조 계약

- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 같은 원문에서 얻은 자료를 원래 순서와 좌표로 전달한다.
- 정상 완료 시 보장: 원래 열 수와 행 경계를 유지하고 마지막 열만 가장 먼 오른쪽까지 확장한다.
- 실패 시 보장: 확장할 필요가 없으면 첫 표를 그대로 반환한다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 근거가 부족하면 원래 자료와 지적을 유지한다.

## 호출 정의

```python
def controller_area(parts: tuple[TableCandidate, ...]) -> TableCandidate:
    ...
```

암묵적인 수신 객체는 없다. 매개변수는 선언 순서대로 사용하며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `parts`
  - 타입: `tuple[TableCandidate, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 첫 항목이 본표이고 모든 칸이 인쇄선으로 확인된 비어 있지 않은 격자열이다.

## 반환값

- 정확한 타입: `TableCandidate`
- 원래 열 수와 행 경계를 유지하고 마지막 열만 가장 먼 오른쪽까지 확장한다.
- 확장할 필요가 없으면 첫 표를 그대로 반환한다.

## 상태·외부 변화

입력과 하위 객체를 변경하지 않는다. 호출별 지역 자료만 사용하고 외부에 저장하지 않는다.

## 상세 동작

1. 바깥 경계와 안쪽 격자의 가장 오른쪽 좌표를 비교한다.
2. 오른쪽 끝이 더 먼 경우 마지막 열의 할당 범위를 그만큼 넓힌다. 실제 인쇄선은 원래 입력에 남긴다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| controller-area-01 정상 | CTRATT가 바깥선보다 7.2 더 나옴 | 표 마지막 열의 오른쪽 경계가 안표의 오른쪽과 일치한다. | 다른 네 열과 본표 인쇄선이 그대로인지 대조한다. |
| controller-area-02 경계·실패 | 모든 안표가 본체 안에 있음 | 원래 후보 | 객체 동일성을 확인한다. |
