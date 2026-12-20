# spec_parser.structure.compose._noted_grid 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._noted_grid`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 여백 메모를 확인한 비트 표에서 변경 막대를 분리할 근거와 판독할 격자를 구한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 한 페이지의 배치 분석 결과
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 가시 페이지 위치의 네 좌표
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선·도형의 선 조각
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 추출한 문자
- [../346-_note_reference/design.md](../346-_note_reference/design.md)의 여백 메모 위치에 맞는 표 안의 두 그림 참조와 변경 표시를 대조한다.
- [../347-_note_bar/design.md](../347-_note_bar/design.md)의 메모와 함께 인쇄한 오른쪽 변경 막대를 표의 원래 테두리 획과 구별한다.
- [../348-_note_followup/design.md](../348-_note_followup/design.md)의 메모의 변경 막대가 표를 벗어나면 바로 다음 문장에 인쇄된 참조까지 대조한다.
- [../349-_noted_rows/design.md](../349-_noted_rows/design.md)의 편집 메모가 가리키는 비트 표의 번호 표제와 머리 칸·비트 행을 확인한다.
- [../350-_note_bottom/design.md](../350-_note_bottom/design.md)의 밑줄 때문에 당겨진 두 행 표의 실제 아래 경계를 두 열의 가로획으로 구한다.

## 사용 조건과 보장

- 사용 전 조건: 호출자가 NVMe Base의 여백 메모와 잘림 근거를 확인한다. 메모와 표 후보는 같은 쪽에서 얻는다.
- 정상 완료 시 보장: 판독할 외곽·셀, 분리할 획 번호와 메모별 변경 막대 위치를 묶어 돌려준다.
- 실패 시 보장: 불확실하면 None이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _noted_grid(
    page: LayoutPage, box: Box, cells: tuple[Box | None, ...], notes: dict[str, tuple[Box, ...]], blocked: set[str],
) -> tuple[Box, tuple[Box, ...], set[int], dict[str, Box]] | None:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 여백 메모의 테두리·연결선·화살촉만 분리한 쪽
- `box`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 표 후보 외곽
- `cells`
  - 타입: `tuple[Box | None, ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 실제 추출 순서의 셀 후보
- `notes`
  - 타입: `dict[str, tuple[Box, ...]]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 실제 위에서 아래 순서의 메모 줄 ID와 네 위치
- `blocked`
  - 타입: `set[str]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 절 제목·제외 글자의 ID

## 반환값

- 정확한 타입: `tuple[Box, tuple[Box, ...], set[int], dict[str, Box]] | None`
- 판독할 외곽·셀, 분리할 획 번호와 메모별 변경 막대 위치를 묶어 돌려준다.
- 불확실하면 None이다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage` 한 페이지의 배치 분석 결과 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 가시 페이지 위치의 네 좌표 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge` 선·도형의 선 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 추출한 문자 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../346-_note_reference/design.md](../346-_note_reference/design.md) | 여백 메모 위치에 맞는 표 안의 두 그림 참조와 변경 표시를 대조한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../346-_note_reference/design.md](../346-_note_reference/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../347-_note_bar/design.md](../347-_note_bar/design.md) | 메모와 함께 인쇄한 오른쪽 변경 막대를 표의 원래 테두리 획과 구별한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../347-_note_bar/design.md](../347-_note_bar/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../348-_note_followup/design.md](../348-_note_followup/design.md) | 메모의 변경 막대가 표를 벗어나면 바로 다음 문장에 인쇄된 참조까지 대조한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../348-_note_followup/design.md](../348-_note_followup/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../349-_noted_rows/design.md](../349-_noted_rows/design.md) | 편집 메모가 가리키는 비트 표의 번호 표제와 머리 칸·비트 행을 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../349-_noted_rows/design.md](../349-_noted_rows/design.md) | 원래 표 전체 및 머리 칸의 표시 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../350-_note_bottom/design.md](../350-_note_bottom/design.md) | 밑줄 때문에 당겨진 두 행 표의 실제 아래 경계를 두 열의 가로획으로 구한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../350-_note_bottom/design.md](../350-_note_bottom/design.md) | 두 열의 가로 경계 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 두 행 표의 본문 한 행 또는 다섯 행 표의 02와 01 행에 위에서부터 대응하는 메모만 허용한다. 모두 해당 설명 셀 안에 반복 참조와 변경 표시가 있고 다른 메모와 막대를 공유하지 않아야 한다.
2. 한 개면 실제 아래 테두리를 찾고 바로 다음 문장까지 맞는지 확인한다. 두 본문 칸과 표 외곽의 아래쪽만 인쇄 테두리 중심으로 옮긴다. 막대는 그보다 23.76pt 아래에서 끝나야 한다.
3. 두 개면 각 막대가 지정한 설명 칸 높이 안에 있어야 한다. 마지막 빈 후보의 왼쪽과 위·오른쪽·아래가 각각 두 번째 막대의 중심, 셀의 윗변·오른쪽, 막대 끝 1.53pt 위와 0.001pt 오차 내에서 맞아야 한다. 글자 하나도 걸치지 않을 때만 마지막 후보를 뺀다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _noted_grid-01 notes | 한 메모와 이어지는 문장, 두 메모와 겹치는 빈 셀 | 네 칸 또는 열 칸의 판독용 격자와 막대별 위치 | 셀 외곽·원문·순서와 증거를 대조한다. |
| _noted_grid-02 hold | 대응하지 않는 메모·막대·다음 문장·빈 칸, 다른 획·문자 | None | 부분 일치와 조건별 손상을 주어 원래 판독을 유지하는지 확인한다. |
