# spec_parser.review.state.ReviewEvaluation 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 자료형(dataclass)이다.
- 이름은 `spec_parser.review.state.ReviewEvaluation`이고 구현 위치는 [../../../../../../../src/spec_parser/review/state.py](../../../../../../../src/spec_parser/review/state.py)이다.
- 상태와 확인 대상, 각 항목의 대조 결과를 같은 계산에서 반환한다.
- Python 3.12의 dataclass 설정을 적용한다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/39-assessment/design.md](../../../01-types/39-assessment/design.md)에서 요약 상태 계약을 따른다.
- [../../../01-types/04-issue/design.md](../../../01-types/04-issue/design.md)에서 미확정 구조의 지적 계약을 따른다.
- [../../21-automatic/01-checkresult/design.md](../../21-automatic/01-checkresult/design.md)에서 항목별 근거와 결과 계약을 따른다.
- [../../19-targets/01-checktarget/design.md](../../19-targets/01-checktarget/design.md)에서 단위별 확인 대상 계약을 따른다.

## 사용 조건과 보장

- 사용 전 한 판의 동일한 현재 문서를 준비한다.
- 상태와 확인 대상, 각 항목의 대조 결과를 같은 계산에서 반환한다.
- 잘못된 구조와 기록은 ReviewError로 전달한다. 부분 결과는 제공하지 않는다.
- 입력과 반환값의 내부 자료를 변경하지 않는다. 승인과 실제 검수 요청은 별도 호출에서 수행한다.

## 선언·생성 설정

```python
@dataclass(frozen=True, slots=True)
class ReviewEvaluation:
    assessment: Assessment
    plan: dict[str, tuple[CheckTarget, ...]]
    checks: tuple[CheckResult, ...]
    request_bindings: dict[str, str]
    active_issues: tuple[Issue, ...] = ()
```

직접 상속한 필드와 별도 메서드는 없다. `init=True, repr=True, eq=True, order=False, unsafe_hash=False`를 적용한다. `frozen=True, slots=True`로 대입을 막고 `weakref_slot=False, kw_only=False, match_args=True`로 선언 순서의 위치 인자와 패턴 대응을 허용한다.

## 필드

앞 네 행은 필수 인스턴스 필드이고 마지막 행은 생략할 수 있다. 자동 생성자에 위치 또는 이름으로 전달한다. 기본값 팩터리 없이 전달받은 참조를 저장한다. 모든 필드가 생성자·동등 비교·표시·자동 해시 계산에 참여하고 정렬은 제공하지 않는다.

| 필드 | 타입 | 의미·제약 |
| --- | --- | --- |
| `assessment` | `Assessment` | 평가와 승인에 사용할 현재 근거 |
| `plan` | `dict[str, tuple[CheckTarget, ...]]` | 확인 담당 단위 ID별 전송 순서의 요청 대상 |
| `checks` | `tuple[CheckResult, ...]` | 단위 순서와 요청 순서대로 계산한 대조 결과 |
| `request_bindings` | `dict[str, str]` | 응답을 결합하기 전의 지적별 원문·영향 범위 지문. 항목 확인 요청을 구성할 때 사용한다. |
| `active_issues` | `tuple[Issue, ...]` | 같은 상태 계산에서 구조 검증으로 얻은 미확정 지적 전체다. 기존 네 인자만 사용하는 생성자는 선언 시 정한 빈 튜플을 기본값으로 쓴다. |

## 필드 간 제약

- 지침 3·4·5에서만 검수 대상을 선별한다. 나머지는 빈 plan과 checks를 사용한다. 현재 요청이 없는 단위는 plan에 넣지 않는다.
- 각 대상에 한 대조 결과가 있으며 같은 문서·정책에서만 재사용한다. 장기 캐시나 별도 저장을 하지 않는다.
- explain이 반환한 결과에는 그때의 활성 구조 지적을 검증 순서 그대로 담는다. 지적이 없을 때는 빈 튜플이다. 저장 형식과 판독·승인 지문의 입력에는 이 필드를 추가하지 않는다.
- 유효한 응답이 다른 내용을 지적하면 assessment.issue_bindings는 요청 지문과 달라진다. 새로 제시한 근거를 확인한 사람의 결정만 그 지적에 재사용한다.

## 생성·변경 규칙

선언 순서로 할당한다. 생성자는 타입이나 필드 관계를 자동 검사하지 않는다. 이 자료를 만드는 함수가 제약을 보장한다. 같은 타입의 필드 전체로 비교하며, 내부 참조도 변경하지 않는다. 해시할 수 없는 필드가 있으면 객체를 키로 사용하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/39-assessment/design.md](../../../01-types/39-assessment/design.md) | 요약 상태 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/04-issue/design.md](../../../01-types/04-issue/design.md) | 미확정 지적의 원문 근거 | 선언·계약 확정 | 구현 착수 전 |
| [../../21-automatic/01-checkresult/design.md](../../21-automatic/01-checkresult/design.md) | 항목별 근거와 결과 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../19-targets/01-checktarget/design.md](../../19-targets/01-checktarget/design.md) | 단위별 확인 대상 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 유효 범위 | 현재 정책 2와 3 | 기존 방식은 확인 목록이 비고 새 방식은 해당 항목과 대응한다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 02 구조 검사 재사용 | 활성 지적이 있거나 없는 판 | 직접 검사와 같은 순서·값이며 기존 생성자의 기본값은 빈 튜플이다. | 합성 문서와 호출 횟수를 대조한다. |
