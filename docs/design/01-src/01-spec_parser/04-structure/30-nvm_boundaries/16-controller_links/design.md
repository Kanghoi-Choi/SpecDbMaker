# spec_parser.structure.nvm_boundaries.controller_links 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.structure.nvm_boundaries.controller_links`이고 구현 위치는 [../../../../../../../src/spec_parser/structure/nvm_boundaries.py](../../../../../../../src/spec_parser/structure/nvm_boundaries.py)이다.
- 컨트롤러 정보 표가 마지막 주석까지 모두 맞을 때 각 연결의 앞쪽 표 ID 순서를 제공한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md)에서 표 요소와 직접 원문 근거·표제·소속 계약을 따른다.
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)에서 쪽 번호·크기, 추출 상태와 표제의 원래 줄 계약을 따른다.
- [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md)에서 머리행 및 표 칸의 순서 계약을 따른다.
- [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md)에서 칸의 위치·범위·상태와 안표 계약을 따른다.
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)에서 쪽과 원문 ID, 역할별 원문 조각 계약을 따른다.
- [../12-_controller_rows/design.md](../12-_controller_rows/design.md)에서 첫 머리와 쪽별 바이트·설명·안표 및 마지막 O/M 주석의 실제 열 배치를 확인 계약을 따른다.
- [../13-_controller_grid/design.md](../13-_controller_grid/design.md)에서 세 열의 원래 경계와 윗선·아랫선의 실제 가로 인쇄 범위를 쪽별로 대조 계약을 따른다.
- [../15-_controller_source/design.md](../15-_controller_source/design.md)에서 바깥 칸과 설명 속 안표를 원문 순서에 넣어 쪽에 인쇄된 모든 표 문자를 대조 계약을 따른다.

## 사용 조건과 보장

호출자는 NVM Command의 전체 범위에서 쪽 병합 전 확정된 대상 절별 자료를 사용한다. 첫 쪽부터 모든 쪽이 순서대로 있고 각 요소는 고유한 ID가 있다. 계약을 지킨 입력의 판정 근거가 부족하면 보류한다. 입력 계약 위반 등에 따른 예기치 않은 오류는 전파한다.

## 호출 정의

```python
def controller_links(elements: tuple[Element, ...], pages: tuple[LayoutPage, ...], version: str, axes: dict[str, tuple[float, ...]], ignored: set[str]) -> dict[str, tuple[str, ...]]:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `elements` | `tuple[Element, ...]` | 위치 또는 이름 | 쪽 병합 전의 문서 요소들 |
| `pages` | `tuple[LayoutPage, ...]` | 위치 또는 이름 | 원래 순서의 물리 쪽 전체 |
| `version` | `str` | 위치 또는 이름 | 판본 식별자 |
| `axes` | `dict[str, tuple[float, ...]]` | 위치 또는 이름 | 표제나 격자에 혼동이 없는 세 열의 표 ID별 세로선 위치 |
| `ignored` | `set[str]` | 위치 또는 이름 | 쪽 경계에서 제외하는 빈 내용과 반복 장식 ID |

## 반환값

반환 타입은 `dict[str, tuple[str, ...]]`이다. 각 다음 표 ID에 연결 직전까지 필요한 앞 표 ID 튜플을 대응한다. 하나라도 확인되지 않으면 빈 사전이다.

## 상태·외부 변화

입력과 문자·표시·위치·근거를 수정하지 않는다. 외부 자료를 열지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md) | 표 요소와 직접 원문 근거·표제·소속 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | 쪽 번호·크기, 추출 상태와 표제의 원래 줄 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md) | 머리행 및 표 칸의 순서 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md) | 칸의 위치·범위·상태와 안표 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | 쪽과 원문 ID, 역할별 원문 조각 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../12-_controller_rows/design.md](../12-_controller_rows/design.md) | 첫 머리와 쪽별 바이트·설명·안표 및 마지막 O/M 주석의 실제 열 배치를 확인 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../13-_controller_grid/design.md](../13-_controller_grid/design.md) | 세 열의 원래 경계와 윗선·아랫선의 실제 가로 인쇄 범위를 쪽별로 대조 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../15-_controller_source/design.md](../15-_controller_source/design.md) | 바깥 칸과 설명 속 안표를 원문 순서에 넣어 쪽에 인쇄된 모든 표 문자를 대조 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 아홉 판만 대상으로 한다. 1.0·1.0a~1.0e는 102번의 두 쪽, 1.1·1.2는 120번의 네 쪽, 1.3은 129번의 네 쪽이다. 해당 번호로 시작하는 표제는 한 곳이고 정해진 문구·공백 및 첫 열의 셀과 일치해야 한다.
2. 첫 쪽부터 이어진 물리 쪽에서 안표와 무시할 요소를 제외하고 같은 절의 단일 확정 표를 찾는다. 다른 본문은 첫 쪽의 제목보다 위 또는 마지막 쪽 격자보다 아래에서만 허용한다. 다른 종류·표제 혼동·절 경계·중복과 누락, 미확정·관련 요소나 앞선 병합은 보류한다. 요소 수집 순서는 사용하지 않는다. 물리 쪽 번호와 인쇄 순서로 결정한다.
3. 각 쪽 격자, 머리와 행 순서, 원문과 안표를 확인한다. 한 안표는 한 칸만 가리킬 수 있고 바깥 표가 안표로 쓰이면 안 된다. 모든 쪽이 맞은 경우에만 처음부터 순서대로 원래 표 ID를 모아서 뒤 표별로 그 앞쪽 ID 전부를 반환한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 인쇄한 완전한 표 | 아홉 판의 끊기지 않은 표와 원문 | 두 쪽이면 1건, 네 쪽이면 3건 | 주석 전후·각 연속 지점과 병합 앞 ID의 완전한 순서를 대조한다. |
| 02 불완전한 근거 | 다른 판본, 중간·끝 누락, 다른 절, 끼어든 내용, 중복 참조 | 빈 사전 | 시작부터 끝까지 각 쪽에서 조건을 빼거나 바꾸고 이전 지점도 남지 않는지 확인한다. |
