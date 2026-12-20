# spec_parser.structure.compose._separate_capabilities 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._separate_capabilities`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 이전 쪽에서 이어진 기능 조회 요청과 바로 다음 쪽의 무번호 응답이 서로 다른 표인지 판정한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md)의 `Element` 파싱한 문단·그림·표 등 요소
- [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md)의 `TableContent` 표의 의미 구조
- [../252-_error_rows/design.md](../252-_error_rows/design.md)의 두 표의 단일 머리·직사각형과 판독 상태 확인
- [../365-_capability_rows/design.md](../365-_capability_rows/design.md)의 무번호 기능 조회 요청·응답의 필드 순서와 코드 및 크기 설명을 확인한다.

## 사용 조건과 보장

- 사용 전 조건: 표제 두 개가 순서대로 GET_CAPABILITIES request message format과 Successful CAPABILITIES response message format인 두 표다. 상위 호출자가 동일 머리와 격자·닫힌 경계 및 쪽 번호를 확인한다.
- 정상 완료 시 보장: 서로 다른 코드와 원래 인쇄 쪽이 확인된 요청·응답 표에만 참이다.
- 실패 시 보장: 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _separate_capabilities(left: Element, right: Element, page: int) -> bool:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `left`
  - 타입: `Element`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 현재 쪽에서 끝나는 요청 표
- `right`
  - 타입: `Element`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 다음 쪽에서 시작하는 응답 표
- `page`
  - 타입: `int`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 두 쪽에 걸친 요청의 끝 쪽 번호

## 반환값

- 정확한 타입: `bool`
- 서로 다른 코드와 원래 인쇄 쪽이 확인된 요청·응답 표에만 참이다.
- 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md) | `Element` 파싱한 문단·그림·표 등 요소 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md) | `TableContent` 표의 의미 구조 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../252-_error_rows/design.md](../252-_error_rows/design.md) | 두 표의 단일 머리·직사각형과 판독 상태 확인 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../252-_error_rows/design.md](../252-_error_rows/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../365-_capability_rows/design.md](../365-_capability_rows/design.md) | 무번호 기능 조회 요청·응답의 필드 순서와 코드 및 크기 설명을 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../365-_capability_rows/design.md](../365-_capability_rows/design.md) | 요청 및 응답 필드 검증 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 요청만 이전 한 쪽과의 연결로 서로 다른 두 원본 ID를 갖도록 병합됐고 응답은 미병합이다. 표제 표식과 미확정 표시, 연결 요소가 없으며 두 표의 소속 절이 같은 대상 표인지 확인한다. 요청 11행·응답 10행인 경우만 진행한다.
2. _error_rows로 두 표의 단일 머리·일반 셀만 읽고 _capability_rows로 요청과 응답의 필드·코드를 구분한다. 문자가 있는 표제 근거는 모두 수평이며 요청의 시작 쪽과 응답의 시작 쪽에 각각 있어야 한다.
3. 요청은 머리와 첫 필드만 이전 쪽이며 나머지 행은 현재 쪽, 응답은 전체가 다음 쪽이다. 모든 셀에 수평 원문이 있어야 한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _separate_capabilities-01 restart | 앞쪽과 병합된 요청 및 다음 쪽에서 다시 시작한 응답 | 세 쪽의 표제와 실제 문자 위치가 맞으면 서로 다른 표다. | SPDM 1.2.3 53~55쪽의 쪽 순서와 절·행·표제·방향·병합 근거를 바꿔 본다. |
