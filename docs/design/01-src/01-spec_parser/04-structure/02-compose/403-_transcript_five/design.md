# spec_parser.structure.compose._transcript_five 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._transcript_five`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 좁은 열에서 다섯 줄로 인쇄한 A1 식의 가운데 세 사각형과 모든 글자를 대조한다.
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

- 사용 전 조건: 모든 원문 자료는 한 문서에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: 지정한 모든 조건을 만족할 때에만 참이다.
- 실패 시 보장: 근거가 모자라거나 충돌하면 거짓이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 양끝 배경의 여섯 획과 방해물이 없는지 확인한다. 결과가 거짓이면 칸을 합치지 않는다.

## 호출 정의

```python
def _transcript_five(
    first: Box, last: Box, cell: Box, edges: tuple[Edge, ...], chars: tuple[Char, ...],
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

1. 첫 배경의 왼쪽과 끝 배경의 왼쪽이 0.001포인트 이내로 같고 위에서 아래로 같은 칸 안에 있어야 한다. 좌표와 크기는 10억분의 1포인트의 오차를 더한다.
2. 첫 줄과 마지막 줄 사이에서 첫 줄과 왼쪽이 같은 세로 획 세 개를 찾아 위부터 정렬한다. 각 세로 획의 실제 높이를 사용하되 가로 검사 범위는 모두 첫 배경 왼쪽에서 칸 오른쪽까지로 통일한다. [../230-_middle_text/design.md](../230-_middle_text/design.md)에 가운데 각 줄 바로 앞과 뒤 배경 및 원래 선·문자, 6.375포인트를 전달해 세 직사각형과 간격 및 각 줄의 글자를 확인한다.
3. 첫 줄과 끝 줄은 [../199-_folded_text/design.md](../199-_folded_text/design.md)에 배경과 문자 및 첫 줄 여부를 전달한다. 아래의 다섯 줄이 정확히 보이고 모든 글자가 Menlo-Regular 6.375포인트에서 0.001포인트 이내여야 한다. [../14-_source_sequence/design.md](../14-_source_sequence/design.md)에 다섯 줄의 모든 문자를 이어서 넘겨 원문 순서를 확인한다.

```text
A1=Concatenate(GET_VERSION,
VERSION, GET_CAPABILITIES,
CAPABILITIES,
NEGOTIATE_ALGORITHMS,
ALGORITHMS)
```

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| transcript-five | 첫 줄·가운데 세 줄·끝 줄이 연속인 문구 | 닫힌 가운데 사각형 세 개와 정확한 원문에만 참 | SPDM 1.1.2의 요청 순서 표를 기준으로 각 줄의 글자와 가로세로 길이를 확인한다. |
| transcript-five-hold | 가운데 직선 중복·간격·쉼표·괄호 오류와 원문 누락 | 거짓 | 세로 획과 가로 획 하나씩을 빼거나 문자의 순서를 바꿔 대조한다. |
| transcript-five-order | 가운데 세 왼쪽 세로 획이 허용 오차 안에서 서로 다름 | 위쪽부터 검사하고 첫 배경과의 차이를 기준으로 판단 | 세로 획 가로 좌표가 어긋나는 순서를 바꿔 허용 경계와 바로 바깥을 대조한다. |
