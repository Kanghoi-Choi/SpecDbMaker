# spec_parser.types.ReviewConfig 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 자료형(dataclass)
- 이름: `spec_parser.types.ReviewConfig`
- 구현 위치: [../../../../../../src/spec_parser/types.py](../../../../../../src/spec_parser/types.py)
- 용도: 호출자가 지정한 AI 검수 설정
- Python 버전: 3.12. 가상환경을 사용한다.

## 참조 계약

- [../design.md](../design.md): 공통 직렬화·해시·불변 값 취급.
- [../01-jsonvalue/design.md](../01-jsonvalue/design.md): `spec_parser.types.JsonValue` 값 계약.

## 사용 조건과 보장

- 사용 전 조건: 아래 선언과 필드·값 제약을 만족하는 값을 제공한다. 정수 자리에 bool을 허용하지 않는다.
- 정상 완료 시 보장: 선언한 값과 순서를 보존한다. 생성 자체가 의미 검증 완료를 뜻하지 않는다.
- 실패 시 보장: 외부 파일·API를 변경하지 않는다. 호출 계약 위반은 생성·사용 담당 동작의 오류로 처리한다.
- 사용자 책임: 생성·복원·사용 경계에서 제약을 확인하고 내부 가변 값도 불변으로 취급한다.

## 선언·생성 설정

```python
@dataclass(frozen=True, slots=True)
class ReviewConfig:
    provider: str
    endpoint: str
    model: str
    api_key_env: str
    timeout_seconds: float
    max_request_bytes: int
    max_output_tokens: int
    max_calls: int
    parameters: dict[str, JsonValue]
    auto_resolve: bool = False
    extended_checks: bool = False
    linked_checks: bool = False
    unit_scope: tuple[tuple[str, str], ...] | None = None
```

- 생성자는 Python 3.12 dataclass가 만든다. 선언 순서의 필드를 위치 또는 이름으로 제공한다. 마지막 네 필드만 선언 시의 불변 기본값을 사용하며 default_factory는 없다.
- 생성 기능: init=True, repr=True, eq=True, order=False, unsafe_hash=False. 모든 필드는 init·repr·compare에 참여하고 hash는 compare를 따른다.
- 변경·저장 방식: frozen=True, slots=True, weakref_slot=False. 직접 작성 메서드·상속 필드는 없다.
- 호출·패턴 대응: kw_only=False, match_args=True. 선언 순서가 __match_args__ 순서다.
- 자동 생성 메서드는 이 설정 계약으로 다루며 별도의 직접 작성 메서드로 등록하지 않는다.

## 필드

| 필드 | 타입 | 의미·허용값 | 제공·접근 |
| --- | --- | --- | --- |
| `provider` | `str` | strip 후 비어 있지 않은 제공자 식별자; 허용 목록 제한 없음 | 필수; 위치 또는 이름 인자; 생성 후 읽기 |
| `endpoint` | `str` | host가 있고 userinfo·fragment가 없는 HTTPS 완전 URL | 필수; 위치 또는 이름 인자; 생성 후 읽기 |
| `model` | `str` | strip 후 비어 있지 않은 이미지 지원 모델 ID | 필수; 위치 또는 이름 인자; 생성 후 읽기 |
| `api_key_env` | `str` | 비밀키를 읽을 비어 있지 않은 환경변수 이름 | 필수; 위치 또는 이름 인자; 생성 후 읽기 |
| `timeout_seconds` | `float` | bool이 아닌 유한 양수; 프로세스 시작·대기 전체 제한 | 필수; 위치 또는 이름 인자; 생성 후 읽기 |
| `max_request_bytes` | `int` | bool이 아닌 양수; 직렬화 요청 상한 | 필수; 위치 또는 이름 인자; 생성 후 읽기 |
| `max_output_tokens` | `int` | bool이 아닌 양수; 응답 토큰 상한 | 필수; 위치 또는 이름 인자; 생성 후 읽기 |
| `max_calls` | `int` | bool이 아닌 양수; 이번 호출의 요청 횟수 상한 | 필수; 위치 또는 이름 인자; 생성 후 읽기 |
| `parameters` | `dict[str, JsonValue]` | 유한 JSON 모델 옵션 | 필수; 위치 또는 이름 인자; 생성 후 읽기 |
| `auto_resolve` | `bool` | 확인한 일치에 따라 자동 해소를 사용하는 지침 3·4·5 선택 | 위치 또는 이름 인자, 생략 시 False |
| `extended_checks` | `bool` | 유형·단 순서·두 쪽의 경계도 함께 확인하는 지침 4·5 선택 | 위치 또는 이름 인자, 생략 시 False |
| `linked_checks` | `bool` | 같은 쪽의 연결 문구도 전부 읽을 수 있는 경계를 추가하는 지침 5 선택 | 위치 또는 이름 인자, 생략 시 False |
| `unit_scope` | `tuple[tuple[str, str], ...] \| None` | 이번 검수의 단위 ID와 선택 지문 쌍을 하나 이상 담는다. None은 전체다. | 위치 또는 이름 인자, 생략 시 None |

