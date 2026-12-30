# spec_parser.review.correct.apply_changes 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.correct.apply_changes`
- 구현 위치: [../../../../../../../src/spec_parser/review/correct.py](../../../../../../../src/spec_parser/review/correct.py)
- 동작: 수정·지적 처리 전체를 검증하고 메모리 후보를 만든다.
- 호출 형태: 일반 함수.
- 실행 형태: 동기 일반 호출; 제너레이터가 아니다.
- 분해 검토: 검사·계산의 우선순위와 부분 실패의 경계가 동일 결과를 정하므로 현재 단계 순서를 한 함수에 유지한다. 자료 정의와 외부 작업 프로세스는 별도 소유 대상으로 분리했다. 40줄 초과 가능성을 검토했으며 이 함수의 한 결과를 확정하는 지역 상태를 여러 보조 호출로 전달하지 않도록 유지한다.

## 범위·전제·실행 환경

- [../../../../../design.md](../../../../../design.md#범위전제실행-환경): Python 3.12 가상환경과 고정 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/24-section/design.md](../../../01-types/24-section/design.md): 문서 섹션과 전체 경로
- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md): 파싱한 문단·그림·표 등 요소
- [../../../01-types/27-documentdata/design.md](../../../01-types/27-documentdata/design.md): 원문 대응을 가진 파싱 문서
- [../../../01-types/41-resolution/design.md](../../../01-types/41-resolution/design.md): 수정 파일의 지적 처리 요청
- [../../../01-types/42-correctionset/design.md](../../../01-types/42-correctionset/design.md): 사람이 제출하는 수정 파일
- [../../../01-types/44-snapshot/design.md](../../../01-types/44-snapshot/design.md): 한 버전의 문서와 검수 근거
- [../../../01-types/54-correctionerror/design.md](../../../01-types/54-correctionerror/design.md): code·details로 전달하는 CorrectionError 예외
- [../../01-state/01-evaluate/design.md](../../01-state/01-evaluate/design.md): 검수 단위·기록 유효성·영향 해시·현재 상태를 계산한다.
- [../../../04-structure/04-__init__/01-validate_document/design.md](../../../04-structure/04-__init__/01-validate_document/design.md): check_document의 패키지 공개 호출 경계를 제공한다.
- [../../../01-types/40-change/design.md](../../../01-types/40-change/design.md): 사람의 변경 한 건
- [../../../01-types/36-humandecision/design.md](../../../01-types/36-humandecision/design.md): 사람의 지적 처리
- [../../../01-types/design.md](../../../01-types/design.md): 공통 자료형·예외 선언 및 직렬화 계산 계약

## 사용 조건과 보장

- 사용 전 조건: 매개변수의 자료 계약과 지정 실행 환경을 준비한다. 위반 검사는 아래 순서로 수행한다.
- 정상 완료 시 보장: 수정·지적 처리 전체를 검증하고 메모리 후보를 만든다. 반환은 아래 경로별 계약을 따른다.
- 실패 시 보장: 아래 상세 동작의 오류를 전달한다. 유효하다고 확정하지 않은 부분 결과를 정상 반환하지 않고 입력은 유지한다.
- 호출자 책임: 반환값은 해당 계약에 따라 사용한다. 메모리 후보는 별도 게시 성공 전까지 영구 반영으로 표시하지 않는다.

## 호출 정의

```python
def apply_changes(snapshot: Snapshot, current_id: str, corrections: CorrectionSet) -> Snapshot:
    ...
```

암묵적인 수신 객체는 없다. 모든 인자는 선언 순서의 위치 또는 이름으로 전달하며 기본값·가변 인자는 없다. None 허용 인자도 반드시 제공한다.

## 매개변수

### 필수 매개변수

- `snapshot`
  - 타입: `Snapshot`.
  - 전달 방식: 위치 또는 이름. 선언 순서대로 제공하는 필수 인자다.
  - 의미·제약: 변경 전 버전. 참조 자료형의 필드·관계 제약을 함께 적용한다.
- `current_id`
  - 타입: `str`.
  - 전달 방식: 위치 또는 이름. 선언 순서대로 제공하는 필수 인자다.
  - 의미·제약: 현재 저장 버전의 64자리 소문자 해시. 참조 자료형의 필드·관계 제약을 함께 적용한다.
