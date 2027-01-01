# spec_parser.structure.nvm_lists.tag_turn 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.structure.nvm_lists.tag_turn`이고 구현 위치는 [../../../../../../../src/spec_parser/structure/nvm_lists.py](../../../../../../../src/spec_parser/structure/nvm_lists.py)이다.
- 앞쪽에서 시작한 참조 태그 항목이 뒤쪽 첫 두 줄에서 끝나는지 확인한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)에서 한 페이지의 배치 분석 결과 계약을 따른다.
- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md)에서 파싱한 문단·그림·표 등 요소 계약을 따른다.
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)에서 배치 분석의 줄 계약을 따른다.
- [../../../01-types/19-textcontent/design.md](../../../01-types/19-textcontent/design.md)에서 출력 텍스트 계약을 따른다.
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)에서 가시 페이지 위치의 네 좌표 계약을 따른다.
- [../03-_item_rows/design.md](../03-_item_rows/design.md)에서 원문 번호로 지정한 인쇄 구간 전체의 대조 계약을 따른다.
- [../04-_tag_ranges/design.md](../04-_tag_ranges/design.md)에서 판과 쪽에 따른 원래 인쇄 구간 계약을 따른다.
- [../07-tag_items/design.md](../07-tag_items/design.md)에서 각 항목의 원문 줄 계약을 따른다.
- [../09-_tag_entry/design.md](../09-_tag_entry/design.md)에서 실제 항목의 표시와 원문·조각 대응 계약을 따른다.
- [../12-_item_space/design.md](../12-_item_space/design.md)에서 앞쪽 끝과 뒤쪽 첫 줄의 반복 꼬리선 및 쪽 사이 여백을 확인 계약을 따른다.

## 사용 조건과 보장

호출자가 두 쪽이 같은 확정 5.2.3절이고 세 요소가 읽기 순서로 이웃하며 다른 배경이나 단, 표 추출 실패 및 목록 차단이 없음을 확인한다. 계약을 지킨 입력의 판정 근거가 부족하면 보류한다. 입력 계약 위반 등에 따른 예기치 않은 오류는 전파한다.

## 호출 정의

```python
def tag_turn(version: str, previous: LayoutPage, following: LayoutPage, left: Element, right: Element, child: Element, rules: set[tuple[int, Box]]) -> bool:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `version` | `str` | 위치 또는 이름 | NVM 명령 집합의 판본 |
| `previous` | `LayoutPage` | 위치 또는 이름 | 앞쪽의 원래 쪽 배치 |
| `following` | `LayoutPage` | 위치 또는 이름 | 뒤쪽의 원래 쪽 배치 |
| `left` | `Element` | 위치 또는 이름 | 앞쪽의 마지막 하위 항목 |
| `right` | `Element` | 위치 또는 이름 | 뒤쪽의 첫 두 줄인 항목의 나머지 |
| `child` | `Element` | 위치 또는 이름 | 그 다음에 나타난 첫 하위 네모 항목 |
| `rules` | `set[tuple[int, Box]]` | 위치 또는 이름 | 검출된 반복 구분선의 쪽 번호와 외곽 |

## 반환값

반환 타입은 `bool`이다. 앞쪽 마지막 작은 원과 뒤쪽 첫 두 줄이 한 항목이고 이어지는 첫 네모가 독립 항목이면 참이다.

## 상태·외부 변화

입력과 문자·표시·위치·근거를 수정하지 않는다. 외부 자료를 열지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | 한 페이지의 배치 분석 결과 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md) | 파싱한 문단·그림·표 등 요소 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | 배치 분석의 줄 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/19-textcontent/design.md](../../../01-types/19-textcontent/design.md) | 출력 텍스트 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | 가시 페이지 위치의 네 좌표 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../03-_item_rows/design.md](../03-_item_rows/design.md) | 원문 번호로 지정한 인쇄 구간 전체의 대조 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../04-_tag_ranges/design.md](../04-_tag_ranges/design.md) | 판과 쪽에 따른 원래 인쇄 구간 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../07-tag_items/design.md](../07-tag_items/design.md) | 각 항목의 원문 줄 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../09-_tag_entry/design.md](../09-_tag_entry/design.md) | 실제 항목의 표시와 원문·조각 대응 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../12-_item_space/design.md](../12-_item_space/design.md) | 앞쪽 끝과 뒤쪽 첫 줄의 반복 꼬리선 및 쪽 사이 여백을 확인 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 두 쪽은 같은 판의 앞뒤 원문 구간이다. 두 인쇄 묶음이 일치하고 첫 쪽의 반복 구분선이 하나여야 한다. 기호 o인 마지막 원의 끝과 다음 쪽 첫 두 줄 및 첫 번째 네모 항목을 차례로 대조한다.
2. 앞쪽은 Logical Block 뒤의 공백으로 끝난다. 뒤쪽은 Reference Tag로 시작해 Protection Type 다음의 콜론과 공백으로 끝나는 104자다. 원래 177자에 이 두 줄만 이은 뒤 네모 항목은 따로 남긴다. 세 요소에 표식·소속·원문과 표시가 모두 맞아야 한다.
3. 양쪽 본문 시작은 144포인트에서 각각 0.15포인트(경계 오차 1e-9포인트) 이내다. 두 쪽의 인쇄 번호와 앞쪽의 반복 구분선 및 여백은 공통 검사에서 대조한다. 앞 끝줄과 구분선 윗변 사이는 0보다 크고 8포인트 이내이며, 뒤 첫 줄 윗변은 73~75포인트다. 1.0a의 다음 쪽 아래에 있는 별도의 꼬리선은 이 구간에서 떨어져 있다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 여섯 판 | 두 내용 조각 묶음과 첫 네모 | 참 | 177자와 104자의 원문·표시 대응, 기호 한 개의 위치와 다음 항목 독립성을 대조한다. |
| 02 보류 | 다른 쪽·절·기호 또는 중간의 별도 본문과 알려지지 않은 배치 | 거짓 | 도입·주석·경계·제외 근거·원문 조각과 저장 계보를 대조한다. |
