# spec_parser.structure.nvm_figures._pi_panel 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.structure.nvm_figures._pi_panel`이고 구현 위치는 [../../../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../../../src/spec_parser/structure/nvm_figures.py)이다.
- 복사 보호 그림 한 개의 원래 외곽과 아래 설명까지 포함한 인쇄 영역을 구한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)에서 한 페이지의 배치 분석 결과 계약을 따른다.
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)에서 배치 분석의 줄 계약을 따른다.
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)에서 가시 페이지 위치의 네 좌표 계약을 따른다.
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)에서 선·도형의 선 조각 계약을 따른다.
- [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md)에서 픽셀을 담지 않는 이미지 위치 계약을 따른다.
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)에서 해석 전의 표·셀 후보 계약을 따른다.
- [../49-_pi_imprint/design.md](../49-_pi_imprint/design.md)에서 복사 보호 도해의 모든 획과 글자 배치 및 인쇄 지문 계약을 따른다.
- [../50-_pi_words/design.md](../50-_pi_words/design.md)에서 인쇄 제목과 아래 설명·내부 표지 계약을 따른다.
- [../51-_pi_print/design.md](../51-_pi_print/design.md)에서 내부 원문 표시와 끝 공백 계약을 따른다.

## 사용 조건과 보장

한 번호 표제 아래부터 다음 표제 또는 탐색 한도까지 인쇄된 모든 줄과 지정 후보의 선분을 받는다. 계약을 지킨 입력의 판정 근거가 부족하면 보류한다. 입력 계약 위반 등에 따른 예기치 않은 오류는 전파한다.

## 호출 정의

```python
def _pi_panel(version: str, page: LayoutPage, index: int, title: Line, lines: tuple[Line, ...], labels: tuple[Line, ...], frame: Box, strokes: tuple[Edge, ...], excluded: set[str], bottom: float) -> Box | None:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `version` | `str` | 위치 또는 이름 | NVM 명령 집합의 판본 |
| `page` | `LayoutPage` | 위치 또는 이름 | 원래 한 쪽의 배치 |
| `index` | `int` | 위치 또는 이름 | 판 안의 여섯 처리 그림 중 0부터 센 순번 |
| `title` | `Line` | 위치 또는 이름 | 해당 그림 번호가 적힌 원래 한 줄 |
| `lines` | `tuple[Line, ...]` | 위치 또는 이름 | 해당 구간의 원문 글자 번호순 인쇄 줄 |
| `labels` | `tuple[Line, ...]` | 위치 또는 이름 | 원문 글자 번호순으로 배열한 무번호 제목 후보 |
| `frame` | `Box` | 위치 또는 이름 | 선 후보의 외곽 |
| `strokes` | `tuple[Edge, ...]` | 위치 또는 이름 | 후보에서 읽은 각 획과 방향 및 실제 중복 횟수 |
| `excluded` | `set[str]` | 위치 또는 이름 | 다른 요소가 차지한 문자 번호 집합 |
| `bottom` | `float` | 위치 또는 이름 | 다음 그림 제목 또는 탐색 가능한 아랫변의 위치 |

## 반환값

반환 타입은 `Box | None`이다. 확인된 선과 표제 밖 모든 글자의 전체 외곽이다. 어떤 조건이라도 맞지 않으면 None이다.

## 상태·외부 변화

입력과 문자·표시·위치·근거를 수정하지 않는다. 외부 자료를 열지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | 한 페이지의 배치 분석 결과 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | 배치 분석의 줄 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | 가시 페이지 위치의 네 좌표 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | 선·도형의 선 조각 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md) | 픽셀을 담지 않는 이미지 위치 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md) | 해석 전의 표·셀 후보 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../49-_pi_imprint/design.md](../49-_pi_imprint/design.md) | 복사 보호 도해의 모든 획과 글자 배치 및 인쇄 지문 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../50-_pi_words/design.md](../50-_pi_words/design.md) | 인쇄 제목과 아래 설명·내부 표지 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../51-_pi_print/design.md](../51-_pi_print/design.md) | 내부 원문 표시와 끝 공백 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 표제 바로 아래에서 다음 표제의 윗변까지, 아래 도해는 표제 아랫변에서 210포인트까지 걸친 모든 원문 줄을 대조한다. 겹친 이미지나 별도 표가 없어야 한다. 1.1·1.2판의 첫 번호는 169이고 1.3판은 177이다. 판별 순번과 처리 방식, 모든 원문 조각과 그 인쇄 지문을 대조한다.
2. 같은 구간의 모든 원문 획을 후보의 획과 중복 횟수까지 대조한다. 각각 243·275·243·275·205·205개다. 후보의 외곽은 획의 전체 외곽과 일치한다. 번호 표제 아래부터 획의 윗변 사이가 표제 글자 크기 1.5배 이내여야 한다.
3. 선 외곽과 각 인쇄 줄 외곽의 최소·최대 좌표로 반환할 범위를 구한다. 표제 밖의 마지막 공백도 이 외곽에 포함한다. 아래쪽 한도를 가로지르는 줄이 있을 때 선만으로 자르지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 도해 | 세 판의 제목·후보·모든 인쇄 줄과 원래 획 | 그림 설명과 공백까지 포함한 외곽 | 선 사각형과 인쇄 영역의 차이를 원래 그림에서 확인한다. |
| 02 혼입 | 다른 그림의 선, 그림이나 표, 문자·생략·추가 획·잘못된 외곽 | None | 동일 위치의 중복 획, 표제 간섭과 원래 설명의 누락을 대조한다. |
