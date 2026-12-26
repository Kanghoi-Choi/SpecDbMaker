# spec_parser.structure.compose._storage_heading 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._storage_heading`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: Storage Tag Check 표의 이중 세로선과 실제 문자를 대조해 누락된 Bits 머리 칸을 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선 조각과 방향
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 읽은 문자와 배치
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 쪽의 배치와 원문 후보
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 원문 격자와 표의 칸 후보
- [../87-_plain_rows/design.md](../87-_plain_rows/design.md)의 기존 세 칸과 누락 칸의 격자 대조
- [../396-_command_table_chars/design.md](../396-_command_table_chars/design.md)의 표제와 원문 줄 순서 확인
- [../88-_bit_border/design.md](../88-_bit_border/design.md)의 단위 칸의 네 변 확인
- [../94-_cell_dividers/design.md](../94-_cell_dividers/design.md)의 머리 칸을 관통하는 음영 획 확인

## 사용 조건과 보장

- 사용 전 조건: 전체 NVM Command Set에서 다른 후보와 겹치지 않고 기존 세 단위 칸에서 빠진 한 칸을 구할 수 있다.
- 정상 완료 시 보장: 지정한 모든 조건을 만족할 때에만 참이다.
- 실패 시 보장: 근거가 모자라거나 충돌하면 거짓이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 변을 대조할 때만 실제 인쇄 폭을 쓰고 결과에 쓰는 원래 표와 칸의 경계는 보존한다.

## 호출 정의

```python
def _storage_heading(
    page: LayoutPage, box: Box, cells: tuple[Box | None, ...], gap: Box, excluded: set[str],
) -> bool:
    ...
```

모듈 함수이므로 암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 표 후보와 원래 선, 캡션 줄 및 문자를 가진 해당 쪽
- `box`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 한 개의 표로 확정한 원래 외곽
- `cells`
  - 타입: `tuple[Box | None, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 검출된 세 칸의 원래 좌표
- `gap`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 빠진 첫 행의 첫째 열에서 기존 축이 만드는 칸
- `excluded`
  - 타입: `set[str]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 절 제목과 이미 제외된 글자 번호

## 반환값

- 정확한 타입: `bool`
- 지정한 모든 조건을 만족할 때에만 참이다.
- 근거가 모자라거나 충돌하면 거짓이다.

## 상태·외부 변화

입력과 그 내부 자료를 변경하지 않는다. 파일이나 네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 원문 좌표 네 개로 나타낸 영역 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge` 선 조각과 방향 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 읽은 문자와 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage` 쪽의 배치와 원문 후보 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md) | `TableCandidate` 원문 격자와 표의 칸 후보 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../87-_plain_rows/design.md](../87-_plain_rows/design.md) | 기존 세 칸과 누락 칸의 격자 대조 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../87-_plain_rows/design.md](../87-_plain_rows/design.md) | 기존 세 칸과 누락 칸의 격자 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../396-_command_table_chars/design.md](../396-_command_table_chars/design.md) | 표제와 원문 줄 순서 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../396-_command_table_chars/design.md](../396-_command_table_chars/design.md) | 표제와 원문 줄 순서 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../88-_bit_border/design.md](../88-_bit_border/design.md) | 단위 칸의 네 변 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../88-_bit_border/design.md](../88-_bit_border/design.md) | 단위 칸의 네 변 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../94-_cell_dividers/design.md](../94-_cell_dividers/design.md) | 머리 칸을 관통하는 음영 획 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../94-_cell_dividers/design.md](../94-_cell_dividers/design.md) | 머리 칸을 관통하는 음영 획 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 후보 한 개의 원래 세 칸과 표의 왼쪽 위인 누락 칸으로 [../87-_plain_rows/design.md](../87-_plain_rows/design.md)의 단위 격자를 완성한다. [../396-_command_table_chars/design.md](../396-_command_table_chars/design.md)에서 Storage Tag Check Definition 표제 다음의 연속된 원문을 받는다.
2. 아래 행의 위아래 끝과 0.5포인트 미만으로 맞는 세로선 여섯 개가 있어야 한다. 이 선들은 0.72포인트 간격을 0.01포인트 이내로 유지하고 같은 자리에 머리행도 감싼다. 테두리 중심은 가운데 경계와 0.01포인트 미만으로 맞고, 두 바깥쪽은 후보 경계로부터 2포인트 초과 3포인트 미만 안쪽이어야 한다. 이 세로선 대조에서 양 끝과 겹선 간격 및 중심의 경곗값과 10억분의 1포인트 이내로 차이가 나는 수치는 해당 경곗값과 같게 본다.
3. 원래 행과 가운데 경계는 유지한다. 대조용 네 칸의 좌우 끝만 실제 중심에 맞춘 뒤 [../88-_bit_border/design.md](../88-_bit_border/design.md)로 각 칸의 네 변을 확인하고 [../94-_cell_dividers/design.md](../94-_cell_dividers/design.md)로 각 머리의 음영 안쪽에 양옆 선이 있는지 확인한다.
4. 굵은 Bits와 Description, 00과 Storage Tag Check의 설명이 공백까지 각각 해당 칸 안에 있어야 한다. 설명의 시작과 끝, Storage Tag Size (STS) 문구도 확인한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| storage-bit | 세 개의 겹선과 00 비트, 양쪽 음영과 설명이 있는 2행 2열 표 | 누락된 왼쪽 머리 칸만 참 | 실제 후보 폭과 인쇄 폭 차이, 모든 문자와 겹선의 원래 좌표를 대조한다. |
| storage-bit-stop | 세로선이 빠지거나 간격·열·비트·표제·설명·글자 위치가 다름 | 거짓 | 변경 항목별 회귀와 다른 표·절·그림의 원래 위치를 확인한다. |
