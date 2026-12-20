# spec_parser.structure.compose._siis_frame 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._siis_frame`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: SIIS와 Opal의 여백 글자만 둘러싼 직사각형의 원문 외곽과 획 수를 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 한 페이지의 배치 분석 결과
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선·도형의 선 조각
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 가시 페이지 위치의 네 좌표
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 출력과 연결하는 원문 조각
- [../../../01-types/17-excluded/design.md](../../../01-types/17-excluded/design.md)의 `Excluded` 본문 제외의 원문 근거
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 배치 분석의 줄
- [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md)의 `ImageBox` 픽셀을 담지 않는 이미지 위치
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 해석 전의 표·셀 후보

## 사용 조건과 보장

- 사용 전 조건: 선의 방향과 끝점 및 제외 근거가 원문 좌표에 있다.
- 정상 완료 시 보장: 여백 띠의 외곽과 원문 획 수를 반환한다.
- 실패 시 보장: 확인할 수 없으면 None이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _siis_frame(page: LayoutPage, lower: bool) -> tuple[Box, int] | None:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 표 영역과 원문 획이 있는 쪽
- `lower`
  - 타입: `bool`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 참이면 꼬리말, 거짓이면 머리말

## 반환값

- 정확한 타입: `tuple[Box, int] | None`
- 여백 띠의 외곽과 원문 획 수를 반환한다.
- 확인할 수 없으면 None이다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage` 한 페이지의 배치 분석 결과 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge` 선·도형의 선 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 가시 페이지 위치의 네 좌표 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 출력과 연결하는 원문 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/17-excluded/design.md](../../../01-types/17-excluded/design.md) | `Excluded` 본문 제외의 원문 근거 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 배치 분석의 줄 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md) | `ImageBox` 픽셀을 담지 않는 이미지 위치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md) | `TableCandidate` 해석 전의 표·셀 후보 | 계약 확정·선언 준비 | 구현 착수 전 |

## 상세 동작

1. 왼쪽 끝 0부터 머리말은 378pt, 꼬리말은 쪽 너비까지 이르는 수평 윗변이 하나여야 한다. top 범위는 각각 32.249~32.25pt, 758~766pt이며 오차 1e-9pt를 둔다. 아랫변은 각각 y=64.5pt, top보다 26pt 아래다.
2. 외곽에 닿거나 안에 있는 획은 위아래 수평선과 양쪽 수직선만 허용하며 끝점과 방향이 정확해야 한다. 위아래 접촉은 1e-9pt 범위를 더 포함한다. 쪽 폭을 채운 꼬리말은 왼쪽 수직선이 잘려 세 획만 남아도 된다.
3. 해당 여백의 공백 이외 원문이 있고 모두 안쪽에 있어야 한다. 다른 제외 근거와 일반 줄의 비공백 원문, 여백 번호, 그림과 표 후보가 하나라도 닿으면 보류한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _siis_frame-01 외곽 | 상단 네 변·하단 세 변 또는 네 변 | 각 상자와 획 수를 돌려준다. | 네 판본의 실제 수평선과 수직선을 대조한다. |
| _siis_frame-02 간섭 | 다른 선·그림·표·본문 또는 줄 누락 | None이다. | 외곽 접촉·방향·중복과 여백 글자 안팎을 바꾼다. |
