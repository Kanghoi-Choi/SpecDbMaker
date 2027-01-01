# spec_parser.structure.compose._nvm_drawing_space 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.structure.compose._nvm_drawing_space`이고 구현 위치는 [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)이다.
- 도해와 표제 사이에 다른 근거가 있거나 이웃 후보에 연결될 여지가 있는지 확인한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)에서 쪽 크기·번호와 실패 상태 계약을 따른다.
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)에서 문자별 글꼴·좌표·방향과 원문 ID 계약을 따른다.
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)에서 가시 쪽의 위치 계약을 따른다.
- [../138-_drawing_space/design.md](../138-_drawing_space/design.md)에서 표제와 도해 사이의 다른 문자와 위치 계약을 따른다.

## 사용 조건과 보장

호출자는 NVM Command 도해의 원래 구성 요소와 그림 안의 명칭을 나머지 표제·후보에서 구분한 뒤 넘긴다. 계약을 지킨 입력의 판정 근거가 부족하면 보류한다. 입력 계약 위반 등에 따른 예기치 않은 오류는 전파한다.

## 호출 정의

```python
def _nvm_drawing_space(area: Box | None, page: LayoutPage, native: tuple[Char, ...], caption: Box, size: float, others: tuple[tuple[Box, float], ...], neighbors: tuple[tuple[Box, Box], ...], headings: tuple[Box, ...]) -> bool:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `area` | `Box | None` | 위치 또는 이름 | 확장한 그림 위치 또는 보류 |
| `page` | `LayoutPage` | 위치 또는 이름 | 도해가 있는 쪽 |
| `native` | `tuple[Char, ...]` | 위치 또는 이름 | 해당 쪽의 원문 글자 |
| `caption` | `Box` | 위치 또는 이름 | 그림 제목의 외곽 |
| `size` | `float` | 위치 또는 이름 | 제목에서 가장 큰 줄 크기 |
| `others` | `tuple[tuple[Box, float], ...]` | 위치 또는 이름 | 다른 각 제목의 위치와 가장 큰 줄 크기 |
| `neighbors` | `tuple[tuple[Box, Box], ...]` | 위치 또는 이름 | 다른 각 후보의 현재 범위와 제목 연결에 쓸 외곽 범위 |
| `headings` | `tuple[Box, ...]` | 위치 또는 이름 | 같은 쪽의 절 머리말 위치 |

## 반환값

반환 타입은 `bool`이다. 그림과 표제 사이가 비고 이웃과의 경쟁 가능성이 없을 때만 참이다.

## 상태·외부 변화

입력과 문자·표시·위치·근거를 수정하지 않는다. 외부 자료를 열지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | 쪽 크기·번호와 실패 상태 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | 문자별 글꼴·좌표·방향과 원문 ID | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | 가시 쪽의 위치 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../138-_drawing_space/design.md](../138-_drawing_space/design.md) | 표제와 도해 사이의 다른 문자와 위치 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 그림을 판독하지 못했으면 거짓이다. 이웃의 현재 범위와 다른 표제 위치, 절 머리말 위치를 차례로 장애물로 모아 원래 글자와 함께 그림과 표제 사이의 공간을 확인한다.
2. 도해의 제목과 다른 후보의 표제 연결 외곽, 다른 제목과 확장한 도해를 차례로 검사한다. 두 세로 시작점의 최댓값에서 두 끝점의 최솟값을 뺀 거리가 그 제목 최대 줄 크기의 세 배 이하이고 가로 겹침이 작은 폭의 절반 이상인 조합이 하나라도 있으면 거짓이다. 위와 아래의 후보 모두를 포함한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 독립 그림 | 표제와 확인된 도해 사이가 빈 쪽 | 참 | 기존 보호 정보 그림의 결과와 대조한다. |
| 02 경쟁 | 위아래 후보·다른 그림 제목·절 제목·본문이나 보류 영역 | 거짓 | 가로 겹침 및 거리 경계와 두 방향을 따로 대조한다. |
