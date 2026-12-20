# spec_parser.structure.compose._format_caption 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._format_caption`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: SPDM의 넓은 간격으로 놓인 메시지 형식 표제와 첫 세 행의 동일성을 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 한 페이지의 배치 분석 결과
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 배치 분석의 줄
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 출력과 연결하는 원문 조각
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 가시 페이지 위치의 네 좌표
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 해석 전의 표·셀 후보
- [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md)의 `ImageBox` 픽셀을 담지 않는 이미지 위치
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선·도형의 선 조각
- [../305-_wide_table/design.md](../305-_wide_table/design.md)의 공통 제목 간격과 머리 높이 판정
- [../301-_spdm_columns/design.md](../301-_spdm_columns/design.md)의 SPDM 표제 직후의 원문을 인쇄된 열 순서로 대조하여 연속된 첫 행들을 반환한다.
- [../302-_format_title/design.md](../302-_format_title/design.md)의 SPDM 형식 표의 필드와 숫자 코드에서 표제의 이름과 요청·응답 방향을 확인한다.

## 사용 조건과 보장

- 사용 전 조건: 표 추출에 성공했고 외부 프레임·불확실성이 없는 네 열 표와 무번호 제목을 대조한다.
- 정상 완료 시 보장: 표제·행 번호·인쇄 문구·메시지 코드가 모두 일치하면 참이다.
- 실패 시 보장: 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _format_caption(page: LayoutPage, label: Line, box: Box, cells: tuple[Box, ...]) -> bool:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 표제와 행 번호가 있는 쪽
- `label`
  - 타입: `Line`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 무번호 캡션 후보
- `box`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 표 외곽
- `cells`
  - 타입: `tuple[Box, ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 표 안쪽 코드 배경 등을 구분한 뒤 확정된 실제 칸

## 반환값

- 정확한 타입: `bool`
- 표제·행 번호·인쇄 문구·메시지 코드가 모두 일치하면 참이다.
- 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage` 한 페이지의 배치 분석 결과 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 배치 분석의 줄 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 출력과 연결하는 원문 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 가시 페이지 위치의 네 좌표 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md) | `TableCandidate` 해석 전의 표·셀 후보 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md) | `ImageBox` 픽셀을 담지 않는 이미지 위치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge` 선·도형의 선 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../305-_wide_table/design.md](../305-_wide_table/design.md) | SPDM 무번호 제목과 표 사이의 간격·간섭 및 첫 행의 실제 높이를 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../305-_wide_table/design.md](../305-_wide_table/design.md) | 제목의 인쇄 순서와 간격, 첫 행 높이의 공통 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../301-_spdm_columns/design.md](../301-_spdm_columns/design.md) | SPDM 표제 직후의 원문을 인쇄된 열 순서로 대조하여 연속된 첫 행들을 반환한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../301-_spdm_columns/design.md](../301-_spdm_columns/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../302-_format_title/design.md](../302-_format_title/design.md) | SPDM 형식 표의 필드와 숫자 코드에서 표제의 이름과 요청·응답 방향을 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../302-_format_title/design.md](../302-_format_title/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 공백과 message format으로 끝난 표제에 [../305-_wide_table/design.md](../305-_wide_table/design.md)의 무번호 제목 서식과 앞 번호 대조를 적용한다. 인쇄 쪽 번호는 물리 번호와 같고 612×792pt이며 실제 간격은 14.634pt다. 길이 허용차는 0.01pt에 반올림 오차 1e-9pt를 더한다.
2. 같은 외곽 후보가 하나다. 표제 왼쪽부터 표 오른쪽까지 표제 윗변에서 표 위 0.5pt 앞까지 표·이미지·선이 닿으면 보류한다.
3. 같은 높이의 네 열 머리가 첫 줄이며 21, 32.25, 43.5pt 중 하나다. 표제에 연속된 첫 세 행과 이름·방향·버전·코드 근거를 대조한다. 어느 열의 인쇄 내용도 바꾸지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _format_caption-01 정상 | 각기 다른 줄 수·글자 간격의 실제 머리와 코드 | 참이다. | 1.1.2의 인쇄 문구와 필드 이름을 확인한다. |
| _format_caption-02 보류 | 다른 메시지·높이·간격·근거가 없는 제목·외부 도형 | 거짓이다. | 한 항목씩 변경하고 유사 제목과 순서를 바꾼다. |
