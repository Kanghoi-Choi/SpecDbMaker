# _thermal_levels 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._thermal_levels`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 열 관리 예시에서 세 온도 표기와 대응하는 두 축의 수평선을 확인한다.
- 호출 형태: 모듈 내부 일반 함수
- 실행 형태: 동기 일반 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 쪽에서의 좌표와 영역 크기 계약을 따른다.
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 원문 문자·위치·회전 계약을 따른다.
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 선의 방향과 범위 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 후보 왼쪽의 온도 표기까지 포함해 원문 문자를 순서대로 모았다.
- 정상 완료 시 보장: 두 축과 세 표기의 실제 높이와 선이 맞아야만 참이다.
- 실패 시 보장: 입력을 수정하지 않는다. 계약 위반 등 예기치 않은 예외는 호출자에게 전달한다.
- 호출자 책임: 그림의 단일 캡션과 원문을 남기고 주변 간섭을 확인한다.

## 호출 정의

```python
def _thermal_levels(box: Box, chars: tuple[Char, ...], edges: tuple[Edge, ...]) -> bool:
    ...
```

## 매개변수

### 필수 매개변수

- `box`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름
  - 의미: 충돌한 표와 선을 모두 포함하는 영역
  - 제약: 같은 쪽에서 폭과 높이가 양수다.
- `chars`
  - 타입: `tuple[Char, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미: 도해에 속하는 원문 문자
  - 제약: 문자 번호가 이어지고 도해 안의 원래 순서를 따른다.
- `edges`
  - 타입: `tuple[Edge, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미: 쪽 전체의 원문 선
  - 제약: 영역과 같은 좌표계를 사용한다. 중복은 허용한다.

## 반환값

`bool`. 세 경계가 모두 확인될 때만 참이다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | 쪽에서의 좌표와 영역 크기 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | 원문 문자·위치·회전 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | 선의 방향과 범위 | 계약·선언 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 원문 번호의 누락과 순서 확인 | 계약·선언 | 호출부 작성 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 원문 번호의 누락과 순서 확인 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |

## 상세 동작

1. 한 글자씩 0°이고 번호가 이어져야 한다. 이은 원문 전체는 `TMT1Vendor SpecificTMT2No Thermal Management e.g., light `, throttle 또는 throttling, `e.g., heavy `, thottling 또는 throttle 또는 throttling, `Lines represent the Composite Temperature` 순서여야 한다. 원문의 철자를 수정하지 않는다.
2. 왼쪽이 원래 후보 폭 안이며 폭이 0.1포인트 미만이고 위아래가 원래 범위와 각각 1포인트 미만 차이인 세로선의 가로 좌표가 두 곳이어야 한다.
3. 높이 0.1포인트 미만의 가로선 중 왼쪽이 후보 왼쪽과 1포인트 미만 차이이고 오른쪽이 첫 축의 왼쪽으로 0포인트 초과 6포인트 이하인 것을 찾는다. 원래 범위 내부의 서로 다른 높이가 세 개여야 한다.
4. 위에서부터 TMT2, TMT1, Vendor Specific 순으로 각 문구가 후보보다 완전히 왼쪽에 있어야 한다. TMT2와 TMT1은 네 글자 모두, Vendor는 여섯 글자 모두 각 수평선 높이를 상하 경계 안에 포함해야 한다. Specific의 각 글자는 그 수평선보다 아래에서 한 글자 크기 이내에 시작해야 한다. 네 단어별로 글자 왼쪽 위치가 증가해야 한다. 각 높이에서 두 축을 잇는 가로선도 있어야 한다. 양끝의 가로·세로 차이는 각각 0.1포인트 미만이다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| thermal-levels | 축 왼쪽의 온도 세 개와 수준선 | 대응하면 참 | Base의 열 관리 그래프에서 문자 전체와 높이를 확인한다. |
| thermal-absent | 표기 순서가 다르거나 한쪽 축·수평선 없음 | 거짓 | 포인트 좌표와 라벨을 수정해 확인한다. |
| thermal-extra | 숫자 위치만 바뀐 표기 또는 범례 뒤에 붙은 본문 | 거짓 | 원문 번호를 유지하고 위치와 추가 문자를 대조한다. |
