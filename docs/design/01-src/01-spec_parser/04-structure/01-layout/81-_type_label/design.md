# spec_parser.structure.layout._type_label 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.layout._type_label`
- 구현 위치: [../../../../../../../src/spec_parser/structure/layout.py](../../../../../../../src/spec_parser/structure/layout.py)
- 동작: 자료형 절 다음 두 줄의 표 참조와 여백 번호로 쪽 끝의 동명 표제를 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/10-page/design.md](../../../01-types/10-page/design.md)의 `Page` 한 페이지의 추출 결과
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 배치 분석의 줄
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 추출한 문자
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 출력과 연결하는 원문 조각
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 해석 전의 표·셀 후보
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선·도형의 선 조각
- [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md)의 `ImageBox` 픽셀을 담지 않는 이미지 위치

## 사용 조건과 보장

- 사용 전 조건: 같은 번호 제목과 동명인 한 줄을 구별할 후보가 한 쌍이다.
- 정상 완료 시 보장: 표제의 본문 인용과 여백 번호를 구분해 한 줄의 역할이 명확하면 참이다.
- 실패 시 보장: 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _type_label(
    anchor: Line, label: Line, page: Page, lines: tuple[Line, ...], marks: tuple[Fragment, ...],
) -> bool:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `anchor`
  - 타입: `Line`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 번호 제목으로 확인한 굵은 원문 한 줄
- `label`
  - 타입: `Line`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 같은 북마크에 대응하는 쪽 끝의 굵은 한 줄
- `page`
  - 타입: `Page`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 제목과 설명이 인쇄된 쪽
- `lines`
  - 타입: `tuple[Line, ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 여백을 구분한 뒤의 모든 본문 줄
- `marks`
  - 타입: `tuple[Fragment, ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 분리한 여백 번호

## 반환값

- 정확한 타입: `bool`
- 표제의 본문 인용과 여백 번호를 구분해 한 줄의 역할이 명확하면 참이다.
- 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/10-page/design.md](../../../01-types/10-page/design.md) | `Page` 한 페이지의 추출 결과 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 배치 분석의 줄 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 추출한 문자 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 출력과 연결하는 원문 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md) | `TableCandidate` 해석 전의 표·셀 후보 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge` 선·도형의 선 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md) | `ImageBox` 픽셀을 담지 않는 이미지 위치 | 계약 확정·선언 준비 | 구현 착수 전 |

## 상세 동작

1. 정상 612×792pt에 인쇄한 세 부분 번호의 SPDM data types 절과 같은 문구의 표제 후보는 굵은 줄이다. 표제는 높이 80% 이후부터 715pt 안에 있다. 절 시작부터 715pt 전까지 표·이미지·선이 없어야 한다.
2. 제목부터 표제까지 겹침 없는 네 줄만 남고 그 사이 두 줄은 보통체로 The SPDM data types table lists 앞부분과 These definitions follow DSP0240. 끝부분을 확인한다. 각 줄은 수평이며 왼쪽 72.75pt다. 번호 제목은 11.25pt, 나머지는 9pt이며 굵은 줄은 Helvetica-Bold, 본문은 Helvetica다. 크기와 왼쪽 위치 허용차는 0.01pt에 반올림 1e-9pt이다.
3. 여백에서 두 자리 번호 셋이 끊김 없이 절, 본문 첫 줄, 표제의 바로 앞에 있다. 왼쪽 35.25pt, 윗변 차이 1.2pt 이하와 같은 쪽의 수평 내용 조각임을 확인한다. 줄마다 수평 내용 조각의 외곽이 줄과 같고 원문·번호가 실제 문자와 일치하며 첫 번호부터 표제 끝까지 ID가 연속이어야 한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _type_label-01 정상 | 절 제목·설명 두 줄·같은 이름의 표제 | 참이다. | 1.1.2에서 번호 30~32와 줄 간격, 원문을 대조한다. |
| _type_label-02 보류 | 제목과 본문이 겹치거나 표제 아래 별도 줄·다른 번호·누락된 인용 | 거짓이다. | 표제·설명·글꼴·문자 번호 및 선이 다른 반례를 확인한다. |
