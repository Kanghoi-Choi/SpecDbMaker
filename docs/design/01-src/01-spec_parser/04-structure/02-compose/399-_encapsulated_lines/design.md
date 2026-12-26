# spec_parser.structure.compose._encapsulated_lines 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._encapsulated_lines`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 두 쌍의 메시지명과 그 사이의 접속사 및 요청·응답 설명이 실제 원문 두 줄에 대응하는지 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 읽은 문자와 배치
- [../14-_source_sequence/design.md](../14-_source_sequence/design.md)의 코드와 설명 원문의 연속성 확인
- [../246-_field_row/design.md](../246-_field_row/design.md)의 한 줄 안에서 코드와 접속사 대조

## 사용 조건과 보장

- 사용 전 조건: 모든 원문 자료는 한 문서에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: 지정한 모든 조건을 만족할 때에만 참이다.
- 실패 시 보장: 근거가 모자라거나 충돌하면 거짓이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 각 코드 배경과 문구를 원문과 일치시킨 뒤 호출한다.

## 호출 정의

```python
def _encapsulated_lines(groups: tuple[tuple[Char, ...], ...], owner: Box, chars: tuple[Char, ...]) -> bool:
    ...
```

모듈 함수이므로 암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `groups`
  - 타입: `tuple[tuple[Char, ...], ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 윗줄과 아랫줄의 왼쪽 및 오른쪽에서 확인한 네 코드 배경의 원문 묶음
- `owner`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 겹쳐 검출된 작은 후보가 속하는 상위 칸
- `chars`
  - 타입: `tuple[Char, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 제외 번호를 뺀 쪽의 낱글자와 원래 위치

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
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 코드와 설명 원문의 연속성 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 코드와 설명 원문의 연속성 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../246-_field_row/design.md](../246-_field_row/design.md) | 한 줄 안에서 코드와 접속사 대조 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../246-_field_row/design.md](../246-_field_row/design.md) | 한 줄 안에서 코드와 접속사 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 원문이 있는 네 묶음을 위에서 아래로, 각 줄에서 왼쪽부터 받는다. 상위 칸 안에 중심이 있는 모든 글자를 원문 ID 길이와 사전 순으로 정렬해 첫 묶음의 첫 글자부터 상위 칸 끝까지를 읽는다.
2. [../14-_source_sequence/design.md](../14-_source_sequence/design.md)로 연속성을 대조하고 네 묶음과 인쇄된 문구가 순서대로 정확히 맞는지 확인한다. PDF 원문에는 코드 배경 옆이나 두 줄 사이의 공백이 따로 없다.

```text
첫 이름 + and + 둘째 이름 + requests and
receiving + 셋째 이름 + and + 넷째 이름 + response.
```
3. 첫 코드부터 마침표까지 모두 가로와 세로가 양수인 낱글자여야 한다. 둘째 이름 끝에서 requests and까지, receiving에서 셋째 이름 시작까지, 넷째 이름 끝에서 response.까지 이웃 글자의 좌우 간격은 각각 −0.001~6포인트다. 양 끝에 10억분의 1포인트의 계산 오차를 허용한다.
4. 두 접속사와 양옆 코드마다 [../246-_field_row/design.md](../246-_field_row/design.md)에 7.5포인트 기준으로 대조한다. 두 줄 첫 코드의 높이 차이는 11.25포인트이며, requests and는 위, receiving과 response.는 아래 접속사와 같은 높이의 수평 Helvetica 7.5포인트여야 한다. 위치 차이는 0.001, 크기 차이는 0.01포인트 이내이고 각각 10억분의 1포인트의 계산 오차를 더한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| encapsulated-lines | 인쇄 원문에는 사이 공백이 없는 요청 두 개와 응답 두 개 | 두 줄과 실제 접속사가 맞을 때 참 | 두 판의 줄 끝과 다음 줄 시작의 원래 글자·폰트·높이·순번을 대조한다. |
| encapsulated-lines-hold | 문구 누락·다른 끝맺음·순서와 높이 변화 | 거짓 | 본문과 단어 사이의 원문 공간, 행을 바꾸어 확인한다. |
| encapsulated-positions | 요청·수신·응답 설명에서 이웃과 겹친 글자·마침표, 빈 사각형 또는 넓은 간격 | 거짓 | 세 구간의 첫 글자와 마지막 마침표를 이웃 글자에 겹치거나 크기·간격을 바꾼다. |
