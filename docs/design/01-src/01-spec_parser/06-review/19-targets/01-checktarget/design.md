# spec_parser.review.targets.CheckTarget 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 자료형(dataclass)이다.
- 이름은 `spec_parser.review.targets.CheckTarget`이고 구현 위치는 [../../../../../../../src/spec_parser/review/targets.py](../../../../../../../src/spec_parser/review/targets.py)이다.
- 한 검수 단위에서 함께 확인하는 원래 지적과 원문 위치·대조 기준을 담는다.
- Python 3.12의 dataclass 설정을 적용한다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)에서 물리 원문 영역 계약을 따른다.
- [../../../01-types/04-issue/design.md](../../../01-types/04-issue/design.md)에서 대상 ID와 코드 계약을 따른다.

## 사용 조건과 보장

- 사용 전 구조와 지적 기록 검사가 끝난 한 문서를 사용한다. 자유 JSON으로 보존한 후보 내부는 아직 신뢰하지 않는다.
- 한 검수 단위에서 함께 확인하는 원래 지적과 원문 위치·대조 기준을 담는다.
- 대응이 모호하거나 근거 자료의 구조가 맞지 않으면 해당 대상을 선별하지 않는다. 입력 문서와 검수 기록을 변경하지 않는다.
- 확인 대상은 해소 근거의 일부다. 검수 정책과 현재 성공 여부, 남은 충돌, 사람의 처리와 승인은 상태 계산에서 별도로 확인한다.

## 선언·생성 설정

```python
@dataclass(frozen=True, slots=True)
class CheckTarget:
    unit_id: str
    code: str
    issue_ids: tuple[str, ...]
    element_ids: tuple[str, ...]
    locations: tuple[tuple[int, Box], ...]
    expected: tuple[str, ...]
    method: str
```

직접 상속한 필드와 별도 메서드는 없다. `init=True, repr=True, eq=True, order=False, unsafe_hash=False`를 적용한다. `frozen=True, slots=True`로 대입을 막고 `weakref_slot=False, kw_only=False, match_args=True`로 선언 순서의 위치 인자와 패턴 대응을 허용한다.

## 필드

각 행은 필수 인스턴스 필드다. 자동 생성자에 위치 또는 이름으로 전달한다. 기본값과 팩터리가 없으며 전달받은 참조를 저장한다. 모든 필드가 생성자·동등 비교·표시·자동 해시 계산에 참여하고 정렬은 제공하지 않는다.

| 필드 | 타입 | 의미·제약 |
| --- | --- | --- |
| `unit_id` | `str` | 모든 대상이 함께 보이는 쪽·병합·경계 단위의 ID. 배정 전에는 필요한 단위의 이름이다. |
| `code` | `str` | 묶인 지적의 공통 코드 |
| `issue_ids` | `tuple[str, ...]` | 대조 순서의 원래 지적 ID. 중복 없이 한 개 이상 |
| `element_ids` | `tuple[str, ...]` | 이 단위에서 확인할 현재 요소 ID |
| `locations` | `tuple[tuple[int, Box], ...]` | 순서가 있는 물리 쪽 번호와 원문 영역 |
| `expected` | `tuple[str, ...]` | 일치 여부를 검사할 정규화된 판독값 |
| `method` | `str` | visual은 명시적 원문 대조, bit_ranges·byte_ranges·enum_values·byte_offsets는 본문 수열로 입증한 형식이다. 추가 확인은 math·footnote·columns·split_paragraph·split_list·split_table·split_mixed·linked_text로 구분한다. |

## 필드 간 제약

- 표 머리글은 ID 하나와 물리 쪽 순서의 지적·위치를 갖는다. expected에는 십진 머리행 수, 행·열순 칸별 원문을 넣는다.
- 추가 대조에는 지적 하나와 그 대상 순서대로 원래 위치를 담는다. 분류는 종류·실제 본문, 여러 단은 현재 읽기 순서의 줄, 경계는 분리 여부와 양쪽의 종류 및 판독할 값을 사용한다. 한 페이지는 page, 쪽 사이의 경계는 boundary에 해당 쪽 또는 시작 쪽 번호를 붙인다.
- 연결된 경계의 linked_text는 분리 여부와 양쪽 본문 뒤에 관련 문구의 관계·종류·본문을 세 값씩 더한다. 원래 두 요소 다음에 같은 쪽의 연결 요소를 쪽 순서대로 붙인다.
- unit_id에 전체 근거가 들어 있어야 한다. 호출자는 현재 단위 존재와 위치 포함 여부를 확인한다. 각 지적은 한 번만 배정한다.
- 판정이나 사용자 결정을 저장하지 않는다. 같은 지적이라도 근거가 바뀌면 다시 선별한다.

## 생성·변경 규칙

선언 순서로 할당한다. 생성자는 타입이나 필드 관계를 자동 검사하지 않는다. 이 자료를 만드는 함수가 제약을 보장한다. 같은 타입의 필드 전체로 비교하며, 내부 참조도 변경하지 않는다. 해시할 수 없는 필드가 있으면 객체를 키로 사용하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | 물리 원문 영역 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/04-issue/design.md](../../../01-types/04-issue/design.md) | 대상 ID와 코드 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 같은 표 | 두 물리 지적, 같은 병합 결과 | 두 ID와 위치가 원래 순서로 보존된다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 02 불변 | 만든 값에 재대입 | 변경이 거부된다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 03 두 쪽의 대조 | 연속한 쪽의 독립된 두 문단 | 확인 지적 하나와 두 현재 요소, 쪽별 원래 위치와 읽을 순서를 함께 보존한다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
