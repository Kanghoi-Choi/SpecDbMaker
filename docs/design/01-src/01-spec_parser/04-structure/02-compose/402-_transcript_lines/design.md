# spec_parser.structure.compose._transcript_lines 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._transcript_lines`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 요청 순서 표에서 세 줄에 걸친 대입식의 코드 배경과 원래 메시지명을 대조한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선 조각과 방향
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 읽은 문자와 배치
- [../199-_folded_text/design.md](../199-_folded_text/design.md)의 시작과 끝 원문의 자폭과 여백 검사
- [../230-_middle_text/design.md](../230-_middle_text/design.md)의 세 줄에서 가운데 사각 배경과 글자 확인
- [../14-_source_sequence/design.md](../14-_source_sequence/design.md)의 모든 줄의 원문 번호 연속성 확인

## 사용 조건과 보장

- 사용 전 조건: 본문 표 안에서 양쪽 배경이 한 칸에만 속하고 여섯 획이 각각 실제로 이어지는지 확인한다.
- 정상 완료 시 보장: 지정한 모든 조건을 만족할 때에만 참이다.
- 실패 시 보장: 근거가 모자라거나 충돌하면 거짓이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 짝이 하나인 경우에만 양끝의 모서리를 격자 판정에서 제외한다. 원문 표기와 간격, 문자 번호는 유지한다.

## 호출 정의

```python
def _transcript_lines(
    first: Box, last: Box, cell: Box, edges: tuple[Edge, ...], chars: tuple[Char, ...],
    obstacles: tuple[Box, ...],
) -> bool:
    ...
```

모듈 함수이므로 암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `first`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 왼쪽이 둥근 시작 배경
- `last`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 오른쪽이 둥근 끝 배경
- `cell`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 두 배경을 함께 담는 머리행 아래의 한 칸
- `edges`
  - 타입: `tuple[Edge, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 현재 쪽의 원문 획 전체
- `chars`
  - 타입: `tuple[Char, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 같은 쪽에서 제외 문자를 뺀 원문 전체
- `obstacles`
  - 타입: `tuple[Box, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 다른 표 후보와 이미지의 영역 전체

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
| [../230-_middle_text/design.md](../230-_middle_text/design.md) | 세 줄에서 가운데 사각 배경과 글자 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../230-_middle_text/design.md](../230-_middle_text/design.md) | 세 줄에서 가운데 사각 배경과 글자 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 모든 줄의 원문 번호 연속성 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 모든 줄의 원문 번호 연속성 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 양끝이 본문 한 칸 안에 완전히 들어가며 왼쪽 차이가 0.001포인트 이내여야 한다. 시작 배경은 끝 배경 위에 있고 칸의 어느 곳에도 다른 표나 이미지가 양의 면적으로 겹치지 않아야 한다. 위치와 크기 비교에 10억분의 1포인트 오차를 더한다.
2. [../199-_folded_text/design.md](../199-_folded_text/design.md)에 양끝 배경·쪽의 문자·첫 줄 여부를 전달해 두 원문을 확보한다. 첫 줄과 끝 줄의 원문 조합을 아래와 같이 대조한다. `GET_CERTFICATE`는 인쇄한 철자를 유지하며 단어와 쉼표, 괄호를 추가하거나 삭제하지 않는다.

```text
DejaVuSansMono
A1=Concatenate(GET_VERSION, VERSION,
GET_CAPABILITIES, CAPABILITIES,
NEGOTIATE_ALGORITHMS, ALGORITHMS)

Menlo-Regular
B1=Concatenate(GET_DIGESTS,
DIGESTS, GET_CERTFICATE,
CERTIFICATE)

C1=Concatenate(CHALLENGE,
CHALLENGE_AUTH(excluding
Signature))
```
3. [../230-_middle_text/design.md](../230-_middle_text/design.md)로 첫 줄과 마지막 줄 사이의 가운데 원문을 얻는다. 첫 배경 오른쪽을 셀 경계까지 넓혀 검사하고 끝 배경·쪽의 선과 문자·시작 글자의 크기를 준다. 위의 원문과 일치하고 세 줄의 글꼴이 같으며 크기가 6.375포인트에서 0.001포인트 이내여야 한다. [../14-_source_sequence/design.md](../14-_source_sequence/design.md)로 한 쪽의 연속한 원문 순서인지 확인한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| transcript-lines | 세 줄에 나뉜 인쇄 문구와 여섯 획짜리 양끝 배경 | 명시한 세 줄과 직사각형에만 참 | 첫 줄부터 끝까지 실제 문자와 줄 순서 및 크기를 대조한다. |
| transcript-lines-hold | 끝 철자·여닫는 괄호·쉼표 변경, 가운데 배경 누락 및 겹친 후보 | 거짓 | 글자 하나를 바꾸거나 사각형과 다른 후보의 영역을 바꾼다. |
