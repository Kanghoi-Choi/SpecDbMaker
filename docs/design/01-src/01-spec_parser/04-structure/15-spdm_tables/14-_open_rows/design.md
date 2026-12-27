# spec_parser.structure.spdm_tables._open_rows 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.spdm_tables._open_rows`
- 구현 위치: [../../../../../../../src/spec_parser/structure/spdm_tables.py](../../../../../../../src/spec_parser/structure/spdm_tables.py)
- 동작: 전폭 아래선이 없는 한 행에서 세로선 쌍의 짧은 끝선과 칸 배경을 대조한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md)의 Python 3.12 가상환경을 사용한다. 가시 쪽의 길이와 좌표 단위는 포인트다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box`의 원문 위치와 자료 구조를 참조한다.
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate`의 원문 위치와 자료 구조를 참조한다.
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage`의 원문 위치와 자료 구조를 참조한다.
- [../13-_filled_cells/design.md](../13-_filled_cells/design.md)에 따라 세로선 끝까지 같은 높이로 채워진 머리와 본문 각 칸의 배경 네 변을 확인한다.

## 사용 조건과 보장

- 사용 전 조건: 머리 한 행만 검출한 4열 또는 5열 후보를 전달한다.
- 정상 완료 시 보장: 머리와 그 아래 한 행을 인쇄선의 중심으로 재구성한 두 행을 반환한다.
- 실패 시 보장: 아래쪽이나 내부 구획이 불명확하면 빈 튜플이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 판정 범위 밖의 원래 후보와 검수 근거를 유지한다.

## 호출 정의

```python
def _open_rows(page: LayoutPage, candidate: TableCandidate, columns: int) -> tuple[tuple[Box, ...], ...]:
    ...
```

암묵적인 수신 객체가 없다. 인자는 선언한 순서에 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 대상의 인쇄선·원문 문자·여백 번호를 보존한 한 쪽
- `candidate`
  - 타입: `TableCandidate`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 한 쪽의 원래 검출 후보. 칸 순서와 외곽을 보존한다.
- `columns`
  - 타입: `int`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 원문과 대조할 열 수

## 반환값

- 정확한 타입: `tuple[tuple[Box, ...], ...]`
- 머리와 그 아래 한 행을 인쇄선의 중심으로 재구성한 두 행을 반환한다.
- 아래쪽이나 내부 구획이 불명확하면 빈 튜플이다.

## 상태·외부 변화

입력과 그 내부 객체를 변경하지 않는다. 호출별 지역 자료만 만들며 파일·네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box`의 원문 위치와 자료 구조 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md) | `TableCandidate`의 원문 위치와 자료 구조 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage`의 원문 위치와 자료 구조 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../13-_filled_cells/design.md](../13-_filled_cells/design.md) | 세로선 끝까지 같은 높이로 채워진 머리와 본문 각 칸의 배경 네 변을 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../13-_filled_cells/design.md](../13-_filled_cells/design.md) | 세로선 끝까지 같은 높이로 채워진 머리와 본문 각 칸의 배경 네 변을 확인한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 머리 위에서 시작해 쪽 높이 80%를 넘는 세로선 쌍이 열 수보다 한 쌍 많아야 한다. 원래 후보는 외곽의 좌우가 양끝 칸과 일치하는 같은 높이의 한 행이고 열 경계와 인쇄 중심의 차이가 2 이내여야 한다.
2. 간격 0.75인 모든 세로선 쌍이 90% 높이 전에 함께 끝나고 각 쌍의 끝이 짧은 가로 획으로 닫힘을 확인한다. 허용 오차는 0.001이다.
3. 표 너비를 채운 가로선은 머리 위아래의 0.75 간격 이중선 두 쌍만 있어야 한다. 끝선에서 0.375 위를 아래 경계로 삼고 머리부터 모든 칸의 배경을 확인한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _open_rows-01 정상 | 머리만 검출된 CT·WTMax 또는 BaseAsymAlgo | 2행 5열 또는 4열 | 행별 문자와 세로획의 실제 끝을 확인한다. |
| _open_rows-02 보류 | 세로선 끝 차이·중간 가로선·배경 누락 | 빈 튜플 | 하나씩 바꿔 결과를 확인한다. |
