# spec_parser.review.linked._expand 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.review.linked._expand`이고 구현 위치는 [../../../../../../../src/spec_parser/review/linked.py](../../../../../../../src/spec_parser/review/linked.py)이다.
- 원래 두 요소와 직접 연결된 문구의 범위와 전체 판독 순서를 하나의 확인 항목에 담는다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../19-targets/01-checktarget/design.md](../../19-targets/01-checktarget/design.md)에서 두 쪽 대조 후보와 위치·순서 계약을 따른다.
- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md)에서 문단·목록·수식과 연결 계약을 따른다.
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)에서 보이는 원문과 쪽·위치 계약을 따른다.
- [../../24-content_checks/02-_text_values/design.md](../../24-content_checks/02-_text_values/design.md)에서 표식과 전체 본문·원문 문자 검증 계약을 따른다.
- [../../24-content_checks/08-_index/design.md](../../24-content_checks/08-_index/design.md)에서 현재의 확정된 물리 요소와 원문 소유자 계약을 따른다.
- [../02-_neighbor/design.md](../02-_neighbor/design.md)에서 위치·방향과 인접성 계약을 따른다.
- [../05-_printed/design.md](../05-_printed/design.md)에서 지적 양쪽과 추가 문구의 표식·문자 번호 계약을 따른다.

## 사용 조건과 보장

- 사용 전 현재 검증한 문서와 그 문서의 본문 대조 후보를 사용한다. 중복 ID와 원문 손상은 입력 검증에서 다룬다.
- 연결된 문구의 위치부터 내용까지 포함한 linked_text 확인 항목을 돌려준다.
- 원문·관계가 맞지 않으면 ValueError, 누락된 키가 있으면 KeyError로 호출자에게 보류를 알린다.
- 해당 원문 쪽과 위치에 실제 단위가 있고 그 소유자가 하나인지 확인하고 배정·충돌·결과를 판정하는 일은 호출자가 맡는다.

## 호출 정의

```python
def _expand(
    target: CheckTarget, available: dict[str, Element], owners: dict[Fragment, Element | None],
    order: dict[str, int], links: dict[str, set[str]],
) -> CheckTarget:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `target` | `CheckTarget` | 위치 또는 이름 | 두 요소 중 하나 이상이 연결된 경계 후보 |
| `available` | `dict[str, Element]` | 위치 또는 이름 | 대상 절과 쪽에서 비교 가능한 요소 |
| `owners` | `dict[Fragment, Element \| None]` | 위치 또는 이름 | 현재 원문 조각별 단일 소유자 |
| `order` | `dict[str, int]` | 위치 또는 이름 | 현재 문서에서의 요소 순번 |
| `links` | `dict[str, set[str]]` | 위치 또는 이름 | 참조가 한 방향이라도 있는 두 요소의 양쪽 연결 목록 |

## 반환값

반환 타입은 `CheckTarget`이다. 연결된 문구의 위치부터 내용까지 포함한 linked_text 확인 항목을 돌려준다.

## 상태·외부 변화

순수하게 새 선별 결과만 만든다. 입력 문서와 지적을 바꾸지 않으며 파일·환경 변수·외부 서비스에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../19-targets/01-checktarget/design.md](../../19-targets/01-checktarget/design.md) | 두 쪽 대조 후보와 위치·순서 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md) | 문단·목록·수식과 연결 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | 보이는 원문과 쪽·위치 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../24-content_checks/02-_text_values/design.md](../../24-content_checks/02-_text_values/design.md) | 표식과 전체 본문·원문 문자 검증 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../24-content_checks/08-_index/design.md](../../24-content_checks/08-_index/design.md) | 현재의 확정된 물리 요소와 원문 소유자 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../02-_neighbor/design.md](../02-_neighbor/design.md) | 위치·방향과 인접성 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../05-_printed/design.md](../05-_printed/design.md) | 지적 양쪽과 추가 문구의 표식·문자 번호 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 지적 하나에 속한 인접한 두 쪽의 확정 문단·목록·수식만 사용한다. 기존 후보의 분리 판단과 두 요소의 종류·본문은 그대로 유지한다.
2. 현재 연결을 양쪽에서 따로 확인한다. 연결 상대의 본문·표식에 원문과 대응하는 전체 문자 근거가 있어야 한다. 각 조각의 원래 소유자와 범위 내부의 중복 문자도 확인한다. 양쪽 원래 요소와 추가 문구 모두 원문에서 쪽·순서·글자 수가 확실한 경우와 현재 파서의 목록 표식만 사용한다.
3. 원래 두 ID와 위치 뒤에 앞쪽, 다음 쪽 순서로 연결된 ID와 위치를 붙인다. 앞쪽은 intro와 문단의 종류 및 전체 본문, 다음 쪽은 detail과 목록·수식의 종류 및 전체 본문을 각각 세 문자열로 덧붙인다. 없는 쪽의 세 값은 모두 생략한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 양쪽 문구 | 앞쪽 목록의 직전 문단과 다음 쪽 문단 뒤 수식 | 원래 두 개에 intro와 detail 순서로 각각 한 개씩 추가 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 02 증거 | 중복 문자나 잘못된 매핑, 현재 소유자와 다른 조각 | 배정 보류 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 03 유형 | 표나 각주가 섞인 두 쪽 | 배정 보류 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
