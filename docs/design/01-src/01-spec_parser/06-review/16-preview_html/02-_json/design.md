# spec_parser.review.preview_html._json 설계

상위 [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.preview_html._json`
- 구현 위치: [../../../../../../../src/spec_parser/review/preview_html.py](../../../../../../../src/spec_parser/review/preview_html.py)
- 동작: 필드의 실제 값과 타입을 읽을 수 있는 JSON으로 표시한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 실행 환경을 따른다. 호출할 때 필요한 값은 아래 매개변수로 받는다.

## 참조 계약

- [../design.md](../design.md) · 저장 전 변경과 근거를 비교하는 오프라인 보고서

## 사용 조건과 보장

- 사용 전 조건: 아래 매개변수에 지정한 값과 참조 계약을 따른다.
- 정상 완료 시 보장: 키 순서를 고정하고 한글을 유지한 단일 JSON 값이다.
- 실패 시 보장: 잘못된 입력과 변환 오류를 호출자에게 전달한다. 파일을 쓰거나 내용을 전송하지 않는다.
- 호출자 책임: 결과의 일반 문자열을 표시할 때 HTML 본문과 구분한다.

## 호출 정의

```python
def _json(value: object) -> str:
```

암묵적으로 전달되는 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `value` | `object` | 위치 또는 이름 | JSON으로 표현할 수 있는 기본값·배열·객체 |

## 반환값

`str` · 키 순서를 고정하고 한글을 유지한 단일 JSON 값이다.

## 상세 동작

1. ensure_ascii와 allow_nan을 끄고 sort_keys를 켜서 json.dumps로 표시한다. 빈 문자열과 null을 구분한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _json-1 표기 | 빈 문자열과 null | 서로 다른 표기 | JSON 왕복 결과를 대조한다. |
