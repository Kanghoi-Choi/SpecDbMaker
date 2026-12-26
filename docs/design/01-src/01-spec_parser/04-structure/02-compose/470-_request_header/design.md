# spec_parser.structure.compose._request_header 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._request_header`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: PCIe 명령 요청 표의 일곱 행과 다음 쪽 네 행을 대조해 빠진 머리 한 칸을 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.
- 분해 검토: 한 쌍의 표에서 열과 행을 한 번씩 구하고 같은 두 검사를 적용하며 위치와 제목이 같은지를 확인한다. 쪽별 판정과 한 쌍의 판정을 나누면 여러 중간 외곽과 글자의 가로 좌표를 함께 전달하게 되어 유지한다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 쪽의 배치와 원문 후보
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../87-_plain_rows/design.md](../87-_plain_rows/design.md)의 인쇄한 칸이 두 열 안에 빠짐없이 들어가는지 확인
- [../469-_request_titles/design.md](../469-_request_titles/design.md)의 앞뒤 머리의 가로 위치와 원문 간격 확인
- [../460-_continued_ink/design.md](../460-_continued_ink/design.md)의 두 표의 배경과 테두리 전체 확인
- [../461-_continued_words/design.md](../461-_continued_words/design.md)의 한 줄 표제와 첫 열의 이어지는 항목 및 모든 칸의 문자 대조

## 사용 조건과 보장

- 사용 전 조건: 두 쪽 모두 표 검출 오류가 없고 뒤쪽 첫 표와 떨어진 다른 영역에 간섭하지 않는다. 후보가 표 하나뿐이고 뒤쪽에서 왼쪽 위 한 칸이 비어 있다.
- 정상 완료 시 보장: 지정한 모든 조건을 만족할 때에만 참이다.
- 실패 시 보장: 근거가 모자라거나 충돌하면 거짓이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 입력 자료를 보존하고 보류 시 기존 후보를 사용한다.

## 호출 정의

```python
def _request_header(
    previous: LayoutPage | None, page: LayoutPage, box: Box, cells: tuple[Box | None, ...], gap: Box,
    blocked: set[str],
) -> bool:
    ...
```

모듈 함수이므로 암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `previous`
  - 타입: `LayoutPage | None`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 물리적으로 바로 앞 쪽의 배치. 사용할 수 없으면 None을 전달한다.
- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 도해를 찾을 현재 쪽의 배치
- `box`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 한 표의 전체 격자 외곽
- `cells`
  - 타입: `tuple[Box | None, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 검출한 원래 칸의 위치
- `gap`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 왼쪽 위 첫 칸이 누락된 외곽
- `blocked`
  - 타입: `set[str]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 표제 후보와 제외 영역이 이미 소유한 모든 문자 번호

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
| [../87-_plain_rows/design.md](../87-_plain_rows/design.md) | 인쇄한 칸이 두 열 안에 빠짐없이 들어가는지 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../87-_plain_rows/design.md](../87-_plain_rows/design.md) | 인쇄한 칸이 두 열 안에 빠짐없이 들어가는지 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../469-_request_titles/design.md](../469-_request_titles/design.md) | 앞뒤 머리의 가로 위치와 원문 간격 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../469-_request_titles/design.md](../469-_request_titles/design.md) | 앞뒤 머리의 가로 위치와 원문 간격 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../460-_continued_ink/design.md](../460-_continued_ink/design.md) | 두 표의 배경과 테두리 전체 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../460-_continued_ink/design.md](../460-_continued_ink/design.md) | 두 표의 배경과 테두리 전체 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../461-_continued_words/design.md](../461-_continued_words/design.md) | 한 줄 표제와 첫 열의 이어지는 항목 및 모든 칸의 문자 대조 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../461-_continued_words/design.md](../461-_continued_words/design.md) | 한 줄 표제와 첫 열의 이어지는 항목 및 모든 칸의 문자 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 바로 앞쪽에서 마지막 표의 14칸과 이 쪽 첫 표의 7칸 및 왼쪽 위 빈 곳을 [../87-_plain_rows/design.md](../87-_plain_rows/design.md)로 확인한다. 모든 칸이 있고 앞뒤가 각각 일곱 행과 네 행, 두 열이며 가운데 경계가 같다. 검출한 뒤쪽 왼쪽 끝은 2.2~2.3포인트, 오른쪽 끝은 1.6~1.7포인트 바깥으로 넓다. 양 끝에서 10억분의 1포인트보다 더 안쪽이어야 한다.
2. 첫 표의 양쪽 열과 각 쪽의 원래 행 경계를 대조에만 쓴다. Figure와 공백, 0으로 시작하지 않는 1~4자리 번호, 콜론과 공백 뒤 PCIe Command Request Description 및 끝 공백 한 자인 한 줄짜리 표제가 각 쪽마다 하나다. 표제와 표에 걸친 이미지가 없고 앞쪽 표제부터 끝까지 다른 표가 없어야 한다.
3. [../469-_request_titles/design.md](../469-_request_titles/design.md)에서 확인한 머리 글자와 표제의 가로 위치가 두 쪽에서 정확히 같아야 한다. 앞쪽 머리는 원본 대조에만 쓰며 뒤쪽 머리는 미리 다른 곳에서 사용한 글자가 없어야 한다.
4. 각 표제 바로 아래에서 표의 끝 아래 1포인트까지 모든 획을 [../460-_continued_ink/design.md](../460-_continued_ink/design.md)에서 두께 0.60포인트로 확인한다. [../461-_continued_words/design.md](../461-_continued_words/design.md)에서 앞뒤의 모든 글자와 한 줄 표제, 머리와 첫 열 각 항목의 배치를 확인한다. 두 표의 열과 셀 배치는 변경하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| request-header | 두 쪽 요청 설명 표에서 두 번째 표의 첫 칸만 검출되지 않음 | 모든 행과 머리의 표시가 일치할 때만 참 | 두 표의 열 간격과 순서, 첫 칸 원문, 조각난 획, 앞쪽과 뒤쪽의 다른 표 및 다른 표제와의 겹침을 대조한다. |
