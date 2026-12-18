# _packet_fields 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._packet_fields`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 패킷의 네 행과 머리부 아홉 칸에 대응하는 선과 원래 표기를 확인한다.
- 호출 형태: 모듈 내부 일반 함수
- 실행 형태: 동기 일반 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 원문 가시 좌표의 왼쪽·위·오른쪽·아래 계약을 따른다.
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 원래 문자 ID·내용·글꼴 계약을 따른다.
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 선 외곽의 네 좌표 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 같은 쪽의 원문 좌표와 실제 문자·선이 제공된다.
- 정상 완료 시 보장: 대상 안의 실제 문자와 선만 비교한다. 원문과 배치는 바꾸지 않는다.
- 실패 시 보장: 입력을 수정하지 않는다. 계약 위반 등 예기치 않은 예외는 호출자에게 전달한다.
- 호출자 책임: 다른 영역·표제·구성 요소의 근거도 확인한 뒤에만 그림으로 결정한다.

## 호출 정의

```python
def _packet_fields(body: Box, group: tuple[Char, ...], edges: tuple[Edge, ...]) -> bool:
    ...
```

## 매개변수

### 필수 매개변수

- `body`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름
  - 의미: 바이트 눈금부터 끝 행까지의 선 묶음
  - 제약: 아래의 별도 범례를 포함하지 않은 원래 후보 외곽이다.
- `group`
  - 타입: `tuple[Char, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미: 그림 구성 문자
  - 제약: 같은 쪽의 원문 순서다.
- `edges`
  - 타입: `tuple[Edge, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미: 판정할 선 전체
  - 제약: 동일한 가시 쪽의 모든 원문 선이다.

## 반환값

`bool`. 본체 표식과 모든 칸의 테두리가 확인되면 참이다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | 원문 가시 좌표의 왼쪽·위·오른쪽·아래 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | 원래 문자 ID·내용·글꼴 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | 선 외곽의 네 좌표 | 계약·선언 | 구현 착수 전 |
| [../209-_packet_box/design.md](../209-_packet_box/design.md) | 구획의 네 변 대조 | 계약·선언 | 호출부 작성 전 |
| [../209-_packet_box/design.md](../209-_packet_box/design.md) | 구획의 네 변 대조 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |

## 상세 동작

1. 본체 왼쪽·위쪽을 원점으로 폭을 32로 나눈 값 P, 높이를 17.25로 나눈 값 H로 가로·세로 단위를 삼는다. 6포인트 초과 16포인트 미만의 P에 대해 H는 0.95~1.05P다.
2. 1.75~5.25H의 Physical Medium Specific Header, 7.25~13.75H의 Packet Payload, 13.75~17.25H의 Physical Medium Specific Trailer는 전폭이다.
3. 5.25~7.25H의 머리부는 0, 1, 2, 4, 5, 8, 16, 24, 28, 32P의 경계로 나눈다. 차례로 SOM, EOM, PktSeq#, TO, Msgtag, SourceEndpoint ID, DestinationEndpoint ID, Reserved, HeaderVersion이다. 인쇄된 줄을 이을 때 별도 문자를 넣지 않고 실제 공백만 포함한다.
4. 각 칸의 경계 안쪽에 중심이 있는 문자들을 원문 순서로 이어 이름과 대조한다. 0.1P 오차로 네 변을 확인한다. 한 칸이라도 부족하면 거짓이다.
5. 행 높이의 양 끝에 10⁻⁹포인트의 표현 오차를 허용한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| packet-fields | 전폭 세 구획과 아홉 필드 | 참 | MI의 실제 가로·세로 글자, 아주 작은 SOM 칸과 전체 폭의 바깥 선을 확인한다. |
| packet-field-gap | 표기나 외곽 누락 | 거짓 | 인접 필드 이름·선 하나를 바꾸고 반환값을 확인한다. |
