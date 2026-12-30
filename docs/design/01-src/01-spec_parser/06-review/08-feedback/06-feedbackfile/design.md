# spec_parser.review.feedback.FeedbackFile 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 자료형(dataclass)
- 이름: `spec_parser.review.feedback.FeedbackFile`
- 구현 위치: [../../../../../../../src/spec_parser/review/feedback.py](../../../../../../../src/spec_parser/review/feedback.py)
- 용도: 한 입력의 출처와 결과를 남기고 정상 빈 파일과 제외 파일을 구분한다.
- Python 버전: 3.12 가상환경

## 참조 계약

- [../design.md](../design.md)의 ‘결과 형식’과 ‘파일·판본·행 사이의 연결’에서 출처와 보존 범위를 정한다.
- [../03-feedbackproblem/design.md](../03-feedbackproblem/design.md)의 첫 실패와 그 위치를 파일당 최대 하나 보관한다.
- [../05-feedbackmatch/design.md](../05-feedbackmatch/design.md)의 행별 대조 결과를 입력 순서로 모은다.

## 사용 조건과 보장

- 사용 전 조건: 입력 순번과 경로가 확정되었고 해당 파일의 첫 실패 또는 모든 행의 현재 판정이 준비되었다.
- 정상 완료 시 보장: 입력별 지문과 원래 행 수를 확인 가능한 범위까지 기록한다. 파일 단위 제외 시 행별 채택 결과를 남기지 않는다.
- 실패 시 보장: 필수 인자 누락·중복 등 잘못된 호출은 `TypeError`로 실패한다. 입력과 외부 자료는 그대로다. 타입 주석과 의미 제약을 자동 생성자가 검사하지는 않는다.
- 사용자 책임: 다른 파일을 집계해도 출처를 입력 순번·지문·행 번호로 역추적할 수 있게 유지한다.

## 선언·생성 설정

```python
@dataclass(frozen=True, slots=True)
class FeedbackFile:
    number: int
    path: Path
    sha256: str | None
    scope: Literal["edition", "cells", "source"] | None
    bundle: str | None
    screen_sha256s: tuple[str, ...]
    entry_count: int | None
    rows: tuple[FeedbackMatch, ...]
    problem: FeedbackProblem | None
```

- 생성자: 선언 순서대로 모든 필드를 위치 또는 이름으로 받는 자동 생성자다. `None`을 허용한 자리도 생략하지 않는다.
- 생성 기능: Python 3.12의 `init=True, repr=True, eq=True, order=False, unsafe_hash=False`를 적용한다. 직접 작성한 메서드와 상속 필드는 없다.
- 변경·저장 방식: `frozen=True, slots=True, weakref_slot=False`다. 별도 인스턴스 사전 없이 선언한 슬롯에 보관한다.
- 호출·패턴 대응: `kw_only=False, match_args=True`다. 위치 패턴은 필드 선언 순서를 따른다.

## 필드

모두 인스턴스에 저장하는 필수 인자다. 기본값과 `default_factory`가 없고 고정 상수를 대신 넣지 않는다. 모든 필드가 생성·표시·동등 비교에 참여하고 해시 참여는 비교 설정을 따른다. 정렬 연산은 생성하지 않는다.

| 이름 | 타입 | 의미 | 제약 |
| --- | --- | --- | --- |
| `number` | `int` | 입력 파일 순번 | 1부터 센다. 같은 경로를 두 번 지정해도 다른 번호를 준다. |
| `path` | `Path` | 지정한 답변 파일 | 작업자가 선택한 로컬 절대경로다. |
| `sha256` | `str \| None` | 입력 전체의 바이트 지문 | BOM을 포함한 64자리 소문자 16진수다. 읽기·크기 오류에만 `None`이다. |
| `scope` | `Literal["edition", "cells", "source"] \| None` | 출발 화면 범위 | 최상위 형식 통과 전에는 `None`이다. |
| `bundle` | `str \| None` | 출발 목록 식별자 | 형식 통과 후 비어 있지 않은 문자열이다. |
| `screen_sha256s` | `tuple[str, ...]` | 확인한 출발 화면 지문들 | 중복 없이 오름차순이다. 목록을 확정하지 못하면 빈 튜플이다. |
| `entry_count` | `int \| None` | 파일에 있던 행 수 | 최상위 형식 통과 후에는 0 이상의 정수다. |
| `rows` | `tuple[FeedbackMatch, ...]` | 행별 대조 결과 | 파일 전체 통과 시 입력과 같은 순서다. 제외 시 항상 빈 튜플이다. |
| `problem` | `FeedbackProblem \| None` | 처음 발견한 제외 사유 | 유효 파일은 빈 파일을 포함해 `None`이다. |

