# spec_parser.structure.spdm_tables.continued_parts 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.spdm_tables.continued_parts`
- 구현 위치: [../../../../../../../src/spec_parser/structure/spdm_tables.py](../../../../../../../src/spec_parser/structure/spdm_tables.py)
- 동작: 시간표나 알고리즘 요청의 실제 표제부터 마지막 필드까지 인쇄 증거가 완전한 구획을 모은다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출
- 분해 검토: 각 표제에 대응하는 쪽들을 순서대로 대조하고 모든 충돌을 검사한 다음 한꺼번에 등록한다. 인쇄 격자와 필드별 판정은 각각 별도 함수에 분리한다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md)의 Python 3.12 가상환경을 사용한다. 가시 쪽의 길이와 좌표 단위는 포인트다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage`의 원문 위치와 자료 구조를 참조한다.
- [../12-tablepart/design.md](../12-tablepart/design.md)의 원래 후보·인쇄 행·칸별 근거를 함께 보존하는 TablePart 자료형을 참조한다.
- [../15-_table_part/design.md](../15-_table_part/design.md)에 따라 표제 바로 뒤 또는 쪽 맨 위의 한 후보에서 이웃 개체와 충돌하지 않는 인쇄 칸만 채택한다.
- [../18-_part_sequence/design.md](../18-_part_sequence/design.md)에 따라 반복 머리와 각 열을 확인하고 새로 시작하는 행과 설명만 계속되는 행을 구분한다.

## 사용 조건과 보장

- 사용 전 조건: 여백 번호와 무번호 표제를 처리하는 SPDM 쪽 모음을 전달한다.
- 정상 완료 시 보장: 표제에서 마지막 필드까지 확인된 구획만 쪽 번호별로 반환한다.
- 실패 시 보장: 한 쪽이라도 모호하면 해당 연속 표 전체를 생략한다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 판정 범위 밖의 원래 후보와 검수 근거를 유지한다.

## 호출 정의

```python
def continued_parts(
    pages: dict[int, LayoutPage], failures: set[int], headings: set[str],
) -> dict[int, TablePart]:
    ...
```

암묵적인 수신 객체가 없다. 인자는 선언한 순서에 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `pages`
  - 타입: `dict[int, LayoutPage]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 원래 쪽 번호를 키로 하는 배치 모음
- `failures`
  - 타입: `set[int]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 표 추출에 실패한 쪽 번호 집합
- `headings`
  - 타입: `set[str]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 절 제목이 이미 사용하는 원문 문자 ID

## 반환값

- 정확한 타입: `dict[int, TablePart]`
- 표제에서 마지막 필드까지 확인된 구획만 쪽 번호별로 반환한다.
- 한 쪽이라도 모호하면 해당 연속 표 전체를 생략한다.

## 상태·외부 변화

입력과 그 내부 객체를 변경하지 않는다. 호출별 지역 자료만 만들며 파일·네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage`의 원문 위치와 자료 구조 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../12-tablepart/design.md](../12-tablepart/design.md) | 원래 후보·인쇄 행·칸별 근거를 함께 보존하는 TablePart | 계약 확정·선언 준비 | 구현 착수 전 |
| [../15-_table_part/design.md](../15-_table_part/design.md) | 표제 바로 뒤 또는 쪽 맨 위의 한 후보에서 이웃 개체와 충돌하지 않는 인쇄 칸만 채택한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../15-_table_part/design.md](../15-_table_part/design.md) | 표제 바로 뒤 또는 쪽 맨 위의 한 후보에서 이웃 개체와 충돌하지 않는 인쇄 칸만 채택한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../18-_part_sequence/design.md](../18-_part_sequence/design.md) | 반복 머리와 각 열을 확인하고 새로 시작하는 행과 설명만 계속되는 행을 구분한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../18-_part_sequence/design.md](../18-_part_sequence/design.md) | 반복 머리와 각 열을 확인하고 새로 시작하는 행과 설명만 계속되는 행을 구분한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 회전 없는 굵은 표제 후보가 하나인 쪽에서 시작한다. 번호가 있는 Timing specification for SPDM messages는 7쪽, NEGOTIATE_ALGORITHMS request message format은 5쪽을 확인한다. 누락·추출 실패·다른 구획과의 중복은 거부한다.
2. 모든 구획과 머리·필드를 대조한다. 첫 인쇄 행과 표제 사이에는 글자가 없고 간격이 글자 크기 두 배 미만이어야 한다. 시간표는 중심, 요청은 왼끝을 2 이내로 맞춘다.
3. 표제의 원문과 표시가 일치해야 하며 표제와 칸에 절 제목, 여백 번호, 제외 근거가 겹치면 거부한다.
4. 다음 쪽 머리 뒤 첫 칸이 비어 있으면 앞쪽 마지막 행의 분할을 기록한다. 머리만 검출된 쪽은 반드시 뒷부분에 이어져야 한다. 원래 표 후보는 유지한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| continued_parts-01 정상 | 가운데 정렬 시간표와 왼쪽 정렬 요청 | 모든 검증된 구획과 분할 표시 | 연속 7쪽과 5쪽의 인쇄 열·근거를 대조한다. |
| continued_parts-02 보류 | 중간 쪽 누락·다른 제목·여백 또는 절과 충돌 | 해당 표의 모든 구획 제외 | 일부만 복원되지 않는지 확인한다. |
