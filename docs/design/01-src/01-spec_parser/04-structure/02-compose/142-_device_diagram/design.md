# _device_diagram 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._device_diagram`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 계층도와 장치 구성도에서 전체 원문 글자와 외곽선을 포함한 그림 좌표를 구한다.
- 호출 형태: 모듈 내부 일반 함수
- 실행 형태: 동기 일반 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 쪽에서의 좌표와 영역 크기 계약을 따른다.
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 원문 문자·위치·회전 계약을 따른다.
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 선의 방향과 범위 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 선과 셀이 함께 있는 미판독 영역과 위쪽의 번호 있는 Figure 캡션을 준비한다.
- 정상 완료 시 보장: 원문 연속성·관계와 획 분포를 모두 확인하고 주변과 충돌하지 않는 영역만 반환한다.
- 실패 시 보장: 입력을 수정하지 않는다. 계약 위반 등 예기치 않은 예외는 호출자에게 전달한다.
- 호출자 책임: 판면과 위쪽 표제까지의 간격 및 다른 영역을 확인한다.

## 호출 정의

```python
def _device_diagram(box: Box, title: str, chars: tuple[Char, ...], edges: tuple[Edge, ...]) -> Box | None:
    ...
```

## 매개변수

### 필수 매개변수

- `box`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름
  - 의미: 충돌한 표와 선을 모두 포함하는 영역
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

`Box | None`. 확인할 수 없으면 None, 성공하면 그림 좌표다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | 쪽에서의 좌표와 영역 크기 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | 원문 문자·위치·회전 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | 선의 방향과 범위 | 계약·선언 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 원문 번호의 연속성을 확인한다. | 계약·선언 | 호출부 작성 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 원문 번호의 연속성을 확인한다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../141-_device_labels/design.md](../141-_device_labels/design.md) | 제목과 장치의 수 및 관계를 확인한다. | 계약·선언 | 호출부 작성 전 |
| [../141-_device_labels/design.md](../141-_device_labels/design.md) | 제목과 장치의 수 및 관계를 확인한다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../140-_component_edges/design.md](../140-_component_edges/design.md) | 구성도 전체에 걸친 모서리와 선을 대조한다. | 계약·선언 | 호출부 작성 전 |
| [../140-_component_edges/design.md](../140-_component_edges/design.md) | 구성도 전체에 걸친 모서리와 선을 대조한다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../139-_drawing_extent/design.md](../139-_drawing_extent/design.md) | 문자와 주변 획을 자르지 않는 영역을 구한다. | 계약·선언 | 호출부 작성 전 |
| [../139-_drawing_extent/design.md](../139-_drawing_extent/design.md) | 문자와 주변 획을 자르지 않는 영역을 구한다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |

## 상세 동작

1. 원래 영역의 경계를 포함하여 중심이 들어오는 원문 문자 전부를 ID 길이와 ID 문자열 순으로 정렬한다.
2. 원문 번호의 연속성, 제목과 대응하는 장치 관계 및 원래 영역의 모서리 분포가 모두 맞아야 한다.
3. 영역과 모은 문자, 대상 문자 전체와 선을 전달해 1.5포인트 여백을 확인한 결과를 그대로 반환한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| device-full | 장치명과 여러 연결선이 표처럼 잡힌 그림 | 표기와 획을 포함한다. | MI 다섯 도해의 영역, 캡션 및 반복 원문을 확인한다. |
| device-hold | 끊긴 ID 또는 별도 선 간섭 | None | 그림 일부를 바꾸거나 선을 추가한다. |
