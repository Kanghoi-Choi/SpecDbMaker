# spec_parser.structure.compose._numbered_error_table 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._numbered_error_table`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 미연결 오류 표제의 원문과 앞뒤 표의 위치·필드·번호 및 안내문을 함께 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md)의 `Element` 파싱한 문단·그림·표 등 요소
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 한 페이지의 배치 분석 결과
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 출력과 연결하는 원문 조각
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 배치 분석의 줄
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 추출한 문자
- [../254-_error_margin/design.md](../254-_error_margin/design.md)의 오류 응답 표제와 세 자리 여백 번호의 위치 및 원문 문자 순서를 확인한다.
- [../269-_printed_table_label/design.md](../269-_printed_table_label/design.md)의 표제 문단이 굵게 인쇄한 원문 한 줄과 글자 단위로 대응하는지 확인한다.
- [../268-_registry_note/design.md](../268-_registry_note/design.md)의 미연결 등록 기관 표제 뒤 두 줄 안내문과 쪽 전환·여백 번호를 확인한다.
- [../270-_numbered_error_position/design.md](../270-_numbered_error_position/design.md)의 오류 표제의 앞 번호와 양쪽 표의 가로 위치 및 쪽 전환 간격을 대조한다.
- [../266-_numbered_error_fields/design.md](../266-_numbered_error_fields/design.md)의 번호가 있는 오류 표제 양쪽의 실제 행과 원문이 인용한 표 번호를 확인한다.

## 사용 조건과 보장

- 사용 전 조건: 앞 표, 한 줄 표제, 필요한 안내문, 뒤 표만 읽기 순서대로 넘긴다. 추출 실패·참조 간섭·모호한 영역은 호출자가 제외한다.
- 정상 완료 시 보장: 확정 절에서 한 줄 표제가 가리키는 표로 확인되면 참이다.
- 실패 시 보장: 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _numbered_error_table(
    source: Element, label: Element, note: Element | None, target: Element,
    line: Line, first: LayoutPage, last: LayoutPage,
) -> bool:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `source`
  - 타입: `Element`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 표제 앞의 표
- `label`
  - 타입: `Element`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 표제 문단
- `note`
  - 타입: `Element | None`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 등록 기관 안내문 또는 없음
- `target`
  - 타입: `Element`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 표제가 가리키는 후보 표
- `line`
  - 타입: `Line`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 표제에 대응하는 실제 줄
- `first`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 앞 표와 표제가 있는 배치
- `last`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 후보 표 첫 부분의 배치

## 반환값

- 정확한 타입: `bool`
- 확정 절에서 한 줄 표제가 가리키는 표로 확인되면 참이다.
- 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md) | `Element` 파싱한 문단·그림·표 등 요소 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage` 한 페이지의 배치 분석 결과 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 출력과 연결하는 원문 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 배치 분석의 줄 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 추출한 문자 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../254-_error_margin/design.md](../254-_error_margin/design.md) | 오류 응답 표제와 세 자리 여백 번호의 위치 및 원문 문자 순서를 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../254-_error_margin/design.md](../254-_error_margin/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../269-_printed_table_label/design.md](../269-_printed_table_label/design.md) | 표제 문단이 굵게 인쇄한 원문 한 줄과 글자 단위로 대응하는지 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../269-_printed_table_label/design.md](../269-_printed_table_label/design.md) | 한 줄 표제의 문단 및 매핑 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../268-_registry_note/design.md](../268-_registry_note/design.md) | 미연결 등록 기관 표제 뒤 두 줄 안내문과 쪽 전환·여백 번호를 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../268-_registry_note/design.md](../268-_registry_note/design.md) | 등록 기관 안내문의 실제 두 줄과 여백 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../270-_numbered_error_position/design.md](../270-_numbered_error_position/design.md) | 오류 표제의 앞 번호와 양쪽 표의 가로 위치 및 쪽 전환 간격을 대조한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../270-_numbered_error_position/design.md](../270-_numbered_error_position/design.md) | 같은 쪽과 다음 쪽의 앞 번호·배치 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../266-_numbered_error_fields/design.md](../266-_numbered_error_fields/design.md) | 번호가 있는 오류 표제 양쪽의 실제 행과 원문이 인용한 표 번호를 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../266-_numbered_error_fields/design.md](../266-_numbered_error_fields/design.md) | 실제 행과 번호·필드 순서 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 같은 크기의 정상 쪽 또는 바로 다음 쪽에서 섹션 소유가 명확하고 병합·참조·불확실성이 없는 후보를 대조한다. 뒤 표에 다른 표제나 매핑이 없고 해당 쪽의 원문 근거가 있어야 한다.
2. 한 줄 원문은 Table, 1~4자리 양의 ASCII 십진수와 줄표 및 제목을 일반 공백으로 구분한다. 등록 기관 제목이면 두 줄 안내문이 반드시 있고 그 외에는 없어야 한다.
3. Arial-BoldMT는 중앙에서 0.025pt 이내로 맞춘 등록 기관 표제이고 앞 표와 간격은 18.144pt다. Helvetica-Bold는 왼끝 72.75pt, 앞 표와 간격 26.616pt인 여백 번호가 있는 표제다. 일반 좌표 오차는 0.01pt, 중앙은 지정 오차로 하며 모두 1e-9pt의 연산 오차를 더한다.
4. 안내문이 있는 쪽의 원문과 여백을 대조한다. 두 표의 너비와 다음 표의 위치, 제목 번호와 실제 행 및 인용까지 모두 맞아야 한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _numbered_error_table-01 연속 | 응답 지연, 기관 안내, 공급자 표가 연달아 놓임 | 확인된 제목만 참이다. | 여러 미연결 표제와 다음 쪽의 표를 대조한다. |
| _numbered_error_table-02 중단 | 다른 절, 병합·근거 불명, 깨진 여백 번호와 다른 안내문 | 거짓이다. | 실패·표제 중복·매핑 및 쪽 차이를 확인한다. |
