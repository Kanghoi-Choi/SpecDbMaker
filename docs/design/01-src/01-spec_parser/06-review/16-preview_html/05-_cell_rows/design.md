# spec_parser.review.preview_html._cell_rows 설계

상위 [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.preview_html._cell_rows`
- 구현 위치: [../../../../../../../src/spec_parser/review/preview_html.py](../../../../../../../src/spec_parser/review/preview_html.py)
- 동작: 표에서 바뀐 칸만 읽기 쉬운 위치로 나타낸다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 실행 환경을 따른다. 호출할 때 필요한 값은 아래 매개변수로 받는다.

## 참조 계약

- [../design.md](../design.md) · 저장 전 변경과 근거를 비교하는 오프라인 보고서
- [../../../01-types/40-change/design.md](../../../01-types/40-change/design.md) · 전체 객체 교체와 삭제
- [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md) · 표 시작 행·열과 값·조각
- [../04-_cell_text/design.md](../04-_cell_text/design.md) · 표의 한 셀을 상태와 실제 값으로 표현한다.
- [../01-previewsection/design.md](../01-previewsection/design.md) · 서로 다른 화면에서 공유하는 표시용 표

## 사용 조건과 보장

- 사용 전 조건: 아래 매개변수에 지정한 값과 참조 계약을 따른다.
- 정상 완료 시 보장: 해당 표의 제목·열과 표시 행을 입력 순서에 맞춘다.
- 실패 시 보장: 잘못된 입력과 변환 오류를 호출자에게 전달한다. 파일을 쓰거나 내용을 전송하지 않는다.
- 호출자 책임: 결과의 일반 문자열을 표시할 때 HTML 본문과 구분한다.

## 호출 정의

```python
def _cell_rows(pairs: tuple[tuple[Change, Change], ...]) -> PreviewSection:
```

암묵적으로 전달되는 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `pairs` | `tuple[tuple[Change, Change], ...]` | 위치 또는 이름 | 요청 순서의 변경 전후 쌍 |

## 반환값

`PreviewSection` · 해당 표의 제목·열과 표시 행을 입력 순서에 맞춘다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/40-change/design.md](../../../01-types/40-change/design.md) | 전체 객체 교체와 삭제 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md) | 표 시작 행·열과 값·조각 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../04-_cell_text/design.md](../04-_cell_text/design.md) | 표의 한 셀을 상태와 실제 값으로 표현한다. | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../01-previewsection/design.md](../01-previewsection/design.md) | 서로 다른 화면에서 공유하는 표시용 표 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |

## 상세 동작

1. 양쪽 요소의 표 내용만 골라 시작 행과 열로 셀을 색인한다.
2. 각 표의 좌표 합집합을 행·열순으로 비교한다. 같은 칸은 생략하며 달라진 셀은 1부터 센 위치·표 ID와 두 설명을 넣는다.
3. 값이 같아도 조각과 매핑이 달라질 수 있으므로 세부 경로를 안내한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _cell_rows-1 표시 | 두 번째 행의 세 번째 열 | 2행 3열로 표시한다. | 0부터 센 저장 좌표와 비교한다. |
