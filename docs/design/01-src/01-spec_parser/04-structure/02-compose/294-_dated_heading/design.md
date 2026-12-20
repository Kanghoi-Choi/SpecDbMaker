# spec_parser.structure.compose._dated_heading 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._dated_heading`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 표지의 판본과 날짜가 확인하는 SPDM 변경 이력 제목의 원문과 아래 선을 찾는다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/31-layout/design.md](../../../01-types/31-layout/design.md)의 `Layout` 구조 구성에 전달하는 배치 자료
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 한 페이지의 배치 분석 결과
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 배치 분석의 줄
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 출력과 연결하는 원문 조각
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 가시 페이지 위치의 네 좌표
- [../../../01-types/28-hint/design.md](../../../01-types/28-hint/design.md)의 `Hint` 배치 분석의 제목 단서
- [../../../01-types/04-issue/design.md](../../../01-types/04-issue/design.md)의 `Issue` 확인이 필요한 항목
- [../288-_heading_rule/design.md](../288-_heading_rule/design.md)의 절 제목 아래 SPDM 구분선의 네 변과 주변 간섭을 원문에서 확인한다.
- [../293-_date_parts/design.md](../293-_date_parts/design.md)의 판본 제목과 별도 서체로 뽑힌 공백·일자를 원문의 문자 순서대로 연결한다.

## 사용 조건과 보장

- 사용 전 조건: SPDM의 여백 번호 검사가 켜져 있고 단서가 하나인 확정 절이다.
- 정상 완료 시 보장: 세 조각을 합친 원문, 절 번호를 제외한 제목과 바로 아래 선의 위치를 반환한다.
- 실패 시 보장: 근거를 갖추지 못한 후보와 존재하지 않는 날짜는 None이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _dated_heading(
    layout: Layout, page: LayoutPage, line: Line, number: str, title: str,
) -> tuple[Fragment, str, Box] | None:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `layout`
  - 타입: `Layout`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 문서의 배치
- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 본문 단서의 쪽
- `line`
  - 타입: `Line`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 본문 제목 줄
- `number`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 원본 절 번호
- `title`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 공백이 생긴 본문 제목

## 반환값

- 정확한 타입: `tuple[Fragment, str, Box] | None`
- 세 조각을 합친 원문, 절 번호를 제외한 제목과 바로 아래 선의 위치를 반환한다.
- 근거를 갖추지 못한 후보와 존재하지 않는 날짜는 None이다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/31-layout/design.md](../../../01-types/31-layout/design.md) | `Layout` 구조 구성에 전달하는 배치 자료 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage` 한 페이지의 배치 분석 결과 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 배치 분석의 줄 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 출력과 연결하는 원문 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 가시 페이지 위치의 네 좌표 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/28-hint/design.md](../../../01-types/28-hint/design.md) | `Hint` 배치 분석의 제목 단서 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/04-issue/design.md](../../../01-types/04-issue/design.md) | `Issue` 확인이 필요한 항목 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../288-_heading_rule/design.md](../288-_heading_rule/design.md) | 절 제목 아래 SPDM 구분선의 네 변과 주변 간섭을 원문에서 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../288-_heading_rule/design.md](../288-_heading_rule/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../293-_date_parts/design.md](../293-_date_parts/design.md) | 판본 제목과 별도 서체로 뽑힌 공백·일자를 원문의 문자 순서대로 연결한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../293-_date_parts/design.md](../293-_date_parts/design.md) | 원본 숫자와 공백의 위치·근거 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 번호는 0으로 시작하지 않는 한두 자리 숫자 둘을 점으로 이은 값이다. Version과 세 숫자군으로 이뤄진 판본, 괄호 안에 연도 네 자리·월 두 자리와 하이픈 뒤의 공백만 있는 제목을 요구한다. 원문에서는 번호 뒤와 일자 자리의 공백 둘이 빠졌다. 제목 상단보다 2.4435pt 아래인 다른 줄이 두 개이며 허용차는 0.01pt와 1e-9pt의 합이다. 세 줄과 해당 번호의 단서는 body 하나다.
2. 표지와 제목 쪽은 실패하지 않았고 제목은 표지 다음 쪽 이후에 있으며 표 후보 추출 실패가 없다. 빠진 조각을 가로 위치와 원문으로 확인한다. 첫 쪽에서 양쪽 공백을 뺀 Date 및 Version 표기가 하나씩이다. 쌍점과 한 칸 공백 뒤의 날짜와 버전이 합친 원문에 정확히 일치하고 달력상 존재하는 날짜여야 한다.
3. 조각 두 줄을 빼고 제목 줄 아래 구분선을 확인한다. 합친 영역이 선에 닿지 않아야 한다. 목차와 북마크의 날짜를 판정의 근거로 넣지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _dated_heading-01 확인 | 분리된 공백·날짜와 같은 판본·날짜의 표지 | 제목과 가로선이 복원된다. | 변경 이력과 다른 날짜가 있는 목차를 그대로 보존한다. |
| _dated_heading-02 반례 | 없는 날짜·다른 표지·본문에 다른 단서·표 추출 실패·주변 간섭 | None이다. | 날짜를 바꾸고 선과 단서를 하나씩 변형한다. |
