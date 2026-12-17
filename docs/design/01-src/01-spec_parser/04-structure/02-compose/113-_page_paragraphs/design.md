# _page_paragraphs 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._page_paragraphs`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 반복 구분선과 남은 줄 폭으로 쪽 경계의 두 문단이 독립인지 확인한다.
- 호출 형태: 모듈 내부 일반 함수
- 실행 형태: 동기 일반 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 쪽 번호·크기·선·격자 및 그림 후보 계약을 따른다.
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 줄의 글자 크기·본문·방향과 위치 계약을 따른다.
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 문자의 번호·영역·방향·크기와 글꼴 계약을 따른다.
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 원문 쪽·위치와 문자 순서 계약을 따른다.
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 쪽에서의 좌표와 영역 크기 계약을 따른다.
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 선의 방향과 범위 계약을 따른다.
- [../112-_justified_block/design.md](../112-_justified_block/design.md)의 양쪽 정렬과 문단 내부의 끝 문장 대조 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 문단의 소속과 방향이 확정되었고 자동 병합하지 않은 쪽 경계다.
- 정상 완료 시 보장: 두 문단과 구분선 및 다음 단어가 들어갈 공간이 함께 맞을 때만 참이다.
- 실패 시 보장: 입력을 수정하지 않는다. 계약 위반 등 예기치 않은 예외는 호출자에게 전달한다.
- 호출자 책임: 독립성을 확인한 경계의 문단 연결 지적만 생략하며 본문과 다른 지적은 그대로 둔다.

## 호출 정의

```python
def _page_paragraphs(
    previous: LayoutPage, following: LayoutPage, before: tuple[Line, ...], after: tuple[Line, ...],
    rules: set[tuple[int, Box]],
) -> bool:
    ...
```

## 매개변수

### 필수 매개변수

- `previous`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미: 앞쪽 배치
  - 제약: 페이지 실패가 없어야 한다.
- `following`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미: 뒤쪽 배치
  - 제약: 앞쪽의 바로 다음 쪽이다.
- `before`
  - 타입: `tuple[Line, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미: 앞쪽의 마지막 문단
  - 제약: 같은 절에 속한 수평 본문의 줄들이다.
- `after`
  - 타입: `tuple[Line, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미: 뒤쪽의 첫 문단
  - 제약: 같은 절에 속한 수평 본문의 줄들이다.
- `rules`
  - 타입: `set[tuple[int, Box]]`
  - 전달 방식: 위치 또는 이름
  - 의미: 실물에서 반복이 확인된 꼬리말 구분선들
  - 제약: 쪽 번호와 구분선 원래 좌표의 쌍이다.

## 반환값

본문의 쪽 경계가 두 독립된 문단인 경우에만 참인 bool이다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | 쪽 번호·크기·선·격자 및 그림 후보 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | 줄의 글자 크기·본문·방향과 위치 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | 문자의 번호·영역·방향·크기와 글꼴 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | 원문 쪽·위치와 문자 순서 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | 쪽에서의 좌표와 영역 크기 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | 선의 방향과 범위 | 계약·선언 | 구현 착수 전 |
| [../112-_justified_block/design.md](../112-_justified_block/design.md) | 양쪽 정렬과 문단 내부의 끝 문장 대조 | 계약·선언 | 구현 착수 전 |
| [../112-_justified_block/design.md](../112-_justified_block/design.md) | 호출 결과 대조 | 구현 완료·개별 검증 통과 | 연결 검증 전 |

## 상세 동작

1. 앞뒤 문단과 같은 크기의 연속된 두 쪽이어야 한다. 원문 쪽과 줄의 번호가 맞고 인쇄 번호는 1~6자리 자연수로 이어져야 한다. 같은 좌표의 반복 구분선이 한 쌍 있어야 한다.
2. 앞 문단 마지막 줄과 구분선 사이가 양수이며 마지막 줄 글자 크기의 4배 이하여야 한다. 뒤 문단은 쪽 높이의 7~12%에서 시작해야 한다. 양 문단이 정렬과 본문 끝 조건에 맞고 경계에서 왼쪽 위치 차이는 0.5포인트 이내다.
3. 뒤 첫 줄의 첫 원문 공백까지 폭에 글자 크기의 2배를 더해도 앞 문단의 마지막 줄에 들어가야 한다. 경계에 실수 오차 10⁻⁹포인트를 적용한다.
4. 남은 폭과 겹치는 다른 비공백 글자가 있거나 선·이미지·표 후보가 닿으면 독립성을 단정하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| room | 독립된 두 문단, 실제로 이어지는 문장, 폭이 부족하거나 가려진 경우 | 끝 문장이 확인되고 충분한 자리가 남은 경우만 참이다. | Base 93→94쪽 등 양쪽 원문과 다른 규격의 쪽 경계에서 지적·본문·그림·표를 대조한다. |
