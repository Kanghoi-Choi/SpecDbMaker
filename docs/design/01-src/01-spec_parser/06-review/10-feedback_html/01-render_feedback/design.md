# spec_parser.review.feedback_html.render_feedback 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.feedback_html.render_feedback`
- 구현 위치: [../../../../../../../src/spec_parser/review/feedback_html.py](../../../../../../../src/spec_parser/review/feedback_html.py)
- 동작: 검수 답변의 집계와 출처를 브라우저에서 오프라인으로 읽을 단일 HTML 문자열로 만든다.
- 호출 형태: 모듈의 일반 함수
- 실행 형태: 동기 호출

## 참조 계약

- [../design.md](../design.md)의 ‘표시 데이터’와 ‘문서 조립’의 치환 순서를 따른다.
- [../../09-feedback_report/03-feedbackreport/design.md](../../09-feedback_report/03-feedbackreport/design.md)의 대상·관계·수치와 모든 파일을 읽는다.
- [../../11-feedback_view/design.md](../../11-feedback_view/design.md)의 고정된 템플릿 표식과 블록 구조를 사용한다.
- [../04-_payload/design.md](../04-_payload/design.md)의 표시할 자료를 JSON 블록 내용으로 만든다.
- [../05-_integrity/design.md](../05-_integrity/design.md)의 고정 코드와 서식 지문을 계산한다.

## 사용 조건과 보장

- 사용 전 조건: 패키지에 고정된 표시 틀이 있고 한 번의 집계를 마쳤다.
- 정상 완료 시 보장: 영구 상태 변경 없이 한국어 HTML 문자열 하나를 만든다.
- 실패 시 보장: 틀을 읽는 `OSError`, UTF-8 해석 오류, 표식·블록의 `ValueError`와 데이터 표현 오류를 전파한다. 쓰기 작업은 없다.
- 호출자 책임: 필요하면 UTF-8 새 파일로 저장해 열고 메모가 포함된 보고서를 로컬에서 관리한다.

## 호출 정의

```python
def render_feedback(report: FeedbackReport, notes: tuple[str, ...] = ()) -> str:
```

암묵적인 수신 객체가 없다. 각 인자는 위치 또는 이름으로 전달하며 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미 | 제약 |
| --- | --- | --- | --- | --- |
| `report` | `FeedbackReport` | 위치 또는 이름 | 집계를 마친 전체 보고서 | 빈 결과와 파일 오류도 포함할 수 있다. |

### 기본값이 있는 매개변수

| 이름 | 타입 | 전달 방식 | 의미 | 제약 |
| --- | --- | --- | --- | --- |
| `notes` | `tuple[str, ...]` | 위치 또는 이름 | 자료 제공자가 남긴 안내 | 기본값은 `()`이다. 생략하면 별도 안내 없이 표시한다. `None`은 허용하지 않는다. |

## 반환값

`str`을 반환한다. 자료 블록과 동작 코드가 포함된 단일 HTML 문서다.

## 상태·외부 변화

`importlib.resources.files`로 `spec_parser.review` 안의 `feedback_view.html`만 읽어 닫는다. 임의 입력 경로를 템플릿으로 사용하지 않는다.

## 외부 형식

[../design.md](../design.md)의 치환 표식과 표시 데이터 형식을 사용한다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../design.md](../design.md) | ‘표시 데이터’와 ‘문서 조립’의 치환 순서를 따른다. | 공통 계약과 필요한 상수 확정 | 함수 구현 전 |
| [../../09-feedback_report/03-feedbackreport/design.md](../../09-feedback_report/03-feedbackreport/design.md) | 대상·관계·수치와 모든 파일을 읽는다. | 값 계약과 선언 준비 | 함수 구현 전 |
| [../../11-feedback_view/design.md](../../11-feedback_view/design.md) | 고정된 템플릿 표식과 블록 구조를 사용한다. | 값 계약과 선언 준비 | 함수 구현 전 |
| [../04-_payload/design.md](../04-_payload/design.md) | 표시할 자료를 JSON 블록 내용으로 만든다. | 호출 계약 확정, 연결할 때 해당 구현 검증 통과 | 호출부 구현 전, 연결 검증 전 |
| [../05-_integrity/design.md](../05-_integrity/design.md) | 고정 코드와 서식 지문을 계산한다. | 호출 계약 확정, 연결할 때 해당 구현 검증 통과 | 호출부 구현 전, 연결 검증 전 |

## 상세 동작

1. 고정 패키지의 표시 틀을 `read_text(encoding="utf-8")`로 읽는다. 세 치환 표식의 출현 횟수가 각각 한 번이 아니면 `ValueError`다.
2. 서식과 스크립트의 지문을 차례로 구해 대응 표식을 치환한다.
3. 보고서와 안내 문구의 표시 데이터를 만든다. 기본값은 빈 튜플이므로 빈 배열이 된다. 데이터 표식 하나를 이 문자열로 치환해 반환한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| F01-1 재현 | 같은 입력 두 번 및 빈 입력 | 같은 내용은 같은 문서가 된다. 빈 결과도 열 수 있다. | 바이트·JSON·화면을 비교한다. |
| F01-2 주입 방지 | 세 표식과 닫는 태그가 포함된 의견 | 직접 작성한 내용이 변형·실행되지 않는다. | 자료를 복원하고 실제 표시 문구와 대조한다. |
| F01-3 누락 | 표식 중복 및 패키지 자료 누락 | 각각 `ValueError`와 파일 오류가 전달된다. | 별도 시험 환경에서 자료 읽기를 대체한다. |
