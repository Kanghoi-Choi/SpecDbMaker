# spec_parser.structure.layout._twin_alignment 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.layout._twin_alignment`
- 구현 위치: [../../../../../../../src/spec_parser/structure/layout.py](../../../../../../../src/spec_parser/structure/layout.py)
- 동작: 동명 절 두 개와 사이에 놓인 상위 절의 번호 위치가 같은 여백을 따르는지 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 배치 분석의 줄
- [../../../01-types/09-headinghint/design.md](../../../01-types/09-headinghint/design.md)의 `HeadingHint` 북마크의 섹션 단서
- [../../../01-types/10-page/design.md](../../../01-types/10-page/design.md)의 `Page` 한 페이지의 추출 결과
- [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md)의 `ImageBox` 픽셀을 담지 않는 이미지 위치
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 해석 전의 표·셀 후보
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선·도형의 선 조각
- [../../08-headings/01-number_image/design.md](../../08-headings/01-number_image/design.md)의 중간 제목 앞의 고립된 번호 이미지 대조

## 사용 조건과 보장

- 사용 전 조건: 두 번호 자리 이미지와 중간 상위 제목까지 확인됐다.
- 정상 완료 시 보장: 세 번호가 같은 위치에서 시작하며 이미지가 서로 다르면 참이다.
- 실패 시 보장: 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _twin_alignment(
    middle: Line, mark: HeadingHint, page: Page, lines: tuple[Line, ...], first: ImageBox, last: ImageBox,
) -> bool:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `middle`
  - 타입: `Line`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 확인된 가운데 상위 절
- `mark`
  - 타입: `HeadingHint`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 뒤쪽 하위 절의 책갈피
- `page`
  - 타입: `Page`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 해당 원문 쪽
- `lines`
  - 타입: `tuple[Line, ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 모든 방향의 원문 줄
- `first`
  - 타입: `ImageBox`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 첫 하위 절의 번호 이미지
- `last`
  - 타입: `ImageBox`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 두 번째 하위 절의 번호 이미지

## 반환값

- 정확한 타입: `bool`
- 세 번호가 같은 위치에서 시작하며 이미지가 서로 다르면 참이다.
- 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 배치 분석의 줄 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/09-headinghint/design.md](../../../01-types/09-headinghint/design.md) | `HeadingHint` 북마크의 섹션 단서 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/10-page/design.md](../../../01-types/10-page/design.md) | `Page` 한 페이지의 추출 결과 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md) | `ImageBox` 픽셀을 담지 않는 이미지 위치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md) | `TableCandidate` 해석 전의 표·셀 후보 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge` 선·도형의 선 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../08-headings/01-number_image/design.md](../../08-headings/01-number_image/design.md) | 중간 제목 앞의 고립된 번호 이미지 대조 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../08-headings/01-number_image/design.md](../../08-headings/01-number_image/design.md) | 상위 번호용 이미지와 인접 그림·선·표의 위치 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 뒤 책갈피의 마지막 번호 묶음을 빼고 상위 번호를 구한다. 두 하위 절 이미지의 ID가 달라야 한다.
2. 중간 제목 문구의 공백을 한 칸으로 정리했을 때 상위 번호와 공백으로 시작하면 그 줄 왼쪽을 쓴다. 여섯 단계 Overview의 상위 제목이 85.5pt에서 0.05pt 이내에 시작하면 본문 들여쓰기 13.5pt를 뺀다.
3. 상위 번호가 문자로 없으면 해당 줄과 원문 쪽으로 번호 이미지를 확인한다. ID가 두 하위 절의 이미지와 다를 때 그 왼쪽을 쓴다. 두 하위 이미지가 모두 기준 왼쪽에서 0.5pt 이내여야 한다. 거리의 허용차에 1e-9pt 반올림을 반영한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _twin_alignment-01 정상 | 번호 이미지가 세 개이거나 가운데 번호가 인쇄됨 | 참이다. | 가운데 절 명칭·번호·들여쓰기 및 두 이미지 위치를 확인한다. |
| _twin_alignment-02 보류 | 가운데 번호의 다른 인쇄 위치·재사용한 ID | 거짓이다. | 이미지 ID와 x 위치를 바꾼다. |
