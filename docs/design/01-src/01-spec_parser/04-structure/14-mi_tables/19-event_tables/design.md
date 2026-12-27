# spec_parser.structure.mi_tables.event_tables 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.mi_tables.event_tables`
- 구현 위치: [../../../../../../../src/spec_parser/structure/mi_tables.py](../../../../../../../src/spec_parser/structure/mi_tables.py)
- 동작: 비동기 사건 정보 표의 첫 쪽에서 본표와 사건별 비트·바이트 표를 구한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md)의 Python 3.12 가상환경을 사용한다. 길이와 좌표의 단위는 포인트이다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 읽은 문자와 배치
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 원래 검출된 외곽과 칸
- [../16-_event_grids/design.md](../16-_event_grids/design.md)의 비동기 사건별 상하위 격자 분리
- [../14-_response_projection/design.md](../14-_response_projection/design.md)의 격자와 원래 검출 칸의 대응
- [../18-_event_fields/design.md](../18-_event_fields/design.md)의 사건 ID와 정보 필드 소속 확인

## 사용 조건과 보장

- 사용 전 조건: 한 쪽에서 표제, 이웃 영역과 원문 식별자를 확인한 자료를 사용한다. 대상 표의 사각형과 쪽 전체의 사각형은 따로 둔다.
- 정상 완료 시 보장: 첫 격자는 사건 표이고 이후는 각 설명 안에 있는 한 개 또는 여섯 개의 하위 표이다. 모든 칸은 행 우선 순서이다.
- 실패 시 보장: 선이나 원문이 맞지 않으면 빈 튜플을 돌려준다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 입력 자료를 보존하고 판독을 보류하면 기존 후보를 사용한다.

## 호출 정의

```python
def event_tables(
    table: TableCandidate, frames: tuple[Box, ...], chars: tuple[Char, ...], page_frames: tuple[Box, ...], subset: bool,
) -> tuple[tuple[Box, ...], ...]:
    ...
```

암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `table`
  - 타입: `TableCandidate`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 분리 전의 원래 검출 후보 하나
- `frames`
  - 타입: `tuple[Box, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 배경과 반복된 모서리를 포함한 모든 사각형을 인쇄 순서대로 담은 튜플
- `chars`
  - 타입: `tuple[Char, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 작은 공백까지 포함한 원문 문자 전체를 식별자 순으로 나열한 튜플
- `page_frames`
  - 타입: `tuple[Box, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 이웃 표를 포함한 쪽 전체의 인쇄 사각형. 획의 중복을 유지한다.
- `subset`
  - 타입: `bool`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 표제와 본문의 Arial 글꼴이 부분 포함 글꼴인지 표시한다.

## 반환값

- 정확한 타입: `tuple[tuple[Box, ...], ...]`
- 첫 격자는 사건 표이고 이후는 각 설명 안에 있는 한 개 또는 여섯 개의 하위 표이다. 모든 칸은 행 우선 순서이다.
- 선이나 원문이 맞지 않으면 빈 튜플을 돌려준다.

## 상태·외부 변화

입력과 그 내부 자료를 변경하지 않는다. 파일이나 네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 원문 좌표 네 개로 나타낸 영역 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 읽은 문자와 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md) | `TableCandidate` 원래 검출된 외곽과 칸 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../16-_event_grids/design.md](../16-_event_grids/design.md) | 비동기 사건별 상하위 격자 분리 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../16-_event_grids/design.md](../16-_event_grids/design.md) | 비동기 사건별 상하위 격자 분리 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../14-_response_projection/design.md](../14-_response_projection/design.md) | 격자와 원래 검출 칸의 대응 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../14-_response_projection/design.md](../14-_response_projection/design.md) | 격자와 원래 검출 칸의 대응 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../18-_event_fields/design.md](../18-_event_fields/design.md) | 사건 ID와 정보 필드 소속 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../18-_event_fields/design.md](../18-_event_fields/design.md) | 사건 ID와 정보 필드 소속 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 원래 후보의 칸 수와 대상 사각형 수가 7·67 또는 54·308일 때만 진행한다.
2. 사건별로 격자를 분리한다. 쪽 전체의 사각형에서 얻은 열 위치와 원래 후보의 모든 칸을 대조한다. 두 열의 원문과 사건별 소속이 확인된 경우에만 격자 전체를 돌려준다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| event-tables 후보 복원 | 00h만 시작하거나 07h까지 있는 표 | 원래 표의 10칸 또는 54칸 복원 | 검출 후보와 전체 인쇄선을 대조하고 이웃 표나 원문이 달라진 반례에서 보류하는지 확인한다. |
