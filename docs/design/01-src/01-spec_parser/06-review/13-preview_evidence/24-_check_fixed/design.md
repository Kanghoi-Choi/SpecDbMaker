# spec_parser.review.preview_evidence._check_fixed 설계

상위 [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.preview_evidence._check_fixed`
- 구현 위치: [../../../../../../../src/spec_parser/review/preview_evidence.py](../../../../../../../src/spec_parser/review/preview_evidence.py)
- 동작: 수정 처리와 실제로 달라진 대상을 연결한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 실행 환경을 따른다. 호출할 때 필요한 값은 아래 매개변수로 받는다.

## 참조 계약

- [../design.md](../design.md) · 수정 전 원문 조각과 지적별 근거 대조
- [../../../01-types/04-issue/design.md](../../../01-types/04-issue/design.md) · 개별 지적의 대상과 근거
- [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md) · 시작 행·열과 병합 범위·셀 상태
- [../../../01-types/40-change/design.md](../../../01-types/40-change/design.md) · 컬렉션·키별 전체 값과 변경 방식
- [../12-_changed_target/design.md](../12-_changed_target/design.md) · 처리할 지적의 실제 대상에 변경이 있는지 가린다.

## 사용 조건과 보장

- 사용 전 조건: 저장 묶음과 수정 후보는 해당 판본에서 검증한 값을 사용한다. 지적 식별자는 개별 지적 단위다.
- 정상 완료 시 보장: 적어도 한 지적 대상이 실제로 바뀌었을 때 반환한다.
- 실패 시 보장: 확인할 수 없는 근거는 `CorrectionError`의 `INVALID_CORRECTION`과 해당 위치·사유로 거부한다. 검사 중 일부만 채택하지 않는다.
- 호출자 책임: 검증된 현재 저장본을 사용하고 실제 PDF와 대조한 근거를 선택한다. 일치한다고 해석의 의미까지 자동 확정하지 않는다.

## 호출 정의

```python
def _check_fixed(
    issue: Issue,
    pairs: tuple[tuple[Change, Change], ...],
    old: dict[tuple[str, int, int], Cell],
    new: dict[tuple[str, int, int], Cell],
    chars: dict[str, tuple[str, Box, int | None]],
) -> None:
```

암묵적으로 전달되는 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `issue` | `Issue` | 위치 또는 이름 | 현재 대상과 근거를 가진 지적 |
| `pairs` | `tuple[tuple[Change, Change], ...]` | 위치 또는 이름 | 수정 요청 순서의 객체별 이전 값과 요청 값 |
| `old` | `dict[tuple[str, int, int], Cell]` | 위치 또는 이름 | 원래 셀들 |
| `new` | `dict[tuple[str, int, int], Cell]` | 위치 또는 이름 | 수정할 셀들 |
| `chars` | `dict[str, tuple[str, Box, int \| None]]` | 위치 또는 이름 | 대조한 물리 쪽의 ID별 글자·표시 영역·회전 |

## 반환값

`None` · 적어도 한 지적 대상이 실제로 바뀌었을 때 반환한다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/04-issue/design.md](../../../01-types/04-issue/design.md) | 개별 지적의 대상과 근거 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md) | 시작 행·열과 병합 범위·셀 상태 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../../01-types/40-change/design.md](../../../01-types/40-change/design.md) | 컬렉션·키별 전체 값과 변경 방식 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../12-_changed_target/design.md](../12-_changed_target/design.md) | 처리할 지적의 실제 대상에 변경이 있는지 가린다. | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |

## 상세 동작

1. 지적의 문자 ID가 문자열인지 확인한다. 특정하지 않은 경우에는 위치로만 대조한다.
2. 지적의 대상 중 실제 수정과 관련된 위치가 하나도 없으면 TARGET_UNCHANGED로 거절한다. 같은 쪽이나 표에서 바뀐 다른 조각은 근거가 되지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _check_fixed-1 다른 칸 | 표의 오른쪽만 바꾸고 왼쪽을 처리함 | 거절한다. | 두 칸의 개별 처리 결과를 비교한다. |
| _check_fixed-2 같은 조각 | AB에서 B만 출력에서 제거하고 A를 처리함 | 거절한다. | 반대 위치의 수정과 대조한다. |
