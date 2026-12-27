# spec_parser.structure.base_fields._following_fields 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.base_fields._following_fields`
- 구현 위치: [../../../../../../../src/spec_parser/structure/base_fields.py](../../../../../../../src/spec_parser/structure/base_fields.py)
- 동작: 비트 열의 끝과 후속 바이트 및 다음 안표의 순서를 대조한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다. 가시 쪽의 좌표와 거리는 포인트 단위다.

## 참조 계약

- [../04-_middle_bits/design.md](../04-_middle_bits/design.md)에 따라 바이트 번호가 반복되지 않는 비트 표의 중간 순서를 확인한다.
- [../05-_recovery_fields/design.md](../05-_recovery_fields/design.md)에 따라 CTRATT 뒤의 RRLS 열과 비트 오름차순·내림차순을 확인한다.

## 사용 조건과 보장

- 사용 전 조건: 바깥 머리 한 행과 첫 빈 번호 행 및 실제 안표의 포함 관계를 확인했다.
- 정상 완료 시 보장: 후속 바이트와 바로 전 비트 열 및 다음 설명의 시작이 출력 순서와 맞으면 참이다.
- 실패 시 보장: 뒤따르는 필드가 다르거나 예상 순서를 만족하지 않으면 거짓이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 근거가 부족하면 원래 자료와 지적을 유지한다.

## 호출 정의

```python
def _following_fields(values: tuple[tuple[str, ...], ...], columns: int) -> bool:
    ...
```

암묵적인 수신 객체는 없다. 매개변수는 선언 순서대로 사용하며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `values`
  - 타입: `tuple[tuple[str, ...], ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 바깥 및 각 하위 표에서 칸별로 대조한 원문이다.
- `columns`
  - 타입: `int`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 바깥의 열 수 3 또는 5다.

## 반환값

- 정확한 타입: `bool`
- 후속 바이트와 바로 전 비트 열 및 다음 설명의 시작이 출력 순서와 맞으면 참이다.
- 뒤따르는 필드가 다르거나 예상 순서를 만족하지 않으면 거짓이다.

## 상태·외부 변화

입력과 하위 객체를 변경하지 않는다. 호출별 지역 자료만 사용하고 외부에 저장하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../04-_middle_bits/design.md](../04-_middle_bits/design.md) | 바이트 번호가 반복되지 않는 비트 표의 중간 순서를 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../04-_middle_bits/design.md](../04-_middle_bits/design.md) | 바이트 번호가 반복되지 않는 비트 표의 중간 순서를 확인한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |
| [../05-_recovery_fields/design.md](../05-_recovery_fields/design.md) | CTRATT 뒤의 RRLS 열과 비트 오름차순·내림차순을 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../05-_recovery_fields/design.md](../05-_recovery_fields/design.md) | CTRATT 뒤의 RRLS 열과 비트 오름차순·내림차순을 확인한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |

## 상세 동작

1. SANICAP 뒤의 335:332부터 계속되는 순서를 세 열과 다섯 열로 구분하고 HMMINDS를 확인한다.
2. 새 바이트가 없으면 비트의 계속 여부를, 258 또는 523:522이면 ACL 또는 FUSES와 직전 비트 열을 확인한다.
3. 99:96이면 OAES의 끝과 CTRATT의 비트 열 및 0b·1b 값 표의 유무를, RRLS는 번호의 양방향 형식을 대조한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| following-fields-01 정상 | OAES 12에서 7:0까지와 99:96의 비트·값 열 | 새 필드와 이어지는 필드가 구분된다. | 열과 원문 ID 순서를 대조한다. |
| following-fields-02 경계·실패 | 다른 지원 열 수나 누락된 뒤의 비트 열 | 거짓을 반환한다. | 경계 양쪽의 바이트 이름을 바꿔 본다. |
