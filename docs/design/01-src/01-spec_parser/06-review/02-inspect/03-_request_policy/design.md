# spec_parser.review.inspect._request_policy 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.review.inspect._request_policy`이고 구현 위치는 [../../../../../../../src/spec_parser/review/inspect.py](../../../../../../../src/spec_parser/review/inspect.py)이다.
- 실제 검수와 로컬 전송 예측에 같은 설정·원문·정책 검사를 적용한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.
- 분해 검토에서 입력 검사와 환경 변수 조회의 오류 우선순위 및 정책 지문을 이전 실행과 동일하게 유지한다. 중첩 옵션은 별도 함수에서 검사한다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/32-reviewconfig/design.md](../../../01-types/32-reviewconfig/design.md)에서 검수 설정과 선택 가능한 조합 계약을 따른다.
- [../../../01-types/33-reviewpolicy/design.md](../../../01-types/33-reviewpolicy/design.md)에서 검수 정책의 필드 계약을 따른다.
- [../../../01-types/44-snapshot/design.md](../../../01-types/44-snapshot/design.md)에서 입력 기록 계약을 따른다.
- [../../../01-types/27-documentdata/design.md](../../../01-types/27-documentdata/design.md)에서 문서와 원본 지문 계약을 따른다.
- [../../../01-types/53-reviewerror/design.md](../../../01-types/53-reviewerror/design.md)에서 설정·입력 오류 계약을 따른다.
- [../02-_review_options/design.md](../02-_review_options/design.md)에서 모델 옵션의 유효성 계약을 따른다.
- [../../../01-types/design.md](../../../01-types/design.md)에서 정규 JSON과 해시 계약을 따른다.

## 사용 조건과 보장

- 사용 전 검수 실행이나 읽기 전용 예상 산출을 맡은 호출자가 현재 검수 입력을 준비한다.
- 선택한 검수 정책, 정규 JSON의 SHA-256 소문자 16진 지문, 전송 시에만 필요한 인증 값 또는 None을 반환한다.
- 유효하지 않은 설정·원문·인증은 ReviewError의 CONFIG, 잘못된 스냅숏이나 문서 자료형은 INTEGRITY로 구분한다. 예외에 실제 인증 값을 넣지 않는다.
- 호출자가 빈 값과 실패 사유를 구분한다. 정책과 본문은 현재 호출에만 사용하고 자료·인증 정보가 포함된 상태로 기록하거나 외부에 내보내지 않는다.

## 호출 정의

```python
def _request_policy(
    snapshot: Snapshot, source_bytes: bytes, config: ReviewConfig, *, authenticate: bool,
) -> tuple[ReviewPolicy, str, str | None]:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `snapshot` | `Snapshot` | 위치 또는 이름 | 선택한 세대의 검수 이력과 문서 |
| `source_bytes` | `bytes` | 위치 또는 이름 | 현재 문서에 대응하는 원본 PDF 바이트 |
| `config` | `ReviewConfig` | 위치 또는 이름 | 정책과 실행 한도의 입력 |
| `authenticate` | `bool` | 이름 전용 | 실제 전송 경로에서만 True. 미리보기는 반드시 False |

## 반환값

반환 타입은 `tuple[ReviewPolicy, str, str | None]`이다. 선택한 검수 정책, 정규 JSON의 SHA-256 소문자 16진 지문, 전송 시에만 필요한 인증 값 또는 None을 반환한다.

## 상태·외부 변화

원래 설정은 변경하지 않는다. 실제 전송 경로에서만 인증 환경 변수를 읽는다. 이 함수는 전송하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/32-reviewconfig/design.md](../../../01-types/32-reviewconfig/design.md) | 검수 설정과 선택 가능한 조합 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/33-reviewpolicy/design.md](../../../01-types/33-reviewpolicy/design.md) | 검수 정책의 필드 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/44-snapshot/design.md](../../../01-types/44-snapshot/design.md) | 입력 기록 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/27-documentdata/design.md](../../../01-types/27-documentdata/design.md) | 문서와 원본 지문 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/53-reviewerror/design.md](../../../01-types/53-reviewerror/design.md) | 설정·입력 오류 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../02-_review_options/design.md](../02-_review_options/design.md) | 모델 옵션의 유효성 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/design.md](../../../01-types/design.md) | 정규 JSON과 해시 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. HTTPS URL에 host가 있고 userinfo·fragment가 없어야 한다. provider·model·api_key_env는 공백 제거 후 비어 있지 않아야 한다. provider는 이름 목록으로 제한하지 않고 입력값 그대로 정책에 기록하며 요청 형식의 분기 조건으로 쓰지 않는다. timeout은 bool이 아닌 유한 양수, 세 max 값은 bool이 아닌 양의 정수다. parameters는 유한 JSON 객체이며 model/messages/stream/max_tokens/max_completion_tokens를 포함할 수 없다. n이 있다면 1만 허용한다. auto_resolve, extended_checks, linked_checks는 논리값이어야 한다. extended_checks는 auto_resolve가 참인 경우에만 참일 수 있다. linked_checks는 앞의 두 옵션이 모두 참인 경우에만 참일 수 있다.
2. authenticate가 참일 때만 지정한 환경 변수에서 인증 값을 읽고 비어 있지 않으며 개행이 없고 헤더로 사용할 수 있는지 검사한다. 이름·모델·주소와 재귀 모델 옵션에 이 값이 들어간 경우를 거부한다. 거짓이면 환경 변수를 읽지 않고 실제 인증의 유효성과 누출 여부도 추정하지 않는다.
3. 호출 설정에서 정책의 필드를 복사한다. 기본 2, 자동 해소 3, 추가 확인까지 선택하면 4, 연결 문구까지 선택하면 5다. 모델 옵션은 깊은 복사로 분리한다. 원문 바이트를 다시 해시하고 배율 2.0인 정책과 지문을 돌려준다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 동일 정책 | 인증 입력 외 동일한 두 경로 및 지침별 설정 | 정책과 지문이 같고 사전 확인은 인증 값이 없다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 02 누락 | 키 없음·빈 값, 사용자 정보가 붙은 주소, 원본 불일치, 정수로 지정한 논리값 | 실제 인증 입력만 미리보기에서 생략하고 다른 오류는 같이 거부한다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 03 기밀 | 키를 모델 옵션에 중첩하고 실제 검수를 시도 | 실제 호출 전에 CONFIG로 끝난다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
