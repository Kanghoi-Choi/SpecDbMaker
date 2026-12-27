# spec_parser.structure.spdm_tables._part_sequence 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.spdm_tables._part_sequence`
- 구현 위치: [../../../../../../../src/spec_parser/structure/spdm_tables.py](../../../../../../../src/spec_parser/structure/spdm_tables.py)
- 동작: 반복 머리와 각 열을 확인하고 새로 시작하는 행과 설명만 계속되는 행을 구분한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md)의 Python 3.12 가상환경을 사용한다. 가시 쪽의 길이와 좌표 단위는 포인트다.

## 참조 계약

- [../12-tablepart/design.md](../12-tablepart/design.md)의 원래 후보·인쇄 행·칸별 근거를 함께 보존하는 TablePart 자료형을 참조한다.
- [../17-_algorithm_sequence/design.md](../17-_algorithm_sequence/design.md)에 따라 알고리즘 요청의 오프셋과 크기, 분할된 비트 설명과 마지막 가변 필드까지 확인한다.
- [../16-_timing_sequence/design.md](../16-_timing_sequence/design.md)에 따라 시간 매개변수의 담당 주체·식·단위와 두 설명이 끊기는 위치를 확인한다.

## 사용 조건과 보장

- 사용 전 조건: 한 표제의 순서 있는 쪽별 구획을 하나 이상 전달한다.
- 정상 완료 시 보장: 인쇄 열과 반복 머리 및 모든 본문 행의 순서를 확인한 경우 참이다.
- 실패 시 보장: 열 변화나 불완전한 이어짐에는 거짓이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 판정 범위 밖의 원래 후보와 검수 근거를 유지한다.

## 호출 정의

```python
def _part_sequence(parts: tuple[TablePart, ...]) -> bool:
    ...
```

암묵적인 수신 객체가 없다. 인자는 선언한 순서에 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `parts`
  - 타입: `tuple[TablePart, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 쪽 순서의 구획과 칸별 문자

## 반환값

- 정확한 타입: `bool`
- 인쇄 열과 반복 머리 및 모든 본문 행의 순서를 확인한 경우 참이다.
- 열 변화나 불완전한 이어짐에는 거짓이다.

## 상태·외부 변화

입력과 그 내부 객체를 변경하지 않는다. 호출별 지역 자료만 만들며 파일·네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../12-tablepart/design.md](../12-tablepart/design.md) | 원래 후보·인쇄 행·칸별 근거를 함께 보존하는 TablePart | 계약 확정·선언 준비 | 구현 착수 전 |
| [../17-_algorithm_sequence/design.md](../17-_algorithm_sequence/design.md) | 알고리즘 요청의 오프셋과 크기, 분할된 비트 설명과 마지막 가변 필드까지 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../17-_algorithm_sequence/design.md](../17-_algorithm_sequence/design.md) | 알고리즘 요청의 오프셋과 크기, 분할된 비트 설명과 마지막 가변 필드까지 확인한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../16-_timing_sequence/design.md](../16-_timing_sequence/design.md) | 시간 매개변수의 담당 주체·식·단위와 두 설명이 끊기는 위치를 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../16-_timing_sequence/design.md](../16-_timing_sequence/design.md) | 시간 매개변수의 담당 주체·식·단위와 두 설명이 끊기는 위치를 확인한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 시간표는 Timing parameter, Ownership, Value, Units, Description을, 요청은 Offset, Field, Size (bytes), Value를 기대한다. 모든 쪽의 머리 좌우 경계를 0.001 이내로 비교한다.
2. 칸 안 원문에서 공백만 제거한다. 매번 머리 다음에 본문이 있어야 한다. 이어지는 첫 설명 외에는 빈 칸이 없고 설명만 있는 행 다음에는 새 행이 있어야 한다.
3. 반복 머리만 제외하고 원래 순서대로 본문을 이어 각 양식의 필드와 설명 경계에 맞는지 확인한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _part_sequence-01 정상 | 이중선이 닫힌 쪽과 열린 쪽의 반복 머리 | 참 | 같은 표가 끝까지 이어지는지 대조한다. |
| _part_sequence-02 보류 | 머리 순서 뒤집힘 또는 이어지는 첫 행의 일부 값만 누락 | 거짓 | 열과 빈 칸을 바꾼다. |
