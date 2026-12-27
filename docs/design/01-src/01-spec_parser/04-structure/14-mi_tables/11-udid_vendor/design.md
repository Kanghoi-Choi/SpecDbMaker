# spec_parser.structure.mi_tables.udid_vendor 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.mi_tables.udid_vendor`
- 구현 위치: [../../../../../../../src/spec_parser/structure/mi_tables.py](../../../../../../../src/spec_parser/structure/mi_tables.py)
- 동작: UDID의 업체별 ID 안에서 비트 표와 형식 값 표의 겹친 경계를 복원한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md)의 Python 3.12 가상환경을 사용한다. 길이와 좌표의 단위는 포인트이다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 읽은 문자와 배치
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 원래 검출된 외곽과 칸
- [../03-_inset_cells/design.md](../03-_inset_cells/design.md)의 안팎 격자의 인쇄 경계 판독
- [../05-_projected_tables/design.md](../05-_projected_tables/design.md)의 기존 후보와 인쇄 격자의 대응
- [../09-_vendor_fills/design.md](../09-_vendor_fills/design.md)의 형식 설명과 값 배경 판정
- [../10-_vendor_fields/design.md](../10-_vendor_fields/design.md)의 비트·값과 공백의 소속 판정

## 사용 조건과 보장

- 사용 전 조건: 한 쪽의 UDID 표제·출처와 주변 영역을 먼저 확인하고 격자 후보 및 그 안의 모든 문자와 인쇄 사각형을 전달한다.
- 정상 완료 시 보장: 바깥 2행 3열, 안쪽 3행 2열과 5행 2열의 칸을 각각 행 우선 순서로 돌려준다.
- 실패 시 보장: 근거가 부족하면 빈 튜플을 돌려준다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 입력 자료를 보존하고 판독을 보류하면 기존 후보를 사용한다.

## 호출 정의

```python
def udid_vendor(
    table: TableCandidate, frames: tuple[Box, ...], chars: tuple[Char, ...],
) -> tuple[tuple[Box, ...], ...]:
    ...
```

암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `table`
  - 타입: `TableCandidate`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 분리 전의 원래 검출 후보 하나
- `frames`
  - 타입: `tuple[Box, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 배경과 반복된 모서리를 포함한 모든 사각형을 인쇄 순서대로 담은 튜플
- `chars`
  - 타입: `tuple[Char, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 작은 공백까지 포함한 원문 문자 전체를 식별자 순으로 나열한 튜플

## 반환값

- 정확한 타입: `tuple[tuple[Box, ...], ...]`
- 바깥 2행 3열, 안쪽 3행 2열과 5행 2열의 칸을 각각 행 우선 순서로 돌려준다.
- 근거가 부족하면 빈 튜플을 돌려준다.

## 상태·외부 변화

입력과 그 내부 자료를 변경하지 않는다. 파일이나 네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 원문 좌표 네 개로 나타낸 영역 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 읽은 문자와 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md) | `TableCandidate` 원래 검출된 외곽과 칸 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../03-_inset_cells/design.md](../03-_inset_cells/design.md) | 안팎 격자의 인쇄 경계 판독 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../03-_inset_cells/design.md](../03-_inset_cells/design.md) | 안팎 격자의 인쇄 경계 판독 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../05-_projected_tables/design.md](../05-_projected_tables/design.md) | 기존 후보와 인쇄 격자의 대응 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../05-_projected_tables/design.md](../05-_projected_tables/design.md) | 기존 후보와 인쇄 격자의 대응 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../09-_vendor_fills/design.md](../09-_vendor_fills/design.md) | 형식 설명과 값 배경 판정 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../09-_vendor_fills/design.md](../09-_vendor_fills/design.md) | 형식 설명과 값 배경 판정 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../10-_vendor_fields/design.md](../10-_vendor_fields/design.md) | 비트·값과 공백의 소속 판정 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../10-_vendor_fields/design.md](../10-_vendor_fields/design.md) | 비트·값과 공백의 소속 판정 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 한 후보 22칸과 사각형 150개를 요구한다. 다음 구간은 0부터 시작하며 끝 번호를 포함하지 않는다. 반두께 0.36으로 `[:19]`와 `[130:]`에서 바깥 3열 2행을, `[19:33]`과 `[107:130]`에서 중간 2열 3행을 읽는다.
2. 값 표는 `[38:52]`로 시작한다. 52부터 12개씩 네 묶음에서 앞 네 장은 `[33:38]`의 설명 배경 뒤에 붙이고 나머지 여덟 장은 값 표에 붙인다. 끝의 `[100:107]`까지 포함해 2열 5행을 구한다.
3. 세 격자를 검출 위치로 되돌려 한 후보의 외곽과 칸 전부를 대조한 다음 31:30의 배경, 세 격자의 원문 순서와 소속을 검사한다. 한 조건이라도 맞지 않으면 보류한다.
4. 값 표의 오른쪽이 중간 표보다 2.64만큼 나왔고 바깥 표 안에 있어야 한다. 차이의 허용치는 0.025에 수치 오차 10억분의 1을 더한다. 줄인 뒤에도 설명 열의 너비는 양수여야 한다.
5. 값 표 높이 전체에서 두 오른쪽 선 사이에 닿거나 겹치는 문자 상자가 하나라도 있으면 보류한다. 빈 여백만 확인되면 값 표 각 칸의 오른쪽을 중간 표 오른쪽 이내로 제한해 세 격자를 돌려준다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| vendor-grid 인쇄 원문 | 오른쪽과 밑변이 평균 위치에 놓인 22칸 | 바깥·비트·값 표를 각각 분리 | 서로 분리된 대조판의 칸, 원문 번호, 설명 소속을 확인한다. |
| vendor-grid 보류 | 사각형 한 장이 다르거나 여백에 닿는 글자가 있음 | 빈 튜플 | 세 격자의 선과 여백 접점, 검출 칸 중 하나씩 바꾸어 확인한다. |
