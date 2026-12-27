# spec_parser.structure.mi_tables._response_projection 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.mi_tables._response_projection`
- 구현 위치: [../../../../../../../src/spec_parser/structure/mi_tables.py](../../../../../../../src/spec_parser/structure/mi_tables.py)
- 동작: 여러 표가 같은 열이나 밑변을 공유해 잘린 검출 칸을 인쇄 격자에서 재현한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md)의 Python 3.12 가상환경을 사용한다. 길이와 좌표의 단위는 포인트이다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 원래 검출된 외곽과 칸
- [../13-_snapped_columns/design.md](../13-_snapped_columns/design.md)의 쪽 전체의 세로선과 검출 열 대응
- [../04-_candidate_axis/design.md](../04-_candidate_axis/design.md)의 인쇄선과 검출 축의 평균 위치 판정

## 사용 조건과 보장

- 사용 전 조건: 두 열 바깥 표 다음에 각 설명의 두 열 하위 표를 차례로 전달한다. 각 칸의 인쇄선은 따로 확인한 상태여야 한다.
- 정상 완료 시 보장: 모든 조건이 맞을 때만 참을 돌려준다.
- 실패 시 보장: 근거가 모자라거나 충돌하면 거짓이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 입력 자료를 보존하고 판독을 보류하면 기존 후보를 사용한다.

## 호출 정의

```python
def _response_projection(
    table: TableCandidate, grids: tuple[tuple[Box, ...], ...], page_frames: tuple[Box, ...],
) -> bool:
    ...
```

암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `table`
  - 타입: `TableCandidate`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 분리 전의 원래 검출 후보 하나
- `grids`
  - 타입: `tuple[tuple[Box, ...], ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 바깥에서 안쪽 순으로 나열한 격자의 행 우선 칸
- `page_frames`
  - 타입: `tuple[Box, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 이웃 표를 포함한 쪽 전체의 인쇄 사각형. 획의 중복을 유지한다.

## 반환값

- 정확한 타입: `bool`
- 모든 조건이 맞을 때만 참을 돌려준다.
- 근거가 모자라거나 충돌하면 거짓이다.

## 상태·외부 변화

입력과 그 내부 자료를 변경하지 않는다. 파일이나 네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 원문 좌표 네 개로 나타낸 영역 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md) | `TableCandidate` 원래 검출된 외곽과 칸 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../13-_snapped_columns/design.md](../13-_snapped_columns/design.md) | 쪽 전체의 세로선과 검출 열 대응 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../13-_snapped_columns/design.md](../13-_snapped_columns/design.md) | 쪽 전체의 세로선과 검출 열 대응 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../04-_candidate_axis/design.md](../04-_candidate_axis/design.md) | 인쇄선과 검출 축의 평균 위치 판정 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../04-_candidate_axis/design.md](../04-_candidate_axis/design.md) | 인쇄선과 검출 축의 평균 위치 판정 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 빈 칸 좌표가 없는 후보 한 개와 비지 않은 두 격자 이상을 요구한다. 후보의 왼쪽·오른쪽 좌표 집합과 쪽의 전체 사각형으로 열 대응을 구한다. 모든 칸의 윗변 및 격자별 마지막 행 밑변을 모아 후보의 정렬된 행 좌표와 대조한다.
2. 모든 칸의 네 좌표가 대응하며 검출 너비와 높이가 양수일 때 각 칸을 검출 위치로 바꾼다. 바깥 격자는 네 칸 이상이고 외곽이 후보와 같아야 한다.
3. 바깥 칸부터 예상 목록을 만든다. 각 하위 표가 첫 설명과 좌우 및 밑변을 공유하고 그 설명 안에서 시작하면 원래 인쇄된 왼쪽 선과 검출 왼쪽을 비교한다. 인쇄선이 검출선보다 3과 10억분의 1을 초과해 오른쪽에 있으면 하위 설명 열만 추가한다. 그 외에는 첫 설명의 밑변을 하위 윗변으로 줄이고 하위 칸 전부를 추가한다. 세 변을 공유하지 않으면 하위 칸 전부를 그대로 추가한다.
4. 예상 목록과 검출 칸의 수와 집합을 대조하며 중복을 허용하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| response-projection 왼쪽 누락 | 첫 설명 열만 하위 칸으로 검출된 후보 | 겹친 오른쪽과 이웃의 열 평균까지 일치할 때 참 | 같은 칸 수를 유지하고 왼쪽 칸으로 교체한다. |
| response-projection 설명 잘림 | 첫 설명의 아래가 안쪽 윗변에 붙은 후보 | 짧은 설명 칸과 모든 하위 칸 재현 | 형제 표의 칸이나 밑변을 교환해 대조한다. |
