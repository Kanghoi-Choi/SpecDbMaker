# spec_parser.structure.nvm_figures.case_title_frame 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.structure.nvm_figures.case_title_frame`이고 구현 위치는 [../../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../../src/spec_parser/structure/nvm_figures.py)이다.
- 검사용 표 제목의 두 겹 배경을 표제와 원본 여덟 변으로 대조한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)에서 한 줄의 원문과 표시 및 위치 계약을 따른다.
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)에서 쪽 크기·번호와 실패 상태 계약을 따른다.
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)에서 문자별 글꼴·좌표·방향과 원문 ID 계약을 따른다.
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)에서 가로와 세로의 양끝 좌표 계약을 따른다.
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)에서 격자의 외곽과 셀 경계 계약을 따른다.
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)에서 축 방향과 선분 위치 계약을 따른다.
- [../01-_printed_block/design.md](../01-_printed_block/design.md)에서 표제 위치와 원문 순번 계약을 따른다.
- [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md)에서 인접 이미지의 인쇄 영역 계약을 따른다.
- [../23-_case_top/design.md](../23-_case_top/design.md)에서 배경 아랫변을 침범하는 표 윗변의 판별 계약을 따른다.
- [../58-_revised_frame/design.md](../58-_revised_frame/design.md)에서 개정판의 겹친 표제와 표 윗변 대조 계약을 따른다.

## 사용 조건과 보장

호출자는 NVM Command 1.0~1.3 전체 범위에서 5행 2열 검사 표나 9행 2열 매개변수 표 하나로 소속이 확정된 표제와 독립된 그림 후보를 확인한다. 계약을 지킨 입력의 판정 근거가 부족하면 보류한다. 입력 계약 위반 등에 따른 예기치 않은 오류는 전파한다.

## 호출 정의

```python
def case_title_frame(page: LayoutPage, title: Line, table: TableCandidate, box: Box, strokes: tuple[Edge, ...], excluded: set[str], *, version: str = "1.0") -> tuple[Box, ...]:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `page` | `LayoutPage` | 위치 또는 이름 | 표가 있는 쪽 |
| `title` | `Line` | 위치 또는 이름 | 연결을 확인한 표제 한 줄 |
| `table` | `TableCandidate` | 위치 또는 이름 | 바로 아래의 표 격자 |
| `box` | `Box` | 위치 또는 이름 | 그림으로 남은 겉 사각형 범위 |
| `strokes` | `tuple[Edge, ...]` | 위치 또는 이름 | 그림 후보의 남은 실제 획 |
| `excluded` | `set[str]` | 위치 또는 이름 | 제외한 원문 문자 ID |

### 선택 매개변수

| 이름 | 타입 | 전달 방식 | 기본값 | 의미·제약 |
| --- | --- | --- | --- | --- |
| `version` | `str` | 이름만 | `"1.0"` | 제목과 격자가 실린 NVM 명령 집합의 판 |

## 반환값

반환 타입은 `tuple[Box, ...]`이다. 겉·속 두 사각형의 원본 위치를 차례대로 반환한다. 하나라도 모호하면 빈 튜플이다.

## 상태·외부 변화

입력과 문자·표시·위치·근거를 수정하지 않는다. 외부 자료를 열지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | 한 줄의 원문과 표시 및 위치 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | 쪽 크기·번호와 실패 상태 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | 문자별 글꼴·좌표·방향과 원문 ID | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | 가로와 세로의 양끝 좌표 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md) | 격자의 외곽과 셀 경계 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | 축 방향과 선분 위치 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../01-_printed_block/design.md](../01-_printed_block/design.md) | 표제 위치와 원문 순번 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md) | 인접 이미지의 인쇄 영역 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../23-_case_top/design.md](../23-_case_top/design.md) | 배경 아랫변을 침범하는 표 윗변의 판별 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../58-_revised_frame/design.md](../58-_revised_frame/design.md) | 개정판의 제목과 표 윗변·배경 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 1.0a~1.3에서 [../58-_revised_frame/design.md](../58-_revised_frame/design.md)로 해당 판과 쪽의 검사·매개변수 표제를 확인하고 결과를 사용한다. 그 밖의 미확인 판은 빈 튜플이다. 다음 공통 좌표는 1.0의 기준이다.
2. 정상 612×792포인트이며 여백 번호가 없는 쪽에서 굵은 한 줄 캡션을 확인한다. `Figure ` 뒤 0으로 시작하지 않는 1~4자리 ASCII 양의 십진수와 콜론 뒤에 ` 32b` 또는 ` 64b` 및 ` CRC Test Cases for 4 KiB Logical Block with no Metadata `가 온다. 원문 표시 및 ID를 대조한다.
3. 겉 사각형은 왼쪽 72, 오른쪽 539.02포인트이고 높이 31.20 또는 31.22포인트다. 속 사각형은 양옆을 5.4포인트씩 줄인 범위다. 표 좌우와 가로 경계가 같고 사각형 아래에서 0.24포인트 밑에 표가 시작한다. 표제의 윗간격은 13.4±0.05포인트이고 가로 중심은 사각형 중심과 차이가 2포인트 이내다. 사각형 위치와 높이, 표 경계 허용 오차는 0.001포인트다. 후보에 남은 획과 원문은 같은 좌표를 쓴다. 길이 비교의 닫힌 경계에 10⁻⁹포인트를 더 허용한다.
4. 글자와 이미지·다른 표의 간섭이 없어야 한다. 표제는 상자 안에 모두 들어오고 다른 줄이 겹치지 않는다. 표제 글자는 10.02±0.01포인트 Arial-BoldMT, 단위 선형 성분이다.
5. 남은 그림 후보는 두 사각형의 윗변과 세로선 여섯 변뿐이다. 후보에 없는 두 아랫변까지 원문 여덟 변의 방향·위치·중복 수를 확인한다. 표 자체와 겹치는 아랫변 높이에서는 해당 원문 두 선의 수를 확인한다. 그 위에서 배경 좌우 0.25포인트까지 겹치는 획 중 배경의 여섯 변을 제외한 나머지는 모두 격자의 윗변에 따른 원문 획으로 확인되어야 한다. 별도 획은 보류한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 표제 배경 | 두 종류 표제와 여섯 잔여 획·원본 사각형 | 위치 두 개 | 후보와 원문 방향·위치, 이웃 표를 따로 대조한다. |
| 02 간섭 | 다른 캡션·숫자·높이·획·문장·이미지 | 빈 튜플 | 각 경계와 누락·중복 입력을 확인한다. |
| 03 개정판 | 겹친 네 변과 제목 한 줄이 있는 8판 22개 표 | 겉 상자, 속 상자 | 원문의 격자와 배경, TM 위첨자 및 글꼴, 첫 행 및 중복 선을 확인한다. |
