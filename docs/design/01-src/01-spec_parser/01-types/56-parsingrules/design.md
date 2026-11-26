# spec_parser.types.ParsingRules 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 자료형(dataclass)
- 이름: `spec_parser.types.ParsingRules`
- 구현 위치: [../../../../../../src/spec_parser/types.py](../../../../../../src/spec_parser/types.py)
- 용도: 규격별 파서가 공통 구조 처리에 전달하는 불변 판독 설정
- Python 버전: 3.12. 가상환경을 사용한다.

## 참조 계약

- [../design.md](../design.md): 불변 값·정규 JSON.

- [../../04-structure/06-parsers/design.md](../../04-structure/06-parsers/design.md): 계열별 고정 설정 값.

## 사용 조건과 보장

- 사용 전 조건: 아래 선언과 필드·값 제약을 만족하는 값을 제공한다. 정수 자리에 bool을 허용하지 않는다.
- 정상 완료 시 보장: 선언한 값과 순서를 보존한다. 생성 자체가 의미 검증 완료를 뜻하지 않는다.
- 실패 시 보장: 외부 파일·API를 변경하지 않는다. 호출 계약 위반은 생성·사용 담당 동작의 오류로 처리한다.
- 사용자 책임: 생성·복원·사용 경계에서 제약을 확인하고 내부 가변 값도 불변으로 취급한다.

## 선언·생성 설정

```python
@dataclass(frozen=True, slots=True)
class ParsingRules:
    heading_pattern: str
    caption_pattern: str
    detect_margin_numbers: bool
    allow_unnumbered_caption: bool
```

- 생성자: Python 3.12 dataclass 자동 생성. 선언 순서의 필드를 위치 또는 이름으로 모두 제공한다. 기본값·default_factory는 없으며 None 허용도 생략 허용을 뜻하지 않는다.
- 생성 기능: init=True, repr=True, eq=True, order=False, unsafe_hash=False. 모든 필드는 init·repr·compare에 참여하고 hash는 compare를 따른다.
- 변경·저장 방식: frozen=True, slots=True, weakref_slot=False. 직접 작성 메서드·상속 필드는 없다.
- 호출·패턴 대응: kw_only=False, match_args=True. 선언 순서가 __match_args__ 순서다.
- 자동 생성 메서드는 이 설정 계약으로 다루며 별도의 직접 작성 메서드로 등록하지 않는다.

## 필드

| 필드 | 타입 | 의미·허용값 | 제공·접근 |
| --- | --- | --- | --- |
| `heading_pattern` | `str` | 본문 번호·제목 정규식; 그룹 1=번호, 2=제목 | 필수; 위치 또는 이름; 생성 후 읽기 |
| `caption_pattern` | `str` | 번호 캡션 정규식; 기존 네 그룹 | 필수; 위치 또는 이름; 생성 후 읽기 |
| `detect_margin_numbers` | `bool` | SPDM 여백 연속 번호 분리 활성화 | 필수; 위치 또는 이름; 생성 후 읽기 |
| `allow_unnumbered_caption` | `bool` | 굵은 번호 없는 캡션 후보 허용 | 필수; 위치 또는 이름; 생성 후 읽기 |

## 필드 간 제약

설정 값은 structure.parsers의 규격 계열별 기본 상수와 버전별 RULE_OVERRIDES에서 정하고, PROFILE_BY_SPEC으로 선택한다. 정규식은 re.compile로 유효하고 그룹 수는 heading=2, caption=4여야 한다. 외부 입력으로 임의 변경하지 않는다. 공통 회전 문자 처리는 모든 설정에 항상 적용한다.

## 생성·변경 규칙

1. 호출자는 선언된 필드와 제약을 만족하는 값을 준비한다. 생성자는 타입·값의 의미를 자동 검사하지 않는다.
2. 파싱·수정·읽기 담당 함수가 자신의 오류 계약과 순서로 검사하고 값을 확정한다. 실패 후보는 외부에 게시하지 않는다.
3. 생성 후 내부 리스트·사전까지 불변으로 취급한다. 수정은 새 값·깊은 복사 또는 dataclasses.replace로 새 객체를 만든다. frozen 속성의 직접 재대입은 허용하지 않는다.
4. 동일 자료형의 모든 필드로 동등성을 비교한다. 순서 비교·Python hash의 성공은 보장하지 않는다. dict 필드 등이 있으면 자동 해시가 TypeError일 수 있으므로 식별에는 공통 H를 사용한다.

## 외부 형식

처리 중 전달하는 불변 값이다. 공통 정규 JSON 계산을 적용할 수 있지만 Snapshot·Envelope에 이 객체 자체를 추가하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../design.md](../design.md) | 불변 값·정규 JSON | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../04-structure/06-parsers/design.md](../../04-structure/06-parsers/design.md) | 계열별 고정 설정 값 | 계약 확정·선언 준비 | 구현 착수 전 |

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| ParsingRules-01 정의·필드 | 선언 순서와 유효한 대표 값 | 정확한 타입·필드·값 보존 | 선언과 생성값을 대조한다. |
| ParsingRules-02 생성·변경 규칙 | 기존 값과 일부 필드가 다른 후보 | 원래 값 불변·새 값의 차이만 반영 | 처리 전후 필드·정규 표현을 비교한다. |
| ParsingRules-03 값 제약·외부 형식 | 필수 값 누락·잘못된 값·추가 키 또는 비유한수 | 사용·복원 담당 함수가 계약 오류로 거부 | 생성자의 자동 검증으로 오인하지 않고 담당 함수 경계에서 실패를 주입한다. |
