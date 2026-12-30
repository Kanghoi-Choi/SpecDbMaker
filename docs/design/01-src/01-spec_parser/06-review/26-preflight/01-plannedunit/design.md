# spec_parser.review.preflight.PlannedUnit 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 자료형(dataclass)이다.
- 이름은 `spec_parser.review.preflight.PlannedUnit`이고 구현 위치는 [../../../../../../../src/spec_parser/review/preflight.py](../../../../../../../src/spec_parser/review/preflight.py)이다.
- 선택한 설정의 단위 하나에서 전송 여부와 측정 결과를 기록한다.
- Python 3.12의 dataclass 설정을 적용한다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/34-unit/design.md](../../../01-types/34-unit/design.md)에서 쪽·요소·본문 지문 계약을 따른다.
- [../../19-targets/01-checktarget/design.md](../../19-targets/01-checktarget/design.md)에서 항목별 판독 대상과 지적 계약을 따른다.

## 사용 조건과 보장

- 사용 전 무결성을 확인한 현재 저장본과 선택한 제공자의 실행 설정을 준비한다. 호출 중 설정이나 저장 자료를 직접 변경하지 않는다.
- 선택한 설정의 단위 하나에서 전송 여부와 측정 결과를 기록한다.
- 잘못된 설정은 CONFIG, 손상된 문서는 INTEGRITY로 ReviewError를 발생시킨다. 개별 렌더·크기 실패만 단위별 결과에 남기며 계약 밖의 예외는 전파한다.
- 같은 원본·버전·설정·렌더 환경에서 해석한다. 예상량은 사용 허가나 실제 과금 내역으로 쓸 수 없다. 원문 전송 허용 여부와 비용은 호출자가 확인한다.

## 선언·생성 설정

```python
@dataclass(frozen=True, slots=True)
class PlannedUnit:
    unit_id: str
    kind: Literal["page", "merge", "boundary"]
    content_hash: str
    pages: tuple[int, ...]
    element_count: int
    checks: tuple[tuple[str, int], ...]
    issue_count: int
    status: Literal["reused", "ready", "RENDER", "REQUEST_SIZE", "limit", "unmeasured", "outside"]
    request_bytes: int | None
    request_sha256: str | None
    selection_key: str | None = None
    section_anchor_pages: tuple[int, ...] | None = None
```

직접 상속한 필드와 별도 메서드는 없다. `init=True, repr=True, eq=True, order=False, unsafe_hash=False`를 적용한다. `frozen=True, slots=True`로 대입을 막고 `weakref_slot=False, kw_only=False, match_args=True`로 선언 순서의 위치 인자와 패턴 대응을 허용한다.

## 필드

마지막 두 필드만 생략할 수 있으며 기본값은 선언 시의 None이다. 나머지는 필수다. 모든 필드는 위치 또는 이름으로 전달하며 전달받은 참조를 저장하고 팩터리가 없다. 모든 필드가 생성자·동등 비교·표시·자동 해시 계산에 참여하고 정렬은 제공하지 않는다.

| 필드 | 타입 | 의미·제약 |
| --- | --- | --- |
| `unit_id` | `str` | 단위 ID |
| `kind` | `Literal["page", "merge", "boundary"]` | 요청 종류 |
| `content_hash` | `str` | 정규 단위 자료의 SHA-256 |
| `pages` | `tuple[int, ...]` | 전송 시 이미지로 포함할 모든 쪽의 오름차순 번호 |
| `element_count` | `int` | 단위 본문의 요소 개수 |
| `checks` | `tuple[tuple[str, int], ...]` | 지적 코드별 판독 대상 수를 코드 순으로 정렬한 쌍 |
| `issue_count` | `int` | 대조 대상에 연결된 원래 지적 수 |
| `status` | `Literal["reused", "ready", "RENDER", "REQUEST_SIZE", "limit", "unmeasured", "outside"]` | 선택 범위 밖 또는 범위 안에서의 재사용·준비·실패·상한·미측정 |
| `request_bytes` | `int \| None` | 전송 전 직렬화한 본문 바이트 수 |
| `request_sha256` | `str \| None` | 동일 본문 바이트의 SHA-256 소문자 16진 문자열 |
| `selection_key` | `str \| None` | 현재 정책과 단위 및 대조 근거에 따른 범위 지정용 지문. 범위 밖과 과거 형식은 None |
| `section_anchor_pages` | `tuple[int, ...] \| None` | 단위의 절 정보에서 제목의 기준 위치인 `anchor.page`를 모아 중복을 없앤 물리 쪽 오름차순. 관련 절이 없으면 빈 튜플, 이 필드를 제공하지 않던 형식이면 None |

## 필드 간 제약

- 명시한 범위 밖은 기존 성공 여부와 관계없이 outside다. 아래 상태는 범위 안에서만 구분한다. 선택 지문은 요청 본문 지문과 별개이며 이미지 측정 없이도 구한다.
- 선택한 정책으로 성공을 재사용하면 reused, 실제 렌더와 직렬화가 끝나 요청 크기가 상한 이내이면 ready다. 전송이 없고 서버 성공 여부는 알 수 없다.
- 크기 초과는 REQUEST_SIZE, 원문 렌더 실패는 RENDER다. 호출 수 상한 이후의 미검수는 limit, 그 전에 로컬 측정 상한에 걸리면 unmeasured다. 실제로 직렬화한 ready·REQUEST_SIZE만 바이트 수와 지문을 함께 가진다.
- 전체 지적 수와 판독 대상 개수는 다를 수 있다. 연결한 원래 지적을 각각 세며 이미 닫힌 지적도 포함한다. `pages`에는 문맥 확인을 위해 이미지로 전송할 쪽도 포함한다. 상위 절 제목과 위치는 해당 쪽 이미지가 빠져도 단위 자료에 들어갈 수 있다. 절 제목의 기준 위치와 전체 자료의 참조 범위는 구분한다.

## 생성·변경 규칙

선언 순서로 할당한다. 생성자는 타입이나 필드 관계를 자동 검사하지 않는다. 이 자료를 만드는 함수가 제약을 보장한다. 같은 타입의 필드 전체로 비교하며, 내부 참조도 변경하지 않는다. 해시할 수 없는 필드가 있으면 객체를 키로 사용하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/34-unit/design.md](../../../01-types/34-unit/design.md) | 쪽·요소·본문 지문 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../19-targets/01-checktarget/design.md](../../19-targets/01-checktarget/design.md) | 항목별 판독 대상과 지적 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 복수 지적 | 한 판독 대상에 머리글 지적 두 개 | 해당 코드 확인 수 1, 연결 지적 수 2다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 02 크기 초과 | 직렬화 후 한 바이트 초과 | 실제 바이트 수와 지문만 남고 전송 준비 수에는 넣지 않는다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 03 절 제목의 위치 | 8쪽 이미지에 2쪽 상위 절과 8쪽의 두 절, 과거 형식 | 이미지 (8,), 절 제목 (2, 8)이며 이전 생성자 인자는 유지되고 미제공 값은 None이다. | 단위 자료의 절과 생성자 결과를 대조한다. |
