# spec_parser.structure.nvm_figures.tag_region 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.structure.nvm_figures.tag_region`이고 구현 위치는 [../../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../../src/spec_parser/structure/nvm_figures.py)이다.
- 태그 분리 그림과 두 줄 표제를 대조해 괄호 위의 이름과 바깥 공백까지 포함한 외곽을 구한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)에서 한 줄의 원문과 표시 및 위치 계약을 따른다.
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)에서 쪽 크기·번호와 실패 상태 계약을 따른다.
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)에서 문자별 글꼴·좌표·방향과 원문 ID 계약을 따른다.
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)에서 가시 좌표의 바깥 위치 계약을 따른다.
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)에서 획의 축과 양끝 범위 계약을 따른다.
- [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md)에서 배경 이미지의 원문 ID와 위치 계약을 따른다.
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)에서 이웃 표의 간섭 계약을 따른다.
- [../01-_printed_block/design.md](../01-_printed_block/design.md)에서 두 줄 표제와 원문 순번 계약을 따른다.
- [../24-_tag_bands/design.md](../24-_tag_bands/design.md)에서 양쪽 이미지와 중앙 띠 계약을 따른다.
- [../25-_tag_braces/design.md](../25-_tag_braces/design.md)에서 명칭의 세 괄호와 각각의 이미지 계약을 따른다.
- [../26-_tag_words/design.md](../26-_tag_words/design.md)에서 여섯 명칭과 마지막 공백 계약을 따른다.

## 사용 조건과 보장

호출자는 NVM Command 1.0 전체 범위에서 다른 영역의 자식이 아닌 확정된 그림 한 개와 유일한 번호 표제를 확인한다. 계약을 지킨 입력의 판정 근거가 부족하면 보류한다. 입력 계약 위반 등에 따른 예기치 않은 오류는 전파한다.

## 호출 정의

```python
def tag_region(page: LayoutPage, titles: tuple[Line, ...], frame: Box, strokes: tuple[Edge, ...], image_ids: tuple[str, ...], excluded: set[str]) -> Box | None:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `page` | `LayoutPage` | 위치 또는 이름 | 그림 원문이 있는 쪽 |
| `titles` | `tuple[Line, ...]` | 위치 또는 이름 | 번호 표제의 첫째와 둘째 줄 |
| `frame` | `Box` | 위치 또는 이름 | 원래 그림 후보의 외곽 |
| `strokes` | `tuple[Edge, ...]` | 위치 또는 이름 | 원래 그림 후보의 선과 방향 |
| `image_ids` | `tuple[str, ...]` | 위치 또는 이름 | 후보 이미지 ID |
| `excluded` | `set[str]` | 위치 또는 이름 | 이미 제외한 원문 ID |

## 반환값

반환 타입은 `Box | None`이다. 위의 명칭과 오른쪽 공백을 포함한 원본 위치다. 근거가 부족하면 None이다.

## 상태·외부 변화

입력과 문자·표시·위치·근거를 수정하지 않는다. 외부 자료를 열지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | 한 줄의 원문과 표시 및 위치 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | 쪽 크기·번호와 실패 상태 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | 문자별 글꼴·좌표·방향과 원문 ID | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | 가시 좌표의 바깥 위치 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | 획의 축과 양끝 범위 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md) | 배경 이미지의 원문 ID와 위치 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md) | 이웃 표의 간섭 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../01-_printed_block/design.md](../01-_printed_block/design.md) | 두 줄 표제와 원문 순번 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../24-_tag_bands/design.md](../24-_tag_bands/design.md) | 양쪽 이미지와 중앙 띠 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../25-_tag_braces/design.md](../25-_tag_braces/design.md) | 명칭의 세 괄호와 각각의 이미지 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../26-_tag_words/design.md](../26-_tag_words/design.md) | 여섯 명칭과 마지막 공백 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 정상 612×792포인트 쪽에서 여백 번호가 없고 두 줄 표제가 모두 굵게 인쇄되어야 한다. 첫 줄은 `Figure `에 0으로 시작하지 않는 양의 ASCII 십진수 1~4자리와 `: Separation of Storage and Reference Space into Storage Tag and Logical Block `이 이어지는 캡션이고 둘째는 `Reference Tag `다. 두 줄 모두 원문 순번과 매핑을 대조한다. 각 가로 중심은 307.4±0.05포인트, 줄 간 빈 높이는 3.24±0.02포인트다.
2. 표제 아랫변에서 그림 윗변까지는 27.64±0.02포인트다. 표제 아래부터 그림 아랫변 아래 4포인트까지 겹치는 표가 없어야 한다. 모든 이미지 ID와 획의 방향·위치·중복 개수가 후보에서 그대로 확인되어야 한다. 원본 순서대로 중앙 띠와 괄호를 판독하고 모든 이미지와 선분의 실제 최소·최대 범위가 원래 후보와 일치하는지 확인한다.
3. 같은 구간에 있는 글자를 원문 ID 길이와 사전 순서로 정렬한다. 표제의 마지막 글자 다음부터 제외 없이 같은 쪽 번호가 연속한다. 각 문자는 한 글자이고 회전이 없으며 너비와 높이가 양수다. 그림 왼쪽보다 오른쪽에서 시작하고 세로 열린 구간 안에 완전히 들어가야 한다. 여섯 이름과 공백이 확인되면 그림 왼쪽, 글자의 최상단, 끝 공백의 오른쪽과 아래쪽을 반환한다. 모든 길이 오차에 10⁻⁹포인트를 더한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 원본 영역 | 두 줄 표제, 이미지 5개, 획 42개, 문자 111개 | 명칭과 공백을 포함한 범위 | 원래 후보와 원문 범위, 문자 순번을 대조한다. |
| 02 간섭 | 다른 그림과 표, 누락·제외, 다른 위치와 제목 | None | 실제 쪽과 합성 반례를 대조한다. |
