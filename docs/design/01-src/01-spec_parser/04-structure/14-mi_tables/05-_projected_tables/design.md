# spec_parser.structure.mi_tables._projected_tables 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.mi_tables._projected_tables`
- 구현 위치: [../../../../../../../src/spec_parser/structure/mi_tables.py](../../../../../../../src/spec_parser/structure/mi_tables.py)
- 동작: 여러 인쇄 격자를 다시 합쳐 기존 후보의 외곽 및 전체 칸과 일대일로 대조한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 원문 격자와 표의 칸 후보
- [../04-_candidate_axis/design.md](../04-_candidate_axis/design.md)의 선분별 중심과 검출 위치의 대응

## 사용 조건과 보장

- 사용 전 조건: 각 격자는 서로 겹치지 않는 단위 칸의 완전한 직사각형이며 행 우선이다.
- 정상 완료 시 보장: 지정한 모든 조건을 만족할 때에만 참이다.
- 실패 시 보장: 근거가 모자라거나 충돌하면 거짓이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 입력 자료를 보존하고 보류 시 기존 후보를 사용한다.

## 호출 정의

```python
def _projected_tables(
    grids: tuple[tuple[Box, ...], ...], tables: tuple[TableCandidate, ...],
) -> bool:
    ...
```

모듈 함수이므로 암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `grids`
  - 타입: `tuple[tuple[Box, ...], ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 바깥 표부터 안쪽으로 나열한 각 표의 행 우선 인쇄 칸
- `tables`
  - 타입: `tuple[TableCandidate, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 바깥 표를 담은 후보부터 배치한 원래 표 후보들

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
| [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md) | `TableCandidate` 원문 격자와 표의 칸 후보 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../04-_candidate_axis/design.md](../04-_candidate_axis/design.md) | 선분별 중심과 검출 위치의 대응 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../04-_candidate_axis/design.md](../04-_candidate_axis/design.md) | 선분별 중심과 검출 위치의 대응 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 후보는 하나 또는 둘이다. 빈 격자나 누락 칸은 허용하지 않는다. 전체 칸 수를 먼저 비교한다.
2. 각 축에서 칸이 시작하는 위치와 마지막 경계를 한 번씩 취해 공유하는 선분이 한 번만 기여하도록 한다. 인쇄 위치와 검출 위치의 대응을 구하고 끝점까지 존재하는지 검사한다.
3. 원래 후보 수만큼 인쇄 격자를 하나씩 배정하고 남은 격자는 첫 후보에 모은다. 원래 후보의 외곽과 검출 칸 집합·개수·중복을 확인한다. 원래 열 우선 순서와 검출 순서의 차이는 허용한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| projected-tables | 분리된 첫 하위 표와 한 후보에 겹쳐 있는 다른 하위 표 | 모든 칸의 배정 및 평균 경계 일치 | 원본 순서를 바꾸고 상하위 후보 간 칸을 교환하거나 같은 칸을 두 번 넣어 대조한다. |
