# spec_parser.structure.compose._registry_note 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._registry_note`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 미연결 등록 기관 표제 뒤 두 줄 안내문과 쪽 전환·여백 번호를 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md)의 `Element` 파싱한 문단·그림·표 등 요소
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 출력과 연결하는 원문 조각
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 한 페이지의 배치 분석 결과
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 배치 분석의 줄
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 추출한 문자
- [../../../01-types/19-textcontent/design.md](../../../01-types/19-textcontent/design.md)의 `TextContent` 출력 텍스트
- [../14-_source_sequence/design.md](../14-_source_sequence/design.md)의 한 페이지 안에서 실제 원문 문자 번호의 연속성을 검사한다.
- [../254-_error_margin/design.md](../254-_error_margin/design.md)의 오류 응답 표제와 세 자리 여백 번호의 위치 및 원문 문자 순서를 확인한다.
- [../267-_registry_marks/design.md](../267-_registry_marks/design.md)의 등록 기관 표제·안내문과 따로 인쇄한 연속 여백 번호 두 개를 대조한다.

## 사용 조건과 보장

- 사용 전 조건: 해당 표제와 안내문의 소속 및 수평 배치를 확인한다.
- 정상 완료 시 보장: 정확한 안내문을 같은 쪽 또는 바로 다음 쪽에서 확인하면 참이다.
- 실패 시 보장: 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _registry_note(note: Element, label: Fragment, page: LayoutPage, centered: bool, early: bool = False) -> bool:
    ...
```

암묵적인 수신 객체와 가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다. 마지막 인자는 생략할 수 있다.

## 매개변수

### 필수 매개변수

- `note`
  - 타입: `Element`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 표제 다음에 놓인 안내 문단
- `label`
  - 타입: `Fragment`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 미연결 표제 한 줄
- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 안내문이 있는 쪽
- `centered`
  - 타입: `bool`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 앞 표제가 가운데 정렬됐는지 여부

### 선택 매개변수

- `early`
  - 타입: `bool`
  - 전달 방식: 위치 또는 이름. 기본값은 `False`다.
  - 의미·제약: 여백 번호를 따로 찍은 초기 무번호 왼쪽 표제인지 여부

## 반환값

- 정확한 타입: `bool`
- 정확한 안내문을 같은 쪽 또는 바로 다음 쪽에서 확인하면 참이다.
- 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md) | `Element` 파싱한 문단·그림·표 등 요소 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 출력과 연결하는 원문 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage` 한 페이지의 배치 분석 결과 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 배치 분석의 줄 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 추출한 문자 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/19-textcontent/design.md](../../../01-types/19-textcontent/design.md) | `TextContent` 출력 텍스트 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 한 페이지 안에서 실제 원문 문자 번호의 연속성을 검사한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../254-_error_margin/design.md](../254-_error_margin/design.md) | 오류 응답 표제와 세 자리 여백 번호의 위치 및 원문 문자 순서를 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../254-_error_margin/design.md](../254-_error_margin/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../267-_registry_marks/design.md](../267-_registry_marks/design.md) | 등록 기관 표제·안내문과 따로 인쇄한 연속 여백 번호 두 개를 대조한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../267-_registry_marks/design.md](../267-_registry_marks/design.md) | 같은 쪽 마지막 두 번호와 제목·안내문의 대응 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 표제와 표 사이에 표식·표제가 없는 한 문단만 둔다. For algorithm encoding in extended algorithm fields, 로 시작하며 unless otherwise specified가 consult the respective registry or standards body 앞에서 쉼표로 분리되거나 그 뒤에 붙는다. 마침표로 끝난다.
2. 같은 쪽의 수평 원문 두 줄이 공백을 사이에 두고 안내문과 같아야 한다. 각 줄의 원문 순번·글자·영역과 하나의 실제 줄을 대조한다. 왼끝 72.75pt, 높이 9pt, 줄 사이 빈 공간 4.5pt다. 허용차는 0.01pt에 1e-9pt를 더한 값이다.
3. 두 줄의 시작 위치는 표제 아래 가운데 정렬일 때 9pt, 왼쪽 정렬일 때 16.5pt다. 단, early가 참이면 가운데 정렬이 아니고 문구가 Registry or standards body ID인 같은 쪽만 허용하며 10.5pt를 적용한다. 일반 왼쪽 정렬 표제의 아래가 쪽 높이의 80% 이상일 때만 다음 쪽 위 좌표 92.991pt에서도 시작할 수 있다.
4. 가운데 표제와 early 표제는 안내문과 함께 배치한 두 여백 번호를, 일반 왼쪽 표제는 안내문의 첫 글자 바로 앞 번호를 대조한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _registry_note-01 안내문의 위치 | 같은 쪽 중앙·왼쪽 표제와 다음 쪽으로 넘어간 왼쪽 표제의 안내문 | 두 문구와 원문 번호·위치가 맞으면 참이다. | 1.2.0·1.2.1·1.2.4 및 1.3.3의 안내문을 대조한다. |
| _registry_note-02 간섭 | 가운데 제목과 다른 쪽 문단, 글자 변형·순서 오류 | 거짓이다. | 한 줄 또는 좌표만 바꿔 본다. |
| _registry_note-03 초기 표제 | 여백 번호 둘과 10.5pt 간격의 무번호 등록 기관 표제 | early만 참일 때 확인한다. | 보통 형식·중앙 형식과 9·10.5·16.5pt 간격을 구분한다. |
