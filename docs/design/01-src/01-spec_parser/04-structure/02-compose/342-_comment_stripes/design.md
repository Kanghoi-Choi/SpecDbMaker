# spec_parser.structure.compose._comment_stripes 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._comment_stripes`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: TCG 설명 시작·종료 줄 사이에 같은 폭의 인쇄 행 배경만 쌓여 있는지 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 한 페이지의 배치 분석 결과
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 배치 분석의 줄
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선·도형의 선 조각
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 가시 페이지 위치의 네 좌표
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 출력과 연결하는 원문 조각
- [../../../01-types/17-excluded/design.md](../../../01-types/17-excluded/design.md)의 `Excluded` 본문 제외의 원문 근거
- [../338-_tcg_rectangles/design.md](../338-_tcg_rectangles/design.md)의 배경에 닿은 네 획 단위의 직사각형과 순서 확인

## 사용 조건과 보장

- 사용 전 조건: 같은 쪽에서 시작·종료 문구를 찾은 뒤에 호출한다.
- 정상 완료 시 보장: 위에서부터 아래로 실제 인쇄 순서로 배치한 행별 배경 외곽이다.
- 실패 시 보장: 경계나 획이 맞지 않으면 빈 튜플이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _comment_stripes(page: LayoutPage, first: Line, last: Line) -> tuple[Box, ...]:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 표·이미지·제외 원문을 포함한 본문 쪽
- `first`
  - 타입: `Line`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 설명 시작 표식
- `last`
  - 타입: `Line`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 설명 종료 표식

## 반환값

- 정확한 타입: `tuple[Box, ...]`
- 위에서부터 아래로 실제 인쇄 순서로 배치한 행별 배경 외곽이다.
- 경계나 획이 맞지 않으면 빈 튜플이다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage` 한 페이지의 배치 분석 결과 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 배치 분석의 줄 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge` 선·도형의 선 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 가시 페이지 위치의 네 좌표 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 출력과 연결하는 원문 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/17-excluded/design.md](../../../01-types/17-excluded/design.md) | `Excluded` 본문 제외의 원문 근거 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../338-_tcg_rectangles/design.md](../338-_tcg_rectangles/design.md) | 배경에 닿은 네 획 단위의 직사각형과 순서 확인 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../338-_tcg_rectangles/design.md](../338-_tcg_rectangles/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 왼쪽과 오른쪽 좌표가 (34.5, 577.56), (34.5, 577.5), (34.56, 577.54)pt 중 하나인 수평 획을 모은다. 첫 표식 윗변보다 1.4~3.4pt 위와 끝 표식 아랫변에서 위로 1.8pt부터 아래로 1.1pt까지에 같은 너비의 획이 하나씩 있어야 한다. 이 거리와 행의 높이에 반올림 여유 1e-9pt를 둔다.
2. 윗획의 최소 y와 아랫획의 최대 y를 전체 외곽으로 삼아 한 획 안의 끝점 반올림 오차도 포함한다. 표·이미지·여백 번호·제외 원문은 그 안에 들어가거나 닿지 않아야 한다. 외곽에 닿는 실제 획을 모두 모아 _tcg_rectangles에서 원래 순서로 대조한다.
3. 배경은 세 개 이상이고 모두 양 끝이 외곽과 일치한다. 각 행 높이는 11.9~24.1pt다. 연속한 두 배경의 앞 아랫변과 뒤 윗변 차이는 0.006pt까지 반올림 여유 1e-9pt와 함께 허용한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _comment_stripes-01 bands | 세 가지 폭의 행 배경과 표식 | 모든 행의 외곽 | 쪽 원본의 네 획과 이웃한 두 행의 틈 비교 |
| _comment_stripes-02 hold | 표·이미지·내부 선·겹침·다른 방향 또는 경계의 시작·끝 중복 | 빈 튜플 | 실제 한 획씩 바꾸고 위아래 끝을 비교한다. |
