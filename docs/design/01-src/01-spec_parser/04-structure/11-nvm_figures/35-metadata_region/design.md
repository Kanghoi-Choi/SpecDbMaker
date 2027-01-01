# spec_parser.structure.nvm_figures.metadata_region 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.structure.nvm_figures.metadata_region`이고 구현 위치는 [../../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../../src/spec_parser/structure/nvm_figures.py)이다.
- 연속형과 분리형 메타데이터 도해의 표제·호스트·격자·각 화살표와 겹친 문자의 인쇄 위치를 대조한다.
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
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)에서 인쇄 격자와 각 칸 계약을 따른다.
- [../01-_printed_block/design.md](../01-_printed_block/design.md)에서 그림 표제와 호스트의 원본 줄 계약을 따른다.
- [../29-_metadata_grid/design.md](../29-_metadata_grid/design.md)에서 버퍼 도해의 격자가 하나인 경우와 위아래로 나뉜 경우의 폭과 높이를 대조 계약을 따른다.
- [../30-_metadata_boxes/design.md](../30-_metadata_boxes/design.md)에서 겹쳐 인쇄한 버퍼 칸과 호스트 및 화살표 축의 사각형을 위치·순서별로 대조 계약을 따른다.
- [../31-_metadata_loops/design.md](../31-_metadata_loops/design.md)에서 겹친 테두리와 화살표의 닫힌 경로와 인쇄 범위를 대조 계약을 따른다.
- [../32-_metadata_text/design.md](../32-_metadata_text/design.md)에서 버퍼 칸에 반복 인쇄된 문자열과 칸 밖의 명칭을 원래 글자 순서대로 구별 계약을 따른다.
- [../33-_metadata_print/design.md](../33-_metadata_print/design.md)에서 메타데이터 버퍼 도해의 한 칸 공백과 따로 그린 문자들의 인쇄 행렬 및 원문 순번을 확인 계약을 따른다.
- [../34-_metadata_labels/design.md](../34-_metadata_labels/design.md)에서 호스트 표시와 버퍼 이름, 생략부호 및 그림 바깥 공백의 원문 위치를 확인 계약을 따른다.
- [../64-_revised_buffers/design.md](../64-_revised_buffers/design.md)에서 1.0a의 표제·그림과 화살표 계약을 따른다.

## 사용 조건과 보장

호출자는 NVM Command 1.0·1.0a 전체 범위에서 유일한 표제와 호스트 표지 및 해당 격자·그림 후보들을 확인한다. 계약을 지킨 입력의 판정 근거가 부족하면 보류한다. 입력 계약 위반 등에 따른 예기치 않은 오류는 전파한다.

## 호출 정의

