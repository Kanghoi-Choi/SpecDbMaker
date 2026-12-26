# spec_parser.structure.compose._status_fields 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._status_fields`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 완료 상태의 15:1과 0 배정, 바깥 09:08 설명과 예약 행, 끝 공백을 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 읽은 문자와 배치
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선 조각과 방향
- [../89-_byte_cells/design.md](../89-_byte_cells/design.md)의 두 열의 머리·원문 순서·네 변 확인

## 사용 조건과 보장

- 사용 전 조건: 모든 원문 자료는 한 문서에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: 지정한 모든 조건을 만족할 때에만 참이다.
- 실패 시 보장: 근거가 모자라거나 충돌하면 거짓이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 안쪽 글자는 안쪽 원문으로만 배정하고 작은 공백은 바깥 설명에 둔다.

## 호출 정의

```python
def _status_fields(
    rows: tuple[tuple[Box, ...], ...], bits: tuple[tuple[Box, ...], ...], chars: tuple[Char, ...],
    edges: tuple[Edge, ...],
) -> bool:
    ...
```

모듈 함수이므로 암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `rows`
  - 타입: `tuple[tuple[Box, ...], ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 인쇄된 선에 맞춘 바깥 표의 두 열
- `bits`
  - 타입: `tuple[tuple[Box, ...], ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 첫 열을 복원한 안쪽 비트 표의 두 열
- `chars`
  - 타입: `tuple[Char, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 두 표의 전체 원문을 표제 바로 다음부터 이어 받은 문자
- `edges`
  - 타입: `tuple[Edge, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 두 격자와 문자 배치 대조에 쓸 현재 쪽의 전체 획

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
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 읽은 문자와 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge` 선 조각과 방향 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../89-_byte_cells/design.md](../89-_byte_cells/design.md) | 두 열의 머리·원문 순서·네 변 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../89-_byte_cells/design.md](../89-_byte_cells/design.md) | 두 열의 머리·원문 순서·네 변 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 바깥쪽은 3행 또는 4행, 안쪽은 3행이고 각각 두 열이다. 끝 15자가 공백까지 `11:10 Reserved `이며 바로 앞의 작은 공백 직전에 안쪽 글자가 끊김 없이 들어 있어야 한다. 안쪽의 네 변 안에 중심이 있는 글자만 모은다.
2. 작은 공백은 Arial-BoldMT로 크기는 0.48포인트에서 0.001 이내다. 바깥 설명 왼쪽과 안쪽 왼쪽 사이에 오며 안쪽 윗변과 바깥 설명 밑변 사이에 들어야 한다. 중심은 안쪽 밑변에서 0.1포인트 아래로 오차는 0.002까지다. 허용값에는 계산 오차 10억분의 1포인트를 더한다.
3. [../89-_byte_cells/design.md](../89-_byte_cells/design.md)에서 바깥의 전체 원문과 안쪽만의 원문을 각각 행과 두 열에 맞춘다. 바깥 첫 행은 Bytes, Description이고 마지막은 11:10, Reserved다. 4행이면 둘째 행의 07:06에 `Completion Information (CINFO): `로 시작하는 설명이 있어야 한다.
4. 09:08 설명은 `Status Info (INFO): Identifies the status for the NVM Format command. ` 뒤로 안쪽 글자가 전부 이어져야 한다. 안쪽 첫 행은 Bits, Description이다. 15:1은 `Status (STATUS): This field indicates the value `로 시작하고 `then this field shall be cleared to 0h.`로 끝난다. 0은 `Phase Tag (P): This field may indicate the Phase Tag posted for the command.`다. 설명의 실제 인용 번호는 바꾸지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| status-fields | 두 열 중 비트 표기만 바깥 설명에 붙은 상태 정보 | 각 글자가 순서와 칸 위치·머리·끝 공백까지 일치할 때만 참 | 비트 이름과 구간·예약 행·순서·바깥과 안쪽 설명의 위치를 바꾸어 대조한다. |
