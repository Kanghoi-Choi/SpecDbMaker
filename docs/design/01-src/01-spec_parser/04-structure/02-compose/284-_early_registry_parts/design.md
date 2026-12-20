# spec_parser.structure.compose._early_registry_parts 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._early_registry_parts`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 한 문단 안에 있는 무번호 등록 기관 표제와 두 줄 안내문을 원문에 맞는 두 요소 후보로 분리한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md)의 `Element` 파싱한 문단·그림·표 등 요소
- [../../../01-types/19-textcontent/design.md](../../../01-types/19-textcontent/design.md)의 `TextContent` 출력 텍스트
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 배치 분석의 줄
- [../../../01-types/57-textrun/design.md](../../../01-types/57-textrun/design.md)의 `TextRun` 공통 줄 연결이 생성하는 문자열·원문 조각·매핑
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 출력과 연결하는 원문 조각
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 추출한 문자
- [../24-_join_content/design.md](../24-_join_content/design.md)의 문장과 셀을 연결한 뒤 낱말 내부의 합성 공백만 매핑과 함께 제거한다.

## 사용 조건과 보장

- 사용 전 조건: 읽기 순서로 묶인 문단이 있고 소속과 관련 요소를 대조했다.
- 정상 완료 시 보장: 표제 문단과 안내문을 순서대로 반환한다. 연결이 확정되기 전까지는 후보로만 쓴다.
- 실패 시 보장: 조건이 맞지 않으면 None이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _early_registry_parts(
    item: Element, lines: tuple[Line, ...], doc_id: str, forms: set[str],
) -> tuple[Element, Element] | None:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `item`
  - 타입: `Element`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 원래 표제와 안내문인 단일 문단
- `lines`
  - 타입: `tuple[Line, ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 문단의 원문 줄
- `doc_id`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 원본 문서 ID
- `forms`
  - 타입: `set[str]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 문서의 확인된 약어와 이어진 표기

## 반환값

- 정확한 타입: `tuple[Element, Element] | None`
- 표제 문단과 안내문을 순서대로 반환한다. 연결이 확정되기 전까지는 후보로만 쓴다.
- 조건이 맞지 않으면 None이다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md) | `Element` 파싱한 문단·그림·표 등 요소 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/19-textcontent/design.md](../../../01-types/19-textcontent/design.md) | `TextContent` 출력 텍스트 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 배치 분석의 줄 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/57-textrun/design.md](../../../01-types/57-textrun/design.md) | `TextRun` 공통 줄 연결이 생성하는 문자열·원문 조각·매핑 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 출력과 연결하는 원문 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 추출한 문자 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../24-_join_content/design.md](../24-_join_content/design.md) | 문장과 셀을 연결한 뒤 낱말 내부의 합성 공백만 매핑과 함께 제거한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../24-_join_content/design.md](../24-_join_content/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 표지와 캡션이 없는 세 줄·세 조각의 수평 문단이고 각 줄에 원문 글자가 있으며 조각과 일치해야 한다. 첫 줄은 Arial-BoldMT의 Registry or standards body ID이고 뒤 두 줄은 굵은 글씨나 캡션이 아니다.
2. 일반 문단 연결 규칙으로 전체와 첫 줄 및 뒤 두 줄을 각각 연결한다. 원래의 전체 문자열·조각·매핑이 그대로이고 두 부분을 공백 한 칸으로 이으면 전체가 되며 원문 조각도 순서가 같아야 한다.
3. 표제는 원래 ID를 보존한다. 나머지는 원래 문단 생성과 같이 doc_id, kind, first_page, first_bbox, first_char_ids를 두 번째 줄에서 정한다. 키 정렬·유니코드 유지·추가 여백 없는 UTF-8 JSON의 SHA-256 소문자 16진수 앞에 element:를 붙인다. 각 부분은 해당 연결 결과와 기존 소속을 적용한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _early_registry_parts-01 분리 | 표제와 이어진 두 줄 안내문 | 안내문 첫 글자부터의 새 ID와 두 부분의 원문을 반환한다. | SPDM 1.1.5의 101쪽 표현과 분리 후 문자 지도를 대조한다. |
| _early_registry_parts-02 보류 | 잘못된 줄 수·겹치는 근거·원문 또는 매핑 불일치 | None이다. | 원문 조각·서체·캡션과 줄 순서를 바꾼다. |
