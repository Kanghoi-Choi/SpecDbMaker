# spec_parser.structure.nvm_figures._atomic_strokes 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.nvm_figures._atomic_strokes`
- 구현 위치: [../../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../../src/spec_parser/structure/nvm_figures.py)
- 동작: 원자성 그림의 네 세로선에 막대와 위아래 괄호 및 줄을 맞춘다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선 조각과 방향
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 원문 문자와 줄의 배치
- [../03-_atomic_bars/design.md](../03-_atomic_bars/design.md)의 위의 세 막대와 아래 한 막대
- [../02-_atomic_brace/design.md](../02-_atomic_brace/design.md)의 경계와 막대에 대응하는 굽은 괄호
- [../04-_atomic_labels/design.md](../04-_atomic_labels/design.md)의 각 인쇄 문구의 내용과 위치

## 사용 조건과 보장

- 사용 전 조건: 모든 원문 자료는 한 문서에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: 지정한 모든 조건을 만족할 때에만 참이다.
- 실패 시 보장: 근거가 모자라거나 충돌하면 거짓이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 입력 자료를 보존하고 보류 시 기존 후보를 사용한다.

## 호출 정의

```python
def _atomic_strokes(frame: Box, edges: tuple[Edge, ...], lines: tuple[Line, ...]) -> bool:
    ...
```

모듈 함수이므로 암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `frame`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 후보의 네 세로선이 차지하는 범위
- `edges`
  - 타입: `tuple[Edge, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 외곽 안에 있는 모든 원문 획. 중복과 방향을 유지한다.
- `lines`
  - 타입: `tuple[Line, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 외곽 안 원문 줄. 각 줄의 문자와 위치를 유지한다.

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
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 원문 문자와 줄의 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../03-_atomic_bars/design.md](../03-_atomic_bars/design.md) | 위의 세 막대와 아래 한 막대 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../03-_atomic_bars/design.md](../03-_atomic_bars/design.md) | 위의 세 막대와 아래 한 막대 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../02-_atomic_brace/design.md](../02-_atomic_brace/design.md) | 경계와 막대에 대응하는 굽은 괄호 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../02-_atomic_brace/design.md](../02-_atomic_brace/design.md) | 경계와 막대에 대응하는 굽은 괄호 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../04-_atomic_labels/design.md](../04-_atomic_labels/design.md) | 각 인쇄 문구의 내용과 위치 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../04-_atomic_labels/design.md](../04-_atomic_labels/design.md) | 각 인쇄 문구의 내용과 위치 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 인쇄 순서대로 네 세로선 뒤에 비직교 도형 획 68개가 이어져야 한다. 세로선은 가로순으로 정렬한다. 높이는 178과 180 사이이고 간격은 126과 131 사이로 경곗값은 제외한다. 네 선의 양끝 높이와 바깥 두 선, 각 세로선의 양끝 가로 좌표는 후보와 0.001포인트 이내로 맞아야 한다.
2. 0부터 센 30~53번째 획 뒤에 4~11번째 획을 놓아 [../03-_atomic_bars/design.md](../03-_atomic_bars/design.md)로 위 세 막대와 아래 막대를 찾는다.
3. 왼쪽부터 세 번 [../02-_atomic_brace/design.md](../02-_atomic_brace/design.md)로 위아래 괄호를 하나씩 확인한다. 12번째부터 여섯 획씩 위쪽 경계 사이에, 54번째부터 여섯 획씩 아래 막대 밑의 해당 쓰기 폭에 맞춘다. [../04-_atomic_labels/design.md](../04-_atomic_labels/design.md)에 줄·세로선·막대·위끝을 준다.
4. 위의 수치 허용 범위에서 계산 차이가 10억분의 1포인트 이내이면 허용 구간의 해당 경곗값으로 본다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| atomic-shape | 인쇄 순서대로 그린 72획과 29줄 | 도해의 경계와 쓰기 영역이 일치할 때 참 | 경계선·세 묶음·한 개의 긴 막대가 함께 맞는지 확인한다. |
| atomic-shape-miss | 다른 표 구간·선 종류·순서·개수 변화 | 거짓 | 네 경계선과 괄호의 각 변을 이동하거나 바꾸어 본다. |
