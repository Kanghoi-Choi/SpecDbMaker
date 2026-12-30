# spec_parser.review.preview_html._section_html 설계

상위 [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.preview_html._section_html`
- 구현 위치: [../../../../../../../src/spec_parser/review/preview_html.py](../../../../../../../src/spec_parser/review/preview_html.py)
- 동작: 표 제목과 각 셀을 실행되지 않는 HTML로 감싼다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 실행 환경을 따른다. 호출할 때 필요한 값은 아래 매개변수로 받는다.

## 참조 계약

- [../design.md](../design.md) · 저장 전 변경과 근거를 비교하는 오프라인 보고서
- [../01-previewsection/design.md](../01-previewsection/design.md) · 서로 다른 화면에서 공유하는 표시용 표

## 사용 조건과 보장

- 사용 전 조건: 아래 매개변수에 지정한 값과 참조 계약을 따른다.
- 정상 완료 시 보장: 표 하나를 포함한 details 요소다.
- 실패 시 보장: 잘못된 입력과 변환 오류를 호출자에게 전달한다. 파일을 쓰거나 내용을 전송하지 않는다.
- 호출자 책임: 결과의 일반 문자열을 표시할 때 HTML 본문과 구분한다.

## 호출 정의

```python
def _section_html(section: PreviewSection) -> str:
```

암묵적으로 전달되는 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `section` | `PreviewSection` | 위치 또는 이름 | 열 수가 맞는 공통 표시 표 |

## 반환값

`str` · 표 하나를 포함한 details 요소다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../01-previewsection/design.md](../01-previewsection/design.md) | 서로 다른 화면에서 공유하는 표시용 표 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |

## 상세 동작

1. folded가 False면 open 속성을 붙인다. 제목과 안내·열 이름을 이스케이프한다.
2. 행마다 셀을 원래 열 순서로 이스케이프한다. 좁은 화면에는 열 제목을 셀 안에도 표시한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _section_html-1 이스케이프 | 닫는 태그와 따옴표 | 표 구조가 변하지 않는다. | 구문 요소 수와 본문을 대조한다. |
