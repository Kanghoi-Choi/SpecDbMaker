# spec_parser.types.Section 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 자료형(dataclass)
- 이름: `spec_parser.types.Section`
- 구현 위치: [../../../../../../src/spec_parser/types.py](../../../../../../src/spec_parser/types.py)
- 용도: 문서 섹션과 전체 경로
- Python 버전: 3.12. 가상환경을 사용한다.

## 참조 계약

- [../design.md](../design.md): 공통 직렬화·해시·불변 값 취급.
- [../01-jsonvalue/design.md](../01-jsonvalue/design.md): `spec_parser.types.JsonValue` 값 계약.
- [../16-fragment/design.md](../16-fragment/design.md): `spec_parser.types.Fragment` 값 계약.

## 사용 조건과 보장

- 사용 전 조건: 아래 선언과 필드·값 제약을 만족하는 값을 제공한다. 정수 자리에 bool을 허용하지 않는다.
- 정상 완료 시 보장: 선언한 값과 순서를 보존한다. 생성 자체가 의미 검증 완료를 뜻하지 않는다.
- 실패 시 보장: 외부 파일·API를 변경하지 않는다. 호출 계약 위반은 생성·사용 담당 동작의 오류로 처리한다.
- 사용자 책임: 생성·복원·사용 경계에서 제약을 확인하고 내부 가변 값도 불변으로 취급한다.

## 선언·생성 설정

```python
@dataclass(frozen=True, slots=True)
class Section:
    id: str
    number: str
    title: str
    parent_id: str | None
    path: tuple[str, ...]
    anchor: Fragment
    support: tuple[dict[str, JsonValue], ...]
    scope: Literal["target", "auxiliary", "ancestor"]
    uncertain: bool
```

- 생성자: Python 3.12 dataclass 자동 생성. 선언 순서의 필드를 위치 또는 이름으로 모두 제공한다. 기본값·default_factory는 없으며 None 허용도 생략 허용을 뜻하지 않는다.
- 생성 기능: init=True, repr=True, eq=True, order=False, unsafe_hash=False. 모든 필드는 init·repr·compare에 참여하고 hash는 compare를 따른다.
- 변경·저장 방식: frozen=True, slots=True, weakref_slot=False. 직접 작성 메서드·상속 필드는 없다.
- 호출·패턴 대응: kw_only=False, match_args=True. 선언 순서가 __match_args__ 순서다.
- 자동 생성 메서드는 이 설정 계약으로 다루며 별도의 직접 작성 메서드로 등록하지 않는다.

## 필드

| 필드 | 타입 | 의미·허용값 | 제공·접근 |
| --- | --- | --- | --- |
| `id` | `str` | 섹션 식별자 | 필수; 위치 또는 이름 인자; 생성 후 읽기 |
| `number` | `str` | 원문 섹션 번호 | 필수; 위치 또는 이름 인자; 생성 후 읽기 |
| `title` | `str` | 원문 제목 | 필수; 위치 또는 이름 인자; 생성 후 읽기 |
| `parent_id` | `str \| None` | 실제 직속 상위 ID | 필수; 위치 또는 이름 인자; 생성 후 읽기 |
| `path` | `tuple[str, ...]` | 루트부터 자신까지 ID | 필수; 위치 또는 이름 인자; 생성 후 읽기 |
| `anchor` | `Fragment` | 제목 원문 위치 | 필수; 위치 또는 이름 인자; 생성 후 읽기 |
| `support` | `tuple[dict[str, JsonValue], ...]` | 북마크·목차 대조 근거, 확인된 절 번호 이미지 위치 | 필수; 위치 또는 이름 인자; 생성 후 읽기 |
| `scope` | `Literal["target", "auxiliary", "ancestor"]` | 범위 역할 | 필수; 위치 또는 이름 인자; 생성 후 읽기 |
| `uncertain` | `bool` | 번호·소속 미확정 여부 | 필수; 위치 또는 이름 인자; 생성 후 읽기 |

모든 행은 인스턴스에 저장하는 필드다. 초기값은 호출자가 제공한 값이며 별도 값 생성·복사·객체 간 공유 기본값은 없다. 생성 기능 참여는 선언·생성 설정에 따른다. 고정값 필드도 필수 인자로 전달하고 사용 경계에서 값을 검사한다.

## 필드 간 제약

부모 경로 뒤에 자신의 ID를 붙인다. 존재하지 않는 부모를 만들지 않으며 부모 누락·중복·역순은 uncertain과 지적을 남긴다. 상세 식별자·범위 판정은 compose_document, 무결성 검사는 check_document가 담당한다.

절 번호가 이미지인 근거를 보존할 때는 기존 support 뒤에 source가 `number_image`인 객체 한 개를 붙인다. page는 anchor와 같은 쪽 번호, image_id는 원문 이미지 ID, bbox는 원문 이미지의 왼쪽·위쪽·오른쪽·아래쪽 좌표 순서인 JSON 배열이다. 제목 원문 문자열·문자 ID와 anchor 영역은 인쇄 문자 기준을 유지한다. 이 객체는 글자나 판독한 숫자를 추가하지 않는다.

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
| `spec_parser.types.JsonValue`: [../01-jsonvalue/design.md](../01-jsonvalue/design.md) | JSON으로 표현할 수 있는 재귀 값 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.Fragment`: [../16-fragment/design.md](../16-fragment/design.md) | 출력과 연결하는 원문 조각 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `types.py`: [../design.md](../design.md) | 공통 자료형·예외 선언 및 직렬화 계산 계약 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |

구현 착수를 위해 사용 대상 전체의 구현 완료를 기다리지 않는다. 계약·선언으로 독립 구현하고 실제 연결 검증 시 필요한 구현만 준비한다. 문서 번호는 착수·호출 순서가 아니다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| Section-01 정의·필드 | 선언 순서와 유효한 대표 값 | 정확한 타입·필드·값 보존 | 선언과 생성값을 대조한다. |
| Section-02 생성·변경 규칙 | 기존 값과 일부 필드가 다른 후보 | 원래 값 불변·새 값의 차이만 반영 | 처리 전후 필드·정규 표현을 비교한다. |
| Section-03 값 제약·외부 형식 | 필수 값 누락·잘못된 값·추가 키 또는 비유한수 | 사용·복원 담당 함수가 계약 오류로 거부 | 생성자의 자동 검증으로 오인하지 않고 담당 함수 경계에서 실패를 주입한다. |
