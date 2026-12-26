# spec_parser.structure.compose._continued_cells 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._continued_cells`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 되풀이한 열 간격을 앞쪽 표의 모든 행·테두리와 대조해 원래 순서로 칸을 되돌린다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선 조각과 방향
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 원문 격자와 표의 칸 후보
- [../458-_continued_axes/design.md](../458-_continued_axes/design.md)의 원래 표 후보 두 곳의 열·행과 병합 셀 확인
- [../460-_continued_ink/design.md](../460-_continued_ink/design.md)의 반복된 열과 양쪽 표의 실제 테두리 대조

## 사용 조건과 보장

- 사용 전 조건: 모든 원문 자료는 한 문서에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: 교점까지 맞으면 바로잡은 앞쪽 표의 칸을 그대로의 순서로 반환한다.
- 실패 시 보장: 맞지 않으면 빈 튜플이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 입력 자료를 보존하고 보류 시 기존 후보를 사용한다.

## 호출 정의

```python
def _continued_cells(
    table: TableCandidate, later: TableCandidate, config: bool, edges: tuple[Edge, ...], tail: tuple[Edge, ...],
) -> tuple[Box, ...]:
    ...
```

모듈 함수이므로 암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `table`
  - 타입: `TableCandidate`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 마지막 표나 다음 쪽 첫 표로 검출한 후보
- `later`
  - 타입: `TableCandidate`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 다음 쪽 처음에 반복 머리가 있는 표 후보
- `config`
  - 타입: `bool`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 첫 머리에서 두 열을 합친 설정 표인 경우 참이고 두 열의 응답 설명이면 거짓
- `edges`
  - 타입: `tuple[Edge, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 앞쪽 원문에서 해당 표에만 걸친 모든 획
- `tail`
  - 타입: `tuple[Edge, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 다음 쪽의 표에만 걸친 원문 획

## 반환값

- 정확한 타입: `tuple[Box, ...]`
- 교점까지 맞으면 바로잡은 앞쪽 표의 칸을 그대로의 순서로 반환한다.
- 맞지 않으면 빈 튜플이다.

## 상태·외부 변화

입력과 그 내부 자료를 변경하지 않는다. 파일이나 네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 원문 좌표 네 개로 나타낸 영역 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge` 선 조각과 방향 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md) | `TableCandidate` 원문 격자와 표의 칸 후보 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../458-_continued_axes/design.md](../458-_continued_axes/design.md) | 원래 표 후보 두 곳의 열·행과 병합 셀 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../458-_continued_axes/design.md](../458-_continued_axes/design.md) | 원래 표 후보 두 곳의 열·행과 병합 셀 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../460-_continued_ink/design.md](../460-_continued_ink/design.md) | 반복된 열과 양쪽 표의 실제 테두리 대조 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../460-_continued_ink/design.md](../460-_continued_ink/design.md) | 반복된 열과 양쪽 표의 실제 테두리 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. [../458-_continued_axes/design.md](../458-_continued_axes/design.md)에서 두 표의 열과 행을 구한다. 하나라도 실패하면 중단한다.
2. 설정 표는 처음 검출한 왼쪽이 다음 쪽보다 오른쪽으로 3.6~3.8포인트, 오른쪽은 왼쪽으로 3.5~3.7포인트 좁다. 두 번째 열의 시작은 왼쪽으로 1.6~1.7포인트 밀려 있고 세 번째와 네 번째 열의 시작은 0.001포인트 안에서 같다.
3. 응답 표는 왼쪽이 오른쪽으로 2.6~2.8포인트 좁고 두 번째 열 시작이 왼쪽으로 0.1~0.2포인트 밀려 있으며 오른쪽 경계는 0.001포인트 안에서 같다. 이동 범위에서 양 끝을 빼고 각각 10억분의 1포인트보다 더 안쪽이어야 한다. 같은 위치 비교에는 해당 오차를 더 허용한다.
4. 다음 쪽의 열과 양쪽의 각 행을 [../460-_continued_ink/design.md](../460-_continued_ink/design.md)에 전달해 두 쪽의 모든 원래 선이 맞을 때에만 앞쪽 표의 열 경계를 바꾼다. 입력 순서와 세로 좌표는 보존한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| continued-cells | 마지막 표의 첫 열 일부가 좁게 검출되어 쪽 구분선과 겹침 | 다음 쪽 첫머리 및 원문 교점과 일치하는 경계 | 앞뒤 열과 위아래, 첫 열의 병합과 누락, 세로선 위치와 간격의 경계를 개별 변경한다. |
