# spec_parser.structure.compose._code_caption 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._code_caption`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 절 아래의 무번호 SPDM 코드 표에서 설명·행 번호·표 머리 근거로 넓은 표제 간격을 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 한 페이지의 배치 분석 결과
- [../../../01-types/24-section/design.md](../../../01-types/24-section/design.md)의 `Section` 문서 섹션과 전체 경로
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 배치 분석의 줄
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 가시 페이지 위치의 네 좌표
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 추출한 문자
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 출력과 연결하는 원문 조각
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선·도형의 선 조각
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 해석 전의 표·셀 후보
- [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md)의 `ImageBox` 픽셀을 담지 않는 이미지 위치
- [../14-_source_sequence/design.md](../14-_source_sequence/design.md)의 한 페이지 안에서 실제 원문 문자 번호의 연속성을 검사한다.
- [../287-_ruled_heading/design.md](../287-_ruled_heading/design.md)의 SPDM 절의 본문·책갈피·목차 단서와 실제 한 줄 제목·여백 번호가 일치하는지 확인한다.
- [../288-_heading_rule/design.md](../288-_heading_rule/design.md)의 절 제목 아래 SPDM 구분선의 네 변과 주변 간섭을 원문에서 확인한다.
- [../297-_code_turn/design.md](../297-_code_turn/design.md)에서 확인하는 앞쪽의 절과 다음 쪽의 표 관계
- [../298-_code_label/design.md](../298-_code_label/design.md)의 실제 표제·행 번호 대조

## 사용 조건과 보장

- 사용 전 조건: 정상 SPDM 쪽에서 여백 번호와 무번호 캡션을 다룰 수 있고 실제 표 후보가 있다.
- 정상 완료 시 보장: 지정한 표의 제목만 간격을 1.65배까지 허용할 수 있으면 참이다.
- 실패 시 보장: 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _code_caption(
    page: LayoutPage, sections: list[Section], label: Line, box: Box, previous: LayoutPage | None = None,
) -> bool:
    ...
```

암묵적인 수신 객체와 가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 제목 쪽
- `sections`
  - 타입: `list[Section]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 원문 순서로 범위를 반영한 절. 제목 윗부분의 같은 쪽 절은 모두 포함한다.
- `label`
  - 타입: `Line`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 단일 캡션 후보 줄
- `box`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 표의 실제 위치

### 선택 매개변수

- `previous`
  - 타입: `LayoutPage | None`
  - 전달 방식: 위치 또는 이름. 기본값은 None이다.
  - 의미·제약: 바로 앞 정상 쪽의 배치이며 표를 판독하지 못했거나 절이 범위에서 빠진 경우 None이다.

## 반환값

- 정확한 타입: `bool`
- 지정한 표의 제목만 간격을 1.65배까지 허용할 수 있으면 참이다.
- 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage` 한 페이지의 배치 분석 결과 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/24-section/design.md](../../../01-types/24-section/design.md) | `Section` 문서 섹션과 전체 경로 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 배치 분석의 줄 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 가시 페이지 위치의 네 좌표 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 추출한 문자 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 출력과 연결하는 원문 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge` 선·도형의 선 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md) | `TableCandidate` 해석 전의 표·셀 후보 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md) | `ImageBox` 픽셀을 담지 않는 이미지 위치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 한 페이지 안에서 실제 원문 문자 번호의 연속성을 검사한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../287-_ruled_heading/design.md](../287-_ruled_heading/design.md) | SPDM 절의 본문·책갈피·목차 단서와 실제 한 줄 제목·여백 번호가 일치하는지 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../287-_ruled_heading/design.md](../287-_ruled_heading/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../288-_heading_rule/design.md](../288-_heading_rule/design.md) | 절 제목 아래 SPDM 구분선의 네 변과 주변 간섭을 원문에서 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../288-_heading_rule/design.md](../288-_heading_rule/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../297-_code_turn/design.md](../297-_code_turn/design.md) | 앞쪽 마지막 응답 코드 절에서 다음 쪽의 표까지 이어진 번호와 설명을 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../297-_code_turn/design.md](../297-_code_turn/design.md) | 앞쪽의 절과 다음 설명·표의 원문 및 번호 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../298-_code_label/design.md](../298-_code_label/design.md) | 무번호 SPDM 코드 표제와 직전에 배치된 행 번호의 원문·간격을 대조한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../298-_code_label/design.md](../298-_code_label/design.md) | 확장한 간격과 행 번호의 순서 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. [../298-_code_label/design.md](../298-_code_label/design.md)로 먼저 확인한다. 번호가 없는 굵은 캡션의 원문과 근거는 SPDM request codes 또는 SPDM response codes다. Helvetica-Bold 9pt 수평 원문 글자와 x=72.75pt 위치, 표 왼쪽 차이 2.1pt 이내이며 표제 아래 간격이 글자 크기의 1.5배 초과 1.65배 이하다. 크기와 시작 위치 동일성의 허용차는 0.01pt다. 수치 비교의 상한에는 1e-9pt의 반올림 오차를 허용한다.
2. 같은 쪽 또는 바로 앞쪽의 직전 절이 같은 이름의 확정된 대상이다. 해당 절과 일치하는 줄이 하나이고 본문·책갈피·목차·여백 번호와 아래 구분선이 일치한다. 표제가 있는 쪽에서 절과 표제 사이에는 The, 해당 이름, table defines를 공백으로 이은 안내로 시작하는 보통체 줄이 하나뿐이다. 제목의 세로 위치에서 0.3pt 이내인 왼쪽 행 번호 하나가 양의 십진수 1~4자리이고 원문 번호가 제목 직전까지 이어진다.
3. 해당 외곽의 표가 하나이며 제목 위부터 표 위 0.5pt 앞까지 가로 구간에 다른 표·이미지·선이 닿지 않는다. 첫 행은 21pt 높이의 칸 네 개이며 글자 중심으로 읽은 수평 7.5pt Helvetica-Bold 원문이 x순으로 이어진다. 요청은 Request와 Code value, 응답은 Response와 Value로 시작해 Implementation requirement와 Message format이 차례로 온다. 다른 캡션과의 경쟁은 이 판정 이후에도 유지한다.
4. 같은 쪽에 앞선 절이 없어 previous에서 확인할 때는 [../297-_code_turn/design.md](../297-_code_turn/design.md)에 앞쪽과 현재 쪽, 해당 절과 표제를 전달한다. 응답 코드 절의 이어진 원문이 확인되어야 하며 절 근거는 앞쪽에서 검사한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _code_caption-01 연결 | 요청 코드 표의 제목과 원래 14.634pt 간격 | 참이다. | 1.1.2의 실제 24쪽 근거를 대조한다. |
| _code_caption-02 대조 | 행 번호·절·머리글·원문·설명문 불일치 또는 간섭 | 거짓이다. | 기존 거리 경계 안팎과 다른 표제·겹침·다른 규격을 확인한다. |
| _code_caption-03 이어짐 | 같은 이름의 이전 절과 다음 쪽 첫 본문, 번호와 표 | 쪽 사이의 근거까지 모두 맞으면 참이다. | 이전 쪽 누락, 다른 절과 범위, 발행판·표제·설명 불일치 및 간격 임계를 대조한다. |
