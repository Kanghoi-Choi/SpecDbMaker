# spec_parser.structure.compose._code_turn 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._code_turn`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 앞쪽 마지막 응답 코드 절에서 다음 쪽의 표까지 이어진 번호와 설명을 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 한 페이지의 배치 분석 결과
- [../../../01-types/24-section/design.md](../../../01-types/24-section/design.md)의 `Section` 문서 섹션과 전체 경로
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 배치 분석의 줄
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 출력과 연결하는 원문 조각
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선·도형의 선 조각
- [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md)의 `ImageBox` 픽셀을 담지 않는 이미지 위치
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 해석 전의 표·셀 후보
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 추출한 문자
- [../299-_code_explanation/design.md](../299-_code_explanation/design.md)의 설명 두 줄과 코드 배경 판정

## 사용 조건과 보장

- 사용 전 조건: 동명 표제가 같은 쪽의 절 아래에 있지 않아 바로 이전 쪽의 절을 확인한다.
- 정상 완료 시 보장: 원래 순번과 설명이 쪽 경계를 넘어 계속되면 참이다.
- 실패 시 보장: 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _code_turn(previous: LayoutPage, page: LayoutPage, section: Section, label: Line) -> bool:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `previous`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 앞쪽 끝 절이 있는 쪽
- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 표제 쪽
- `section`
  - 타입: `Section`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 앞쪽에서 시작한 같은 이름의 절
- `label`
  - 타입: `Line`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 무번호 응답 코드 제목

## 반환값

- 정확한 타입: `bool`
- 원래 순번과 설명이 쪽 경계를 넘어 계속되면 참이다.
- 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage` 한 페이지의 배치 분석 결과 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/24-section/design.md](../../../01-types/24-section/design.md) | `Section` 문서 섹션과 전체 경로 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 배치 분석의 줄 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 출력과 연결하는 원문 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge` 선·도형의 선 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md) | `ImageBox` 픽셀을 담지 않는 이미지 위치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md) | `TableCandidate` 해석 전의 표·셀 후보 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 추출한 문자 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../299-_code_explanation/design.md](../299-_code_explanation/design.md) | SPDM 응답 코드 설명 두 줄의 단일 강조 구간과 배경 도형을 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../299-_code_explanation/design.md](../299-_code_explanation/design.md) | 강조 구간과 선이 있는 설명 두 줄의 원문 일치 여부 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 연속된 정상 쪽이고 인쇄된 쪽 번호는 각각 물리 번호와 같다. 앞쪽의 SPDM response codes 절이 y=540pt 이후에, 같은 이름의 표제가 다음 612×792pt 쪽의 y=145pt 안쪽에 끝난다.
2. 절 아래에 네 줄, 다음 쪽의 표제 전에 두 줄만 있다. 절 윗변에서 1pt 앞부터 다음 쪽 표제 아래까지 세어 수평 content 행 번호 다섯 개가 차례로 놓인다. 0으로 시작하지 않는 양의 1~4자리 첫 번호와 최초 세 개 및 다음 두 개의 연속 번호·물리 쪽·나머지 네 번호와 각 글줄 위쪽의 차이 0.3pt 이하를 확인한다.
3. 앞쪽의 두 문장 묶음은 Request Response Code 필드와 SPDM 응답 코드, 성공과 ERROR 응답을 다룬다. 다음 쪽의 첫 안내는 SPDM response codes를 정의한 표를 지시하고 Responder의 요구를 설명한다. 설명은 x=72.75pt 수평 보통체로 위치 허용차는 0.01pt이며 간격·크기 오차에 1e-9pt를 더한다. 순서대로 Request Response Code, ERROR, Implementation requirement를 강조한 두 줄씩의 원문과 코드 배경은 [../299-_code_explanation/design.md](../299-_code_explanation/design.md)로 확인한다.
4. 앞쪽의 제목 하단 7pt 이후까지 이어진 표나 이미지, 다음 쪽의 표제보다 위에서 시작한 표나 이미지가 있으면 보류한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _code_turn-01 연속 | 판본 안에서 다섯 번호와 세 설명이 이어짐 | 참이다. | 1.1.2 25쪽에서 26쪽까지의 제목·행 번호·설명을 대조한다. |
| _code_turn-02 보류 | 다른 표명·사이에 낀 절·다른 문구·불연속 번호·변형한 쪽 | 거짓이다. | 두 쪽 순서와 인쇄 순번, 출처 및 문구를 바꾼다. |
