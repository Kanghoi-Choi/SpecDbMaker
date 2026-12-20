# spec_parser.structure.compose._capability_break 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._capability_break`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 두 줄만 나온 기능 응답 표의 다음 쪽 반복 머리와 코드 행을 원문에서 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 한 페이지의 배치 분석 결과
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 배치 분석의 줄
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 출력과 연결하는 원문 조각
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 가시 페이지 위치의 네 좌표
- [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md)의 `ImageBox` 픽셀을 담지 않는 이미지 위치
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 해석 전의 표·셀 후보
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선·도형의 선 조각
- [../301-_spdm_columns/design.md](../301-_spdm_columns/design.md)의 SPDM 표제 직후 또는 쪽 첫 글자부터 인쇄된 열 순서로 대조하여 연속된 첫 행들을 반환한다.

## 사용 조건과 보장

- 사용 전 조건: 첫 쪽의 확정된 표제와 머리·버전 행이 앞선 근거와 일치한다.
- 정상 완료 시 보장: 다음 쪽에 인쇄된 머리와 첫 자료 행을 칸 순서로 반환한다.
- 실패 시 보장: 일치하지 않으면 빈 튜플이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _capability_break(
    page: LayoutPage, following: LayoutPage, box: Box, cells: tuple[Box, ...],
) -> tuple[tuple[str, ...], ...]:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 표제와 행 번호가 있는 쪽
- `following`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 표·범위 판정에 실패하지 않은 다음 쪽
- `box`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 표 외곽
- `cells`
  - 타입: `tuple[Box, ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 표 안쪽 코드 배경 등을 구분한 뒤 확정된 실제 칸

## 반환값

- 정확한 타입: `tuple[tuple[str, ...], ...]`
- 다음 쪽에 인쇄된 머리와 첫 자료 행을 칸 순서로 반환한다.
- 일치하지 않으면 빈 튜플이다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage` 한 페이지의 배치 분석 결과 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 배치 분석의 줄 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 출력과 연결하는 원문 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 가시 페이지 위치의 네 좌표 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md) | `ImageBox` 픽셀을 담지 않는 이미지 위치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md) | `TableCandidate` 해석 전의 표·셀 후보 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge` 선·도형의 선 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../301-_spdm_columns/design.md](../301-_spdm_columns/design.md) | SPDM 표제 직후 또는 쪽 첫 글자부터 인쇄된 열 순서로 대조하여 연속된 첫 행들을 반환한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../301-_spdm_columns/design.md](../301-_spdm_columns/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 다음 쪽은 바로 이어진 정상 612×792pt이고 인쇄 번호가 물리 번호와 같다. 윗변이 91.125pt인 후보가 하나다. 첫 쪽 표는 8칸으로 아래가 높이 80% 이후다. 아래에 본문 줄·여백 번호가 없으며 표 아래 0.5pt 뒤부터 715pt 전까지 표·이미지·선이 없다.
2. 다음 쪽 후보는 누락 없는 40칸이다. 두 쪽 머리는 각각 네 열이고 높이가 32.25pt이며 같은 위치의 좌우 경계 오차는 1pt 이내다. 특정 위치·높이의 허용차는 0.01pt다. 이들 오차 경계에 반올림 1e-9pt를 허용한다.
3. 다음 표 위에 비공백 줄이 없고 70pt 뒤부터 표 위 0.5pt 전까지 표·이미지·선이 없다. 표제를 None으로 두고 원문 칸에서 처음 두 행을 구한다. 머리와 코드 내용 비교는 호출자가 맡는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _capability_break-01 정상 | 첫 쪽에 8칸, 이어지는 후보가 반복 머리 포함 40칸 | 다음 쪽 첫 두 행의 원문이다. | 1.2.0 47~48쪽 연속된 표 머리와 코드 위치를 비교한다. |
| _capability_break-02 보류 | 후속 표가 여럿·판독 실패·열 차이·코드 앞의 다른 객체 | 빈 튜플이다. | 위치·쪽 번호·방해 선과 다른 줄을 추가한다. |
