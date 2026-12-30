# spec_parser.review.state.explain 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.state.explain`
- 구현 위치: [../../../../../../../src/spec_parser/review/state.py](../../../../../../../src/spec_parser/review/state.py)
- 동작: 검수 단위·기록 유효성·영향 해시·현재 상태를 계산한다.
- 호출 형태: 일반 함수.
- 실행 형태: 동기 일반 호출; 제너레이터가 아니다.
- 분해 검토: 검사·계산의 우선순위와 부분 실패의 경계가 동일 결과를 정하므로 현재 단계 순서를 한 함수에 유지한다. 자료 정의와 외부 작업 프로세스는 별도 소유 대상으로 분리했다. 40줄 초과 가능성을 검토했으며 이 함수의 한 결과를 확정하는 지역 상태를 여러 보조 호출로 전달하지 않도록 유지한다.

## 범위·전제·실행 환경

- [../../../../../design.md](../../../../../design.md#범위전제실행-환경): Python 3.12 가상환경과 고정 도구 버전을 적용한다.

## 참조 계약

- [../02-reviewevaluation/design.md](../02-reviewevaluation/design.md)의 평가와 근거를 함께 반환한다.
- [../../../01-types/04-issue/design.md](../../../01-types/04-issue/design.md): 확인이 필요한 항목
- [../../../01-types/24-section/design.md](../../../01-types/24-section/design.md): 문서 섹션과 전체 경로
- [../../../01-types/26-pagedata/design.md](../../../01-types/26-pagedata/design.md): 구조화한 페이지 근거
- [../../../01-types/34-unit/design.md](../../../01-types/34-unit/design.md): 원문과 결과를 대조할 단위
- [../../../01-types/39-assessment/design.md](../../../01-types/39-assessment/design.md): 현재 상태와 승인 근거 계산 결과
- [../../../01-types/44-snapshot/design.md](../../../01-types/44-snapshot/design.md): 한 버전의 문서와 검수 근거
- [../../../01-types/53-reviewerror/design.md](../../../01-types/53-reviewerror/design.md): code·details로 전달하는 ReviewError 예외
- [../../../04-structure/04-__init__/01-validate_document/design.md](../../../04-structure/04-__init__/01-validate_document/design.md): check_document의 패키지 공개 호출 경계를 제공한다.
- [../../../01-types/35-reviewrecord/design.md](../../../01-types/35-reviewrecord/design.md): 검수 한 번의 근거
- [../../../01-types/36-humandecision/design.md](../../../01-types/36-humandecision/design.md): 사람의 지적 처리
- [../../../01-types/37-approval/design.md](../../../01-types/37-approval/design.md): 사람의 최종 승인 근거
- [../../../01-types/design.md](../../../01-types/design.md): 공통 자료형·예외 선언 및 직렬화 계산 계약

## 사용 조건과 보장

- 사용 전 조건: 매개변수의 자료 계약과 지정 실행 환경을 준비한다. 위반 검사는 아래 순서로 수행한다.
- 정상 완료 시 보장: 검수 단위·기록 유효성·영향 해시·현재 상태를 계산한다. 반환은 아래 경로별 계약을 따른다.
- 실패 시 보장: 아래 상세 동작의 오류를 전달한다. 유효하다고 확정하지 않은 부분 결과를 정상 반환하지 않고 입력은 유지한다.
- 호출자 책임: 자료 계약에 맞는 입력과 필요한 외부 환경을 준비하고 반환값·지적·오류를 구분한다.

## 호출 정의

```python
def explain(snapshot: Snapshot) -> ReviewEvaluation:
    ...
```

암묵적인 수신 객체는 없다. 모든 인자는 선언 순서의 위치 또는 이름으로 전달하며 기본값·가변 인자는 없다. None 허용 인자도 반드시 제공한다.

## 매개변수

### 필수 매개변수

- `snapshot`
  - 타입: `Snapshot`.
  - 전달 방식: 위치 또는 이름. 선언 순서대로 제공하는 필수 인자다.
  - 의미·제약: 현재 문서·누적 기록·지적·승인. 참조 자료형의 필드·관계 제약을 함께 적용한다.

## 반환값

- 반환 타입은 [../02-reviewevaluation/design.md](../02-reviewevaluation/design.md)의 `ReviewEvaluation`이다.
- 검수 단위·기록 유효성·영향 해시·현재 상태를 계산한다. 반환은 아래 경로별 계약을 따른다.
- 아래 상세 동작의 오류를 전달한다. 유효하다고 확정하지 않은 부분 결과를 정상 반환하지 않고 입력은 유지한다.

## 상태·외부 변화

입력과 이전 기록은 불변이며 호출 지역의 메모리 값만 만든다. 파일·네트워크·전역 캐시를 변경하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/58-check_snapshot_records/design.md](../../../01-types/58-check_snapshot_records/design.md) | 기록 형식 검사 | 계약·선언 준비 후 구현 및 검증 통과 | 착수 전에는 계약·선언, 실제 연결 검증 전에는 검증 통과 |
| `spec_parser.types.Issue`: [../../../01-types/04-issue/design.md](../../../01-types/04-issue/design.md) | 확인이 필요한 항목 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.Section`: [../../../01-types/24-section/design.md](../../../01-types/24-section/design.md) | 문서 섹션과 전체 경로 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.PageData`: [../../../01-types/26-pagedata/design.md](../../../01-types/26-pagedata/design.md) | 구조화한 페이지 근거 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.Unit`: [../../../01-types/34-unit/design.md](../../../01-types/34-unit/design.md) | 원문과 결과를 대조할 단위 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.Assessment`: [../../../01-types/39-assessment/design.md](../../../01-types/39-assessment/design.md) | 현재 상태와 승인 근거 계산 결과 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.Snapshot`: [../../../01-types/44-snapshot/design.md](../../../01-types/44-snapshot/design.md) | 한 버전의 문서와 검수 근거 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `ReviewError`: [../../../01-types/53-reviewerror/design.md](../../../01-types/53-reviewerror/design.md) | code·details로 전달하는 ReviewError 예외 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.structure.validate_document`: [../../../04-structure/04-__init__/01-validate_document/design.md](../../../04-structure/04-__init__/01-validate_document/design.md) | check_document의 패키지 공개 호출 경계를 제공한다. | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.structure.validate_document`: [../../../04-structure/04-__init__/01-validate_document/design.md](../../../04-structure/04-__init__/01-validate_document/design.md) | 실제 호출의 반환·오류·외부 변화 대조 | 해당 대상 구현 완료·검증 통과 | 실제 대상을 연결한 검증 전 |
| `spec_parser.types.ReviewRecord`: [../../../01-types/35-reviewrecord/design.md](../../../01-types/35-reviewrecord/design.md) | 검수 한 번의 근거 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.HumanDecision`: [../../../01-types/36-humandecision/design.md](../../../01-types/36-humandecision/design.md) | 사람의 지적 처리 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.Approval`: [../../../01-types/37-approval/design.md](../../../01-types/37-approval/design.md) | 사람의 최종 승인 근거 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| [../02-reviewevaluation/design.md](../02-reviewevaluation/design.md) | 한 번의 평가에서 계산한 값 전달 | 선언·계약 준비 | 착수 전 |
| `types.py`: [../../../01-types/design.md](../../../01-types/design.md) | 공통 자료형·예외 선언 및 직렬화 계산 계약 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| [../../21-automatic/design.md](../../21-automatic/design.md) | 자동 해소 후보와 충돌·유효 범위 | 사용할 계약 확정 및 선언 준비, 연결 시 해당 구현 검증 | 구현 착수 전과 연결 검증 전 |
| [../../25-extended/03-extended_plan/design.md](../../25-extended/03-extended_plan/design.md) | 지침 4·5의 추가 확인과 연속 쪽 단위 배정 | 선언·계약 확정 및 실행 시 구현 검증 | 구현 착수 전·연결 검증 전 |
| [../../20-protocol/design.md](../../20-protocol/design.md) | 지침 3·4·5의 확인 범위와 저장 응답 검증 | 사용할 계약 확정 및 선언 준비, 연결 시 해당 구현 검증 | 구현 착수 전과 연결 검증 전 |

구현 착수를 위해 사용 대상 전체의 구현 완료를 기다리지 않는다. 계약·선언으로 독립 구현하고 실제 연결 검증 시 필요한 구현만 준비한다. 문서 번호는 착수·호출 순서가 아니다.

## 상세 동작

1단계 필드 검사에서 공통 검사를 수행한다. 실패는 ReviewError의 INTEGRITY로 변환한다.

1. 필드 타입·고유 Issue ID를 검사하고 spec_parser.structure.validate_document(document)를 호출한다. 이 호출은 무결성 위반 시 StructureError이며 미확정 상태는 Issue 튜플을 반환한다. 무결성 위반은 ReviewError("INTEGRITY",details)로 변환한다. 반환 지적은 snapshot.issues와 합쳐 판정에만 사용하며 원본을 바꾸지 않는다.
2. 내용 D는 document에서 issues만 제거한 정규 JSON 객체다. document_hash=H(D). 지적·응답이 새로 생겼다는 이유로 문서 내용 해시를 바꾸지 않는다.
3. element의 원문 페이지 집합은 자신의 fragments·caption에 사용한 fragments·셀 fragments를 모두 합친 것이다. 중첩 표 부모·자식과 related_ids를 양방향 인접 관계로 만든다. ID 오름차순 BFS로 방문 집합이 더 늘지 않을 때까지 관계 폐쇄를 구한다. 없는 과거 ID는 폐쇄에 넣지 않는다.
4. target=true인 모든 Page마다 page:{number} 단위를 만든다. 시작 요소는 그 페이지에 원문 조각이 하나라도 있는 요소다. merge≠null이고 원문 페이지가 2개 이상인 요소마다 merge:{id} 단위도 만든다. 중첩 표도 자신의 merge가 있으면 별도 단위다.
5. 각 단위는 시작 요소의 관계 폐쇄를 포함한다. Unit.pages는 시작 페이지와 폐쇄 요소의 원문 페이지의 합집합, element_ids는 폐쇄 ID 오름차순이다. payload={doc_id,spec,scope,pages,sections,elements,asset_requests}다. pages는 해당 PageData 전체, sections는 요소 소속과 그 path의 모든 Section, elements는 폐쇄 전체, asset_requests는 해당 그림의 요청이다. payload의 각 배열은 DocumentData의 원래 순서를 유지한다. 섹션 support에 포함된 다른 페이지의 목차·북마크 근거도 sections 안에 남는다.
6. Unit.content_hash=H(payload). page 단위는 번호순, merge 단위는 ID순으로 뒤에 붙인다. 단위 payload는 한 페이지의 글자만 잘라 버리지 않으며 합쳐진 요소·관계의 전체 정보를 포함한다.
    - 지침 3은 기존 머리글 확인만 배정한다. 지침 4·5는 [../../25-extended/03-extended_plan/design.md](../../25-extended/03-extended_plan/design.md)에서 쪽 단위에 유형과 순서도 배정하고 두 쪽 대조 단위를 기본 단위 뒤에 추가한다. 지침 5에서만 linked를 켜고 같은 두 쪽의 연결 문구를 함께 대조한다. 기존 쪽과 병합의 내용·순서는 그대로다. 모든 단위는 미검수·실패·성공·승인 근거에 반영한다.
7. policy_hash=H(review_policy)이며 null이면 유효 성공은 없다. 단위마다 (unit_id,content_hash,policy_hash)가 같은 status=success 기록 중 배열 인덱스가 가장 큰 것을 선택한다. 성공은 failure_code=null,response가 객체이며 findings가 snapshot.issues에 같은 내용으로 존재해야 한다. 모순이면 ReviewError("INTEGRITY"). 성공이 없으면 missing_unit_ids에 넣는다. 같은 키의 failed 기록이 있으면 "review_failed:"+H({unit_id,content_hash,policy_hash})를 열린 실패 ID로 넣는다. 과거 내용·정책에만 해당하는 실패는 현재 실패로 세지 않는다. 지침 3·4·5는 같은 키의 마지막 기록이 실패이면 앞선 성공을 사용하지 않는다. 8단계 근거 지문 계산 후 현재 대상에 대한 요청을 재구성한다. [../../20-protocol/06-current_response/design.md](../../20-protocol/06-current_response/design.md)로 검증하고 범위가 달라지면 미검수로 돌린다. 다른 지침은 기존 해시와 선택 규칙을 유지한다.
8. 각 Issue의 영향 단위는 targets의 페이지를 포함하거나 대상 ID를 element_ids·section ID에 포함하는 Unit들이다. 삭제된 ID의 경우 Issue.evidence.fragments와 같은 지적에 기록된 원문 위치의 페이지를 사용한다. 아무 단위에도 대응하지 않으면 전체 Unit을 영향 범위로 삼는다. binding(issue)=H({issue_id,units:[{id,content_hash}],targets:[대상 ID의 현재 객체 또는 null],scope}). 배열은 ID순이다. 경계에 이미 포함된 양쪽 내용은 기본 단위에도 전부 있다. 위의 영향 단위와 대체할 전체 단위를 모두 기본 쪽·병합으로 제한하여 경계 추가만으로 기존 결정의 지문을 바꾸지 않는다. 새로 발견한 이의는 다음 단계에서 별도로 결합한다.
9. 지침 3·4·5에서만 [../../21-automatic/10-response_bindings/design.md](../../21-automatic/10-response_bindings/design.md)로 현재 검증된 응답 중 새 오류·불확실·판독 불일치를 처리 근거에 결합한다. 응답을 확인하기 전의 8단계 지문은 요청 전용으로 보존한다. human_decisions 중 같은 issue_id·content_hash=binding(issue)인 마지막 기록만 유효하다. actor·reason은 공백 제거 후 비어 있지 않고 evidence는 유효 원문 위치여야 한다. action=fixed/rejected/reopen는 입력 수정 계층이 검증한 기록이다. 유효 처리가 없거나 최신 유효 결정이 reopen인 Issue를 open_issue_ids에 넣는다.
10. 현재 failed 페이지·uncertain 섹션/요소·ownership=unresolved·unread 셀의 UNRESOLVED_STRUCTURE는 사람의 rejected 기록만으로 닫지 않는다. 현재 자료 상태를 수정해야 한다. ASSET_FAILED도 rejected만으로 닫지 않고 fixed 기록을 요구한다. API 실패는 성공 재검수로만 닫는다.
    - 지침 3·4·5에서만 [../../21-automatic/08-check_results/design.md](../../21-automatic/08-check_results/design.md)로 각 확인 요청의 현재 상태를 계산한다. 아직 열린 지적과 유효한 응답의 AI 지적을 충돌 검사에 포함한다. 명시적 match이며 영향 범위에 미검수와 충돌이 없고 현재 열려 있던 원래 지적만 자동 해소한다. 과거에라도 사람이 처리한 같은 ID에는 이 판단을 적용하지 않는다. 같은 요소나 연결된 요소에 여러 확인이 배정되면 해당 대상 전체가 일치해야 한다. 다시 열린 사람 처리도 보류 대상으로 전달한다.
11. evidence_hash=H({policy:review_policy,valid_reviews:선택한 성공 기록을 Unit순으로 정렬한 배열,valid_decisions:유효 처리 기록을 issue_id순으로 정렬한 배열,open_issue_ids:정렬된 ID,missing_unit_ids:Unit순 ID}). 과거 무효 기록은 해시에서 제외하되 Snapshot에 보존한다. 지침 3·4·5에 한해 automatic_issue_ids 키로 정렬한 자동 해소 ID 배열도 넣는다. 응답과 확인 지문은 valid_reviews에 있다.
12. 열린 지적·실패가 있으면 needs_correction, 아니면 missing이 있거나 review_policy=null이면 needs_review, 아니면 approval의 actor가 비어 있지 않고 document_hash·evidence_hash가 현재와 같으면 approved, 그 외는 ready_for_approval이다. units가 비면 INTEGRITY로 처리해 빈 대상의 승인을 방지한다.
13. issue_bindings는 각 issue_id와 9단계의 처리 지문의 사전이다. 이 값과 자동 해소 ID를 포함한 Assessment 및 지침 3·4·5에서 계산한 확인 목록과 대조 결과를 ReviewEvaluation에 담는다. 다른 정책이면 빈 사전과 빈 튜플을 함께 반환한다. 파일·API·시각·난수·전역 캐시를 사용하지 않는다. request_bindings는 8단계의 요청 지문이며, 최종 처리 지문을 요청에 다시 사용하지 않는다. 같은 호출에서 구조 검증으로 얻은 미확정 지적 원본을 active_issues에 함께 반환한다. 사용자가 고른 그림을 대조할 때 이 값을 재사용해 같은 문서를 다시 검사하지 않는다.

### 공통 오류 처리·자원 정리

- 입력·참조·성공 기록 모순, UTF-8 변환 실패와 중첩 깊이로 인한 정규 JSON 구성 실패는 ReviewError("INTEGRITY")로 전달한다. 미검수·실패·미확정·미승인은 Assessment에 반영한다.
- 순회는 유한 배열이며 관계 폐쇄는 방문 ID가 더 늘지 않을 때 종료한다. 입력의 과거 기록은 삭제하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| explain-01 4·6~7·12단계 미검수 | target 페이지 1·2, 기록 없음 | units=(page:1,page:2),missing 두 개,needs_review | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| explain-02 7·12단계 전송 실패 | page:1 성공, page:2 전송 실패 | needs_correction, page:2 missing과 review_failed ID | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| explain-경계 | 양쪽 기본과 경계의 일부만 성공, 기존 사람 결정, 현재 경계 이의·재시도 | 일부 성공만으로 해소하지 않는다. 새로운 반대 근거만 기존 결정 지문에 반영한다. | 각 쪽·경계·기존 정책을 나누어 검수 전후 지문과 열린 지적을 확인한다. |
| explain-03 7단계 마지막 성공 | 같은 내용·정책으로 page:2 재검수 성공 | 이전 실패는 현재 열린 실패에서 제외 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| explain-04 7단계 정책 버전 | 같은 내용, 성공 기록의 정책은 instruction_version=1, 현재 정책은 2 | 정책 해시 불일치로 missing, 이전 성공·승인을 현재 검수 근거로 사용하지 않음 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| explain-05 3~6단계 영향 폐쇄 | 문단 A 변경, A와 연결된 표 B가 2쪽에 있음 | 1·2쪽 및 관련 merge 단위 content_hash 변경, 이전 성공 무효 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| explain-06 8~9단계 사람 근거 | AI 지적에 현재 binding의 rejected 처리 | 그 지적은 닫힘; 내용이 바뀌면 처리 무효 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| explain-07 10단계 미독 기각 | unread 셀을 rejected 처리만 함 | needs_correction 유지 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| explain-08 10단계 미확정 기각 | 종류·캡션 연결 미확정 요소의 후보 지적만 rejected | uncertain=true의 UNRESOLVED_STRUCTURE가 열려 needs_correction 유지 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| explain-09 12단계 승인 준비 | 모든 단위 성공·열린 지적 0·승인 null | ready_for_approval | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| explain-10 11~12단계 승인 해시 | 위 상태의 두 해시를 가진 Approval | approved; 현재 문서 한 글자 변경 시 승인 무효 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| explain-11 지침 3 | 빈 지적 목록, 원문 불일치, 다른 단위의 실패·같은 표 지적·과거 사람 처리·병합 원문 변경 | 유효한 현재의 항목별 일치만 해소하고 나머지는 재확인한다. | 응답과 검수 기록을 따로 바꾸고 ID·승인 해시와 원래 지적 보존을 검사한다. |
| explain-12 재검토 | 지침 3·4·5에서 자동 해소한 지적에 근거를 지정한 reopen | 해당 지적이 다시 열리고 재검수 성공만으로 닫히지 않는다. | 재개봉과 후속 사람 결정에서 상태를 대조한다. |

고정 Snapshot의 해시·선택한 기록 인덱스·열린 ID·상태를 비교하고 지적·검수 기록 추가 자체가 document_hash를 바꾸지 않는지 확인한다.
