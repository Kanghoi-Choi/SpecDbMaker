# spec_parser.review.preview_evidence._changed_target 설계

상위 [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.preview_evidence._changed_target`
- 구현 위치: [../../../../../../../src/spec_parser/review/preview_evidence.py](../../../../../../../src/spec_parser/review/preview_evidence.py)
- 동작: 처리할 지적의 실제 대상에 변경이 있는지 가린다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 실행 환경을 따른다. 호출할 때 필요한 값은 아래 매개변수로 받는다.

## 참조 계약

- [../design.md](../design.md) · 수정 전 원문 조각과 지적별 근거 대조
- [../../../01-types/04-issue/design.md](../../../01-types/04-issue/design.md) · 개별 지적의 대상과 근거
- [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md) · 시작 행·열과 병합 범위·셀 상태
- [../../../01-types/40-change/design.md](../../../01-types/40-change/design.md) · 컬렉션·키별 전체 값과 변경 방식
- [../05-_in_target/design.md](../05-_in_target/design.md) · 쪽과 사각형에 속하는 조각을 구분한다.
- [../20-_changed_parts/design.md](../20-_changed_parts/design.md) · 특정 위치의 변경으로 볼 수 있는 원문 조각만 추린다.
- [../03-_parts/design.md](../03-_parts/design.md) · 변경 대상 한 개가 실제로 보유한 원문 위치를 모은다.

## 사용 조건과 보장

- 사용 전 조건: 아래 매개변수에 지정한 값과 참조 계약을 따른다.
- 정상 완료 시 보장: 실제로 달라진 대상이 있으면 True다. 지문만 바뀐 인접 셀은 해당하지 않는다.
- 실패 시 보장: 정규화나 문자 대조에 실패하면 호출자에게 오류를 전달한다. 원본은 변경하지 않는다.
- 호출자 책임: 검사에 실패한 중간 값을 결과에 포함하지 않는다.

## 호출 정의

```python
def _changed_target(
    target: dict[str, JsonValue],
    pairs: tuple[tuple[Change, Change], ...],
    old: dict[tuple[str, int, int], Cell],
    new: dict[tuple[str, int, int], Cell],
    char_id: str | None,
    chars: dict[str, tuple[str, Box, int | None]],
) -> bool:
```

암묵적으로 전달되는 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `target` | `dict[str, JsonValue]` | 위치 또는 이름 | 검증한 지적의 대상 한 개 |
| `pairs` | `tuple[tuple[Change, Change], ...]` | 위치 또는 이름 | 수정 요청 순서의 객체별 이전 값과 요청 값 |
| `old` | `dict[tuple[str, int, int], Cell]` | 위치 또는 이름 | 기준의 셀 색인 |
| `new` | `dict[tuple[str, int, int], Cell]` | 위치 또는 이름 | 후보의 셀 색인 |
| `char_id` | `str \| None` | 위치 또는 이름 | 특정 문자 지적의 식별자, 그 외에는 None |
| `chars` | `dict[str, tuple[str, Box, int \| None]]` | 위치 또는 이름 | 대조한 물리 쪽의 ID별 글자·표시 영역·회전 |

## 반환값

`bool` · 실제로 달라진 대상이 있으면 True다. 지문만 바뀐 인접 셀은 해당하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/04-issue/design.md](../../../01-types/04-issue/design.md) | 개별 지적의 대상과 근거 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md) | 시작 행·열과 병합 범위·셀 상태 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../../01-types/40-change/design.md](../../../01-types/40-change/design.md) | 컬렉션·키별 전체 값과 변경 방식 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../05-_in_target/design.md](../05-_in_target/design.md) | 쪽과 사각형에 속하는 조각을 구분한다. | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../20-_changed_parts/design.md](../20-_changed_parts/design.md) | 특정 위치의 변경으로 볼 수 있는 원문 조각만 추린다. | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../03-_parts/design.md](../03-_parts/design.md) | 변경 대상 한 개가 실제로 보유한 원문 위치를 모은다. | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |

## 상세 동작

1. 셀 대상은 정확한 ID·시작 행·열의 전후 셀을 비교한다. 기존 셀이 있어야 하고 후보가 여전히 미판독이면 변경으로 인정하지 않는다.
2. 객체 ID 지적은 해당 객체의 실제 변경을 확인한다. 쪽 전체 지적은 해당 쪽 자체 또는 그 쪽을 포함한 객체의 변경을 허용한다. 사각형 또는 문자 단위 지적은 바뀐 조각과 위치가 겹쳐야 하고 문자 ID가 있으면 조각에 그 ID가 있어야 한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _changed_target-1 같은 표 | 오른쪽 칸만 수정하고 왼쪽 지적 처리 | False | 서로 다른 셀의 전후 값을 대조한다. |
| _changed_target-2 같은 쪽 | 다른 칸 또는 인쇄 번호만 수정하고 글자의 문제 처리 | 해당 문자와 무관하므로 거절 | 문자 지적, 쪽 전체 지적, 변경 위치를 분리해 대조한다. |
| _changed_target-3 세부 위치 | 한 문단에 여러 쪽의 문자와 잘린 첫 글자가 있음 | 다른 글자나 연결 관계만 바꾸면 첫 글자의 fixed는 실패한다. | 처리 대상과 바뀐 원문 조각의 겹침을 대조한다. |
