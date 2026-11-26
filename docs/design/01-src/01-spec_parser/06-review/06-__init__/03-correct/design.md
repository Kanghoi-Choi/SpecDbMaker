# spec_parser.review.correct 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.correct`
- 구현 위치: [../../../../../../../src/spec_parser/review/__init__.py](../../../../../../../src/spec_parser/review/__init__.py)
- 동작: apply_changes의 패키지 공개 호출 경계를 제공한다.
- 호출 형태: 일반 함수.
- 실행 형태: 동기 일반 호출; 제너레이터가 아니다.

## 범위·전제·실행 환경

- [../../../../../design.md](../../../../../design.md#범위전제실행-환경): Python 3.12 가상환경과 고정 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/42-correctionset/design.md](../../../01-types/42-correctionset/design.md): 사람이 제출하는 수정 파일
- [../../../01-types/44-snapshot/design.md](../../../01-types/44-snapshot/design.md): 한 버전의 문서와 검수 근거
- [../../03-correct/01-apply_changes/design.md](../../03-correct/01-apply_changes/design.md): 수정·지적 처리 전체를 검증하고 메모리 후보를 만든다.

## 사용 조건과 보장

- 사용 전 조건: 전달 대상의 사용 전 조건과 같은 조건을 요구한다.
- 정상 완료 시 보장: 전달 대상과 같은 완료 범위를 보장한다.
- 실패 시 보장: 하위 오류와 실패 후 상태를 바꾸지 않는다.
- 호출자 책임: 전달 대상의 호출자 책임을 따른다. 저장·승인 완료 범위를 하위 계약보다 넓게 해석하지 않는다.

## 호출 정의

```python
def correct(snapshot: Snapshot, current_id: str, corrections: CorrectionSet) -> Snapshot:
    ...
```

암묵적인 수신 객체는 없다. 모든 인자는 선언 순서의 위치 또는 이름으로 전달하며 기본값·가변 인자는 없다. None 허용 인자도 반드시 제공한다.

## 매개변수

### 필수 매개변수

- `snapshot`
  - 타입: `Snapshot`.
  - 전달 방식: 위치 또는 이름. 선언 순서대로 제공하는 필수 인자다.
  - 의미·제약: 변경 전 버전. 참조 자료형의 필드·관계 제약을 함께 적용한다.
- `current_id`
  - 타입: `str`.
  - 전달 방식: 위치 또는 이름. 선언 순서대로 제공하는 필수 인자다.
  - 의미·제약: 현재 저장 ID. 참조 자료형의 필드·관계 제약을 함께 적용한다.
- `corrections`
  - 타입: `CorrectionSet`.
  - 전달 방식: 위치 또는 이름. 선언 순서대로 제공하는 필수 인자다.
  - 의미·제약: 전체 수정 요청. 참조 자료형의 필드·관계 제약을 함께 적용한다.

## 반환값

- 정확한 타입: `Snapshot`.
- 전달 대상과 같은 완료 범위를 보장한다.
- 하위 오류와 실패 후 상태를 바꾸지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| `spec_parser.types.CorrectionSet`: [../../../01-types/42-correctionset/design.md](../../../01-types/42-correctionset/design.md) | 사람이 제출하는 수정 파일 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.Snapshot`: [../../../01-types/44-snapshot/design.md](../../../01-types/44-snapshot/design.md) | 한 버전의 문서와 검수 근거 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.review.correct.apply_changes`: [../../03-correct/01-apply_changes/design.md](../../03-correct/01-apply_changes/design.md) | 수정·지적 처리 전체를 검증하고 메모리 후보를 만든다. | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.review.correct.apply_changes`: [../../03-correct/01-apply_changes/design.md](../../03-correct/01-apply_changes/design.md) | 실제 호출의 반환·오류·외부 변화 대조 | 해당 대상 구현 완료·검증 통과 | 실제 대상을 연결한 검증 전 |

구현 착수를 위해 사용 대상 전체의 구현 완료를 기다리지 않는다. 계약·선언으로 독립 구현하고 실제 연결 검증 시 필요한 구현만 준비한다. 문서 번호는 착수·호출 순서가 아니다.

## 상세 동작

1. 아래 호출을 정확히 한 번 실행한다. 인자를 변경하지 않는다.

```python
return apply_changes(snapshot, current_id, corrections)
```

2. 반환값을 그대로 전달한다. 하위 예외를 그대로 전달하고 자동 재시도하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| correct-01 상세 동작·사용 조건과 보장 | 계약에 맞는 인자와 고정 반환값 | apply_changes 1회·동일 인자, 위 반환식의 결과 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| correct-02 상세 동작·사용 조건과 보장 | 하위에서 계약상 예외 발생 | 같은 예외 전달·추가 호출 0회 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
