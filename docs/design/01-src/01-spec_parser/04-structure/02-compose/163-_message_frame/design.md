# _message_frame 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._message_frame`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 판독된 요청 표의 위쪽 비트 눈금과 오른쪽 바이트 표기를 포함한 바깥 범위를 구한다.
- 호출 형태: 모듈 내부 일반 함수
- 실행 형태: 동기 일반 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 쪽에서의 좌표와 영역 크기 계약을 따른다.
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 원문 문자·위치·회전 계약을 따른다.
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 선의 방향과 범위 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 판독된 표와 맞은편의 독립된 왼쪽 세로선 및 실제 행 높이를 확인했다.
- 정상 완료 시 보장: 명령 표제와 눈금, 바이트 표기와 각 행이 대응해야만 별도 위치 근거를 돌려준다.
- 실패 시 보장: 입력을 수정하지 않는다. 계약 위반 등 예기치 않은 예외는 호출자에게 전달한다.
- 호출자 책임: 경쟁 후보와 캡션 거리를 확인해 실제 격자와 외부 글자를 유지하며 표제를 연결한다.

## 호출 정의

```python
def _message_frame(
    box: Box, tick: Box, title: str, rows: tuple[float, ...], chars: tuple[Char, ...], edges: tuple[Edge, ...],
) -> Box | None:
    ...
```

## 매개변수

### 필수 매개변수

- `box`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름
  - 의미: 요청 표 격자의 원래 범위
  - 제약: 같은 쪽의 유효한 상자다.
- `tick`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름
  - 의미: 왼쪽 비트 눈금 후보
  - 제약: 한 쪽의 세로선 영역이다.
- `title`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름
  - 의미: 표제 원문
  - 제약: 번호와 명칭을 포함한다.
- `rows`
  - 타입: `tuple[float, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미: 판독된 표의 행 경계
  - 제약: 첫 윗변과 마지막 아랫변을 포함하는 여덟 개 좌표다.
- `chars`
  - 타입: `tuple[Char, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미: 쪽의 원문 글자
  - 제약: 다른 글자도 보존한다.
- `edges`
  - 타입: `tuple[Edge, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미: 쪽의 모든 획
  - 제약: 원래 후보와 같은 쪽 좌표계다.

## 반환값

`Box | None`. 눈금과 바이트 표기를 포함하는 사각형이며 근거가 부족하면 `None`이다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | 쪽에서의 좌표와 영역 크기 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | 원문 문자·위치·회전 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | 선의 방향과 범위 | 계약·선언 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 연속된 글자 번호 대조 | 계약·선언 | 호출부 작성 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 연속된 글자 번호 대조 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../135-_command_axis/design.md](../135-_command_axis/design.md) | 네 바이트, 눈금 32개와 오프셋 대조 | 계약·선언 | 호출부 작성 전 |
| [../135-_command_axis/design.md](../135-_command_axis/design.md) | 네 바이트, 눈금 32개와 오프셋 대조 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../136-_command_offsets/design.md](../136-_command_offsets/design.md) | 메시지 방향, 가변 길이와 바이트 위치 대조 | 계약·선언 | 호출부 작성 전 |
| [../136-_command_offsets/design.md](../136-_command_offsets/design.md) | 메시지 방향, 가변 길이와 바이트 위치 대조 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../139-_drawing_extent/design.md](../139-_drawing_extent/design.md) | 원문과 여백의 간섭 확인 | 계약·선언 | 호출부 작성 전 |
| [../139-_drawing_extent/design.md](../139-_drawing_extent/design.md) | 원문과 여백의 간섭 확인 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |

## 상세 동작

1. 공백을 정리한 제목은 Figure 다음 공백과 ASCII 십진수 뒤 `: PCIe Command Request Format`으로 끝나는 전체 문구다. 8개 경계가 있어야 한다. 표 너비의 32분의 1을 한 비트로 쓴다.
2. 왼쪽 눈금은 실제 수직선과 같고 폭은 0 초과 1포인트 이하, 오른쪽과 표 왼쪽 차이는 1포인트 이하다. 아랫변은 표 위쪽에서 위로 0~1포인트 이내이고 높이는 1비트 초과 2비트 미만이다.
3. 왼쪽 세로선 왼쪽부터 표 오른쪽으로 4비트, 표 위쪽보다 2.5비트 위부터 표 아래까지 중심이 들어오는 글자를 경계 포함으로 모은다. ID 길이와 문자열순으로 정렬해 원문 번호가 이어지고 모두 수평인지, 명령 눈금과 바이트 구간이 맞는지 대조한다.
4. 표 위쪽보다 아랫변이 위인 글자는 앞 40자 전체와 같고 표 폭 안에 들어와야 한다. 표 오른쪽보다 왼쪽 경계가 오른쪽에 있는 글자의 원문은 `Byte 0<Byte 4<Byte 8<Byte 12<Byte 16<Byte N<Bytes20 to N-1<`다. 부등호 일곱 개의 윗변을 오름차순으로 읽으면 각각 대응한 행 안에 있어야 한다. 원래 격자 폭과 해당 행 위아래 안에 온전히 포함된 글자를 이으면 3~7행의 값은 각각 `PCIe Request Dword 0`, `PCIe Request Dword 1`, `PCIe Request Dword 2`, `Request Data (optional)`, `Message Integrity Check`다. 한 행의 왼쪽 좌표가 차례로 증가하며 이웃 문자 윗변의 차이는 0.5포인트 이하다.
5. 표와 눈금의 왼쪽 중 작은 값, 눈금 위쪽, 표 오른쪽과 아래쪽을 기준으로 모은 문자·전체 원문·모든 획과 1.5포인트 여백을 대조한 값을 반환한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| request-frame | 32비트 표, 왼쪽 선과 일곱 개의 바이트 표시 | 눈금과 오른쪽 표시를 담은 영역 | MI 1.2a의 118쪽에서 제목과 끝 공백을 제외하는지 확인한다. |
| request-mismatch | 다른 명령, 줄 순서·오프셋·선·화살표 오류, 침범한 글자 | None | 제목과 한 행의 위치, 글자 번호, 선을 바꾸어 확인한다. |
| request-order | 응답 명칭 또는 두 Dword의 위치 교환 | None | 다른 문자와 획을 보존한 채 데이터 행만 변경해 대조한다. |
