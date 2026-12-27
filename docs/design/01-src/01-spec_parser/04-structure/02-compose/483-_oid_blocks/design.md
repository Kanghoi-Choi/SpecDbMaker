# spec_parser.structure.compose._oid_blocks 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._oid_blocks`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 확정된 한 절에서 표제와 연속한 인증서 OID 정의만 독립된 본문으로 구분한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md)의 Python 3.12 가상환경을 사용한다. 가시 쪽의 길이와 좌표 단위는 포인트다.

## 참조 계약

- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge`의 원문 위치와 자료 구조를 참조한다.
- [../../../01-types/09-headinghint/design.md](../../../01-types/09-headinghint/design.md)의 `HeadingHint`의 원문 위치와 자료 구조를 참조한다.
- [../../../01-types/24-section/design.md](../../../01-types/24-section/design.md)의 `Section`의 원문 위치와 자료 구조를 참조한다.
- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md)의 `Element`의 원문 위치와 자료 구조를 참조한다.
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line`의 원문 위치와 자료 구조를 참조한다.
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage`의 원문 위치와 자료 구조를 참조한다.
- [../480-_oid_frame/design.md](../480-_oid_frame/design.md)에 따라 OID 표제의 여백 번호와 본문 바로 위아래에서 같은 폭으로 닫힌 둥근 배경을 찾는다.
- [../481-_oid_lines/design.md](../481-_oid_lines/design.md)에 따라 한 배경의 고정폭 문자를 인쇄 줄로 나누고 배경 밖에 인쇄된 마지막 정의의 끝까지 보존한다.
- [../482-_oid_paragraph/design.md](../482-_oid_paragraph/design.md)에 따라 정의 예제를 검색 가능한 본문으로 만들고 줄별 원문 위치·배경과 한 줄짜리 표제를 함께 둔다.

## 사용 조건과 보장

- 사용 전 조건: 표 후보 추출에 성공하고 여백 번호와 무번호 표제의 사용을 허용한 SPDM 한 쪽을 전달한다.
- 정상 완료 시 보장: 각 정의의 독립 문단과 원래 표제·본문 줄, 배경 획을 순서대로 반환한다.
- 실패 시 보장: 전제에 어긋난 표제의 영역은 포함하지 않는다. 해당하는 정의가 없으면 빈 튜플이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 판정 범위 밖의 원래 후보와 검수 근거를 유지한다.

## 호출 정의

```python
def _oid_blocks(
    page: LayoutPage, sections: list[Section], unlocated: list[HeadingHint], excluded: set[str], doc_id: str,
) -> tuple[tuple[Element, tuple[Line, ...], tuple[Edge, ...]], ...]:
    ...
```

암묵적인 수신 객체가 없다. 인자는 선언한 순서에 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 대상의 인쇄선·원문 문자·여백 번호를 보존한 한 쪽
- `sections`
  - 타입: `list[Section]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 원문 순서대로 정리한 대상 절과 관련 절
- `unlocated`
  - 타입: `list[HeadingHint]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 원문에서 시작 위치를 확정하지 못한 제목 단서
- `excluded`
  - 타입: `set[str]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 머리말·꼬리말·여백 번호·제목에 이미 배정한 원문 ID
- `doc_id`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 원문을 식별하는 문서 ID

## 반환값

- 정확한 타입: `tuple[tuple[Element, tuple[Line, ...], tuple[Edge, ...]], ...]`
- 각 정의의 독립 문단과 원래 표제·본문 줄, 배경 획을 순서대로 반환한다.
- 전제에 어긋난 표제의 영역은 포함하지 않는다. 해당하는 정의가 없으면 빈 튜플이다.

## 상태·외부 변화

입력과 그 내부 객체를 변경하지 않는다. 호출별 지역 자료만 만들며 파일·네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge`의 원문 위치와 자료 구조 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/09-headinghint/design.md](../../../01-types/09-headinghint/design.md) | `HeadingHint`의 원문 위치와 자료 구조 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/24-section/design.md](../../../01-types/24-section/design.md) | `Section`의 원문 위치와 자료 구조 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md) | `Element`의 원문 위치와 자료 구조 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line`의 원문 위치와 자료 구조 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage`의 원문 위치와 자료 구조 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../480-_oid_frame/design.md](../480-_oid_frame/design.md) | OID 표제의 여백 번호와 본문 바로 위아래에서 같은 폭으로 닫힌 둥근 배경을 찾는다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../480-_oid_frame/design.md](../480-_oid_frame/design.md) | OID 표제의 여백 번호와 본문 바로 위아래에서 같은 폭으로 닫힌 둥근 배경을 찾는다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../481-_oid_lines/design.md](../481-_oid_lines/design.md) | 한 배경의 고정폭 문자를 인쇄 줄로 나누고 배경 밖에 인쇄된 마지막 정의의 끝까지 보존한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../481-_oid_lines/design.md](../481-_oid_lines/design.md) | 한 배경의 고정폭 문자를 인쇄 줄로 나누고 배경 밖에 인쇄된 마지막 정의의 끝까지 보존한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../482-_oid_paragraph/design.md](../482-_oid_paragraph/design.md) | 정의 예제를 검색 가능한 본문으로 만들고 줄별 원문 위치·배경과 한 줄짜리 표제를 함께 둔다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../482-_oid_paragraph/design.md](../482-_oid_paragraph/design.md) | 정의 예제를 검색 가능한 본문으로 만들고 줄별 원문 위치·배경과 한 줄짜리 표제를 함께 둔다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 쪽 추출과 인쇄 번호를 확인한다. otherName, DMTF SPDM Extension Format, Hardware identity OID, Mutable certificate OID의 네 표제 중 한 줄로 인쇄된 수평 굵은 표제만 고른다. 같은 제목의 중복은 제외한다.
2. 각 제목 바로 아래에서 분리 가능한 배경을 확인한다. 제목 시작 바로 앞의 절은 확정된 대상 절이어야 하고 위치를 모르는 제목이나 중간 절 경계가 없어야 한다.
3. 표제와 원문 순서가 이어지는 고정폭 줄과 정의의 의미를 확인한다. 통과한 경우에만 새 문단과 입력에서 따로 떼어 둘 줄·배경 획을 함께 반환한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _oid_blocks-01 정상 | 한 쪽의 독립된 짧은 정의 두 개 | 소속 절과 표제를 유지하는 두 문단 | 각 절 시작과 배경·첫 글자를 대조한다. |
| _oid_blocks-02 보류 | 중복 표제, 절 미확정, 제외 근거 충돌 | 해당 묶음 제외 | 조건을 따로 바꿔 원래 판독으로 남는지 대조한다. |
