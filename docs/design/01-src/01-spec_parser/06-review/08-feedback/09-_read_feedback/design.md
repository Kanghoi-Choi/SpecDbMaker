# spec_parser.review.feedback._read_feedback 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.feedback._read_feedback`
- 구현 위치: [../../../../../../../src/spec_parser/review/feedback.py](../../../../../../../src/spec_parser/review/feedback.py)
- 동작: 지정한 파일 하나를 한 번 읽고 바이트 지문과 발행 대조 결과를 확정한다.
- 호출 형태: 모듈의 일반 함수
- 실행 형태: 동기 호출

## 참조 계약

- [../design.md](../design.md)의 ‘답변 파일과 파일 판정표’와 ‘결과 형식’의 파일별 우선순위를 적용한다.
- [../03-feedbackproblem/design.md](../03-feedbackproblem/design.md)의 파일 제외 코드와 초기 위치를 담는다.
- [../06-feedbackfile/design.md](../06-feedbackfile/design.md)의 제외한 입력의 출처와 문제를 기록한다.
- [../13-_origin/design.md](../13-_origin/design.md)의 검증한 화면 집합과 항목을 찾는다.
- [../15-_accepted/design.md](../15-_accepted/design.md)의 모든 행을 통과한 파일과 출처를 보관한다.
- [../23-_decode/design.md](../23-_decode/design.md)의 UTF-8과 JSON을 해석한다.
- [../25-_check_header/design.md](../25-_check_header/design.md)의 최상위 형식을 검사한다.
- [../26-_check_rows/design.md](../26-_check_rows/design.md)의 행 수와 모든 행을 검사한다.

## 사용 조건과 보장

- 사용 전 조건: 호출자가 로컬 경로와 검증한 목록 색인을 제공한다.
- 정상 완료 시 보장: 한 번 읽은 같은 바이트로 판정하고 원본을 유지한다.
- 실패 시 보장: 예상한 파일·내용 문제는 오류가 포함된 `FeedbackFile`로 반환한다. 그 외 예외는 전파한다.
- 호출자 책임: 통과한 파일만 판본별 조회에 전달한다.

## 호출 정의

```python
def _read_feedback(
    number: int,
    path: Path,
    catalog: dict[tuple[str, str], _Origin],
) -> _Accepted | FeedbackFile:
```

암묵적인 수신 객체가 없다. 모든 인자는 위치 또는 이름으로 한 번씩 전달한다. 기본값과 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미 | 제약 |
| --- | --- | --- | --- | --- |
| `number` | `int` | 위치 또는 이름 | 입력 파일 순번 | 1부터 센다. 같은 파일도 지정한 순번을 사용한다. |
| `path` | `Path` | 위치 또는 이름 | 작업자가 선택한 답변 파일 | 로컬 절대경로이며 파일명으로 범위를 추정하지 않는다. |
| `catalog` | `dict[tuple[str, str], _Origin]` | 위치 또는 이름 | 범위와 목록 ID별 발행 자료 | 모호하거나 확인하지 못한 목록은 제외된 상태다. |

## 반환값

`_Accepted | FeedbackFile`을 반환한다. 정상은 중간 결과이며 제외는 최종 결과다. 제외 파일의 `rows`는 항상 빈 튜플이다.

## 상태·외부 변화

지정된 파일 하나만 `rb`로 열고 `with`를 벗어날 때 성공·실패 모두 닫는다. 메타데이터나 파일명을 다시 읽지 않는다.

## 외부 형식

[../design.md](../design.md)의 `_MAX_BYTES`와 v2 형식을 적용한다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../design.md](../design.md) | ‘답변 파일과 파일 판정표’와 ‘결과 형식’의 파일별 우선순위를 적용한다. | 공통 계약과 필요한 상수 확정 | 함수 구현 전 |
| [../03-feedbackproblem/design.md](../03-feedbackproblem/design.md) | 파일 제외 코드와 초기 위치를 담는다. | 값 계약과 선언 준비 | 함수 구현 전 |
| [../06-feedbackfile/design.md](../06-feedbackfile/design.md) | 제외한 입력의 출처와 문제를 기록한다. | 값 계약과 선언 준비 | 함수 구현 전 |
| [../13-_origin/design.md](../13-_origin/design.md) | 검증한 화면 집합과 항목을 찾는다. | 값 계약과 선언 준비 | 함수 구현 전 |
| [../15-_accepted/design.md](../15-_accepted/design.md) | 모든 행을 통과한 파일과 출처를 보관한다. | 값 계약과 선언 준비 | 함수 구현 전 |
| [../23-_decode/design.md](../23-_decode/design.md) | UTF-8과 JSON을 해석한다. | 호출 계약 확정, 연결할 때 해당 구현 검증 통과 | 호출부 구현 전, 연결 검증 전 |
| [../25-_check_header/design.md](../25-_check_header/design.md) | 최상위 형식을 검사한다. | 호출 계약 확정, 연결할 때 해당 구현 검증 통과 | 호출부 구현 전, 연결 검증 전 |
| [../26-_check_rows/design.md](../26-_check_rows/design.md) | 행 수와 모든 행을 검사한다. | 호출 계약 확정, 연결할 때 해당 구현 검증 통과 | 호출부 구현 전, 연결 검증 전 |

## 상세 동작

1. 파일을 열어 상한보다 한 바이트 많이 읽는다. 열기·읽기·닫기의 `OSError`나 잘못된 경로의 `ValueError`는 `FILE_IO`, 상한 초과는 `FILE_SIZE`로 반환한다. 둘 다 파일 지문·범위·목록·행 수는 `None`이고 화면 지문은 비어 있다.
2. 전체 바이트로 SHA-256을 구하고 디코딩한다. 해석 문제면 그대로, 아니면 최상위 검사를 적용한다. 오류는 파일 지문까지 보존하고 아직 범위·목록·행 수는 채우지 않는다.
3. 통과한 범위와 목록 ID로 출발 목록을 조회한다. 없으면 `PUBLICATION`과 `bundle`을 보고하고 행 수까지 남긴다. 있으면 파일 순번·범위·행 배열과 출발 목록을 행 검사에 전달한다.
4. 행 검사 실패는 원래 행 수·화면 지문과 첫 오류를 반환한다. 전체 성공이면 파일 순번·경로·파일 지문·범위·목록·화면 지문·모든 행으로 `_Accepted`를 반환한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| F09-1 읽기 | 누락·상한 크기·한 바이트 초과 | `FILE_IO`·전체 해석·`FILE_SIZE`를 구분한다. | 열기 횟수와 읽은 최대 길이, 닫힘을 관찰한다. |
| F09-2 귀속 | BOM이 있는 파일과 없는 같은 JSON | 내용은 같고 바이트 지문은 다르다. | 원본과 지문을 대조한다. |
| F09-3 출처 | 미확인 목록과 확인된 목록의 잘못된 행 | 후자만 화면 지문을 갖는다. | 행 수 보존과 파일 오류를 확인한다. |
