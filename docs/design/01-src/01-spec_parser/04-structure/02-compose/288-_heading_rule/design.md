# spec_parser.structure.compose._heading_rule 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._heading_rule`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 절 제목 아래 SPDM 구분선의 네 변과 주변 간섭을 원문에서 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 한 페이지의 배치 분석 결과
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 배치 분석의 줄
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선·도형의 선 조각
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 가시 페이지 위치의 네 좌표
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 추출한 문자
- [../../../01-types/17-excluded/design.md](../../../01-types/17-excluded/design.md)의 `Excluded` 본문 제외의 원문 근거
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 출력과 연결하는 원문 조각
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 해석 전의 표·셀 후보
- [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md)의 `ImageBox` 픽셀을 담지 않는 이미지 위치

## 사용 조건과 보장

- 사용 전 조건: 제목 줄이 쪽에 있으며 제목 번호·글꼴·크기와 인쇄 위치를 확인했다.
- 정상 완료 시 보장: 간섭이 없는 단일 직사각형 구분선의 외곽을 반환한다.
- 실패 시 보장: 조건을 확인할 수 없으면 None이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _heading_rule(page: LayoutPage, line: Line) -> Box | None:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 표·그림·여백을 포함한 쪽
- `line`
  - 타입: `Line`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 현재 쪽에서 원문을 확인한 제목 줄 자체

## 반환값

- 정확한 타입: `Box | None`
- 간섭이 없는 단일 직사각형 구분선의 외곽을 반환한다.
- 조건을 확인할 수 없으면 None이다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage` 한 페이지의 배치 분석 결과 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 배치 분석의 줄 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge` 선·도형의 선 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 가시 페이지 위치의 네 좌표 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 추출한 문자 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/17-excluded/design.md](../../../01-types/17-excluded/design.md) | `Excluded` 본문 제외의 원문 근거 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 출력과 연결하는 원문 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md) | `TableCandidate` 해석 전의 표·셀 후보 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md) | `ImageBox` 픽셀을 담지 않는 이미지 위치 | 계약 확정·선언 준비 | 구현 착수 전 |

## 상세 동작

1. 612×792pt의 정상 쪽에서 확인한다. 왼쪽 72.75pt, 오른쪽 539.25pt인 수평 윗변과 그 0.75pt 아래 수평 아랫변이 유일하다. 두께 오차는 1e-9pt다.
2. 제목 아랫변과 윗선의 거리는 13.5pt와 18pt 제목 순서로 Helvetica-Bold는 5.75pt·7.668pt, 나머지는 3.523pt·4.697pt다. 거리는 0.01pt와 1e-9pt의 합까지 차이를 허용한다.
3. 가로선 폭 안에서 제목 위부터 아래 선까지 닿은 획은 위아래 수평선과 양쪽 수직선 네 변만 있어야 한다. 같은 범위에 제목 이외 비공백 줄·표·그림·여백 번호 또는 공백 이외 제외 조각이 닿으면 보류한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _heading_rule-01 정상 | 서체·크기에 맞춘 직사각형 하나 | 원문 좌표를 그대로 반환한다. | 원본 네 획의 방향과 외곽을 대조한다. |
| _heading_rule-02 간섭 | 추가 획·표·그림·줄·겹친 여백·다른 두께 | None이다. | 접촉을 포함해 위아래 간격과 영역을 바꾼다. |
