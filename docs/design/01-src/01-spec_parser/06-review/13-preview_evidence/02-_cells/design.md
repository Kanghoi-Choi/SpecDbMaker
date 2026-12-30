# spec_parser.review.preview_evidence._cells 설계

상위 [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.preview_evidence._cells`
- 구현 위치: [../../../../../../../src/spec_parser/review/preview_evidence.py](../../../../../../../src/spec_parser/review/preview_evidence.py)
- 동작: 문서의 모든 표를 시작 행·열 기준으로 색인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 실행 환경을 따른다. 호출할 때 필요한 값은 아래 매개변수로 받는다.

## 참조 계약

- [../design.md](../design.md) · 수정 전 원문 조각과 지적별 근거 대조
- [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md) · 시작 행·열과 병합 범위·셀 상태
- [../../../01-types/27-documentdata/design.md](../../../01-types/27-documentdata/design.md) · 판독 문서가 가진 객체와 원문 조각

## 사용 조건과 보장

- 사용 전 조건: 아래 매개변수에 지정한 값과 참조 계약을 따른다.
- 정상 완료 시 보장: 표 ID·행·열로 원래 셀을 반환하는 사전이다.
- 실패 시 보장: 저장·렌더링을 하지 않는다. 계약에 맞지 않는 입력의 오류를 호출자에게 전달한다.
- 호출자 책임: 검사에 실패한 중간 값을 결과에 포함하지 않는다.

## 호출 정의

```python
def _cells(document: DocumentData) -> dict[tuple[str, int, int], Cell]:
```

암묵적으로 전달되는 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `document` | `DocumentData` | 위치 또는 이름 | 수정 전 또는 후보의 검증된 문서 |

## 반환값

`dict[tuple[str, int, int], Cell]` · 표 ID·행·열로 원래 셀을 반환하는 사전이다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md) | 시작 행·열과 병합 범위·셀 상태 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../../01-types/27-documentdata/design.md](../../../01-types/27-documentdata/design.md) | 판독 문서가 가진 객체와 원문 조각 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |

## 상세 동작

1. 문서 순서로 표 요소만 골라 셀의 시작 행·열을 키로 사용한다. 병합이 차지하는 나머지 좌표의 키는 만들지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _cells-1 병합 | 열 너비가 2인 셀 | 시작 키 한 개만 포함한다. | 좌표 집합을 대조한다. |
