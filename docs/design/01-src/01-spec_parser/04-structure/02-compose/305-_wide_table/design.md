# spec_parser.structure.compose._wide_table 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._wide_table`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: SPDM 무번호 제목과 표 사이의 간격·간섭 및 첫 행의 실제 높이를 확인한다.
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
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선·도형의 선 조각
- [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md)의 `ImageBox` 픽셀을 담지 않는 이미지 위치
- [../300-_spdm_label/design.md](../300-_spdm_label/design.md)의 SPDM 무번호 표제와 직전 여백 번호의 서체·인쇄 간격·문자 순번을 대조한다.

## 사용 조건과 보장

- 사용 전 조건: 확정된 표 외곽과 실제 칸, 쪽 및 표제를 주며 인쇄된 제목과 칸의 내용은 호출자가 별도 확인한다.
- 정상 완료 시 보장: 행 번호와 서식, 간격, 첫 행 높이 및 간섭 검사를 통과하면 참이다.
- 실패 시 보장: 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _wide_table(page: LayoutPage, label: Line, box: Box, cells: tuple[Box, ...]) -> bool:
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
- 행 번호와 서식, 간격, 첫 행 높이 및 간섭 검사를 통과하면 참이다.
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
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge` 선·도형의 선 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md) | `ImageBox` 픽셀을 담지 않는 이미지 위치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../300-_spdm_label/design.md](../300-_spdm_label/design.md) | SPDM 무번호 표제와 직전 여백 번호의 서체·인쇄 간격·문자 순번을 대조한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../300-_spdm_label/design.md](../300-_spdm_label/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 표제에 무번호 제목 서식과 앞 번호 대조를 적용한다. 인쇄 쪽 번호는 물리 번호와 같고 612×792pt이며 실제 간격은 14.634pt다. 길이 허용차는 0.01pt에 반올림 오차 1e-9pt를 더한다.
2. 같은 외곽 후보가 하나다. 표제 왼쪽부터 표 오른쪽까지 표제 윗변에서 표 위 0.5pt 앞까지 표·이미지·선이 닿으면 보류한다.
3. 첫 행은 두 열부터 다섯 열이며 머리 높이는 모두 같은 21pt, 32.25pt 또는 43.5pt다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _wide_table-01 정상 | 2~5열과 머리 높이 세 종류 | 참이다. | 동일 판본의 여러 머리 높이와 행 번호를 확인한다. |
| _wide_table-02 보류 | 큰 간격·실패한 쪽·표나 그림 충돌·열 머리 비정렬 | 거짓이다. | 간격과 표 외곽, 추가 선·후보를 바꾼다. |
