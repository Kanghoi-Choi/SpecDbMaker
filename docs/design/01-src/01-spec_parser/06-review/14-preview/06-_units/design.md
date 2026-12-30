# spec_parser.review.preview._units 설계

상위 [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.preview._units`
- 구현 위치: [../../../../../../../src/spec_parser/review/preview.py](../../../../../../../src/spec_parser/review/preview.py)
- 동작: 변경의 영향을 받는 검수 단위를 찾는다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 실행 환경을 따른다. 호출할 때 필요한 값은 아래 매개변수로 받는다.

## 참조 계약

- [../design.md](../design.md) · 한 판의 수정 전후와 검수 영향 계산
- [../../../01-types/39-assessment/design.md](../../../01-types/39-assessment/design.md) · 검수 상태와 지적별 근거 지문
- [../02-unitimpact/design.md](../02-unitimpact/design.md) · 영향받은 한 검수 단위

## 사용 조건과 보장

- 사용 전 조건: 아래 매개변수에 지정한 값과 참조 계약을 따른다.
- 정상 완료 시 보장: 추가·소멸·내용 또는 검수 유효성이 바뀐 단위를 ID순으로 반환한다.
- 실패 시 보장: 형식·변경·근거 불일치는 CorrectionError, 저장 묶음 읽기 실패는 StoreError, 상태 무결성 오류는 ReviewError로 전달한다. 일부 성공이나 저장은 없다.
- 호출자 책임: 검사에 실패한 중간 값을 결과에 포함하지 않는다.

## 호출 정의

```python
def _units(before: Assessment, after: Assessment) -> tuple[UnitImpact, ...]:
```

암묵적으로 전달되는 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `before` | `Assessment` | 위치 또는 이름 | 현재 검수 평가 |
| `after` | `Assessment` | 위치 또는 이름 | 수정 후보의 예상 평가 |

## 반환값

`tuple[UnitImpact, ...]` · 추가·소멸·내용 또는 검수 유효성이 바뀐 단위를 ID순으로 반환한다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/39-assessment/design.md](../../../01-types/39-assessment/design.md) | 검수 상태와 지적별 근거 지문 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../02-unitimpact/design.md](../02-unitimpact/design.md) | 영향받은 한 검수 단위 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |

## 상세 동작

1. 양쪽 검수 단위를 ID로 색인하고 미검수 ID를 집합으로 만든다.
2. 전체 ID 합집합을 정렬해 양쪽 값이 있고 내용 지문과 미검수 여부가 모두 같으면 제외한다.
3. 남은 각 ID의 양쪽 지문·쪽 목록과 미검수 여부를 담는다. 없는 쪽은 None·빈 튜플·False다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _units-1 전파 | 두 쪽의 관련 요소와 독립 쪽 | 연관 단위만 바뀐다. | 단위별 기대 쪽과 이전 성공 재사용 여부를 대조한다. |
