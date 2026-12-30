# spec_parser.review.preview_evidence._check_one 설계

상위 [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.preview_evidence._check_one`
- 구현 위치: [../../../../../../../src/spec_parser/review/preview_evidence.py](../../../../../../../src/spec_parser/review/preview_evidence.py)
- 동작: 지적별 근거와 처리 결과를 한 건 대조한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 실행 환경을 따른다. 호출할 때 필요한 값은 아래 매개변수로 받는다.

## 참조 계약

- [../design.md](../design.md) · 수정 전 원문 조각과 지적별 근거 대조
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) · 원문 쪽·위치·문자 ID·전사·역할·회전
- [../../../01-types/41-resolution/design.md](../../../01-types/41-resolution/design.md) · 지적별 처리 방식과 근거
- [../../01-state/01-evaluate/design.md](../../01-state/01-evaluate/design.md) · 열린 지적과 근거·검수 상태
- [../../../01-types/04-issue/design.md](../../../01-types/04-issue/design.md) · 개별 지적의 대상과 근거
- [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md) · 시작 행·열과 병합 범위·셀 상태
- [../06-_options/design.md](../06-_options/design.md) · 해당 지적의 수정 전 근거 후보를 정한다.

## 사용 조건과 보장

- 사용 전 조건: 아래 매개변수에 지정한 값과 참조 계약을 따른다.
- 정상 완료 시 보장: 각 근거가 원래 위치와 일치하고 실제 처리 조건이 맞는 경우에만 반환한다.
- 실패 시 보장: 확인할 수 없는 근거는 `CorrectionError`의 `INVALID_CORRECTION`과 해당 위치·사유로 거부한다. 검사 중 일부만 채택하지 않는다.
- 호출자 책임: 검사에 실패한 중간 값을 결과에 포함하지 않는다.

## 호출 정의

```python
def _check_one(
    resolution: Resolution,
    issue: Issue,
    locations: dict[tuple[str | int, int | None, int | None], tuple[Fragment, ...]],
    after: Assessment,
) -> None:
```

암묵적으로 전달되는 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `resolution` | `Resolution` | 위치 또는 이름 | 사람이 선택한 처리와 근거 |
| `issue` | `Issue` | 위치 또는 이름 | 현재 대상과 근거를 가진 지적 |
| `locations` | `dict[tuple[str \| int, int \| None, int \| None], tuple[Fragment, ...]]` | 위치 또는 이름 | 객체·셀·쪽별 수정 전 원문 조각 |
| `after` | `Assessment` | 위치 또는 이름 | 예행 후보의 열린 지적과 상태 |

## 반환값

`None` · 각 근거가 원래 위치와 일치하고 실제 처리 조건이 맞는 경우에만 반환한다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | 원문 쪽·위치·문자 ID·전사·역할·회전 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../../01-types/41-resolution/design.md](../../../01-types/41-resolution/design.md) | 지적별 처리 방식과 근거 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../01-state/01-evaluate/design.md](../../01-state/01-evaluate/design.md) | 열린 지적과 근거·검수 상태 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../../01-types/04-issue/design.md](../../../01-types/04-issue/design.md) | 개별 지적의 대상과 근거 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md) | 시작 행·열과 병합 범위·셀 상태 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../06-_options/design.md](../06-_options/design.md) | 해당 지적의 수정 전 근거 후보를 정한다. | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |

## 상세 동작

1. 근거 후보와 선택 조각의 역할을 evidence로 통일해 비교한다. 하나라도 후보와 다르면 EVIDENCE_MISMATCH다.
2. reopen에서는 후보에 같은 ID가 다시 열려야 한다. 다른 처리에서는 열린 채로 남은 지적을 STILL_OPEN으로 거절한다. 특정 위치의 실제 변경은 PDF 대조 뒤에 따로 확인한다. 재검토 요청이 다시 열리지 않으면 NOT_REOPENED다.
3. 판단과 근거의 의미는 사람이 확인한다. 검사가 끝나도 PDF를 생성하거나 실제로 지적을 닫지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _check_one-1 위치 | 두 근거 중 하나만 맞는 처리 | 전체 거절 | 일치와 불일치 순서를 바꿔 대조한다. |
