# spec_parser.review.feedback_html._payload 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.feedback_html._payload`
- 구현 위치: [../../../../../../../src/spec_parser/review/feedback_html.py](../../../../../../../src/spec_parser/review/feedback_html.py)
- 동작: 의견과 모든 출처를 JSON으로 직렬화하고 HTML 자료 블록을 닫을 수 있는 문자를 이스케이프한다.
- 호출 형태: 모듈의 일반 함수
- 실행 형태: 동기 호출

## 참조 계약

- [../design.md](../design.md)의 ‘표시 데이터’에 맞춰 보고서 값을 표현한다.
- [../../09-feedback_report/03-feedbackreport/design.md](../../09-feedback_report/03-feedbackreport/design.md)의 대상·관계·수치와 모든 파일을 읽는다.
- [../02-_json_fields/design.md](../02-_json_fields/design.md)의 기본 JSON 인코더가 만난 자료형을 변환한다.
- [../03-_file_info/design.md](../03-_file_info/design.md)의 입력 순서대로 공개할 출처 정보를 추출한다.

## 사용 조건과 보장

- 사용 전 조건: 입력의 모든 문자열은 유효한 유니코드다. 판정과 집계가 끝났다.
- 정상 완료 시 보장: 원래 문구의 공백과 줄바꿈까지 복구 가능한 자료 블록 내용을 만든다.
- 실패 시 보장: 값의 형식·순환·비유한수 등 JSON 인코더의 오류를 전달한다.
- 호출자 책임: 결과를 지정한 JSON 자료 블록에 한 번만 넣고 추가 해석하지 않는다.

## 호출 정의

```python
def _payload(report: FeedbackReport, notes: tuple[str, ...]) -> str:
```

암묵적인 수신 객체가 없다. 모든 인자는 위치 또는 이름으로 한 번씩 전달한다. 기본값과 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미 | 제약 |
| --- | --- | --- | --- | --- |
| `report` | `FeedbackReport` | 위치 또는 이름 | 집계를 마친 전체 보고서 | 빈 결과와 파일 오류도 포함할 수 있다. |
| `notes` | `tuple[str, ...]` | 위치 또는 이름 | 자료 제공자가 남긴 안내 | 빈 튜플이면 안내를 추가하지 않는다. |

## 반환값

`str`을 반환한다. UTF-8로 저장 가능한 단일 JSON 객체 문자열이다.

## 외부 형식

[../design.md](../design.md)의 ‘표시 데이터’에서 키와 순서, 이스케이프 문자를 정한다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../design.md](../design.md) | ‘표시 데이터’에 맞춰 보고서 값을 표현한다. | 공통 계약과 필요한 상수 확정 | 함수 구현 전 |
| [../../09-feedback_report/03-feedbackreport/design.md](../../09-feedback_report/03-feedbackreport/design.md) | 대상·관계·수치와 모든 파일을 읽는다. | 값 계약과 선언 준비 | 함수 구현 전 |
| [../02-_json_fields/design.md](../02-_json_fields/design.md) | 기본 JSON 인코더가 만난 자료형을 변환한다. | 호출 계약 확정, 연결할 때 해당 구현 검증 통과 | 호출부 구현 전, 연결 검증 전 |
| [../03-_file_info/design.md](../03-_file_info/design.md) | 입력 순서대로 공개할 출처 정보를 추출한다. | 호출 계약 확정, 연결할 때 해당 구현 검증 통과 | 호출부 구현 전, 연결 검증 전 |

## 상세 동작

1. 보고서의 `counts`와 파일별 공개 출처 배열, `targets`를 준비한다. 관계 사전은 키 순으로 `(종류, 판본, ID, 번호 튜플)`을 담은 배열로 바꾼다. 마지막으로 `notes`를 포함한다.
2. `json.dumps`에서 `ensure_ascii=False, allow_nan=False, separators=(",", ":"), default=_json_fields`로 한 번만 직렬화한다.
3. 상위가 정한 다섯 문자를 역슬래시 하나와 `u` 뒤 4자리 소문자 16진수를 붙인 JSON 이스케이프로 치환한다. 기존의 역슬래시와 따옴표는 다시 처리하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| F04-1 닫는 태그 | 메모가 닫는 태그, `&`, 줄바꿈, 보충 문자와 리터럴 역슬래시를 포함 | 마크업으로 해석할 꺾쇠가 없고 원문은 복원된다. | 다른 JSON 해석기로 비교한다. |
| F04-2 관계 | 같은 표에 여러 칸 | 관계 번호·키 배열과 대상 원문이 유지된다. | 대상 번호로 역추적한다. |
