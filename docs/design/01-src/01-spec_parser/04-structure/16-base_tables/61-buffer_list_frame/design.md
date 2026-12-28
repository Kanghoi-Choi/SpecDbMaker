# spec_parser.structure.base_tables.buffer_list_frame 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.base_tables.buffer_list_frame`
- 구현 위치: [../../../../../../../src/spec_parser/structure/base_tables.py](../../../../../../../src/spec_parser/structure/base_tables.py)
- 동작: 호스트 메모리 기술자 목록의 양쪽 세로선과 격자를 확인해 인쇄된 바깥 범위를 반환한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다. 가시 쪽의 좌표와 거리는 포인트 단위다.

## 참조 계약

- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` 계약을 따른다.
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 계약을 따른다.
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage` 계약을 따른다.
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 계약을 따른다.
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 계약을 따른다.
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: NVMe Base 전체 범위의 같은 절에서 한 줄 표제에 연결된 단독 표와 글자나 이미지가 없는 양쪽 후보를 대조한다.
- 정상 완료 시 보장: 양쪽 그림이 기존 표의 세로선이면 선 굵기를 포함한 전체 인쇄 범위를 반환한다.
- 실패 시 보장: 양쪽 선·표제·소속 중 하나라도 다르면 `None`이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 근거가 부족하면 원래 자료와 지적을 유지한다.

## 호출 정의

```python
def buffer_list_frame(
    page: LayoutPage, label: Line, grid: TableCandidate, chars: tuple[Char, ...],
    boxes: tuple[Box, ...], strokes: tuple[Edge, ...],
) -> Box | None:
    ...
```

암묵적인 수신 객체는 없다. 매개변수는 선언 순서대로 사용하며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `page`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 표제와 격자 및 두 선이 있는 원문 쪽이다.
- `label`
  - 타입: `Line`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 한 줄의 굵은 표제다.
- `grid`
  - 타입: `TableCandidate`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 표 후보에서 얻은 원래 격자다.
- `chars`
  - 타입: `tuple[Char, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 본문을 이루는 직접 문자를 ID 순으로 전달한다.
- `boxes`
  - 타입: `tuple[Box, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 왼쪽·오른쪽 순의 독립 그림 두 영역이다.
- `strokes`
  - 타입: `tuple[Edge, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 해당 그림에서 검출한 인쇄 획 전부다.

## 반환값

- 정확한 타입: `Box | None`
- 양쪽 그림이 기존 표의 세로선이면 선 굵기를 포함한 전체 인쇄 범위를 반환한다.
- 양쪽 선·표제·소속 중 하나라도 다르면 `None`이다.

## 상태·외부 변화

입력과 하위 객체를 변경하지 않는다. 호출별 지역 자료만 사용하고 외부에 저장하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../60-_buffer_list_sides/design.md](../60-_buffer_list_sides/design.md) | 목록 양쪽의 세로선에 사용된 사각형과 그림으로 남은 세 변씩을 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../60-_buffer_list_sides/design.md](../60-_buffer_list_sides/design.md) | 목록 양쪽의 세로선에 사용된 사각형과 그림으로 남은 세 변씩을 확인한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../24-framed_tables/design.md](../24-framed_tables/design.md) | 원문 세로선과 가로선으로 행을 묶어 격자를 얻는다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../24-framed_tables/design.md](../24-framed_tables/design.md) | 원문 세로선과 가로선으로 행을 묶어 격자를 얻는다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../59-_buffer_list_cells/design.md](../59-_buffer_list_cells/design.md) | 검출된 호스트 메모리 목록과 실제 인쇄선에서 읽은 13칸의 위치와 소속을 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../59-_buffer_list_cells/design.md](../59-_buffer_list_cells/design.md) | 검출된 호스트 메모리 목록과 실제 인쇄선에서 읽은 13칸의 위치와 소속을 확인한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 원문 표제와 직접 문자 및 그 ID, 조각과 쪽을 대조한다. 검출 격자는 표제보다 4.7 초과 8.2 미만 아래에 있고 좌우 인쇄선은 후보 바깥으로 3.4 초과 3.6 미만 떨어져 있어야 한다. 같은 높이에 다른 표나 이미지가 없어야 한다.
2. 표제와 칸의 원문은 회전이 없고 ID가 연속해야 한다. 세로선까지 넓힌 범위의 실제 문자와 원래 표의 직접 문자를 하나씩 맞춘다.
3. 양쪽 끝의 누락된 안쪽 변을 원문에서 확인하고 실제 외곽에서 세로선과 가로선을 따라 단일 격자를 구한다. 인쇄된 위치와 원래 13칸의 문자가 대응해야 한다. 원래 격자와 모든 문자 소속을 보존한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| buffer-list-frame-01 정상 | 두 쪽에 걸친 다음 기술자 표와 구분되는 구판 목록 | 두 테두리가 들어가는 원래 인쇄 외곽이다. | 원래 격자에서 늘어난 좌우 부분과 표제·인용·생략 행을 확인한다. |
| buffer-list-frame-02 경계·실패 | 한쪽 테두리만 있는 그림 또는 항목 수가 다른 새 목록 | `None`이다. | 글자·선 불일치와 여섯 행 판형을 확인한다. |
