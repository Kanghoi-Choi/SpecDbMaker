# spec_parser.structure.compose._message_series 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._message_series`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 같은 바이트 머리 아래 메시지의 첫 네 필드 또는 구조의 모든 필드가 이어지는지 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../326-_byte_stride/design.md](../326-_byte_stride/design.md)의 인접한 두 바이트 행의 위치·길이와 이어지는 항이 일치하는지 확인한다.
- [../365-_capability_rows/design.md](../365-_capability_rows/design.md)의 무번호 응답 필드와 값 대조

## 사용 조건과 보장

- 사용 전 조건: 각 표의 열 순서대로 판독한 행들을 준다.
- 정상 완료 시 보장: 머리와 바이트 위치가 일치하고 한 메시지 또는 구조의 필드형과 일치할 때 참이다.
- 실패 시 보장: 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _message_series(
    title: str | None, first: tuple[tuple[str, ...], ...], last: tuple[tuple[str, ...], ...],
) -> bool:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `title`
  - 타입: `str | None`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 앞 표의 정규화한 제목 또는 없음
- `first`
  - 타입: `tuple[tuple[str, ...], ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 앞 표의 머리와 본문 전체
- `last`
  - 타입: `tuple[tuple[str, ...], ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 뒤 표의 머리와 본문 전체

## 반환값

- 정확한 타입: `bool`
- 머리와 바이트 위치가 일치하고 한 메시지 또는 구조의 필드형과 일치할 때 참이다.
- 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../326-_byte_stride/design.md](../326-_byte_stride/design.md) | 인접한 두 바이트 행의 위치·길이와 이어지는 항이 일치하는지 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../326-_byte_stride/design.md](../326-_byte_stride/design.md) | 앞 마지막 행과 뒤 첫 데이터 행의 오프셋 관계를 대조한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../365-_capability_rows/design.md](../365-_capability_rows/design.md) | 무번호 기능 조회 요청·응답의 필드 순서와 코드 및 크기 설명을 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../365-_capability_rows/design.md](../365-_capability_rows/design.md) | 전체 응답 열과 코드 및 크기 항목 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 두 표는 머리와 본문을 갖고 머리는 Byte offset, Field, Size (bytes), Description 순이다. _byte_stride로 앞쪽 마지막 행과 뒤쪽 첫 데이터 행을 비교한다.
2. 표제가 없으면 OperationalModeCapabilties, OperationalModeState, DeviceModeCapabilties, DeviceModeState 네 필드를 실제 철자 그대로 대조한다. 각각 4바이트로 0부터 4씩 증가한다.
3. 번호가 붙은 KeySchedule structure이면 AlgType·AlgCount·AlgSupported·AlgExternal이 각각 0·1·2·4에서 시작한다. 처음 세 크기는 1·1·2, 마지막은 4* ExtAlgCount5 뒤에 작은따옴표가 있거나 없다.
4. 번호 없는 Successful CAPABILITIES response message format은 앞쪽 10행과 뒤쪽 2행에 한정한다. 첫 표에 뒤의 본문 한 행을 붙여 [../365-_capability_rows/design.md](../365-_capability_rows/design.md)에 응답으로 전달한다. 코드·설명·버전과 예약 표기가 맞아야 한다. SPDMVersion·RequestResponseCode·Param1·Param2·Reserved·CTExponent는 0~5번에서 각 한 바이트다. 6번 Reserved는 두 바이트, 8번 Flags·12번 DataTransferSize·16번 MaxSPDMmsgSize는 각각 네 바이트다. 마지막 칸은 응답자의 큰 메시지 전송 크기 설명으로 시작한다. 표제에 없는 번호를 추정하지 않는다.
5. 그 밖에는 Table과 양의 1~4자리 번호 및 긴 줄표 다음에 선택적인 Successful, 대문자로 시작하는 대문자·숫자·밑줄 이름, request 또는 response와 message format이 한 칸씩으로 이어져야 한다. 반복 머리를 뺀 앞 네 필드는 0~3에서 시작하는 1바이트 SPDMVersion, RequestResponseCode, Param1, Param2다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _message_series-01 schema | 머리와 이어진 네 필드, 고유한 두 구조 | 지정한 구조만 참 | 양쪽의 머리·표제·열 순서와 필드값을 변경한다. |
| _message_series-02 4단계 무번호 응답 | 응답 전체와 뒤쪽 크기 한 행 또는 비슷한 요청 | 앞의 필드·코드와 뒤쪽 마지막 행이 모두 맞아야 참 | 1.2.3의 55~56쪽을 기준으로 잘못된 크기·위치·코드·필드 순서 및 추가 행을 비교한다. |
