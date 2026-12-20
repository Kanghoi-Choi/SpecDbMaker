# spec_parser.review.triage.review_cases 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.triage.review_cases`
- 구현 위치: [../../../../../../../src/spec_parser/review/triage.py](../../../../../../../src/spec_parser/review/triage.py)
- 동작: 현재 스냅숏의 열린 지적과 검수 실패만 모아 검토 목록을 반환한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/44-snapshot/design.md](../../../01-types/44-snapshot/design.md)의 `Snapshot` 한 버전의 문서와 검수 근거
- [../../../01-types/39-assessment/design.md](../../../01-types/39-assessment/design.md)의 `Assessment` 현재 상태와 승인 근거 계산 결과
- [../../../01-types/04-issue/design.md](../../../01-types/04-issue/design.md)의 `Issue` 확인이 필요한 항목
- [../../../01-types/53-reviewerror/design.md](../../../01-types/53-reviewerror/design.md)의 `ReviewError` code·details로 전달하는 ReviewError 예외
- [../01-reviewcase/design.md](../01-reviewcase/design.md)의 `ReviewCase` 같은 대상에서 함께 읽을 지적과 원문 위치
- [../../../01-types/design.md](../../../01-types/design.md)의 정규 JSON과 SHA-256 계산 규칙
- [../../01-state/01-evaluate/design.md](../../01-state/01-evaluate/design.md)의 검수 상태와 열린 ID 산출
- [../../../04-structure/04-__init__/01-validate_document/design.md](../../../04-structure/04-__init__/01-validate_document/design.md)의 구조 검증과 활성 미확정 지적 생성
- [../07-group_issues/design.md](../07-group_issues/design.md)의 `group_issues` 검증된 문서에서 선택한 지적을 빠짐없이 한 번씩 묶는다.

## 사용 조건과 보장

- 사용 전 조건: 현재 스냅숏을 변경 없이 전달한다.
- 정상 완료 시 보장: 열린 ID만 정확히 한 번씩 나타난다. 검수 실패는 각자 단독으로 표시한다. 미검수 단위는 이 반환값에 더하지 않는다.
- 실패 시 보장: evaluate의 오류를 전달한다. 정상 지적의 복원에 실패하면 ReviewError의 INTEGRITY와 `{"path":"issues"}`를 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def review_cases(snapshot: Snapshot) -> tuple[ReviewCase, ...]:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `snapshot`
  - 타입: `Snapshot`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 특정 버전의 문서, 누적 지적과 검수·처리·승인 근거다.

## 반환값

- 정확한 타입: `tuple[ReviewCase, ...]`
- 열린 ID만 정확히 한 번씩 나타난다. 검수 실패는 각자 단독으로 표시한다. 미검수 단위는 이 반환값에 더하지 않는다.
- evaluate의 오류를 전달한다. 정상 지적의 복원에 실패하면 ReviewError의 INTEGRITY와 `{"path":"issues"}`를 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/44-snapshot/design.md](../../../01-types/44-snapshot/design.md) | `Snapshot` 한 버전의 문서와 검수 근거 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/39-assessment/design.md](../../../01-types/39-assessment/design.md) | `Assessment` 현재 상태와 승인 근거 계산 결과 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/04-issue/design.md](../../../01-types/04-issue/design.md) | `Issue` 확인이 필요한 항목 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/53-reviewerror/design.md](../../../01-types/53-reviewerror/design.md) | `ReviewError` code·details로 전달하는 ReviewError 예외 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../01-reviewcase/design.md](../01-reviewcase/design.md) | `ReviewCase` 같은 대상에서 함께 읽을 지적과 원문 위치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/design.md](../../../01-types/design.md) | 정규 JSON과 SHA-256 계산 규칙 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../01-state/01-evaluate/design.md](../../01-state/01-evaluate/design.md) | 검수 상태와 열린 ID 산출 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../01-state/01-evaluate/design.md](../../01-state/01-evaluate/design.md) | 사람 처리·검수 실패의 현재 유효성 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../../04-structure/04-__init__/01-validate_document/design.md](../../../04-structure/04-__init__/01-validate_document/design.md) | 구조 검증과 활성 미확정 지적 생성 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../04-structure/04-__init__/01-validate_document/design.md](../../../04-structure/04-__init__/01-validate_document/design.md) | 활성 지적과 저장 항목의 차집합 복원 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../07-group_issues/design.md](../07-group_issues/design.md) | `group_issues` 검증된 문서에서 선택한 지적을 빠짐없이 한 번씩 묶는다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../07-group_issues/design.md](../07-group_issues/design.md) | 반환 및 실패 처리 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. evaluate(snapshot)의 open_issue_ids를 읽는다. `review_failed:`로 시작하는 ID와 나머지를 구분한다. 빈 결과는 빈 튜플이다.
2. 일반 ID에 해당하는 snapshot.issues를 고른다. 누락이 있을 때만 이미 검증된 document로 validate_document를 다시 호출하여 저장되지 않은 활성 지적을 채운다. 끝까지 누락된 일반 ID가 있으면 무결성 오류로 중단한다.
3. 선택한 일반 지적을 group_issues에 넘긴다. 각 검수 실패는 별도 ReviewCase를 만든다. 묶음 ID는 `case:`와 실패 ID의 콜론 뒤 해시를 이은 값이다. 쪽·소유자는 비고, 실패 ID와 `REVIEW_FAILED` 코드와 `검수 실패` 주제만 각각 하나씩 넣는다. 원본에 가상의 Issue를 추가하지 않는다.
4. 모든 묶음을 페이지가 있는 순서 우선, 이후 pages의 사전순, 동률이면 묶음 ID순으로 정렬한 튜플로 반환한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| review_cases-01 1단계 처리 유효성 | 같은 지적의 유효 처리와 대상이 바뀐 처리 | 유효 처리만 제외, 현재 미확정은 포함 | evaluate의 열린 ID 및 원본 대조 |
| review_cases-02 2단계 저장 누락 | 페이지 실패가 있고 snapshot.issues는 비어 있음 | 검증에서 생성한 ID 하나 유지 | 직접 validate_document 결과와 비교 |
| review_cases-03 3~4단계 검수 실패 | 현재 실패·과거 실패 및 미검수 단위 | 현재 실패만 단독, 나머지 제외 | 열린 ID와 중복·누락 대조 |
| review_cases-04 1단계 오류 | 서로 모순되는 기록 | INTEGRITY 전달 | 실패 전후 입력 불변 확인 |
