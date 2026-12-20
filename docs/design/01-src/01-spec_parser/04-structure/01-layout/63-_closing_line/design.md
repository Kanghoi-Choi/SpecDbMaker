# spec_parser.structure.layout._closing_line 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.layout._closing_line`
- 구현 위치: [../../../../../../../src/spec_parser/structure/layout.py](../../../../../../../src/spec_parser/structure/layout.py)
- 동작: 개정 판본 제목 또는 참고문헌 첫 두 줄과 같은 높이의 여백 번호를 대조한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 배치 분석의 줄
- [../../../01-types/10-page/design.md](../../../01-types/10-page/design.md)의 `Page` 한 페이지의 추출 결과
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 추출한 문자
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 출력과 연결하는 원문 조각
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 해석 전의 표·셀 후보
- [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md)의 `ImageBox` 픽셀을 담지 않는 이미지 위치
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선·도형의 선 조각
- [../60-_outer_number/design.md](../60-_outer_number/design.md)의 세네 자리 여백 숫자의 모양과 원문 순서 대조

## 사용 조건과 보장

- 사용 전 조건: 원문 줄과 쪽 번호 및 비어 있지 않은 쪽 크기를 검사했다.
- 정상 완료 시 보장: 숫자와 겹치는 높이에 단 하나의 대응 문구가 확인되면 그 문구를 돌려준다.
- 실패 시 보장: 대응이 불명확하면 빈 문자열을 반환한다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _closing_line(number: Line, page: Page, lines: tuple[Line, ...]) -> str:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `number`
  - 타입: `Line`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 왼쪽 여백 번호 후보 한 개
- `page`
  - 타입: `Page`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 후보가 있는 원문 쪽
- `lines`
  - 타입: `tuple[Line, ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 해당 쪽에서 여백 숫자 접두부를 분리하고 이미 확정된 번호를 제외한 줄 전체

## 반환값

- 정확한 타입: `str`
- 숫자와 겹치는 높이에 단 하나의 대응 문구가 확인되면 그 문구를 돌려준다.
- 대응이 불명확하면 빈 문자열을 반환한다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 배치 분석의 줄 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/10-page/design.md](../../../01-types/10-page/design.md) | `Page` 한 페이지의 추출 결과 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 추출한 문자 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 출력과 연결하는 원문 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md) | `TableCandidate` 해석 전의 표·셀 후보 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md) | `ImageBox` 픽셀을 담지 않는 이미지 위치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge` 선·도형의 선 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../60-_outer_number/design.md](../60-_outer_number/design.md) | 세네 자리 여백 숫자의 모양과 원문 순서 대조 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../60-_outer_number/design.md](../60-_outer_number/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 번호와 세로로 겹치는 다른 비공백 줄은 하나뿐이다. 해당 쪽에 실패가 없고 두 줄의 쪽이 맞아야 한다. 여백 번호의 원문과 수평 조각 및 서체를 확인한다. 옆 줄과 그 원문 조각 및 문자는 수평이고 원래 문자 ID가 일치한다.
2. 번호와 옆 줄은 굵기가 같으며 캡션이 아니다. 번호 왼쪽은 너비의 5~6% 안에 있다. 옆 줄은 숫자 오른쪽으로 16~22pt 떨어지고 상단 차이는 −1~3pt다. 숫자 왼쪽부터 옆 줄 시작까지의 번호 높이 영역에 표·이미지·선이 닿아서는 안 된다. 절대좌표와 크기의 계산 오차는 1e-9pt다.
3. 숫자가 Arial-BoldMT이면 한두 자리 양의 절 번호와 Bibliography로 된 18±0.01pt 제목 또는 13.5~14.1pt 개정 제목을 허용한다. 개정 제목은 절과 항 번호를 점으로 잇고 Version과 점으로 잇는 세 숫자, 괄호 안 연월일을 단일 공백으로 구분한다. 절과 항은 한두 자리 양의 수이고 날짜는 네 자리 연도, 두 자리 월·일을 붙임표로 잇고 맨 앞에 Updated와 공백을 둘 수 있다.
4. 숫자가 ArialMT이면 9±0.01pt의 DMTF DSP4014, DMTF Process for Working Bodies 문구와 끝을 확인한다. 끝은 마침표, 공백과 2.6. 또는 공백과 DMTF의 DSP4014 주소(https://www.dmtf.org/dsp/DSP4014) 중 하나다. 영문 대소문자와 ASCII 숫자를 그대로 비교한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _closing_line-01 단일 행 | 판본 제목, 참고문헌 제목, 첫 인용과 실제 번호 | 각 대응 줄의 표시만 돌려준다. | 날짜·개정 제목·주소와 위치·서체를 대조한다. |
| _closing_line-02 간섭 | 다른 줄, 표·그림·선, 모호한 문자, 제목·지시 문구 차이 | 빈 문자열을 반환한다. | 요소 간격과 문자·서체 경계를 바꿔 확인한다. |
