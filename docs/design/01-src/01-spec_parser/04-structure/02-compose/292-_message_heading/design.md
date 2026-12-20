# spec_parser.structure.compose._message_heading 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._message_heading`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: SPDM 요청·응답의 두 줄 제목과 아래 구분선을 책갈피·목차·실제 원문으로 확인한다.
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
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선·도형의 선 조각
- [../../../01-types/09-headinghint/design.md](../../../01-types/09-headinghint/design.md)의 `HeadingHint` 북마크의 섹션 단서
- [../../../01-types/28-hint/design.md](../../../01-types/28-hint/design.md)의 `Hint` 배치 분석의 제목 단서
- [../../../01-types/04-issue/design.md](../../../01-types/04-issue/design.md)의 `Issue` 확인이 필요한 항목
- [../288-_heading_rule/design.md](../288-_heading_rule/design.md)의 절 제목 아래 SPDM 구분선의 네 변과 주변 간섭을 원문에서 확인한다.
- [../290-_message_contents/design.md](../290-_message_contents/design.md)의 메시지 제목과 일치하는 SPDM 목차 한두 줄의 원문과 인쇄 번호를 대조한다.
- [../291-_message_lines/design.md](../291-_message_lines/design.md)의 두 줄 SPDM 메시지 제목의 실제 서체·간격·원문 순서 및 간섭을 대조한다.

## 사용 조건과 보장

- 사용 전 조건: 해당 번호의 확정 본문 단서가 하나이며 여백 번호 검사가 켜져 있다.
- 정상 완료 시 보장: 결합한 원문, 전체 표시 제목 및 실제 아래 구분선의 외곽을 반환한다.
- 실패 시 보장: 증거가 다 맞지 않으면 None이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _message_heading(
    layout: Layout, page: LayoutPage, first: Line, number: str, title: str,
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
  - 의미·제약: 첫 줄이 있는 쪽
- `first`
  - 타입: `Line`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 본문 단서의 첫 줄
- `number`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 본문 절 번호
- `title`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 첫 줄에서 번호를 뺀 제목

## 반환값

- 정확한 타입: `tuple[Fragment, str, Box] | None`
- 결합한 원문, 전체 표시 제목 및 실제 아래 구분선의 외곽을 반환한다.
- 증거가 다 맞지 않으면 None이다. 예상하지 않은 내부 예외는 전달한다.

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
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge` 선·도형의 선 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/09-headinghint/design.md](../../../01-types/09-headinghint/design.md) | `HeadingHint` 북마크의 섹션 단서 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/28-hint/design.md](../../../01-types/28-hint/design.md) | `Hint` 배치 분석의 제목 단서 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/04-issue/design.md](../../../01-types/04-issue/design.md) | `Issue` 확인이 필요한 항목 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../288-_heading_rule/design.md](../288-_heading_rule/design.md) | 절 제목 아래 SPDM 구분선의 네 변과 주변 간섭을 원문에서 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../288-_heading_rule/design.md](../288-_heading_rule/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../290-_message_contents/design.md](../290-_message_contents/design.md) | 메시지 제목과 일치하는 SPDM 목차 한두 줄의 원문과 인쇄 번호를 대조한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../290-_message_contents/design.md](../290-_message_contents/design.md) | 목차 한두 줄과 실제 쪽 번호의 일치 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../291-_message_lines/design.md](../291-_message_lines/design.md) | 두 줄 SPDM 메시지 제목의 실제 서체·간격·원문 순서 및 간섭을 대조한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../291-_message_lines/design.md](../291-_message_lines/design.md) | 두 줄과 합친 원문의 글자·위치 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 정상 쪽이고 표 후보 추출 실패가 없다. 번호는 각각 0으로 시작하지 않는 한두 자리 정수 둘을 점으로 잇는다. 첫 줄은 이 번호와 공백 하나 및 첫 제목이다. 제목은 요청 이름과 request and로 끝나거나 응답 이름과 response까지 포함한다. 두 이름은 대문자로 시작하고 대문자·숫자·밑줄로 이어지는 두 글자 이상이다.
2. 첫 줄 하단과 간격이 3.375pt인 줄이 하나이고 공백 하나로 이어 원래 요청 이름 request and 응답 이름 response messages 형식을 이룬다. 단어 사이 공백은 한 칸씩이다. 줄 간격 오차는 0.01pt와 1e-9pt의 합이다.
3. 전체에서 해당 번호의 책갈피가 하나이고 같은 쪽과 전체 제목을 가리킨다. 두 줄 또는 같은 번호의 쪽 단서는 원래 첫 줄의 body 하나다.
4. 두 줄의 실물 제목과 마지막 줄 아래 독립된 네 변, 실제 목차와 인쇄 번호를 모두 대조한다. 구분선 좌우 6pt를 포함한 구간에서 선 아래 6pt 이내에 별도 획이 시작하면 보류한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _message_heading-01 일치 | 메시지 절의 마지막 단어나 응답 이름부터 둘째 줄에 있음 | 전체 제목과 원문, 선 외곽이 함께 확인된다. | 두 줄 제목과 번호, 원본 책갈피 및 목차를 대조한다. |
| _message_heading-02 보류 | 동일 모양의 그림 제목·다른 표기·복수 책갈피·단서 충돌·외곽 근거 누락 | None이다. | 어느 하나라도 다르게 바꾸고 보류를 확인한다. |