```python
def metadata_region(page: LayoutPage, title: Line, host: Line, grids: tuple[TableCandidate, ...], box: Box, strokes: tuple[Edge, ...], excluded: set[str], *, version: str = "1.0") -> Box | None:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `page` | `LayoutPage` | 위치 또는 이름 | 도해가 있는 원문 쪽 |
| `title` | `Line` | 위치 또는 이름 | 번호가 있는 한 줄 표제 |
| `host` | `Line` | 위치 또는 이름 | 내부의 무번호 표제 후보 |
| `grids` | `tuple[TableCandidate, ...]` | 위치 또는 이름 | 위쪽 순으로 확인한 격자 |
| `box` | `Box` | 위치 또는 이름 | 호스트와 화살표 영역 |
| `strokes` | `tuple[Edge, ...]` | 위치 또는 이름 | 호스트와 화살표 후보의 획 |
| `excluded` | `set[str]` | 위치 또는 이름 | 제외한 원문 문자 ID |

### 선택 매개변수

| 이름 | 타입 | 전달 방식 | 기본값 | 의미·제약 |
| --- | --- | --- | --- | --- |
| `version` | `str` | 이름만 | `"1.0"` | 격자 칸이 있는 두 판의 서식 구분 |

## 반환값

반환 타입은 `Box | None`이다. 확인에 성공하면 글자·격자·모든 선과 테두리 두께를 포함하는 도해의 범위를 반환한다. 하나라도 모호하면 None이다.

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
| [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md) | 인쇄 격자와 각 칸 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../01-_printed_block/design.md](../01-_printed_block/design.md) | 그림 표제와 호스트의 원본 줄 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../29-_metadata_grid/design.md](../29-_metadata_grid/design.md) | 버퍼 도해의 격자가 하나인 경우와 위아래로 나뉜 경우의 폭과 높이를 대조 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../30-_metadata_boxes/design.md](../30-_metadata_boxes/design.md) | 겹쳐 인쇄한 버퍼 칸과 호스트 및 화살표 축의 사각형을 위치·순서별로 대조 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../31-_metadata_loops/design.md](../31-_metadata_loops/design.md) | 겹친 테두리와 화살표의 닫힌 경로와 인쇄 범위를 대조 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../32-_metadata_text/design.md](../32-_metadata_text/design.md) | 버퍼 칸에 반복 인쇄된 문자열과 칸 밖의 명칭을 원래 글자 순서대로 구별 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../33-_metadata_print/design.md](../33-_metadata_print/design.md) | 메타데이터 버퍼 도해의 한 칸 공백과 따로 그린 문자들의 인쇄 행렬 및 원문 순번을 확인 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../34-_metadata_labels/design.md](../34-_metadata_labels/design.md) | 호스트 표시와 버퍼 이름, 생략부호 및 그림 바깥 공백의 원문 위치를 확인 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../64-_revised_buffers/design.md](../64-_revised_buffers/design.md) | 1.0a의 표제·그림과 화살표 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 1.0과 1.0a에서만 확인한다. 여백 번호가 없는 정상 612×792포인트 쪽에서 굵은 한 줄 표제와 호스트의 원문을 확인한다. 번호 표제는 `Figure `와 0으로 시작하지 않는 양의 ASCII 십진수 1~4자리, `: Metadata – `와 `Contiguous with LBA Data, Forming Extended LBA ` 또는 `Transferred as Separate Buffer `다. 뒤쪽이 분리형이다.
2. 표제 아랫변부터 연속형 72, 분리형 115포인트 아래까지 열린 세로 범위에 이미지가 없어야 한다. 호스트 후보 위치는 가로는 쪽 좌표이고 세로는 표제 아랫변에서의 차이다. 각각 (402.48,9.51,522.56,61.44), (409.20,20.32,539.05,75.49)에서 0.02포인트 이내여야 한다. 1.0a에서는 (402.47,7.85,522.55,59.78), (409.50,18.60,539.03,73.77)을 쓴다. 허용 오차에 10⁻⁹포인트를 더한다.
3. 위 세로 구간과 겹친 모든 인쇄 격자를 위부터 대조한다. 연속형은 네 칸짜리 하나, 분리형은 세 칸짜리 둘이다. 빈 칸 후보가 없고 격자 외곽이 첫 칸과 마지막 칸 외곽에 맞는다. 호스트 후보의 왼쪽부터 그려진 각 76획 또는 56획(1.0a는 100획 또는 34획)은 방향과 위치·중복 수까지 후보와 일치해야 한다.
4. 각 격자의 칸을 왼쪽부터 모아 크기와 위치를 대조한다. 1.0a는 그 판의 간격 및 [../64-_revised_buffers/design.md](../64-_revised_buffers/design.md)에서 호스트와 문구·획의 인쇄 지문으로 대조한다. 1.0에서는 모든 원문 획에서 앞 144개 또는 184개는 겹친 사각형, 이후는 닫힌 테두리와 화살표다. 같은 구간의 모든 글자를 ID 길이와 사전순으로 정렬해 원문 순번과 인쇄 서식, 칸별로 겹친 문구와 바깥 호스트 및 부속 이름을 차례로 확인한다. 두 판 모두 숫자 표기를 다시 해석하지 않는다. 후보 격자와 획 및 글자의 네 좌표의 실제 최솟값·최댓값으로 외곽을 정한다. 원문 선의 중심선 밖에 인쇄된 왼쪽과 위쪽 두께를 포함하기 위해 그 두 변만 각각 1포인트 확장한다. 도형과 문자 자체의 좌표는 바꾸지 않는다. 오른쪽과 아래쪽은 이미 끝 공백까지 포함한다.

분해 검토에서 1.0a의 인쇄 지문 확인은 별도 함수에 두었다. 두 판의 후보 입력과 원문 외곽 계산 및 실패 처리 순서를 공유하므로 이 함수에는 공통 조건과 판별 분기 및 최종 외곽 계산을 유지한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 두 배치 | 네 칸 격자 또는 세 칸 격자 두 개, 호스트와 그림 표제 | 한 도해 외곽 | 화살표와 원래 표시되는 겹침 및 마지막 공백까지 원문으로 대조하고 실제 인쇄된 테두리가 잘리지 않는지 확인한다. |
| 02 보류 | 인접 표·이미지·호스트·다른 캡션·획·문자·제외 ID 변화 | None | 근거를 하나씩 바꿔 도해가 확장되지 않는지 확인한다. |
| 03 1.0a의 두 그림 | 104·105쪽의 연속형과 분리형 그림 | 각 그림 한 영역 | 두 판의 기준이 섞이지 않고 모든 선분과 격자가 맞아야 한다. |
