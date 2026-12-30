# spec_parser.review.protocol.current_response 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.review.protocol.current_response`이고 구현 위치는 [../../../../../../../src/spec_parser/review/protocol.py](../../../../../../../src/spec_parser/review/protocol.py)이다.
- 지침 3·4·5 성공 기록의 응답을 현재 단위·대상과 다시 대조한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/35-reviewrecord/design.md](../../../01-types/35-reviewrecord/design.md)에서 과거 성공 응답 계약을 따른다.
- [../../../01-types/53-reviewerror/design.md](../../../01-types/53-reviewerror/design.md)에서 형식 오류 변환 계약을 따른다.
- [../05-decode_findings/design.md](../05-decode_findings/design.md)에서 지적 복원 계약을 따른다.
- [../02-validate_checks/design.md](../02-validate_checks/design.md)에서 현재 응답 확인 계약을 따른다.

## 사용 조건과 보장

- 사용 전 검증한 단위와 같은 정책의 지문, 단위 안에서 검사할 현재 대상과 근거를 준비한다.
- 현재 요청과 내용이 같을 때만 참이다. 대상 지문만 달라졌으면 미검수로 돌려보낸다.
- 성공 기록이 응답과 모순되면 ReviewError의 INTEGRITY로 변환한다.
- 호출자는 전송 시 인증 값의 노출을 확인하고, 평가 때에는 현재 범위로 요청을 재구성해 저장된 응답과 대조한다. 검수 성공만으로 지적을 닫지 않는다.

## 호출 정의

```python
def current_response(
    record: ReviewRecord,
    unit: Unit,
    request: dict[str, JsonValue],
) -> bool:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `record` | `ReviewRecord` | 위치 또는 이름 | 단위·내용·정책 해시가 같은 마지막 성공 기록 |
| `unit` | `Unit` | 위치 또는 이름 | 검수 단위와 전체 페이지·요소 자료 |
| `request` | `dict[str, JsonValue]` | 위치 또는 이름 | 현재 단위와 근거로 만든 추가 요청 |

## 반환값

반환 타입은 `bool`이다. 현재 요청과 내용이 같을 때만 참이다. 대상 지문만 달라졌으면 미검수로 돌려보낸다.

## 상태·외부 변화

전달받은 단위와 응답을 읽고 지역 값만 만든다. 네트워크·저장소·기존 기록을 변경하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/35-reviewrecord/design.md](../../../01-types/35-reviewrecord/design.md) | 과거 성공 응답 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/53-reviewerror/design.md](../../../01-types/53-reviewerror/design.md) | 형식 오류 변환 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../05-decode_findings/design.md](../05-decode_findings/design.md) | 지적 복원 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../02-validate_checks/design.md](../02-validate_checks/design.md) | 현재 응답 확인 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 최상위 키가 unit_id, content_hash, complete, findings, check_set, checks뿐인지 확인한다. ID와 내용 해시가 같고 complete가 참이며 check_set이 64자리 소문자 16진수여야 한다.
2. 검수 지적을 다시 복원한다. 저장한 findings와 순서까지 같아야 한다. 확인 범위가 달라졌으면 거짓을 반환한다.
3. 현재 범위에서는 항목 응답도 모두 검사한다. 요청과 모순인 정식 성공 기록은 무결성 오류로 올린다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 다른 단위의 영향 | check_set만 현재와 달라짐 | 거짓 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 02 모순 | 검수 지적이 응답과 다르거나 누락·형식 오류 | INTEGRITY | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 03 정상 | 모든 항목 일치 | 참 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
