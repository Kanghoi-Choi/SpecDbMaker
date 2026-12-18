# _chunk_exchange 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._chunk_exchange`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 분할 전송의 메시지명, 핸들, 순서 번호와 데이터를 대조한다.
- 호출 형태: 모듈 내부 일반 함수
- 실행 형태: 동기 일반 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다.

## 사용 조건과 보장

- 사용 전 조건: 요청·응답 화살촉이 교대하는 상자별로 문자열을 모았다.
- 정상 완료 시 보장: 같은 핸들의 세 쌍에서 분할 전송 순서와 데이터가 일치할 때만 참이다.
- 실패 시 보장: 입력을 수정하지 않는다. 계약 위반 등 예기치 않은 예외는 호출자에게 전달한다.
- 호출자 책임: 확인된 전송 그림은 원문 표기와 모든 원본 선을 보존한다.

## 호출 정의

```python
def _chunk_exchange(messages: tuple[tuple[str, ...], ...]) -> bool:
    ...
```

## 매개변수

### 필수 매개변수

- `messages`
  - 타입: `tuple[tuple[str, ...], ...]`
  - 전달 방식: 위치 또는 이름
  - 의미: 상자별 문구
  - 제약: 위에서 아래로 정렬하고 줄 양끝의 공백을 제거했다.

## 반환값

하나의 분할 전송 순서도이면 참인 `bool`이다.

## 상세 동작

1. 여섯 상자이면 CHUNK_SEND와 CHUNK_SEND_ACK 세 쌍을 본다. 여덟 상자이면 첫 두 상자 뒤의 CHUNK_GET과 CHUNK_RESPONSE 세 쌍을 본다. 비어 있는 상자가 없어야 한다.
2. 세 쌍은 각각 첫 줄이 대응하는 메시지 이름이고, 둘째 줄은 Handle과 한 칸, ASCII 숫자 한 자리에서 세 자리로 모두 같아야 한다. 여덟 상자일 때는 첫 상자의 첫 줄이 GET_MEASUREMENTS이고 둘째 상자의 전체 행이 ERROR, ErrorCode=LargeResponse, Handle = 과 한 칸 및 같은 핸들이어야 한다.
3. 각 쌍의 셋째 줄은 Chunk Sequence와 한 칸, 한 자리에서 다섯 자리의 ASCII 숫자가 일치하고 0에서 시작해 정수로 엄격히 증가한다.
4. 전송은 요청, 수신은 응답에서 Chunk와 순서 번호와 Data를 한 칸으로 이은 줄, Chunk Size에 선택적 콜론과 한 칸, 0으로 시작하지 않는 양의 ASCII 정수와 한 칸 및 Bytes가 이어지는 줄이 하나씩 있어야 한다. Last Chunk는 이들 데이터 상자 중 마지막에만 한 번 있어야 한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| chunk-names | 보내기와 받기 예제 | 양쪽 모두 참 | 요청·응답 순서와 전송 쪽 데이터를 구분한다. |
| chunk-mismatch | 핸들 변경, 중복·역순 번호, 크기 누락, 마지막 표시 오류 | 거짓 | 문구마다 하나씩 바꾸어 대조한다. |
