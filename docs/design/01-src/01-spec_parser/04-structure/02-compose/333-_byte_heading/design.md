# spec_parser.structure.compose._byte_heading 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._byte_heading`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 바이트 표의 네 열 이름과 쪽 첫 39자의 서체 구성이 일치하는지 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md)의 `TableContent` 표의 의미 구조
- [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md)의 `Cell` 병합·중첩을 표현하는 표 셀
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 출력과 연결하는 원문 조각
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 추출한 문자

## 사용 조건과 보장

- 사용 전 조건: 원문 글자의 ID 중복이 없고 셀과 표의 행·열이 구성된 경우에 호출한다.
- 정상 완료 시 보장: 정해진 네 이름과 문자 순번·글꼴이 모두 대응하면 참이다.
- 실패 시 보장: 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _byte_heading(table: TableContent, ink: dict[str, Char], number: int) -> bool:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `table`
  - 타입: `TableContent`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 다음 쪽에 이어진 바이트 표
- `ink`
  - 타입: `dict[str, Char]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 다음 쪽에 있는 실제 문자의 ID별 목록
- `number`
  - 타입: `int`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 다음 쪽의 물리 번호

## 반환값

- 정확한 타입: `bool`
- 정해진 네 이름과 문자 순번·글꼴이 모두 대응하면 참이다.
- 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md) | `TableContent` 표의 의미 구조 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md) | `Cell` 병합·중첩을 표현하는 표 셀 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 출력과 연결하는 원문 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 추출한 문자 | 계약 확정·선언 준비 | 구현 착수 전 |

## 상세 동작

1. 네 열의 첫 행이 열 순으로 Byte offset, Field, Size (bytes), Description과 정확히 일치해야 한다.
2. 각 열의 내용 조각이 해당 쪽의 빈 곳 없는 수평 원문이며 각 조각마다 ID와 원문 길이가 같고 글자별 ID와 조각 원문이 일치하는지 비교한다. 첫 ID는 c0으로 시작하고 c38까지 빠짐없어야 한다. 크기는 7.5pt에 오차 0.01pt와 반올림 여유 1e-9pt를 허용한다.
3. 모두 Arial-BoldMT이거나 두 소괄호만 Arial-BoldMT이고 나머지가 SegoeUI-Bold인 인쇄 양식 중 하나라야 한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _byte_heading-01 heading | 모두 같은 글꼴 또는 괄호만 다른 머리글 | 두 가지 배열에만 참 | 39개 위치의 이름·서체·쪽·원문자·ID 비교 |
| _byte_heading-02 reorder | 조각 간 글자 이동, 빈 조각, 순번 누락, 머리글만 변형, 괄호 외의 혼합 및 보통 글꼴 | 거짓 | 실제 4열 머리와 한 글자 차이를 대조한다. |
