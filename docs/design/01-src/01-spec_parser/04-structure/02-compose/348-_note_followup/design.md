# spec_parser.structure.compose._note_followup 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._note_followup`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 메모의 변경 막대가 표를 벗어나면 바로 다음 문장에 인쇄된 참조까지 대조한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 한 페이지의 배치 분석 결과
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 가시 페이지 위치의 네 좌표
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 추출한 문자
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 배치 분석의 줄
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 출력과 연결하는 원문 조각
- [../14-_source_sequence/design.md](../14-_source_sequence/design.md)의 한 페이지 안에서 실제 원문 문자 번호의 연속성을 검사한다.
- [../320-_reference_marks/design.md](../320-_reference_marks/design.md)의 인쇄된 두 참조 조각을 모두 대조한 뒤 각 표시의 외곽과 담당 원문 ID를 대응시킨다.

## 사용 조건과 보장

- 사용 전 조건: 호출자가 NVMe Base의 여백 메모와 잘림 근거를 확인한다. 표 안의 반복 참조와 막대를 비교한 후에 사용한다.
- 정상 완료 시 보장: 딱 두 줄이 같은 인용으로 이어지고 막대 끝과 맞으면 참이다.
- 실패 시 보장: 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _note_followup(page: LayoutPage, reference: tuple[Char, ...], bar: Box, blocked: set[str]) -> bool:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 여백 메모의 테두리·연결선·화살촉만 분리한 쪽
- `reference`
  - 타입: `tuple[Char, ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 표 끝에 인쇄한 반복 참조
- `bar`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 확인한 변경 막대
- `blocked`
  - 타입: `set[str]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 제외 문자와 절 제목의 ID

## 반환값

- 정확한 타입: `bool`
- 딱 두 줄이 같은 인용으로 이어지고 막대 끝과 맞으면 참이다.
- 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage` 한 페이지의 배치 분석 결과 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 가시 페이지 위치의 네 좌표 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 추출한 문자 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 배치 분석의 줄 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 출력과 연결하는 원문 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 한 페이지 안에서 실제 원문 문자 번호의 연속성을 검사한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../320-_reference_marks/design.md](../320-_reference_marks/design.md) | 인쇄된 두 참조 조각을 모두 대조한 뒤 각 표시의 외곽과 담당 원문 ID를 대응시킨다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../320-_reference_marks/design.md](../320-_reference_marks/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 막대와 세로 범위가 겹치는 본문의 두 줄을 찾고 표 끝줄의 인용·마침표·공백 뒤로 바로 다음 줄이 원문 번호 순서로 이어지는지 확인한다.
2. 왼쪽 72.024pt에서 시작한 9.96pt 문장이 막대 끝보다 0.068pt 위에서 끝나는지 0.001pt 오차로 비교한다. 번호·원문·방향·제외 문자를 확인한다.
3. 문장 끝의 괄호 속 refer to 다음에 같은 인용이 한 번 반복되며 그 위의 두 변경 표시도 모두 확인되어야 한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _note_followup-01 next | 같은 인용으로 끝나는 바로 다음 문장과 같은 막대 | 참 | 원문 순번과 글자 및 획을 비교한다. |
| _note_followup-02 hold | 중간 줄, 다른 참조, 제외 문자 또는 다른 끝 위치 | 거짓 | 각 조건을 하나씩 교체한다. |
