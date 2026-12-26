# spec_parser.structure.compose._continued_words 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._continued_words`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 열을 맞춘 두 쪽에서 표제와 각 칸의 원문 연속성 및 왼쪽 열의 시작·끝을 대조한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.
- 분해 검토: 표제가 연속하는 한 구간에서 칸별로 글자를 한 번씩 배정하고 머리와 왼쪽 열을 함께 검증한다. 분리 시 같은 경계를 다시 순회하며 칸과 글자 소속의 대응이 나뉘므로 한 함수로 유지한다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 쪽의 배치와 원문 후보
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 원문 문자와 줄의 배치
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../14-_source_sequence/design.md](../14-_source_sequence/design.md)의 표제와 칸의 원문 번호 확인
- [../436-_aligned_title/design.md](../436-_aligned_title/design.md)의 한 줄 표제의 문자와 위치 대조

## 사용 조건과 보장

- 사용 전 조건: 모든 원문 자료는 한 문서에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: 지정한 모든 조건을 만족할 때에만 참이다.
- 실패 시 보장: 근거가 모자라거나 충돌하면 거짓이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 입력 자료를 보존하고 보류 시 기존 후보를 사용한다.

## 호출 정의

```python
def _continued_words(
    page: LayoutPage, title: Line, cells: tuple[Box, ...], config: bool, first: bool,
) -> bool:
    ...
```

모듈 함수이므로 암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 도해를 찾을 현재 쪽의 배치
- `title`
  - 타입: `Line`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 그 쪽의 실제 한 줄 표제
- `cells`
  - 타입: `tuple[Box, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 표 전체를 빈 곳이나 겹침 없이 채운 칸의 경계
- `config`
  - 타입: `bool`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 첫 머리에서 두 열을 합친 설정 표인 경우 참이고 두 열의 응답 설명이면 거짓
- `first`
  - 타입: `bool`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 앞쪽 끝의 표이면 참이고 다음 쪽 첫 표이면 거짓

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
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 원문 문자와 줄의 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 원문 좌표 네 개로 나타낸 영역 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 표제와 칸의 원문 번호 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 표제와 칸의 원문 번호 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../436-_aligned_title/design.md](../436-_aligned_title/design.md) | 한 줄 표제의 문자와 위치 대조 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../436-_aligned_title/design.md](../436-_aligned_title/design.md) | 한 줄 표제의 문자와 위치 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 표제의 위에서 마지막 칸 아래 0.5포인트까지 중심이 있는 모든 글자를 원문 번호순으로 모은다. [../14-_source_sequence/design.md](../14-_source_sequence/design.md)로 첫 번호부터 끝까지 이어지며 [../436-_aligned_title/design.md](../436-_aligned_title/design.md)의 단일 표제가 맨 처음이어야 한다. 표제 아래 6.3포인트 초과 8.1포인트 미만으로 양 끝에서 10억분의 1포인트보다 더 안쪽에 표가 시작한다.
2. 표제는 Arial-BoldMT 9.96포인트, 머리는 같은 글꼴의 9포인트이며 본문은 ArialMT와 Arial-BoldMT 9포인트의 회전 없는 문자다. 크기에는 0.001포인트와 계산 오차 10억분의 1포인트를 허용한다.
3. 각 칸에 중심이 있는 글자를 모은다. 빈 칸이 없고 모든 글자가 한 칸 안에 완전히 들어가며 칸마다 원문 순서가 이어져야 한다. 표제 뒤의 모든 글자가 각자 한 번 배정돼야 한다. 글자의 외곽 전체가 중복되면 보류한다.
4. 설정 표의 머리는 Configuration, ASCR, ATR이다. 첫 열은 앞쪽에 Authentication Disabled, 다음 쪽에 Authentication Permitted와 Authentication Required가 있다. 응답에서는 Bytes, Description 머리 아래 첫 열이 앞쪽은 03:00, 04, 07:05, 11:08, 15:12이고 다음 쪽은 19:16, N-1:20, N+3:N이다. 각 표기는 공백 한 칸으로 끝난다. 다른 열의 문구를 해석하거나 교정하지 않는다.
5. 설정이 아니고 표제가 콜론과 공백 뒤 PCIe Command Request Description 및 공백으로 끝나는 경우는 요청 설명이다. 이 경우 표제의 크기는 10.2포인트이며 표가 시작하는 거리의 하한만 5.9포인트로 바꾼다. 응답 표와 머리 및 뒤쪽 표기는 같고 앞쪽은 07:05 대신 05와 07:06 두 행을 공백까지 확인한다. 마지막 설명의 끝은 앞쪽에서 command specific Dword 1.과 공백 한 자이고 뒤쪽에서는 Refer to section 3.1.과 공백 한 자여야 한다. 마지막 공백도 원문 글자여야 한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| continued-words | 원래 표제와 같은 머리가 반복되고 첫 열이 다음 행으로 이어진 두 표 | 제목·머리와 모든 칸의 순서와 위치가 맞을 때만 참 | 글자 경계·원문 번호·첫 열·설명 속 누락과 인접 본문 및 각 쪽 위아래의 간섭을 대조한다. |
| continued-words-request | 요청 표의 왼쪽 열에서 05와 07:06이 분리됨 | 앞뒤 제목과 모든 칸이 맞을 때만 참 | 머리 위치와 표제 크기, 응답 표와 다른 첫 열 및 마지막 설명의 끝 공백 손실을 대조한다. |
