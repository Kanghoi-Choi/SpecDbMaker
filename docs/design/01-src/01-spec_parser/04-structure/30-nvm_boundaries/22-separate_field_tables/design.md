# spec_parser.structure.nvm_boundaries.separate_field_tables 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.structure.nvm_boundaries.separate_field_tables`이고 구현 위치는 [../../../../../../../src/spec_parser/structure/nvm_boundaries.py](../../../../../../../src/spec_parser/structure/nvm_boundaries.py)이다.
- 연속된 두 쪽에서 다른 번호의 상태 코드 표나 LBA 범위 표가 새로 시작되는지 확인한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md)에서 표 요소와 직접 원문 근거·표제·소속 계약을 따른다.
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)에서 쪽 번호·크기, 추출 상태와 표제의 원래 줄 계약을 따른다.
- [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md)에서 머리행 및 표 칸의 순서 계약을 따른다.
- [../19-_field_source/design.md](../19-_field_source/design.md)에서 상태 값과 범위 정의의 표제부터 마지막 칸까지 인쇄 순서와 각 원문 글자를 대조 계약을 따른다.
- [../20-_status_fields/design.md](../20-_status_fields/design.md)에서 명령별 상태 코드의 마지막 예약 구간과 다른 종류로 다시 시작한 미디어 오류를 구분 계약을 따른다.
- [../21-_range_fields/design.md](../21-_range_fields/design.md)에서 상태 로그의 이름공간 원소 목록과 새로 정의하는 단일 LBA 범위 기술자를 구분 계약을 따른다.

## 사용 조건과 보장

호출자는 NVM Command 전체 범위의 인접한 쪽에서 양쪽 경계가 닫히고 표 추출과 후보 선택에 모호함이 없는 한 쌍을 넘긴다. 계약을 지킨 입력의 판정 근거가 부족하면 보류한다. 입력 계약 위반 등에 따른 예기치 않은 오류는 전파한다.

## 호출 정의

```python
def separate_field_tables(left: Element, right: Element, before: LayoutPage, after: LayoutPage, version: str) -> bool:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `left` | `Element` | 위치 또는 이름 | 앞쪽 마지막 표 |
| `right` | `Element` | 위치 또는 이름 | 뒤쪽 첫 표 |
| `before` | `LayoutPage` | 위치 또는 이름 | 앞의 물리 쪽 |
| `after` | `LayoutPage` | 위치 또는 이름 | 뒤의 물리 쪽 |
| `version` | `str` | 위치 또는 이름 | 판본 식별자 |

## 반환값

반환 타입은 `bool`이다. 두 표의 종류 및 각각의 필드와 원래 구성이 모두 확인된 경우 참이다.

## 상태·외부 변화

입력과 문자·표시·위치·근거를 수정하지 않는다. 외부 자료를 열지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md) | 표 요소와 직접 원문 근거·표제·소속 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | 쪽 번호·크기, 추출 상태와 표제의 원래 줄 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md) | 머리행 및 표 칸의 순서 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../19-_field_source/design.md](../19-_field_source/design.md) | 상태 값과 범위 정의의 표제부터 마지막 칸까지 인쇄 순서와 각 원문 글자를 대조 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../20-_status_fields/design.md](../20-_status_fields/design.md) | 명령별 상태 코드의 마지막 예약 구간과 다른 종류로 다시 시작한 미디어 오류를 구분 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../21-_range_fields/design.md](../21-_range_fields/design.md) | 상태 로그의 이름공간 원소 목록과 새로 정의하는 단일 LBA 범위 기술자를 구분 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 쪽 번호는 하나씩 늘어나며 요소 ID가 다르고 같은 절을 갖는다. 1.1과 1.2는 18→19, 1.3은 19→20의 `Status Code – Command Specific Status Values`와 `Status Code – Media and Data Integrity Error Values`다. 1.2의 110→111은 `LBA Status Log Namespace Element`와 `LBA Range Descriptor`다.
2. 앞 표에서 선택한 쌍의 두 표제 전체를 `Figure `와 해당 번호, 콜론, 공백, 이름, 끝 공백 하나까지 확인한다. 두 표의 판독 상태와 원문 글자 연결, 머리·본문·끝을 각각 대조한다. 다른 판 또는 불일치 조건에서는 둘 사이 지적을 그대로 둔다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 정상 | 명령 상태 3쌍과 이름공간 원소 1쌍 | 참 | 두 제목과 열, 실제 원문 순서 및 조건을 비교한다. |
| 02 주변 조건 | 동일 절이 아니거나 같은 제목 또는 누락된 열 | 거짓 | 세 조건과 쪽 번호, 판본, ID·제목·셀과의 관계를 독립적으로 바꾼다. |
