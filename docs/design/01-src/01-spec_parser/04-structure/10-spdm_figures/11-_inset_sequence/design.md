# spec_parser.structure.spdm_figures._inset_sequence 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.spdm_figures._inset_sequence`
- 구현 위치: [../../../../../../../src/spec_parser/structure/spdm_figures.py](../../../../../../../src/spec_parser/structure/spdm_figures.py)
- 동작: 한 열에서 큰 상자와 안쪽의 작은 상자, 밑의 비교 줄과 주석을 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 원문 문자와 줄의 배치
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 원문 격자와 표의 칸 후보
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선 조각과 방향
- [../10-_inset_arrow/design.md](../10-_inset_arrow/design.md)의 큰 상자와 작은 상자의 화살표 연결
- [../13-_inset_grid/design.md](../13-_inset_grid/design.md)의 큰 상자와 그 안의 세 칸 대조

## 사용 조건과 보장

- 사용 전 조건: 모든 원문 자료는 한 문서에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: 지정한 모든 조건을 만족할 때에만 참이다.
- 실패 시 보장: 근거가 모자라거나 충돌하면 거짓이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 입력 자료를 보존하고 보류 시 기존 후보를 사용한다.

## 호출 정의

```python
def _inset_sequence(
    boxes: tuple[Box, ...], lines: tuple[Line, ...], tables: tuple[TableCandidate, ...],
    edges: tuple[Edge, ...], count: int,
) -> bool:
    ...
```

모듈 함수이므로 암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `boxes`
  - 타입: `tuple[Box, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 한 열에 속한 닫힌 상자를 위에서 아래로 정렬한 결과
- `lines`
  - 타입: `tuple[Line, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 그 열의 본문 줄을 위에서 아래로 정렬한 결과
- `tables`
  - 타입: `tuple[TableCandidate, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 해당 열 내부의 표 후보
- `edges`
  - 타입: `tuple[Edge, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 외곽 안에 있는 모든 원문 획. 중복과 방향을 유지한다.
- `count`
  - 타입: `int`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 해당 열의 큰 상자 수. 3 또는 4다.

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
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 원문 문자와 줄의 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md) | `TableCandidate` 원문 격자와 표의 칸 후보 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge` 선 조각과 방향 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../10-_inset_arrow/design.md](../10-_inset_arrow/design.md) | 큰 상자와 작은 상자의 화살표 연결 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../10-_inset_arrow/design.md](../10-_inset_arrow/design.md) | 큰 상자와 작은 상자의 화살표 연결 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../13-_inset_grid/design.md](../13-_inset_grid/design.md) | 큰 상자와 그 안의 세 칸 대조 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../13-_inset_grid/design.md](../13-_inset_grid/design.md) | 큰 상자와 그 안의 세 칸 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 큰 상자는 폭 175~195와 높이 15~18, 작은 상자는 폭 20~26과 높이 10~12, 오른쪽 비교 상자는 폭 38~42와 높이 10~12포인트의 열린 범위에서 찾는다. 큰 상자와 작은 상자는 같은 지정 수이고 비교 상자는 하나뿐이다. 남는 상자가 없어야 하며 표 후보는 큰 상자보다 하나 적고 줄은 세 개 더 있어야 한다.
2. 위에서부터 각 큰 상자 안쪽에 `MEL index `를 포함한 한 줄이 들어 있고 [../10-_inset_arrow/design.md](../10-_inset_arrow/design.md)에 큰 상자·연결할 작은 상자·모든 선을 주어 화살표가 있음을 확인한다.
3. 두 번째 큰 상자부터는 앞선 큰 상자 아래에 있고 직전 화살표가 닿은 작은 상자를 포함한다. [../13-_inset_grid/design.md](../13-_inset_grid/design.md)에 큰 상자와 그 안의 작은 상자 및 한 열의 표 후보를 주어 가로 세 칸을 확인한다.
4. 하단 세 줄에서 `compare`로 시작하는 줄이 마지막 작은 상자와 오른쪽 비교 상자에 걸치고 그 아래 `If `로 시작하는 설명과 다음 줄이 이어져야 한다. 왼쪽 시작은 비교 줄과 1포인트 미만의 차이다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| example-column | 서로 다른 길이의 왼쪽·오른쪽 열 | 참 | 둘째 상자부터의 삽입 칸과 비교 줄을 대조한다. |
| example-extra | 화살표·표 후보·주석이 다른 열 또는 순서 변경 | 거짓 | 열이 뒤섞이거나 한 줄이 빠진 입력을 비교한다. |
