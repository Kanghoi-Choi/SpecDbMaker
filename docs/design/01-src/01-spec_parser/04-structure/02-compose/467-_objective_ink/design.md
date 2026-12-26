# spec_parser.structure.compose._objective_ink 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._objective_ink`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 세로로 합친 열의 Objective 머리에서 이중 음영과 테두리, 한 줄 글자를 대조한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 읽은 문자와 배치
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선 조각과 방향
- [../466-_objective_frame/design.md](../466-_objective_frame/design.md)의 배경과 격자의 원래 순서와 위치
- [../14-_source_sequence/design.md](../14-_source_sequence/design.md)의 머리칸의 글자 연속성

## 사용 조건과 보장

- 사용 전 조건: 모든 원문 자료는 한 문서에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: 지정한 모든 조건을 만족할 때에만 참이다.
- 실패 시 보장: 근거가 모자라거나 충돌하면 거짓이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 입력 자료를 보존하고 보류 시 기존 후보를 사용한다.

## 호출 정의

```python
def _objective_ink(gap: Box, chars: tuple[Char, ...], edges: tuple[Edge, ...]) -> bool:
    ...
```

모듈 함수이므로 암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `gap`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 첫 행의 비어 있는 마지막 격자
- `chars`
  - 타입: `tuple[Char, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 빠진 칸에 인쇄된 문자 전체
- `edges`
  - 타입: `tuple[Edge, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 현재 쪽의 모든 원문 획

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
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 읽은 문자와 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge` 선 조각과 방향 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../466-_objective_frame/design.md](../466-_objective_frame/design.md) | 배경과 격자의 원래 순서와 위치 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../466-_objective_frame/design.md](../466-_objective_frame/design.md) | 배경과 격자의 원래 순서와 위치 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 머리칸의 글자 연속성 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 머리칸의 글자 연속성 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 격자에서 왼쪽·오른쪽 0.4포인트, 위 0.6포인트, 아래 0.5포인트 미만까지 벗어날 수 있는 범위 안에 완전히 들어오는 모든 획을 순서대로 모은다. 82획일 때 너비·높이는 71.18과 21.285, 61획일 때는 71.16과 21.48포인트여야 한다. 그 외의 획은 격자의 좌우 0.5포인트, 위아래 1포인트 안쪽을 지나면 안 된다.
2. [../466-_objective_frame/design.md](../466-_objective_frame/design.md)에서 82획일 때만 가는 띠 형식으로 보고 왼쪽 위에서의 위치와 방향을 대조한다. 각 위치와 크기는 0.001포인트와 계산 오차 10억분의 1포인트 이내다.
3. 0부터 세어 5, 6번인 안쪽 배경의 위아래에서 Objective와 공백 한 글자가 [../14-_source_sequence/design.md](../14-_source_sequence/design.md)의 원문 순서로 이어진다. 글꼴은 회전 없는 Arial-BoldMT, 크기와 높이는 9포인트다. 왼쪽에서 첫 글자가 시작하고 오른쪽 안에 끝나며 한 줄의 동일한 높이에서 글자가 0.07포인트 및 계산 오차 이내로 이어져야 한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| objective-ink | 가로로 여러 조각인 윗변과 중앙 안쪽 배경 | 전체 선과 머리 한 줄이 인쇄 순서로 맞을 때만 참 | 두 종류의 음영·윗변·글꼴·횟수·잘린 선 및 내부 글자나 공백의 손실을 확인한다. |
