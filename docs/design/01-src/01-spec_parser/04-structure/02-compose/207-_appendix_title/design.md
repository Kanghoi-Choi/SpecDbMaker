# _appendix_title 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._appendix_title`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 두 줄에 걸친 부록 제목과 같은 쪽의 고유한 북마크가 일치할 때만 제목 근거를 확장한다.
- 호출 형태: 모듈 내부 일반 함수
- 실행 형태: 동기 일반 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 원문 줄·표·이미지·선과 쪽 크기 계약을 따른다.
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 표제와 표식의 글자·서체·크기·표시·방향과 위치 계약을 따른다.
- [../../../01-types/31-layout/design.md](../../../01-types/31-layout/design.md)의 북마크와 배치 지적 계약을 따른다.
- [../../../01-types/09-headinghint/design.md](../../../01-types/09-headinghint/design.md)의 원문 목차의 제목·번호와 쪽 계약을 따른다.
- [../../../01-types/28-hint/design.md](../../../01-types/28-hint/design.md)의 본문 및 북마크 단서 계약을 따른다.
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 제목의 원문 범위 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 유효한 배치와 확정된 제목 후보가 있다.
- 정상 완료 시 보장: 북마크가 가리키는 부록 전체의 표시와 원문 사각형을 반환하고 입력을 그대로 둔다.
- 실패 시 보장: 입력을 수정하지 않는다. 계약 위반 등 예기치 않은 예외는 호출자에게 전달한다.
- 호출자 책임: 성공한 경우에만 제목·ID·북마크 단서와 제외 영역을 함께 갱신한다.

## 호출 정의

```python
def _appendix_title(
    layout: Layout, page: LayoutPage, line: Line, number: str, title: str,
) -> tuple[Fragment, Hint] | None:
    ...
```

## 매개변수

### 필수 매개변수

- `layout`
  - 타입: `Layout`
  - 전달 방식: 위치 또는 이름
  - 의미: 문서의 전체 배치
  - 제약: 쪽과 같은 문서의 확정된 배치다.
- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미: 두 줄짜리 부록 시작 쪽
  - 제약: 원문 줄을 모두 유지한다.
- `line`
  - 타입: `Line`
  - 전달 방식: 위치 또는 이름
  - 의미: 절 번호를 확인한 원래 줄
  - 제약: 충돌하지 않는 제목 줄이다.
- `number`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름
  - 의미: 부록 번호
  - 제약: 제목 단서와 일치한 번호다.
- `title`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름
  - 의미: 번호 다음의 인쇄된 첫 줄 제목
  - 제약: 표시 문자열의 마지막 공백까지 유지한다.

## 반환값

`tuple[Fragment, Hint] | None`. 두 줄을 감싼 원문과 원래 첫 줄을 가리킨 북마크 단서다. 부족하면 None이다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | 원문 줄·표·이미지·선과 쪽 크기 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | 표제와 표식의 글자·서체·크기·표시·방향과 위치 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/31-layout/design.md](../../../01-types/31-layout/design.md) | 북마크와 배치 지적 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/09-headinghint/design.md](../../../01-types/09-headinghint/design.md) | 원문 목차의 제목·번호와 쪽 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/28-hint/design.md](../../../01-types/28-hint/design.md) | 본문 및 북마크 단서 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | 제목의 원문 범위 | 계약·선언 | 구현 착수 전 |
| [../206-_appendix_lines/design.md](../206-_appendix_lines/design.md) | 두 줄의 크기·방향·간격과 이어진 문자 근거 확인 | 계약·선언 | 호출부 작성 전 |
| [../206-_appendix_lines/design.md](../206-_appendix_lines/design.md) | 두 줄의 크기·방향·간격과 이어진 문자 근거 확인 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |

## 상세 동작

1. 표 판독 오류나 쪽 실패가 없어야 한다. Appendix와 한 칸, ASCII 대문자 한 자의 번호와 한 칸으로 시작하는 비캡션 줄이고 제목 끝은 공백이다. 윗변·왼쪽·ID 순 처음 세 줄은 해당 줄, 첫 글자가 대문자인 영문 한 단어와 선택적인 끝 공백, 공백 아닌 본문이다.
2. 전체 북마크에서 해당 번호가 한 번만 있고 같은 쪽이며 앞뒤 공백을 빼고 첫 줄 번호 뒤의 제목과 둘째 줄을 그대로 이어 붙인 내용과 같아야 한다. 같은 쪽에 해당 번호 또는 두 줄에 해당하는 단서가 첫 줄의 본문 단서 한 개여야 한다.
3. 인쇄 두 줄의 근거가 확정되면 해당 범위와 북마크 전체 제목·번호 및 원래 첫 줄 ID의 outline 단서를 돌려준다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| appendix-title | 두 줄에 걸친 Appendix A와 같은 제목의 북마크 | 한 제목과 북마크 단서 | MI 9판의 같은 부록 첫 문단과 인쇄 두 줄을 대조한다. |
| appendix-no | 번호 없는 제목·중복 번호·아래쪽 캡션·다른 제목 | None | 텍스트, 원문 글자 순서와 쪽을 바꾸고 같은 쪽의 다른 단서를 넣어 비교한다. |
