# spec_parser.types.Assessment 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 자료형(dataclass)
- 이름: `spec_parser.types.Assessment`
- 구현 위치: [../../../../../../src/spec_parser/types.py](../../../../../../src/spec_parser/types.py)
- 용도: 현재 상태와 승인 근거 계산 결과
- Python 버전: 3.12. 가상환경을 사용한다.

## 참조 계약

- [../design.md](../design.md): 공통 직렬화·해시·불변 값 취급.
- [../03-documentstate/design.md](../03-documentstate/design.md): `spec_parser.types.DocumentState` 값 계약.
- [../34-unit/design.md](../34-unit/design.md): `spec_parser.types.Unit` 값 계약.

## 사용 조건과 보장

- 사용 전 조건: 아래 선언과 필드·값 제약을 만족하는 값을 제공한다. 정수 자리에 bool을 허용하지 않는다.
- 정상 완료 시 보장: 선언한 값과 순서를 보존한다. 생성 자체가 의미 검증 완료를 뜻하지 않는다.
- 실패 시 보장: 외부 파일·API를 변경하지 않는다. 호출 계약 위반은 생성·사용 담당 동작의 오류로 처리한다.
- 사용자 책임: 생성·복원·사용 경계에서 제약을 확인하고 내부 가변 값도 불변으로 취급한다.

## 선언·생성 설정

```python
@dataclass(frozen=True, slots=True)
class Assessment:
    state: DocumentState
    units: tuple[Unit, ...]
    open_issue_ids: tuple[str, ...]
    missing_unit_ids: tuple[str, ...]
    issue_bindings: dict[str, str]
    document_hash: str
    evidence_hash: str
    automatic_issue_ids: tuple[str, ...] = ()
```

- 생성자는 Python 3.12 dataclass가 만든다. 선언 순서의 필드를 위치 또는 이름으로 제공한다. 마지막 필드만 선언 시의 불변 기본값을 사용하며 default_factory는 없다.
- 생성 기능: init=True, repr=True, eq=True, order=False, unsafe_hash=False. 모든 필드는 init·repr·compare에 참여하고 hash는 compare를 따른다.
- 변경·저장 방식: frozen=True, slots=True, weakref_slot=False. 직접 작성 메서드·상속 필드는 없다.
- 호출·패턴 대응: kw_only=False, match_args=True. 선언 순서가 __match_args__ 순서다.
- 자동 생성 메서드는 이 설정 계약으로 다루며 별도의 직접 작성 메서드로 등록하지 않는다.

## 필드

| 필드 | 타입 | 의미·허용값 | 제공·접근 |
| --- | --- | --- | --- |
| `state` | `DocumentState` | 현재 검수·승인 상태 | 필수; 위치 또는 이름 인자; 생성 후 읽기 |
| `units` | `tuple[Unit, ...]` | 페이지순 후 병합 ID순 | 필수; 위치 또는 이름 인자; 생성 후 읽기 |
| `open_issue_ids` | `tuple[str, ...]` | 정렬한 열린 지적·실패 ID | 필수; 위치 또는 이름 인자; 생성 후 읽기 |
| `missing_unit_ids` | `tuple[str, ...]` | Unit 순서의 미검수 ID | 필수; 위치 또는 이름 인자; 생성 후 읽기 |
| `issue_bindings` | `dict[str, str]` | 각 지적과 현재 영향 범위 및 지침 3·4·5의 유효한 이의를 결합한 처리 지문 | 필수; 위치 또는 이름 인자; 생성 후 읽기 |
| `document_hash` | `str` | 지적을 제외한 문서 해시 | 필수; 위치 또는 이름 인자; 생성 후 읽기 |
| `evidence_hash` | `str` | 유효 검수·처리·열린 항목 근거 해시 | 필수; 위치 또는 이름 인자; 생성 후 읽기 |
| `automatic_issue_ids` | `tuple[str, ...]` | 검증한 원문 대조로 해소한 지적 ID의 오름차순 | 위치 또는 이름 인자, 생략 시 빈 튜플 |

각 필드는 인스턴스에 저장한다. 전달한 참조를 복사하지 않는다. 마지막 필드를 생략하면 위 기본값을 사용한다. 생성 기능 참여는 선언·생성 설정에 따른다.

## 필드 간 제약

자동 해소 ID는 중복 없이 issue_bindings에 포함된다. 현재 열린 지적 및 유효한 사람의 결정과 겹치지 않는다. 검수 지침 1·2 또는 미검수 정책에서는 빈 튜플이다. 현재 평가의 파생값으로 Snapshot에 별도로 기록하지 않는다.

빈 검수 단위는 INTEGRITY이며 승인 가능한 결과로 반환하지 않는다.

## 생성·변경 규칙

1. 호출자는 선언된 필드와 제약을 만족하는 값을 준비한다. 생성자는 타입·값의 의미를 자동 검사하지 않는다.
2. 파싱·수정·읽기 담당 함수가 자신의 오류 계약과 순서로 검사하고 값을 확정한다. 실패 후보는 외부에 게시하지 않는다.
3. 생성 후 내부 리스트·사전까지 불변으로 취급한다. 수정은 새 값·깊은 복사 또는 dataclasses.replace로 새 객체를 만든다. frozen 속성의 직접 재대입은 허용하지 않는다.
4. 동일 자료형의 모든 필드로 동등성을 비교한다. 순서 비교·Python hash의 성공은 보장하지 않는다. dict 필드 등이 있으면 자동 해시가 TypeError일 수 있으므로 식별에는 공통 H를 사용한다.

## 외부 형식

[../design.md](../design.md)의 정규 JSON·해시·복원 계약을 따른다. 튜플은 JSON 배열, None은 null이며 자료형 필드는 같은 이름의 객체 키가 된다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| `spec_parser.types.DocumentState`: [../03-documentstate/design.md](../03-documentstate/design.md) | 검수와 사람 승인에 따른 현재 상태 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.Unit`: [../34-unit/design.md](../34-unit/design.md) | 원문과 결과를 대조할 단위 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `types.py`: [../design.md](../design.md) | 공통 자료형·예외 선언 및 직렬화 계산 계약 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |

구현 착수를 위해 사용 대상 전체의 구현 완료를 기다리지 않는다. 계약·선언으로 독립 구현하고 실제 연결 검증 시 필요한 구현만 준비한다. 문서 번호는 착수·호출 순서가 아니다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| Assessment-01 정의·필드 | 선언 순서와 유효한 대표 값 | 정확한 타입·필드·값 보존 | 선언과 생성값을 대조한다. |
| Assessment-02 생성·변경 규칙 | 기존 값과 일부 필드가 다른 후보 | 원래 값 불변·새 값의 차이만 반영 | 처리 전후 필드·정규 표현을 비교한다. |
| Assessment-03 값 제약·외부 형식 | 필수 값 누락·잘못된 값·추가 키 또는 비유한수 | 사용·복원 담당 함수가 계약 오류로 거부 | 생성자의 자동 검증으로 오인하지 않고 담당 함수 경계에서 실패를 주입한다. |
