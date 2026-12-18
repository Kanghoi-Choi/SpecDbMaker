# _command_diagram 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._command_diagram`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 위쪽 눈금과 오른쪽 바이트 끝 표기까지 포함한 명령 도해의 경계를 정한다.
- 호출 형태: 모듈 내부 일반 함수
- 실행 형태: 동기 일반 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 쪽에서의 좌표와 영역 크기 계약을 따른다.
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 원문 문자·위치·회전 계약을 따른다.
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 선의 방향과 범위 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 선과 칸이 겹쳐 미판독으로 남은 영역과 위쪽 Figure 캡션을 준비한다.
- 정상 완료 시 보장: 비트와 메시지 위치가 확인되고 다른 문자와 경계를 넘는 선이 없을 때만 확장한 영역을 반환한다.
- 실패 시 보장: 입력을 수정하지 않는다. 계약 위반 등 예기치 않은 예외는 호출자에게 전달한다.
- 호출자 책임: 다른 영역과 위쪽 표제의 연결 및 쪽 범위를 확인한다.

## 호출 정의

```python
def _command_diagram(box: Box, title: str, chars: tuple[Char, ...], edges: tuple[Edge, ...]) -> Box | None:
    ...
```

## 매개변수

### 필수 매개변수

- `box`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름
  - 의미: 충돌한 표와 선을 모두 포함하는 영역
  - 제약: 같은 쪽에서 폭과 높이가 양수다.
- `title`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름
  - 의미: 도해의 캡션 본문
  - 제약: 번호가 있는 Figure 표제다.
- `chars`
  - 타입: `tuple[Char, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미: 쪽의 원문 문자
  - 제약: 제외 문자와 제목을 빼되 공백을 유지한다.
- `edges`
  - 타입: `tuple[Edge, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미: 쪽 전체의 원문 선
  - 제약: 영역과 같은 좌표계를 사용한다. 중복은 허용한다.

## 반환값

`Box | None`. 원래 영역과 문자를 둘러싸는 여백 포함 좌표다. 성립하지 않으면 None이다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | 쪽에서의 좌표와 영역 크기 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | 원문 문자·위치·회전 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | 선의 방향과 범위 | 계약·선언 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 원문 순서와 누락을 확인한다. | 계약·선언 | 호출부 작성 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 원문 순서와 누락을 확인한다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../135-_command_axis/design.md](../135-_command_axis/design.md) | 맨 위의 바이트와 비트 눈금을 대조한다. | 계약·선언 | 호출부 작성 전 |
| [../135-_command_axis/design.md](../135-_command_axis/design.md) | 맨 위의 바이트와 비트 눈금을 대조한다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../136-_command_offsets/design.md](../136-_command_offsets/design.md) | 메시지 방향과 바이트 범위 및 마지막 위치를 대조한다. | 계약·선언 | 호출부 작성 전 |
| [../136-_command_offsets/design.md](../136-_command_offsets/design.md) | 메시지 방향과 바이트 범위 및 마지막 위치를 대조한다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../139-_drawing_extent/design.md](../139-_drawing_extent/design.md) | 도해 여백과 원문 및 선 간섭 확인 | 계약·선언 | 호출부 작성 전 |
| [../139-_drawing_extent/design.md](../139-_drawing_extent/design.md) | 여백과 경계 확인 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |

## 상세 동작

1. 원래 영역의 위쪽과 오른쪽으로 각 12포인트 넓힌 닫힌 사각형 안에 중심이 있는 문자를 모은다. 원래 영역의 공백은 남기고 추가 띠에만 있는 공백은 제외한다.
2. ID 길이, ID 문자열 순서로 정렬한다. 0° 원문 문자로 번호가 이어지며 비트 눈금, 표제와 메시지 방향, 오른쪽 바이트 표기가 모두 일치해야 한다.
3. [../139-_drawing_extent/design.md](../139-_drawing_extent/design.md)에 원래 경계, 모은 문자, 쪽의 대상 문자와 전체 선, 1.5포인트 여백을 전달해 반환값을 그대로 돌려준다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| command-diagram | +3~+0 윗눈금이나 N-1 꼬리가 처음 영역 밖에 있는 명령 도해 | 도해 전체를 돌려준다. | MI 네 곳의 원문 ID·바깥 글자·원문 촬영 영역을 대조한다. |
| command-clip | 넘어가는 선, 옆의 문구, 회전이나 ID 누락 | None | 원문과 간섭을 넣은 후보를 대조한다. |
