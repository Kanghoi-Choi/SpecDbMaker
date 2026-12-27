# spec_parser.structure.base_fields._recovery_fields 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.base_fields._recovery_fields`
- 구현 위치: [../../../../../../../src/spec_parser/structure/base_fields.py](../../../../../../../src/spec_parser/structure/base_fields.py)
- 동작: CTRATT 뒤의 RRLS 열과 비트 오름차순·내림차순을 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다. 가시 쪽의 좌표와 거리는 포인트 단위다.

## 사용 조건과 보장

- 사용 전 조건: 같은 원문에서 얻은 자료를 원래 순서와 좌표로 전달한다.
- 정상 완료 시 보장: RRLS의 순서와 Notes 또는 NOTE 행까지 맞으면 참이다.
- 실패 시 보장: 다른 머리·번호·열 이름·마지막 주석은 거짓이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 근거가 부족하면 원래 자료와 지적을 유지한다.

## 호출 정의

```python
def _recovery_fields(
    tail: tuple[str, ...], nums: tuple[str, ...], start: str, later: list[tuple[str, ...]],
) -> bool:
    ...
```

암묵적인 수신 객체는 없다. 매개변수는 선언 순서대로 사용하며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `tail`
  - 타입: `tuple[str, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 이후 바이트 번호다.
- `nums`
  - 타입: `tuple[str, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 바이트가 바뀌기 전의 비트 순서다.
- `start`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 첫 새 바이트 설명의 전체 원문이다.
- `later`
  - 타입: `list[tuple[str, ...]]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 후속 안표 목록이다.

## 반환값

- 정확한 타입: `bool`
- RRLS의 순서와 Notes 또는 NOTE 행까지 맞으면 참이다.
- 다른 머리·번호·열 이름·마지막 주석은 거짓이다.

## 상태·외부 변화

입력과 하위 객체를 변경하지 않는다. 호출별 지역 자료만 사용하고 외부에 저장하지 않는다.

## 상세 동작

1. 새 바이트 101:100의 이름과 한 개의 35칸짜리 RRLS를 대조한다.
2. 1·0 뒤에는 Bits·Description과 15부터 0, 3부터 0 뒤에는 Bit·Definition과 0부터 15, 뒤의 예약 바이트를 대조한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| recovery-fields-01 정상 | Bit·Definition과 0에서 15, NOTE | 인쇄된 오름차순을 인정한다. | 번호와 열 머리를 대조한다. |
| recovery-fields-02 경계·실패 | 역순 번호와 잘못된 주석 | 거짓을 반환한다. | 두 형식의 번호를 맞바꿔 본다. |
