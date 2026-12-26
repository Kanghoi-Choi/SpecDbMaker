# spec_parser.structure.base_figures._sequence_ink 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.base_figures._sequence_ink`
- 구현 위치: [../../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../../src/spec_parser/structure/base_figures.py)
- 동작: 검색 서비스 순서도에 있는 357개 획의 종류와 좌표를 순서대로 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선 조각과 방향
- [../47-_sequence_lanes/design.md](../47-_sequence_lanes/design.md)의 두 세로축과 메시지 열의 배치
- [../49-_sequence_marks/design.md](../49-_sequence_marks/design.md)의 순번과 설명 배치

## 사용 조건과 보장

- 사용 전 조건: 모든 원문 자료는 한 문서에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: 지정한 모든 조건을 만족할 때에만 참이다.
- 실패 시 보장: 근거가 모자라거나 충돌하면 거짓이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 입력 자료를 보존하고 보류 시 기존 후보를 사용한다.

## 호출 정의

```python
def _sequence_ink(box: Box, edges: tuple[Edge, ...], short: bool) -> bool:
    ...
```

모듈 함수이므로 암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `box`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 현재 쪽의 닫힌 도해 외곽
- `edges`
  - 타입: `tuple[Edge, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 외곽 안에 있는 모든 원문 획. 중복과 방향을 유지한다.
- `short`
  - 타입: `bool`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 일부 메시지 표기 폭이 짧은 배치이면 참

## 반환값

- 정확한 타입: `bool`
- 지정한 모든 조건을 만족할 때에만 참이다.
- 근거가 모자라거나 충돌하면 거짓이다.

## 상태·외부 변화

입력과 그 내부 자료를 변경하지 않는다. 파일이나 네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 원문 좌표 네 개로 나타낸 영역 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge` 선 조각과 방향 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../47-_sequence_lanes/design.md](../47-_sequence_lanes/design.md) | 두 세로축과 메시지 열의 배치 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../47-_sequence_lanes/design.md](../47-_sequence_lanes/design.md) | 두 세로축과 메시지 열의 배치 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../49-_sequence_marks/design.md](../49-_sequence_marks/design.md) | 순번과 설명 배치 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../49-_sequence_marks/design.md](../49-_sequence_marks/design.md) | 순번과 설명 배치 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 폭 468.1~468.8과 높이 402.9~403.1포인트를 벗어나면 보류한다. 그림 왼쪽 위를 원점으로 폭 468.16과 높이 403.01에 맞춘다. 크기와 좌표의 허용 범위에는 10억분의 1의 계산 오차를 더 허용한다.
2. 0부터 센 34번 획이 v이면 얇은 테두리 방식이다. [../47-_sequence_lanes/design.md](../47-_sequence_lanes/design.md)에서 표기 폭과 테두리 방식에 맞게 구한 외곽에 [../49-_sequence_marks/design.md](../49-_sequence_marks/design.md)의 순번과 설명을 잇는다.
3. 처음 25획은 모두 v다. 다음 여덟 획은 h 둘과 v 둘이 두 번 나오며 위치 차이가 0.002 이하여야 한다. 이후는 얇은 외곽 방식의 세로선만 v, 나머지는 other다. 이중 외곽 이외의 위치 오차는 0.04까지 허용한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| sequence-ink | 이중선 간격·판본별 배경 너비가 다른 흐름도 | 원래 순서에서 위치와 방향이 전부 맞아야 참 | 시작점과 화살촉·두 축, 순번과 중괄호, 한쪽 설명선과 겹선의 누락과 위치 변경을 대조한다. |
