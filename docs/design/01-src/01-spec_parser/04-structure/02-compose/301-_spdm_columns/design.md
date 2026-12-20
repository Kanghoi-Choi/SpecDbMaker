# spec_parser.structure.compose._spdm_columns 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._spdm_columns`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: SPDM 표제 직후 또는 쪽 첫 글자부터 인쇄된 열 순서로 대조하여 연속된 첫 행들을 반환한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 한 페이지의 배치 분석 결과
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 배치 분석의 줄
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 출력과 연결하는 원문 조각
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 추출한 문자
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 가시 페이지 위치의 네 좌표
- [../14-_source_sequence/design.md](../14-_source_sequence/design.md)의 한 페이지 안에서 실제 원문 문자 번호의 연속성을 검사한다.
- [../306-_field_letters/design.md](../306-_field_letters/design.md)의 전체 줄과 원문 대조

## 사용 조건과 보장

- 사용 전 조건: 수평 표제 또는 쪽 시작이 확인되고 빈칸 보충 전후 위치가 일치하는 확정된 표를 준다.
- 정상 완료 시 보장: 표제 다음 또는 쪽의 첫 행부터 지정한 행까지 실제 행·열 순서의 원문을 반환한다.
- 실패 시 보장: 불일치하면 빈 튜플이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _spdm_columns(
    page: LayoutPage, label: Line | None, box: Box, cells: tuple[Box, ...], count: int,
) -> tuple[tuple[str, ...], ...]:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 표제와 행 번호가 있거나 반복 머리로 시작하는 쪽
- `label`
  - 타입: `Line | None`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 무번호 캡션 후보. 쪽 첫 문자부터 비교하는 반복 머리이면 None
- `box`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 표 외곽
- `cells`
  - 타입: `tuple[Box, ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 구조 판정으로 정리된 표의 실제 칸 외곽
- `count`
  - 타입: `int`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 표 머리를 포함해 대조할 전체 행 수

## 반환값

- 정확한 타입: `tuple[tuple[str, ...], ...]`
- 표제 다음 또는 쪽의 첫 행부터 지정한 행까지 실제 행·열 순서의 원문을 반환한다.
- 불일치하면 빈 튜플이다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage` 한 페이지의 배치 분석 결과 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 배치 분석의 줄 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 출력과 연결하는 원문 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 추출한 문자 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 가시 페이지 위치의 네 좌표 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 한 페이지 안에서 실제 원문 문자 번호의 연속성을 검사한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../306-_field_letters/design.md](../306-_field_letters/design.md) | SPDM 표의 실제 인쇄 문자가 줄과 같은 원문 근거를 갖는지 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../306-_field_letters/design.md](../306-_field_letters/design.md) | 행 안쪽 모든 줄의 실제 원문 조각 일치와 문자 보존 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 비어 있지 않은 칸과 1~3의 행 수를 요구한다. 표제가 있으면 그 문자도 있어야 한다. 위쪽에서 각 행을 찾고 2~5개 칸이 왼쪽부터 오른쪽 끝까지 공백 없이 붙고 같은 높이로 끝나는지 확인한다. 폭과 높이가 양수이고 다른 칸이 행 사이를 가로지르지 않아야 한다.
2. 행마다 양쪽 경계가 이전 행의 같은 열과 일치한다. [../306-_field_letters/design.md](../306-_field_letters/design.md)에 쪽과 행 외곽을 넘겨 원문과 근거가 일치하고 가로·세로 중심이 해당 행의 외곽 안쪽인 모든 문자에서 가로 중심이 각 칸 안쪽인 문자를 모은다. 칸이 비거나 양쪽 경계에 걸려 빠진 글자가 있으면 보류한다.
3. 모든 글자가 수평이고 빈 문자열이 아니다. 머리는 Helvetica-Bold 7.5pt이며 크기 오차 0.01pt와 반올림 1e-9pt까지 허용한다. 칸 안에서는 실제 ID의 길이와 문자열 순으로 정렬하고 표제 또는 이 쪽의 c0부터 마지막 칸까지 순번이 연속이어야 한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _spdm_columns-01 정상 | 여러 줄 머리와 두 필드 행 | 세 행의 원문이다. | 단어 구분·개행에 공백을 임의로 추가하지 않고 문자 ID로 확인한다. |
| _spdm_columns-02 보류 | 겹침·칸 누락·회전·순번 단절·변형한 머리 | 빈 튜플이다. | 크기·행·열·번호·경곗값을 바꾼다. |
| _spdm_columns-03 반복 머리 | 표제 없이 쪽 첫 글자로 시작하는 칸 | 요청한 행의 원문이다. | 첫 글자가 다른 쪽이거나 c1에서 시작하면 빈 튜플인지 확인한다. |
