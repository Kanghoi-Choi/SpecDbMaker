# spec_parser.structure.layout._code_columns 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.layout._code_columns`
- 구현 위치: [../../../../../../../src/spec_parser/structure/layout.py](../../../../../../../src/spec_parser/structure/layout.py)
- 동작: SPDM 요청·응답 코드 표의 작은 표제와 네 열의 실제 머리글을 대조한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/10-page/design.md](../../../01-types/10-page/design.md)의 `Page` 한 페이지의 추출 결과
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 배치 분석의 줄
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 추출한 문자
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 해석 전의 표·셀 후보

## 사용 조건과 보장

- 사용 전 조건: 번호가 있는 큰 제목과 작은 제목이 같은 북마크를 가리키고 서로 다른 위치에 있다.
- 정상 완료 시 보장: SPDM 코드 제목과 원문 머리글·서체 및 간격이 모두 맞으면 참이다.
- 실패 시 보장: 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _code_columns(anchor: Line, label: Line, page: Page, lines: tuple[Line, ...]) -> bool:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `anchor`
  - 타입: `Line`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 번호가 인쇄된 절 제목
- `label`
  - 타입: `Line`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 같은 본문의 번호 없는 작은 제목
- `page`
  - 타입: `Page`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 두 줄이 있는 페이지
- `lines`
  - 타입: `tuple[Line, ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 남아 있는 모든 방향의 줄

## 반환값

- 정확한 타입: `bool`
- SPDM 코드 제목과 원문 머리글·서체 및 간격이 모두 맞으면 참이다.
- 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/10-page/design.md](../../../01-types/10-page/design.md) | `Page` 한 페이지의 추출 결과 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 배치 분석의 줄 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 추출한 문자 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md) | `TableCandidate` 해석 전의 표·셀 후보 | 계약 확정·선언 준비 | 구현 착수 전 |

## 상세 동작

1. SPDM request codes 또는 SPDM response codes가 실제 작은 제목이고 큰 제목에는 각 한두 자리의 양의 정수로 구성한 두 단계 절 번호와 공백이 앞에 붙는다. 큰 제목의 원문에는 절 번호 뒤의 공백이 없고 작은 제목은 원문과 일치한다. 두 줄의 왼쪽은 72.75pt에서 시작하고 큰 글씨가 13.5pt, 작은 글씨가 9pt다. 위치와 크기 비교 허용차는 0.01pt와 1e-9pt의 합이다.
2. 두 줄 모두 Helvetica-Bold이거나 큰 제목이 SegoeUI-Bold이고 작은 제목이 Arial-BoldMT여야 한다. 실패하지 않은 쪽에서 왼쪽 차이가 2.1pt 이하이고 작은 제목보다 오른쪽으로 길며 제목 아래 15pt 이내에 시작하는 표가 하나여야 한다.
3. 표의 첫 행은 높이 21pt인 칸 네 개다. 글자 중심이 이 영역에 있는 수평 7.5pt 문자들이 작은 제목과 같은 서체여야 한다. 각 칸의 원문을 x 오름차순으로 보아 요청에서는 Request와 Code value, 응답에서는 Response와 Value가 되고 마지막 두 칸은 Implementation requirement와 Message format으로 같아야 한다. 어느 글자도 칸 사이에 남지 않아야 한다. 전체 직사각형 격자와 참조문의 유일성은 호출 측에서 따로 확인한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _code_columns-01 정상 | 요청과 응답의 크기가 다른 동명 제목 쌍 | 각 코드 표의 네 열이 모두 맞으면 참이다. | 실물에서 이어 붙은 두 열의 글자를 좌표로 구분해 대조한다. |
| _code_columns-02 보류 | 다른 헤더 또는 코드 종류·글꼴·너비·표 개수·간격이 맞지 않는 후보 | 거짓이다. | 한 글자씩 지우거나 다른 칸에 놓고 간격과 크기 임계를 바꾼다. |
