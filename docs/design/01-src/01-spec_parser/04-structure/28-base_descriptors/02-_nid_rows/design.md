# spec_parser.structure.base_descriptors._nid_rows 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.base_descriptors._nid_rows`
- 구현 위치: [../../../../../../../src/spec_parser/structure/base_descriptors.py](../../../../../../../src/spec_parser/structure/base_descriptors.py)
- 동작: 종류별 값 표와 직접 바이트 설명의 문자 순서와 공백을 대조한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다. 가시 쪽의 좌표와 거리는 포인트 단위다.

## 참조 계약

- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` 계약을 따른다.
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 계약을 따른다.
- [../01-_nid_values/design.md](../01-_nid_values/design.md)에 따라 길이 열과 식별자별 정의를 대조해 4h의 역할을 구별한다.
- [../../16-base_tables/26-framed_values/design.md](../../16-base_tables/26-framed_values/design.md)에 따라 안쪽 원문까지 포함해 각 격자의 행·열 순서로 칸별 문자열을 대조한다.

## 사용 조건과 보장

- 사용 전 조건: 먼저 해당 형식의 칸 수와 원문 연속성을 확인한다.
- 정상 완료 시 보장: 두 격자의 직접 원문과 좁은 공백의 배정 및 인쇄 순서가 일치하면 참이다.
- 실패 시 보장: 순서가 바뀌었거나 누락·중복·다른 단위의 설명이면 거짓이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 근거가 부족하면 원래 자료와 지적을 유지한다.

## 호출 정의

```python
def _nid_rows(
    grids: tuple[TableCandidate, ...], chars: tuple[Char, ...], kind: str,
) -> bool:
    ...
```

암묵적인 수신 객체는 없다. 매개변수는 선언 순서대로 사용하며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `grids`
  - 타입: `tuple[TableCandidate, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 확인된 바이트와 값 표 후보 순서의 두 격자.
- `chars`
  - 타입: `tuple[Char, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 표제 뒤에서 연속한 원문 글자.
- `kind`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 한 쪽 전체·앞·뒤의 `whole`·`first`·`last` 구분.

## 반환값

- 정확한 타입: `bool`
- 두 격자의 직접 원문과 좁은 공백의 배정 및 인쇄 순서가 일치하면 참이다.
- 순서가 바뀌었거나 누락·중복·다른 단위의 설명이면 거짓이다.

## 상태·외부 변화

입력과 하위 객체를 변경하지 않는다. 호출별 지역 자료만 사용하고 외부에 저장하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../01-_nid_values/design.md](../01-_nid_values/design.md) | 길이 열과 식별자별 정의를 대조해 4h의 역할을 구별한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../01-_nid_values/design.md](../01-_nid_values/design.md) | 길이 열과 식별자별 정의를 대조해 4h의 역할을 구별한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |
| [../../16-base_tables/26-framed_values/design.md](../../16-base_tables/26-framed_values/design.md) | 안쪽 원문까지 포함해 각 격자의 행·열 순서로 칸별 문자열을 대조한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../16-base_tables/26-framed_values/design.md](../../16-base_tables/26-framed_values/design.md) | 안쪽 원문까지 포함해 각 격자의 행·열 순서로 칸별 문자열을 대조한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 안표의 문자 중심과 ID로 안쪽 값 표와 그 밖의 바이트 표를 나누고 두 표 안에서 직접 인쇄한 순서를 각각 확인한다.
2. 00 줄의 설명과 하위 격자가 이어지고 그 끝의 0.48포인트 공백은 실제 바깥 글자 한 자여야 한다. 앞 조각은 공백 없이 끝나며 뒤 조각은 바이트 번호가 없다.
3. 01부터의 길이·예약·식별자 필드와 안쪽 명칭, 예약 범위를 대조한다. 0.01포인트의 경계에서 10억분의 1까지 허용한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| nid-rows-01 정상 | 바깥 00 설명의 끝 공백과 안쪽 예약 행의 공백 두 개 | 참 | 위치·서체 크기·ID를 나란히 놓고 바이트와 값 순서를 대조한다. |
| nid-rows-02 경계·실패 | 마지막 공백 누락이나 잘못된 행 위치 | 거짓 | 인용·값 열·공백을 서로 옮긴 변형본을 대조한다. |
