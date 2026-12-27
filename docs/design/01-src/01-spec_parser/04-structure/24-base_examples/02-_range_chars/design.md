# spec_parser.structure.base_examples._range_chars 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.base_examples._range_chars`
- 구현 위치: [../../../../../../../src/spec_parser/structure/base_examples.py](../../../../../../../src/spec_parser/structure/base_examples.py)
- 동작: 표제와 본문 전체에서 원문 ID·방향과 제외 범위를 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다. 가시 쪽의 좌표와 거리는 포인트 단위다.

## 참조 계약

- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` 계약을 따른다.
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 계약을 따른다.
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 계약을 따른다.
- [../01-_range_title/design.md](../01-_range_title/design.md)에 따라 예시의 표제 한 줄 또는 두 줄에서 실제 번호와 내부 인용을 구분한다.

## 사용 조건과 보장

- 사용 전 조건: 같은 원문에서 얻은 자료를 원래 순서와 좌표로 전달한다.
- 정상 완료 시 보장: 표제 이후 바깥 표와 안표의 원문 문자 순서다.
- 실패 시 보장: 표제 간격·본문·문자·사진의 충돌이 있을 때 빈 튜플이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 근거가 부족하면 원래 자료와 지적을 유지한다.

## 호출 정의

```python
def _range_chars(
    page: LayoutPage, candidate: TableCandidate, grid: TableCandidate, excluded: set[str],
) -> tuple[Char, ...]:
    ...
```

암묵적인 수신 객체는 없다. 매개변수는 선언 순서대로 사용하며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 페이지 원문과 표제 줄이다.
- `candidate`
  - 타입: `TableCandidate`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 검출된 한 표다.
- `grid`
  - 타입: `TableCandidate`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 인쇄선에서 구분한 바깥 세 열 격자다.
- `excluded`
  - 타입: `set[str]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 머리말 등에서 이미 쓴 문자 ID다.

## 반환값

- 정확한 타입: `tuple[Char, ...]`
- 표제 이후 바깥 표와 안표의 원문 문자 순서다.
- 표제 간격·본문·문자·사진의 충돌이 있을 때 빈 튜플이다.

## 상태·외부 변화

입력과 하위 객체를 변경하지 않는다. 호출별 지역 자료만 사용하고 외부에 저장하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../01-_range_title/design.md](../01-_range_title/design.md) | 예시의 표제 한 줄 또는 두 줄에서 실제 번호와 내부 인용을 구분한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../01-_range_title/design.md](../01-_range_title/design.md) | 예시의 표제 한 줄 또는 두 줄에서 실제 번호와 내부 인용을 구분한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |

## 상세 동작

1. 위 20 미만에 인쇄된 한 줄 또는 두 줄 표제를 확인한다. 밑줄과 머리 사이 간격은 4.44~4.7 또는 6.25~6.34 사이다.
   - 위치와 간격의 양 끝은 10⁻⁹ 이내의 연산 오차까지 제외한다.
2. 같은 범위에 이미지가 있으면 제외한다. 문자의 중심이 바깥 격자 안에 있는 것만 번호 순서로 고른다.
3. 첫 표제 ID에서 본문 끝까지 원문 번호가 하나씩 이어지며 가로 방향 한 글자씩인지 확인한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| range-chars-01 정상 | 두 줄 표제와 머리 및 안표가 연속한다. | 표제를 뺀 본문 문자만 반환한다. | 표제 맨 끝과 머리 첫 글자의 ID를 대조한다. |
| range-chars-02 경계·실패 | 머리와 표제 사이 다른 문자 또는 제외된 ID | 빈 튜플이다. | 표제 사이의 빈틈과 누락·겹침 반례를 확인한다. |
