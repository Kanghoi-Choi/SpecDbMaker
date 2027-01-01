# spec_parser.structure.nvm_boundaries._controller_source 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.structure.nvm_boundaries._controller_source`이고 구현 위치는 [../../../../../../../src/spec_parser/structure/nvm_boundaries.py](../../../../../../../src/spec_parser/structure/nvm_boundaries.py)이다.
- 바깥 칸과 설명 속 안표를 원문 순서에 넣어 쪽에 인쇄된 모든 표 문자를 대조한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md)에서 표 요소와 직접 원문 근거·표제·소속 계약을 따른다.
- [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md)에서 칸의 위치·범위·상태와 안표 계약을 따른다.
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)에서 쪽 번호·크기, 추출 상태와 표제의 원래 줄 계약을 따른다.
- [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md)에서 머리행 및 표 칸의 순서 계약을 따른다.
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)에서 쪽과 원문 ID, 역할별 원문 조각 계약을 따른다.
- [../14-_controller_child/design.md](../14-_controller_child/design.md)에서 컨트롤러 설명에 딸린 안표의 실제 범위와 비트 또는 값의 순서를 대조 계약을 따른다.
- [../17-_grid_source/design.md](../17-_grid_source/design.md)에서 격자 안의 글자와 각 칸의 원문 ID 계약을 따른다.

## 사용 조건과 보장

컨트롤러 정보 표의 격자와 각 행, 안표 개수를 확인한 뒤 호출한다. 계약을 지킨 입력의 판정 근거가 부족하면 보류한다. 입력 계약 위반 등에 따른 예기치 않은 오류는 전파한다.

## 호출 정의

```python
def _controller_source(item: Element, page: LayoutPage, items: dict[str, Element]) -> bool:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `item` | `Element` | 위치 또는 이름 | 판독한 한 쪽의 바깥 표 |
| `page` | `LayoutPage` | 위치 또는 이름 | 표가 인쇄된 물리 쪽 |
| `items` | `dict[str, Element]` | 위치 또는 이름 | 문서의 원래 요소를 ID로 찾는 사전 |

## 반환값

반환 타입은 `bool`이다. 원문 전체와 안표의 실제 자리 및 소속이 맞을 때만 참이다.

## 상태·외부 변화

입력과 문자·표시·위치·근거를 수정하지 않는다. 외부 자료를 열지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md) | 표 요소와 직접 원문 근거·표제·소속 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md) | 칸의 위치·범위·상태와 안표 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | 쪽 번호·크기, 추출 상태와 표제의 원래 줄 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md) | 머리행 및 표 칸의 순서 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | 쪽과 원문 ID, 역할별 원문 조각 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../14-_controller_child/design.md](../14-_controller_child/design.md) | 컨트롤러 설명에 딸린 안표의 실제 범위와 비트 또는 값의 순서를 대조 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../17-_grid_source/design.md](../17-_grid_source/design.md) | 격자 안의 글자와 각 칸의 원문 ID | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 표의 모든 칸을 행과 열 순으로 읽는다. 안표가 있는 설명은 마지막 공백 조각 앞에서 안표를 확인한다. 안표의 ID가 유일하고 같은 절과 같은 쪽이며 인쇄 위치와 값의 매핑이 일치해야 한다. 안표 칸의 문자를 모두 포함한 다음 설명의 마지막 공백을 포함한다.
2. 원문 문자의 ID는 쪽 번호와 `:c` 다음에 있는 1~15자리 숫자로 확인한다. 모든 칸과 안표의 글자가 순서대로 하나씩 이어져야 한다. 같은 ID의 중복·누락, 조각 순서가 다른 경우를 보류한다.
3. 표의 실제 격자 안에 중심이 놓인 쪽의 글자를 한 번씩 대응한다. 바깥 격자만 기준으로 하며 표제와 다른 본문은 포함하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 한 쪽의 전체 | 안표가 없거나 서로 다른 두세 안표를 가진 쪽 | 참 | 설명 마지막 공백 앞에서 안표의 첫 글자와 끝 글자를 대조한다. |
| 02 잘못된 순서 | 다른 칸·절의 안표, 문자 유실과 앞뒤 중복 | 거짓 | 표의 중간과 양 끝에 글자·조각·ID를 추가하거나 뺀다. |