## 필드 간 제약

- `scope, bundle, entry_count`는 함께 채우거나 함께 `None`으로 둔다. 발행 목록이 확인된 뒤 행 검사에서 실패해도 화면 지문과 행 수를 보존한다.
- `problem=None`일 때만 `rows`의 길이가 유효 입력 건수다. 그 길이는 `entry_count`와 같고 행 번호는 1부터 연속이다. 빈 파일은 이전 의견을 삭제하지 않는다.
- 제외 파일은 잘못된 행 앞의 정상 행도 전달하지 않는다. 현재 저장본 조회 차단은 파일 제외가 아니다.

## 생성·변경 규칙

1. 입력 판정자가 확인한 파일 메타데이터를 보존하고 오류나 최종 행을 한 번에 전달한다. 정상 행 일부만 담은 중간 결과를 공개하지 않는다.
2. 자동 생성자는 인자를 선언 순서대로 저장한다. 복사·정규화·후처리를 하지 않으므로 같은 객체를 넘긴 경우에만 참조를 공유한다.
3. 생성 후 필드 재대입과 삭제는 `FrozenInstanceError`로 거절한다. 참조한 객체의 내부 값도 변경하지 않는다.
4. 같은 클래스의 모든 필드로 동등성을 비교한다. 행에 사전이 포함될 수 있어 해시 가능성을 보장하지 않는다. 동일 파일을 구분할 때 입력 순번을 사용한다.

## 외부 형식

[../design.md](../design.md)의 답변 파일 한 개와 대응하는 메모리 결과다. 입력 경로, 바이트 지문, 화면 지문과 제외 사유를 원본 파일에 쓰지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../design.md](../design.md) | ‘결과 형식’과 ‘파일·판본·행 사이의 연결’에서 출처와 보존 범위를 정한다. | 형식과 값 계약 확정 | 자료형 구현 전 |
| [../03-feedbackproblem/design.md](../03-feedbackproblem/design.md) | 첫 실패와 그 위치를 파일당 최대 하나 보관한다. | 값 계약과 선언 준비 | 필드 선언 전 |
| [../05-feedbackmatch/design.md](../05-feedbackmatch/design.md) | 행별 대조 결과를 입력 순서로 모은다. | 값 계약과 선언 준비 | 필드 선언 전 |

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| FF-1 빈 파일 | 0행 유효 파일 두 번과 잘못된 JSON | 번호는 1·2·3, 첫 둘은 정상 0행, 마지막은 행 수 미확정이다. | 경로·파일 지문 중복과 `problem`을 비교한다. |
| FF-2 마지막 행 오류 | 2행 중 마지막 참조가 변조됨 | 행 수 2와 화면 지문은 있고 채택 행은 0개다. | 행 배열과 오류 위치를 확인한다. |
| FF-3 한 판 차단 | 두 판 중 한 판의 경로가 없음 | 두 행과 각 판정이 있고 파일 오류는 없다. | 원래 파일과 행 순서를 비교한다. |
| FF-4 생성·불변 | 최소 유효 인자 전부, 마지막 필드 생략, 생성 후 첫 필드 재대입 | 위치·이름 호출 결과가 같고 생략은 `TypeError`, 재대입은 `FrozenInstanceError`다. 원래 값은 유지된다. | 두 호출 결과와 필드 순서, 예외 전후 값을 비교한다. |
