# spec_parser.structure.compose._oid_paragraph 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._oid_paragraph`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 정의 예제를 검색 가능한 본문으로 만들고 줄별 원문 위치·배경과 한 줄짜리 표제를 함께 둔다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md)의 Python 3.12 가상환경을 사용한다. 가시 쪽의 길이와 좌표 단위는 포인트다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box`의 원문 위치와 자료 구조를 참조한다.
- [../../../01-types/24-section/design.md](../../../01-types/24-section/design.md)의 `Section`의 원문 위치와 자료 구조를 참조한다.
- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md)의 `Element`의 원문 위치와 자료 구조를 참조한다.
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line`의 원문 위치와 자료 구조를 참조한다.
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 문자 없는 배경 근거의 위치를 참조한다.
- [../../../01-types/19-textcontent/design.md](../../../01-types/19-textcontent/design.md)의 문단과 표제의 표시 자료를 참조한다.
- [../../05-text/02-join_lines/design.md](../../05-text/02-join_lines/design.md)로 원래 줄 순서의 본문 및 표제 조각과 매핑을 만든다.

## 사용 조건과 보장

- 사용 전 조건: 한 대상 절에서 확인한 정의 예제의 표제와 원래 배치 줄을 전달한다.
- 정상 완료 시 보장: 표제와 배경, 본문 문자에 각각 원문 근거가 붙은 독립 문단을 반환한다.
- 실패 시 보장: 줄 연결 오류는 원래 예외를 전달한다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 판정 범위 밖의 원래 후보와 검수 근거를 유지한다.

## 호출 정의

```python
def _oid_paragraph(doc_id: str, section: Section, title: Line, lines: tuple[Line, ...], box: Box) -> Element:
    ...
```

암묵적인 수신 객체가 없다. 인자는 선언한 순서에 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `doc_id`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 원문을 식별하는 문서 ID
- `section`
  - 타입: `Section`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 원문 표제부터 정의의 끝까지 포함하는 확정 대상 절
- `title`
  - 타입: `Line`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: OID 정의를 설명하는 원래 표제 줄
- `lines`
  - 타입: `tuple[Line, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 원래 읽기 순서대로 모은 줄과 문자
- `box`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 가시 쪽 왼쪽 위 기준의 양의 폭과 높이를 가진 후보 외곽

## 반환값

- 정확한 타입: `Element`
- 표제와 배경, 본문 문자에 각각 원문 근거가 붙은 독립 문단을 반환한다.
- 줄 연결 오류는 원래 예외를 전달한다.

## 상태·외부 변화

입력과 그 내부 객체를 변경하지 않는다. 호출별 지역 자료만 만들며 파일·네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box`의 원문 위치와 자료 구조 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/24-section/design.md](../../../01-types/24-section/design.md) | `Section`의 원문 위치와 자료 구조 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md) | `Element`의 원문 위치와 자료 구조 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line`의 원문 위치와 자료 구조 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | 문자 없는 배경 근거의 위치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/19-textcontent/design.md](../../../01-types/19-textcontent/design.md) | 문단과 표제의 표시 자료 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../05-text/02-join_lines/design.md](../../05-text/02-join_lines/design.md) | 실제 줄들의 본문·표제 문자 연결 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../05-text/02-join_lines/design.md](../../05-text/02-join_lines/design.md) | 실제 줄들의 본문·표제 문자 연결 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 원래 배치 줄을 본문, 한 줄짜리 제목을 표제 위치로 따로 연결한다. 조각 사이에 필요한 삽입 공백만 표시하고 원문 문자열은 그대로 둔다. 물리 줄과 들여쓰기 위치는 조각 외곽으로 남긴다.
2. 본문 다음에 문자 없는 배경 근거를 한 번 두고 그 뒤에 표제 조각을 붙인다. 표제의 실제 문자 매핑은 이 위치를 참조하고 합성 공백에는 원문 위치를 만들지 않는다.
3. 문서 ID·문단 종류·원래 쪽·첫 본문 줄 외곽과 문자 ID를 정규 JSON으로 직렬화해 SHA-256을 구하고 element:를 붙인다. 절에 속한 대상 문단 한 개를 생성한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _oid_paragraph-01 정상 | 제목과 FALSE를 포함한 정의 | 실제 제목은 한 번, FALSE는 정의의 일부 | 인덱스·합성 공백·문단 ID를 대조하고 저장 후 다시 연다. |
| _oid_paragraph-02 보류 | 줄의 원문과 매핑이 불일치 | 연결 예외 전달 | 손상된 배치 줄로 호출한다. |
