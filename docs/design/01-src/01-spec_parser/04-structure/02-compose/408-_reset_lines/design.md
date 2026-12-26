# spec_parser.structure.compose._reset_lines 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._reset_lines`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 초기화 설명에서 코드로 끝나는 두 줄과 다음 두 줄의 원문 및 간격을 대조한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 읽은 문자와 배치
- [../14-_source_sequence/design.md](../14-_source_sequence/design.md)의 코드와 설명 원문의 연속성 확인
- [../246-_field_row/design.md](../246-_field_row/design.md)의 일반 글자와 뒤따르는 고정폭 이름의 한 줄 배치

## 사용 조건과 보장

- 사용 전 조건: 모든 원문 자료는 한 문서에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: 지정한 모든 조건을 만족할 때에만 참이다.
- 실패 시 보장: 근거가 모자라거나 충돌하면 거짓이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 메시지 이름·배경·세 칸의 경계와 소속이 맞는지 별도로 확인한다.

## 호출 정의

```python
def _reset_lines(groups: tuple[tuple[Char, ...], ...], owner: Box, chars: tuple[Char, ...]) -> bool:
    ...
```

모듈 함수이므로 암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `groups`
  - 타입: `tuple[tuple[Char, ...], ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 위 두 줄의 이름과 셋째 줄의 null을 위에서부터 나열한 세 묶음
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
| [../246-_field_row/design.md](../246-_field_row/design.md) | 일반 글자와 뒤따르는 고정폭 이름의 한 줄 배치 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../246-_field_row/design.md](../246-_field_row/design.md) | 일반 글자와 뒤따르는 고정폭 이름의 한 줄 배치 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 위 두 줄과 셋째 줄의 세 묶음 모두 비어 있지 않아야 한다. 상위 칸 안에 중심이 있는 글자를 ID 길이와 사전 순으로 정렬한다. [../14-_source_sequence/design.md](../14-_source_sequence/design.md)로 한 쪽의 원문이 연속인지 살피고 낱글자 폭과 높이가 양수인지 확인한다.
2. 아래 각 줄의 앞부분과 고정폭 이름이 정확히 맞아야 한다. 중괄호로 구별한 이름은 상위 호출에서 검증할 글자 묶음으로 중괄호 자체는 인쇄 글자가 아니다. 첫 세 줄의 앞부분과 각 코드 이름을 [../246-_field_row/design.md](../246-_field_row/design.md)에 넣어 왼쪽 코드가 없는 수평 행과 글자 순서 및 7.5포인트 서체를 확인한다.

```text
Requester issued these requests in this order after{NEGOTIATE_ALGORITHMS}
request completion, or after a Reset or a completed{CHALLENGE_AUTH}
response, that caused M1/M2 to re-initialize to{null}, if it chose to skip the
previous three requests.
```
3. 네 줄의 왼쪽이 같고 첫 줄부터 각 줄 위쪽이 11.25포인트씩 달라야 한다. 셋째 줄의 쉼표부터는 수평 Helvetica 7.5포인트의 낱글자이고 셋째 줄 코드 끝에서 쉼표까지와 그 뒤 및 넷째 줄에서 이웃 글자 사이에 −0.001~6포인트의 간격이 있어야 한다. 왼쪽과 위쪽 및 뒤쪽 글자 크기에는 0.001포인트를 허용한다. 모든 경계에 10억분의 1포인트의 수치 오차를 더한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| reset-lines | 위에서부터 협상 요청명·응답명·null이 원문에 맞는 설명 | 네 줄이 연속이고 원래 간격과 문장이 맞을 때 참 | 본문 문구와 끝 쉼표, 마지막 문장의 시작 위치를 대조한다. |
| reset-lines-hold | 순서 변경, 문구 누락, 겹침, 줄 간격 오류 | 거짓 | 이름과 일반 문자의 한 글자를 바꾸고 세로·가로 경계 안팎을 비교한다. |
