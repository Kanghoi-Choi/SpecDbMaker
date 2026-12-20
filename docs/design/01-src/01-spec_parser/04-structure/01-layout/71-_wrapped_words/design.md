# spec_parser.structure.layout._wrapped_words 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.layout._wrapped_words`
- 구현 위치: [../../../../../../../src/spec_parser/structure/layout.py](../../../../../../../src/spec_parser/structure/layout.py)
- 동작: NVMe의 문장이 줄을 넘기며 절처럼 보이는 숫자 양쪽의 문구를 대조한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 사용 조건과 보장

- 사용 전 조건: 두 줄의 공백과 글자가 실제 원문과 같은지 호출 측에서 따로 확인한다.
- 정상 완료 시 보장: 양쪽의 문구와 숫자 표기가 한 문장의 연속을 나타내면 참이다.
- 실패 시 보장: 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _wrapped_words(head: str, tail: str, number: str, mi: bool) -> bool:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `head`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 먼저 인쇄된 줄
- `tail`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 숫자로 시작하는 다음 줄
- `number`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 제목으로 판단할 수 있는 번호
- `mi`
  - 타입: `bool`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 관리 인터페이스 규격 여부

## 반환값

- 정확한 타입: `bool`
- 양쪽의 문구와 숫자 표기가 한 문장의 연속을 나타내면 참이다.
- 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 상세 동작

1. 윗줄은 공백으로 끝나며 아랫줄은 번호로 시작해야 한다. 번호는 0 단독 또는 각각 0으로 시작하지 않는 1~3자리 정수 1~6개를 점으로 이은 값이다.
2. MI는 NVMe Management Dwords 0 and 뒤에 1이 오고 두 양의 그림 번호가 are shown in Figure와 and Figure, respectively.로 이어질 때만 허용한다. Base의 0은 definition of Dword와 of the completion queue entry 사이 또는 Write Counter for RPMB target과 마침표 및 Authenticated Device 사이에 있어야 한다.
3. Base의 복합 번호는 괄호로 시작한 refer to section 또는 그림 번호와 and를 사이에 넣은 참조가 닫히고 and·for·has·is로 이어지거나, refer to section 뒤에 번호와 마침표 및 The가 이어지는 경우를 확인한다. 마침표 다음 Section과 describes 사이, Refer to the PCI Bridge와 specification 사이의 번호도 확인한다.
4. 다른 Base 정수는 KiB 두 값과 and에 이은 세 번째 KiB 및 respectively. 또는 글머리 기호로 시작한 Extended Telemetry Data Area 뒤 4와 Supported (ETDAS) field is set to 1h 또는 cleared to 0h만 확인한다. 영문 대소문자와 원문 공백을 그대로 비교한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _wrapped_words-01 연속 | 앞줄의 절 참조나 수치 표현이 뒤의 번호로 이어진다. | 참이다. | Base와 MI의 문구 유형을 나눠 비교한다. |
| _wrapped_words-02 거부 | 다른 규격·닫는 기호·다른 숫자·목록·설명이 끊긴 표현 | 거짓이다. | 두 줄의 경계 부분을 바꾸고 숫자 부분 일치만 남긴다. |
