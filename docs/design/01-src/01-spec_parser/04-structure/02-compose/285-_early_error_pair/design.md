# spec_parser.structure.compose._early_error_pair 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._early_error_pair`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 확인한 초기 오류 응답 표 앞의 무번호 표제 문단을 연결하고 해당 안내문을 별도로 남긴다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md)의 `Element` 파싱한 문단·그림·표 등 요소
- [../../../01-types/19-textcontent/design.md](../../../01-types/19-textcontent/design.md)의 `TextContent` 출력 텍스트
- [../../../01-types/57-textrun/design.md](../../../01-types/57-textrun/design.md)의 `TextRun` 공통 줄 연결이 생성하는 문자열·원문 조각·매핑
- [../../../01-types/18-textmap/design.md](../../../01-types/18-textmap/design.md)의 `TextMap` 출력 문자와 원문의 대응
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 출력과 연결하는 원문 조각
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 한 페이지의 배치 분석 결과
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 배치 분석의 줄
- [../284-_early_registry_parts/design.md](../284-_early_registry_parts/design.md)의 한 문단 안에 있는 무번호 등록 기관 표제와 두 줄 안내문을 원문에 맞는 두 요소 후보로 분리한다.
- [../283-_early_error_position/design.md](../283-_early_error_position/design.md)의 무번호 오류 표제와 여백 번호, 안내문 및 표 시작 위치가 함께 맞는지 대조한다.
- [../../05-text/02-join_lines/design.md](../../05-text/02-join_lines/design.md)의 원문 한 줄을 표제와 표시 매핑으로 연결한다.

## 사용 조건과 보장

- 사용 전 조건: 해당 문서의 오류 응답 표 전체와 기존 제목을 대조했으며 외부 참조나 모호한 배치가 없다.
- 정상 완료 시 보장: 표제가 추가된 표와 보존할 안내문 또는 None을 순서쌍으로 반환한다.
- 실패 시 보장: 대조가 실패하면 None이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _early_error_pair(
    group: tuple[Element, ...], lines: tuple[Line, ...], name: str, first: LayoutPage, last: LayoutPage,
    doc_id: str, forms: set[str],
) -> tuple[Element, Element | None] | None:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `group`
  - 타입: `tuple[Element, ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 표제 후보부터 표까지 빠짐없이 정렬한 요소
- `lines`
  - 타입: `tuple[Line, ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 첫 문단의 원문 줄
- `name`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 표의 실제 필드와 인용에서 확인한 문구
- `first`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 첫 문단의 쪽
- `last`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 표의 시작 쪽
- `doc_id`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 원본 문서 ID
- `forms`
  - 타입: `set[str]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 본문 연결용 확인 표기

## 반환값

- 정확한 타입: `tuple[Element, Element | None] | None`
- 표제가 추가된 표와 보존할 안내문 또는 None을 순서쌍으로 반환한다.
- 대조가 실패하면 None이다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md) | `Element` 파싱한 문단·그림·표 등 요소 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/19-textcontent/design.md](../../../01-types/19-textcontent/design.md) | `TextContent` 출력 텍스트 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/57-textrun/design.md](../../../01-types/57-textrun/design.md) | `TextRun` 공통 줄 연결이 생성하는 문자열·원문 조각·매핑 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/18-textmap/design.md](../../../01-types/18-textmap/design.md) | `TextMap` 출력 문자와 원문의 대응 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 출력과 연결하는 원문 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage` 한 페이지의 배치 분석 결과 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 배치 분석의 줄 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../284-_early_registry_parts/design.md](../284-_early_registry_parts/design.md) | 한 문단 안에 있는 무번호 등록 기관 표제와 두 줄 안내문을 원문에 맞는 두 요소 후보로 분리한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../284-_early_registry_parts/design.md](../284-_early_registry_parts/design.md) | 한 문단의 안내문 ID와 표제 매핑 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../283-_early_error_position/design.md](../283-_early_error_position/design.md) | 무번호 오류 표제와 여백 번호, 안내문 및 표 시작 위치가 함께 맞는지 대조한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../283-_early_error_position/design.md](../283-_early_error_position/design.md) | 표제의 인쇄 조건과 안내문·표 위치 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../05-text/02-join_lines/design.md](../../05-text/02-join_lines/design.md) | 원문 한 줄을 표제와 표시 매핑으로 연결한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../05-text/02-join_lines/design.md](../../05-text/02-join_lines/design.md) | 표제의 단일 조각과 문자 순서 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 문단과 한 표 사이에 별도 안내문 한 개만 허용한다. 앞 줄의 문자열은 기대 문구와 같고 그 쪽의 굵은 캡션 중 같은 문구가 하나다. 표에 기존 매핑과 표제가 없고 시작 쪽의 evidence만 있다.
2. 표 시작 쪽은 정상이면서 앞쪽과 같은 크기다. 모든 요소가 같은 절 소속의 확정 대상이며 관련 참조나 병합이 없고 근거가 있다.
3. 표제 후보에 여러 줄이 있으면 별도 안내문이 없는 경우에만 등록 기관 표제와 두 줄 안내문으로 분리한다. 원문 표제·여백 번호와 안내문 및 표 위치를 대조한다.
4. 첫 줄을 caption과 caption.text로 연결하고 기존 표의 근거 뒤에 추가한다. 각 매핑의 조각 위치를 기존 표 조각 수로 바꾼다. 표 ID와 셀은 그대로다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _early_error_pair-01 연결 | 무번호 단독 표제와 안내문이 결합된 표제 | 근거가 한 번씩만 남는다. | 표제의 매핑을 전수 대조하고 두 안내문 형태를 비교한다. |
| _early_error_pair-02 보류 | 중복·다른 절·기존 표제·불확정·분리 불가 | None이다. | 제목·요소 소속·모호한 주석을 하나씩 바꾼다. |
