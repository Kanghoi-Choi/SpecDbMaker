# spec_parser.structure.validate.check_document 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.validate.check_document`
- 구현 위치: [../../../../../../../src/spec_parser/structure/validate.py](../../../../../../../src/spec_parser/structure/validate.py)
- 동작: 구조 무결성을 검사하고 현재 미확정 지적을 반환한다.
- 호출 형태: 일반 함수.
- 실행 형태: 동기 일반 호출; 제너레이터가 아니다.
- 분해 검토: 검사·계산의 우선순위와 부분 실패의 경계가 동일 결과를 정하므로 현재 단계 순서를 한 함수에 유지한다. 자료 정의와 외부 작업 프로세스는 별도 소유 대상으로 분리했다. 40줄 초과 가능성을 검토했으며 이 함수의 한 결과를 확정하는 지역 상태를 여러 보조 호출로 전달하지 않도록 유지한다.

## 범위·전제·실행 환경

- [../../../../../design.md](../../../../../design.md#범위전제실행-환경): Python 3.12 가상환경과 고정 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/04-issue/design.md](../../../01-types/04-issue/design.md): 확인이 필요한 항목
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md): 출력과 연결하는 원문 조각
- [../../../01-types/20-figurecontent/design.md](../../../01-types/20-figurecontent/design.md): 그림의 원본 영역 자료 참조
- [../../../01-types/24-section/design.md](../../../01-types/24-section/design.md): 문서 섹션과 전체 경로
- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md): 파싱한 문단·그림·표 등 요소
- [../../../01-types/27-documentdata/design.md](../../../01-types/27-documentdata/design.md): 원문 대응을 가진 파싱 문서
- [../../../01-types/51-structureerror/design.md](../../../01-types/51-structureerror/design.md): code·details로 전달하는 StructureError 예외
- [../../../01-types/design.md](../../../01-types/design.md): 공통 자료형·예외 선언 및 직렬화 계산 계약

- [../../../01-types/04-issue/design.md](../../../01-types/04-issue/design.md): 필수 지적 값·대상 정렬·ID 계산.
- [../02-_check_json/design.md](../02-_check_json/design.md)에서 원문 근거의 JSON 자료형과 첫 오류 경로 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 매개변수의 자료 계약과 지정 실행 환경을 준비한다. 위반 검사는 아래 순서로 수행한다.
- 정상 완료 시 보장: 구조 무결성을 검사하고 현재 미확정 지적을 반환한다. 반환은 아래 경로별 계약을 따른다.
- 실패 시 보장: 아래 상세 동작의 오류를 전달한다. 유효하다고 확정하지 않은 부분 결과를 정상 반환하지 않고 입력은 유지한다.
- 호출자 책임: 자료 계약에 맞는 입력과 필요한 외부 환경을 준비하고 반환값·지적·오류를 구분한다.

## 호출 정의

```python
def check_document(document: DocumentData) -> tuple[Issue, ...]:
    ...
```

암묵적인 수신 객체는 없다. 모든 인자는 선언 순서의 위치 또는 이름으로 전달하며 기본값·가변 인자는 없다. None 허용 인자도 반드시 제공한다.

## 매개변수

### 필수 매개변수

- `document`
  - 타입: `DocumentData`.
  - 전달 방식: 위치 또는 이름. 선언 순서대로 제공하는 필수 인자다.
  - 의미·제약: 검사할 문서; 자료 계약 위반도 검사 입력으로 받음. 참조 자료형의 필드·관계 제약을 함께 적용한다.

## 반환값

- 정확한 타입: `tuple[Issue, ...]`.
- 구조 무결성을 검사하고 현재 미확정 지적을 반환한다. 반환은 아래 경로별 계약을 따른다.
- 아래 상세 동작의 오류를 전달한다. 유효하다고 확정하지 않은 부분 결과를 정상 반환하지 않고 입력은 유지한다.

## 상태·외부 변화

