# spec_parser.structure.base_figures._sequence_messages 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.base_figures._sequence_messages`
- 구현 위치: [../../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../../src/spec_parser/structure/base_figures.py)
- 동작: 검색 흐름도 메시지 스무 줄의 원래 인쇄 문자열을 판면별로 구한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 사용 조건과 보장

- 사용 전 조건: 표시 영역의 원래 글자 수로 인쇄 방식을 정한다.
- 정상 완료 시 보장: 인쇄된 순서에 맞게 스무 줄의 표기를 반환한다.
- 실패 시 보장: 별도 실패값은 없다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 현재 쪽의 배경과 문자, 표 근거를 실제로 대조한다.

## 호출 정의

```python
def _sequence_messages(short: bool) -> tuple[str, ...]:
    ...
```

모듈 함수이므로 암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `short`
  - 타입: `bool`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 성공 표시를 포함해 일부 메시지가 짧은 판본일 때 참

## 반환값

- 정확한 타입: `tuple[str, ...]`
- 인쇄된 순서에 맞게 스무 줄의 표기를 반환한다.
- 별도 실패값은 없다.

## 상태·외부 변화

입력과 그 내부 자료를 변경하지 않는다. 파일이나 네트워크에 접근하지 않는다.

## 상세 동작

1. 원문 순서의 첫 일곱 줄은 연결 표시와 응답, 연결 이름, 초기화, 종료, 연결 종료와 첫 줄의 반복이다.
2. 긴 배치는 DH-HMAC-CHAP_으로 시작하지만 성공 표기에는 H가 하나 더 있어 DH-HMACH-CHAP_이다. 짧은 배치에서는 모두 KX-HMAC-CHAP_이다. 대소문자와 밑줄을 그대로 둔다.
3. 네 이름과 중간 네 줄을 이어 붙인 다음, 앞의 네 이름을 반복하고 두 번째 성공 표시를 덧붙인다. 의미를 해석하거나 표기를 고치지 않는다.

### 인쇄된 줄의 순서

␠는 원문 공백 하나다. 두 쪽의 모양이 같은지도 그대로 대조한다.

| 차례 | 짧은 배치 | 긴 배치 |
| ---: | --- | --- |
| 1 | `Transport␠connection␠established` | `Transport␠connection␠established` |
| 2 | `Response␠(AUTHREQ␠=␠1)` | `Response␠(AUTHREQ␠=␠1)` |
| 3 | `Connect␠(SUBNQN␠=␠well-known␠DS␠NQN)` | `Connect␠(SUBNQN␠=␠well-known␠DS␠NQN)` |
| 4 | `Controller␠Initialization` | `Controller␠Initialization` |
| 5 | `Controller␠Shutdown` | `Controller␠Shutdown` |
| 6 | `Transport␠connection␠terminated` | `Transport␠connection␠terminated` |
| 7 | `Transport␠connection␠established` | `Transport␠connection␠established` |
| 8 | `KX-HMAC-CHAP_Challenge` | `DH-HMAC-CHAP_Challenge` |
| 9 | `AUTH_Negotiate` | `AUTH_Negotiate` |
| 10 | `KX-HMAC-CHAP_Success1` | `DH-HMACH-CHAP_Success1` |
| 11 | `KX-HMAC-CHAP_Reply` | `DH-HMAC-CHAP_Reply` |
| 12 | `Response␠(Unique␠DS␠NQN)` | `Response␠(Unique␠DS␠NQN)` |
| 13 | `Identify␠(CNS␠01h)` | `Identify␠(CNS␠01h)` |
| 14 | `Response␠(AUTHREQ␠=␠1)` | `Response␠(AUTHREQ␠=␠1)` |
| 15 | `Connect␠(SUBNQN␠=␠Unique␠DS␠NQN)` | `Connect␠(SUBNQN␠=␠Unique␠DS␠NQN)` |
| 16 | `KX-HMAC-CHAP_Challenge` | `DH-HMAC-CHAP_Challenge` |
| 17 | `AUTH_Negotiate` | `AUTH_Negotiate` |
| 18 | `KX-HMAC-CHAP_Success1` | `DH-HMACH-CHAP_Success1` |
| 19 | `KX-HMAC-CHAP_Reply` | `DH-HMAC-CHAP_Reply` |
| 20 | `KX-HMAC-CHAP_Success2` | `DH-HMACH-CHAP_Success2` |

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| sequence-messages | 서로 다른 폭의 두 문자열 목록 | 줄이 스무 개이며 긴 쪽에만 성공 표시의 H가 세 번 더 있다. | 원문과 줄 수, 철자와 순서를 대조한다. |
