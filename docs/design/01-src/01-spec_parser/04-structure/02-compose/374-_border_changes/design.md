# spec_parser.structure.compose._border_changes 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._border_changes`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 인쇄 밑변과 일치하는 한 줄에서만 검출 셀 밖의 밑줄과 셀 안의 취소선을 다시 찾는다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 읽은 문자와 배치
- [../../../01-types/57-textrun/design.md](../../../01-types/57-textrun/design.md)의 `TextRun` 문자 조합 결과와 원문 조각·매핑
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 쪽의 배치와 원문 후보
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 원문 조각과 문자 ID
- [../373-_printed_rule/design.md](../373-_printed_rule/design.md)의 인쇄 밑변과 검출 경계 대조
- [../325-_cell_changes/design.md](../325-_cell_changes/design.md)의 원문 글자와 획으로 기존 셀 변경 표시 판정

## 사용 조건과 보장

- 사용 전 조건: 모든 원문 자료는 한 문서에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: 검출 경계를 다시 대조해야만 찾을 수 있는 한 쌍의 위치를 순서대로 반환한다.
- 실패 시 보장: 밑변·셀·참조가 맞지 않으면 빈 튜플을 반환한다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 다른 셀과의 충돌과 여백 막대의 소속·범위를 대조한 뒤에만 기존 셀에 근거를 더한다. 원래 셀과 표의 위치를 유지한다.

## 호출 정의

```python
def _border_changes(
    chars: tuple[Char, ...], run: TextRun, cell: Box, bar: Box, page: LayoutPage,
) -> tuple[Fragment, ...]:
    ...
```

모듈 함수이므로 암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `chars`
  - 타입: `tuple[Char, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 판독한 셀의 원문 전체
- `run`
  - 타입: `TextRun`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 해당 셀의 원문 조합 결과
- `cell`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 셀의 검출 경계
- `bar`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 여백에 인쇄된 한 막대의 외곽
- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 해당 쪽의 원문과 실제 획

## 반환값

- 정확한 타입: `tuple[Fragment, ...]`
- 검출 경계를 다시 대조해야만 찾을 수 있는 한 쌍의 위치를 순서대로 반환한다.
- 밑변·셀·참조가 맞지 않으면 빈 튜플을 반환한다.

## 상태·외부 변화

입력과 그 내부 자료를 변경하지 않는다. 파일이나 네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 읽은 문자와 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/57-textrun/design.md](../../../01-types/57-textrun/design.md) | `TextRun` 문자 조합 결과와 원문 조각·매핑 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 원문 좌표 네 개로 나타낸 영역 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage` 쪽의 배치와 원문 후보 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 원문 조각과 문자 ID | 계약 확정·선언 준비 | 구현 착수 전 |
| [../373-_printed_rule/design.md](../373-_printed_rule/design.md) | 인쇄 밑변과 검출 경계 대조 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../373-_printed_rule/design.md](../373-_printed_rule/design.md) | 인쇄 밑변과 검출 경계 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../325-_cell_changes/design.md](../325-_cell_changes/design.md) | 원문 글자와 획으로 기존 셀 변경 표시 판정 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../325-_cell_changes/design.md](../325-_cell_changes/design.md) | 원문 글자와 획으로 기존 셀 변경 표시 판정 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 그림 참조가 두 번 이상이고 [../373-_printed_rule/design.md](../373-_printed_rule/design.md)에서 실제 밑변을 확인할 수 있어야 한다.
2. 바깥 표시 높이에 중심이 있는 셀의 비공백 글자가 있어야 한다. 그 중심은 모두 기존 셀 안이고 글자 아래쪽이 표시를 넘지 않아야 한다. 0.000000001포인트의 표현 오차를 허용한다.
3. [../325-_cell_changes/design.md](../325-_cell_changes/design.md)에 모든 문자와 조합 결과를 주되 밑변만 여백 표시 끝보다 0.001포인트 위까지 대조해 밑줄이 실제 선과 떨어지게 한다. 표시 높이와 겹치는 획이 정확히 두 개이고 밑줄은 검출 경계에 닿거나 지나며 취소선은 그 안쪽일 때에만 그 순서대로 반환한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| border-last | 마지막 줄 참조의 밑줄이 검출 경계와 인쇄 밑변 사이 | 한 쌍의 원문 근거 | 셀 본문·문자 번호와 실제 선의 위치를 비교한다. |
| border-guard | 기존 안쪽 획·다른 글자 소속·중복·불완전한 쌍 | 빈 튜플 | 두 줄과 여러 참조, 테두리 접촉, 잘린 글자를 대조한다. |
