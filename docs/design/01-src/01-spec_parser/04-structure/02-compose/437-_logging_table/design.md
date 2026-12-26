# spec_parser.structure.compose._logging_table 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._logging_table`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 기록 동작 설명에 속한 단일 값 표의 원본 칸과 열 이름·동작 순서를 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 쪽의 배치와 원문 후보
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 읽은 문자와 배치
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 원문 격자와 표의 칸 후보
- [../87-_plain_rows/design.md](../87-_plain_rows/design.md)의 기존 값 표의 완전한 4행 2열 확인
- [../14-_source_sequence/design.md](../14-_source_sequence/design.md)의 같은 쪽의 연속된 원문 번호 확인

## 사용 조건과 보장

- 사용 전 조건: 모든 원문 자료는 한 문서에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: 지정한 모든 조건을 만족할 때에만 참이다.
- 실패 시 보장: 근거가 모자라거나 충돌하면 거짓이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 다른 겹침이 없는 원래 표만 넘기고 바깥 표의 제목과 전체 순서, 왼쪽 위 음영도 별도로 확인한다.

## 호출 정의

```python
def _logging_table(
    page: LayoutPage, box: Box, inset: Box, cells: tuple[Box | None, ...], chars: tuple[Char, ...],
) -> bool:
    ...
```

모듈 함수이므로 암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 현재 쪽의 원본 표 후보가 있는 배치
- `box`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 상위 표의 마지막 설명 칸
- `inset`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 상위 표와 겹치는 한 개의 독립 표 영역
- `cells`
  - 타입: `tuple[Box | None, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 안쪽 표의 원래 단위 칸
- `chars`
  - 타입: `tuple[Char, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 원본 번호 순의 현재 쪽 문자

## 반환값

- 정확한 타입: `bool`
- 지정한 모든 조건을 만족할 때에만 참이다.
- 근거가 모자라거나 충돌하면 거짓이다.

## 상태·외부 변화

입력과 그 내부 자료를 변경하지 않는다. 파일이나 네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage` 쪽의 배치와 원문 후보 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 원문 좌표 네 개로 나타낸 영역 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 읽은 문자와 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md) | `TableCandidate` 원문 격자와 표의 칸 후보 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../87-_plain_rows/design.md](../87-_plain_rows/design.md) | 기존 값 표의 완전한 4행 2열 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../87-_plain_rows/design.md](../87-_plain_rows/design.md) | 기존 값 표의 완전한 4행 2열 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 같은 쪽의 연속된 원문 번호 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 같은 쪽의 연속된 원문 번호 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 상위 마지막 설명 칸에서 왼쪽은 5포인트 초과 7포인트 미만, 위는 16포인트 초과 18포인트 미만, 오른쪽은 7포인트 초과 9포인트 미만을 들여 쓴 값 표다. 두 밑변은 같고, 같은 범위의 한 후보에 8개의 실제 칸이 있어야 한다.
2. [../87-_plain_rows/design.md](../87-_plain_rows/design.md)로 내부의 4행 2열을 대조한다. 각 칸에 중심이 들어오는 문자를 행과 열 순서로 읽는다. 모든 칸이 채워져야 하고 머리행은 굵은 Arial이다.
3. 가장자리에 글자가 걸리지 않고 안쪽 표의 모든 원문 번호가 [../14-_source_sequence/design.md](../14-_source_sequence/design.md)에서 이어져야 한다. Value와 Definition 아래의 0h, 1h, 2h to Fh에 중단, 시작, 예약 설명이 차례로 있어야 한다. 안쪽 표와 그 밖에 인쇄된 공백은 이동하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| logging-table | 기록 동작 값 표와 행·열 이름이나 위치가 다른 중첩 표 | 한 설명에 속한 4행 2열과 값 위치가 맞는 경우만 참 | 상대 위치와 표 후보 중복·값의 순서·서체·넘어가는 글자에 따른 차이를 대조한다. |
