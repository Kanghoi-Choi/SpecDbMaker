# spec_parser.review.draft._combine 설계

상위 [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.draft._combine`
- 구현 위치: [../../../../../../../src/spec_parser/review/draft.py](../../../../../../../src/spec_parser/review/draft.py)
- 동작: 사람의 전체 변경과 자동 구성한 빈칸을 충돌 없이 결합한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 실행 환경을 따른다. 호출할 때 필요한 값은 아래 매개변수로 받는다.

## 참조 계약

- [../design.md](../design.md) · 사람이 선택한 검수 의견으로 한 판의 수정안 구성
- [../../../01-types/42-correctionset/design.md](../../../01-types/42-correctionset/design.md) · 한 판의 다섯 필드와 변경·처리 구조
- [../../../01-types/45-storedsnapshot/design.md](../../../01-types/45-storedsnapshot/design.md) · 기준 저장본의 판본과 원문
- [../07-_empty_change/design.md](../07-_empty_change/design.md) · 한 표에서 명시적으로 고른 칸만 빈칸으로 바꾼다.

## 사용 조건과 보장

- 사용 전 조건: 아래 매개변수에 지정한 값과 참조 계약을 따른다.
- 정상 완료 시 보장: 입력 변경 뒤에 표 ID 순서의 빈칸 교체를 더한다.
- 실패 시 보장: 입력·선택·변경 오류는 INVALID_CORRECTION의 경로와 사유를, 버전 차이는 STALE_SNAPSHOT을 전달한다. 부분 초안·게시·실제 승인은 없다.
- 호출자 책임: 검사에 실패한 중간 값을 결과에 포함하지 않는다.

## 호출 정의

```python
def _combine(
    base: StoredSnapshot,
    changes: tuple[Change, ...],
    empty: dict[str, set[tuple[int, int]]],
) -> tuple[Change, ...]:
```

암묵적으로 전달되는 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `base` | `StoredSnapshot` | 위치 또는 이름 | read_bundle로 확인한 현재 저장본과 원문 |
| `changes` | `tuple[Change, ...]` | 위치 또는 이름 | 사용자가 별도로 제공한 전체 변경 |
| `empty` | `dict[str, set[tuple[int, int]]]` | 위치 또는 이름 | 표 ID별 빈칸 선택 |

## 반환값

`tuple[Change, ...]` · 입력 변경 뒤에 표 ID 순서의 빈칸 교체를 더한다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/42-correctionset/design.md](../../../01-types/42-correctionset/design.md) | 한 판의 다섯 필드와 변경·처리 구조 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../../01-types/45-storedsnapshot/design.md](../../../01-types/45-storedsnapshot/design.md) | 기준 저장본의 판본과 원문 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../07-_empty_change/design.md](../07-_empty_change/design.md) | 한 표에서 명시적으로 고른 칸만 빈칸으로 바꾼다. | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |

## 상세 동작

1. 기준 요소를 색인하고 표별 선택을 표 ID순으로 교체 하나씩 구성한다. 표가 없으면 CELL_TARGET이다.
2. 입력 변경과 새 교체를 합친다. 컬렉션·키가 중복되면 DUPLICATE로 거절하고 덮어쓰지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _combine-1 충돌 | 한 표에 직접 변경과 빈칸 선택 | 한 요청 전체 거부 | 두 변경을 통합한 직접 변경과 비교한다. |
