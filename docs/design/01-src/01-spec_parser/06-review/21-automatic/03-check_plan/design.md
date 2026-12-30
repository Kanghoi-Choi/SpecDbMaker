# spec_parser.review.automatic.check_plan 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.review.automatic.check_plan`이고 구현 위치는 [../../../../../../../src/spec_parser/review/automatic.py](../../../../../../../src/spec_parser/review/automatic.py)이다.
- 원문 위치를 모두 확인할 수 있는 단위에만 대상을 배정한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/27-documentdata/design.md](../../../01-types/27-documentdata/design.md)에서 문서 쪽과 요소 계약을 따른다.
- [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md)에서 칸과 중첩 표 계약을 따른다.
- [../../../01-types/24-section/design.md](../../../01-types/24-section/design.md)에서 절 소속 경로 계약을 따른다.
- [../../19-targets/01-checktarget/design.md](../../19-targets/01-checktarget/design.md)에서 현재 원문 대조 대상 계약을 따른다.
- [../../19-targets/11-header_checks/design.md](../../19-targets/11-header_checks/design.md)에서 표의 대조 근거 계약을 따른다.
- [../02-_owners/design.md](../02-_owners/design.md)에서 원문 위치 소유자 계약을 따른다.
- [../../../01-types/34-unit/design.md](../../../01-types/34-unit/design.md)에서 검수 단위 계약을 따른다.

## 사용 조건과 보장

- 사용 전 구조 검사와 검수 단위 구성을 마친 같은 문서의 자료를 준다.
- 문서에서 나타나는 순서를 유지한 단위별 확인 목록이다. 목록이 없는 단위는 호출 측에서 빈 튜플로 간주한다.
- 요청할 단위를 확정하지 못한 지적은 자동 처리에서 제외한다. 유효 기록으로 분류되기 전인 응답을 직접 넘기지 않는다.
- 호출자는 일치한 대상 중 현재 열려 있고 사람이 처리한 적 없는 ID만 해소한다. 승인과 실제 수정은 별도 호출에서 수행한다.

## 호출 정의

```python
def check_plan(document: DocumentData, units: tuple[Unit, ...]) -> dict[str, tuple[CheckTarget, ...]]:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `document` | `DocumentData` | 위치 또는 이름 | 문서와 파서가 남긴 지적 |
| `units` | `tuple[Unit, ...]` | 위치 또는 이름 | 현재 단위 순서의 검수 범위 |

## 반환값

반환 타입은 `dict[str, tuple[CheckTarget, ...]]`이다. 문서에서 나타나는 순서를 유지한 단위별 확인 목록이다. 목록이 없는 단위는 호출 측에서 빈 튜플로 간주한다.

## 상태·외부 변화

입력과 저장 내용을 변경하지 않는다. 재구성 가능한 판정과 호출 범위의 색인만 만든다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/27-documentdata/design.md](../../../01-types/27-documentdata/design.md) | 문서 쪽과 요소 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md) | 칸과 중첩 표 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/24-section/design.md](../../../01-types/24-section/design.md) | 절 소속 경로 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../19-targets/01-checktarget/design.md](../../19-targets/01-checktarget/design.md) | 현재 원문 대조 대상 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../19-targets/11-header_checks/design.md](../../19-targets/11-header_checks/design.md) | 표의 대조 근거 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../02-_owners/design.md](../02-_owners/design.md) | 원문 위치 소유자 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/34-unit/design.md](../../../01-types/34-unit/design.md) | 검수 단위 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 문서와 물리 표의 대조 대상을 얻는다. 지적이 없으면 빈 사전을 반환한다. 현재 단위·지적·위치의 소유자를 색인으로 만든다.
2. 해당 단위가 실제로 있으며 모든 쪽과 요소를 포함해야 한다. 원래 지적의 모든 위치가 그 표에만 속해야 한다. 연결이 모호한 대상은 포함하지 않는다.
3. 확인할 대상은 유효 AI 응답이나 사람 처리의 유무에 따라 바꾸지 않는다. 정책과 근거 지문은 요청 구성할 때 결합한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 대상 누락 | 이미지는 있으나 요소가 빠진 단위 | 선별하지 않음 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 02 일관성 | 한 대상의 유효 응답 또는 사람의 처리만 추가 | 동일한 계획 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
