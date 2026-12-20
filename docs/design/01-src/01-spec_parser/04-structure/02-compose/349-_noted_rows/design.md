# spec_parser.structure.compose._noted_rows 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._noted_rows`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 편집 메모가 가리키는 비트 표의 번호 표제와 머리 칸·비트 행을 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 한 페이지의 배치 분석 결과
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 가시 페이지 위치의 네 좌표
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 해석 전의 표·셀 후보
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 추출한 문자
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 배치 분석의 줄
- [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md)의 `ImageBox` 픽셀을 담지 않는 이미지 위치
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 출력과 연결하는 원문 조각
- [../14-_source_sequence/design.md](../14-_source_sequence/design.md)의 한 페이지 안에서 실제 원문 문자 번호의 연속성을 검사한다.
- [../87-_plain_rows/design.md](../87-_plain_rows/design.md)의 경계와 셀로 병합이나 누락이 없는 행렬을 확인한다.

## 사용 조건과 보장

- 사용 전 조건: 호출자가 NVMe Base의 여백 메모와 잘림 근거를 확인한다.
- 정상 완료 시 보장: 빈 칸 오인식 후보를 뺀 두 열의 모든 행을 돌려준다.
- 실패 시 보장: 근거가 없거나 모호하면 빈 튜플이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _noted_rows(
    page: LayoutPage, box: Box, cells: tuple[Box | None, ...], blocked: set[str],
) -> tuple[tuple[Box, ...], ...]:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 여백 메모의 테두리·연결선·화살촉만 분리한 쪽
- `box`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 표 후보 외곽
- `cells`
  - 타입: `tuple[Box | None, ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 실제 추출 순서의 셀 후보
- `blocked`
  - 타입: `set[str]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 절 제목·제외 글자의 ID

## 반환값

- 정확한 타입: `tuple[tuple[Box, ...], ...]`
- 빈 칸 오인식 후보를 뺀 두 열의 모든 행을 돌려준다.
- 근거가 없거나 모호하면 빈 튜플이다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage` 한 페이지의 배치 분석 결과 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 가시 페이지 위치의 네 좌표 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md) | `TableCandidate` 해석 전의 표·셀 후보 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 추출한 문자 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 배치 분석의 줄 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md) | `ImageBox` 픽셀을 담지 않는 이미지 위치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 출력과 연결하는 원문 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 한 페이지 안에서 실제 원문 문자 번호의 연속성을 검사한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../87-_plain_rows/design.md](../87-_plain_rows/design.md) | 경계와 셀로 병합이나 누락이 없는 행렬을 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../87-_plain_rows/design.md](../87-_plain_rows/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 왼쪽 72.024, 오른쪽 540.1pt의 표이고 4개 또는 11개 셀이 있어야 한다. 처음 최대 10칸만으로 표 전체를 빈 곳이나 병합 없이 채우는 두 열을 확인한다. 번호를 단 Figure 캡션이 위쪽에 0pt 초과 10pt 미만 간격으로 하나 있어야 한다. 양끝 1e-9pt 이내는 보류한다.
2. 표와 양의 면적으로 겹치는 다른 표·이미지와 표 안의 제외 글자·중복·회전을 거부한다. 두 행이면 다음 본문을 포함하도록 아래 25pt까지 다른 표와 이미지를 확인한다.
3. 머리 칸은 Bits와 Description, 세로 열에는 15:00 하나 또는 31:03, 02, 01, 00이 인쇄되어야 한다. 글자 중심과 원래 순번, 마지막 공백까지 비교한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _noted_rows-01 rows | 비트 구간이 있는 두 행 및 다섯 행 | 두 열의 직사각형 행 | 모든 문자와 두 머리 칸을 비교한다. |
| _noted_rows-02 hold | 겹치는 다른 표, 표제·셀 누락, 회전·중복·제외 ID, 다른 구간 | 빈 튜플 | 형상과 내용을 하나씩 바꾼다. |
