# spec_parser.review.automatic.check_results 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.review.automatic.check_results`이고 구현 위치는 [../../../../../../../src/spec_parser/review/automatic.py](../../../../../../../src/spec_parser/review/automatic.py)이다.
- 현재 단위마다 적용 범위 전체와 다른 지적을 확인하고 항목별 결과를 반환한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/35-reviewrecord/design.md](../../../01-types/35-reviewrecord/design.md)에서 검증한 응답의 확인값 계약을 따른다.
- [../01-checkresult/design.md](../01-checkresult/design.md)에서 판정 자료 계약을 따른다.
- [../03-check_plan/design.md](../03-check_plan/design.md)에서 원래 목록 계약을 따른다.
- [../04-_related/design.md](../04-_related/design.md)에서 연결 색인 계약을 따른다.
- [../05-_conflict_index/design.md](../05-_conflict_index/design.md)에서 지적 색인 계약을 따른다.
- [../06-_conflicts/design.md](../06-_conflicts/design.md)에서 대상별 충돌 계약을 따른다.
- [../07-_result/design.md](../07-_result/design.md)에서 항목별 결론 계약을 따른다.
- [../09-_coordinate/design.md](../09-_coordinate/design.md)에서 연결된 표의 개별 확인과 함께 재검사 계약을 따른다.

## 사용 조건과 보장

- 사용 전 구조 검사와 검수 단위 구성을 마친 같은 문서의 자료를 준다.
- 단위 순서와 확인 목록 순서로 정렬된 대조 결과다.
- 요청할 단위를 확정하지 못한 지적은 자동 처리에서 제외한다. 유효 기록으로 분류되기 전인 응답을 직접 넘기지 않는다.
- 호출자는 일치한 대상 중 현재 열려 있고 사람이 처리한 적 없는 ID만 해소한다. 승인과 실제 수정은 별도 호출에서 수행한다.

## 호출 정의

```python
def check_results(
    document: DocumentData,
    units: tuple[Unit, ...],
    plan: dict[str, tuple[CheckTarget, ...]],
    reviews: dict[str, ReviewRecord],
    issues: tuple[Issue, ...],
    *,
    held: tuple[str, ...] = (),
) -> tuple[CheckResult, ...]:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `document` | `DocumentData` | 위치 또는 이름 | 문서와 파서가 남긴 지적 |
| `units` | `tuple[Unit, ...]` | 위치 또는 이름 | 현재 단위 순서의 검수 범위 |
| `plan` | `dict[str, tuple[CheckTarget, ...]]` | 위치 또는 이름 | 단위별 확인 목록 |
| `reviews` | `dict[str, ReviewRecord]` | 위치 또는 이름 | 현재 단위 ID별 유효 응답만 포함한 사전 |
| `issues` | `tuple[Issue, ...]` | 위치 또는 이름 | 현재 열려 있는 개별 지적. 자동 해소를 적용하기 전의 목록이다. |

### 기본값이 있는 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `held` | `tuple[str, ...]` | 이름 전용 | 사람이 재검토를 요청했거나 근거 변경으로 다시 열린 지적 ID 기본값은 선언할 때 정한 `()`이다. |

## 반환값

반환 타입은 `tuple[CheckResult, ...]`이다. 단위 순서와 확인 목록 순서로 정렬된 대조 결과다.

## 상태·외부 변화

입력과 저장 내용을 변경하지 않는다. 재구성 가능한 판정과 호출 범위의 색인만 만든다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/35-reviewrecord/design.md](../../../01-types/35-reviewrecord/design.md) | 검증한 응답의 확인값 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../01-checkresult/design.md](../01-checkresult/design.md) | 판정 자료 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../03-check_plan/design.md](../03-check_plan/design.md) | 원래 목록 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../04-_related/design.md](../04-_related/design.md) | 연결 색인 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../05-_conflict_index/design.md](../05-_conflict_index/design.md) | 지적 색인 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../06-_conflicts/design.md](../06-_conflicts/design.md) | 대상별 충돌 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../07-_result/design.md](../07-_result/design.md) | 항목별 결론 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../09-_coordinate/design.md](../09-_coordinate/design.md) | 연결된 표의 개별 확인과 함께 재검사 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 계획이 비면 빈 튜플을 반환한다. 관련 ID와 다른 지적을 색인으로 만든다. 미검수 단위는 포함한 모든 쪽에서 찾을 수 있게 둔다. 이때 배정한 지적 전체를 위치 대조 색인에 전달한다.
2. 각 대상의 물리 쪽을 포함한 모든 단위에 대해 현재 검수 기록이 있는지 확인한다. 담당 단위에서만 항목별 대조 응답을 받는다. 같은 단위의 서로 다른 대상에는 각자의 순서에 맞는 응답을 사용한다.
3. 현재 충돌과 대기, 원래 응답을 대상별로 판별한다. 공통 요소와 연결된 확인끼리는 모두 배정됐는지, 각 응답과 다른 위험이 없는지 함께 확인한다. 실제 지적 상태에는 손대지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 확장 쪽 | 병합 단위만 성공하고 원래 물리 쪽 하나 실패 | 해당 단위 대기 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 02 동일 단위 | 다른 영역의 두 표, 한쪽만 일치 | 지정한 대상만 match | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 03 빈 문서 계획 | 선별 대상 없음 | 빈 튜플 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 04 중첩 | 부모와 자식 표에 별도 확인 행이 있고 한 자식이 불확실 | 부모와 다른 자식을 해소하지 않음 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
