# _transfer_cells 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._transfer_cells`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 분할 수신 요청 또는 응답 표에서 실제 바이트 배열과 설명을 확인한다.
- 호출 형태: 모듈 내부 일반 함수
- 실행 형태: 동기 일반 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다.

## 참조 계약

- [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md)의 표의 행·열·머리글 계약을 따른다.
- [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md)의 셀의 위치와 원문 계약을 따른다.
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 문자의 방향과 원문 순번 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 격자와 셀 원문을 읽은 뒤 번호 표제의 메시지 종류를 구분했다.
- 정상 완료 시 보장: 필드 이름과 바이트 위치, 코드 설명이 표제에 맞을 때만 참이다.
- 실패 시 보장: 입력을 수정하지 않는다. 계약 위반 등 예기치 않은 예외는 호출자에게 전달한다.
- 호출자 책임: 도입 문구·표제·쪽 위치와 열 배치 및 소속을 함께 확인한다.

## 호출 정의

```python
def _transfer_cells(table: TableContent, request: bool) -> bool:
    ...
```

## 매개변수

### 필수 매개변수

- `table`
  - 타입: `TableContent`
  - 전달 방식: 위치 또는 이름
  - 의미: 분할 수신 표
  - 제약: 같은 확정 절의 표
- `request`
  - 타입: `bool`
  - 전달 방식: 위치 또는 이름
  - 의미: 요청인지 여부
  - 제약: 요청은 True, 응답은 False

## 반환값

필드 배열과 설명에서 지정한 메시지 형식을 확인하면 True이며 그 밖에는 False다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md) | 표의 행·열·머리글 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md) | 셀의 위치와 원문 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | 문자의 방향과 원문 순번 | 계약·선언 | 구현 착수 전 |

## 상세 동작

1. 머리글은 첫 행 하나이고 네 열이며 요청은 6행, 응답은 10행이다. 병합·중첩·빈 내용·미판독이 없고 모든 칸에 수평 원문 근거가 있어야 한다.
2. 공백을 정리한 뒤 네 열의 Byte offset·Field·Size (bytes)·Description을 확인한다. SPDMVersion부터 ChunkSeqNo까지의 다섯 필드 이름과 위치 0·1·2·3·4 및 길이 1·1·1·1·2가 일치한다.
3. 요청은 요청 코드 0x86 및 CHUNK_GET과 조각의 순서 번호 설명을 확인한다. 응답은 코드 0x06 및 CHUNK_RESPONSE와 이어지는 위치 6·8·12·12 + L0, 이름 Reserved·ChunkSize·LargeMessageSize·SPDMchunk 및 크기 2·4·L0 = 0 or 4·Variable을 확인한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| transfer-fields | 네 열의 실제 요청·응답과 누락된 필드·가로세로 병합·다른 응답 코드 | 위치·내용·코드가 맞는 표만 참 | SPDM 1.2.1의 표 87·88의 전 칸 및 표 98과 바뀐 이름·번호·설명을 비교한다. |
