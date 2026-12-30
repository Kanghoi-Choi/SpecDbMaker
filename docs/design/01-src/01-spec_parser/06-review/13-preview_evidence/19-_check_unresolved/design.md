# spec_parser.review.preview_evidence._check_unresolved 설계

상위 [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.preview_evidence._check_unresolved`
- 구현 위치: [../../../../../../../src/spec_parser/review/preview_evidence.py](../../../../../../../src/spec_parser/review/preview_evidence.py)
- 동작: 원래 활성 미확정이 같은 위치에서 실제로 사라졌는지 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 실행 환경을 따른다. 호출할 때 필요한 값은 아래 매개변수로 받는다.

## 참조 계약

- [../design.md](../design.md) · 수정 전 원문 조각과 지적별 근거 대조
- [../../../04-structure/04-__init__/01-validate_document/design.md](../../../04-structure/04-__init__/01-validate_document/design.md) · 현재 구조 미확정 지적
- [../../../01-types/04-issue/design.md](../../../01-types/04-issue/design.md) · 개별 지적의 대상과 근거
- [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md) · 시작 행·열과 병합 범위·셀 상태
- [../../../01-types/27-documentdata/design.md](../../../01-types/27-documentdata/design.md) · 판독 문서가 가진 객체와 원문 조각
- [../../../01-types/40-change/design.md](../../../01-types/40-change/design.md) · 컬렉션·키별 전체 값과 변경 방식
- [../18-_same_problem/design.md](../18-_same_problem/design.md) · 활성 미확정의 대상과 병합 뒤의 범위를 비교한다.

## 사용 조건과 보장

- 사용 전 조건: 아래 매개변수에 지정한 값과 참조 계약을 따른다.
- 정상 완료 시 보장: 처리하려는 미확정이 사라진 경우에만 반환한다.
- 실패 시 보장: 확인할 수 없는 근거는 `CorrectionError`의 `INVALID_CORRECTION`과 해당 위치·사유로 거부한다. 검사 중 일부만 채택하지 않는다.
- 호출자 책임: 검사에 실패한 중간 값을 결과에 포함하지 않는다.

## 호출 정의

```python
def _check_unresolved(
    original: DocumentData,
    candidate: DocumentData,
    corrections: CorrectionSet,
    issues: dict[str, Issue],
    old: dict[tuple[str, int, int], Cell],
    new: dict[tuple[str, int, int], Cell],
) -> None:
```

암묵적으로 전달되는 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `original` | `DocumentData` | 위치 또는 이름 | 현재 검증된 문서 |
| `candidate` | `DocumentData` | 위치 또는 이름 | 게시 전 후보 문서 |
| `corrections` | `CorrectionSet` | 위치 또는 이름 | 검사한 수정안 전체 |
| `issues` | `dict[str, Issue]` | 위치 또는 이름 | 선택한 지적의 이력과 현재 지적 |
| `old` | `dict[tuple[str, int, int], Cell]` | 위치 또는 이름 | 원본 셀 |
| `new` | `dict[tuple[str, int, int], Cell]` | 위치 또는 이름 | 후보 셀 |

## 반환값

`None` · 처리하려는 미확정이 사라진 경우에만 반환한다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../04-structure/04-__init__/01-validate_document/design.md](../../../04-structure/04-__init__/01-validate_document/design.md) | 현재 구조 미확정 지적 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../../01-types/04-issue/design.md](../../../01-types/04-issue/design.md) | 개별 지적의 대상과 근거 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md) | 시작 행·열과 병합 범위·셀 상태 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../../01-types/27-documentdata/design.md](../../../01-types/27-documentdata/design.md) | 판독 문서가 가진 객체와 원문 조각 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../../01-types/40-change/design.md](../../../01-types/40-change/design.md) | 컬렉션·키별 전체 값과 변경 방식 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../18-_same_problem/design.md](../18-_same_problem/design.md) | 활성 미확정의 대상과 병합 뒤의 범위를 비교한다. | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |

## 상세 동작

1. 이전 문서의 활성 구조 지적을 계산한다. 선택한 지적이 이력에만 남아 있으면 같은 필드·대상 또는 같은 원문 위치에 여전히 활성인 문제를 찾는다. 활성 연결이 없는 과거 이력은 이 추가 검사에서 제외한다.
2. 후보의 활성 구조 지적을 계산한다. 원래 활성인 미확정에는 rejected를 허용하지 않는다. 같은 지적이 후보에 옮겨 남아 있으면 이전 ID가 사라졌어도 STILL_OPEN으로 거절한다.
3. 검사가 끝나도 지적 이력을 바꾸거나 현재 저장본을 게시하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _check_unresolved-1 기각 | 기준에 미확정이 있는데 이번 수정으로 지우고 동시에 기각 | ACTIVE_REJECTION | 변경과 처리 순서를 대조한다. |
| _check_unresolved-2 ID 변경 | 위치 변경으로 지문만 달라진 미확정 | STILL_OPEN | 이전·후보에서 활성 지적을 따로 계산한다. |
| _check_unresolved-3 이력 | 같은 미확정의 과거 ID와 활성 ID 공존 | 이전 ID로도 기각하거나 미해결을 해결로 표시하지 않는다. | 활성 문제가 사라진 독립 과거 이력의 기각과 대조한다. |
