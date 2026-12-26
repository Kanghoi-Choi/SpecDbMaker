# spec_parser.structure.compose._timing_pages 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._timing_pages`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 머리행 위치와 열 경계가 같은 네 쪽 시간 표에서 모든 원문 인용과 실제 남은 높이를 대조한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md)의 `Element` 앞뒤의 표와 원문 표제
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 쪽의 배치와 원문 후보
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md)의 `TableContent` 표의 열·행·머리글·셀
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 원문 격자와 표의 칸 후보
- [../60-_footer_box/design.md](../60-_footer_box/design.md)의 꼬리말 실선과 인쇄 번호 확인
- [../414-_page_columns/design.md](../414-_page_columns/design.md)의 원래 칸과 열의 이중선 확인
- [../413-_page_table/design.md](../413-_page_table/design.md)의 인쇄된 모든 글자와 인용 대조
- [../87-_plain_rows/design.md](../87-_plain_rows/design.md)의 원래 칸에서 각 행 높이 계산
- [../416-_timing_fields/design.md](../416-_timing_fields/design.md)의 네 부분의 전체 행과 매개변수 대조

## 사용 조건과 보장

- 사용 전 조건: 모든 원문 자료는 한 문서에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: 지정한 모든 조건을 만족할 때에만 참이다.
- 실패 시 보장: 근거가 모자라거나 충돌하면 거짓이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 표제와 절, 여백 번호 및 연결 대상 식별자를 별도로 대조한다.

## 호출 정의

```python
def _timing_pages(tables: tuple[Element, ...], pages: tuple[LayoutPage, ...]) -> bool:
    ...
```

모듈 함수이므로 암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `tables`
  - 타입: `tuple[Element, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 아직 쪽을 연결하기 전의 독립 표 네 개
- `pages`
  - 타입: `tuple[LayoutPage, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 대응하는 네 원문 쪽의 연속된 배치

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
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage` 쪽의 배치와 원문 후보 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 원문 좌표 네 개로 나타낸 영역 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md) | `TableContent` 표의 열·행·머리글·셀 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md) | `TableCandidate` 원문 격자와 표의 칸 후보 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../60-_footer_box/design.md](../60-_footer_box/design.md) | 꼬리말 실선과 인쇄 번호 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../60-_footer_box/design.md](../60-_footer_box/design.md) | 꼬리말 실선과 인쇄 번호 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../414-_page_columns/design.md](../414-_page_columns/design.md) | 원래 칸과 열의 이중선 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../414-_page_columns/design.md](../414-_page_columns/design.md) | 원래 칸과 열의 이중선 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../413-_page_table/design.md](../413-_page_table/design.md) | 인쇄된 모든 글자와 인용 대조 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../413-_page_table/design.md](../413-_page_table/design.md) | 인쇄된 모든 글자와 인용 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../87-_plain_rows/design.md](../87-_plain_rows/design.md) | 원래 칸에서 각 행 높이 계산 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../87-_plain_rows/design.md](../87-_plain_rows/design.md) | 원래 칸에서 각 행 높이 계산 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../416-_timing_fields/design.md](../416-_timing_fields/design.md) | 네 부분의 전체 행과 매개변수 대조 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../416-_timing_fields/design.md](../416-_timing_fields/design.md) | 네 부분의 전체 행과 매개변수 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 판독 실패가 없는 연속한 네 쪽과 네 개의 표가 필요하다. 쪽 크기는 612×792포인트이며 인쇄된 번호가 실제 쪽 번호와 같고 여백 번호가 없어야 한다. 표에 별도 표제나 표시용 문자 대응이 붙어 있지 않아야 한다.
2. 쪽마다 [../60-_footer_box/design.md](../60-_footer_box/design.md)에서 얻은 구분선과 [../414-_page_columns/design.md](../414-_page_columns/design.md)에서 얻은 다섯 열의 인쇄 경계 여섯 개가 모두 같아야 한다. [../413-_page_table/design.md](../413-_page_table/design.md)로 첫 글자에서 마지막 글자까지 전체 칸과 SegoeUI-Bold 머리글을 대조한다.
3. 표의 첫 위치 근거에 일치하는 원래 후보와 [../87-_plain_rows/design.md](../87-_plain_rows/design.md)로 각 행을 얻는다. 표의 위는 91.125포인트, 머리행 높이는 21포인트로 각각 ±0.01포인트를 허용한다. 아랫변은 쪽 높이의 50% 초과 80% 미만이고 꼬리말 위에 있어야 한다.
4. [../416-_timing_fields/design.md](../416-_timing_fields/design.md)에 네 표의 내용을 전달한다. 첫 쪽 여백에는 다음 쪽 첫 행은 들어가도 두 행 모두는 들어가지 않아야 한다. 둘째와 셋째 쪽의 아래 여백에는 다음 쪽의 첫 행인 WT와 WTMax가 각각 들어가지 않아야 한다. 이 두 비교와 표의 위·머리행 높이 비교에 10억분의 1포인트 계산 오차를 허용한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| timing-pages | 동일한 인쇄 열과 머리글, 모든 글자가 인용된 네 쪽 | 아홉 행과 각 여백 조건을 모두 확인하면 참 | 시간 표 첫 쪽에서 T2 한 행이 들어가는 경우와 뒤 두 번의 큰 행을 비교한다. |
| timing-pages-hold | 중복 후보·다른 쪽 번호·이중선 누락·잘린 셀·별도 원문이나 주석 | 거짓 | 네 쪽 사이에 독립 행을 추가하고 실제 테두리와 남은 높이를 변경한다. |
