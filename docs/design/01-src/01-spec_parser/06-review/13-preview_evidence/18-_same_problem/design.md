# spec_parser.review.preview_evidence._same_problem 설계

상위 [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.preview_evidence._same_problem`
- 구현 위치: [../../../../../../../src/spec_parser/review/preview_evidence.py](../../../../../../../src/spec_parser/review/preview_evidence.py)
- 동작: 활성 미확정의 대상과 병합 뒤의 범위를 비교한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 실행 환경을 따른다. 호출할 때 필요한 값은 아래 매개변수로 받는다.

## 참조 계약

- [../design.md](../design.md) · 수정 전 원문 조각과 지적별 근거 대조
- [../../../04-structure/04-__init__/01-validate_document/design.md](../../../04-structure/04-__init__/01-validate_document/design.md) · 현재 구조 미확정 지적
- [../../../01-types/04-issue/design.md](../../../01-types/04-issue/design.md) · 개별 지적의 대상과 근거
- [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md) · 시작 행·열과 병합 범위·셀 상태
- [../17-_same_position/design.md](../17-_same_position/design.md) · 다른 식별자로 옮긴 미확정의 원문 위치를 비교한다.

## 사용 조건과 보장

- 사용 전 조건: 아래 매개변수에 지정한 값과 참조 계약을 따른다.
- 정상 완료 시 보장: 같은 미확정 필드에서 대상이 유지되거나 바뀐 위치가 원래 문제와 이어지는지 나타낸다.
- 실패 시 보장: 확인할 수 없는 근거는 `CorrectionError`의 `INVALID_CORRECTION`과 해당 위치·사유로 거부한다. 검사 중 일부만 채택하지 않는다.
- 호출자 책임: 검사에 실패한 중간 값을 결과에 포함하지 않는다.

## 호출 정의

```python
def _same_problem(
    original: Issue,
    remaining: Issue,
    previous: set[str],
    old: dict[tuple[str, int, int], Cell],
    new: dict[tuple[str, int, int], Cell],
) -> bool:
```

암묵적으로 전달되는 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `original` | `Issue` | 위치 또는 이름 | 처리하려는 원래 활성 구조 지적 |
| `remaining` | `Issue` | 위치 또는 이름 | 후보에서 여전히 활성인 구조 지적 |
| `previous` | `set[str]` | 위치 또는 이름 | 기준의 활성 구조 지적 ID들 |
| `old` | `dict[tuple[str, int, int], Cell]` | 위치 또는 이름 | 기준의 시작 셀 |
| `new` | `dict[tuple[str, int, int], Cell]` | 위치 또는 이름 | 후보의 시작 셀 |

## 반환값

`bool` · 같은 미확정 필드에서 대상이 유지되거나 바뀐 위치가 원래 문제와 이어지는지 나타낸다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../04-structure/04-__init__/01-validate_document/design.md](../../../04-structure/04-__init__/01-validate_document/design.md) | 현재 구조 미확정 지적 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../../01-types/04-issue/design.md](../../../01-types/04-issue/design.md) | 개별 지적의 대상과 근거 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md) | 시작 행·열과 병합 범위·셀 상태 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../17-_same_position/design.md](../17-_same_position/design.md) | 다른 식별자로 옮긴 미확정의 원문 위치를 비교한다. | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |

## 상세 동작

1. 미확정 필드가 다르면 별도 문제다. 동일 대상이면 같은 문제다.
2. 같은 표에서 두 셀의 차지 범위가 행·열 양쪽에서 겹치면 병합·분할 뒤에도 같은 위치다. 원래 별개로 존재하던 다른 지적은 새 지적으로 보지 않는다. 과거 이력의 원래 시작 셀이 현재 없다면 저장된 조각과 대상 자체로 비교한다.
3. 새 식별자라면 두 지적의 원문 조각 중 같은 위치가 있는지 비교한다. 같은 표라는 이유만으로 문제를 합치지 않는다. 이력과 활성 지적을 짝지을 때는 이전 ID 집합을 비워 동일 위치의 다른 활성 ID도 검사한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _same_problem-1 병합 | 읽지 못한 셀을 여전히 읽지 못한 병합 칸 안에 넣음 | 같은 문제 | 행·열 구간의 교집합으로 판정한다. |
| _same_problem-2 구분 | 이웃 셀의 기존 미판독과 같은 요소의 다른 필드 | 별도 문제 | 대상과 필드가 다른 정상 수정을 대조한다. |
