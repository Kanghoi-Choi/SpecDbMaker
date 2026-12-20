# spec_parser.structure.layout._type_cells 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.layout._type_cells`
- 구현 위치: [../../../../../../../src/spec_parser/structure/layout.py](../../../../../../../src/spec_parser/structure/layout.py)
- 동작: 다음 쪽 첫 표의 원문 머리·자료형·해설을 두 열 네 행의 배치와 대조한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/10-page/design.md](../../../01-types/10-page/design.md)의 `Page` 한 페이지의 추출 결과
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 배치 분석의 줄
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 추출한 문자
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 해석 전의 표·셀 후보
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선·도형의 선 조각
- [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md)의 `ImageBox` 픽셀을 담지 않는 이미지 위치

## 사용 조건과 보장

- 사용 전 조건: 바로 앞쪽에 같은 이름의 자료형 절과 무번호 표제가 있다.
- 정상 완료 시 보장: 실제 표가 쪽 첫 글자부터 자료형을 인쇄한 경우에만 참이다.
- 실패 시 보장: 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _type_cells(page: Page, lines: tuple[Line, ...]) -> bool:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `Page`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 판독 실패나 표 추출 오류가 없는 후속 쪽
- `lines`
  - 타입: `tuple[Line, ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 반복 머리말 등을 제외한 후속 쪽의 모든 방향 줄

## 반환값

- 정확한 타입: `bool`
- 실제 표가 쪽 첫 글자부터 자료형을 인쇄한 경우에만 참이다.
- 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/10-page/design.md](../../../01-types/10-page/design.md) | `Page` 한 페이지의 추출 결과 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 배치 분석의 줄 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 추출한 문자 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md) | `TableCandidate` 해석 전의 표·셀 후보 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge` 선·도형의 선 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md) | `ImageBox` 픽셀을 담지 않는 이미지 위치 | 계약 확정·선언 준비 | 구현 착수 전 |

## 상세 동작

1. 612×792pt 정상 쪽에서 윗변 91.125pt 부근의 표 하나를 찾는다. 왼쪽은 72~75pt, 오른쪽은 538~540pt 사이이고 높이 84pt다. 첫 줄보다 앞선 다른 본문이 없다. 70pt 이후로 표 아랫변까지는 다른 표·이미지가 없고 표 윗변 0.5pt 전까지 간섭하는 선도 없어야 한다.
2. 후보에 누락 없이 여덟 칸이 있으며 위에서부터 높이 21pt인 두 열 네 행이고 나뉨 위치는 123~128pt 사이다. 구간은 양 끝 제외이고 위치·크기 동등성은 0.01pt 및 반올림 1e-9pt까지 허용한다.
3. 원문 문자 중심으로 각 칸을 읽는다. 머리는 Helvetica-Bold 7.5pt의 Data type과 Interpretation, 자료형은 Menlo-Regular 6.375pt의 ver8, bitfield8, bitfield16이다. 해설은 Helvetica 7.5pt로 각각 버전 번호의 8비트 인코딩, 여덟 비트 필드의 바이트, 열여섯 비트 필드의 두 바이트를 설명하는 첫 문장까지 대조한다.
4. 수평 문자만 사용한다. 표 안의 모든 원문 글자가 이 쪽 c0부터 칸 순으로 누락·중복 없이 이어져야 한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _type_cells-01 정상 | 자료형 표로 시작하는 쪽 | 참이다. | 1.1.2의 두 열을 문자 순서와 위치로 대조한다. |
| _type_cells-02 보류 | 다른 머리·코드·문장·문자 순서·여분의 표와 선 | 거짓이다. | 글자, 경계와 첫 위치를 바꾸고 실패 쪽을 확인한다. |
