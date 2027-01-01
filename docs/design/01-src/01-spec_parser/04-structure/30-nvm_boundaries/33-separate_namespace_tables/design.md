# spec_parser.structure.nvm_boundaries.separate_namespace_tables 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.structure.nvm_boundaries.separate_namespace_tables`이고 구현 위치는 [../../../../../../../src/spec_parser/structure/nvm_boundaries.py](../../../../../../../src/spec_parser/structure/nvm_boundaries.py)이다.
- 여러 쪽의 이름공간 정보 표가 끝나고 새 정렬·세분도 표가 시작한 경계를 구분한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)에서 쪽 번호·크기, 추출 상태와 표제의 원래 줄 계약을 따른다.
- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md)에서 표 요소와 직접 원문 근거·표제·소속 계약을 따른다.
- [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md)에서 머리행 및 표 칸의 순서 계약을 따른다.
- [../29-_namespace_face/design.md](../29-_namespace_face/design.md)에서 이름공간 표 끝 또는 정렬 표 첫머리에서 별도 공백과 두 줄짜리 머리의 원래 위치를 대조 계약을 따른다.
- [../30-_namespace_end/design.md](../30-_namespace_end/design.md)에서 마지막 이름공간 정보에서 LBA 형식과 공급업체 바이트 및 필수 여부 주석이 완결되었는지 확인 계약을 따른다.
- [../31-_alignment_values/design.md](../31-_alignment_values/design.md)에서 지원 필드와 최적 쓰기 성능 값 네 가지의 조합 및 마지막 절 인용을 확인 계약을 따른다.
- [../32-_namespace_history/design.md](../32-_namespace_history/design.md)에서 쪽마다 읽은 표의 원래 순서와 병합본에 보존된 제목·머리 및 끝 행을 대조 계약을 따른다.

## 사용 조건과 보장

호출자는 NVM Command 전체 범위에서 같은 절의 원래 표들과 열 배치가 다른 두 이웃 표를 넘긴다. 추출 실패나 격자·표제 혼동이 없어야 한다. 계약을 지킨 입력의 판정 근거가 부족하면 보류한다. 입력 계약 위반 등에 따른 예기치 않은 오류는 전파한다.

## 호출 정의

```python
def separate_namespace_tables(left: Element, right: Element, before: LayoutPage, after: LayoutPage, version: str, parts: dict[str, Element]) -> bool:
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
| `parts` | `dict[str, Element]` | 위치 또는 이름 | 해당 절에서 쪽을 병합하기 전 확정된 네 열의 표 ID와 원래 요소 |

## 반환값

반환 타입은 `bool`이다. 전체 병합 이력과 실제 끝 표 및 뒤의 정렬 표를 모두 대조한 경우에만 참이다.

## 상태·외부 변화

입력과 문자·표시·위치·근거를 수정하지 않는다. 외부 자료를 열지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | 쪽 번호·크기, 추출 상태와 표제의 원래 줄 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md) | 표 요소와 직접 원문 근거·표제·소속 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md) | 머리행 및 표 칸의 순서 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../29-_namespace_face/design.md](../29-_namespace_face/design.md) | 이름공간 표 끝 또는 정렬 표 첫머리에서 별도 공백과 두 줄짜리 머리의 원래 위치를 대조 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../30-_namespace_end/design.md](../30-_namespace_end/design.md) | 마지막 이름공간 정보에서 LBA 형식과 공급업체 바이트 및 필수 여부 주석이 완결되었는지 확인 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../31-_alignment_values/design.md](../31-_alignment_values/design.md) | 지원 필드와 최적 쓰기 성능 값 네 가지의 조합 및 마지막 절 인용을 확인 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../32-_namespace_history/design.md](../32-_namespace_history/design.md) | 쪽마다 읽은 표의 원래 순서와 병합본에 보존된 제목·머리 및 끝 행을 대조 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 판본은 1.1·1.2·1.3이다. 두 쪽과 번호는 연속이고 같은 절의 다른 표다. 앞은 `Identify – Identify Namespace Data Structure, NVM Command Set`이며 1.1·1.2는 114번, 1.3은 123번이다. 뒷 표는 115 또는 124번의 `Namespace Alignment and Granularity Attributes`다. 앞은 두 칸, 뒤는 한 칸의 끝 공백을 갖는 실제 표제다.
2. 앞 표의 원래 각 부분을 병합 순서로 확인한다. 마지막 원본 표와 뒤 표의 제목, 격자와 첫 머리, 전체 쪽 안의 인쇄 문자와 칸을 대조한다. 같은 표가 이어지는 경우나 마지막 주석이 없는 경우는 포함하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 인접 절 | 세 판의 전체 연결과 마지막·다음 원본 | 참 | 마지막 경계의 원래 두 표만 새 확인 대상으로 하며 이전 연결은 유지한다. |
| 02 다른 근거 | 다른 판·절·연결 순서 또는 다른 번호 | 거짓 | 페이지·표제 번호 및 원표나 병합 기록 중 하나가 맞지 않는 경우를 대조한다. |
