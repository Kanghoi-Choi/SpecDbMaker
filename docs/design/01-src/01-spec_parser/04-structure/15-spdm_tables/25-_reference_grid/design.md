# spec_parser.structure.spdm_tables._reference_grid 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.structure.spdm_tables._reference_grid`이고 구현 위치는 [../../../../../../../src/spec_parser/structure/spdm_tables.py](../../../../../../../src/spec_parser/structure/spdm_tables.py)이다.
- 새 쪽의 첫 원문부터 바로 다음 여백 번호까지 네 열의 모든 문자와 인쇄 경계를 확인한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md)에서 같은 절의 원문을 가진 요소 계약을 따른다.
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)에서 쪽의 선과 문자·여백 번호 계약을 따른다.
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)에서 원문 조각과 문자 번호 계약을 따른다.
- [../01-_printed_rows/design.md](../01-_printed_rows/design.md)에서 이중선과 실제 칸 테두리 계약을 따른다.
- [../02-_cell_letters/design.md](../02-_cell_letters/design.md)에서 머리와 문자 순서·회전 및 위치 계약을 따른다.
- [../29-_reference_ink/design.md](../29-_reference_ink/design.md)에서 칸 안의 인용 위치와 중복 문자 계약을 따른다.
- [../30-_reference_edges/design.md](../30-_reference_edges/design.md)에서 실제 인쇄 칸에 맞는 테두리 계약을 따른다.

## 사용 조건과 보장

- 사용 전 같은 배치에서 생성한 SPDM의 표제와 원문, 표와 문단을 사용한다.
- 인쇄 격자, 해당 칸의 근거와 배치 전체가 일치하면 참이다.
- 조건이 어긋나면 번호를 얻지 못하거나 거짓을 돌려준다. 원문이나 기존 연결을 바꾸지 않는다.
- 호출자는 표제 번호의 유일성, 주변 요소와의 관계와 추출 실패를 확인한 뒤 연결한다.

## 호출 정의

```python
def _reference_grid(target: Element, last: LayoutPage) -> bool:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `target` | `Element` | 위치 또는 이름 | 다음 쪽 첫 표 |
| `last` | `LayoutPage` | 위치 또는 이름 | 표가 있는 다음 쪽 |

## 반환값

반환 타입은 `bool`이다. 인쇄 격자, 해당 칸의 근거와 배치 전체가 일치하면 참이다.

## 상태·외부 변화

입력을 바꾸지 않으며 파일이나 네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md) | 같은 절의 원문을 가진 요소 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | 쪽의 선과 문자·여백 번호 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | 원문 조각과 문자 번호 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../01-_printed_rows/design.md](../01-_printed_rows/design.md) | 이중선과 실제 칸 테두리 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../02-_cell_letters/design.md](../02-_cell_letters/design.md) | 머리와 문자 순서·회전 및 위치 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../29-_reference_ink/design.md](../29-_reference_ink/design.md) | 칸 안의 인용 위치와 중복 문자 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../30-_reference_edges/design.md](../30-_reference_edges/design.md) | 실제 인쇄 칸에 맞는 테두리 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 제목 없는 한 영역의 확정된 네 열 표로 제한한다. 새 쪽의 맨 위에서 시작해 첫 여백 번호보다 위에서 끝나야 하며 겹치는 그림과 다른 표·글자가 있으면 보류한다.
2. 인쇄 이중선으로 복원한 모든 행과 열을 대조한다. 첫 글자가 해당 쪽 0번이고 행과 열에 인용한 문자와 실제 배치의 원문·문자 번호·방향이 일치해야 한다. 각 칸은 비지 않아야 한다. 원래 표 후보에도 인쇄 칸마다 실제 칸이 하나씩 있어야 하며 별도 선으로 갈라진 칸은 보류한다.
3. 표 마지막 문자 바로 다음 ID에서 여백 번호가 시작하고 전체 번호가 같은 쪽에서 순서대로 인쇄돼야 한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 윗부분 표 | 원문과 네 열의 이중선 및 다음 번호까지 일치 | 참 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 02 겹침 | 다른 표·이미지, 빈 칸, 문자가 다른 칸, 표 위 본문, 여백 번호 누락 | 거짓 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
