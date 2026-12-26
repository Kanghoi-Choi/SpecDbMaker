# spec_parser.structure.compose._dword_grid 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._dword_grid`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 비트 열 여섯 행에 따라 두 표 후보를 바깥 12칸과 안쪽 두 표 각 10칸으로 구분한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 원문 격자와 표의 칸 후보
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선 조각과 방향
- [../430-_dword_inset/design.md](../430-_dword_inset/design.md)의 두 설명 안쪽의 값·정의 표 전체 확인

## 사용 조건과 보장

- 사용 전 조건: 모든 원문 자료는 한 문서에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: 바깥 표, PSDT와 FUSE 표를 모두 확인한 경우에만 이 순서로 각 칸의 전체 위치를 반환한다.
- 실패 시 보장: 어느 하나라도 어긋나면 None을 반환한다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 입력 자료를 보존하고 보류 시 기존 후보를 사용한다.

## 호출 정의

```python
def _dword_grid(
    table: TableCandidate, inner: TableCandidate, edges: tuple[Edge, ...],
) -> tuple[tuple[Box, ...], tuple[Box, ...], tuple[Box, ...]] | None:
    ...
```

모듈 함수이므로 암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `table`
  - 타입: `TableCandidate`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 명령 첫 더블워드의 바깥 표 후보
- `inner`
  - 타입: `TableCandidate`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 이 표에 포함된 두 번째 표 후보
- `edges`
  - 타입: `tuple[Edge, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 현재 쪽의 원문 선

## 반환값

- 정확한 타입: `tuple[tuple[Box, ...], tuple[Box, ...], tuple[Box, ...]] | None`
- 바깥 표, PSDT와 FUSE 표를 모두 확인한 경우에만 이 순서로 각 칸의 전체 위치를 반환한다.
- 어느 하나라도 어긋나면 None을 반환한다.

## 상태·외부 변화

입력과 그 내부 자료를 변경하지 않는다. 파일이나 네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 원문 좌표 네 개로 나타낸 영역 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md) | `TableCandidate` 원문 격자와 표의 칸 후보 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge` 선 조각과 방향 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../430-_dword_inset/design.md](../430-_dword_inset/design.md) | 두 설명 안쪽의 값·정의 표 전체 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../430-_dword_inset/design.md](../430-_dword_inset/design.md) | 두 설명 안쪽의 값·정의 표 전체 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 두 후보의 칸 수가 23과 5 또는 22와 10이고 비어 있거나 중복된 칸이 없어야 한다. 두 번째 후보의 외곽은 실제 안쪽 칸 전체 범위와 같아야 한다.
2. 폭 35~37포인트 사이의 첫 열이 같은 경계로 위에서 아래까지 여섯 행 모두 끊기지 않으면 오른쪽 폭 431~433포인트 사이의 설명 열도 같은 높이로 구분한다. 폭의 양 끝은 제외하며 행 높이는 10포인트 이상이다. 폭의 양 끝은 오차 10억분의 1포인트 이내까지 제외하고 최소 높이는 같은 오차까지 포함한다.
3. 23칸이면 세 번째 행 설명이 위 설명과 두 열 표 열 칸, 아래 설명으로 나뉜 경우만 인정한다. 다른 행은 모두 원래 칸과 일치해야 한다. 이때 별도 후보의 다섯 칸은 다섯째 행의 설명 안에 있어야 한다.
4. 22칸이면 바깥 열두 칸과 다섯째 행에 속한 열 칸이 한 후보이고 별도 열 칸은 세 번째 행에 있어야 한다. 두 경우 모두 [../430-_dword_inset/design.md](../430-_dword_inset/design.md)에 설명 칸과 해당 내부 후보, 쪽의 선 및 FUSE 여부를 보내 두 격자를 확인한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| dword-grid | 명령 첫 더블워드에서 두 가지 후보 분할과 같은 비트 구간 | 바깥 6행, 안쪽 각각 5행 | 중복 후보, 설명 위아래 조각이 끊기는 경우와 왼쪽 비트 열의 경계를 바꿔 대조한다. |
