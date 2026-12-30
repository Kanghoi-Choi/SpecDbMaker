# spec_parser.review.automatic._result 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.review.automatic._result`이고 구현 위치는 [../../../../../../../src/spec_parser/review/automatic.py](../../../../../../../src/spec_parser/review/automatic.py)이다.
- 검수자의 명시적 응답과 실제 판독값, 남은 위험을 구분한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../19-targets/01-checktarget/design.md](../../19-targets/01-checktarget/design.md)에서 현재 원문 대조 대상 계약을 따른다.
- [../../19-targets/02-reading/design.md](../../19-targets/02-reading/design.md)에서 원문 표기 대조 계약을 따른다.
- [../01-checkresult/design.md](../01-checkresult/design.md)에서 결론과 부가 근거 계약을 따른다.
- [../../20-protocol/02-validate_checks/design.md](../../20-protocol/02-validate_checks/design.md)에서 확인 행 형식 계약을 따른다.

## 사용 조건과 보장

- 사용 전 구조 검사와 검수 단위 구성을 마친 같은 문서의 자료를 준다.
- 현재 우선하는 상태와 원래 응답·관련 ID를 반환한다.
- 요청할 단위를 확정하지 못한 지적은 자동 처리에서 제외한다. 유효 기록으로 분류되기 전인 응답을 직접 넘기지 않는다.
- 호출자는 일치한 대상 중 현재 열려 있고 사람이 처리한 적 없는 ID만 해소한다. 승인과 실제 수정은 별도 호출에서 수행한다.

## 호출 정의

```python
def _result(
    target: CheckTarget,
    answer: dict[str, JsonValue] | None,
    conflicts: tuple[str, ...],
    pending: tuple[str, ...],
) -> CheckResult:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `target` | `CheckTarget` | 위치 또는 이름 | 현재 단위에 배정한 대상 |
| `answer` | `dict[str, JsonValue] \| None` | 위치 또는 이름 | 현재 형식 검사를 통과한 항목 응답. 없으면 None |
| `conflicts` | `tuple[str, ...]` | 위치 또는 이름 | 관계·영역 충돌 |
| `pending` | `tuple[str, ...]` | 위치 또는 이름 | 현재 지적의 영향 단위 중 미검수 |

## 반환값

반환 타입은 `CheckResult`이다. 현재 우선하는 상태와 원래 응답·관련 ID를 반환한다.

## 상태·외부 변화

입력과 저장 내용을 변경하지 않는다. 재구성 가능한 판정과 호출 범위의 색인만 만든다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../19-targets/01-checktarget/design.md](../../19-targets/01-checktarget/design.md) | 현재 원문 대조 대상 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../19-targets/02-reading/design.md](../../19-targets/02-reading/design.md) | 원문 표기 대조 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../01-checkresult/design.md](../01-checkresult/design.md) | 결론과 부가 근거 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../20-protocol/02-validate_checks/design.md](../../20-protocol/02-validate_checks/design.md) | 확인 행 형식 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 응답이 있으면 원래 판독값과 설명을 보존한다. error·uncertain을 우선하고, match라고 답했어도 공백과 NFC만 정리한 전체 판독 목록이 기대값과 하나라도 다르면 mismatch다.
2. 그 밖에는 충돌 지적, 검수 미완료 또는 응답 누락 순서로 보류한다. 정한 원문 값이 모두 일치하며 영향 단위와 충돌에 문제가 없을 때만 match다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 다른 글자 | AI가 match이나 유사한 문장 부호 하나가 다름 | mismatch | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 02 대기 | 원문 일치, 쪽 하나 미검수 | pending | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 03 판단 불가 | uncertain과 유효한 원문 값 | uncertain | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
