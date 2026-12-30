# spec_parser.review.preview_evidence._options 설계

상위 [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.preview_evidence._options`
- 구현 위치: [../../../../../../../src/spec_parser/review/preview_evidence.py](../../../../../../../src/spec_parser/review/preview_evidence.py)
- 동작: 해당 지적의 수정 전 근거 후보를 정한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 실행 환경을 따른다. 호출할 때 필요한 값은 아래 매개변수로 받는다.

## 참조 계약

- [../design.md](../design.md) · 수정 전 원문 조각과 지적별 근거 대조
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) · 원문 쪽·위치·문자 ID·전사·역할·회전
- [../../../01-types/04-issue/design.md](../../../01-types/04-issue/design.md) · 개별 지적의 대상과 근거
- [../05-_in_target/design.md](../05-_in_target/design.md) · 쪽과 사각형에 속하는 조각을 구분한다.

## 사용 조건과 보장

- 사용 전 조건: 아래 매개변수에 지정한 값과 참조 계약을 따른다.
- 정상 완료 시 보장: 대상 순서의 중복 없는 원문 조각을 반환한다. 조각이 없으면 빈 튜플이다.
- 실패 시 보장: 저장·렌더링을 하지 않는다. 계약에 맞지 않는 입력의 오류를 호출자에게 전달한다.
- 호출자 책임: 검사에 실패한 중간 값을 결과에 포함하지 않는다.

## 호출 정의

```python
def _options(
    issue: Issue,
    locations: dict[tuple[str | int, int | None, int | None], tuple[Fragment, ...]],
) -> tuple[Fragment, ...]:
```

암묵적으로 전달되는 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `issue` | `Issue` | 위치 또는 이름 | 현재 대상과 근거를 가진 지적 |
| `locations` | `dict[tuple[str \| int, int \| None, int \| None], tuple[Fragment, ...]]` | 위치 또는 이름 | 객체·셀·쪽별 수정 전 원문 조각 |

## 반환값

`tuple[Fragment, ...]` · 대상 순서의 중복 없는 원문 조각을 반환한다. 조각이 없으면 빈 튜플이다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | 원문 쪽·위치·문자 ID·전사·역할·회전 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../../01-types/04-issue/design.md](../../../01-types/04-issue/design.md) | 개별 지적의 대상과 근거 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../05-_in_target/design.md](../05-_in_target/design.md) | 쪽과 사각형에 속하는 조각을 구분한다. | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |

## 상세 동작

1. 각 대상에서 ID 또는 쪽 번호와 선택적 행·열을 꺼낸다. 정확한 키로만 조회하고 셀 키를 부모 표로 대체하지 않는다.
2. 쪽 단위이면 쪽과 영역의 겹침을 검사한다. 문자 ID를 특정한 지적은 해당 문자를 포함한 조각으로 제한한다.
3. 같은 조각은 처음 나온 한 건만 남긴다. 지적에 저장된 근거를 다른 대상의 조각으로 보충하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _options-1 오연결 | 옆 칸의 조각과 같은 쪽의 다른 문자 | 대상 후보에서 제외한다. | 기준 위치와 문자 ID를 대조한다. |
