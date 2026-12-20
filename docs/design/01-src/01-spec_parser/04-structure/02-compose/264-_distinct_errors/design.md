# spec_parser.structure.compose._distinct_errors 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._distinct_errors`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 확정 절의 두 오류 응답 표가 서로 다른 표임을 표제와 실제 필드로 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md)의 `Element` 파싱한 문단·그림·표 등 요소
- [../../../01-types/19-textcontent/design.md](../../../01-types/19-textcontent/design.md)의 `TextContent` 출력 텍스트
- [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md)의 `TableContent` 표의 의미 구조
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 출력과 연결하는 원문 조각
- [../263-_distinct_error_rows/design.md](../263-_distinct_error_rows/design.md)의 이어질 수 없는 오류 응답 표의 제목 쌍과 실제 필드·값·설명을 대조한다.

## 사용 조건과 보장

- 사용 전 조건: 두 표는 인접한 쪽에 놓였고 원문 경계가 닫혔다.
- 정상 완료 시 보장: 제목과 셀이 함께 다른 표를 가리킬 때만 참이다. 원문과 요소는 변경하지 않는다.
- 실패 시 보장: 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _distinct_errors(left: Element, right: Element, page: int) -> bool:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `left`
  - 타입: `Element`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 앞쪽 마지막 표
- `right`
  - 타입: `Element`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 뒤쪽 첫 표
- `page`
  - 타입: `int`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 앞의 물리 쪽 번호

## 반환값

- 정확한 타입: `bool`
- 제목과 셀이 함께 다른 표를 가리킬 때만 참이다. 원문과 요소는 변경하지 않는다.
- 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md) | `Element` 파싱한 문단·그림·표 등 요소 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/19-textcontent/design.md](../../../01-types/19-textcontent/design.md) | `TextContent` 출력 텍스트 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md) | `TableContent` 표의 의미 구조 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 출력과 연결하는 원문 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../263-_distinct_error_rows/design.md](../263-_distinct_error_rows/design.md) | 이어질 수 없는 오류 응답 표의 제목 쌍과 실제 필드·값·설명을 대조한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../263-_distinct_error_rows/design.md](../263-_distinct_error_rows/design.md) | 서로 다른 표의 필드·값 불일치와 보류 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 같은 확정 절의 대상 표이고 뒤는 병합하기 전이어야 한다. 불확실·다른 요소 참조가 없고 별도 표식 없는 제목이 각각 있어야 한다.
2. 각 표의 원문 표제는 수평 조각 한 개다. 표시가 원문과 같고 각 글자에 ID가 있어야 한다. 표제 앞의 Table, 0으로 시작하지 않는 양의 ASCII 1~4자리, 줄표 뒤에 일반 공백이 하나씩 있으면 번호와 이름을 나눈다.
3. 앞 제목은 앞쪽 또는 그보다 이전에 있고, 뒤 제목은 앞쪽 또는 그 바로 다음 쪽에 있어야 한다. 역순은 허용하지 않는다. 두 번호는 연속이거나 둘 다 없어야 한다. 앞 제목이 ExtendedErrorData로 시작하는 쌍에는 번호가 반드시 있어야 한다.
4. 두 제목에서 번호를 뺀 이름과 실제 셀 내용을 대조해 반환한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _distinct_errors-01 두 표 | 번호 없는 제목 두 개 또는 연속한 두 제목과 실물 표 | 서로 다른 표라면 참이다. | 이전 쪽에 놓인 다음 표 제목과 실제 두 쪽의 필드를 대조한다. |
| _distinct_errors-02 보류 | 번호 차이·누락, 원문 불일치, 잘못된 두 번째 표제 위치, 다른 소속 | 거짓이다. | 위치·이름·절과 불확실 상태를 바꾼다. |
