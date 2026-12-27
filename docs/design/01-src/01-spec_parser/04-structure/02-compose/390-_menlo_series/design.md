# spec_parser.structure.compose._menlo_series 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._menlo_series`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 한 칸에서 같은 가로 위치로 줄을 바꾼 Menlo 이름과 식의 두세 줄 원문 및 배경을 확인한다.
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
def _menlo_series(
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

1. 두 배경이 셀 안에 완전히 들어가고 왼쪽 차이가 0.001포인트 이내이며 첫 배경이 끝 배경 위에 있어야 한다. 비교에는 10억분의 1포인트의 수치 오차를 더한다.
2. [../199-_folded_text/design.md](../199-_folded_text/design.md)에 두 배경과 원래 문자를 주고 시작 줄은 참, 끝 줄은 거짓으로 확인한다. 두 줄에 글자가 있어야 한다. 모든 줄의 글꼴은 Menlo-Regular, 크기는 6.375포인트에서 0.001포인트 이내다.
3. 두 줄 간격은 첫 글자 크기의 0.15배 초과 0.25배 미만으로 양끝의 수치 오차 범위를 뺀다. 두 줄의 짝은 `(RDT*RDTM)-`와 `RTT`, `2 +`와 `FixedAlgCount`, `Basic`과 `Constraints`, `Encapsulated`와 `Request`, `B4=(GET CERTIFICATE,`와 `CERTIFICATE)`, `C1=(CHALLENGE,`와 `CHALLENGE_AUTH\Signature)` 중 하나다. 원문의 공백과 역빗금은 바꾸지 않는다.
4. 다른 간격은 첫 줄과 끝 줄이 Subject와 Name, `32 +`와 `4*E`, SPDM과 Version 또는 Request와 Code일 때만 확인한다. [../230-_middle_text/design.md](../230-_middle_text/design.md)에 첫 배경의 왼쪽·위·아래 및 셀의 오른쪽 끝, 끝 배경, 원래 선과 글자 및 첫 글자 크기를 준다. 가운데 배경이 같은 셀 안에서 한 줄을 이루고 각각 Alternative, `4*A +`, Major 또는 Minor, Response와 정확히 일치해야 한다.
5. [../14-_source_sequence/design.md](../14-_source_sequence/design.md)로 원문 전체의 순서를 확인한다. 첫 줄 위와 마지막 줄 아래, 양끝 배경의 왼쪽 최솟값과 오른쪽 최댓값까지 다른 표나 이미지가 양의 면적으로 겹치지 않아야 한다. 세 줄일 때는 가운데 낱말을 포함하도록 오른쪽으로 셀 경계까지 검사한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| menlo-two | 고정폭 이름 두 쌍과 계산식 두 쌍 | 두 배경과 원문 양끝이 일치할 때만 참 | 용어·대소문자·괄호·연산 부호·줄 간격·문자 번호와 서체를 바꿔 확인한다. |
| menlo-middle | 양끝보다 긴 가운데 줄과 다음의 별도 코드 | 정확한 직사각형과 세 줄 원문에만 참 | 중간 배경의 네 변과 글자를 바꾸고 같은 칸 뒤쪽의 다른 문구와 구별한다. |
| menlo-hold | 가운데 줄만 다른 칸이나 그림과 겹치는 경우, 첫 배경 또는 끝 배경이 셀에 닿거나 빠진 경우 | 거짓 | 다른 칸 위치와 장애물의 경계를 이동해 대조한다. |
| menlo-offset | Offset 열의 `32 +`와 `4*A +` 및 `4*E` | 세 줄 원문과 배경이 모두 보이는 경우에만 참 | 첫 숫자와 중간 연산자, 마지막 문자를 바꾸고 한 줄 누락과 다른 칸으로 넘어가는 경우를 비교한다. |
| menlo-pairs | 두 줄에 나뉜 B4, C1의 짧은 표기 | 공백·기호와 이름 일치 시에만 참 | 요청명에 밑줄을 넣거나 역빗금과 괄호, 아래위 간격을 바꾸어 대조한다. |
| menlo-version | 세 줄 버전·요청 코드 | 허용한 세 낱말과 원문 배경이 모두 맞을 때 참 | 가운데 낱말과 양끝 틀을 하나씩 바꾼다. |
