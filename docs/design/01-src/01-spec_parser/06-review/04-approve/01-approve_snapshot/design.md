# spec_parser.review.approve.approve_snapshot 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.approve.approve_snapshot`
- 구현 위치: [../../../../../../../src/spec_parser/review/approve.py](../../../../../../../src/spec_parser/review/approve.py)
- 동작: 현재 근거가 준비됐을 때 사람 승인 후보를 만든다.
- 호출 형태: 일반 함수.
- 실행 형태: 동기 일반 호출; 제너레이터가 아니다.
- 분해 검토: 검사·계산의 우선순위와 부분 실패의 경계가 동일 결과를 정하므로 현재 단계 순서를 한 함수에 유지한다. 자료 정의와 외부 작업 프로세스는 별도 소유 대상으로 분리했다. 40줄 초과 가능성을 검토했으며 이 함수의 한 결과를 확정하는 지역 상태를 여러 보조 호출로 전달하지 않도록 유지한다.

## 범위·전제·실행 환경

- [../../../../../design.md](../../../../../design.md#범위전제실행-환경): Python 3.12 가상환경과 고정 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/43-approvalrequest/design.md](../../../01-types/43-approvalrequest/design.md): 실제 사람이 전달한 승인 요청
- [../../../01-types/44-snapshot/design.md](../../../01-types/44-snapshot/design.md): 한 버전의 문서와 검수 근거
- [../../../01-types/55-approvalerror/design.md](../../../01-types/55-approvalerror/design.md): code·details로 전달하는 ApprovalError 예외
- [../../01-state/01-evaluate/design.md](../../01-state/01-evaluate/design.md): 검수 단위·기록 유효성·영향 해시·현재 상태를 계산한다.
- [../../../01-types/37-approval/design.md](../../../01-types/37-approval/design.md): 사람의 최종 승인 근거
- [../../../01-types/design.md](../../../01-types/design.md): 공통 자료형·예외 선언 및 직렬화 계산 계약

## 사용 조건과 보장

- 사용 전 조건: 매개변수의 자료 계약과 지정 실행 환경을 준비한다. 위반 검사는 아래 순서로 수행한다.
- 정상 완료 시 보장: 현재 근거가 준비됐을 때 사람 승인 후보를 만든다. 반환은 아래 경로별 계약을 따른다.
- 실패 시 보장: 아래 상세 동작의 오류를 전달한다. 유효하다고 확정하지 않은 부분 결과를 정상 반환하지 않고 입력은 유지한다.
- 호출자 책임: 후보를 commit_snapshot(bundle_dir,current_id,candidate,())로 게시한 뒤 영구 승인 완료로 표시한다. 게시 직전 다른 버전이 생기면 STALE_SNAPSHOT으로 승인 전체가 실패한다.

## 호출 정의

```python
def approve_snapshot(snapshot: Snapshot, current_id: str, approval: ApprovalRequest) -> Snapshot:
    ...
```

암묵적인 수신 객체는 없다. 모든 인자는 선언 순서의 위치 또는 이름으로 전달하며 기본값·가변 인자는 없다. None 허용 인자도 반드시 제공한다.

## 매개변수

### 필수 매개변수

- `snapshot`
  - 타입: `Snapshot`.
  - 전달 방식: 위치 또는 이름. 선언 순서대로 제공하는 필수 인자다.
  - 의미·제약: 승인할 버전. 참조 자료형의 필드·관계 제약을 함께 적용한다.
- `current_id`
  - 타입: `str`.
  - 전달 방식: 위치 또는 이름. 선언 순서대로 제공하는 필수 인자다.
  - 의미·제약: 현재 저장 버전의 64자리 소문자 해시. 참조 자료형의 필드·관계 제약을 함께 적용한다.
- `approval`
  - 타입: `ApprovalRequest`.
  - 전달 방식: 위치 또는 이름. 선언 순서대로 제공하는 필수 인자다.
  - 의미·제약: 실제 사람의 최종 승인 요청. 참조 자료형의 필드·관계 제약을 함께 적용한다.

## 반환값

- 정확한 타입: `Snapshot`.
- 현재 근거가 준비됐을 때 사람 승인 후보를 만든다. 반환은 아래 경로별 계약을 따른다.
- 아래 상세 동작의 오류를 전달한다. 유효하다고 확정하지 않은 부분 결과를 정상 반환하지 않고 입력은 유지한다.

## 상태·외부 변화

입력과 이전 기록은 불변이며 호출 지역의 메모리 값만 만든다. 파일·네트워크·전역 캐시를 변경하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| `spec_parser.types.ApprovalRequest`: [../../../01-types/43-approvalrequest/design.md](../../../01-types/43-approvalrequest/design.md) | 실제 사람이 전달한 승인 요청 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.Snapshot`: [../../../01-types/44-snapshot/design.md](../../../01-types/44-snapshot/design.md) | 한 버전의 문서와 검수 근거 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `ApprovalError`: [../../../01-types/55-approvalerror/design.md](../../../01-types/55-approvalerror/design.md) | code·details로 전달하는 ApprovalError 예외 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `ReviewError`: [../../../01-types/53-reviewerror/design.md](../../../01-types/53-reviewerror/design.md) | 검수 무결성 오류를 승인 오류로 변환 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.review.state.evaluate`: [../../01-state/01-evaluate/design.md](../../01-state/01-evaluate/design.md) | 검수 단위·기록 유효성·영향 해시·현재 상태를 계산한다. | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.review.state.evaluate`: [../../01-state/01-evaluate/design.md](../../01-state/01-evaluate/design.md) | 실제 호출의 반환·오류·외부 변화 대조 | 해당 대상 구현 완료·검증 통과 | 실제 대상을 연결한 검증 전 |
| `spec_parser.types.Approval`: [../../../01-types/37-approval/design.md](../../../01-types/37-approval/design.md) | 사람의 최종 승인 근거 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `types.py`: [../../../01-types/design.md](../../../01-types/design.md) | 공통 자료형·예외 선언 및 직렬화 계산 계약 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |

구현 착수를 위해 사용 대상 전체의 구현 완료를 기다리지 않는다. 계약·선언으로 독립 구현하고 실제 연결 검증 시 필요한 구현만 준비한다. 문서 번호는 착수·호출 순서가 아니다.

## 상세 동작

1. 입력 타입·추가 키·해시 형식·actor를 검사한다. actor는 UTF-8로 표현할 수 있고 공백을 제거한 뒤 비어 있지 않아야 한다. 실패하면 ApprovalError("INVALID_INPUT",details)다. 외부 변화는 없다.
2. expected_snapshot_id!=current_id이면 ApprovalError("STALE_SNAPSHOT")다. 이미 승인된 내용이라도 오래된 기준을 무시하지 않는다.
3. assessment=evaluate(snapshot)를 한 번 호출한다. ReviewError는 ApprovalError("INTEGRITY")로 변환한다.
4. state=approved이면 입력과 같은 Snapshot을 반환한다. 다른 actor가 같은 이미 승인된 상태를 다시 승인해도 최초 승인 기록을 덮어쓰지 않는다.
5. state!=ready_for_approval이면 ApprovalError("NOT_READY",{open_issue_ids,missing_unit_ids})다. 두 필드는 현재 평가 순서를 유지한 JSON 문자열 배열이다. 지적 0건만으로 미검수 상태를 승인하지 않는다.
6. Snapshot을 깊은 복사하고 candidate.approval={actor:approval.actor.strip(),document_hash:assessment.document_hash,evidence_hash:assessment.evidence_hash}로 설정한다. 날짜·새 난수·snapshot_id를 승인 해시에 넣지 않는다.
7. evaluate(candidate).state==approved인지 확인한다. 다르면 INTEGRITY이며 후보를 반환하지 않는다. 같으면 candidate를 반환한다. 원래 Snapshot과 문서·지적·검수·사람 처리 기록은 불변이다.

### 공통 오류 처리·자원 정리

- 생성하는 상태는 메모리 candidate.approval 하나다. OS·파일·HTTP 자원이 없고 반복·재시도·동시 변경이 없다.
- 입력 오류·오래된 기준·자료 무결성·완료 조건 미충족은 위 ApprovalError다. 기존 승인·문서를 변경하지 않는다.
- 정상 새 승인은 새 후보, 중복 승인은 기존 값이다. 승인 후 문서·관련 검수 근거가 바뀌면 evaluate에서 승인 해시가 맞지 않으므로 approved가 아니다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| approve_snapshot-01 5~7단계 정상 승인 | 모든 단위 대조·지적 처리 완료, actor=" reviewer " | actor="reviewer",현재 두 해시의 Approval,후속 evaluate=approved | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| approve_snapshot-02 5단계 미검수 | 열린 지적 0,대상 page:2 미검수 | NOT_READY,missing_unit_ids에 page:2,기존 Snapshot 불변 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| approve_snapshot-03 5단계 미확정 | 미확정 셀에 rejected만 존재 | NOT_READY,승인 후보 없음 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| approve_snapshot-04 2단계 기준 ID | expected=A,current=B | STALE_SNAPSHOT,evaluate 호출 0회 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| approve_snapshot-05 4단계 중복 승인 | 이미 approved인 현재 Snapshot | 기존 값 반환,새 날짜·승인 기록 생성 없음 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| approve_snapshot-06 호출자 책임·게시 기준 | 후보 반환 후 다른 프로세스가 새 버전 게시 | 상위 저장은 STALE_SNAPSHOT,새 현재 버전에 승인 붙이지 않음 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |

고정 Assessment를 통한 분기 검증과 실제 상태 계산을 결합한다. 사람의 승인 완료는 처리 절차의 완료이며 오류가 수학적으로 없다는 보증으로 표시하지 않는다.
