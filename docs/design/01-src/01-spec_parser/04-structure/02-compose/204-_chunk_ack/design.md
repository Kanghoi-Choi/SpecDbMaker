# _chunk_ack 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._chunk_ack`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 분할 전송 확인 응답에서 다음 쪽 한 행과 바이트 위치가 이어지는지 확인한다.
- 호출 형태: 모듈 내부 일반 함수
- 실행 형태: 동기 일반 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다.

## 참조 계약

- [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md)의 표의 칸과 머리글 계약을 따른다.
- [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md)의 좌표·읽은 값·조각 계약을 따른다.
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 문자와 방향 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 같은 크기의 연속 두 쪽에서 같은 확정 절과 열 위치, 닫힌 표 경계와 반복 머리글을 확인했다. 앞 표에만 번호 표제가 있다.
- 정상 완료 시 보장: 확인 응답의 고정 길이 필드 뒤에 대응하는 가변 길이 필드 한 행이 있고 페이지 위치가 일치할 때만 참이다.
- 실패 시 보장: 입력을 수정하지 않는다. 계약 위반 등 예기치 않은 예외는 호출자에게 전달한다.
- 호출자 책임: 실제 표를 합치고 중복된 머리행은 근거로 보존한다. 두 데이터 행의 좌표와 원문 대응을 구별한다.

## 호출 정의

```python
def _chunk_ack(
    left: TableContent, right: TableContent, title: str, end: float, height: float, ys: list[float],
) -> bool:
    ...
```

## 매개변수

### 필수 매개변수

- `left`
  - 타입: `TableContent`
  - 전달 방식: 위치 또는 이름
  - 의미: 먼저 인쇄된 응답 필드
  - 제약: 앞쪽 마지막 표
- `right`
  - 타입: `TableContent`
  - 전달 방식: 위치 또는 이름
  - 의미: 다음 쪽 첫 표
  - 제약: 같은 절
- `title`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름
  - 의미: 정규화한 캡션
  - 제약: 앞 표의 번호 표제
- `end`
  - 타입: `float`
  - 전달 방식: 위치 또는 이름
  - 의미: 앞 표의 아래 좌표
  - 제약: 위쪽 원점 기준
- `height`
  - 타입: `float`
  - 전달 방식: 위치 또는 이름
  - 의미: 두 쪽 높이
  - 제약: 같은 크기의 두 쪽
- `ys`
  - 타입: `list[float]`
  - 전달 방식: 위치 또는 이름
  - 의미: 뒤 표의 가로선 위치
  - 제약: 위에서부터 순서대로

## 반환값

확인한 두 부분이 같은 표이면 True이며 다른 경우 False다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md) | 표의 칸과 머리글 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md) | 좌표·읽은 값·조각 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | 문자와 방향 | 계약·선언 | 구현 착수 전 |

## 상세 동작

1. 표제는 Table 번호, 줄표와 CHUNK_SEND_ACK 응답 형식 이름을 포함한다. 앞 표는 쪽 높이의 75% 이상 80% 미만에서 끝난다. 뒤 표는 다음 쪽 위 15% 안에서 시작하며 세 가로선은 위쪽부터 차례대로 놓인다. 뒤쪽 표 전체 높이를 앞 표 아래에 더하면 쪽 높이의 90%를 넘어야 한다. 쪽 높이 비율의 경계와의 차이가 10⁻⁹포인트 이내이면 같은 값으로 취급한다.
2. 앞과 뒤가 각각 6행과 2행의 네 열 표이고 첫 행만 머리글이다. 각 위치에 정확히 한 칸이 있다. 병합·중첩·미판독·빈 값이 없어야 하고 문자 근거가 있는 가로쓰기만 확인한다. 공백을 정리한 뒤 Byte offset, Field, Size (bytes), Description이 양쪽에서 같아야 한다.
3. 바이트 위치 0에서 시작해 SPDMVersion, RequestResponseCode, Param1, Param2, ChunkSeqNo의 순서와 크기 1·1·1·1·2를 확인한다. 뒤 한 행은 6에서 시작하는 가변 길이 ResponseToLargeRequest다. 확인 응답과 요청을 가리키는 설명 및 마지막 행의 LastChunk와 EarlyErrorDetected 조건을 함께 확인한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| chunk-ack | 같은 응답의 마지막 한 행 및 다른 이름·바이트 위치·머리글·경계·표제 | 위치와 내용이 일치하는 두 표만 연결 | SPDM 1.3.1·1.3.2의 190~191쪽과 두 화면 모두에 별도 표제가 있는 사례를 대조한다. |
| chunk-ack-height | 쪽 높이 800, 앞 끝 618.0086과 다음 표 90.1021~192.0935 | 합계가 90% 경계여서 False | 상단 15% 및 앞 끝 75·80%와 합계 90%의 경계·양쪽을 비교한다. |