각 필드는 인스턴스에 저장한다. 전달한 참조를 복사하지 않는다. 마지막 네 필드 중 일부를 생략하면 위 기본값을 사용한다. 생성 기능 참여는 선언·생성 설정에 따른다.

## 필드 간 제약

세 지침 선택 값이 모두 False이면 지침 2, auto_resolve만 True이면 지침 3, auto_resolve와 extended_checks만 True이면 지침 4, 셋 모두 True이면 지침 5를 사용한다. extended_checks는 auto_resolve가, linked_checks는 extended_checks가 참일 때만 켤 수 있다. 세 값은 정수나 문자열을 거부하며 인증 정보와 모델 옵션에는 포함하지 않는다.

unit_scope를 사용하면 각 단위 ID가 현재 판본에 한 번만 있어야 하며 지문은 현재 정책·단위·원문 대조 근거로 계산한 소문자 16진수 64자다. 지정한 단위만 전송할 수 있다. 선택 목록은 실행 조건으로만 사용하며 성공 재사용을 결정하는 검수 정책이나 원문 대조 요청에 추가하지 않는다. 선택은 필수 검수와 최종 승인 조건을 바꾸지 않는다.

parameters는 model/messages/stream/max_tokens/max_completion_tokens를 덮어쓰지 않으며 n은 지정 시 1만 허용한다. 비밀키는 api_key_env가 지정한 환경변수에서 읽는다. 제공자·모델·요청 주소 또는 매개변수의 중첩 문자열과 키에 비밀키 값이 들어 있으면 검수 전에 거부한다. 정책·오류·기록에도 비밀키를 저장하지 않는다. 실제 모델 지원은 호출자의 전제이며 제공자 이름만으로 호환성을 보장하지 않는다.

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
| `types.py`: [../design.md](../design.md) | 공통 자료형·예외 선언 및 직렬화 계산 계약 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |

구현 착수를 위해 사용 대상 전체의 구현 완료를 기다리지 않는다. 계약·선언으로 독립 구현하고 실제 연결 검증 시 필요한 구현만 준비한다. 문서 번호는 착수·호출 순서가 아니다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| ReviewConfig-01 정의·필드 | 선언 순서와 유효한 대표 값 | 정확한 타입·필드·값 보존 | 선언과 생성값을 대조한다. |
| ReviewConfig-02 생성·변경 규칙 | 기존 값과 일부 필드가 다른 후보 | 원래 값 불변·새 값의 차이만 반영 | 처리 전후 필드·정규 표현을 비교한다. |
| ReviewConfig-03 값 제약·외부 형식 | 필수 값 누락·잘못된 값·추가 키 또는 비유한수 | 사용·복원 담당 함수가 계약 오류로 거부 | 생성자의 자동 검증으로 오인하지 않고 담당 함수 경계에서 실패를 주입한다. |
