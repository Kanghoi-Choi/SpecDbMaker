# spec_parser.review.feedback._find_evidence 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.feedback._find_evidence`
- 구현 위치: [../../../../../../../src/spec_parser/review/feedback.py](../../../../../../../src/spec_parser/review/feedback.py)
- 동작: 한 행에 필요한 현재 지적 상태와 표의 시작 칸만 공통 근거에 추가한다.
- 호출 형태: 모듈의 일반 함수
- 실행 형태: 동기 호출

## 참조 계약

- [../design.md](../design.md)의 ‘현재 근거 판정표’의 확인 순서·상태·사유를 따른다.
- [../04-currentevidence/design.md](../04-currentevidence/design.md)의 부분 조회와 전체 조회의 근거를 구분한다.
- [../14-_entry/design.md](../14-_entry/design.md)의 전체 파일 대조를 통과한 행과 범위를 사용한다.
- [../../../01-types/39-assessment/design.md](../../../01-types/39-assessment/design.md)의 열린 지적 ID와 근거 지문·문서 지문을 사용한다.
- [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md)의 표의 셀과 시작 좌표를 사용한다.
- [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md)의 시작 좌표와 세 가지 값 상태를 읽는다.

## 사용 조건과 보장

- 사용 전 조건: 판본 검수 상태 계산이 성공했고 열린 ID 집합과 표 사전이 같은 저장 버전에 속한다.
- 정상 완료 시 보장: 질문 자체와 연결 지적, 미판독 지적과 칸 상태를 독립적으로 보존한다.
- 실패 시 보장: 계약에 없는 예외는 그대로 전달한다. 입력과 외부 자료를 변경하지 않는다.
- 호출자 책임: 같은 판의 다음 행에도 처음의 공통 근거를 사용한다.

## 호출 정의

```python
def _find_evidence(
    entry: _Entry,
    base: CurrentEvidence,
    assessment: Assessment,
    opened: set[str],
    tables: dict[str, TableContent],
) -> CurrentEvidence:
```

암묵적인 수신 객체가 없다. 모든 인자는 위치 또는 이름으로 한 번씩 전달한다. 기본값과 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미 | 제약 |
| --- | --- | --- | --- | --- |
| `entry` | `_Entry` | 위치 또는 이름 | 한 파일의 유효 행 | 발행 자료를 대조한 행이다. |
| `base` | `CurrentEvidence` | 위치 또는 이름 | 판본 공통 근거 | 문서 지문 둘이 있고 개별 지적은 아직 조회하지 않았다. |
| `assessment` | `Assessment` | 위치 또는 이름 | 현재 검수 상태 | 해당 버전의 계산 결과다. |
| `opened` | `set[str]` | 위치 또는 이름 | 열린 지적 ID | 해당 상태의 `open_issue_ids`에서 만든다. |
| `tables` | `dict[str, TableContent]` | 위치 또는 이름 | 요소 ID별 표 | 해당 문서의 표들이다. 칸 조회가 없으면 비워도 된다. |

## 반환값

`CurrentEvidence`을 반환한다. 행별 지적 상태·지문·칸 값만 대체한 사본이다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../design.md](../design.md) | ‘현재 근거 판정표’의 확인 순서·상태·사유를 따른다. | 공통 계약과 필요한 상수 확정 | 함수 구현 전 |
| [../04-currentevidence/design.md](../04-currentevidence/design.md) | 부분 조회와 전체 조회의 근거를 구분한다. | 값 계약과 선언 준비 | 함수 구현 전 |
| [../14-_entry/design.md](../14-_entry/design.md) | 전체 파일 대조를 통과한 행과 범위를 사용한다. | 값 계약과 선언 준비 | 함수 구현 전 |
| [../../../01-types/39-assessment/design.md](../../../01-types/39-assessment/design.md) | 열린 지적 ID와 근거 지문·문서 지문을 사용한다. | 값 계약과 선언 준비 | 함수 구현 전 |
| [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md) | 표의 셀과 시작 좌표를 사용한다. | 값 계약과 선언 준비 | 함수 구현 전 |
| [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md) | 시작 좌표와 세 가지 값 상태를 읽는다. | 값 계약과 선언 준비 | 함수 구현 전 |

## 상세 동작

1. 별도 질문은 `related_issue_id`, 나머지는 발행 항목 `ref.id`를 대상으로 삼는다. 대상이 없으면 지문을 찾지 않고 `none`으로 둔다.
2. 대상이 있으면 `assessment.issue_bindings`에서 지문을 찾는다. 없으면 `missing`, 있으면 열린 ID는 `open`, 자동 해소된 ID는 `automatic`, 그 외는 `closed`다.
3. 칸 상태는 `None`에서 시작한다. `cells`에서만 `owner`의 표를 찾는다. 표가 있으면 셀 순서대로 `(row, column)`이 화면의 `(row-1, col-1)`과 같은 첫 시작 칸의 `value_state`를 얻고 멈춘다. 없으면 `None`이다.
4. `replace`로 공통 근거에서 지적 상태·지문·칸 상태만 교체한 사본을 반환한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| F28-1 독립·연결 | 같은 `owner`지만 한 질문에만 관련 지적 기재 | 독립 질문은 `none`, 연결 질문은 해당 지적 결과다. | 질문 자체 ID로 조회하지 않았는지 확인한다. |
| F28-2 시작 칸 | 5행 3열에 시작 칸, 병합 내부, 지적만 없는 빈칸 | 순서대로 해당 값, `None`, `missing`과 `empty`다. | 세 가지 표를 개별 전달한다. |
