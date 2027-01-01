# spec_parser.structure.nvm_examples.join_example_entry 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.structure.nvm_examples.join_example_entry`이고 구현 위치는 [../../../../../../../src/spec_parser/structure/nvm_examples.py](../../../../../../../src/spec_parser/structure/nvm_examples.py)이다.
- 1.1의 55:40 값이 두 쪽에 걸칠 때 안표 머리와 세 행을 하나의 표로 연결한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md)에서 파싱한 문단·그림·표 등 요소 계약을 따른다.
- [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md)에서 표의 의미 구조 계약을 따른다.
- [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md)에서 병합·중첩을 표현하는 표 셀 계약을 따른다.
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)에서 한 페이지의 배치 분석 결과 계약을 따른다.
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)에서 출력과 연결하는 원문 조각 계약을 따른다.
- [../../../01-types/23-merge/design.md](../../../01-types/23-merge/design.md)에서 페이지·사람 병합의 계보 계약을 따른다.
- [../16-_entry_source/design.md](../16-_entry_source/design.md)에서 두 쪽으로 갈린 55:40 안표의 머리 또는 본문에서 모든 칸의 조각과 원문을 대조 계약을 따른다.
- [../17-_example_turn/design.md](../17-_example_turn/design.md)에서 1.1의 바깥 두 쪽에서 55:40과 그 다음 두 빈 칸의 실제 연결을 확인 계약을 따른다.

## 사용 조건과 보장

NVM Command 1.1의 5.2.1절 두 쪽에서 실제 인쇄된 구간과 세 열의 반복 머리 및 바깥 두 변을 확인한 뒤 호출한다. 계약을 지킨 입력의 판정 근거가 부족하면 보류한다. 입력 계약 위반 등에 따른 예기치 않은 오류는 전파한다.

## 호출 정의

```python
def join_example_entry(doc_id: str, left: Element, right: Element, elements: list[Element], before: LayoutPage, after: LayoutPage) -> Element | None:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `doc_id` | `str` | 위치 또는 이름 | 조립 중인 문서 ID |
| `left` | `Element` | 위치 또는 이름 | 앞쪽 마지막 표 |
| `right` | `Element` | 위치 또는 이름 | 뒤쪽 첫 표 |
| `elements` | `list[Element]` | 위치 또는 이름 | 두 표와 안표를 포함한 조립 중 요소 목록 |
| `before` | `LayoutPage` | 위치 또는 이름 | 앞의 물리 쪽 |
| `after` | `LayoutPage` | 위치 또는 이름 | 뒤의 물리 쪽 |

## 반환값

반환 타입은 `Element | None`이다. 원래 두 안표의 계보와 모든 칸·원문을 남긴 새 4행 3열 안표다. 한쪽만 읽히거나 근거가 부족하면 None이다.

## 상태·외부 변화

입력과 문자·표시·위치·근거를 수정하지 않는다. 외부 자료를 열지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md) | 파싱한 문단·그림·표 등 요소 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md) | 표의 의미 구조 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md) | 병합·중첩을 표현하는 표 셀 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | 한 페이지의 배치 분석 결과 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | 출력과 연결하는 원문 조각 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/23-merge/design.md](../../../01-types/23-merge/design.md) | 페이지·사람 병합의 계보 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../16-_entry_source/design.md](../16-_entry_source/design.md) | 두 쪽으로 갈린 55:40 안표의 머리 또는 본문에서 모든 칸의 조각과 원문을 대조 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../17-_example_turn/design.md](../17-_example_turn/design.md) | 1.1의 바깥 두 쪽에서 55:40과 그 다음 두 빈 칸의 실제 연결을 확인 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 바깥 표에서 안표 ID 둘을 찾고 목록에 동일한 안표가 각각 한 번만 있음을 확인한다. 해당 절의 안표 머리와 본문이 원문·인쇄 문자에 부합해야 한다. 쪽은 동일한 612×792포인트다. 앞쪽과 뒤쪽의 안표 외곽은 양 끝의 가로 좌표 차이가 각각 1포인트 이내여야 한다. 각 쪽의 실제 인쇄선과 글자 배정은 분리 시점에 이미 확인한다.
2. 첫 쪽 세 칸은 그대로 두고 뒤쪽 칸의 행 번호에만 1을 더해 이어 붙인다. 첫 행만 머리이며 원래 표의 격자 근거를 두 쪽 순으로 남긴다. 원래 두 ID를 source_ids에, page_continuation을 병합 사유로 둔다.
3. 문서 ID·종류 table·두 원래 ID를 키 doc_id, kind, source_ids로 쓴다. 키를 오름차순으로 정렬하고 ASCII 이스케이프와 비유한수 없이 쉼표·콜론만 구분자로 한 JSON을 UTF-8 바이트로 바꾼다. SHA-256 소문자 16진 값 앞에 merged:를 붙인다. 실제 목록과 참조 갱신은 바깥 표 병합에서 맡는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 117·118쪽 | 55:40 실제 인쇄 머리·세 행 | 4행 3열, 머리행 0 | 계보와 글자·조각 및 ID를 독립 계산하고 다시 연다. |
| 02 다른 표 | 다른 항목·표제·절·쪽·구성 요소·외곽 | None | 어느 쪽의 값을 바꾸어도 근거가 틀리면 보류한다. |
