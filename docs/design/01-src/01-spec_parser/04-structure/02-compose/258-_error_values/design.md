# spec_parser.structure.compose._error_values 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._error_values`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 오류 코드 열의 이름·단일 값·예약 범위가 0부터 연속인지 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 사용 조건과 보장

- 사용 전 조건: 두 표의 모든 셀을 행과 열 순서로 읽었다.
- 정상 완료 시 보장: 있는 행 전체에서 이름과 단일 코드 또는 예약 범위가 끊기지 않으면 참이다. 마지막 값이 0xFF에 이르기 전인 접두 구간도 허용한다.
- 실패 시 보장: 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _error_values(rows: tuple[tuple[str, ...], ...]) -> bool:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `rows`
  - 타입: `tuple[tuple[str, ...], ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 반복 머리글을 뺀 오류 코드 표의 본문 행

## 반환값

- 정확한 타입: `bool`
- 있는 행 전체에서 이름과 단일 코드 또는 예약 범위가 끊기지 않으면 참이다. 마지막 값이 0xFF에 이르기 전인 접두 구간도 허용한다.
- 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 상세 동작

1. 예상 값은 0부터 시작한다. 단일 값은 소문자 x를 쓰는 0x 뒤에 두 자리 대문자 16진수로 나타내며 각 행이 5열이어야 한다.
2. 0x00부터 0x12까지의 이름은 Reserved, InvalidRequest, Reserved, Busy, UnexpectedRequest, Unspecified, DecryptError, UnsupportedRequest, RequestInFlight, InvalidResponseCode, SessionLimitExceeded, SessionRequired, ResetRequired, ResponseTooLarge, RequestTooLarge, LargeResponse, MessageLost, InvalidPolicy, DataTooLarge 순서다.
3. 0x41은 VersionMismatch 또는 MajorVersionMismatch다. 0x42~0x47은 ResponseNotReady, RequestResynch, OperationFailed, NoPendingRequests, RequestSessionTerminated, InvalidState다. 0xFF는 Vendor/Other Standards Defined, Vendor or Standard Defined, Vendor or Standards-Defined 중 하나다. 값과 이름이 일치한 단일 행은 다음 값으로 간다.
4. Reserved 행에서만 구간을 허용한다. 0x0b - 0x40, 0x11 - 0x40, 0x12–0x40, 0x13–0x40 뒤에는 0x41을, 0x44 - 0xFE, 0x46–0xFE, 0x48–0xFE 뒤에는 0xFF를 예상한다. 각 범위의 시작이 현재 예상 값과 일치해야 한다. 하나라도 다르거나 빈 입력이면 거짓이다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _error_values-01 연속 값 | 첫 세대 이름과 새 이름, 예약 표기가 포함된 행 | 알려진 시작 값과 다음 값만 허용한다. | 0x0B·0x11~0x13·0x44·0x46·0x48의 각 분기와 이웃 값을 대조한다. |
| _error_values-02 보류 | 바뀐 이름·겹친 값·공백·줄표·역순·다른 열 수 | 거짓이다. | 각 경계의 첫째 열과 둘째 열을 바꿔 확인한다. |
