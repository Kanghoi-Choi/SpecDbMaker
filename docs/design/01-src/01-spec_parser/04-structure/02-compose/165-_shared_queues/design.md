# _shared_queues 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._shared_queues`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 제출 큐 셋과 완료 큐 하나를 공유하는 구성의 위치와 방향을 확인한다.
- 호출 형태: 모듈 내부 일반 함수
- 실행 형태: 동기 일반 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 쪽에서의 좌표와 영역 크기 계약을 따른다.
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 원문 문자·위치·회전 계약을 따른다.
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 선의 방향과 범위 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: n 대 1 큐 대응도 후보의 문자를 원문 순서로 모았다.
- 정상 완료 시 보장: 관리·입출력 큐 이름, 코어 위치 및 양방향 화살촉의 대응이 확인된 경우만 참이다.
- 실패 시 보장: 입력을 수정하지 않는다. 계약 위반 등 예기치 않은 예외는 호출자에게 전달한다.
- 호출자 책임: 표제, 도해 경계와 다른 영역의 간섭을 확인한다.

## 호출 정의

```python
def _shared_queues(box: Box, chars: tuple[Char, ...], edges: tuple[Edge, ...]) -> bool:
    ...
```

## 매개변수

### 필수 매개변수

- `box`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름
  - 의미: 후보 도해 범위
  - 제약: 폭과 높이가 양수인 원문 영역이다.
- `chars`
  - 타입: `tuple[Char, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미: 도해 안의 문자
  - 제약: 제목 제외 후 원문 순서다.
- `edges`
  - 타입: `tuple[Edge, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미: 쪽의 원문 선
  - 제약: 같은 쪽 좌표계이며 중복은 허용한다.

## 반환값

`bool`. 두 코어의 큐 이름과 여덟 화살촉이 배치와 일치하는지 나타낸다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | 쪽에서의 좌표와 영역 크기 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | 원문 문자·위치·회전 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | 선의 방향과 범위 | 계약·선언 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 원문 문자 번호의 연속성 확인 | 계약·선언 | 호출부 작성 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 원문 문자 번호의 연속성 확인 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../164-_queue_tips/design.md](../164-_queue_tips/design.md) | 방향을 구분할 화살촉의 위치 확인 | 계약·선언 | 호출부 작성 전 |
| [../164-_queue_tips/design.md](../164-_queue_tips/design.md) | 방향을 구분할 화살촉의 위치 확인 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |

## 상세 동작

1. 연속한 원문 번호의 단일 문자들을 잇는다. Host, Controller, Core B, Core A로 시작하고 Controller Mgmt, AdminSubmissionQueue, AdminCompletionQueue로 끝나야 한다. 이름 사이의 구분자는 없다.
2. 중간은 I/O, Submission 또는 Completion, Queue, 한 칸과 ASCII 대문자 하나가 이어지는 형식이며 서로 다른 여섯 글자가 있어야 한다. 회전은 0°이며 이 여섯 글자만 미확정도 허용한다.
3. Queue의 첫 글자 가로 위치 순서로 정렬한다. 앞의 두 관리 큐와 그다음 두 입출력 큐는 각각 제출과 완료, 나머지 입출력은 제출 셋과 완료 하나다. Core A의 첫 글자는 2·4번째, Core B는 5·8번째 큐의 시작점 사이에 있어야 한다. 두 Core 이름과 Controller Mgmt의 모든 문자는 Host 첫 글자 아랫변과 종류 이름 첫 글자 중 가장 높은 윗변 사이에 있어야 한다.
4. 모든 큐 이름 끝 글자의 가장 낮은 아랫변부터 Controller의 첫 글자 윗변까지 후보 폭에 든 화살촉 여덟 개를 구한다. 왼쪽부터 순서대로 각 Queue 다섯 글자, 종류와 동작 이름의 가로 범위 안에 있어야 한다. Host의 첫 글자 아래로 종류, 동작, Queue 순으로 첫 글자의 윗변이 내려가야 한다.
5. Queue부터 끝 글자까지 왼쪽 좌표가 증가하고 이웃 문자 윗변의 차이가 0.5포인트 이하여야 한다. 화살촉은 같은 동작의 첫 관리 큐에 비해 높이 차이가 0.5포인트 이내이고 첫 완료 화살촉이 첫 제출보다 1포인트를 초과하여 높아야 한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| shared-queues | 관리자 쌍과 코어 두 개, 완료 큐를 공유한 제출 큐 셋 | 참 | Base의 그림 7에서 이름과 화살촉 여덟 개를 대조한다. |
| shared-mismatch | 겹치는 이름·화살촉의 잘못된 높이·같은 방향·역순 코어 | 거짓 | 위치와 이름을 하나씩 바꿔 대조한다. |
| shared-positions | Core가 화살표와 겹치거나 I/O가 옆 큐에 붙은 배치 | 거짓 | 두 판본에서 내부 표제 높이와 종류 이름 폭을 각각 바꾼다. |
