# spec_parser.structure.compose._error_label 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._error_label`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 앞 표 아래의 표제와 원래 줄, 여백 번호, 문자별 대응을 대조한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md)의 `Element` 파싱한 문단·그림·표 등 요소
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 한 페이지의 배치 분석 결과
- [../../../01-types/18-textmap/design.md](../../../01-types/18-textmap/design.md)의 `TextMap` 출력 문자와 원문의 대응
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 출력과 연결하는 원문 조각
- [../../../01-types/19-textcontent/design.md](../../../01-types/19-textcontent/design.md)의 `TextContent` 출력 텍스트
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 배치 분석의 줄
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 추출한 문자
- [../14-_source_sequence/design.md](../14-_source_sequence/design.md)의 표제를 이룬 원문 문자 번호의 연속성 검사
- [../254-_error_margin/design.md](../254-_error_margin/design.md)의 오류 응답 표제와 세 자리 여백 번호의 위치 및 원문 문자 순서를 확인한다.

## 사용 조건과 보장

- 사용 전 조건: 쪽 간 병합 전 표 요소다.
- 정상 완료 시 보장: 근거 조각 뒤에 실제 표제 한 줄만 있고 원문 전체를 그대로 옮길 수 있을 때 참이다.
- 실패 시 보장: 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _error_label(table: Element, page: LayoutPage) -> bool:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `table`
  - 타입: `Element`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 앞 표와 그 아래에 연결된 표제
- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 앞 표의 원래 배치

## 반환값

- 정확한 타입: `bool`
- 근거 조각 뒤에 실제 표제 한 줄만 있고 원문 전체를 그대로 옮길 수 있을 때 참이다.
- 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md) | `Element` 파싱한 문단·그림·표 등 요소 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage` 한 페이지의 배치 분석 결과 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/18-textmap/design.md](../../../01-types/18-textmap/design.md) | `TextMap` 출력 문자와 원문의 대응 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 출력과 연결하는 원문 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/19-textcontent/design.md](../../../01-types/19-textcontent/design.md) | `TextContent` 출력 텍스트 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 배치 분석의 줄 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 추출한 문자 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 표제를 이룬 원문 문자 번호의 연속성 검사 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../254-_error_margin/design.md](../254-_error_margin/design.md) | 오류 응답 표제와 세 자리 여백 번호의 위치 및 원문 문자 순서를 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../254-_error_margin/design.md](../254-_error_margin/design.md) | 직전 번호와 별도 표기된 두 번호의 구분 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 표제가 있고 별도 기호는 없으며 앞의 모든 조각이 같은 쪽 표의 근거인지 확인한다. 마지막 수평 표제는 표 아래 8.5~11pt에 시작하고 왼쪽 차이가 2pt 이내이며 오른쪽 끝은 표를 넘지 않는다. 허용 오차는 1e-9pt다.
2. 원문과 표시가 같으며 표제 조각에 문자마다 하나씩 순서대로 대응하고 다른 매핑이 없는지 확인한다. 같은 문자 ID 순서를 가진 유일한 원래 줄의 경계와 원문, 표시, 문자와 연속 ID도 같아야 한다.
3. 굵은 수평 표제와 9±0.01pt의 수평 문자만 허용한다. Arial-BoldMT 또는 SegoeUI-Bold 한 가지이되 줄표 한 글자만 Arial-BoldMT로 대체할 수 있다. 마지막으로 여백 번호의 근거를 대조한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _error_label-01 원문 | 단일 표제 행과 줄표만 서체가 다른 원문 | 전체 문자·위치와 여백 번호가 맞으면 참이다. | 표제 조각이 둘째나 셋째인 입력을 대조한다. |
| _error_label-02 보류 | 삽입 문자, 다른 매핑, 다른 쪽, 중복 줄, 서체·높이·크기 차이 | 거짓이다. | 속성 하나씩 바꾸어 대조한다. |
