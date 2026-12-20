# spec_parser.structure.layout._table_margin 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.layout._table_margin`
- 구현 위치: [../../../../../../../src/spec_parser/structure/layout.py](../../../../../../../src/spec_parser/structure/layout.py)
- 동작: 한 줄 표제에 정렬된 여백 숫자와 그 바로 아래의 표 외곽을 대조한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 배치 분석의 줄
- [../../../01-types/10-page/design.md](../../../01-types/10-page/design.md)의 `Page` 한 페이지의 추출 결과
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 추출한 문자
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 출력과 연결하는 원문 조각
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 해석 전의 표·셀 후보
- [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md)의 `ImageBox` 픽셀을 담지 않는 이미지 위치
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선·도형의 선 조각
- [../60-_outer_number/design.md](../60-_outer_number/design.md)의 왼쪽 숫자 세 자리의 원문과 글꼴·자간을 대조한다.
- [../68-_table_top/design.md](../68-_table_top/design.md)에서 표의 윗변과 첫 행을 대조한다.

## 사용 조건과 보장

- 사용 전 조건: 해당 쪽의 읽기와 표 추출이 성공했으며 여백 탐지가 켜져 있다.
- 정상 완료 시 보장: 표제와 배치 조건이 일치하면 확인한 표제의 번호를 정수로 반환한다.
- 실패 시 보장: 위치·표제·여백을 확정할 수 없으면 None이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _table_margin(number: Line, page: Page, lines: tuple[Line, ...]) -> int | None:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `number`
  - 타입: `Line`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 표 왼쪽의 번호 후보
- `page`
  - 타입: `Page`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 후보가 있는 쪽
- `lines`
  - 타입: `tuple[Line, ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 기존 확정 여백과 쪽 장식을 제외한 문서 줄

## 반환값

- 정확한 타입: `int | None`
- 표제와 배치 조건이 일치하면 확인한 표제의 번호를 정수로 반환한다.
- 위치·표제·여백을 확정할 수 없으면 None이다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 배치 분석의 줄 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/10-page/design.md](../../../01-types/10-page/design.md) | `Page` 한 페이지의 추출 결과 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 추출한 문자 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 출력과 연결하는 원문 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md) | `TableCandidate` 해석 전의 표·셀 후보 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md) | `ImageBox` 픽셀을 담지 않는 이미지 위치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge` 선·도형의 선 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../60-_outer_number/design.md](../60-_outer_number/design.md) | 왼쪽 숫자 세 자리의 원문과 글꼴·자간을 대조한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../60-_outer_number/design.md](../60-_outer_number/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../68-_table_top/design.md](../68-_table_top/design.md) | 표제와 표 사이의 간섭을 제외하고 표 윗변의 두 획과 첫 행의 칸을 대조한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../68-_table_top/design.md](../68-_table_top/design.md) | 실제 첫 행과 윗변 및 간섭 보류 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 크기 612×792pt의 쪽에서 일반 ArialMT 여백 번호의 왼쪽은 34.875pt다. 번호의 크기·자간과 원문 순서를 확인한다. 좌표·크기에는 0.01pt, 아래 중심 오차에는 지정값을 쓰고 1e-9pt의 연산 오차를 더한다.
2. 겹치는 높이에 다른 공백 아닌 줄은 하나다. 가운데에서 0.1pt 이내에 맞춘 Table, 1~4자리 양의 ASCII 십진수, 줄표와 제목은 공백 하나씩으로 구분한다. 제목은 영문 대문자로 시작해 영숫자로 끝나는 두 글자 이상이며 중간에는 영숫자·밑줄·공백·붙임표를 허용한다.
3. 표제는 번호보다 위 좌표가 0.257pt 크고 9pt 높이다. 모든 글자가 수평 9pt Arial-BoldMT이며 원문 문자 한 개에 한 글자씩 연속한 순서로 있어야 한다. 번호와 표제를 잇는 띠에 선·표·이미지가 닿지 않아야 한다.
4. [../68-_table_top/design.md](../68-_table_top/design.md)에 번호와 제목, 쪽 및 전체 배치 줄을 전달한다. 사이 간섭과 첫 행 및 윗변을 대조하고 표제 아래 6.606pt에 양끝이 73.125와 538.875pt인 표 하나가 시작하면 표제의 번호를 반환한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _table_margin-01 대응 | 가운데 제목과 표 위쪽 변이 정렬된 쪽 | 정수 표 번호가 나온다. | 표 7·78·79와 경계값을 대조한다. |
| _table_margin-02 간섭 | 다른 글꼴·여백·열·선·본문 또는 같은 행의 다른 표제 | None이다. | 행과 표의 위치, 중복 및 원문 방향을 각각 바꾼다. |
