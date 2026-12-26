# _example_chart 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._example_chart`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 큐 대응과 온도 변화의 두 예시 그림에서 도해 전체를 담는 영역을 확인한다.
- 호출 형태: 모듈 내부 일반 함수
- 실행 형태: 동기 일반 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 쪽에서의 좌표와 영역 크기 계약을 따른다.
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 원문 문자·위치·회전 계약을 따른다.
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 선의 방향과 범위 계약을 따른다.
- [../369-_thermal_plot/design.md](../369-_thermal_plot/design.md)의 열 관리 그림 안쪽 외곽과 비교용 선

## 사용 조건과 보장

- 사용 전 조건: 표와 선 후보의 충돌 또는 큐 또는 열 관리 도해의 단일 벡터 후보가 있고 위쪽에 번호 있는 Figure 표제가 있다.
- 정상 완료 시 보장: 대응하는 그림 형식과 문자 및 경계를 확인한 경우에만 좌표가 있다.
- 실패 시 보장: 입력을 수정하지 않는다. 계약 위반 등 예기치 않은 예외는 호출자에게 전달한다.
- 호출자 책임: 쪽 경계 및 다른 영역 간섭과 일대일 캡션 대응 여부를 확인한다.

## 호출 정의

```python
def _example_chart(box: Box, title: str, chars: tuple[Char, ...], edges: tuple[Edge, ...]) -> Box | None:
    ...
```

## 매개변수

### 필수 매개변수

- `box`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름
  - 의미: 입력 후보의 영역. 열 관리 도해의 왼쪽 눈금은 후보 밖에 있을 수 있다.
  - 제약: 같은 쪽에서 폭과 높이가 양수다.
- `title`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름
  - 의미: 도해의 캡션 본문
  - 제약: 번호가 있는 Figure 표제다.
- `chars`
  - 타입: `tuple[Char, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미: 쪽의 원문 문자
  - 제약: 제외 문자와 제목을 빼되 공백을 유지한다.
- `edges`
  - 타입: `tuple[Edge, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미: 쪽 전체의 원문 선
  - 제약: 영역과 같은 좌표계를 사용한다. 중복은 허용한다.

## 반환값

`Box | None`. 그림의 여백 포함 좌표 또는 None이다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | 쪽에서의 좌표와 영역 크기 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | 원문 문자·위치·회전 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | 선의 방향과 범위 | 계약·선언 | 구현 착수 전 |
| [../147-_queue_pairs/design.md](../147-_queue_pairs/design.md) | 큐쌍과 화살촉 위치 대조 | 계약·선언 | 호출부 작성 전 |
| [../147-_queue_pairs/design.md](../147-_queue_pairs/design.md) | 큐쌍과 화살촉 위치 대조 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../148-_thermal_levels/design.md](../148-_thermal_levels/design.md) | 온도 눈금과 수평선 대조 | 계약·선언 | 호출부 작성 전 |
| [../148-_thermal_levels/design.md](../148-_thermal_levels/design.md) | 온도 눈금과 수평선 대조 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../139-_drawing_extent/design.md](../139-_drawing_extent/design.md) | 그림에 여백을 추가하고 다른 문자와 걸친 선 대조 | 계약·선언 | 호출부 작성 전 |
| [../139-_drawing_extent/design.md](../139-_drawing_extent/design.md) | 그림에 여백을 추가하고 다른 문자와 걸친 선 대조 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../165-_shared_queues/design.md](../165-_shared_queues/design.md) | 여러 제출 큐와 연결된 완료 큐와 화살촉 대조 | 계약·선언 | 호출부 작성 전 |
| [../165-_shared_queues/design.md](../165-_shared_queues/design.md) | 여러 제출 큐와 연결된 완료 큐와 화살촉 대조 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../369-_thermal_plot/design.md](../369-_thermal_plot/design.md) | 열 관리 그래프의 이중 외곽과 미세하게 기울어진 여섯 수평선을 구별한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../369-_thermal_plot/design.md](../369-_thermal_plot/design.md) | 열 관리 그래프의 이중 외곽과 미세하게 기울어진 여섯 수평선을 구별한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 공백을 정리한 캡션은 Figure와 공백 뒤 ASCII 십진수와 쌍점, 한 칸과 Queue Pair Example, 1:1 Mapping, Queue Pair Example, n:1 Mapping 또는 HCTM Example 전체여야 한다.
2. 큐 후보는 원래 영역을, 열 관리 후보는 눈금을 포함한 후보 폭의 20%만큼 왼쪽을 넓힌 영역을 쓴다. 중심이 경계를 포함하여 들어오는 문자를 ID 길이, ID 문자열 순서로 정렬한다.
3. 후보 영역, 모은 문자와 해당 쪽 선으로 1:1 Mapping은 _queue_pairs, n:1 Mapping은 _shared_queues, HCTM Example은 _thermal_levels로 확인한다. 열 관리 그림에서 이 확인이 실패하면 [../369-_thermal_plot/design.md](../369-_thermal_plot/design.md)에 후보 영역과 해당 쪽 선을 전달한다. 반환한 내부 영역과 대조용 선으로 같은 문자를 다시 확인한다. 어느 경우에도 표기와 축의 대조가 실패하면 보류한다.
4. 원래 영역과 모은 문자, 모든 대상 문자와 원문 선으로 여백을 확인한 결과를 반환한다. 안쪽 대조 영역과 원래 영역이 다른 이중 외곽은 오른쪽의 별도 공백을 포함하지 않도록 1포인트를 쓴다. 그 외에는 1.5포인트를 쓴다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| example-chart | 두 종류 예시, 제어기와 온도 표시 | 온전한 범위를 반환한다. | Base 그림 6과 455의 영역·회전 미확정 문자·위치를 확인한다. |
| example-clipped | 왼쪽 눈금을 포함한 온도 그래프 | 세 눈금과 온도 문구를 포함하며 선이 빠지거나 표기가 다르면 보류한다. | Base 1.4·1.4a·1.4c·2.0a와 축·선·원문을 바꾼 반례를 대조한다. |
| example-plot | 눈금과 축이 기울어진 것처럼 분류되거나 외곽이 겹친 열 관리 그림 | 원래 외곽까지 저장한다. | 눈금만 누락하거나 축을 바꾼 반례와 Base 1.4b·2.0d·2.3의 그림 아래 글자까지 비교한다. |
| example-skip | 일치하지 않는 제목이나 이웃 영역 간섭 | None | 전후 다른 그림과 표 및 원문 귀속을 대조한다. |
