# spec_parser.structure.spdm_tables.encapsulated_turn 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.spdm_tables.encapsulated_turn`
- 구현 위치: [../../../../../../../src/spec_parser/structure/spdm_tables.py](../../../../../../../src/spec_parser/structure/spdm_tables.py)
- 동작: 최적화 도해 뒤에 남은 요청 표제와 다음 쪽의 네 필드 및 후속 응답 표제를 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출
- 분해 검토: 머리와 필드 비교는 별도 함수에서 수행한다. 두 쪽의 세 요소를 함께 대조해야 하므로 같은 조건 안에서 원문 위치와 소속을 점검한다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md)의 Python 3.12 가상환경을 사용한다. 가시 쪽의 길이와 좌표 단위는 포인트다.

## 참조 계약

- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md)의 `Element`의 원문 위치와 자료 구조를 참조한다.
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line`의 원문 위치와 자료 구조를 참조한다.
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage`의 원문 위치와 자료 구조를 참조한다.
- [../06-_fields/design.md](../06-_fields/design.md)에 따라 병합이나 미판독이 없는 표의 원문과 표시 문자열을 공백 외의 순서까지 대조한다.
- [../07-_page_columns/design.md](../07-_page_columns/design.md)에 따라 반복 머리글과 셀별 인용이 인쇄 격자 안의 원문과 같은 경우에만 실제 가로 위치를 돌려준다.

## 사용 조건과 보장

- 사용 전 조건: 최적화 도해와 분리된 표제 한 줄, 다음 쪽 첫 표와 두 쪽의 원문을 전달한다.
- 정상 완료 시 보장: 도해 아래의 요청 표제와 다음 쪽 표가 같은 절에서 하나로 이어지면 참이다.
- 실패 시 보장: 별도 제목이나 참조, 인쇄 열·번호·요청 코드 불일치가 있으면 거짓이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 판정 범위 밖의 원래 후보와 검수 근거를 유지한다.

## 호출 정의

```python
def encapsulated_turn(
    figure: Element, label: Element, target: Element, line: Line, first: LayoutPage, last: LayoutPage,
) -> bool:
    ...
```

암묵적인 수신 객체가 없다. 인자는 선언한 순서에 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `figure`
  - 타입: `Element`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 확인한 최적화 도해 요소
- `label`
  - 타입: `Element`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 쪽 끝에 별도 문단으로 남은 요청 표제
- `target`
  - 타입: `Element`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 표제를 받을 수 있는 다음 표
- `line`
  - 타입: `Line`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 연속한 문자와 원래 위치를 확인한 표제 줄
- `first`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 연결 경계의 앞쪽 배치
- `last`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 바로 이어지는 뒷쪽 배치

## 반환값

- 정확한 타입: `bool`
- 도해 아래의 요청 표제와 다음 쪽 표가 같은 절에서 하나로 이어지면 참이다.
- 별도 제목이나 참조, 인쇄 열·번호·요청 코드 불일치가 있으면 거짓이다.

## 상태·외부 변화

입력과 그 내부 객체를 변경하지 않는다. 호출별 지역 자료만 만들며 파일·네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md) | `Element`의 원문 위치와 자료 구조 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line`의 원문 위치와 자료 구조 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage`의 원문 위치와 자료 구조 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../06-_fields/design.md](../06-_fields/design.md) | 병합이나 미판독이 없는 표의 원문과 표시 문자열을 공백 외의 순서까지 대조한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../06-_fields/design.md](../06-_fields/design.md) | 병합이나 미판독이 없는 표의 원문과 표시 문자열을 공백 외의 순서까지 대조한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../07-_page_columns/design.md](../07-_page_columns/design.md) | 반복 머리글과 셀별 인용이 인쇄 격자 안의 원문과 같은 경우에만 실제 가로 위치를 돌려준다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../07-_page_columns/design.md](../07-_page_columns/design.md) | 반복 머리글과 셀별 인용이 인쇄 격자 안의 원문과 같은 경우에만 실제 가로 위치를 돌려준다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 최적화 세션 그림 뒤의 번호 있는 GET_ENCAPSULATED_REQUEST request message format 한 줄이어야 한다. 그림·문단·표가 같은 대상 절에 있고 본문 표제 원문과 표시가 같아야 한다. 그림의 종류 검토 여부는 바꾸지 않는다.
2. 그림 바로 아래에 표제가 있어야 하며 표의 시작과 왼끝 차이가 1 이내이고 다음 쪽 높이의 20% 안에서 표가 시작해야 한다. 두 쪽 사이 다른 본문이 없고 여백 번호가 연속하고 뒷쪽 첫 번호가 표 아래에 있어야 한다.
3. 다음 번호의 ENCAPSULATED_REQUEST response message format은 같은 쪽의 뒤쪽에 별도로 인쇄돼야 한다. 실제 인쇄 열과 칸별 문자 순서도 대조한다.
4. Byte offset, Field, Size (bytes), Description 머리와 0~3의 SPDMVersion·RequestResponseCode·Param1·Param2 순서 및 각 크기 1을 확인한다. 요청 코드는 0xEA이며 마지막 두 설명은 Reserved.이다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| encapsulated_turn-01 정상 | 최적화 그림 뒤 Table 70, 다음 쪽 5행 4열 및 Table 71 | 참 | 첫 표의 모든 칸, 별도 표제와 참조 본문을 대조한다. |
| encapsulated_turn-02 보류 | 같은 열의 응답·표제 중복·일부 문자 누락 | 거짓 | 서로 다른 제목·번호·역할과 원문 ID를 대입한다. |
