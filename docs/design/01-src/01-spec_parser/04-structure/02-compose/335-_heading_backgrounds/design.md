# spec_parser.structure.compose._heading_backgrounds 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._heading_backgrounds`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 첫 행의 고정폭 식별자와 둥근 배경을 대조하고 다른 도형의 간섭을 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 한 페이지의 배치 분석 결과
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 배치 분석의 줄
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 가시 페이지 위치의 네 좌표
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선·도형의 선 조각
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 출력과 연결하는 원문 조각
- [../../../01-types/17-excluded/design.md](../../../01-types/17-excluded/design.md)의 `Excluded` 본문 제외의 원문 근거
- [../73-_rounded_frame/design.md](../73-_rounded_frame/design.md)의 정확한 여덟 획의 둥근 사각형 확인

## 사용 조건과 보장

- 사용 전 조건: 실제 배치 좌표로 식별자 조각을 구분한 뒤에 호출한다.
- 정상 완료 시 보장: 배경 외곽을 키로 하고 원본 획을 값으로 둔 사전이다. 모든 식별자의 배경을 확인한 경우만 사용한다.
- 실패 시 보장: 누락·간섭·불일치 시 빈 사전을 돌려준다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _heading_backgrounds(page: LayoutPage, codes: tuple[Line, ...], end: float) -> dict[Box, tuple[Edge, ...]]:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 해당 소제목이 있는 배치 쪽
- `codes`
  - 타입: `tuple[Line, ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 첫 물리 행에서 식별자만 원문 순서대로 모은 줄
- `end`
  - 타입: `float`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 마지막 제목 글자의 아래쪽 좌표

## 반환값

- 정확한 타입: `dict[Box, tuple[Edge, ...]]`
- 배경 외곽을 키로 하고 원본 획을 값으로 둔 사전이다. 모든 식별자의 배경을 확인한 경우만 사용한다.
- 누락·간섭·불일치 시 빈 사전을 돌려준다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage` 한 페이지의 배치 분석 결과 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 배치 분석의 줄 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 가시 페이지 위치의 네 좌표 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge` 선·도형의 선 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 출력과 연결하는 원문 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/17-excluded/design.md](../../../01-types/17-excluded/design.md) | `Excluded` 본문 제외의 원문 근거 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../73-_rounded_frame/design.md](../73-_rounded_frame/design.md) | 정확한 여덟 획의 둥근 사각형 확인 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../73-_rounded_frame/design.md](../73-_rounded_frame/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 108pt부터 마지막 아래쪽 좌표에 3pt를 더한 곳까지 닿는 획을 모은다. 코드가 하나 또는 둘이고 각 여덟 획이어야 한다. 표·이미지·제외 영역 또는 오른쪽이 72.75pt 이상인 여백 번호가 해당 높이에 닿으면 보류한다.
2. 각 코드 양쪽 5pt 안에 들어가는 원본 여덟 획의 최소 외곽을 얻어 _rounded_frame으로 확인한다. 글자와 외곽의 왼쪽, 위, 아래 여백은 각각 3.825pt, 1.9095pt, 1.9155pt다. 0.01pt와 반올림 여유 1e-9pt를 허용한다. 오른쪽 여백은 3.9~4.1pt에 반올림 여유 1e-9pt를 허용한다.
3. 확인된 외곽과 여덟 획을 기록하고 대상 획을 뺀다. 지정한 행에 남는 획이 없어야 한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _heading_backgrounds-01 edges | 코드 한두 개의 배경과 여백 번호 | 상자별 여덟 획 | 모서리·거리·획의 실제 순서 대조 |
| _heading_backgrounds-02 obstacle | 외부 선·표·그림·제외 근거·겹친 행 번호나 배경 손상 | 빈 사전 | 한 획 누락과 좌표 변경을 포함한다. |
