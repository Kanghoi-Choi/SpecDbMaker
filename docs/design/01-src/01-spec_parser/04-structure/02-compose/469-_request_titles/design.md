# spec_parser.structure.compose._request_titles 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._request_titles`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 두 열에 반복된 Bytes와 Description의 글자 간격과 출처를 인쇄된 위치에서 대조한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 쪽의 배치와 원문 후보
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 원문 문자와 줄의 배치
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 읽은 문자와 배치
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../14-_source_sequence/design.md](../14-_source_sequence/design.md)의 두 단어와 한 줄 표제의 문자 번호 대조

## 사용 조건과 보장

- 사용 전 조건: 첫 행에 두 칸이 있고 열의 양쪽 경계가 인쇄선의 중심에 맞춰진 격자다.
- 정상 완료 시 보장: 양쪽에 실제 인쇄된 두 단어와 공백을 원문 순서대로 반환한다.
- 실패 시 보장: 확인되지 않으면 빈 튜플이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 입력 자료를 보존하고 보류 시 기존 후보를 사용한다.

## 호출 정의

```python
def _request_titles(
    page: LayoutPage, title: Line, rows: tuple[tuple[Box, ...], ...], blocked: set[str],
) -> tuple[Char, ...]:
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
  - 의미·제약: 원문에서 선택한 한 줄짜리 번호 표제
- `rows`
  - 타입: `tuple[tuple[Box, ...], ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 두 열을 실제 인쇄선에 맞춘 모든 행의 칸
- `blocked`
  - 타입: `set[str]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 표제와 제외 영역에서 이미 사용한 문자 번호

## 반환값

- 정확한 타입: `tuple[Char, ...]`
- 양쪽에 실제 인쇄된 두 단어와 공백을 원문 순서대로 반환한다.
- 확인되지 않으면 빈 튜플이다.

## 상태·외부 변화

입력과 그 내부 자료를 변경하지 않는다. 파일이나 네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage` 쪽의 배치와 원문 후보 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 원문 문자와 줄의 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 읽은 문자와 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 원문 좌표 네 개로 나타낸 영역 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 두 단어와 한 줄 표제의 문자 번호 대조 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 두 단어와 한 줄 표제의 문자 번호 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 표제 밑에서 첫 행 아래까지 중심이 있는 모든 글자를 식별자 길이와 번호순으로 모은다. 표제는 표의 양쪽 끝 사이에 있고 [../14-_source_sequence/design.md](../14-_source_sequence/design.md)에서 표제부터 이어진 원문이 Bytes와 공백 한 자, Description과 공백 한 자인 18자여야 한다.
2. 이미 다른 곳에 속한 글자를 제외한다. 모두 회전 없는 Arial-BoldMT 단일 글자로 첫 행에 완전히 들어가고 같은 위쪽 높이, 크기 및 글자 높이 9포인트를 확인한다. 0.001포인트와 계산 오차 10억분의 1포인트를 허용한다.
3. 왼쪽과 오른쪽 인쇄 중심을 기준으로 첫 칸은 5.7과 5.1포인트, 둘째 칸은 5.7과 5.71포인트씩 안으로 좁힌 배경 안에 너비가 양수인 글자 전체가 들어가야 한다. 각 단어의 끝 공백까지 인접 글자의 가로 간격은 −0.21~0.1포인트이고 계산 오차 10억분의 1포인트를 허용한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| request-titles | 겹친 두 배경의 9포인트 표기 | 두 칸이 모두 맞으면 원문 18자 | 머리 두 단어와 끝의 공백, 글자의 겹침과 폭 및 다른 표제에 배정된 글자를 비교한다. |
