# spec_parser.structure.compose._verify_header 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._verify_header`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: Verify 명령 표에서 빠진 설명 머리 칸의 음영·표제와 비트 구간을 원문으로 확인한다.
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
- [../87-_plain_rows/design.md](../87-_plain_rows/design.md)의 기존 다섯 칸과 빈 자리의 격자 대조
- [../396-_command_table_chars/design.md](../396-_command_table_chars/design.md)의 명령 집합 표제와 원문 줄 및 문자 순서 확인
- [../89-_byte_cells/design.md](../89-_byte_cells/design.md)의 비트 표의 두 열과 문자 위치 대조
- [../94-_cell_dividers/design.md](../94-_cell_dividers/design.md)의 설명 칸을 지나는 음영 획 확인

## 사용 조건과 보장

- 사용 전 조건: NVM Command Set의 격자에서 다른 영역과 겹침이 없고 누락 한 칸의 행과 열을 기존 다섯 칸으로 확인했다.
- 정상 완료 시 보장: 지정한 모든 조건을 만족할 때에만 참이다.
- 실패 시 보장: 근거가 모자라거나 충돌하면 거짓이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 사용할 표제와 그림·표 후보의 위치 및 제외 문자를 점검하고 공백과 원래 단위 칸을 유지한다.

## 호출 정의

```python
def _verify_header(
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
  - 의미·제약: 검출된 다섯 칸의 원래 좌표
- `gap`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 빠진 첫 행의 둘째 열에서 기존 축이 만드는 칸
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
| [../87-_plain_rows/design.md](../87-_plain_rows/design.md) | 기존 다섯 칸과 빈 자리의 격자 대조 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../87-_plain_rows/design.md](../87-_plain_rows/design.md) | 기존 다섯 칸과 빈 자리의 격자 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../396-_command_table_chars/design.md](../396-_command_table_chars/design.md) | 명령 집합 표제와 원문 줄 및 문자 순서 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../396-_command_table_chars/design.md](../396-_command_table_chars/design.md) | 명령 집합 표제와 원문 줄 및 문자 순서 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../89-_byte_cells/design.md](../89-_byte_cells/design.md) | 비트 표의 두 열과 문자 위치 대조 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../89-_byte_cells/design.md](../89-_byte_cells/design.md) | 비트 표의 두 열과 문자 위치 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../94-_cell_dividers/design.md](../94-_cell_dividers/design.md) | 설명 칸을 지나는 음영 획 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../94-_cell_dividers/design.md](../94-_cell_dividers/design.md) | 설명 칸을 지나는 음영 획 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 정상 쪽의 원래 표 후보 하나에 빠진 좌표 없이 다섯 칸이 있어야 한다. [../87-_plain_rows/design.md](../87-_plain_rows/design.md)로 빠진 오른쪽 머리 칸을 포함한 3행 2열의 정확한 격자를 확인한다. 표 위 6~9포인트에 인쇄된 캡션은 하나뿐이고 표제부터 표 끝까지 같은 높이에 이미지가 없어야 한다.
2. [../396-_command_table_chars/design.md](../396-_command_table_chars/design.md)에서 비트 구간을 나타내는 Verify - Command Dword 13 if CETYPE is non-zero 표제와 머리 및 본문 줄을 대조하고 원문 순서대로 글자를 얻는다.
3. 두 머리 칸 너비 안쪽의 수평선 중 밑변과 높이 차이가 1포인트 이내인 선의 양끝 높이 차이가 10억분의 1포인트 이하이면 끝 높이를 사용한다. 이 대조에서만 적용하며 원문 획은 그대로 둔다. [../89-_byte_cells/design.md](../89-_byte_cells/design.md)로 완성할 두 열의 네 변과 칸별 문자 및 굵은 머리를, [../94-_cell_dividers/design.md](../94-_cell_dividers/design.md)로 빠진 머리 칸 안을 관통하는 음영의 두 세로획을 확인한다.
4. 머리는 Bits와 Description, 윗 16비트는 31:16과 Reserved, 아랫 16비트는 15:00과 Command Extension Value (CEV) 및 CETYPE 필드 설명이며 마지막에 NVM Express Base Specification.이 온다. 일부 판본의 Extention 표기도 그대로 허용하며 원래 문자열은 바꾸지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| verify-head | 다섯 원래 칸과 음영이 두 겹인 설명 머리 칸 | 실제 3행 2열의 오른쪽 위 칸만 참 | 세 판본의 상이한 인쇄 철자와 겹쳐 그린 선·공백·문자 번호를 대조한다. |
| verify-head-hold | 다른 명령·다른 범위·빠지거나 어긋난 선·제목·이미지 | 거짓 | 위치·글자·칸의 수와 중복을 바꾸고 입력 자료가 유지되는지 확인한다. |
