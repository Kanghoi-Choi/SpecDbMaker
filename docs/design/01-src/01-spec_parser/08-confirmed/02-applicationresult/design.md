# spec_parser.confirmed.ApplicationResult 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 자료형(dataclass)이다.
- 이름은 `spec_parser.confirmed.ApplicationResult`이고 구현 위치는 [../../../../../../src/spec_parser/confirmed.py](../../../../../../src/spec_parser/confirmed.py)이다.
- 취소·미반영·무변경·예상 세대 일치·확인 불가를 구분한다.
- Python 3.12의 dataclass 설정을 적용한다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../01-applicationreceipt/design.md](../01-applicationreceipt/design.md)에서 기대치 계약을 따른다.
- [../../01-types/47-outcome/design.md](../../01-types/47-outcome/design.md)에서 공개 결과와 오류 계약을 따른다.

## 사용 조건과 보장

- 사용 전 보존할 원본과 별도 사본의 절대경로, 사본에서 계산한 미리보기와 원래 수정 바이트를 준비한다.
- 취소·미반영·무변경·예상 세대 일치·확인 불가를 구분한다.
- 생성 중 실패하면 외부 상태를 변경하지 않는다.
- 호출자가 사람에게 사본 경로와 수정 전체를 제시한다. 동의 없이 반영하거나 미확인 결과를 자동 재시도하지 않는다.

## 선언·생성 설정

```python
@dataclass(frozen=True, slots=True)
class ApplicationResult:
    status: Literal["cancelled", "not_published", "unchanged", "published", "unknown"]
    receipt: ApplicationReceipt | None
    observed_id: str | None
    outcome: Outcome | None
```

직접 상속한 필드와 별도 메서드는 없다. `init=True, repr=True, eq=True, order=False, unsafe_hash=False`를 적용한다. `frozen=True, slots=True`로 대입을 막고 `weakref_slot=False, kw_only=False, match_args=True`로 선언 순서의 위치 인자와 패턴 대응을 허용한다.

## 필드

각 행은 필수 인스턴스 필드다. 자동 생성자에 위치 또는 이름으로 전달한다. 기본값과 팩터리가 없으며 전달받은 참조를 저장한다. 모든 필드가 생성자·동등 비교·표시·자동 해시 계산에 참여하고 정렬은 제공하지 않는다.

| 필드 | 타입 | 의미·제약 |
| --- | --- | --- |
| `status` | `Literal["cancelled", "not_published", "unchanged", "published", "unknown"]` | 해당 호출의 확인 결과다. |
| `receipt` | `ApplicationReceipt \| None` | 예상 ID 계산이 끝났을 때의 확인 정보다. 취소와 사전 검사 실패는 None이다. |
| `observed_id` | `str \| None` | 재개봉해 관찰한 ID다. 확인하기 전이거나 열지 못하면 None이다. |
| `outcome` | `Outcome \| None` | 공개 수정과 같은 결과 형식이다. 명시적 취소에서만 None이다. |

## 필드 간 제약

- 취소는 나머지 세 필드가 모두 None이다. 게시 전 실패와 미반영은 `not_published`이고 불확실하면 `unknown`과 `commit_state=unknown`을 준다.
- 예상대로 현재 세대가 확인되면 ID의 변경 여부로 `published`와 `unchanged`를 구별한다. `published`는 기대한 현재 내용이 확인됐다는 의미다. 동일한 내용을 게시한 프로세스를 추정하지 않는다.
- 두 성공 분류에서 열린 지적이 있으면 `partial`, 나머지는 `ok`다. 실제 승인과 재검수는 진행하지 않는다.

## 생성·변경 규칙

선언 순서로 할당한다. 생성자는 타입이나 필드 관계를 자동 검사하지 않는다. 이 자료를 만드는 함수가 제약을 보장한다. 같은 타입의 필드 전체로 비교하며, 내부 참조도 변경하지 않는다. 해시할 수 없는 필드가 있으면 객체를 키로 사용하지 않는다.

## 상태·외부 변화

메모리에서만 보유한다. 생성·비교는 파일에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../01-applicationreceipt/design.md](../01-applicationreceipt/design.md) | 기대치 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../01-types/47-outcome/design.md](../../01-types/47-outcome/design.md) | 공개 결과와 오류 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 취소 | 사람이 취소 | 자료 없음 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 02 불명 | 관찰할 수 없는 새 세대 | unknown과 읽기 전용 재확인 정보 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 03 성공 | 열린 지적이 남은 변경 | published와 partial | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
