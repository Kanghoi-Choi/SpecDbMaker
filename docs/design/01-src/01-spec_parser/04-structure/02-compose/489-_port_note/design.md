# spec_parser.structure.compose._port_note 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._port_note`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 포트 생성 표의 여백 변경선과 실제 열을 대조해 판독할 격자를 구한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다. 가시 쪽의 좌표와 거리는 포인트 단위다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 계약을 따른다.
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 계약을 따른다.
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 계약을 따른다.
- [../346-_note_reference/design.md](../346-_note_reference/design.md)에 따라 여백 메모 위치에 맞는 표 안의 두 그림 참조와 변경 표시를 대조한다.
- [../347-_note_bar/design.md](../347-_note_bar/design.md)에 따라 메모와 함께 인쇄한 오른쪽 변경 막대를 표의 원래 테두리 획과 구별한다.
- [../249-_revision_frame/design.md](../249-_revision_frame/design.md)에 따라 변경 표시 한 조각의 직사각형과 네 변이 정확히 대응하는지 확인한다.
- [../../16-base_tables/24-framed_tables/design.md](../../16-base_tables/24-framed_tables/design.md)에 따라 같은 외곽선에서 이어지는 행을 모아 안쪽 격자와 바깥 격자를 분리한다.
- [../../16-base_tables/25-framed_chars/design.md](../../16-base_tables/25-framed_chars/design.md)에 따라 표제와 인쇄 본체의 수평 원문과 쪽 내 문자 ID 순서를 대조한다.
- [../../16-base_tables/26-framed_values/design.md](../../16-base_tables/26-framed_values/design.md)에 따라 안쪽 원문까지 포함해 각 격자의 행·열 순서로 칸별 문자열을 대조한다.

## 사용 조건과 보장

- 사용 전 조건: 같은 원문에서 얻은 자료를 원래 순서와 좌표로 전달한다.
- 정상 완료 시 보장: 인쇄된 표의 위치와 행 우선 12칸, 변경 막대의 획 번호와 메모별 막대 위치를 반환한다.
- 실패 시 보장: 원문 순서, 인용과 막대 또는 격자 대응에 실패하면 None이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 근거가 부족하면 원래 자료와 지적을 유지한다.

## 호출 정의

```python
def _port_note(
    page: LayoutPage, candidate: TableCandidate, notes: dict[str, tuple[Box, ...]], blocked: set[str],
) -> tuple[Box, tuple[Box, ...], set[int], dict[str, Box]] | None:
    ...
```

암묵적인 수신 객체는 없다. 매개변수는 선언 순서대로 사용하며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 여백 메모의 선만 분리한 원문 쪽.
- `candidate`
  - 타입: `TableCandidate`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 13칸의 본체 검출 후보.
- `notes`
  - 타입: `dict[str, tuple[Box, ...]]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 잘림과 연결선의 근거가 확인된 메모.
- `blocked`
  - 타입: `set[str]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 머리·꼬리와 절 등에 속해 제외하는 문자 ID.

## 반환값

- 정확한 타입: `tuple[Box, tuple[Box, ...], set[int], dict[str, Box]] | None`
- 인쇄된 표의 위치와 행 우선 12칸, 변경 막대의 획 번호와 메모별 막대 위치를 반환한다.
- 원문 순서, 인용과 막대 또는 격자 대응에 실패하면 None이다.

## 상태·외부 변화

입력과 하위 객체를 변경하지 않는다. 호출별 지역 자료만 사용하고 외부에 저장하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../346-_note_reference/design.md](../346-_note_reference/design.md) | 여백 메모 위치에 맞는 표 안의 두 그림 참조와 변경 표시를 대조한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../346-_note_reference/design.md](../346-_note_reference/design.md) | 여백 메모 위치에 맞는 표 안의 두 그림 참조와 변경 표시를 대조한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |
| [../347-_note_bar/design.md](../347-_note_bar/design.md) | 메모와 함께 인쇄한 오른쪽 변경 막대를 표의 원래 테두리 획과 구별한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../347-_note_bar/design.md](../347-_note_bar/design.md) | 메모와 함께 인쇄한 오른쪽 변경 막대를 표의 원래 테두리 획과 구별한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |
| [../249-_revision_frame/design.md](../249-_revision_frame/design.md) | 변경 표시 한 조각의 직사각형과 네 변이 정확히 대응하는지 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../249-_revision_frame/design.md](../249-_revision_frame/design.md) | 변경 표시 한 조각의 직사각형과 네 변이 정확히 대응하는지 확인한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |
| [../../16-base_tables/24-framed_tables/design.md](../../16-base_tables/24-framed_tables/design.md) | 같은 외곽선에서 이어지는 행을 모아 안쪽 격자와 바깥 격자를 분리한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../16-base_tables/24-framed_tables/design.md](../../16-base_tables/24-framed_tables/design.md) | 같은 외곽선에서 이어지는 행을 모아 안쪽 격자와 바깥 격자를 분리한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../16-base_tables/25-framed_chars/design.md](../../16-base_tables/25-framed_chars/design.md) | 표제와 인쇄 본체의 수평 원문과 쪽 내 문자 ID 순서를 대조한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../16-base_tables/25-framed_chars/design.md](../../16-base_tables/25-framed_chars/design.md) | 표제와 인쇄 본체의 수평 원문과 쪽 내 문자 ID 순서를 대조한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../16-base_tables/26-framed_values/design.md](../../16-base_tables/26-framed_values/design.md) | 안쪽 원문까지 포함해 각 격자의 행·열 순서로 칸별 문자열을 대조한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../16-base_tables/26-framed_values/design.md](../../16-base_tables/26-framed_values/design.md) | 안쪽 원문까지 포함해 각 격자의 행·열 순서로 칸별 문자열을 대조한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 원문 후보와 메모가 하나씩 맞으면 표제와 변경 표시 두 벌, 메모에서 출발한 막대의 네 획을 확인한다.
2. 막대만 뺀 격자에서 포트 데이터의 바이트 번호와 소속, 설명 열에서 두 인용의 위치·문자 ID와 끝 마침표를 대조한다.
3. 259:258 설명을 막대 중심에서 나눈 범위와 기존 13칸의 모든 경계가 1.2포인트 이내에 맞고 공백을 포함한 모든 본문 글자의 위·아래를 대조해 오른쪽 조각에 겹치거나 닿는 문자가 없을 때만 두 열과 원래 막대 위치를 반환한다. 표제 아래 간격은 7 초과 9 미만이며 경계와 10억분의 1 이내인 값은 경계로 본다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| port-note-01 정상 | 포트 ID 행 오른쪽에 막대 너비만큼 분할된 빈칸 | 6행 2열과 막대 근거 | 앞뒤 필드와 문자의 소속을 확인한다. |
| port-note-02 경계·실패 | 실제 오른쪽 열에 글자가 있거나 참조 획이나 주석이 어긋남 | None | 끝 마침표와 공백의 윗변이 행의 윗선과 같거나 조금 위인 경우를 포함해 겹침과 접촉, 막대·인용·인쇄선을 바꾼다. |
