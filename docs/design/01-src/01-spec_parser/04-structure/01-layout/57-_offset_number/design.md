# _offset_number 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.layout._offset_number`
- 구현 위치: [../../../../../../../src/spec_parser/structure/layout.py](../../../../../../../src/spec_parser/structure/layout.py)
- 동작: 목록의 세 자리 숫자와 본문 서체별 간격을 대조해 추가 여백 번호 후보를 찾는다.
- 호출 형태: 모듈 내부 일반 함수
- 실행 형태: 동기 일반 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다.

## 참조 계약

- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 표시 줄과 실제 문자 계약을 따른다.
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 서체와 좌표·원문 순번 계약을 따른다.
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 조각의 쪽 번호와 원문 계약을 따른다.
- [../../../01-types/10-page/design.md](../../../01-types/10-page/design.md)의 쪽 번호·너비·상태와 선 계약을 따른다.
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 선 방향과 위치 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 기존 방식으로 확인하지 못한 수평 줄과 원문 쪽의 본문 문자 색인이 있다.
- 정상 완료 시 보장: 번호 세 자리로만 구성한 후보 한 줄 또는 None을 반환한다.
- 실패 시 보장: 입력을 수정하지 않는다. 계약 위반 등 예기치 않은 예외는 호출자에게 전달한다.
- 호출자 책임: 해당 쪽과 문서의 확정 번호와 표식의 반복을 따로 확인하고 문서 순서가 맞아야만 반영한다.

## 호출 정의

```python
def _offset_number(line: Line, page: Page, visible: dict[str, Char]) -> Line | None:
    ...
```

## 매개변수

### 필수 매개변수

- `line`
  - 타입: `Line`
  - 전달 방식: 위치 또는 이름
  - 의미: 확인할 본문 줄
  - 제약: 원래 문자와 영역을 유지한다.
- `page`
  - 타입: `Page`
  - 전달 방식: 위치 또는 이름
  - 의미: 원문 쪽
  - 제약: 후보 줄과 같은 쪽이다.
- `visible`
  - 타입: `dict[str, Char]`
  - 전달 방식: 위치 또는 이름
  - 의미: 본문에 남은 원문 문자 색인
  - 제약: 현재 쪽에서 표·이미지와 머리말·꼬리말·쪽 표시를 뺀 수평 문자만 포함한다.

## 반환값

Line 또는 None이다. 모든 조건이 맞으면 첫 세 자리로 만든 줄을 돌려준다. 불일치하거나 입력이 짧으면 None이다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | 표시 줄과 실제 문자 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | 서체와 좌표·원문 순번 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | 조각의 쪽 번호와 원문 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/10-page/design.md](../../../01-types/10-page/design.md) | 쪽 번호·너비·상태와 선 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | 선 방향과 위치 | 계약·선언 | 구현 착수 전 |
| [../../05-text/01-build_lines/design.md](../../05-text/01-build_lines/design.md) | 세 자리 숫자의 줄 생성 | 계약·선언 | 호출부 작성 전 |
| [../../05-text/01-build_lines/design.md](../../05-text/01-build_lines/design.md) | 세 자리 숫자의 줄 생성 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../10-_series_digits/design.md](../10-_series_digits/design.md) | 숫자의 순번·너비·서체 확인 | 계약·선언 | 호출부 작성 전 |
| [../10-_series_digits/design.md](../10-_series_digits/design.md) | 숫자의 순번·너비·서체 확인 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../56-_offset_marker/design.md](../56-_offset_marker/design.md) | 숫자와 같은 줄의 표식 확인 | 계약·선언 | 호출부 작성 전 |
| [../56-_offset_marker/design.md](../56-_offset_marker/design.md) | 숫자와 같은 줄의 표식 확인 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../12-_number_barrier/design.md](../12-_number_barrier/design.md) | 숫자와 글자 사이의 세로선 확인 | 계약·선언 | 호출부 작성 전 |
| [../12-_number_barrier/design.md](../12-_number_barrier/design.md) | 숫자와 글자 사이의 세로선 확인 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../58-_offset_frame/design.md](../58-_offset_frame/design.md) | 목록의 숫자 뒤에 있는 높은 코드 배경과 별도 구분선을 구별한다. | 계약·선언 | 호출부 작성 전 |
| [../58-_offset_frame/design.md](../58-_offset_frame/design.md) | 목록의 숫자 뒤에 있는 높은 코드 배경과 별도 구분선을 구별한다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |

## 상세 동작

1. 추출이 성공한 같은 쪽의 수평 줄이어야 하고 굵은 줄과 캡션은 제외한다. 왼쪽은 쪽 너비의 12~20% 이내이고 문자가 세 개 이상이며 원문이 0으로 시작하지 않는 ASCII 숫자 세 자리로 시작한다. 포함 경계에는 실수 표시 오차 10⁻⁹포인트를 허용한다.
2. 첫 세 문자가 모두 ArialMT이고 본문 색인에 있는 같은 문자여야 한다. build_lines에 쪽 번호와 세 문자를 넘겨 하나의 줄일 때만 _series_digits에 그 줄과 9.75포인트를 전달해 대조한다.
3. 첫 숫자의 원문 순번에 3을 더한 본문 색인의 문자는 영문자 한 자다. SegoeUI이면 첫 숫자와 위 좌표 차가 1.214포인트, ArialMT 또는 Arial-ItalicMT이면 0.257포인트, Consolas이면 1.674포인트다. 양의 차는 첫 숫자보다 아래다. Helvetica와 Helvetica-Oblique는 −0.271포인트, Menlo-Regular는 0.816포인트, DejaVuSansMono는 2.112포인트다. 쪽 너비의 15% 미만에서 시작하는 숫자는 Helvetica·Menlo-Regular만 허용하며 10⁻⁹포인트 이내는 경계와 같은 것으로 본다.
4. Consolas·Menlo-Regular·DejaVuSansMono는 7.65포인트이며 세 번째 숫자 끝과의 가로 간격은 24.297포인트다. 다른 글꼴은 9포인트이고 21.237포인트다. 해당 간격과 높이·크기의 허용차는 0.01포인트이며 10⁻⁹포인트의 표현 오차를 허용한다.
5. _offset_marker에 본문 줄 전체와 첫 영문자, 첫 숫자 순번 및 색인을 넘겨 대조한다. Menlo-Regular·DejaVuSansMono의 경우 _offset_frame에 세 번째 숫자와 첫 영문자 및 전체 선을 전달해 배경이 확인될 때만 반환한다. 나머지는 _number_barrier에 쪽의 각 선과 세 번째 숫자·첫 영문자 및 모든 선을 전달해 경계가 없는 경우에만 숫자 한 줄을 반환한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| offset-digits | 같은 서체와 다른 서체의 숫자·목록·본문, 열 경계와 배경 | 크기·간격·번호와 원문 순서가 맞는 세 자리만 남김 | SPDM의 서로 다른 두 열과 세로선·본문 순서·각 수치의 경계 변형을 비교한다. |
| offset-tall | 왼쪽을 당긴 목록과 고정폭 글자의 높은 배경 | 글꼴별 기준선과 여덟 획을 확인한 번호만 추출 | Helvetica·Menlo-Regular 및 SegoeUI·DejaVuSansMono의 들여쓰기와 틈에 들어간 선을 대조한다. |
| offset-raised | Menlo-Regular 앞의 두 가지 원 높이, 독립된 숫자 다음 기울임 변수 | 배경이나 변수 문맥 및 원문 간격이 맞아야 한다. | SPDM 1.1.2의 번호 269·352와 다른 하위 표식, 표 안 숫자 및 경계 간섭을 대조한다. |
