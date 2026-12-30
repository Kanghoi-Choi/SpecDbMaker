# spec_parser.review.extended.extended_plan 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.review.extended.extended_plan`이고 구현 위치는 [../../../../../../../src/spec_parser/review/extended.py](../../../../../../../src/spec_parser/review/extended.py)이다.
- 머리글과 한 쪽의 추가 확인, 인접한 두 쪽의 경계 확인을 한 번씩 배정한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/34-unit/design.md](../../../01-types/34-unit/design.md)에서 단위 구성과 본문 지문 계약을 따른다.
- [../../../01-types/27-documentdata/design.md](../../../01-types/27-documentdata/design.md)에서 현재 문서와 위치 계약을 따른다.
- [../../24-content_checks/09-content_checks/design.md](../../24-content_checks/09-content_checks/design.md)에서 확장할 원문 대조 후보 계약을 따른다.
- [../../21-automatic/03-check_plan/design.md](../../21-automatic/03-check_plan/design.md)에서 기존 머리글 배정 계약을 따른다.
- [../../21-automatic/02-_owners/design.md](../../21-automatic/02-_owners/design.md)에서 위치별 소유자 계약을 따른다.
- [../../19-targets/01-checktarget/design.md](../../19-targets/01-checktarget/design.md)에서 대조 범위와 원문 확인 자료 계약을 따른다.
- [../01-_attached/design.md](../01-_attached/design.md)에서 다른 요소에 걸친 연결 여부 계약을 따른다.
- [../02-_boundary/design.md](../02-_boundary/design.md)에서 한 경계의 대조 단위 생성 계약을 따른다.
- [../../33-linked/04-linked_targets/design.md](../../33-linked/04-linked_targets/design.md)에서 연결된 경계의 원문 범위와 대조 순서 계약을 따른다.

## 사용 조건과 보장

- 사용 전 현재 문서와 대상을 검사하고 전체 쪽·병합 단위를 기존 방식으로 준비한다. 이미 배정한 경계 단위를 중복 입력하지 않는다.
- 추가할 경계 단위 튜플과 검수 단위 ID별 전체 확인 계획을 반환한다.
- 확인 근거가 겹치거나 부족한 항목은 배정하지 않는다. 현재 문서·단위 자체의 계약 위반과 예상 밖 오류는 전파한다.
- 검수 정책 선택과 성공·오류·현재 응답의 유효성, 상태와 승인 판단은 호출자가 담당한다.

## 호출 정의

```python
def extended_plan(
    document: DocumentData, units: tuple[Unit, ...], *, linked: bool = False,
) -> tuple[tuple[Unit, ...], dict[str, tuple[CheckTarget, ...]]]:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `document` | `DocumentData` | 위치 또는 이름 | 현재 미변조 문서와 원래 파서 지적 |
| `units` | `tuple[Unit, ...]` | 위치 또는 이름 | 정렬된 기존 쪽·병합 단위 전체 |

### 기본값이 있는 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `linked` | `bool` | 이름 전용 | 지침 5에서만 같은 쪽의 관련 문구까지 남김없이 대조한다. 기본값은 선언할 때 정한 `False`이다. |

## 반환값

반환 타입은 `tuple[tuple[Unit, ...], dict[str, tuple[CheckTarget, ...]]]`이다. 추가할 경계 단위 튜플과 검수 단위 ID별 전체 확인 계획을 반환한다.

## 상태·외부 변화

새 목록을 만든다. 원래 단위의 읽기 전용 JSON 값을 참조하며 입력을 변경하지 않는다. 파일·환경 변수·네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/34-unit/design.md](../../../01-types/34-unit/design.md) | 단위 구성과 본문 지문 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/27-documentdata/design.md](../../../01-types/27-documentdata/design.md) | 현재 문서와 위치 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../24-content_checks/09-content_checks/design.md](../../24-content_checks/09-content_checks/design.md) | 확장할 원문 대조 후보 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../21-automatic/03-check_plan/design.md](../../21-automatic/03-check_plan/design.md) | 기존 머리글 배정 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../21-automatic/02-_owners/design.md](../../21-automatic/02-_owners/design.md) | 위치별 소유자 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../19-targets/01-checktarget/design.md](../../19-targets/01-checktarget/design.md) | 대조 범위와 원문 확인 자료 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../01-_attached/design.md](../01-_attached/design.md) | 다른 요소에 걸친 연결 여부 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../02-_boundary/design.md](../02-_boundary/design.md) | 한 경계의 대조 단위 생성 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../33-linked/04-linked_targets/design.md](../../33-linked/04-linked_targets/design.md) | 연결된 경계의 원문 범위와 대조 순서 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 추가 본문 후보가 없으면 기존 머리글 계획만 돌려준다. linked가 참이면 확인할 수 없는 연결 경계는 제외하고 나머지 연결 경계에는 관련 문구 전체를 포함한다. 거짓이면 기존처럼 외부 연결을 가진 경계를 제외한다.
2. 머리글 배정과 순서를 유지하고 유형·여러 단·경계 후보를 현재 지적 순서로 본다. 원문 쪽과 영역별 소유자가 각각 해당 대상에 하나로 연결되고 대응 페이지의 실제 요소 목록에도 포함되어야 한다.
3. 한 쪽 대조는 그 쪽의 기본 단위에 추가한다. 문헌의 다른 쪽에만 존재하는 항목이나 불분명한 연결은 포함하지 않는다.
4. 경계 대상은 연속한 양쪽이 모두 기본 검수 쪽이며 기본값에서는 양쪽의 요소가 독립적으로 확인 가능해야 한다. 연결 문구를 허용하면 확장된 후보의 모든 위치와 소유자도 같은 기준으로 검사한다. 같은 시작 쪽의 가능한 후보를 모아 오름차순으로 경계 단위를 하나씩 추가한다. 기존 단위를 변경하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 배정 | 여러 단·분류·머리글이 같은 쪽에 있고 설명 경계가 연속한 두 쪽에 있는 문서 | 중복 없이 원래 머리글 다음에 추가하며 경계만 별도 단위로 돌려준다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 02 기본 검수 | 머리글만 있거나 추가 후보가 없는 문서 | 추가 단위가 없고 머리글 배정은 같다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 03 호출 보류 | 기본값에서 소유자가 겹치는 좌표·범위 밖 쪽·다른 요소에서만 들어오는 참조 | 경계로 배정하지 않는다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 04 연결 허용 | 양쪽 중 한 쪽만 도입이 연결된 경우, 소유자 누락 | 전체 근거가 있으면 한 단위, 누락 시 배정하지 않는다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
