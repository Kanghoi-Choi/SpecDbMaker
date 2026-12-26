# spec_parser.structure.compose._page_columns 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._page_columns`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 한 표의 근거가 쪽의 모든 격자 후보와 일치하는지 확인하고 이중선의 실제 열 좌표를 구한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md)의 `Element` 앞뒤의 표와 원문 표제
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 쪽의 배치와 원문 후보
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 원문 격자와 표의 칸 후보
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md)의 `TableContent` 표의 열·행·머리글·셀
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 원문 조각과 문자 ID
- [../188-_monospace_cells/design.md](../188-_monospace_cells/design.md)의 상위 칸에서 잘린 글자 확인
- [../87-_plain_rows/design.md](../87-_plain_rows/design.md)의 빈틈·병합 없는 행과 셀 확인
- [../401-_printed_grid/design.md](../401-_printed_grid/design.md)의 실제 이중선과 격자 경계 확인

## 사용 조건과 보장

- 사용 전 조건: 모든 원문 자료는 한 문서에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: 실제 세로 이중선들에서 구한 열 경계를 반환한다.
- 실패 시 보장: 근거가 불분명하면 빈 튜플을 반환한다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 같은 문구와 인접한 표의 열 위치인지 별도로 대조한다.

## 호출 정의

```python
def _page_columns(element: Element, page: LayoutPage) -> tuple[float, ...]:
    ...
```

모듈 함수이므로 암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `element`
  - 타입: `Element`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 그림과 겹치지 않는 한 쪽의 표
- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 해당 쪽의 원문 칸과 실제 선

## 반환값

- 정확한 타입: `tuple[float, ...]`
- 실제 세로 이중선들에서 구한 열 경계를 반환한다.
- 근거가 불분명하면 빈 튜플을 반환한다.

## 상태·외부 변화

입력과 그 내부 자료를 변경하지 않는다. 파일이나 네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md) | `Element` 앞뒤의 표와 원문 표제 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage` 쪽의 배치와 원문 후보 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md) | `TableCandidate` 원문 격자와 표의 칸 후보 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 원문 좌표 네 개로 나타낸 영역 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md) | `TableContent` 표의 열·행·머리글·셀 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 원문 조각과 문자 ID | 계약 확정·선언 준비 | 구현 착수 전 |
| [../188-_monospace_cells/design.md](../188-_monospace_cells/design.md) | 상위 칸에서 잘린 글자 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../188-_monospace_cells/design.md](../188-_monospace_cells/design.md) | 상위 칸에서 잘린 글자 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../87-_plain_rows/design.md](../87-_plain_rows/design.md) | 빈틈·병합 없는 행과 셀 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../87-_plain_rows/design.md](../87-_plain_rows/design.md) | 빈틈·병합 없는 행과 셀 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../401-_printed_grid/design.md](../401-_printed_grid/design.md) | 실제 이중선과 격자 경계 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../401-_printed_grid/design.md](../401-_printed_grid/design.md) | 실제 이중선과 격자 경계 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 그림이 없고 판독에 실패하지 않은 한 쪽과 표 요소를 사용한다. 요소에서 위치만 나타내는 evidence 조각을 순서대로 모은다. 원문 쪽이 같고 이 조각에는 글자 번호가 없어야 한다. 서로 다른 전체 위치는 같은 쪽의 표 후보들과 하나씩 일치해야 한다.
2. 첫 근거 위치를 상위 격자로 보고 모든 후보 위치가 그 안에 들어가야 한다. 상위 격자의 원래 칸에 누락이 없고 [../188-_monospace_cells/design.md](../188-_monospace_cells/design.md)로 배치의 원래 글자가 열과 행 경계에 잘리지 않았음을 확인한다.
3. [../87-_plain_rows/design.md](../87-_plain_rows/design.md)로 칸 배치를 직사각형으로 정리한다. 행과 열 개수는 조합한 표와 일치해야 한다. 처음 열과 행만으로 경계 좌표를 구하고 [../401-_printed_grid/design.md](../401-_printed_grid/design.md)에 원래 선과 함께 전달해 결과를 반환한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| page-columns | 같은 표로 확인한 상위 후보와 글자 배경의 보조 후보 | 양쪽 테두리가 있는 실제 열 구분 위치 | 원문에서 인용된 후보의 집합과 개별 칸 및 각 쌍의 경계를 확인한다. |
| page-columns-hold | 후보 추가·누락, 조각과 원문 위치 불일치, 그림 혼입, 획 누락 | 빈 튜플 | 원래 쪽의 후보를 한 개씩 변경하고 외곽과 교차 획을 대조한다. |
