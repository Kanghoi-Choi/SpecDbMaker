# spec_parser.structure.nvm_figures._logical_blocks 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.nvm_figures._logical_blocks`
- 구현 위치: [../../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../../src/spec_parser/structure/nvm_figures.py)
- 동작: 논리 블록 여덟 개의 테두리와 가운데 경계를 확인하고 선택적으로 검출된 일곱 칸과 대조한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선 조각과 방향
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 원문 격자와 표의 칸 후보
- [../07-_match_strokes/design.md](../07-_match_strokes/design.md)의 논리 블록의 테두리와 눈금 대조

## 사용 조건과 보장

- 사용 전 조건: 모든 원문 자료는 한 문서에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: 실제 여덟 논리 블록의 바깥 좌표를 반환한다.
- 실패 시 보장: 근거가 모자라면 None이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 입력 자료를 보존하고 보류 시 기존 후보를 사용한다.

## 호출 정의

```python
def _logical_blocks(edges: tuple[Edge, ...], tables: tuple[TableCandidate, ...]) -> Box | None:
    ...
```

모듈 함수이므로 암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `edges`
  - 타입: `tuple[Edge, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 외곽 안에 있는 모든 원문 획. 중복과 방향을 유지한다.
- `tables`
  - 타입: `tuple[TableCandidate, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 그림 전체에 겹치는 실제 표 후보 전체. 없으면 빈 튜플

## 반환값

- 정확한 타입: `Box | None`
- 실제 여덟 논리 블록의 바깥 좌표를 반환한다.
- 근거가 모자라면 None이다.

## 상태·외부 변화

입력과 그 내부 자료를 변경하지 않는다. 파일이나 네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 원문 좌표 네 개로 나타낸 영역 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge` 선 조각과 방향 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md) | `TableCandidate` 원문 격자와 표의 칸 후보 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../07-_match_strokes/design.md](../07-_match_strokes/design.md) | 논리 블록의 테두리와 눈금 대조 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../07-_match_strokes/design.md](../07-_match_strokes/design.md) | 논리 블록의 테두리와 눈금 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 본문 획은 원래 순서대로 405개이고 표 후보는 최대 하나다. 처음 여덟 세로선의 양 끝에서 전체 폭과 높이를 읽는다. 폭을 여덟으로 나눈 길이와 높이는 각각 45.7과 26에서 0.1포인트 이내다.
2. 가운데를 제외한 아홉 경계와 가로순 여덟 선을 [../07-_match_strokes/design.md](../07-_match_strokes/design.md)로 0.02포인트 이내에서 비교한다. 0부터 센 77~88번째 선은 아래·오른쪽·위·왼쪽 순서의 바깥 테두리 두 번과 중앙 폭 2.6인 구분선 한 번이다. 같은 방법으로 대조한다.
3. 표가 잡혔다면 원래 순서대로 중간 두 블록이 합쳐진 일곱 칸이어야 한다. 각 칸은 위·아래 경계를 외곽과 공유하며 양쪽 끝은 외곽에, 모든 안쪽 경계는 옆 칸과 정확히 닿는다. 외곽과 각 칸의 좌표는 눈금에 1포인트 이내로 맞춰야 한다. 포인트 단위의 허용 오차는 계산 차이 10억분의 1포인트까지 경곗값과 같게 본다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| logical-eight | 중앙이 겹선이고 표 후보가 없거나 일곱 칸 | 실제 여덟 블록의 외곽 | 읽기와 쓰기 도해의 각 선을 대조한다. |
| logical-hold | 다른 표·칸·경계·폭이나 중복과 누락 | None | 중앙과 끝선, 각 칸의 좌표를 바꾸어 확인한다. |
