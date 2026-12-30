# spec_parser.review.protocol.check_request 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.review.protocol.check_request`이고 구현 위치는 [../../../../../../../src/spec_parser/review/protocol.py](../../../../../../../src/spec_parser/review/protocol.py)이다.
- 지침 3에서 한 번에 보낼 확인 목록과 그 범위의 지문을 만든다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/34-unit/design.md](../../../01-types/34-unit/design.md)에서 현재 단위 ID와 원문 내용 계약을 따른다.
- [../../19-targets/01-checktarget/design.md](../../19-targets/01-checktarget/design.md)에서 항목별 위치와 판독 기준 계약을 따른다.
- [../../../01-types/design.md](../../../01-types/design.md)에서 정규 JSON 해시 계약을 따른다.

## 사용 조건과 보장

- 사용 전 검증한 단위와 같은 정책의 지문, 단위 안에서 검사할 현재 대상과 근거를 준비한다.
- check_set과 checks를 갖는 새 객체다. 대상이 없어도 빈 배열과 현재 지문을 만든다.
- 형식·참조 불일치는 ValueError 또는 해당 키·타입 예외를 전달한다. 검증을 마치지 않은 응답을 일부만 채택하지 않는다.
- 호출자는 전송 시 인증 값의 노출을 확인하고, 평가 때에는 현재 범위로 요청을 재구성해 저장된 응답과 대조한다. 검수 성공만으로 지적을 닫지 않는다.

## 호출 정의

```python
def check_request(
    unit: Unit,
    policy_hash: str,
    targets: tuple[CheckTarget, ...],
    bindings: dict[str, str],
) -> dict[str, JsonValue]:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `unit` | `Unit` | 위치 또는 이름 | 검수 단위와 전체 페이지·요소 자료 |
| `policy_hash` | `str` | 위치 또는 이름 | 현재 검수 정책 해시 |
| `targets` | `tuple[CheckTarget, ...]` | 위치 또는 이름 | 해당 단위에 지정한 확인 대상 목록 |
| `bindings` | `dict[str, str]` | 위치 또는 이름 | 지적별 현재 영향 범위 지문 |

## 반환값

반환 타입은 `dict[str, JsonValue]`이다. check_set과 checks를 갖는 새 객체다. 대상이 없어도 빈 배열과 현재 지문을 만든다.

## 상태·외부 변화

전달받은 단위와 응답을 읽고 지역 값만 만든다. 네트워크·저장소·기존 기록을 변경하지 않는다.

## 외부 형식

기존 단위 객체 최상위에 이 반환값의 두 필드를 추가한다. 단위 자체와 내용 해시는 바꾸지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/34-unit/design.md](../../../01-types/34-unit/design.md) | 현재 단위 ID와 원문 내용 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../19-targets/01-checktarget/design.md](../../19-targets/01-checktarget/design.md) | 항목별 위치와 판독 기준 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/design.md](../../../01-types/design.md) | 정규 JSON 해시 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 각 대상의 원래 지적 순서대로 현재 영향 지문을 읽는다. 대상 전체를 필드명 그대로 변환한 값과 해당 지문 배열을 한 쌍으로 묶어 목록에 추가한다.
2. 정규 JSON을 쓰며 [3, 정책 해시, 단위 ID, 단위 내용 지문, 목록] 배열의 SHA-256 소문자 16진 문자열을 check_set으로 한다.
3. 전송 목록은 대상마다 1부터 세는 index, code, element_ids, locations만 갖는다. 위치는 page, bbox 객체다. 별도 정답과 사람의 의견은 추가로 보내지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 근거 변경 | 단위는 그대로이고 다른 영향 단위가 변경 | 다른 check_set | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 02 빈 단위 | 대상 없음 | 빈 목록도 범위에 결합 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
