# spec_parser.review.correction_io._restore 설계

상위 [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.correction_io._restore`
- 구현 위치: [../../../../../../../src/spec_parser/review/correction_io.py](../../../../../../../src/spec_parser/review/correction_io.py)
- 동작: 선언에 맞춘 한 값의 전체 하위 트리를 복원한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 실행 환경을 따른다. 호출할 때 필요한 값은 아래 매개변수로 받는다.

## 참조 계약

- [../design.md](../design.md) · 수정안 JSON 복원과 재생성할 영역 선택
- [../../../01-types/42-correctionset/design.md](../../../01-types/42-correctionset/design.md) · 수정 파일과 중첩 값의 제약
- [../../../01-types/design.md](../../../01-types/design.md) · 변경·요소·영역·스냅숏과 오류의 선언
- [../03-_field_type/design.md](../03-_field_type/design.md) · 변경 또는 요소의 판별 필드로 중첩 선언을 선택한다.

## 사용 조건과 보장

- 사용 전 조건: 아래 매개변수에 지정한 값과 참조 계약을 따른다.
- 정상 완료 시 보장: 타입이 맞는 스칼라, 메타데이터 사전, 튜플 또는 dataclass를 반환한다.
- 실패 시 보장: 구조·타입·깊이·키 오류를 호출 경계에 전달한다. 부분 객체는 노출하지 않는다.
- 호출자 책임: 검사에 실패한 중간 값을 결과에 포함하지 않는다.

## 호출 정의

```python
def _restore(value: object, expected: object, schemas: dict[type, dict[str, object]]) -> object:
```

암묵적으로 전달되는 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `value` | `object` | 위치 또는 이름 | 현재 위치에서 읽은 JSON 값 |
| `expected` | `object` | 위치 또는 이름 | 이 위치가 요구하는 선언 또는 타입 힌트 |
| `schemas` | `dict[type, dict[str, object]]` | 위치 또는 이름 | 현재 복원에서만 공유하는 필드 선언 캐시 |

## 반환값

`object` · 타입이 맞는 스칼라, 메타데이터 사전, 튜플 또는 dataclass를 반환한다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/42-correctionset/design.md](../../../01-types/42-correctionset/design.md) | 수정 파일과 중첩 값의 제약 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../../01-types/design.md](../../../01-types/design.md) | 변경·요소·영역·스냅숏과 오류의 선언 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../03-_field_type/design.md](../03-_field_type/design.md) | 변경 또는 요소의 판별 필드로 중첩 선언을 선택한다. | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |

## 상세 동작

1. 선택 타입은 null이면 즉시 반환하고 나머지는 None을 제외한 선언을 쓴다. 타입 별칭은 정의 값으로 푼다.
2. dataclass면 선언의 필드 타입을 캐시하고 정확한 키 집합인 객체만 허용한다. 각 필드 타입을 선택한 뒤 선언 순서대로 자식부터 복원해 생성한다.
3. 튜플은 배열만 받는다. 반복형은 같은 타입을 적용하고 고정형은 길이와 위치별 타입을 맞춘다. dict는 객체만 허용한다.
4. Literal은 값과 타입 모두 일치해야 한다. float 자리에 int도 허용하며 나머지는 정확한 타입을 요구한다. 실패 시 ValueError를 발생시킨다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _restore-1 경계 | 회전 0과 false, 빈 배열과 빈 객체 | 회전 0만 유효하며 배열·객체를 구별한다. | 중첩 수정 예시를 복원해 타입을 확인한다. |
| _restore-2 필드 | 필드가 하나 더 있는 셀 | 복원 실패 | 선언 키와 비교한다. |
