# spec_parser.structure.nvm_boundaries.join_reference_bits 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.structure.nvm_boundaries.join_reference_bits`이고 구현 위치는 [../../../../../../../src/spec_parser/structure/nvm_boundaries.py](../../../../../../../src/spec_parser/structure/nvm_boundaries.py)이다.
- 1.3의 상태 참조 표 189와 190에서 다음 쪽으로 이어진 비트 설명과 비트 행을 구분해 안표를 연결한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)에서 쪽 크기·번호와 실패 상태 계약을 따른다.
- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md)에서 원래 표의 요소와 소속 및 참조 계약을 따른다.
- [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md)에서 표의 열과 머리글 계약을 따른다.
- [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md)에서 칸의 표시·대응과 안표 번호 계약을 따른다.
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)에서 원문 시각 영역과 글자 번호 계약을 따른다.
- [../../../01-types/23-merge/design.md](../../../01-types/23-merge/design.md)에서 원래 두 요소에서 기원한 쪽 이음 계약을 따른다.
- [../../../01-types/18-textmap/design.md](../../../01-types/18-textmap/design.md)에서 다음 쪽으로 이어지는 표시·조각의 원래 대응 계약을 따른다.
- [../38-_reference_part/design.md](../38-_reference_part/design.md)에서 원본과 같은 한 쪽의 바깥 표 및 대응하는 유일한 안표 계약을 따른다.

## 사용 조건과 보장

호출자는 1.3의 5.4.1.1절에서 같은 표 번호의 반복 머리와 앞뒤 축 및 쪽 경계를 확인한다. 계약을 지킨 입력의 판정 근거가 부족하면 보류한다. 입력 계약 위반 등에 따른 예기치 않은 오류는 전파한다.

## 호출 정의

```python
def join_reference_bits(doc_id: str, left: Element, right: Element, elements: list[Element], before: LayoutPage, after: LayoutPage) -> Element | None:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `doc_id` | `str` | 위치 또는 이름 | 조립 중인 문서의 ID |
| `left` | `Element` | 위치 또는 이름 | 앞쪽 바깥 표 |
| `right` | `Element` | 위치 또는 이름 | 다음 쪽 바깥 표 |
| `elements` | `list[Element]` | 위치 또는 이름 | 현재의 전체 조립 후보 |
| `before` | `LayoutPage` | 위치 또는 이름 | 앞쪽 배치 |
| `after` | `LayoutPage` | 위치 또는 이름 | 다음 쪽 배치 |

## 반환값

반환 타입은 `Element | None`이다. 첫 머리 한 행을 포함하는 5행 2열 비트 표 한 개다. 두 원래 안표의 ID와 쪽별 위치를 보존한다. 불일치 시 None이다.

## 상태·외부 변화

입력과 문자·표시·위치·근거를 수정하지 않는다. 외부 자료를 열지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | 쪽 크기·번호와 실패 상태 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md) | 원래 표의 요소와 소속 및 참조 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md) | 표의 열과 머리글 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md) | 칸의 표시·대응과 안표 번호 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | 원문 시각 영역과 글자 번호 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/23-merge/design.md](../../../01-types/23-merge/design.md) | 원래 두 요소에서 기원한 쪽 이음 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/18-textmap/design.md](../../../01-types/18-textmap/design.md) | 다음 쪽으로 이어지는 표시·조각의 원래 대응 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../38-_reference_part/design.md](../38-_reference_part/design.md) | 원본과 같은 한 쪽의 바깥 표 및 대응하는 유일한 안표 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 서로 이어진 157·158쪽은 그림 189, 158·159쪽은 그림 190이다. 같은 절의 서로 다른 두 바깥 표와 두 안표에 대해 각각 배치와 원문을 확인한다. 바깥 표의 설명과 빈 바이트를 잇는 일은 호출자가 맡는다.
2. 189번의 비트 3 설명에 있는 568자 뒤에 166자를 붙인다. 앞 조각 수와 표시 길이만큼 뒤의 매핑을 옮기되 빈 번호는 다시 쓰지 않는다. 비트 2와 1:0 두 행을 더한다. 190번은 25:24 다음에 23:16 및 15:00 두 새 행을 더한다. 두 안표는 각자 두 쪽을 사용하고 앞 첫 행만 머리행이다.
3. 두 안표의 원래 ID를 앞뒤 순서로 담고 문서 및 종류와 함께 기존의 정렬된 JSON 바이트로 병합 ID를 계산한다. 원래 조각과 이음 사유 page_continuation을 남긴다. 연결을 확정하지 못하면 원래 두 바깥 표와 안표 전부를 보류한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 상태 참조 | 1.3의 157~159쪽 두 경계 | 5행 2열 두 안표와 각 두 원래 ID | 비트 3의 734글자 및 두 추가 행과 별개 표의 새 두 행, 바깥 표의 안표 ID를 대조한다. |
| 02 손상 | 다른 제목·내부 번호, 다른 절, 이미 병합된 안표 또는 중복 참조 | None | 조건을 하나씩 바꿔 두 표가 함께 보류되는지 대조한다. |
