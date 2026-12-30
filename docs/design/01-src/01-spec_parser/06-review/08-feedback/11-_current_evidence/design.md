# spec_parser.review.feedback._current_evidence 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.feedback._current_evidence`
- 구현 위치: [../../../../../../../src/spec_parser/review/feedback.py](../../../../../../../src/spec_parser/review/feedback.py)
- 동작: 판본 하나의 현재 저장본을 최대 한 번 열고 그 판을 참조하는 모든 행을 판정한다.
- 호출 형태: 모듈의 일반 함수
- 실행 형태: 동기 호출

## 참조 계약

- [../design.md](../design.md)의 ‘현재 근거 판정표’의 확인 순서·상태·사유를 따른다.
- [../14-_entry/design.md](../14-_entry/design.md)의 파일·행 번호를 보존한 항목을 대조한다.
- [../05-feedbackmatch/design.md](../05-feedbackmatch/design.md)의 행별 의견과 판정을 보존한다.
- [../../../05-bundle_store/03-__init__/01-read_bundle/design.md](../../../05-bundle_store/03-__init__/01-read_bundle/design.md)의 현재 세대의 묶음을 읽고 저장 오류 코드를 사용한다.
- [../32-_review_current/design.md](../32-_review_current/design.md)의 대표 항목과 한 버전에서 판본 공통 근거를 만든다.
- [../28-_find_evidence/design.md](../28-_find_evidence/design.md)의 지적과 미판독 칸을 행별로 찾는다.
- [../12-_compare_item/design.md](../12-_compare_item/design.md)의 현재 정보를 행별 판정과 결합한다.
- [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md)의 표 요소의 내용 타입을 확인한다.

## 사용 조건과 보장

- 사용 전 조건: 발행 대조에 성공한 한 판의 행이 한 개 이상이며 같은 판의 원본·규격·버전 기준이 모두 같다.
- 정상 완료 시 보장: 모든 파일의 같은 판에 하나의 버전을 사용한다. 판별 차단도 모든 행에 기록한다.
- 실패 시 보장: 묶음 읽기의 `StoreError`는 코드만 기록한다. 그 밖의 계약 밖 예외를 전달하고 부분 결과는 반환하지 않는다.
- 호출자 책임: 다른 판의 행은 따로 호출한다. 판본 결과를 결합할 때 파일 순번과 행 번호를 함께 사용한다.

## 호출 정의

```python
def _current_evidence(
    directory: Path | None,
    entries: list[_Entry],
) -> dict[tuple[int, int], FeedbackMatch]:
```

암묵적인 수신 객체가 없다. 모든 인자는 위치 또는 이름으로 한 번씩 전달한다. 기본값과 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미 | 제약 |
| --- | --- | --- | --- | --- |
| `directory` | `Path \| None` | 위치 또는 이름 | 현재 묶음 경로 | 작업자가 정한 절대경로다. 지정하지 않은 경우 `None`이다. |
| `entries` | `list[_Entry]` | 위치 또는 이름 | 판본별 유효 행 | 파일·행 순서대로 모은 비어 있지 않은 목록이다. |

## 반환값

`dict[tuple[int, int], FeedbackMatch]`을 반환한다. `(입력 파일 순번, 행 번호)`별 판정을 담는다.

## 상태·외부 변화

전달받은 판의 묶음만 동기로 읽는다. 반환 시 전체 저장본·원본 바이트·검수 상태·표 색인을 보관하지 않는다. 다른 세대가 게시되어도 재시도하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../design.md](../design.md) | ‘현재 근거 판정표’의 확인 순서·상태·사유를 따른다. | 공통 계약과 필요한 상수 확정 | 함수 구현 전 |
| [../14-_entry/design.md](../14-_entry/design.md) | 파일·행 번호를 보존한 항목을 대조한다. | 값 계약과 선언 준비 | 함수 구현 전 |
| [../05-feedbackmatch/design.md](../05-feedbackmatch/design.md) | 행별 의견과 판정을 보존한다. | 값 계약과 선언 준비 | 함수 구현 전 |
| [../../../05-bundle_store/03-__init__/01-read_bundle/design.md](../../../05-bundle_store/03-__init__/01-read_bundle/design.md) | 현재 세대의 묶음을 읽고 저장 오류 코드를 사용한다. | 호출 계약 확정, 연결할 때 해당 구현 검증 통과 | 호출부 구현 전, 연결 검증 전 |
| [../32-_review_current/design.md](../32-_review_current/design.md) | 대표 항목과 한 버전에서 판본 공통 근거를 만든다. | 호출 계약 확정, 연결할 때 해당 구현 검증 통과 | 호출부 구현 전, 연결 검증 전 |
| [../28-_find_evidence/design.md](../28-_find_evidence/design.md) | 지적과 미판독 칸을 행별로 찾는다. | 호출 계약 확정, 연결할 때 해당 구현 검증 통과 | 호출부 구현 전, 연결 검증 전 |
| [../12-_compare_item/design.md](../12-_compare_item/design.md) | 현재 정보를 행별 판정과 결합한다. | 호출 계약 확정, 연결할 때 해당 구현 검증 통과 | 호출부 구현 전, 연결 검증 전 |
| [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md) | 표 요소의 내용 타입을 확인한다. | 값 계약과 선언 준비 | 함수 구현 전 |

## 상세 동작

1. 초기 근거·검수 상태는 `None`, 차단 코드는 `NO_CURRENT`다. 경로가 있으면 해당 경로로 `read_bundle`을 한 번 호출한다. `StoreError`면 해당 코드로 차단한다.
2. 읽기에 성공하면 그 버전과 첫 항목을 판본 공통 근거 함수에 전달한다. 반환된 근거·상태·사유를 사용한다.
3. 상태 계산이 성공하면 열린 ID 집합과 문서의 표 요소 ID별 `TableContent` 사전을 만든다. 실패한 경우에는 개별 지적이나 표를 조회하지 않는다.
4. 각 행에 대해 상태가 있으면 지적·칸 조회 함수에 행·공통 근거·상태·열린 ID·표 사전을 전달한다. 없으면 읽은 만큼의 공통 근거만 사용한다. 해당 행과 근거, 차단 사유로 행 판정을 호출하여 파일 순번과 행 번호로 저장한다.
5. 모든 행을 처리하면 결과 사전만 반환한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| F11-1 여러 파일 | 한 판을 참조하는 세 파일에서 같은 행 번호 | 세 결과가 다른 키에 있으며 조회는 한 번이다. | 조회 호출과 세대 값을 대조한다. |
| F11-2 경로와 실패 | 경로 없음과 읽기 오류 | 각각 `NO_CURRENT`, 저장 오류 코드로 차단한다. | 현재 근거가 `None`이고 평가 호출이 없는지 확인한다. |
| F11-3 시간 경계 | 조회 뒤 별도 새 세대가 게시됨 | 먼저 반환된 한 버전으로 전부 판정한다. | 고정 응답으로 버전 혼합과 재시도 여부를 확인한다. |
