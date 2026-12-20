# spec_parser.review.triage.ReviewCase 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 자료형(dataclass)
- 이름: `spec_parser.review.triage.ReviewCase`
- 구현 위치: [../../../../../../../src/spec_parser/review/triage.py](../../../../../../../src/spec_parser/review/triage.py)
- 용도: 같은 대상에서 함께 읽을 지적과 원문 위치

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/design.md](../../../01-types/design.md)의 정규 JSON과 SHA-256 계산 규칙
- [../../../01-types/04-issue/design.md](../../../01-types/04-issue/design.md)의 `Issue` 확인이 필요한 항목
- [../../../01-types/39-assessment/design.md](../../../01-types/39-assessment/design.md)의 `Assessment` 현재 상태와 승인 근거 계산 결과

## 사용 조건과 보장

- 사용 전 조건: ID와 페이지 목록은 아래 제약에 맞추어 한 문서의 지적으로 구성한다.
- 정상 완료 시 보장: 정렬된 근거와 지적의 모든 ID를 보존한다.
- 실패 시 보장: 필수 인자 누락은 TypeError로 전달하며 외부 기록은 변경하지 않는다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 선언·생성 설정

```python
@dataclass(frozen=True, slots=True)
class ReviewCase:
    id: str
    pages: tuple[int, ...]
    object_ids: tuple[str, ...]
    issue_ids: tuple[str, ...]
    codes: tuple[str, ...]
    topics: tuple[str, ...]
```

- 상속 필드·직접 작성 메서드·기본값·기본 생성 함수가 없다. dataclass가 선언한 필드 순서로 생성자를 만든다. 모든 필드는 위치 또는 이름 인자이며 생략할 수 없다.
- init=True, repr=True, eq=True, order=False, unsafe_hash=False, frozen=True, slots=True, weakref_slot=False, kw_only=False, match_args=True를 적용한다.
- 모든 필드는 인스턴스에 저장하고 init·repr·compare 및 선언 순서의 __match_args__에 참여한다. hash 참여 여부는 compare를 따른다. 자동 생성 메서드의 동작은 이 설정을 따른다.

## 필드

| 필드 | 타입 | 의미·허용값 | 제공·접근 |
| --- | --- | --- | --- |
| `id` | `str` | 묶음 식별용 `case:`와 64자리 소문자 SHA-256 | 필수 인자, 생성 후 읽기 |
| `pages` | `tuple[int, ...]` | 대상과 현재 구조에서 찾은 1부터 시작하는 PDF 쪽 번호 | 필수 인자, 생성 후 읽기 |
| `object_ids` | `tuple[str, ...]` | 모든 대상을 확인한 섹션·요소 ID 집합 | 필수 인자, 생성 후 읽기 |
| `issue_ids` | `tuple[str, ...]` | 검토할 지적 ID 또는 검수 실패 ID | 필수 인자, 생성 후 읽기 |
| `codes` | `tuple[str, ...]` | 원래 코드 또는 단독 검수 실패를 표시하는 `REVIEW_FAILED` | 필수 인자, 생성 후 읽기 |
| `topics` | `tuple[str, ...]` | 검토 주제. 미확정 구조는 대상 필드에 따라 구분한다. | 필수 인자, 생성 후 읽기 |

## 필드 간 제약

각 튜플은 중복 없이 오름차순이다. `issue_ids`, `codes`, `topics`는 비울 수 없다. 소유자를 확정할 수 없으면 `object_ids`가 비고 `issue_ids`에는 하나만 들어간다. 위치를 알 수 없을 때는 `pages`도 비어 있다. 코드·주제는 합집합으로 지적별 짝은 원본 지적에서 확인한다. 묶음 ID는 목록 대조용으로만 사용한다.

## 생성·변경 규칙

1. 생산자는 필드 제약을 직접 확인하고 생성한다. 생성자는 필드의 타입과 의미를 재검증하지 않고 전달된 값을 복사 없이 보관한다.
2. 저장한 값은 내부 가변 항목까지 읽기로만 사용한다. 값이 달라지면 새 인스턴스를 만든다.
3. 동등성은 같은 자료형의 필드 전체를 비교한다. 순서 비교와 내장 hash 사용을 전제로 하지 않는다.

## 외부 형식

단독 조회 결과다. 정규 JSON으로 내보낼 때 필드 이름을 키로, 튜플을 배열로 표현한다. 기존 스냅숏에는 저장하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/design.md](../../../01-types/design.md) | 정규 JSON과 SHA-256 계산 규칙 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/04-issue/design.md](../../../01-types/04-issue/design.md) | `Issue` 확인이 필요한 항목 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/39-assessment/design.md](../../../01-types/39-assessment/design.md) | `Assessment` 현재 상태와 승인 근거 계산 결과 | 계약 확정·선언 준비 | 구현 착수 전 |

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| ReviewCase-01 필드·순서 | 두 지적과 하나의 요소, 2·3쪽 | 모든 튜플과 순서 보존 | 생성과 정규 JSON 대조 |
| ReviewCase-02 빈 위치 | 검수 실패 ID 1개, 위치와 소유자 없음 | 빈 튜플 두 개 유지 | 필드별 동등성 비교 |
| ReviewCase-03 불변 | 필드 누락, 생성 뒤 pages 대입 | 각각 TypeError, FrozenInstanceError | 예외와 기존 값 확인 |
