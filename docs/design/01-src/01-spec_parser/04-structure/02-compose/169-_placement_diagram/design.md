# _placement_diagram 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._placement_diagram`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 단위 위치와 핸들의 연결선을 대조해 데이터 배치도 전체 범위를 정한다.
- 호출 형태: 모듈 내부 일반 함수
- 실행 형태: 동기 일반 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 쪽에서의 좌표와 영역 크기 계약을 따른다.
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 원문 문자·위치·회전 계약을 따른다.
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 선의 방향과 범위 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 표와 벡터 도해의 후보가 겹치며 위에 번호가 붙은 그림 제목이 있다.
- 정상 완료 시 보장: 배치와 화살촉이 대응하고 외부 간섭이 없을 때만 여백을 둔 영역을 반환한다.
- 실패 시 보장: 입력을 수정하지 않는다. 계약 위반 등 예기치 않은 예외는 호출자에게 전달한다.
- 호출자 책임: 그림 제목과 영역이 일대일로 대응하며 쪽 범위 안에 있는지 확인한다.

## 호출 정의

```python
def _placement_diagram(box: Box, title: str, chars: tuple[Char, ...], edges: tuple[Edge, ...]) -> Box | None:
    ...
```

## 매개변수

### 필수 매개변수

- `box`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름
  - 의미: 후보의 기존 범위
  - 제약: 같은 쪽에서 폭과 높이가 양수다.
- `title`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름
  - 의미: 위쪽 표제 전체
  - 제약: 번호가 붙은 Figure 제목이다.
- `chars`
  - 타입: `tuple[Char, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미: 해당 쪽의 원문 문자
  - 제약: 제외 처리 후 공백을 유지한다.
- `edges`
  - 타입: `tuple[Edge, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미: 해당 쪽 전체 선
  - 제약: 후보와 같은 좌표계다.

## 반환값

`Box | None`. 확인한 도해의 저장 범위이며 확인할 수 없으면 None이다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | 쪽에서의 좌표와 영역 크기 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | 원문 문자·위치·회전 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | 선의 방향과 범위 | 계약·선언 | 구현 착수 전 |
| [../166-_reclaim_names/design.md](../166-_reclaim_names/design.md) | 이름별 범위 확인 | 계약·선언 | 호출부 작성 전 |
| [../166-_reclaim_names/design.md](../166-_reclaim_names/design.md) | 이름별 범위 확인 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../167-_reclaim_grid/design.md](../167-_reclaim_grid/design.md) | 네 열의 단위 순서 확인 | 계약·선언 | 호출부 작성 전 |
| [../167-_reclaim_grid/design.md](../167-_reclaim_grid/design.md) | 네 열의 단위 순서 확인 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../168-_reclaim_links/design.md](../168-_reclaim_links/design.md) | 단위별 연결과 오른쪽 화살촉 대조 | 계약·선언 | 호출부 작성 전 |
| [../168-_reclaim_links/design.md](../168-_reclaim_links/design.md) | 단위별 연결과 오른쪽 화살촉 대조 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../139-_drawing_extent/design.md](../139-_drawing_extent/design.md) | 주변 문자와 획이 잘리지 않는 여백 확인 | 계약·선언 | 호출부 작성 전 |
| [../139-_drawing_extent/design.md](../139-_drawing_extent/design.md) | 주변 문자와 획이 잘리지 않는 여백 확인 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |

## 상세 동작

1. 공백을 정리한 제목이 Figure 한 칸, ASCII 십진수와 `: Flexible Data Placement Logical View of Non-Volatile Storage`의 조합인지 확인한다.
2. 후보 안에 중심이 드는 문자를 경계 포함해 원문 ID 길이와 사전 순서로 모은다. 이름별 위치를 구한 다음 정렬된 단위 영역들을 구한다.
3. 단위가 확인되고 Handle이 들어가는 이름을 위에서 아래로 읽으면 `Reclaim Unit Handle `에 각각 N-1, 1, 0이 붙어야 한다. 각 핸들의 세로 범위가 서로 닿지 않고 첫 열 맨 위 단위보다 위에 있어야 한다. 첫 두 핸들 사이에 말줄임표 하나가 온전히 들어가야 한다. 이 말줄임표는 둘째와 셋째 열 맨 위 단위의 왼쪽 경계 사이이면서 세 핸들의 가로 범위가 겹친 내부에 있어야 한다.
4. 단위와 핸들, 후보 안에 온전히 들어오는 선으로 연결을 대조한다. 성공하면 후보와 모은 원문, 쪽의 전체 대상 문자와 선에 여백 1.25포인트를 적용한 결과를 반환한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| placement-chart | 단위 위치에서 표가 감지된 논리 배치도 | 원래 테두리를 포함한 범위 | Base 2.4의 111쪽에서 원문 문자와 끝 공백, 그림 경계 및 제목을 대조한다. |
| placement-other | 다른 제목·이웃 글자·중복된 핸들 | None | 각 항목을 하나씩 바꿔 확인한다. |
| placement-offset | 말줄임표 또는 핸들 하나만 좌우로 이동 | None | 세 핸들의 공통 폭을 벗어나거나 표시가 옆 열로 넘어가면 보류하는지 확인한다. |
