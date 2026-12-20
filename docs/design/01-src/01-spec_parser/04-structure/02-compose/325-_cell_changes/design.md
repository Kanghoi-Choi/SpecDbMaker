# spec_parser.structure.compose._cell_changes 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._cell_changes`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 판독한 셀에 찍힌 반복 참조의 변경 표시를 원문 획별로 보존한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 추출한 문자
- [../../../01-types/57-textrun/design.md](../../../01-types/57-textrun/design.md)의 `TextRun` 공통 줄 연결이 생성하는 문자열·원문 조각·매핑
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 가시 페이지 위치의 네 좌표
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 한 페이지의 배치 분석 결과
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 출력과 연결하는 원문 조각
- [../320-_reference_marks/design.md](../320-_reference_marks/design.md)의 한두 줄에 걸친 두 표기의 변경 획과 원문 범위를 확인한다.
- [../324-_cell_reference/design.md](../324-_cell_reference/design.md)의 셀의 반복 참조 끝과 위에 찍힌 숫자를 원문 위치로 구분한다.

## 사용 조건과 보장

- 사용 전 조건: 방향과 소속 셀이 결정된 전체 원문과 조합 결과를 준다.
- 정상 완료 시 보장: 같은 셀 안에서 일치한 변경 표시의 외곽만 순서대로 빈 evidence 조각으로 반환한다.
- 실패 시 보장: 대응하는 표시가 없으면 빈 튜플을 반환한다. 예상하지 못한 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _cell_changes(
    chars: tuple[Char, ...], run: TextRun, box: Box, page: LayoutPage,
) -> tuple[Fragment, ...]:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `chars`
  - 타입: `tuple[Char, ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 판독 셀에 배정한 전체 문자
- `run`
  - 타입: `TextRun`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 셀의 조합 결과
- `box`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 현재 셀 외곽
- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 표와 실제 획이 있는 쪽

## 반환값

- 정확한 타입: `tuple[Fragment, ...]`
- 같은 셀 안에서 일치한 변경 표시의 외곽만 순서대로 빈 evidence 조각으로 반환한다.
- 대응하는 표시가 없으면 빈 튜플을 반환한다. 예상하지 못한 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 추출한 문자 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/57-textrun/design.md](../../../01-types/57-textrun/design.md) | `TextRun` 공통 줄 연결이 생성하는 문자열·원문 조각·매핑 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 가시 페이지 위치의 네 좌표 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage` 한 페이지의 배치 분석 결과 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 출력과 연결하는 원문 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../320-_reference_marks/design.md](../320-_reference_marks/design.md) | 한두 줄에 걸친 두 표기의 변경 획과 원문 범위를 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../320-_reference_marks/design.md](../320-_reference_marks/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../324-_cell_reference/design.md](../324-_cell_reference/design.md) | 셀의 반복 참조 끝과 위에 찍힌 숫자를 원문 위치로 구분한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../324-_cell_reference/design.md](../324-_cell_reference/design.md) | 반복 참조의 앞뒤 문자와 각주 번호를 확인한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 추출 성공, Figure와 공백이 두 번 이상인 셀 본문, 같은 쪽의 수평 본문 조각을 확인한다. 원문자별 한 글자와 조각의 문자 ID가 각 한 번이고 글자도 일치해야 한다.
2. ID 길이와 ID 순으로 정렬한 원문에서 Figure, 한 칸, 0으로 시작하지 않는 십진수 1~5자리를 연이어 두 번 인쇄한 범위를 순서대로 찾는다. _cell_reference로 양끝을 판정한다.
3. _reference_marks에서 각 참조의 모든 글자와 실제 획을 대조한다. 판독 셀의 쪽과 다르거나 표시 하나라도 해당 셀 경계에 닿거나 벗어나거나 이미 사용한 위치일 때 그 쌍만 보류한다.
4. 확인한 외곽마다 같은 쪽의 문자와 방향 없는 evidence 조각을 반환한다. 셀의 본문과 기존 원문 조각·매핑은 바꾸지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _cell_changes-01 changes | 한 줄·두 줄·여러 참조가 있는 셀 | 각 글자와 매핑을 유지하며 원래 도형을 근거로 추가한다. | 기존 셀과 위치·글자·조각·매핑 비교 |
| _cell_changes-02 reject | 같은 높이의 추가 숫자, 경계 획·잘린 셀·뒤섞인 다른 쪽 | 불완전한 쌍을 보류한다. | 원문 순번, 외곽, 선의 누락과 중복을 대조한다. |
