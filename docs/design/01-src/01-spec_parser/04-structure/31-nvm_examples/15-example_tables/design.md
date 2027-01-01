# spec_parser.structure.nvm_examples.example_tables 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.structure.nvm_examples.example_tables`이고 구현 위치는 [../../../../../../../src/spec_parser/structure/nvm_examples.py](../../../../../../../src/spec_parser/structure/nvm_examples.py)이다.
- 범위와 상태 예시의 판본·위치·표제·원래 격자·값을 확인하고 실제 세 열과 하위 표를 구분한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)에서 한 페이지의 배치 분석 결과 계약을 따른다.
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)에서 배치 분석의 줄 계약을 따른다.
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)에서 PDF에서 직접 추출한 문자 계약을 따른다.
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)에서 해석 전의 표·셀 후보 계약을 따른다.
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)에서 가시 페이지 위치의 네 좌표 계약을 따른다.
- [../03-_example_rows/design.md](../03-_example_rows/design.md)에서 원래 쪽에 놓인 세 열의 행과 그 값 안에 들어 있는 칸 순서를 판본에 맞게 정 계약을 따른다.
- [../04-_printed_slot/design.md](../04-_printed_slot/design.md)에서 물리 쪽과 표제의 인쇄 줄에서 같은 제목이 반복된 위치까지 구분 계약을 따른다.
- [../05-_caption_end/design.md](../05-_caption_end/design.md)에서 쪽 안 표제의 위치·실제 인쇄 순서와 원문 매핑에서 다음에 올 첫 글자 번호를 확인 계약을 따른다.
- [../09-_outer_grid/design.md](../09-_outer_grid/design.md)에서 원래 첫 두 열의 공통 행과 머리칸 세 개에서 바깥의 실제 세 열을 찾는다. 계약을 따른다.
- [../13-_grid_letters/design.md](../13-_grid_letters/design.md)에서 표제 다음의 첫 글자부터 격자 끝 공백까지 중복·누락 없이 이어지는 원문을 고른다. 계약을 따른다.
- [../14-_example_parts/design.md](../14-_example_parts/design.md)에서 바깥 세 열의 각 행을 원래 칸과 비교하고 모든 값 칸의 안표를 확인 계약을 따른다.

## 사용 조건과 보장

NVM Command의 전체 범위이며 같은 절에서 정상 추출한 하나의 원래 격자와 표제, 겹친 다른 후보의 전부를 넘긴다. 호출부가 같은 번호의 복수 표제·다른 그림·절 경계·판독 불명확과 원문 오배정을 제외한다. 계약을 지킨 입력의 판정 근거가 부족하면 보류한다. 입력 계약 위반 등에 따른 예기치 않은 오류는 전파한다.

## 호출 정의

```python
def example_tables(version: str, page: LayoutPage, labels: tuple[Line, ...], original: TableCandidate, extras: tuple[TableCandidate, ...], blocked: set[str]) -> tuple[TableCandidate, ...]:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `version` | `str` | 위치 또는 이름 | 원본 NVM Command 판본 |
| `page` | `LayoutPage` | 위치 또는 이름 | 원래 표가 있는 물리 쪽 |
| `labels` | `tuple[Line, ...]` | 위치 또는 이름 | 인쇄 순서의 한 줄 또는 두 줄 표제 |
| `original` | `TableCandidate` | 위치 또는 이름 | 원문에서 판독한 표와 칸 |
| `extras` | `tuple[TableCandidate, ...]` | 위치 또는 이름 | 바깥 격자에 겹친 다른 원문 표 후보들 |
| `blocked` | `set[str]` | 위치 또는 이름 | 다른 영역이나 제외 사유에 속한 문자 식별자 |

## 반환값

반환 타입은 `tuple[TableCandidate, ...]`이다. 첫 원소는 원래 바깥 사각형과 실제 세 열의 행이고 이후 원소들은 값 칸의 안표다. 완결 여부가 불확실하면 빈 튜플이다.

## 상태·외부 변화

입력과 문자·표시·위치·근거를 수정하지 않는다. 외부 자료를 열지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | 한 페이지의 배치 분석 결과 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | 배치 분석의 줄 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | PDF에서 직접 추출한 문자 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md) | 해석 전의 표·셀 후보 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | 가시 페이지 위치의 네 좌표 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../03-_example_rows/design.md](../03-_example_rows/design.md) | 원래 쪽에 놓인 세 열의 행과 그 값 안에 들어 있는 칸 순서를 판본에 맞게 정 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../04-_printed_slot/design.md](../04-_printed_slot/design.md) | 물리 쪽과 표제의 인쇄 줄에서 같은 제목이 반복된 위치까지 구분 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../05-_caption_end/design.md](../05-_caption_end/design.md) | 쪽 안 표제의 위치·실제 인쇄 순서와 원문 매핑에서 다음에 올 첫 글자 번호를 확인 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../09-_outer_grid/design.md](../09-_outer_grid/design.md) | 원래 첫 두 열의 공통 행과 머리칸 세 개에서 바깥의 실제 세 열을 찾는다. | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../13-_grid_letters/design.md](../13-_grid_letters/design.md) | 표제 다음의 첫 글자부터 격자 끝 공백까지 중복·누락 없이 이어지는 원문을 고른다. | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../14-_example_parts/design.md](../14-_example_parts/design.md) | 바깥 세 열의 각 행을 원래 칸과 비교하고 모든 값 칸의 안표를 확인 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 표제의 전체 인쇄 문구·원래 물리 쪽과 크기·판본을 대조한다. 해당 원래 후보는 한 번만 있어야 한다. 인쇄 순서가 다르거나 다른 후보가 영역에 겹치면 보류한다. 1.1의 세 칸 머리로 알려진 원후보를 확인할 때만 그 후보를 허용한다.
2. 표제부터 마지막 칸까지 인쇄 글자 및 위치를 대조한다. 원래 본표는 첫 두 열의 경계로 실제 세 열을 정한다. 위·아래, 행·열, 실제 글자와 띠가 일치한 안표를 구분한다. 입력 표와 원래 칸을 그대로 둔 채 새 후보를 돌려준다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 실물 전부 | 9판 18쪽의 예시 36구간 | 바깥 표 36개와 안쪽 표 55개 | 바깥 세 열·안쪽 432칸과 인쇄값, 두 쪽에 걸친 구간을 저장 결과와 비교한다. |
| 02 일부 근거 | 표제·원문·값·격자 손상 및 참조 중복 | 빈 결과 | 일부 줄·칸을 일부러 분리하거나 서로 바꾸고 인접 표와 비교한다. |
