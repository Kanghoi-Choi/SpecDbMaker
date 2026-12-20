# spec_parser.structure.compose._revision_bar 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._revision_bar`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 여러 그림 참조의 변경 표시와 함께 인쇄된 여백 막대를 원문 행에 연결한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 한 페이지의 배치 분석 결과
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선·도형의 선 조각
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 가시 페이지 위치의 네 좌표
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 해석 전의 표·셀 후보
- [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md)의 `ImageBox` 픽셀을 담지 않는 이미지 위치
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 출력과 연결하는 원문 조각
- [../../../01-types/17-excluded/design.md](../../../01-types/17-excluded/design.md)의 `Excluded` 본문 제외의 원문 근거
- [../249-_revision_frame/design.md](../249-_revision_frame/design.md)의 원래 네 변의 수평·수직 방향과 꼭짓점 일치 확인
- [../261-_bar_text/design.md](../261-_bar_text/design.md)의 변경 막대의 높이에 들어가는 각 줄에 원문으로 확인한 그림 참조 표시가 있는지 확인한다.

## 사용 조건과 보장

- 사용 전 조건: 표 추출에 성공한 쪽에서 캡션과 가깝지 않은 독립 도형을 확인했다.
- 정상 완료 시 보장: 좌우 위치·모양과 주변 영역 및 변경 표기가 모두 일치할 때 그 글자 ID를 반환한다.
- 실패 시 보장: 확인할 수 없으면 빈 집합이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _revision_bar(
    page: LayoutPage, edges: tuple[Edge, ...], confirmed: set[str], obstacles: tuple[Box, ...],
) -> set[str]:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 후보가 있는 쪽
- `edges`
  - 타입: `tuple[Edge, ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 독립 도형 군을 이룬 원문 획
- `confirmed`
  - 타입: `set[str]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 이미 두 표기를 대조한 변경 표시의 문자 ID
- `obstacles`
  - 타입: `tuple[Box, ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 같은 쪽의 다른 표·그림 후보나 절 제목 영역

## 반환값

- 정확한 타입: `set[str]`
- 좌우 위치·모양과 주변 영역 및 변경 표기가 모두 일치할 때 그 글자 ID를 반환한다.
- 확인할 수 없으면 빈 집합이다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage` 한 페이지의 배치 분석 결과 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge` 선·도형의 선 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 가시 페이지 위치의 네 좌표 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md) | `TableCandidate` 해석 전의 표·셀 후보 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md) | `ImageBox` 픽셀을 담지 않는 이미지 위치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 출력과 연결하는 원문 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/17-excluded/design.md](../../../01-types/17-excluded/design.md) | `Excluded` 본문 제외의 원문 근거 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../249-_revision_frame/design.md](../249-_revision_frame/design.md) | 원래 네 변의 수평·수직 방향과 꼭짓점 일치 확인 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../249-_revision_frame/design.md](../249-_revision_frame/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../261-_bar_text/design.md](../261-_bar_text/design.md) | 변경 막대의 높이에 들어가는 각 줄에 원문으로 확인한 그림 참조 표시가 있는지 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../261-_bar_text/design.md](../261-_bar_text/design.md) | 막대와 각 원문 줄의 문자 ID·높이 및 보류 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 실패 쪽과 확인한 변경 표기가 없는 쪽은 제외한다. 후보는 네 획으로 닫힌 직사각형이어야 한다.
2. 612×792pt 쪽에서 홀수 쪽은 오른쪽에서 35.9pt, 짝수 쪽은 왼쪽에서 36pt 떨어진 곳에 왼쪽 변이 있어야 한다. 이 값들과 쪽 크기의 허용차는 0.01pt다. 폭 0.72±0.001pt, 높이 11.3~60pt이며 세로 7~93% 내부다. 절대 거리의 계산 오차는 1e-9pt다.
3. 같은 높이에 다른 후보나 절 제목, 제외 근거·여백 숫자, 표와 이미지가 하나라도 겹치거나 닿으면 보류한다. 원래 획 중 막대에 닿는 것은 해당 네 변만 허용한다. 각 축에서 1e-9pt 이하로 떨어진 경우도 닿은 것으로 본다.
4. 막대 높이에 포함된 모든 원문 줄을 확인하고 연결할 문자 ID를 반환한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _revision_bar-01 홀짝 위치 | 왼쪽·오른쪽 여백에 인쇄한 네 변과 확인된 그림 참조 쌍 | 확인한 본문 근거에 막대를 연결한다. | Base 2.4 38쪽과 홀수 쪽, 두 표기와 복수의 줄을 대조한다. |
| _revision_bar-02 간섭 | 홀짝 반대편, 다섯째 선, 가로선, 표·그림·절·제외 영역, 다른 크기 | 아무 글자에도 연결하지 않는다. | 719쪽에 닿은 별개 수평선과 좌표·크기 경계를 대조한다. |
