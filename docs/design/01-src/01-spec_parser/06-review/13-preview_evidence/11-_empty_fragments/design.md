# spec_parser.review.preview_evidence._empty_fragments 설계

상위 [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.preview_evidence._empty_fragments`
- 구현 위치: [../../../../../../../src/spec_parser/review/preview_evidence.py](../../../../../../../src/spec_parser/review/preview_evidence.py)
- 동작: 빈칸으로 바뀌는 기존 미판독 셀의 근거 보존을 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 실행 환경을 따른다. 호출할 때 필요한 값은 아래 매개변수로 받는다.

## 참조 계약

- [../design.md](../design.md) · 수정 전 원문 조각과 지적별 근거 대조
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) · 원문 쪽·위치·문자 ID·전사·역할·회전
- [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md) · 시작 행·열과 병합 범위·셀 상태

## 사용 조건과 보장

- 사용 전 조건: 아래 매개변수에 지정한 값과 참조 계약을 따른다.
- 정상 완료 시 보장: 원본문자 재확인이 필요한 미판독→빈칸의 기존 영역이다.
- 실패 시 보장: 확인할 수 없는 근거는 `CorrectionError`의 `INVALID_CORRECTION`과 해당 위치·사유로 거부한다. 검사 중 일부만 채택하지 않는다.
- 호출자 책임: 검사에 실패한 중간 값을 결과에 포함하지 않는다.

## 호출 정의

```python
def _empty_fragments(old: dict[tuple[str, int, int], Cell], new: dict[tuple[str, int, int], Cell]) -> set[Fragment]:
```

암묵적으로 전달되는 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `old` | `dict[tuple[str, int, int], Cell]` | 위치 또는 이름 | 기준 표의 셀 색인 |
| `new` | `dict[tuple[str, int, int], Cell]` | 위치 또는 이름 | 후보 표의 셀 색인 |

## 반환값

`set[Fragment]` · 원본문자 재확인이 필요한 미판독→빈칸의 기존 영역이다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | 원문 쪽·위치·문자 ID·전사·역할·회전 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md) | 시작 행·열과 병합 범위·셀 상태 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |

## 상세 동작

1. 각 미판독 셀에 대해 같은 키의 후보가 빈칸이면 기존 조각이 비어 있거나 달라졌는지 확인한다.
2. 조각이 빠지거나 변경됐으면 `CELL_EVIDENCE`로 거절한다. 그 외에는 이 조각들을 집합에 추가한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _empty_fragments-1 셀 보존 | 미판독에서 빈칸으로 바꾸며 조각 삭제 | 전체 거절 | 다른 칸을 함께 넣고 일부 통과가 없는지 대조한다. |
