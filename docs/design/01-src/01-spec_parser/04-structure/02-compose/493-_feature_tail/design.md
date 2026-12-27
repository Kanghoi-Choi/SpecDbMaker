# spec_parser.structure.compose._feature_tail 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._feature_tail`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 한 막대 안에서 Set Features의 마지막 셀과 아래쪽 독립 문단의 변경 표시를 구분한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다. 가시 쪽의 좌표와 거리는 포인트 단위다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 계약을 따른다.
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` 계약을 따른다.
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 계약을 따른다.
- [../../../01-types/57-textrun/design.md](../../../01-types/57-textrun/design.md)의 `TextRun` 계약을 따른다.
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 계약을 따른다.
- [../14-_source_sequence/design.md](../14-_source_sequence/design.md)에 따라 한 페이지 안에서 실제 원문 문자 번호의 연속성을 검사한다.
- [../261-_bar_text/design.md](../261-_bar_text/design.md)에 따라 변경 막대의 높이에 들어가는 각 줄에 원문으로 확인한 그림 참조 표시가 있는지 확인한다.
- [../374-_border_changes/design.md](../374-_border_changes/design.md)에 따라 인쇄 밑변과 일치할 때 한 줄 또는 두 줄에 있는 반복 인용의 잘린 변경 표시를 다시 찾는다.

## 사용 조건과 보장

- 사용 전 조건: 같은 원문에서 얻은 자료를 원래 순서와 좌표로 전달한다.
- 정상 완료 시 보장: 셀 마지막 줄의 근거 조각 두 개와 별도 문단에서 같은 막대에 속하는 인용 ID를 반환한다.
- 실패 시 보장: 하나라도 대조되지 않으면 빈 튜플과 빈 집합을 반환한다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 근거가 부족하면 원래 자료와 지적을 유지한다.

## 호출 정의

```python
def _feature_tail(
    page: LayoutPage, chars: tuple[Char, ...], run: TextRun, cell: Box, bar: Box, confirmed: set[str],
) -> tuple[tuple[Fragment, ...], set[str]]:
    ...
```

암묵적인 수신 객체는 없다. 매개변수는 선언 순서대로 사용하며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 표와 바로 다음 문단이 있는 원문 쪽이다.
- `chars`
  - 타입: `tuple[Char, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 마지막 설명 칸의 모든 직접 문자다.
- `run`
  - 타입: `TextRun`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 현재 칸의 조합 결과다.
- `cell`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 검출된 마지막 설명 칸의 범위다.
- `bar`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 표 안쪽과 바깥쪽에 걸친 여백 변경선이다.
- `confirmed`
  - 타입: `set[str]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 본문에서 이미 실제 변경 획에 대응한 문자 ID 모음이다.

## 반환값

- 정확한 타입: `tuple[tuple[Fragment, ...], set[str]]`
- 셀 마지막 줄의 근거 조각 두 개와 별도 문단에서 같은 막대에 속하는 인용 ID를 반환한다.
- 하나라도 대조되지 않으면 빈 튜플과 빈 집합을 반환한다.

## 상태·외부 변화

입력과 하위 객체를 변경하지 않는다. 호출별 지역 자료만 사용하고 외부에 저장하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 한 페이지 안에서 실제 원문 문자 번호의 연속성을 검사한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 한 페이지 안에서 실제 원문 문자 번호의 연속성을 검사한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |
| [../261-_bar_text/design.md](../261-_bar_text/design.md) | 변경 막대의 높이에 들어가는 각 줄에 원문으로 확인한 그림 참조 표시가 있는지 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../261-_bar_text/design.md](../261-_bar_text/design.md) | 변경 막대의 높이에 들어가는 각 줄에 원문으로 확인한 그림 참조 표시가 있는지 확인한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |
| [../374-_border_changes/design.md](../374-_border_changes/design.md) | 인쇄 밑변과 일치할 때 한 줄 또는 두 줄에 있는 반복 인용의 잘린 변경 표시를 다시 찾는다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../374-_border_changes/design.md](../374-_border_changes/design.md) | 인쇄 밑변과 일치할 때 한 줄 또는 두 줄에 있는 반복 인용의 잘린 변경 표시를 다시 찾는다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |

## 상세 동작

수치 허용 구간의 끝에서 10억분의 1 이내인 값은 끝값으로 본다.

1. UUID Index의 두 인용과 34.32포인트 막대를 대조한다. 처음 10.44포인트의 끝이 실제 셀 밑변과 일치하고 두 획이 있어야 한다.
2. 표 아래에는 Set Features 설명을 시작하는 한 줄만 있어야 한다. 두 번 인쇄한 인용을 확인하고 앞 칸에서부터 원문 ID가 한 번씩 이어져야 한다. 인쇄선 이후 실제 글자 사이를 다른 선이 가로막으면 거절한다.
3. 마지막 11.52포인트 안에서 대조한 변경 근거가 본문 인용의 원문 ID와 같을 때만 표의 변경 획과 문단의 ID를 돌려준다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| feature-tail-01 정상 | 한 셀의 UUID 인용과 아래에 새로 시작하는 기능 표 인용 | 표 안쪽의 두 획과 표 밖의 인용 20자 근거를 나누어 둔다. | 실제 밑변과 양쪽 글자 위치·차례를 확인한다. |
| feature-tail-02 경계·실패 | 아랫줄을 가로지르는 선 또는 인용 번호가 불일치하는 문단 | 빈 튜플과 빈 집합 | 문장과 닫힌 선 중 한 가지가 어긋난 예를 확인한다. |
