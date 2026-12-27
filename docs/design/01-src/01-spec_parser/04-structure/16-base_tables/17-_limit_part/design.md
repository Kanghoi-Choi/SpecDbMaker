# spec_parser.structure.base_tables._limit_part 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.base_tables._limit_part`
- 구현 위치: [../../../../../../../src/spec_parser/structure/base_tables.py](../../../../../../../src/spec_parser/structure/base_tables.py)
- 동작: 한 쪽에 인쇄된 전력 설정·상태·결과 열의 칸별 원문을 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다. 가시 쪽의 좌표와 거리는 포인트 단위다.

## 참조 계약

- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` 계약을 따른다.
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 계약을 따른다.
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 계약을 따른다.
- [../16-_limit_middle/design.md](../16-_limit_middle/design.md)에 따라 호스트 설정과 그 아래 빈 영역을 감싼 사각형을 대조한다.

## 사용 조건과 보장

- 사용 전 조건: 같은 원문에서 얻은 자료를 원래 순서와 좌표로 전달한다.
- 정상 완료 시 보장: 칸 순서대로 확인한 해당 쪽의 모든 원문 문자다.
- 실패 시 보장: 문자·칸·그림·중앙 배경이 다르면 빈 튜플이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 근거가 부족하면 원래 자료와 지적을 유지한다.

## 호출 정의

```python
def _limit_part(
    page: LayoutPage, grid: TableCandidate, excluded: set[str], head: bool,
) -> tuple[Char, ...]:
    ...
```

암묵적인 수신 객체는 없다. 매개변수는 선언 순서대로 사용하며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 입력 원문 쪽이다.
- `grid`
  - 타입: `TableCandidate`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 쪽에 맞게 구성한 위·아래 후보 중 하나다.
- `excluded`
  - 타입: `set[str]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 양쪽에서 제외한 머리말·절 제목 등의 문자 ID 집합이다.
- `head`
  - 타입: `bool`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 설정과 머리가 있는 윗부분이면 참이다.

## 반환값

- 정확한 타입: `tuple[Char, ...]`
- 칸 순서대로 확인한 해당 쪽의 모든 원문 문자다.
- 문자·칸·그림·중앙 배경이 다르면 빈 튜플이다.

## 상태·외부 변화

입력과 하위 객체를 변경하지 않는다. 호출별 지역 자료만 사용하고 외부에 저장하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../16-_limit_middle/design.md](../16-_limit_middle/design.md) | 호스트 설정과 그 아래 빈 영역을 감싼 사각형을 대조한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../16-_limit_middle/design.md](../16-_limit_middle/design.md) | 호스트 설정과 그 아래 빈 영역을 감싼 사각형을 대조한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |

## 상세 동작

1. 인쇄 높이 안의 문자를 원래 순서대로 모으고 제외된 문자·회전·글꼴·겹친 이미지를 확인한다.
2. 설정과 전력 제한의 앞 세 상태, 뒤 네 상태의 전력과 결과를 각각 비교한다. 중앙 열은 선과 배경을 추가 확인한다.
3. 행·열 우선으로 읽은 글자가 중복과 누락 없이 원래 순서와 같아야 한다. 아래쪽 2·3·6·7열에는 글자가 없어야 한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| limit-part-01 정상 | 여덟 열 두 조각 | 위 250자, 아래 51자 | 머리와 전력 값별 공백을 대조한다. |
| limit-part-02 경계·실패 | 상태 3 첫 결과를 빠뜨리거나 원문 정렬이 다름 | 빈 결과 | 첫 상태와 끝 상태의 값을 바꾼다. |
