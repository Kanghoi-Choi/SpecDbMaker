# spec_parser.review.handoff.HandoffUnit 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 자료형(dataclass)이다.
- 이름은 `spec_parser.review.handoff.HandoffUnit`이고 구현 위치는 [../../../../../../../src/spec_parser/review/handoff.py](../../../../../../../src/spec_parser/review/handoff.py)이다.
- 현재 필수 검수 단위의 성공 재사용 여부와 검수 필요 사유를 표시한다.
- Python 3.12의 dataclass 설정을 적용한다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../01-state/design.md](../../01-state/design.md)에서 유효 검수와 실패 표시 계약을 따른다.

## 사용 조건과 보장

- 사용 전 원본과 그 작업 사본을 준비한다. 특정 반영의 인계가 필요하면 그 결과의 확인 정보를 그대로 사용한다.
- 현재 필수 검수 단위의 성공 재사용 여부와 검수 필요 사유를 표시한다.
- 생성 중 실패하면 외부 상태를 변경하지 않는다.
- 호출자는 필요한 재검수와 최종 승인을 각각 따로 요청한다. 이후 다른 세대가 게시됐다면 다시 확인한다.

## 선언·생성 설정

```python
@dataclass(frozen=True, slots=True)
class HandoffUnit:
    id: str
    pages: tuple[int, ...]
    content_hash: str
    status: Literal["reused", "reviewed", "failed", "missing"]
    reason: Literal["success", "failure", "no_policy", "new_unit", "content", "policy", "unreviewed"]
    failure_id: str | None
    failure_code: str | None
```

직접 상속한 필드와 별도 메서드는 없다. `init=True, repr=True, eq=True, order=False, unsafe_hash=False`를 적용한다. `frozen=True, slots=True`로 대입을 막고 `weakref_slot=False, kw_only=False, match_args=True`로 선언 순서의 위치 인자와 패턴 대응을 허용한다.

## 필드

각 행은 필수 인스턴스 필드다. 자동 생성자에 위치 또는 이름으로 전달한다. 기본값과 팩터리가 없으며 전달받은 참조를 저장한다. 모든 필드가 생성자·동등 비교·표시·자동 해시 계산에 참여하고 정렬은 제공하지 않는다.

| 필드 | 타입 | 의미·제약 |
| --- | --- | --- |
| `id` | `str` | 필수 단위 ID다. |
| `pages` | `tuple[int, ...]` | 관련 PDF 쪽 번호다. |
| `content_hash` | `str` | 검수 정책과 분리된 내용 지문이다. |
| `status` | `Literal["reused", "reviewed", "failed", "missing"]` | 기존의 일치하는 성공·이번에 확인한 성공·유효한 실패·미검수 중 하나다. |
| `reason` | `Literal["success", "failure", "no_policy", "new_unit", "content", "policy", "unreviewed"]` | 성공과 실패 외에는 정책 미설정·단위 추가·내용 변경·정책 변경·그 밖의 미검수를 구별한다. |
| `failure_id` | `str \| None` | 현재 상태 계산에 쓰인 검수 실패 표시다. |
| `failure_code` | `str \| None` | 일치하는 마지막 실패의 사유 코드다. |

## 필드 간 제약

- 실패와 미검수의 합은 현재 평가의 미검수 단위 수다. 실패만 오류 ID·코드를 갖는다.
- 현재 평가가 유효하다고 인정한 성공만 표시한다. 지침 1·2는 같은 단위·내용·정책의 성공을 우선한다. 지침 3·4·5는 마지막 결과와 현재 확인 요청의 범위·지문까지 확인한다. 같은 조합의 새 기록으로 성공하면 reviewed, 이전 성공 기록을 그대로 쓰면 reused다.

## 생성·변경 규칙

선언 순서로 할당한다. 생성자는 타입이나 필드 관계를 자동 검사하지 않는다. 이 자료를 만드는 함수가 제약을 보장한다. 같은 타입의 필드 전체로 비교하며, 내부 참조도 변경하지 않는다. 해시할 수 없는 필드가 있으면 객체를 키로 사용하지 않는다.

## 상태·외부 변화

메모리에서만 보유한다. 생성·비교는 파일에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../01-state/design.md](../../01-state/design.md) | 유효 검수와 실패 표시 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 실패 뒤 성공 | 같은 내용과 정책 | 성공으로 분류하고 실패 수에 포함하지 않는다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 02 지침 3 | 같은 조합의 성공 뒤 실패 또는 확인 범위 변경 | 각각 유효한 실패 또는 미검수로 분류한다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
