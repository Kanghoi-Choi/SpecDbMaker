# spec_parser.review.draft._empty_change 설계

상위 [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.draft._empty_change`
- 구현 위치: [../../../../../../../src/spec_parser/review/draft.py](../../../../../../../src/spec_parser/review/draft.py)
- 동작: 한 표에서 명시적으로 고른 칸만 빈칸으로 바꾼다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 실행 환경을 따른다. 호출할 때 필요한 값은 아래 매개변수로 받는다.

## 참조 계약

- [../design.md](../design.md) · 사람이 선택한 검수 의견으로 한 판의 수정안 구성
- [../../../01-types/42-correctionset/design.md](../../../01-types/42-correctionset/design.md) · 한 판의 다섯 필드와 변경·처리 구조
- [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md) · 미판독·빈칸의 표기와 셀별 원문 조각

## 사용 조건과 보장

- 사용 전 조건: 아래 매개변수에 지정한 값과 참조 계약을 따른다.
- 정상 완료 시 보장: 원래 배치·다른 셀·원문 조각을 보존하는 전체 표 put 한 건이다.
- 실패 시 보장: 입력·선택·변경 오류는 INVALID_CORRECTION의 경로와 사유를, 버전 차이는 STALE_SNAPSHOT을 전달한다. 부분 초안·게시·실제 승인은 없다.
- 호출자 책임: 검사에 실패한 중간 값을 결과에 포함하지 않는다.

## 호출 정의

```python
def _empty_change(element: Element, positions: set[tuple[int, int]]) -> Change:
```

암묵적으로 전달되는 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `element` | `Element` | 위치 또는 이름 | 선택한 원래 표 요소 |
| `positions` | `set[tuple[int, int]]` | 위치 또는 이름 | 빈칸으로 확정할 서로 다른 셀의 시작 좌표 |

## 반환값

`Change` · 원래 배치·다른 셀·원문 조각을 보존하는 전체 표 put 한 건이다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/42-correctionset/design.md](../../../01-types/42-correctionset/design.md) | 한 판의 다섯 필드와 변경·처리 구조 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md) | 미판독·빈칸의 표기와 셀별 원문 조각 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |

## 상세 동작

1. 표의 셀을 원래 순서대로 읽고 선택한 좌표만 고른다. 없는 칸·미판독이 아닌 칸·원문 근거가 없는 칸·내부 표가 있는 칸은 자동 구성할 수 없다.
2. 선택한 셀은 value_state를 empty, text를 빈 문자열로 교체한다. 다른 필드와 다른 셀은 유지한다. 표 내용과 요소를 새 값으로 조립한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _empty_change-1 동시 | 한 표에서 두 칸 선택 | 두 좌표만 empty인 요소 하나 | 각 칸의 조각·문자와 이웃 값을 대조한다. |
| _empty_change-2 범위 | 미판독이 아닌 셀 | 거부 | 부분 변경이 없는지 확인한다. |
