# spec_parser.structure.compose._linked_changes 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._linked_changes`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 쉼표로 이은 연속 번호의 본문 참조 두세 쌍을 한꺼번에 대조한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 배치 분석의 줄
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 추출한 문자
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 출력과 연결하는 원문 조각
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 한 페이지의 배치 분석 결과
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 가시 페이지 위치의 네 좌표
- [../14-_source_sequence/design.md](../14-_source_sequence/design.md)의 첫 그림 참조부터 마지막 참조까지 문자 순번을 대조한다.
- [../320-_reference_marks/design.md](../320-_reference_marks/design.md)의 연달아 인쇄한 각 참조의 표시 외곽을 확인한다.
- [../321-_broken_reference/design.md](../321-_broken_reference/design.md)의 줄 끝을 넘긴 반복 참조와 실제 줄 경계를 대조한다.

## 사용 조건과 보장

- 사용 전 조건: 단독 도형을 확인한 뒤 남은 표시가 있는 쪽의 원문을 준다.
- 정상 완료 시 보장: 두세 쌍의 모든 표시가 검증된 경우를 후보마다 외곽과 문자 ID 순서로 반환한다.
- 실패 시 보장: 확인된 구간이 없으면 빈 튜플이다. 예상하지 못한 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _linked_changes(
    rows: tuple[Line, ...], page: LayoutPage, excluded: set[str],
) -> tuple[tuple[tuple[Box, set[str]], ...], ...]:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `rows`
  - 타입: `tuple[Line, ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 위치순으로 이웃한 한 줄 또는 두 줄
- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 전체 획이 있는 해당 쪽
- `excluded`
  - 타입: `set[str]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 본문에서 제외한 문자 ID

## 반환값

- 정확한 타입: `tuple[tuple[tuple[Box, set[str]], ...], ...]`
- 두세 쌍의 모든 표시가 검증된 경우를 후보마다 외곽과 문자 ID 순서로 반환한다.
- 확인된 구간이 없으면 빈 튜플이다. 예상하지 못한 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 배치 분석의 줄 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 추출한 문자 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 출력과 연결하는 원문 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage` 한 페이지의 배치 분석 결과 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 가시 페이지 위치의 네 좌표 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 첫 그림 참조부터 마지막 참조까지 문자 순번을 대조한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../320-_reference_marks/design.md](../320-_reference_marks/design.md) | 연달아 인쇄한 각 참조의 표시 외곽을 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../320-_reference_marks/design.md](../320-_reference_marks/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../321-_broken_reference/design.md](../321-_broken_reference/design.md) | 줄 끝을 넘긴 반복 참조와 실제 줄 경계를 대조한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../321-_broken_reference/design.md](../321-_broken_reference/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 정상 판독한 폭 612pt 쪽에서 9.96pt의 수평 본문을 읽는다. 반올림 여유 1e-9pt를 포함해 크기 오차 0.001pt를 허용한다. 굵은 줄·캡션·제외 ID가 없고 원래 위치와 문자 원문·ID가 일치해야 한다. 두 줄이면 _broken_reference로 나뉜 실제 인용을 찾는다.
2. 공백 뒤 또는 처음에서 Figure와 한 칸, 첫 자리가 0이 아닌 십진수 1~5자리를 연달아 두 번 인쇄하고 쉼표·공백·마침표·닫는 괄호가 뒤따르는 구간을 찾는다. 그중 쉼표와 한 칸으로 구분한 연속 번호 두 개 또는 세 개를 본다.
3. 두 줄이면 나뉜 인용이 해당 구간에 있어야 한다. _source_sequence로 쉼표를 포함한 원문 순번을 확인하고 첫 문자의 ID에 적힌 쪽 번호도 해당 쪽과 같아야 한다. _reference_marks로 모든 참조의 표시가 확인될 때만 후보에 넣는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _linked_changes-01 series | 한 줄과 두 줄, 연속 번호 둘 또는 셋 | 각각의 모든 표시와 원문 ID | 인쇄 번호·반복·쉼표·공백·순번 변화 대조 |
| _linked_changes-02 missing | 일부 획 손실, 다른 줄이 끼거나 회전 | 해당 묶음 보류 | 유효한 다른 구간에 영향이 없는지 확인 |
