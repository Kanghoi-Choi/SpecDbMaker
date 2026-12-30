# spec_parser.review.preview._state 설계

상위 [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.preview._state`
- 구현 위치: [../../../../../../../src/spec_parser/review/preview.py](../../../../../../../src/spec_parser/review/preview.py)
- 동작: 한 번의 평가에서 표시할 상태를 옮긴다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 실행 환경을 따른다. 호출할 때 필요한 값은 아래 매개변수로 받는다.

## 참조 계약

- [../design.md](../design.md) · 한 판의 수정 전후와 검수 영향 계산
- [../../../01-types/39-assessment/design.md](../../../01-types/39-assessment/design.md) · 검수 상태와 지적별 근거 지문
- [../01-previewstate/design.md](../01-previewstate/design.md) · 한 시점의 검수 상태 요약

## 사용 조건과 보장

- 사용 전 조건: 아래 매개변수에 지정한 값과 참조 계약을 따른다.
- 정상 완료 시 보장: 검수 본문을 복사하지 않고 상태·내용 지문·근거 지문·열린 지적·미검수 단위·전체 수·자동 해소 ID를 반환한다.
- 실패 시 보장: 형식·변경·근거 불일치는 CorrectionError, 저장 묶음 읽기 실패는 StoreError, 상태 무결성 오류는 ReviewError로 전달한다. 일부 성공이나 저장은 없다.
- 호출자 책임: 검사에 실패한 중간 값을 결과에 포함하지 않는다.

## 호출 정의

```python
def _state(assessment: Assessment) -> PreviewState:
```

암묵적으로 전달되는 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `assessment` | `Assessment` | 위치 또는 이름 | 동일 시점의 평가 |

## 반환값

`PreviewState` · 검수 본문을 복사하지 않고 상태·내용 지문·근거 지문·열린 지적·미검수 단위·전체 수·자동 해소 ID를 반환한다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/39-assessment/design.md](../../../01-types/39-assessment/design.md) | 검수 상태와 지적별 근거 지문 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../01-previewstate/design.md](../01-previewstate/design.md) | 한 시점의 검수 상태 요약 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |

## 상세 동작

1. 평가 필드를 선언 순서로 전달한다. 단위 수만 units의 길이로 계산한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _state-1 경계 | 열린 지적 0개 | 빈 튜플을 그대로 유지한다. | 입력과 요약의 개수를 비교한다. |
