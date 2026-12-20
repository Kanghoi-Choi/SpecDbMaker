# spec_parser.structure.compose._format_title 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._format_title`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: SPDM 형식 표의 필드와 숫자 코드에서 표제의 이름과 요청·응답 방향을 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 사용 조건과 보장

- 사용 전 조건: 칸별 인쇄 문구와 표제 원문을 받는다.
- 정상 완료 시 보장: 이름과 방향, 판본 및 코드가 모순 없이 대응하면 참이다.
- 실패 시 보장: 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _format_title(title: str, rows: tuple[tuple[str, ...], ...]) -> bool:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `title`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 표제의 인쇄 문구
- `rows`
  - 타입: `tuple[tuple[str, ...], ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 머리부터 세 행의 실제 인쇄 문자열

## 반환값

- 정확한 타입: `bool`
- 이름과 방향, 판본 및 코드가 모순 없이 대응하면 참이다.
- 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 상세 동작

1. 제목은 대문자로 시작해 대문자·숫자·밑줄을 한 개 이상 이은 이름에 request 또는 response와 message format이 차례로 온다. 응답은 맨 앞에 Successful을 공백으로 이어 붙일 수 있다.
2. 세 행 네 열이다. 첫 데이터 행은 0, SPDMVersion, 1, V1.1 = 0x11이다. GET_VERSION과 VERSION은 V1.0 = 0x10이다. 다음 행의 첫 세 칸은 1, RequestResponseCode, 1이다.
3. 머리는 Offset 또는 Offsets, Field, 바이트 크기, Value 순서다. 크기는 Size (bytes), Size(bytes), Size in bytes, Size inbytes, Sizeinbytes를 구분한다. END_SESSION_ACK response message format에 한해 Offset, Value, Field, Description도 그대로 허용한다.
4. 마지막 칸은 0x 뒤 대문자 십육진수 두 자리와 등호 및 이름으로 구성된다. 등호 양쪽은 각 한 칸 이내다. 상위 비트와 요청 여부가 일치하고, 이름의 뒤에는 해당 방향의 Request 또는 Response가 붙을 수 있다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _format_title-01 정상 | 판본별 머리와 같은 요청·응답 이름 | 참이다. | 전송 코드·제목 방향과 붙여 쓴 단어를 대조한다. |
| _format_title-02 보류 | 이름·방향·필드·머리·버전 불일치 | 거짓이다. | 열을 바꾸거나 다른 명령을 넣어 확인한다. |
