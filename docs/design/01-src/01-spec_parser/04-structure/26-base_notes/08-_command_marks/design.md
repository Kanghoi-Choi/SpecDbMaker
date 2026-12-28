# spec_parser.structure.base_notes._command_marks 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.base_notes._command_marks`
- 구현 위치: [../../../../../../../src/spec_parser/structure/base_notes.py](../../../../../../../src/spec_parser/structure/base_notes.py)
- 동작: 명령과 상태 설명에서 주 번호에 해당하는 반열린 위치 구간을 찾는다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다. 가시 쪽의 좌표와 거리는 포인트 단위다.

## 참조 계약

[../design.md](../design.md)의 원문 문자열·위치 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 같은 원문에서 얻은 자료를 원래 순서와 좌표로 전달한다.
- 정상 완료 시 보장: 열과 설명이 함께 맞으면 주 숫자들의 시작과 끝 다음 위치를 차례로 구한다.
- 실패 시 보장: 맞는 용례가 없으면 빈 튜플이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 근거가 부족하면 원래 자료와 지적을 유지한다.

## 호출 정의

```python
def _command_marks(
    label: str, column: int, row: tuple[str, ...], raw: str, nested: bool,
) -> tuple[tuple[int, int], ...]:
    ...
```

암묵적인 수신 객체는 없다. 매개변수는 선언 순서대로 사용하며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `label`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: Figure 번호를 뺀 표제 본문이다.
- `column`
  - 타입: `int`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 0부터 센 현재 열이다.
- `row`
  - 타입: `tuple[str, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 같은 행의 열 순서로 정리한 문자열이다. 차지하지 않은 열은 빈 문자열이다.
- `raw`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 설명 칸에 인쇄한 글자를 원문 차례로 이어 놓은 값이다.
- `nested`
  - 타입: `bool`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 상위 명령의 (1,1)에 있는 안표이면 참이다.

## 반환값

- 정확한 타입: `tuple[tuple[int, int], ...]`
- 열과 설명이 함께 맞으면 주 숫자들의 시작과 끝 다음 위치를 차례로 구한다.
- 맞는 용례가 없으면 빈 튜플이다.

## 상태·외부 변화

입력과 하위 객체를 변경하지 않는다. 호출별 지역 자료만 사용하고 외부에 저장하지 않는다.

## 상세 동작

1. 안표이면 Get Log Page Dword 11의 두 열에서 Media Unit Status 또는 Supported Capacity Configuration List인 행만 본다. 오른쪽 Domain Identifier의 절 3.2.4와 닫는 괄호, 공백 뒤 1만 반환한다.
2. 바깥 Capacity Management Dword 10은 첫 열 31:16과 오른쪽 Element Identifier의 Operation field 문장 뒤 1을 본다. ELID 약호가 있는 경우와 없는 경우를 모두 인정한다.
3. Device Self-test의 첫 머리 Self-test in Progress는 주 1 직전 공백이 없거나 하나다. 나머지 두 열은 새 명령의 코드 값과 Controller Action이다.
4. Notice의 05h 및 0Ah 뒤 공백과 1은 각각 LBA Status Information Alert 및 Rate Limiting Configuration Change로 시작하는 두 번째 열과 대조한다.
5. Asynchronous Event Configuration Dword 11의 13은 LSIAN 앞의 Notices에 붙은 1을 반환한다. APSTE와 NOPPME의 네 열 중 첫 두 값이 1·1 또는 1·0이면 세 번째 열의 host request 뒤 3과 idle timer 뒤 4를 각각 반환한다.
6. Asynchronous Event Configuration Dword 11의 비트 27에서 Zone Descriptor Changed Notices와 ZDCN 약호 사이에는 주 2와 큰 공백이 있다. 함께 이동하는 이 두 글자를 한 구간으로 잡는다.
7. 약호가 없는 구판은 주 번호와 콜론 사이에 공백을 두지 않는다. 비트 27의 Zone Descriptor Changed Notices 끝에는 2, 비트 13의 LBA Status Information Notices 또는 LBA Status Information Alert Notices 끝에는 1이 온다. 세 경우 모두 I/O Command Set specific definition 문장의 번호 한 글자만 대상으로 한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| command-marks-01 정상 | 두 로그 이름과 반복되는 절 3.2.4의 인용 | 마지막 주 1만 남는다. | 절 번호와 닫는 괄호, 공백과 주 위치를 대조한다. |
| command-marks-02 경계·실패 | 같은 열의 EFh 2 또는 뒤 설명이 다른 05h | 빈 튜플이다. | 구획과 이름을 하나씩 바꾼다. |
