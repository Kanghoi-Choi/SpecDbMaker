# spec_parser.review.triage._EvidenceIndex 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 자료형(dataclass)
- 이름: `spec_parser.review.triage._EvidenceIndex`
- 구현 위치: [../../../../../../../src/spec_parser/review/triage.py](../../../../../../../src/spec_parser/review/triage.py)
- 용도: 원문 위치와 글자별 소유 대상 및 표 셀의 조회 자료

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 가시 페이지 위치의 네 좌표
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 출력과 연결하는 원문 조각
- [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md)의 `TableContent` 표의 의미 구조

## 사용 조건과 보장

- 사용 전 조건: 한 문서의 고유한 섹션·요소 ID와 그 원문 근거를 사용한다.
- 정상 완료 시 보장: 중복되는 위치와 글자의 모든 소유자 후보를 구분한다.
- 실패 시 보장: 필수 필드 누락은 TypeError로 전달하고 입력을 바꾸지 않는다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 선언·생성 설정

```python
@dataclass(frozen=True, slots=True)
class _EvidenceIndex:
    pages: dict[str, set[int]]
    boxes: dict[tuple[int, Box], set[str]]
    characters: dict[tuple[int, str], set[str]]
    cells: set[tuple[str, int, int]]
```

- 상속 필드·직접 작성 메서드·기본값·기본 생성 함수가 없다. dataclass가 선언한 필드 순서로 생성자를 만든다. 모든 필드는 위치 또는 이름 인자이며 생략할 수 없다.
- init=True, repr=True, eq=True, order=False, unsafe_hash=False, frozen=True, slots=True, weakref_slot=False, kw_only=False, match_args=True를 적용한다.
- 모든 필드는 인스턴스에 저장하고 init·repr·compare 및 선언 순서의 __match_args__에 참여한다. hash 참여 여부는 compare를 따른다. 자동 생성 메서드의 동작은 이 설정을 따른다.

## 필드

| 필드 | 타입 | 의미·허용값 | 제공·접근 |
| --- | --- | --- | --- |
| `pages` | `dict[str, set[int]]` | 섹션·요소별 원문 쪽 번호 집합 | 필수 인자, 생성 후 읽기 |
| `boxes` | `dict[tuple[int, Box], set[str]]` | 쪽과 원문 사각형별 소유자 전체 | 필수 인자, 생성 후 읽기 |
| `characters` | `dict[tuple[int, str], set[str]]` | 쪽과 검토할 글자 ID별 소유자 전체 | 필수 인자, 생성 후 읽기 |
| `cells` | `set[tuple[str, int, int]]` | 현재 표 ID와 셀 시작 행·열의 조합 | 필수 인자, 생성 후 읽기 |

## 필드 간 제약

각 소유자는 pages의 키다. 같은 소유자가 같은 위치를 여러 번 사용해도 한 번만 기록한다. 섹션은 anchor, 요소는 캡션을 포함한 원문 조각 및 표 셀의 조각을 사용한다. 글자 색인은 필요한 두 코드의 글자만 담는다. 셀 시작 행·열은 0부터 센다.

## 생성·변경 규칙

1. 생산자는 필드 제약을 직접 확인하고 생성한다. 생성자는 필드의 타입과 의미를 재검증하지 않고 전달된 값을 복사 없이 보관한다.
2. 저장한 값은 내부 가변 항목까지 읽기로만 사용한다. 값이 달라지면 새 인스턴스를 만든다.
3. 동등성은 같은 자료형의 필드 전체를 비교한다. 순서 비교와 내장 hash 사용을 전제로 하지 않는다.

## 외부 형식

지역 계산에만 사용한다. 스냅숏과 저장 묶음의 직렬화 대상에서 제외한다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 가시 페이지 위치의 네 좌표 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 출력과 연결하는 원문 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md) | `TableContent` 표의 의미 구조 | 계약 확정·선언 준비 | 구현 착수 전 |

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _EvidenceIndex-01 공유 근거 | 두 소유자가 같은 쪽·좌표 사용 | 소유자 둘을 유지 | 집합을 직접 대조 |
| _EvidenceIndex-02 빈 입력 | 빈 사전 3개와 빈 집합 | 필드별 크기 0 | 생성값 비교 |
| _EvidenceIndex-03 생성 실패 | cells 인자를 생략 | TypeError | 예외와 나머지 필드의 원본 확인 |
