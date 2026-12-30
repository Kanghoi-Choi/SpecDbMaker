# spec_parser.structure.spdm_tables.reference_turn 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.structure.spdm_tables.reference_turn`이고 구현 위치는 [../../../../../../../src/spec_parser/structure/spdm_tables.py](../../../../../../../src/spec_parser/structure/spdm_tables.py)이다.
- 같은 절의 안내와 한 줄 표제를 다음 쪽 첫 표의 실제 인쇄 근거까지 대조한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md)에서 같은 절의 원문을 가진 요소 계약을 따른다.
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)에서 한 줄의 실제 원문과 위치 계약을 따른다.
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)에서 쪽의 선과 문자·여백 번호 계약을 따른다.
- [../22-reference_number/design.md](../22-reference_number/design.md)에서 확인할 표제와 번호 계약을 따른다.
- [../23-_reference_label/design.md](../23-_reference_label/design.md)에서 표제 한 줄과 원문 계약을 따른다.
- [../24-_reference_intro/design.md](../24-_reference_intro/design.md)에서 안내 문단과 여백 번호 계약을 따른다.
- [../25-_reference_grid/design.md](../25-_reference_grid/design.md)에서 실제 격자와 표의 글자 계약을 따른다.
- [../06-_fields/design.md](../06-_fields/design.md)에서 판독된 모든 필드 계약을 따른다.
- [../26-_reference_measurement/design.md](../26-_reference_measurement/design.md)에서 측정 표제와 고정된 필드 계약을 따른다.
- [../27-_reference_message/design.md](../27-_reference_message/design.md)에서 메시지별 안내와 행 계약을 따른다.

## 사용 조건과 보장

- 사용 전 같은 배치에서 생성한 SPDM의 표제와 원문, 표와 문단을 사용한다.
- 원문 배치와 안내, 실제 행이 유일한 한 표를 가리키면 참이다.
- 조건이 어긋나면 번호를 얻지 못하거나 거짓을 돌려준다. 원문이나 기존 연결을 바꾸지 않는다.
- 호출자는 표제 번호의 유일성, 주변 요소와의 관계와 추출 실패를 확인한 뒤 연결한다.

## 호출 정의

```python
def reference_turn(
    intro: Element, label: Element, target: Element, line: Line, first: LayoutPage, last: LayoutPage,
) -> bool:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `intro` | `Element` | 위치 또는 이름 | 표제 직전에 같은 절에 인쇄된 한 안내 문단 |
| `label` | `Element` | 위치 또는 이름 | 표제 한 줄을 모두 가진 독립 문단 |
| `target` | `Element` | 위치 또는 이름 | 다음 쪽 첫 표 |
| `line` | `Line` | 위치 또는 이름 | 미연결 상태로 남은 한 줄의 표제 |
| `first` | `LayoutPage` | 위치 또는 이름 | 안내문과 표제가 있는 쪽 |
| `last` | `LayoutPage` | 위치 또는 이름 | 표가 있는 다음 쪽 |

## 반환값

반환 타입은 `bool`이다. 원문 배치와 안내, 실제 행이 유일한 한 표를 가리키면 참이다.

## 상태·외부 변화

입력을 바꾸지 않으며 파일이나 네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md) | 같은 절의 원문을 가진 요소 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | 한 줄의 실제 원문과 위치 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | 쪽의 선과 문자·여백 번호 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../22-reference_number/design.md](../22-reference_number/design.md) | 확인할 표제와 번호 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../23-_reference_label/design.md](../23-_reference_label/design.md) | 표제 한 줄과 원문 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../24-_reference_intro/design.md](../24-_reference_intro/design.md) | 안내 문단과 여백 번호 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../25-_reference_grid/design.md](../25-_reference_grid/design.md) | 실제 격자와 표의 글자 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../06-_fields/design.md](../06-_fields/design.md) | 판독된 모든 필드 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../26-_reference_measurement/design.md](../26-_reference_measurement/design.md) | 측정 표제와 고정된 필드 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../27-_reference_message/design.md](../27-_reference_message/design.md) | 메시지별 안내와 행 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 612×792포인트로 연속한 두 정상 쪽, 인쇄 쪽 번호, 확정된 같은 절과 직접 소유, 관계·병합·추가 표제가 없는 두 문단과 한 표를 확인한다.
2. 안내·표제와 세 여백 번호의 실제 순서를 확인한다. 인쇄된 문자, 본문과 머리글, 원문 칸의 형식과 순서를 확인하고 제목이 가리키는 항목별 값을 대조한다.
3. 참이어도 직접 연결하거나 지적을 지우지 않는다. 호출자가 미연결 표제와 참조의 유일성을 확인하고 대상 표의 인용을 갱신한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 정상 | 안내·표제·인쇄 경계와 실제 행이 모두 맞는 인접 쪽 | 참 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 02 다른 대상 | 소속 불명, 다른 절, 병합과 참조, 맞지 않는 실제 행, 다른 판형 | 거짓 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
