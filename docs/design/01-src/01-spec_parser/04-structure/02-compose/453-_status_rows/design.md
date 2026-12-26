# spec_parser.structure.compose._status_rows 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._status_rows`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 완료 사건 뒤쪽의 상태 정보와 예약 행 사이에서 평균으로 잡힌 경계와 원래 설명 열 위치를 구한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 원문 격자와 표의 칸 후보
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선 조각과 방향
- [../87-_plain_rows/design.md](../87-_plain_rows/design.md)의 외곽과 직사각형 격자의 일치
- [../449-_touching_grid/design.md](../449-_touching_grid/design.md)의 바깥 격자의 가로와 세로 겹선 확인

## 사용 조건과 보장

- 사용 전 조건: 모든 원문 자료는 한 문서에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: 실제 겹선의 위치를 따른 3행 또는 4행의 두 열을 돌려준다.
- 실패 시 보장: 격자와 어긋나면 빈 튜플이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 입력 자료를 보존하고 보류 시 기존 후보를 사용한다.

## 호출 정의

```python
def _status_rows(table: TableCandidate, edges: tuple[Edge, ...]) -> tuple[tuple[Box, ...], ...]:
    ...
```

모듈 함수이므로 암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `table`
  - 타입: `TableCandidate`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 완료 사건 후반의 바깥쪽 Bytes 표 후보
- `edges`
  - 타입: `tuple[Edge, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 두 격자와 문자 배치 대조에 쓸 현재 쪽의 전체 획

## 반환값

- 정확한 타입: `tuple[tuple[Box, ...], ...]`
- 실제 겹선의 위치를 따른 3행 또는 4행의 두 열을 돌려준다.
- 격자와 어긋나면 빈 튜플이다.

## 상태·외부 변화

입력과 그 내부 자료를 변경하지 않는다. 파일이나 네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 원문 좌표 네 개로 나타낸 영역 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md) | `TableCandidate` 원문 격자와 표의 칸 후보 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge` 선 조각과 방향 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../87-_plain_rows/design.md](../87-_plain_rows/design.md) | 외곽과 직사각형 격자의 일치 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../87-_plain_rows/design.md](../87-_plain_rows/design.md) | 외곽과 직사각형 격자의 일치 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../449-_touching_grid/design.md](../449-_touching_grid/design.md) | 바깥 격자의 가로와 세로 겹선 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../449-_touching_grid/design.md](../449-_touching_grid/design.md) | 바깥 격자의 가로와 세로 겹선 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 누락이 없는 6칸 또는 8칸을 [../87-_plain_rows/design.md](../87-_plain_rows/design.md)에서 두 열로 대조하고 4행이면 겹선 반폭을 0.36포인트, 3행이면 0.24포인트로 둔다.
2. 마지막 행의 시작 높이에 바깥 반폭과 안쪽 반폭 0.24포인트 합의 절반을 더한다. 그 위치에서 마지막 행 끝까지 위아래로 반폭을 뺀 길이의 세로선을 원래 열 경계 왼편 1포인트 초과 3포인트 미만에서 찾는다. 세로선 두 개의 간격은 반폭의 두 배여야 하며 간격과 양 끝 높이에는 0.012포인트 및 계산 오차 10억분의 1을 허용한다.
3. 두 선의 가운데를 열 경계로 정한다. 양쪽 열의 너비는 3포인트를 넘어야 한다. 마지막 두 행의 높이는 앞쪽이 80포인트 초과 82포인트 미만, 뒤쪽이 10포인트 초과 12포인트 미만이다. 다른 높이를 유지하며 두 행 사이 높이만 바꾼다.
4. [../449-_touching_grid/design.md](../449-_touching_grid/design.md)에 수정한 행과 선, 반폭 및 바깥쪽 표시를 전달해 실제 격자의 모든 변을 확인한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| status-rows | 상태 정보 다음에 예약 행이 오는 두 열짜리 표 | 하나로 뭉친 두 열의 경계와 마지막 행 윗변 복원 | 세로 겹선의 끝이나 간격을 바꾸고 마지막 두 행의 높이, 표 방향과 두 가지 두께를 확인한다. |
