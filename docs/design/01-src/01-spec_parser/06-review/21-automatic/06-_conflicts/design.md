# spec_parser.review.automatic._conflicts 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.review.automatic._conflicts`이고 구현 위치는 [../../../../../../../src/spec_parser/review/automatic.py](../../../../../../../src/spec_parser/review/automatic.py)이다.
- 현재 대상과 연결된 다른 지적 ID를 중복 없이 모은다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../19-targets/01-checktarget/design.md](../../19-targets/01-checktarget/design.md)에서 현재 원문 대조 대상 계약을 따른다.
- [../04-_related/design.md](../04-_related/design.md)에서 관련 대상 계약을 따른다.
- [../05-_conflict_index/design.md](../05-_conflict_index/design.md)에서 다른 지적의 참조와 위치 계약을 따른다.

## 사용 조건과 보장

- 사용 전 구조 검사와 검수 단위 구성을 마친 같은 문서의 자료를 준다.
- 정렬한 관련 지적 ID다.
- 요청할 단위를 확정하지 못한 지적은 자동 처리에서 제외한다. 유효 기록으로 분류되기 전인 응답을 직접 넘기지 않는다.
- 호출자는 일치한 대상 중 현재 열려 있고 사람이 처리한 적 없는 ID만 해소한다. 승인과 실제 수정은 별도 호출에서 수행한다.

## 호출 정의

```python
def _conflicts(
    target: CheckTarget,
    related: dict[str, set[str]],
    blocked: dict[str, set[str]],
    regions: dict[int, list[tuple[Box | None, str]]],
) -> tuple[str, ...]:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `target` | `CheckTarget` | 위치 또는 이름 | 현재 단위에 배정한 대상 |
| `related` | `dict[str, set[str]]` | 위치 또는 이름 | 현재 요소별 자기 자신·원래 표·절과 연결 요소의 ID |
| `blocked` | `dict[str, set[str]]` | 위치 또는 이름 | 현재 요소·원래 물리 표·절 ID에서 관련 지적 ID로 가는 색인 |
| `regions` | `dict[int, list[tuple[Box \| None, str]]]` | 위치 또는 이름 | 쪽별 지적 위치와 ID |

## 반환값

반환 타입은 `tuple[str, ...]`이다. 정렬한 관련 지적 ID다.

## 상태·외부 변화

입력과 저장 내용을 변경하지 않는다. 재구성 가능한 판정과 호출 범위의 색인만 만든다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../19-targets/01-checktarget/design.md](../../19-targets/01-checktarget/design.md) | 현재 원문 대조 대상 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../04-_related/design.md](../04-_related/design.md) | 관련 대상 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../05-_conflict_index/design.md](../05-_conflict_index/design.md) | 다른 지적의 참조와 위치 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 대상의 모든 요소에 연결된 ID를 참조하는 지적을 모은다. 같은 쪽 전체 또는 가로와 세로가 모두 양수만큼 겹치는 영역의 다른 지적도 포함한다.
2. 원래 확인 대상으로 함께 묶은 물리 지적은 제외하고 남은 ID를 정렬한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 같은 위치 | 요소가 달라도 AI 근거가 내부를 가리킴 | 충돌 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 02 경계 | 가로 또는 세로 경계만 닿음 | 영역 충돌 없음 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
