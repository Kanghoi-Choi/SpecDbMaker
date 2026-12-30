# spec_parser.review.protocol._finding 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.review.protocol._finding`이고 구현 위치는 [../../../../../../../src/spec_parser/review/protocol.py](../../../../../../../src/spec_parser/review/protocol.py)이다.
- 위치와 본문을 검증하고 원래 검수 지적 식별 규칙을 적용한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/34-unit/design.md](../../../01-types/34-unit/design.md)에서 현재 단위의 위치와 범위 계약을 따른다.
- [../../../01-types/04-issue/design.md](../../../01-types/04-issue/design.md)에서 지적의 대상과 근거 계약을 따른다.
- [../03-_location/design.md](../03-_location/design.md)에서 대상과 근거 검사 계약을 따른다.
- [../../../01-types/design.md](../../../01-types/design.md)에서 정규화와 지적 해시 계약을 따른다.

## 사용 조건과 보장

- 사용 전 검증한 단위와 같은 정책의 지문, 단위 안에서 검사할 현재 대상과 근거를 준비한다.
- 정규화한 대상을 가진 AI_FINDING 하나다.
- 형식·참조 불일치는 ValueError 또는 해당 키·타입 예외를 전달한다. 검증을 마치지 않은 응답을 일부만 채택하지 않는다.
- 호출자는 전송 시 인증 값의 노출을 확인하고, 평가 때에는 현재 범위로 요청을 재구성해 저장된 응답과 대조한다. 검수 성공만으로 지적을 닫지 않는다.

## 호출 정의

```python
def _finding(
    unit: Unit,
    policy_hash: str,
    value: JsonValue,
    identifiers: set[str],
    pages: dict[int, dict[str, JsonValue]],
    secret: str | None,
) -> Issue:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `unit` | `Unit` | 위치 또는 이름 | 검수 단위와 전체 페이지·요소 자료 |
| `policy_hash` | `str` | 위치 또는 이름 | 현재 검수 정책 해시 |
| `value` | `JsonValue` | 위치 또는 이름 | 응답 지적 한 건 |
| `identifiers` | `set[str]` | 위치 또는 이름 | 해당 단위의 요소 및 절 ID |
| `pages` | `dict[int, dict[str, JsonValue]]` | 위치 또는 이름 | 쪽 번호별 해당 단위의 원래 쪽 자료 |
| `secret` | `str \| None` | 위치 또는 이름 | 통신 때 확인할 인증 값. 저장 기록 재검사에는 None |

## 반환값

반환 타입은 `Issue`이다. 정규화한 대상을 가진 AI_FINDING 하나다.

## 상태·외부 변화

전달받은 단위와 응답을 읽고 지역 값만 만든다. 네트워크·저장소·기존 기록을 변경하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/34-unit/design.md](../../../01-types/34-unit/design.md) | 현재 단위의 위치와 범위 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/04-issue/design.md](../../../01-types/04-issue/design.md) | 지적의 대상과 근거 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../03-_location/design.md](../03-_location/design.md) | 대상과 근거 검사 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/design.md](../../../01-types/design.md) | 정규화와 지적 해시 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 객체 키를 code, message, suggestion, targets, evidence로 제한한다. 앞 세 값은 인증 값을 포함하지 않는 문자열이고 code와 message는 공백 외의 내용이 필요하다.
2. 대상과 근거는 각각 비어 있지 않은 배열이어야 한다. 모든 위치를 확인하고 대상만 정규 JSON 바이트로 중복을 빼고 정렬한다.
3. 근거에는 unit_id, content_hash, policy_hash, category, suggestion, fragments를 보존한다. category에는 입력 code, fragments에는 입력 evidence를 쓴다. 원래 지적의 code, targets, evidence 세 키에 대한 정규 해시를 ID로 쓴다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 동일 | 여러 번 등장하는 같은 대상 | 한 번만 남김 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 02 형식 | 잘못된 키 또는 인증 값이 포함됨 | 거부 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
