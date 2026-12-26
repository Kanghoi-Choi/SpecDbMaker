# spec_parser.structure.compose._transcript_expression 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._transcript_expression`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 대입식의 시작과 끝이 한 칸 전체와 일치하는지 확인하고 두세 줄 또는 다섯 줄의 원문과 대조한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선 조각과 방향
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 읽은 문자와 배치
- [../199-_folded_text/design.md](../199-_folded_text/design.md)의 시작과 끝 원문의 자폭과 여백 검사
- [../14-_source_sequence/design.md](../14-_source_sequence/design.md)의 모든 줄의 원문 번호 연속성 확인
- [../403-_transcript_five/design.md](../403-_transcript_five/design.md)의 A1 다섯 줄 확인
- [../402-_transcript_lines/design.md](../402-_transcript_lines/design.md)의 B1 세 줄 확인
- [../231-_wrapped_series/design.md](../231-_wrapped_series/design.md)의 B4 두 줄 확인

## 사용 조건과 보장

- 사용 전 조건: 양끝 배경의 획과 한 칸 안의 위치를 검사하고 다른 후보가 없는지 대조했다.
- 정상 완료 시 보장: 지정한 모든 조건을 만족할 때에만 참이다.
- 실패 시 보장: 근거가 모자라거나 충돌하면 거짓이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 결과가 참일 때만 양끝을 칸 내부 배경으로 취급한다.

## 호출 정의

```python
def _transcript_expression(
    cell: Box, first: Box, last: Box, prefix: str, edges: tuple[Edge, ...], chars: tuple[Char, ...],
) -> bool:
    ...
```

모듈 함수이므로 암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `cell`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 두 배경을 함께 담는 머리행 아래의 한 칸
- `first`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 왼쪽이 둥근 시작 배경
- `last`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 오른쪽이 둥근 끝 배경
- `prefix`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 첫 열의 요청과 호응해야 하는 A1=, B1= 또는 B4=
- `edges`
  - 타입: `tuple[Edge, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 현재 쪽의 원문 획 전체
- `chars`
  - 타입: `tuple[Char, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 같은 쪽에서 제외 문자를 뺀 원문 전체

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
| [../199-_folded_text/design.md](../199-_folded_text/design.md) | 시작과 끝 원문의 자폭과 여백 검사 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../199-_folded_text/design.md](../199-_folded_text/design.md) | 시작과 끝 원문의 자폭과 여백 검사 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 모든 줄의 원문 번호 연속성 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 모든 줄의 원문 번호 연속성 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../403-_transcript_five/design.md](../403-_transcript_five/design.md) | A1 다섯 줄 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../403-_transcript_five/design.md](../403-_transcript_five/design.md) | A1 다섯 줄 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../402-_transcript_lines/design.md](../402-_transcript_lines/design.md) | B1 세 줄 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../402-_transcript_lines/design.md](../402-_transcript_lines/design.md) | B1 세 줄 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../231-_wrapped_series/design.md](../231-_wrapped_series/design.md) | B4 두 줄 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../231-_wrapped_series/design.md](../231-_wrapped_series/design.md) | B4 두 줄 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 중심이 칸 안에 있는 문자를 원문 ID 길이와 사전 순으로 정렬한다. [../199-_folded_text/design.md](../199-_folded_text/design.md)에 시작과 끝 배경, 글자와 첫 줄 여부를 전달해 양끝을 읽는다. 두 줄이 비어 있지 않고 전체 칸의 시작과 끝에 각각 정확히 일치해야 한다.
2. [../14-_source_sequence/design.md](../14-_source_sequence/design.md)에 한 칸의 모든 문자를 전달한다. 원문 순서가 이어지며 글자가 모두 Menlo-Regular 6.375포인트에서 0.001포인트 이내여야 하고 크기에는 10억분의 1포인트를 더한다. 첫 열에서 정한 대입 표기로 시작해야 한다.
3. A1은 [../403-_transcript_five/design.md](../403-_transcript_five/design.md), B1은 [../402-_transcript_lines/design.md](../402-_transcript_lines/design.md)에 양끝 배경·병합한 칸·선·문자를 전달한다. B1은 이 칸에 장애물이 없는지 앞서 확인해 마지막 인자는 빈 튜플이다. B4는 칸이 `B4=Concatenate(GET_CERTIFICATE,CERTIFICATE)`와 일치하면 [../231-_wrapped_series/design.md](../231-_wrapped_series/design.md)에 양끝과 선·문자를 준다. 각각 해당 판정이 참인 경우에만 받아들인다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| transcript-expression | 같은 행 왼쪽 요청과 맞는 A1, B1, B4 | 첫 글자와 마지막 괄호까지 한 칸 전체가 일치할 때 참 | 두세 줄과 다섯 줄을 분리하고 원문 글꼴과 크기를 바꿔 확인한다. |
| transcript-expression-hold | 식 앞이나 뒤에 다른 단어, 소속이 다른 요청 | 거짓 | 여백에 추가한 글자·제거한 괄호와 다른 철자를 대조한다. |
