# spec_parser.structure.nvm_boundaries._reference_part 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.structure.nvm_boundaries._reference_part`이고 구현 위치는 [../../../../../../../src/spec_parser/structure/nvm_boundaries.py](../../../../../../../src/spec_parser/structure/nvm_boundaries.py)이다.
- 1.3의 연속된 참조 상태 표 한 쪽에서 유일한 바깥 설명 칸과 그 안의 비트 표를 확인한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)에서 한 줄의 원문과 표시 및 위치 계약을 따른다.
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)에서 쪽 크기·번호와 실패 상태 계약을 따른다.
- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md)에서 원래 표의 요소와 소속 및 참조 계약을 따른다.
- [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md)에서 표의 열과 머리글 계약을 따른다.
- [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md)에서 칸의 표시·대응과 안표 번호 계약을 따른다.
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)에서 원문 시각 영역과 글자 번호 계약을 따른다.
- [../09-_title_source/design.md](../09-_title_source/design.md)에서 한 줄 표제와 첫 머리칸 원문 대응 계약을 따른다.
- [../35-_reference_print/design.md](../35-_reference_print/design.md)에서 현재 쪽 전체 그림 구역의 원문 대조 계약을 따른다.
- [../36-reference_grids/design.md](../36-reference_grids/design.md)에서 다음 쪽의 바깥 표와 비트 표 분리 계약을 따른다.
- [../37-_reference_cells/design.md](../37-_reference_cells/design.md)에서 칸의 위치와 매핑·원문 문자 번호 대조 계약을 따른다.

## 사용 조건과 보장

호출자는 같은 대상 절에서 본문 및 표제 배정이 끝난 두 쪽을 비교한다. 계약을 지킨 입력의 판정 근거가 부족하면 보류한다. 입력 계약 위반 등에 따른 예기치 않은 오류는 전파한다.

## 호출 정의

```python
def _reference_part(page: LayoutPage, number: int, item: Element, elements: list[Element]) -> Element | None:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `page` | `LayoutPage` | 위치 또는 이름 | 실제 쪽의 줄·획·그림과 표 후보 |
| `number` | `int` | 위치 또는 이름 | 상태 참조 표의 그림 번호 189 또는 190 |
| `item` | `Element` | 위치 또는 이름 | 현재 쪽에서 조립한 바깥 표 |
| `elements` | `list[Element]` | 위치 또는 이름 | 두 쪽의 안표를 포함한 현재 조립 요소 |

## 반환값

반환 타입은 `Element | None`이다. 실물 안표가 해당 바이트의 설명 한 칸에서만 참조되는 경우 그 요소다. 그 밖에는 None이다.

## 상태·외부 변화

입력과 문자·표시·위치·근거를 수정하지 않는다. 외부 자료를 열지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | 한 줄의 원문과 표시 및 위치 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | 쪽 크기·번호와 실패 상태 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md) | 원래 표의 요소와 소속 및 참조 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md) | 표의 열과 머리글 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md) | 칸의 표시·대응과 안표 번호 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | 원문 시각 영역과 글자 번호 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../09-_title_source/design.md](../09-_title_source/design.md) | 한 줄 표제와 첫 머리칸 원문 대응 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../35-_reference_print/design.md](../35-_reference_print/design.md) | 현재 쪽 전체 그림 구역의 원문 대조 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../36-reference_grids/design.md](../36-reference_grids/design.md) | 다음 쪽의 바깥 표와 비트 표 분리 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../37-_reference_cells/design.md](../37-_reference_cells/design.md) | 칸의 위치와 매핑·원문 문자 번호 대조 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 원래 쪽과 그림 번호가 맞는 제목 및 조립 표의 원문 지문을 확인한다. 189번과 190번의 문구가 같으므로 전체 번호를 비교한다. 뒤쪽은 창을 나눈 두 격자를 다시 구한다. 앞쪽 표의 끝 칸이나 다음 쪽 첫 본문 설명 칸에 안표 하나가 있어야 한다.
2. 같은 쪽과 절에 속한 확정된 본문 표와 안표여야 한다. 표제 한 줄은 첫 머리칸과 이어져 있어야 한다. 안표의 외곽이 실제 격자와 일치하고 번호, 제목과 매핑·다중 참조가 없어야 한다. 바깥 표의 제목 배경 두 겹은 157쪽 101.06~130.46, 158쪽 아래 520.51~550.03, 다른 두 곳 71.996~101.54포인트이다. 가로 72.024~540.094와 77.424~534.694포인트를 순서대로 확인하며 10⁻⁹포인트까지 허용한다.
3. 반복되지 않은 하나의 참조만 허용하며 병합한 후보, 안표가 다시 다른 안표를 참조하는 경우 및 본문 번호가 다른 경우는 보류한다. 실제 바깥·안쪽 칸의 표시와 원문 인쇄의 직접 대응을 대조한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 실물 양쪽 | 제목과 바이트 칸에 대응한 안표 | 해당 안표 | 제목 문자와 반복된 표제의 순서, 바깥 두 배경, 원래 격자와 다음 쪽 안표의 시작 위치를 확인한다. |
| 02 참조 변형 | 안표 공유·이동·불명확한 소속·다른 절과 제목 | None | 대상이 아닌 항목에서도 같은 안표를 참조시키고 확인한다. |