입력과 이전 기록은 불변이며 호출 지역의 메모리 값만 만든다. 파일·네트워크·전역 캐시를 변경하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| `spec_parser.types.Issue`: [../../../01-types/04-issue/design.md](../../../01-types/04-issue/design.md) | 확인이 필요한 항목 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.Fragment`: [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | 출력과 연결하는 원문 조각 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.FigureContent`: [../../../01-types/20-figurecontent/design.md](../../../01-types/20-figurecontent/design.md) | 그림의 원본 영역 자료 참조 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.Section`: [../../../01-types/24-section/design.md](../../../01-types/24-section/design.md) | 문서 섹션과 전체 경로 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.Element`: [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md) | 파싱한 문단·그림·표 등 요소 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.DocumentData`: [../../../01-types/27-documentdata/design.md](../../../01-types/27-documentdata/design.md) | 원문 대응을 가진 파싱 문서 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `StructureError`: [../../../01-types/51-structureerror/design.md](../../../01-types/51-structureerror/design.md) | code·details로 전달하는 StructureError 예외 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `types.py`: [../../../01-types/design.md](../../../01-types/design.md) | 공통 자료형·예외 선언 및 직렬화 계산 계약 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |

구현 착수를 위해 사용 대상 전체의 구현 완료를 기다리지 않는다. 계약·선언으로 독립 구현하고 실제 연결 검증 시 필요한 구현만 준비한다. 문서 번호는 착수·호출 순서가 아니다.

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/04-issue/design.md](../../../01-types/04-issue/design.md) | 필수 지적 값·대상 정렬·ID 계산 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../02-_check_json/design.md](../02-_check_json/design.md) | 근거와 위치의 재귀 자료형 | 계약 확정과 실제 연결 전 구현 검증 | 착수 전과 연결 검증 전 |

## 상세 동작

1. 참조한 계약의 필드·타입을 DocumentData→페이지→섹션→요소→자료 요청→지적 순으로 검사한다. doc_id는 공통 해시 형식이어야 하고 kind에 맞는 content만 허용한다. 첫 오류에서 경로(예: elements[2].content.cells[1].row)와 고정 reason 코드를 담아 StructureError를 발생시킨다. 객체 키는 사전순, 배열은 기존 순서로 검사한다.
   재귀 JSON 값은 [../02-_check_json/design.md](../02-_check_json/design.md)에 값·현재 위치·해당 경로의 조상 ID를 넘겨 같은 순서로 확인한다. 검사에 쓰는 타입과 원본·인자, 자료형별 필드 순서와 타입 힌트는 현재 호출 안에서만 한 번씩 구한다. 요소 종류·마커·빈 영역에 따라 달라지는 필드 제약은 인스턴스마다 적용한다. 이미 맞는 기본 문자열·정수·불리언의 순회는 자식 작업 없이 끝내되 문서 ID·규격 이름과 버전에는 기존 형식 검사를 적용한다.
   필드 타입 검사가 모두 끝나면 sections의 앵커 (page,top,left)순, elements의 첫 원문 조각 (page,top,left,id)순을 차례로 검사한다. 원문 조각이 없는 요소에는 정렬 위치를 발명하지 않고, 위치가 있는 요소들의 상대 순서를 검사한다. 순서 위반은 INTEGRITY, reason="TYPE", path="sections" 또는 "elements"다. 입력을 자동 정렬하지 않으며 이후 페이지·ID 검사보다 먼저 수행한다.
2. 페이지 번호는 정확히 1..n,n>0, 정상 페이지 width·height>0이다. failed=true에서만 둘 다 0을 허용한다. Box는 유한하고 0≤left<right≤width,0≤top<bottom≤height다. 실패 페이지에 크기 0이면 Fragment를 만들 수 없다. 지적의 페이지 전체 대상 bbox=null만 허용한다.
3. 모든 Section.id·Element.id·asset_id는 각 집합에서 유일하고 문자열은 비어 있지 않아야 한다. Section과 Element ID 집합도 서로 겹치지 않는다. 생성 접두어 section:/element:/merged:/manual: 뒤는 64자리 소문자 16진수다. 삭제된 병합 source_ids는 현재 요소에 없어도 된다.
4. 모든 Section.parent_id의 존재를 먼저 확인한다. 없는 ID는 SECTION_PARENT다. 존재 확인이 끝나면 DFS로 전체 부모 그래프의 순환을 검사하고 순환은 SECTION_CYCLE로 보고한다. 그 뒤 부모 number·path 관계를 검사하며 위반은 SECTION_PARENT다. path는 부모 path+(자기 ID), 루트는 (자기 ID,)여야 한다. 부모 number는 자신의 마지막 점을 제거한 값과 같아야 한다. 부모가 없는 다단 번호는 uncertain=true일 때만 허용하고 미확정 지적을 만든다. 같은 번호의 여러 섹션도 모두 uncertain=true일 때만 허용한다.
5. ownership=section이면 실제 section_id가 필요하다. frontmatter·unresolved이면 section_id=null이다. unresolved는 uncertain=true다. 실제 선택 범위 밖 섹션의 본문 요소는 허용하지 않는다. ancestor의 직접 본문은 포함하지 않고 하위 선택 범위만 남긴다. 이 필드 관계 위반은 StructureError다. 올바른 unresolved 표현은 무결성 오류가 아니라 12단계의 미확정 지적이다.
6. text·caption.text의 모든 출력 코드 포인트는 TextMap이 겹침·빈틈 없이 정확히 한 번 덮어야 한다. 맵을 (field,start,end)순으로 정렬해 start=직전 end, 마지막 end=len(text)를 확인한다. 빈 문자열은 빈 맵이다. inserted=true는 출력이 공백 하나이며 fragment/raw_start/raw_end=null이다. false는 유효 fragment 인덱스·원문 구간이고 출력 부분 문자열==raw_text의 해당 부분 문자열이어야 한다. 원문 전체를 반드시 출력할 필요는 없지만 누락 부분은 반복 머리글·evidence 등 근거가 있어야 한다.
7. Fragment의 char_ids는 중복 없는 문자열 배열이며 입력 순서는 보존한다. raw_text는 문자열이다. 서로 다른 요소의 content Fragment에 같은 문자 ID가 겹치면 중첩 표·증거 참조 외에는 CONTENT_DUPLICATE다. 캡션 출력의 맵이 참조하는 role=caption 조각의 문자 ID는 같은 요소·다른 요소·셀의 content 조각 또는 다른 요소의 출력 캡션과 겹칠 수 없다. caption 복사는 중복 출력의 예외가 아니다. evidence·repeated_header의 원문 참조는 허용하되 실제 text를 이중 출력할 수 없다. 이미지 영역 Fragment는 char_ids=(),raw_text=""를 허용한다. 캡션 표기명·번호와 kind의 일치는 무결성 조건이 아니다.
8. TableContent는 rows·columns>0, header_rows는 정렬된 중복 없는 유효 row다. 각 셀의 row,column≥0,span≥1,끝≤크기다. 작은 좌표 단위 격자를 순서대로 채워 모든 칸이 정확히 한 셀에 속하는지 검사한다. 겹침·빈 구멍은 오류다. empty는 text="",present는 text!=""인 문자열,unread는 text=null·maps=()다. unread라도 원문 fragments는 보존한다.
9. nested_table_ids는 table 종류의 실제 ID를 참조하고 같은 section_id·ownership이어야 한다. 각 중첩 표는 부모 셀 하나에만 속하며 포함 그래프는 비순환이어야 한다. related_ids는 실제 요소를 참조하되 자기 자신은 불가다. related_ids의 상호 연결은 허용하며 포함 관계의 순환과 구분한다.
10. FigureContent.assets는 RegionRequest의 asset_id를 참조한다. 요청 page·bbox는 원문 그림 Fragment 중 하나와 같아야 한다. formats는 pdf·png의 중복 없는 비어 있지 않은 배열이다. 참조되지 않는 요청은 허용하지 않는다. 실제 자료 바이트·해시는 저장 계층에서 검사한다.
11. document.issues의 동일 ID는 동일 내용만 허용한다. 현재 ID 참조가 삭제된 과거 지적은 evidence의 원문 위치를 유지하면 허용한다. Issue의 위치 page는 실제 원문 페이지여야 한다.
12. 아래 지적 생성표의 현재 상태마다 UNRESOLVED_STRUCTURE를 생성한다. targets·evidence·message는 표와 공통 Issue 계약을 따른다. 반환은 새 지적만 id순 튜플이다.

### 공통 오류 처리·자원 정리

- 입력과 document.issues를 수정하지 않는다. 현재 미확정 상태의 지적만 반환하며 과거 지적 처리 여부는 검수 계층이 판단한다.
- 계약이 유효하고 미확정이 없으면 (). 유효하지만 미확정이면 Issue 튜플. 계약 위반이면 첫 StructureError이며 부분 성공 반환은 없다.
- 연산은 페이지·ID·셀·문자 구간의 유한 순회다. 순환 그래프는 DFS의 방문 중 상태로 검출하고 중단한다.

### 방향 무결성

Fragment.rotation은 bool을 제외한 0/90/180/270 또는 None이어야 한다. 문자 없는 영역 근거는 None이다. 실제 출력 text/캡션에 매핑된 서로 다른 방향은 서로 다른 Fragment로 표현하며 문자를 거꾸로 다시 쓰거나 raw_text를 정렬해서는 안 된다. 수동 수정은 완전 객체·정확한 맵을 제출해야 한다. 값 위반은 기존 TYPE/MAP 오류다. 방향 판독이 불가능한 원문을 임의의 확정 방향으로 바꾸는 판단은 사람 수정의 근거에 포함한다.

### 지적 생성표

code="UNRESOLVED_STRUCTURE"다. evidence는 {field:표의 정확한 문자열,value:표의 값,fragments:아래 원문 근거}이며 targets와 ID는 Issue 공통 계약을 따른다. fragments는 실제 Fragment를 role=evidence로 복사해 C 바이트순 정렬·중복 제거한다. 페이지 실패는 빈 배열, 섹션은 anchor, 요소는 자신의 fragments, 셀은 자신의 fragments(비면 소유 요소의 fragments)다. 이 조각은 이후 대상이 삭제되어도 원문 영향 범위를 연결하는 근거다.

| 현재 상태 | targets 한 항목 | evidence.field / value | 고정 message |
| --- | --- | --- | --- |
| PageData.failed=true | {page:number,bbox:null} | "page.failed" / true | 페이지 추출이 완료되지 않았습니다. |
| Section.uncertain=true | {id:section.id} | "section.uncertain" / true | 섹션의 구조가 확정되지 않았습니다. |
| Element.uncertain=true | {id:element.id} | "element.uncertain" / true | 요소의 구조가 확정되지 않았습니다. |
| Element.ownership="unresolved" | {id:element.id} | "element.ownership" / "unresolved" | 요소의 소속이 확정되지 않았습니다. |
| Cell.value_state="unread" | {id:소유 table Element.id,row:cell.row,column:cell.column} | "cell.value_state" / "unread" | 표 셀의 내용을 읽지 못했습니다. |

같은 요소가 uncertain과 unresolved를 모두 만족하면 서로 다른 field를 가진 지적 두 개를 생성한다. 생성표에 없는 검사 실패는 기존 StructureError이며 이 코드로 은폐하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| check_document-01 6단계 매핑 | text="A B", 원문 "AB", A/삽입 공백/B의 맵 | 정상, 추가 지적 없음 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| check_document-02 6단계 MAP_GAP | 같은 text에 [0,1),[2,3) 맵만 있음 | INTEGRITY, reason=MAP_GAP | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| check_document-03 8단계 셀 중첩 | 2×2 표에 (0,0,rowspan=2,colspan=1)와 오른쪽 두 셀 | 정상; 왼쪽 중복 셀 추가 시 CELL_OVERLAP | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| check_document-04 8·12단계 빈 값·미독 | empty text="", unread text=null | empty는 정상; unread는 UNRESOLVED_STRUCTURE 1건 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| check_document-05 7단계 종류와 캡션 | kind=table, caption.text="Figure 2: Acronym definitions" | 셀·매핑이 유효하면 정상, caption 때문에 figure로 요구하지 않음 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| check_document-06 7단계 번호 없는 캡션 | 명칭·번호 없는 caption.text와 유효 매핑 | 정상, 캡션 번호를 생성하거나 요구하지 않음 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| check_document-07 7단계 중복 출력 | 같은 문자 ID를 caption과 별도 paragraph·셀에 출력 | INTEGRITY, reason=CONTENT_DUPLICATE | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| check_document-08 7단계 근거 재참조 | 같은 문자를 evidence에 참조하고 caption에서만 출력 | 정상; 반복 캡션의 원문 보존 허용 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| check_document-09 12단계 종류 미확정 | 종류 미확정 figure·uncertain=true·원문 evidence | 유효 자료+UNRESOLVED_STRUCTURE, 확정 결과로 승인할 수 없음 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| check_document-10 4단계 섹션 순환 | 섹션 A→B→A | INTEGRITY, reason=SECTION_CYCLE | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| check_document-11 9단계 관계 구분 | 관련 요소 A↔B | 정상; nested_table 관계 A↔B는 NESTED_CYCLE | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| check_document-12 2·12단계 실패 페이지 | failed 페이지 width=height=0, Fragment 없음 | 유효 자료+UNRESOLVED_STRUCTURE; 정상 페이지의 크기 0은 오류 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| check_document-13 재귀 자료 검사 | 합성 문서의 근거, 순환·공유, 여러 오류와 유한수·정수, 불리언과 하위 타입 | 기존 구현과 같은 첫 오류 경로·사유 또는 같은 순서·근거의 지적 | 같은 객체의 수정 전후 호출, 합성 입력 및 고정 지문의 파생 문서에 대한 판정과 실행 시간·메모리를 비교한다. |

오류의 code·details.path·details.reason과 입력 객체의 불변을 비교한다. reason은 검사 순서대로 TYPE, PAGE, ID, SECTION_PARENT(부모 ID 존재)/SECTION_CYCLE/SECTION_PARENT(번호·path), OWNERSHIP, MAP_GAP/MAP_OVERLAP/MAP_SOURCE, CONTENT_DUPLICATE, CELL_BOUNDS/CELL_OVERLAP/CELL_GAP/CELL_VALUE, NESTED_REF/NESTED_CYCLE/RELATED_REF, ASSET_REF, ISSUE 중 해당 값이다. 같은 단계의 여러 오류는 표기 순서가 우선이다. 구현에서 메시지 문구로 분기하지 않는다.

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| issue-contract-01 코드별 정확한 값 | 각 코드의 최소 발생 입력 및 후보 배열 순서 변경 | 지적 생성표의 targets·message·evidence·H가 정확히 일치; 시각·난수 영향 없음 | 고정 자료·실패 주입으로 값·순서·입력 불변을 대조한다. |

### 정확한 지적 사례

다른 오류가 없는 failed=true 페이지 1의 기대 지적이다. 구조값 검사에서 허용하는 실패 페이지의 크기·빈 배열 조건을 함께 충족시킨다.

```json
{
  "id": "ede2eb76b10e57ea733431e12580538ec12b007f47d614babbea45a881b94344",
  "code": "UNRESOLVED_STRUCTURE",
  "targets": [
    {
      "page": 1,
      "bbox": null
    }
  ],
  "evidence": {
    "field": "page.failed",
    "value": true,
    "fragments": []
  },
  "message": "페이지 추출이 완료되지 않았습니다."
}
```