- `corrections`
  - 타입: `CorrectionSet`.
  - 전달 방식: 위치 또는 이름. 선언 순서대로 제공하는 필수 인자다.
  - 의미·제약: 엄격히 복원한 사람의 수정 파일. 참조 자료형의 필드·관계 제약을 함께 적용한다.

## 반환값

- 정확한 타입: `Snapshot`.
- 수정·지적 처리 전체를 검증하고 메모리 후보를 만든다. 반환은 아래 경로별 계약을 따른다.
- 아래 상세 동작의 오류를 전달한다. 유효하다고 확정하지 않은 부분 결과를 정상 반환하지 않고 입력은 유지한다.

## 상태·외부 변화

입력과 이전 기록은 불변이며 호출 지역의 메모리 값만 만든다. 파일·네트워크·전역 캐시를 변경하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| `spec_parser.types.Section`: [../../../01-types/24-section/design.md](../../../01-types/24-section/design.md) | 문서 섹션과 전체 경로 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.Element`: [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md) | 파싱한 문단·그림·표 등 요소 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.DocumentData`: [../../../01-types/27-documentdata/design.md](../../../01-types/27-documentdata/design.md) | 원문 대응을 가진 파싱 문서 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.Resolution`: [../../../01-types/41-resolution/design.md](../../../01-types/41-resolution/design.md) | 수정 파일의 지적 처리 요청 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.CorrectionSet`: [../../../01-types/42-correctionset/design.md](../../../01-types/42-correctionset/design.md) | 사람이 제출하는 수정 파일 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.Snapshot`: [../../../01-types/44-snapshot/design.md](../../../01-types/44-snapshot/design.md) | 한 버전의 문서와 검수 근거 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `CorrectionError`: [../../../01-types/54-correctionerror/design.md](../../../01-types/54-correctionerror/design.md) | code·details로 전달하는 CorrectionError 예외 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.review.state.evaluate`: [../../01-state/01-evaluate/design.md](../../01-state/01-evaluate/design.md) | 검수 단위·기록 유효성·영향 해시·현재 상태를 계산한다. | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.review.state.evaluate`: [../../01-state/01-evaluate/design.md](../../01-state/01-evaluate/design.md) | 실제 호출의 반환·오류·외부 변화 대조 | 해당 대상 구현 완료·검증 통과 | 실제 대상을 연결한 검증 전 |
| `spec_parser.structure.validate_document`: [../../../04-structure/04-__init__/01-validate_document/design.md](../../../04-structure/04-__init__/01-validate_document/design.md) | check_document의 패키지 공개 호출 경계를 제공한다. | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.structure.validate_document`: [../../../04-structure/04-__init__/01-validate_document/design.md](../../../04-structure/04-__init__/01-validate_document/design.md) | 실제 호출의 반환·오류·외부 변화 대조 | 해당 대상 구현 완료·검증 통과 | 실제 대상을 연결한 검증 전 |
| `spec_parser.types.Change`: [../../../01-types/40-change/design.md](../../../01-types/40-change/design.md) | 사람의 변경 한 건 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.HumanDecision`: [../../../01-types/36-humandecision/design.md](../../../01-types/36-humandecision/design.md) | 사람의 지적 처리 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| [../../../01-types/59-recheck_text/design.md](../../../01-types/59-recheck_text/design.md) | 재검토의 요청자와 사유에 판독 가능한 글자가 있는지 확인 | 선언·계약 확정, 연결 검증 전 구현 준비 | 착수 전과 연결 검증 전 |
| `types.py`: [../../../01-types/design.md](../../../01-types/design.md) | 공통 자료형·예외 선언 및 직렬화 계산 계약 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |

구현 착수를 위해 사용 대상 전체의 구현 완료를 기다리지 않는다. 계약·선언으로 독립 구현하고 실제 연결 검증 시 필요한 구현만 준비한다. 문서 번호는 착수·호출 순서가 아니다.

## 상세 동작

1. current_id·expected_snapshot_id가 64자리 소문자 16진수인지 검사한다. 두 값이 다르면 CorrectionError("STALE_SNAPSHOT"). 나머지 필드·추가 키·타입·schema_version·actor를 검사하고 위반이면 INVALID_CORRECTION이다. changes=()이고 resolutions=()이면 원본 Snapshot과 같은 값을 반환한다.
2. before=evaluate(snapshot)를 호출한다. DocumentData·지적·검수 기록·사람 기록을 깊은 복사해 candidate를 만든다. approval은 실제 변경 또는 새 사람 처리가 생겼을 때만 null로 바꾼다.
3. (collection,key) 중복, Resolution.issue_id 중복은 오류다. collection 처리 순서는 pages→sections→elements→asset_requests, 각 내부는 key 오름차순이다. delete·put은 이 순서로 임시 사전에 적용하되 참조 검사는 모두 적용한 뒤 한다. delete는 실제 존재하는 key만 허용한다.
4. pages는 기존 number의 put만 허용하며 number·width·height를 바꿀 수 없다. 나머지 printed_label·margin_numbers·target·failed·excluded·hints를 완전 객체로 받는다. 크기를 읽지 못한 failed 페이지는 허용되는 파일 수정만으로 정상 크기를 만들 수 없으므로 원문 파싱을 다시 수행해야 한다.
5. 기존 Section·Element는 같은 ID를 유지한다. 새 Section의 key_seed={number:value.number,anchor:value.anchor}, 새 Element의 key_seed={kind:value.kind,first_fragment:value.fragments[0]}다. 새 key와 value.id는 정확히 "manual:"+H({expected_snapshot_id:current_id,collection,key_seed})여야 한다. 신규 Fragment는 하나 이상이다. 같은 원문 위치·종류의 새 객체 중복은 오류다.
6. 새 asset_request의 key=value.asset_id="region:"+H({doc_id:candidate.document.doc_id,page:value.page,bbox:value.bbox})다. 기존 요청의 page·bbox가 바뀌면 기존 요청 삭제와 새 ID의 요청 추가로 표현한다. formats는 pdf·png이며 같은 요청 put도 명시적 자료 재생성 요청이다. Snapshot 값이 같아도 이 요청은 유효하다. 상위는 검증된 changes에서 요청을 읽어 렌더링·저장한다.
7. 섹션·요소·표 셀 변경은 구조 자료 계약의 전체 객체를 받는다. content는 Element.kind에 대응해야 하며 일부 필드만 덮어쓰는 방식으로 보완하지 않는다. 표·그림 종류를 바로잡을 때도 기존 요소 ID는 유지하고 캡션 원문·fragments·maps·uncertain, 필요한 asset_requests와 pages.excluded를 함께 제출한다. 확정 그림이면 미확정 시 보관했던 내부 문자 evidence를 위치만 남기는 figure_internal 표현으로 바꾼다. 표로 고치면 잘못된 figure_internal 제외를 제거하고 셀과 원문 매핑을 제출한다. 프로그램이 캡션 명칭으로 종류를 다시 바꾸지 않는다.
8. 병합은 이전 요소들을 delete하고 새 요소를 put한다. 새 merge.source_ids에는 삭제한 요소 ID를 원문 위치순으로 넣는다. 이미 병합된 입력은 [../../../01-types/23-merge/design.md](../../../01-types/23-merge/design.md)에 따라 원래 ID로 펼친다. evidence에는 "human_merge"를 넣는다. 분리는 이전 요소 delete와 새 요소 여러 개 put이며 각 새 merge는 null이다. 표 셀을 포함해 원문 문자 ID·문자열·페이지·방향과 순서를 보존한다. 통째로 옮긴 조각은 원래 좌표도 유지한다. 다른 요소의 related_ids·nested_table_ids·section 경로와 text map도 파일 안에서 함께 수정한다. 프로그램이 빠진 참조를 임의로 고치지 않는다.
9. pages는 number, sections는 (anchor.page,top,left,id), elements는 (첫 page,top,left,id), asset_requests는 (page,bbox,asset_id) 순으로 정렬한다. validate_document(candidate.document)를 호출하고 무결성 위반이면 파일 전체 INVALID_CORRECTION이다. 그림이나 내부 제외가 바뀐 위치는 두 자료를 함께 확인한다. 확정 그림에는 문자 없는 위치 제외가 하나 있어야 하며 미확정 그림만 있는 곳에 새 제외를 넣거나 삭제된 그림의 제외를 남길 수 없다. 반환 지적은 candidate.document.issues와 candidate.issues에 ID순으로 합친다. before에서 처음 계산한 미확정 지적도 원래 문서에서 복원해 기록한다. 과거 지적은 삭제하지 않는다.
10. after=evaluate(candidate)를 계산한다. Resolution마다 원래 snapshot.issues 또는 before의 현재 미확정 지적에 존재하는 issue_id인지 검사한다. reason·evidence를 검사한다. evidence의 페이지·좌표는 실제 원문 안이어야 하며 char_ids는 문자열 배열이다.
11. rejected는 AI 지적·구조 후보 지적의 잘못된 판정을 설명하는 처리다. 현재 UNRESOLVED_STRUCTURE·ASSET_FAILED에 대해서는 허용하지 않는다. fixed는 before.issue_bindings[id]≠after.issue_bindings[id]여야 한다. 예외는 ASSET_FAILED의 대상 asset_id를 asset_requests put에 포함한 경우다. 이 예외는 상위의 실제 재생성 성공 전에는 저장되지 않는다. reopen은 수정 전 자동 해소 목록에 있는 ID에만 허용한다. 함께 요청한 처리도 모두 reopen이어야 하고 변경은 비어 있어야 한다. 각 선택 조각의 역할을 evidence로 통일한 뒤 원래 지적의 fragments와 정규 JSON으로 대조한다. 하나라도 맞지 않으면 거부한다. 이전 승인과 자동 해소는 유효하지 않으며 원문과 검수 응답은 유지한다. reopen의 요청자와 사유는 각각 재검토 문구 검사를 통과해야 한다.
12. HumanDecision.content_hash=after.issue_bindings[issue_id],actor=수정자,action·reason·evidence=검증한 입력으로 만든다. 기존 동일 기록이 있으면 추가하지 않고, 다른 유효 처리면 배열 끝에 issue_id순으로 추가한다. 지적 처리 입력만으로 AI 기록을 만들거나 성공으로 바꾸지 않는다.
13. 내용이나 사람 처리 내역이 달라졌으면 approval=null이다. 과거 review_records·review_policy는 그대로 보존하며 내용 해시가 달라진 단위의 검수는 evaluate에서 무효화된다. 다시 evaluate(candidate)하여 내부 계약을 확인하고 candidate를 반환한다. 입력과 완전히 같으면 원본과 같은 값이다. 이 반환값만으로 상위의 작업 종료 여부를 결정하지 않는다. 자료 재생성 요청을 함께 확인하는 조건은 [../../../02-api/03-apply_corrections/design.md](../../../02-api/03-apply_corrections/design.md#상세-동작)에 있다.

### 공통 오류 처리·자원 정리

- 모든 검증은 메모리 복사본에서 수행한다. 실패 시 원본 Snapshot은 불변이며 파일·원본 PDF·API에 변화가 없다.
- STALE_SNAPSHOT 외의 타입·ID·원문 위치·참조·수정 의미 오류는 CorrectionError("INVALID_CORRECTION",{path,reason})다. reason은 SCHEMA/DUPLICATE/NOT_FOUND/IMMUTABLE/NEW_ID/REFERENCE/RESOLUTION 순으로 해당 첫 조건을 사용한다. StructureError·ReviewError는 REFERENCE로 변환한다.
- SCHEMA에는 중첩 자료형·유한수·UTF-8 제약도 포함한다. 위치 중복은 종류·페이지·첫 영역으로 판단한다. 새 객체끼리의 중복은 NEW_ID이고, 전체 교체 후 남아 있는 기존 객체와 새 객체의 중복은 REFERENCE다. 기존 객체끼리는 이 검사에서 제외한다. 잘못된 키를 포함한 변경은 입력 배열 인덱스로 표시한다.
- 8단계에서 한 행의 가로 문단을 합칠 때 글꼴마다 위쪽 좌표가 달라도 왼쪽부터 읽은 순서를 허용한다. 같은 페이지·0도·본문 조각의 세로 범위가 모두 겹치고 각 조각의 문자·좌표·방향이 그대로일 때만 적용한다. 같은 요청으로 삭제한 섹션의 anchor가 페이지에서 해제한 section_heading 조각과 완전히 일치하고 해당 문자 ID가 다른 제외에도 남아 있지 않으면 그 한 행에 한 번 되살릴 수 있다. merge.source_ids에는 삭제한 요소의 계보만 남는다.
- 여기서 반환한 candidate는 아직 저장된 버전이 아니다. 상위는 요청된 자료 재생성과 기준 ID 재검사 후 새 버전을 저장한다. 그 중 하나라도 실패하면 수정 파일 전체가 반영되지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| apply_changes-01 1단계 기준 ID | current_id=A,expected=B | STALE_SNAPSHOT, 깊은 복사·변경·파일 저장 없음 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| apply_changes-02 3~9단계 일괄성 | 정상 문단 변경과 존재하지 않는 셀 참조를 함께 입력 | INVALID_CORRECTION, 원본·승인·검수 기록 모두 불변 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| apply_changes-03 9~13단계 유효 수정 | 문단 "A"→"B", 유효 원문 매핑·fixed 처리 | 새 내용, 해당 issue의 after binding 처리, approval=null, 과거 기록 유지 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| apply_changes-04 11단계 fixed 조건 | 변화 없는 문단에 fixed만 제출 | RESOLUTION 오류 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| apply_changes-05 6·11단계 자료 재생성 | ASSET_FAILED fixed + 같은 요청 put | 메모리 후보 반환, 상위의 자료 재생성 실패 시 전체 저장 없음 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| apply_changes-06 1·6·13단계 같은 값 | 기존과 같은 asset_requests put 하나, 다른 변경·resolutions 없음 | candidate는 기존 Snapshot과 같음. 요청은 유효하며 상위에서 렌더링·새 버전 저장 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| apply_changes-07 10~12단계 기각 | AI 지적 rejected+이유+원문 위치 | 현재 binding의 Decision 추가; AI가 문서를 수정한 기록 없음 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| apply_changes-08 5·8단계 사람 병합 | 문단 둘을 하나로 합침 | 이전 두 ID 제거, 새 manual ID 하나, 두 원문 조각·참조 보존 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| apply_changes-09 7단계 표 종류 수정 | 임시 figure를 table로 수정, 캡션·셀·매핑·제외·요청 참조 모두 정합 | 기존 ID·원문 캡션 유지, 새 버전 후보, 관련 검수·승인 무효화 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| apply_changes-10 7단계 그림 종류 수정 | 임시 table을 확정 figure로 수정하면서 내부 문자 evidence도 정리 | 내부 문자 출력 없음, 원본 영역 자료·캡션 유지. 상위의 자료 생성 성공 후 저장 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| apply_changes-11 11단계 미확정 기각 | 종류 미확정 요소를 바꾸지 않고 관련 지적만 rejected | 현재 UNRESOLVED_STRUCTURE가 남으므로 승인 불가 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| 재검토 | 자동 해소된 지적과 유효한 원문 조각·사유, 잘못된 위치, 사람이 처리한 다른 ID 또는 변경 혼합 | 원래 자동 해소된 항목과 원문 근거가 모두 맞아야 재검토가 기록된다. | 입력 불변과 새 처리 이력, 승인 해제·재검토 대기를 확인한다. |
| apply_changes-12 3단계 중복 키 | 동일 (collection,key) 두 번 | DUPLICATE, 입력 순서에 따라 덮어쓰기 없음 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| apply_changes-13 7단계 그림 제외 | 페이지만 고쳐 그림 제외를 지우거나 그림을 삭제하면서 제외 유지 | REFERENCE, 전체 미반영 | 정상 전환과 페이지 단독 변경을 대조한다. |
| apply_changes-14 8단계 문자 보존 | 표 셀 병합, 분리 도중 빠진 글자, 바뀐 원문과 뒤집힌 페이지 순서 | 올바른 계보·원문만 허용 | 원래 셀과 본문의 조각을 직접 대조한다. |
| apply_changes-15 8단계 본문 복원 | 같은 행의 글꼴별 높이 차와 본문을 잘못 분리한 제목 | 삭제한 섹션과 해제한 제외가 모두 일치하면 한 파일로 복원, 위변조는 거부 | 수정 전후 문자 ID·원문·좌표와 소속 절을 대조한다. |

배열 순서를 바꾼 동일 수정 파일에서 같은 최종 내용·ID가 나오는지, 이전 Snapshot의 정규 바이트가 그대로인지 확인한다.

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| correct-direction | 혼합 방향 unread 셀에 완전한 사람 수정·회전 원문 조각·매핑 | 무결성 통과 후 새 내용 해시; 기존 검수 무효화; 방향 필드 누락은 INVALID_CORRECTION | 고정 자료·실패 주입으로 값·순서·입력 불변을 대조한다. |
