# spec_parser.structure.compose._responder_caption 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._responder_caption`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 기능 표와 같은 절에 있는 무번호 표제 한 줄만 떼어 내고 뒤의 설명과 코드 배경을 보존한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출
- 분해 검토: 같은 표제 한 줄의 매핑을 문단에서 떼어 표로 옮기는 쌍을 함께 반환한다. 두 요소의 조각 인덱스와 합성 공백 처리를 같은 위치에서 유지한다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md)의 Python 3.12 가상환경을 사용한다. 가시 쪽의 길이와 좌표 단위는 포인트다.

## 참조 계약

- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md)의 `Element`의 원문 위치와 자료 구조를 참조한다.
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line`의 원문 위치와 자료 구조를 참조한다.
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage`의 원문 위치와 자료 구조를 참조한다.
- [../../15-spdm_tables/10-responder_start/design.md](../../15-spdm_tables/10-responder_start/design.md)에 따라 Responder 기능 표가 바이트 0의 처음 세 비트와 해당 역할의 설명으로 시작하는지 본다.
- [../269-_printed_table_label/design.md](../269-_printed_table_label/design.md)에 따라 표제 문단이 원문의 수평 굵은 글자 한 줄과 일대일로 대응하는지 확인한다.
- [../254-_error_margin/design.md](../254-_error_margin/design.md)에 따라 표제 앞의 번호를 확인하고 번호만 따로 그린 경우에는 안내문 번호까지 대조한다.

## 사용 조건과 보장

- 사용 전 조건: 한 절의 문단과 그 바로 뒤에 오는 기능 표를 전달한다.
- 정상 완료 시 보장: 설명의 새 요소와 표제를 연결한 표 사본을 차례로 돌려준다.
- 실패 시 보장: 한 줄이라도 귀속이 불명확하면 None이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 판정 범위 밖의 원래 후보와 검수 근거를 유지한다.

## 호출 정의

```python
def _responder_caption(
    paragraph: Element, table: Element, lines: tuple[Line, ...], page: LayoutPage, doc_id: str,
) -> tuple[Element, Element] | None:
    ...
```

암묵적인 수신 객체가 없다. 인자는 선언한 순서에 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `paragraph`
  - 타입: `Element`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 표제와 안내 설명을 포함한 단일 문단
- `table`
  - 타입: `Element`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 머리행과 칸별 원문을 포함하는 표
- `lines`
  - 타입: `tuple[Line, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 원래 읽기 순서대로 모은 줄과 문자
- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 대상의 인쇄선·원문 문자·여백 번호를 보존한 한 쪽
- `doc_id`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 원문을 식별하는 문서 ID

## 반환값

- 정확한 타입: `tuple[Element, Element] | None`
- 설명의 새 요소와 표제를 연결한 표 사본을 차례로 돌려준다.
- 한 줄이라도 귀속이 불명확하면 None이다.

## 상태·외부 변화

입력과 그 내부 객체를 변경하지 않는다. 호출별 지역 자료만 만들며 파일·네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md) | `Element`의 원문 위치와 자료 구조 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line`의 원문 위치와 자료 구조 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage`의 원문 위치와 자료 구조 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../15-spdm_tables/10-responder_start/design.md](../../15-spdm_tables/10-responder_start/design.md) | Responder 기능 표가 바이트 0의 처음 세 비트와 해당 역할의 설명으로 시작하는지 본다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../15-spdm_tables/10-responder_start/design.md](../../15-spdm_tables/10-responder_start/design.md) | Responder 기능 표가 바이트 0의 처음 세 비트와 해당 역할의 설명으로 시작하는지 본다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../269-_printed_table_label/design.md](../269-_printed_table_label/design.md) | 표제 문단이 원문의 수평 굵은 글자 한 줄과 일대일로 대응하는지 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../269-_printed_table_label/design.md](../269-_printed_table_label/design.md) | 표제 문단이 원문의 수평 굵은 글자 한 줄과 일대일로 대응하는지 확인한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../254-_error_margin/design.md](../254-_error_margin/design.md) | 표제 앞의 번호를 확인하고 번호만 따로 그린 경우에는 안내문 번호까지 대조한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../254-_error_margin/design.md](../254-_error_margin/design.md) | 표제 앞의 번호를 확인하고 번호만 따로 그린 경우에는 안내문 번호까지 대조한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 대상 절의 참조·병합·별도 표제가 없는 문단과 표를 요구한다. 첫 줄은 Responder flag fields definitions이고 다음 일반 설명은 Unless otherwise stated, if a Responder indicates support로 시작한다. 응답자 비트의 시작을 대조한다.
2. 첫 줄과 뒤 설명의 여백 번호가 연속이고 부착할 한 줄이 원문의 굵은 표제인지 확인한다. 나머지 문단 조각은 같은 줄 순서와 문자 없는 배경 근거만 허용한다.
3. 제목과 뒤 설명 사이에만 있는 합성 공백 하나를 없애고, 원문 문서 ID·종류·남은 첫 줄의 쪽·외곽·문자 ID를 정규 JSON으로 인코딩한 SHA-256에 element:를 붙여 문단 ID를 만든다.
4. 문단의 문자열과 매핑을 제목 길이와 공백만큼 앞으로 당기고 원문 참조 인덱스를 하나씩 줄인다. 제목은 표의 마지막 조각 뒤에 caption으로 붙이고 caption.text 매핑을 옮긴다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _responder_caption-01 정상 | 표제·설명·배경이 한 문단 | 제목은 표에 한 번, 설명과 배경은 기존 절의 문단 | 첫 설명 문자로 만든 ID와 모든 매핑을 비교한다. |
| _responder_caption-02 보류 | 중간 제목이나 실제 공백, 다른 역할의 표 | None | 여백 번호와 원문 근거를 바꾼다. |
