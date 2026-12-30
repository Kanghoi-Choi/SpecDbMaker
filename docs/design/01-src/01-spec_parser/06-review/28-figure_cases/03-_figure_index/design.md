# spec_parser.review.figure_cases._figure_index 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.review.figure_cases._figure_index`이고 구현 위치는 [../../../../../../../src/spec_parser/review/figure_cases.py](../../../../../../../src/spec_parser/review/figure_cases.py)이다.
- 현재 구조와 지적, 실패 쪽 및 다른 원문 소유자의 위치를 함께 색인한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/44-snapshot/design.md](../../../01-types/44-snapshot/design.md)에서 검수 기록과 문서 계약을 따른다.
- [../../../01-types/39-assessment/design.md](../../../01-types/39-assessment/design.md)에서 열린 지적과 검수 상태 계약을 따른다.
- [../../../01-types/04-issue/design.md](../../../01-types/04-issue/design.md)에서 지적의 대상과 근거 계약을 따른다.
- [../02-_figureindex/design.md](../02-_figureindex/design.md)에서 판 전체의 소유·충돌·이력 계약을 따른다.
- [../../21-automatic/04-_related/design.md](../../21-automatic/04-_related/design.md)에서 다른 대상과의 참조 계약을 따른다.
- [../../21-automatic/05-_conflict_index/design.md](../../21-automatic/05-_conflict_index/design.md)에서 지적이 가리키는 범위 계약을 따른다.
- [../../17-handoff/09-_units/design.md](../../17-handoff/09-_units/design.md)에서 검수 실패 및 미검수 계약을 따른다.
- [../04-_source_index/design.md](../04-_source_index/design.md)에서 조각과 원문 문자 참조 계약을 따른다.

## 사용 조건과 보장

- 사용 전 한 판의 검수 기록과 문서가 같은 버전이어야 한다. 내부 함수에는 검증된 판의 원문 위치·ID·지적을 넘긴다.
- 같은 판에서만 사용하는 조회용 자료를 반환한다.
- 하나의 그림에 귀속할 수 없으면 해당 후보를 제외한다. 입력 무결성 오류는 ReviewError로 전파한다.
- 호출자가 앞뒤 원문 및 캡션과 그림 안의 글자를 모두 보여 주고, 사람이 확인한 각 그림과 판단 근거만 후속 절차에 전달한다.

## 호출 정의

```python
def _figure_index(
    snapshot: Snapshot, current: Assessment, active: tuple[Issue, ...],
) -> _FigureIndex:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `snapshot` | `Snapshot` | 위치 또는 이름 | 한 판의 검수 기록과 현재 문서 |
| `current` | `Assessment` | 위치 또는 이름 | 현재 검수 평가 |
| `active` | `tuple[Issue, ...]` | 위치 또는 이름 | 현재 구조 검증이 반환한 지적 |

## 반환값

반환 타입은 `_FigureIndex`이다. 같은 판에서만 사용하는 조회용 자료를 반환한다.

## 상태·외부 변화

문서·원문 조각·지적·지문과 기존 판독 및 승인 기록을 변경하지 않는다. 파일·네트워크 접근이나 AI 호출이 없다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/44-snapshot/design.md](../../../01-types/44-snapshot/design.md) | 검수 기록과 문서 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/39-assessment/design.md](../../../01-types/39-assessment/design.md) | 열린 지적과 검수 상태 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/04-issue/design.md](../../../01-types/04-issue/design.md) | 지적의 대상과 근거 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../02-_figureindex/design.md](../02-_figureindex/design.md) | 판 전체의 소유·충돌·이력 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../21-automatic/04-_related/design.md](../../21-automatic/04-_related/design.md) | 다른 대상과의 참조 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../21-automatic/05-_conflict_index/design.md](../../21-automatic/05-_conflict_index/design.md) | 지적이 가리키는 범위 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../17-handoff/09-_units/design.md](../../17-handoff/09-_units/design.md) | 검수 실패 및 미검수 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../04-_source_index/design.md](../04-_source_index/design.md) | 조각과 원문 문자 참조 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 승인 여부와 별도로 모든 기록 및 활성 지적을 ID별로 모으고 이전에 사람이 다룬 지적을 구분한다. 미검수와 실패를 구분하고 실패 단위의 모든 원문 쪽, 추출 실패와 대상 밖 쪽을 별도로 둔다.
2. 대상·후보·좌표상 겹치는 다른 지적과 관계가 있는 절·병합·자산을 각각 기록한다. 캡션 미연결·모호·변형 또는 전체 쪽 참조가 남은 쪽 번호도 따로 둔다.
3. 하나의 소속을 확인할 수 없거나 미확정인 조상을 포함한 경로, 독립되지 않은 요소는 제외 대상으로 표시한다. 자산 참조를 세고 원문 조각 참조를 색인한다. TCG의 제목 없는 상자에는 독립된 메서드와 해설이 있을 수 있다. Figure 표제가 있는 경우에도 Calculation·Definition·Granularity가 제목에 들어 있으면 계산식과 조건문을 별도로 읽을 수 있도록 보류한다. 비교할 때 공백과 대소문자 차이만 없앤다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 현재 입력 | 한 쪽 검수 실패, 한 개는 미검수, 타 요소의 공유 자산 | 실패 쪽만 제한하고 자산이 겹친 경우는 식별한다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 02 재실행 | 동일 판, 과거의 처리와 새 평가 | 이전 결정은 그대로 보호한다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 03 본문 상자 | TCG의 무제목 해설·메서드 또는 Figure로 인쇄한 계산식과 단위 결정 기준 | 별도 확인 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
