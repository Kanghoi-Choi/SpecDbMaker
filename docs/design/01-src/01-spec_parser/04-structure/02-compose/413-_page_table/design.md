# spec_parser.structure.compose._page_table 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._page_table`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 쪽 끝까지 이어진 표의 첫 머리부터 모든 칸의 글자와 원문 번호, 앞 표제가 있으면 해당 문구를 대조한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md)의 `Element` 앞뒤의 표와 원문 표제
- [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md)의 `TableContent` 표의 열·행·머리글·셀
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 쪽의 배치와 원문 후보
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 원문 조각과 문자 ID
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 읽은 문자와 배치
- [../252-_error_rows/design.md](../252-_error_rows/design.md)의 단일 머리글의 직사각형 표 확인
- [../14-_source_sequence/design.md](../14-_source_sequence/design.md)의 한 쪽의 문자 순서 대조
- [../254-_error_margin/design.md](../254-_error_margin/design.md)의 표제 앞 여백 번호 확인

## 사용 조건과 보장

- 사용 전 조건: 원래 한 쪽의 배치와 같은 문서에서 조합한 표를 사용한다.
- 정상 완료 시 보장: 지정한 모든 조건을 만족할 때에만 참이다.
- 실패 시 보장: 근거가 모자라거나 충돌하면 거짓이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 위아래 테두리와 다른 쪽의 행, 실제 표제 내용 및 표 연결을 별도로 확인한다.

## 호출 정의

```python
def _page_table(element: Element, page: LayoutPage, font: str) -> bool:
    ...
```

모듈 함수이므로 암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `element`
  - 타입: `Element`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 다른 쪽과 결합하기 전의 표
- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 해당 표가 있는 한 쪽의 원문 배치
- `font`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 머리글에 기대한 Helvetica-Bold 또는 SegoeUI-Bold 글꼴

## 반환값

- 정확한 타입: `bool`
- 지정한 모든 조건을 만족할 때에만 참이다.
- 근거가 모자라거나 충돌하면 거짓이다.

## 상태·외부 변화

입력과 그 내부 자료를 변경하지 않는다. 파일이나 네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md) | `Element` 앞뒤의 표와 원문 표제 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md) | `TableContent` 표의 열·행·머리글·셀 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage` 쪽의 배치와 원문 후보 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 원문 조각과 문자 ID | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 읽은 문자와 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../252-_error_rows/design.md](../252-_error_rows/design.md) | 단일 머리글의 직사각형 표 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../252-_error_rows/design.md](../252-_error_rows/design.md) | 단일 머리글의 직사각형 표 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 한 쪽의 문자 순서 대조 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 한 쪽의 문자 순서 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../254-_error_margin/design.md](../254-_error_margin/design.md) | 표제 앞 여백 번호 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../254-_error_margin/design.md](../254-_error_margin/design.md) | 표제 앞 여백 번호 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 같은 절의 직접 대상인 이미 판독한 표이며 병합·연관 없는 요소여야 한다. [../252-_error_rows/design.md](../252-_error_rows/design.md)로 한 줄의 머리행과 모든 칸이 채워진 4~5열의 직사각형인지 확인한다. 주어진 쪽의 모든 글자 번호가 서로 달라야 한다.
2. 각 칸을 행·열 순서로 방문한다. 본문 조각은 해당 쪽의 수평 글자를 인용해야 하며 조각의 원문을 이어 공백을 제외한 값이 칸의 표시값에서 공백을 뺀 값과 같아야 한다. 인용 번호로 같은 글자를 모두 같은 순서로 얻을 수 있고 한 항목이 한 글자여야 한다. 머리글은 지정한 글꼴이며 7.5포인트에서 0.01포인트와 10억분의 1포인트 이내이다.
3. 모든 칸의 인용 문자를 [../14-_source_sequence/design.md](../14-_source_sequence/design.md)에 넘겨 한 쪽의 끊김 없는 원문인지 확인한다. 셀의 마지막 글자는 배치의 줄에서 얻은 마지막 원문 문자와 같아야 한다. 표제가 없으면 이 쪽의 첫 글자부터 모든 원문을 써야 한다.
4. 표제가 있으면 같은 쪽에 수평 표제 조각 하나가 있고 글자와 표시가 일치해야 한다. [../254-_error_margin/design.md](../254-_error_margin/design.md)에 원문 표제와 해당 쪽을 전달해 표제 앞 번호를 확인한다. 인쇄한 글자가 표제 전체와 일치하고 그 뒤 곧바로 첫 칸이 시작되어야 한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| page-table | 표제로 시작한 네 열 표, 첫 문자에서 시작한 네 열 또는 다섯 열 표 | 수평 원문과 인용이 온전히 일치할 때 참 | 머리행부터 끝까지 실제 표시와 원문, 표제 직전의 왼쪽 번호와 배치를 대조한다. |
| page-table-hold | 표제 누락, 칸 순서 바꿈, 미판독, 다른 원문, 글자 중복이나 별도 후속 문단 | 거짓 | 글자와 조각 하나를 바꾸거나 행 뒤에 다른 문자를 추가하고 보류를 확인한다. |
