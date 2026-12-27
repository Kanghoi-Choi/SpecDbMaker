# spec_parser.structure.base_tables.limit_parts 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.base_tables.limit_parts`
- 구현 위치: [../../../../../../../src/spec_parser/structure/base_tables.py](../../../../../../../src/spec_parser/structure/base_tables.py)
- 동작: 쪽 경계에 나뉜 첫 전력 제한 예시의 칸과 각 쪽의 연속 문자 ID를 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다. 가시 쪽의 좌표와 거리는 포인트 단위다.

## 참조 계약

- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 계약을 따른다.
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 계약을 따른다.
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 계약을 따른다.
- [../15-_limit_columns/design.md](../15-_limit_columns/design.md)에 따라 인접 쪽의 상태 행과 여덟 열의 위치에서 전력 제한 표의 위아래 칸을 구한다.
- [../17-_limit_part/design.md](../17-_limit_part/design.md)에 따라 한 쪽에 인쇄된 전력 설정·상태·결과 열의 칸별 원문을 확인한다.
- [../18-_limit_neighbors/design.md](../18-_limit_neighbors/design.md)에 따라 첫 전력 제한 예시와 다음 쪽의 주석·두 번째 표제를 대조한다.

## 사용 조건과 보장

- 사용 전 조건: 전체 NVMe Base 범위의 표 추출에 실패하지 않은 인접 쪽들을 전달한다.
- 정상 완료 시 보장: 확인한 두 후보를 쪽 순으로 반환한다.
- 실패 시 보장: 확신할 수 없으면 빈 튜플이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 근거가 부족하면 원래 자료와 지적을 유지한다.

## 호출 정의

```python
def limit_parts(
    left: LayoutPage, right: LayoutPage, title: Line, excluded: set[str],
) -> tuple[TableCandidate, ...]:
    ...
```

암묵적인 수신 객체는 없다. 매개변수는 선언 순서대로 사용하며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `left`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 첫 예시 제목과 머리가 있는 쪽이다.
- `right`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 남은 네 상태와 주석이 있는 바로 다음 쪽이다.
- `title`
  - 타입: `Line`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 첫 번째 예시 표제다.
- `excluded`
  - 타입: `set[str]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 두 쪽의 머리말·꼬리말·절 제목 등 제외 문자 ID다.

## 반환값

- 정확한 타입: `tuple[TableCandidate, ...]`
- 확인한 두 후보를 쪽 순으로 반환한다.
- 확신할 수 없으면 빈 튜플이다.

## 상태·외부 변화

입력과 하위 객체를 변경하지 않는다. 호출별 지역 자료만 사용하고 외부에 저장하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../15-_limit_columns/design.md](../15-_limit_columns/design.md) | 인접 쪽의 상태 행과 여덟 열의 위치에서 전력 제한 표의 위아래 칸을 구한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../15-_limit_columns/design.md](../15-_limit_columns/design.md) | 인접 쪽의 상태 행과 여덟 열의 위치에서 전력 제한 표의 위아래 칸을 구한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |
| [../17-_limit_part/design.md](../17-_limit_part/design.md) | 한 쪽에 인쇄된 전력 설정·상태·결과 열의 칸별 원문을 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../17-_limit_part/design.md](../17-_limit_part/design.md) | 한 쪽에 인쇄된 전력 설정·상태·결과 열의 칸별 원문을 확인한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |
| [../18-_limit_neighbors/design.md](../18-_limit_neighbors/design.md) | 첫 전력 제한 예시와 다음 쪽의 주석·두 번째 표제를 대조한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../18-_limit_neighbors/design.md](../18-_limit_neighbors/design.md) | 첫 전력 제한 예시와 다음 쪽의 주석·두 번째 표제를 대조한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |

## 상세 동작

1. 같은 크기의 두 쪽에서 아래쪽 표제와 뒤쪽 맨 위 두 격자를 선택한다.
2. 쪽 사이에 같은 전력 예시가 이어지는지 표제·주석과 위아래 열·셀별 원문으로 확인한다.
3. 표제와 첫 세 상태, 이어지는 네 상태의 연속 문자 ID를 쪽별로 대조한다. 화살표와 다른 영역의 충돌은 호출자가 별도로 확인한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| limit-parts-01 정상 | 상태 0~2와 3~6이 나뉜 첫 예시 | 앞 여섯 행과 뒤 네 행 | 원문과 온전한 대조판의 행·열·문자 순서를 비교한다. |
| limit-parts-02 경계·실패 | 다음 쪽 누락 또는 상태 영역의 제외 문자 | 빈 결과 | 각 쪽의 한 문자씩 제외한다. |
