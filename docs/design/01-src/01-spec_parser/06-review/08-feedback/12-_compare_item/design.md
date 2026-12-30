# spec_parser.review.feedback._compare_item 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.feedback._compare_item`
- 구현 위치: [../../../../../../../src/spec_parser/review/feedback.py](../../../../../../../src/spec_parser/review/feedback.py)
- 동작: 한 행의 현재 판정과 사유를 확정하고 발행 원문과 의견을 함께 반환한다.
- 호출 형태: 모듈의 일반 함수
- 실행 형태: 동기 호출

## 참조 계약

- [../design.md](../design.md)의 ‘현재 근거 판정표’의 확인 순서·상태·사유를 따른다.
- [../14-_entry/design.md](../14-_entry/design.md)의 전체 파일 대조를 통과한 행과 범위를 사용한다.
- [../04-currentevidence/design.md](../04-currentevidence/design.md)의 부분 조회와 전체 조회의 근거를 구분한다.
- [../05-feedbackmatch/design.md](../05-feedbackmatch/design.md)의 행의 모든 원래 값과 판정을 보존한다.
- [../29-_differences/design.md](../29-_differences/design.md)의 비교할 수 있는 모든 차이를 표 순서로 얻는다.

## 사용 조건과 보장

- 사용 전 조건: 읽기·규격·검수 차단 사유가 있거나 현재 근거의 조회를 끝냈다.
- 정상 완료 시 보장: 주 판정과 차이, 원래의 선택과 문구를 유지한다.
- 실패 시 보장: 계약에 없는 예외는 그대로 전달한다. 입력과 외부 자료를 변경하지 않는다.
- 호출자 책임: 판정으로 지적을 자동 처리하지 않고 출처별 결과에 보관한다.

## 호출 정의

```python
def _compare_item(
    entry: _Entry,
    current: CurrentEvidence | None,
    blocked: tuple[str, ...],
) -> FeedbackMatch:
```

암묵적인 수신 객체가 없다. 모든 인자는 위치 또는 이름으로 한 번씩 전달한다. 기본값과 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미 | 제약 |
| --- | --- | --- | --- | --- |
| `entry` | `_Entry` | 위치 또는 이름 | 한 파일의 유효 행 | 발행 자료를 대조한 행이다. |
| `current` | `CurrentEvidence \| None` | 위치 또는 이름 | 현재 근거 | 읽지 못했을 때만 `None`이다. |
| `blocked` | `tuple[str, ...]` | 위치 또는 이름 | 읽기·규격·상태 차단 코드 | 선행 차단이 없으면 빈 튜플이다. |

## 반환값

`FeedbackMatch`을 반환한다. 행의 입력 번호·항목·의견과 판정, 모든 사유와 읽은 근거를 보존한다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../design.md](../design.md) | ‘현재 근거 판정표’의 확인 순서·상태·사유를 따른다. | 공통 계약과 필요한 상수 확정 | 함수 구현 전 |
| [../14-_entry/design.md](../14-_entry/design.md) | 전체 파일 대조를 통과한 행과 범위를 사용한다. | 값 계약과 선언 준비 | 함수 구현 전 |
| [../04-currentevidence/design.md](../04-currentevidence/design.md) | 부분 조회와 전체 조회의 근거를 구분한다. | 값 계약과 선언 준비 | 함수 구현 전 |
| [../05-feedbackmatch/design.md](../05-feedbackmatch/design.md) | 행의 모든 원래 값과 판정을 보존한다. | 값 계약과 선언 준비 | 함수 구현 전 |
| [../29-_differences/design.md](../29-_differences/design.md) | 비교할 수 있는 모든 차이를 표 순서로 얻는다. | 호출 계약 확정, 연결할 때 해당 구현 검증 통과 | 호출부 구현 전, 연결 검증 전 |

## 상세 동작

1. 차단 사유가 있으면 `blocked`와 그 사유만 사용한다. 현재 값이 `None`인 경우에도 이 경로를 따른다.
2. 그 외에는 차이 계산 함수에 현재 행과 근거를 전달한다. 동일 `snapshot_id`에서 차이가 있거나 지적 상태가 `closed`이면 `blocked`이며 맨 앞에 `INCONSISTENT`를 붙인다.
3. 앞 경우가 아니며 별도 질문이 아닌 지적의 현재 상태가 `closed`이면 `handled`로 두고 `ALREADY_HANDLED` 뒤에 모든 차이를 둔다. 자동 해소 상태는 기처리로 숨기지 않고 재확인 대상으로 둔다.
4. 그 외에는 차이가 있으면 `recheck`, 없으면 `matched`다. 각 경로의 결과를 원래 행·항목·선택·답변·메모, 현재 근거와 함께 반환한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| F12-1 순위 | 같은 버전에서 개별 지적만 닫힘 | 기처리보다 `INCONSISTENT`가 우선한다. | 새 버전에서의 `handled`와 비교한다. |
| F12-2 보존 | 다른 원본으로 차단된 메모 행 | 원래 메모와 사유만 있고 추정한 차이가 없다. | 차이 함수 호출 0회를 확인한다. |
| F12-3 질문 | 새 버전에서 연결 지적만 닫힘 | 질문은 `recheck`다. | `RELATED_CLOSED`를 확인한다. |
