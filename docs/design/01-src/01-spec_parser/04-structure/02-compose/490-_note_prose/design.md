# spec_parser.structure.compose._note_prose 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._note_prose`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 오른쪽 편집 메모와 함께 인쇄된 본문의 변경 막대와 인용을 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다. 가시 쪽의 좌표와 거리는 포인트 단위다.

## 참조 계약

- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 계약을 따른다.
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 계약을 따른다.
- [../249-_revision_frame/design.md](../249-_revision_frame/design.md)에 따라 변경 표시 한 조각의 직사각형과 네 변이 정확히 대응하는지 확인한다.
- [../14-_source_sequence/design.md](../14-_source_sequence/design.md)에 따라 한 페이지 안에서 실제 원문 문자 번호의 연속성을 검사한다.
- [../320-_reference_marks/design.md](../320-_reference_marks/design.md)에 따라 인쇄된 두 참조 조각을 모두 대조한 뒤 각 표시의 외곽과 담당 원문 ID를 대응시킨다.
- [../321-_broken_reference/design.md](../321-_broken_reference/design.md)에 따라 NVMe 본문 두 줄의 끝과 시작에서 줄바꿈으로 끊긴 그림 참조 후보를 찾는다.
- [../261-_bar_text/design.md](../261-_bar_text/design.md)에 따라 변경 막대의 높이에 들어가는 각 줄에 원문으로 확인한 그림 참조 표시가 있는지 확인한다.

## 사용 조건과 보장

- 사용 전 조건: 같은 원문에서 얻은 자료를 원래 순서와 좌표로 전달한다.
- 정상 완료 시 보장: 한 줄이나 연속된 세 줄을 담당하는 막대와 대응하는 인용 문자 ID를 반환한다.
- 실패 시 보장: 불일치한 줄이나 표시·위치에는 빈 집합이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 근거가 부족하면 원래 자료와 지적을 유지한다.

## 호출 정의

```python
def _note_prose(
    page: LayoutPage, strokes: tuple[Edge, ...], excluded: set[str],
) -> set[str]:
    ...
```

암묵적인 수신 객체는 없다. 매개변수는 선언 순서대로 사용하며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 표 메모와 그 막대의 소속을 확인한 홀수 쪽.
- `strokes`
  - 타입: `tuple[Edge, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 서로 떨어진 세로 막대 한 개의 원래 네 획.
- `excluded`
  - 타입: `set[str]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 본문 판정에서 제외된 문자 ID.

## 반환값

- 정확한 타입: `set[str]`
- 한 줄이나 연속된 세 줄을 담당하는 막대와 대응하는 인용 문자 ID를 반환한다.
- 불일치한 줄이나 표시·위치에는 빈 집합이다.

## 상태·외부 변화

입력과 하위 객체를 변경하지 않는다. 호출별 지역 자료만 사용하고 외부에 저장하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../249-_revision_frame/design.md](../249-_revision_frame/design.md) | 변경 표시 한 조각의 직사각형과 네 변이 정확히 대응하는지 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../249-_revision_frame/design.md](../249-_revision_frame/design.md) | 변경 표시 한 조각의 직사각형과 네 변이 정확히 대응하는지 확인한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 한 페이지 안에서 실제 원문 문자 번호의 연속성을 검사한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 한 페이지 안에서 실제 원문 문자 번호의 연속성을 검사한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |
| [../320-_reference_marks/design.md](../320-_reference_marks/design.md) | 인쇄된 두 참조 조각을 모두 대조한 뒤 각 표시의 외곽과 담당 원문 ID를 대응시킨다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../320-_reference_marks/design.md](../320-_reference_marks/design.md) | 인쇄된 두 참조 조각을 모두 대조한 뒤 각 표시의 외곽과 담당 원문 ID를 대응시킨다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |
| [../321-_broken_reference/design.md](../321-_broken_reference/design.md) | NVMe 본문 두 줄의 끝과 시작에서 줄바꿈으로 끊긴 그림 참조 후보를 찾는다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../321-_broken_reference/design.md](../321-_broken_reference/design.md) | NVMe 본문 두 줄의 끝과 시작에서 줄바꿈으로 끊긴 그림 참조 후보를 찾는다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |
| [../261-_bar_text/design.md](../261-_bar_text/design.md) | 변경 막대의 높이에 들어가는 각 줄에 원문으로 확인한 그림 참조 표시가 있는지 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../261-_bar_text/design.md](../261-_bar_text/design.md) | 변경 막대의 높이에 들어가는 각 줄에 원문으로 확인한 그림 참조 표시가 있는지 확인한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |

## 상세 동작

1. 여백 메모로 인해 안쪽에 찍힌 0.72포인트 막대의 네 변과 11.52 또는 40.56포인트 높이를 확인한다. 위치·높이와 글자 크기의 허용 차이는 0.001 이내이고 계산 오차는 10억분의 1까지 포함한다.
2. 한 줄 또는 세 줄의 같은 크기와 글자 순서, 마지막 줄의 반복 인용 두 획과 문장 경계를 확인한다.
3. 세 줄이면 앞 두 줄에 나뉜 별도 인용과 세 획 및 뒤의 인용 도입부를 확인한다. 원문 각 줄과 막대가 서로 맞을 때만 참조 ID들을 반환한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| note-prose-01 정상 | 두 인용이 세 줄에 걸쳐 있고 첫 인용과 막대가 겹침 | 인용 문자 40개의 ID | 밑줄·취소선·원문 글자와 쪽을 대조한다. |
| note-prose-02 경계·실패 | 별도 인용이 없는 줄, 획 수나 글자 높이가 맞지 않음 | 빈 집합 | 같은 높이의 다른 줄과 주석이 없는 쪽을 비교한다. |
