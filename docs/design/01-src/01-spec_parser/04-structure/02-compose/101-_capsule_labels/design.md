# _capsule_labels 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._capsule_labels`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 캡슐의 바이트 번호·구간명·치수선 아래 표기를 대조한다.
- 호출 형태: 모듈 내부 일반 함수
- 실행 형태: 동기 일반 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 쪽에서의 좌표와 영역 크기 계약을 따른다.
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 선의 방향과 범위 계약을 따른다.
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 문자의 번호·영역·방향·크기와 글꼴 계약을 따른다.
- [../14-_source_sequence/design.md](../14-_source_sequence/design.md)의 같은 쪽 연속 문자 번호 확인 계약을 따른다.
- [../99-_capsule_blocks/design.md](../99-_capsule_blocks/design.md)의 구간별 문자 위치·내용 대조 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 치수선의 크기와 방향을 확인했다.
- 정상 완료 시 보장: 모든 글자가 원문 그대로 바이트 눈금·블록·치수 설명 중 한 곳에 배정될 때만 참이다.
- 실패 시 보장: 입력을 수정하지 않는다. 계약 위반 등 예기치 않은 예외는 호출자에게 전달한다.
- 호출자 책임: 서로 다른 캡슐과 위치 식은 분리해 전달한다.

## 호출 정의

```python
def _capsule_labels(
    panel: Box, ruler: Box, chars: tuple[Char, ...], mode: str, extended: bool, edges: tuple[Edge, ...],
) -> bool:
    ...
```

## 매개변수

### 필수 매개변수

- `panel`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름
  - 의미: 캡슐 블록의 전체 영역
  - 제약: 두 번째 묶음의 위쪽 화살표는 포함하고 치수선은 제외한다.
- `ruler`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름
  - 의미: 아래쪽 치수선 묶음의 외곽
  - 제약: 양쪽 끝에 세로선이 붙은 선의 전체 영역이다.
- `chars`
  - 타입: `tuple[Char, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미: 도해 안 원문 문자
  - 제약: 캡션과 공백만 있는 줄을 뺀 나머지 문자다.
- `mode`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름
  - 의미: 캡슐 종류
  - 제약: Command 또는 Response다.
- `extended`
  - 타입: `bool`
  - 전달 방식: 위치 또는 이름
  - 의미: 추가 경계를 표시한 이중 도해 여부
  - 제약: 두 묶음으로 된 도해에서만 참이다.
- `edges`
  - 타입: `tuple[Edge, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미: 쪽의 원래 선들
  - 제약: 해당 쪽 좌표로 추출한 선이다.

## 반환값

반환형은 `bool`이다. 다른 요소가 섞였거나 문구가 맞지 않으면 False다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | 쪽에서의 좌표와 영역 크기 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | 선의 방향과 범위 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | 문자의 번호·영역·방향·크기와 글꼴 | 계약·선언 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 같은 쪽 연속 문자 번호 확인 | 계약·선언 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 호출 결과 대조 | 구현 완료·개별 검증 통과 | 연결 검증 전 |
| [../99-_capsule_blocks/design.md](../99-_capsule_blocks/design.md) | 구간별 문자 위치·내용 대조 | 계약·선언 | 구현 착수 전 |
| [../99-_capsule_blocks/design.md](../99-_capsule_blocks/design.md) | 호출 결과 대조 | 구현 완료·개별 검증 통과 | 연결 검증 전 |

## 상세 동작

1. 글자는 수평 ArialNarrow 또는 같은 이름의 기울임꼴이며 대문자 여섯 자와 더하기 기호의 부분 글꼴을 허용한다. 글자 크기는 치수선의 높이 기준 1.1~1.3배다.
2. 중심이 블록 아래에서 4.7배 초과 6.6배 이내 위에 있고 좌우로 2배 미만까지 벗어난 글자는 눈금이다. 아래에서 0~4.7배는 블록 내부이고 치수선 아래 1배 미만은 크기 표기다. 두 경우 모두 블록의 좌우 안에 있어야 한다.
3. 가로 위치로 정렬한 눈금은 Byte 0 다음에 63과 64 또는 15와 16이 온다. 두 숫자 사이는 0.5~1배다. 이중 도해에만 (M-1)이 오고 마지막은 (N-1)이다. 각 표기 안에서 문자 순번이 이어져야 한다.
4. 크기 설명은 Command 또는 Response에 Capsule of Size N Bytes가 이어지는 원문이다. 번호가 연속이며 이와 함께 대기열과 내부 구간을 모두 확인한다. 글자 크기와 두 수 간격의 포함 경계에 실수 오차 10⁻⁹포인트를 허용한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| scale | Command·Response 두 종류와 붙어 있는 눈금·설명 | 누락이나 다른 문구가 없을 때만 참이다. | 원문 번호와 공백, 글꼴, 0과 양 끝 숫자 및 설명의 위치를 비교한다. |
