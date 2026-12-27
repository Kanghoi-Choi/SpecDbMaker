# spec_parser.structure.compose._note_reference 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._note_reference`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 여백 메모 위치에 맞는 표 안의 두 그림 참조와 변경 표시를 대조한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 한 페이지의 배치 분석 결과
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 배치 분석의 줄
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 출력과 연결하는 원문 조각
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 추출한 문자
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 가시 페이지 위치의 네 좌표
- [../324-_cell_reference/design.md](../324-_cell_reference/design.md)의 셀의 반복 참조 끝과 위에 찍힌 숫자를 원문 위치로 구분한다.
- [../320-_reference_marks/design.md](../320-_reference_marks/design.md)의 인쇄된 두 참조 조각을 모두 대조한 뒤 각 표시의 외곽과 담당 원문 ID를 대응시킨다.

## 사용 조건과 보장

- 사용 전 조건: 호출자가 NVMe Base의 여백 메모와 잘림 근거를 확인한다.
- 정상 완료 시 보장: 한 줄에서 같은 그림 번호로 인쇄된 두 참조의 실제 문자를 돌려준다.
- 실패 시 보장: 근거가 없거나 모호하면 빈 튜플이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _note_reference(page: LayoutPage, areas: tuple[Box, ...], *, port: bool = False) -> tuple[Char, ...]:
    ...
```

암묵적인 수신 객체가 없다. 필수 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 여백 메모의 테두리·연결선·화살촉만 분리한 쪽
- `areas`
  - 타입: `tuple[Box, ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 한 메모의 외곽·연결선·화살촉·여백 위치

### 선택 매개변수

- `port`
  - 타입: `bool`
  - 전달 방식: 이름 전용
  - 기본값: `False`
  - 의미·제약: 포트 생성 표에서 한 행의 길이와 일치하는 13번째 조각을 대조할 때만 참이다.

## 반환값

- 정확한 타입: `tuple[Char, ...]`
- 한 줄에서 같은 그림 번호로 인쇄된 두 참조의 실제 문자를 돌려준다.
- 근거가 없거나 모호하면 빈 튜플이다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage` 한 페이지의 배치 분석 결과 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 배치 분석의 줄 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 출력과 연결하는 원문 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 추출한 문자 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 가시 페이지 위치의 네 좌표 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../324-_cell_reference/design.md](../324-_cell_reference/design.md) | 셀의 반복 참조 끝과 위에 찍힌 숫자를 원문 위치로 구분한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../324-_cell_reference/design.md](../324-_cell_reference/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../320-_reference_marks/design.md](../320-_reference_marks/design.md) | 인쇄된 두 참조 조각을 모두 대조한 뒤 각 표시의 외곽과 담당 원문 ID를 대응시킨다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../320-_reference_marks/design.md](../320-_reference_marks/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 회전 없는 캡션 이외의 줄에서 똑같은 Figure 참조가 공백 없이 반복된 구간을 찾는다. 셀 인용 경계, 쪽 번호, 원문과 추출 글자 및 ID를 대조한다.
2. 9pt 인용의 왼쪽은 연결선 시작보다 0.12pt 오른쪽, 위는 메모보다 1.29pt 아래에 있어야 한다. 화살촉 아래와 인용 아래의 연결선 높이 차가 각각 0.06pt와 0.03 또는 0.15pt인지 0.01pt 오차로 비교한다.
   - 포트 생성 표의 한 행을 채우는 10.44포인트 막대의 경우에는 인용의 첫 글자가 수평선 시작과 같은 위치여야 한다.
3. 원문 순서와 인쇄 위치에 맞는 밑줄·취소선 두 개를 모두 찾아야 한다. 전체 쪽에서 이렇게 확인된 인용이 하나여야 한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _note_reference-01 match | 여백 메모가 가리키는 9pt 반복 참조 | 두 표기의 모든 문자 | 인용 경계·위치·두 묶음의 획을 비교한다. |
| _note_reference-02 hold | 불일치하는 참조·ID, 화살촉 이동, 같은 위치 중복 | 빈 튜플 | 원문과 대응 위치를 각각 변경한다. |
| _note_reference-03 port | 포트 ID 설명 줄 양끝과 붙어 있는 한 행 막대와 메모 | 포트 전용 조건에서만 일치한다. | 기본 호출과 대조하고 인용 첫 글자와 메모·막대 위치를 바꿔 본다. |
