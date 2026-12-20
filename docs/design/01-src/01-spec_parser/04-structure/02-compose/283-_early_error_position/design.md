# spec_parser.structure.compose._early_error_position 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._early_error_position`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 무번호 오류 표제와 여백 번호, 안내문 및 표 시작 위치가 함께 맞는지 대조한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md)의 `Element` 파싱한 문단·그림·표 등 요소
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 배치 분석의 줄
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 한 페이지의 배치 분석 결과
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 출력과 연결하는 원문 조각
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 추출한 문자
- [../269-_printed_table_label/design.md](../269-_printed_table_label/design.md)의 표제 문단이 굵게 인쇄한 원문 한 줄과 글자 단위로 대응하는지 확인한다.
- [../254-_error_margin/design.md](../254-_error_margin/design.md)의 오류 응답 표제와 세 자리 여백 번호의 위치 및 원문 문자 순서를 확인한다.
- [../268-_registry_note/design.md](../268-_registry_note/design.md)의 미연결 등록 기관 표제 뒤 두 줄 안내문과 쪽 전환·여백 번호를 확인한다.

## 사용 조건과 보장

- 사용 전 조건: 표의 첫 조각에 외곽이 있으며 실제 표제와 안내문 후보의 원문을 준비했다.
- 정상 완료 시 보장: 표제의 실제 글자 및 표와의 배치가 모두 맞으면 참이다.
- 실패 시 보장: 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _early_error_position(label: Element, note: Element | None, line: Line, page: LayoutPage, target: Element) -> bool:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `label`
  - 타입: `Element`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 표제 한 줄에 해당하는 문단
- `note`
  - 타입: `Element | None`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 등록 기관이면 두 줄 안내문
- `line`
  - 타입: `Line`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 표제 원문
- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 표제의 배치 쪽
- `target`
  - 타입: `Element`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 필드와 범위를 확인한 표의 시작

## 반환값

- 정확한 타입: `bool`
- 표제의 실제 글자 및 표와의 배치가 모두 맞으면 참이다.
- 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md) | `Element` 파싱한 문단·그림·표 등 요소 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 배치 분석의 줄 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage` 한 페이지의 배치 분석 결과 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 출력과 연결하는 원문 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 추출한 문자 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../269-_printed_table_label/design.md](../269-_printed_table_label/design.md) | 표제 문단이 굵게 인쇄한 원문 한 줄과 글자 단위로 대응하는지 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../269-_printed_table_label/design.md](../269-_printed_table_label/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../254-_error_margin/design.md](../254-_error_margin/design.md) | 오류 응답 표제와 세 자리 여백 번호의 위치 및 원문 문자 순서를 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../254-_error_margin/design.md](../254-_error_margin/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../268-_registry_note/design.md](../268-_registry_note/design.md) | 미연결 등록 기관 표제 뒤 두 줄 안내문과 쪽 전환·여백 번호를 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../268-_registry_note/design.md](../268-_registry_note/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 표제가 수평의 굵은 9pt 글자 한 줄과 일치하고 612×792pt 정상 쪽이어야 한다. 등록 기관에만 안내문이 있다. 표 왼쪽은 73~74.5pt, 오른쪽은 538.875pt이고 x=72.75pt부터 시작한 표제는 표 오른쪽 전에 끝난다. 허용차는 0.01pt와 1e-9pt의 합이다.
2. Helvetica-Bold와 SegoeUI-Bold는 표제 앞의 실제 여백 번호를 확인한다. Arial-BoldMT의 단독 표제는 x=34.875~51.138pt에 수평 세 자리 양의 번호가 하나만 있고 표제보다 0.257pt 위로 시작하며 글자 ID는 표제 마지막 바로 다음이다.
3. 안내문이 있으면 등록 기관용 두 줄과 표제의 위치 및 여백 번호를 확인한다. 왼쪽 정렬인 점을 명시하고 Arial-BoldMT일 때만 early로 표시해 표제 뒤 10.5pt 간격과 따로 찍힌 연속 번호의 기준을 적용한다.
4. 같은 쪽이면 마지막 문단 하단부터 표까지 Arial-BoldMT 8.106pt, SegoeUI-Bold 13.148pt, Helvetica-Bold 14.634pt다. 다른 쪽이면 안내문 없이 쪽 높이의 55% 이후에 끝난 표제와 바로 다음 쪽 y=91.125pt의 표만 허용한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _early_error_position-01 정상 | 여백 번호가 원문 앞이나 뒤에 있고 가운데에는 해당 안내문만 있다. | 참이다. | 세 서체의 가로·세로 위치를 비교한다. |
| _early_error_position-02 단절 | 잘못된 번호 위치·높이·서체·등록 기관 안내문 | 거짓이다. | 실제 제목과 같은 글자의 셀·문단 및 간격 경계를 비교한다. |
