# _transfer_table 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._transfer_table`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 분할 수신 메시지의 인용문과 단독 표제를 바로 뒤의 바이트 표와 대조한다.
- 호출 형태: 모듈 내부 일반 함수
- 실행 형태: 동기 일반 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다.

## 참조 계약

- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md)의 표·제목·도입 문단 계약을 따른다.
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 표제 행의 원문 계약을 따른다.
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 쪽 크기와 여백 번호 계약을 따른다.
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 글자와 쪽 번호 계약을 따른다.
- [../237-_table_context/design.md](../237-_table_context/design.md)의 표제 원문과 앞뒤 설명·표의 대조 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 미연결 표제를 한 줄로 확인했고 직전 설명과 바로 뒤 표가 있다. 두 쪽의 표 추출이 성공했다.
- 정상 완료 시 보장: 표제와 같은 메시지의 바이트 표가 인쇄상 같은 위치에 이어질 때만 참이다.
- 실패 시 보장: 입력을 수정하지 않는다. 계약 위반 등 예기치 않은 예외는 호출자에게 전달한다.
- 호출자 책임: 다른 제목이 있으면 그 제목의 전면 근거와 지적을 남긴다. 표의 칸과 인용문은 그대로 둔다.

## 호출 정의

```python
def _transfer_table(
    intro: Element, label: Element, target: Element, line: Line, first: LayoutPage, last: LayoutPage,
) -> bool:
    ...
```

## 매개변수

### 필수 매개변수

- `intro`
  - 타입: `Element`
  - 전달 방식: 위치 또는 이름
  - 의미: 설명 문단
  - 제약: 단독 표제 직전
- `label`
  - 타입: `Element`
  - 전달 방식: 위치 또는 이름
  - 의미: 단독 제목
  - 제약: 한 줄의 일반 문단
- `target`
  - 타입: `Element`
  - 전달 방식: 위치 또는 이름
  - 의미: 바이트 표
  - 제약: 제목 직후의 독립 표
- `line`
  - 타입: `Line`
  - 전달 방식: 위치 또는 이름
  - 의미: 미연결 제목 행
  - 제약: 원문 행
- `first`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미: 제목이 인쇄된 쪽
  - 제약: 정상 배치
- `last`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미: 표가 있는 쪽
  - 제약: 같은 크기의 같은 쪽 또는 바로 다음 쪽

## 반환값

표제·설명과 실제 메시지 형식이 일치하면 True이며 그 밖에는 False다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md) | 표·제목·도입 문단 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | 표제 행의 원문 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | 쪽 크기와 여백 번호 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | 글자와 쪽 번호 | 계약·선언 | 구현 착수 전 |
| [../237-_table_context/design.md](../237-_table_context/design.md) | 번호 표제와 설명·표가 같은 절에 있으며 원문 한 줄과 일치하는지 대조한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../237-_table_context/design.md](../237-_table_context/design.md) | 앞뒤 문단과 표의 독립성·공통 소속·원문 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../223-_transfer_cells/design.md](../223-_transfer_cells/design.md) | 요청·응답별 열과 행의 내용 확인 | 계약·선언 | 호출부 작성 전 |
| [../223-_transfer_cells/design.md](../223-_transfer_cells/design.md) | 요청·응답별 열과 행의 내용 확인 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |

## 상세 동작

1. _table_context에 인자를 그대로 넘겨 거짓이면 보류한다. 설명, 제목, 실제 표가 같은 확정 절에 있다. 쪽 크기가 같고 조합 전에 다른 표제나 미확정 표시가 없으며 제목과 표에는 별도 참조가 없고 표는 아직 병합되지 않았다.
2. 제목은 굵고 회전 없는 한 줄이며 번호와 CHUNK_GET 요청 또는 CHUNK_RESPONSE 응답의 형식을 나타낸다. 원문 순서와 글자, 내용 조각과 표제의 문구가 같고 앞의 설명도 같은 표제와 요청·응답 종류를 가리켜야 한다.
3. 왼쪽 여백 번호 하나가 표제 위쪽에서 글자 크기의 15% 이내에 있고 표제와 표의 왼쪽 차이는 1포인트 이하다. 표 너비는 쪽의 70% 이상이고 제목보다 오른쪽으로 길다. 인용문과 표제가 겹치지 않는다.
4. 같은 쪽은 표제 간격이 글자 크기의 1.5배 초과 1.65배 이하다. 바로 다음 쪽에 놓인 경우 표제는 앞쪽 하단 20%, 표는 뒤쪽 상단 15%에서 시작한다. 여백·가로 차이와 같은 쪽 간격 상한에 표현 오차 10⁻⁹포인트를 허용한다. 표의 필드와 요청·응답 종류를 대조한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| transfer-table | 고립된 단독 표제와 도입 문단, 별개 표와 도해 | 바이트 표가 설명과 같은 절에서 이어지는 경우만 참 | SPDM 1.2.1의 154~155쪽과 다른 번호·위치·필드를 대조한다. |
