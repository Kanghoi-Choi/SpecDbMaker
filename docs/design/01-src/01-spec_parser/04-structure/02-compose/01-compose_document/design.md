# spec_parser.structure.compose.compose_document 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose.compose_document`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 섹션·요소·캡션 소유권·원문 매핑·페이지 간 병합을 구성한다.
- 호출 형태: 일반 함수.
- 실행 형태: 동기 일반 호출; 제너레이터가 아니다.
- 분해 검토: 테두리·밑줄·식별자 판독과 행 복원, 항목명·값·숫자 설명의 반복 검사는 각각 독립 함수로 분리한다. 캡션 소비·영역 충돌·계보 치환은 같은 후보 상태를 순서대로 바꾼다. 40줄 초과 가능성과 단계별 분해를 검토했으며 현재 설계에서는 문자 소유권을 한 위치에서 확정하기 위해 하나의 구성 함수와 단계별 하위 제목으로 유지한다.
## 범위·전제·실행 환경

- [../../../../../design.md](../../../../../design.md#범위전제실행-환경): Python 3.12 가상환경과 고정 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/14-documentspec/design.md](../../../01-types/14-documentspec/design.md): 호출자가 선언한 규격 정보
- [../../../01-types/15-scopepolicy/design.md](../../../01-types/15-scopepolicy/design.md): 규격 파싱 범위
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md): 출력과 연결하는 원문 조각
- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md): 파싱한 문단·그림·표 등 요소
- [../../../01-types/26-pagedata/design.md](../../../01-types/26-pagedata/design.md): 구조화한 페이지 근거
- [../../../01-types/27-documentdata/design.md](../../../01-types/27-documentdata/design.md): 원문 대응을 가진 파싱 문서
- [../../../01-types/09-headinghint/design.md](../../../01-types/09-headinghint/design.md): 북마크와 목차 쪽 번호
- [../../../01-types/28-hint/design.md](../../../01-types/28-hint/design.md): 배치 분석의 제목 단서
- [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md): 원문 이미지의 ID와 영역
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md): 배치 분석의 줄
- [../../../01-types/31-layout/design.md](../../../01-types/31-layout/design.md): 구조 구성에 전달하는 배치 자료
- [../../../01-types/51-structureerror/design.md](../../../01-types/51-structureerror/design.md): code·details로 전달하는 StructureError 예외
- [../../01-layout/01-layout_source/design.md](../../01-layout/01-layout_source/design.md): 원문 문자에서 줄·캡션 후보·제외 근거·제목 단서를 구성한다.
- [../../../01-types/12-regionrequest/design.md](../../../01-types/12-regionrequest/design.md): 영역 PDF·PNG 생성 요청
- [../../../01-types/design.md](../../../01-types/design.md): 공통 자료형·예외 선언 및 직렬화 계산 계약
- [../../../01-types/24-section/design.md](../../../01-types/24-section/design.md): 문서 섹션과 전체 경로
- [../../../01-types/19-textcontent/design.md](../../../01-types/19-textcontent/design.md): 출력 텍스트
- [../../../01-types/20-figurecontent/design.md](../../../01-types/20-figurecontent/design.md): 그림의 원본 영역 자료 참조
- [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md): 표의 의미 구조
- [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md): 병합·중첩을 표현하는 표 셀
- [../../../01-types/18-textmap/design.md](../../../01-types/18-textmap/design.md): 출력 문자와 원문의 대응
- [../../../01-types/17-excluded/design.md](../../../01-types/17-excluded/design.md): 본문 제외의 원문 근거
- [../../../01-types/23-merge/design.md](../../../01-types/23-merge/design.md): 페이지·사람 병합의 계보

- [../../../01-types/56-parsingrules/design.md](../../../01-types/56-parsingrules/design.md): 규격별 판독 설정.

- [../../05-text/01-build_lines/design.md](../../05-text/01-build_lines/design.md): 방향별 줄·읽기 좌표.

- [../../05-text/02-join_lines/design.md](../../05-text/02-join_lines/design.md): 읽기 순서의 줄 연결.
- [../../05-text/03-inline_neighbors/design.md](../../05-text/03-inline_neighbors/design.md)에서 식별자의 양쪽 공백을 대조한다.

- [../../../01-types/04-issue/design.md](../../../01-types/04-issue/design.md): 필수 지적 값·대상 정렬·ID 계산.

## 사용 조건과 보장

- 사용 전 조건: Layout의 ID·순서·좌표 및 scope 계약이 유효해야 한다.
- 정상 완료 시 보장: 원문을 교정하지 않고 불확실한 종류·소속·병합은 근거와 함께 유지한다.
- 실패 시 보장: 계약 위반은 StructureError이며 일부 문서를 정상 반환하지 않는다. 원문 내용의 불확실성은 Issue다.
- 호출자 책임: 반환 문서에 check_document를 적용한 뒤 저장·검수에 사용한다.

## 호출 정의

```python
def compose_document(layout: Layout, spec: DocumentSpec, scope: ScopePolicy, rules: ParsingRules) -> DocumentData:
    ...
```

암묵적인 수신 객체는 없다. 모든 인자는 선언 순서의 위치 또는 이름으로 전달하며 기본값·가변 인자는 없다. None 허용 인자도 반드시 제공한다.

## 매개변수

### 필수 매개변수

- `layout`
  - 타입: `Layout`.
  - 전달 방식: 위치 또는 이름. 선언 순서대로 제공하는 필수 인자다.
  - 의미·제약: 정리된 줄·표·그림·제목 단서. 참조 자료형의 필드·관계 제약을 함께 적용한다.
- `spec`
  - 타입: `DocumentSpec`.
  - 전달 방식: 위치 또는 이름. 선언 순서대로 제공하는 필수 인자다.
  - 의미·제약: 선언 규격. 참조 자료형의 필드·관계 제약을 함께 적용한다.
- `scope`
  - 타입: `ScopePolicy`.
  - 전달 방식: 위치 또는 이름. 선언 순서대로 제공하는 필수 인자다.
  - 의미·제약: 주 대상·보조 범위. 참조 자료형의 필드·관계 제약을 함께 적용한다.

- `rules`
  - 타입: `ParsingRules`.
  - 전달 방식: 마지막 필수 인자; 위치 또는 이름.
  - 의미·제약: 선택된 파서의 불변 판독 설정. 기본값·전역 설정 대체·파일명 추론은 없다.

## 반환값

- 정확한 타입: `DocumentData`.
- 원문을 교정하지 않고 불확실한 종류·소속·병합은 근거와 함께 유지한다.
- 계약 위반은 StructureError이며 일부 문서를 정상 반환하지 않는다. 원문 내용의 불확실성은 Issue다.

## 상태·외부 변화

호출 지역의 문자 소비 집합·후보·배열만 변경한다. 입력 및 파일·API는 변경하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| `spec_parser.types.DocumentSpec`: [../../../01-types/14-documentspec/design.md](../../../01-types/14-documentspec/design.md) | 호출자가 선언한 규격 정보 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.ScopePolicy`: [../../../01-types/15-scopepolicy/design.md](../../../01-types/15-scopepolicy/design.md) | 규격 파싱 범위 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.Fragment`: [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | 출력과 연결하는 원문 조각 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.Element`: [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md) | 파싱한 문단·그림·표 등 요소 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.PageData`: [../../../01-types/26-pagedata/design.md](../../../01-types/26-pagedata/design.md) | 구조화한 페이지 근거 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.DocumentData`: [../../../01-types/27-documentdata/design.md](../../../01-types/27-documentdata/design.md) | 원문 대응을 가진 파싱 문서 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.HeadingHint`: [../../../01-types/09-headinghint/design.md](../../../01-types/09-headinghint/design.md) | 북마크와 목차 쪽 번호 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.Hint`: [../../../01-types/28-hint/design.md](../../../01-types/28-hint/design.md) | 배치 분석의 제목 단서 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.ImageBox`: [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md) | 원문 이미지의 ID와 영역 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.Line`: [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | 배치 분석의 줄 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.Layout`: [../../../01-types/31-layout/design.md](../../../01-types/31-layout/design.md) | 구조 구성에 전달하는 배치 자료 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `StructureError`: [../../../01-types/51-structureerror/design.md](../../../01-types/51-structureerror/design.md) | code·details로 전달하는 StructureError 예외 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.structure.layout.layout_source`: [../../01-layout/01-layout_source/design.md](../../01-layout/01-layout_source/design.md) | 원문 문자에서 줄·캡션 후보·제외 근거·제목 단서를 구성한다. | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.structure.layout.layout_source`: [../../01-layout/01-layout_source/design.md](../../01-layout/01-layout_source/design.md) | 실제 호출의 반환·오류·외부 변화 대조 | 해당 대상 구현 완료·검증 통과 | 실제 대상을 연결한 검증 전 |
| `spec_parser.types.RegionRequest`: [../../../01-types/12-regionrequest/design.md](../../../01-types/12-regionrequest/design.md) | 영역 PDF·PNG 생성 요청 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `types.py`: [../../../01-types/design.md](../../../01-types/design.md) | 공통 자료형·예외 선언 및 직렬화 계산 계약 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.Section`: [../../../01-types/24-section/design.md](../../../01-types/24-section/design.md) | 문서 섹션과 전체 경로 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.TextContent`: [../../../01-types/19-textcontent/design.md](../../../01-types/19-textcontent/design.md) | 출력 텍스트 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.FigureContent`: [../../../01-types/20-figurecontent/design.md](../../../01-types/20-figurecontent/design.md) | 그림의 원본 영역 자료 참조 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.TableContent`: [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md) | 표의 의미 구조 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.Cell`: [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md) | 병합·중첩을 표현하는 표 셀 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.TextMap`: [../../../01-types/18-textmap/design.md](../../../01-types/18-textmap/design.md) | 출력 문자와 원문의 대응 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.Excluded`: [../../../01-types/17-excluded/design.md](../../../01-types/17-excluded/design.md) | 본문 제외의 원문 근거 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.Merge`: [../../../01-types/23-merge/design.md](../../../01-types/23-merge/design.md) | 페이지·사람 병합의 계보 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |

구현 착수를 위해 사용 대상 전체의 구현 완료를 기다리지 않는다. 계약·선언으로 독립 구현하고 실제 연결 검증 시 필요한 구현만 준비한다. 문서 번호는 착수·호출 순서가 아니다.

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/56-parsingrules/design.md](../../../01-types/56-parsingrules/design.md) | 규격별 판독 설정 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../05-text/01-build_lines/design.md](../../05-text/01-build_lines/design.md) | 방향별 줄·읽기 좌표 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../05-text/01-build_lines/design.md](../../05-text/01-build_lines/design.md) | 실제 호출 결과 대조 | 해당 구현 완료·검증 통과 | 실제 연결 검증 전 |
| [../../05-text/02-join_lines/design.md](../../05-text/02-join_lines/design.md) | 읽기 순서의 줄 연결 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../05-text/02-join_lines/design.md](../../05-text/02-join_lines/design.md) | 실제 호출 결과 대조 | 해당 구현 완료·검증 통과 | 실제 연결 검증 전 |
| [../../05-text/03-inline_neighbors/design.md](../../05-text/03-inline_neighbors/design.md) | 고정폭 식별자의 이웃 판정 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../05-text/03-inline_neighbors/design.md](../../05-text/03-inline_neighbors/design.md) | 실제 행 결합 대조 | 구현·개별 검증 | 연결 검증 전 |
| [../../../01-types/04-issue/design.md](../../../01-types/04-issue/design.md) | 필수 지적 값·대상 정렬·ID 계산 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../02-_has_cell_border/design.md](../02-_has_cell_border/design.md) | 누락된 격자 한 칸의 원문 테두리와 문자 근거 확인 | 계약·선언 | 호출부 작성 전 |
| [../02-_has_cell_border/design.md](../02-_has_cell_border/design.md) | 원문 경계 검사와 일반 셀 배정 연결 | 구현 완료·검증 통과 | 실제 연결 검증 전 |
| [../03-_text_underline/design.md](../03-_text_underline/design.md) | 도형 군과 원래 줄을 대조해 밑줄 영역과 문자 ID를 확인 | 계약·선언 | 호출부 작성 전 |
| [../502-_siis_references/design.md](../502-_siis_references/design.md) | 확정된 참고문헌의 주소로 확인할 줄과 절 번호 | 선언·계약 확정 및 연결 시 구현 검증 | 구현 착수 전·연결 시험 전 |
| [../505-_siis_before_comment/design.md](../505-_siis_before_comment/design.md) | 별도 배경에 있는 굵은 설명 시작과 문헌 주소의 경계 | 선언·계약 확정 및 연결 시 구현 검증 | 구현 착수 전·연결 시험 전 |
| [../03-_text_underline/design.md](../03-_text_underline/design.md) | 독립 도형·설명 배경의 근거 보존과 연결 | 구현 완료·검증 통과 | 실제 연결 검증 전 |
| [../04-_restore_row/design.md](../04-_restore_row/design.md) | 같은 물리 행으로 확인된 줄의 문자를 가로 위치순으로 복원한다. | 계약·선언 | 호출부 작성 전 |
| [../04-_restore_row/design.md](../04-_restore_row/design.md) | 실제 문서의 문자 매핑과 소속을 확인한다. | 구현 완료·검증 통과 | 연결 검증 전 |
| [../06-_assignment_rows/design.md](../06-_assignment_rows/design.md) | 나란히 반복되는 목록의 항목명과 값을 같은 항목으로 연결한다. | 계약·선언 | 호출부 작성 전 |
| [../06-_assignment_rows/design.md](../06-_assignment_rows/design.md) | 실제 문서의 문자 매핑과 소속을 확인한다. | 구현 완료·검증 통과 | 연결 검증 전 |
| [../08-_option_rows/design.md](../08-_option_rows/design.md) | 상위 항목 아래 반복되는 숫자별 하위 목록을 확인한다. | 계약·선언 | 호출부 작성 전 |
| [../08-_option_rows/design.md](../08-_option_rows/design.md) | 실제 문서의 문자 매핑과 소속을 확인한다. | 구현 완료·검증 통과 | 연결 검증 전 |
| [../10-_identifier_row/design.md](../10-_identifier_row/design.md) | 한 행 전체의 원문 순서를 대조한다. | 계약·선언 | 호출부 작성 전 |
| [../10-_identifier_row/design.md](../10-_identifier_row/design.md) | 연속된 원문과 어긋난 반례의 결과를 대조한다. | 구현 완료·검증 통과 | 실제 연결 검증 전 |
| [../12-_explanatory_equality/design.md](../12-_explanatory_equality/design.md) | 등호가 있는 설명문과 수식의 구별 | 계약·선언 | 호출부 작성 전 |
| [../12-_explanatory_equality/design.md](../12-_explanatory_equality/design.md) | 실제 수식·주석 및 후속 줄의 원문을 대조한다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../13-_region_identifier_lines/design.md](../13-_region_identifier_lines/design.md) | 한 셀에 배정된 줄에서만 식별자 순서를 복원한다. | 계약·선언 | 호출부 작성 전 |
| [../13-_region_identifier_lines/design.md](../13-_region_identifier_lines/design.md) | 셀 안과 밖의 줄·머리글·회전·중첩 보존을 대조한다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../16-_tabbed_assignments/design.md](../16-_tabbed_assignments/design.md) | 앞뒤 항목의 실제 공백 위치와 맞는 단독 등호 설명을 연결한다. | 계약·선언 | 호출부 작성 전 |
| [../16-_tabbed_assignments/design.md](../16-_tabbed_assignments/design.md) | 실제 결과와 호출부 연결 대조 | 구현 완료·개별 검증 통과 | 연결 검증 전 |
| [../17-_field_continues/design.md](../17-_field_continues/design.md) | 목록 이름 뒤의 If와 다음 쪽의 같은 이름으로 시작하는 조건문을 확인한다. | 계약·선언 | 호출부 작성 전 |
| [../17-_field_continues/design.md](../17-_field_continues/design.md) | 실제 결과와 호출부 연결 대조 | 구현 완료·개별 검증 통과 | 연결 검증 전 |
| [../18-_cover_groups/design.md](../18-_cover_groups/design.md) | 첫 쪽의 발행 정보 분리 | 계약·선언 | 호출부 작성 전 |
| [../18-_cover_groups/design.md](../18-_cover_groups/design.md) | 발행 정보의 시작점과 빈 줄의 원문 번호를 대조한다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../20-_frame_identifier_lines/design.md](../20-_frame_identifier_lines/design.md) | 그림 근거의 원문 순서 확인 | 계약·선언 | 호출부 작성 전 |
| [../20-_frame_identifier_lines/design.md](../20-_frame_identifier_lines/design.md) | 테두리·글자·근거·캡션·검수 단위 대조 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../341-_method_lines/design.md](../341-_method_lines/design.md) | TCG Core의 한 호출과 응답이 들어 있는 표제 없는 도형에서 실제 근거 행을 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../341-_method_lines/design.md](../341-_method_lines/design.md) | 인쇄 행별 들여쓰기·공백과 호출·응답 글자 전체의 원문 순서 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../345-_comment_band/design.md](../345-_comment_band/design.md) | 한 쪽의 설명 문구와 배경 전체를 대조해 실제 본문 행과 표식을 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../345-_comment_band/design.md](../345-_comment_band/design.md) | 설명 시작·끝 표식과 직사각형 행의 모든 원문 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../21-_cell_note/design.md](../21-_cell_note/design.md) | 같은 열의 제목과 본문을 대조해 값과 주석 번호를 구분한다. | 계약·선언 | 호출부 작성 전 |
| [../21-_cell_note/design.md](../21-_cell_note/design.md) | 셀 본문·근거·매핑과 재읽기 대조 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../22-_closed_row_continues/design.md](../22-_closed_row_continues/design.md) | 닫힌 표의 이어진 데이터 행인지 확인한다. | 계약·선언 | 호출부 작성 전 |
| [../22-_closed_row_continues/design.md](../22-_closed_row_continues/design.md) | 반복 제목과 데이터 행·값·좌표·격자 대조 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../23-_wrapped_token/design.md](../23-_wrapped_token/design.md) | 명칭의 합성 공백을 판별할 원문 표기 집합을 준비한다. | 계약·선언 | 호출부 작성 전 |
| [../23-_wrapped_token/design.md](../23-_wrapped_token/design.md) | 문서 안의 표기와 줄 끝의 대응 확인 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../24-_join_content/design.md](../24-_join_content/design.md) | 각 셀과 일반 문단·목록의 줄을 원문에 대응시킨다. | 계약·선언 | 호출부 작성 전 |
| [../24-_join_content/design.md](../24-_join_content/design.md) | 원문 문자와 합성 공백·매핑·예외 대조 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../25-_flow_continues/design.md](../25-_flow_continues/design.md) | 항목의 첫 본문 위치와 연속한 문장의 두 줄을 대조한다. | 계약·선언 | 호출부 작성 전 |
| [../25-_flow_continues/design.md](../25-_flow_continues/design.md) | 들여쓰기·좌표·글자와 실제 단 분리 대조 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../26-_item_continues/design.md](../26-_item_continues/design.md) | 표식 사이에 쪽을 넘긴 항목의 연속성을 확인한다. | 계약·선언 | 호출부 작성 전 |
| [../26-_item_continues/design.md](../26-_item_continues/design.md) | 본문과 다음 순번·목록 참조·합친 조각 대조 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../27-_row_overflows/design.md](../27-_row_overflows/design.md) | 남은 공간이 부족한 큰 첫 데이터 행을 검사한다. | 계약·선언 | 호출부 작성 전 |
| [../27-_row_overflows/design.md](../27-_row_overflows/design.md) | 두 쪽의 실제 경계와 머리행 대조 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../28-_bit_header/design.md](../28-_bit_header/design.md) | 굵기가 일정한 비트 표의 열 이름을 확인한다. | 계약·선언 | 호출부 작성 전 |
| [../28-_bit_header/design.md](../28-_bit_header/design.md) | 비트 표와 그림 숫자축 대조 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../29-_revision_history/design.md](../29-_revision_history/design.md) | 보조 자료인 개정 이력의 판본과 발행일을 확인한다. | 계약·선언 | 호출부 작성 전 |
| [../29-_revision_history/design.md](../29-_revision_history/design.md) | 이력 표의 행 순서와 머리행 근거 대조 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../30-_legend_bounds/design.md](../30-_legend_bounds/design.md) | 그림 원문과 범례 문자를 나눠 오른쪽 영역을 확장한다. | 계약·선언 | 호출부 작성 전 |
| [../30-_legend_bounds/design.md](../30-_legend_bounds/design.md) | 선 표본·설명·다른 요소의 겹침 대조 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../33-_numbered_tail/design.md](../33-_numbered_tail/design.md) | 표식처럼 보이는 숫자의 앞 문맥을 대조한다. | 계약·선언 | 호출부 작성 전 |
| [../33-_numbered_tail/design.md](../33-_numbered_tail/design.md) | 연도·값·표와 그림 참조 및 실제 순번 대조 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../517-_wrapped_reference/design.md](../517-_wrapped_reference/design.md) | 인쇄와 문맥이 일치하는 본문 인용의 줄바꿈 | 계약·선언 | 호출부 작성 전 |
| [../517-_wrapped_reference/design.md](../517-_wrapped_reference/design.md) | 새 항목과 문장 안의 번호 대조 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../519-_nvm_bullet/design.md](../519-_nvm_bullet/design.md) | 글꼴과 첫 본문 글자의 위치로 기호 목록의 표식을 판독한다. | 호출부 작성 전 계약·선언, 실제 연결 검증 전 구현 완료·개별 검증 통과 | 호출부 작성 전 및 실제 연결 검증 전 |
| [../520-_nvm_list_wrap/design.md](../520-_nvm_list_wrap/design.md) | 본문 줄 간격이 넓은 NVM Command 목록에서 같은 항목의 줄바꿈을 가린다. | 호출부 작성 전 계약·선언, 실제 연결 검증 전 구현 완료·개별 검증 통과 | 호출부 작성 전 및 실제 연결 검증 전 |
| [../521-_nvm_paragraph_break/design.md](../521-_nvm_paragraph_break/design.md) | 세미콜론으로 마친 짧은 줄 뒤의 독립 주석과 목록 도입문을 구분한다. | 호출부 작성 전 계약·선언, 실제 연결 검증 전 구현 완료·개별 검증 통과 | 호출부 작성 전 및 실제 연결 검증 전 |
| [../522-_nvm_type_tail/design.md](../522-_nvm_type_tail/design.md) | 본문에 열거한 보호 유형의 마지막 숫자와 목록 번호를 구별한다. | 호출부 작성 전 계약·선언, 실제 연결 검증 전 구현 완료·개별 검증 통과 | 호출부 작성 전 및 실제 연결 검증 전 |
| [../523-_nvm_lba_header/design.md](../523-_nvm_lba_header/design.md) | 논리 블록의 초기 상태 표에서 첫 칸의 중첩 공백과 실제 열 제목을 구분한다. | 호출부 작성 전 계약·선언, 실제 연결 검증 전 구현 완료·개별 검증 통과 | 호출부 작성 전 및 실제 연결 검증 전 |
| [../524-_nvm_notice_marks/design.md](../524-_nvm_notice_marks/design.md) | 공지면의 링크 두 곳과 소제목 네 곳을 밑줄의 네 변과 원문 순서로 판별한다. | 호출부 작성 전 계약·선언, 실제 연결 검증 전 구현 완료·개별 검증 통과 | 호출부 작성 전 및 실제 연결 검증 전 |
| [../525-_nvm_table_tip/design.md](../525-_nvm_table_tip/design.md) | 표 윗변의 오른쪽 끝에 붙은 짧은 획을 모서리 연결부와 첫 행의 오른쪽 세로선으로 판별한다. | 호출부 작성 전 계약·선언, 실제 연결 검증 전 구현 완료·개별 검증 통과 | 호출부 작성 전 및 실제 연결 검증 전 |
| [../526-_nvm_fraction_bars/design.md](../526-_nvm_fraction_bars/design.md) | 원문 분수선 두 개와 각 그림 후보의 네 변을 독립적으로 대조한다. | 호출부 작성 전 계약·선언, 실제 연결 검증 전 구현 완료·개별 검증 통과 | 호출부 작성 전 및 실제 연결 검증 전 |
| [../527-_nvm_fraction_layout/design.md](../527-_nvm_fraction_layout/design.md) | 분자와 분모 및 가운데 줄과 오른쪽 공백의 인쇄 위치를 대조한다. | 호출부 작성 전 계약·선언, 실제 연결 검증 전 구현 완료·개별 검증 통과 | 호출부 작성 전 및 실제 연결 검증 전 |
| [../528-_nvm_fraction_lines/design.md](../528-_nvm_fraction_lines/design.md) | 한 쪽에서 원문 번호와 글꼴을 대조해 두 분수가 있는 수식의 여섯 줄을 원문 순서로 찾는다. | 호출부 작성 전 계약·선언, 실제 연결 검증 전 구현 완료·개별 검증 통과 | 호출부 작성 전 및 실제 연결 검증 전 |
| [../529-_nvm_fraction_run/design.md](../529-_nvm_fraction_run/design.md) | 확인한 수식 부분을 원문 순서로 잇고 각 조각의 문자와 삽입 공백의 대응을 유지한다. | 호출부 작성 전 계약·선언, 실제 연결 검증 전 구현 완료·개별 검증 통과 | 호출부 작성 전 및 실제 연결 검증 전 |
| [../530-_nvm_parameter_row/design.md](../530-_nvm_parameter_row/design.md) | 정렬된 매개변수 한 행에서 이름과 콜론, 값의 세 시작점과 원문 형식을 대조한다. | 호출부 작성 전 계약·선언, 실제 연결 검증 전 구현 완료·개별 검증 통과 | 호출부 작성 전 및 실제 연결 검증 전 |
| [../531-_nvm_parameter_rows/design.md](../531-_nvm_parameter_rows/design.md) | 쪽 아래 두 매개변수와 쪽 위 여섯 매개변수를 각각 행 간격과 원문 번호로 확인한다. | 호출부 작성 전 계약·선언, 실제 연결 검증 전 구현 완료·개별 검증 통과 | 호출부 작성 전 및 실제 연결 검증 전 |
| [../532-_nvm_drawing_space/design.md](../532-_nvm_drawing_space/design.md) | 도해와 표제 사이에 다른 근거가 있거나 이웃 후보에 연결될 여지가 있는지 확인한다. | 호출부 작성 전 계약·선언, 실제 연결 검증 전 구현 완료·개별 검증 통과 | 호출부 작성 전 및 실제 연결 검증 전 |
| [../533-_nvm_split_imprint/design.md](../533-_nvm_split_imprint/design.md) | 1.0a에서 수식 네 개와 절 제목 및 이웃 문장의 원문과 배치를 한꺼번에 대조한다. | 호출부 작성 전 계약·선언, 실제 연결 검증 전 구현 완료·개별 검증 통과 | 호출부 작성 전 및 실제 연결 검증 전 |
| [../535-_nvm_split_fractions/design.md](../535-_nvm_split_fractions/design.md) | 1.0a의 수식 네 개와 여섯 분수선을 인쇄 화면에서 확인한 네 위치에 대응시킨다. | 호출부 작성 전 계약·선언, 실제 연결 검증 전 구현 완료·개별 검증 통과 | 호출부 작성 전 및 실제 연결 검증 전 |
| [../34-_separate_item/design.md](../34-_separate_item/design.md) | 전면 참조 뒤에 나타난 독립 항목을 구분한다. | 계약·선언 | 호출부 작성 전 |
| [../34-_separate_item/design.md](../34-_separate_item/design.md) | 항목 간 문구·순번·정렬 및 전면 참조 보존 대조 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../35-_distinct_paragraphs/design.md](../35-_distinct_paragraphs/design.md) | 앞부분과 반복 문단에서 독립된 내용을 확인한다. | 계약·선언 | 호출부 작성 전 |
| [../35-_distinct_paragraphs/design.md](../35-_distinct_paragraphs/design.md) | 고지문·이력 제목·동일 문구의 쪽 경계 대조 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../36-_separate_assignments/design.md](../36-_separate_assignments/design.md) | 수치와 설명이 있는 두 목록의 구별 여부를 확인한다. | 계약·선언 | 호출부 작성 전 |
| [../36-_separate_assignments/design.md](../36-_separate_assignments/design.md) | 수치의 항목명·설명·줄 위치 대조 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../37-_roman_successor/design.md](../37-_roman_successor/design.md) | 같은 소속에서 로마 순번을 확인한다. | 계약·선언 | 호출부 작성 전 |
| [../37-_roman_successor/design.md](../37-_roman_successor/design.md) | 목록 표식·구두점·본문 위치 대조 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../38-_nested_lead/design.md](../38-_nested_lead/design.md) | 쪽이 바뀌어 끊긴 하위 목록 도입부를 판정한다. | 계약·선언 | 호출부 작성 전 |
| [../38-_nested_lead/design.md](../38-_nested_lead/design.md) | 상위 항목과 다음 쪽 도입부 및 하위 순번 대조 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../39-_reference_labels/design.md](../39-_reference_labels/design.md) | 참고문헌 절의 정렬된 순번을 확인한다. | 계약·선언 | 호출부 작성 전 |
| [../39-_reference_labels/design.md](../39-_reference_labels/design.md) | 표식별 항목 분리와 다음 줄 이어짐 및 인용 보존 대조 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../40-_uid_wrap/design.md](../40-_uid_wrap/design.md) | 두 줄의 UID와 끝 공백 조각을 확인한다. | 계약·선언 | 호출부 작성 전 |
| [../40-_uid_wrap/design.md](../40-_uid_wrap/design.md) | 여덟 바이트의 원문 및 쪽 경계 대조 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../41-_inline_reference/design.md](../41-_inline_reference/design.md) | 미연결 캡션의 앞 문장 문맥과 배치를 확인한다. | 계약·선언 | 호출부 작성 전 |
| [../41-_inline_reference/design.md](../41-_inline_reference/design.md) | 도해의 연결 후보·본문 참조·다음 목록 대조 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../44-_message_flow/design.md](../44-_message_flow/design.md) | 선과 충돌한 도해의 메시지 흐름을 대조한다. | 계약·선언 | 호출부 작성 전 |
| [../44-_message_flow/design.md](../44-_message_flow/design.md) | 참여자·화살촉·범례·격자·표제의 대응 확인 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../45-_flow_bounds/design.md](../45-_flow_bounds/design.md) | 제목이 잘리는 그림의 경계를 확인한다. | 계약·선언 | 호출부 작성 전 |
| [../45-_flow_bounds/design.md](../45-_flow_bounds/design.md) | 제목의 원문·범위와 주변 문자·겹침 대조 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../47-_split_term/design.md](../47-_split_term/design.md) | 같은 문단의 온전한 용어와 대조한다. | 계약·선언 | 호출부 작성 전 |
| [../47-_split_term/design.md](../47-_split_term/design.md) | 반복되는 용어·앞뒤 문장·쪽 경계 배치 대조 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../49-_ruled_columns/design.md](../49-_ruled_columns/design.md) | 전체 경계가 있는 격자의 내부 열을 대조한다. | 계약·선언 | 호출부 작성 전 |
| [../49-_ruled_columns/design.md](../49-_ruled_columns/design.md) | 원래 수직선·가로선·모서리와 셀의 문자 소속 대조 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../50-_rounded_frames/design.md](../50-_rounded_frames/design.md) | 서로 붙은 첨자 배경에서 모서리와 직선이 닫힌 상자를 찾는다. | 계약·선언 | 호출부 작성 전 |
| [../50-_rounded_frames/design.md](../50-_rounded_frames/design.md) | 곡선·직선의 개수와 좌표 대응 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../52-_script_frames/design.md](../52-_script_frames/design.md) | 붙어 있는 배경과 첨자 표기의 각 부분을 대조한다. | 계약·선언 | 호출부 작성 전 |
| [../52-_script_frames/design.md](../52-_script_frames/design.md) | 첨자와 각 배경의 위치 관계 대조 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../53-_frame_candidate/design.md](../53-_frame_candidate/design.md) | 밑과 지수의 배경을 중첩 표로 중복 추정한 경우를 식별한다. | 계약·선언 | 호출부 작성 전 |
| [../53-_frame_candidate/design.md](../53-_frame_candidate/design.md) | 두 칸으로 오인한 배경과 실제 중첩 표 구별 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../55-_script_cell/design.md](../55-_script_cell/design.md) | 한 셀의 원문 문자 순서와 첨자·줄바꿈 위치를 함께 복원한다. | 계약·선언 | 호출부 작성 전 |
| [../55-_script_cell/design.md](../55-_script_cell/design.md) | 셀의 줄·첨자와 매핑 보존 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../56-_script_grid/design.md](../56-_script_grid/design.md) | 온전한 격자의 한 본문 셀에서 첨자 배경과 원문 전체를 대조한다. | 계약·선언 | 호출부 작성 전 |
| [../56-_script_grid/design.md](../56-_script_grid/design.md) | 부모 표의 격자와 원문 순서 확인 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../58-_field_description/design.md](../58-_field_description/design.md) | 고정 값을 지정하는 설명이 같은 쪽의 인접한 한 줄과 이어지는지 확인한다. | 계약·선언 | 호출부 작성 전 |
| [../58-_field_description/design.md](../58-_field_description/design.md) | 필드 값·수식 구분과 원문 연결 대조 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../59-_footer_rules/design.md](../59-_footer_rules/design.md) | 쪽 번호 위의 같은 자리에 반복되는 꼬리말 구분선의 네 변을 확인한다. | 계약·선언 | 호출부 작성 전 |
| [../59-_footer_rules/design.md](../59-_footer_rules/design.md) | 하단 구분선의 반복·쪽 번호와 보존한 근거 대조 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../62-_inline_spacing/design.md](../62-_inline_spacing/design.md) | 본문과 표 셀에서 코드 배경 옆의 문장부호·필드 이름·이진수 복수형에 삽입된 공백을 확인한다. | 계약·선언 | 호출부 작성 전 |
| [../62-_inline_spacing/design.md](../62-_inline_spacing/design.md) | 행 안의 배경 경계와 문자별 매핑 대조 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../63-_inline_flow/design.md](../63-_inline_flow/design.md) | 다음 줄의 코드 배경이 앞줄 왼쪽에 맞춰진 미완 문장을 확인한다. | 계약·선언 | 호출부 작성 전 |
| [../63-_inline_flow/design.md](../63-_inline_flow/design.md) | 코드 배경의 들여쓰기와 앞 문장의 연속성 확인 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../64-_inset_item/design.md](../64-_inset_item/design.md) | 여백 번호가 끼어 있는 목록 표식을 앞 항목의 설명과 구별한다. | 계약·선언 | 호출부 작성 전 |
| [../64-_inset_item/design.md](../64-_inset_item/design.md) | 여백 숫자와 목록 표식 및 도입 참조 대조 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../65-_distinct_algorithms/design.md](../65-_distinct_algorithms/design.md) | 표제와 첫 필드가 서로 다른 알고리즘을 나타내는 구조 표를 구분한다. | 계약·선언 | 호출부 작성 전 |
| [../65-_distinct_algorithms/design.md](../65-_distinct_algorithms/design.md) | 표제와 종류 필드 및 별개의 표 근거 대조 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../68-_inline_return/design.md](../68-_inline_return/design.md) | 코드로 시작한 미완 문장이 본문 왼쪽 위치에서 이어지는지 확인한다. | 계약·선언 | 호출부 작성 전 |
| [../68-_inline_return/design.md](../68-_inline_return/design.md) | 코드 배경 다음의 행과 명칭 대조 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../71-_hanging_item/design.md](../71-_hanging_item/design.md) | 글머리표나 번호 뒤의 본문에 맞춰 줄을 바꾼 미완 목록을 확인한다. | 계약·선언 | 호출부 작성 전 |
| [../71-_hanging_item/design.md](../71-_hanging_item/design.md) | 목록과 뒤 문단의 들여쓰기·행 간격 대조 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../72-_numbered_example/design.md](../72-_numbered_example/design.md) | 명시된 항목 수만큼 순번이 끝난 뒤 예시 도해로 넘어가는지 확인한다. | 계약·선언 | 호출부 작성 전 |
| [../72-_numbered_example/design.md](../72-_numbered_example/design.md) | 숫자 목록 완결과 도해 속 메시지 대조 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../75-_framed_formula/design.md](../75-_framed_formula/design.md) | 둥근 배경에 놓인 독립 식의 원문과 글꼴·위치·구문을 확인한다. | 계약·선언 | 호출부 작성 전 |
| [../75-_framed_formula/design.md](../75-_framed_formula/design.md) | 배경 속 독립 식과 호출 구문 판정 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../76-_formula_intro/design.md](../76-_formula_intro/design.md) | 번호가 있는 도입 항목과 식 및 변수 설명의 경계를 확인한다. | 계약·선언 | 호출부 작성 전 |
| [../76-_formula_intro/design.md](../76-_formula_intro/design.md) | 번호 목록·독립 식·변수 설명 참조 대조 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../77-_inline_field/design.md](../77-_inline_field/design.md) | 본문 중간에 배경으로 구별한 필드 값이나 비교와 독립 수식을 구분한다. | 계약·선언 | 호출부 작성 전 |
| [../77-_inline_field/design.md](../77-_inline_field/design.md) | 코드 배경 안 필드와 주변 문구 대조 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../79-_list_subscript/design.md](../79-_list_subscript/design.md) | 괄호 안에서 별도 줄로 떨어진 목록의 아래첨자를 복원한다. | 계약·선언 | 호출부 작성 전 |
| [../79-_list_subscript/design.md](../79-_list_subscript/design.md) | 괄호 속 아래첨자의 원문 순서 및 위치 대조 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../86-_band_pairs/design.md](../86-_band_pairs/design.md) | 조건절과 같은 주어를 다음 쪽에서 반복하는 전폭 배경의 쌍을 확인한다. | 계약·선언 | 호출부 작성 전 |
| [../86-_band_pairs/design.md](../86-_band_pairs/design.md) | 전폭 문단의 줄별 배경과 쪽 경계 조건 대조 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../91-_byte_offset/design.md](../91-_byte_offset/design.md) | 해당 설명 칸의 행에서 단일 바이트 위치를 확인한다. | 계약·선언 | 호출부 작성 전 |
| [../91-_byte_offset/design.md](../91-_byte_offset/design.md) | 별도 표가 들어간 설명 칸의 바이트 위치 확인 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../92-_nested_bits/design.md](../92-_nested_bits/design.md) | 설명 칸과 같은 오른쪽·아래쪽 경계를 갖는 비트 표를 구분한다. | 계약·선언 | 호출부 작성 전 |
| [../92-_nested_bits/design.md](../92-_nested_bits/design.md) | 공유 변이 있는 1바이트 비트 표의 구분 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../356-_noted_inset/design.md](../356-_noted_inset/design.md) | 여백 메모가 안쪽 표를 가리킬 때 거기에 겹친 빈 영역과 실제 두 격자를 구별한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../356-_noted_inset/design.md](../356-_noted_inset/design.md) | 빈 영역과 반복 참조, 안팎 두 표의 인쇄 경계 및 원문 순번 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../447-_firmware_inset/design.md](../447-_firmware_inset/design.md) | 갱신 능력의 격자 한 곳을 바깥 2행 5열과 아래 겹선이 다른 비트 표 6행 2열로 나눈다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../447-_firmware_inset/design.md](../447-_firmware_inset/design.md) | 갱신 능력의 격자 한 곳을 바깥 2행 5열과 아래 겹선이 다른 비트 표 6행 2열로 나눈다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../452-_touching_inset/design.md](../452-_touching_inset/design.md) | 완료 사건과 상태 설정 표에서 안팎의 열과 밑변이 한 좌표에 잡힌 16칸을 실제 겹선으로 분리한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../452-_touching_inset/design.md](../452-_touching_inset/design.md) | 완료 사건과 상태 설정 표에서 안팎의 열과 밑변이 한 좌표에 잡힌 16칸을 실제 겹선으로 분리한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../456-_status_inset/design.md](../456-_status_inset/design.md) | 완료 사건의 상태 정보에서 설명 세 칸만 잡힌 표 후보를 같은 위치의 비트 표로 복원한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../456-_status_inset/design.md](../456-_status_inset/design.md) | 완료 사건의 상태 정보에서 설명 세 칸만 잡힌 표 후보를 같은 위치의 비트 표로 복원한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../463-_continued_columns/design.md](../463-_continued_columns/design.md) | 다음 쪽에 같은 표제와 머리가 반복되며 꼬리선과 분리할 수 있는 마지막 표의 칸을 돌려준다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../463-_continued_columns/design.md](../463-_continued_columns/design.md) | 다음 쪽에 같은 표제와 머리가 반복되며 꼬리선과 분리할 수 있는 마지막 표의 칸을 돌려준다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../465-_namespace_inset/design.md](../465-_namespace_inset/design.md) | NSID 유형 그림에서 안쪽 막대와 상태도를 대조하고 원래 겹선 안 표기를 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../465-_namespace_inset/design.md](../465-_namespace_inset/design.md) | NSID 유형 그림에서 안쪽 막대와 상태도를 대조하고 원래 겹선 안 표기를 확인한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../468-_objective_header/design.md](../468-_objective_header/design.md) | 다섯 열의 첫 칸과 마지막 칸 아래에 같은 세로 병합 두 개가 있을 때 끝 머리의 누락을 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../468-_objective_header/design.md](../468-_objective_header/design.md) | 다섯 열의 첫 칸과 마지막 칸 아래에 같은 세로 병합 두 개가 있을 때 끝 머리의 누락을 확인한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../470-_request_header/design.md](../470-_request_header/design.md) | PCIe 명령 요청 표의 일곱 행과 다음 쪽 네 행을 대조해 빠진 머리 한 칸을 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../470-_request_header/design.md](../470-_request_header/design.md) | PCIe 명령 요청 표의 일곱 행과 다음 쪽 네 행을 대조해 빠진 머리 한 칸을 확인한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../472-_udid_insets/design.md](../472-_udid_insets/design.md) | SMBus UDID의 표제와 앞·뒷부분의 후보 및 인쇄 원문을 대조해 하위 표를 구한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../472-_udid_insets/design.md](../472-_udid_insets/design.md) | SMBus UDID의 표제와 앞·뒷부분의 후보 및 인쇄 원문을 대조해 하위 표를 구한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../474-_mi_response_insets/design.md](../474-_mi_response_insets/design.md) | 비동기 사건별 정보 표와 주파수 응답의 비트·값 격자 대조 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../474-_mi_response_insets/design.md](../474-_mi_response_insets/design.md) | 비동기 사건별 정보 표와 주파수 응답의 비트·값 격자 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../14-mi_tables/25-response_bits/design.md](../../14-mi_tables/25-response_bits/design.md) | 3행으로 검출된 설명 열과 비트 열의 선·원문 대조 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../14-mi_tables/25-response_bits/design.md](../../14-mi_tables/25-response_bits/design.md) | 3행으로 검출된 설명 열과 비트 열의 선·원문 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../475-_event_id_header/design.md](../475-_event_id_header/design.md) | 두 줄 사건 ID 머리글의 합성 공백 판정 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../475-_event_id_header/design.md](../475-_event_id_header/design.md) | 두 줄 사건 ID 머리글의 합성 공백 판정 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../93-_byte_definition/design.md](../93-_byte_definition/design.md) | 별도 형제 표가 한 바이트의 모든 비트 또는 값을 설명하는지 확인한다. | 계약·선언 | 호출부 작성 전 |
| [../93-_byte_definition/design.md](../93-_byte_definition/design.md) | 다른 설명 칸에 있는 표의 비트·값 전체 대조 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../95-_timing_continues/design.md](../95-_timing_continues/design.md) | 시간 매개변수 표의 최대 대기 시간 행이 다음 쪽으로 넘어간 근거를 확인한다. | 계약·선언 | 호출부 작성 전 |
| [../95-_timing_continues/design.md](../95-_timing_continues/design.md) | 이전 대기 시간 행과 다음 쪽 최대 대기 시간 행의 연속성 확인 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../102-_capsule_bounds/design.md](../102-_capsule_bounds/design.md) | 한 캡션에 속한 한두 개의 캡슐 도해와 치수선을 한 영역으로 묶는다. | 계약·선언 | 호출부 작성 전 |
| [../102-_capsule_bounds/design.md](../102-_capsule_bounds/design.md) | 캡슐 도해와 치수선 및 눈금의 전체 범위 확인 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../108-_namespace_bounds/design.md](../108-_namespace_bounds/design.md) | NSID 유형의 막대와 중괄호, 상태 관계도가 차지하는 영역을 확인한다. | 계약·선언 | 호출부 작성 전 |
| [../108-_namespace_bounds/design.md](../108-_namespace_bounds/design.md) | 유형 막대와 두 상태의 연결·표기 및 여백 확인 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../110-_header_text/design.md](../110-_header_text/design.md) | CNS 위 첨자와 앞뒤 공백을 직접 원래 칸의 조각·매핑으로 만든다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../110-_header_text/design.md](../110-_header_text/design.md) | 머리칸의 실제 글자·위 첨자·마지막 공백 연결 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../111-_header_cell/design.md](../111-_header_cell/design.md) | 머리행의 다른 줄로 빠진 위첨자 숫자를 원래 글자 사이로 되돌린다. | 계약·선언 | 호출부 작성 전 |
| [../111-_header_cell/design.md](../111-_header_cell/design.md) | 머리행의 분리된 숫자 위치와 원문 매핑 확인 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../113-_page_paragraphs/design.md](../113-_page_paragraphs/design.md) | 반복 구분선과 남은 줄 폭으로 쪽 경계의 두 문단이 독립인지 확인한다. | 계약·선언 | 호출부 작성 전 |
| [../113-_page_paragraphs/design.md](../113-_page_paragraphs/design.md) | 연속된 쪽의 구분선과 양쪽 정렬 문단에서 실제 남은 공간 대조 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../114-_group_headings/design.md](../114-_group_headings/design.md) | 전체 열에 걸친 분류 행과 실제 열 이름을 구분한다. | 계약·선언 | 호출부 작성 전 |
| [../114-_group_headings/design.md](../114-_group_headings/design.md) | 전체 폭 분류 행과 반복 열 이름 구분 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../115-_table_baseline/design.md](../115-_table_baseline/design.md) | 표 아래에서 마지막 한 칸의 테두리와 맞닿은 가로선을 대조한다. | 계약·선언 | 호출부 작성 전 |
| [../115-_table_baseline/design.md](../115-_table_baseline/design.md) | 표 아래에서 같은 두께로 닫힌 두 선의 위치 확인 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../116-_padded_heading/design.md](../116-_padded_heading/design.md) | Bits 머리 칸에서 이중으로 칠한 배경의 네 변과 여백을 확인한다. | 계약·선언 | 호출부 작성 전 |
| [../116-_padded_heading/design.md](../116-_padded_heading/design.md) | 비트 머리 칸의 이중 배경과 안쪽 표기 확인 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../118-_raised_note/design.md](../118-_raised_note/design.md) | 표 본문의 명칭 끝에 올라간 번호를 원문 순서로 복원한다. | 계약·선언 | 호출부 작성 전 |
| [../118-_raised_note/design.md](../118-_raised_note/design.md) | 본문 명칭과 위첨자 번호의 원문 순서 대조 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../119-_column_spaces/design.md](../119-_column_spaces/design.md) | 세로 제목의 원문 끝 공백이 다음 분류 행에 배정되었는지 확인한다. | 계약·선언 | 호출부 작성 전 |
| [../119-_column_spaces/design.md](../119-_column_spaces/design.md) | 세로 제목 끝 공백 네 곳의 위치 대조 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../120-_reservation_header/design.md](../120-_reservation_header/design.md) | 예약별 명령 처리 표의 두 머리행과 본문의 명령 분류를 구분한다. | 계약·선언 | 호출부 작성 전 |
| [../120-_reservation_header/design.md](../120-_reservation_header/design.md) | 예약별 명령 표의 두 머리행과 세 분류명 확인 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../412-_reservation_group/design.md](../412-_reservation_group/design.md) | 분할한 예약 표의 표제·격자·머리와 분류 행이 명령 내용까지 일치할 때 시작 분류를 구한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../412-_reservation_group/design.md](../412-_reservation_group/design.md) | 분할한 예약 표의 표제·격자·머리와 분류 행이 명령 내용까지 일치할 때 시작 분류를 구한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../124-_word_tables/design.md](../124-_word_tables/design.md) | 추출 중 한 경계로 묶인 바이트 표와 두 바이트 값 표를 분리한다. | 계약·선언 | 호출부 작성 전 |
| [../124-_word_tables/design.md](../124-_word_tables/design.md) | 서로 다른 두 우변과 바이트·값 표의 복원 확인 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../125-_scale_frame/design.md](../125-_scale_frame/design.md) | 두 행의 눈금 그림 오른쪽에서 격자가 놓친 닫힌 테두리를 확인한다. | 계약·선언 | 호출부 작성 전 |
| [../125-_scale_frame/design.md](../125-_scale_frame/design.md) | 두 줄 눈금의 오른쪽 테두리 전체 위치 대조 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../66-_inline_gap/design.md](../66-_inline_gap/design.md) | 필드 설명의 양쪽 간격 및 별도 선 확인 | 계약·선언 | 호출부 작성 전 |
| [../66-_inline_gap/design.md](../66-_inline_gap/design.md) | 배경 곁의 수평선과 세로선 차단 검사 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../127-_grid_sides/design.md](../127-_grid_sides/design.md) | 완전한 격자의 양끝을 두른 선만 별도 도형 후보에서 가려낸다. | 계약·선언 | 호출부 작성 전 |
| [../127-_grid_sides/design.md](../127-_grid_sides/design.md) | 완전한 격자의 양끝을 두른 선만 별도 도형 후보에서 가려낸다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../130-_atom_grid/design.md](../130-_atom_grid/design.md) | 비트 행의 열과 각 필드의 병합 범위를 대조해 Atom 표의 칸 경계를 복원한다. | 계약·선언 | 호출부 작성 전 |
| [../130-_atom_grid/design.md](../130-_atom_grid/design.md) | 비트 행의 열과 각 필드의 병합 범위를 대조해 Atom 표의 칸 경계를 복원한다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../134-_bit_column/design.md](../134-_bit_column/design.md) | 별도 후보에 비트 번호만 남은 중첩 표에서 오른쪽 설명 열을 복원한다. | 계약·선언 | 호출부 작성 전 |
| [../134-_bit_column/design.md](../134-_bit_column/design.md) | 별도 후보에 비트 번호만 남은 중첩 표에서 오른쪽 설명 열을 복원한다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../137-_command_diagram/design.md](../137-_command_diagram/design.md) | 위쪽 눈금과 오른쪽 바이트 끝 표기까지 포함한 명령 도해의 경계를 정한다. | 계약·선언 | 호출부 작성 전 |
| [../137-_command_diagram/design.md](../137-_command_diagram/design.md) | 위쪽 눈금과 오른쪽 바이트 끝 표기까지 포함한 명령 도해의 경계를 정한다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../138-_drawing_space/design.md](../138-_drawing_space/design.md) | 도해가 판면 안에 있고 위쪽 단독 표제까지 다른 내용과 충돌하지 않는지 확인한다. | 계약·선언 | 호출부 작성 전 |
| [../138-_drawing_space/design.md](../138-_drawing_space/design.md) | 도해가 판면 안에 있고 위쪽 단독 표제까지 다른 내용과 충돌하지 않는지 확인한다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../139-_drawing_extent/design.md](../139-_drawing_extent/design.md) | 그림에 포함할 원문과 경계 여유 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../139-_drawing_extent/design.md](../139-_drawing_extent/design.md) | 그림에 포함할 원문과 경계 여유 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../12-base_figures/05-queue_definition/design.md](../../12-base_figures/05-queue_definition/design.md) | 두 가지 큐 정의의 표제와 상태·선이 일치할 때 그림 안의 원문 문자를 정렬해 제공한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../12-base_figures/05-queue_definition/design.md](../../12-base_figures/05-queue_definition/design.md) | 두 가지 큐 정의의 표제와 상태·선이 일치할 때 그림 안의 원문 문자를 정렬해 제공한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../12-base_figures/09-round_robin/design.md](../../12-base_figures/09-round_robin/design.md) | 라운드 로빈 중재의 네 큐와 화살표, 왼쪽 이름을 모두 담는 문자 집합을 얻는다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../12-base_figures/09-round_robin/design.md](../../12-base_figures/09-round_robin/design.md) | 라운드 로빈 중재의 네 큐와 화살표, 왼쪽 이름을 모두 담는 문자 집합을 얻는다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../12-base_figures/14-sgl_read/design.md](../../12-base_figures/14-sgl_read/design.md) | SGL 읽기 예시의 인쇄 표제와 모든 상자·주변 이름·연결선이 대응하면 원문 문자를 돌려준다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../12-base_figures/14-sgl_read/design.md](../../12-base_figures/14-sgl_read/design.md) | SGL 읽기 예시의 인쇄 표제와 모든 상자·주변 이름·연결선이 대응하면 원문 문자를 돌려준다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../12-base_figures/18-admin_controller/design.md](../../12-base_figures/18-admin_controller/design.md) | 단일 관리 컨트롤러 표제와 연결선에 맞는 원문 글자를 포트부터 모은다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../12-base_figures/18-admin_controller/design.md](../../12-base_figures/18-admin_controller/design.md) | 단일 관리 컨트롤러 표제와 연결선에 맞는 원문 글자를 포트부터 모은다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../12-base_figures/22-storage_hierarchy/design.md](../../12-base_figures/22-storage_hierarchy/design.md) | 여러 회수 그룹을 나타내는 저장 계층의 겹선과 모든 이름이 맞으면 도해의 원문을 구한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../12-base_figures/22-storage_hierarchy/design.md](../../12-base_figures/22-storage_hierarchy/design.md) | 여러 회수 그룹을 나타내는 저장 계층의 겹선과 모든 이름이 맞으면 도해의 원문을 구한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../12-base_figures/28-utf_processing/design.md](../../12-base_figures/28-utf_processing/design.md) | UTF-8 입력 처리에서 표로 잡힌 두 설명과 내부 표기가 실제 인쇄한 그림에 속하면 글자를 돌려준다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../12-base_figures/28-utf_processing/design.md](../../12-base_figures/28-utf_processing/design.md) | UTF-8 입력 처리에서 표로 잡힌 두 설명과 내부 표기가 실제 인쇄한 그림에 속하면 글자를 돌려준다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../12-base_figures/33-write_after_write/design.md](../../12-base_figures/33-write_after_write/design.md) | 연속 쓰기 그림의 이름과 장치 사이의 명령 순서, 텍스트 표의 줄을 대조해 그림 문자를 구한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../12-base_figures/33-write_after_write/design.md](../../12-base_figures/33-write_after_write/design.md) | 연속 쓰기 그림의 이름과 장치 사이의 명령 순서, 텍스트 표의 줄을 대조해 그림 문자를 구한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../12-base_figures/38-migration_naming/design.md](../../12-base_figures/38-migration_naming/design.md) | 컨트롤러 이동 예시에서 두 서브시스템 이름 및 설명과 그림의 원문 획을 확인해 소속 문자를 결정한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../12-base_figures/38-migration_naming/design.md](../../12-base_figures/38-migration_naming/design.md) | 컨트롤러 이동 예시에서 두 서브시스템 이름 및 설명과 그림의 원문 획을 확인해 소속 문자를 결정한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../12-base_figures/44-shadow_read/design.md](../../12-base_figures/44-shadow_read/design.md) | 그림자 35개가 겹친 SGL 읽기 예시에서 상자와 화살표, 필드 및 설명의 원문을 구한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../12-base_figures/44-shadow_read/design.md](../../12-base_figures/44-shadow_read/design.md) | 그림자 35개가 겹친 SGL 읽기 예시에서 상자와 화살표, 필드 및 설명의 원문을 구한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../12-base_figures/54-discovery_sequence/design.md](../../12-base_figures/54-discovery_sequence/design.md) | 검색 서비스 이름 조회 그림의 표제와 두 열, 순번 및 오른쪽 설명을 대조해 그림 문자를 얻는다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../12-base_figures/54-discovery_sequence/design.md](../../12-base_figures/54-discovery_sequence/design.md) | 검색 서비스 이름 조회 그림의 표제와 두 열, 순번 및 오른쪽 설명을 대조해 그림 문자를 얻는다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../12-base_figures/60-exported_subsystem/design.md](../../12-base_figures/60-exported_subsystem/design.md) | 내보낸 하위 시스템의 컨트롤러 방식과 이름공간, 세로 설정 이름과 선이 맞는 경우 그림 문자를 반환한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../12-base_figures/60-exported_subsystem/design.md](../../12-base_figures/60-exported_subsystem/design.md) | 내보낸 하위 시스템의 컨트롤러 방식과 이름공간, 세로 설정 이름과 선이 맞는 경우 그림 문자를 반환한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../12-base_figures/65-personality_example/design.md](../../12-base_figures/65-personality_example/design.md) | 세 설정 예시에서 표로 검출된 네 칸과 이미지·설명·범례가 모두 맞으면 한 그림의 원문을 반환한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../12-base_figures/65-personality_example/design.md](../../12-base_figures/65-personality_example/design.md) | 세 설정 예시에서 표로 검출된 네 칸과 이미지·설명·범례가 모두 맞으면 한 그림의 원문을 반환한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../12-base_figures/70-queue_creation/design.md](../../12-base_figures/70-queue_creation/design.md) | 큐 생성 순서도의 양쪽 이름과 설명이 여덟 연결선과 함께 인쇄된 경우 전체 그림 문자를 반환한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../12-base_figures/70-queue_creation/design.md](../../12-base_figures/70-queue_creation/design.md) | 큐 생성 순서도의 양쪽 이름과 설명이 여덟 연결선과 함께 인쇄된 경우 전체 그림 문자를 반환한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../12-base_figures/77-placement_model/design.md](../../12-base_figures/77-placement_model/design.md) | 배치 그림에서 명령과 세 핸들, 네 회수 그룹 및 17개 격자 후보의 대응을 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../12-base_figures/77-placement_model/design.md](../../12-base_figures/77-placement_model/design.md) | 배치 그림에서 명령과 세 핸들, 네 회수 그룹 및 17개 격자 후보의 대응을 확인한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../13-mi_figures/06-timing_example/design.md](../../13-mi_figures/06-timing_example/design.md) | 전원 표시 두 줄이 표로 검출된 가동 시간 예시에서 상태와 범례까지 원문 문자를 구한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../13-mi_figures/06-timing_example/design.md](../../13-mi_figures/06-timing_example/design.md) | 전원 표시 두 줄이 표로 검출된 가동 시간 예시에서 상태와 범례까지 원문 문자를 구한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../13-mi_figures/15-event_example/design.md](../../13-mi_figures/15-event_example/design.md) | 두 알림 시간축에서 사건 번호를 잇는 한 줄의 표 후보와 실제 구간·설명의 관계를 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../13-mi_figures/15-event_example/design.md](../../13-mi_figures/15-event_example/design.md) | 두 알림 시간축에서 사건 번호를 잇는 한 줄의 표 후보와 실제 구간·설명의 관계를 확인한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../13-mi_figures/20-fixed_message/design.md](../../13-mi_figures/20-fixed_message/design.md) | 고정 길이 메시지의 도형·표기·세 행과 바이트 위치 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../13-mi_figures/20-fixed_message/design.md](../../13-mi_figures/20-fixed_message/design.md) | 고정 길이 메시지의 도형·표기·세 행과 바이트 위치 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../135-_command_axis/design.md](../135-_command_axis/design.md) | 위쪽 눈금의 32개 숫자와 바이트 경계 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../135-_command_axis/design.md](../135-_command_axis/design.md) | 위쪽 눈금의 32개 숫자와 바이트 경계 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../142-_device_diagram/design.md](../142-_device_diagram/design.md) | 계층도와 장치 구성도에서 전체 원문 글자와 외곽선을 포함한 그림 좌표를 구한다. | 계약·선언 | 호출부 작성 전 |
| [../142-_device_diagram/design.md](../142-_device_diagram/design.md) | 계층도와 장치 구성도에서 전체 원문 글자와 외곽선을 포함한 그림 좌표를 구한다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../145-_port_diagram/design.md](../145-_port_diagram/design.md) | 포트 구성도에서 위쪽 이름과 도메인의 통신 경계 범례까지 포함한 영역을 구한다. | 계약·선언 | 호출부 작성 전 |
| [../145-_port_diagram/design.md](../145-_port_diagram/design.md) | 포트 구성도에서 위쪽 이름과 도메인의 통신 경계 범례까지 포함한 영역을 구한다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../146-_drawing_label/design.md](../146-_drawing_label/design.md) | 확인된 구성도 안에서 굵은 장치명과 기능 이름을 별도 표제와 구별한다. | 계약·선언 | 호출부 작성 전 |
| [../146-_drawing_label/design.md](../146-_drawing_label/design.md) | 확인된 구성도 안에서 굵은 장치명과 기능 이름을 별도 표제와 구별한다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../149-_example_chart/design.md](../149-_example_chart/design.md) | 큐 대응과 온도 변화의 두 예시 그림에서 도해 전체를 담는 영역을 확인한다. | 계약·선언 | 호출부 작성 전 |
| [../149-_example_chart/design.md](../149-_example_chart/design.md) | 큐 대응과 온도 변화의 두 예시 그림에서 도해 전체를 담는 영역을 확인한다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../152-_telemetry_area/design.md](../152-_telemetry_area/design.md) | 테두리에 포함된 텔레메트리 표제를 분리하고 주석을 포함한 그림을 확인한다. | 계약·선언 | 호출부 작성 전 |
| [../152-_telemetry_area/design.md](../152-_telemetry_area/design.md) | 테두리에 포함된 텔레메트리 표제를 분리하고 주석을 포함한 그림을 확인한다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../155-_split_reference/design.md](../155-_split_reference/design.md) | 두 쪽에서 나뉜 괄호 속 절 참조가 고유한 본문 제목을 가리키는지 확인한다. | 계약·선언 | 호출부 작성 전 |
| [../155-_split_reference/design.md](../155-_split_reference/design.md) | 두 쪽에서 나뉜 괄호 속 절 참조가 고유한 본문 제목을 가리키는지 확인한다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../156-_listed_figure/design.md](../156-_listed_figure/design.md) | 완결된 목록의 네임스페이스 이름과 바로 다음 쪽에 예고된 그림을 대조한다. | 계약·선언 | 호출부 작성 전 |
| [../156-_listed_figure/design.md](../156-_listed_figure/design.md) | 완결된 목록의 네임스페이스 이름과 바로 다음 쪽에 예고된 그림을 대조한다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../159-_layer_area/design.md](../159-_layer_area/design.md) | 오른쪽에 별도로 떨어진 계층 화살표와 글자를 본체에 포함한다. | 계약·선언 | 호출부 작성 전 |
| [../159-_layer_area/design.md](../159-_layer_area/design.md) | 오른쪽에 별도로 떨어진 계층 화살표와 글자를 본체에 포함한다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../161-_framed_ports/design.md](../161-_framed_ports/design.md) | 겹친 외곽선 안에 포트와 범례가 있는 도메인 및 네임스페이스 그림을 확인한다. | 계약·선언 | 호출부 작성 전 |
| [../161-_framed_ports/design.md](../161-_framed_ports/design.md) | 겹친 외곽선 안에 포트와 범례가 있는 도메인 및 네임스페이스 그림을 확인한다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../162-_message_grid/design.md](../162-_message_grid/design.md) | PCIe 요청 표에서 32비트의 필드 두 행과 이어지는 전체 폭 다섯 행을 확인한다. | 계약·선언 | 호출부 작성 전 |
| [../162-_message_grid/design.md](../162-_message_grid/design.md) | PCIe 요청 표에서 32비트의 필드 두 행과 이어지는 전체 폭 다섯 행을 확인한다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../163-_message_frame/design.md](../163-_message_frame/design.md) | 판독된 요청 표의 위쪽 비트 눈금과 오른쪽 바이트 표기를 포함한 바깥 범위를 구한다. | 계약·선언 | 호출부 작성 전 |
| [../163-_message_frame/design.md](../163-_message_frame/design.md) | 판독된 요청 표의 위쪽 비트 눈금과 오른쪽 바이트 표기를 포함한 바깥 범위를 구한다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../169-_placement_diagram/design.md](../169-_placement_diagram/design.md) | 단위 위치와 핸들의 연결선을 대조해 데이터 배치도 전체 범위를 정한다. | 계약·선언 | 호출부 작성 전 |
| [../169-_placement_diagram/design.md](../169-_placement_diagram/design.md) | 단위 위치와 핸들의 연결선을 대조해 데이터 배치도 전체 범위를 정한다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../174-_numbered_anchor/design.md](../174-_numbered_anchor/design.md) | 같은 기준선에서 큰 여백을 사이에 두고 분리된 절 번호와 제목을 한 원문 근거로 묶는다. | 계약·선언 | 호출부 작성 전 |
| [../174-_numbered_anchor/design.md](../174-_numbered_anchor/design.md) | 같은 기준선에서 큰 여백을 사이에 두고 분리된 절 번호와 제목을 한 원문 근거로 묶는다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../175-_tiled_figure/design.md](../175-_tiled_figure/design.md) | 공통 캡션과 본문 참조 아래 나란히 맞닿은 두 이미지가 한 그림을 이루는 범위를 구한다. | 계약·선언 | 호출부 작성 전 |
| [../175-_tiled_figure/design.md](../175-_tiled_figure/design.md) | 공통 캡션과 본문 참조 아래 나란히 맞닿은 두 이미지가 한 그림을 이루는 범위를 구한다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../176-_contents_bookmark/design.md](../176-_contents_bookmark/design.md) | 행 끝 쪽 번호가 있는 목차 북마크와 실제 본문 장 제목을 가리키는 북마크 한 쌍을 구별한다. | 계약·선언 | 호출부 작성 전 |
| [../176-_contents_bookmark/design.md](../176-_contents_bookmark/design.md) | 행 끝 쪽 번호가 있는 목차 북마크와 실제 본문 장 제목을 가리키는 북마크 한 쌍을 구별한다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../184-_repeated_headers/design.md](../184-_repeated_headers/design.md) | 쪽을 넘는 표에서 세로 병합 칸이 끝나는 경계까지 두 머리글을 대조해 제거할 반복 행 수를 구한다. | 계약·선언 | 호출부 작성 전 |
| [../184-_repeated_headers/design.md](../184-_repeated_headers/design.md) | 쪽을 넘는 표에서 세로 병합 칸이 끝나는 경계까지 두 머리글을 대조해 제거할 반복 행 수를 구한다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../186-_heading_images/design.md](../186-_heading_images/design.md) | 유일한 북마크와 확정된 절 경로, 여러 쪽의 반복된 위치로 절 번호 이미지를 구별한다. | 계약·선언 | 호출부 작성 전 |
| [../186-_heading_images/design.md](../186-_heading_images/design.md) | 유일한 북마크와 확정된 절 경로, 여러 쪽의 반복된 위치로 절 번호 이미지를 구별한다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../187-_monospace_frame/design.md](../187-_monospace_frame/design.md) | Menlo와 DejaVu의 높은 코드 배경을 글자 폭·실제 여백 및 네 변과 대조한다. | 계약·선언 | 호출부 작성 전 |
| [../187-_monospace_frame/design.md](../187-_monospace_frame/design.md) | Menlo와 DejaVu의 높은 코드 배경을 글자 폭·실제 여백 및 네 변과 대조한다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../507-_spdm_code_frame/design.md](../507-_spdm_code_frame/design.md) | 본문 코드 배경과 전체 문자·선의 대응 | 계약·선언, 이후 구현 검증 | 호출부 작성 전·연결 시험 전 |
| [../510-_spdm_body_codes/design.md](../510-_spdm_body_codes/design.md) | 본문 코드 후보의 이웃과 여백·주변 도형 간섭 확인 | 계약·선언, 이후 구현 검증 | 호출부 작성 전·연결 시험 전 |
| [../188-_monospace_cells/design.md](../188-_monospace_cells/design.md) | 코드 배경 때문에 가려진 격자에서 원문과 맞지 않는 칸이나 빈자리를 먼저 확인한다. | 계약·선언 | 호출부 작성 전 |
| [../188-_monospace_cells/design.md](../188-_monospace_cells/design.md) | 코드 배경 때문에 가려진 격자에서 원문과 맞지 않는 칸이나 빈자리를 먼저 확인한다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../191-_code_row/design.md](../191-_code_row/design.md) | 여백 번호와 코드 배경이 확인된 한 줄의 표제나 소개 문장을 조합한다. | 계약·선언 | 호출부 작성 전 |
| [../191-_code_row/design.md](../191-_code_row/design.md) | 여백 번호와 코드 배경이 확인된 한 줄의 표제나 소개 문장을 조합한다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../192-_stacked_boxes/design.md](../192-_stacked_boxes/design.md) | 코드 배경과 연결어가 놓인 칸을 중첩 표 후보와 대조한다. | 계약·선언 | 호출부 작성 전 |
| [../192-_stacked_boxes/design.md](../192-_stacked_boxes/design.md) | 코드 배경과 연결어가 놓인 칸을 중첩 표 후보와 대조한다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../189-_code_boxes/design.md](../189-_code_boxes/design.md) | 한 행과 상위 칸에 사용한 코드 배경의 선 대조 | 계약·선언 | 호출부 작성 전 |
| [../189-_code_boxes/design.md](../189-_code_boxes/design.md) | 한 행과 상위 칸에 사용한 코드 배경의 선 대조 | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 같은 쪽의 두 본문 줄 또는 참조에서 원문 번호가 이어지는지 대조한다. | 계약·선언 | 호출부 작성 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 같은 쪽의 두 본문 줄 또는 참조에서 원문 번호가 이어지는지 대조한다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../193-_code_bridge/design.md](../193-_code_bridge/design.md) | 설명 행에 이어서 나온 코드 두 개와 연결 표현을 세 칸짜리 표와 구별한다. | 계약·선언 | 호출부 작성 전 |
| [../193-_code_bridge/design.md](../193-_code_bridge/design.md) | 설명 행에 이어서 나온 코드 두 개와 연결 표현을 세 칸짜리 표와 구별한다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../197-_measurement_flow/design.md](../197-_measurement_flow/design.md) | 표 참조 뒤의 측정 조건과 필드부터 시작한 행, 다음 요청 문장이 이어지는지 판정한다. | 계약·선언 | 호출부 작성 전 |
| [../197-_measurement_flow/design.md](../197-_measurement_flow/design.md) | 표 참조 뒤의 측정 조건과 필드부터 시작한 행, 다음 요청 문장이 이어지는지 판정한다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../200-_folded_boxes/design.md](../200-_folded_boxes/design.md) | 한 칸에서 줄바꿈된 연산식이나 메시지 이름의 두 배경을 함께 확인한다. | 계약·선언 | 호출부 작성 전 |
| [../200-_folded_boxes/design.md](../200-_folded_boxes/design.md) | 한 칸에서 줄바꿈된 연산식이나 메시지 이름의 두 배경을 함께 확인한다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../203-_transfer_caption/design.md](../203-_transfer_caption/design.md) | 미연결 번호 표제의 인용과 분할 전송 흐름도 사이의 대응을 확인한다. | 계약·선언 | 호출부 작성 전 |
| [../203-_transfer_caption/design.md](../203-_transfer_caption/design.md) | 미연결 번호 표제의 인용과 분할 전송 흐름도 사이의 대응을 확인한다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../204-_chunk_ack/design.md](../204-_chunk_ack/design.md) | 분할 전송 확인 응답에서 다음 쪽 한 행과 바이트 위치가 이어지는지 확인한다. | 계약·선언 | 호출부 작성 전 |
| [../204-_chunk_ack/design.md](../204-_chunk_ack/design.md) | 분할 전송 확인 응답에서 다음 쪽 한 행과 바이트 위치가 이어지는지 확인한다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../205-_letter_subscript/design.md](../205-_letter_subscript/design.md) | 숫자 순번 항목 안의 변수에 붙은 이탤릭 대문자 아래첨자를 원래 문자 위치로 복원한다. | 계약·선언 | 호출부 작성 전 |
| [../205-_letter_subscript/design.md](../205-_letter_subscript/design.md) | 숫자 순번 항목 안의 변수에 붙은 이탤릭 대문자 아래첨자를 원래 문자 위치로 복원한다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../../09-bus/04-mux_region/design.md](../../09-bus/04-mux_region/design.md) | 한 표제 아래 좌우에 놓인 SMBus/I2C 다중화기 쓰기와 읽기의 영역을 함께 구한다. | 계약·선언 | 호출부 작성 전 |
| [../../09-bus/04-mux_region/design.md](../../09-bus/04-mux_region/design.md) | 한 표제 아래 좌우에 놓인 SMBus/I2C 다중화기 쓰기와 읽기의 영역을 함께 구한다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../../09-bus/07-example_region/design.md](../../09-bus/07-example_region/design.md) | 표제와 위치·크기·신호 순서가 일치하는 한 행 또는 세 행의 버스 전송 그림을 확인한다. | 계약·선언 | 호출부 작성 전 |
| [../../09-bus/07-example_region/design.md](../../09-bus/07-example_region/design.md) | 표제와 위치·크기·신호 순서가 일치하는 한 행 또는 세 행의 버스 전송 그림을 확인한다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../../11-nvm_figures/05-atomic_region/design.md](../../11-nvm_figures/05-atomic_region/design.md) | 원자성 예시의 단독 표제와 여섯 이름을 대조하여 쓰기 영역과 모든 경계 문구의 범위를 구한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../11-nvm_figures/05-atomic_region/design.md](../../11-nvm_figures/05-atomic_region/design.md) | 원자성 예시의 단독 표제와 여섯 이름을 대조하여 쓰기 영역과 모든 경계 문구의 범위를 구한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../11-nvm_figures/13-namespace_region/design.md](../../11-nvm_figures/13-namespace_region/design.md) | 이름공간 정렬 예시에서 읽기·쓰기 표제, 본체와 범례를 함께 저장할 범위를 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../11-nvm_figures/13-namespace_region/design.md](../../11-nvm_figures/13-namespace_region/design.md) | 이름공간 정렬 예시에서 읽기·쓰기 표제, 본체와 범례를 함께 저장할 범위를 확인한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../11-nvm_figures/21-guard_region/design.md](../../11-nvm_figures/21-guard_region/design.md) | 보호 정보 배치도의 표제와 세 구간 및 바깥 눈금을 한 원문 영역으로 묶는다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../11-nvm_figures/21-guard_region/design.md](../../11-nvm_figures/21-guard_region/design.md) | 보호 정보 배치도의 표제와 세 구간 및 바깥 눈금을 한 원문 영역으로 묶는다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../11-nvm_figures/22-case_title_frame/design.md](../../11-nvm_figures/22-case_title_frame/design.md) | 검사·매개변수·상태 참조 표 제목의 두 겹 배경을 표제와 원본 여덟 변으로 대조한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../11-nvm_figures/22-case_title_frame/design.md](../../11-nvm_figures/22-case_title_frame/design.md) | 검사·매개변수·상태 참조 표 제목의 두 겹 배경을 표제와 원본 여덟 변으로 대조한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../11-nvm_figures/27-tag_region/design.md](../../11-nvm_figures/27-tag_region/design.md) | 태그 분리 그림과 두 줄 표제를 대조해 괄호 위의 이름과 바깥 공백까지 포함한 외곽을 구한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../11-nvm_figures/27-tag_region/design.md](../../11-nvm_figures/27-tag_region/design.md) | 태그 분리 그림과 두 줄 표제를 대조해 괄호 위의 이름과 바깥 공백까지 포함한 외곽을 구한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../11-nvm_figures/35-metadata_region/design.md](../../11-nvm_figures/35-metadata_region/design.md) | 연속형과 분리형 메타데이터 도해의 표제·호스트·격자·각 화살표와 겹친 문자의 인쇄 위치를 대조한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../11-nvm_figures/35-metadata_region/design.md](../../11-nvm_figures/35-metadata_region/design.md) | 연속형과 분리형 메타데이터 도해의 표제·호스트·격자·각 화살표와 겹친 문자의 인쇄 위치를 대조한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../11-nvm_figures/42-copy_region/design.md](../../11-nvm_figures/42-copy_region/design.md) | 복사 범위·보호 정보 처리 도해의 원문 제목과 선·글자를 대조해 그림 전체 위치를 구한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../11-nvm_figures/42-copy_region/design.md](../../11-nvm_figures/42-copy_region/design.md) | 복사 범위·보호 정보 처리 도해의 원문 제목과 선·글자를 대조해 그림 전체 위치를 구한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../11-nvm_figures/48-vector_buffer_region/design.md](../../11-nvm_figures/48-vector_buffer_region/design.md) | 격자 없이 선으로만 그려진 두 종류의 메타데이터 버퍼와 표제 전체를 원문에 대조한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../11-nvm_figures/48-vector_buffer_region/design.md](../../11-nvm_figures/48-vector_buffer_region/design.md) | 격자 없이 선으로만 그려진 두 종류의 메타데이터 버퍼와 표제 전체를 원문에 대조한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../11-nvm_figures/67-format_region/design.md](../../11-nvm_figures/67-format_region/design.md) | 형식 목록 한 장의 제목과 양쪽 괄호·설명까지 들어간 인쇄 영역을 대조한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../11-nvm_figures/67-format_region/design.md](../../11-nvm_figures/67-format_region/design.md) | 형식 목록 한 장의 제목과 양쪽 괄호·설명까지 들어간 인쇄 영역을 대조한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../11-nvm_figures/70-rate_region/design.md](../../11-nvm_figures/70-rate_region/design.md) | 1.3의 포트 그래프와 이중 포트 예제 및 토큰 버킷 그림의 설명과 선을 한 영역으로 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../11-nvm_figures/70-rate_region/design.md](../../11-nvm_figures/70-rate_region/design.md) | 1.3의 포트 그래프와 이중 포트 예제 및 토큰 버킷 그림의 설명과 선을 한 영역으로 확인한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../11-nvm_figures/53-copy_pi_pair/design.md](../../11-nvm_figures/53-copy_pi_pair/design.md) | 한 쪽의 두 복사 보호 도해를 함께 판독해 각 번호 제목 아래의 인쇄 영역을 돌려준다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../11-nvm_figures/53-copy_pi_pair/design.md](../../11-nvm_figures/53-copy_pi_pair/design.md) | 한 쪽의 두 복사 보호 도해를 함께 판독해 각 번호 제목 아래의 인쇄 영역을 돌려준다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../11-nvm_figures/54-copy_pi_end/design.md](../../11-nvm_figures/54-copy_pi_end/design.md) | 복사 쓰기 처리의 두 항목이 끝나고 다음 쪽에 독립한 도해가 시작되는지 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../11-nvm_figures/54-copy_pi_end/design.md](../../11-nvm_figures/54-copy_pi_end/design.md) | 복사 쓰기 처리의 두 항목이 끝나고 다음 쪽에 독립한 도해가 시작되는지 확인한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../207-_appendix_title/design.md](../207-_appendix_title/design.md) | 두 줄에 걸친 부록 제목과 같은 쪽의 고유한 북마크가 일치할 때만 제목 근거를 확장한다. | 계약·선언 | 호출부 작성 전 |
| [../207-_appendix_title/design.md](../207-_appendix_title/design.md) | 두 줄에 걸친 부록 제목과 같은 쪽의 고유한 북마크가 일치할 때만 제목 근거를 확장한다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../212-_packet_area/design.md](../212-_packet_area/design.md) | MCTP 패킷 그림의 네 행과 양옆의 표식·범례를 한 사각형으로 감싼다. | 계약·선언 | 호출부 작성 전 |
| [../212-_packet_area/design.md](../212-_packet_area/design.md) | MCTP 패킷 그림의 네 행과 양옆의 표식·범례를 한 사각형으로 감싼다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../213-_packet_grid/design.md](../213-_packet_grid/design.md) | 이미 판독한 패킷 격자와 왼쪽에 남은 눈금의 대응을 확인한다. | 계약·선언 | 호출부 작성 전 |
| [../213-_packet_grid/design.md](../213-_packet_grid/design.md) | 이미 판독한 패킷 격자와 왼쪽에 남은 눈금의 대응을 확인한다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../214-_power_frames/design.md](../214-_power_frames/design.md) | 높은 고정폭 배경에 인쇄한 밑 2와 지수·계산 예 또는 WT와 아래첨자 Max의 선과 글자를 대조한다. | 계약·선언 | 호출부 작성 전 |
| [../214-_power_frames/design.md](../214-_power_frames/design.md) | 높은 고정폭 배경에 인쇄한 밑 2와 지수·계산 예 또는 WT와 아래첨자 Max의 선과 글자를 대조한다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../215-_power_candidate/design.md](../215-_power_candidate/design.md) | 지수 배경을 높이가 다른 두세 칸으로 중복 검출한 후보를 확인한다. | 계약·선언 | 호출부 작성 전 |
| [../215-_power_candidate/design.md](../215-_power_candidate/design.md) | 지수 배경을 높이가 다른 두세 칸으로 중복 검출한 후보를 확인한다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../216-_wrapped_call/design.md](../216-_wrapped_call/design.md) | 서명 검증 함수를 두 행에 걸쳐 인쇄한 본문에서 원문과 두 배경의 방향 및 문맥을 대조한다. | 계약·선언 | 호출부 작성 전 |
| [../216-_wrapped_call/design.md](../216-_wrapped_call/design.md) | 서명 검증 함수를 두 행에 걸쳐 인쇄한 본문에서 원문과 두 배경의 방향 및 문맥을 대조한다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../218-_signature_formula/design.md](../218-_signature_formula/design.md) | 높은 고정폭 배경에 인쇄된 서명 생성·검증 및 연결 식을 확인한다. | 계약·선언 | 호출부 작성 전 |
| [../218-_signature_formula/design.md](../218-_signature_formula/design.md) | 높은 고정폭 배경에 인쇄된 서명 생성·검증 및 연결 식을 확인한다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../514-_spdm_printed_box/design.md](../514-_spdm_printed_box/design.md) | SPDM의 고정폭 독립 수식 한두 줄이 든 넓은 둥근 배경을 확인한다. | 계약·선언 | 호출부 작성 전 |
| [../514-_spdm_printed_box/design.md](../514-_spdm_printed_box/design.md) | SPDM의 고정폭 독립 수식 한두 줄이 든 넓은 둥근 배경을 확인한다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../219-_measurement_tail/design.md](../219-_measurement_tail/design.md) | 쪽을 넘기는 응답 설명에서 항목 끝과 다음 쪽의 요청 이름을 원문과 대조한다. | 계약·선언 | 호출부 작성 전 |
| [../219-_measurement_tail/design.md](../219-_measurement_tail/design.md) | 쪽을 넘기는 응답 설명에서 항목 끝과 다음 쪽의 요청 이름을 원문과 대조한다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../220-_authentication_tail/design.md](../220-_authentication_tail/design.md) | 상호 인증 설명의 뒷부분이 다음 쪽 처음 두 행인지 확인한다. | 계약·선언 | 호출부 작성 전 |
| [../220-_authentication_tail/design.md](../220-_authentication_tail/design.md) | 상호 인증 설명의 뒷부분이 다음 쪽 처음 두 행인지 확인한다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../224-_transfer_table/design.md](../224-_transfer_table/design.md) | 분할 수신 메시지의 인용문과 단독 표제를 바로 뒤의 바이트 표와 대조한다. | 계약·선언 | 호출부 작성 전 |
| [../224-_transfer_table/design.md](../224-_transfer_table/design.md) | 분할 수신 메시지의 인용문과 단독 표제를 바로 뒤의 바이트 표와 대조한다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../225-_printed_time/design.md](../225-_printed_time/design.md) | 첨자 배경이 없는 셀에서 원문 글자의 위치와 계산 결과가 맞는 시간식을 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../225-_printed_time/design.md](../225-_printed_time/design.md) | 셀별 시간 등식의 유효성 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../359-_ct_text/design.md](../359-_ct_text/design.md) | 바이트 표의 CTExponent 설명 여덟 행을 원래 순서대로 복원해 지수와 밑을 구분한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../359-_ct_text/design.md](../359-_ct_text/design.md) | 두 인쇄 계열과 지수 및 원문 순서 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../364-_nsid_scope/design.md](../364-_nsid_scope/design.md) | 표 후보로 겹친 두 NSID 적용 범위 예시의 표제·이미지·문자·도해를 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../364-_nsid_scope/design.md](../364-_nsid_scope/design.md) | 두 인쇄 형식과 위치·글자·획 및 후보 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../366-_separate_capabilities/design.md](../366-_separate_capabilities/design.md) | 이전 쪽에서 이어진 기능 조회 요청과 바로 다음 쪽의 무번호 응답이 서로 다른 표인지 판정한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../366-_separate_capabilities/design.md](../366-_separate_capabilities/design.md) | 선행 쪽의 요청과 새 응답이 시작하는 지점 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../227-_nested_columns/design.md](../227-_nested_columns/design.md) | 중첩 후보를 검토할 때 셀 소속을 유지하는 내부 열 보정안만 준비한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../227-_nested_columns/design.md](../227-_nested_columns/design.md) | 임시 열의 보존과 채택 조건 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../229-_label_backgrounds/design.md](../229-_label_backgrounds/design.md) | 본문 셀에서 짝이 하나인 두세 줄 문구의 첫 배경과 끝 배경을 모은다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../229-_label_backgrounds/design.md](../229-_label_backgrounds/design.md) | 두세 줄 배경과 확인되지 않은 선의 구별 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../236-_uid_grid/design.md](../236-_uid_grid/design.md) | 가운데 세 열만 검출한 열거형 표에서 양끝 열과 실제 바깥선을 복원한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../236-_uid_grid/design.md](../236-_uid_grid/design.md) | 열거형 정의와 추가 열의 원문 위치·경계 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../238-_uid_caption/design.md](../238-_uid_caption/design.md) | 쪽 끝의 LifeCycle 변경 표제가 다음 쪽에서 복원한 UID 표에 해당하는지 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../238-_uid_caption/design.md](../238-_uid_caption/design.md) | 같은 절의 앞쪽 표제와 열거형 후보의 실물 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../242-_notation_grid/design.md](../242-_notation_grid/design.md) | 기호 정의의 두 열과 마지막 두 행에서 세 아래첨자와 원래 격자를 함께 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../242-_notation_grid/design.md](../242-_notation_grid/design.md) | 기호 정의의 아래첨자와 원문 좌표 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../245-_split_state/design.md](../245-_split_state/design.md) | 쪽 경계에서 하이픈과 대문자로 나뉜 상태 이름의 원문과 전환 문맥을 대조한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../245-_split_state/design.md](../245-_split_state/design.md) | 실제 쪽 경계 상태 이름의 표시와 글자 위치 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../251-_revision_marks/design.md](../251-_revision_marks/design.md) | 한 줄에 반복한 그림 참조의 밑줄과 취소선을 각각 해당 표기의 문자 ID에 연결한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../251-_revision_marks/design.md](../251-_revision_marks/design.md) | 두 참조가 들어 있는 본문과 표시 근거 두 개의 연결 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../257-_error_pair/design.md](../257-_error_pair/design.md) | 오류 응답 표제가 앞 표의 끝과 다음 표의 구조·위치에 동시에 맞는지 판단한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../257-_error_pair/design.md](../257-_error_pair/design.md) | 표제 이동과 양쪽 표의 최종 근거 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../260-_error_continues/design.md](../260-_error_continues/design.md) | 오류 응답 표의 연속 필드와 뒤쪽 첫 행이 차지하는 높이 및 앞쪽 남은 영역을 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../260-_error_continues/design.md](../260-_error_continues/design.md) | 오류 응답 필드의 값과 경계 및 반복 머리 근거 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../262-_revision_bar/design.md](../262-_revision_bar/design.md) | 여러 그림 참조의 변경 표시와 함께 인쇄된 여백 막대를 원문 행에 연결한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../262-_revision_bar/design.md](../262-_revision_bar/design.md) | 본문의 원문 글자와 변경 막대의 귀속 및 그림 보류 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../316-_margin_notes/design.md](../316-_margin_notes/design.md) | NVMe 편집 메모의 여백 테두리와 모든 메모의 선·문자·잘림을 확인해 그림에서 분리할 근거를 구한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../316-_margin_notes/design.md](../316-_margin_notes/design.md) | 여백 메모 외곽과 연결선·전면선의 일대일 대응 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../351-_noted_grid/design.md](../351-_noted_grid/design.md) | 여백 메모를 확인한 비트 표에서 변경 막대를 분리할 근거와 판독할 격자를 구한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../351-_noted_grid/design.md](../351-_noted_grid/design.md) | 모든 메모에 대한 참조·막대·표 경계와 글자 유지 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../320-_reference_marks/design.md](../320-_reference_marks/design.md) | 인쇄된 두 참조 조각을 모두 대조한 뒤 각 표시의 외곽과 담당 원문 ID를 대응시킨다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../320-_reference_marks/design.md](../320-_reference_marks/design.md) | 표기별 밑줄·취소선의 원래 외곽과 문자 ID 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../321-_broken_reference/design.md](../321-_broken_reference/design.md) | NVMe 본문 두 줄의 끝과 시작에서 줄바꿈으로 끊긴 그림 참조 후보를 찾는다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../321-_broken_reference/design.md](../321-_broken_reference/design.md) | 인접 두 줄의 그림 참조와 원문 범위 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../322-_change_blocks/design.md](../322-_change_blocks/design.md) | 한 묶음 안의 모든 표시가 확인한 직사각형들로만 구성됐는지 선 단위로 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../322-_change_blocks/design.md](../322-_change_blocks/design.md) | 도형 전체와 확인한 획의 일대일 대조 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../323-_marks_before_title/design.md](../323-_marks_before_title/design.md) | 인쇄된 그림 표제 바로 앞줄의 변경 표시와 제목까지의 원문 순서를 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../323-_marks_before_title/design.md](../323-_marks_before_title/design.md) | 인접한 한두 줄 표제와 앞 본문 두 인용의 변경 표시 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../325-_cell_changes/design.md](../325-_cell_changes/design.md) | 판독한 셀에 찍힌 반복 참조의 변경 표시를 원문 획별로 보존한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../325-_cell_changes/design.md](../325-_cell_changes/design.md) | 판독 셀의 원문 표시 외곽과 기존 조각·매핑 보존 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../328-_message_continues/design.md](../328-_message_continues/design.md) | 인쇄된 첫 두 행과 바이트 계열을 대조해 쪽 끝보다 위에서 나뉜 SPDM 표의 연결을 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../328-_message_continues/design.md](../328-_message_continues/design.md) | 반복 머리와 본문 행 높이·바이트 위치 및 인쇄 원문 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../330-_discovery_frame/design.md](../330-_discovery_frame/design.md) | 장치 검색 순서도에서 위쪽 두 참여자와 원래 벡터 영역을 함께 담을 범위를 구한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../330-_discovery_frame/design.md](../330-_discovery_frame/design.md) | 요청·응답 선과 실제 참여자 이름 및 영역 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../331-_linked_changes/design.md](../331-_linked_changes/design.md) | 쉼표로 이은 연속 번호의 본문 참조 두세 쌍을 한꺼번에 대조한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../331-_linked_changes/design.md](../331-_linked_changes/design.md) | 인접 번호와 쉼표 및 여러 쌍의 변경 외곽 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../332-_series_title/design.md](../332-_series_title/design.md) | 번호 표제와 가까운 공유 도형에서 마지막 인용의 두 표시만으로도 표제 직전의 본문인지 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../332-_series_title/design.md](../332-_series_title/design.md) | 근접 표제 직전 인용의 두 외곽과 원문 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../264-_distinct_errors/design.md](../264-_distinct_errors/design.md) | 확정 절의 두 오류 응답 표가 서로 다른 표임을 표제와 실제 필드로 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../264-_distinct_errors/design.md](../264-_distinct_errors/design.md) | 연속한 별개 오류 응답 표와 실제 이어지는 표 구분 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../271-_numbered_error_table/design.md](../271-_numbered_error_table/design.md) | 미연결 오류 표제의 원문과 앞뒤 표의 위치·필드·번호 및 안내문을 함께 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../271-_numbered_error_table/design.md](../271-_numbered_error_table/design.md) | 오류 표제 전후의 표 및 안내문과 원문 근거 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../275-_code_row_grid/design.md](../275-_code_row_grid/design.md) | 둥근 코드 배경 때문에 행이 더 생긴 표의 전체 격자와 실제 테두리를 대조한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../275-_code_row_grid/design.md](../275-_code_row_grid/design.md) | 둥근 배경과 실제 표의 구분, 기존 원문 칸 보류 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../277-_cited_error_end/design.md](../277-_cited_error_end/design.md) | 마지막 오류 표 조각의 소속을 이웃 표의 표제와 실제 셀 인용으로 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../277-_cited_error_end/design.md](../277-_cited_error_end/design.md) | 오류 인용이 대응하는 이웃 표와 분할 끝의 근거 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../280-_siis_bands/design.md](../280-_siis_bands/design.md) | SIIS와 Opal에서 같은 판본 표기와 같은 배치로 함께 반복된 머리말·꼬리말 띠를 찾는다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../280-_siis_bands/design.md](../280-_siis_bands/design.md) | 판본과 실제 두 띠의 위치·원문 및 문서 내 반복 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../282-_early_error_titles/design.md](../282-_early_error_titles/design.md) | 한 절의 초기 오류 응답 표 전체를 대조하여 각 표의 시작 중 표제가 빠진 곳과 기대 문구를 찾는다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../282-_early_error_titles/design.md](../282-_early_error_titles/design.md) | 한 절의 표 조각과 전체 필드 및 미연결 표의 첫 ID 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../285-_early_error_pair/design.md](../285-_early_error_pair/design.md) | 확인한 초기 오류 응답 표 앞의 무번호 표제 문단을 연결하고 해당 안내문을 별도로 남긴다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../285-_early_error_pair/design.md](../285-_early_error_pair/design.md) | 표제 연결과 안내문 분리 및 근거 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../289-_heading_rules/design.md](../289-_heading_rules/design.md) | 세 쪽 이상에서 반복된 SPDM 절 제목 아래의 가로선만 모은다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../289-_heading_rules/design.md](../289-_heading_rules/design.md) | 반복 쪽과 실제 절 아래 독립 구분선의 원문 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../292-_message_heading/design.md](../292-_message_heading/design.md) | SPDM 요청·응답의 두 줄 제목과 아래 구분선을 책갈피·목차·실제 원문으로 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../292-_message_heading/design.md](../292-_message_heading/design.md) | 두 줄 원문과 전체 제목 및 절 구분선 근거 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../294-_dated_heading/design.md](../294-_dated_heading/design.md) | 표지의 판본과 날짜가 확인하는 SPDM 변경 이력 제목의 원문과 아래 선을 찾는다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../294-_dated_heading/design.md](../294-_dated_heading/design.md) | 표지와 본문의 실제 판본·날짜 일치 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../337-_code_headings/design.md](../337-_code_headings/design.md) | 두 형식의 SPDM 소제목을 원문과 책갈피, 목차, 둥근 코드 배경으로 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../337-_code_headings/design.md](../337-_code_headings/design.md) | 전체 목차·책갈피·원문과 코드 배경의 동시 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../296-_code_caption/design.md](../296-_code_caption/design.md) | 절 아래의 무번호 SPDM 코드 표에서 설명·행 번호·표 머리 근거로 넓은 표제 간격을 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../296-_code_caption/design.md](../296-_code_caption/design.md) | 원본 코드 표와 떨어진 제목의 추가 적격 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../303-_format_caption/design.md](../303-_format_caption/design.md) | SPDM의 넓은 간격으로 놓인 메시지 형식 표제와 첫 세 행의 동일성을 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../303-_format_caption/design.md](../303-_format_caption/design.md) | 메시지 형식 표의 첫 세 행·원문 제목·간격 검증 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../301-_spdm_columns/design.md](../301-_spdm_columns/design.md) | SPDM 표제 직후의 원문을 인쇄된 열 순서로 대조하여 연속된 첫 행들을 반환한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../301-_spdm_columns/design.md](../301-_spdm_columns/design.md) | 머리와 첫 데이터 행의 실제 인쇄 문자열 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../304-_attribute_title/design.md](../304-_attribute_title/design.md) | SPDM 구조·속성 표의 실제 머리와 첫 데이터로 인쇄된 표제의 대응을 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../304-_attribute_title/design.md](../304-_attribute_title/design.md) | 구조·속성 표명의 인쇄 머리와 첫 값 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../305-_wide_table/design.md](../305-_wide_table/design.md) | SPDM 제목과 표 사이의 간격·간섭 및 첫 행의 실제 높이를 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../305-_wide_table/design.md](../305-_wide_table/design.md) | 넓게 떨어진 무번호 표제의 배치·행 번호 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../312-_capability_caption/design.md](../312-_capability_caption/design.md) | 기능 조회 메시지의 버전 설명과 코드 표 참조로 SPDM 무번호 표제를 연결할지 판정한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../312-_capability_caption/design.md](../312-_capability_caption/design.md) | 기능 요청·응답 코드와 반복 머리의 근거 대조 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../310-_turn_pair/design.md](../310-_turn_pair/design.md) | SPDM 문단의 표제를 다음 쪽에서 시작하는 같은 절의 표에 연결한 사본을 만든다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../310-_turn_pair/design.md](../310-_turn_pair/design.md) | 쪽 끝과 다음 쪽 첫 표의 원문 대조·제목 이전 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../419-_timing_title/design.md](../419-_timing_title/design.md) | 시간 표의 앞뒤 여백 번호와 원문 네 쪽을 확인한 뒤 한 줄 표제를 첫 표에 연결한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../419-_timing_title/design.md](../419-_timing_title/design.md) | 시간 표의 앞뒤 여백 번호와 원문 네 쪽을 확인한 뒤 한 줄 표제를 첫 표에 연결한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../368-_thermal_scale/design.md](../368-_thermal_scale/design.md) | 열 관리 그래프 왼쪽의 세 눈금과 화살촉이 오른쪽 격자의 세로축에 맞닿는지 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../368-_thermal_scale/design.md](../368-_thermal_scale/design.md) | 열 관리 그래프 왼쪽의 세 눈금과 화살촉이 오른쪽 격자의 세로축에 맞닿는지 확인한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../370-_spdm_drawings/design.md](../370-_spdm_drawings/design.md) | SPDM의 확정된 절 안에서만 표제와 그림을 원문 문자 번호로 함께 예약한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../370-_spdm_drawings/design.md](../370-_spdm_drawings/design.md) | SPDM의 확정된 절 안에서만 표제와 그림을 원문 문자 번호로 함께 예약한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../372-_table_bar/design.md](../372-_table_bar/design.md) | 한 표의 변경 근거와 홀짝 쪽 바깥의 세로 표시가 일대일로 대응하는지 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../372-_table_bar/design.md](../372-_table_bar/design.md) | 한 표의 변경 근거와 홀짝 쪽 바깥의 세로 표시가 일대일로 대응하는지 확인한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../374-_border_changes/design.md](../374-_border_changes/design.md) | 인쇄 밑변과 일치할 때 한 줄 또는 두 줄에 있는 반복 인용의 잘린 변경 표시를 다시 찾는다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../374-_border_changes/design.md](../374-_border_changes/design.md) | 인쇄 밑변과 일치할 때 한 줄 또는 두 줄에 있는 반복 인용의 잘린 변경 표시를 다시 찾는다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../495-_transition_marks/design.md](../495-_transition_marks/design.md) | 전원 상태 0과 1의 공통 변경선에서 한 행의 원문과 세 획을 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../495-_transition_marks/design.md](../495-_transition_marks/design.md) | 전원 상태 0과 1의 공통 변경선에서 한 행의 원문과 세 획을 확인한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |
| [../496-_scope_changes/design.md](../496-_scope_changes/design.md) | 로그 식별자 표의 여섯 열과 마지막 주석 행에서 두 벌의 인용 세 쌍을 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../496-_scope_changes/design.md](../496-_scope_changes/design.md) | 로그 식별자 표의 여섯 열과 마지막 주석 행에서 두 벌의 인용 세 쌍을 확인한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |
| [../497-_scope_bars/design.md](../497-_scope_bars/design.md) | 표에 근접한 세 여백선을 주석의 변경 인용과 하나씩 대응시킨다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../497-_scope_bars/design.md](../497-_scope_bars/design.md) | 표에 근접한 세 여백선을 주석의 변경 인용과 하나씩 대응시킨다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |
| [../499-_port_marks/design.md](../499-_port_marks/design.md) | 포트 설명 한 칸의 인용과 세 행에 걸친 변경선 중 해당 부분의 획을 대조한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../499-_port_marks/design.md](../499-_port_marks/design.md) | 포트 설명 한 칸의 인용과 세 행에 걸친 변경선 중 해당 부분의 획을 대조한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |
| [../379-_prp_header/design.md](../379-_prp_header/design.md) | PRP 표제부터 본문 마지막 칸까지의 원문과 머리행 눈금이 한 표에 모두 대응하는지 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../379-_prp_header/design.md](../379-_prp_header/design.md) | PRP 표제부터 본문 마지막 칸까지의 원문과 머리행 눈금이 한 표에 모두 대응하는지 확인한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../428-_completion_header/design.md](../428-_completion_header/design.md) | 완료 큐의 표제·눈금·병합 칸·전체 원문을 확인한 뒤 머리행이 있는 칸과 근거를 구한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../428-_completion_header/design.md](../428-_completion_header/design.md) | 완료 큐의 표제·눈금·병합 칸·전체 원문을 확인한 뒤 머리행이 있는 칸과 근거를 구한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../382-_entry_continues/design.md](../382-_entry_continues/design.md) | 측정 로그 항목의 첫 데이터 행이 긴 뒤쪽 표를 앞의 표제와 원문·여백·인쇄 구분선으로 연결할지 판정한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../382-_entry_continues/design.md](../382-_entry_continues/design.md) | 측정 로그 항목의 첫 데이터 행이 긴 뒤쪽 표를 앞의 표제와 원문·여백·인쇄 구분선으로 연결할지 판정한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../388-_identify_tables/design.md](../388-_identify_tables/design.md) | 이름공간 식별 표제를 가진 네 열의 표에서 함께 잡힌 두 열 비트 표를 검증한 원래 칸으로 분리한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../388-_identify_tables/design.md](../388-_identify_tables/design.md) | 이름공간 식별 표제를 가진 네 열의 표에서 함께 잡힌 두 열 비트 표를 검증한 원래 칸으로 분리한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../434-_dword_table/design.md](../434-_dword_table/design.md) | 원래 명령 표제와 두 후보의 전체 문자·격자가 하나의 명령과 두 값 표를 이루는지 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../434-_dword_table/design.md](../434-_dword_table/design.md) | 원래 명령 표제와 두 후보의 전체 문자·격자가 하나의 명령과 두 값 표를 이루는지 확인한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../435-_dword_range/design.md](../435-_dword_range/design.md) | 명령 표의 비트 범위에서 줄바꿈으로 생긴 공백 하나만 제거해 원문 범위를 이어 읽는다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../435-_dword_range/design.md](../435-_dword_range/design.md) | 명령 표의 비트 범위에서 줄바꿈으로 생긴 공백 하나만 제거해 원문 범위를 이어 읽는다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../436-_aligned_title/design.md](../436-_aligned_title/design.md) | 도해 안팎의 이름을 합치기 전에 한 줄 표제를 원래 쪽과 문자로 대조한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../436-_aligned_title/design.md](../436-_aligned_title/design.md) | 도해 안팎의 이름을 합치기 전에 한 줄 표제를 원래 쪽과 문자로 대조한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../393-_ready_frames/design.md](../393-_ready_frames/design.md) | 응답 준비 흐름과 요청 표의 여백 번호·문구·실제 코드 배경이 모두 맞는 한 줄을 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../393-_ready_frames/design.md](../393-_ready_frames/design.md) | 응답 준비 흐름과 요청 표의 여백 번호·문구·실제 코드 배경이 모두 맞는 한 줄을 확인한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../395-_verify_header/design.md](../395-_verify_header/design.md) | Verify 명령 표에서 빠진 설명 머리 칸의 음영·표제와 비트 구간을 원문으로 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../395-_verify_header/design.md](../395-_verify_header/design.md) | Verify 명령 표에서 빠진 설명 머리 칸의 음영·표제와 비트 구간을 원문으로 확인한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../397-_storage_heading/design.md](../397-_storage_heading/design.md) | Storage Tag Check 표의 이중 세로선과 실제 문자를 대조해 누락된 Bits 머리 칸을 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../397-_storage_heading/design.md](../397-_storage_heading/design.md) | Storage Tag Check 표의 이중 세로선과 실제 문자를 대조해 누락된 Bits 머리 칸을 확인한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../423-_base_corner/design.md](../423-_base_corner/design.md) | 원문 전체가 맞는 NVMe Base 단위 격자 표에서 이중 음영으로 빠진 왼쪽 위 머리 하나를 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../423-_base_corner/design.md](../423-_base_corner/design.md) | 원문 전체가 맞는 NVMe Base 단위 격자 표에서 이중 음영으로 빠진 왼쪽 위 머리 하나를 확인한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../437-_logging_table/design.md](../437-_logging_table/design.md) | 기록 동작 설명에 속한 단일 값 표의 원본 칸과 열 이름·동작 순서를 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../437-_logging_table/design.md](../437-_logging_table/design.md) | 기록 동작 설명에 속한 단일 값 표의 원본 칸과 열 이름·동작 순서를 확인한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../442-_power_limit/design.md](../442-_power_limit/design.md) | 전력 제한 표에 속하는 한 쪽의 표제·원문과 전체 격자를 확인해 칸과 화살표의 근거를 함께 돌려준다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../442-_power_limit/design.md](../442-_power_limit/design.md) | 전력 제한 표에 속하는 한 쪽의 표제·원문과 전체 격자를 확인해 칸과 화살표의 근거를 함께 돌려준다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../444-_limit_note/design.md](../444-_limit_note/design.md) | 전력 제한 해제 예시의 최대 전력 머리에 붙은 번호를 실제 작은 공백 다음으로 복원한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../444-_limit_note/design.md](../444-_limit_note/design.md) | 전력 제한 해제 예시의 최대 전력 머리에 붙은 번호를 실제 작은 공백 다음으로 복원한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../400-_timing_boxes/design.md](../400-_timing_boxes/design.md) | 높은 지수가 있는 SPDM 시간 표에서 다른 열의 코드 배경 후보를 독립적으로 확인할 수 있는지 판정한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../400-_timing_boxes/design.md](../400-_timing_boxes/design.md) | 높은 지수가 있는 SPDM 시간 표에서 다른 열의 코드 배경 후보를 독립적으로 확인할 수 있는지 판정한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../407-_transcript_grid/design.md](../407-_transcript_grid/design.md) | 요청 순서 표에서 나란한 두 열과 실제 테두리를 따라 세 조각으로 갈라진 끝 열의 복원안을 만든다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../407-_transcript_grid/design.md](../407-_transcript_grid/design.md) | 요청 순서 표에서 나란한 두 열과 실제 테두리를 따라 세 조각으로 갈라진 끝 열의 복원안을 만든다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../415-_algorithm_continues/design.md](../415-_algorithm_continues/design.md) | SPDM 협상 요청의 앞쪽 마지막 필드와 뒤쪽 첫 행의 바이트 위치, 두 표의 실제 여백을 대조한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../415-_algorithm_continues/design.md](../415-_algorithm_continues/design.md) | SPDM 협상 요청의 앞쪽 마지막 필드와 뒤쪽 첫 행의 바이트 위치, 두 표의 실제 여백을 대조한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../15-spdm_tables/05-message_grid/design.md](../../15-spdm_tables/05-message_grid/design.md) | 원래 칸이 문자를 자를 때만 인쇄 경계와 공통 메시지의 원문을 대조해 새 격자를 구한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../15-spdm_tables/05-message_grid/design.md](../../15-spdm_tables/05-message_grid/design.md) | 원래 칸이 문자를 자를 때만 인쇄 경계와 공통 메시지의 원문을 대조해 새 격자를 구한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../15-spdm_tables/08-attribute_turn/design.md](../../15-spdm_tables/08-attribute_turn/design.md) | 요청 뒤의 속성 표제가 바로 다음 쪽의 세 열과 비트 값에 대응하는지 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../15-spdm_tables/08-attribute_turn/design.md](../../15-spdm_tables/08-attribute_turn/design.md) | 요청 뒤의 속성 표제가 바로 다음 쪽의 세 열과 비트 값에 대응하는지 확인한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../476-_responder_caption/design.md](../476-_responder_caption/design.md) | 기능 표와 같은 절에 있는 무번호 표제 한 줄만 떼어 내고 뒤의 설명과 코드 배경을 보존한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../476-_responder_caption/design.md](../476-_responder_caption/design.md) | 기능 표와 같은 절에 있는 무번호 표제 한 줄만 떼어 내고 뒤의 설명과 코드 배경을 보존한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../15-spdm_tables/11-message_continues/design.md](../../15-spdm_tables/11-message_continues/design.md) | 같은 절의 메시지·기능 표가 쪽 아래 여백과 무관하게 인쇄 열과 필드 순서로 이어지는지 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../15-spdm_tables/11-message_continues/design.md](../../15-spdm_tables/11-message_continues/design.md) | 같은 절의 메시지·기능 표가 쪽 아래 여백과 무관하게 인쇄 열과 필드 순서로 이어지는지 확인한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../15-spdm_tables/22-reference_number/design.md](../../15-spdm_tables/22-reference_number/design.md) | 안내문과 다음 쪽 표에서 대응 관계를 검사할 수 있는 번호 표제만 고른다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../15-spdm_tables/22-reference_number/design.md](../../15-spdm_tables/22-reference_number/design.md) | 안내문과 다음 쪽 표에서 대응 관계를 검사할 수 있는 번호 표제만 고른다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../15-spdm_tables/28-reference_turn/design.md](../../15-spdm_tables/28-reference_turn/design.md) | 같은 절의 안내와 한 줄 표제를 다음 쪽 첫 표의 실제 인쇄 근거까지 대조한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../15-spdm_tables/28-reference_turn/design.md](../../15-spdm_tables/28-reference_turn/design.md) | 같은 절의 안내와 한 줄 표제를 다음 쪽 첫 표의 실제 인쇄 근거까지 대조한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../255-_error_label/design.md](../255-_error_label/design.md) | 요청 표 아래에 있는 속성 표제와 여백 번호·문자 매핑을 대조한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../255-_error_label/design.md](../255-_error_label/design.md) | 요청 표 아래에 있는 속성 표제와 여백 번호·문자 매핑을 대조한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../15-spdm_tables/19-continued_parts/design.md](../../15-spdm_tables/19-continued_parts/design.md) | 시간표나 알고리즘 요청의 실제 표제부터 마지막 필드까지 인쇄 증거가 완전한 구획을 모은다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../15-spdm_tables/19-continued_parts/design.md](../../15-spdm_tables/19-continued_parts/design.md) | 시간표나 알고리즘 요청의 실제 표제부터 마지막 필드까지 인쇄 증거가 완전한 구획을 모은다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../477-_timing_run/design.md](../477-_timing_run/design.md) | 시간표 값의 밑과 위첨자, 식의 실제 공백 및 설명 안의 아래첨자를 인쇄 순서로 보존한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../477-_timing_run/design.md](../477-_timing_run/design.md) | 시간표 값의 밑과 위첨자, 식의 실제 공백 및 설명 안의 아래첨자를 인쇄 순서로 보존한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../15-spdm_tables/20-part_links/design.md](../../15-spdm_tables/20-part_links/design.md) | 실제 칸의 원문과 일치하는 연속된 절 내 표에 한해 다음 쪽과 행을 합칠지 기록한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../15-spdm_tables/20-part_links/design.md](../../15-spdm_tables/20-part_links/design.md) | 실제 칸의 원문과 일치하는 연속된 절 내 표에 한해 다음 쪽과 행을 합칠지 기록한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../478-_timing_spacing/design.md](../478-_timing_spacing/design.md) | 시간표 설명에서 코드의 오른쪽 둥근 배경에 붙은 구두점 앞 합성 공백만 제거한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../478-_timing_spacing/design.md](../478-_timing_spacing/design.md) | 시간표 설명에서 코드의 오른쪽 둥근 배경에 붙은 구두점 앞 합성 공백만 제거한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../15-spdm_tables/21-encapsulated_turn/design.md](../../15-spdm_tables/21-encapsulated_turn/design.md) | 최적화 도해 뒤에 남은 요청 표제와 다음 쪽의 네 필드 및 후속 응답 표제를 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../15-spdm_tables/21-encapsulated_turn/design.md](../../15-spdm_tables/21-encapsulated_turn/design.md) | 최적화 도해 뒤에 남은 요청 표제와 다음 쪽의 네 필드 및 후속 응답 표제를 확인한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../483-_oid_blocks/design.md](../483-_oid_blocks/design.md) | 확정된 한 절에서 표제와 연속한 인증서 OID 정의만 독립된 본문으로 구분한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../483-_oid_blocks/design.md](../483-_oid_blocks/design.md) | 확정된 한 절에서 표제와 연속한 인증서 OID 정의만 독립된 본문으로 구분한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../16-base_tables/08-ruled_fields/design.md](../../16-base_tables/08-ruled_fields/design.md) | 두 열 표의 검출 누락과 내부 표제 표시를 복구한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../16-base_tables/08-ruled_fields/design.md](../../16-base_tables/08-ruled_fields/design.md) | 두 열 표의 검출 누락과 내부 표제 표시를 복구한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../16-base_tables/11-separate_fields/design.md](../../16-base_tables/11-separate_fields/design.md) | 호스트 메모리 버퍼와 예약의 서로 다른 두 표를 쪽 경계에서 구별한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../16-base_tables/11-separate_fields/design.md](../../16-base_tables/11-separate_fields/design.md) | 호스트 메모리 버퍼와 예약의 서로 다른 두 표를 쪽 경계에서 구별한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../16-base_tables/14-speed_columns/design.md](../../16-base_tables/14-speed_columns/design.md) | 회전식 매체 정보 로그의 안쪽 왼쪽 열과 바깥 설명의 줄 끝 공백을 대조한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../16-base_tables/14-speed_columns/design.md](../../16-base_tables/14-speed_columns/design.md) | 회전식 매체 정보 로그의 안쪽 왼쪽 열과 바깥 설명의 줄 끝 공백을 대조한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../440-_limit_arrow/design.md](../440-_limit_arrow/design.md) | 첫 예시에서 바깥으로 나온 화살표의 자루와 방향을 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../440-_limit_arrow/design.md](../440-_limit_arrow/design.md) | 첫 예시에서 바깥으로 나온 화살표의 자루와 방향을 확인한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../16-base_tables/19-limit_parts/design.md](../../16-base_tables/19-limit_parts/design.md) | 쪽 경계에 나뉜 첫 전력 제한 예시의 칸과 각 쪽의 연속 문자 ID를 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../16-base_tables/19-limit_parts/design.md](../../16-base_tables/19-limit_parts/design.md) | 쪽 경계에 나뉜 첫 전력 제한 예시의 칸과 각 쪽의 연속 문자 ID를 확인한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../16-base_tables/20-limit_rows/design.md](../../16-base_tables/20-limit_rows/design.md) | 쪽 사이에 이어진 세로 병합 열을 보존하며 상태별 행을 연결한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../16-base_tables/20-limit_rows/design.md](../../16-base_tables/20-limit_rows/design.md) | 쪽 사이에 이어진 세로 병합 열을 보존하며 상태별 행을 연결한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../16-base_tables/53-log_note_boxes/design.md](../../16-base_tables/53-log_note_boxes/design.md) | 표제를 반복하지 않은 로그 식별자 주석의 앞뒤 두 쪽 인쇄 범위를 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../16-base_tables/53-log_note_boxes/design.md](../../16-base_tables/53-log_note_boxes/design.md) | 표제를 반복하지 않은 로그 식별자 주석의 앞뒤 두 쪽 인쇄 범위를 확인한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../16-base_tables/54-log_note_parent/design.md](../../16-base_tables/54-log_note_parent/design.md) | 조립된 로그 식별자 표의 마지막 두 행과 뒤쪽 원문 주석의 소속을 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../16-base_tables/54-log_note_parent/design.md](../../16-base_tables/54-log_note_parent/design.md) | 조립된 로그 식별자 표의 마지막 두 행과 뒤쪽 원문 주석의 소속을 확인한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../16-base_tables/57-log_header_tip/design.md](../../16-base_tables/57-log_header_tip/design.md) | NVM 명령 집합별 로그 표의 오른쪽 윗선 끝이 독립 그림으로 검출됐는지 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../16-base_tables/57-log_header_tip/design.md](../../16-base_tables/57-log_header_tip/design.md) | NVM 명령 집합별 로그 표의 오른쪽 윗선 끝이 독립 그림으로 검출됐는지 확인한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../16-base_tables/61-buffer_list_frame/design.md](../../16-base_tables/61-buffer_list_frame/design.md) | 호스트 메모리 기술자 목록의 양쪽 세로선과 격자를 확인해 인쇄된 바깥 범위를 반환한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../16-base_tables/61-buffer_list_frame/design.md](../../16-base_tables/61-buffer_list_frame/design.md) | 호스트 메모리 기술자 목록의 양쪽 세로선과 격자를 확인해 인쇄된 바깥 범위를 반환한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../16-base_tables/62-buffer_attribute_marks/design.md](../../16-base_tables/62-buffer_attribute_marks/design.md) | 호스트 메모리 속성 표에서 목록과 항목의 반복 인용이 있는 칸을 인쇄선으로 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../16-base_tables/62-buffer_attribute_marks/design.md](../../16-base_tables/62-buffer_attribute_marks/design.md) | 호스트 메모리 속성 표에서 목록과 항목의 반복 인용이 있는 칸을 인쇄선으로 확인한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../16-base_tables/32-inset_grids/design.md](../../16-base_tables/32-inset_grids/design.md) | 겹쳐 검출된 설명 칸과 그 안의 표를 인쇄 격자와 원문으로 분리한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../16-base_tables/32-inset_grids/design.md](../../16-base_tables/32-inset_grids/design.md) | 겹쳐 검출된 설명 칸과 그 안의 표를 인쇄 격자와 원문으로 분리한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../16-base_tables/24-framed_tables/design.md](../../16-base_tables/24-framed_tables/design.md) | 비트 설명의 인쇄 격자와 셀별 원문 범위를 대조한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../16-base_tables/24-framed_tables/design.md](../../16-base_tables/24-framed_tables/design.md) | 비트 설명의 인쇄 격자와 셀별 원문 범위를 대조한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../18-base_identify/02-controller_area/design.md](../../18-base_identify/02-controller_area/design.md) | 바깥 다섯 열을 유지하면서 안표 끝까지 글자를 담는 영역을 구한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../18-base_identify/02-controller_area/design.md](../../18-base_identify/02-controller_area/design.md) | 바깥 다섯 열을 유지하면서 안표 끝까지 글자를 담는 영역을 구한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../18-base_identify/06-controller_grids/design.md](../../18-base_identify/06-controller_grids/design.md) | Identify Controller의 겹친 격자를 필드와 원문 근거에 따라 분리한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../18-base_identify/06-controller_grids/design.md](../../18-base_identify/06-controller_grids/design.md) | Identify Controller의 겹친 격자를 필드와 원문 근거에 따라 분리한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../18-base_identify/07-controller_crossings/design.md](../../18-base_identify/07-controller_crossings/design.md) | 바깥 세로선에 닿거나 선을 넘는 설명 칸의 글자를 찾는다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../18-base_identify/07-controller_crossings/design.md](../../18-base_identify/07-controller_crossings/design.md) | 바깥 세로선에 닿거나 선을 넘는 설명 칸의 글자를 찾는다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../18-base_identify/08-controller_field/design.md](../../18-base_identify/08-controller_field/design.md) | 표제가 생략된 단일 바이트 행이 직전 표의 다음 필드인지 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../18-base_identify/08-controller_field/design.md](../../18-base_identify/08-controller_field/design.md) | 표제가 생략된 단일 바이트 행이 직전 표의 다음 필드인지 확인한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../18-base_identify/12-controller_bits/design.md](../../18-base_identify/12-controller_bits/design.md) | 같은 바이트 안의 비트 표 조각을 계보와 함께 연결한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../18-base_identify/12-controller_bits/design.md](../../18-base_identify/12-controller_bits/design.md) | 같은 바이트 안의 비트 표 조각을 계보와 함께 연결한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../484-_controller_note/design.md](../484-_controller_note/design.md) | Identify Controller의 지원 약호와 복구 수준에 붙은 주 번호를 원문 순서로 보존한다. | 계약·선언 | 호출부 작성 전 |
| [../484-_controller_note/design.md](../484-_controller_note/design.md) | Identify Controller의 지원 약호와 복구 수준에 붙은 주 번호를 원문 순서로 보존한다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../486-_controller_range/design.md](../486-_controller_range/design.md) | 다음 줄로 내려간 바이트 범위 마지막 숫자 앞의 합성 공백만 제거한다. | 계약·선언 | 호출부 작성 전 |
| [../486-_controller_range/design.md](../486-_controller_range/design.md) | 다음 줄로 내려간 바이트 범위 마지막 숫자 앞의 합성 공백만 제거한다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../../19-base_sanitize/05-sanitize_grids/design.md](../../19-base_sanitize/05-sanitize_grids/design.md) | 표제를 반복하기 전후의 세 쪽에서 일치하는 인쇄 격자를 구한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../19-base_sanitize/05-sanitize_grids/design.md](../../19-base_sanitize/05-sanitize_grids/design.md) | 표제를 반복하기 전후의 세 쪽에서 일치하는 인쇄 격자를 구한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../19-base_sanitize/08-sanitize_children/design.md](../../19-base_sanitize/08-sanitize_children/design.md) | 연속된 바이트의 안표를 상태값부터 비트까지 차례로 연결한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../19-base_sanitize/08-sanitize_children/design.md](../../19-base_sanitize/08-sanitize_children/design.md) | 연속된 바이트의 안표를 상태값부터 비트까지 차례로 연결한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../19-base_sanitize/10-sanitize_info/design.md](../../19-base_sanitize/10-sanitize_info/design.md) | 바이트 36과 비트·상태값 표가 각각 끝나는 인쇄 경계를 대조한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../19-base_sanitize/10-sanitize_info/design.md](../../19-base_sanitize/10-sanitize_info/design.md) | 바이트 36과 비트·상태값 표가 각각 끝나는 인쇄 경계를 대조한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../487-_cns_note/design.md](../487-_cns_note/design.md) | CNS의 지원 여부와 명령 세트 식별자 열에서 주 번호와 끝 공백의 소속을 확인한다. | 계약·선언 | 호출부 작성 전 |
| [../487-_cns_note/design.md](../487-_cns_note/design.md) | CNS의 지원 여부와 명령 세트 식별자 열에서 주 번호와 끝 공백의 소속을 확인한다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../../20-base_fields/08-field_grids/design.md](../../20-base_fields/08-field_grids/design.md) | 이전 쪽의 설명이 이어지는 세 열·다섯 열 격자와 머리 없는 두 형식을 구분한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../20-base_fields/08-field_grids/design.md](../../20-base_fields/08-field_grids/design.md) | 이전 쪽의 설명이 이어지는 세 열·다섯 열 격자와 머리 없는 두 형식을 구분한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../20-base_fields/09-oncs_note/design.md](../../20-base_fields/09-oncs_note/design.md) | ONCS 끝의 비트 설명 문단이나 주석이 바깥 칸에 이어지는지 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../20-base_fields/09-oncs_note/design.md](../../20-base_fields/09-oncs_note/design.md) | ONCS 끝의 비트 설명 문단이나 주석이 바깥 칸에 이어지는지 확인한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../20-base_fields/10-oacs_start/design.md](../../20-base_fields/10-oacs_start/design.md) | 앞선 세 비트 표보다 좁게 인쇄된 OACS의 두 행을 원래 선으로 구분한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../20-base_fields/10-oacs_start/design.md](../../20-base_fields/10-oacs_start/design.md) | 앞선 세 비트 표보다 좁게 인쇄된 OACS의 두 행을 원래 선으로 구분한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../20-base_fields/11-power_states/design.md](../../20-base_fields/11-power_states/design.md) | 전력 상태 0·1·2·31의 마지막 설명과 다음 전폭 분류를 인쇄선으로 구분한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../20-base_fields/11-power_states/design.md](../../20-base_fields/11-power_states/design.md) | 전력 상태 0·1·2·31의 마지막 설명과 다음 전폭 분류를 인쇄선으로 구분한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../20-base_fields/12-voltage_boundary/design.md](../../20-base_fields/12-voltage_boundary/design.md) | 컨트롤러 자료의 마지막 바이트와 주석 뒤에 시작하는 전압 센서 표를 구분한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../20-base_fields/12-voltage_boundary/design.md](../../20-base_fields/12-voltage_boundary/design.md) | 컨트롤러 자료의 마지막 바이트와 주석 뒤에 시작하는 전압 센서 표를 구분한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../21-base_logs/05-log_grids/design.md](../../21-base_logs/05-log_grids/design.md) | 같은 표제의 로그 두 쪽에서 이어지는 비트 표와 값 표를 인쇄선으로 구분한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../21-base_logs/05-log_grids/design.md](../../21-base_logs/05-log_grids/design.md) | 같은 표제의 로그 두 쪽에서 이어지는 비트 표와 값 표를 인쇄선으로 구분한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../19-base_sanitize/11-log_child/design.md](../../19-base_sanitize/11-log_child/design.md) | 로그의 두 쪽에 걸친 한 바이트 설명 안에서 비트 또는 값 표 하나를 잇는다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../19-base_sanitize/11-log_child/design.md](../../19-base_sanitize/11-log_child/design.md) | 로그의 두 쪽에 걸친 한 바이트 설명 안에서 비트 또는 값 표 하나를 잇는다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../22-base_references/03-body_reference/design.md](../../22-base_references/03-body_reference/design.md) | 목록과 일반 본문에서 한 문장의 도중에 시작한 Figure 인용을 대조한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../22-base_references/03-body_reference/design.md](../../22-base_references/03-body_reference/design.md) | 목록과 일반 본문에서 한 문장의 도중에 시작한 Figure 인용을 대조한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../22-base_references/04-metadata_lines/design.md](../../22-base_references/04-metadata_lines/design.md) | 두 쪽에 나뉜 Host Metadata 문단의 인용과 이어지는 실제 표제를 구분한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../22-base_references/04-metadata_lines/design.md](../../22-base_references/04-metadata_lines/design.md) | 두 쪽에 나뉜 Host Metadata 문단의 인용과 이어지는 실제 표제를 구분한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../22-base_references/05-event_tail/design.md](../../22-base_references/05-event_tail/design.md) | 초기화 목록의 마지막 알림 요청과 다음 문단의 시작을 대조한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../22-base_references/05-event_tail/design.md](../../22-base_references/05-event_tail/design.md) | 초기화 목록의 마지막 알림 요청과 다음 문단의 시작을 대조한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../23-base_boundaries/03-register_bits/design.md](../../23-base_boundaries/03-register_bits/design.md) | 앞쪽 머리 뒤에 다음 쪽의 무제 필드와 단위 표가 이어지는지 대조한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../23-base_boundaries/03-register_bits/design.md](../../23-base_boundaries/03-register_bits/design.md) | 앞쪽 머리 뒤에 다음 쪽의 무제 필드와 단위 표가 이어지는지 대조한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../23-base_boundaries/05-segment_start/design.md](../../23-base_boundaries/05-segment_start/design.md) | 구간 6에만 세로로 인쇄한 표시를 보존하며 앞쪽의 첫 열을 다음 쪽 공통 너비에 맞춘다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../23-base_boundaries/05-segment_start/design.md](../../23-base_boundaries/05-segment_start/design.md) | 구간 6에만 세로로 인쇄한 표시를 보존하며 앞쪽의 첫 열을 다음 쪽 공통 너비에 맞춘다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../24-base_examples/06-lba_examples/design.md](../../24-base_examples/06-lba_examples/design.md) | LBA 예시의 값 칸과 설명을 실제 인쇄 구획대로 나눈다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../24-base_examples/06-lba_examples/design.md](../../24-base_examples/06-lba_examples/design.md) | LBA 예시의 값 칸과 설명을 실제 인쇄 구획대로 나눈다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../21-base_logs/06-telemetry_note/design.md](../../21-base_logs/06-telemetry_note/design.md) | 원격 측정 로그의 382 설명과 다음 쪽 번호 없는 예약 문장을 대조한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../21-base_logs/06-telemetry_note/design.md](../../21-base_logs/06-telemetry_note/design.md) | 원격 측정 로그의 382 설명과 다음 쪽 번호 없는 예약 문장을 대조한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../249-_revision_frame/design.md](../249-_revision_frame/design.md) | 변경 표시 한 조각의 직사각형과 네 변이 정확히 대응하는지 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../249-_revision_frame/design.md](../249-_revision_frame/design.md) | 변경 표시 한 조각의 직사각형과 네 변이 정확히 대응하는지 확인한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../489-_port_note/design.md](../489-_port_note/design.md) | 포트 생성 표의 여백 변경선과 실제 열을 대조해 판독할 격자를 구한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../489-_port_note/design.md](../489-_port_note/design.md) | 포트 생성 표의 여백 변경선과 실제 열을 대조해 판독할 격자를 구한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../490-_note_prose/design.md](../490-_note_prose/design.md) | 오른쪽 편집 메모와 함께 인쇄된 본문의 변경 막대와 인용을 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../490-_note_prose/design.md](../490-_note_prose/design.md) | 오른쪽 편집 메모와 함께 인쇄된 본문의 변경 막대와 인용을 확인한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../54-_script_text/design.md](../54-_script_text/design.md) | 표 머리와 설명에서 위첨자 및 실제 끝 공백을 원문 순서의 조각과 매핑으로 만든다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../54-_script_text/design.md](../54-_script_text/design.md) | 표 머리와 설명에서 위첨자 및 실제 끝 공백을 원문 순서의 조각과 매핑으로 만든다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../25-base_support/01-support_frame/design.md](../../25-base_support/01-support_frame/design.md) | 표제의 인쇄 폭과 위치가 맞는 두 사각형을 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../25-base_support/01-support_frame/design.md](../../25-base_support/01-support_frame/design.md) | 표제의 인쇄 폭과 위치가 맞는 두 사각형을 확인한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../25-base_support/03-support_header/design.md](../../25-base_support/03-support_header/design.md) | 지원 구분 위첨자와 명령 이름 및 원문 순서를 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../25-base_support/03-support_header/design.md](../../25-base_support/03-support_header/design.md) | 지원 구분 위첨자와 명령 이름 및 원문 순서를 확인한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../25-base_support/04-separate_support/design.md](../../25-base_support/04-separate_support/design.md) | 연속 번호의 서로 다른 두 지원 표와 그 끝의 주석을 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../25-base_support/04-separate_support/design.md](../../25-base_support/04-separate_support/design.md) | 연속 번호의 서로 다른 두 지원 표와 그 끝의 주석을 확인한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../26-base_notes/03-note_cuts/design.md](../../26-base_notes/03-note_cuts/design.md) | 같은 칸에 직접 인쇄한 주 번호의 글자 순서를 복원할 경계를 구한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../26-base_notes/03-note_cuts/design.md](../../26-base_notes/03-note_cuts/design.md) | 같은 칸에 직접 인쇄한 주 번호의 글자 순서를 복원할 경계를 구한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../493-_feature_tail/design.md](../493-_feature_tail/design.md) | 한 막대 안에서 Set Features의 마지막 셀과 아래쪽 독립 문단의 변경 표시를 구분한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../493-_feature_tail/design.md](../493-_feature_tail/design.md) | 한 막대 안에서 Set Features의 마지막 셀과 아래쪽 독립 문단의 변경 표시를 구분한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../27-base_changes/02-change_label/design.md](../../27-base_changes/02-change_label/design.md) | 직접 인용이 있는 칸의 표제·위치와 안표의 행 수 및 명칭을 대조한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../27-base_changes/02-change_label/design.md](../../27-base_changes/02-change_label/design.md) | 직접 인용이 있는 칸의 표제·위치와 안표의 행 수 및 명칭을 대조한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../28-base_descriptors/04-descriptor_page/design.md](../../28-base_descriptors/04-descriptor_page/design.md) | 한 쪽에서 완결된 바이트와 값 표를 분리한 쪽을 돌려준다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../28-base_descriptors/04-descriptor_page/design.md](../../28-base_descriptors/04-descriptor_page/design.md) | 한 쪽에서 완결된 바이트와 값 표를 분리한 쪽을 돌려준다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../28-base_descriptors/05-descriptor_pair/design.md](../../28-base_descriptors/05-descriptor_pair/design.md) | 두 쪽의 3h와 4h가 실제로 이어지는 식별 기술자 격자 쌍을 구한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../28-base_descriptors/05-descriptor_pair/design.md](../../28-base_descriptors/05-descriptor_pair/design.md) | 두 쪽의 3h와 4h가 실제로 이어지는 식별 기술자 격자 쌍을 구한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../28-base_descriptors/06-descriptor_child/design.md](../../28-base_descriptors/06-descriptor_child/design.md) | 두 쪽의 값 표를 원래 순서와 병합 계보를 가진 안표로 연결한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../28-base_descriptors/06-descriptor_child/design.md](../../28-base_descriptors/06-descriptor_child/design.md) | 두 쪽의 값 표를 원래 순서와 병합 계보를 가진 안표로 연결한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../29-base_titles/16-separate_titles/design.md](../../29-base_titles/16-separate_titles/design.md) | 두 쪽에서 서로 다른 표제와 독립된 필드가 확인된 두 표를 구별한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../29-base_titles/16-separate_titles/design.md](../../29-base_titles/16-separate_titles/design.md) | 두 쪽에서 서로 다른 표제와 독립된 필드가 확인된 두 표를 구별한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../30-nvm_boundaries/07-separate_bit_tables/design.md](../../30-nvm_boundaries/07-separate_bit_tables/design.md) | 인접 쪽의 두 비트 표에서 독립적인 번호 표제와 완전한 필드 정의를 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../30-nvm_boundaries/07-separate_bit_tables/design.md](../../30-nvm_boundaries/07-separate_bit_tables/design.md) | 인접 쪽의 두 비트 표에서 독립적인 번호 표제와 완전한 필드 정의를 확인한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../30-nvm_boundaries/16-controller_links/design.md](../../30-nvm_boundaries/16-controller_links/design.md) | 아홉 판의 컨트롤러 정보 표를 처음부터 주석까지 대조해 쪽별 앞 표 ID 순서를 얻는다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../30-nvm_boundaries/16-controller_links/design.md](../../30-nvm_boundaries/16-controller_links/design.md) | 아홉 판의 컨트롤러 정보 표를 처음부터 주석까지 대조해 쪽별 앞 표 ID 순서를 얻는다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../30-nvm_boundaries/22-separate_field_tables/design.md](../../30-nvm_boundaries/22-separate_field_tables/design.md) | 상태 코드나 이름공간 원소와 그 뒤의 표를 구분한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../30-nvm_boundaries/22-separate_field_tables/design.md](../../30-nvm_boundaries/22-separate_field_tables/design.md) | 상태 코드나 이름공간 원소와 그 뒤의 표를 구분한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../30-nvm_boundaries/24-cns_header/design.md](../../30-nvm_boundaries/24-cns_header/design.md) | 1.0a에서 반복되는 CNS 열의 이름과 O/M 뒤에 실제 인쇄된 각주 1을 대조한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../30-nvm_boundaries/24-cns_header/design.md](../../30-nvm_boundaries/24-cns_header/design.md) | 1.0a에서 반복되는 CNS 열의 이름과 O/M 뒤에 실제 인쇄된 각주 1을 대조한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../30-nvm_boundaries/27-descriptor_list/design.md](../../30-nvm_boundaries/27-descriptor_list/design.md) | 131·139번의 첫 머리 아래 구분과 뒤 표의 안표·목록 끝을 대조해 반복되는 머리 한 행을 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../30-nvm_boundaries/27-descriptor_list/design.md](../../30-nvm_boundaries/27-descriptor_list/design.md) | 131·139번의 첫 머리 아래 구분과 뒤 표의 안표·목록 끝을 대조해 반복되는 머리 한 행을 확인한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../30-nvm_boundaries/33-separate_namespace_tables/design.md](../../30-nvm_boundaries/33-separate_namespace_tables/design.md) | 이름공간 표의 원래 각 부분과 다음에 나오는 정렬·세분도 표의 처음부터 끝까지 대조한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../30-nvm_boundaries/33-separate_namespace_tables/design.md](../../30-nvm_boundaries/33-separate_namespace_tables/design.md) | 이름공간 표의 원래 각 부분과 다음에 나오는 정렬·세분도 표의 처음부터 끝까지 대조한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../30-nvm_boundaries/36-reference_grids/design.md](../../30-nvm_boundaries/36-reference_grids/design.md) | 상태 참조 표의 격자에서 안표가 이어지는 원래 위치와 두 열을 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../30-nvm_boundaries/36-reference_grids/design.md](../../30-nvm_boundaries/36-reference_grids/design.md) | 상태 참조 표의 격자에서 안표가 이어지는 원래 위치와 두 열을 확인한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../30-nvm_boundaries/39-join_reference_bits/design.md](../../30-nvm_boundaries/39-join_reference_bits/design.md) | 같은 바이트에 걸친 두 비트 표와 첫 설명을 원문대로 잇는다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../30-nvm_boundaries/39-join_reference_bits/design.md](../../30-nvm_boundaries/39-join_reference_bits/design.md) | 같은 바이트에 걸친 두 비트 표와 첫 설명을 원문대로 잇는다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../30-nvm_boundaries/40-column_headers/design.md](../../30-nvm_boundaries/40-column_headers/design.md) | 한 쪽에서 끝나는 목록과 예약 표의 머리행과 전폭 분류를 구분한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../30-nvm_boundaries/40-column_headers/design.md](../../30-nvm_boundaries/40-column_headers/design.md) | 한 쪽에서 끝나는 목록과 예약 표의 머리행과 전폭 분류를 구분한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../31-nvm_examples/15-example_tables/design.md](../../31-nvm_examples/15-example_tables/design.md) | 범위·결과 예시의 바깥 표와 안표를 원래 글자·좌표로 구분한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../31-nvm_examples/15-example_tables/design.md](../../31-nvm_examples/15-example_tables/design.md) | 범위·결과 예시의 바깥 표와 안표를 원래 글자·좌표로 구분한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../31-nvm_examples/18-join_example_entry/design.md](../../31-nvm_examples/18-join_example_entry/design.md) | 55:40 값에서 두 쪽에 따로 인쇄된 안표의 머리와 본문을 연결한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../31-nvm_examples/18-join_example_entry/design.md](../../31-nvm_examples/18-join_example_entry/design.md) | 55:40 값에서 두 쪽에 따로 인쇄된 안표의 머리와 본문을 연결한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../32-nvm_paragraphs/10-paragraph_turn/design.md](../../32-nvm_paragraphs/10-paragraph_turn/design.md) | NVM 명령 집합에서 마침표에 쪽이 걸친 두 문장을 대조한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../32-nvm_paragraphs/10-paragraph_turn/design.md](../../32-nvm_paragraphs/10-paragraph_turn/design.md) | NVM 명령 집합에서 마침표에 쪽이 걸친 두 문장을 대조한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../32-nvm_paragraphs/13-word_space/design.md](../../32-nvm_paragraphs/13-word_space/design.md) | 영문 용어 안에 조립 때 삽입된 공백의 위치를 찾는다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../32-nvm_paragraphs/13-word_space/design.md](../../32-nvm_paragraphs/13-word_space/design.md) | 영문 용어 안에 조립 때 삽입된 공백의 위치를 찾는다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../32-nvm_paragraphs/14-limit_word/design.md](../../32-nvm_paragraphs/14-limit_word/design.md) | 서로 다른 쪽의 한 항목에서 non-zero가 나뉜 곳을 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../32-nvm_paragraphs/14-limit_word/design.md](../../32-nvm_paragraphs/14-limit_word/design.md) | 서로 다른 쪽의 한 항목에서 non-zero가 나뉜 곳을 확인한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../61-_cut_spaces/design.md](../61-_cut_spaces/design.md) | 확인된 합성 공백을 제거하고 표시 위치를 맞춘다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../61-_cut_spaces/design.md](../61-_cut_spaces/design.md) | 확인된 합성 공백을 제거하고 표시 위치를 맞춘다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../32-nvm_paragraphs/18-sentence_turn/design.md](../../32-nvm_paragraphs/18-sentence_turn/design.md) | NVM 명령 집합에서 대문자나 번호를 다음 쪽에 인쇄한 같은 문장인지 대조한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../32-nvm_paragraphs/18-sentence_turn/design.md](../../32-nvm_paragraphs/18-sentence_turn/design.md) | NVM 명령 집합에서 대문자나 번호를 다음 쪽에 인쇄한 같은 문장인지 대조한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../32-nvm_paragraphs/22-front_turn/design.md](../../32-nvm_paragraphs/22-front_turn/design.md) | NVM 명령 집합에서 표지와 규격 소개 또는 주소와 공지 사이의 여백·연락처를 대조한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../32-nvm_paragraphs/22-front_turn/design.md](../../32-nvm_paragraphs/22-front_turn/design.md) | NVM 명령 집합에서 표지와 규격 소개 또는 주소와 공지 사이의 여백·연락처를 대조한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../32-nvm_paragraphs/24-footer_space/design.md](../../32-nvm_paragraphs/24-footer_space/design.md) | NVM 명령 집합에서 본문과 꼬리선 아래의 원래 공백을 구분한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../32-nvm_paragraphs/24-footer_space/design.md](../../32-nvm_paragraphs/24-footer_space/design.md) | NVM 명령 집합에서 본문과 꼬리선 아래의 원래 공백을 구분한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../32-nvm_paragraphs/31-front_underlines/design.md](../../32-nvm_paragraphs/31-front_underlines/design.md) | 개정판 공지의 실제 밑줄과 그 위의 원문 문자 번호를 함께 구한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../32-nvm_paragraphs/31-front_underlines/design.md](../../32-nvm_paragraphs/31-front_underlines/design.md) | 개정판 공지의 실제 밑줄과 그 위의 원문 문자 번호를 함께 구한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../32-nvm_paragraphs/32-front_starts/design.md](../../32-nvm_paragraphs/32-front_starts/design.md) | 개정판 2쪽에서 서로 다른 공지 문단이 시작되는 원래 줄의 번호를 구한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../32-nvm_paragraphs/32-front_starts/design.md](../../32-nvm_paragraphs/32-front_starts/design.md) | 개정판 2쪽에서 서로 다른 공지 문단이 시작되는 원래 줄의 번호를 구한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../33-nvm_lists/07-tag_items/design.md](../../33-nvm_lists/07-tag_items/design.md) | Write Zeroes 명령과 참조 태그 확인 절에서 글머리표별 인쇄 줄을 대조한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../33-nvm_lists/07-tag_items/design.md](../../33-nvm_lists/07-tag_items/design.md) | Write Zeroes 명령과 참조 태그 확인 절에서 글머리표별 인쇄 줄을 대조한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../33-nvm_lists/08-item_slots/design.md](../../33-nvm_lists/08-item_slots/design.md) | 기존 묶음에서 같은 항목에 해당하는 인쇄 줄과 되돌려 놓을 우선 위치를 찾는다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../33-nvm_lists/08-item_slots/design.md](../../33-nvm_lists/08-item_slots/design.md) | 기존 묶음에서 같은 항목에 해당하는 인쇄 줄과 되돌려 놓을 우선 위치를 찾는다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../33-nvm_lists/10-tag_turn/design.md](../../33-nvm_lists/10-tag_turn/design.md) | 앞쪽에서 시작한 참조 태그 항목이 뒤쪽 첫 두 줄에서 끝나는지 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../33-nvm_lists/10-tag_turn/design.md](../../33-nvm_lists/10-tag_turn/design.md) | 앞쪽에서 시작한 참조 태그 항목이 뒤쪽 첫 두 줄에서 끝나는지 확인한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../33-nvm_lists/14-dword_lines/design.md](../../33-nvm_lists/14-dword_lines/design.md) | 명령 더블워드 14를 목록으로 오인할 수 있는 두 쪽의 원문을 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../33-nvm_lists/14-dword_lines/design.md](../../33-nvm_lists/14-dword_lines/design.md) | 명령 더블워드 14를 목록으로 오인할 수 있는 두 쪽의 원문을 확인한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../33-nvm_lists/15-dword_turn/design.md](../../33-nvm_lists/15-dword_turn/design.md) | 명령 더블워드 본문의 다섯 줄과 세 줄이 하나의 문단으로 이어지는지 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../33-nvm_lists/15-dword_turn/design.md](../../33-nvm_lists/15-dword_turn/design.md) | 명령 더블워드 본문의 다섯 줄과 세 줄이 하나의 문단으로 이어지는지 확인한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../33-nvm_lists/20-ring_items/design.md](../../33-nvm_lists/20-ring_items/design.md) | 판본과 쪽에 해당하는 작은 원의 원문 항목을 모두 구한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../33-nvm_lists/20-ring_items/design.md](../../33-nvm_lists/20-ring_items/design.md) | 판본과 쪽에 해당하는 작은 원의 원문 항목을 모두 구한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../33-nvm_lists/22-ring_turn/design.md](../../33-nvm_lists/22-ring_turn/design.md) | 작은 원이 걸린 쪽 경계에서 앞 항목이 끝나는지 나머지 두 줄이 이어지는지 판별한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../33-nvm_lists/22-ring_turn/design.md](../../33-nvm_lists/22-ring_turn/design.md) | 작은 원이 걸린 쪽 경계에서 앞 항목이 끝나는지 나머지 두 줄이 이어지는지 판별한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../33-nvm_lists/25-early_items/design.md](../../33-nvm_lists/25-early_items/design.md) | 설명과 항목을 잘못 이어 읽은 초기 개정판의 인쇄 줄을 구분한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../33-nvm_lists/25-early_items/design.md](../../33-nvm_lists/25-early_items/design.md) | 설명과 항목을 잘못 이어 읽은 초기 개정판의 인쇄 줄을 구분한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../33-nvm_lists/29-early_turn/design.md](../../33-nvm_lists/29-early_turn/design.md) | 초기 여섯 판에서 새 조건과 앞 항목이 다음 쪽으로 이어지는 경우를 구분한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../33-nvm_lists/29-early_turn/design.md](../../33-nvm_lists/29-early_turn/design.md) | 초기 여섯 판에서 새 조건과 앞 항목이 다음 쪽으로 이어지는 경우를 구분한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../33-nvm_lists/35-indented_item/design.md](../../33-nvm_lists/35-indented_item/design.md) | 원문 기호 한 줄과 그 뒤에 독립 문단으로 나뉜 같은 항목의 뒷줄을 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../33-nvm_lists/35-indented_item/design.md](../../33-nvm_lists/35-indented_item/design.md) | 원문 기호 한 줄과 그 뒤에 독립 문단으로 나뉜 같은 항목의 뒷줄을 확인한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../33-nvm_lists/40-recent_turn/design.md](../../33-nvm_lists/40-recent_turn/design.md) | 최근 세 판에서 독립한 항목과 다음 쪽에 두 줄 더 이어지는 설명을 구별한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../33-nvm_lists/40-recent_turn/design.md](../../33-nvm_lists/40-recent_turn/design.md) | 최근 세 판에서 독립한 항목과 다음 쪽에 두 줄 더 이어지는 설명을 구별한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../33-nvm_lists/44-separate_lead/design.md](../../33-nvm_lists/44-separate_lead/design.md) | 다음 항목의 도입으로 연결하면 안 되는 독립 접속사와 앞 항목의 설명을 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../33-nvm_lists/44-separate_lead/design.md](../../33-nvm_lists/44-separate_lead/design.md) | 다음 항목의 도입으로 연결하면 안 되는 독립 접속사와 앞 항목의 설명을 확인한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../26-base_notes/05-event_notes/design.md](../../26-base_notes/05-event_notes/design.md) | 네임스페이스 변경 사건의 네 설명 안에서 그림 인용과 주 번호의 문자 경계를 찾는다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../26-base_notes/05-event_notes/design.md](../../26-base_notes/05-event_notes/design.md) | 네임스페이스 변경 사건의 네 설명 안에서 그림 인용과 주 번호의 문자 경계를 찾는다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../26-base_notes/07-prp_cuts/design.md](../../26-base_notes/07-prp_cuts/design.md) | 공통 명령 PRP2 설명에서 네 목록 머리의 인쇄 위치와 순서를 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../26-base_notes/07-prp_cuts/design.md](../../26-base_notes/07-prp_cuts/design.md) | 공통 명령 PRP2 설명에서 네 목록 머리의 인쇄 위치와 순서를 확인한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../26-base_notes/11-related_marks/design.md](../../26-base_notes/11-related_marks/design.md) | 필드와 행, 주 숫자의 인쇄 위치가 일치하면 원문 조각을 복원할 경계를 구한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../26-base_notes/11-related_marks/design.md](../../26-base_notes/11-related_marks/design.md) | 필드와 행, 주 숫자의 인쇄 위치가 일치하면 원문 조각을 복원할 경계를 구한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../60-_footer_box/design.md](../60-_footer_box/design.md) | 본문을 구별한 쪽의 꼬리선 대조 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../60-_footer_box/design.md](../60-_footer_box/design.md) | 꼬리선과 인쇄 번호 및 이웃 본문 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../22-base_references/06-marked_item/design.md](../../22-base_references/06-marked_item/design.md) | 목록의 주 문장과 들여 쓴 줄에서 같은 번호가 두 번 인쇄된 인용의 문자를 찾는다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../22-base_references/06-marked_item/design.md](../../22-base_references/06-marked_item/design.md) | 목록의 주 문장과 들여 쓴 줄에서 같은 번호가 두 번 인쇄된 인용의 문자를 찾는다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../17-base_drawings/10-printed_drawings/design.md](../../17-base_drawings/10-printed_drawings/design.md) | 표제와 원문, 격자와 선이 일치하는 그림의 조합 근거를 쪽 안에서 모은다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../17-base_drawings/10-printed_drawings/design.md](../../17-base_drawings/10-printed_drawings/design.md) | 표제와 원문, 격자와 선이 일치하는 그림의 조합 근거를 쪽 안에서 모은다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../17-base_drawings/11-scale_number/design.md](../../17-base_drawings/11-scale_number/design.md) | 비트 눈금 절의 번호 자리 이미지를 같은 쪽의 다른 절과 대조한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../17-base_drawings/11-scale_number/design.md](../../17-base_drawings/11-scale_number/design.md) | 비트 눈금 절의 번호 자리 이미지를 같은 쪽의 다른 절과 대조한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../17-base_drawings/12-panel_boundary/design.md](../../17-base_drawings/12-panel_boundary/design.md) | 도해 인접 문단과 기호로 새로 시작하는 목록 항목의 경계를 구별한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../17-base_drawings/12-panel_boundary/design.md](../../17-base_drawings/12-panel_boundary/design.md) | 도해 인접 문단과 기호로 새로 시작하는 목록 항목의 경계를 구별한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../17-base_drawings/15-transport_numbers/design.md](../../17-base_drawings/15-transport_numbers/design.md) | Identify 명령 아래의 PCIe·Fabrics 두 절에 대응하는 번호 이미지를 함께 찾는다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../17-base_drawings/15-transport_numbers/design.md](../../17-base_drawings/15-transport_numbers/design.md) | Identify 명령 아래의 PCIe·Fabrics 두 절에 대응하는 번호 이미지를 함께 찾는다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

### 1. 섹션·범위

1. layout의 유일 ID·페이지 순서·좌표와 scope의 타입을 검사한다. 실패는 StructureError("INVALID_INPUT",details). N·K는 [../../01-layout/01-layout_source/design.md](../../01-layout/01-layout_source/design.md#캡션-표기-판독)를 따르며 K는 전달받은 rules.caption_pattern을 사용한다. 출력 원문에는 비교용 정규화를 적용하지 않는다.
2. 번호가 있는 Hint 중 캡션 또는 표 후보·image_box 내부 문자로만 구성된 줄을 제외하고 같은 번호·같은 페이지·같은 line_id를 묶는다. 본문 제목과 북마크·목차 제목의 N이 다르면 HEADING_CONFLICT, 같은 번호의 서로 다른 본문 위치면 HEADING_AMBIGUOUS다. 단서 배열은 버리지 않는다. 번호 없는 북마크는 페이지 보조 hints로만 남긴다.
3. 본문 line_id가 있는 후보를 (page,top,left,line_id)순으로 Section으로 만든다. 번호 있는 북마크가 가리킨 쪽에 해당 번호의 섹션이 없으면 [../176-_contents_bookmark/design.md](../176-_contents_bookmark/design.md)에 해당 북마크와 전체 배치, 범위 선택 전의 섹션 배열을 넘긴다. 실제 장과 별도로 목차 행을 가리키는 북마크로 확인되면 원래 HeadingHint 전체를 본래 쪽의 PageData.hints에 보존한다. 이때는 섹션을 만들거나 위치 미확인 구간에 추가하지 않는다. 확인되지 않으면 섹션을 만들지 않고 HEADING_UNLOCATED 지적으로 남긴다. id="section:"+H({doc_id,number,page,char_ids:anchor.char_ids}). uncertain은 해당 후보의 충돌·다중 대응 지적이 있을 때 true, 그 외 false로 시작한다. 제목 문자열은 번호가 있으면 번호 뒤에서, 없으면 제목 줄 전체에서 가져온다. 충돌이나 다중 대응이 있으면 제목 줄의 Fragment를 anchor로 쓴다. 나머지는 제목 줄, 번호, 해당 배치 쪽과 전체 배치를 [../174-_numbered_anchor/design.md](../174-_numbered_anchor/design.md)에 넘겨 받은 원문 근거를 쓴다. 이 anchor를 섹션 ID와 위치, 제목 문자 집합 및 본문에서 제외할 section_heading에 동일하게 사용한다. 지원 단서는 원래 줄 ID를 유지한다. 번호만 있는 굵은 줄이 캡션 후보여도 실제 인접 영역과 사이 문구를 확인하고, 복원된 제목 문자를 다시 캡션으로 소비하지 않는다.
   - 충돌과 다중 대응이 없고 제목 줄이 Appendix와 공백으로 시작하면 [../207-_appendix_title/design.md](../207-_appendix_title/design.md)에 전체 배치·해당 쪽·줄·번호와 첫 줄 제목을 전달한다. 두 줄이 인쇄된 부록이면 반환된 근거를 위의 anchor 대신 사용하고, 원래 첫 줄 제목 뒤에 새 근거에서 첫 줄을 뺀 나머지 문자를 붙인다. 반환된 북마크 단서를 support에 추가한다. 제목의 끝 공백과 쪽 원문을 그대로 보존한다.
   - SPDM에서 여백 번호를 검사하고 같은 번호의 확정 단서가 body 하나이며 첫 문구가 request and 또는 response로 끝나면 [../292-_message_heading/design.md](../292-_message_heading/design.md)에 전체 배치, 해당 쪽, 실제 첫 줄, 번호와 첫 줄의 제목을 넘긴다. 확인된 두 줄의 원문과 전체 표시 제목을 사용해 새 ID와 경로 및 제외 근거를 만든다. 첫 줄 ID·번호와 쪽은 그대로 두고 전체 제목의 outline·toc 단서를 이 순서대로 support에 남긴다. 그 아래 구분선과 물리 쪽 번호도 해당 절 ID별로 기록한다. 두 번째 줄의 글자는 캡션 후보나 그림 내부 문자로 다시 소비하지 않는다.
   - 같은 SPDM·여백 번호·확정 본문 단서 조건에서 Version과 공백으로 시작하고 날짜의 일자가 빈 제목이면 [../294-_dated_heading/design.md](../294-_dated_heading/design.md)에 배치와 해당 쪽·줄·절 번호·기존 제목을 전달한다. 확인한 제목과 원문으로 절을 구성하고 바로 아래 선을 두 줄 제목과 같은 방법으로 다룬다. 목차와 책갈피의 날짜는 그대로 두며 본문 제목의 보조 단서를 새로 만들지 않는다.
   - SPDM에서 여백 번호를 검사할 때 [../337-_code_headings/design.md](../337-_code_headings/design.md)에 전체 배치와 각 쪽을 준다. 확인된 첫 줄은 같은 번호의 기존 단서를 전체 제목의 outline·toc 단서로 바꾸거나 새로 넣는다. 같은 쪽의 다른 단서는 유지한다. 절 원문은 반환한 합친 조각을 쓰고 첫 줄 ID로 소속 검사 근거를 찾는다.
   - 합친 소제목의 배경마다 section_heading으로 글자 없는 evidence 조각 하나를 남긴다. 확인한 획만 해당 쪽의 지역 사본에서 빼고 그 밖의 표·도형·여백은 종전 경로로 처리한다. 원래 배치와 본문에 속한 코드 배경은 그대로 둔다.
   - 위 두 방식으로 복원한 제목마다 새 절 ID와 복원 전 body 단서의 첫 줄 ID를 연결해 둔다. 그림 등 요소와 제목이 겹칠 때 소속 판정에는 완성된 절을 사용하되 소속 지적의 원문 단서는 이 첫 줄과 대조한다.
4. 번호에서 마지막 점 뒤를 제거한 번호가 부모 후보다. 부모가 정확히 하나이고 앞에 있으면 parent_id를 연결한다. 루트 번호는 parent_id=null. 부모 누락·중복·역순은 parent_id=null,uncertain=true와 SECTION_PARENT 지적이다. path는 실제로 연결된 부모부터 자신까지다. 없는 섹션 번호·제목을 만들지 않는다.
   - 범위 선택 전에 배치, 부모 경로를 마친 절 전체, 원래 줄 ID별 줄과 전체 범위를 다룰 때만 지정한 규격 종류를 [../186-_heading_images/design.md](../186-_heading_images/design.md)에 전달한다. 반환된 절별 원문 이미지를 절 순서대로 확인해 (원문 쪽, 이미지 ID)를 모은다. 해당 절의 기존 support 맨 뒤에 source가 number_image인 단서 한 개를 [../../../01-types/24-section/design.md](../../../01-types/24-section/design.md)의 형식으로 붙인다. 나머지 필드와 문자열·원문 좌표·절 ID는 바꾸지 않는다.
5. 직접 내용 범위는 다음 제목 앵커 직전까지다. 요소의 첫 위치가 속한 마지막 제목으로 배정하되 요소 영역에 다음 제목이 들어오거나 제목 자체가 불확실하면 ownership=unresolved,section_id=null,uncertain=true와 SECTION_OWNERSHIP 지적이다. HEADING_UNLOCATED가 있는 페이지의 시작부터 그 뒤 첫 확정 제목 직전까지도 소속 미확정 구간이다. 위치 없는 섹션 북마크의 page=null이면 문서 전체를 확인 구간으로 잡는다. 이 구간의 요소를 이전 섹션으로 확정하지 않는다. 첫 제목 이전은 이 미확정 구간이 아닐 때만 frontmatter다. 문서 앞부분 이외의 미배정 내용을 frontmatter로 바꾸지 않는다.
6. 접두어 p는 number==p 또는 number.startswith(p+".")로 일치한다. target_prefixes=null이면 모든 섹션이 target, 아니면 target 일치→auxiliary 일치 순으로 분류한다. 선택된 섹션의 실제 조상은 ancestor로 남긴다. 어느 쪽에도 해당하지 않는 Section은 최종 sections에서 빼되 앵커를 PageData.hints에 보존한다. 그 내용은 out_of_scope로 보존하고 요소를 만들지 않는다. frontmatter는 include_frontmatter일 때 auxiliary다. 소속 불명 내용은 제외하지 않고 target+unresolved로 남긴다.

### 2. 표·그림 후보

- 여백 번호·무번호 표제를 사용하는 SPDM에서 표 후보 추출이 성공한 쪽은 도해와 그 표제를 구분한 뒤 [../483-_oid_blocks/design.md](../483-_oid_blocks/design.md)에 쪽·절·미연결 제목·제외 문자 ID와 문서 ID를 전달한다. 정해진 OID 예제의 제목과 정의가 같은 절에서 인쇄 배경과 대응하면 그 줄과 여덟 획만 지역 사본에서 뺀다. 원래 배치와 다른 요소는 유지한다.
- 확인한 예제는 배치 순서를 정렬하기 전에 각 쪽의 독립 문단으로 넣는다. 실제 예제 표제는 caption.text로, FALSE와 선언은 본문으로 보존한다. 원문의 물리적 줄과 공백은 문자 조각과 매핑에 남긴다. 첫 본문 줄로 식별자와 위치를 정하고 이 문단의 ID만 따로 기록한다.

- 여백 번호와 무번호 표제를 허용한 SPDM은 [../../15-spdm_tables/19-continued_parts/design.md](../../15-spdm_tables/19-continued_parts/design.md)에 쪽·표 추출 실패와 절 제목 ID를 준다. 온전한 연속 표에서만 머리 한 행짜리 후보의 외곽과 칸을 인쇄 행으로 확장하고 원래 후보는 따로 보관한다. 시간표 설명 열 안에 모두 속한 회전 없는 비굵은 Table 번호 참조는 별도 표제 후보에서 제외한다.
- 해당 시간표의 단순한 칸에 주석 표시와 구조 불확실성이 없으면 [../477-_timing_run/design.md](../477-_timing_run/design.md)에 쪽 번호·열 번호·문자를 전달한다. 시간식의 원문 순서와 위·아래첨자가 확인될 때 그 매핑을 우선한다.
- 전체 범위의 NVMe Base에서 표 후보 추출이 성공하고 여백 메모가 남지 않은 쪽은 번호 표제를 묶기 전 [../../16-base_tables/08-ruled_fields/design.md](../../16-base_tables/08-ruled_fields/design.md)에 쪽과 제외 ID를 전달한다. 새 배치가 반환되면 그 줄을 위·왼쪽·ID 순으로 다시 정렬한다. 격자의 원래 문자와 선을 사용해 일반 후보처럼 표제를 배정하고 반복 머리와 행을 연결한다.
- 전체 범위 NVMe Base의 같은 크기인 두 쪽에서 표 추출에 성공하고 모호한 표제가 없으며 두 경계가 닫혀 있으면 [../../16-base_tables/11-separate_fields/design.md](../../16-base_tables/11-separate_fields/design.md)에 두 표와 첫 쪽 번호를 전달한다. 독립된 필드 전환이 확인되면 두 표를 분리하고 연결 지적을 추가하지 않는다.
- 두 격자의 우변 분리가 실패한 전체 범위의 NVMe Base 22칸 후보에서는 여백 메모와 표본이 없고 검출 후보 하나가 원본과 같은 경우에만 [../../16-base_tables/14-speed_columns/design.md](../../16-base_tables/14-speed_columns/design.md)에 쪽, 원래 후보와 제외 ID를 전달한다. 왼쪽 겹선이 복원되면 해당 칸으로 [../124-_word_tables/design.md](../124-_word_tables/design.md)를 한 번 더 호출한다. 이미 확인한 바깥 설명 줄 끝 공백 한 개만 이 격자 검사에서 제외한다. 영역·문자 배정에는 원래 공백까지 모두 포함하고 이미지와 다른 후보·표제·절 제목·도형의 충돌은 일반 분리와 동일하게 검사한다.
- 전체 범위 NVMe Base의 인접한 두 쪽에서 추출한 24칸과 뒤의 두 격자는 [../../16-base_tables/19-limit_parts/design.md](../../16-base_tables/19-limit_parts/design.md)에 쪽·표제·제외 ID를 전달해 확인한다. [../440-_limit_arrow/design.md](../440-_limit_arrow/design.md)로 첫 예시의 방향과 일곱 획, 본체 밑으로 5 초과 7 미만 내려온 자루를 확인했을 때만 자루가 격자 밖에서 다른 글자·이미지·선과 겹치지 않는지도 확인한다. 일치한 격자와 일곱 획의 실제 범위를 함께 보존한 뒤 이 획만 독립 도형 탐색에서 제외한다. 다음 쪽의 서로 다른 두 표와 중앙의 가는 사각형 네 개가 네 행에 하나씩 대응하면 한 표로 묶고 위쪽 상태 행을 머리로 보지 않는다. 같은 절의 끝과 처음에 있는 두 표만 [../../16-base_tables/20-limit_rows/design.md](../../16-base_tables/20-limit_rows/design.md)로 연결한다. 원래 표제와 각 쪽 좌표를 유지하고, 화살표의 의미는 검수에 남기며 Notes와 뒤 예시는 묶지 않는다.
- NVMe Base의 전체 대상 범위에서 표제가 반복되지 않은 로그 식별자 주석은 [../../16-base_tables/53-log_note_boxes/design.md](../../16-base_tables/53-log_note_boxes/design.md)에 앞뒤 두 쪽과 제외 문자를 넘겨 대조한다. 좌우 끝이 더 긴 가로선은 앞 표에 접하거나 조금 떨어져 있어도 그 표의 추가 근거다. 뒤쪽의 첫 후보가 다른 영역과 겹치지 않고 표제나 이미지가 없는 도형이며 앞 표와 같은 절의 대상일 때 [../../16-base_tables/54-log_note_parent/design.md](../../16-base_tables/54-log_note_parent/design.md)에서 실제 조립한 머리와 주를 다시 확인한다.
  - 이때만 안쪽 한 칸을 주석 행으로 판독하고 원래 바깥 범위를 근거로 더한다. 끝의 작은 공백은 바깥 문단에 남긴다. 첫 표의 마지막 행은 4열을 합친 한 칸이며 뒤쪽은 머리 없이 한 칸뿐이다. 두 쪽의 선이 닫혀 있어도 확인한 앞 표의 식별자와 일치하면 같은 행을 이어 두 쪽의 근거와 계보, 원문 글자 및 대응 위치를 보존한다. 다른 표제·다른 절 및 뒤따르는 쪽이 없는 발췌에는 이 연결을 적용하지 않는다.
- 같은 범위에서 NVM 명령 집합별 로그 식별자 표의 오른쪽 위에만 붙은 무제 그림은 [../../16-base_tables/57-log_header_tip/design.md](../../16-base_tables/57-log_header_tip/design.md)로 확인한다. 절과 한 줄 표제의 소속이 명확하고 안표나 다른 근거 조각이 없는 5행 4열 표를 대상으로 한다. 같은 절의 표제 후보·이미지·격자·직접 문자가 없는 세 획이 한 곳이고, 표와 맞닿은 나머지 한 변까지 원문 그대로 확인되면 끝 조각을 표의 원문 근거에 더한다. 머리와 실제 칸 및 앞뒤의 독립 공백은 옮기지 않는다.
- 호스트 메모리 기술자 목록에서도 같은 절과 한 줄 표제 및 원래 격자에 대응하는지 먼저 확인한다. 7행 2열에 전폭으로 생략한 행이 있고, 두 세로선이 별도의 무제 그림으로 남아 있으면 [../../16-base_tables/61-buffer_list_frame/design.md](../../16-base_tables/61-buffer_list_frame/design.md)로 두 선의 테두리와 원문을 확인한다. 양쪽 모두 맞는 경우에만 전체 외곽 및 좌우 선을 기존 표의 근거에 추가한다. 뒤쪽의 기술자 표와 6행인 판형은 이 대상에서 제외한다.
- NVMe Base 전체 범위의 호스트 메모리 속성 표에서 6행 2열과 한 줄 표제·확정된 절 소속을 확인한다. 안표가 없고 여백선 후보가 있으면 [../../16-base_tables/62-buffer_attribute_marks/design.md](../../16-base_tables/62-buffer_attribute_marks/design.md)로 인쇄선과 직접 문자를 대조한다. 각 칸과 인쇄선의 차이가 1.5 이하이고 모든 칸이 원래 문자를 포함할 때에만 변경 표시의 대조 범위에 인쇄선을 사용한다. 15:12의 두 줄 인용과 각각의 밑줄·취소선 및 두 줄에 걸친 한 개의 여백선을 확인한다. 문자와 칸은 이동하지 않는다.
- NVMe Base 전체 범위에서 표 검출 실패·별도 주석 영역이 없는 쪽은 [../../16-base_tables/32-inset_grids/design.md](../../16-base_tables/32-inset_grids/design.md)에 제외 ID와 함께 전달한다. 겹쳐 검출된 CDP 응답, UUID, SGL 지원과 Connect 응답 Dword 0의 안쪽 격자를 분리한 뒤 정상 표제·행·열·문자 배정 절차를 따른다. 원문의 개정 인용 표기와 설명 열의 공백을 지우지 않는다.
- NVMe Base 전체 범위에서 표 추출이 정상이고 다른 보정이나 주석과 겹치지 않은 Identify Controller 후보는 [../../18-base_identify/06-controller_grids/design.md](../../18-base_identify/06-controller_grids/design.md)로 대조한다. 안표가 오른쪽으로 더 길면 [../../18-base_identify/02-controller_area/design.md](../../18-base_identify/02-controller_area/design.md)로 배정 범위만 늘린다. 실제 바깥 폭은 별도 원문 근거와 열 대조에 유지한다. [../../18-base_identify/07-controller_crossings/design.md](../../18-base_identify/07-controller_crossings/design.md)에서 찾은 CTRATT의 겹친 문자는 TABLE_GRID에 남긴다. OAES 뒤에서 CTRATT가 시작되는 조각의 잘린 설명 칸은 미판독으로 보존하며 안의 값 표는 실제 별도 칸으로 둔다. 다른 겹침도 검수 상태를 유지한다.
- 같은 절에서 열이 맞고 양쪽 선이 닫힌 5열 표는 [../../18-base_identify/08-controller_field/design.md](../../18-base_identify/08-controller_field/design.md)로 표제가 생략된 다음 필드를 대조한다. 같은 표제와 머리 아래 비어 있는 앞 네 칸에 대해서는 비트 표의 세 세로선과 [../../18-base_identify/12-controller_bits/design.md](../../18-base_identify/12-controller_bits/design.md)로 같은 설명인지 확인한다. 이어지는 안표는 머리 추정을 생략한다. 뒷부분을 확인한 경계에서만 바깥 행과 비트 표의 계보·원문·참조를 함께 갱신한다.
- Identify Controller의 비트 설명에 편집된 인용이 있으면 열 소속을 유지한 채 기존 셀의 밑줄·취소선 대조를 적용한다. 안표와 그 직접 부모 바깥의 장애물, 다른 하위 표와 같은 높이의 글자, 실제 여백 획과 인용 줄까지 맞는 경우에만 표시를 해당 안표의 원문 근거로 보존한다. 앞쪽 OAES의 머리와 연속된 안표를 포함하며 속성의 겹침 검수는 해제하지 않는다.
- Controller Capabilities and Features가 열 이름 뒤의 전체 폭 행이고 세 지원 열의 주 번호가 모두 다음 줄에 있으면 반복 열 이름만 머리로 둔다. 첫 행을 실제 열 순서대로 확인한 다섯 열의 Disc 약호 또는 복구한 RRLS 비트 설명은 [../484-_controller_note/design.md](../484-_controller_note/design.md)로 글자 다음 주 번호와 원문 공백을 되돌린다. OAES와 마찬가지로 CRCAP의 편집된 인용과 여백 획도 비트 설명의 근거로 확인한다.
- Identify Controller의 지원 주는 표제와 첫 행의 열 순서를 먼저 확인하고 해당 행 첫 열의 값과 실제 약호·주 번호 조합이 맞는 경우에만 적용한다. 23:04·63:24·99:96·259와 Fabric Specific의 1795:1792부터 1807까지 인쇄된 지원 열과 번호를 확인한다. 머리 없는 99:96은 다섯 칸과 CTRATT의 직접 비트 표를 함께 요구한다. 복구 수준은 세 열과 다섯 열 형식 모두에서 Bit 또는 Bits, Definition 또는 Description과 35칸을 대조한다. 지원 열 이름의 주 번호를 먼저 복구한 뒤 반복 머리를 판단한다.
- 번호가 두 줄인 경우 지원 주 번호를 대조하기 전에 [../486-_controller_range/design.md](../486-_controller_range/design.md)로 바이트 범위 안쪽의 합성 공백을 대조한다. 원문에 인쇄된 끝 공백과 각 줄의 근거를 유지한다.
- NVMe Base 전체 범위에서 Sanitize Status Log Page의 SPROG 뒤로 표제와 머리 없이 03:02 한 행이 한 쪽을 채우고 세 번째 쪽에 같은 번호와 머리가 돌아오면 [../../19-base_sanitize/05-sanitize_grids/design.md](../../19-base_sanitize/05-sanitize_grids/design.md)로 세 쪽의 격자를 확인한다. 실패한 쪽과 다른 보정·여백 주석이 있는 곳은 보정에서 제외한다. 앞 표는 유지하고 복귀한 쪽의 비트·상태값 계속 부분에 새 머리를 만들지 않는다. 03:02의 비트 설명에 있는 수정선과 인용은 그 안표에 남긴다.
- 같은 절에서 바깥 두 열과 닫힌 선, 각 쪽의 역할과 원문 순서를 대조해 01:00과 03:02를 잇는다. 다음 쪽의 빈 바이트 칸을 확인한 뒤 [../../19-base_sanitize/08-sanitize_children/design.md](../../19-base_sanitize/08-sanitize_children/design.md)의 연결이 성립할 때만 열린 설명과 안표를 함께 병합한다. 반복 표제와 머리, 바깥 설명 및 비트 설명의 서로 다른 공백, 바뀐 참조와 각 층의 계보를 보존한다.
- [../../19-base_sanitize/10-sanitize_info/design.md](../../19-base_sanitize/10-sanitize_info/design.md)로 바이트 36의 설명과 하위 상태 표를 확인한다. 바깥 예약 행과 각 층의 끝 공백을 인쇄선으로 구분한다. 7:4와 3:0에 같은 인용이 각각 두 번 인쇄되어 있으면 두 칸의 직접 문자만으로 변경 획을 대조한다. 3:0 안에 있는 세 열 표 자체를 장애물로 남겨 그 위 설명의 변경선만 연결한다. 이때만 여백 표시의 끝 6포인트가 비어 있고 다음 줄이 실제로 시작하는지 추가 대조한다.
- NVMe Base 전체 범위에서 Identify – CNS Values의 여섯 열 또는 일곱 열을 확인한다. 첫 열의 값을 [../118-_raised_note/design.md](../118-_raised_note/design.md)에 전달해 Definition 문장의 끝과 주 번호를 대조한다. 일곱 열의 00h·11h·1Fh·16h는 [../487-_cns_note/design.md](../487-_cns_note/design.md)로 지원 여부 및 CSI의 주와 원래 공백까지 확인한다. CNS 여섯 열과 Identify Controller 세 열의 최상위 표에서는 표제와 머리, 각각 Active Namespace Management와 00h 또는 Controller Capabilities and Features와 01:00이 확인되면 분류를 본문에 남긴다.
- NVMe Base 전체 범위에서 앞의 Identify Controller 형식에 맞지 않으면 [../../20-base_fields/08-field_grids/design.md](../../20-base_fields/08-field_grids/design.md)로 세 열 또는 다섯 열의 반복 머리·빈 바이트와 뒤의 인쇄 격자를 대조한다. 자동 검출에서 본표와 비트 표가 한 격자가 된 경우에만 겹친 부분을 다시 나눈다. ONCS의 다음 필드인 FUSES와 열이 섞이거나 SANICAP이 표제 없이 인쇄된 경우에는 원래 후보 수와 독립된 외곽선까지 확인한다.
- 머리 없는 독립 필드에는 앞쪽의 OAES·MXTMT·NN과 이어지는 CTRATT·SANICAP·ONCS 및 각 열을 대조한다. ONCS의 마지막 비트 설명과 주석은 [../../20-base_fields/09-oncs_note/design.md](../../20-base_fields/09-oncs_note/design.md)로 확인한다. 안쪽 비트 격자가 이어지는 경우에는 다음 쪽의 실제 안표와 앞쪽 마지막 안표의 세 세로선이 일치하고 원문 번호·문장 연결이 확인되어야 바이트를 한 행으로 잇는다. 표제 없이 한 행을 채운 비트 8의 뒷부분과 그 다음 0번 비트 아래의 주석도 구분한다.
- SANICAP의 비트·값 표와 두 쪽에 걸친 05 설명에도 수정선 판독을 적용한다. 해당 설명의 글자와 직접 인용의 획, 다음 문단의 공백 및 실제 시작 위치와 값 표의 범위를 대조한 뒤 맞는 표시만 연결한다. 머리만 있던 OAES 비트 표는 다음 쪽의 31과 연결하며, 오름차순 RRLS와 내림차순 RRLS는 원래 순서를 유지한다.
- 다섯 열의 253·254·255 뒤에서 시작하는 OACS는 [../../20-base_fields/10-oacs_start/design.md](../../20-base_fields/10-oacs_start/design.md)로 마지막 두 행의 폭을 따로 대조한다. 그 격자만 바꾸고 다음 쪽의 11과 실제로 같은 세로선일 때만 연결한다.
- 편집 메모의 테두리·지시선·화살촉 및 비트 칸 안의 수정 전후 참조가 모두 대응하는 TRATTR에서는 본문 45칸과 안표 10칸을 유지한다. 2의 MRTLL 설명에 찍힌 두 참조를 여백선과 대조할 때만 독립된 메모 줄을 제외한다. 메모의 잘린 문자와 지적은 그대로 두고 두 참조의 효력은 선택하지 않는다.
- [../../20-base_fields/11-power_states/design.md](../../20-base_fields/11-power_states/design.md)로 DCTYPE의 값 열과 전력 상태 0·1·2·31의 실제 끝을 확인한다. 31의 밑줄과 취소선은 Vendor Specific 분류가 시작하는 원문 가로선을 기준으로 대조하고 마지막 주석이 끝난 다음의 독립 공백은 밖에 둔다.
- 하나의 비트 안표를 가진 ENDSFS의 설명에서 두 인용 쌍과 인쇄 획을 각각 대조한다. 비트 머리가 시작하는 위치를 기준으로 설명의 마지막 두 줄과 여백 변경 표시를 묶고 비트 표 안의 설명은 그 표시의 대상에서 뺀다.
- Identify Controller의 마지막 바이트와 전폭 주석 뒤에 독립된 전압 센서 표가 시작하는 경우 [../../20-base_fields/12-voltage_boundary/design.md](../../20-base_fields/12-voltage_boundary/design.md)로 양쪽 표제의 인쇄 위치·번호·필드 및 안표를 대조한다. 원문에서 두 표가 완결된 경우 연결을 시도하지 않는다.
- NVMe Base 전체 범위에서만 [../../21-base_logs/05-log_grids/design.md](../../21-base_logs/05-log_grids/design.md)로 양쪽의 같은 표제와 반복 머리, 끝과 첫 바이트를 확인한다. Endurance Group과 Predictable Latency의 두 방향 비트 순서, Reclaim Unit Handle의 두 형식과 2h의 문장 경계를 각각 대조한다. 다른 후보는 그대로 두고 원문에서 확인한 격자만 바꾼다. 머리가 없는 안표에는 새 머리를 추정하지 않는다.
- 한 바이트에서 양쪽의 안표가 각각 하나인 로그는 [../../19-base_sanitize/11-log_child/design.md](../../19-base_sanitize/11-log_child/design.md)로 바이트별 비트·값의 마지막과 첫 행 및 후속 바이트를 확인한다. 같은 값의 설명이 나뉜 2h만 한 셀로 잇고 다른 번호의 행 순서는 유지한다. 안표를 연결하지 못하면 해당 바이트의 쪽 연결도 보류한다.
- Tracked Memory Change·Power Measurement·Discovery Information Management의 데이터 표에서 전폭 Header는 첫 필드와 원문 표제가 일치할 때 본문으로 남긴다. 다음 쪽의 반복 머리로는 Bytes와 Description 및 필요한 O/M1만 대조한다. 같은 쪽의 Data Pointer 등 별도 표제와 후속 안표는 독립적으로 유지한다.
- ANA Group Descriptor format에서는 바이트 16과 03:00의 설명 끝을 인쇄선 기준으로 확인한다. 신판의 Header와 Namespace Identifier List를 전폭 본문 행으로 지키고 쪽이 바뀔 때 실제 두 열 머리의 근거만 별도 유지한다.
- Power Measurement Log Page의 3:2·47:44와 Power Histogram Descriptor의 7:4는 표제, 바깥 행과 열, 안쪽 비트 행 수 및 필드 문구를 대조한다. 원문에서 같은 인용의 밑줄과 취소선이 두 벌이고 실제 여백 막대와 위치가 맞으면 비트 표에만 그 근거를 남긴다. 대응하는 표시가 없는 43:40과 독립된 다음 표·문단은 원래의 소속을 유지한다.
- 이 비트 설명에 한해 [../../16-base_tables/24-framed_tables/design.md](../../16-base_tables/24-framed_tables/design.md)의 인쇄 격자가 하나이고 전 칸의 행·열·경계 위치와 문자 소속이 검출 결과와 일치하면 밑줄과 취소선은 실제 인쇄선 안에서 검사한다. 검출된 칸의 좌표와 문자 배정은 바꾸지 않는다.
- NVMe Base 전체 범위에서만 다른 표·그림에 배정되지 않은 한 줄 후보를 [../../22-base_references/03-body_reference/design.md](../../22-base_references/03-body_reference/design.md)로 확인한다. 한 문장 안에서 들여쓰기와 문자 ID가 일치하고 중간의 인쇄선 및 다른 줄이 없는 인용은 본문에 남긴다. [../../22-base_references/04-metadata_lines/design.md](../../22-base_references/04-metadata_lines/design.md)가 두 쪽의 Host Metadata 문장과 별도의 실제 표제를 확인하면 그 두 줄 사이에서만 대문자 Figure의 문단 연결을 허용한다. 쪽 실패·절·방향·목록·다단 배치·배경 경계의 기존 제약은 유지한다.
- 초기화 목록에서 두 줄로 시작한 12번 항목만 다음 쪽의 세 줄과 후속 문단을 [../../22-base_references/05-event_tail/design.md](../../22-base_references/05-event_tail/design.md)로 확인한다. 다음 항목 없이 목록이 닫혀도 본문 들여쓰기와 원문이 이어지면 알림 요청을 하나로 복원한다. After performing 문단을 따로 유지하고 문단 배경·절과 다단 및 쪽 실패 제한은 그대로 적용한다.
- NVMe Base 전체 범위의 네 열에서 [../../23-base_boundaries/03-register_bits/design.md](../../23-base_boundaries/03-register_bits/design.md)가 CMBSWTP·CMBEBS의 머리 없는 뒤쪽 비트와 단위 표를 확인하면 중간 행을 제거하지 않고 한 표로 잇는다. 양쪽의 인쇄선과 절이 일치해야 하며 두 쪽의 실제 비트가 다르므로 끝 행과 첫 행의 설명을 합치지 않는다.
- NVMe Base 전체 범위의 Example Device Self-test Operation은 [../../23-base_boundaries/05-segment_start/design.md](../../23-base_boundaries/05-segment_start/design.md)로 뒤쪽의 구분선이 구간 6에만 있는지 확인한다. 앞쪽 Segment 칸을 같은 폭의 두 열로 나타낸 뒤 기존 머리와 쪽 연결 규칙을 적용한다. Extended only의 인쇄 위치만 보존하며 의미나 적용 범위는 확정하지 않는다.
- NVMe Base 전체 범위에서 [../../24-base_examples/06-lba_examples/design.md](../../24-base_examples/06-lba_examples/design.md)로 LBA 상태 예시의 바깥 세 열과 값 칸의 안표를 대조한다. 두 줄 표제의 내부 참조 번호는 인쇄대로 두고 같은 예시의 반복 머리만 쪽 경계에서 연결한다. 앞뒤의 서로 다른 두 예시를 같은 표로 묶지 않는다.
- NVMe Base 전체 범위의 원격 측정 표에서 [../../21-base_logs/06-telemetry_note/design.md](../../21-base_logs/06-telemetry_note/design.md)가 382의 0h·1h와 뒤쪽의 나머지 값 문장 및 383을 확인하면 닫힌 선 뒤 첫 행을 382와 잇는다. 앞쪽에서 예약 문장까지 끝난 판본에는 적용하지 않는다.
- Voltage Measurement Log Page와 Interval Voltage Measurement Descriptor에서 전압 센서와 값 설명을 비트 표의 열·행 수 및 위치로 확인한다. VSM과 VSSS·VSSL·VSSV 및 VOLV의 변경선은 각각 안표의 직접 인용과 대조한다. OVTS·UVTS는 바깥 타임스탬프 설명에 속하므로 해당 칸에서 두 벌의 인용과 다음 문단을 확인한다. 구획 행을 보존하며 반복 머리만 제거하고 두 표와 인접 표제는 독립적으로 둔다.
- NVMe Base 전체 범위에서 잘린 메모의 화살촉과 인용을 대조할 때 비트 표와 대응하지 않는 13칸은 [../489-_port_note/design.md](../489-_port_note/design.md)로 확인한다. 정확히 한 표의 주석과 대응하면 해당 쪽의 표 밖에 있는 별도 변경 표시를 [../490-_note_prose/design.md](../490-_note_prose/design.md)로 확인하고 본문의 인용과 막대 위치를 함께 보존한다. 여백의 문자, 잘림 지적, 실제 인용과 그 밑줄·취소선은 지우거나 보충하지 않는다.
- Identify의 Power State Descriptor Data Structure 안에서 MIIELL과 세 시간 척도는 목록이나 조건문, 세 시간 필드는 안쪽의 4행 값 표를 직접 확인한다. 그 앞의 한 줄·두 줄 반복 인용을 변경선과 대조한다. 첫 설명 및 중간 세 설명의 실제 값 표와 주위를 가리는 다른 표는 장애물로 유지한다.
- NVMe Base 전체 범위에서 [../../25-base_support/01-support_frame/design.md](../../25-base_support/01-support_frame/design.md)으로 확인한 Fabrics 지원 표제의 두 배경은 해당 표의 위치 근거로만 둔다. [../../25-base_support/03-support_header/design.md](../../25-base_support/03-support_header/design.md)가 열과 위첨자를 확인하면 직접 주 번호를 이름 뒤에 놓고 아래 세 열도 반복 머리에 포함한다. 각 판에서 같은 표제의 분할은 연결하고, [../../25-base_support/04-separate_support/design.md](../../25-base_support/04-separate_support/design.md)가 닫힌 두 표의 명령 목록과 주석을 확인하면 두 표는 구분한다.
- 6열 Opcodes for NVM Commands 표에서는 세 줄의 머리에서 각각 주 1·2·3이 이름보다 먼저 읽히고 끝 공백만 보통체이면 원문 위치로 복귀한다. 주 4와 각주의 원래 열은 보존한다.
- NVMe Base 전체 범위에서 [../../26-base_notes/03-note_cuts/design.md](../../26-base_notes/03-note_cuts/design.md)에 표제와 열 수, 바깥 표 또는 안표의 원래 셀과 문자를 넘긴다. 앞서 읽은 주 번호만 실제 높이와 열별 값에 맞는 경우 원래 글자 순서로 복원한다. 격자·표제·번호와 문구의 대응은 유지한다. 이름의 두 줄과 마지막 공백도 같은 칸에 둔다.
- 두 열의 변경선을 확인할 때는 원래 검출 순서에 관계없이 해당 행의 독립된 첫 열에서 가로 한두 줄을 읽는다. 범위가 모호하거나 안표·누락·잘림이 있는 첫 열을 판정에 쓰지 않는다. 비동기 이벤트의 00h, 하드웨어 오류의 0Bh, CRD와 RGID 및 CNTID의 직접 설명에서 실제 변경선과 문단 또는 목록의 간격을 대조한다. Endurance Group의 00은 Critical Warning 설명의 두 줄과 바로 아래 6행 2열 비트 표 사이 간격을 확인한다. Set Features의 마지막 UUID Index 설명에 붙은 막대가 아래쪽 독립 문단까지 이어졌다면 [../493-_feature_tail/design.md](../493-_feature_tail/design.md)에서 두 위치의 원문을 확인한다. 셀·문단의 밑줄과 취소선은 따로 남기고 한 막대만 표와 문단에 각각 근거로 둔다. Discovery의 Entry 0에서 세 줄에 걸치는 두 인용은 한 칸에 두고 표시의 높이를 각각 확인한다.
- NVMe Base 전체 범위의 잠금 로그와 Discovery 항목은 바깥 바이트의 설명과 비트 설명의 작은 공백을 각각 실제 칸에 둔다. 잠금 로그의 확장 형식은 이미 분리된 격자와 쪽 쌍으로 확인한 격자가 같아야 같은 안표의 마지막 설명을 잇는다. 반복 머리와 별도로 첫 전폭 분류를 남긴다.
- NVMe Base 전체 범위에서 [../../27-base_changes/02-change_label/design.md](../../27-base_changes/02-change_label/design.md)로 실제 안표와 그 주변 설명의 직접 인용을 구분한다. 최상위 표 바로 아래의 안표까지 검사하며 각 칸의 인용·변경 표시 근거와 그 칸을 포함하는 표의 막대를 연결한다. 나머지 격자와 문장, 구획은 계속 장애물로 확인한다. 값 표가 이어진 칸만 확인된 설명의 실제 영역을 대조한다.
- 전압 임계 사건의 17:16은 15:14의 값 표와, 예측 지연 로그의 03:02는 상태 00과 그 아래 비트 표와 구분한다. 인쇄 격자로 배정한 원문 공백과 직접 인용을 해당 설명에 보존한다. 하드웨어 오류 사건은 네 행의 M+3:04 추가 설명 안에 두 획이 있는 경우 그 칸에서 후속 문단 앞 여백을 확인한다. 01:00에 따로 놓인 두 벌의 같은 인용은 합치지 않는다.
- Fabrics 제출 큐와 Command Dword 0은 바깥 격자와 값 표의 최종 공백이 다른 칸에 든 경우에만 인쇄 격자로 교체한다. 01:00과 04의 공백은 순서대로 구별하고, 15:14의 공백은 값 표와 다음 행에서 분리한다. 표제 반복과 다음 쪽의 독립된 Dword 0 표는 통상 연결 판정을 유지한다.
- NVMe Base 전체 범위에서 [../../28-base_descriptors/04-descriptor_page/design.md](../../28-base_descriptors/04-descriptor_page/design.md)로 NIDT의 세 열을 바이트 00의 설명에 둔다. 두 쪽으로 나뉜 표는 [../../28-base_descriptors/05-descriptor_pair/design.md](../../28-base_descriptors/05-descriptor_pair/design.md)에서 양쪽 격자를 함께 확인한다. 본표가 연결되면 [../../28-base_descriptors/06-descriptor_child/design.md](../../28-base_descriptors/06-descriptor_child/design.md)로 3h 다음 4h를 잇고 두 쪽 원문과 하나의 자식 참조를 보존한다. 한 쪽 표의 4h·1h에 있는 CSI 직접 인용은 같은 셀에서 실제 변경 획을 확인하고 표의 변경 근거와 연결한다.
- NVMe Base 전체 범위의 같은 크기인 이웃 쪽에서 양쪽 선이 닫혔고 표제·기하의 미확정이나 표 검출 실패가 없으면 [../../29-base_titles/16-separate_titles/design.md](../../29-base_titles/16-separate_titles/design.md)로 새로 시작하는 표의 근거를 확인한다. 두 표의 실제 이름과 경계 필드가 확인되면 둘을 각각 유지한다. 앞에서 연결된 원문의 반복 머리와 같은 표제의 분할은 그대로 보존한다. 제출 큐 04의 FCTYPE은 설명과 안표를 확인하고 변경 표시를 해당 인용에 둔다.
- NVM Command 1.0·1.0a~1.0e·1.1~1.3의 전체 범위에서 앞 표 끝과 뒤 표의 반복 머리 다음 경계가 모두 닫혀야 한다. 두 쪽에 표 추출 실패, 종류 미상 또는 표제 혼동이 없고 반복 머리행이 한 행이면 [../../30-nvm_boundaries/07-separate_bit_tables/design.md](../../30-nvm_boundaries/07-separate_bit_tables/design.md)에서 두 번호와 필드 정의를 대조한다. 각각 완결된 비트 표로 확인한 경우에만 둘을 그대로 남기고 두 표 사이의 연결 확인을 생략한다. 머리행 확인, 부속 표와 기존 지적은 바꾸지 않는다. 근거가 부족하면 일반 연결 판정을 계속한다.
- 같은 NVM Command 전체 범위에서 쪽을 병합하기 전, 미확정이 아닌 대상 절 4.1.5.4의 세 열 표 중 추출 실패·표제 혼동·종류 미상이 없는 바깥 격자의 축을 정리한다. [../../30-nvm_boundaries/16-controller_links/design.md](../../30-nvm_boundaries/16-controller_links/design.md)에서 한 컨트롤러 정보 표의 첫 머리부터 끝 주석까지 모든 쪽이 맞으면 그 결과를 보관한다. 실제 쪽 경계에서 같은 절과 열 위치이고 양쪽 테두리가 닫혔으며 반복 머리나 열린 행이 없을 때만 적용한다. 뒤 표 ID에 대응하는 앞쪽 ID 순서가 지금까지 병합된 원본 ID들과 같아야 한다. 그때는 중간 쪽의 아래 여백이 길어도 모든 행을 앞 표 끝에 붙인다. 첫 표의 실제 머리행·표제와 각 칸 및 안표는 유지하며 다른 지적은 일반 처리한다.
- NVM Command 1.1~1.3의 전체 범위에서 두 표의 열 배치가 다르고 양쪽 경계가 닫혔으며 반복 머리가 없는 경우를 확인한다. 단 1.2의 78~79쪽 그림 110과 111은 범위가 다른 두 표의 열 이름 한 행만 같으므로 이 경우에도 판독을 허용한다. 앞 표의 끝과 뒤 표의 시작이 쪽 경계이고 추출 실패와 격자·표제 혼동 없이 확정된 같은 대상 절이어야 한다. 3.1.2절의 상태 코드나 1.2판 4.1.4.5절의 범위 정의가 [../../30-nvm_boundaries/22-separate_field_tables/design.md](../../30-nvm_boundaries/22-separate_field_tables/design.md)에서 별도로 완결됐을 때 두 표 사이의 연결 확인만 생략한다. 코드 철자와 기존 머리행 및 개별 지적은 바꾸지 않는다.
- 일반 머리글 복원 직후 NVM Command 1.0a 전체 범위의 CNS 표에 한해 [../../30-nvm_boundaries/24-cns_header/design.md](../../30-nvm_boundaries/24-cns_header/design.md)를 사용한다. 4.1.5절의 최상위 일곱 열 표이며 54쪽은 8행과 머리행 0·1, 55쪽은 2행과 머리행 0이다. 추출·표제와 소속이 명확하고 누락·모호한 칸과 안표가 없을 때만 확인한다. 조립 중 칸 목록의 순서와 관계없이 행 0·열 1에 해당하는 유일한 위치를 찾고, 같은 위치의 줄에서 `1`과 `O/M  ` 두 줄 및 원래 문자 수를 확인하고 [../110-_header_text/design.md](../110-_header_text/design.md)에 명칭 한 줄과 위치 4 및 별도 숫자 1을 넘겨 `O/M 1 `의 실제 여섯 글자와 세 조각을 복원한 후보를 만든다. 대조할 때만 행·열 순으로 정렬한 사본을 사용한다. 두 줄과 후보가 일치하면 원래 칸 목록에서 찾은 위치의 머리 하나만 바꾼다. 이후 본문 구분 행과 반복 머리 판정은 일반 규칙을 그대로 적용한다. 열 전체와 앞뒤 본문 근거가 다르면 손대지 않는다.
- NVM Command 1.2의 113~114쪽과 1.3의 116~117쪽에서 각각 전체 범위의 확정된 4.2.1.2절에서 표제가 같고 처음 추정한 머리 두 행을 모두 반복하지 않는 목록에 한해 [../../30-nvm_boundaries/27-descriptor_list/design.md](../../30-nvm_boundaries/27-descriptor_list/design.md)를 사용한다. 원래 판독한 두 표가 열 위치 일치·추출 성공·혼동 없는 상태이고 일반 반복 결과가 0인 경우다. 이때 03:00, 04와 다음 항목 목록, 안표 및 두 격자의 인쇄 글자까지 맞으면 반복 행 수를 1로 한다. 동일한 번호가 실제로 양쪽에 인쇄된 경우의 처리를 그대로 따른다. 첫 쪽 머리 한 행과 분류 행을 따로 남기고 뒤쪽 열 이름은 반복 근거로 보존한다.
- NVM Command 1.1~1.3 전체 범위에서 경계별 병합을 시작하기 전에 확정된 대상 4.1.5.1절의 네 열 표를 원래 ID별로 보관한다. 원래 쪽의 추출 실패나 표제·격자가 불명확한 것은 제외한다. 쪽 끝과 바로 뒤의 쪽 처음에 놓여 각각 닫혀 있고 열 배치가 다르며 머리행이 반복되지 않는 두 원래 내용에서만 [../../30-nvm_boundaries/33-separate_namespace_tables/design.md](../../30-nvm_boundaries/33-separate_namespace_tables/design.md)를 적용한다. 앞 표는 병합 이력이 있어야 하고 양쪽 모두 추출 실패와 혼동이 없어야 한다. 원본 10개 또는 9개를 이력과 비교하여 이름공간의 마지막 바이트와 주석 뒤에 새 정렬 표가 시작하면 둘 사이에 이어진 표 지적을 만들지 않는다. 이미 합친 앞쪽 표와 각 지적·표제·반복 머리 근거는 그대로 둔다.
- 중첩 비트 격자의 판독이 끝난 뒤 일반 격자를 구성하기 전에 NVM Command 전체 범위에서 [../../31-nvm_examples/15-example_tables/design.md](../../31-nvm_examples/15-example_tables/design.md)를 적용한다. 1.0 계열 5.8.1절과 1.1~1.3의 5.2.1절에서 확정된 대상 절에 이어지고 위치 불명·추출 실패가 없으며 격자 시작까지 간격이 6~9포인트인 단일 Figure 표제의 Example LBA 예시다. 판독 전 원래 표 후보 한 개와 좌표·칸이 같고 영역과 표제가 유일하다. 다른 표제·그림·사선·절 경계나 미확정·미상·표본·다른 부모·이미 섞인 후보가 없어야 한다. 겹치는 원래 후보도 따로 전달한다.
- 모든 대조가 맞으면 본표의 원래 사각형은 유지하고 칸만 세 열로 복원한다. 확인한 예시 표라는 사실을 쪽 경계까지 전달한다. 이미 따로 있던 세 칸 격자를 다시 만들지 않는다. 나머지 각 안표는 원래 근거 후보를 그대로 참조하는 별도 표로 만들어 일반 격자·소속 칸·글자 배정에 맡긴다. 1.1의 본문만 있는 아홉 칸 안표는 머리 없는 계속 부분이다. 직접 값과 좌우의 공백, 안표 안 공백의 문자 ID는 바꾸지 않는다. 일반적인 표 머리 확인 지적을 생략하지 않는다.
- 1.1의 117·118쪽이 전체 범위이고 같은 절의 양쪽 예시를 확인했으며 반복 머리가 한 행인 닫힌 표이고 표제·열 배치·쪽 경계 위치와 본래 내용도 모두 맞을 때에만 [../../31-nvm_examples/18-join_example_entry/design.md](../../31-nvm_examples/18-join_example_entry/design.md)를 사용한다. 원표에 추출 실패가 없어야 한다. 안표가 실제로 연결된 경우에만 바깥 행도 이어 붙인다. 먼저 읽은 표만의 열 이름과 아래 세 행을 한 표에 보관하고 뒤의 빈 두 칸은 앞의 바이트와 설명을 직접 이어받는다. 원래 안표 둘을 새 안표 하나로 교체하고 ID·참조 및 양쪽 인쇄 근거를 유지한다. 다른 판의 나머지 쪽 연결에는 열과 반복 머리를 비교하는 기존 판정을 따른다.
- NVM Command 1.3 전체 범위에서 확정된 대상 5.4.1.1절의 158쪽과 159쪽 맨 위에 그림 189와 190의 다음 부분이 있다. 책갈피가 절 번호를 보완하더라도 실제 152쪽의 절 제목 `5.4.1.1 Reference Exported Configuration State`와 뒤 공백을 c3147~3193 순서로 확인한다. 원래 19칸을 확인하고 [../../30-nvm_boundaries/36-reference_grids/design.md](../../30-nvm_boundaries/36-reference_grids/design.md)에서 바깥 두 열과 안표 두 열을 분리한다. 아랫부분의 표와 다른 절, 실패한 표, 겹친 다른 후보, 제외 근거의 글자는 배제한다. 원래 격자와 두 번째 쪽임을 따로 보관한다. 뒤쪽 안표에는 새 머리행을 만들지 않는다.
- 뒤쪽을 분리한 표가 쪽 경계에서 실제로 첫 후보이고, 앞쪽과 한 쌍의 같은 번호 표제·확정된 대상 절·닫힌 경계 및 같은 열과 한 행의 반복 머리가 확인되어야 한다. [../../30-nvm_boundaries/39-join_reference_bits/design.md](../../30-nvm_boundaries/39-join_reference_bits/design.md)가 반환한 한 안표로 양쪽 참조를 교체하고 마지막 바이트 행과 다음 쪽의 빈 번호 행을 합친다. 안표의 비트 3 설명은 189번에서만 이어진다. 바깥 두 표가 19행·8행이 되고 안표는 각각 5행이다. 뒤쪽 원래 표제와 반복 머리는 각각 위치·반복 머리 근거로 남긴다. 분리된 안표에 필요한 근거가 하나라도 없으면 두 쪽 병합도 하지 않는다. 각 원표와 원문, 판본의 확인 상태를 유지한다.
- NVM Command 1.1~1.3 전체 범위에서 [../../30-nvm_boundaries/40-column_headers/design.md](../../30-nvm_boundaries/40-column_headers/design.md)로 목록 여덟 곳과 예약 표 세 곳을 대조한다. 원래 후보의 위치와 열을 그대로 두고 머리행 번호만 바꾼다. 첫 구분 줄과 그 뒤 내용은 계속 표에 둔다. 변경 후에 머리 확인 지적의 후보를 만든다. 표 구조에 실패하거나 불명확한 영역, 안표 자체와 두 쪽에 걸친 상태 목록에서는 적용하지 않는다.
- NVMe Base 전체 범위의 Change Namespace Event Data Format에서 [../../26-base_notes/05-event_notes/design.md](../../26-base_notes/05-event_notes/design.md)가 주 1의 위치를 확인한 경우 원문 줄과 위첨자의 경계를 구분한다. 그림 번호와 주 번호 사이에는 표시용 공백 하나를 삽입 매핑으로 남긴다. 변경 인용이 두 벌이면 위치를 확인한 1과 실제 획을 함께 대조한다.
- NVMe Base 전체 범위에서 두 열의 공통 명령 표 설명 안에 2행 2열 표가 있고 상위 칸이 (2,1)이면 안표의 39:32와 오른쪽 칸을 행·열 위치로 찾는다. [../../26-base_notes/07-prp_cuts/design.md](../../26-base_notes/07-prp_cuts/design.md)가 네 머리만 밀린 PRP2 설명을 확인하면 원문 차례로 조각과 매핑을 복원한다. 원본 공백이 각 줄에 있어 추가 공백을 넣지 않는다. 판독 실패와 불확실한 안팎 표는 제외한다.
- NVMe Base 전체 범위의 명령·로그·지원 표에서 [../../26-base_notes/11-related_marks/design.md](../../26-base_notes/11-related_marks/design.md)에 표제와 대상 칸, 그 행의 열별 본문, 문자 ID 순서를 넘긴다. 칸을 한 행 한 열씩 차지한 값만 열 번호로 찾는다. 바깥 표와 두 열 표의 (1,1) 안표 중 하위 표가 없는 판독 확정 영역으로 한정한다. Capacity Management Dword 10은 31:16과 다른 행의 (3,1)에 판독된 Operation 표가 있어도 31:16을 검사한다. 머리 반복 여부를 정하기 전에 번호와 올린 구분자만 이동한 조각을 인쇄 차례로 복원한다. 공백은 원본 글자를 그대로 보존한다.
- NVMe Base의 전체 범위에서만 CC.EN 글머리표의 끝에 있는 인용과 바로 아래 꼬리선을 구분한다. 다른 쪽에서 이미 반복이 확인된 같은 모양의 구분선이 있어야 한다. 마지막 인용의 표제 속성만 해제한 쪽 사본을 [../60-_footer_box/design.md](../60-_footer_box/design.md)에 전달한다. 쪽 번호·네 변·다른 후보와의 분리를 다시 확인하고 실제 선은 제외 근거로 보존한다. 해당 인용은 본문 판정을 별도로 통과해야 한다.
- NVM Command 1.0a 전체 범위의 93쪽에서 확정된 5.3절이 있고 제목과 경쟁하지 않는 독립된 선 후보가 네 변뿐이면, 표 추출 실패가 없고 제외된 글자를 재사용하지 않는지 확인한다. [../../32-nvm_paragraphs/24-footer_space/design.md](../../32-nvm_paragraphs/24-footer_space/design.md)에서 앞 문단 두 줄과 꼬리선 아래 공백 한 글자, 양옆에 반복된 선과 원래 네 변의 겹침을 확인한다. 후보가 인쇄된 네 변과 같을 때만 화면상 마지막 본문 줄을 뺀 임시 배치로 [../60-_footer_box/design.md](../60-_footer_box/design.md)를 호출한다. 구분선과 번호가 원래 후보에 일치하면 그 선은 꼬리선으로 제외한 위치 근거로 보존하고 해당 공백의 원래 줄 식별자를 기억한다. 이 비교로 실제 문단이나 다른 쪽의 구분선을 변경하지 않는다.
- 전체 범위에서 실제 목록에 변경선이 있을 때 [../../22-base_references/06-marked_item/design.md](../../22-base_references/06-marked_item/design.md)로 두 벌의 인용을 확인한다. [../320-_reference_marks/design.md](../320-_reference_marks/design.md)의 밑줄·취소선과 같은 문자에 대응한 여백 막대의 세로변만 항목을 가르는 선에서 제외한다. 줄바꿈으로 354)가 떨어져 나온 경우에도 실제 인용이고 연속 순번이 아니어야 한다. 독립된 절·문단 배경·단·선이나 다른 표지는 넘지 않는다.
  - 첫 줄에서 인용이 시작하는 호스트 메모리 버퍼의 두 응답 항목은 각각 같은 절 안에서 두 줄이 한 항목으로 이어져야 한다. 완료 큐 항목은 첫 줄에 두 인용이 모두 있고 속성 항목은 둘째 인용의 숫자를 다음 줄에서 읽는다. 도입 문장·다른 항목·뒤쪽 표제나 다른 줄의 표시와 합치지 않는다.
- 같은 조건에서 인쇄 표를 보완한 쪽과 제외 ID를 [../../17-base_drawings/10-printed_drawings/design.md](../../17-base_drawings/10-printed_drawings/design.md)에 전달한다. 표제와 그림에 포함된 줄·선·격자 조각을 일반 조합에서 빼고 원문 문자와 표제를 가진 그림을 각각 한 번 생성한다. 표제 번호는 원문을 따른다. 본체는 표식의 문자 근거와 원래 선·검출 후보를 보존하고 종류 확인 지적을 남긴다. 그림 내부 글자를 별도 본문으로 읽지 않는다.
- 전체 범위 NVMe Base의 번호 이미지 중 통상 정렬로 판정되지 않은 비트 눈금 절은 [../../17-base_drawings/11-scale_number/design.md](../../17-base_drawings/11-scale_number/design.md)에서 두 제목을 대조한다. 해당 번호 이미지는 절의 근거로만 남긴다. 그림의 여백 속에만 들어온 외부 공백은 내부 표식으로 배정하지 않는다. 인접한 두 쪽에서 [../../17-base_drawings/12-panel_boundary/design.md](../../17-base_drawings/12-panel_boundary/design.md)로 독립 문단이나 목록 항목의 시작을 확인하면 병합하거나 연결 의심을 추가하지 않는다.
- 대상 절을 제한하지 않은 NVMe Base에서 [../../17-base_drawings/15-transport_numbers/design.md](../../17-base_drawings/15-transport_numbers/design.md)로 Identify 명령의 PCIe·Fabrics 제목과 원문 그림을 대조한다. 두 절의 번호 그림이 함께 확인되고 보통 정렬로 먼저 찾은 절이나 이미지와 겹치지 않을 때만 두 이미지를 절의 근거에 추가한다. 번호 그림에 문자를 만들지 않는다. 하위 절 번호 중복과 확인되지 않은 표의 연결은 그대로 둔다.
- 시간표 설명 열은 같은 조건 아래 표시를 만든 다음 [../478-_timing_spacing/design.md](../478-_timing_spacing/design.md)에 인쇄 쪽·표시 결과·문자를 주어 둥근 코드 배경 뒤의 구두점 앞에서 합성된 공백만 뺀다.

- SPDM의 여백 번호를 확인하고 표 후보 추출이 성공한 쪽에서, 10·12·16·34칸 원래 후보에 문자가 온전히 들어가지 않을 때 [../../15-spdm_tables/05-message_grid/design.md](../../15-spdm_tables/05-message_grid/design.md)에 쪽·원래 후보·제외 ID를 준다. 반환된 외곽과 칸에 모든 문자가 포함되고 다른 표·그림·절 시작점과 닿지 않아야 한다. 원래 후보는 그대로 기록하고 이후 모서리 판정과 문자 배정에 복원 경계를 사용한다.

다음 단계는 페이지순으로 처리한다. 후보 배열은 (top,left,bottom,right)순, 같은 영역은 원래 후보 순서로 대조한다. Figure·Table 표기와 규격 종류는 요소 kind의 선택 조건이 아니다. 지역 변수 consumed_caption_ids·consumed_region_ids는 빈 문자 ID 집합으로 시작한다.

여백 번호를 판독하는 SPDM은 표제와 도형이 서로 다른 쪽일 수 있으므로 쪽별 처리 전에 [../370-_spdm_drawings/design.md](../370-_spdm_drawings/design.md)에 쪽별 배치, 직접 범위의 절과 상위 절, 미연결 단서, 표 추출 실패 쪽과 제목의 문자 ID를 전달한다. 다음 순서로 도해와 표제의 원문을 한 번씩만 사용한다.

- 모든 예약 표제의 줄 ID를 모아 해당 쪽의 일반 캡션·본문 판독에서 뺀다. 그림이 있는 쪽에서는 예약한 안쪽 줄과 선 및 표 후보도 일반 판독에서 제외한다. 원래 배치는 수정하지 않는다.
- 무번호 표제를 허용하지 않으면 먼저 번호가 없는 도해 예약을 제외한다. 무번호 상호 인증 그림은 표제 문자열과 원문 조각을 그대로 쓰고 번호 키를 부여하지 않는다. 제목에 Figure 번호가 있는 도해만 그 번호를 쓴다. 그림 안의 글자가 선에 가려져 있어도 원문 근거를 유지하고 글자를 추정하지 않는다.
- 여백 번호를 쓰는 SPDM의 응답 준비 그림 표제에 삽입 공백이 있으면 [../393-_ready_frames/design.md](../393-_ready_frames/design.md)로 일반 판독에서 줄·획을 빼기 전 원래 쪽의 실제 배경을 확인한 뒤 그 획만 별도 도형 판독에서 제외한다.
- 기존 영역의 캡션 배정과 충돌 조정을 마친 뒤 예약한 원문 글자를 돌려놓는다. 원래 표 후보의 좌표와 셀, 좌표와 방향을 담은 전체 원문 선 후보를 근거로 남긴다. 표제는 원래 줄에서 `caption.text`로 한 번만 연결한다. 닫힌 외곽을 한 개의 미확정 그림으로 두고 나머지 그림과 같은 소속·영역·검토 절차에 넘긴다. 원래 표제가 이전 쪽이어도 그 쪽과 원문 위치를 바꾸지 않는다.

1. caption=true인 줄을 캡션 블록으로 묶는다. 바로 다음 줄도 후보이고 K=null, size 차이≤0.5, 세로 간격이 0 이상 1.5×작은 size 이하, 가로 겹침이 작은 폭의 50% 이상이면 이어 붙인다. 새 번호 표기·제목·영역 내부 줄에서는 멈춘다. 블록은 원래 줄·문자·조각을 보존하고 text는 3절 4단계의 공백 연결 규칙으로 만든다. 아직 어떤 문자도 소비하지 않는다.
   - 캡션 판독에 앞서 Opal·SIIS에서 표 후보 추출 실패가 없으면 [../345-_comment_band/design.md](../345-_comment_band/design.md)에 쪽과 각 설명 시작 후보, 제외 ID를 주어 확인한다. 첫 줄보다 앞선 마지막 절이 확정된 직접 대상이고, 설명 마지막 줄 아래까지 새 절이 시작되지 않아야 한다. 쪽 미지정 미연결 단서나 해당 절의 시작 쪽보다 뒤부터 현재 쪽까지 미연결 제목이 있으면 보류한다. 같은 문자는 한 번만 사용한다. 배경에 닿은 획만 그 쪽의 지역 사본에서 빼고 대상 문자를 가진 줄을 반환한 줄로 대체해 위, 왼쪽, ID 순으로 정렬한다.
   - 두 설명 표식이 표제나 이웃 문장에 들어가지 않도록 각각의 시작·끝 경계를 표시한다. 설명 안의 실제 문단·목록과 글자는 기존 본문 절차로 처리한다. 전체 배경 위치는 각 대상 본문 묶음의 문자 없는 evidence에 한 번씩 남긴다. 다른 쪽까지 이어지거나 선·이미지·표와 구분되지 않으면 적용하지 않는다.
   - Opal의 호환성 설명 중 같은 배경 본문에서 이어진 세 줄의 정렬 제한과 바이트 표의 기록 단위 조건을 확인한다. 앞줄에 괄호로 시작해 절 번호까지 닫힌 ALIGN = FALSE가 있고 다음 줄의 MandatoryWriteGranularity = 1 조건을 세 번째 줄의 절 번호와 닫는 괄호가 마무리할 때 두 등호 줄을 가운데 수식 후보에서 뺀다. 독립 수식과 다른 설명 배경은 유지한다.
   - 캡션 블록을 만들기 전에 표 추출 실패가 없고 여백 번호 판정 옵션과 실제 여백 번호, Menlo- 또는 DejaVuSansMono 글자가 있거나 Transcript for로 시작하는 캡션 후보가 있는 쪽의 후보에 [../191-_code_row/design.md](../191-_code_row/design.md)를 적용한다. 시작 줄과 쪽, 모든 원래 줄, 여백 번호·절 제목을 포함한 제외 ID와 바로 뒤쪽을 전달한다. 뒤쪽이 없거나 그 쪽에서 표 후보 추출에 실패했으면 None을 보낸다. 반환한 행의 글자가 이미 합친 행과 겹치지 않으면 같은 원문을 차지한 줄들 대신 그 행을 위·왼쪽·ID 순서로 배치한다. 확인된 배경의 선은 그림 후보와 일반 배경 검사에서 빼고 위치와 글자 ID는 본문 배경에 함께 보관한다. 굵은 번호 표제는 원래 캡션 규칙으로 영역에 대조한다. 참조문과 목록 도입구는 내용으로 남긴다. 이름과 표식을 확인해 조합한 굵은 비캡션 줄이 Transcript for로 시작하면 첫 글자의 ID와 끝 글자의 ID를 각각 배경 시작·끝 경계에 더해 앞뒤 설명이나 다음 쪽과 합치지 않는다.
   - 같은 SPDM 쪽에서 RESPOND_IF_READY를 포함한 번호 캡션 줄에 표 추출 실패나 제외 문자가 없으면 [../393-_ready_frames/design.md](../393-_ready_frames/design.md)로 일반 판독에서 줄·획을 빼기 전 원래 쪽의 여백 번호와 해당 원문 줄에 인쇄된 모든 배경을 확인한다. 기존 코드 행 판독 전에 굵은 줄은 원래 캡션으로, 일반 줄은 원래 소개 문장으로 둔다. 기존 표제와 참조문의 번호가 달라도 원문을 고치지 않는다. 각 배경의 획과 문자 번호를 코드 행 판독과 같은 방법으로 처리한다.
2. 동일 bbox·cells의 표 후보를 중복 제거한다. 양의 면적으로 겹치지만 포함 관계가 없거나, 같은 bbox에 서로 다른 cells가 있으면 TABLE_OVERLAP이다. 충돌 연결 성분은 합집합 bbox의 1×1 unread 임시 표 하나로 만들고 종류 미확정으로 표시한다. 합집합으로 생긴 충돌도 다시 합치며 매번 후보 수가 줄고 충돌이 없으면 종료한다. 그 뒤 엄격히 포함된 작은 후보는 최소 면적의 포함 후보를 부모로 삼는다. 임시 표 안의 후보는 evidence에 흡수하고 별도 요소로 만들지 않는다. 겹치지 않는 동면적 후보는 별개다.
   - 중복을 뺀 직후 표 추출 실패 없이 여백 번호를 판독하는 쪽에 Menlo-나 DejaVuSansMono 글자가 있고 세 칸짜리 후보가 있으면 각 해당 후보의 세로 구간 안에서 중심이 맞는 글줄을 확인한다. 전부 제외된 줄을 빼고 남은 줄은 비어 있지 않은 수평 보통체이고 캡션과 부분 제외가 없어야 한다. [../04-_restore_row/design.md](../04-_restore_row/design.md)로 맞춘 행과 후보의 합친 가로 범위, 후보의 세로 구간에 다른 후보·이미지가 끼면 보류한다. 절 제목이 후보와 세로로 겹치면 가로 위치와 무관하게 보류한다. [../193-_code_bridge/design.md](../193-_code_bridge/design.md)에 영역과 칸·복원한 행·모든 선을 전달해 참이면 후보를 본문에 돌려놓는다. 행 시작에서 가장 가까운 앞 절이 확정되어야 하며 그 절부터 행 시작까지 쪽을 정할 수 없는 힌트나 위치 미확정 제목이 있으면 보류한다. 절 시작 뒤부터 후보의 아래와 행 오른쪽 위치까지 다른 절이 시작해도 보류한다. 해당 행의 문자 ID를 본문 행 결합에 추가하고 모든 문자가 들어간 문단에는 원래 후보 외곽도 문자 없는 위치 근거로 남긴다.
3. 선 기반 후보가 없는 캡션 블록 뒤에서 다음 캡션 블록·제목 전까지의 줄을 top 차이 2 이내로 묶는다. 연속 2개 이상 행에 2개 이상 동일 개수의 Line이 있고 각 시작 x가 첫 행과 3 이내이면 최대 연속 영역을 텍스트 표 후보로 만든다. 외곽은 줄 bbox의 합집합이다. 내부 x 경계는 앞 열의 최대 right와 뒤 열의 최소 left의 중점, 내부 y 경계는 앞 행의 최대 bottom과 뒤 행의 최소 top의 중점으로 두고 각 행·열 교차 칸을 cells로 만든다. 경계가 역전·중복되면 TABLE_GRID의 임시 표로 남긴다. TABLE_LAYOUT_CONFIRM과 uncertain=true를 남기며 후보가 없다는 이유로 그림을 확정하지 않는다. 모든 텍스트 후보를 추가한 뒤 2단계의 중복·충돌·포함 처리를 다시 적용하고 셀 격자를 구성한다. 기존 선 기반 후보가 캡션 bbox.bottom보다 최대3포인트 위에서 시작하더라도, 캡션의 모든 native 비공백 문자 중심이 후보 top보다 위이고 가로 겹침이 작은 폭의50% 이상이면 뒤의 기존 후보로 인정한다. 이 경우 같은 원문 표 안에 텍스트 추정표를 중복 생성하지 않는다. 원래 셀·후보 좌표는 바꾸지 않는다.
   - 표 후보 추출 실패가 없고 폭·높이가 각각 0.5~1포인트인 other 선이 있는 쪽에서만 아래 모서리 판정 전 열 위치를 대조한다. 셀 후보가 있고 종류와 판독에 미확정 표시가 없는 표에 한한다. 다른 표·이미지와 양의 면적으로 겹치면 제외한다.
   - 표끼리의 겹침을 먼저 정리한 다음, 일반 열 보정과 표 밖 도형 판정에 앞서 추출 실패나 종류·배치 불확실성이 없는 16칸 이상 후보에 [../124-_word_tables/design.md](../124-_word_tables/design.md)를 적용한다. 보정한 바깥 영역에 다른 표 후보, 이미지, 캡션, 같은 쪽의 절 제목이나 other 선이 닿거나 겹치면 보류한다. 두 격자가 모두 확인되면 원래 추출 근거는 보존하고 첫 격자를 외부 표, 다음 격자를 같은 근거를 가진 내부 표로 둔다. 아래의 중첩 표와 같은 방식으로 설명 칸에 연결한다.
   - 원래 표의 겹침을 정리한 직후 NVMe Base에서 모든 절을 처리하고 표 추출에 실패하지 않은 쪽의 PRP 배치 표제를 확인한다. Figure 번호가 유일한 한 줄 표제 아래 30포인트 안에 표가 하나뿐이고 후보 한 개와 외곽·칸이 같은 확정된 표만 대조한다. 별도 표본이 있으면 보류한다. [../379-_prp_header/design.md](../379-_prp_header/design.md)에 현재 쪽, 원래 표제 줄·표 본체와 칸 및 제외한 문자 번호를 주고 세 눈금이 확인되는지 검사한다.
   - 같은 단계에서 제약이 같은 완료 큐의 한 줄 Figure 표제 아래에는 [../428-_completion_header/design.md](../428-_completion_header/design.md)에 같은 인자를 주어 머리 눈금 다섯 개와 본체 열한 칸을 포함한 열여섯 칸을 돌려받는다. 확인 실패 시 원래 후보를 유지한다. 이 표에는 아래와 같은 절·간섭 검사와 머리글 후보 제외를 적용한다. 기존 본체와 실제 눈금 다섯 개를 표본으로 남기고 본체를 다섯 머리 칸까지 확장한다. PRP의 다음 표 분리 표시는 붙이지 않는다.
   - 같은 머리행 안에 모든 원문 번호가 있는 굵은 한 줄의 번호 없는 표제 후보를 표시한다. 직접 대상인 확정된 절에 속하고 그 사이 위치가 불명확한 절이 없어야 한다. 표제부터 본체 끝까지 절 제목을 지나거나 좌우 2포인트를 포함한 범위에서 다른 표·이미지·여백 번호·제외 자료·다른 방향의 획·표시하지 않은 다른 표제와 닿으면 보류한다. 통과하면 표시한 후보만 표제 목록과 블록에서 빼고 원래 본체와 세 눈금의 외곽을 표본 근거로 둔다. 표를 눈금 위쪽까지 확장하고 기존 두 열에 맞춰 맨 앞에 두 칸을 추가한다. 본문 칸과 원래 후보는 유지한다.
   - PRP 표에서 새로 연결한 첫 행은 각 열의 한 줄을 [../04-_restore_row/design.md](../04-_restore_row/design.md)로 가로 순서로 복원한다. 단일 항목의 보통 굵기와 목록의 굵은 인쇄 모두 첫 행만 머리행으로 두고 머리행 확인 지적과 기존 번호 표제 연결 절차를 유지한다.
   - 완료 큐에서도 새 첫 행을 같은 방법으로 가로 순서에 맞춘다. DW0부터 DW3까지는 데이터를 그대로 남기고 첫 행만 머리행으로 둔다. 원래 분리된 7과 0은 마지막 눈금 사이 같은 칸으로 보존한다.
   - 다음 쪽과 이어짐을 검토할 때 두 표 모두 위의 PRP 확인을 거쳤고 각 확인에 사용한 번호 표제가 실제 해당 표에 그대로 연결됐는지 대조한다. 같은 절·열 배치와 한 행의 반복 머리, 양쪽의 닫힌 경계가 일치하고 미확정·병합된 표가 아니면서 번호가 하나씩 증가하는 연속 메모리 목록과 비연속 메모리 목록 순서이면 각자 독립된 완성 표로 남긴다.
   - 원래 표의 겹침을 정리한 직후 위의 중첩 표 대조보다 먼저 열거형 자료의 양끝 열을 확인한다. 표 추출 실패가 없고 종류·배치가 확정된 여섯 칸의 표로서 원래 후보 한 개와 외곽·칸이 같고 별도 표본 영역이 없는 경우에만 [../236-_uid_grid/design.md](../236-_uid_grid/design.md)에 쪽 번호와 외곽·칸·전체 쪽 선·제외 후 문자를 전달한다. 결과가 비면 원래 후보를 유지한다. 첫 칸 왼쪽 위와 마지막 칸 오른쪽 아래로 새 외곽을 구한다. 새 머리행 경계 안에 중심이 있는 쪽 글자 ID들을 모은다. 번호 없는 캡션 후보 중 굵은 글씨 한 줄이고 원문 ID가 하나 이상이며 모두 이 집합에 포함되고 줄 영역이 머리행 안에 있는 것을 별도 머리글 후보로 둔다. 새 표가 가시 범위를 벗어나거나 다른 후보·이미지·머리글 후보 외의 캡션이나 쪽의 절 제목 위치와 닿거나 겹치면 보류한다. 아니면 그 머리글 후보만 캡션 목록에서 빼고 기존 외곽은 표본 근거로 남기고 외곽과 칸을 바꾸며 UID 양끝 열을 복원했다는 표시를 남긴다. 원래 선·문자와 검출 후보는 유지하고 바뀐 외곽을 뒤의 열·도형·소속·셀·머리행 처리에서 사용한다.
   - 이어서 3~65칸이 모두 한 열인 별도 후보의 왼쪽·위·오른쪽을 엄격히 포함하고 아래를 포함하는 영역이 하나인지 확인한다. 두 표 모두 원래 표 후보 하나와 영역·셀 배치가 같고 추출에 실패하거나 종류·배치가 불확실하지 않아야 한다. 바깥 표에 두 표 외의 영역, 이미지, 캡션, 같은 쪽의 절 제목 또는 other 선이 닿거나 겹치지 않아야 한다. [../134-_bit_column/design.md](../134-_bit_column/design.md)에 두 표의 영역과 칸, 제외 후 원문 문자와 모든 선을 전달한다. 두 열이 확인된 경우에만 별도 후보의 현 격자를 반환값으로 대체하고 오른쪽 끝을 마지막 칸과 일치시킨다. 부모 격자와 원래 후보를 유지하고 이후 일반적인 중첩 표 연결과 문자 귀속을 적용한다.
   - [../49-_ruled_columns/design.md](../49-_ruled_columns/design.md)에 영역 외곽, 셀, 원래 선들과 제외 문자를 뺀 원문 문자를 전달한다. 반환한 셀의 가로 경계를 이후의 모서리·격자·문자 배정에 사용한다. 원래 추출 후보와 표 외곽·세로 좌표는 바꾸지 않는다. 3포인트 안의 차이도 기존 경계가 글자 내부를 가르고 새 경계에서 글자의 중심이 반대편 열에 있을 때 보정 근거로 쓴다. 중심의 소속이 유지되더라도 실제 선으로 되돌리면 같은 열의 머리글과 본문 첫 글자가 모두 온전해지고 고정폭 배경까지 확인되는 경우는 해당 함수의 반복 잘림 조건을 따른다. 차이가 5포인트를 넘는 첫 열은 두 행의 바이트 표에서 배경 여백만 잘릴 때 해당 함수의 별도 대조를 따른다.
   - 이때 일반 열 대조 직전에 여백 번호 검사 문서에서 한 후보와만 외곽·칸이 같고 표본이 없으며 다른 표·이미지·표제·해당 쪽 절 제목에 닿지 않는 확정 표라면 [../275-_code_row_grid/design.md](../275-_code_row_grid/design.md)에 같은 외곽과 칸, 원래 선들과 제외 후 원문을 넘긴다. 코드 배경의 위아래만 잘못 나뉜 경우 가운데와 두 빈 부분을 한 칸으로 복원한 결과를 일반 열 대조와 뒤의 문자·격자 배정에 쓴다. 원래 후보와 그 안의 모든 세부 칸, 선과 표본은 변경하지 않는다.
   - 선과 그림의 충돌을 정리한 다음 격자와 포함 관계를 정하기 전에, 표 추출이 성공하고 종류가 확실한 셀이 10개 이상인 후보에서 [../92-_nested_bits/design.md](../92-_nested_bits/design.md)로 설명 칸의 비트 표를 확인한다. 이미지·캡션·절 제목이 양의 면적으로 겹치거나 모서리를 제외한 other 선이 포함되면 보류한다. 다른 표와 겹칠 때는 각 표를 새 내부 표와 다른 설명 칸에 하나씩만 배정할 수 있어야 한다. [../91-_byte_offset/design.md](../91-_byte_offset/design.md)에서 첫 열 위치를 확인하고 [../93-_byte_definition/design.md](../93-_byte_definition/design.md)으로 이미 분리된 각 표의 비트나 값 전체를 대조한다. 이때 모든 변은 설명 칸 안에 있어야 하며 왼쪽과 위쪽은 경계 공유를 허용하지 않는다. 확인된 내부 칸을 부모의 격자에서 제외하고 각 내부 표를 자체 범위와 셀로 추가한다. 최초 추출 후보는 그대로 둔다. 9단계의 중첩 표 연결과 문자 귀속을 똑같이 적용한다.
- 일반 비트 표 분리 후 NVMe Base 전체의 확정된 대상 절에서 Command Dword 0 표제를 가진 표에 아래 이름공간 표와 같은 20칸 이상 본체·단일 원래 후보·표제 이격·절과 간섭 조건을 적용한다. 같은 번호의 캡션이 하나이고 별도 후보도 한 개로서 다른 자료와 결합하지 않아야 한다. [../434-_dword_table/design.md](../434-_dword_table/design.md)에 현재 쪽·원래 표제 줄·변경하지 않은 두 후보와 제외 문자를 전달한다.
- 바깥 표와 두 값 표 및 여백을 모두 확인할 때만 원래 두 영역을 여섯 행 명령 표와 두 개의 다섯 행 표로 바꾼다. 후보의 위쪽 좌표가 별도 후보와 같으면 그 원래 후보를 검출 근거로, 해당 원래 외곽을 표본으로 남긴다. 다른 값 표는 바깥 후보를 근거로 둔다. 뒤의 일반 중첩 표 절차에서 PSDT와 FUSE의 설명 칸에 각각 연결한다. FUSE의 맨 끝 여백 문자도 인쇄 위치와 함께 보관한다.
   - 모든 절을 처리하는 NVM Command Set에서 일반 비트 표 분리를 마친 뒤 이름공간 식별 표 안의 비트 표를 대조한다. 표 추출이 정상이고 원래 후보 한 개와 칸·외곽이 같은 20칸 이상의 확정 표가 대상이다. 별도 표본이 없어야 한다. 위쪽 6~9포인트에 한 줄의 Figure 식별 표제가 하나 있어야 한다.
   - 같은 절의 직접 대상이고 위치 미정인 제목이 없어야 한다. 표제부터 본체 끝까지 절 제목·다른 표제·이미지·기울어진 획과 충돌하거나 함께 검출된 다른 표가 확정된 원래 후보와 달라지면 보류한다. [../388-_identify_tables/design.md](../388-_identify_tables/design.md)에 쪽 배치, 원문 표제 줄과 검출한 후보 및 제외 문자 번호를 준다. 두 표로 확인되면 원래 바깥 표에 네 열의 칸을 남기고 두 열의 비트 표를 같은 원래 후보를 근거로 추가한다. 원래 별도 표와 모든 칸 위치를 유지하고 하위 표의 소속은 뒤의 포함 관계와 셀 배정으로 결정한다.
   - 원래 문자의 가로 순서와 간격을 확인한 바깥 머리행은 인접 쪽의 같은 머리글과 함께 [../111-_header_cell/design.md](../111-_header_cell/design.md)로 O/M과 마지막 열의 위첨자를 원래 순서와 별도 위치 조각으로 유지한다.
   - 같은 단계에서 NVMe Base의 확인된 여백 메모가 하나이고 기존 방식으로 분리한 비트 표가 없으면 [../356-_noted_inset/design.md](../356-_noted_inset/design.md)에 그 쪽 사본·표·셀 후보와 메모 위치·제외 ID를 준다. 결과가 있고 다른 영역과 겹치지 않으면 두 격자와 판독용 바깥 외곽을 사용한다. 별도의 캡션·이미지·절·대각선 간섭 조건도 동일하게 적용한다. 원래 후보를 바꾸지 않고 바깥 표와 안쪽 표에 같은 후보 근거를 연결한다. 번호 표제는 바깥 표에만 연결하고, 안쪽 표는 설명 칸 한 곳에만 소속시킨다.
   - 여백 메모 없이 NVMe Base의 전체 범위를 읽을 때는 보통의 비트 표로 나눠지지 않은 컨트롤러 식별 후보 한 개에 22칸이 있는지 확인한다. 원본과 외곽과 칸이 같고 상위 영역과 별도 표본이 없어야 한다. 7포인트 초과 9포인트 미만 위의 한 줄 표제는 쪽 안에서 같은 번호가 없어야 한다. 표제 위부터 표 아래까지 다른 표제·이미지·절 제목·영역·비스듬한 선이 닿으면 보류한다.
   - [../447-_firmware_inset/design.md](../447-_firmware_inset/design.md)에 현재 쪽, 한 줄 표제, 원래 표 후보, 사용할 문자와 제외 번호를 전달한다. 내부와 외부의 겹선 및 글자 소속이 모두 맞으면 여백 메모에서 두 표로 나눌 때와 같은 방식으로 두 외곽과 칸을 사용한다. 바이트 260의 비트 표만 실제 아래 겹선에 맞추고 바깥 설명에는 원래의 작은 공백을 남긴다.
- NVMe Base 전체의 표에서 주석·미확정 영역·다른 격자·표제가 겹치지 않고 원본 후보 한 개가 16칸을 함께 담고 있으면 [../452-_touching_inset/design.md](../452-_touching_inset/design.md)에 같은 입력을 전달한다. 제목에 맞는 사건 또는 상태 필드와 겹선을 확인하고 두 표를 나눠 마지막 설명 안에 비트 또는 값 표를 둔다. 원래의 작은 공백과 다른 절, 검토 근거는 유지한다.
- 같은 전체 대상에서 완료 사건 뒷부분의 단일 표제 밑에 주석이나 인접한 다른 원문 영역 없이 바깥 6칸 또는 8칸의 표와 3칸의 안쪽 후보만 있고 둘 다 원래 표와 일치하면 [../456-_status_inset/design.md](../456-_status_inset/design.md)에 현재 쪽, 표제, 바깥과 안쪽 표, 가용 문자 및 제외 번호를 보낸다. 확인하면 바깥 칸과 안쪽 외곽 및 칸을 함께 바꾸고 일반 중첩 표 배정으로 넘긴다. 원문 후보는 유지한다. 이 처리로 다른 표의 격자나 병합 조건을 바꾸지 않는다.
- NVMe-MI 전체에서 표 검출에 성공하고 주석이 분리되지 않은 쪽의 Read NVMe-MI Data Structure – NVMe Management Response 표를 확인한다. [../436-_aligned_title/design.md](../436-_aligned_title/design.md)로 확인한 굵은 단독 번호 표제가 해당 번호로 한 번만 나타나고 그 아래 5.9~6.7포인트 사이에 확정된 세 칸 표가 하나여야 한다. 바로 왼쪽 0.24포인트 떨어진 미확정 도형 하나 외에 다른 후보·절·표제·그림·여백 번호가 없어야 한다. 표제 아랫변에서 원래 표의 윗변 0.3포인트 전까지 다른 획이 있으면 보류한다.
- 원래 설명 열의 세 칸을 확인하고 제목과 두 후보 일대에 다른 내용 또는 제외한 문자가 있는지 조사한다. 행·원문 조각·개별 문자의 방향이 모두 수평이어야 한다. 독립된 맨 왼쪽 열의 굵은 Bits 한 줄이 번호 없는 표제 후보가 된 경우, 실제 한 줄과 위치가 같고 원래 표제 바로 다음 다섯 문자와 공백까지 같아야 한다. 다른 표제와 구분한 뒤 여섯 칸과 머리글 두 칸의 굵은 인쇄가 일치할 때만 그 한 줄을 표제 후보에서 빼고 첫 칸의 근거로 돌린다. [../14-_source_sequence/design.md](../14-_source_sequence/design.md)로 표제부터 모든 문자의 원문 번호가 연속임을 확인한다. [../../14-mi_tables/25-response_bits/design.md](../../14-mi_tables/25-response_bits/design.md)에서 설명 열의 각 행과 왼쪽 도형의 모든 선·여섯 문구 및 같은 쪽의 전체 획에서 설명 열의 추가 분할 여부를 대조한 경우에 한해 원래 두 후보를 담은 표 하나로 합친다. 칸 배치와 외곽만 갱신하고 이후 표제 연결·원문 배정과 표 머리글 검수는 그대로 수행한다.
- NVMe-MI 전체에서 표 검출에 실패하지 않고 주석이 분리되지 않은 쪽은 한 줄짜리 Figure 표제 아래 5포인트 초과 7포인트 미만에 지정한 칸 수의 후보가 하나만 있는지 확인한다. UDID로 끝나는 표제는 46칸 또는 22칸, `Figure 65: AE Occurrence Specific Info Data Structure `는 7칸 또는 54칸, `Figure 77: 2-Wire Frequency – NVMe Management Response `는 18칸이다. 같은 번호의 다른 표제가 없어야 한다. 사건 표 바로 앞의 `Figure 65. ` 한 줄만 같은 번호이면 [../41-_inline_reference/design.md](../41-_inline_reference/design.md)로 직전 문장의 끝인지 확인한다. 해당 두 줄이 제외되지 않고 참조부터 표제까지 문자 번호가 연속이면 이 중복 검사만 통과시킨다. 본문 참조 처리에는 원래 줄을 그대로 둔다.
- 표제 위부터 후보의 왼쪽 1포인트, 오른쪽과 아래 4포인트까지 본다. 46칸에서는 두 표, 그 외에는 한 표가 있어야 한다. 모든 표가 확정된 독립 영역이고 각각 원래 후보 하나와 맞고 다른 표제·그림·절 또는 영역이 없으면 UDID는 [../472-_udid_insets/design.md](../472-_udid_insets/design.md), 사건 정보와 주파수 응답은 [../474-_mi_response_insets/design.md](../474-_mi_response_insets/design.md)에 쪽·표제·원래 후보와 문자·제외 번호를 보낸다. 인쇄 격자와 원문이 일치하면 위에서부터 원래 후보 순으로 경계와 칸을 조정한다. 나머지 하위 표는 바깥 후보를 유지한 채 추가한다. 일반 중첩 판정과 문자 배정은 공통 처리를 따른다.
- NVMe Base와 NVMe-MI 전체 대상에서 주석을 분리하지 않았으며 앞뒤 표 탐지 오류가 없는 쪽은 별도 도형으로 묶을 선을 모으기 전에 쪽 아래 반복 머리 표를 확인한다. 앞쪽의 같은 번호 한 줄 표제 하나 아래에서 마지막 영역 하나가 원문 표의 칸 및 외곽과 같고, 다른 표제·절 시작이나 미확정·중첩·추가 후보가 없다. 인쇄 쪽 번호 위의 반복 구분선이 한 개면 [../463-_continued_columns/design.md](../463-_continued_columns/design.md)에 두 쪽과 앞쪽 표제 및 원문 표, 구분선과 설정 표 여부를 넘긴다. 결과가 있을 때만 앞쪽 영역의 칸과 가로 경계를 함께 바꾼다. 원문 후보·세로 위치를 유지하고 구분선 분리 및 반복 표 병합은 각각의 기본 절차를 거친다.
   - 이후 포함 관계를 정하기 전에 셀이 사라지고 선과 원래 셀 후보가 모두 남은 미판독 표를 확인한다. 표 후보 추출에 실패했거나 이미지가 있으면 제외한다. 영역에 완전히 들어온 Telemetry Log Example 문구를 가진 번호 있는 Figure 표제가 하나여야 한다.
   - 셀 영역 바로 밑에 선으로만 이루어진 미확정 그림이 있으면 주석 후보로 둔다. 양끝의 가로 차이는 각각 1포인트 미만, 위아래 경계 차이는 0.1포인트 미만, 높이는 양수이며 첫 캡션 줄 크기의 4배 미만이다. 두 개 이상이면 보류한다. [../152-_telemetry_area/design.md](../152-_telemetry_area/design.md)에 영역, 캡션 좌표와 본문, 같은 쪽의 제외 후 문자와 전체 선을 전달한다. 보류되고 주석 후보가 하나이면 후보까지 포함하도록 좌우와 아래를 넓혀 한 번만 더 시도한다.
   - 반환 영역 안에 완전히 들어온 번호 없는 머리글은 [../146-_drawing_label/design.md](../146-_drawing_label/design.md)로 확인한다. 나머지 캡션과 다른 영역·절 제목·이미지에 대해서는 [../138-_drawing_space/design.md](../138-_drawing_space/design.md)의 간섭 검사와 함께 원래 영역 위쪽부터 반환 영역 시작 전까지 대상과의 양의 면적 겹침도 허용하지 않는다. 충돌이 없으면 확인한 내부 머리글만 캡션 후보에서 뺀다. 원래 영역을 반환 영역에 해당하는 미확정 그림으로 전환하고 함께 확인된 주석이 있으면 그 원래 후보를 합쳐 별도 주석 그림을 제거한다. 이후 표제의 연결과 그림 근거·지적·저장 요청은 일반 규칙을 따른다.
4. 표 셀 경계의 모든 x·y를 각각 오름차순으로 묶되 첫 좌표와 차이≤3인 좌표는 같은 군이다. 대표는 최소 좌표이며 연속 x군·y군이 열·행을 만든다. 셀 경계를 군에 대응해 row·column·span을 얻는다. 겹친 셀·대응 불가·축의 경계군 2개 미만이면 TABLE_GRID와 1×1 unread 임시 표다. 정상 격자의 빈 공간은 최소 격자 칸마다 아래 복원 조건을 적용한다. 미복원 칸이 하나라도 있으면 해당 칸을 unread로 채우고 표에 TABLE_GRID를 남긴다. 가로·세로 길이가 각각 0보다 크고 3포인트 이하인 other 선은 중심이 실제 셀 모서리와 각 축 3포인트 이내이고 그 모서리에 길이 3포인트 초과의 원래 수평·수직 지지선이 모두 있으면 작은 테두리 모서리로 취급한다. 지지선의 고정축과 끝점 범위에도 같은 3포인트 허용차를 적용한다. 이 모서리는 도형 군과 아래 other 종류 판정에서 제외하되 원문 선을 수정하지 않는다. 또한 한 표 셀에 속한 문자를 둘러싸며 원래 선 bbox가 0.001포인트 이내로 닿는 연결 성분이 rotation=0 native 비공백 문자에 build_lines를 호출했을 때 정확히 한 줄이며 그 문자를 밀착해 둘러싸는 둥근 배경이면 그 작은 other 모서리를 같은 테두리로 취급한다. 성분 bbox 네 변과 문자 bbox 사이 여백은 각각 -0.001 이상 3 이하, 높이는 문자 size 중앙값의 1.5배 이하여야 한다. 모든 other의 가로·세로 길이는 (0,3]이고 각 bbox 모서리는 그 모서리의 3포인트 안에 있는 해당 사분면의 other 또는 0.001포인트 이내로 만나는 h/v 직각으로 닫혀 있어야 하며, 다른 내부 other가 없어야 한다. 일부 모서리만 둥근 배경도 같은 조건으로 처리한다. 원래 h/v 선이 성분 bbox의 네 변 각각에 0.001포인트 이내로 존재해야 한다. 셀 경계 추정과 획 외곽의 차이를 위해 성분의 bbox에는 셀 경계의 3포인트 허용차를 적용하지만, 모든 native 비공백 문자 중심은 동일한 원래 셀 안에 있어야 한다. 초기 모서리를 3포인트 허용차로 포함하는 셀들의 영역 안에서 연결 성분을 모은 뒤 이 단일 셀 조건을 확인한다. 여러 셀에 걸친 문자·3포인트를 넘는 외곽·여러 줄·그림·지지선 없는 대각선은 이 예외에 포함하지 않는다. 셀의 문자·방향·매핑은 그대로 보존한다. 위 실패, 1×1 격자, image_box와 양의 면적 겹침, bbox 안에 이 모서리 조건을 만족하지 않는 orientation=other인 선이 있으면 ELEMENT_KIND_CONFIRM을 추가하고 종류 미확정으로 표시한다. 격자는 의미상 표라는 증명이 아니며 정상 후보도 AI가 종류를 대조한다.
   - 작은 둥근 배경의 한 줄 여부를 확인하기 전에 첨자 배경을 따로 판정한다. 표 후보 추출 실패가 없고 셀에 속할 수 있는 연결 성분 안에 크기가 다른 비공백 문자가 있어야 한다. [../50-_rounded_frames/design.md](../50-_rounded_frames/design.md)으로 성분의 선 전체를 대조한다. 성분 외곽에 중심이 있는 공백 포함 문자를 ID 길이와 ID 순으로 모아 [../52-_script_frames/design.md](../52-_script_frames/design.md)로 확인한다. 이미지가 양의 면적으로 겹치거나 성분 밖의 선이 외곽 내부를 지나면 적용하지 않는다. 높은 코드 배경은 [../214-_power_frames/design.md](../214-_power_frames/design.md)에 배경 목록과 문자, 연결 성분의 모든 선을 전달해 검사한다.
   - 표 모서리로 분류한 획도 고정폭 배경의 2 또는 W가 바로 안쪽에 있으면 높은 지수 또는 아래첨자 배경인지 확인한다. 선택적 대문자 여섯 자와 더하기표가 붙은 Menlo-Regular 또는 DejaVuSansMono의 6.375포인트(0.001 이내) 글자가 대상이다. 글자 왼쪽 위에서 크기의 0.4배를 왼쪽으로, 0.36325배를 위로 되돌린 지점이 모서리 왼쪽 위에서 각각 0.001·0.002포인트 이내여야 한다. 포함 경계에 계산 오차 10⁻⁹포인트를 더한다.
   - Menlo- 또는 DejaVuSansMono가 글꼴 이름에 있는 쪽에서 표 판독 실패·종류 미확정·불확실 상태가 없고 다른 그림·표·이미지와 양의 면적으로 겹치지 않는 표마다 [../188-_monospace_cells/design.md](../188-_monospace_cells/design.md)에 외곽·격자·쪽의 남은 문자를 전달한다. 참인 표의 칸을 기록한다. 셀에서 일반 여백이나 높이 한계를 벗어난 한 줄은 첫 모서리를 3포인트 허용차로 포함하는 칸 모두가 그 목록에 있고 표 추출 실패가 없고 성분이 선 8개이며 높이가 비공백 문자 크기 중앙값의 1.55배 초과 1.58배 미만인 경우에만 별도 검사한다. 성분 내부와 겹치는 이미지나 다른 선이 없어야 한다. [../187-_monospace_frame/design.md](../187-_monospace_frame/design.md)에 성분 영역과 전체 선, 영역 안과 경계에 중심이 있는 공백 포함 원문 문자를 보낸다. 참일 때만 여백과 높이를 통과한 것으로 본다. 한 셀의 문자, 실제 네 변, 셀 외곽과 종류에 대한 위 검사 및 별도 첨자 판독은 유지한다.
   - 온전한 칸을 기록한 표 중 종류가 표이고 원래 후보가 하나이면 [../242-_notation_grid/design.md](../242-_notation_grid/design.md)에 쪽 번호, 표 외곽, 격자, 쪽의 선과 남은 글자 전부를 전달한다. 기호 정의 표의 배경 모서리가 있으면 모서리 확인 목록에 그 영역만 더하고 해당 표에 첨자 배경이 있음을 기록한다. 원래 선과 배경 안의 글자는 유지한다. 빈 결과이면 기존 검사를 계속한다.
   - 단, 여백 번호 서식에서 셀 밖에 있고 실제 여백 번호가 있는 쪽의 높은 본문 배경은 여섯 획으로도 두 줄의 서명 검증 문구 후보가 된다. 내부 선·그림·표·글자와 전후 위치 및 확정 절 검사는 그대로 적용한다. 같은 절의 두 후보에 대해 [../216-_wrapped_call/design.md](../216-_wrapped_call/design.md)에 위아래 외곽, 각 행의 ID 순 문자, 쪽의 모든 선과 너비를 보낸다. 둘 다 사용되지 않았고 대조에 성공한 경우에만 각 행의 원문·선·배경을 함께 일반 본문으로 보낸다.
   - 종류와 판독이 미확정되지 않은 표 중 [../56-_script_grid/design.md](../56-_script_grid/design.md)으로 확인한 부모 표가 하나여야 한다. 성분과 양의 면적으로 겹치는 다른 표가 없어야 한다. 예외로 겹친 후보가 정확히 하나이며 미확정 표시가 없고 [../53-_frame_candidate/design.md](../53-_frame_candidate/design.md)이 참이면 그 후보의 영역을 부모의 빈 evidence 조각으로 남기고 중복 후보만 제거한다. 원래 선·추출 자료는 유지한다. 해당 성분의 other 모서리를 배경으로 인정하고 부모 표에 첨자 배경이 있음을 기록한다. 조건이 부족하면 기존 한 줄·도형 판정을 따른다. 높은 WT와 Max의 배경은 다른 후보가 조금이라도 겹치면 제외한다. 통과한 경우 부모에 WT 아래첨자 표식을 남긴다. 높은 밑 2와 지수 배경의 중복 후보는 [../215-_power_candidate/design.md](../215-_power_candidate/design.md)에 배경 목록·후보 영역과 칸, 문자를 전달해 구별한다. 표 모서리로 이미 분류한 획은 높은 배경 확인에 실패하면 기존 분류만 유지한다.
   - 보통 높이의 Consolas 세 배경에 지수 10과 계산 결과가 확인되고 앞의 두 배경만 별도 표 후보가 된 경우에도 같은 판정을 적용한다. 결과 표기가 실제 후보 바깥에 있고 위·아래 배경과 원문 순번까지 맞아야 한다. 확인하면 바깥 표에서 첨자와 실제 본문을 원문 순서로 대조하고 후보 외곽만 근거에 추가한다.
   - 높은 지수 배경의 중복 격자가 제거되기 전에 다른 글자 배경 검사가 보류될 수 있다. 밑이 2인 높은 지수를 확인하면 이 성분의 외곽과 전체 원문 글자를 상위 표에 판독 중에만 기록한다. 높은 지수를 확인한 표에 다른 후보가 하나도 겹치지 않으면 아래의 고정폭 배경 확인을 다시 적용한다. 표 안의 이미지·캡션·절 제목, 원문과 격자, 남은 모서리에 같은 검사를 적용하고 다른 표를 추가로 제거하지 않는다.
   별도로 확인한 세로 병합 열의 끝 머리 경우를 제외하고는 기존 1×1 단위 셀이 같은 행과 같은 열에 각각 있고 두 행·두 열 이상인 격자에서만 누락 칸을 검사한다. 다른 영역과 양의 면적으로 겹치거나 종류 미확정 또는 표 후보 추출 실패이면 복원하지 않는다. 칸 안의 문자 중심이 하나라도 격자 경계 위에 있거나, 원래 다른 셀의 실제 범위에 포함되거나, 캡션 후보 문자이면 보류한다. 나머지는 해당 칸의 원문 문자와 선을 [../02-_has_cell_border/design.md](../02-_has_cell_border/design.md)에 전달한다. 참이거나 아래 이중 배경 조건이 맞을 때만 격자 좌표 그대로 한 칸을 추가해 일반 셀 배정·방향·매핑 규칙을 적용한다. 공백을 합성하거나 삭제하지 않는다.
   - 앞의 일반 테두리 검사에서 실패한 2행 2열의 왼쪽 위 한 칸만 다시 확인한다. 나머지 세 칸은 실제 단위 칸이고, 오른쪽은 Description, 아래는 31:00이어야 한다. [../116-_padded_heading/design.md](../116-_padded_heading/design.md)에서 머리 칸의 위치와 원래 문자 및 선을 대조한다.
- NVM Command Set 전체를 판독할 때 일반 테두리 검사로 확인하지 못한 3행 2열의 첫 행 둘째 칸이 있고 다른 다섯 단위 칸과 원래 후보 하나가 확정됐으면 [../395-_verify_header/design.md](../395-_verify_header/design.md)에 원래 쪽·표 외곽·칸과 빠진 자리·제외 문자를 준다. 내부 표이거나 불확실하면 보류한다. 참일 때만 해당 머리 칸의 격자를 유지해 일반 문자 배정과 머리행 판정을 적용한다.
- 같은 조건의 2행 2열 표에서 왼쪽 머리 칸만 비어 있고 오른쪽은 Description, 아래는 00이면 [../397-_storage_heading/design.md](../397-_storage_heading/design.md)에서 Storage Tag Check 표제와 실제 인쇄된 세로선·음영·네 칸의 문자를 대조한다. 일치할 때만 원래 칸의 경계로 읽는다.
- NVMe Base 전체에서 독립된 표 후보 하나에 다른 단위 칸 3개, 13개 또는 31개가 있고 왼쪽 위 한 칸이 비어 있으면 [../423-_base_corner/design.md](../423-_base_corner/design.md)에 원래 쪽·외곽 및 칸, 빠진 위치와 제외 문자 ID를 보낸다. 다른 판독이 불확실하면 적용하지 않는다. 응답이 참일 때만 겹친 머리 음영을 실제 근거로 삼아 원래 격자의 그 한 칸을 읽는다. 이때 명령의 두 열에 맞는 여백은 패브릭 조닝만 허용한다.
- 마지막 열의 모든 본문 칸이 여러 행에 걸쳐 같은 열의 단위 칸을 찾을 수 없는 경우가 있다. NVMe Base 전체의 다른 영역과 겹치지 않는 정상 표 한 개에서 22행 5열 중 109자리가 차 있고 오른쪽 위만 빠지면 [../468-_objective_header/design.md](../468-_objective_header/design.md)에 쪽과 표의 외곽, 전체 후보 칸, 빈 자리 및 표제·제외 문자 번호를 보낸다. 양쪽 끝 열이 같은 두 묶음으로 나뉘고 표제와 머리 다섯 칸 및 마지막 칸의 선이 맞을 때만 실제 인쇄된 머리를 읽는다. 다른 열의 단위 칸 조건은 변경하지 않는다.
- NVMe-MI 전체의 표 검출에 오류가 없는 앞뒤 쪽에서 앞쪽 마지막 표가 일곱 행이고 뒤쪽 첫 표가 두 열 네 행이며 왼쪽 위 한 단위 칸만 빠진 경우를 따로 확인한다. 뒤쪽에서 다른 영역과 겹치지 않는 정상 후보 하나이고 빈 칸 안에 문자가 다른 칸이나 표제와 겹치지 않고 남아 있어야 한다. [../470-_request_header/design.md](../470-_request_header/design.md)에 앞뒤 쪽의 배치, 뒤쪽 표의 외곽·칸·빈 위치와 이미 배정된 표제 및 제외한 문자 번호를 넘긴다. 앞쪽과 뒤쪽의 표제와 머리글, 두 표의 인쇄 격자와 모든 행이 일치하면 누락된 머리글을 원래 위치에서 읽는다. 표를 이을지는 공통 병합 조건으로 별도 판정한다.
- 같은 단계에서 기록 동작의 3행 2열 표는 격자에 확정 단위 칸 5개와 왼쪽 위의 누락 칸 하나가 있어야 한다. 원본 표 후보 하나와 겹치는 영역은 마지막 설명 칸에 속하는 값 표 하나뿐이다. 두 표 모두 판독이 확실하고 자식 표는 후보 하나로 이루어져야 하며 별도 표본이 없어야 한다. [../437-_logging_table/design.md](../437-_logging_table/design.md)에 쪽과 마지막 칸의 범위, 자식 표의 범위 및 칸, 순서대로 읽은 현재 쪽 원문을 전달한다. 이 검사와 바깥쪽의 [../423-_base_corner/design.md](../423-_base_corner/design.md)를 통과할 때만 Bits 머리를 읽는다. 두 표와 설명 끝의 공백 배정은 그대로 둔다.
- 모든 절을 읽는 NVMe Base의 전력 제한 예시는 표의 추출 실패가 없고 겹침·중첩 판정을 마친 뒤, 일반 격자를 만들기 직전에 대조한다. 표제가 한 줄이며 같은 쪽에 번호가 유일해야 한다. 간격 7.9~9.3포인트에 산술 오차 10억분의 1포인트를 반영해 바로 아래의 영역을 찾는다. 이 영역은 별도 표본과 상위 영역이 없는 확실한 40칸 표 하나뿐이다. 다른 표·영역·이미지·표제·절 제목이 끼면 보류한다.
- [../442-_power_limit/design.md](../442-_power_limit/design.md)에 쪽과 한 줄 표제, 현재 영역과 외곽과 칸이 모두 같은 유일한 원본 표 후보, 사용 가능한 문자 및 제외 번호를 넘긴다. 성공하면 41칸을 사용하고, 이 표 안의 확인된 일곱 화살표 획만 격자를 읽을 때 예외로 둔다. 원본 40칸 후보에 일곱 획과 외곽을 별도 그림 후보로 추가한다. 이때 표의 불확실성을 유지하고 원래 표와 화살표의 영역을 모두 근거로 보존한다. 종류 확인은 계속 요청하며 머리글과 셀 상태는 보통 표의 판정 절차를 거친다. 화살표가 가리키는 값의 관계를 추정하지 않는다.
- 전력 제한을 해제하는 셋째 예시에서는 둘째 행 둘째 열의 원래 문자로 만든 줄을 [../444-_limit_note/design.md](../444-_limit_note/design.md)에 보낸다. 작은 공백과 뒤 공백 사이에 최대 전력 주석 번호가 들어오지 않으면 표 전체의 기존 처리를 유지한다. 통과하면 해당 칸에만 복원한 결과를 쓴다. 변경 열의 맨 위 두 상태 중 공백 한 자로만 인쇄한 자리는 빈 값으로 두고 그 공백 자체는 칸의 원문 근거로 남긴다.
5. image_box와 도형 군을 그림 후보로 만든다. 표 후보에 완전히 포함된 선은 도형 군 구성에서 제외한다. 수평·수직 선의 포함 판정에는 셀 경계 좌표 군집과 같은 3포인트 허용차를 후보 bbox의 각 변에 적용하여 획 외곽을 별도 그림으로 중복 생성하지 않는다. orientation=other에는 이 허용차를 적용하지 않는다. 원문 선 좌표와 표 후보 bbox는 바꾸지 않으며 4단계의 종류 판정에는 원래 선을 사용한다. 남은 선 bbox를 3포인트 확장했을 때 닿는 선들의 연결 성분이 도형 군이며 실제 bbox의 양 축 길이가 양수여야 한다. 표 후보와 양의 면적으로 겹치는 이미지·도형 군은 연결 성분의 합집합 bbox를 임시 표로 보존하고 ELEMENT_KIND_CONFIRM을 남긴다. 2단계처럼 새 충돌·포함 관계를 정리하며 별도 그림을 중복 생성하지 않는다. 나머지 이미지·도형 군끼리 겹치거나 포함되면 연결 성분의 합집합 bbox 하나로 묶고 이미지 포함 여부를 기록한다. 이미지 없는 직교 도형 군이 정상 표 후보를 정확히 하나 포함하고 모든 군 선이 군 bbox의 외곽 변에 3포인트 이내로 놓이면 외곽 프레임 후보로 본다. 원래 h/v 선의 합집합이 네 변 각각 길이의 95% 이상을 덮고 프레임 안에 섹션 제목이 없어야 한다. 포함 판정에는 3포인트 허용차를 적용한다. 이 경우 별도 그림·충돌 임시 표를 만들지 않고 원래 표의 bbox·cells·격자·ID 기준을 유지한다. 프레임 bbox는 그 표의 빈 char_ids/raw_text인 evidence Fragment로 추가한다. 프레임 안에서 격자 밖에 있는 문자·줄은 본문 후보로 남기며 셀·캡션에 자동으로 섞거나 소비하지 않는다. 도형 군만 있는 후보 또는 TABLE_CANDIDATE_FAILED가 있는 페이지의 그림 후보는 ELEMENT_KIND_CONFIRM과 종류 미확정 상태다.
   - 선으로 이루어진 도형 군을 추가하기 전, 1절의 원문 쪽과 이미지 ID가 일치하는 번호 이미지를 별도 그림 후보에서 뺀다. 원래 충돌 대조용 이미지 위치는 남긴다. 제외한 이미지가 없고 표 판독에 실패하지 않고 쪽 전체에 캡션 블록이 하나뿐이며 Figure 번호가 있는 한 줄이면 [../175-_tiled_figure/design.md](../175-_tiled_figure/design.md)에 배치 쪽, 캡션 줄, 번호 문자열을 전달한다. 영역을 얻으면 두 이미지의 원래 ID가 모두 들어간 그림 후보 하나에서 시작한다. 나머지는 이미지별 후보를 유지한다. 이후 도형·표와의 충돌과 적격 캡션 대응, 원문 근거와 영역 자료 생성을 같은 기준으로 처리한다.
   - NVMe Base에서 표 추출이 정상이고 모든 절을 대상으로 할 때 [../316-_margin_notes/design.md](../316-_margin_notes/design.md)에 현재 쪽·전체 배치 지적·제외 ID를 준다. 원문 글자와 닿는 다섯 획·연결선·본문 쪽 화살촉·잘림 근거가 모두 확인된 편집 메모만 캡션 묶음에서 빼고 지정한 원문 획 번호만 뺀 쪽 사본을 만들어 그 쪽의 표 격자와 도형 연결을 판정한다. 배치 원본은 그대로 유지한다. 여백에 닿은 실제 표·셀·테두리·이미지·다른 도형의 위치는 수정하지 않는다.
   - 이렇게 메모가 확인된 쪽 사본에서만 각 표 후보에 [../351-_noted_grid/design.md](../351-_noted_grid/design.md)를 적용한다. 한 표에만 메모가 전부 대응하면 해당 막대 네 획씩을 사본에서 더 분리하고 각 막대 외곽을 해당 메모의 빈 근거로 추가한다. 원래 후보는 근거로 보존하고 판독용 영역에만 반환된 외곽과 셀을 사용한다. 참조의 두 표기나 다음 문장의 글자와 획은 제거하지 않는다. 해당 후보가 없거나 여럿이면 기존 판독을 유지한다.
   - 확인한 편집 메모 줄은 묶음과 단 판정을 하기 전에 본문 줄에서 구분한다. 같은 위치의 소속으로 개별 문단을 만들고 표시 문자열·원문과 문자 매핑을 유지한다. 조각 뒤에 작은 메모 상자, 연결선, 화살촉, 쪽에 공통인 여백의 네 외곽을 각각 문자 없는 evidence로 더한다. 쪽 경계 병합의 처음·끝 후보에서는 제외한다. CHAR_CLIPPED 지적을 그대로 유지하고 화면 밖의 글자나 실제 메모가 지목한 대상을 추정하지 않는다.
   - 인라인 배경과 격자 안 선을 제외한 직후, 표 후보 추출 실패가 없을 때는 판독과 종류가 확실한 표마다 [../127-_grid_sides/design.md](../127-_grid_sides/design.md)를 적용한다. 원래 표를 상하 3포인트, 좌우 4포인트 넓힌 영역에 다른 표·이미지·other 선이 닿거나, 넓힌 영역에 있으나 원래 격자 내부에 없는 본문 문자 중심이 있으면 보류한다. 각 표는 같은 도형 후보 목록으로 대조한다. 양쪽 모두 대응한 원문 획만 도형 군에서 제외하고 격자·문자·캡션·병합 규칙은 그대로 둔다.
- 겹침을 정리한 뒤 NVMe Base에서 모든 절을 읽고 표 추출에 실패하지 않았을 때 같은 쪽에 번호가 유일한 한 줄 그림 표제를 검사한다. [../436-_aligned_title/design.md](../436-_aligned_title/design.md)에 현재 쪽, 표제와 제외 후의 문자 사전을 전달한다. 아래의 검색 서비스 예외를 제외하면 원래 검출한 표가 없고 표제 줄과 캡션 외곽이 같아야 한다.
- 여러 회수 그룹의 단순 저장 계층도에서 15~16포인트 아래에 표제 너비를 덮는 후보가 있고 상위와 칸이 없는 종류 미확정 표로서 여덟 칸 텍스트 표와 64획의 이미지 없는 도형만 함께 잡힌 경우를 다룬다. 도형과 표가 겹친 영역은 도형 외곽과 같아야 한다. 텍스트 표의 확인 지적이 하나이면 [../../12-base_figures/22-storage_hierarchy/design.md](../../12-base_figures/22-storage_hierarchy/design.md)에 외곽과 표제 원문, 현재 쪽의 제외 후 문자와 전체 선, 지적의 원문 줄을 전달한다.
- 같은 조건에서 UTF-8 입력 처리 도해는 표제 13~14포인트 아래, 네 칸의 텍스트 표 두 개와 257획 또는 258획의 도형 한 개에 한정한다. 각 표에 대응하는 확인 지적이 하나씩 있어야 한다. [../../12-base_figures/28-utf_processing/design.md](../../12-base_figures/28-utf_processing/design.md)에 위와 같은 범위·표제·문자·선과 위아래 두 표의 원문 여덟 줄을 이어서 전달한다. 도형 후보에서 제외된 선이 있어도 원래 쪽의 외곽 안에는 258획 모두 있어야 한다. 아래의 간섭 검사에 성공하면 이때만 두 표의 확인 지적을 함께 해제한다.
- 연속 쓰기 도해는 17~18포인트 아래에서 네 칸의 텍스트 표와 107획의 도형이 하나씩 겹치고 이미지 열일곱 장이 있어야 한다. 각 이미지 번호는 현재 쪽에 있어야 하며 중복되지 않는다. 확인 지적이 하나일 때 [../../12-base_figures/33-write_after_write/design.md](../../12-base_figures/33-write_after_write/design.md)에 해당 영역과 제목, 제외 후 문자와 전체 선, 네 줄의 표 근거와 이미지 원래 순서의 외곽 목록을 전달한다. 도형 후보에서 일부가 빠져도 원래 쪽의 외곽 안에서 108획 모두를 요구한다. 이 이미지 열일곱 장만 아래의 간섭 대조에서 제외하며 종류 확인은 계속 유지한다.
- 컨트롤러 이동 시의 이름을 보여 주는 도해는 표제 40~41포인트 아래에 네 칸 텍스트 표와 이미지 없는 762획의 도형이 함께 잡혀야 한다. 텍스트 표 지적이 하나이면 [../../12-base_figures/38-migration_naming/design.md](../../12-base_figures/38-migration_naming/design.md)에 도형 외곽과 한 줄 표제, 제외 후 문자와 전체 선, 표 조각을 원래 순서로 전달한다. 두 서브시스템의 상자와 타원, 선 797개 및 네 줄을 확인하고 표제와 문자를 합친 번호도 연속해야 한다. 이 도해는 실제 곡선이 추출한 선분의 끝점보다 위까지 올라가므로 아래 여백 계산에서 윗변을 표제 아래 5포인트로 정하고 사방 2포인트 여백을 적용한다.
- 검색 서비스 이름 조회 그림은 표제에서 7.7~7.8포인트 아래에 네 칸의 텍스트 표와 이미지 없는 도형 한 개가 겹친다. 양 끝은 10억분의 1포인트 계산 오차를 허용한다. 후보에 남은 선은 343개 또는 347개이고 텍스트 표 확인 지적이 하나여야 한다. 원래 쪽의 실제 표는 그림 아래쪽 여백 1.25포인트가 끝나는 위치보다 더 아래에서 시작하는 경우에만 허용한다. [../../12-base_figures/54-discovery_sequence/design.md](../../12-base_figures/54-discovery_sequence/design.md)에 그림 외곽과 제목, 제외 후 문자, 전체 획과 네 줄의 근거를 전달한다. 표제와 그림을 합친 원문 번호가 연속이어야 한다. 판본마다 다르게 인쇄된 글자를 그대로 사용한다.
- 내보낸 하위 시스템의 이름공간 세 개가 여섯 칸 표로 잡히면 다른 원본 표가 없는 쪽에서 이미지 없는 도형 한 개와 텍스트 표 한 개가 겹치며 표 확인 지적이 하나인지 본다. 메모리 방식은 표제에서 9.2~9.3포인트 차이에 후보 113획, 메시지 방식은 15.3~15.4포인트에 132획이다. 한 줄 표제의 왼편은 그림 안에 있고 오른쪽 끝은 그림 오른쪽에서 왼쪽으로 12포인트 미만 또는 오른쪽으로 1.1포인트 미만 떨어져야 한다. 계산 오차 10억분의 1포인트를 세로 간격 양 끝에는 더 허용하고 오른쪽 끝의 가로 차이는 허용 구간 양 끝에서 이 오차보다 더 안쪽이어야 한다. [../../12-base_figures/60-exported_subsystem/design.md](../../12-base_figures/60-exported_subsystem/design.md)에 외곽과 제목, 쪽의 가용 문자, 선, 표에서 얻은 원문을 보낸다. 본문 글자끼리의 원문 순서와 제목 사이 간섭을 확인한다. 그림 내부에 세로로 놓인 설정 이름을 가로 문장과 연결하지 않는다.
- 설정 예시에서는 두 개의 두 칸 표 후보와 이미지 15개를 포함한 120획 도형 하나가 한 격자로 겹친다. 표 후보와 원문 표의 칸과 위치 및 이미지 번호와 쪽이 맞으며 이런 미확정 격자와 한 줄 표제가 각각 하나여야 한다. 쪽 아래쪽의 가로선처럼 범위가 떨어진 다른 영역은 유지한다. 각 표의 두 칸 모두 외곽이 있고 첫 칸의 왼쪽 위와 둘째 칸의 오른쪽 아래가 원래 표의 외곽이다. 표제는 19.2포인트 초과 19.3포인트 미만 위에 있으며 양 끝에서 10억분의 1포인트보다 더 안쪽이어야 한다. 양 끝에서 계산 오차 10억분의 1포인트보다 더 안쪽이어야 한다. [../../12-base_figures/65-personality_example/design.md](../../12-base_figures/65-personality_example/design.md)에 전체 외곽, 표제, 쪽의 가용 문자와 모든 선, 이미지와 표 두 개의 위에서 아래 순서의 칸을 전달한다. 표제와 처음 209자는 원문 순으로 연속해야 하며 나머지 144자는 별도의 같은 쪽 연속 번호다. 전체 353자와 각 표·그림의 검토 근거를 유지한다. 범례까지 사방 1.5포인트를 포함하고 위의 한 줄 표제와 본문, 절 위치 및 다른 모든 영역과의 간섭을 확인한다.
- 큐 생성 그림은 같은 번호의 한 줄 표제가 한 개이고 주석을 분리하지 않은 쪽에서 대조한다. 표제 아래의 7.6포인트 초과 9.5포인트 미만에 영역이 하나뿐이며 이 간격은 양 끝에서 10억분의 1포인트보다 더 안쪽이다. 한 개의 그림 후보와 같은 외곽이며 안쪽 표가 아니고 같은 쪽의 서로 다른 이미지 두 개와 원문 5,977·5,979·5,985획 중 하나를 포함한다. 이중선이 있는 5,985획에서만 HOST가 원래 외곽 안에 있다. [../../12-base_figures/70-queue_creation/design.md](../../12-base_figures/70-queue_creation/design.md)에 외곽과 표제 및 쪽의 문자와 선, 그림의 두 이미지를 넘긴다. 표제부터 그림 문자 89자까지 번호가 이어지고 0부터 세어 26~29, 30~39번이 각각 번호 없는 한 줄 표제 후보여야 한다. 두 이름과 위쪽 표제의 원문 출처와 정렬을 확인한다. 두 이름을 제외한 다른 표제와 영역, 표와 이미지, 절 제목이 가로막는지 확인한다. 그림 왼쪽이 HOST 첫 글자 왼쪽보다 왼쪽에 있는 이중선 형식은 0.6포인트 여유로 간섭만 확인하고 외곽은 유지한다. 그 밖에는 이름과 양쪽 설명을 포함한 외곽에 1.25포인트씩 여유를 둔다. 두 이름만 표제 후보에서 빼고 위의 표제와 원래 그림의 연결 및 그림 내부 문자 처리 절차를 유지한다.
- 얻은 글자가 [../14-_source_sequence/design.md](../14-_source_sequence/design.md)에서 해당 쪽의 연속된 원문이면 [../139-_drawing_extent/design.md](../139-_drawing_extent/design.md)에 외곽, 얻은 글자, 제외 후 문자·전체 선 및 컨트롤러 이동 외에는 1.25포인트 여백을 준다. [../138-_drawing_space/design.md](../138-_drawing_space/design.md)에서 이 범위와 위 표제, 쪽과 제외 후 원문, 다른 영역·캡션·절 제목·이미지 사이의 간섭이 없을 때에만 그림으로 분류하고 원래 표 추정의 확인 지적만 해제한다. 도형과 텍스트 표의 근거, 종류 확인과 원래 그림 표제의 대응은 유지한다.
   - 겹침을 정리한 뒤 모든 절을 읽는 NVM Command Set에서 표 검출이 정상이고 위에 Multiple Atomicity Example이 포함된 번호가 유일한 한 줄 그림 표제가 있으면 그 아래의 충돌 후보를 확인한다. 상위와 칸이 없는 종류 미확정 표로서 6칸 후보와 이미지 없는 72획 후보만 있으며 후자의 외곽이 같아야 한다. 이 6칸 텍스트 표의 확인 지적이 하나일 때만 [../../11-nvm_figures/05-atomic_region/design.md](../../11-nvm_figures/05-atomic_region/design.md)에 쪽과 원래 표제, 도형 범위와 그 지적의 여섯 원문 조각, 제외 문자 번호를 준다.
   - [../138-_drawing_space/design.md](../138-_drawing_space/design.md)에서 새 범위와 표제, 해당 쪽 원문, 나머지 후보와 표제·절 제목을 대조한다. 모두 맞으면 그 영역을 그림으로 바꿔 표제 배정과 자산 작성에 사용한다. 원래 6칸·획 후보와 종류 확인은 유지하고 여섯 줄에 대한 텍스트 표 지적 한 건만 제거한다. 충돌하면 기존 표와 지적을 유지한다.
   - 같은 규격·전체 절·표 추출 조건에서 Example namespace broken down이 있는 유일한 한 줄 번호 그림 표제도 확인한다. 그 아래 300포인트 이내에서 시작하는 영역이 칸과 부모 없는 두 후보뿐이어야 한다. 본체는 이미지 네 개에 405획인 한 그림 또는 일곱 칸 표와 389획이 겹쳐 종류가 미확정인 표다. 본체 도형과 현재 영역 외곽은 같다. 아래 범례는 이미지 없는 119획의 미확정 그림 한 개이며 안에는 번호 없는 Legend 한 줄 캡션이 있어야 한다.
   - [../../11-nvm_figures/13-namespace_region/design.md](../../11-nvm_figures/13-namespace_region/design.md)에 쪽·인쇄 표제·두 외곽과 제외 번호를 준다. 반환 범위와 그림 표제, 원문, 두 영역 이외 후보·두 캡션 이외 캡션 및 절 제목을 [../138-_drawing_space/design.md](../138-_drawing_space/design.md)에서 확인한다. 모두 맞으면 내부 Legend만 캡션 목록에서 빼고, 두 외곽과 원래 후보를 모두 가진 종류 미확정 그림 하나를 넣는다. 그림 표제를 따로 지정해 아래 공통 판정에서 거리 한도를 세 배로 적용한다.
   - NVM Command 1.0~1.3 전체 범위에서 표 추출 실패가 없을 때 한두 줄짜리 보호 정보 그림 표제를 확인한다. 표제의 번호가 유일하고 격자가 독립된 세 칸짜리 단일 후보여야 한다. 미상·충돌·추가 근거가 있는 표는 그대로 둔다. [../../11-nvm_figures/21-guard_region/design.md](../../11-nvm_figures/21-guard_region/design.md)에 판·실제 쪽·표제·격자·제외 문자 ID를 준다. 개정판의 배치도 32개에서 표제·내부 글자·눈금과 선을 실제 쪽의 인쇄와 대조한다. [../532-_nvm_drawing_space/design.md](../532-_nvm_drawing_space/design.md)로 다른 후보와 인접 표제·절 및 본문과의 간섭을 확인한다. 다른 영역과 해당 제목 사이, 다른 제목과 새 그림 사이의 세로 간격이 해당 제목 최대 글자 크기의 3배 이하이고 가로 겹침이 작은 폭의 절반 이상이면 위아래 모두 보류한다. 모두 맞으면 기존 격자의 위치와 후보 및 바깥 눈금의 공백까지 보존한 종류 미확정 그림 하나로 처리한다. 표제는 원래 줄을 유지하고 일반 연결 절차를 거친다. 두 줄 표제의 표시에는 줄 경계의 삽입 공백과 이에 대응하는 매핑을 유지한다. 도해 판별은 원문 조각을 기준으로 한다. 1.0a의 Bit 표시는 추출 문자보다 위에 인쇄되므로 윗변 0.5포인트를 포함한 전체 그림으로 이웃과의 거리를 확인한다.
   - NVM Command 1.0~1.3 전체 범위에서 표 추출 실패가 없고 5행 2열 10칸의 검사 표 또는 1.0c 이후의 9행 2열 18칸의 매개변수 표와 한 줄짜리 번호 표제의 연결이 확정된 경우를 확인한다. 같은 번호 표제가 해당 쪽에 하나이고 표제와 표가 같은 대상 절에 속하며 격자에 손실·충돌·상하위 관계·다른 보조 근거가 없어야 한다. 표 윗변과 세로 간격이 0초과 1포인트 미만인 같은 소속의 별도 미상 그림 중 글자·이미지·표제·배정 제안·상하위 관계·추가 근거가 없고 단일 선 후보 범위와 일치하는 대상이 하나여야 한다. [../../11-nvm_figures/22-case_title_frame/design.md](../../11-nvm_figures/22-case_title_frame/design.md)에서 판과 표제, 겉·속 사각형 여덟 변을 모두 대조했을 때만 별도 그림을 제외하고 두 사각형을 표의 원문 위치 근거에 더한다. 표제와 머리글 검수 및 표의 셀은 유지한다. 1.0a 이후 22곳에서 선 여덟 변과 표 윗변의 21개 선 및 제목 한 줄의 인쇄 차이를 판과 쪽별로 확인한다. 1.0c·d·e의 매개변수 제목 안 TM은 위첨자로 유지한다.
   - 같은 조건에서 1.3의 Reference 표제는 153·155·157~160쪽에서 번호·쪽·인쇄와 첫 행이 일치하는 여덟 곳만 확인한다. 같은 번호의 뒤쪽은 배경을 별개로 보존하며 반복 제목만으로 병합하지 않는다. 상태 참조 표는 위의 고정된 행·열 수 대신 각 원본 격자의 칸 수와 첫 행의 두 칸으로 대조한다. 같은 절의 하위 표가 상위 표 윗변에서 12포인트 이상 아래에 있으면 배경과 무관하므로 하위 관계를 유지한다. 189·190번 뒤쪽에서 원본 격자와 대조해 분리한 두 열 안표만 첫 행 바로 아래인 11.04포인트에서도 원위치와 소속을 확인한다. 이때 제목 배경은 19칸 원본 후보로 판정한다. 나머지 하위 관계는 보류한다. 189·190번 제목의 단어가 같아도 원문대로 두며 상태 설명에서 제목이나 번호를 추정하지 않는다.
   - NVM Command 1.0과 1.0b~1.3 전체 범위에서 표 추출이 실패하지 않았으면 같은 대상 절에 속하는 독립된 미상 그림 후보 두 개가 분수선인지 확인한다. 둘 다 글자·이미지·격자·표제·배정 제안·상하위 관계·다른 보조 근거가 없고 외곽이 일치하는 단일 후보의 네 변이 있으며 높이와 0.72포인트의 차이가 0.01포인트 미만이어야 한다. 왼쪽 선 윗변의 위 16포인트~아래 15포인트 열린 구간에 다른 영역·표제·절 머리말이 오면 보류한다. [../526-_nvm_fraction_bars/design.md](../526-_nvm_fraction_bars/design.md)에서 두 획의 원본과 후보를 대조한다. [../528-_nvm_fraction_lines/design.md](../528-_nvm_fraction_lines/design.md)에서 제외·배정한 문자를 뺀 해당 판의 여섯 원래 줄을 대조한다. 줄 모두가 후보와 같은 소속이어야 한다. 통과한 두 획을 별도 그림에서 빼고 수식의 위치 근거로 보존한다. 글자는 일반 줄·다단 판정에서 제외하고 [../529-_nvm_fraction_run/design.md](../529-_nvm_fraction_run/design.md)에서 원문 순서대로 이은 한 수식으로 기록한다. 수식마다 종류 확인을 남기고 수학적인 의미를 해석하지 않는다. 1.0b·c의 80쪽, 1.0d·e의 82쪽, 1.1의 132쪽, 1.2의 133쪽, 1.3의 135쪽은 인쇄 쪽 번호와 실제 번호가 같아야 한다. 1.0a의 80쪽에서는 분수의 큰 괄호와 수학 문자의 추출 근거가 달라 다른 판의 글자나 분모를 복제하지 않는다.
   - NVM Command 1.0a의 실제·인쇄 80쪽은 같은 전체 범위에서 표 추출 실패가 없을 때 별도로 확인한다. [../533-_nvm_split_imprint/design.md](../533-_nvm_split_imprint/design.md)에서 절 제목과 이웃 문장을 포함한 36줄과 24개 원본 획을 대조한다. 위에서 192~612포인트 사이의 열린 구간에 다른 그림·표제·표가 없어야 한다. 앞의 5.2.1.3.2와 구간 안의 유일한 절 머리말 5.2.1.3.3이 모두 확실하고 이 머리말이 열일곱째 줄과 일치해야 한다. 앞 열여섯 줄과 처음 두 분수선은 앞 절, 나머지 줄과 네 분수선은 뒤 절의 확실한 대상이어야 한다. 같은 조건의 단독 그림 후보 여섯 개를 [../535-_nvm_split_fractions/design.md](../535-_nvm_split_fractions/design.md)에 보내 분리할 네 수식을 구한다. 한 곳이라도 어긋나면 네 식 모두 보류한다. 아래 두 식과 문장에 나뉜 원문은 각 식에서 쓴 글자만 빼고 남은 본문 줄을 다시 만든다. 각 수식은 [../529-_nvm_fraction_run/design.md](../529-_nvm_fraction_run/design.md)에서 원문 순서와 추출된 부호를 유지하고 분수선과 실제 인쇄 위치를 근거로 남긴다. 네 식의 종류 확인을 유지하고 추출 문자에 대한 판독이나 승인을 대신하지 않는다.
   - NVM Command 1.0·1.0a·1.0b 전체 범위에서 표 추출 실패가 없을 때 [../531-_nvm_parameter_rows/design.md](../531-_nvm_parameter_rows/design.md)에 원래 판을 전달하여 매개변수 앞부분과 뒷부분을 차례로 요청한다. 1.0a·1.0b는 5.2.1.3.4절 80~81쪽이다. 1.0c 이후의 테두리 표에는 적용하지 않는다. 해당 쪽에서 확인한 원래 줄 모두가 다른 대상에 배정되지 않은 채 같은 대상 절에 있으면 일반 다단·문단 연결에서 분리해 눈에 보이는 이름별 한 문단으로 만든다. 한 행에 나뉜 조각은 통상 본문 연결 절차로 이으며 이름과 값의 글자 및 공백을 보존한다. 쪽 사이 문단 판정에는 행의 이름을 일시적으로 보관한다. 확인한 한 줄짜리 Width와 다음 쪽의 두 조각짜리 Poly가 같은 확정 절에 잇닿은 경우에는 서로 다른 항목이므로 병합하거나 이어짐 확인을 추가하지 않는다. 한쪽만 식별하거나 소속이 모호하면 통상 경계 판정을 따른다.
   - NVM Command 1.0~1.3 전체 범위에서 표 추출 실패가 없고 두 줄짜리 저장 태그 분리 그림 표제의 번호가 해당 쪽에서 유일할 때 확인한다. 독립된 단일 확정 그림이며 다른 근거·셀·부모·불확실성이 없고 그림과 후보의 범위가 같아야 한다. 이미지 ID 5개와 획 42개(1.0a는 30개)를 복원해 판본과 함께 [../../11-nvm_figures/27-tag_region/design.md](../../11-nvm_figures/27-tag_region/design.md)에서 영역을 확인한다. 여덟 개정판은 원래의 이미지 ID와 영역, 선분 및 두 줄 제목과 그림 안의 글자 전체를 대조한다. [../532-_nvm_drawing_space/design.md](../532-_nvm_drawing_space/design.md)로 표제와 도해 사이의 방해 및 이웃 후보와의 경쟁이 없을 때만 원래 범위를 위치 근거로 추가하고 확장한 그림을 두 줄 표제의 첫 줄에 대응시킨다. 확정된 그림의 상태와 일반 표제 연결을 유지한다. 그림 안의 원문 글자는 그림 위치로만 제외한다.
   - NVM Command 1.0·1.0a 전체 범위에서 표 추출 실패가 없고 메타데이터 버퍼의 한 줄 그림 표제 번호가 해당 쪽에서 유일해야 한다. 표제 아래부터 연속형 72포인트, 분리형 115포인트 내에 닿는 독립 영역을 확인한다. 모두 단일 후보에 다른 보조 근거가 없고, 원래의 확정 격자 한두 개와 별도 칸이나 이미지가 없는 호스트의 미상 그림 하나가 있어야 한다. 호스트 안에 걸린 무번호 제목 후보 `Host` 또는 `Host `가 하나일 때 [../../11-nvm_figures/35-metadata_region/design.md](../../11-nvm_figures/35-metadata_region/design.md)에서 판에 맞는 격자와 원래 그림의 선 및 겹친 문구를 대조한다. 본체와 그 내부 호스트 표지를 제외한 나머지 제목과 이웃, 절 제목 및 원래 문자를 [../532-_nvm_drawing_space/design.md](../532-_nvm_drawing_space/design.md)에서 확인한다. 모두 맞으면 호스트 표지만 제목 후보에서 빼고 구성 격자와 화살표 후보를 보존한 종류 미확정 그림으로 합친다. 겹친 글자와 빈칸, 회전한 생략부호는 그림의 원래 근거로 남긴다. 번호 표제는 기존 연결 절차를 유지한다.
   - NVM Command 1.0~1.3의 전체 범위에서 표 추출 실패가 없고 복사 범위 관계 또는 복사 보호 정보 처리의 번호 그림 표제가 한 줄이며 같은 쪽에서 번호가 유일해야 한다. 표제 아랫변부터 각각 205·216포인트 안쪽에 걸친 영역이 하나뿐이고 별도 근거·칸·외곽·부모가 없는 미상·미확정 그림이어야 한다. 같은 외곽의 단일 후보에 셀과 이미지가 없어야 한다. 해당 구간의 한 줄짜리 무번호 NVM·CTLR 후보를 그 순서로 모아 선 후보와 판별 정보와 함께 [../../11-nvm_figures/42-copy_region/design.md](../../11-nvm_figures/42-copy_region/design.md)에서 확인한다. 1.0a~1.3의 관계 그림 여덟 개와 1.0a~1.0e의 보호 정보 처리 그림 다섯 개에서 인쇄된 모든 획과 글자, 칸 사이의 표시 공백을 확인한다. 이 명칭들과 표제를 제외한 이웃 캡션 및 다른 영역과 절 제목은 [../532-_nvm_drawing_space/design.md](../532-_nvm_drawing_space/design.md)에서 간섭을 확인한다. 관계 그림은 제목과 다른 후보의 가로 겹침이 작은 폭의 절반 이상이며 세로 간격이 제목 크기의 네 배 이하인 경우도 보류한다. 모두 맞을 때만 그림 안의 무번호 이름을 제목 후보에서 빼고 원래 그림을 위치 근거로 남겨 글자까지 포함한 영역을 적용한다. 원래의 종류 미확정은 유지한다. 관계 그림에는 원래 표제 줄 ID를 별도로 기억해 아래의 거리 판정에서만 쓴다.
   - NVM Command 1.0b부터 1.0e까지 및 1.1·1.2·1.3의 전체 범위에서는 위 메타데이터 버퍼의 같은 표제와 72·115포인트 세로 영역을 조사한다. 표 추출에 성공하고 같은 번호가 해당 쪽에서 유일하며 영역 안에 표·이미지 없이 미상·미확정 그림만 있어야 한다. 각각 독립한 한 선 후보이며 칸·별도 외곽·추가 근거가 없고 후보와 그림의 위치가 같다. 왼쪽이 400포인트보다 오른쪽인 호스트가 하나, 나머지 버퍼가 위에서 아래 순서로 한둘이어야 한다. 호스트 위아래 사이에서 무번호 한 줄인 호스트 표지도 하나만 확인한다. 각 그림의 위치와 원문 획을 버퍼 순서와 호스트 순으로 [../../11-nvm_figures/48-vector_buffer_region/design.md](../../11-nvm_figures/48-vector_buffer_region/design.md)에서 대조한다. [../532-_nvm_drawing_space/design.md](../532-_nvm_drawing_space/design.md)에서 원래 번호 표제와 내부의 호스트 표지를 제외한 다른 표제·영역·절 제목과 간섭이 없어야 한다. 그때에만 원래 후보와 위치 근거를 모두 보존한 미확정 그림으로 묶는다. 호스트 표시만 제목에서 빼고 번호 표제는 원래의 연결 판정을 거친다. 한 쪽에 다음 도해가 있을 때는 별도로 확인한다. 1.0a의 다른 격자·서체는 이 경우로 다루지 않는다.

   - NVM Command 1.1의 150쪽, 1.2의 151쪽, 1.3의 161쪽에서 전체 범위이고 표 추출 실패가 없을 때 같은 쪽에서 번호가 유일한 한 줄 LBA Format List Structure 표제를 확인한다. 아래 240포인트 안에 단일 후보인 괄호·본체·괄호 외에 다른 영역이 없고 같은 위치의 독립 후보에 이미지나 다른 근거가 없어야 한다. 1.2의 본체만 실제 격자가 일치하는 확정 표이고 나머지는 칸과 별도 외곽 없는 종류 미확정 단독 그림이다. 각 후보의 외곽과 원래 선을 가로순으로 [../../11-nvm_figures/67-format_region/design.md](../../11-nvm_figures/67-format_region/design.md)에서 대조하고 [../532-_nvm_drawing_space/design.md](../532-_nvm_drawing_space/design.md)로 다른 표제·그림·절 머리말과의 간섭을 확인한다. 모두 맞을 때만 원래 세 위치와 후보를 한 그림에 포함하고 양쪽 설명과 맨 끝 공백까지 확장한다. 표제의 원래 줄 ID를 그림에 대응시키고 그림의 종류 확인을 유지한다.

   - NVM Command 1.3의 169·171·176쪽에서 각각 번호 195·197·202의 유일한 한 줄 그림 표제를 사용한다. 전체 범위에서 표 추출 실패가 없고 제목 아래 170·170·165포인트 안에서 유일한 독립 미상 그림의 원래 위치와 단일 후보가 일치해야 한다. 별도 외곽·보조 근거·칸·이미지나 상위 영역이 있으면 보류한다. [../../11-nvm_figures/70-rate_region/design.md](../../11-nvm_figures/70-rate_region/design.md)에서 후보 원래 획과 내부 설명·공백까지 대조한다. [../532-_nvm_drawing_space/design.md](../532-_nvm_drawing_space/design.md)로 이웃과 절 및 다른 표제의 간섭을 확인한다. 171쪽만 아래쪽의 다른 제목에 일반 거리 1.5배를 적용한다. 198번 제목은 뒤쪽 표의 제목으로 197번 그림과의 간격이 1.5배보다 넓다. 그림의 원래 위치는 근거에 보존하고 확장 외곽과 해당 제목의 ID를 기록하며 종류 확인을 유지한다.
   - NVM Command 1.1~1.3 전체 범위에서 표 추출이 정상일 때 두 그림의 복사 보호 처리 예시를 확인한다. 1.1의 144~146쪽, 1.2의 145~147쪽, 1.3의 147~149쪽이다. 위아래 두 번호 표제와 NVM 및 CTLR 두 쌍만 한 줄씩이며, 각 표제의 번호·위치가 원문과 일치해야 한다. 두 미확정·미상 그림은 각각 부모나 칸, 이미지, 별도 근거·외곽이 없는 독립 선 후보이고 획의 외곽이 후보와 같다. [../../11-nvm_figures/53-copy_pi_pair/design.md](../../11-nvm_figures/53-copy_pi_pair/design.md)에서 두 그림의 모든 선과 글자, 표제·설명과 실제 공백을 판별 배치로 대조한다.
   - 두 범위가 모두 확인되고 [../138-_drawing_space/design.md](../138-_drawing_space/design.md)에서 서로 다른 영역과 번호 표제·절 제목이 간섭하지 않을 때만 두 그림을 적용한다. 내부 명칭 네 줄만 표제 후보에서 제외하고 원래 선 외곽은 표제 연결용 외곽과 위치 근거로 보존한다. 설명과 끝 공백을 포함한 새 범위로 그림을 사용하며 위와 아래 표제는 일반 거리·단일 연결 판정에 맡긴다. 미상 및 미확정 상태는 그대로 두고 첫 번째 그림 여부만 임시 배치 정보에 남긴다.
   - NVMe Base 전체를 판독할 때 표 추출에 실패하지 않은 쪽에서 한 줄의 번호가 유일한 굵은 SGL Read Example 그림 표제를 확인한다. 표제 밑 60포인트 이내에서 시작하고 상위·판독한 칸·이미지가 없는 미확정 영역이 한두 개여야 한다. 단독 364획 그림이거나 위쪽 4획 그림과 0.01포인트 초과 0.02포인트 미만의 간격 아래에 136획과 4·4·8·12칸 후보가 섞인 표가 있어야 한다.
   - [../../12-base_figures/14-sgl_read/design.md](../../12-base_figures/14-sgl_read/design.md)에 본체와 위 화살표를 포함하는 외곽, 제목의 원문과 쪽의 제외 후 문자 및 원문 선을 전달한다. [../14-_source_sequence/design.md](../14-_source_sequence/design.md)에서 글자 순서를 확인하고 [../139-_drawing_extent/design.md](../139-_drawing_extent/design.md)에 외곽·돌려받은 문자·쪽 원문과 선·여백 1.5포인트를 전달한다. [../138-_drawing_space/design.md](../138-_drawing_space/design.md)에 이 범위와 표제, 쪽과 원문, 다른 후보·캡션·절 제목·이미지의 영역을 주어 간섭이 없을 때만 원래 영역들을 미확정 그림 하나로 교체한다. 원래 후보와 위치를 남기고 제목을 공통 연결 절차에 넘긴다.
- 같은 제목 아래 22~22.2포인트 범위에서 양 끝에 10억분의 1포인트 계산 오차를 허용한 거리에서 시작하는 단일 그림은 이미지 35개와 362획 또는 642획이 겹친 인쇄본도 확인한다. 기존 그림 후보가 하나이고 표의 칸이나 상위가 없으며 제목은 [../436-_aligned_title/design.md](../436-_aligned_title/design.md)를 통과하고 원문 외곽과 같아야 한다. 현재 쪽의 실제 이미지 35개와 서로 다른 번호가 모두 대응해야 한다.
- [../../12-base_figures/44-shadow_read/design.md](../../12-base_figures/44-shadow_read/design.md)에 외곽, 표제, 제외 후 문자와 원문 선 및 이미지의 원래 순서에 따른 외곽을 전달한다. 표제부터 실제 마지막 주소까지 문자 번호가 연속이어야 한다. 위의 여백과 간섭 검사에서 상자 배경 35개만 간섭 대상에서 제외한다. 배경과 격자, 연결선과 설명이 모두 일치하면 겹선 방식의 SGL처럼 그림으로 묶는다. 35개 배경은 표와 그림의 종류를 확정할 수 있는 별도 내용이 아니므로 종류 확인과 도해 내부의 원문 근거를 남긴다.
   - 표 추출 실패가 없고 번호가 있는 한 줄짜리 그림 캡션에 Capsule이 있으면 그 아래의 두 후보를 확인한다. Data and SGL Locations가 있으면 네 후보를 확인한다. 모두 이미지 없이 원래 도형 군 하나만 가진 종류 미확정 그림이어야 한다. 캡션 아래부터 마지막 치수선 아래 캡션 글자 크기의 1.5배 전까지 시작하는 비공백 줄을 모은다. 캡션·회전·제외 문자가 섞인 줄은 허용하지 않는다. [../102-_capsule_bounds/design.md](../102-_capsule_bounds/design.md)에서 구한 영역과 캡션 사이 및 영역 안에 다른 후보·절 제목·별도 비공백 줄이 겹치지 않을 때만 한 그림으로 묶는다. 원래 모든 후보·외곽 근거와 종류 검토를 남긴다.
   - NSID Types가 들어간 한 줄짜리 번호 그림 캡션은 같은 후보 조건으로 그 아래의 세 도형 군을 확인한다. 캡션 아래에서 마지막 후보가 끝나기 전에 시작한 비공백 줄을 모은다. 회전·제외 문자나 다른 번호 캡션이 없어야 한다. 번호 없는 캡션 후보는 그 블록 전체가 모은 줄에 들어갈 때만 허용한다. [../108-_namespace_bounds/design.md](../108-_namespace_bounds/design.md)에서 제목·표기와 모든 선을 확인하고 여백까지 쪽 안에 들어오며 캡슐 도해와 같은 충돌 검사에 통과한 경우에만 하나로 묶는다. 그때만 확인한 내부 표기를 캡션 후보에서 빼고 그림 원문 근거로 남긴다. 원래 세 후보와 종류 검토를 유지한다.
- NVMe Base 전체 판독에서 표 추출이 정상이고 주석을 분리하지 않은 쪽은 NSID Types의 겹선도 확인한다. 번호 단일 표제 아래 7포인트 초과 8포인트 미만에 이미지 없는 108획 도형 하나가 있다. 두 칸이 있을 때만 표 후보와 도형이 겹친 미확정 표로 검출되며 두 칸의 위치가 원문과 같아야 한다. 도형과 후보의 외곽도 같으면 [../465-_namespace_inset/design.md](../465-_namespace_inset/design.md)에 쪽과 한 줄 표제, 표 후보 또는 후보가 없을 때 None, 전체 외곽 및 쪽의 가용 문자를 준다. 원문 순서로 0부터 24~27·62~65·66~74·75~84번인 NSID와 NVM, Subsystem, Controller만 번호 없는 표제 줄이어야 한다. 이 네 줄의 위치가 확실하고 다른 표제와 주변 영역·표·이미지·절 제목이 겹치지 않으면 그 네 줄만 후보에서 빼고 원래 겹선을 그림 외곽으로 유지한다. 표와 도형의 원문 근거와 종류 확인은 그대로 둔다.
- 같은 전체 판독에서 주석을 분리하지 않은 쪽은 배치 모델 표제 아래의 17칸 후보를 확인한다. 계층이 없는 미확정 표로 묶이고 원래 칸과 위치가 같은 17칸 후보 한 개와 이미지 없이 310획인 그림 하나만 있다. 그림과 영역의 바깥은 같아야 한다. 한 줄 표제 아래 8.9포인트 초과 9포인트 미만에 양 끝에서 10억분의 1포인트보다 더 떨어진 영역이 하나뿐이며 같은 번호 표제도 하나다. [../../12-base_figures/77-placement_model/design.md](../../12-base_figures/77-placement_model/design.md)에 외곽·표제·원문 문자·쪽 전체 획·후보 칸을 넘긴다. 표 후보의 왼쪽 위는 0번째 칸 왼쪽 위이고 오른쪽 끝은 마지막 칸, 아래쪽 끝은 13번째 칸이다. 그림 속 글자는 같은 쪽에서 끊기지 않고 이어져야 한다. 표제와 그림 사이는 원문 번호 순서로 본문이 들어갈 수 있어 표제와 도해 각각의 연속성만 확인한다. 외곽 1포인트 안에서 추가 글자를 포함하거나 선을 자르지 않고 이미지·다른 영역과 표·나머지 표제·절 제목이 간섭하지 않아야 한다. 원래 위치를 유지하고 번호 표제를 한 번 연결하며 두 후보는 검토 근거로 남긴다.
- NVMe-MI 전체에서 표 검출에 실패하지 않고 주석을 분리하지 않은 쪽은 가동 시간 그림의 범례를 확인한다. 같은 번호가 한 번인 한 줄 표제 아래 47포인트 초과 47.2포인트 미만으로 양 끝에서 10억분의 1포인트보다 더 안쪽에 영역이 하나만 있다. 다른 표에 속하지 않은 미확정 표에 글자 정렬로 잡힌 네 칸 후보 하나와 이미지가 없는 131획 그림 하나가 함께 있어야 한다. 네 칸의 배치 확인 지적이 하나이고 본체 외곽이 전체 영역과 같으면 [../../13-mi_figures/06-timing_example/design.md](../../13-mi_figures/06-timing_example/design.md)에 영역·표제와 원문 문자 및 획·지적의 원래 네 줄과 격자를 준다. 표제와 그림의 원문 번호가 연속이며 그림의 0부터 세어 89~92번 글자만 있는 Key와 콜론이 하나의 번호 없는 표제 후보여야 한다. 양쪽 표제의 원문 출처와 위치를 대조하고, 전체 글자와 선에 1.25포인트씩 더한 범위 및 표제와의 사이가 다른 영역과 표·이미지·표제·절 제목에 간섭하지 않아야 한다. 네 칸을 만든 배치 확인 지적과 해당 범례의 별도 표제 후보만 뺀다. 넓힌 영역의 그림에 번호 표제를 붙이고 원래 두 후보의 검토 근거는 그대로 보존한다.
- 같은 조건에서 AEM Example 1과 2는 각각 같은 번호가 하나뿐인 한 줄 표제와 원래 한 줄짜리 표 후보가 있어야 한다. 첫째는 표제 아래로 46.7~46.9, 둘째는 38.2~38.4포인트의 열린 구간이며 양 끝에서 10억분의 1포인트보다 더 안쪽에 단 하나의 영역이 있다. 안쪽 표가 아닌 미확정 표로 분류된 영역에 실제 격자와 같은 한 후보, 이미지 없이 165획 또는 139획인 같은 외곽의 그림이 있다. [../../13-mi_figures/15-event_example/design.md](../../13-mi_figures/15-event_example/design.md)에 그림 외곽과 표제, 쪽의 문자와 선 그리고 원래 표의 칸을 전달한다. 글자와 선이 모두 맞고 표제부터 끝까지 문자 번호가 이어지며 표제의 위치와 출처, 격자와 첫 칸과 끝 칸의 위치가 일치해야 한다. 원문 글자와 외곽에서 사방으로 1.25포인트 여유를 두며 다른 글자·선·표·그림·표제·절 제목과 충돌하거나 원문을 자르면 보류한다. 넓어진 그림에 번호 표제를 연결하고 원래 검토 후보를 보존한다.
   - 표 추출이 성공한 쪽에서 한 줄짜리 번호 그림 표제에 Out-of-Band Protocol Layering이 있으면 그 아래 표제 글자 크기 3배 이내에서 시작한 미확정 그림을 모은다. 선이 있고 이미지가 없는 단일 후보가 정확히 두 곳이면 왼쪽 좌표순으로 두 범위·표제·쪽 원문과 전체 선을 [../159-_layer_area/design.md](../159-_layer_area/design.md)에 전달한다. 결과 영역과 표제·쪽·원문에 대해 다른 영역·캡션·절 제목·이미지를 장애물로 [../138-_drawing_space/design.md](../138-_drawing_space/design.md)를 확인한다. 통과하면 두 후보를 하나의 미확정 그림으로 바꾸고, 두 원래 영역과 후보·표제 ID를 남긴다. 표제 연결 거리 상한은 이때 세 배다.
   - 표 추출이 성공한 쪽의 한 줄짜리 번호 그림 표제에 MCTP Packet Format이 있으면 그 아래 표제 크기의 24배 미만에서 시작하는 미확정 그림을 위에서부터 모은다. 두 개뿐이고 각 그림에 이미지 없이 선만 있는 후보가 하나씩 있으면 [../212-_packet_area/design.md](../212-_packet_area/design.md)에 표제·두 영역·쪽 원문·전체 선을 차례로 전달한다. 본체 및 범례를 감싼 범위와 표제의 간격이 표제 크기 세 배 이하이고 [../138-_drawing_space/design.md](../138-_drawing_space/design.md)에서 다른 영역·캡션·절 제목·이미지·표 후보의 간섭이 없어야 한다. 두 그림을 하나의 미확정 그림으로 바꾸고 두 위치와 후보, 표제 ID와 모든 문자의 근거를 남긴다. 해당 표제만 거리 상한을 세 배로 한다.
   - 위 그림의 첫 후보에 선이 하나뿐이면 눈금과 격자가 분리된 경우다. 확정된 단일 표 후보와 칸들이 일치하고 별도 외곽이나 표본이 없으면 [../213-_packet_grid/design.md](../213-_packet_grid/design.md)에 영역과 칸 및 첫 후보를 전달한다. 반환값이 있는 표가 하나뿐이어야 한다. 그 반환값을 본체로 써서 위의 문자·범례·주변 검사를 수행하되 해당 표와 그 외곽·칸이 일치하는 원래 후보만 장애물에서 뺀다. 통과하면 표 자체는 그대로 둔다. 두 그림 후보를 표에 합치고 첫 눈금과 범례 위치를 표본 근거로 남기며 외곽과 표제 ID를 기록한다. 해당 표제의 연결 한계는 세 배이며 칸 바깥의 문자는 원래처럼 본문에서 읽는다.
   - 표 추출이 성공한 쪽의 한 줄짜리 번호 그림 표제에 Mux Read and Write Command Format이 있을 때 표제 밑 글자 크기 1.5배 이내에서 시작한 그림 두 개를 왼쪽부터 조사한다. 각각 선과 이미지가 있는 단일 후보여야 한다. 쪽·표제 줄·두 영역으로 [../../09-bus/04-mux_region/design.md](../../09-bus/04-mux_region/design.md)를 호출하고 반환 범위와 캡션 사이를 [../138-_drawing_space/design.md](../138-_drawing_space/design.md)로 확인한다. 다른 영역·캡션·절 제목이 막지 않으면 두 후보와 표제 ID를 남기고 한 그림으로 조합한다. 공통 캡션 연결 절차를 적용한다. 떨어진 이름과 여러 조각으로 재구성한 후보이므로 종류를 미확정으로 두고 내부 글자와 이름도 비표시 원문 근거로 남긴다.
   - 격자 추출에 성공하고 번호 없는 캡션이 허용되며 제외 문자가 없는 원래 비캡션 줄이 Example과 공백으로 시작하면 아래로 글자 크기 세 배 이내에서 시작한 그림을 위에서부터 모은다. 다음 그림과의 간격이 직전 그림 높이의 0.35배를 넘으면 멈춘다. 모두 선이 있는 단일 후보일 때 [../../09-bus/07-example_region/design.md](../../09-bus/07-example_region/design.md)로 쪽과 줄, 원래 범위를 대조한다.
   - 예제 1에서 표로 분류됐으나 종류와 범위가 불확실하고 칸이 남지 않은 최상위 영역도 허용한다. 원래 38칸이 있는 후보 한 개와 선 없이 이미지 25개를 담은 후보 한 개가 합쳐져 있고 같은 쪽에 원래 표 후보가 있어야 한다. 도해 판정에서 모든 구획과 원래 두 겹의 획, 이미지가 일치해야만 그림으로 바꾼다.
   - 그림에 전부 들어간 가로 방향의 굵은 바이트 값(0~9 또는 A~F 두 자리와 h)으로만 이루어진 번호 없는 캡션은 내부 표식으로 본다. 다른 영역·나머지 캡션·절 제목과의 충돌을 [../138-_drawing_space/design.md](../138-_drawing_space/design.md)로 확인한다. 통과하면 내부 표식을 캡션 후보에서 빼고 표제 한 줄을 번호 없는 캡션 후보로 넣는다. 원래 그림 후보들과 표제 ID를 유지하며 한 그림으로 조합한다. 원래 칸의 신호와 안쪽의 캡션 후보도 추적할 수 있도록 종류를 미확정으로 두고 실제 글자를 원문 근거로 보존한다. 이 전송에서 캡션과 그림 사이를 살필 때 공백만 있는 줄은 연결을 막지 않으며 본문에 남긴다. 제목과 해당 그림 사이의 거리 상한은 세 배다.
   - 텔레메트리 처리 뒤 영역 정렬 직전에, 표 추출이 성공하고 한 줄짜리 번호 그림 표제에 PCIe Command Request Format이 있으면 표제 아래 글자 크기 5배 이내에 시작하는 확정된 17칸 표 중 별도 외곽선이나 표본이 없는 곳을 찾는다. [../162-_message_grid/design.md](../162-_message_grid/design.md)에 원래 영역과 칸을 전달한다. 행 경계가 확인되면 이미지 없이 한 획만 남은 단일 후보의 미확정 그림 각각에 대해 [../163-_message_frame/design.md](../163-_message_frame/design.md)에 표·획 영역, 제목, 경계, 쪽 원문과 모든 선을 전달한다.
   - 얻은 바깥 범위가 표제에서 글자 크기 1.5배 이내이고, 이 범위와 가로로 겹치며 거리도 해당 캡션 최대 글자 크기 1.5배 이내인 다른 캡션이 없어야 한다. [../138-_drawing_space/design.md](../138-_drawing_space/design.md)에 이 범위·표제·쪽·원문과 다른 영역·캡션·그 쪽 절 제목·이미지를 전달한다. 통과한 표와 획이 단 한 쌍이면 표의 별도 외곽 범위와 눈금 위치 근거를 보존하고 획 후보를 그 표에 붙여 독립 그림을 제거한다. 그 외는 원래대로 둔다. 표제 적격 판정은 외곽으로 하되 칸의 좌표와 외부 문자의 기존 본문 출력을 유지한다.
   - NVMe Base에서 전 절이 대상이며 표 판독 실패가 없으면 쪽마다 연속한 세 쌍의 요청과 응답이 있는 장치 검색 도해를 확인한다. 한 줄의 번호 그림 캡션과 단일 벡터의 미확정 그림에 [../330-_discovery_frame/design.md](../330-_discovery_frame/design.md)를 적용한다. 원래 도형 외곽, 제목 줄, 해당 쪽, 제외한 문자 ID를 준다. 래스터 이미지·표·다른 도형의 획을 섞지 않는다.
   - 일치한 그림은 줄 전체가 그림 내부에 있는 무번호 후보만 내부 문구로 본다. [../138-_drawing_space/design.md](../138-_drawing_space/design.md)에 확대 범위와 표제 외곽, 쪽, 제외 후 원문 문자, 다른 영역·제목·캡션·이미지를 전달한다. 같은 위치에 다른 후보가 없고 확대 뒤 제목과 간격이 1.5배 이내여야 한다. 해당 캡션에 다른 근접 영역이 없고 하나의 그림만 일치하면 이름을 포함해 그림 범위를 갱신하고 내부 문구를 캡션 목록에서 제외한다. 그림 종류 확인은 유지하고 표제 배정은 아래 공통 절차에 맡긴다.
   도형 군의 3포인트 확장 전에 본문 속 작은 둥근 배경을 구분한다. 셀의 3포인트 범위에 속하지 않는 작은 other를 시작으로 페이지 안의 원래 선 bbox가 0.001포인트 이내로 닿는 성분을 모은다. 4단계의 단일 rotation=0 native 줄·작은 other·모서리 닫힘·내부 other 없음·네 h/v 변 조건을 적용하되, 본문 배경의 네 여백 상한은 해당 native 문자 size 중앙값의 0.5배이며 하한은 -0.001이다. 높이는 같은 중앙값의 1.5배 이하다. 표 후보나 image_box와 양의 면적으로 겹치면 본문 배경으로 분류하지 않는다. 연결 성분과 분리된 other의 중심이 배경 bbox 안에 있는 경우도 내부 도형으로 보아 제외한다. 셀 안과 본문의 연결 성분 방문 기록은 분리하여, 실패한 본문 후보가 셀 경계 안에서 판단할 기존 작은 배경을 건너뛰게 하지 않는다.
   - 본문에서도 일반 여백·높이를 벗어나면 위의 셀과 같은 별도 고정폭 코드 배경 검사를 적용한다. 일반 여백·높이를 제외한 모든 본문 연결·소속·다른 영역·별도 인접 글자 확인은 그대로 적용한다. 배경에 실제로 맞닿은 문장부호의 합성 공백은 아래의 줄 대조 기준으로 처리한다.
   - SPDM 전체 범위에서 여백 번호 검출을 사용하는 612×792pt 쪽의 경우, 번호가 있고 표 후보 판독이 성공했으며 셀 후보 밖인 여덟 획의 단일 줄 배경을 추가 확인한다. 일반 여백이나 높이를 벗어나고 비공백 문자 크기의 중앙값이 7.65pt에서 0.001pt와 부동소수 오차 1e-9pt 이내이고 높이 10.71pt에서 0.001pt와 부동소수 오차 1e-9pt 이내이며 다른 원래 선·이미지가 내부를 가로지르지 않아야 한다. 공백을 포함하여 중심이 안에 있는 원래 문자와 배경을 [../507-_spdm_code_frame/design.md](../507-_spdm_code_frame/design.md)에 전달한다. 일반 본문의 닫힘·방해 영역·원래 소속과 줄·이웃 확인을 통과한 뒤 해당 배경·ID·줄·선 인덱스를 모은다. 여섯 획 줄바꿈 확인 뒤 [../510-_spdm_body_codes/design.md](../510-_spdm_body_codes/design.md)에 쪽과 후보·현재 영역·확정 표시 인덱스를 보내 도형 간섭·원문 순서·서체·번호를 함께 확인한다. 같은 행에 여러 배경이 있으면 연결 성분마다 검사를 통과한 위치만 기존 본문 배경에 포함한다. 원래 공백과 지도, 글자를 유지하고 배경 위치를 빈 근거로 보존한다. 다른 글꼴의 기존 고정폭 배경과 여섯 획의 줄바꿈 검사를 유지한다. 표와 제목에는 이 추가 판정을 적용하지 않는다.
   - 작은 배경의 연결 성분에 포함 후보 셀이 있고 표 추출 실패가 없으며 선이 여섯 획인 경우, 일반 높이와 한 줄 판정 전에 영역을 따로 모은다. 이렇게 모은 영역이 둘 이상일 때 본문·셀 배경 검사 뒤에 한 후보로 검출되어 종류와 위치가 확실하고 칸이 있는 표를 순서대로 본다. 표 외곽에 네 변이 닿지 않고 안에 들어가며 다른 후보나 이미지와 양의 면적으로 겹치지 않는 영역이 두 개 이상이고 _monospace_cells가 참인 경우에만 [../229-_label_backgrounds/design.md](../229-_label_backgrounds/design.md)에 해당 표의 셀과 영역, 쪽의 원래 선, 제외 후 전체 글자와 다른 후보·이미지 영역을 보낸다. 같은 위치에서 줄을 바꾼 고정폭 이름이나 식은 같은 본문 칸의 두세 줄과 글꼴·원문을 대조한다. 가운데가 사각형인 세 줄은 첫 줄과 끝 줄의 모서리만 이 단계에서 제외한다. 확인한 영역별로 other 모서리를 격자 판정에서 빼고 중심이 영역에 포함된 비공백 글자 ID와 영역을 기존 셀 배경 목록에 덧붙인다. 이때 확인한 비공백 ID도 쪽마다 처음에 비운 줄바꿈 필드 집합에 모은다. 원문 선이나 글자, 다른 표 후보를 이 단계에서 제거하지 않는다.
   - 코드 배경을 개별 검사한 다음 표 추출 실패가 없는 Menlo- 또는 DejaVuSansMono 쪽에서 표끼리 겹치는 경우를 다시 본다. 상하위 표 모두 종류와 위치가 확실하고 원래 후보 하나의 외곽을 유지해야 한다. 하위 표에 첨자 처리가 있으면 제외한다. 상위 표의 첨자 처리는 앞에서 독립적으로 확인한 WT 아래첨자가 있고 높은 지수 배경이 없는 경우 및 아래 시간 표 조건일 때만 첨자에서 떨어진 후보의 판정을 허용한다. WT 배경은 어느 겹친 후보와도 면적을 공유하지 않아야 한다. 왼쪽 끝은 상위 표의 왼쪽과 같아도 되며 나머지 세 변은 그 안쪽에 있고 서로 겹치지 않는 후보들이어야 하며 상위 표와 교차하는 이미지·캡션·절 제목은 없어야 한다. 겹침 후보가 없을 때만 [../188-_monospace_cells/design.md](../188-_monospace_cells/design.md)로 기존 상위 표와 쪽의 문자를 확인한다. 겹침 후보가 있으면 [../227-_nested_columns/design.md](../227-_nested_columns/design.md)에 상위 영역·셀과 쪽의 원래 선·문자를 전달한다. 빈 결과이면 보류하고, 나머지는 반환받은 임시 열 경계로 각 하위 후보를 대조한다. 모든 중첩 후보가 코드 배경으로 확인되고 상위 표 안에 미확인 other 선이 없을 때에만 임시 셀을 상위 표에 반영한다. 왼쪽이 맞닿은 후보도 실제 코드 배경은 상위 칸의 네 변 안에 있어야 한다.
   - [../189-_code_boxes/design.md](../189-_code_boxes/design.md)에 상위 표 영역·원래 선과 문자를 전달한다. 각 하위 후보의 칸·원래 쪽의 선과 글자를 [../200-_folded_boxes/design.md](../200-_folded_boxes/design.md)에 전달한다. 두 행으로 확인된 코드 배경은 두 영역 모두 앞서 대조한 배경과 겹치거나 선을 공유하지 않을 때에만 함께 추가한다. 모든 하위 후보에 대해 [../192-_stacked_boxes/design.md](../192-_stacked_boxes/design.md)로 후보의 외곽·칸, 상위 칸, 확인한 배경, 원문 선과 문자를 대조한다. 한 후보라도 통과하지 못하거나 표 안에서 기존 모서리와 코드 배경 외의 다른 사선이 남으면 모두 보류한다. 모두 통과하면 각 하위 후보 위치는 상위 표에 빈 위치 근거로 추가하고 상위 칸에서 원문을 한 번 읽는다. 확인한 배경의 둥근 모서리는 그림이나 미판독 사유로 다시 세지 않는다. 폭이 다른 줄의 뒤쪽 단어는 각 하위 칸에 실제로 들어간 경우에만 대응을 확인한다. 같은 행의 일반 글자만 있는 칸이나 점 하나가 두 코드 배경을 잇는 경우에는 연결 문구의 원문도 검사한다.
- SPDM의 여백 번호 판독 형식에서 높은 지수를 가졌고 별도 하위 후보까지 검출된 표는 WT 아래첨자나 이전에 흡수한 격자가 없는지 확인한다. 2~3칸의 하위 후보만 있고 [../400-_timing_boxes/design.md](../400-_timing_boxes/design.md)에서 원래 상위 외곽·칸, 높은 지수의 외곽과 원문, 각 후보 외곽, 쪽의 문자와 선를 대조해 허용한 때에만 같은 검사를 진행한다. 해당 표의 열 좌표가 바뀌면 보류한다.
- SPDM의 여백 번호 판독 형식에서 하위 후보와 겹친 원래 3열 표에 첨자 처리가 없고 임시 열 보정이 불필요하면 [../407-_transcript_grid/design.md](../407-_transcript_grid/design.md)에 상위 외곽과 칸, 하위 후보 영역, 모든 선과 문자를 전달한다. 원래 26~40칸인 요청 순서 표에서 첫 두 열과 실제 가로선이 일치하는 위치에 끝 열의 임시 칸을 사용한다. 하위 후보는 임시 칸으로도 같은 검사에 모두 통과해야 한다. 임시 칸의 양끝 배경은 그 뒤에만 나머지 모서리 및 셀 배경에 추가하며 원래 후보의 위치와 글자를 유지한다. 변경할 수 없으면 기존 격자와 검사를 유지한다.

   배경의 native 문자가 속한 원래 Line들은 모두 rotation=0, caption=false이고 제목·기존 제외 문자를 포함하지 않으며 동일한 확정 섹션의 시작 위치 이상·다음 섹션 시작 위치 미만에 있어야 한다. 섹션 제목을 가로지르거나 미배치 제목 단서의 미확정 구간에 해당하는 줄은 제외한다. 섹션 앞 보조 본문과 미확정 섹션은 이 배경 예외에 포함하지 않는다. 이는 이미 구성한 섹션·미배치 단서로 판단하며, 뒤의 영역·본문 소속 계산을 앞당기거나 아직 없는 ownership 값을 참조하지 않는다. 이 줄에서 시작해 같은 조건의 줄 중 세로 겹침이 작은 줄 높이의 50% 이상이고 가로 간격이 max(12,3×작은 size) 이하인 줄을 연결한다. 연결된 행에 배경 밖 비공백 문자가 있어야 하며, 그 문자와 배경의 가로 거리는 해당 문자 size의 3배 이하다. 배경만 있는 단독 라벨, 다른 방향·소속·캡션, 다중 줄·연결된 큰 도형·표·이미지는 이 예외에 포함하지 않는다. 인정한 배경 성분의 선만 그림 후보에서 제외하고 문자는 소비하지 않는다. 원문 선·문자 좌표는 그대로 둔다.
   합친 도형 군은 이미지가 없고 표 후보·이미지·섹션 제목 bbox와 양의 면적으로 겹치지 않을 때만 다음 본문 장식을 검사한다. 원래 선과 글자 좌표는 바꾸지 않는다.
   - 표 후보 추출에 실패하면 본문 장식 판정을 보류한다. 캡션 블록 bbox와 도형 군 bbox의 가로 겹침이 작은 폭의 50% 이상이고 세로 간격(두 top의 최댓값에서 두 bottom의 최솟값을 뺀 값)이 -3부터 블록 최대 size의 1.5배까지이면 연결 가능성이 있다. 이 경우 아래에서 단독 본문 인용과 실제 표제 앞 인용으로 확인한 예외를 제외하고 그림 참조의 변경 표시·독립 밑줄·한 줄 주석·설명문 내부 밑줄을 보류한다. 다른 장애물과 문자의 위치에 따른 실제 연결 결정은 6단계에 맡긴다.
   - [../86-_band_pairs/design.md](../86-_band_pairs/design.md)에서 확인한 쪽 경계 문단의 아래쪽 배경 범위를 따로 모은다. 앞의 확정 절이 없거나 두 범위 사이 또는 안에 절 제목이 있으면 양쪽을 함께 제외한다. 위치를 찾지 못한 제목에 쪽 번호가 없거나 앞의 확정 절보다 뒤쪽부터 두 번째 배경 쪽까지에 있으면 양쪽을 보류한다. 나머지에 대해 [../59-_footer_rules/design.md](../59-_footer_rules/design.md)에서 네 변과 그 아래의 인쇄 쪽 번호 및 반복을 확인한 원문 영역과 대조한다. 전체에서 같은 위치의 반복이 없으면 홀수 쪽과 짝수 쪽에서 높이만 조금 달리해 각각 반복하는 구분선도 확인한다. 앞쪽 배경 아래에 별도 선들이 있다면 그 네 변을 실제 반복 꼬리말로 확인한 쪽에서만 양쪽을 채택한다. 표·그림·절 제목 또는 분리된 선의 간섭이 없고 캡션과 연결될 거리가 아닌 독립된 도형 군으로 한정한다. 쪽과 외곽이 정확히 같고 원래 네 획을 갖는 경우만 꼬리말로 본다.
   - 예외로 도형 군에 윗변만 빠진 세 획이 남은 경우가 있다. 구분선의 폭이 표 후보의 수평 범위에서 양쪽 3포인트 허용차 안에 들어가고, 표는 구분선 위에서 떨어져 끝나며 표 아래쪽에서 3포인트 내려간 위치가 구분선 윗변 이상 아랫변 미만이면 윗변이 표 판정에서 이미 빠졌음을 인정한다. 이때도 원문 네 변의 확인이 필요하다.
   - tcg_siis와 tcg_opal에서는 [../280-_siis_bands/design.md](../280-_siis_bands/design.md)에 전체 배치와 문서 판본, 전체 쪽 수의 60%를 올림한 값과 3 중 큰 반복 하한, 표 추출 실패 쪽과 Opal 여부를 준다. 위아래 띠가 함께 확인된 쪽에서 별도 이미지가 없고 획이 남은 독립 도형 군을 대조한다. 표·다른 영역·그림·절 제목 또는 분리된 선의 간섭 및 가까운 캡션이 없고 물리 쪽·외곽·획 수가 같은 군만 해당 여백으로 제외한다. 원래 글자는 그대로 두고 띠 외곽은 빈 evidence로 header 또는 footer에 남긴다. 반복 구분선과 같이 주변 문단 처리의 장애물로 유지하되 다른 쪽 연결의 하단 구분선으로 쓰지 않는다.
   - spdm에서 여백 번호 검사가 켜져 있으면 [../289-_heading_rules/design.md](../289-_heading_rules/design.md)에 전체 쪽과 범위를 반영한 절, 표 추출 실패 번호들을 넘긴다. 절 제목의 세 출처와 원문 여백 및 네 변이 확인되며 반복된 구분선 중 물리 쪽과 외곽이 정확히 맞는 네 획을 대조한다. 이미지가 없고 표·다른 영역·그림·절 제목·분리된 선의 간섭과 가까운 캡션이 없는 독립 도형 군만 그림에서 뺀다. 문자 없는 evidence로 외곽을 section_heading에 보존한다. 제목 원문은 바꾸지 않고 이 선을 주변 문단의 장애물로 유지한다.
   - 한 줄 제목의 가로선이 세 쪽 이상에서 확인된 경우 위에서 두 줄로 복원한 제목 중 목표 범위에 남은 확정 절의 구분선도 후보에 포함한다. 같은 도형 독립성 조건과 원문 보존 절차를 적용한다.
   - 확인한 구분선은 이 쪽의 Excluded에 사유 footer와 원래 영역을 기록한다. 조각은 글자와 문자 ID가 없고 방향 미상인 evidence다. 별도 그림과 영역 요청은 만들지 않는다. 다만 이후 본문 배치와 같은 쪽 문단 연결의 장애물에는 해당 외곽을 계속 사용한다. 일반 반복 장식의 쪽 경계 예외는 남은 그림에 그대로 적용한다.
   - 표 후보 판독 실패가 없고 이미지 없이 선 네 개로 이룬 높이 1포인트 이하의 도형 군이 정확히 한 정상 표의 아래에 닿을 때, [../115-_table_baseline/design.md](../115-_table_baseline/design.md)에서 마지막 칸의 아래 획과 도형 군의 관계를 확인한다. 비공백 본문 문자·이미지·따로 떨어진 획이 닿지 않아야 한다. 일치하면 그 도형 군의 범위를 표의 문자 없는 evidence로 보존하며 충돌한 그림으로 만들지 않는다. 원래 격자와 표의 위치 및 꼬리말은 바꾸지 않는다.
   - 선 연결 성분의 실제 bbox가 한 축에서 길이 0이면 독립 도형 군은 만들지 않되, 그 성분의 원래 선을 보관한다. 이 선 중 하나라도 군 bbox의 열린 내부를 지나면 본문 장식으로 단정하지 않고 기존 그림 후보를 유지한다. 표 안이나 이미 구분한 작은 본문 배경에 속해 처음부터 도형 군 검사에서 뺀 선은 이 판정에 사용하지 않는다.
   - 캡션과 연결될 가능성이 없고 여덟 획인 독립 도형은 [../251-_revision_marks/design.md](../251-_revision_marks/design.md)에 해당 획과 원래 줄 및 제외 문자 ID를 전달한다. 밑줄과 취소선으로 확인해도 어느 한쪽의 문자 중심이 다른 도형 군이나 표의 범위에 경계를 포함해 들어가면 전체를 보류한다. 두 선을 단독 그림에서 제외할 때는 각각 담당한 글자를 포함하는 본문에 원래의 밑줄과 취소선 외곽을 그 순서대로 빈 evidence 조각으로 남긴다. 아래의 한 줄 밑줄과 같은 방식으로 목록 연결에서 해당 표시의 짧은 수직선을 구별한다. 두 표기의 원문과 위치, 표시 문자열과 매핑은 모두 유지하며 어느 한쪽도 삭제하거나 교정하지 않는다.
   - NVMe Base에서 모든 절이 대상이고 표 추출이 정상일 때, 위의 독립 도형과 같은 간섭·캡션 보류 조건을 만족하며 남은 네 획과 여덟 획의 도형을 모은다. 원래 위치순으로 인접한 두 줄에 [../321-_broken_reference/design.md](../321-_broken_reference/design.md)를 적용한다. 넘긴 줄들과 함께 쪽 너비·제외 문자 ID를 사용한다. 참조 후보 원문과 원래 획 순서는 [../320-_reference_marks/design.md](../320-_reference_marks/design.md)에 준다. 두 줄의 세 표시가 모두 확인되면 [../322-_change_blocks/design.md](../322-_change_blocks/design.md)에 그 표시들과 수집한 독립 도형·구성 획을 준다.
   - 단, 근접한 후보가 번호가 있는 한 줄 하나뿐이고 Figure와 한 칸, 양의 ASCII 십진수 1~5자리, 닫는 괄호·마침표와 선택적 공백으로 끝나면 직전 줄을 확인한다. [../41-_inline_reference/design.md](../41-_inline_reference/design.md)에서 본문 인용으로 확인한 직전 줄이 위 두 줄의 둘째 줄과 같아야 한다. 이 경우에만 해당 참조의 변경 표시를 수집할 수 있다.
   - 전체 도형 두 개가 정확히 맞고 해당 글자 중심이 다른 표나 도형에 들어가지 않을 때만 원래 도형을 그림에서 뺀다. 표시 세 구간마다 각 글자가 있는 본문에 원래 외곽을 별도 evidence 조각으로 남긴다. 목록의 연결과 여백 막대 검사는 동일하게 유지하고 실제 두 표기와 줄 끝 공백을 보존한다. 세 구간의 획은 아래 설명하는 본문 참조를 막는 일반 선과 구분한다.
   - 같은 NVMe Base 조건에서 16획 또는 24획을 함께 가진 독립 도형이 있으면 한 줄과 연속한 두 줄에 [../331-_linked_changes/design.md](../331-_linked_changes/design.md)를 적용한다. 제외한 원문과 전체 쪽을 주어 얻은 각 후보를 [../322-_change_blocks/design.md](../322-_change_blocks/design.md)로 대조한다. 한 줄이면 16·24획 도형 하나, 두 줄이면 16획과 캡션에서 떨어진 네 획의 도형 하나씩으로만 구성되어야 한다. 표시의 문자 중심과 다른 도형·표가 겹치거나 이미 사용한 외곽이나 문자가 있으면 보류한다.
   - 가까운 후보가 없으면 모든 표시를 본문 근거로 함께 돌린다. 번호 그림 한 블록만 가까우면 [../332-_series_title/design.md](../332-_series_title/design.md)에 표시·전체 구성 획·쪽의 원래 줄·표제 및 제외 ID를 준다. 참인 후보도 아래에서 실제 번호 표제가 다른 요소에 연결된 뒤 모든 구성 도형·본문 줄·제목의 소속이 일치해야 한꺼번에 적용한다. 남은 다른 그림과 원문 반복 인용은 바꾸지 않는다.
   - 변경 표시 쌍을 확인한 참조 문자 ID와 원래 도형 군의 위치를 따로 모은다. 처음부터 그림으로 분류한 후보 중 캡션에서 떨어지고 간섭 없는 폭 1pt 미만의 네 획 세로 막대를 남겨 둔다. 해당 쪽의 모든 도형을 읽은 뒤 막대마다 [../262-_revision_bar/design.md](../262-_revision_bar/design.md)에 해당 쪽과 획, 확인한 참조 ID, 다른 모든 영역과 쪽의 절 제목 외곽을 보낸다. 다른 영역과의 병합 전이므로 이미 분리한 원래 참조 표시가 후보 순서에 영향을 주지 않는다.
   - 확인한 막대만 그림에서 빼고 막대에 대응하는 원문 글자를 포함한 각 본문에 빈 evidence 조각으로 외곽을 한 번씩 더한다. 막대 자체를 줄 밑선이나 본문 배경·분리선으로 사용하지 않는다. 막대를 제외해 새로 이웃한 목록과 이전 문단은 위의 변경 표시를 뺀 경우와 동일한 도입 문구와 간격으로 검사한다. 원문 위치와 두 참조는 그대로 둔다.
   - 독립된 높이 1 이하(오차 1e-9포인트 허용) 도형은 전체 선과 그 쪽의 원래 Line·제외 문자 ID를 [../03-_text_underline/design.md](../03-_text_underline/design.md)에 전달한다. 성공해도 밑줄에 대응하는 문자 중심이 하나라도 다른 그림 군이나 표 영역에 속하면 판정을 보류한다. 경계는 포함한다. 나머지는 별도 그림을 만들지 않고 문자와 밑줄 위치를 연결한다. 전면부의 보조 문단에도 적용한다. 줄 끝의 웹 주소 밑줄도 같은 단계에서 확인한다. 주소의 원문 문자를 가진 내용에 해당 사각형 근거를 남기며 표·그림 영역의 문자는 사용하지 않는다. SIIS이며 표 후보 추출에 실패하지 않은 쪽에서는 원래 줄·전체 절과 직접 범위·제외 ID로 [../502-_siis_references/design.md](../502-_siis_references/design.md)의 문헌 목록을 한 번 구해 이 호출에만 전달한다. 설명 배경의 내부 선에는 전달하지 않는다. 근처에 표제 후보가 있는 주소는 원칙적으로 보류한다. 단, 후보가 번호 없는 한 줄 하나이고 원래 주소와 별도 띠를 [../505-_siis_before_comment/design.md](../505-_siis_before_comment/design.md)에서 확인한 경우 그 밑줄만 다른 도형·문자 간섭 확인 후 문헌에 연결한다. 표제나 설명 띠 자체를 확정하지 않는다.
   - 폭이 페이지의 50% 이상인 배경은 원래 비공백 문자 중심이 하나라도 들어 있는 Line을 모은다. 모든 줄이 rotation=0, caption=false이고 모든 비공백 문자 중심이 군 bbox 안에 있으며 해당 문자가 제목·기존 제외 문자에 속하지 않아야 한다.
   - 캡션이 가깝지 않고 쪽 경계 문단에 해당하면 줄 개수의 네 배인 원문 선 수, 줄 ID 전체와 순서, 전체 배경 좌표 차이 0.001포인트 이내를 확인한다. 해당 문자는 본문으로 남기고 외곽을 위치 근거로 둔다. 아래쪽 문단은 첫 줄 앞에서, 위쪽 문단은 마지막 줄 뒤에서 연결을 막으며 실제 복원한 줄 ID 순서를 기록한다. 이 범위에는 별도 그림을 만들지 않는다. 복원한 줄에 한해 중앙 정렬 수식 후보에서 제외하므로 본문의 필드 대입식으로 문단이 끊기지 않는다.
   - 이 중 캡션이 가깝지 않고 원문 줄이 있으면 [../75-_framed_formula/design.md](../75-_framed_formula/design.md)에서 둥근 배경의 전체 함수 호출을 먼저 확인한다. 판정되면 해당 줄에 같은 배경을 기록한다. 글자는 본문에, 배경 범위는 글자가 없는 위치 근거에 두고 별도 그림 자산을 요청하지 않는다. 첫 줄 앞과 마지막 줄 뒤에 본문 연결을 막는다. 여백 번호를 검출한 쪽은 기존 식 검사를 통과하지 않아도 [../218-_signature_formula/design.md](../218-_signature_formula/design.md)에 같은 외곽·원문 줄과 선 및 제외 ID를 전달한다. 높은 코드 배경의 서명 메시지 연결, 생성과 검증식을 확인한 경우에도 같은 방식으로 수식과 위치 근거를 보존한다. SPDM에서 두 기존 경로를 통과하지 못한 여백 번호 있는 쪽은 [../514-_spdm_printed_box/design.md](../514-_spdm_printed_box/design.md)에서 같은 쪽과 영역의 원문·글자·획을 확인한다. 한두 줄의 독립 수식이 확인되면 같은 위치 근거와 본문 경계, 수식 분류 검토를 적용한다. 기존 경로의 판정과 다른 규격은 바꾸지 않는다.
   - 설명 본문은 세 줄 이상이며 첫 줄과 끝 줄의 공백을 정리하고 대소문자를 무시한 값이 각각 `Begin Informative Content`, `End Informative Content`여야 한다. 네 변 모두에서 안쪽으로 0.001포인트보다 더 떨어진 선이 있으면 그 선 전체를 한 번만 같은 밑줄 판정에 전달한다. 성공할 때에만 그 선들을 다음 배경 검사에서 빼고, 배경까지 인정한 뒤에만 밑줄 위치를 연결한다. 나머지 내부 도형과 여러 밑줄이 섞인 경우는 기존 후보로 유지한다.
   - 한 줄 주석은 선 네 개와 원래 줄 하나로 이뤄져야 한다. 양끝 공백을 제거한 줄이 정규식 `\*[A-Z]{1,4}[0-9]{1,3}\s*=\s*\S+(?:\s+\S+){3,}` 전체와 일치해야 한다. 왼쪽 여백이 0~3포인트이고 줄 너비가 배경 너비의 절반 이상이며 배경 높이가 줄 size의 0.9~1.5배여야 한다. 등호가 포함된 줄의 페이지 좌우 여백 차이가 12포인트 이하면 수식 후보이므로 보류한다. 이 표식은 배경 판정에만 쓰며 별도의 각주나 표 연결을 강제하지 않는다.
   - 설명 본문과 한 줄 주석의 배경에는 h/v만 허용한다. 모든 h선 양끝은 군 bbox 좌우에서 0.001포인트 이내, 모든 v선은 좌우 외곽 변에서 0.001포인트 이내여야 한다. 위·아래 h선이 존재하고 양쪽 v선 구간의 합집합이 세로 전체를 0.001포인트 초과의 틈 없이 덮어야 한다. 내부 전체 폭 수평 띠 경계는 허용한다. 그 밖의 내부 세로선·대각선·연결 도식은 허용하지 않는다.
   - 캡션 연결 가능성이 있는 설명 배경은 명시적인 시작·끝 표식에 더해 줄별로 이어 붙인 직사각형 띠가 확인될 때만 본문으로 유지한다. 전폭 수평선의 y를 소수점 세 자리로 반올림한 서로 다른 경계를 오름차순으로 놓는다. 경계가 네 개 이상이고 모든 내부 경계에 수평선이 두 개 이상 있어야 한다. 이웃한 두 경계마다 각 외곽 x에 해당 구간 하나를 잇는 수직선이 0.001포인트 이내로 있어야 한다. 모든 구간에 원래 줄의 세로 중심이 하나 이상 들어 있어야 하며 위쪽 포함·아래쪽 제외로 비교한다. 단일 외곽 상자, 중간 수평선만 긋거나 중간 띠가 비어 있는 도형은 보류한다.
   - 인정된 배경만 그림 후보에서 제외하고 표식·본문 문자는 기존 텍스트 처리로 전달한다. 관련 문자 ID를 하나라도 포함한 각 텍스트 요소에는 해당 배경과 밑줄 bbox를 그 순서로 각각 빈 evidence Fragment로 남긴다. 근거에 문자를 중복 기록하지 않는다. 소속·미확정 상태는 기존 절차로 정한다.
6. 캡션 블록과 표·그림 후보를 함께 대조한다. 위 외곽 프레임을 가진 표는 거리·가로 겹침·사이 장애물 판정에 프레임 bbox를 사용하고, 내부의 다른 캡션 장애물 판정은 원래 격자 bbox를 사용한다. 프레임 안 격자 밖의 번호 없는 표기 줄은 캡션을 막지 않지만 원문 본문으로 남긴다. 같은 페이지에서 가로 겹침≥작은 폭의50%, 세로 간격≤1.5×블록의 최대size여야 한다. 두 bbox는 기본적으로 세로로 겹치지 않아야 하지만, 겹침이3포인트 이하이고 캡션의 모든 native 비공백 문자 중심이 영역 top보다 위 또는 bottom보다 아래에 있으면 획·글자 bbox 경계 차이로 허용한다. 영역 내부/경계의 문자 중심이나3포인트 초과 겹침에는 적용하지 않는다. 허용한 겹침의 연결 거리값은0으로 두어 실제 접촉 후보와 동률이면 기존 모호성 처리를 적용한다. 두 영역 사이의 가로 공통 구간에 다른 줄·제목·캡션 블록이 있거나 후보 안에 제목·다른 캡션 블록이 있으면 연결하지 않는다. 캡션마다 가장 짧은 간격의 후보가 정확히 하나일 때만 연결을 제안한다. 동률 또는 한 후보에 여러 캡션의 제안이 모이면 관련 연결을 모두 보류하고 CAPTION_AMBIGUOUS·uncertain=true를 남긴다. 배열 순서로 승자를 고르지 않는다.
   - 위에서 캡슐 또는 NSID 유형 도해를 묶을 때 사용한 캡션 줄 번호와 일치할 때만 허용 간격을 글자 크기의 3배로 늘린다. 가로 겹침·장애물·다른 캡션과의 경쟁 조건은 같다.
   - 복사 도해에서 별도로 기억한 원본·목적 범위 그림의 표제 줄 ID가 이번 캡션의 줄 ID 중 하나일 때만 거리 상한을 해당 제목의 최대 글자 크기 네 배로 둔다. 가로 겹침과 다른 후보·원문 사이의 방해 및 연결의 유일성 조건은 그대로다.
   - 표 추출에 실패하지 않고 여백 번호와 무번호 캡션이 켜진 SPDM에서, 외부 프레임이 없는 확정된 네 열 표와 한 줄의 무번호 표제가 1.5배 초과 1.65배 이내에 있으면 [../296-_code_caption/design.md](../296-_code_caption/design.md)에 해당 쪽·범위를 반영한 절·표제 줄과 표 외곽을 전달한다. 앞쪽 표 추출이 실패하지 않고 해당 쪽에 범위 제외 절이 없으면 이전 쪽도 함께 준다. 같은 쪽의 표제 위에 범위에서 제외한 절이 있으면 호출하지 않는다. 참일 때에만 1.65배와 1e-9pt를 더한 간격까지 허용한다. 다른 표제 후보와의 경쟁, 장애물과 겹침 및 원래의 불확실성 판단은 바꾸지 않는다.
   - 같은 자격을 가진 네 열 메시지 형식 표라면 표 격자의 외곽들을 [../303-_format_caption/design.md](../303-_format_caption/design.md)에 쪽·표제 줄·표 외곽과 함께 준다. 첫 세 행의 인쇄 근거가 일치할 때만 같은 상한을 적용한다. 원래 인쇄된 머리 순서, 제목 및 셀 원문은 변경하지 않는다.
   - 같은 간격·여백 번호·추출 성공·확정 외곽 조건을 갖춘 2~5열의 구조·속성 표이면 [../305-_wide_table/design.md](../305-_wide_table/design.md)에 쪽과 제목, 표 외곽과 격자 칸을 주어 확인한다. [../301-_spdm_columns/design.md](../301-_spdm_columns/design.md)에서 같은 자료와 행 수 2로 머리와 자료 첫 행의 원문을 얻고 [../304-_attribute_title/design.md](../304-_attribute_title/design.md)에 제목과 원문 두 행을 준다. 첫 행과 표제가 서로 지지할 때만 위와 같은 상한을 허용한다.
   - 같은 쪽에서 같은 간격·여백 번호·추출 성공·범위·확정 외곽 조건을 갖춘 2~5열의 번호 표는 무번호 캡션 허용 여부와 무관하게 확인한다. 한 줄짜리 Table과 ASCII 한 칸, 0으로 시작하지 않는 십진수 1~4자리, 한 칸·긴 줄표·한 칸, 비공백으로 시작하는 이름이 있어야 한다. 같은 쪽의 같은 번호 표 후보가 하나이고 번호가 캡션 판독과 같아야 한다. [../305-_wide_table/design.md](../305-_wide_table/design.md)에 쪽·제목·외곽·격자 칸을 전달해 확인하고 [../301-_spdm_columns/design.md](../301-_spdm_columns/design.md)에 같은 자료와 행 수 1을 주어 첫 행 전체가 제목 직후에 연속한 원문인지 대조한다. 두 검사를 통과해야 1.65배까지 허용하고 간섭과 복수 후보는 기존 방식으로 판단한다. 표제와 머리글 모두 실제 인쇄 문구를 유지한다.
   - 위와 같은 조건에서 네 열 기능 요청·응답이면 [../312-_capability_caption/design.md](../312-_capability_caption/design.md)에 쪽·제목·외곽·칸과 후속 쪽을 준다. 8칸인 Successful CAPABILITIES response message format에 한해 바로 다음 쪽에 표 추출 실패와 범위에서 제외한 절 시작이 없으면 그 쪽을 제공한다. 나머지는 None이다. 머리·버전 행·해당 요청 또는 응답 코드와 표 번호 참조까지 확인했을 때만 같은 상한을 허용한다. 쪽 경계의 연속 판정은 별도로 유지한다.
   - 적격 영역을 모두 정한 뒤 연결 제안을 모으기 전, 표 후보 추출에 성공한 쪽에서 적격 영역 없는 번호 캡션을 대조한다. 한두 줄짜리 후보 첫 줄 바로 앞에 원래 줄이 있고 그 줄이 제외 문자를 포함하지 않으면 [../41-_inline_reference/design.md](../41-_inline_reference/design.md)에 앞줄과 첫 줄, 쪽 너비를 전달한다. 참이 아니면 유지한다.
   - 두 줄 후보라면 첫 줄은 Figure 또는 Table 뒤에 한 칸, 0으로 시작하지 않는 ASCII 십진수 1~5자리, 선택적 공백들 및 마침표 뒤 선택적 공백만 있다. 둘째 줄은 굵고 a. 뒤 한 칸 이상과 ASCII 대문자로 시작하며 첫 줄보다 8~36포인트 들여쓰고 위쪽은 첫 줄 아래보다 첫 줄 크기의 0.65~1배만큼 아래다. 두 줄에 걸친 원문 번호가 이어져야 한다. 둘째 줄 아래로 같은 굵기·수평 0도이며 b. 뒤 한 칸 이상과 ASCII 대문자로 시작하고 제외 문자가 없는 줄이 있어야 한다. 왼쪽 차이는 3포인트 이내, 크기 차이는 0.5포인트 이내다.
   - 앞서 두 줄에 걸친 인용 문자와 직접 대조한 변경 표시의 획을 제외하고 두 줄의 전체 가로 범위 안에 세로선이 앞줄 위부터 첫 줄 아래까지와 양의 길이로 겹치거나 그 가로 범위와 겹치는 수평선이 앞줄 아래부터 첫 줄 위까지 사이에 있으면 보류한다. 제외 문자가 없는 다른 비공백 줄이 이 세로 범위와 양의 길이로 겹쳐도 보류한다. 모두 통과한 후보만 목록에서 빼고 해당 블록의 각 원래 줄의 캡션 표시만 지운다. 본문·순번·문자 매핑은 기존 규칙으로 구성한다.
   - 본문 참조를 정리한 다음 원래 셀과 선 후보가 충돌한 1×1 미독 임시 표를 모은다. 표 추출이 성공했고, 남은 격자·상위·하위·래스터 이미지가 없으며 원래 후보에 셀과 선이 각각 있어야 한다. 위쪽 번호 있는 Figure 캡션과의 간격은 0 초과 캡션 높이의 네 배 이하이고 가로 겹침이 둘 중 짧은 쪽 폭의 절반 이상이어야 한다. 공백을 정리한 전체 표제가 `Figure `와 ASCII 십진수와 `: HCTM Example`으로 이루어지면 실제 위 여백을 고려해 후보를 찾는 간격에만 1.5포인트를 더한다. 복원 영역에는 원래의 네 배 제한을 다시 적용한다. 표제 또는 영역에 다른 적격 상대가 있으면 제외한다. 선만 있는 단일 벡터 후보도 미확정 그림이면 같은 조건을 적용하되 셀은 요구하지 않으며 공백을 정리한 제목 전체가 `Figure `와 ASCII 십진수 및 `: Queue Pair Example, 1:1 Mapping` 또는 `: Queue Pair Example, n:1 Mapping`인 경우, 또는 NVMe Base에서 단일 후보가 76획이고 같은 번호 형식 뒤에 `: HCTM Example`이 있거나 단일 후보가 133획이고 같은 번호 형식 뒤에 `: Round Robin Arbitration`이 있거나 단일 후보가 43획이고 같은 번호 형식 뒤에 `: NVM Subsystem with One Administrative Controller`가 있는 경우와 아래의 NVMe-MI 고정 길이 메시지로 한정한다. 이때 남은 표 충돌 후보에는 포함하지 않는다.
   - NVMe-MI 전체 범위이며 주석을 따로 떼지 않은 쪽에서 셀과 이미지가 없는 단독 117획 또는 125획의 미확정 그림을 확인한다. 번호가 한 번만 인쇄되고 [../436-_aligned_title/design.md](../436-_aligned_title/design.md)로 확인한 한 줄 표제 아래 원래 후보와 영역의 경계가 같으면 [../../13-mi_figures/20-fixed_message/design.md](../../13-mi_figures/20-fixed_message/design.md)에 외곽·원문 표제·쪽의 문자와 획을 보낸다. [../14-_source_sequence/design.md](../14-_source_sequence/design.md)로 표제와 눈금·도해·바이트 위치까지 문자 번호의 연속성을 확인하고 [../135-_command_axis/design.md](../135-_command_axis/design.md)로 상단 눈금의 배치를 확인한다. [../139-_drawing_extent/design.md](../139-_drawing_extent/design.md)로 좌우 위아래 1.5포인트씩 여유를 주어 모든 표기를 담고 다음의 장애물·여백 검사에 통과해야 한다. 넓어진 좌우 너비에서 표제 아랫변부터 그림 윗변 사이의 경계까지 다른 획이 있으면 보류한다. 표제 아래부터 도해 끝까지 쪽에서 따로 둔 제외 조각·여백 번호와 다른 내용이 겹치거나 대응이 유일하지 않아도 보류한다. 원래 후보의 획과 종류 확인, 넓어진 영역 전체의 문자 근거를 유지한다.
   - 열 관리 표제가 있는 NVMe Base에서 8셀 후보와 38획 후보가 겹친 미판독 표의 왼쪽에 축이 맞닿은 도형을 찾는다. 도형 하나가 표와 위아래 좌표를 공유하고 원래 선 후보 하나만 가지며, 이미지·셀·상하위 영역·다른 캡션과의 적격 연결이 없어야 한다. [../368-_thermal_scale/design.md](../368-_thermal_scale/design.md)에 왼쪽 도형과 오른쪽 격자의 외곽, 왼쪽 원문 선을 전달한다. 일치하면 두 영역을 함께 담은 외곽으로 열 관리 그림을 확인하고 상대 도형만 장애물에서 제외한다. 한 그림과 표제 및 눈금이 일대일로 대응할 때만 두 후보의 외곽과 원문 근거를 함께 남기고 눈금만 별도 출력하지 않는다.
   - 예외로 SIIS의 1×1 미판독 표에 셀 후보 외에 그림 ID를 가진 후보가 하나뿐이고 이 후보가 48획을 가지며 다른 선 후보가 없으면 같은 위쪽 그림 표제 조건 아래 [../364-_nsid_scope/design.md](../364-_nsid_scope/design.md)를 적용한다. 현재 쪽과 영역, 표제, 제외 뒤 쪽 글자, 해당 그림 후보의 ID 목록, 오름차순 셀 수를 전달한다. 참일 때만 기존 외곽을 도해로 사용한다. 이 경우에는 겹치는 일곱 이미지만 장애물에서 빼고 다른 모든 캡션과 영역을 유지한다. 이미지가 있는 후보를 다른 도해나 남은 표 충돌 처리로 넘기지 않는다.
   - 고정 메시지로 영역을 구한 경우에는 다른 도해의 영역 판정을 생략한다. 그 밖의 경우 [../137-_command_diagram/design.md](../137-_command_diagram/design.md)에 원래 영역, 표제, 쪽의 제외 후 원문 문자와 모든 선을 전달한다. 영역을 얻지 못하면 같은 입력으로 [../142-_device_diagram/design.md](../142-_device_diagram/design.md)에서 계층·장치 구성도를 확인한다. 이 조건도 일치하지 않으면 [../145-_port_diagram/design.md](../145-_port_diagram/design.md)에서 같은 입력으로 포트와 컨트롤러의 대응을 확인한다. 여전히 보류되면 같은 입력으로 [../161-_framed_ports/design.md](../161-_framed_ports/design.md)에서 겹친 외곽선 안에 포트와 범례가 있는 경우를 확인한다. 일치하지 않으면 [../149-_example_chart/design.md](../149-_example_chart/design.md)에서 같은 입력으로 큐와 온도 예시를 확인한다. 여기서도 불일치하면 같은 입력을 [../169-_placement_diagram/design.md](../169-_placement_diagram/design.md)에 넘겨 데이터 배치도를 확인한다. 영역을 얻으면 [../138-_drawing_space/design.md](../138-_drawing_space/design.md)에 새 영역, 표제 영역, 배치 쪽, 같은 문자와 장애물을 전달한다. 장애물은 대상 외의 모든 영역 및 캡션, 해당 쪽 절 제목과 이미지다.
   - 이들 도해로 판정하지 못한 NVMe Base의 전체 범위에서 표와 선이 겹치고 표제가 한 줄인 경우도 확인한다. 34칸 후보 하나와 원래 외곽이 같은 52획 후보 한 개뿐이면 [../../12-base_figures/05-queue_definition/design.md](../../12-base_figures/05-queue_definition/design.md)에 원래 영역과 표제, 제외 후 원문 문자, 쪽 전체의 선을 보낸다. [../14-_source_sequence/design.md](../14-_source_sequence/design.md)에 반환된 문자를 주어 같은 쪽에서 이어지는지 확인한다. 연속이면 [../139-_drawing_extent/design.md](../139-_drawing_extent/design.md)에 외곽과 그 문자, 원문 문자와 선, 1포인트 여백을 전달한다. 얻은 영역에 위와 같은 표제·장애물 판정을 거친 뒤 기존 표와 선의 근거를 유지한 미확정 그림으로 보존한다.
   - NVMe Base 전체의 같은 조건에서 여덟 칸이 있는 후보가 네 개이고 원래 외곽을 갖는 49획 후보만 더 있거나 133획인 한 그림만 있을 때는 [../../12-base_figures/09-round_robin/design.md](../../12-base_figures/09-round_robin/design.md)에 원래 영역과 표제, 제외 후 원문 문자와 쪽 전체의 선을 보낸다. 반환된 모든 문자가 ID 순서로 이어지면 위와 같이 원래 영역과 문자 범위를 함께 사용한다. 여백은 1.5포인트이며 왼쪽에 떨어진 ASQ와 SQ 이름도 그림에 포함한다.
   - 단일 후보가 43획인 NVMe Base 전체의 그림은 같은 쪽에서 번호가 유일하며 원래 외곽과 같은 한 줄 표제인지 확인한다. [../436-_aligned_title/design.md](../436-_aligned_title/design.md)에 쪽과 해당 줄, 제외 후 문자를 번호별로 보내 원문과 일치할 때만 [../../12-base_figures/18-admin_controller/design.md](../../12-base_figures/18-admin_controller/design.md)에 원래 영역, 표제 줄 원문, 제외 후 원문 문자와 쪽의 모든 선을 준다. 포트를 포함한 현재 쪽 원문이 [../14-_source_sequence/design.md](../14-_source_sequence/design.md)로 이어지면 [../139-_drawing_extent/design.md](../139-_drawing_extent/design.md)에 원래 영역과 해당 글자, 쪽 원문과 선, 1.25포인트의 여백을 전달한다. 아래의 [../146-_drawing_label/design.md](../146-_drawing_label/design.md)로 내부 장치명을 구별하고 표제와의 거리와 주변 간섭을 검사한다.
   - 확인한 그림에 포함된 장치명과 큐의 내부 제목은 [../146-_drawing_label/design.md](../146-_drawing_label/design.md)로 대조한다. 해당 문구에 번호와 적격 상대가 없고 원래 영역에 완전히 포함되며 모든 문자가 제외 후 원문에 남아 있어야 한다. 이 조건을 충족하면 해당 캡션 후보를 장애물에서 제외하고 그림 근거에 남긴다.
   - 모든 일치 쌍을 모은 뒤 각 표제와 영역이 한 번씩만 일치할 때만 그림으로 전환해 새 영역을 적용한다. 해당 캡션의 적격 상대와 제안을 이 한 곳으로 두고 새 간격을 사용한다. 원래 후보와 종류 확인 지적을 유지한다. 나머지 충돌 후보는 7단계 뒤의 재판정에 남긴다.
7. 단일 연결이 성립한 캡션만 요소에 배정한다. 블록의 char_ids를 consumed_caption_ids에 넣고 모든 조각의 role을 caption으로 바꾼다. 캡션은 표 셀·그림 내부 문자 배정보다 먼저 소비한다. 연결이 보류된 줄은 원래 role=content로 남겨 본문에 보존한다. 번호 없는 미연결 후보도 일반 본문이며, 번호 있는 미연결 후보는 CAPTION_UNBOUND 지적을 추가한다.
   - 모든 절을 처리하는 NVMe Base에서 표 추출 성공, 다른 영역·선과 간섭 없음, 근접 캡션 하나가 번호 그림이라는 조건을 만족하면 여덟 획 도형과 원래 줄·근접 캡션 줄·제외 ID를 [../323-_marks_before_title/design.md](../323-_marks_before_title/design.md)에 준다. 확인한 본문 글자 중심이 다른 표나 도형 군에 들어가면 보류한다.
   - 캡션 연결과 절 소속을 정한 후, 그 캡션이 다른 표나 그림 위에 단독으로 연결되고 표시 도형 자체는 별도의 제목도 포함 문자도 없는 독립된 그림 후보일 때만 본문 근거로 넘긴다. 표시와 직전 본문, 캡션 줄과 실제 아래쪽 요소가 같은 확정 절에 있어야 한다. 제목 번호는 변경 표시의 인용 번호와 일치할 필요가 없으며 둘 다 원문 그대로 유지한다. 모호한 후보, 전면 대체 영역, 새 간섭은 보류한다.
   - 확인한 변경 표시는 본문 근거에 한 번씩 포함한다. 남겨 둔 막대 중 해당 문자를 가리키는 것도 앞의 여백 막대 규칙으로 다시 확인한다. 확정한 표시와 막대는 캡션과 중첩 연결을 바꾸지 않고 요소 및 뒤의 문단 장애물에서 뺀다.
   - 표 후보 추출 실패가 없고 적격 영역이 전혀 없는 번호 캡션도 없을 때 선 표본을 살핀다. 번호 있는 Figure 캡션이 단일 연결된 임시 그림 중 부모가 없고 래스터 이미지나 표 후보가 없는 그림만 사용한다. 표는 부모·자식·캡션·외곽 프레임·불확실성이 없는 직접 검출한 한 열 격자여야 한다. 행은 2~6개이며 빈 위치나 병합 행이 없어야 한다.
   - 그림 오른쪽보다 원문 문자 중심이 더 오른쪽이고 중심이 원래 그림의 세로 범위 안에 있으면 따로 모아 build_lines로 줄을 구성한다. [../30-_legend_bounds/design.md](../30-_legend_bounds/design.md)에 그림 사각형과 행 순서의 셀 좌표, 이 줄들을 전달한다. 확장 좌표가 있고 확장한 띠의 문자 중 기존 제외·섹션 제목·연결된 캡션의 문자가 없어야 한다. 다른 표나 그림 영역과 양의 면적으로 겹치면 안 된다.
   - 표본마다 적격 그림이 정확히 하나일 때 해당 그림 오른쪽을 확장하고 선 표본의 원래 좌표를 보존한다. 해당 표 후보를 그림 검토 후보에 추가하고 표를 별도 출력하지 않는다. 표본이 배정된 그림은 다른 표본에 재사용하지 않는다. 종류 확인 지적은 이 판정 뒤의 영역과 두 종류의 원래 후보로 남긴다. 미결 상태와 기존 캡션은 유지한다.
   5단계에서 선 도형과 원래 표 후보가 충돌하여 이미 1×1 미독 임시 표가 된 후보 중 위쪽 캡션으로 그림이 되지 않은 경우에 한해 캡션 배정 뒤 소속·종류 지적·참조용 전면 영역을 구성하기 전에 먼저 Atom 표를, 그 다음 아래 그림 유형을 판정한다. 상위·하위 후보와 이미지가 없고 표 후보 추출 실패가 없으며 직접 추출 문자가 있어야 한다. 영역의 해당 문자로 build_lines를 실행하고 공백만 있는 줄을 뺀다. 아래 그림 유형 중 처음 두 경우에는 단일 캡션과 직접 추출 문자 방향 0°가 모두 필요하다. 그림으로 판정할 때 원래 종류 확인 지적과 후보는 유지한다. 그림 조건에 일치하면 10단계의 종류 미확정 그림으로 전환하여 원문 문자와 영역 자료를 남긴다. 격자가 유효한 표와 캡션만 일치하는 임시 표에는 적용하지 않는다.

   번호 있는 Table 캡션 하나가 연결되고 영역 안의 캡션 외 원문 문자가 모두 0°이면 [../130-_atom_grid/design.md](../130-_atom_grid/design.md)에 영역, 캡션 본문, 쪽 전체의 선과 해당 문자를 전달한다. 칸이 반환되면 원래 후보를 남기고 반환 칸 양끝의 서로 다른 좌표를 정렬해 열과 행의 경계를 얻는다. 각 칸은 시작 변의 행·열, 한 행, 양끝 열 번호 차이만큼의 폭을 갖는다. 누락 칸과 격자·종류 미확정 상태를 해제하고 일반 표로 처리한다. 이때 그림 판정을 건너뛴다. 빈 결과는 기존 미판독 처리를 유지한다.

   - 흐름도는 번호가 없거나 Figure 번호가 있는 캡션에 flow 또는 sequence가 있어야 한다. 비공백 Line이 6개 이상이며 처음 두 줄이 Requester·Responder 순서이고 두 top 차이는 1 이하다. 두 참여자의 가로 중심 사이에 대문자로 시작하는 대문자·숫자·밑줄 두 글자 이상의 메시지가 있어야 한다. 각 참여자 쪽에서 서로 다른 두 메시지 높이 이상에 짧은 사선 두 개가 상하로 맞닿은 화살촉이 있어야 한다. 두 사선 폭은 양수이며 참여자 간격의 10% 이하, 각 높이는 폭의 25~75%다. 양쪽 x끝점과 맞닿은 y의 허용차는 0.1이다. 맞닿은 y는 메시지 높이 안에, 참여자 중심은 화살촉의 x 범위를 두 참여자 간격의 5%씩 확장한 구간에 있어야 한다.
   - 눈금 그림은 번호 있는 Figure의 Example 캡션에서 정수를 대입한 식별자가 아래 행에 두 번 이상 반복되어야 한다. 첫 비공백 Line은 증가하는 1~20자리 정수 네 개 이상과 생략 부호가 있고 아래의 비공백 Line 두 개 이상은 그 식별자와 선택적 생략 부호로만 구성된다. 아래 줄의 top은 첫 줄 bottom 이상이고 줄끼리의 top 차이는 1 이하다. 다른 설명이 섞이면 보류한다.
   - 이 조건으로 확인한 눈금 그림에만 [../125-_scale_frame/design.md](../125-_scale_frame/design.md)를 적용한다. 오른쪽 끝이 쪽 너비 안에 있고 새로 포함할 띠에 다른 영역·원문 문자·이미지가 겹치지 않을 때만 도해 범위를 바꾼다. 실제 획 위치까지 확장한 영역을 도해 근거와 PDF·PNG 저장 요청에 함께 쓰고 최초 표와 그림 후보, 종류 확인 지적은 보존한다.
   - 위에 해당하지 않으면 메시지 흐름을 확인한다. 이 영역에 캡션 제안이 하나도 없거나 이 영역의 단일 연결 캡션에 번호가 없거나 Figure 번호가 있어야 한다. 단일 연결 캡션은 양끝 공백을 뺀 문구가 대소문자 구분 없이 독립 단어 Table로 시작하면 제외한다. 연결 제안이 있지만 해결되지 않았으면 보류한다.
   - [../44-_message_flow/design.md](../44-_message_flow/design.md)에 영역, 공백만 있는 줄을 뺀 전체 줄, 쪽의 모든 선, 원래 셀이 있는 후보 수가 하나인지 여부를 전달한다. 반환이 참이면 회전한 주석도 포함해 미확정 그림으로 남긴다. 단일 캡션은 보존하고 원문에 없는 캡션을 만들지 않는다. 캡션이 없을 때의 지적도 유지한다. 분할 전송 예제는 메시지명이 적힌 줄과 화살촉이 떨어져 있어도 상자 단위로 확인한다. 표의 종류 확인 지적과 회전 생략 부호를 유지한다.
   - 이 경우에 [../45-_flow_bounds/design.md](../45-_flow_bounds/design.md)에 원래 영역과 이 쪽의 줄, 제외 및 캡션으로 소비한 문자 ID의 합집합을 전달한다. 범위가 달라져도 다른 영역과 양의 면적으로 겹치면 원래 좌표를 유지한다. 겹치지 않으면 반환한 좌표로 소속과 ID, 종류 지적과 원문 문자·근거·PDF·PNG 요청을 구성하며 최초 선·셀 후보는 바꾸지 않는다.
8. 종류가 미확정인 표는 해당 bbox의 1×1 unread 셀(text=null,maps=(),header_rows=())로 보존한다. 원래 후보·격자·문자는 evidence에 남기며 하위 표를 중복 생성하지 않는다. 나머지 표는 문자 중심으로 셀에 배정한다. consumed_caption_ids·제목·제외 문자는 먼저 뺀다. 경계는 위쪽·왼쪽 셀, 중복 배정은 더 작은 면적 셀을 택하고 그래도 여러 후보면 unread다. 실제 문자 없음만 empty와 text=""다. 셀별 문자 집합에 build_lines(page,chars)를 새로 호출하고 아래 셀 읽기 계약으로 text·fragments·maps를 만든다. 페이지 전체 Line을 단순 잘라 붙이지 않는다.
   - 본문 줄을 만들기 전에 9열이며 4행 또는 8행 이상인 표에서 1행의 두 번째 열부터 단위 칸 여덟 개, 2행의 전체 폭 한 칸을 확인한다. 0부터 세며, 후보 추출 실패·판독 미확정·귀속 모호·중첩 표가 있으면 이 처리를 건너뛴다. [../119-_column_spaces/design.md](../119-_column_spaces/design.md)에서 확인한 네 끝 공백만 분류 행에서 빼고 각 세로 제목 끝에 돌려놓는다.
   - NVMe Base의 4행 또는 10행 후보에 Figure 번호 표제가 있고 빠진 칸이 없다면 [../412-_reservation_group/design.md](../412-_reservation_group/design.md)에 실제 표제·행과 열 순서대로 모은 격자의 행·열·병합 범위와 각 칸에 배정된 문자를 보낸다. Read 또는 Write일 때만 해당 분류를 시작으로 전달한다. 이 외에는 8행 이상인 경우에 한해 기존 Copy 분류를 검사한다.
9. 정상 중첩 후보가 셀 하나에 완전히 포함되면 별도 table Element와 nested_table_ids로 연결하고 그 문자·영역을 부모 셀 text에서 제외한다. 셀 여러 개에 걸치면 NESTED_TABLE과 uncertain=true를 남기고 자식 요소를 만들지 않는다. 상하위 표는 같은 section_id다. 정상 표에서 첫 행의 비어 있지 않은 모든 셀 문자가 과반 bold이면 그 행과 뒤의 같은 조건을 만족하는 연속 행을 header_rows로 지정하고 TABLE_HEADER_CONFIRM을 남긴다.
   - 이중 테두리와 필드 폭으로 복원한 Atom 표는 마지막 비트 행을 제외한 모든 행을 머리행 후보로 둔다. 일반 표와 같은 머리행 확인 지적을 남긴다.
   - 정상 격자에서 기존 머리행 추정 결과가 비면 비트 위치를 검사한다. 번호 있는 Table 캡션이 있고 부모·자식 표가 없으며 9열이고 3행 이상일 때만 [../28-_bit_header/design.md](../28-_bit_header/design.md)에 모든 셀을 전달한다. 참이면 0행 하나를 머리행으로 둔다. 굵기로 추정한 경우와 같이 TABLE_HEADER_CONFIRM을 남긴다.
   - NVM Command 1.0 전체 범위의 정상 612×792포인트 쪽에서 여백 번호와 표 추출 실패가 없고 첫 행이 굵기 기준을 충족하지 않은 2행 9열 표를 확인한다. 소속이 확정된 일반 절의 불명확하지 않은 단독 표로 부모·자식, 빠진 칸이나 모호한 배정이 없어야 한다. 표제는 양끝 공백을 뺀 Figure, 양의 ASCII 십진 번호와 콜론, AWUPF/NAWUPF Example Initial State of NVM을 한 칸씩 띄운 형태여야 한다. 번호 첫 자리는 0이 아니다. [../523-_nvm_lba_header/design.md](../523-_nvm_lba_header/design.md)에서 두 행 전체의 글꼴·위치·첫 열 공백과 인쇄 순서를 확인한 경우에만 0행을 머리행 후보로 지정한다. 다른 머리행과 동일하게 지적을 남긴다.
   - NVM Command 1.0 전체 범위의 정상 612×792포인트 공지면에서 표 추출 실패·여백 번호·표 후보·이미지·절 시작·번호 있는 표제가 없고 `SPECIFICATION DISCLAIMER`가 단독 한 줄로 한 번 나오는 경우만 확인한다. 높이 1.1포인트 이하 도형 전부에 [../524-_nvm_notice_marks/design.md](../524-_nvm_notice_marks/design.md)를 적용한다. 여섯 표시가 모두 맞고 분리된 획과 닿지 않아야 한다. 다른 도형이 있으면 보류한다. 단, 네 변이 남은 하단 구분선 한 개가 마지막 밑줄에서 아래로 60포인트 이상 떨어져 있는 경우는 허용한다. 구분선은 인쇄 쪽 번호와 함께 확인된 것 또는 공지면의 고정 위치 (70.5, 703.62, 541.56, 705.12)에 0.001포인트 이내로 일치하는 닫힌 사각형이다. 이때만 여섯 도형을 그림 후보에서 빼고 해당 글자를 보존한 요소에 위치 근거를 추가한다. 표제처럼 굵은 줄도 공지 본문에 둔다. 같은 소속이 확정된 앞부분 보조 문단의 단일 단·수평 줄이 원문에서 이어지며 둘 다 왼쪽 72±0.1포인트이고 위아래 간격이 8~16포인트라면 새 문단으로 나눈다. 길이 경계에 10⁻⁹포인트를 더 허용한다.
   - 1.0a~1.3의 2쪽도 위와 같은 정상 쪽과 배경·표·절·범위·제목 검사를 적용한다. 1.3의 3쪽은 `NOTICE: `로 시작하는 별도 공지다. [../../32-nvm_paragraphs/31-front_underlines/design.md](../../32-nvm_paragraphs/31-front_underlines/design.md)에서 밑줄과 원문 전체를 함께 확인한다. 다른 그림 후보나 닿는 별도 획이 없어야 한다. 꼬리선 한 개가 있으면 인쇄 쪽 번호로 확인한 구분선과 영역이 같고 전체 획이 판별 지문과 맞으며 네 변이 모두 원본 획이어야 한다. 위쪽 위치는 703.5~704.8포인트, 마지막 밑줄과 간격은 60포인트 이상이다. 사각형에서 계산한 네 변과 후보 획의 방향과 좌표를 대조할 때만 두 좌표의 마지막 자리 단위 중 큰 값까지 부동소수점 오차를 허용한다. 각 밑줄을 도형에서 빼고 해당 글자가 있는 요소에 근거로 남긴다.
   - 2쪽 공지에서 공백이 아닌 모든 줄을 다단이 없는 보조 문단으로 읽고 원래 순서·소속과 일치하면 [../../32-nvm_paragraphs/32-front_starts/design.md](../../32-nvm_paragraphs/32-front_starts/design.md)로 문단 시작을 지정한다. 1.0b의 인쇄와 소속을 확인한 주소 줄의 3855는 번지이므로 각주 번호로 삼지 않는다. 주소의 위첨자와 아래쪽의 공백은 남긴다.
   - 1.3의 3쪽에서 위 전자우편 밑줄을 확인하면 첫 점 항목에 이어 인쇄된 인용의 끝줄을 대조한다. 실제 넷째~여섯째 줄이 점·문단·점 세 묶음이고 보조 본문의 단일 단·소속과 기호가 맞으면 첫 항목의 두 줄을 함께 둔다. 다음 항목은 별도로 둔다. 직전 공지 제목과 도입의 세 줄은 유지한다.
   - NVM Command 1.0~1.0e 전 범위에서 정상 612×792포인트 쪽이며 여백 번호와 표 추출 실패가 없을 때 그림으로 분리된 오른쪽 끝 세 변을 확인한다. 끝 획 후보에 이미지가 없고 도형에 닿는 다른 분리 획이나 글자·이미지 상자 및 절 제목이 없으며 끝 획에 가까운 캡션은 없고 표 윗변 위로 24포인트 이내에 가로 중심이 표 폭 안에 있는 번호 표제가 하나여야 한다. 양끝 공백을 뺀 표제는 Figure와 양의 ASCII 십진 번호, 콜론 뒤에 `I/O Controller – NVM Log Page Support` 또는 `Feature Identifiers – NVM Command Set`이 한 칸씩 띄어져 온다. 표 윗변이 끝 획의 세로 범위에 있고 오른쪽 경계에서 0초과 1.2포인트 이내 떨어진 위치에 획이 시작된 표로 오른쪽 끝 위치에 맞는 영역이 하나이고, 불명확하지 않은 단일 후보이며 다른 보조 근거가 없을 때만 [../525-_nvm_table_tip/design.md](../525-_nvm_table_tip/design.md)를 호출한다. 두 표제와 두 유형을 차례로 대응시킨다. 1.0a~e는 인쇄 쪽 번호가 전체 쪽 번호와 같고 로그 지원은 Figure 13의 5칸, 기능 식별자는 Figure 79의 21칸인 단일 표 후보를 확인한다. 이때 원본 쪽에서 표와 같은 외곽의 격자도 하나뿐이어야 하며 앞서 표에 포함된 짧은 획까지 포함해 끝에 간섭이 없는지 확인한다. 판과 함께 첫 행의 실제 치수를 대조하며 표제·각주와 머리글은 바꾸지 않는다. 통과한 끝 획은 일단 그림 후보로 계속 처리하고, 표제와 격자 배정이 끝난 뒤 재확인한다. 해당 제목 한 줄이 같은 표에만 연결되고 그 표가 독립된 유일 후보로 격자 손실·충돌·모호성·하위 표·다른 보조 근거가 없어야 한다. 제목과 표 사이에 다른 영역이 없어야 한다. 끝 획은 같은 소속에서 따로 남은 하나의 미상 그림이고 다른 표제·후보·자식·이미지·문자나 흡수 근거가 없어야 한다. 1.0a~e는 표와 표제의 소속이 같은 확정된 대상 절이고 절 번호가 로그 지원 2.2.2 또는 기능 식별자 4.1.3에 해당해야 한다. 모두 맞을 때만 그림을 제외하고 표의 원문 위치 근거로 남긴다. 해당 길이 경계에는 10⁻⁹포인트를 더 허용한다.
   - 머리행 후보를 정한 뒤 표 후보 판독 실패가 없는 쪽에서 중첩 표를 포함한 각 표별로 [../111-_header_cell/design.md](../111-_header_cell/design.md)에 각 머리 칸과 그 칸의 최초 줄들을 전달한다. 위첨자와 본문의 원래 순서가 맞으면 그 결과로 칸을 바꾼다. 행·열과 병합 범위, 머리행 후보와 검토 지적은 유지한다. 쪽이 바뀔 때는 복원한 머리글로 반복 여부를 대조하고 번호를 포함한 모든 반복 머리 조각을 보존한다.
   - 표 후보 판독에 실패한 쪽을 제외하고 [../114-_group_headings/design.md](../114-_group_headings/design.md)에 셀과 열 수, 머리행 후보 수를 전달한다. 첫 행이 열 이름이고 뒤의 전체 폭 행은 각 데이터 구간의 분류명임이 확인되면 0행만 머리행으로 지정한다. 분류명은 그 자리에 보존한다. 쪽이 바뀌어도 같은 기준으로 반복 열 이름을 비교한다.
   - 머리행 후보가 0·1·2행이고 표 후보 판독에 성공한 9열 단독 표이면 [../120-_reservation_header/design.md](../120-_reservation_header/design.md)에서 첫 두 행의 열 이름과 본문의 명령 분류를 확인한다. 시작 분류는 기본 Copy이며, 읽기와 쓰기 표에서 네 공백의 재배정에 성공했을 때만 각각 Read와 Write를 전달한다. 모두 맞으면 0·1행만 머리행에 남기고 2행은 분류명으로 보존한다.
   - 표 후보 판독에 성공한 쪽의 바깥 표에 머리행이 있으면 [../118-_raised_note/design.md](../118-_raised_note/design.md)에 본문 칸과 배정된 원래 줄, 문서의 표기 집합, 머리 칸들을 전달한다. 명칭 뒤의 위첨자 번호가 앞에 온 경우 원래 순서로 표기하고 번호의 위치와 공백을 보존한다.
10. 그림 후보는 영역 자료를 갖는 figure로 만든다. 종류·연결이 미확정이면 uncertain=true로 보존한다. 종류 미확정 영역의 직접 추출 문자는 role=evidence 조각에만 넣고 figure_internal로 제외하지 않는다. 종류가 확정된 그림은 위치만 figure_internal로 기록하며 char_ids=(),raw_text="",role=evidence다. 두 경우 모두 영역 안의 캡션·제목·기존 제외 문자를 뺀 문자 ID를 consumed_region_ids에 넣어 본문으로 다시 내보내지 않는다. 이미지 인식은 하지 않는다. 캡션 없는 그림 후보는 caption=null과 CAPTION_MISSING이다.
   - 7단계에서 범례를 확인한 그림은 확장한 영역으로 요소 ID와 PDF·PNG 요청을 계산한다. 확장한 영역 근거 다음에 선 표본마다 칸 좌표를 빈 evidence 조각으로 남긴다. 글자는 원래 그림의 오른쪽 좌표를 기준으로 문자 중심이 그 이하인 본체와 초과하는 범례로 나눈 뒤 각자 build_lines로 복원한다. 본체와 범례 순서로 원문 조각을 한 번씩 보존한다. 캡션은 별도 매핑한다.
   - 원문 참조용이 아닌 종류 미확정 그림의 근거 줄에 한해 [../20-_frame_identifier_lines/design.md](../20-_frame_identifier_lines/design.md)로 문자 순서를 확인한다. 번호 있는 Figure 캡션이 배정되고 표 추출에 실패하지 않았으며 부모·자식 영역이 모두 없을 때만 적용한다. 그림에 속한 후보에 표의 칸이나 이미지가 있어도 보류한다.
   - 빈 테두리 안에서 같은 고정폭 식별자가 두 줄 이상 원래 위치와 다르게 놓인 경우 전체 문자 번호와 위치가 일치해야 한다. 복원한 줄은 evidence 조각만 대체한다. 캡션 매핑과 지적은 최종 조각에 따라 구성한다. 그림의 종류·불확정 상태·영역·자산 요청·캡션 내용과 본문은 유지한다.
   - TCG Core의 종류 미확정 그림 중 원문 참조와 표제가 없는 독립 도형 한 개이고 표 후보 추출 실패·상하위 도형·셀·이미지·범례가 없는 경우 [../341-_method_lines/design.md](../341-_method_lines/design.md)에 배치 쪽, 영역, 도형의 근거 줄 및 후보 획을 준다. 반환한 줄을 그림 내부의 원문 근거로 사용한다. 호출의 종류, 괄호 수, 미확정 상태와 누락 표제 등은 그대로 두고, 지적의 근거만 바뀐 행에 맞춘다.
11. 6단계에서 적격 영역 후보가 0개인 번호 있는 캡션이 있으면, 그 페이지에 원문 확인용 전체 페이지 figure 하나만 만든다. 동률·다중 제안만으로 보류한 경우에는 추가하지 않는다. caption=null,uncertain=true와 FIGURE_REGION이며 지적에 캡션 후보의 원문 위치를 남긴다. 전체 페이지 자료는 다른 요소와 공존하는 참고 자료로서 문자 소비·figure_internal 제외를 하지 않는다. 여러 미연결 캡션에도 페이지당 하나만 만든다.
12. figure의 자료 ID="region:"+H({doc_id,page,bbox}), 요청 formats=("pdf","png")다. 같은 ID의 요청은 한 번만 만든다. 종류 미확정·연결 충돌·격자 실패의 지적은 해당 {page,bbox}를 대상으로 하고 evidence.fragments에 원문 조각, evidence.candidates에는 아래 코드별 생성표와 공통 근거 정렬 계약의 후보 값을 남긴다. 확정 그림 내부 문자는 지적에도 복사하지 않는다.

### 3. 텍스트 요소

- 무번호 표제를 허용한 SPDM에서 쪽 경계 처리 전에 인접한 두 표를 확인한다. 앞의 요청 표에만 GET_MEASUREMENTS request attributes가 붙고 모호한 연결·추출 실패·다른 참조가 없으면 [../255-_error_label/design.md](../255-_error_label/design.md)로 인쇄 표제를, [../../15-spdm_tables/08-attribute_turn/design.md](../../15-spdm_tables/08-attribute_turn/design.md)으로 두 표의 순서와 여백을 확인한다. 둘 다 맞으면 표제 원문과 매핑을 다음 쪽 속성 표로 옮기고 이 표를 새 표의 시작으로 기록한다.
- 확정한 같은 절의 문단·표에 다른 참조나 다단·목록 충돌이 없으면 [../476-_responder_caption/design.md](../476-_responder_caption/design.md)에 문단·표·줄·쪽·문서 ID를 전달한다. 분리한 설명 ID가 기존 요소와 다를 때만 설명과 표제 있는 표로 바꾸고 첫 줄을 제외한 원문 줄과 새 위치를 연결한다. 두 경우 모두 변경된 표의 머리 검토 근거도 갱신한다.

1. 표에 배정하거나 evidence로 보존한 문자, consumed_caption_ids·consumed_region_ids, 제목·제외 문자를 빼고 남은 Line을 원문 위치순으로 처리한다. 후보 표시만으로 문자를 빼지 않는다. Line 일부만 남으면 남은 문자에 build_lines를 다시 호출한다. 원문 방향·문자열·좌표를 보존한다.
   소비되지 않은 원래 수평 비캡션 줄 중 확정된 section 소속의 비공백 줄마다 [../../05-text/03-inline_neighbors/design.md](../../05-text/03-inline_neighbors/design.md)에 해당 줄과 페이지의 남은 전체 줄을 전달한다. 반환한 줄도 모두 같은 확정 섹션·소속의 원래 수평 비캡션 본문이어야 한다. 결과가 비었거나 그 행의 문자 중 하나라도 이미 본문 배경 또는 다른 식별자 복원 대상이면 추가로 합치지 않는다.

   이웃이 왼쪽·오른쪽 두 조각이면 식별자 위치를 기록하고 세 원본 줄을 하나로 복원한다. 원래 세 줄 중 하나라도 3단계 다단 분리 관계였던 이웃 줄은 문단을 합칠 때 계속 분리한다. 지적은 재구성 후의 줄을 기준으로 판정한다.
   이웃 하나가 양쪽 공백을 모두 제공하면 이웃과 식별자를 한 행으로 복원한다. 이미 하나였던 본문 줄에 새 문단 경계를 추가하지 않는다.
   한 행에서 식별자가 여러 곳에 놓이거나 문장 가장자리·구두점 옆에 있으면 두 공백만으로 순서를 정하기 어려울 수 있다. 표 추출이 실패하지 않은 쪽에서 [../10-_identifier_row/design.md](../10-_identifier_row/design.md)에 각 원래 본문 줄과 공백까지 포함한 남은 전체 줄을 전달한다.
   - 비공백 후보 다음에는 원래 줄을 유지한 0° 비캡션 조각 중 확정된 절 ID가 있고 글꼴 이름에 대소문자를 무시해 courier·mono·consolas가 들어 있는 한 글자짜리 ASCII 공백을 입력 순서로 검사한다. 이 경우도 위와 같은 함수로 공백 조각과 남은 전체 줄을 전달한다. 같은 행의 조각·소속·장애물과 기존 복원 결과를 검사하는 조건은 같다.
   - 고정폭 표기에는 이름과 함께 0x 또는 0X로 시작하는 1~16자리 16진수도 포함한다. 순번 뒤 공백은 일반 단어 사이와 구분한다. 문자 간격의 상한과 양쪽 구두점 조건, 원문 ID의 연속성은 같은 행 판정에서 확인한다.
   - 모든 구성원이 원래 줄이고 같은 확정 섹션·소속이어야 한다. 표·그림 영역, 캡션, 섹션 제목, 수직선과 세로로 겹치면 보류한다. 한 번 조사한 행의 다른 단어로 같은 검사를 반복하지 않는다. 한 글자라도 기존 복원 행과 중복되면 새로 추가하지 않는다. 이 행 판정에 한해 원문을 소비하지 않는 참조용 전면 이미지는 장애물에서 제외한다. 실제 캡션과 영역은 계속 검사한다. 모든 구성 문자가 같은 설명 배경의 근거에 속하고 그 배경의 높이가 후보 식별자 줄 크기의 두 배를 넘을 때는 배경의 왼쪽 또는 오른쪽과 같은 x에서 위아래가 해당 배경 안에 들어가는 수직선만 허용한다. 아래 로마 순번 목록의 이어지는 줄 판정 외에는 원래 장애물 집합을 쓴다.
   - 행 복원이 끝난 뒤 목록과 단을 판정하기 전에 두 줄에 걸친 UID 끝의 공백을 제자리로 돌린다. 표 판독에 성공한 쪽의 원래 비캡션·수평 0도 줄이고 섹션 소속이 확정된 수치 후보마다 확인한다. 수치 줄은 0x 뒤에 두 자리 ASCII 16진 숫자가 있는 바이트를 ASCII 한 칸으로 구분해 1~7개 담고 양끝 공백이 없어야 한다.
   - 같은 소속에서 복원한 행 중 UID SHALL be와 한 칸이 들어 있고 앞줄 왼쪽과 수치 줄 왼쪽은 3포인트 이내, 앞줄 아래와 수치 줄 위는 수치 줄 크기 이내인 후보를 찾는다. 같은 소속의 원래 줄인 공백 한 칸은 수치 오른쪽과 그 왼쪽 차이가 0.25포인트 이내이고 두 위쪽 좌표 차이는 수치 크기의 0.5배 이내여야 한다.
   - 여백 번호를 판독하며 표 추출 실패가 없는 쪽에서는 남은 줄을 위·왼쪽·ID 순으로 정렬하고 각각 이웃한 원래 줄을 본다. 같은 확정 섹션의 소속이 같고 별도 단이 아닌 두 줄에 [../79-_list_subscript/design.md](../79-_list_subscript/design.md)를 적용한다. 복원 범위 안에 제목·캡션·표·그림·꼬리말·다른 선이 들어오지 않으면 해당 두 줄을 한 줄로 바꾸고 기존 소속을 유지한다. 숫자는 본문에 한 번만 두고 원래 숫자 위치를 별도 근거로 남긴다.
   - 같은 조건에서 여백 번호 판독 여부와 관계없이 괄호 안에 the value로 시작하는 값 설명이 있는 숫자 목록은 [../205-_letter_subscript/design.md](../205-_letter_subscript/design.md)에 원래 본문과 바로 다음 한 글자 줄을 넘긴다. 위의 숫자 첨자 판독과 동시에 적용하지 않는다. 두 줄을 복원하고 그 범위에 같은 장애물이 없을 때만 한 줄로 바꾸며 원래 아래첨자 범위를 별도 근거로 보존한다. 다음 줄의 연결은 기존 목록의 들여쓰기 판정을 따른다.
   - 각각 하나일 때 [../40-_uid_wrap/design.md](../40-_uid_wrap/design.md)에 앞줄·수치 줄·공백 줄과 쪽 너비를 전달한다. 참이고 앞줄 위와 수치 줄 아래 사이를 실제 장애물과 참조용 전면 이미지가 지나지 않으면 수치 줄과 공백 줄만 [../04-_restore_row/design.md](../04-_restore_row/design.md)로 복원하여 그 두 줄을 대체한다. 소속은 수치 줄을 따르고 복원 행 및 별도 행으로 표시하며 앞줄과 이 줄의 ID 쌍을 보관한다.
   - 위와 같이 확인한 행은 모든 구성원과 실제 공백·구두점까지 한꺼번에 복원한다. 원문에 없는 삽입 공백을 조각에서 복사하지 않고 원래 문자의 가로 좌표로 다시 계산한다. 행 자체와 원래 다단 분리 관계였던 이웃 줄은 문단을 추가로 합치지 않는다.
   2절에서 본문 배경을 인정한 연결 행은 같은 문자 ID를 공유하는 행끼리 합친다. 행의 원래 문자 중 하나라도 제목·제외·캡션·영역에 소비되었으면 추가 재결합을 하지 않는다. 두 개 이상 Line으로 나뉜 행만 [../04-_restore_row/design.md](../04-_restore_row/design.md)에서 원문 순서와 문자를 복원한다. 새 행의 소속은 원래 동일한 판정 값을 유지한다. 해당 배경의 native 문자 모두가 들어간 최종 텍스트 요소에는 배경 bbox의 char_ids=(),raw_text="",role=evidence,rotation=null 조각을 추가한다. 이 조각은 텍스트를 중복 매핑하지 않으며 페이지 병합에서도 보존한다.
   - 표 후보 추출에 실패하지 않았고 본문에 삽입된 코드 배경이 있는 쪽은 재결합 후에 [../62-_inline_spacing/design.md](../62-_inline_spacing/design.md)으로 확정된 섹션의 줄과 배경을 대조한다. 배경과 맞닿은 문장부호 옆과 필드 참조의 점 뒤에 삽입한 공백만 처리하고 복원 여부·배경 근거·원문은 유지한다.
   등호가 있는 비공백 줄이 있고 표 추출에 실패하지 않은 쪽에서 목록 판정을 먼저 한다. 반복 등호와 숫자별 설명은 등호가 있는 비공백 줄이 세 개 이상인 경우에만 검사한다. 줄은 위쪽·왼쪽·줄 ID 순으로 정렬한다. 원래 줄 또는 앞 단계에서 복원된 행 중 문자가 있고 size가 양수이며 방향 0°인 비캡션 줄만 허용한다. 소속이 섹션으로 확정되고 범위에 포함되어야 한다. 이미 한 줄로 된 글머리표 목록을 제외하고, 2단계의 중앙 정렬 수식 후보는 항목명·값·숫자 설명·뒷줄로 묶지 않는다. 표·그림 영역, 캡션, 섹션 제목 또는 수직선과 세로로 겹치면 허용하지 않는다. 허용하지 않은 비공백 줄도 정렬에 포함해 사이의 다른 문장을 건너뛰지 않는다.
   - [../16-_tabbed_assignments/design.md](../16-_tabbed_assignments/design.md)에서는 단독 등호 설명도 구별한다. 앞뒤에 값이 없는 같은 형태의 항목이 있고, 가운데 행의 마지막 중간 공백·등호가 두 이웃의 실제 빈 탭 위치와 일치해야 한다. 이때만 원래 위치의 공백 줄도 섹션과 충돌을 확인해 함께 검사한다. 세 행의 문자 번호가 끊기거나 같은 위치에 다른 텍스트가 있으면 보류한다.
   - 위 단독 항목은 이름부터 실제 중간 공백 조각과 값까지 한 list로 구성한다. 실제 공백이 줄 연결 순서에서 이름 앞이나 값 뒤로 이동한다면 보류한다. 양쪽 항목이나 값 뒤의 독립 공백은 소모하지 않는다. 반복 등호가 있는 행이나 숫자 설명을 새로 찾아내는 근거로는 쓰지 않는다.
   - [../06-_assignment_rows/design.md](../06-_assignment_rows/design.md)에서 한 섹션 안에 글머리표와 등호 위치가 맞는 항목이 세 행 이상 연속할 때만 원래 항목명·값과 선택적인 다음 줄을 한 목록 항목으로 구성한다. 각 줄의 원문 조각과 읽기 순서는 유지한다.
   - [../08-_option_rows/design.md](../08-_option_rows/design.md)에서 숫자별 하위 항목 둘 이상이 같은 상위 항목에 속한다고 확인하면 표식과 설명의 첫 줄만 [../04-_restore_row/design.md](../04-_restore_row/design.md)로 복원한다. 원문 표식 o는 그대로 두고, 확인한 뒷줄이 있으면 해당 항목의 마지막 조각으로 붙인다.
   - 위 두 종류의 확정 행은 각각 list 하나이며 원래 첫 글머리표를 marker로 사용한다. 별도 줄로 재분류하거나 다단 연결, 다른 문단과의 추가 병합에 쓰지 않는다. 소속은 해당 항목의 첫 조각과 같다. 원래 위치와 텍스트 매핑, 다른 공백 줄은 보존한다. 원래 구성 줄과 가로로 떨어지고 세로로 겹친 나머지 수평 줄은 다단 분리 상태만 유지한다. 이웃 줄을 새 문단에 붙이거나 이미 확인한 목록의 다단 지적을 다시 만들지 않는다.
2. 위에서 묶지 않은 줄 중 시작이 `^(?:[-•◦▪]|\(?\d+[.)]|[a-zA-Z][.)])\s+`이면 list, 페이지 아래 25%에서 size<페이지 중앙값이고 `^(?:\d+|[*†‡])\s+`이면 footnote, text에 `=≤≥∑∫√` 중 하나가 있고 줄의 좌우 여백 차이가 12 이하이면 math, 나머지는 paragraph다. 우선순위는 footnote→list→math→paragraph다. 아래 판정 이후 남은 footnote·math는 TYPE_CONFIRM 지적을 남긴다. marker는 일치한 표식, paragraph·math는 null이다.
   - 확인된 독립 식은 각주와 목록에 해당하지 않으면 원래 글자와 위치를 유지한 채 math로 분류하고 설명문으로 재분류하지 않는다. 같은 배경의 인접한 두 줄에 단 구분이 없으면 가로 시작이 다른 인수와 여러 대입식도 연결할 수 있다. 기존 페이지와 소속·제목·표·그림·캡션 경계는 유지한다. TYPE_CONFIRM은 식 한 개당 한 번 남긴다.
   - NVM Command 1.0의 전체 범위에서 표 판독에 실패하지 않았고 여백 번호가 없는 612×792포인트의 정상 쪽에 한하여, 다단 분류와 메모 분리를 마친 뒤 등호 설명 판정 전에 [../519-_nvm_bullet/design.md](../519-_nvm_bullet/design.md)로 추가 기호를 확인한다. 다른 단·분리 표시가 없는 확정 섹션의 일반 문단 줄만 대상이다. 참이면 list로 분류하고 첫 문자를 그대로 marker로 사용한다. 표, 식, 각주와 다른 판본의 표식 판정은 바꾸지 않는다.
   - 다단 후보를 확정한 뒤 줄 순서를 뒤에서부터 검사한다. 표 판독에 실패하지 않은 쪽에서 바로 다음 줄이 paragraph인 math만 본다. 두 줄 모두 별도 단이나 강제 분리 대상이 아니며 같은 섹션 안에서 동일한 소속으로 확정돼야 한다.
   - [../12-_explanatory_equality/design.md](../12-_explanatory_equality/design.md)에서 등호가 주석 또는 괄호 속 값에 쓰이고 이어지는 줄까지 문장임을 확인한다. 두 줄 사이에서 설명 배경이 끝나거나 시작할 때 또는 다음 줄이 이미 확인한 별표 주석의 시작일 때는 보류한다.
   - 기존 설명 판정을 마친 뒤 남은 math 중 같은 섹션에 소속이 확정되고 별도 단이 없으며 표 추출 실패가 없는 쪽의 줄을 위에서 아래로 검사한다. 확인한 독립 식은 제외한다. 행 안의 코드 배경이 있으면 [../77-_inline_field/design.md](../77-_inline_field/design.md)에서 필드와 값 및 주변 문구를 확인하고, 일치하면 양쪽 이웃들과의 간격을 [../66-_inline_gap/design.md](../66-_inline_gap/design.md)에서 모두 확인한 경우에만 문단으로 읽는다. 필드 설명으로 판정되지 않으면 직전, 직후 순서로 같은 소속의 단 분리 없는 paragraph를 대조한다. 앞에서 확인한 별표 주석의 시작 줄은 이웃으로 쓰지 않는다.
   - 여백 번호를 확인한 서식에서 An error response with ErrorCode=ResponseNotReady shall not re-initialize L1/L2 - Requester and 가 다음 문단 줄의 Responder shall continue to construct L1/L2 with 로 이어지면 필드 설명의 예외로 확인한다. 두 줄은 같은 소속의 수평 비캡션 보통체이고 다음 줄에는 별도 단과 주석 시작이 없다. 왼쪽이 같고 수직 간격이 4.5포인트이며 위치 오차는 0.01포인트까지다.
   - 두 줄의 원문 순번은 연속하고 앞줄의 원문과 조각 및 ASCII 공백을 뺀 표시를 대조한다. 앞줄은 쪽 너비의 25% 이하인 한 코드 배경에 ErrorCode=ResponseNotReady가 있으며 해당 부분은 Menlo-Regular 7.65포인트, 나머지는 Helvetica 9포인트의 수평 한 글자다. 크기 허용차는 0.001포인트이고 두 종류의 오차에는 10⁻⁹포인트를 더한다. 위의 양쪽 간격 검사도 통과해야 한다.
   - 세 칸으로 분리됐다가 복원한 한 행이 전체 ID와 일치할 때는 비교식이 본문 중간에 있는 경우도 확인한다. 위아래 두 이웃이 단 분리 없는 같은 소속의 문단이어야 한다. [../14-_source_sequence/design.md](../14-_source_sequence/design.md)로 양쪽에서 인접한 마지막과 첫 문자의 ID가 연속함을 확인하고 표시가 `respond to <코드> with an <코드> message using <비교식>. An <코드> message with` 형태여야 한다. 코드는 대문자와 밑줄 한 자 이상, 비교식은 대문자로 시작하는 영숫자·밑줄 두 자 이상의 두 이름을 공백과 두 등호 및 공백으로 연결한다. 모두 ASCII 기준이다. 해당 비교식의 공백을 뺀 문자가 이 행에서 한 코드 배경의 비공백 원문 전체와 같으면 위의 필드 조건을 통과한 것으로 본다. 같은 방식으로 양쪽 간격을 확인한다.
   - [../58-_field_description/design.md](../58-_field_description/design.md)에서 두 줄의 연속과 고정된 값 표기를 확인한다. 앞줄에서 설명 배경이 끝나거나 뒷줄에서 시작하는 경우, 표·그림·캡션·절 제목·수직선과 세로로 겹치거나 직전·직후 어느 한쪽이라도 그 줄과 등호 줄 사이의 가로선이 공통 너비와 양의 길이로 겹치는 경우는 보류한다. 일치한 줄은 paragraph로 되돌리며 뒤따르는 다른 등호 줄의 이웃이 될 수 있다. 문단 및 쪽 연결은 일반 기준대로 판정한다.
   - 표·그림·캡션·섹션 제목·수직선이 첫 줄 위부터 다음 줄 아래 사이에 세로로 겹치면 보류한다. 두 줄의 문자가 모두 들어 있는 기존 본문 장식의 왼쪽과 오른쪽 수직 경계선만 예외다.
   - 모든 조건을 통과한 줄은 paragraph로 바꾼다. 별표 주석으로 시작한 줄은 앞 문단에 붙이지 않는다. 뒤에서부터 판정하므로 등호가 있는 두 설명이 연속할 때도 뒤의 설명을 먼저 확인한다. 지적과 ID는 이 최종 분류에 따라 만든다.
3. 같은 페이지·종류·소속·확정 rotation의 인접 줄은 build_lines의 읽기 박스 기준 줄 간격≤1.5×작은 size, u0 차이≤3, 새 목록 표식 없음, 사이에 제목·표·그림·캡션 없음이면 같은 요소다. 다단 여부가 불명확해 다른 u영역과 v축 겹침이 있으면 분리한다. 이런 줄을 연결한 성분에 공백 외 문자가 있는 줄이 두 개 이상일 때만 COLUMN_LAYOUT을 남긴다. 공백만으로 다단 여부를 지적하지 않으며 줄과 원문 근거는 보존한다.
   - 표 판독 실패가 없고 같은 확정 섹션의 단이 나뉘지 않은 두 일반 문단 줄이 다른 경계를 넘지 않지만 뒷줄 첫 글자가 3포인트를 넘게 오른쪽으로 이동한 경우, [../63-_inline_flow/design.md](../63-_inline_flow/design.md)로 본문 배경과 앞뒤 문장의 연속성을 확인한다. 일치하면 배경 시작을 들여쓰기 기준으로 보아 이 부분만 일반 문단 연결로 인정한다. 뒤의 목록·별도 문단 시작과 종결부호 예외는 계속 적용한다. 높은 배경의 첫 글자도 원래 배경 왼쪽이 맞는 경우에 한해 적용한다.
   - 위의 배경 연결과 앞줄 배경에서 돌아오는 연결이 모두 보류되고 여백 번호 판정 설정이 켜져 있으며 왼쪽 차이가 3포인트를 넘으면 [../197-_measurement_flow/design.md](../197-_measurement_flow/design.md)에 앞뒤 줄·쪽 너비·본문 배경과 선을 전달한다. 같은 표의 측정 조건과 다음 요청 설명으로 확인되면 일반 문단으로 이을 수 있다. 단 또는 문단을 나누는 조건도 그대로 적용한다.
   - 같은 조건에서 앞줄이 코드로 시작하고 뒷줄이 3포인트를 넘게 왼쪽으로 돌아오면 [../68-_inline_return/design.md](../68-_inline_return/design.md)으로 배경과 뒷줄 시작을 대조한다. 같은 문장으로 확인된 경우에만 일반 문단 연결을 허용한다.
   - 여백 번호를 판독하는 서식에서 한 줄짜리 목록 다음의 문단이 같은 확정 섹션에 있고 표 판독 실패·새 문단 시작·다른 경계·실제 단 분리가 없으며 기존 연결 판정이 보류한 경우 [../71-_hanging_item/design.md](../71-_hanging_item/design.md)을 확인한다. 일치하면 뒤 문단의 자체 연결 판정이 끝날 때까지 기다린 뒤, 모든 줄이 단이나 병렬로 분리되지 않은 일반 문단일 때만 그 전체를 앞 목록에 붙인다. 뒤에서부터 처리하고 원래 목록의 표식과 항목 안의 모든 근거를 유지한다. 응답자와 요청자의 절차나 인증서 해시 설명도 표식과 원문 순번·접점을 확인해 뒤 문단과 묶는다.
   - 기존 항목·복원된 조각 때문에 분리한 줄을 포함한 모든 단 분리 표시와 별도로, 실제 다른 줄과 옆으로 나뉘어 있거나 앞서 판정한 등호 목록·숫자 설명과 가로로 떨어져 세로로 겹치는 줄을 기록한다. 이때 공백만 있는 이웃도 제외하지 않는다.
   - 등호 설명을 확인한 다음 읽기 순서대로 소문자 로마 순번 후보를 검사한다. 빈 줄은 건너뛴다. 표 판독 실패·미확정 소속·섹션 밖·수평 0도가 아닌 줄이면 후보를 지운다. 목록 표식이 i. 또는 i)이면 실제 단 분리 표시가 없는 경우에만 현재 줄과 그 섹션 ID를 새 후보로 두고 다음 줄로 간다. 실제 단 분리 표시가 있으면 후보를 지운다.
   - 남은 후보와 현재 줄의 섹션 ID가 같고 같은 쪽이면 두 줄 위쪽 위치의 차이가 쪽 높이의 25% 이내여야 한다. 쪽을 넘긴 경우 바로 다음 쪽이고 후보가 앞쪽의 높이 75% 이후, 현재 줄이 뒤쪽 높이 20% 이내에서 시작해야 한다. 벗어나면 후보를 지운다. 후보보다 3포인트 넘게 오른쪽인 줄은 내부 설명으로 건너뛴다.
   - 그 외에는 [../37-_roman_successor/design.md](../37-_roman_successor/design.md)에 후보와 현재 줄을 전달하고 후보를 지운다. 순번을 반환하고 현재 줄이 실제 단 분리 표시가 없는 일반 문단 또는 목록이면 해당 표식의 목록으로 분류하고 현재 줄을 다음 후보로 둔다. 판정한 두 줄의 순서쌍과 뒤 순번 줄을 기록한다.
   - 마침표가 없는 대괄호 번호는 소속이 확정된 참고문헌 절에서만 별도로 검사한다. 제목의 양끝 공백을 빼고 내부 공백은 한 칸으로 하여 소문자로 바꿨을 때 references, approved references, references under development, normative references, informative references 중 하나여야 한다. 표 판독 실패가 없는 쪽에서 해당 절마다 그 절에 속한 확정 일반 문단 중 실제 단 분리 표시가 없는 줄을 읽기 순서로 [../39-_reference_labels/design.md](../39-_reference_labels/design.md)에 전달한다. 반환된 줄에서 새 문단을 시작하고 표식을 문서 안에서 줄 ID로 보관한다.
   - 0도 일반 문단의 절 소속이 확정된 경우 아래 표기로 시작하는 줄은 새 문단이다. 첫 글자 앞에 공백이 없어야 한다. 첫 표기는 참고문헌, 둘째는 별표 주석이다.
     ```text
     ^(?:\[[1-9][0-9]*\]\.\s+|\*[A-Z]+[0-9]+\s*=\s*)\S
     ```
   - 표 판독에 실패하지 않은 쪽에서, 같은 확정 섹션·같은 소속이고 배경·독립 주석·새 표식·사이 장애물 경계에 걸리지 않는 수평 목록 또는 문단 다음의 일반 문단 줄만 추가로 검사한다. 앞줄이 목록의 표식 줄, 대괄호 양의 정수와 마침표 및 공백으로 시작한 줄이거나 두 줄 중 하나 이상이 여러 원문 조각에서 다시 만든 줄이어야 한다. 두 줄 모두 실제 단 분리 표시가 없어야 한다.
   - 같은 쪽에서 ASCII 숫자 1~5자리와 마침표 또는 닫는 괄호로 된 목록 표식을 끝 기호별로 나누어 각각 읽기 순서로 모은다. 연속한 두 표식이 같은 소속의 수평 0도 줄에서 왼쪽 시작점 차이 3포인트 이내, 글자 크기 차이 1포인트 이내이고 숫자가 1 증가하면 두 줄 모두 순번을 유지한다.
   - 이 순번을 제외하고 직전 줄이 문단·목록이고 현재 줄이 숫자 목록으로 기록된 경우를 확인한다. 표 판독 실패·방향 불일치·소속 차이·배경·주석·중간 장애물·실제 단 분리 표시가 없어야 한다. 두 줄 세로 범위와 가로 공통 범위 안을 지나는 수직선도 허용하지 않는다. 같은 확정 섹션에 있어야 한다. 단, 같은 소속 미확정 구간과 근거가 정확히 일치하고 앞줄은 Figure 또는 Table로 끝나는 문단, 뒷줄 전체는 공백을 빼면 순번 표식 하나뿐인 경우에는 미확정 상태를 유지한 채 검사한다.
   - [../33-_numbered_tail/design.md](../33-_numbered_tail/design.md)에 앞뒤 줄, 쪽 폭, 앞줄 표식을 보내 참이면 현재 줄을 표식 없는 일반 문단 줄로 돌려 앞줄과 연결한다. 연결한 묶음의 첫 표식과 소속은 유지하며 미확정 소속과 해당 검토도 유지한다. 실제 독립 목록·새 번호의 설명 참조는 최종 문단을 기준으로 정한다.
   - 기존 줄 첫 숫자 판정이 거짓이고 전체 범위의 확정된 일반 절에서 앞 문단의 첫 줄과 마지막 줄에 표식이 없고 양쪽이 단으로 나뉘지 않은 경우에 한해 [../517-_wrapped_reference/design.md](../517-_wrapped_reference/design.md)의 추가 판정을 적용한다. 참고문헌 절과 기존 순번·장애물은 넘지 않는다. 참이면 같은 방법으로 뒤의 줄만 문단으로 되돌린다. 참조 문구·공백·숫자·근거는 편집하지 않는다.
   - 위 문단의 숫자 인용으로 보지 않은 경우 같은 조건에서 NVM Command 1.0~1.3이면 [../522-_nvm_type_tail/design.md](../522-_nvm_type_tail/design.md)로 판과 보호 유형의 마지막 번호를 확인한다. 여덟 개정판은 그 쪽의 문단 네 줄, 괄호와 그림 인용 및 본문 원문이 모두 일치해야 한다. 참일 때만 같은 방식으로 번호와 뒷부분을 원래 문단으로 되돌린다.
   - [../25-_flow_continues/design.md](../25-_flow_continues/design.md)에 두 줄과 쪽 너비 및 표식을 전달한다. 마침표가 붙은 대괄호 참조이면 마침표까지를 전달한다. 그 밖에는 이 쪽의 참고문헌 절에서 확인한 대괄호 표식이 있으면 그것을, 없으면 앞줄 marker를 사용한다. 반환이 참이고 두 줄을 포함한 세로 구간에 표·그림·캡션·제목·수직선이 겹치지 않으면 같은 요소로 이어 쓴다. 두 줄이 모두 같은 설명 배경에 있으면 그 배경의 좌우 경계선을 허용한다. 해당 두 줄 중 한 줄의 문자에만 속한 높이 1포인트 이하의 확인된 밑줄은 그 안에 완전히 들어가는 세로선도 허용한다. 높이 오차는 1e-9포인트다. 목록은 맨 앞의 종류와 표식을 유지하며 참고문헌은 문단으로 둔다. 현재 묶음 첫 줄이 이 쪽까지 확인한 로마 순번 쌍에 속하면 표식 또는 복원 행이 없는 이어진 줄도 검사한다. 이때만 마지막 인자 roman을 참으로 전달하고 원문을 소비하지 않는 참조용 전면 이미지는 겹침에서 제외한다. 다른 경계는 그대로 검사한다. 여덟 바이트를 확인한 두 줄이 그 순서대로 만나면 위 연속성 조건은 이미 검사했으므로 공백 복원 후의 높이로 다시 검사하지 않는다. 나머지 장애물·소속·표식·단 분리 조건은 그대로 적용한다.
   - 위 추가 기호를 확인하는 서식에서는 목록 첫 줄의 표식이 있는 동안 그 뒤로 이미 연결한 줄도 고려한다. 현재 항목의 첫 줄과 앞뒤 줄 모두 단·분리 표시가 없고 뒤는 새 표식 없는 일반 문단일 때 [../520-_nvm_list_wrap/design.md](../520-_nvm_list_wrap/design.md)로 간격이 넓은 줄바꿈도 확인한다. 참이면 표식 줄 또는 복원 행이 아닌 줄도 앞의 같은 장애물 검사를 거쳐 연결할 수 있다. 이 경우에도 실제 영역과 관계없는 참조용 전면 이미지만 겹침에서 제외하며 로마 순번의 간격 조건을 사용하지 않는다. 실제 그림과 제목·캡션·표·수직선, 소속·배경·다른 문단과 주석의 경계는 그대로 적용한다.
   - 이 쪽의 대괄호 순번으로 확인된 마침표 없는 문헌 첫 줄이 (RFC와 ASCII 공백 한 칸으로 끝나고 다음 줄 전체가 0으로 시작하지 않는 ASCII 십진수 한 자리에서 다섯 자리와 닫는 괄호, 공백 0개 이상이면 다음 줄의 목록 표식을 보류할 수 있다. 양쪽에 실제 단 분리 표시가 없어야 한다. 다른 연결 조건이 맞아 실제로 이어진 경우에만 다음 줄을 일반 문단으로 고치고 표식을 해제한다.
   - 위의 같은 소속·방향·쪽 조건에서 별도 단이나 강제 분리 표시가 없는 일반 연결도 실제 문단 사이의 넓은 간격에 유의한다. 표시할 글자가 있는 뒷줄 앞 간격이 작은 size의 0.3배를 넘고 현재 묶음 첫 줄이 목록 또는 위 참고문헌·별표 주석이면 분리한다. 일반 문단도 앞줄의 오른쪽 공백을 뺀 끝이 마침표·느낌표·물음표이고 뒷줄의 첫 비공백이 대문자일 때 간격이 작은 size의 0.65배 이상이면 분리한다.
   - NVM Command 1.0의 추가 기호 판정 대상 서식에서는 같은 확정 섹션에 속하며 첫 줄과 앞뒤 줄이 모두 일반 문단이고 단·분리 표시도 없으면 세미콜론 뒤의 긴 간격도 확인한다. [../521-_nvm_paragraph_break/design.md](../521-_nvm_paragraph_break/design.md)가 독립 주석이나 새 조건을 확인한 때만 해당 줄 앞의 일반 연결을 해제한다. 주석 표지를 따로 떼지 않고 뒤의 일반 본문 연결을 유지한다. 뒤따르는 목록의 도입문은 최종 문단을 기준으로 정한다.
   - 첫 쪽의 paragraph 중 소속이 frontmatter, 역할이 auxiliary로 확정되고 다단 후보가 하나도 없는 묶음에만 [../18-_cover_groups/design.md](../18-_cover_groups/design.md)을 적용한다. 실제 캡션과 다른 요소로 배정한 줄은 사용하지 않는다.
   - 반복된 긴 공백과 짧은 정보·굵기 변화가 확인될 때만 반환한 인덱스에서 새 문단을 시작한다. 빈 줄은 직전 문단 끝에 남기고 맨 앞의 공백도 첫 묶음에 둔다. 이 시점의 묶음별로 원래 규칙에 따라 ID·조각·매핑과 지적을 만든다.
   2절에서 확정한 설명 배경과 한 줄 주석은 바깥 문단과 연결하지 않는다. 첫 줄의 원래 문자 ID를 하나라도 가진 줄 앞, 끝 줄의 원래 문자 ID를 하나라도 가진 줄 뒤에서 문단을 나눈다. 한 줄 주석에는 양쪽을 모두 적용한다. 배경 안쪽의 문단 구성과 밑줄만 있는 줄에는 기존 조건을 적용한다.
4. 같은 요소로 정한 같은 페이지의 줄은 join_lines(lines,"content","text")로 연결하고 일반 문단과 목록에는 아래의 명칭 공백 보정을 함께 적용한다. 캡션 블록은 join_lines(lines,"caption","caption.text")를 사용한다. 반환 조각·맵의 인덱스를 소유 Element/Cell 기준으로 이동한다. 여러 페이지 요소의 병합은 4절에서 원래 조각·매핑을 이어 붙인다.
5. footnote의 표식을 같은 페이지 본문에서 찾는다. 정확히 한 요소면 related_ids로 양쪽 연결, 없거나 여러 개면 FOOTNOTE_LINK 지적이다. 수식·목록은 같은 페이지에서 섹션 ID가 같은 바로 앞 paragraph를 related_ids에 연결한다. 단, 내용 text와 모든 원문 조각의 raw_text가 모두 공백을 제거하면 비는 경우는 제외한다.
   - NVM Command 아홉 판 전체 범위에서 표 추출에 성공했고 같은 확정 대상 절의 일반 문단 다음에 목록이 오면 [../../33-nvm_lists/44-separate_lead/design.md](../../33-nvm_lists/44-separate_lead/design.md)에 판·절 번호와 같은 쪽의 두 요소 및 원래 줄을 전달한다. 해당 줄의 단 분리·목록 간섭 및 배경 경계가 없어야 한다. 65곳에서 대조한 독립 접속사·앞 항목의 접근 대상·명령 중단 결론과 앞쪽의 주석을 마치는 문단이면 다음 목록의 도입으로 참조하지 않는다. 그 문단과 접속사는 본문에 그대로 둔다. 주석의 쪽 간 연결은 문단 병합에서 처리한다. 나머지 관계는 기존 조건에 따른다.
   - 원문 읽기 순서로 직전 문단의 첫 조각 다음부터 목록의 첫 조각 전까지 확인한 그림 참조 변경 표시가 있는 경우에는 이 표시를 그림에서 제외한 결과 두 요소가 새로 이웃할 수 있다. 표시 도형 군의 원래 위·왼쪽 좌표를 조각의 위·왼쪽과 차례로 비교한다. 그 사이에 표시가 있을 때에는 두 요소가 같은 확정 절의 확실한 내용이고 직전 문단이 오른쪽 공백을 뺀 뒤 콜론으로 끝나야 한다. 직전 문단 마지막 줄과 목록 첫 줄의 세로 간격도 0 이상, 첫 줄의 글자 크기 이하여야 한다. 맞지 않으면 새 연결을 보류한다. 기존 들여쓰기 등 다른 보류 규칙도 적용한다.
   - 모든 쪽을 모은 다음 중복 제거 전에 번호 목록·확인된 독립 식·일반 문단이 이 순서로 바로 이어지면 [../76-_formula_intro/design.md](../76-_formula_intro/design.md)에서 변수 설명 도입까지 확인한다. 식 양쪽은 각각 한 줄이고 세 요소에 실제 단 분리가 없어야 한다. 쪽을 바꾼 쌍은 위쪽 요소의 아래가 그 쪽 높이의 80% 이상, 뒤 요소의 위는 다음 쪽 높이의 20% 이하다. 식은 배경의 위치를 사용한다. 확인되면 식에서 도입 목록으로 관련 ID를 연결하며 세 요소를 따로 보관한다.
   - 로마 순번 쌍의 뒤 항목이면 바로 앞의 별개 문단을 그 항목의 설명으로 연결하지 않는다.
   - 같은 쪽과 같은 확정 섹션의 요소가 a. 또는 a)로 시작하고 콜론으로 끝나는 항목, 확인된 로마 순번 두 항목, 한 줄짜리 or 또는 and 문단, 첫 항목과 구두점이 같은 b 항목 순으로 연속하면 접속사만 다음 항목의 설명으로 연결하지 않을 수 있다. 마지막 로마 항목은 세미콜론으로 끝나야 한다.
   - 첫 항목 첫 줄, 마지막 로마 항목 끝줄, 접속사, b 항목 첫 줄은 원문 문자가 있는 수평 0도 줄이고 실제 단 분리 표시가 없어야 한다. 첫 항목 첫 조각과 b 항목 첫 줄 왼쪽 차이, 로마 항목의 끝줄과 접속사 왼쪽 차이가 각각 3포인트 이내다. 접속사는 b 항목보다 12~72포인트 안쪽이다. 접속사 위아래 간격이 모두 0부터 접속사 크기 이내이며 마지막 로마 항목 끝 글자부터 접속사 전체와 b 항목 첫 글자까지 원문 번호가 이어질 때만 이 연결을 생략한다. 접속사와 각 항목은 그대로 보존한다.
   - 쪽 경계 대조를 위해 같은 쪽에서 문단 간격이 있는 일반 문단 쌍의 문구를 모은다. 첫 조각 위·왼쪽·ID로 정렬된 쪽별 요소에서 인접한 두 문단이 같은 확정 섹션에 속해야 한다. 앞 문단의 마지막 줄과 뒤 문단의 첫 줄 모두 문자가 있는 수평 0도이며 실제 나란한 단에 놓이지 않아야 한다. 글자 크기 차이는 1포인트 이내, 왼쪽 차이는 3포인트 이내다.
   - 두 줄 사이의 간격이 작은 크기의 0.65~1.5배이고 [../14-_source_sequence/design.md](../14-_source_sequence/design.md)에서 앞줄 마지막과 뒷줄 첫 문자의 번호가 이어지면, 두 문단 각각 양끝 공백을 없애고 내부 공백을 한 칸으로 바꾼다. 뒤 문단 본문별로 앞 문단 본문의 집합을 만든다. 원래 문단과 참조는 변경하지 않는다.
   - 복원한 목록 첫 줄이 앞 문단보다 왼쪽으로 돌아온 경우, 앞 문단이 이전 목록의 본문인지 확인한다. 목록과 앞 문단은 동일한 확정 섹션에 있고 앞 문단은 오른쪽 공백을 뺀 뒤 마침표·느낌표·물음표로 끝나야 한다. 앞 문단보다 앞쪽을 거슬러 문단이 아닌 첫 요소가 같은 섹션의 확정 목록이어야 한다.
   - NVM Command 1.1~1.3에서 앞서 원문 대조를 마쳐 같은 쪽에서 복원한 작은 원 항목도 이 위치 검사를 적용한다. 직전 문단 바로 앞의 네모 항목이 작은 원보다 오른쪽에 있고 그 설명이 끝난 곳에만 적용한다. 해당 네모와 그 설명은 그대로 보존한다. 실제 콜론으로 끝난 도입 문단을 참조하는 경우는 유지한다.
   - 다음 목록의 첫 줄과 앞 문단 전체는 수평 0도이며 앞 문단의 모든 줄이 이 첫 줄보다 8포인트 이상 오른쪽이다. 앞 문단 끝 문자와 다음 목록 첫 글자가 원문에서 이어지며 마지막 줄 아래와 다음 첫 줄 위의 간격은 다음 첫 줄 크기의 -0.2~1배다.
   - 이전 목록 첫 줄은 수평 0도이고 그 시작은 다음 목록보다 왼쪽으로 3포인트를 넘지 않아야 한다. 비공백 문자들이 해당 표식으로 시작하고 표식 다음 글자는 이 줄 왼쪽에서 8~36포인트 안에 있어야 한다. 그 글자의 시작점이 앞 문단 첫 줄의 왼쪽과 3포인트 이내이면 이 문단을 다음 목록의 설명으로 연결하지 않는다.
   - Python str.strip으로 빈 문자열과 공백뿐인 문자열을 확인한다. 문단 내용이나 원문에 비공백 문자가 있으면 원래 연결 규칙을 적용한다. 공백뿐인 문단을 건너뛰어 더 앞의 요소를 참조하지 않는다.
   - 참조만 보류한다. 공백뿐인 문단과 문자·좌표·매핑은 유지한다. 새 지적을 만들지 않고 각주 양방향 연결이나 다른 요소의 병합 후 참조 치환은 바꾸지 않는다.
   - 같은 섹션의 앞 문단 중 한 본문 조각과 뒤 일반 문단이 왼쪽 공백 제거 후 모두 `This column `으로 시작하고 그 사이에 열 이름 하나로 된 목록이 있으면 앞 문단을 목록의 설명으로 참조하지 않는다. 이름은 글머리표(•·◦·▪ 중 하나)와 공백 뒤 ASCII 영문자로 시작하는 영숫자·밑줄 낱말 한 개다. 오른쪽 공백은 허용한다. 뒤 문단의 참조를 생성하지 않는다.
   - 같은 확정 섹션의 직전 문단과 목록 모두 미확정 표시가 없고 [../64-_inset_item/design.md](../64-_inset_item/design.md)에서 앞 설명과 여백 번호가 있는 목록의 경계를 확인하면 그 설명을 새 목록의 관련 요소로 연결하지 않는다.
   - 여러 줄로 이어진 목록, 독립 문단, 다음 목록 순으로 이웃하고 세 요소가 같은 절에 있으면 두 항목의 첫 왼쪽 좌표를 대조한다. 차이가 3포인트 이내이고 사이 문단이 다음 항목보다 오른쪽으로 3포인트를 초과해 들여 써졌으며 사이 문단 마지막 줄의 아래 좌표가 다음 목록 첫 줄의 위 좌표 이하이고 공백을 제외한 끝이 마침표·느낌표·물음표이면 이 문단도 다음 항목의 설명으로 연결하지 않는다. 두 줄의 높이 범위가 겹치면 같은 행의 조각일 수 있으므로 이 조건으로 기존 참조를 끊지 않는다.
6. 일반 요소 ID="element:"+H({doc_id,kind,first_page,first_bbox,first_char_ids}). 표·그림의 first_bbox는 캡션을 제외한 내용 후보 영역이고, figure의 ID 계산에는 char_ids=()를 사용한다. 같은 위치에 같은 종류가 겹치면 CONTENT_OVERLAP 지적을 만들고 하나만 남긴다. Element.uncertain은 미확정 소속·종류·형상·캡션 연결·TABLE_LAYOUT_CONFIRM·unread 셀이 있으면 true다. 앞 단계가 설정한 true를 false로 덮어쓰지 않는다. related_ids는 연결 근거가 없으면 (),merge는 병합 전 null이다. caption은 연결된 블록의 text와 marker=null이며 없으면 null이다. 줄 연결의 삽입 공백까지 매핑하고 field를 caption.text로 바꾸며 Element.fragments의 캡션 조각 인덱스로 이동한다. 셀·본문의 field는 text이며 각각 자신의 fragments를 참조한다.
   - 원문 전체에서 방향이 확정된 줄의 표시 문자열에 있는 ASCII 영숫자·밑줄·하이픈의 최장 연속 구간 중 밑줄이나 하이픈을 가진 표기를 집합으로 모은다. 수평 줄에서 양쪽에 다른 낱말 문자·슬래시·하이픈이 붙지 않은 두 약어의 슬래시 표기도 모은다. 양쪽 약어는 각각 ASCII 대문자로 시작하는 대문자·숫자 2~8자다. 대소문자를 유지한다. 일반 문단·목록과 판독 가능한 셀의 각 연결에는 이 집합과 함께 [../24-_join_content/design.md](../24-_join_content/design.md)를 사용한다. 일반 셀의 경우만 해당 쪽의 줄바꿈 필드 ID 집합도 전달한다. 수식·각주·캡션과 방향 미상 줄은 기존 연결을 유지한다.
   - 조립한 같은 쪽의 NVM Command 1.1~1.3 본문에서 일반 조각에 증거 영역을 더하기 전에 [../../32-nvm_paragraphs/13-word_space/design.md](../../32-nvm_paragraphs/13-word_space/design.md)에 줄·표시·원문 매핑을 전달한다. 전체 범위에서 판·쪽이 맞고 확정된 절(1.1, 3.3.2.1, 5.10, 5.12)의 대상 문단이며 단 분리·목록 차단·표 실패가 없어야 한다. 줄 끝 붙임표에서 나뉜 세 용어에 한해 삽입 공백을 유일하게 확인하면 [../61-_cut_spaces/design.md](../61-_cut_spaces/design.md)로 그 공백과 대응만 빼고 뒤의 표시 위치를 당긴다. 원래 인쇄된 공백·붙임표는 유지한다.
   - 전체 범위의 NVM Command 1.0a 93쪽에서 5.3절 본문에 공백 한 줄이 붙기 전에 [../../32-nvm_paragraphs/24-footer_space/design.md](../../32-nvm_paragraphs/24-footer_space/design.md)로 꼬리선과 원문 출처를 확인한다. 표 실패·다단·목록 또는 병렬 배치가 없고 같은 확정 대상 절의 일반 두 줄과 뒤따르는 빈칸 한 줄이면 해당 공백만 별도의 문단으로 보존한다. 원래 두 줄 끝의 인쇄 공백은 지우지 않는다. 이때 꼬리선과 맞춰 본 공백의 줄 식별자가 같아야 한다.
   - NVM Command 1.0a~1.0e 전체 범위에서 표 추출 실패가 없으면 같은 쪽에서 [../../33-nvm_lists/07-tag_items/design.md](../../33-nvm_lists/07-tag_items/design.md)에서 확인한 각 항목을 [../../33-nvm_lists/08-item_slots/design.md](../../33-nvm_lists/08-item_slots/design.md)로 통상적인 줄 묶음과 대응한다. 1.0a·1.0b의 41쪽은 3.2.8절이고, 1.0a~1.0c의 92~93쪽과 1.0d·1.0e의 94~95쪽은 5.2.3절이다. 전부가 같은 확정 대상 절의 문단·목록이고 표식의 충돌·다단·병렬·목록 차단·다른 배경 간섭이 없는 경우에만 한꺼번에 적용한다.
   - 1.0a의 작은 원 일곱 개는 본문보다 3.55~3.57포인트 낮게 인쇄됐다. 같은 쪽의 인쇄 구간·원문 줄과 소속, 표식, 배경 및 기존의 단·병렬 차단을 먼저 확인한다. 41쪽 두 쌍 중 각 첫 기호와 다음 항목의 설명 첫 줄, 92쪽 한 기호와 93쪽 두 기호 각각의 바로 다음 행은 세로 외곽이 겹쳐도 같은 단에 있다. 다단 배치를 판정할 때 이 다섯 쌍끼리의 비교만 건너뛴다. 구간 밖의 다른 글자와의 병렬 관계는 그대로 확인한다. 기호 자체의 외곽·글자 위치는 바꾸지 않는다.
   - 원래 해당 항목을 구성하던 줄만 소비한다. 바꾸는 첫 위치에 인쇄 항목을 원문 순서로 배치하고 그 밖의 묶음과 순서는 보존한다. 같은 줄의 기호가 별도 줄에 있는 경우에도 그 원래 줄을 본문 바로 앞에 둔다. 첫 기호는 인쇄된 문자 그대로 저장한다. 주석과 뒤쪽에서 이어지는 두 줄은 별개로 남기며 별도 줄로 인쇄된 작은 원은 조각을 높이순으로 다시 정렬하지 않고 인쇄 번호순으로 문자·원문 조각·표시를 직접 연결한다. 기호 뒤 원래 공백을 살리고 새 공백은 넣지 않는다. 다른 항목은 통상적인 줄 연결에서 원래 글자 조각과 공백을 보존한다.
   - NVM Command 1.0c~1.2 전체 범위에서 5.2.1.4.1절 또는 5.3.1.4.1절의 명령 더블워드 14가 쪽의 첫 항목처럼 인쇄된 곳을 구별한다. 양쪽이 표 추출에 실패하지 않았고 범위에서 확정된 해당 절이 하나일 때 [../../33-nvm_lists/14-dword_lines/design.md](../../33-nvm_lists/14-dword_lines/design.md)로 두 쪽 인쇄의 연속성과 인용 표제 및 그 아래의 실제 표 후보를 확인한다. 해당 절에 같은 표제의 11행 3열 표 하나가 실제로 배정되어야 한다. 25칸의 표에 첫 행이 머리행이고 세 열의 이름은 STS Value, LBST/ELBST Bit Size, ILBRT/EILBRT Bit Size다. 표 외곽은 해당 표 후보와 일치해야 한다. 배경·다단·병렬·목록 차단이 없고 원래 14. 목록 한 줄과 바로 다음 두 줄이 같은 대상 절의 연속한 두 묶음으로 [../../33-nvm_lists/08-item_slots/design.md](../../33-nvm_lists/08-item_slots/design.md)에 일치하면 이 세 줄을 기호 없는 문단으로 조립한다. 14와 마침표는 그대로 표시한다.
   - NVM Command 1.1~1.3의 원자성, 복사·이름공간, 보호 정보와 마이그레이션, 매체 동작에서 [../../33-nvm_lists/20-ring_items/design.md](../../33-nvm_lists/20-ring_items/design.md)로 대조한 작은 원 항목은 앞선 참조 태그 항목과 같은 방법으로 원래 자리에 놓는다. 해당 판의 확정 대상 절과 인쇄 지문, 기존 읽기 묶음의 자리 전체가 확인될 때에만 원래 문자 o와 그 설명을 한 항목으로 보존한다. 한 쪽에서 확인한 1~6줄을 같은 항목으로 두고 큰 점, 네모, and·then이나 주석, 다른 단의 설명은 이 항목에 넣지 않는다. 이전 판의 기호와 달리 첫 줄에 기호와 설명이 같이 있다.
   - NVM Command 1.0a~1.0e에서 [../../33-nvm_lists/25-early_items/design.md](../../33-nvm_lists/25-early_items/design.md)로 비휘발성 쓰기, LBA 상태 경보와 상태 기술자의 조건을 확인한다. 도입 문단과 첫 항목, 들여쓴 다음 줄의 소속을 대조한다. 현재 구분에서 기호 줄은 목록이며 원문의 두 글자 기호와 일치해야 하고, 다른 줄은 기호 없는 문단이어야 한다. 후보와 재배치 직전에 모두 확인한다. 앞의 원문 자리와 소속·범위 및 차단 조건을 그대로 적용한다. 기호가 없는 도입을 각각 별개의 문단으로, a)~e)는 기호를 포함한 목록으로 둔다. 1.0c 72쪽 끝의 c)와 d)가 연속하므로 다음 쪽의 독립된 Figure 111은 기존 번호 표 경계에서 처리한다.
   - NVM Command 1.0~1.3 아홉 판의 전체 범위에서 참조 태그·초기 조건·작은 원과 명령 더블워드 처리가 끝나면 독립 문단으로 갈라진 목록의 뒷줄을 확인한다. 매개변수·분수·주석 묶음을 더하기 전이며 표 추출에 성공해야 한다. 기호가 있는 한 줄짜리 목록과 바로 뒤의 기호 없는 문단 전체를 뒤에서부터 대조한다. 한 확정 대상 절 소속이며 두 묶음에 다단·병행·목록 차단이나 별개의 배경 경계가 없어야 한다.
   - [../../33-nvm_lists/35-indented_item/design.md](../../33-nvm_lists/35-indented_item/design.md)에서 전체를 확인한 경우에만 문단을 그 앞 목록의 뒷줄로 둔다. 직전 항목의 일부만 건너뛰거나 앞뒤 순서를 바꾸지 않는다. 기호와 원래 문자를 그대로 쓰고 원문 인쇄 조각을 한 줄에 하나씩 보존한다. 낮은 작은 원과 같은 직접 대응 방법을 쓰므로 원래 붙임표 뒤에 공백을 추가하지 않는다. 첫 글자와 목록 종류를 유지하고 이미 한 항목인 곳은 바꾸지 않는다.
   - 1.1~1.3의 쪽 경계에서는 앞선 내어쓰기 처리에서 대조한 기호와 같은 항목의 뒷줄 전체를 쓴다. 하위 항목에서 상위 항목으로 돌아오는 곳의 번호와 접속사, 별도 도입을 원래 순서대로 둔다.

7. 본문 조합 뒤에 분할 전송 도해·바이트 표와 열거형 표의 고립 표제를 한 번 대조한다.
   - 표제 후보는 적격 영역이 없는 번호 캡션 중 Table 양의 번호·줄표·제목을 갖춘 행을 제외한 나머지가 한 줄뿐이고 Figure와 양의 번호·줄표·Large 및 전송 예제 이름이 있는 경우다. 같은 쪽에 참조용 전면 그림이 정확히 하나여야 한다.
   - 이와 별도로 미연결 번호 표제 중 CHUNK_GET request 또는 CHUNK_RESPONSE response의 형식을 가리키는 표제가 한 줄뿐이면 인용문 바로 뒤의 이 표제와 이어진 바이트 표를 확인한다. [../224-_transfer_table/design.md](../224-_transfer_table/design.md)에서 실제 열 위치별 필드와 메시지 이름, 여백 번호·인접 설명을 대조한다. 그림 표제와 같은 쪽에 있어도 각각의 대상과 일치해야 한다.
   - 예약한 SPDM 도해가 있는 쪽에서 외따로 남은 번호 표제 하나가 GET_ENCAPSULATED_REQUEST request message format이면 원문 순서, 문자 ID, 같은 번호의 유일성을 확인해 참조 그림과 함께 보류한다. 앞 도해·표제 문단·뒤 표가 이어지고 모호한 연결이 없을 때 [../../15-spdm_tables/21-encapsulated_turn/design.md](../../15-spdm_tables/21-encapsulated_turn/design.md)에 이 세 요소·원문 줄·두 쪽을 전달한다. 참이면 표제 원문과 표시 매핑을 다음 쪽 요청 표에만 붙이고 그 표의 머리 검토 후보를 갱신한다. 해당 표제의 미연결 지적과 참조용 전면 그림을 회수하고 앞 도해의 원문과 종류 검토는 보존한다.
   - 여백 번호를 대조하는 쪽에서 표 추출이 정상일 때 [../../15-spdm_tables/22-reference_number/design.md](../../15-spdm_tables/22-reference_number/design.md)로 확인되는 미연결 표제도 보류한다. 선행 0을 뺀 같은 번호가 그 한 줄에만 있어야 한다. 전면 참조 한 개와 같은 원문의 독립 표제 문단이 하나씩 있고, 인접 안내문과 표에 미확정·모호한 영역 또는 다른 연결·추출 실패가 없을 때 [../../15-spdm_tables/28-reference_turn/design.md](../../15-spdm_tables/28-reference_turn/design.md)로 두 쪽의 인쇄 문자와 안내 및 실제 칸을 대조한다. 참이면 표제 문단을 다음 쪽의 표제 인용과 표시 매핑으로 옮기고 머리글 검수 근거를 갱신한다. 해당 표제와 전면 참조에서만 발생한 지적을 회수한다. 다른 미연결 줄은 전면 참조와 소속 확인을 남기고 별도 영역 지적을 다시 구성한다. 안내문과 그 지적을 변경하지 않는다.
   - 내용 영역이 없는 표제 전체가 한 줄이며 Table, 0으로 시작하지 않는 양의 ASCII 십진수, LifeCycle Type Table Modification을 일반 공백 하나씩으로 이은 문구와 일치하면 같은 방식으로 후보에 넣는다. 일반 공백으로 끝나도 된다. 제목 문단 다음에 UID와 설명 열을 복원한 표가 있으면 분할 전송 표 대신 [../238-_uid_caption/design.md](../238-_uid_caption/design.md)에 설명, 제목 문단, 표, 원래 제목 줄과 두 쪽을 보낸다. 통과했을 때만 아래 표제 연결을 수행한다.
   - 여백 번호를 대조하며 표 추출이 정상인 쪽에서는 미연결인 각 Table 번호 표제 중 응답 지연·등록 기관·공급자 오류 제목도 확인한다. 같은 쪽의 연결된 표제와 모호한 표제를 포함해 정규화한 표 번호가 일치하는 후보가 해당 한 줄 하나뿐이어야 한다. 대소문자와 구분 기호·번호 앞 0만 다른 경우에도 중복으로 본다. 바로 앞에 표가 오고 뒤에 표제 없는 표가 온다. 등록 기관 표제 뒤에는 두 줄 안내문 한 문단도 반드시 있어야 한다. 위아래 표의 모호한 연결·방향·다른 요소 참조 및 표에 따로 있는 전송·UID 표시를 제외하고 [../271-_numbered_error_table/design.md](../271-_numbered_error_table/design.md)에 앞 표와 표제 문단, 선택적 안내문, 뒤 표, 원문 줄, 양쪽 배치를 넘긴다. 통과하면 안내문을 제자리에 보존하고 아래와 같이 한 줄씩 연결한다.
   - 확인한 흐름도 안에서 보내기와 수신 확인 메시지가 각 세 번이고 큰 SET_CERTIFICATE와 응답 이름이 있거나, 받기와 회신 메시지가 각 세 번이고 큰 MEASUREMENTS와 GET_MEASUREMENTS가 있어야 한다.
   - 그 쪽과 바로 다음 쪽의 요소 순서에서 참조용 전면 그림과 확인한 반복 장식을 제외한다. 표제에 해당하는 한 조각 문단이 하나이고 바로 앞에 설명, 뒤에 이 그림이 있어야 한다. 표 추출 실패, 전면 그림이나 표제를 가리키는 다른 요소가 없어야 한다. [../203-_transfer_caption/design.md](../203-_transfer_caption/design.md)에서 설명·표제·그림과 원문 행·두 쪽·메시지 주제를 대조한다.
   - 통과하면 그림·표의 원문 근거와 불확실 표시는 보존하고 표제와 대응을 맨 뒤에 추가한다. 표제 문단은 소모한다. 실제 표제 하나를 반영할 때마다 해당 행만 미연결 목록에서 빼고 다른 후보의 근거를 갱신한다. 남은 미연결 표제가 없을 때만 참조용 전면 그림도 소모한다. 이 표제에만 붙은 CAPTION_UNBOUND·FIGURE_REGION, 그림 자체의 CAPTION_MISSING 및 사라진 전면 참조만의 SECTION_OWNERSHIP 지적을 회수한다. 미연결 표 제목이 더 있으면 해당 행들로만 FIGURE_REGION의 근거를 다시 묶고 다른 독립 지적은 유지한다. UID 표 또는 번호가 있는 오류 응답 표에서 제목을 연결했다면 다음 단계의 머리행 근거 갱신 대상에 넣는다.
8. 여백 번호 탐지를 켰으면 이웃한 표 쌍을 문서 뒤부터 한 번씩 대조한다. 뒤에 붙은 표제를 먼저 옮겨 그 표가 원래 받을 표제를 가리지 않게 한다.
   - 사이 요소가 두 개 이하이고 앞 표에만 표제가 있으며 두 쪽에서 표 추출 실패가 없어야 한다. 다른 요소가 두 표나 그 사이 요소를 가리키거나 표에 방향 미상·모호한 연결이 있으면 보류한다. [../257-_error_pair/design.md](../257-_error_pair/design.md)에 두 표와 사이의 모든 요소 및 해당 쪽의 배치를 전달한다.
   - 통과하면 마지막 표제 조각과 표시 문자열 및 각 원문 매핑을 앞 표에서 뒤 표로 한 번 옮긴다. 매핑은 조각 위치만 바꾸며 번호 존재 표시도 함께 옮긴다. 두 표의 ID와 셀, 앞선 근거 및 사이 문단을 바꾸지 않는다. 두 표 모두 갱신 대상이다.
   - 이어서 SPDM에서 여백 번호와 무번호 캡션을 모두 허용하고 ERROR response message라는 확정 절이 한 개면 해당 절의 표를 원문 순으로 모은다. 다른 요소가 가리키는 표나 추출 실패·방향 미상·캡션 모호성이 있는 표가 없어야 한다. [../282-_early_error_titles/design.md](../282-_early_error_titles/design.md)에 전체를 전달한다. 쪽 경계 연결에 앞서 실제 다섯 표의 인용과 필드 순서를 확인한다.
   - 확인한 시작 표마다 뒤에서부터 바로 앞 문단을 찾는다. 등록 기관의 앞 문단이 두 줄이면 그 앞의 표제 문단까지 확인한다. 앞쪽에서 표 추출에 실패했거나 표 앞 대상들을 다른 요소가 가리키거나 다단·병렬 배치인 줄이 있으면 보류한다. [../285-_early_error_pair/design.md](../285-_early_error_pair/design.md)에 첫 문단부터 표까지의 모든 요소, 첫 문단의 줄, 기대 문구, 문단과 표의 두 배치 쪽, 문서 ID와 확인한 표기를 넘긴다.
   - 같은 SPDM 옵션에서 위 처리를 마친 뒤 대상인 확정 절의 표를 뒤에서부터 확인한다. 바로 앞 문단이 원문 한 줄이고 바로 이전 쪽에서 끝나며 단·목록 충돌이 없어야 한다. 이미 머리 근거가 바뀐 표, 다른 요소가 가리키는 표나 문단, 추출 실패·방향 미상·캡션 모호성이 있는 표를 제외한다. [../310-_turn_pair/design.md](../310-_turn_pair/design.md)에 앞 문단·표·원래 줄과 두 쪽을 준다. 사본이 있으면 문단과 표를 그 사본으로 교체하고 표 머리 확인 지적의 근거와 후보도 갱신한다. 표의 원래 ID와 쪽 순서를 유지한다. 이 표의 ID를 이후 쪽 연속성 검사에서 구분한다.
   - 위 표제 연결이 되지 않고 문단이 `Timing specification for SPDM messages`이면 같은 위치부터 표 네 개를 확인한다. 표제 쪽부터 여섯 쪽이 모두 있고 표 판독에 실패한 쪽이 없어야 한다. 다른 요소의 참조나 머리 변경이 없는 표이며 방향·표제에 모호함이 없을 때 [../419-_timing_title/design.md](../419-_timing_title/design.md)에 표제 문단·네 표·표제 줄·여섯 쪽을 전달한다. 성공하면 위와 같이 문단을 첫 표의 표제로 옮기고 세 쌍의 원본 표 ID를 차례로 기록한다.
   - 대조를 통과하면 표제 문단만 소모하고 안내문이 있으면 보존한다. 한 문단에서 나눈 안내문의 새 ID가 이미 쓰였으면 둘 다 보류한다. 아니라면 원래 두 줄과 새 첫 줄의 위치로 문단을 등록한다. 갱신한 표는 머리행 지적 갱신 대상에 넣고, 이후 쪽 경계에서 서로 다른 시작 표임을 알 수 있도록 이때 연결한 ID를 따로 기록한다.
   - 7~8단계의 갱신 대상은 최종 상태를 ID별로 보관한다. 지적 초안을 순회해 단일 후보가 그 표 ID를 가진 TABLE_HEADER_CONFIRM의 근거도 갱신한다. 제목을 반영한 표에서 기존 후보와 같은 키의 값만 뽑고, 표의 모든 조각 뒤에 셀 순서대로 각 조각을 더해 근거로 삼는다. 지적 코드·추가 대상·기타 후보는 유지한다.

### 4. 페이지 간 병합

- 확인한 OID 예제는 해당 쪽에서 정의가 완결된다. 경계 양쪽 중 하나가 이 문단이면 병합과 연결 검토를 모두 건너뛴다. 그 앞뒤의 일반 설명끼리 경계를 넘는 경우 기존 연결 규칙을 적용한다.

- 병합 전에 [../../15-spdm_tables/20-part_links/design.md](../../15-spdm_tables/20-part_links/design.md)에 전체 요소와 쪽별 인쇄 구획을 전달한다. 원문과 일치하는 연속 표의 경계에서 앞 표의 마지막 원본 ID와 뒤 표 ID를 대조한다. 머리가 한 행 반복되고 표제는 앞에만 있으며 양쪽 구조와 기존 병합 조건이 맞을 때 쪽 끝 여백과 관계없이 연결한다. 분할로 확인한 경계에서만 마지막 설명과 첫 본문 설명을 같은 행에 넣는다.

- 쪽을 넘겨 붙인 측정 요청 속성 표 앞에서는 병합하지 않는다. 닫힌 머리 한 행을 반복하는 같은 절의 SPDM 표가 통상적인 쪽 끝 위치 조건에 못 미치면 메시지·로그 항목 판정 후 무번호 표제 허용 여부를 확인한다. [../../15-spdm_tables/11-message_continues/design.md](../../15-spdm_tables/11-message_continues/design.md)에 양쪽 요소·쪽·맞닿은 외곽을 전달해 참이면 위치 조건을 보완한다. 표제의 호환성·반복 머리 인용과 열 정렬 조건은 유지한다.

1. 페이지 k의 마지막 대상 요소와 k+1의 첫 대상 요소를 순서대로 비교한다. 번호·표제·머리말·꼬리말·목차는 비교에서 제외한다. 실패 페이지 또는 서로 다른 소속은 병합하지 않는다. 공백뿐인 TextContent 요소는 출력·원문 매핑을 유지하되 이 경계 후보에서 제외한다. 캡션·이미지·남은 native 비공백 문자가 없는 수평/수직 도형 figure도 다음 조건을 모두 만족하면 반복 페이지 장식으로서 경계 후보에서만 제외한다: 폭≥0.5W, 높이≤0.1H, top≤0.1H 또는 bottom≥0.85H이며 구성하는 원래 선 각각이 전체 페이지 또는 해당 홀짝 페이지 모집단에서 max(3,ceil(0.6×모집단크기))회 이상 같은 위치·방향으로 나타난다. 선 비교 키는 페이지 W/H와 bbox 각 좌표를 Python round(value,3)으로 비교한 값 및 orientation이다. 원문 좌표와 figure·영역 요청·지적은 수정하거나 삭제하지 않는다. 빈 도형 근거·래스터 이미지·캡션·본문 문자·other선·비반복 선·큰 본문 그림은 이 예외에 포함하지 않는다. 표의 위치·열·소속·확정성·캡션·반복 머리글 등의 기존 병합 조건은 이후 그대로 적용한다.
   - 위의 번호 목록과 독립 식 또는 그 식과 변수 설명이 쪽 경계에 놓이면 소속과 두 ID를 확인하고 해당 쌍의 CONTINUATION_CONFIRM만 생략한다.
2. paragraph끼리 양쪽 content 조각의 rotation이 모두 0이고 같은 확정 section_id, 마지막 줄 bottom≥0.8H, 다음 첫 줄 top≤0.2H, 왼쪽 차이≤3, 글자 크기 차이≤0.5이고 앞 text가 `[.!?:;]`로 끝나지 않으며 뒤 text 첫 비공백 문자가 소문자이거나 아래의 필드 조건문, 약어 뒤에 이어지는 규격 용어 또는 하이픈으로 나뉜 상태 이름이면 병합한다. 다만 3절의 설명 배경·한 줄 주석 바깥 경계는 페이지가 바뀌어도 넘지 않는다. 그 외에는 분리하고 [../35-_distinct_paragraphs/design.md](../35-_distinct_paragraphs/design.md)에 두 문단과 3절의 뒤 문단별 앞 문단 집합을 전달한다. 독립된 문단임을 확인하면 연결 여부를 따로 묻지 않는다. 이어 아래의 양쪽 정렬 검사를 적용하고 근거가 부족하면 PARAGRAPH_CONTINUATION을 남긴다. 아래의 연속한 순번 또는 글머리표 조건을 만족하지 못한 목록과 수식·각주는 자동 병합하지 않고 아래의 독립된 경계 외에는 CONTINUATION_CONFIRM을 남긴다.
   - 두 쪽의 경계 요소를 골랐을 때 한쪽이라도 한 쪽 안에서 시작·내용·끝이 모두 확인된 설명 배경의 글자를 포함하면 비교를 그만둔다. 한쪽에 표식 대신 본문이 먼저 선택되어도 합치거나 연결 지적을 만들지 않는다. 양옆의 다른 본문도 이 설명을 건너뛰어 합치지 않는다.
   - 같은 확정 절의 미병합 수평 문단에서 양쪽 모두 내용이 확실하고 캡션·다단·병렬 배치 및 목록이 아니면 [../113-_page_paragraphs/design.md](../113-_page_paragraphs/design.md)에 두 쪽 배치·양쪽 줄·반복 구분선 집합을 전달한다. 두 끝 문장과 여유 공간을 확인한 경우에만 연결 검토를 생략한다. 본문과 다른 지적은 바꾸지 않는다.
   - 일반 문단 결합 전에 NVM Command 전체 범위에서 마침표로 끝나는 앞쪽의 마지막 본문과 다음 쪽의 첫 본문을 [../../32-nvm_paragraphs/10-paragraph_turn/design.md](../../32-nvm_paragraphs/10-paragraph_turn/design.md)에 전달한다. 절이 같은 두 문단이 확정된 수평 본문이며 표 실패·배경 경계·단 분리·목록 차단이 없어야 한다. 목록의 마무리와 이미 연결한 문단은 제외한다. 1.2의 37쪽 마지막 처리 조건이 3.3.3.2.1절 인용으로 끝나고 38쪽에서 그림 41을 소개하는 경우에도 표제와 여백을 확인하여 두 문단을 구분한다.
   - 판본·원래 쪽·반복 꼬리선 및 본문 줄, 문자 간격과 표시·원문 매핑을 대조한다. separate이면 문단 두 개를 유지하고 연결 지적만 생략한다. join이면 일반 병합 경로와 같은 방식으로 원래 끝 공백·표시와 두 쪽의 원문 근거를 함께 보관한다. 1.0e의 원자 경계 매개변수 설명과 1.3의 LBA Migration 게시 예가 해당한다. 빈 문자열이면 위의 일반 처리를 유지한다.
   - NVM Command 1.0c의 29~30쪽에서 3.2.3.1절의 b) 한도 항목이 일반 조건으로 연결되면 [../../32-nvm_paragraphs/14-limit_word/design.md](../../32-nvm_paragraphs/14-limit_word/design.md)로 DMRSL의 non-zero를 확인한다. 두 쪽의 인쇄 글자가 직접 한 단어를 이룰 때만 두 부분 사이의 새 공백을 생략한다. 앞의 마침표 문장과 동일하게 전체 범위와 차단 조건을 대조하며, 이미 일반 조건을 통과한 경우에만 적용한다. 목록 표식과 계보는 유지한다.
   - 일반 조건으로 연결하지 못한 NVM Command 본문 두 문단이 바로 다음 쪽에서 대문자 또는 숫자로 계속되면 [../../32-nvm_paragraphs/18-sentence_turn/design.md](../../32-nvm_paragraphs/18-sentence_turn/design.md)에 양쪽 원문과 확정 절 번호를 전달한다. 전체 범위에서 같은 절과 역할이 확인되고 단 분리·목록 차단·표 실패·배경 경계가 없으며 원래 두 문단의 수평 방향이 확인된 경우에만 대조한다. 목록 항목이나 마침표로 끝나는 앞 문단, 이미 연결한 문단은 제외한다. 1.0b의 26~27쪽에서 SDLBA 필드 앞에 걸친 괄호 설명도 같은 본문의 3.2.2절과 원래 네 줄 및 두 줄을 대조한다.
   - 판본과 절, 인쇄 위치와 인용·반복 문구, 두 부분을 이루는 원문 글자와 줄바꿈이 일치할 때만 기존 문단 병합에 합류한다. 앞부분 끝에 직접 인쇄된 공백과 모든 표시 대응·참조를 유지한다. 근거가 부족하면 기존 후속 독립·지적 판정을 바꾸지 않는다.
   - NVM Command 1.0a~1.3의 1쪽 표지와 2쪽 규격 소개 및 1.3의 2쪽 연락처와 3쪽 공지에는 [../../32-nvm_paragraphs/22-front_turn/design.md](../../32-nvm_paragraphs/22-front_turn/design.md)을 적용한다. 기존에 연결하지 않은 앞부분의 별개 보조 문단이며 전체 범위에서 실제 인쇄 위치·원문·여백과 소속이 일치해야 한다. 표 실패나 단·목록 차단·배경 경계, 미상 방향은 제외한다. 근거가 맞으면 두 문단을 유지하며 문단 연결 지적만 생략한다. 기존 표지·고지·이력 제목 및 반복 문단 판정은 그대로 둔다.
   - 같은 1.0a판 93쪽과 94쪽 이름공간 관리 본문에서 꼬리선 윗변과 글자 상자의 아래가 약 0.55포인트 겹친다. 앞의 마침표 문단 대조에서 이 두 줄과 다음 세 줄인 경우는 꼬리선의 실제 네 변과 아래쪽에 따로 보존된 원문 공백, 양쪽 문장의 끝과 시작을 추가로 대조한다. 원문과 위치가 맞으면 두 문단을 따로 유지한다. 일반 반복선에서 93쪽이 빠져도 92·94쪽에서 동일한 반복선이 확인될 때만 93쪽의 실물 네 변과 직접 대조한다. 전역 반복선 목록은 변경하지 않는다.
   - NVM Command 1.0~1.0e의 5.2.3절에서 같은 절의 작은 원 항목이 다음 쪽의 두 줄로 끝나고 네모 항목으로 넘어가는 경우를 확인한다. 전체 범위에서 두 쪽의 표가 정상이고 범위 적용을 마친 같은 확정 대상 절이며 제외 조각·배경의 간섭·다단·목록 차단이 없어야 한다. [../../33-nvm_lists/10-tag_turn/design.md](../../33-nvm_lists/10-tag_turn/design.md)로 앞 항목과 뒤쪽 첫 문단, 바로 다음 네모 및 원문 쪽을 대조해 맞으면 항목의 끝으로 처리한다. 원래 공백과 줄 끝의 문장 부호, 크기, 방향, 인쇄 위치 등 기존 이음 조건을 지키며 앞 항목의 글머리표를 유지하고 원래 두 쪽의 표시·조각·글자 대응을 합친다.
   - 대문자와 번호의 일반 문장 확인으로 연결되지 않고 다음 쪽이 14와 마침표 및 표 설명으로 시작하면 확정 대상 절에서 [../../33-nvm_lists/15-dword_turn/design.md](../../33-nvm_lists/15-dword_turn/design.md)으로 두 요소의 원문 및 문단 상태를 확인한다. 명령 더블워드 2, 3, 14의 열거가 앞쪽 다섯 줄에서 뒤쪽 세 줄로 이어질 때 앞쪽 명령 번호 직전의 인쇄 공백을 보존한다. 표제와 표 자체, 꼬리선 아래의 공백은 해당 문단에 포함하지 않는다.
   - NVM Command 1.1~1.3의 작은 원을 포함한 쪽에서는 [../../33-nvm_lists/22-ring_turn/design.md](../../33-nvm_lists/22-ring_turn/design.md)으로 앞뒤 소속과 원문을 대조한다. 전체 범위에서 두 쪽 모두 표 추출 실패가 없고 유일한 확정 대상 절의 항목과 문단에 다른 배경·다단·목록 차단이 없어야 한다. 1.1의 41쪽과 세 판의 42쪽에서 복사 중단 조건의 경계를 구분한다. 1.1의 106쪽 끝 조건과 다음 쪽 제약, 1.3의 151쪽 끝 네모와 그다음 작은 원도 별개다. 여섯 곳의 앞 항목 뒤에는 새 내용이 시작된다.
   - 1.2의 107쪽 및 1.3의 110쪽 배치 핸들 항목은 첫 세 줄 뒤에 쪽이 바뀐다. 이어지는 두 줄과 그 뒤의 다른 작은 원 항목을 확인한다. 일반 목록 이음으로 결정되지 않아도 앞뒤 인쇄가 맞으면 앞쪽 기호를 보존한 목록 이음으로 처리한다. 각각 426자가 되어야 하고 원문 공백과 두 쪽의 연결 근거가 유지된다.
   - NVM Command 1.0~1.0e의 초기 여섯 판에서 [../../33-nvm_lists/29-early_turn/design.md](../../33-nvm_lists/29-early_turn/design.md)으로 조건과 원래 인쇄를 확인한다. 확정 대상 절 한 곳의 전체 범위에서 한쪽 이상이 목록인 본문을 대조한다. 표 추출 실패와 배경·다단·목록 차단이 없고 양쪽의 항목·문단 근거가 같아야 한다. 도입과 다음 조건, e) 뒤의 결론, 독립 접속어와 다음 항목 등을 구분한다.
   - 1.0b 86~87쪽 5.2.2.1절은 첫 항목의 설명이 여섯 줄에 걸쳐 있다. 다음 쪽의 첫 문단과 그 뒤의 2. 항목까지 차단이 없고 증거가 맞으면 앞의 1.과 다음 쪽의 두 줄을 기존 목록 이음으로 잇는다. 원래 끝 공백과 쪽별 대응, 계보를 유지한다.
   - 같은 쪽에서 목록으로 되돌린 뒷줄은 그 항목의 마지막 줄이 된다. 쪽 경계 비교는 앞 항목의 기호와 뒷줄을 포함한 전체 조각을 사용한다. 뒷줄을 새 독립 문단으로 보고 다음 항목의 참조로 남기지 않는다. 앞뒤의 실제 항목이 다른 경우와 쪽을 넘어 같은 설명이 이어지는 경우를 별도로 대조한다.
   - NVM Command 1.1~1.3의 전체 범위에서 [../../33-nvm_lists/40-recent_turn/design.md](../../33-nvm_lists/40-recent_turn/design.md)으로 확정 대상 절의 목록과 문단을 대조한다. 양쪽에서 표 추출에 성공하고 다단·목록·배경 차단이 없으며 한쪽 이상이 목록인 경우다. 도입과 첫 항목, 같은 단계의 별개 조건 및 상하 단계의 번호, 접속사와 결론은 양쪽 전체가 맞으면 독립한 내용으로 처리한다. 같은 기호나 비슷한 문장만으로 처리하지 않는다.
   - 1.3 72~73쪽 4.1.3.8.2절에서는 Saved 조건이 두 줄 뒤에 쪽을 넘겨 두 줄 더 이어진다. 다음 번호 대신 같은 절에서 그 뒤에 놓인 네 줄의 별도 문단까지 대조한다. 두 쪽에 인쇄된 312자의 목록을 원래 순번과 기호로 잇고 공백을 넣거나 지우지 않는다. 기존 이음과 같은 조각·대응과 계보를 남긴다.
   - 1.1의 73쪽과 1.2의 74쪽에 있는 기본 속성은 앞쪽 두 줄 204자와 뒤쪽 두 줄 115자다. 1.2의 36쪽 MSSRL 조건은 202자와 123자다. 이 세 곳은 뒤쪽의 다음 점인 네 줄까지 대조해 이음 범위를 구분한다. 1.2의 112쪽에서 시작한 추적되지 않은 LBA의 설명은 여섯 줄 558자에 다음 쪽 두 줄 105자를 잇는다. 이어지는 한 줄은 새 조건의 도입이다. 각각 뒤쪽의 첫 문단은 목록의 뒷줄이므로 다음 목록에서 도입으로 참조하지 않는다. 1.1의 38쪽에서 완전히 끝난 목록은 이미 도입과 항목의 관계로 뒤의 독립 문단과 분리한다.
   - 마침표가 없는 참고문헌은 양쪽 문단 첫 줄이 각 쪽에서 위의 3절에 따라 확인된 경우도 검사한다. 같은 확정 섹션에서 번호가 하나 증가하고 첫 줄 왼쪽 차이가 3포인트 이내, 크기 차이가 0.5포인트 이내이며 앞 문단이 오른쪽 공백을 뺀 뒤 (RFC와 한 칸, 0으로 시작하지 않는 ASCII 십진수 1~5자리, 닫는 괄호로 끝나면 분리하고 연결 지적을 생략한다.
   - 대문자로 시작하는 필드 조건문은 [../17-_field_continues/design.md](../17-_field_continues/design.md)에서 판정한다. 원래 위치·소속·배경 경계 조건을 모두 유지한다. 앞뒤가 확정된 문단이며 앞 문단이 단일 줄이어야 한다. 앞 페이지에 있는 동일한 확정 섹션에서 실제 캡션이 없는 한 줄 list만 이름 후보로 전달한다. 이때 굵은 글꼴의 잠정 캡션 표시는 허용한다. 쪽마다 연결 전 다단 분리된 줄 ID를 기록해 이름 후보와 두 문단 모두에서 제외한다. 소문자로 시작하는 원래 병합 조건은 바꾸지 않는다.
   - 대문자로 시작하지만 위 필드 조건문이 아니면 약어에 이어지는 명사를 대조한다. 두 문단 모두 소속이 확정되고 미확정 표시와 캡션이 없고 어느 줄에도 실제 단 분리가 없어야 한다. 원래의 소속·배경·미완 문장·쪽 높이·방향·위치·글자 크기 조건 아래 [../47-_split_term/design.md](../47-_split_term/design.md)에 두 문단의 줄과 앞쪽 너비를 전달한다. 참이면 이어지는 명칭으로 보고 일반 문단과 같은 방법으로 병합한다.
   - 위의 위치·문단 조건을 충족하되 용어 대조가 실패하고 양쪽에 단 분리된 줄이 없으면 [../155-_split_reference/design.md](../155-_split_reference/design.md)에 두 문단의 줄·앞쪽 너비와 모든 절 후보를 전달한다. 참이면 일반 문단과 같은 방법으로 합치고 원문의 공백과 조각별 문자 위치를 보존한다.
   - 위 조건 아래 괄호 속 절 참조도 아니고 두 쪽 모두 표 추출 실패가 없으며 앞 본문 끝과 뒤 본문 시작에 각 경계 줄의 전체 표시가 그대로 있으면 [../245-_split_state/design.md](../245-_split_state/design.md)에 양쪽 줄과 앞쪽 너비, 문서의 한 줄 복합어 집합을 넘긴다. 이 대조가 참일 때만 상태 이름임을 표시해 문단을 병합한다. 이때 하이픈과 다음 글자 사이에는 공백과 삽입 매핑을 넣지 않는다. 원래 두 문단의 모든 글자와 조각을 유지하고 뒤쪽 매핑의 표시 위치와 조각 번호를 앞쪽 본문 길이와 조각 수만큼 늘린다.
   - 같은 전제에서 용어 대조로 이어지지 않았어도 두 문단이 복원한 쪽 경계 배경 쌍의 아래·위에 해당하고 해당 쪽의 실제 줄 ID가 각각 모두 같은 순서로 확인되면 한 문단으로 이을 수 있다. 표·그림·다른 절·불확실한 소속과 다른 단을 넘지 않는다.
   - 앞 문단이 마침표와 If로 끝나고 바로 위 굵은 목록의 이름이 다음 쪽 첫 조건문의 주어로 확인된 경우에만 일반 문단과 같은 규칙으로 잇는다. 목록 자체는 별도 요소로 남긴다. 양쪽 원문 위치와 기존 매핑을 병합 요소에 보존하고 후속 참조는 최종 ID로 연결한다.
   - 같은 쪽에서 표식 줄 다음에 일반 문단 줄을 연결한 목록을 별도로 기록한다. 앞쪽 마지막 요소가 이 목록이고 뒤쪽 첫 일반 문단 바로 다음에 같은 섹션의 목록이 있으면 [../26-_item_continues/design.md](../26-_item_continues/design.md)에 두 요소의 줄, 다음 목록 첫 줄과 두 표식, 다음 목록 항목의 전체 텍스트를 전달한다. 뒤쪽 후보는 첫 조각의 위·왼쪽과 ID 순이다. 세 요소 모두 확정되고 캡션이나 실제 나란한 단이 없어야 한다. 단 분리 표시가 고정폭 식별자 줄의 복원으로 해당 줄 또는 이웃에만 남은 경우는 허용한다. 복원 후에도 같은 높이에 다른 줄이나 배정된 목록이 놓인 경우는 계속 보류한다. 필드 조건문의 단 분리 규칙은 바꾸지 않는다.
   - 쪽을 넘겨 도입하는 하위 목록도 확인한다. 앞 목록과 뒤 일반 문단이 한 줄씩이고 뒤쪽 경계 후보가 셋 이상이면 첫 조각의 위·왼쪽·ID로 정렬한다. 뒤 일반 문단이 첫 요소이고 둘째·셋째가 목록이며 첫 줄이 앞에서 확인한 로마 순번 쌍이어야 한다. 네 요소 모두 같은 확정 섹션에 있고 캡션과 실제 단 분리 표시가 없을 때 [../38-_nested_lead/design.md](../38-_nested_lead/design.md)에 앞 목록 줄, 다음 문단 줄, 하위 첫 줄, 앞 목록 표식을 전달한다. 참이면 왼쪽 정렬은 위 함수의 본문 위치 검사로 대체하고 나머지 병합 조건은 유지한다.
   - 여백 번호를 검출할 때 뒤쪽 첫 문단으로 이어지는 응답 항목도 확인한다. 두 쪽에 표 추출 실패가 없고 같은 확정 절의 한 줄짜리 목록과 한 줄짜리 일반 문단이 각각 불확실 표시와 캡션, 실제 단 분리·병렬 표시가 없고 이전 연결이 보류됐으면 [../219-_measurement_tail/design.md](../219-_measurement_tail/design.md)에 두 요소와 앞뒤 쪽 및 두 행을 전달한다. 참일 때 같은 목록으로 확인하고 이미 들여쓰기와 후속 행 위치를 대조했으므로 하위 목록과 마찬가지로 시작 위치의 일반 조건만 면제한다.
   - 같은 조건에서 앞 항목 두 행과 뒤 문단 두 행으로 나뉜 응답자·요청자 인증 설명은 [../220-_authentication_tail/design.md](../220-_authentication_tail/design.md)에서 여백 번호가 다음 절차로 바뀌는 위치와 행별 들여쓰기를 비교한다. 일반적인 시작 위치 대조를 포함한 다른 경계 검사는 유지한다.
   - 이전 목록이 이어진 항목이고 다음 문단 바로 뒤 목록이 있을 때 같은 사전 조건 아래 UID 사례도 검사한다. 다음 문단의 두 줄이 앞에서 확인된 UID 쌍이고 이전 목록과 다음 목록의 첫 줄은 확인된 로마 순번 쌍이어야 한다. 앞 항목은 단어 경계의 or an 뒤 공백 한 자 이상으로 끝나고 뒤쪽 문단은 AEFHILMNORSX 중 한 글자와 ASCII 대문자 1~9자, 공백과 for 및 공백, 마침표 외 한 자 이상, 마침표와 한 칸 이상, For example, 및 한 칸으로 시작한다. UID의 마지막 공백과 뒤 목록 첫 문자의 번호가 이어지면 일반 문단의 위치·배경·방향 조건을 적용하여 앞 항목의 끝으로 병합할 수 있다.
   - 반환이 참이고 일반 문단과 같은 방향·배경·위치·크기·미완 문장 규칙이 맞으면 앞 목록 종류와 표식을 유지한 채 뒤 첫 문단의 조각을 붙인다. 이때 반복 절 번호로 확인한 항목에도 소문자 시작이나 필드 조건문 검사를 다시 요구하지 않는다. 병합 원본 ID는 순서대로 유지한다. 이때 뒷부분이던 일반 문단에 대한 목록의 참조는 최종 ID 치환 전에 제외한다. 그 다음 목록과 구분하고 다른 참조는 원래대로 치환한다. 이 조건을 만족하지 못한 목록은 아래에서 독립된 다음 요소를 확인한 경우 외에는 CONTINUATION_CONFIRM을 유지한다.
   - 쪽 경계의 두 목록 첫 줄이 확인된 로마 순번 쌍이고 앞 항목이 오른쪽 공백을 빼고 마침표·느낌표·물음표로 끝나면 두 항목을 분리하고 연결 지적을 생략한다.
   - 앞 목록이 확정 섹션의 마지막 항목이고 오른쪽 공백을 뺀 끝이 마침표·느낌표·물음표일 때 같은 쪽의 도입 문단을 찾는다. 양쪽 경계 요소가 확정돼야 한다. 앞쪽 후보를 첫 조각의 위·왼쪽·ID 순으로 정렬하여 마지막이 해당 목록이며 바로 앞에도 목록이 있어야 한다. 목록이 아닌 마지막 요소는 콜론으로 끝나는 일반 문단이다. 그 뒤 모든 항목이 같은 섹션의 목록이어야 한다. 도입 문단과 마지막 두 목록은 모두 그 섹션에서 확정되고 모든 줄이 수평 0도이며 실제 단 분리 표시가 없어야 한다.
   - 도입 문단과 마지막 두 항목이 위 조건을 만족하고 두 항목의 첫 줄이 확인된 로마 순번 쌍이면 반복되는 상위 조건문을 검사한다. 마지막 순번은 도입부보다 36포인트 초과 90포인트 이하만큼 들여 써야 한다. 다음 쪽 첫 문단의 왼쪽은 도입 문단과 차이가 3포인트 이내이고 오른쪽 공백을 빼고 콜론으로 끝나야 한다. 도입 문단은 If와 한 칸으로 시작하고 처음 40자가 다음 문단과 같다.
   - 도입 문단 다음의 첫 항목과 다음 쪽 첫 문단을 제외한 후보 중 첫 조각의 위·왼쪽·ID 순서로 가장 이른 요소가 모두 같은 확정 섹션에서 a. 또는 a)로 시작하는 같은 표식의 목록이어야 한다. 각 첫 조각의 왼쪽 차이는 3포인트 이내이고 앞쪽 a 항목은 도입부보다 12~36.5포인트 들여 써야 한다. 두 항목과 다음 쪽 문단은 모든 줄에 원문 문자가 있고 수평 0도이며 실제 단 분리 표시가 없어야 한다. 다음 쪽 문단과 첫 항목의 경계에서 문자 번호가 이어지면 독립된 조건으로 보고 지적을 생략한다.
   - 마지막 두 항목의 표식이 같은 글머리표(•·◦·▪ 및 위에서 글꼴을 확인한 U+F0B7)이거나 a~z 소문자 한 글자가 하나 증가하고 같은 마침표 또는 닫는 괄호가 붙어야 한다. 두 항목 첫 줄 왼쪽 차이가 3포인트 이내이고 마지막 항목이 도입 문단 첫 줄보다 12~36포인트 들여 써졌으면 목록이 끝난 위치로 본다. 다음 쪽 일반 문단이 도입 문단과 왼쪽 차이가 3포인트 이내이고 양끝 공백을 빼고 대문자로 시작해 마침표·느낌표·물음표·콜론으로 끝나며 모든 줄이 수평 0도이고 실제 단 분리 표시가 없으면 독립 문단으로 보고 연결 지적을 생략한다.
   - 같은 확정 섹션에서 실제 단 분리 표시가 없고 표식이 같은 한 줄 목록 두 개가 이어지면 [../36-_separate_assignments/design.md](../36-_separate_assignments/design.md)에 두 줄을 전달한다. 각각 독립적인 이름과 수치를 갖는 것으로 확인되면 연결 지적만 생략한다.
   - 표식 다음에 본문이 이어진 쪽 끝 목록에서 다음 쪽 높이의 위 20% 안에 시작한 같은 절의 그림이 [../44-_message_flow/design.md](../44-_message_flow/design.md)의 요청·응답 화살표 판정을 통과했고 참조용 이미지가 아니면 [../72-_numbered_example/design.md](../72-_numbered_example/design.md)을 확인한다. 첫 조각의 위·왼쪽·ID 순서로 마지막 비목록 요소와 그 뒤의 모든 항목을 전달한다. 가장 뒤 항목이 해당 목록이고 이 요소들의 줄이 모두 수평이며 실제 단 분리가 없고 개수와 예시 도해가 확인되면 쪽 연결 지적만 생략한다.
   - 번호가 있는 그림이 이어지는 목록도 같은 쪽·위치·정렬 조건에서 확인한다. 앞쪽 마지막 비목록 요소가 문단이고 그 뒤의 모든 목록과 함께 줄의 수평 방향·단 분리 조건이 맞으면 [../156-_listed_figure/design.md](../156-_listed_figure/design.md)에 이 문단·모든 뒤 항목·그림을 전달한다. 메시지 예시가 이미 확인되면 이 검사를 반복하지 않는다. 도해가 참조용 이미지가 아니고 명시한 수량과 이름이 그림에 대응하고 [../14-_source_sequence/design.md](../14-_source_sequence/design.md)로 도입부터 목록 끝까지 원문 번호가 끊기지 않으면 쪽 연결 지적만 생략한다. 목록과 도해는 따로 남기고 그림 종류 확인은 유지한다.
   - 같은 조건의 NVM Command 1.1~1.3에서 복사 보호 처리의 첫 그림인 경우는 표 추출 실패 없이 제5.3.2.5절의 대상 소속이 확정되고 원문의 단·목록 차단과 다른 배경 간섭이 없을 때만 [../../11-nvm_figures/54-copy_pi_end/design.md](../../11-nvm_figures/54-copy_pi_end/design.md)로 앞쪽의 도입과 두 항목을 대조한다. 오른쪽은 원래 번호 표제가 연결된 첫 보호 처리 도해여야 한다. 일곱 줄이 원문 순번으로 이어지고 두 항목이 끝났으면 이 쪽 연결만 독립으로 판정한다. 도해의 종류는 별도 확인 대상으로 유지한다. 이 목록은 다음 그림의 종류가 미확정이어서 일반적인 목록 끝 판정만으로는 구별할 수 없다. 별도의 원문 대조에서 도입과 두 글머리표의 들여쓰기·마침표 및 대응하는 첫 번호 그림을 확인한다. 조립된 그림의 제목과 원문 제목 한 줄의 문자별 대응 및 도입·항목과 제목의 실제 인쇄 지문도 확인한다.
   - 위 도입 문단으로 독립적인 끝을 확인한 목록 또는 표식과 다음 줄이 연결된 앞 목록이 확정 섹션에 속하고 모든 줄이 수평 0도이며 실제 단 분리 표시가 없을 때, 뒤쪽 첫 요소가 표 또는 그림이면 다음 두 가지를 검사한다. 이 경우에도 두 요소를 병합하지 않는다.
   - 앞 목록이 오른쪽 공백을 빼고 마침표·느낌표·물음표로 끝나고 다음 표 또는 그림이 확정되어 번호 있는 캡션이 단일 연결되고 원문 문자가 있는 캡션 조각이 있으면 독립된 도해로 보고 연결 지적을 생략한다. 격자로 읽은 Figure도 허용한다.
   - 뒤쪽 첫 그림이 캡션에 적격 영역이 없어 만든 참조용 전면 이미지라면, 앞 목록은 표식과 다음 줄이 연결된 목록이며 세미콜론으로 끝나고 마지막 줄 아래가 앞쪽 높이의 80% 이상이어야 한다. 전면 이미지를 뺀 나머지 후보를 첫 조각의 위·왼쪽·ID로 비교해 첫 요소가 같은 섹션의 확정된 목록이고 모든 줄에 실제 단 분리 표시가 없으며 위쪽이 쪽 높이의 20% 이내인지 확인한다. [../34-_separate_item/design.md](../34-_separate_item/design.md)에 두 목록 첫 줄을 전달하여 참일 때만 독립된 순번으로 보고 경계 연결 지적을 생략한다. 참조용 그림과 그 지적은 그대로 둔다.
3. 표끼리는 같은 확정 section_id, 같은 열 수, 각 페이지 W로 나눈 열 경계 차이≤0.005이며 기본 위치 조건은 앞 표 bottom≥0.8H, 뒤 표 top≤0.2H다. 양쪽의 번호 있는 캡션 K가 완전히 같고 4단계의 반복 머리글이 일치하며 그 머리글에 unread 셀이 없고 실제 비공백 텍스트가 있으면, 큰 후속 행 때문에 일찍 쪽을 넘긴 경우에도 위치 조건을 대체할 수 있다. 번호 없는 캡션·미독/빈 머리글·다른 번호에는 이 예외를 적용하지 않는다. 비교 bbox는 캡션을 제외한 내용 영역이다. 현재 후보의 종류·격자·캡션 연결이 미확정이면 자동 병합하지 않는다. 아래 캡션 조건도 통과해야 하며, 아래에서 별개의 표로 확인한 경우를 제외하고 하나라도 실패한 같은 섹션의 경계 표는 분리하고 TABLE_CONTINUATION 지적을 남긴다.
   - 같은 확정 섹션에서 두 표의 열 수와 열 위치가 같고 두 표 자체와 캡션 연결, 종류와 격자가 확정됐으며 머리행이 반복되고 두 데이터 경계가 닫힌 경우 [../65-_distinct_algorithms/design.md](../65-_distinct_algorithms/design.md)에 두 표와 N으로 정리한 표제를 전달한다. 별개의 알고리즘 구조이면 두 표를 그대로 두고 이 쌍의 연속성만 묻지 않는다.
   - 여백 번호와 무번호 표제를 허용하는 SPDM에서 두 쪽의 추출이 정상이고 크기가 같으며 위와 같이 격자·표제·소속이 확정되고 경계가 닫혀 있으면 기능 조회 요청·응답을 구별한다. 두 표가 병합되지 않은 11행 4열에 첫 행만 머리로 반복되고 표제가 GET_CAPABILITIES request message format, Successful CAPABILITIES response message format 순서여야 한다. 두 표의 첫 세 행에 병합·내포·누락 없이 같은 머리와 SPDMVersion 설명을 확인하고, RequestResponseCode가 각각 0xE1의 GET_CAPABILITIES와 표 4 요청 참조, 0x61의 CAPABILITIES와 표 5 응답 참조로 다시 시작할 때만 별도 표로 유지하며 연속성 확인을 생략한다.
   - 같은 두 무번호 표제에서 요청만 직전 쪽과 연결되었고 응답은 끝 한 행이 없는 경우도 [../366-_separate_capabilities/design.md](../366-_separate_capabilities/design.md)에 앞뒤 요소와 요청의 끝 쪽 번호를 준다. 표제·머리·닫힌 경계·소속과 판독 조건은 그대로 지킨다. 참이면 두 메시지를 독립된 표로 유지하며 연속성 검토를 생략한다. 응답 뒤에 표제 없이 마지막 크기 한 행이 있는 경우는 별도 바이트 표 연결 조건으로 확인한다.
   - 여백 번호를 검사하는 문서에서 인접한 두 쪽의 크기가 같고 표 추출 실패·방향 미상·표제 모호성이 없으며 양쪽 경계가 닫힌 경우 두 표제와 필드도 비교한다. 앞의 마지막 표와 뒤의 첫 표 및 앞쪽 물리 번호를 [../264-_distinct_errors/design.md](../264-_distinct_errors/design.md)에 전달한다. 각기 다른 오류 응답 표임이 확인된 경우 두 표 자체, 제목·셀·원문, 기존 지적을 보존하고 해당 표 쌍의 연속성만 묻지 않는다.
   - 두 표 모두 앞에서 한 절의 다섯 초기 오류 응답 표와 대조하여 무번호 표제를 새로 받은 별도 시작 표라면 같은 조건에서 분리한다. 병합한 표나 표제 없는 조각에는 이 구별을 적용하지 않는다.
   - 앞쪽 끝 표제를 받은 오른쪽 표는 그 제목이 왼쪽 표의 끝에서 26.616pt 아래에 인쇄되었고(오차 0.01pt와 반올림 1e-9pt) 양쪽의 다른 표제가 모두 확정됐을 때만 별도 시작인지 본다. 위와 같은 닫힌 경계와 추출 조건에 더해 열 경계 배열이 다르고 양쪽 머리행이 첫 행 하나이며 열 수가 달라지거나, 네 열의 첫 필드가 KeySchedule structure의 AlgType에서 Successful ALGORITHMS response message format의 SPDMVersion으로 바뀌어야 한다. 이전 쪽에서 이어진 왼쪽 표는 마지막 조각의 아래 변을 기준으로 한다. 기존에 보류한 경계와 표제 없는 조각은 그대로 검사한다.
   - 위의 기본 위치와 같은 번호 캡션을 이용한 조건 이외에, 앞쪽 번호 있는 Table과 뒤쪽 캡션 없는 표가 같은 열 위치·소속·반복 머리행을 갖고 양쪽이 확정되어 있으며 두 경계선이 모두 닫혔을 때도 큰 행을 확인한다. [../27-_row_overflows/design.md](../27-_row_overflows/design.md)에 앞뒤 표, 앞 표의 마지막 조각 아래 좌표와 쪽 높이, 뒤 표의 가로 경계 좌표와 쪽 높이를 전달한다. 참이면 기본 위치 조건을 대신한다. 머리행 제거 및 행 연결은 4·5단계를 따른다.
   - 여백 번호를 검사하는 분할 전송 확인 응답에서는 앞쪽 끝이 기본 위치나 큰 행 조건 밖이어도 대응 필드를 점검한다. 같은 크기의 두 쪽에서 같은 확정 절·열과 반복 머리행에 양쪽 경계가 닫혀 있고 불확실 표시가 없다. 앞쪽이 이미 병합되지 않았고 번호 있는 표제는 앞쪽에만 있어야 한다. [../204-_chunk_ack/design.md](../204-_chunk_ack/design.md)에서 필드 이름·바이트 위치·설명과 양쪽 표 크기가 일치하면 위치 조건만 대신한다. 반복된 머리행의 원문은 유지한다.
   - 여백 번호를 판독하는 SPDM의 같은 크기 쪽에서 소속·열 정렬·경계 닫힘을 확인하고 확정된 대상 표가 한 행의 머리를 반복할 때, 앞 표가 기본 위치에 못 미치고 위 큰 행 규칙에도 해당하지 않으면 바이트 필드의 위치를 대조한다. 뒤 표에 별도 표제나 병합이 없어야 하며 양쪽 모두 추출 실패·연결 관계·미확정 표시가 없어야 한다. 앞쪽의 인쇄 번호가 실제 번호와 같아야 한다. [../328-_message_continues/design.md](../328-_message_continues/design.md)에 앞뒤 표 본문·앞 표의 정규화한 표제 또는 없음·앞쪽 끝 좌표·뒤 원문 쪽과 행 좌표 목록을 준다. 참이면 위치 조건만 보완한다. 실제 원문과 앞 표제 및 병합 이력, 반복 머리 근거를 기존 표 병합과 같은 방식으로 유지한다.
   - 위에서 바이트 필드의 위치가 이어지지 않아도 판독 조건이 같은 SPDM의 두 표는 [../382-_entry_continues/design.md](../382-_entry_continues/design.md)에 두 요소와 해당 원문 쪽, 앞 표의 아랫끝 및 다음 쪽 표의 행 경계를 전달한다. 측정 로그 항목의 원문과 전체 필드, 여백 번호가 이어지고 첫 데이터 행만으로 앞쪽의 실제 남은 공간을 넘을 때도 같은 방식으로 위치 조건을 인정한다. 반복 머리글은 한 번만 출력하고 두 쪽의 원문 근거를 유지한다.
   - 위 검사에서도 연결할 수 없고 SPDM 협상 요청의 표제가 있는 경우 같은 인자 순서로 [../415-_algorithm_continues/design.md](../415-_algorithm_continues/design.md)에 전달한다. 앞뒤의 이중 테두리와 필드 열 개, 전체 원문과 여백 번호까지 맞고 뒤의 첫 데이터 행이 앞쪽에 들어가지 않을 때만 위치 조건을 인정한다.
   - 기본 판정에서 병합되지 않은 오류 응답 표는 여백 번호를 검사하고 양쪽 표 추출에 성공했을 때에만 이어서 확인한다. 같은 크기의 연속 쪽과 확정 절의 대상 표다. 양쪽이 닫혀 있고 머리행 하나가 반복돼야 한다. 불확실·관련 요소·표제 중복·방향 미상·연결 모호성이 없고 앞에만 표제와 그 근거가 있어야 한다. [../260-_error_continues/design.md](../260-_error_continues/design.md)에 양쪽 표, 앞쪽 표시 표제와 마지막 하단, 공통 너비·높이, 각 열 위치와 뒤의 모든 행 위치를 전달한다. 오류 코드 순서, 응답 지연·등록 기관·공급자 필드 중 해당하는 구조와 남은 공간이 일치할 때만 기존의 위치와 열 차이 조건을 대신해 병합한다. 이미 이어진 표라면 누적된 전체 행을 대조하고 뒤쪽의 첫 머리는 원문 근거로 보존한다.
   - 번호를 둔 오류 코드·응답 지연 표의 끝인 경우 이웃 표의 인용도 확인한다. 응답 지연 표 앞에는 해당 쪽의 다른 요소가 코드 표 하나뿐이어야 한다. 누적한 오류 코드 표의 마지막 조각 뒤에는 같은 쪽의 나머지 한 표 또는 나머지 요소가 없을 때 바로 다음 쪽의 첫 표가 온다. 추가로 보는 쪽은 판독·표 추출이 성공하고 같은 크기여야 하며, 다른 참조나 모호한 배치가 없는 표만 비교한다. [../277-_cited_error_end/design.md](../277-_cited_error_end/design.md)에 경계의 두 표, 이웃 표와 앞쪽 번호를 넘긴다. 이 대조도 통과하면 위의 오류 응답 연결 검사에 인용 확인을 표시하고 반복 머리행과 첫 데이터 행을 함께 놓을 공간으로 비교한다. 나머지 조건과 보류된 경우의 기존 기준은 바꾸지 않는다.
   - 기본 위치와 위의 큰 행 기준에 해당하지 않고 같은 크기의 두 쪽에서 앞쪽까지 두 쪽 이상 이어진 표도 확인한다. 같은 확정 절·열·반복 머리행·닫힌 경계이고 앞의 번호 없는 캡션 하나만 있으며 두 표 모두 불확정 표시가 없어야 한다. 앞쪽 표의 아래가 쪽 높이의 60% 이상이고 뒤쪽 표의 위가 쪽 높이의 15% 이내여야 한다. 실제 반복된 구분선과 [../95-_timing_continues/design.md](../95-_timing_continues/design.md)에서 두 대기 시간 행의 관계와 남은 높이를 확인한 때만 위치 조건을 대신한다. 머리행은 반복 근거로 두고 두 데이터 행은 구별한다.
   - 위에서 여섯 쪽을 대조한 시간 표의 원본 ID 쌍에는 별도로 앞쪽 아래의 비율을 요구하지 않는다. 이미 병합한 표에서는 마지막 원본 ID를 쓴다. 머리 한 행이 반복되고 양쪽의 가로선이 닫힐 때만 위치 판정을 대신한다. 소속·열·캡션 호환성 등 다른 병합 검사는 유지한다.
   - 보조 자료에서는 개정 이력 표만 별도로 판정한다. 앞쪽 경계 후보가 제목과 표 두 개뿐이고 다음 쪽 첫 요소가 표여야 한다. 셋 모두 섹션이 없고 frontmatter·auxiliary 소속이며 종류·캡션 연결·형상이 확정되고 캡션이 없어야 한다. 제목은 가로 방향의 원문 조각 하나로 된 문단으로, 공백을 정리한 문구가 Change History와 일치한다. 제목 좌우가 표의 폭 안에 있고 제목 아래부터 표 윗선까지는 0~18포인트다.
   - 두 표는 열 경계 차이 기준을 만족하고 머리행이 반복되며 양쪽 경계선이 모두 닫혀야 한다. 앞 표 아래가 쪽 높이의 60% 이상이고 뒤 표 위가 쪽 높이의 10% 이하다. 뒤 표 첫 데이터 행 높이와 앞 표 아래 좌표의 합이 앞쪽 높이에 (1 - 뒤 표 위 좌표 / 뒤쪽 높이)를 곱한 값보다 커야 한다. [../29-_revision_history/design.md](../29-_revision_history/design.md)가 참일 때만 섹션과 기본 위치 조건을 대신하고 4·5단계의 반복 머리행 원문 및 병합 계보 처리를 따른다.

   | 앞·뒤 캡션 | 추가 조건 |
   | --- | --- |
   | 모두 있고 K가 모두 존재 | K가 완전히 같음. Figure 1과 Table 1, Table 01과 Table 1은 다름 |
   | 모두 있고 K가 모두 null | N(caption.text)가 같고 아래의 연속 근거가 있음 |
   | 뒤 캡션 없음 | 앞 캡션 유무와 무관하게 연속 근거가 있음 |
   | 앞 캡션 없음·뒤 캡션 있음, 또는 K 존재 여부가 다름 | 자동 병합하지 않음 |

   연속 근거는 4단계의 반복 머리글 일치 또는 5단계의 열린 행·셀 조건 충족이다. 판정은 행·셀을 바꾸기 전에 수행한다. 번호 없는 캡션의 제목이 다르면 열 배치·반복 머리글이 같아도 병합하지 않는다.
4. [../184-_repeated_headers/design.md](../184-_repeated_headers/design.md)에 두 표를 전달해 반복 머리행 수를 구한다. 같은 위치가 양쪽 모두 미독이어도 반복으로 보지 않는다. 양수일 때만 반복 머리글로 인정한다. 병합이 확정되면 뒤 표에서 해당 행 전체를 제거하고 모든 원문 조각을 Fragment.role=repeated_header로 보존한다. 병합한 표에는 0부터 이 수만큼의 연속한 머리행 번호를 쓴다. 추정한 머리행이 없거나 세로 병합으로 원 추정보다 더 많은 행을 제거하면 TABLE_HEADER_CONFIRM을 남긴다. 반환값이 0이면 어느 행도 제거하지 않고 앞 표의 머리행을 유지한다.
5. 앞 표 마지막 행의 아래, 뒤 첫 비머리글 행의 위에 각각 폭의 95% 이상을 덮는 수평 선이 없고 양쪽에서 각각 해당 행에 시작하는 칸이 모든 열을 덮고 양쪽 셀의 column·colspan이 같으며 rowspan=1이면 같은 행·셀로 병합한다. 셀 text는 줄 연결 규칙으로 합치고 원문 매핑을 이동한다. 한쪽 unread면 병합 셀도 unread이며 추출된 원문은 fragments에 남긴다. 양쪽 선이 모두 닫힌 경우에는 반복 머리행을 확인한 뒤 [../22-_closed_row_continues/design.md](../22-_closed_row_continues/design.md)가 참일 때만 같은 결합을 적용한다. 이 조건들이 안 되면 행을 이어 붙이되 열린 선이 한쪽에만 있으면 TABLE_ROW_CONTINUATION 지적이다.
6. 표 행을 이어 붙일 때 뒤 row는 앞 행 수에서 제거한 머리글 수·합친 행 수를 반영해 이동한다. nested_table_ids는 원문 순서로 보존한다. 출력 caption과 caption.text 매핑은 앞 표의 것만 유지한다. 뒤 캡션은 같은 내용이어도 role=evidence의 원문 조각으로 보존하며 뒤 caption.text 매핑은 출력에 합치지 않는다. K가 같은데 N(caption.text)가 다르면 CAPTION_VARIANT 지적을 남긴다.
7. 병합 결과 ID="merged:"+H({doc_id,kind,source_ids}). source_ids는 이미 병합된 입력의 원래 source_ids를 펼친 순서다. 원래 요소는 별도 출력하지 않으며 모든 fragments·maps·근거를 새 요소에 보존한다. 후속 페이지와 다시 비교해 더 긴 병합을 만들고 페이지 수를 넘으면 종료한다.

### 5. 최종 반환·오류

- PageData.target은 target/auxiliary 섹션의 직접 내용 범위·포함한 부속 내용과 겹치거나 범위 판정 불가이면 true다. ancestor만 있다는 이유로 그 장 전체를 포함하지 않는다. 추출 결과가 빈 페이지도 동일하게 판정한다. 전체 문서는 모든 페이지 true다.
- 요소가 삭제·병합된 뒤 related_ids·중첩 참조를 최종 ID로 치환한다. 1대다 치환이 필요한 참조는 모두 남기고 REFERENCE_EXPANDED 지적을 만든다. section.parent_id·nested_table_ids는 비순환이어야 한다. related_ids의 양방향 연결은 허용한다.
- sections는 앵커 순서, elements는 (첫 page,top,left,id), asset_requests는 (page,bbox,asset_id), issues는 id순으로 반환한다. source의 지적과 새 지적은 동일 ID·내용만 중복 제거한다.
- 메모리 지역 상태만 사용한다. 형상·소속·병합 불확실은 Issue와 uncertain, 입력·내부 자료 계약 위반은 StructureError다. 함수가 반환한 뒤 check_document에서 무결성을 확인한다.

ParsingRules의 타입·정규식 그룹 수·bool 필드를 첫 입력 검사에서 함께 검증한다. 위반은 StructureError("INVALID_INPUT",{path:"rules",reason:"RULES"})다. 규격명에 따른 추가 숨은 분기를 두지 않는다.

### 셀·본문의 방향과 원문 매핑

1. 셀의 소유 문자 배정과 중첩 표 문자 제외를 먼저 끝낸다. 빈 셀은 기존 empty 계약을 따른다. 이때 채울 문자 집합은 페이지 Line.chars의 ID로 역색인하며 같은 ID는 한 번만 사용한다.
2. 배정된 문자의 rotation이 같은 하나의 확정값이면 build_lines로 셀 안의 줄을 만든 뒤 아래의 조건에 따라 같은 행의 순서를 복원하고 [../24-_join_content/design.md](../24-_join_content/design.md)로 연결한다. 방향이 90도인 제목의 글자는 원문 아래→위, 제목의 복수 줄은 읽기 좌표 v순으로 결합한다. 셀 bbox·행/열·span은 원문 격자 좌표를 유지한다. 270도·180도도 [../../05-text/01-build_lines/design.md](../../05-text/01-build_lines/design.md)의 좌표를 적용한다.
   - 미독·빈 셀은 기존 규칙을 유지한다. 연결할 문자가 전부 0°이고 첫 행이 아닌 rowspan=colspan=1 셀이며 굵은 글꼴(글꼴 이름에 대소문자 무관하게 bold 포함)이 없어야 한다. 부모 표가 있는 중첩 표나 자식 표가 있는 셀에는 적용하지 않는다.
   - 이 조건을 모두 만족하면 [../13-_region_identifier_lines/design.md](../13-_region_identifier_lines/design.md)에 해당 셀에서 만든 줄만 전달한다. 다른 셀의 문자와 페이지 전체의 줄은 후보에 넣지 않는다. 행 순서가 같거나 문자가 연속되지 않는 경우에는 기존 조각을 유지한다. 수정한 셀의 원문 위치와 텍스트 매핑은 다른 셀을 참조하지 않는다.
   - 셀에 배정된 줄을 격자 순서대로 먼저 구한다. 행·열 병합이나 자식·부모 표가 없는 첫 행 이외의 수평 셀에는 글꼴 굵기와 무관하게 식별자 복원 전에 [../21-_cell_note/design.md](../21-_cell_note/design.md)를 적용한다. 같은 열의 미병합 첫 행이 판독 가능하고 한 줄인 경우만 제목으로 쓴다. 번호가 확인되면 그 문자만 뺀 셀에서 줄을 다시 만들고 나머지 처리를 진행한다. 번호의 문자 ID·원래 쪽과 좌표·글자·방향은 해당 셀 끝에 별도 evidence 조각으로 남긴다. 본문 매핑과 머리행 판정에 쓰는 원문은 서로 구분하며 후자는 모든 글자를 유지한다.
- NVMe-MI 전체에서 표 검출에 실패하지 않은 쪽의 확정된 2열 최상위 표가 `Figure 65: AE Occurrence Specific Info Data Structure `에 연결되고 둘째 열 이름이 Description이면 하위 표가 없는 첫 행 첫 열의 줄과 연결 결과를 [../475-_event_id_header/design.md](../475-_event_id_header/design.md)에 보내 합성 공백을 판정한다. 반복 머리와 쪽 경계는 일반 병합을 따른다.
- 위 명령 첫 더블워드에서 원문 전체의 대조를 통과한 비트 열은 첫 행 이외의 단독 수평 칸에 한해 [../435-_dword_range/design.md](../435-_dword_range/design.md)에 줄 연결 결과를 전달해 범위 숫자 안의 합성 공백만 구별한다. FUSE 안쪽 마지막 행 첫 열에 든 작은 공백 한 자는 원래 문자와 위치가 같은지 확인해 위 번호와 같은 방식으로 셀 끝에 evidence로 남긴다. 다른 공백과 코드의 매핑은 바꾸지 않는다.
   - 모든 절을 처리하는 NVMe Base에서 표 후보 추출이 정상인 쪽은 판독한 수평 셀 중 부모 표나 해당 셀 안에 든 자식 표, 분리한 주석, 첨자 전용 조합이 없는 경우에 [../325-_cell_changes/design.md](../325-_cell_changes/design.md)에 셀의 전체 문자·조합 결과·셀 외곽과 해당 쪽을 전달한다. 확인한 변경 표시의 근거만 셀의 기존 조각 뒤에 순서대로 덧붙인다. 표제·셀 텍스트·좌표·매핑과 판독 상태 및 미확정 여부를 유지한다.
   - 같은 조건의 쪽에서 캡션이 없고 다른 캡션의 연결 대상이 아닌 독립된 네 획의 여백 막대를 보류한다. 직접 대상인 같은 절의 확정된 최상위 표가 먼저 나오면 셀 근거를 모은 뒤 [../372-_table_bar/design.md](../372-_table_bar/design.md)에 쪽·막대 획·표 외곽·셀별 변경 근거와 다른 영역 및 절 제목의 외곽을 전달한다. 안쪽 표가 있다면 모두 종류와 격자가 확인된 표여야 한다. 안쪽 표뿐 아니라 그 표를 담은 바깥 셀 전체도 장애물에 넣어 표시의 세로 범위가 해당 셀에 닿으면 보류한다. 일치한 막대의 위치는 표에 원문 근거로 추가하고 그 막대만 별도 그림과 그림 종류 확인에서 제외한다. 모든 표를 처리한 뒤 남은 그림의 종류 확인을 원래 순서로 기록한다.
   - 위와 같은 셀의 마지막 줄은 [../374-_border_changes/design.md](../374-_border_changes/design.md)에 원래 셀 문자·조합 결과와 검출 셀·세로선·쪽을 전달해 대조한다. 세로선별로 별도 근거를 보류하고 일반 셀 근거와 함께 같은 소속·높이·간섭 조건을 확인한다. 이때만 표의 아랫끝을 실제 밑변에 맞는 막대 끝까지 대조한다. 대응이 유일하게 확정되면 그 셀에 두 표시의 원래 위치를 덧붙인다. 같은 그림 인용 쌍에서 한쪽을 두 줄에 인쇄했다면 한 셀의 세 위치를 대조하고, 잘린 밑줄이 확인되면 세 위치를 함께 덧붙인다. 저장하는 표와 셀의 경계는 바꾸지 않는다.
   - 자동 전원 상태 전환 자료 구조의 독립된 5행 2열 표에서 Bytes와 Description, 07:00·15:08·생략 행·255:248을 확인한다. [../495-_transition_marks/design.md](../495-_transition_marks/design.md)에서 첫 두 상태의 인용을 각각 확인한다. 두 행에서 하나씩만 일치하고 다른 미결 근거가 없을 때 양쪽의 변경 획을 원래 행 순으로 막대와 대조한다. 어느 한쪽만 확인되면 두 칸 모두 보류한다. 마지막 상태에 따로 그린 막대는 독립해서 처리한다.
   - Underlying Fabrics Transport Entry Data Structure의 독립된 8행 2열에서 Bytes와 Description, 255:00부터 575:517까지 일곱 필드의 위치를 대조한다. [../499-_port_marks/design.md](../499-_port_marks/design.md)에서 513:512·514·515의 인용과 인쇄 획을 찾고, 같은 번호를 확인한 세 행이 한 번씩 있으며 다른 미결 근거가 없을 때만 막대 전체를 대조한다. 514는 기존 근거를 사용하고 나머지 두 칸에만 근거를 더한다. 516의 한 줄 표시는 따로 처리한다.
   - 최상위의 로그 식별자 표에서 보조 도형 없이 표 외곽만 있고 절 소속이 확실하면 머리와 칸을 정리한 뒤 [../496-_scope_changes/design.md](../496-_scope_changes/design.md)에서 여섯 열과 끝 행 주석의 변경 획을 확인한다. [../497-_scope_bars/design.md](../497-_scope_bars/design.md)에 다른 영역과 절 제목도 넘겨 왼쪽에 가까이 인쇄된 변경선 세 개가 그 획에만 대응하는지 대조한다. 세 곳 모두 맞을 때 원래 표 외곽 뒤에 막대 위치를 근거로 남긴다. 그림 검출의 허용차, 인용의 직접 문자와 셀 안의 근거는 그대로 둔다.
   - 첨자 배경을 확인한 표에서 주석 번호가 없고 첫 행·병합·중첩에 해당하지 않는 수평 본문 셀에는 [../55-_script_cell/design.md](../55-_script_cell/design.md)로 전체 원문자를 전달한다. 결과가 있으면 그 본문·조각·매핑을 쓴다. 이때 배경 없이 같은 방식으로 조판한 첨자도 복원한다. 같은 셀 조건에서 첨자 배경이 없으면 [../225-_printed_time/design.md](../225-_printed_time/design.md)에 전체 원문자를 전달한다. 시간 등식 자체가 확인된 경우에만 같은 복원을 시도한다. 그 밖에는 일반 셀의 줄 연결을 적용한다.
   - 여백 번호를 확인하는 SPDM에서 표 추출 실패가 없고 앞 첨자 처리가 적용되지 않은 같은 조건의 본문 칸은 [../359-_ct_text/design.md](../359-_ct_text/design.md)로 별도 대조한다. 열이 넷인 표의 쪽 연결 전 물리 행 번호가 1·3·6일 때만 적용한다. 머리행은 0번이며 앞쪽에서 분리된 세 행의 유무에 따라 같은 필드가 다른 행에 놓일 수 있다. 마지막 열 머리 이름이 Description이고 두 번째 열이 Field일 때 현재 쪽·설명 칸 위치·전체 문자를 준다. 성공하면 본문과 조각 및 매핑을 함께 사용한다. 앞뒤 표를 연결할 때 첫 행의 실제 인쇄 순서 조건은 바꾸지 않는다.
   - 일반 셀의 줄 연결 전 [../62-_inline_spacing/design.md](../62-_inline_spacing/design.md)으로 각 줄에 속한 코드 배경을 다시 대조한다. 2절에서 모서리와 직각을 확인한 한 줄짜리 작은 셀 배경 중 비공백 문자가 모두 Consolas인 경우와 여덟 획과 고정폭 글자를 대조한 높은 배경을 모은다. 중첩 후보를 원래 칸으로 돌려놓은 경우에도 확인된 배경마다 중심이 안과 경계에 있는 비공백 문자 ID를 모은다. 대문자 여섯 글자와 더하기 기호의 부분 글꼴 접두사를 허용한다. 셀 안에서 사방 3포인트 허용차 내에 배경이 들어가고, 줄 하나에 그 배경의 원래 비공백 문자 모두가 있어야 한다.
   - 필드 참조의 점 다음 공백은 줄 안의 두 배경과 이름을 대조한 결과를 사용한다. 같은 방식으로 본문과 표에서 등장하는 표기가 있으므로 표 안이라는 표시를 전달한다. 중첩 칸 복원의 연결어 판정은 그대로 둔다.
   - 표 후보 판독에 성공한 쪽의 종류가 확정된 표에서 읽을 수 있는 수평 한 열의 셀만 검사한다. 세로 병합은 허용한다. 첫 행, 문자의 과반이 굵은 칸, 셀 안의 중첩 표와 그 부모 칸, 식별된 주석 번호 또는 별도 첨자 판독 결과가 있는 칸은 기존 처리를 유지한다. 소속 미확정 여부와 표 내용 판정을 구분하며 이 절차로 소속이나 지적 상태를 바꾸지 않는다. 셀에서는 in_cell을 참으로 전달한다.
   - 이진수 설명의 `0s`와 `1s`가 같은 줄에 있을 때 숫자 배경이 만든 두 삽입 공백도 이 호출로 함께 대조한다. 실제 원문 공백과 문자 위치는 유지한다.
3. None 또는 서로 다른 방향이 한 셀에 있으면 value_state="unread",text=null,maps=()로 두고 build_lines의 각 fragment를 role=evidence로 보존한다. 해당 표 uncertain=true와 CELL_TEXT_ORIENTATION 지적을 만든다. 자동으로 셀을 추가 분할하거나 방향별 문자열을 임의 순서로 붙이지 않는다. 서로 다른 셀의 방향 차이는 허용한다.
4. 표 밖의 rotation=None Line은 한 Line당 paragraph로 보존하고 uncertain=true로 둔다. 이 경우 join_lines를 호출하지 않고 그 Line의 text·fragment·maps를 그대로 사용한다. list·footnote·math·캡션·제목으로 자동 분류하지 않는다. 원문 단계 TEXT_ORIENTATION 지적을 유지하며 check_document가 UNRESOLVED_STRUCTURE를 추가한다.
5. 지원 방향의 표 밖 줄은 같은 방향끼리만 구성한다. 페이지 간 문단 자동 병합은 rotation=0만 허용하고 다른 방향의 경계 후보에는 기존 CONTINUATION_CONFIRM을 남긴다. 표의 페이지 간 병합은 정렬된 셀 text·span을 대조하므로 각 셀의 회전 방향 자체가 병합 금지 조건은 아니다.

### 지적 생성표

각 표 행의 생성 단위마다 Issue 하나를 만든다. `evidence={stage:"compose",fragments:[...],candidates:[...]}`이며 추가 자유 키는 없다. candidates는 아래 정확한 표현으로 만든 뒤 C 바이트 오름차순으로 정렬하고 중복 제거한다. fragments도 C 바이트순으로 정렬·중복 제거한다. targets는 fragments에서 뽑은 {page,bbox} 위치와 명시된 참조 ID의 {id}를 합쳐 Issue 공통 계약으로 정렬한다. 텍스트 조각은 생성 시점의 원문 Fragment 전체이며 role=evidence로 복사한다. 위치가 없는 HeadingHint는 후보만 남기고 targets에 {page:1,bbox:null}부터 {page:n,bbox:null}까지 넣는다. 다른 값은 원문 데이터에서 그대로 복사하고 추측 값·예외 repr를 넣지 않는다.

- 표 후보: {page,bbox,cells}; cells는 TableCandidate의 원래 배열 순서다.
- 그림 후보: {page,bbox,image_ids:ID순,edges:Edge 전체를 C순 정렬}. 확정 그림 내부 문자는 수집하지 않는다.
- 캡션/일반 Line: Line 전체의 정규 JSON. Hint·HeadingHint·Section은 각 자료형 전체다.
- 요소 후보: {id,kind,section_id,ownership,fragments,caption,content,uncertain}; 생성 시점의 Element에서 이 키만 복사한다. 아직 요소 ID가 없는 영역은 먼저 일반 요소 ID 계산식으로 ID를 정한다. 지적을 제외한 값이므로 해시 순환은 없다.
- 원문 조각을 갖지 않은 표·그림·셀 후보는 {page,bbox,char_ids:[],raw_text:"",role:"evidence",rotation:null}을 위치 근거로 만든다. 섹션은 anchor, Line은 fragment, 요소는 fragments와 셀 fragments, Hint는 line_id의 Line.fragment 또는 page 전체 위치를 사용한다. page 전체 위치는 targets의 bbox:null로 표현하고 유효하지 않은 Fragment를 만들지 않는다.
- 표의 셀 방향 지적은 해당 셀 문자 Line.fragment들을 모두 근거로 사용한다. REFERENCE_EXPANDED는 원래 참조를 가진 요소의 fragments와 source_id를 대상으로 한다.
- CONTENT_OVERLAP에서 남길 후보는 위 요소 후보를 C로 직렬화한 값이 가장 작은 하나로 정한다. 버린 후보의 원문·내용은 candidates에 모두 보존한다.

| 코드 | 발생 단위 | candidates의 항목 | 고정 message |
| --- | --- | --- | --- |
| HEADING_CONFLICT | 같은 번호·페이지·line_id인 단서 묶음 | Hint 전체 | 본문 제목과 보조 제목 근거가 일치하지 않습니다. |
| HEADING_AMBIGUOUS | 같은 번호에 대응하는 서로 다른 본문 위치 묶음 | Hint 전체 | 같은 섹션 번호의 본문 위치를 하나로 정할 수 없습니다. |
| HEADING_UNLOCATED | 본문 앵커 없는 번호 북마크 하나 | HeadingHint 전체 | 번호가 있는 북마크의 본문 위치를 찾을 수 없습니다. |
| SECTION_PARENT | 부모를 확정하지 못한 섹션 하나와 부모 후보들 | Section 전체 | 섹션의 상위 경로를 확정할 수 없습니다. |
| SECTION_OWNERSHIP | 소속 충돌 요소 하나와 겹친 제목·미확정 구간의 단서들 | 요소 후보·Hint 전체; 미배치 북마크 구간은 원래 HeadingHint 전체도 허용 | 요소의 소속 섹션을 확정할 수 없습니다. |
| TABLE_OVERLAP | 2절 2단계 충돌 연결 성분 하나 | 표 후보 | 겹치는 표 후보의 경계를 확정할 수 없습니다. |
| TABLE_GRID | 격자 실패 표 하나 또는 정상 격자에 빈 칸이 남은 표 하나 | 표 후보 | 표의 행과 열 격자를 완전히 구성할 수 없습니다. |
| TABLE_LAYOUT_CONFIRM | 텍스트 정렬로 추가한 표 후보 하나 | 표 후보 | 텍스트 배치로 추정한 표의 구조를 확인해야 합니다. |
| ELEMENT_KIND_CONFIRM | 종류 미확정으로 남긴 표·그림 영역 하나 | 표·그림 후보 | 영역의 표 또는 그림 종류를 확인해야 합니다. |
| CAPTION_AMBIGUOUS | 캡션↔영역의 적격 연결 그래프에서 동률 또는 다중 제안이 있는 연결 성분 하나 | 표·그림 후보와 캡션 Line 전체 | 캡션과 내용 영역의 연결을 하나로 정할 수 없습니다. |
| CAPTION_UNBOUND | 연결되지 않은 번호 캡션 블록 하나 | 캡션 Line 전체 | 번호 캡션을 내용 영역에 연결하지 못했습니다. |
| CAPTION_MISSING | 캡션 없는 그림 후보 하나 | 그림 후보 | 그림 영역의 캡션을 찾지 못했습니다. |
| FIGURE_REGION | 적격 영역이 없는 번호 캡션을 가진 페이지 하나 | 해당 페이지의 미연결 캡션 Line 전체 | 캡션의 내용 영역을 찾지 못해 전체 페이지 근거를 남겼습니다. |
| NESTED_TABLE | 여러 부모 셀을 가로지른 중첩 표 후보 하나와 부모 후보 | 표 후보 | 중첩 표를 하나의 부모 셀에 배정할 수 없습니다. |
| TABLE_HEADER_CONFIRM | 머리글을 추정한 표 하나 또는 반복 첫 행을 추정하거나 병합 범위까지 늘려 제거한 앞·뒤 표 쌍 | 요소 후보 | 표 머리글의 추정 결과를 확인해야 합니다. |
| TYPE_CONFIRM | footnote 또는 math로 분류한 텍스트 요소 하나 | 요소 후보 | 텍스트 요소의 각주 또는 수식 분류를 확인해야 합니다. |
| COLUMN_LAYOUT | 서로 다른 u영역에서 v축 겹침이 생긴 줄의 연결 성분에 비공백 줄이 두 개 이상일 때 성분 하나 | Line 전체 | 여러 단의 텍스트 연결 순서를 확인해야 합니다. |
| FOOTNOTE_LINK | 각주 하나와 일치 표식을 포함한 모든 본문 요소 | 요소 후보 | 각주와 본문의 연결을 하나로 정할 수 없습니다. |
| CONTENT_OVERLAP | 같은 종류·첫 위치의 중복 요소 후보 묶음 | 요소 후보 | 같은 위치에 겹친 내용 후보를 확인해야 합니다. |
| PARAGRAPH_CONTINUATION | 동일 소속이지만 자동 병합되지 않은 페이지 경계 문단 쌍 | 요소 후보 | 페이지 경계 문단의 연결 여부를 확인해야 합니다. |
| CONTINUATION_CONFIRM | 목록·수식·각주 또는 회전 본문의 페이지 경계 후보 쌍 | 요소 후보 | 페이지 경계 요소의 연결 여부를 확인해야 합니다. |
| TABLE_CONTINUATION | 동일 소속이지만 병합 조건을 통과하지 못한 경계 표 쌍 중 서로 다른 알고리즘 구조로 확인한 경우를 제외한 쌍 | 요소 후보 | 페이지 경계 표의 연결 여부를 확인해야 합니다. |
| TABLE_ROW_CONTINUATION | 위·아래 열린 선 조건이 한쪽만 성립한 경계 표 쌍 | 요소 후보 | 페이지 경계 표 행의 연결 여부를 확인해야 합니다. |
| CAPTION_VARIANT | K는 같지만 N(caption.text)가 다른 병합 전 표 쌍 | 요소 후보 | 이어진 표의 캡션 문구가 서로 다릅니다. |
| CELL_TEXT_ORIENTATION | 방향을 확정할 수 없는 셀 하나 | {page,bbox,row,column,rotations:None을 마지막에 둔 고유 방향 오름차순} | 셀 안의 문자 읽기 방향을 하나로 정할 수 없습니다. |
| REFERENCE_EXPANDED | 삭제·병합 후 참조 하나가 여러 최종 ID로 치환된 경우 하나 | {source_id,old_target_id,new_target_ids:ID순} | 원문 참조가 여러 최종 요소로 연결되었습니다. |

미배치 북마크로 생긴 SECTION_OWNERSHIP은 원래 HeadingHint의 number·title·page·order를 그대로 보존한다. page=None도 유지하며 없는 물리 페이지·line_id·출처 값을 추측하여 Hint로 바꾸지 않는다.
두 줄 메시지 제목이나 분리된 일자를 복원한 SPDM 절의 원문 조각은 최초 단서의 한 줄과 다르다. 그 절과 겹쳐서 미확정이 된 요소에도 원래 첫 줄의 Hint를 저장한다. 원래 번호·문구·쪽·줄 ID·출처 및 순서를 유지하고 완성 문구로 바꾸거나 보조 단서를 덧붙이지 않는다.

구조 지적은 해당 상세 단계가 끝난 시점의 후보·uncertain 값으로 복사해 고정한다. 이후 후보 변경이 이미 생성한 evidence를 바꾸지 않는다. 요소 후보의 fragments에는 셀 fragments도 원문 근거로 수집한다. 후보별 생성 순서가 ID에 영향을 주지 않도록 코드별 근거 정렬 계약을 적용한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| compose_document-01 1절 3~5단계 섹션 | 3→3.2→3.2.4의 제목과 문단 | 문단은 3.2.4 ID, path는 세 ID, 제목은 본문에 중복 없음 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| nvm-bullet | NVM Command 1.0의 여러 깊이 목록과 표·독립 설명·연속 문단 및 다음 쪽 | 원문 기호마다 독립 항목을 만들고 연속줄만 붙인다. 종결한 목록과 독립 문단의 경계만 생략한다. | 같은 쪽 원문 문자·소속·위치·표식·항목 수·쪽 경계와 저장 재개봉을 확인한다. 글꼴·판본·범위·단·참조용 전면 이미지와 실제 중간 장애물 불일치도 확인한다. |
| nvm-paragraph | NVM Command 1.0의 세미콜론 뒤 굵은 주석·조건, 줄 첫머리 숫자로 끝나는 열거 | 주석과 조건은 각자 독립 문단이고 도입 참조는 조건만 가리킨다. 열거는 참조를 포함한 한 문단이다. | 실제 세 경계와 일반 문장·목록·달라진 문맥의 반례, 주변 요소·문자 위치·근거·절 소속·저장 결과를 대조한다. |
| nvm-lba | NVM Command 1.0의 초기 상태 표와 왼쪽 공백·이웃 결과 표 | 첫 행 하나와 확인 지적 한 건만 추가한다. 공백과 원문 위치를 유지한다. | 실제 발췌와 공백·중첩·표제·서식·추출 상태 반례로 비교하며 셀과 인접 본문, 저장과 재개봉을 확인한다. |
| nvm-notice | 공지면 링크·제목 밑줄과 이웃 본문 및 표의 짧은 획 | 여섯 밑줄은 그림 대신 해당 본문 위치로 남긴다. 회원·비회원 구분과 면책·상표 사이를 보존한다. | 실제 발췌와 손상 반례로 캡션·글자·문단·위치 및 저장과 재개봉, 인접 표 불변을 확인한다. |
| nvm-tip | 로그 지원·기능 식별자 표 윗변 끝 세 변과 주변 글자 | 원문 네 변과 모서리·세로선이 맞을 때만 표 위치 근거에 더한다. | 1.0 및 1.0a~1.0e의 열두 표, 두 개정판 치수와 모서리, 누락·경계·표제·인접 도형 반례를 비교해 표제·셀·문자·인접 표와 저장 및 재개봉을 확인한다. |
| nvm-guard | NVM Command 1.0~1.3의 16·32·64비트 배치도와 안쪽 격자 | 판마다 그림 네 개의 축과 표제·영역 요청을 연결하되 종류 확인은 유지한다. | 실물·인접 표·본문·손상 반례로 문자·공백·표제·위치 및 저장과 재개봉을 확인한다. |
| nvm-case-frame | NVM Command 1.0~1.3의 24개 검사와 매개변수 표 위에 겹쳐진 두 제목 배경 | 두 겹 배경의 위치를 표에 더하고 머리글 확인을 남긴다. | 판별 TM과 글꼴, 실물과 간섭 반례로 여섯 획·원래 여덟 변과 표제·셀·위치, 저장과 재개봉을 대조한다. |
| nvm-reference-frame | 1.3 상태 참조 표의 여덟 제목 배경 | 두 사각형씩 위치 근거로 추가 | 원래 칸·하위 표와 확인, 같은 쪽 다른 표와 다음 쪽의 같은 번호·같은 문구 다른 번호 및 손상 반례를 대조한다. |
| nvm-reference-bits | 1.3의 189·190·191 및 사이의 본문과 다른 절 | 189·190은 각 두 쪽씩 바깥·안표, 191은 기존 동작 | 여섯 실제 조각에서 분리한 뒤쪽 안표와 반복 머리·제목·직접 표시·실제 공백 및 새 저장·재개봉, 절 번호·표시·원문 ID와 제외 근거 등 조건 변형 때 보류를 대조한다. |
| nvm-column-headers | 1.1~1.3의 한 쪽 목록 8곳과 예약 표 3곳 | 열 이름 1·2행만 머리로 구분 | 실제 글자와 칸은 같고 검토 근거와 표의 머리행만 바뀌는지, 1.2의 그림 110·111과 131 등 앞뒤 표가 유지되는지 비교한다. |
| nvm-fractions | 왼쪽과 오른쪽에 분수가 있는 인쇄 수식 8판 각 세 개 | 분자·분모와 가운데 기호, 두 선을 같은 수식에 보존한다. | 1.0a의 별도 인쇄, 단일 행 수식·이웃 문단과 구별하고 실제 선과 문자·공백 대응, 저장과 재개봉, 손상·간섭 반례를 대조한다. |
| nvm-split-fractions | 1.0a 80쪽의 네 수식과 아래 두 설명문 | 112개 원문 번호가 네 식에만 배정된다. | 16개 분모 글자·원래 공백·복수 문자와 대체 문자, 10개 위치와 종류 확인·이웃 본문·절 경계·재개봉 및 원문 변화 시 일괄 보류를 확인한다. |
| nvm-parameters | 1.0·1.0a·1.0b의 쪽 아래 두 행과 다음 쪽 위 여섯 행에 인쇄된 이름과 값 | 여덟 개별 문단과 원래 줄·문자 대응 | 실제 두 부분으로 분리된 이름과 콜론의 정렬, 다른 쪽과의 연결, 인접 문단과 서식·간격·문자 반례 및 재개봉을 확인한다. 1.0c 이후 여섯 판의 테두리 표와 부분 범위를 대조한다. |
| nvm-tags | NVM Command 1.0~1.3의 두 줄 표제와 그림보다 위에 있는 태그 이름 | 원래 그림에 이름과 공백을 더하고 표제를 연결한다. | 아홉 판의 발췌와 반례에서 위치 전용 그림 내부의 111자, 표제 원문·매핑, PDF·PNG 요청과 저장·재개봉, 다른 보호 정보 도해 네 개의 보전을 확인한다. |
| nvm-buffers | 1.0과 1.0a의 두 메타데이터 전달 예의 버퍼 격자와 호스트 | 두 그림의 제목과 원문을 각각 묶고 종류 확인을 유지한다. | 실물·손상 반례로 겹친 글자의 ID와 회전 및 마지막 공백, 후보·제목·자산·저장과 재개봉을 확인한다. |
| nvm-copy | 아홉 판의 복사 범위와 1.0~1.0e의 복사 보호 정보 처리 그림 | 왼쪽의 범위 이름과 아래쪽 설명까지 한 그림에 묶고 각 번호 표제를 연결한다. | 실물·손상 반례로 127자·230자와 아래 설명의 ‘0’ 또는 공백 세 칸와 공백·겹친 획·표제·거리 예외·인접 요소·그림 자산과 저장·재개봉을 대조한다. |
| nvm-copy-pi | 1.1~1.3 복사 보호 도해와 이전 목록 | 열여덟 그림의 실제 제목·명칭·아래 설명·빈칸과 독립한 앞쪽 항목 보존 | 잘못된 전면 그림·수식·절 경계의 해소와 원래 그림 종류 확인의 보존, 한쪽의 누락·중복 획·표제·다른 쪽 목록·글자 위치·저장·자산 및 재개봉을 확인한다. |
| nvm-buffer-vectors | 일곱 판의 한 쪽에 함께 또는 서로 다른 쪽에 인쇄된 메타데이터 버퍼 그림 | 그림과 해당 제목 및 문자 근거를 분리해 각각 보존한다. | 실제 14개 도해의 원문 분포와 자산, 저장·재개봉 및 1.0과 1.0a 회귀, 경쟁·위치 교환 반례를 대조한다. |
| nvm-format | 가운데가 그림 또는 격자인 형식 목록 세 곳 | 원래 세 후보와 양옆 부연 설명을 한 그림에 보존 | 1.2의 9칸과 회전·중복 후보 및 다른 제목·이미지 반례, 자산과 종류 확인, 이전·이후 본문과 저장 재개봉을 확인한다. |
| nvm-rate | 1.3의 그래프·이중 포트와 토큰 버킷 세 그림 | 실제 제목·양옆 이름·마지막 칸과 범위를 보존하고 그림마다 종류 확인 | 원문·지문·바깥 설명·인접 표제와 번호, 절과 여백 변이, 저장·그림 자산·재개봉을 대조한다. |
| compose_document-02 1절 4단계 부모 누락 | 3.2.4만 있고 부모 제목 없음 | parent_id=null,uncertain=true,SECTION_PARENT; 가짜 3·3.2 생성 없음 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| compose_document-03 1절 5단계 미확정 구간 | 북마크에는 새 섹션이 있으나 본문 위치를 찾지 못함 | 해당 페이지부터 다음 확정 제목까지 ownership=unresolved; 이전 섹션으로 확정하지 않음 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| compose_document-04 1절 6단계 범위 | SIIS 1.09-r1.19의 1·2·5·7·7.3·7.2 | 1·2 auxiliary,5·7.3 target,7 ancestor,7.2 요소 없음 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| compose_document-05 4절 2·7단계 문단 병합 | text="the device" 뒤 다음 페이지 "shall respond"와 병합 조건 충족 | "the device shall respond", fragments 두 쪽, 삽입 공백 매핑, 요소 1개 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| compose_document-06 4절 1~2단계 병합 제외 | 다른 섹션 또는 앞 문단이 마침표로 끝남 | 자동 병합 없음; 같은 섹션 경계만 확인 지적 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| compose_document-07 4절 4단계 반복 머리글 | 2열 표의 헤더 A/B 반복, 본문 1/2와 3/4 | 헤더 한 행, 본문 두 행; 반복 헤더 원문 위치 유지 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| compose-repeat-span | 세로 병합 두 칸과 열 6개의 묶음이 두 쪽에서 반복됨 | 머리행 두 줄과 실제 데이터 및 끝의 설명을 유지하고 모든 자리를 한 번씩 채운다. | Base 2.4의 Figure 109가 10행 8열인지, 2행 9칸의 반복 머리 근거와 데이터 0~6·범례, 전체 무결성 및 기존 7종을 대조한다. |
| compose_document-08 4절 5단계 열린 셀 | 열린 행의 셀 "one"과 다음 쪽 "two" | 해당 셀 "one two", 같은 row, 두 원문 조각 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| compose-closed-row | 연속된 두 경계에서 열 목록과 UID가 각각 나뉜 표, 머리글만 있는 표, 독립된 숫자 행 | 닫힌 선과 반복 머리글이 있어도 확인된 조각만 한 행으로 연결한다. | Opal 표 30이 머리 포함 47행인지, 각 칸의 문자 ID·원문 위치·매핑이 보존되는지와 다른 규격의 미해당 경계를 대조한다. |
| compose-tall-row | 같은 표의 90도 머리행과 큰 행, 경계에 들어가는 행·다른 표제·열 위치·미확정·비반복·빈 뒷행 | 확정된 표가 자리를 넘겨 쪽을 바꾼 경우만 위치 조건을 보완하며 반복 머리행 근거와 병합 계보를 보존한다. | Opal 표 17·29·36의 각각 43·97·4행과 원문 문자 ID·쪽·반복 근거 및 7종의 비대상 경계를 비교한다. |
| compose-message-series | SPDM 4열 바이트 표에서 큰 첫 행이 다음 쪽으로 넘어가고 인쇄 위치가 이어짐 | 첫 필드와 위치까지 맞는 표만 연결하고 반복 머리 근거를 남긴다. | 1.2.0·1.2.1의 Helvetica 머리와 다른 판본의 전체 Arial 및 괄호만 다른 머리에 대해 격자·표제·머리·변수 항·문자 ID·기존 병합 및 독립 표를 대조한다. |
| compose-message-size | 마지막 크기 항목이 다음 쪽의 한 행 표에 남은 무번호 응답 | 표 1개로 연결하고 앞쪽 요청과는 별도다. | SPDM 1.2.2·1.2.3의 무번호 응답 및 1.2.4 56~57쪽의 앞선 요청·표제·필드·반복 머리·원문 위치·병합과 지적을 비교한다. |
| compose-algorithm | 같은 머리행에 다른 구조명과 각각의 AlgType이 있는 두 표 또는 불완전 표 | 확정된 별개 구조의 연속성 지적만 생략한다. | SPDM 49~50쪽과 같은 종류 번호·열 위치 차이·닫히지 않은 경계·불확실한 상태를 비교한다. |
| compose-bit-header | 굵지 않은 Bit Byte 열 제목과 7~0, 그림의 숫자축 | 확인된 머리행과 검토 지적을 함께 만들며 축에는 적용하지 않는다. | Opal 표 7과 그림 7~9의 내용·근거·구조를 대조한다. |
| compose-padded-heading | Bits 머리 칸만 빠진 비트 표와 일반 표의 실제 내부 경계 | 제목을 둘러싼 두 배경의 높이와 네 변이 모두 맞으면 원래 격자의 머리 칸을 읽는다. | Base 310쪽의 표 5개와 다른 표의 셀·지적·문자 및 내부 선이 끊긴 반례를 대조한다. |
| compose-raised-header | 한 줄 또는 여러 줄의 머리글에 위첨자 한 자가 분리된 경우 및 모양이 비슷한 본문 | 원문상 같은 줄 안에서만 숫자를 복원하고 숫자의 위치·공백과 본문을 보존한다. | Base·MI·NVM Command의 표시 및 반복 머리행, 90도·정규체 표식과 다른 4종의 전체 셀·원문 매핑을 대조한다. |
| compose-group-header | 열 제목 다음의 전체 폭 분류명과 반복 머리글 | 분류명은 표 안에 남기고 다음 쪽에 되풀이된 열 이름만 반복 근거로 옮긴다. | Base 그림 225·273·275·425와 NVM Command 그림 128의 원문 문자와 표 머리, 열 구조 및 쪽 경계를 대조한다. |
| compose-body-note | 명칭 뒤 번호 한두 개와 지원 여부 표의 약호, 단위·지수 | 실제 번호와 위치가 확인된 칸만 원래 순서로 읽는다. | Base 188쪽과 MI의 글자가 겹치는 이름, 열 의미가 다른 한 글자 표기와 본문 글자·조각·매핑을 대조한다. |
| compose-vertical-space | 예약별 명령 처리 표의 세로 제목 끝 공백과 가로 분류명 | 네 끝 공백을 세로 제목과 함께 읽고 두 머리행과 명령 분류를 구별한다. | Base 423쪽과 NVM Command 95쪽에서 각 셀 문자·회전·표 머리·검토 지적 및 원문을 대조한다. |
| compose-split-reservation | 두 쪽으로 나뉜 읽기·쓰기 명령 분류 첫 행에 세로 제목 공백이 섞임 | 읽기와 쓰기를 본문에 남기고 반복 머리글과 네 공백의 출처를 유지 | Base 네 판의 여덟 쪽 및 인접 표, 원문 공백, 두 행의 반복 여부와 각주·명령 조건을 확인한다. |
| compose-history | 앞부분의 이력 제목과 번호 없는 두 표, 제목·여백·반복 머리행·날짜·판본 중 한 가지가 맞지 않는 표 | 모두 맞을 때만 반복된 제목 행은 근거로 남기고 데이터를 한 번씩 보존한다. 나머지는 경계에서 분리한다. | Opal 3~4쪽의 5개 판본과 18셀·연결 출처 및 비대상 표를 대조한다. |
| compose-timing | 반복 머리행 뒤의 최대 대기 시간 행이 앞쪽에 들어가지 않는 경우 | 앞 두 쪽과 마지막 표를 연결하고 두 행의 문자를 구분한다. | SPDM 29~31쪽의 세 표 계보·50셀·반복 제목·설명·꼬리말·원문 문자와 나머지 6종의 경계 반례를 대조한다. |
| compose-legend | 한 줄에서 그림 본문과 범례가 함께 읽힌 선 도형, 빈 격자, 실제 값·별도 설명·겹치는 후보가 있는 반례 | 확인된 경우만 한 그림으로 합치고 기존 선·표본·설명·종류 검토를 보존한다. | Opal 75쪽 그림 3의 제목·세 칸·세 설명·문자 ID와 저장 PDF·PNG의 실제 범위를 대조하고 다른 그림과 표가 그대로인지 확인한다. |
| compose-capsule | 바이트 눈금과 치수선이 서로 떨어진 명령·응답 캡슐 및 오프셋 도해 | 모든 눈금·기호·선이 맞는 경우에만 한 캡션과 그림으로 묶는다. | Base의 그림 9·10·79·81·83과 이웃 본문·표·반복 머리행의 문자, 저장 PDF·PNG 여백과 추가선·누락 반례를 대조한다. |
| compose-namespace | 숫자 눈금과 유효 구간 중괄호 및 두 상태도가 있는 그림 | 내부의 굵은 이름을 캡션과 구별하고 전체를 한 그림으로 연결한다. | Base 그림 70·71과 뒤의 절·목록, 가장자리 획, 유사 제목과 추가선 및 원문 ID 반례를 대조한다. |
| compose-hex | 목록 본문이 고정폭 0xFFFF 양쪽으로 나뉜 문장, 별도 칸·다른 줄 숫자 | 해당 순번에 원문 순서로 포함하되 다른 칸과 행은 합치지 않는다. | Core 61쪽 b. 본문과 7종의 다른 표기·근거·참조를 대조한다. |
| compose-ref-number | Figure·Table 다음 줄의 참조 번호, 월 뒤의 연도와 값 0, 실제 번호 목록 및 미확정 문단, 제목 뒤 정렬된 1번·2번 | 같은 문장의 일부인 숫자를 앞 문단 또는 항목의 내용으로 복원한다. 미확정 소속은 확정하지 않고 실제 순번은 유지한다. | NVM Command 82·100쪽, Base 25·171쪽, MI 40·90쪽, Core 48·298쪽 등의 문장·참조·소속·검토 근거를 대조한다. |
| compose-separate | 끝난 목록 다음에 번호 달린 도해 또는 참조용 전면 이미지와 다음 순번, 미완결 절 번호가 있는 항목 | 독립된 경우만 경계 확인을 생략하고 반복 참조가 맞는 미완결 항목은 연결한다. | Base 203·348·416쪽, Core 301쪽과 NVM Command 87·89쪽 뒤의 조각·지적·참조·목록 계보를 대조한다. |
| compose-page-break | 저작권 고지 앞뒤, 같은 문서에서 반복된 문단 경계, 별도 수치 항목, 목록 뒤 들여쓰기가 끝난 문단 | 같은 문서 안에서 뒷받침되는 독립 요소의 쪽 경계만 확인 대상에서 제외한다. | Opal·Core 앞부분과 Opal 17·18·19·26·68·75·78쪽 뒤의 문장, 나뉜 원문 위치와 확인 지적의 차이를 대조한다. |
| compose-roman | 같은 섹션에서 내어쓰기를 맞춘 i.·ii.·iii., 쪽 경계의 연속 순번과 하위 목록, 영문자 i 뒤 j, 실제 격자·전면 참조가 있는 쪽 | 해당 순번과 본문 및 도입부만 연결하고 다른 문단에 대한 참조를 만들지 않는다. | Core 49·51~52·56~58·83·92·96~99쪽, Base 121·123·126쪽, NVM Command 48쪽과 회전·소속·원문 순서 변경 사례를 비교한다. |
| compose-reference | 순번이 이어진 참고문헌, 문장 속 인용, 판 번호와 주소, 줄을 넘긴 RFC 괄호 | 항목 사이를 구분하고 한 항목 안에서 이어진 내용만 연결한다. | Core 18~19쪽, SIIS 7~8쪽, Opal 9·25쪽과 Core 167쪽의 요소 경계·원문 문자·밑줄과 검토 근거를 대조한다. |
| compose-uid | 로마 순번 본문의 대문자 약어, 두 줄 UID와 끝 공백 및 다음 순번, 필드명 다음의 등호 | 각 값과 문장을 첫 순번에만 연결해 원문 순서를 보존한다. | Core 51~52·83쪽의 끝 공백·참조·목록 및 독립 등식, 다른 쪽·바이트 길이·실제 단 분리 반례를 대조한다. |
| compose-list-subscript | 괄호 안의 아래첨자가 분리된 목록, 기준선에 놓인 숫자와 위첨자 | 기호에 포함된 숫자만 본문에 복원하고 새 목록의 이전 참조로 사용하지 않는다. | SPDM 125쪽 도입 참조와 네 목록 원문·방향·위치와 다른 6종의 표기를 비교한다. |
| compose-inline | 본문에서 줄을 바꾼 번호, 인접한 진짜 캡션과 두 줄의 굵은 하위 순번, 다음 쪽 별도 상위 조건 | 본문에 속한 구절만 되돌리고 별개의 목록과 캡션은 보존한다. | Core 58~59·92쪽과 Base 160·347~351·438쪽, 격자와 도형이 있는 캡션 영역의 지적·표·그림·위치를 대조한다. |
| compose-hex-related | 복원한 목록 앞에 직전 항목의 들여 쓴 설명, 콜론으로 끝난 도입부 | 상위 순번으로 돌아온 항목과 앞 설명을 연결하지 않는다. 실제 도입부 참조는 유지한다. | Core 58·134·290쪽의 새 참조와 문장·순번·근거 변화를 비교한다. |
| compose-inset-item | 여백 번호가 있는 목록 앞의 들여 쓴 설명과 실제 소개 문단 | 앞 항목 설명에 대한 15개 잘못된 참조를 방지하고 새 목록의 실제 도입 문단 10건을 유지한다. | SPDM 번호 262~380의 해당 줄과 문단·표식·ID를 대조한다. |
| compose-hanging | 여백 번호와 목록 표식·이어진 문단·참고문헌 주소, 완결된 순번과 다음 쪽 메시지 도해 | 같은 목록 26건만 연결하고 뒤의 잘못된 참조 20건을 해제한다. | SPDM 항목과 번호, 주소 6건, 95~96쪽 도해의 기존 지적과 다른 6종의 구조를 함께 대조한다. |
| compose-hanging-steps | 절 제목으로 분리됐던 인증 과정 목록과 이어진 문장 | 확정된 목록의 번호와 문구가 함께 남는다. | 1.1.5~1.4.1의 절차 열한 곳과 기존 1.3.0 151쪽의 연결, 독립 문단과 다음 번호 보존을 확인한다. |
| compose_document-09 2절 종류·캡션 분리 | Figure 캡션 + 행·열 후보 | kind=table, 원래 Figure 캡션 유지 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| compose_document-10 2절 6~8단계 문자 소유 | 번호 없는 굵은 제목 + 인접한 정상 표 | 제목 전체가 caption, 임의 번호 없음, 같은 문자로 만든 paragraph 없음 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| compose_document-11 2절 1·7단계 캡션 블록 | 캡션을 두 줄로 나눈 정상 표 | caption.text에 두 줄을 연결, 삽입 공백·두 원문 조각의 매핑 유지 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| compose_document-12 2절 6단계 연결 충돌 | 후보 둘과 같은 거리의 캡션·한 후보에 캡션 둘 | CAPTION_AMBIGUOUS, 임의 연결 없음, 후보 uncertain=true, 해당 줄은 본문에 한 번 보존 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| compose_document-13 2절 7단계 미연결 본문 | 보통 글씨의 Table 31 참조 문장 뒤 실제 캡션 | 참조 문장은 paragraph, 실제 캡션만 표에 연결 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| compose_document-14 2절 2~5·8단계 임시 표 | 7단계 그림 근거가 부족한 흐름도에서 겹치는 표 후보·대각선과 겹치는 격자 | 1×1 unread 임시 표, ELEMENT_KIND_CONFIRM·uncertain=true, 원문 evidence 보존 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| compose-gap | 누락된 칸, 행·열 지지 부족, 닫히지 않은 선, 내부 분할, 혼합 방향, 경계 위·이웃 셀 중복·캡션 후보 문자 | 지지·테두리·고유 문자가 확인된 칸만 일반 배정한다. 미복원 누락이 있으면 TABLE_GRID를 남긴다. | Core 표 214·215의 공백과 글자, NVM 격자, Base의 분할선과 혼합 방향 및 인접 표의 원문과 매핑 비교 |
| compose-diagram | 선과 표가 겹친 임시 표에서 단일 캡션과 참여자·양방향 화살촉 또는 숫자 눈금·반복 표기가 있는 경우와 근거 누락 | 일치하는 경우만 미확정 그림과 PDF·PNG 요청을 만들고 종류 지적·캡션·문자를 보존한다. | SPDM 21쪽, Opal 80쪽, 인접 정상 격자와 근거 제거 반례의 자료·문자 소유 대조 |
| compose-scale-frame | 정렬 눈금 그림의 한쪽 테두리가 격자 밖에 남은 경우와 외부 간섭 | 우측 원문 선을 모두 포함하되 새 글자나 이미지는 끌어오지 않는다. | Opal 80쪽 그림 10의 원문과 저장 영역 PDF·PNG의 우변, 그림 7~9 및 다른 규격의 도해와 원문 소유를 대조한다. |
| compose-exchange | 참여자와 메시지, 양쪽 화살촉 또는 단계 범례가 확인된 임시 표 및 모호한 표제·다중 격자 | 격자 판독이 실패한 경우에 한해 대응하는 도해를 그림으로 보존한다. | SPDM 19개 영역·회전 주석·PDF와 PNG·검토 결정을 대조하고 중복 표제 및 범례·다중 격자·화살표 누락을 비교한다. |
| compose-chunk | 분할로 전송하는 큰 요청·응답 예제 | 원래 근거와 표제를 유지하는 미확정 그림 | SPDM 1.3.0의 189·191쪽에서 6개 및 8개 상자, 화살촉·원문 문자·저장 영역과 양쪽의 실제 표를 대조한다. |
| compose-flow-title | 앞 문단에서 인용한 분할 전송 도해의 단독 표제와 다음 그림, 별도 페이지 참조 | 두 요소가 같은 절에 바로 이웃한 경우만 표제를 붙이고 더 쓸 곳 없는 전면 참조만 제거 | 9판의 18곳에서 여섯 기존 연결과 열두 새 연결, 그림 요청·표제 대응 및 독립 지적을 대조한다. 표 87·88이 확인되지 않는 경우 그 전면 참조를 유지한다. |
| compose-transfer-table | SPDM 1.2.1의 표 87과 88 및 그림 24와 25의 고립된 번호 줄 | 표나 그림이 실제로 대응한 행만 제목으로 옮기며 나머지의 전면 근거를 보존 | 154~156쪽에서 표제와 그림 순서, 64개 칸의 원문, 독립된 인용문, 표제 참조와 뒤쪽 별개 메시지를 대조한다. |
| compose-ack | 앞 표의 고정 길이 5행과 뒤쪽의 마지막 가변 길이 한 행, 그 아래의 속성 표 | 앞뒤 표만 7행 4열로 이어지고 반복 머리행과 독립된 다음 표 보존 | SPDM 1.3.1·1.3.2의 표 98·99와 문구 및 쪽 경계를 바꾼 사례를 대조한다. |
| compose-integer | 줄을 바꾼 대상 번호, 범위, 문헌 번호와 괄호 안 도해 번호 | 숫자와 원문의 순서 및 문맥을 복원하고 실제 목록과 이미 분리된 문단은 보존한다. | Core 19·135쪽, Base 207·353·418~420·440쪽의 문자와 표식, 참조·매핑 및 지적을 대조한다. |
| compose-split-term | 같은 쪽에서 확인된 표기와 앞 문단 약어, 뒤 문단 첫 단어가 대응하거나 다른 경우 | 배치와 용어가 일치할 때에만 같은 문장으로 연결한다. | Base 164~165쪽과 MI 35~36쪽의 문구·쪽 경계·조각 순서·원문 ID와 미확정 소속·읽는 순서 반례를 대조한다. |
| compose-column | 긴 수직선과 격자 추정치가 어긋난 표와 서식·회전·중첩 반례 | 모든 행·열이 닫힌 경우에만 실제 내부 경계를 사용한다. | SPDM 79·83·103쪽의 셀별 문자 위치와 원래 선들을 대조하고 다른 쪽의 표·그림과 미확정 영역이 유지되는지 확인한다. |
| compose-word-table | 한 위치로 잡힌 회전 속도 표와 바이트 표의 오른쪽 경계 | 두 우변을 원문 획으로 복원하고 안쪽 값 표는 바깥 설명 칸에 한 번만 연결한다. | Base 243~244쪽의 계속표·내부 표·원문 조각과 7종 전체의 다른 표·그림을 대조한다. |
| compose-nested-bits | 바깥 표 경계와 두 변을 공유하는 비트 표 및 따로 잡힌 다른 칸의 표 | 안쪽 표와 설명을 분리하고 한 부모 칸에만 연결한다. | Base 261쪽, MI 132~133쪽, 다른 표·그림과의 충돌, 7종의 직접 문자 대응·중첩 ID·반복행과 연속표를 확인한다. |
| compose-noted-inset | NVMe Base의 여백 메모와 비트·값 설명을 담은 표가 겹쳐 추출되는 경우 | 빈 영역과 실제 표를 구분하며 바깥 설명 칸과 안쪽 표에 원래 문자를 중복 없이 보존한다. | 2.4의 406·549쪽, 원래 후보·글자·캡션·안쪽 참조와 테두리, 쪽마다 남는 지적과 이전 공유 경계·비대상 및 겹침 반례를 확인한다. |
| compose-script | 한 칸 안의 둥근 배경과 첨자, 잘못 겹친 내부 표 후보, 회전·불완전 선·다른 격자·숫자 반례 | 근거가 일치하는 배경만 판정에서 제외하고 첨자와 주변 본문 위치 및 매핑을 보존한다. | SPDM 9·30·31·36·79쪽과 83·103쪽 전체 9표의 칸별 원문·첨자 14개 및 7종의 다른 표와 그림을 대조한다. |
| compose-power | 두세 배경으로 나뉜 지수와 계산 결과 뒤에 있는 실제 표 셀 | 해당 표의 칸과 밑·지수·결과 원래 위치를 보존 | 1.1.2 37쪽, 1.2.0 47·48쪽과 1.2.1 48·49쪽의 문자·행·열 및 기존 보통 높이 배경을 대조한다. |
| compose-power-result | 지수 계산 뒤의 결과만 표 후보에서 빠진 두 칸 | 확인된 중복 영역만 제거하고 부모 표의 모든 칸·본문 및 실제 계산 결과를 보존한다. | SPDM 1.2.3의 54·55쪽과 1.2.4의 55쪽 및 별도 후보가 없는 56쪽, 기존 두 배경·높은 배경·실제 중첩 표와 비교한다. |
| compose-wt | 높은 아래첨자와 지수 등식이 있고 별도 글자 배경이 작은 표로 검출되는 경우 | WT와 Max 및 밑과 지수의 글자 위치와 계산 예, 원래 셀 내용·중복 후보 위치 보존 | SPDM 1.2.2 113쪽과 1.3.0 133쪽의 물리 격자 및 다른 배경에 선·영상·실제 중첩 표가 있는 반례를 대조한다. |
| compose-time-exponent | 첨자 배경이 다음 쪽으로 넘어간 응답 지연 표의 2·8과 결과 256 µs | 이웃한 평범한 28과 달리 밑과 위첨자의 원문 ID를 별도 조각에 보존 | SPDM 1.1.2 82쪽, 1.2.0 99쪽, 1.2.1 101쪽과 잘못된 결과·크기·기준선의 대조군을 비교한다. |
| compose-ct-exponent | SPDM 바이트 표의 CTExponent 설명에 지수 두 개와 코드가 혼재한 경우 | 앞뒤가 바뀐 CT와 숫자를 원문 순서로 읽고 한 행의 머리가 반복되면 기존 쪽 연결 규칙을 적용한다. | 1.3.0~1.4.1 여섯 판의 설명 열, 상하 첨자와 매핑·쪽 경계·표 ID·반복 머리·기존 다른 시간식 및 전체 16판의 영향 범위를 비교한다. |
| compose-raised-pair | 밑과 지수의 윗변이 지수 배경에 맞고 결과는 검출된 후보 밖에 있음 | 숫자와 등호·결과·단위는 원래 셀에서 유지하고 중복한 위치만 근거로 남김 | SPDM 1.2.2 55쪽에서 위첨자 조각과 계산 결과, 다른 위치와 판본의 보류 입력을 비교한다. |
| compose-wrap-field | 셀 속 줄 끝과 다음 줄 처음에 맞닿은 이름, 다른 칸·그림·끊긴 원문 | 같은 본문 칸의 닫힌 두 배경만 필드로 읽고 다른 근거는 유지 | SPDM 1.2.2의 47·182쪽과 1.3.0의 38·66쪽에서 선·셀·글자 순서·본문을 비교한다. |
| compose-wrap-psk | 한 설명 칸 안의 Pre-Shared와 Key 및 수식이 나뉜 배경 | 정확한 두 줄에만 이름 판정을 적용하고 표를 연결한다. | SPDM 1.1.3의 43~45쪽에서 행 수, 원문 순서, 표시 공백과 양옆 표 경계를 확인하고 다른 코드 및 빼기 기호와 비교한다. |
| compose-wrap-spacing | 셀 안에서 붙임표·빗금·단어로 끝나는 첫 배경과 다음 줄 첫 부분 | 배경과 이름이 일치할 때만 낱말 안에 삽입된 공백을 제외하고 매핑과 원문 위치 유지 | SPDM 1.2.2 60쪽과 1.3.0 69·227쪽을 다른 글꼴과 실제 공백이 있는 대조군과 비교한다. |
| compose-wrap-series | 한 셀 안의 두 줄과 세 줄 범위 표기, 이 중 두 줄을 하위 표로 검출한 경우 | 글자를 추가하지 않고 양끝 문구의 둥근 배경만 확인하며 다른 후보는 원래 절차로 검토 | SPDM 1.2.2 89·127·139쪽과 1.3.0 108·147·159쪽에서 셀·문자 순서·선·하위 근거를 대조한다. |
| compose-wrap-assignment | 둘째 줄의 두 인덱스 또는 두 줄로 인쇄한 쉼표 구분 대입 표기 | 원문 이름의 대소문자와 철자·공백, 셀 소속과 선을 보존 | SPDM 1.2.0 123쪽, 1.2.1 125쪽과 1.3.0 112쪽을 비교하며 다른 중첩 표가 있는 경우에는 기존 보류가 유지되는지 확인한다. |
| compose-wrap-byte | 요청·응답 코드와 이름이 등호 뒤에서 두 줄로 나뉘는 표 | 16진수 앞부분과 뒷줄의 메시지명이 같은 셀에 남고 한쪽 배경 때문에 표가 미판독되지 않는다. | SPDM 1.1.3 127~129쪽의 두 번째 표와 첫 번째 표, 139·141쪽의 분할 표 및 기존 줄바꿈 필드의 문자와 지적을 비교한다. |
| compose-stack-offset | 단일 본문 셀 안의 두 필드 중 하나의 왼쪽이 소폭 잘린 후보 | 상위 셀 문자·근거와 중첩 후보 위치를 남기고 전체 격자를 복원 | SPDM 1.2.2 93쪽과 1.3.0 211쪽 및 별도 표가 위아래에 있는 비교 자료의 원문과 셀 관계를 대조한다. |
| compose-uid-grid | 가운데 세 열만 원래 표이며 UID와 설명 열이 각각 독립 선으로 검출된 경우 | 다섯 열을 표로 읽고 원래 세 열 위치와 문자·공백을 보존한다. 다른 표·이미지와 겹치면 보류 | Opal 2.02 89쪽 열거형 표와 37~38쪽 방향 혼재 표, 실제 별도 후보와 선 누락 사례의 표·그림·셀·지적을 대조한다. |
| compose-uid-caption | UID 표의 설명이 앞쪽 제목을 같은 번호로 가리키거나 다른 번호·절·쪽을 가리킴 | 올바른 앞쪽 제목만 연결하고 머리글 검토와 원문 위치를 유지한다. | Opal 2.02 88~89쪽과 다른 쪽·번호·표 이름·겹침·미연결 표제 복수 및 기존 SPDM 전송 표제의 회귀 여부를 비교한다. |
| compose-error-caption | 오류 코드 끝의 응답 지연 표제, 마지막 RDTM 뒤 등록 기관 표제, VESA 뒤 공급자 표제 | 정확히 대응하는 다음 표로만 원문과 매핑을 옮기고 양쪽 머리행 검토 근거에 반영한다. | SPDM 1.1.3~1.4.0의 해당 구조, 연쇄 표제, 다른 필드·참조·중간 요소·배치 실패, UID 표 회귀를 대조한다. |
| compose-error-rows | 반복 머리글 뒤의 오류 코드와 긴 설명, 등록 기관, RDTM과 공급자 식별자 | 앞쪽에 들어가지 않을 때만 필드·좌표까지 대조해 원래 본문 행을 유지하며 병합한다. | SPDM 1.1.3의 98~99쪽, 1.2.2·1.2.3의 110~114쪽, 1.3.0의 134~135쪽 및 1.4.0의 142~148쪽, 값·위치·소속 반례를 비교한다. |
| compose-error-boundary | 오류 코드와 응답 지연, 기관과 공급자, 크기와 핸들의 쪽 경계 | 전환이 확실한 표의 연결 질문만 생략한다. | SPDM 1.1.3~1.4.1의 표제·첫 필드·최종 값·셀 및 독립 지적을 대조하고 일반 계속 표와 제목 단독 반례를 확인한다. |
| compose-numbered-errors | 응답 지연·기관·공급자 표제가 남은 문단과 전면 참조, 다음 쪽 안내문 또는 표 | 표와 원문 인용이 확정된 제목만 해당 표로 옮기고 남은 표제의 전면 참조·열 순서를 유지한다. | SPDM 1.2.0·1.2.1 및 1.2.4·1.3.3·1.4.1의 제목·매핑·안내문과 같은 쪽의 복수 표제·다른 구분 기호와 연결 상태에 따른 번호 중복, 다른 표 참조, 끼어든 요소와 UID·분할 전송 반례를 대조한다. |
| compose-code-rows | 고정폭 글자가 위아래 빈 부분과 다른 행으로 읽힌 격자 | 실제 가로선과 원문 코드를 대조하고 빈 부분을 원래 행으로 돌린다. | SPDM 1.1.1의 60·80·83쪽, 1.1.2의 36·63·75·83쪽에서 ID와 필드 및 비트 범위, 표 원문·근거와 나머지 칸을 대조하고 겹침·설명·부분 선·회전·실제 병합 칸을 보류한다. |
| compose-cited-error-end | 오류 코드 0x42와 0xFF가 지목한 세 표와 첫 응답 지연 필드가 서로 일치하는 쪽 경계 | 인용이 모두 맞고 머리행까지 놓을 수 없을 때 마지막 행도 이어진다. | SPDM 1.3.1~1.3.3과 1.4.1의 긴 표 네 곳의 표제·행·원문·지적과 이전 기준, 인용 하나만 다른 반례와 인접 요소를 대조한다. |
| compose-siis-bands | 같은 판본의 위아래 띠와 표지·목차·다른 규격의 상자 | 근거가 모두 맞는 독립된 띠만 여백으로 보존하고 도형 요청을 제외한다. | SIIS 네 판본과 Opal 세 판본의 쪽별 도형·문자와 절 소속 및 근거·지적을 대조한다. 캡션·표·모서리 손상·판본·날짜·번호 불일치와 기존 규격 회귀를 확인한다. |
| compose-early-error-titles | 초기 오류 응답 표의 무번호 제목과 안내문 | 독립된 제목과 안내문이 있는 제목을 대응 표에만 연결하고 실제 안내문과 기존 표제·칸·원문을 남긴다. | SPDM 1.1.1·1.1.2·1.1.5의 아홉 제목과 다른 판 전체를 대조한다. 같은 문구의 표 안 글자, 소속·순서·인용·번호 및 규칙 변경과 지적 갱신을 확인한다. |
| compose-heading-rule | 세 출처에서 확인한 SPDM 한 줄 제목의 가로선과 제목이 붙은 그림 | 전자는 외곽만 절 제목의 보조 근거로 남기고 후자는 보류한다. | 16판의 가로선 위치, 각 절의 제목·원문 및 다른 그림·배치·지적을 전후 대조한다. 선 누락·간섭·두 줄 제목·인접 캡션·범위·규격·여백 번호 설정을 바꾼다. |
| compose-message-heading | 요청과 응답 제목의 마지막 단어 또는 응답명부터 둘째 줄에 인쇄한 SPDM 절 | 전체 제목을 원문으로 묶고 외곽 근거를 보존한다. | 16판에서 책갈피·목차의 한두 줄과 다른 표기, 절·하위 경로·범위·본문·매핑·도형·후속 지적을 대조한다. `24` 등 메시지 문구가 아닌 별도 조각은 보류한다. |
| compose-dated-heading | 변경 이력에서 별도 공백과 두 숫자로 분리된 판본 제목 | 표지·날짜·서체·위치와 원문이 확인되면 합치며 다른 날짜를 지지 근거로 삼지 않는다. | 전체 제목·구분선·목차·책갈피·본문 글자와 소속을 대조하고, 여백 번호·규격·표지·인접 도형을 바꾼다. |
| compose-code-heading | 소제목이 두 조각 또는 여섯 조각으로 나뉘고 코드 뒤에 둥근 도형이 있음 | 책갈피와 목차 원문이 일치할 때만 합쳐 절과 소속을 복구한다. | SPDM 1.1.4와 1.1.5의 10.15.1 및 10.22.3에서 첫 행·문자 ID·배경·실제 본문·표제·범위 및 나머지 판본을 대조한다. |
| compose-restored-ownership | SPDM 복원 제목과 앞뒤 절에 걸친 도형 | SECTION_OWNERSHIP에 종전 첫 줄의 body 단서가 정확히 한 번 포함된다. | 1.3.0의 72·140·210쪽과 나머지 판본에서 요소와 절 ID 차이를 구분하고 미확정 상태, 후보, 지지 근거 순서와 원문을 비교한다. |
| compose-code-caption | 넓게 떨어진 SPDM 무번호 코드 표제 | 해당 지지 근거가 모두 확인될 때에만 표와 연결한다. | 1.1.2 24~26쪽과 나머지 판본의 연결·반복 머리·소속·원문을 비교하고 반례에서 거절하는지 확인한다. |
| compose-message-caption | 여백 번호와 같은 이름의 코드가 있는 넓은 간격의 메시지 표 | 인쇄 그대로 제목을 연결한다. | 1.1.2의 머리 줄 수·응답 방향·다른 열 순서, 다른 규격과 쪽에 미친 영향 및 문자 순번을 대조한다. |
| compose-attribute-caption | 서로 다른 열 수의 구조 및 속성 표 | 확정된 대응만 연결한다. | 1.1.2의 각 열 수·긴 제목과 전후 여러 쪽 표, 비슷한 본문·무관한 판본의 근거를 비교한다. |
| compose-numbered-gap | 멀리 떨어진 번호 표제와 표, 중복 번호, 표와 이어지지 않는 첫 행 | 표제 직후 머리글이 확인된 표에만 연결한다. | SPDM 1.2.0·1.2.1에서 실제 제목과 열 이름·문자·연속 표·귀속 및 기존 다른 규격의 결과를 비교한다. |
| compose-capabilities-caption | 요청·응답 코드가 있는 기능 조회 표 | 한 쪽 또는 다음 쪽의 반복 머리를 대조해 표제를 연결한다. | 1.2.0·1.2.1 네 곳과 무관한 판본의 소속·셀·매핑을 비교하고 두 쪽 응답 표의 연결과 경계 지적을 확인한다. |
| compose-page-caption | 앞쪽 맨 아래의 독립 표제와 연속 쪽의 첫 표 | 머리와 제목이 대응할 때 한 표로 남기고 제목 근거를 이전한다. | 1.1.2의 각각 같은 절에 있는 자료형 포함 12건, 모두 다른 제목을 가진 세 경계와 기존 연속성 보류, 다른 절과 인접 판본·번호 있는 표제·도해·기존 오류 표의 보존을 확인한다. |
| compose-code-turn | 앞쪽에 절이 있고 다음 쪽에 설명과 응답 코드 표가 있다. | 확인된 다섯 행 번호와 절·안내문·표 머리가 맞으면 제목이 해당 표에 연결된다. | 1.1.2에서 25~27쪽 표와 원문, 장애물, 범위와 판독 실패를 대조한다. |
| compose-notation | 기호 표 한 줄 또는 세 줄 예제와 아래첨자가 있는 설명 | 기호의 아래첨자 세 곳을 각각 별도 조각으로 보존하고 실제 격자를 복원한다. 다른 격자·이미지·선의 간섭은 그대로 보류한다. | SPDM 1.1.2·1.1.3·1.2.0~1.2.2·1.3.0의 기호 표와 일반 문장 및 첨자·숫자 회귀를 비교한다. |
| compose-offset-border | SPDM 1.3.0의 159~160쪽에 걸친 바이트 표의 마지막 한 행과 다른 표·이미지 충돌 | 수식 배경과 머리글을 보존하고 양끝 모서리의 그림 오인을 제거한다. 실제 충돌은 유지한다. | 두 쪽 머리글, 수식의 글자 ID, 열별 위치·연결 근거와 정상 표의 회귀를 대조한다. |
| compose-state | 쪽 경계에서 끊긴 상태 이름과 확인된 같은 이름, 다른 문맥·누락된 원문·다단 | 상태 이름의 두 부분만 삽입 공백 없이 연결하고 원문 위치를 각각 유지한다. | Opal 2.02 87~88쪽과 두 쪽 중 다른 절·제목·표 추출 오류·다른 글자, NVMe의 일반 용어 연결을 대조한다. |
| compose-clip-nested | 열 경계가 첫 글자를 가르는 표 안에 두 줄의 작은 후보가 있는 경우 | 격자와 문자·선이 모두 맞을 때만 두 줄을 상위 셀로 복원하고 후보 위치를 근거로 보존 | SPDM 1.3.0 212쪽의 ALGORITHMS·SigLen, 추가 선·진짜 내부 표와 중심이 이동하는 반례 대조 |
| compose-high-code | 한 줄짜리 코드명과 둥근 배경이 본문 또는 격자 안에 인쇄된 쪽 | 실제 표와 설명을 유지하고 작은 배경으로 인한 격자 충돌만 없앤다. | SPDM 1.3.0 13쪽의 8칸 및 1.1.2~1.1.3·1.2.0~1.2.2의 이름과 매핑·빈칸·본문, 다른 규격의 그림·표와 실선 반례를 비교한다. |
| compose-field-description | 선택 값이 나열된 문장, 데이터 프레임의 고정 값, 계산식과 미확정 소속 | 이웃한 문장에 포함된 설정 값만 일반 문단으로 읽고 실제 식과 다른 단은 유지한다. | 7종의 기존 수식 전체 및 NVMe Base 418~420쪽의 앞뒤 문장·조각과 연결 지적을 대조한다. |
| compose-inline-field | 등호가 본문에 있는 필드 설명과 여러 줄에 걸친 메시지명, 독립 식 | 여섯 곳을 일반 문장으로 복원하고 실제 식은 유지한다. | SPDM 28·52·63·90~91·119쪽의 문자 배치, 목록 참조와 쪽 경계 및 기존 13개의 독립 식과 다른 6종 결과를 비교한다. |
| compose-offset-response | 여백 번호 분리 후 가운데 정렬된 오류 응답 설명과 실제 식 | 등호·슬래시가 있어도 이어지는 설명만 문단으로 유지 | SPDM 1.2.0 95쪽·1.2.1 97쪽의 271자와 다음 목록, 끊긴 순번·수식 및 오프셋을 대조한다. |
| compose-footer-rule | 반복 구분선과 쪽 번호, 양쪽 문단과 공백·가까운 표·캡션·하단 이미지 | 확정된 구분선만 꼬리말로 옮기고 문단 연결과 공백, 다른 영역과 관련 지적을 보존한다. | 7종의 쪽별 제외 근거·도형 요청·문자 지도·본문과 쪽 경계 연결을 대조한다. |
| compose-footer-facing | 인쇄 쪽 번호가 있고 구분선이 홀짝에 맞춰 오르내리는 경우 | 각 외곽 원래 위치의 꼬리말 근거를 돌려주고 나머지 그림은 유지한다. | NVM Command Set 1.1과 1.3에서 쪽별 원문과 저장할 그림·인쇄 번호, 캡션을 대조한다. |
| compose-baseline | 마지막 한 칸 아래의 닫힌 가로선, 선 누락 및 다른 내용과 접촉 | 표 아래의 획이 맞을 때에만 도형의 위치를 원문 근거로 남기고 원래 표를 판독한다. | Base 그림 202의 네 열과 행 병합·설명·끝 주석, 각 문자와 구분선 위치 및 나머지 표의 변동을 대조한다. |
| compose-bands | 페이지 경계에서 이어지는 조건절과 줄마다 닫힌 배경 및 독립된 꼬리말 | 본문의 필드 비교식과 조건의 주어와 줄별 배경을 확인해 한 문단으로 이어 읽고 원문 위치를 남긴다. | Base 98~99쪽의 924자·10개 행 배경과 꼬리말, 단절·추가 선·다른 주어·다른 절 및 7종의 문단과 도해를 비교한다. |
| compose-inline-token | 본문과 고정폭 식별자의 간격·방향·공백·글꼴 경계, 추가 식별자, 이웃 문단, 실제 두 단 및 공백 줄 | 확인된 한 행만 재구성하고 이웃 문단 경계와 근거가 불충분한 다중 식별자의 분리를 유지한다. 두 비공백 줄이 있는 다단 성분만 지적한다. | Opal 24·72·79쪽과 Core 본문, 합성 경계의 분리·연결과 모든 문자 매핑 대조 |
| compose_document-15 2절 3단계 후보 재정리 | 새 텍스트 표 후보가 기존 후보와 포함 관계 없이 겹침 | 격자 구성 전에 TABLE_OVERLAP으로 통합, 중복 표·셀 출력 없음 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| compose_document-16 2절 5·10단계 미확정 그림 | 표 탐지 실패 + 도형 영역 | 확정 그림으로 전환하지 않음. 임시 figure·uncertain, native 문자 evidence, figure_internal 없음 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| compose_document-17 2절 11단계 참고 그림 | 미연결 번호 캡션 두 개, 영역 없음 | 전체 페이지 참고 figure 하나, caption=null, 해당 문자는 본문에 한 번, FIGURE_REGION | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| compose_document-18 4절 3단계 캡션 키 | 나머지 병합 조건은 같고 Table 1 다음 Figure 1 | 병합 없음, TABLE_CONTINUATION | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| compose_document-19 4절 3단계 연속 근거 | 같은 번호 없는 캡션·같은 열 배치, 반복 머리글·열린 행 없음 | 병합 없음, TABLE_CONTINUATION | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| compose_document-20 4절 3~6단계 캡션·머리글 | 같은 번호 없는 캡션과 반복 머리글, 나머지 병합 조건 충족 | 하나로 병합, 캡션·머리글 출력 각 한 번, 뒤 원문은 evidence·repeated_header | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| compose_document-21 2절 10단계 그림 내부 | 그림 영역 안의 native 글자 | figure_internal 근거만, paragraph 생성 없음 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |

NVM Command Set 33쪽, NVMe-MI 33~34쪽 Figure 16, SPDM 21~22쪽, TCG Core 물리 19·22쪽, Opal 물리 69쪽, SIIS 물리 64~65쪽을 사람이 확인한 캡션·종류·셀·섹션·원문 조각 정답과 비교한다. 후보 수와 의미상 표·그림 수를 혼동하지 않는다. 자동 판정 불가 사례는 미확정 반환과 수정 파일 경로까지 검증한다.

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| compose-rotated-cell | TCG Core 물리 284쪽 Table 230, Opal 물리 24쪽 Table 13·14 | 세로/가로 제목의 원문 문자열·셀 위치·매핑 보존; 인접 열 문자 혼합 없음 | 고정 자료·실패 주입으로 값·순서·입력 불변을 대조한다. |
| compose-mixed-direction | 한 셀에 0도·90도 혼합 또는 None 문자 | unread·uncertain·CELL_TEXT_ORIENTATION; 근거 조각 유지, 승인 불가 | 고정 자료·실패 주입으로 값·순서·입력 불변을 대조한다. |
| issue-contract-01 코드별 정확한 값 | 각 코드의 최소 발생 입력 및 후보 배열 순서 변경 | 지적 생성표의 targets·message·evidence·H가 정확히 일치; 시각·난수 영향 없음 | 고정 자료·실패 주입으로 값·순서·입력 불변을 대조한다. |

### 줄 연결 결과의 소유 객체 연결 검증

[../../05-text/02-join_lines/design.md](../../05-text/02-join_lines/design.md)의 내부 경계 사례는 해당 함수에서 검증한다. 여기서는 실제 build_lines·inline_neighbors·join_lines를 연결한 compose_document 반환값을 검증 코드에서 [../../03-validate/01-check_document/design.md](../../03-validate/01-check_document/design.md)에 전달해, 소유 Element/Cell로 옮긴 매핑까지 유효한지 확인한다. 이 연결 검증 전에 세 공통 함수·compose_document와 check_document의 구현·개별 검증이 준비되어야 한다. compose_document가 check_document를 직접 호출하도록 변경하는 요구는 아니다.

각 fixture의 나머지 상태는 정상·확정으로 준비한다. 출력 구간은 해당 text 또는 caption.text 기준이며, 원문 인덱스는 각각 그 내용을 소유한 fragments 기준이다. 캡션 앞에 다른 원문 조각이 있는 사례를 포함하고, 삽입 공백의 None 참조에는 소유 조각 수를 더하지 않는다.

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| compose-map-body 3절 3~4단계 본문 연결 | 같은 페이지·0도이며 같은 paragraph로 묶이는 A,B 두 줄 | 본문 text="A B"; 출력 맵은 A (0,1), 공백 (1,2), B (2,3); field=text, 원문 맵은 최종 Element.fragments의 해당 조각을 참조 | compose 반환에서 문자열·구간·원문 참조를 확인하고 check_document가 ()를 반환하는지 검사한다. |
| compose-map-caption 2절 1·7단계와 3절 4단계 캡션 연결 | 정상 표와 단일 연결된 두 줄짜리 굵은 번호 없는 캡션 A,B; 소유 Element에는 내용 근거 조각도 존재 | caption.text="A B"; 같은 출력 구간에 field=caption.text, 원문 맵은 최종 Element.fragments의 role=caption인 A/B 조각을 참조; 공백 참조는 None | 내용 근거를 캡션 원문으로 잘못 참조하거나 출력 구간을 다시 이동하지 않는지 검사한 뒤 check_document의 () 반환을 확인한다. |
| compose-map-cell 2절 8단계와 셀 읽기 계약 | 정상 2×2 표의 셀 하나에 같은 방향의 A,B 두 줄; 다른 셀은 독립 문자. rotation=0과 90을 각각 실행 | 해당 Cell.text="A B",value_state=present; 같은 출력 구간에 field=text, 원문 맵은 그 Cell.fragments만 참조; 캡션·다른 셀 문자 혼합 없음 | 셀 구성 뒤 행/열·방향·원문 위치와 맵을 대조하고 check_document의 () 반환을 확인한다. |
| compose-cell-identifier | 같은 셀의 일반 문장과 고정폭 이름, 바로 옆 열의 글자·반복 머리글·회전·중첩·미독 | 셀 안에서만 이름을 제자리로 옮긴다. 셀 격자·병합·상태·다른 셀은 유지한다. | Opal 10·11·23쪽 네 셀의 원문 문자 순서, 합성 반례 및 7종 표의 매핑·회전·머리글·연결·캡션을 전후 대조한다. |
| compose-cell-note | 표 19·31·32·35의 UID, PIN, 숫자 뒤 위첨자와 실제 두 자리 수·거듭제곱 | 번호는 별도 근거 한 조각, 나머지 문자는 본문과 매핑에 한 번씩 보존 | 7종의 원문 ID와 표 위치·열 제목·주석·저장 후 복원 결과를 대조한다. |
| compose-cell-changes | 표 안에서 한두 줄의 반복 참조·여러 쌍·올린 숫자·미판독 칸 | 확정한 인용에서만 각각 대응한 원래 외곽을 보존한다. | Base 2.4의 여러 쪽에 걸친 표, 병합 칸, 285쪽의 숫자 5개에서 기존 셀·문자·지도와 판독 근거를 대조한다. |
| compose-name-break | 줄 사이의 합성 공백과 원문 공백, 같은 모양의 불연속 식별자, 캡션과 수식 | 다른 표기 또는 열거 근거가 있는 명칭의 합성 공백만 제외 | Opal 18·33·77쪽과 7종의 해당 경계 및 밑줄 양옆의 실제 공백·원문 매핑을 대조한다. |
| compose-compound | 행 경계에 걸린 웹 주소·약어·복합어와 연산·범위 기호 | 이을 표기 26곳의 합성 공백만 없애고 같은 조각의 부호와 뺄셈식 12곳은 유지한다. | 7종의 해당 원문 순번과 공백·연산·위치·영향을 받은 지적의 근거를 비교한다. |
| compose-map-invalid 최종 매핑 위반 검출 | 정상 compose-map-body 반환을 깊은 복사한 뒤 B의 출력 구간만 (1,2)로 바꿈 | 공백과 중복되고 실제 B가 빠진 결과를 check_document가 StructureError로 거부 | 정상 결과와 고의로 손상한 결과를 각각 검사해 문자열 일치만으로 통과하지 않는지 확인한다. |
| compose_document-version-scope 범위 | SIIS 1.11의 5·9.3과 1.20의 6·10.3·11, 각 보조 절·타 인터페이스 절 | 등록된 scope만 적용하고 상위 경로 보존·다른 인터페이스 요소 제외 | 버전별 고정 Layout과 ScopePolicy로 분류 결과를 대조한다. |

### 도형·본문·페이지 경계 처리 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| compose-table-stroke | 정상 표 후보의 수평·수직 외곽 획이 bbox보다3포인트이하/초과 돌출, other선 | 허용차 안의 획은 별도그림으로 만들지 않고 원래격자를보존; 초과/other선은 기존도형·종류판정 유지 | 경계합성 및 Opal24 Table13/14의7/4열·셀·캡션 매핑 대조 |
| compose-table-corner-frame | 셀 모서리의 작은other/지지선없음/3초과, 하나의표를감싼네변프레임/다중표/래스터/내부제목/불완전프레임 | 근거있는테두리만제외하고격자·외곽evidence·캡션을보존; 격자밖Example문자는본문에유지; 나머지는기존종류미확정규칙 | 합성경계와SPDM22세표의열·행·캡션·소속·원문소유/매핑을독립대조 |
| compose-cell-rounded-background | 한셀안한줄native문자의닫힌둥근배경, 내부대각선/긴모서리/다중줄/빈영역/셀밖반례 | 닫힌작은배경의곡선만표종류판정에서제외,모든원문문자와매핑보존; 반례는기존미확정규칙 | SPDM22 Generic표3행·5열및셀원문대조,합성반례·Opal회귀 |
| compose-boundary-furniture | 공백요소·반복native없는h/v장식선,비반복/이미지/캡션/native/other/너비높이/위치반례 | 출력과원문매핑은유지하고적격장식/공백만경계비교에서제외,기존병합조건유지 | NVM33~34/MI33~34/SIIS64~65원문중첩·병합·머리글및캡션증거와합성반례대조 |
| compose-early-table-break | 같은번호캡션·확정반복머리글을가진인접쪽표가.8/.2창밖,번호/문구/미독/빈머리글/소속/열/중간본문반례 | 강한연속근거가있을때만위치창대체;나머지전제와반례보류유지 | MI33~34 Figure16의큰중첩후속행·반복헤더/캡션·merged계보/중첩참조/원문매핑대조 |
| compose-body-rounded-background | 동일 본문 행의 작은 둥근 코드 배경과 서로 다른 글꼴로 나뉜 줄, 단독 라벨·캡션·다른 소속·방향·표/이미지 겹침·연결된 도형·여백/높이 경계 반례 | 배경은 빈 위치 근거로 보존하고 본문의 명령어·쉼표를 x순서로 복원한다. 글로벌 줄 계약과 반례의 기존 그림 처리는 유지한다. | SPDM21 두 문장과 여섯 명령어의 내용·소속·매핑, 흐름도 라벨 보호, 합성 반례와 SPDM22/Opal24 영향 대조 |
| compose-spdm-code-background | SPDM 한 줄 배경, 같은 줄의 여러 코드, 본문·공백과 여백 번호, 표·굵은 제목·여러 줄 예시·이월 조각 | 표시 문자·원문·매핑과 배경의 단일 귀속을 보존하고 별도 구조·문단 경계를 넘지 않는다. | 판별 발췌의 저장과 재개봉, 선·글꼴·공백·이웃을 변형한 반례와 기존 배경을 대조한다. |
| compose-wrapped-call | 여러 행에 인쇄한 서명 확인 함수·같은 외곽의 다른 이름·절 경계 | 본문의 짝만 함께 복원 | SPDM 1.2.0~2·1.3.0의 여덟 호출과 주변의 실제 표·그림, 인수 공백과 쉼표 및 ID를 대조한다. |
| compose-code-stack | 연속 행의 이름과 같은 칸 안에서 독립한 표가 검출된 경우 | 실제 코드 행만 상위 셀에 돌려놓고 하위 위치를 보존 | SPDM 원문과 판본별 이름·소속·잘못된 표의 위치·실제 중첩 표 유지, 추가 격자·이미지·누락 칸·모서리 반례 대조 |
| compose-neighbor | 외접 범위에만 들어온 다른 이름 또는 상위 표 왼쪽에 맞춘 하위 후보 | 섞여 읽힌 필드 이름과 원래 칸을 보존하고 별도 경계는 유지한다. | SPDM 1.2.2의 102·128쪽과 다른 판의 분리한 칸, 실제 안쪽 표와 근거를 비교한다. |
| compose-folded | 오른쪽에서 다음 줄의 왼쪽으로 이어지는 배경과 함수 이름 | 확인된 쌍만 같은 상위 칸에 보존 | SPDM 1.2.0 78·111쪽, 1.2.1 80·113쪽의 원문 순서 및 실제 격자와 남은 선을 확인한다. |
| compose-prose-candidate | 가로 3칸짜리 본문 후보와 주변 줄 | 별도의 표는 만들지 않고 본문 문자와 후보 위치를 유지 | SPDM 1.2.0 150쪽·1.2.1 153쪽·1.3.0 170·235쪽의 원문과 표시, 실제 인접한 표·그림을 비교한다. |
| compose-bridge-field | 확인한 세 칸 설명문에 오류 코드 비교와 두 이웃 문단이 있는 경우 | 한 배경에 든 비교식에 한해 앞뒤 문장과 연결 | 같은 높이의 오른쪽 절과 분리선, 비교식 밖 계산 기호, 실제 문장·셀 및 위치 근거를 대조한다. |
| compose-tall-left | 본문과 다음 줄 첫 코드 사이의 연속 ID, 오른쪽 끝 위치가 다른 열거 | 실제 들여쓰기와 문단 구분 유지 | SPDM 1.2.0·1.2.1의 CHUNK_SEND와 1.3.0의 DELIVER_ENCAPSULATED_RESPONSE 및 단독 코드의 앞뒤 문자·영역·절을 대조한다. |
| compose-code-row | 본문 참조 안의 코드명, 목록 소개와 실제 도해 캡션에 있는 코드 | 원문 순서로 표시하고 별도 그림에서 제외 | SPDM 1.2.0·1.2.1의 표 43 설명, 1.2.2의 여섯 목록과 1.3.0 그림 14에서 코드 94자와 표제·본래 영역을 비교한다. |
| compose-list-support | 도입구 뒤에 실제 목록 첫 항목이 있고 같은 문구가 표·이미지 안에도 있는 경우 | 원래 순서와 들여쓰기를 만족하는 한 항목만 확인하고 굵은 도입 행을 앞뒤 문단과 분리 | 실제 목록 도입 21건과 회전·범위·제외 반례를 비교한다. |
| compose-list-plain | 일반 굵은 글꼴의 서명 문구, 위쪽 참조와 첫 항목, 쪽바꿈 | 도입만 분리하고 다른 문장·표·그림 유지 | SPDM 1.2.2·3 131쪽과 1.3.0 151쪽 등 11판에서 앞 참조와 목록 대상 ID를 대조한다. |
| compose-measurement | 참조 뒤의 비트 범위와 측정값 또는 다음 요청 문장 | 같은 측정 설명을 한 문단으로 묶으며 실제 표는 보존 | SPDM 1.2.2 99쪽과 1.3.0 118쪽의 표 번호·접점의 문자 순서와 문단 경계, 목록과 첨자 사례를 대조한다. |
| compose-list-low | 낮은 배경을 쓴 도입과 첫 인증 항목 | 모든 이름을 실제 위치와 원문으로 표시 | 7판 42곳의 원문 ID, 글자 수와 VCA의 소속, 앞 참조문·다른 명칭을 대조한다. |
| compose-caption-edge-overlap | 캡션bbox와기존표/이미지의최대3pt겹침·native중심외부/내부/경계·초과·0거리동률·다른장애물 | 외부문자중심인미소겹침만허용하고추정표중복방지,원래bbox/격자/캡션매핑보존 | Core19 Table01·22 Figure1·284 Table230의77셀/세로헤더 및합성경계·기존정상간격회귀 |
| compose-informative-background | Begin/End Informative Content로닫힌다중행직교본문배경과표식/회전/이미지/표/제목/내부선/닫힘/폭반례 | 배경만빈위치근거로남기고표식·본문을TextContent에보존,실제그림·표는기존처리 | Core22 두문단과Figure1분리·원문매핑·소속및합성반례·페이지병합근거보존 |
| compose-comment-band | TCG Opal 및 SIIS의 행별 회색 배경과 명시된 설명 표식 | 코드·공백·목록·표식을 본문으로 보존하며 실제 그림과 표제는 유지한다. | 두 계열의 시작과 종료 문구, 분할된 코드 행, 끊긴 설명, 도형과 표 간섭, 두 괄호 속 필드값과 독립 수식, 쪽 경계에서 선택한 표식·설명 내용과 이웃 본문, 글자 ID와 매핑 및 지적의 전후를 대조한다. |
| compose-function-block | 독립 식의 둥근 배경, 실제 도해, 인증서·번호 붙인 메시지 열거 | 식 13개에는 원문과 배경을 보존하고 도입 목록 5개와 문단 8개를 각각 연결한다. | SPDM 62~75·121~128쪽, 75~76쪽 변수 설명 및 도해와 다른 6종의 원문·매핑·식과 자산 요청을 대조한다. |
| compose-signature-frame | 높은 배경 안에서 서명 문구 또는 인수가 줄을 바꾼 호출과 연결 식 | 해당 식만 수식으로 읽고 모든 글자와 단어 간격을 보존 | SPDM 1.3.0 110·127·128·214쪽과 대응하는 1.2 판의 실제 그림, 표·요청·도입·설명을 대조한다. |
| compose-caption-after-bands | 같은 캡션 근처에 놓인 3개 이상 맞닿은 설명 띠, 단일 상자, 수평선만 있는 상자, 빈 중간 띠, 불완전한 양끝 | 시작·끝 표식과 글자가 있는 닫힌 띠가 모두 맞을 때만 설명문으로 보존한다. 다음 그림·표의 캡션을 가로채지 않는다. | Core 22·43·54·90·137·165쪽의 설명문·뒤따르는 캡션과 기존 영역 대조, 합성 띠별 경계 검사 |
| compose-detached-stroke | 설명 배경 내부의 독립 수평선·수직선, 바깥 고립 선, 근접 캡션과 표 추출 실패 | 안쪽 선이나 캡션 연결 가능성, 표 후보 불확실성이 있으면 원문 그림을 유지한다. 바깥의 고립 선은 배경과 무관하다. | 면적이 없는 선을 바깥 변에서 6포인트 넘게 떨어뜨려 선분 유무별 최종 후보와 자료 영역을 대조한다. |
| compose-background-boundary | 본문과 설명 시작·끝 표식 또는 한 줄 주석이 같은 왼쪽 위치와 가까운 높이에 놓인 경우, 다음 페이지 소문자 문단 | 배경 앞뒤 일반 문단에 설명이나 주석, 배경 위치가 섞이지 않는다. 배경 안에는 기존 줄 연결을 적용한다. | Opal 18·34·35·74·77쪽과 합성 경계에서 문단별 문자 ID, 빈 근거, 페이지 연결과 지적을 대조한다. |
| compose-decoration-guard | 아래·위 캡션의 거리와 가로 겹침 경계, 밑줄 위의 글자 중심에 닿은 이미지·도형·표, 중앙에 놓인 수식 후보 | 기존 영역과 캡션 결합을 보존하고 대체 그림·누락 근거가 생기지 않는다. | 기존 버전과 해당 쪽의 요소·영역·캡션·지적을 대조한다. |
| compose-revision | 한 문장에 인접한 같은 그림 참조의 밑줄과 취소선 | 두 표기와 각 외곽의 근거는 남고 별개 그림은 없다. | Base 2.4 38·39·70·106쪽과 목록, 행을 바꾼 번호·근접 캡션·간섭·추출 실패의 문자, 매핑, 영역 요청과 지적을 대조한다. |
| compose-revision-list | 변경 표기가 포함된 도입 문단 또는 앞 항목의 끝과 뒤의 목록 | 명시적인 도입과 간격이 확인될 때만 새로 연결한다. | Base 2.4 440·648·706쪽과 같은 절·다른 절, 불확실성, 세로 간격 및 표시가 두 요소 밖에 있는 반례를 대조한다. |
| compose-revision-bar | 같은 쪽 여백의 짧은 막대와 변경 표시, 간섭하는 표·도해·다른 본문 줄 | 막대에 대응하는 줄만 근거를 가져가고 다른 그림과 미확인 막대는 보존한다. | Base 2.4의 원문·관련 ID·저장 영역과 남은 지적, 홀수·짝수 및 후보 순서를 바꾼 반례를 대조한다. |
| compose-wrapped-mark | 쪽 오른쪽의 첫째 또는 둘째 그림 참조가 공백 뒤에서 다음 줄로 넘어감 | 실제 표시 세 구간만 근거로 남긴다. | 2.4의 두 줄 인용 177곳, 454쪽의 문장 끝과 실제 그림 표제, 직전 줄·번호·근접 후보 수가 바뀐 경우, 간섭·목록·원문 ID와 매핑을 대조한다. |
| compose-before-label | 다음 번호 제목 근처의 본문 표시, 제목과 인용 번호가 다른 경우 | 실제 제목 연결과 소속이 확정된 앞줄의 표시만 원문 근거로 남긴다. | 2.4의 117쌍에서 표제·영역·문단·목록·근거, 571쪽 소속과 815쪽 여러 줄 제목을 포함한 반례를 비교한다. |
| compose-shared-changes | 같은 군으로 묶인 연속 참조의 16·24획 또는 추가 네 획 | 일부만 제거하지 않고 도형 전체에 대응할 때만 본문 근거가 된다. | Base 2.4 573·576·654·669·670·700쪽과 238쪽의 다른 획, 간격·번호·누락과 제목 경쟁을 비교한다. |
| compose-margin-notes | 쪽 오른쪽에서 잘린 편집 메모와 실제 표가 한 도형으로 엉킨 경우 | 메모 글자와 지적을 보존하고 편집 획만 그림 판정에서 분리한다. | NVMe Base 2.4 9쪽의 13곳, 641쪽의 표 경계와 다른 판본·범위 제한·추출 실패·잘림 지적 없는 예를 대조한다. |
| compose-note-grid | NVMe Base 편집 메모와 2열 비트 표·변경 막대가 연결된 경우 | 표 안의 두 참조·테두리를 확인해 실제 칸과 막대를 구분하고 확인 불가 시 원래 후보 유지 | 2.4의 435·563쪽에서 두 격자, 표제·원문·주석·쪽 근거, 406·549쪽의 다른 격자와 나머지 모든 편집 메모 쪽, 표시나 인용이 빠진 경우를 비교한다. |
| compose-firmware | 컨트롤러 식별 표의 펌웨어 갱신 설명에 비트 표의 격자가 섞인 경우 | 260과 세 표시가 같은 행에 남고 설명에 6행 2열 표가 들어간다. | 원본 22칸의 위치, 실제 겹선과 마지막 작은 공백, 7번부터 0번 배정 및 이웃 쪽의 반복 머리글과 표 연결을 확인한다. |
| compose-touching | 양쪽 열과 밑변이 한꺼번에 합쳐진 완료 사건 또는 상태 설정 표 | 각각 바깥 4행과 안쪽 4행 또는 바깥 3행과 안쪽 5행이며 끝 공백은 바깥에 있다. | 겹선과 표제, 필드·정의 순서, 제외 문자와 이웃 표 및 원문 16칸의 배정을 대조한다. |
| compose-status-inset | 완료 사건 뒷부분의 안쪽 설명만 세로 세 칸으로 검출됨 | 09:08에 담긴 15:1과 0의 비트 열 및 두 설명을 따로 읽고 11:10과 인접 쪽의 바이트 번호를 보존한다. | 판본별 제목·본문과 실제 반복 머리 및 이전 쪽 병합, 작은 공백, 대조군의 다른 안쪽 표와 바깥 셀을 확인한다. |
| compose-continued-edge | 마지막 표의 격자가 좁아져 쪽 번호 위 반복 구분선과 도형으로 연결되는 경우 | 양쪽 머리와 인쇄 경계에 맞춰 각각 두 열 또는 네 열을 보존하고 앞뒤를 이어 읽는다. | 표 안의 칸과 반복 머리·표제, 제외한 꼬리선과 다음 절과의 간격, 선이 없거나 제목·소속이 다른 경우를 비교한다. |
| compose-inline-gap | 한 줄의 연속 공백 사이에 들어가는 고정폭 식별자, 공백·글꼴·방향 불일치, 추가 이웃·다중 식별자 | 유일한 양쪽 경계가 있을 때만 단어를 원래 자리에 넣고 소속·원문 매핑·배경 근거를 보존한다. | Opal 34쪽 Get이 앞뒤 문장 사이에 한 번 나오는지와 합성 반례를 확인한다. |
| compose-inline-spacing | 코드 배경에 맞닿은 괄호와 문장부호, 배경이 없거나 다른 글꼴·방향·근거인 행 | 해당 위치의 합성 공백만 제거하고 원문 순서와 모든 원문 공백을 유지한다. | 실제 SPDM을 포함한 7종의 본문·문자 매핑·배경과 반례를 비교한다. |
| compose-inline-high | 높은 코드 배경에 맞닿은 부호 | 실제 공백과 별도 이름은 유지하고 합성 공백만 제외 | SPDM 1.3.0의 57쪽 표 8과 170쪽 본문에서 이름의 끝과 마침표·쉼표를 확인한다. |
| compose-field-reference | 코드 배경이 양쪽으로 나뉜 필드 참조와 서로 다른 문장 | 필드 사이에 넣은 공백만 제외 | SPDM 본문과 표·목록의 글자 ID, 매핑·배경·줄과 단어 경계, 표 안의 별도 연결어를 대조한다. |
| compose-cell-spacing | 수평 단일 열·세로 병합, 머리행·다른 셀·반복 배경·실제 공백·캡션·기존 주석 | 셀의 확인된 합성 공백만 제거하며 머리행과 배경 및 원문 위치를 유지한다. | SPDM의 38표 75셀·149곳과 65·116쪽 경계, 7종의 문서 및 지적 후보를 비교한다. |
| compose-inline-flow | 두 문장 사이가 코드의 안쪽 여백 때문에 짧게 들여써진 경우와 문장 종결·단 구분·중간 선 | 이어지는 구절만 연결하고 문장의 열린 괄호와 명칭의 실제 공백 근거를 유지한다. | SPDM 27개 문장 중간과 122쪽 종결부호, 다른 6종에 대해 읽기 순서와 요소 관계를 비교한다. |
| compose-inline-return | 코드로 시작한 앞줄에서 뒷줄이 본문 위치로 돌아온 경우와 새 문장 | 같은 문장 10쌍만 연결하고 도입 문단 전체를 참조한다. | SPDM 원문 순서와 62쪽 목록 참조, 109쪽 명칭, 종결부호가 있는 11쌍과 나머지 6종을 대조한다. |
| compose-assignments | Opal 14·15·17쪽 이름·값과 꺾인 값, 같은 위치의 한두 행 또는 실제 다단 | 확인한 행만 list로 묶고 표와 불분명한 열은 유지 | 각 항목의 원문 ID·표식·매핑·읽기 순서, 누락·중복과 기존 7종을 대조한다. |
| compose-options | Opal 17·18쪽의 숫자별 설명, 일반 본문 o와 이어진 줄, 중앙 정렬 수식, 숫자 설명의 뒷줄과 겹친 독립 공백 | 상위 항목과 정렬이 확인된 행만 복원하고 기존 본문 o·목록·수식 판정과 이웃 공백·문단의 ID 유지 | 원문에서 숫자 범위와 이어진 줄의 들여쓰기를 확인하고 조각·소속을 검증한다. |
| compose-tab-label | 앞뒤 항목과 탭을 맞춘 단독 등호 값, 이웃 부재·열 불일치·다른 섹션 | 일치하는 한 항목만 연결하고 남은 공백·열·이웃 목록을 보존한다. | Opal 24쪽의 실제 공백과 ID, 14·15·17·18쪽의 이전 판독 및 7종을 대조한다. |
| compose-field-if | 굵은 목록의 필드명을 다시 쓰는 조건문, 유사한 다른 이름·다른 문장·이름 또는 문단의 다단 배치·경계 실패 | 근거가 충분한 조건문의 두 문단만 병합한다. | Opal 66·67쪽의 ID·실제 공백·페이지 위치·앞뒤 관련 요소와 병합 검수 단위, 기존 경계 반례를 대조한다. |
| compose-cover | 첫 쪽의 발행 정보와 비슷한 본문·긴 서문·다른 소속·다단 | 표지에서만 정보별 문단을 나눈다. 원문 위치와 공백·검수 이력의 규칙은 유지한다. | Opal·Core의 표지와 7종의 쪽별 결과, 첫 쪽의 검수 입력과 해시를 대조한다. |
| compose-frame-order | 그림 안에서 반복된 고정폭 식별자와 본문 조각, 다른 칸·이미지·화살표·도표·확정 그림·미배정 캡션 | 한 그림의 순서가 확인된 근거만 복원한다. 분류와 저장된 그림을 유지한다. | Opal 78·79쪽 6행과 나머지 그림의 ID·조각·문자·자산과 지적, 7종 회귀 및 합성 경계 대조 |
| compose-method-lines | 표제 없는 Core 호출 상자에서 들여쓰기와 특수 공백이 다른 근거 줄로 나뉨 | 해당 원문만 물리 행별로 모으고 호출·응답 원문과 그림의 상태·자산은 유지한다. | 29·140·198·208쪽과 나머지 호출 상자, 다중 영역·래스터·표·다른 규격·보류 조건과 지적 및 증거 재생성을 대조한다. |
| compose-blank-link | 내용과 원문이 모두 빈 문단 또는 공백뿐인 문단 다음의 목록·수식, 실제 문자·각주·영역·페이지와 섹션 경계 | 공백뿐인 직전 문단을 향한 참조만 보류한다. 기존 공백 문단과 유효한 연결은 유지한다. | Opal 14~17·24·35·66쪽과 7종 참조·전체 원문·검수 단위 해시, 합성 경계 및 후속 병합의 대상 ID를 비교한다. |
| compose-flow | 본문 들여쓰기가 일치하는 여러 줄과 새 목록, 제목 뒤 설명, 넓은 간격과 복원한 식별자 | 이어지는 목록의 첫 표식과 문장만 합치고 별도 단·배경·새 단락은 유지한다. | Opal의 기존 목록 뒤 47곳, 분리 유지 13곳과 문장 경계 47곳의 문자 ID 및 지적·참조를 7종 기준과 비교하고 SPDM의 평소 줄 간격인 0.50~0.60배에서는 일반 문단을 분리하지 않는지 확인한다. |
| compose-list-height | 앞선 목록 뒤에 들여 쓴 문단이 다음 목록 첫 줄과 같은 행인 경우 및 더 위에 있는 경우 | 세로로 겹치는 줄은 독립 문단으로 판단해 참조를 제거하지 않는다. | Core 61쪽과 Opal 76쪽의 줄 좌표와 참조 조건을 대조한다. |
| compose-paragraph-start | 번호별 참고문헌, 별표 주석, 인접 안내문, 넓은 간격의 끝 문장 | 독립 항목마다 구분하고 다음 줄의 버전과 이어지는 문장은 보존한다. | Opal 9·26·35·37·39·67·73·76쪽의 위치와 머리·꼬리 및 67쪽 열 이름의 참조를 비교한다. |
| compose-justified | 양쪽 정렬 문단의 쪽 경계와 실제 이어진 문장 | 앞 문단에 다음 첫 단어가 들어갈 자리와 두 끝 문장이 모두 확인된 경우에만 연결 지적을 생략한다. | Base 93→94쪽 등의 두 문단과 7종 전체에서 내용·위치·종류·지적을 대조한다. |
| compose-list-page | 73쪽 a)와 74쪽 첫 문단 및 b), 같은 글머리표 사이의 세미콜론과 접속사, 순번·배치·경계가 다른 예 | 확인된 첫 항목만 두 쪽에 걸쳐 이어지고 표식·모든 원문 조각을 유지한다. 뒤 항목이 앞 항목 꼬리를 설명으로 참조하지 않는다. | 원문과 반례에서 계보·참조·검수 단위와 저장 후 다시 읽은 결과를 확인한다. |
| compose-measurement-page | 서명 바이트를 제외한 응답 설명의 쪽바꿈과 다음 문단 | 원래 목록 표식과 두 쪽의 글자·배경 및 다음 문단 보존 | SPDM 1.3.0 127~128쪽의 156자·후속 여백번호와 주변 그림·표·절에 걸친 사례를 대조한다. |
| compose-authentication-page | 인증 설명 표의 뒤에서 쪽이 바뀌고 이어지는 요청자 인증 문단과 별도의 다음 설명 | 하나의 번호 목록과 두 쪽의 문자 323개 및 나머지 문단을 보존 | SPDM 1.1.5의 79~80쪽과 다른 판의 같은 쪽 목록 및 경계 반례를 대조한다. |
| compose-list-columns | 고정폭 이름을 한 줄로 복원한 영문 순번 목록과 같은 높이의 다른 단이 남는 대조군 | 실제로 나란한 단이 없는 복원 행만 연속 표식·정렬 조건을 추가 검사한다. | Core 83~84쪽 및 213~214쪽의 문장 연결과 같은 행에 다른 열이 있는 합성 입력을 대조한다. |
| compose-identifier-order | 한 줄에 여러 개의 식별자·실제 쉼표와 슬래시·글머리표·문장 양끝의 단어 | 문자 ID가 가로순으로 연속될 때만 해당 행을 복원하며 실제 공백과 원문 철자를 보존한다. | Opal 26·36·73·75·77·78·79쪽의 원문 ID와 어절 순서, 검수 조각, 글머리표와 7종의 새 지적·누락·중복을 대조한다. |
| compose-identifier-block | 다른 섹션, 표·캡션·그림·선 간섭, 다른 줄의 문자 또는 기존 복원 행 중복 | 일부 단어만 새로 끼우지 않고 앞선 단계의 결과를 유지한다. | 합성 반례에서 입력과 반환값 전체를 대조한다. |
| compose-space-font | 일반 문장 중간이나 끝에서 고정폭 공백만 따로 떨어진 경우 | 실문자를 원위치로 돌려놓고 다른 행과 열은 그대로 둔다. | Core 234·275쪽의 원문 ID와 공백 수, 이웃 문단의 순서를 대조한다. |
| compose-mux | 표제 아래의 좌우 쓰기와 읽기 | 표식과 두 도해를 한 그림으로 보존 | MI의 그림 166의 두 후보와 캡션, Write·Read 및 다음 본문·표의 경계와 원본 자산을 확인한다. |
| compose-bus-evidence | Write·Read와 안쪽 이름을 포함한 신호 조각과 분리된 전송 예제 | 원래 글자를 그림 근거에 한 번 남기고 중복 문단·중복 그림을 만들지 않는다. | MI 143·151·152쪽의 캡션과 신호 원문 ID, 조각 순서와 위치, 저장된 PDF·PNG 근거 및 독립 문단을 대조한다. |
| compose-example | SMBus와 I2C의 예제 1~4 | 각 캡션과 신호 전체를 같은 그림으로 보존 | 네 표제의 원문 순서·위치와 원래 바이트 셀, 공백, 인접 본문, 영역 PDF·PNG의 여백을 대조한다. |
| compose-appendix | 두 줄의 부록 제목과 같은 쪽의 북마크 | 하나의 완전한 제목으로 보존 | MI 9판의 부록 A와 B, 첫 문단과 제목 영역·캡션·소속과 ID 참조를 대조한다. |
| compose-explanation | Opal의 긴 주석·괄호 속 값, 같은 배경의 이어진 문장 | 등호가 있어도 뒤따르는 설명과 같은 문단으로 복원한다. 별표 주석은 별도 문단으로 시작한다. | 18·61·67·69·73쪽의 6개 줄과 이웃, 원문 조각·장식·매핑·소속 대조 |
| compose-keep-equation | 계산식·위아래 첨자·수식 기호, 다른 소속·다단·영역·배경 경계 | 기존 수식 판정과 지적 유지 | NVMe Base 392~396쪽과 실제 7종의 수식, 경계 반례 대조 |
| compose-text-underline | 전면부 주소, 본문 단어, 설명문 내부 밑줄과 같은 두께의 구분선·내부 도식·여러 사각형·표 후보 추출 실패 | 일치한 곳의 문자·원문 매핑을 보존하고 밑줄만 빈 근거로 남긴다. 내부 선의 근거나 외곽 검사가 실패하면 그림 후보와 기존 지적을 유지한다. | Opal 2·9·34·74쪽과 합성 경계를 대조한다. |
| compose-siis-references | SIIS 세 판의 문헌 주소, 줄바꿈과 끝 문장 부호, 바로 뒤의 설명 시작과 간섭 반례, 원문 순서 변경, 위치가 다른 사각형 | 출처 문구와 주소 글자에 대응한 밑줄만 근거로 남기고 문구·매핑·표·다른 그림을 보존한다. 같은 번호 아래 연속한 두 줄이 문단으로 이어질 때 원문 각 줄과 표시 공백의 대응을 유지한다. | 원문 발췌로 조립·저장·재개봉하고 합성 경계도 대조한다. |
| compose-note-background | 한 줄 표식과 전폭 사각형, 표식·크기·글자 수·테두리·제목·표·이미지·회전 반례 | 주석은 텍스트에 보존하고 별도 그림이나 임의 각주 연결을 만들지 않는다. 근거가 모자라면 기존 판정을 따른다. | Opal 35쪽과 캡션이 달린 69쪽, 72·74쪽 메서드 상자, 합성 반례에서 종류·소속·문자와 영역을 대조한다. |
| compose-grid-sides | 양끝 테두리가 격자 밖으로 분리되는 계속 표, 한쪽 테두리·인접 도형·후보 추출 실패 | 확인된 격자는 유지하고 같은 표의 반복 머리행만 근거로 남긴다. | Core 164~165쪽 표 177과 다음 표, Base 346쪽과 Opal 80쪽, 합성 간섭 사례에서 원문 귀속과 표 연결을 비교한다. |
| compose-atom | 번호 있는 표의 충돌 후보와 칸마다 이중선이 있는 Short Atom·Medium Atom | 마지막 비트 행의 모든 칸과 위쪽 병합 범위를 보존하고 머리행을 검토 대상으로 둔다. | Core 표 09·10의 13·29칸, 공백 포함 원문 전부와 인접 설명·꼬리말의 소속을 대조한다. |
| compose-atom-skip | 격자가 유효하거나 캡션·경계·필드·문자 근거가 불충분한 후보 | 원래 판정을 유지한다. | 회전·추가 획·다른 그림과 기존 정상 표를 대조한다. |
| compose-bit-column | 여러 바이트를 설명하는 표의 오른쪽 열이 부모 칸에 남은 경우 | 설명과 비트 열이 하나의 자식 표가 되며 도입 문구와 작은 공백은 부모에 남는다. | Base 243쪽 그림 262의 4행 2열, 부모 14칸·그림 263과 244쪽 계속표, 다른 영역과의 접촉·잘못된 바이트 범위를 대조한다. |
| compose-command | 위쪽 오프셋과 N-1을 포함하지 못한 미판독 후보 및 단일 Figure 캡션 | 그림과 캡션을 한 번만 연결하고 종류 확인과 원문 근거를 유지한다. | MI 74·108·111·118쪽의 네 영역과 아래 실제 표, 문자 번호·조각과 저장본 PDF·PNG를 대조한다. |
| compose-command-keep | 적격 경쟁·끼어든 본문·이미지·절 제목·정상 격자·다른 바이트 순서·다른 명령 그림 | 판정과 표제를 유지한다. | MI의 기존 도해 및 7종의 실제 표를 비교한다. |
| compose-device | 선과 칸이 겹친 계층·장치 구성도 | 위쪽 표제와 연결한 하나의 그림에 모든 원문이 남는다. | MI 12·16·19·20·21쪽의 캡션·여백·반복 문구와 회전된 생략 부호, 뒤의 실제 표를 비교한다. |
| compose-device-hold | 개수가 어긋난 장치, 셀이 판독된 표, 다른 적격 표제가 있는 경우 | 기존 판정과 지적이 유지된다. | 같은 그림의 일부 조건을 바꾸고 기존 판독 가능 표와 대조한다. |
| compose-port | 그림 위의 포트 이름과 도메인 범례가 본문으로 분리된 후보 | 포트·연결선·범례가 한 그림 안에 들어가고 원문이 중복되지 않는다. | Base 그림 16~19·75·76·410의 그림과 원문, 같은 쪽 두 그림의 독립된 연결 및 이웃 본문·표를 대조한다. |
| compose-port-hold | 잘못된 포트 수·제목, 화살촉 누락, 떨어진 범례와 이웃 본문 | 원래 처리와 지적을 유지한다. | 원문 ID·문구·각 연결선 및 다른 유효한 표를 대조한다. |
| compose-drawing-label | 내부 기능명이 굵은 이름으로 묶이거나 다른 캡션과 경쟁 | 독립적인 번호 및 연결 제안이 없는 내부 이름만 그림에 남긴다. | 같은 장치 그림에서 내부 이름의 위치와 형식, 다른 번호 캡션을 바꿔 확인한다. |
| compose-nsid | SIIS 적용 범위 도해에 표·배경·선이 겹치는 경우 | 그림 표제 하나가 연결되고 원문·그림·위치 및 미확정 검토를 유지한다. | 1.11 22쪽, 1.20 24쪽 각각 두 도해와 1.09 및 다른 형식에서의 저장·문자·활성 지적을 대조한다. |
| compose-thermal-space | 열 관리 표제와 도해 사이 간격이 표제 높이 네 배를 조금 넘는 경우 | 위 여백을 포함한 실제 간격이 네 배 이하일 때만 연결한다. | Base 2.0e 417쪽과 거리 초과·다른 제목·장애물을 대조한다. |
| compose-thermal-pair | 위아래와 축이 맞닿는 온도 눈금과 격자 | 전체를 한 그림으로 묶어 두 후보 근거를 보존한다. | Base 네 판과 격자·눈금·관계가 다르거나 경쟁하는 캡션이 있는 반례를 대조한다. |
| compose-thermal-vector | 한 도형 안의 세 눈금과 기울기가 거의 없는 긴 선 | 열 관리 표제와 범례를 포함한 그림만 남긴다. | Base 1.4b·2.0d와 다른 종류·선 개수 및 본문 간섭을 대조한다. |
| compose-spdm-diagram | 아래와 직전 쪽에 인쇄된 정식 표제, 한 칸처럼 잡힌 상자들 | 내부 표 추정과 본문 중복 없이 한 그림을 남기고 종류 검토를 유지한다. | SPDM의 인증서 모델 도해와 표제 문자·소속·자산을 대조하고 각 절과 전후 문장, 이미지로 저장된 판을 비교한다. |
| compose-spdm-log | 두 격자를 잇는 측정 로그 그림과 뒤따르는 본문·표제 | 격자·선의 원문 후보와 문자를 한 그림에 유지한다. | 격자의 위치와 셀, 후속 문단·여백·다음 그림의 제목과 미판독 수를 대조한다. |
| compose-spdm-example | 측정 로그 그림 바로 다음에 나오는 검증 예시와 두 표제 | 각 도해의 원래 표제를 유지하고 한 쪽의 본문·다음 표제에 중복이 없다. | 두 열의 상자와 작은 격자 후보, 그림 요청과 캡션 ID를 대조한다. |
| compose-spdm-events | 여섯 격자와 세로 기호가 있는 이벤트 흐름도 | 흐름도와 원문 표제는 한 그림에, 아래의 본문은 원래 문단에 유지한다. | 방향 미정 글자, 회전 기호, 표제의 소속과 그림 원문 좌표를 대조한다. |
| compose-table-bar | 읽은 셀의 반복 그림 참조와 바깥 세로선 | 표와 같은 절의 독립된 표시만 표 근거로 남기고 원문 글과 셀·표제는 그대로 둔다. | NVMe Base의 홀짝 쪽, 여러 셀·다른 영역·제목과 겹치는 경우, 별도 그림과 병합 표의 검토 근거 및 문자 번호를 대조한다. |
| compose-table-nested-bar | 변경 인용의 다음 행이나 앞 행에 안쪽 표가 있는 경우 | 변경하는 행이 안쪽 표를 담은 셀과 떨어졌을 때만 바깥 표의 근거로 보존한다. | 포함 셀까지의 세로 간격·다른 절·미확정 자식·다른 그림·연속 표 연결과 반복 머리 및 모든 셀 원문을 대조한다. |
| compose-border-changes | 인쇄 밑변과 추출 셀 밑변이 다른 반복 참조 | 한 줄에서 일치한 두 획과 여백 막대만 각각 셀과 표의 근거가 된다. | 원본 밑변·겹친 셀·다른 절·병합과 실제 저장된 원문 좌표를 비교한다. |
| compose-bar-wrap | 한 셀에서 인용 번호가 다음 줄로 내려간 추가 또는 삭제 문구 | 실제 세 위치와 같은 높이의 여백 표식을 함께 보존한다. | 검출 밑변 밖과 안의 밑줄, 취소선, 여러 셀·약간 다른 문구와 추가 획, 반복 머리·표 병합, 지적과 원문을 대조한다. |
| compose-prp | PRP 항목과 목록의 세 눈금·두 열 및 비트 위치 | 여섯 행 또는 두 행의 표로 보존하고 첫 행 확인을 유지한다. | 네 표제 형식의 실제 칸·공백·병합·원문 번호·눈금 위치·표본 근거와 표제 중복·절 경계·다른 도형을 대조한다. |
| compose-completion-head | 완료 큐의 표제와 눈금 다섯 개, 10칸 또는 11칸의 본체 | 다섯 행과 머리행, 네 DW 및 식별자 칸 | 두 표제와 눈금의 높이·번호·공백·간섭, 식별자 칸의 나뉜 선, PRP 표와 다른 표·인접 절 및 합쳐진 자료를 대조한다. |
| compose-prp-boundary | 같은 두 열·머리행의 연속 메모리와 비연속 메모리 목록이 쪽 경계에 있음 | 두 표제를 각 표에 한 번씩 유지하고 별개의 예시로 구분한다. | 번호가 바뀌거나 본문이 일치하지 않는 표는 기존 연결 검토 경로를 따르는지 비교한다. |
| compose-log-entry | 같은 절의 측정 로그 항목 표가 긴 둘째 데이터 행 앞에서 쪽을 넘김 | 두 쪽을 다섯 행으로 연결하고 앞의 로그 전체 표는 분리한다. | 표제, 필드·위치, 구분선과 다음 행의 높이, 여백 번호, 인쇄 원문·머리글과 문자 번호의 보존 및 보류 조건을 확인한다. |
| compose-identify-ns | 바깥 표의 설명 칸과 한 격자로 잡힌 두 열의 비트 표 | 모든 원래 칸과 하위 표를 유지하며 원래 설명에 한 번씩 연결한다. | NVM Command Set의 네 바이트 필드, 판본별 위첨자와 머리행·병합·원문 번호·기존 중첩 표·다른 절과 손상 대조군을 확인한다. |
| compose-mi-response-bits | 번호 있는 관리 응답의 설명 열과 독립된 비트 열 도형 | 원문·위치를 유지한 여섯 칸과 머리글 검수, 제목 하나 | 이미 바른 두 열 표, 같은 번호의 다른 표제, 원문 번호·선·이웃 후보와 제외 문자 변형을 대조한다. |
| compose-spdm-printed-box | 독립된 한두 줄 수식과 넓은 배경, 여백 번호·표제·표·다른 그림·누락된 문자나 식이 겹치는 경우 | 표시·원문·배경 위치와 분류 확인을 보존하며 다른 도해는 원래대로 유지한다. | 기존 파생 자료의 실제 문자열·선·위치와 재구성한 자형을 구분해 확인하고 합성 조립·재개봉과 반례를 대조한다. |
| compose-wrapped-reference | 숫자에서 줄이 바뀌는 인용과 독립 목록, 단·표·제목 경계 | 확정된 문장의 연속 참조만 앞 문단에 포함하고 순번과 불명확한 곳은 유지한다. | 기존 파생 자료의 문자·줄 위치와 합성 인쇄를 구분하여 전후 문단·절·조각·매핑과 저장 후 재개봉을 비교한다. |
| compose-command-first | 첫 명령 더블워드의 바깥 비트와 설명 안 두 값 표가 서로 다른 후보에 섞인 경우 | 6행 2열과 두 5행 2열, 그 여백의 원문까지 보존 | 두 인쇄본의 한 줄·두 줄 비트 번호와 실제 필드, 귀속·작은 공백·별도 다음 표·다른 명령 형식과 이름공간 표를 대조한다. |
| compose-menlo-lines | 고정폭 이름과 식이 같은 본문 칸에서 두세 줄로 인쇄된 작은 배경 | 완전한 격자에서 확인한 양끝 모서리만 제외하고 필드와 계산식을 보존한다. | SPDM의 네 표와 다른 판본, 원문 순번과 칸 소속, 겹치는 후보·이미지와 세 줄의 중간 사각형을 대조한다. |
| compose-response-flow | 응답 준비 그림과 표를 소개하는 문장 및 코드가 포함된 표제 | 원래 번호와 표시 공백을 유지하고 문장과 표제를 한 번씩만 사용한다. | 세 판의 쪽 경계와 같은 쪽의 아래 표제, 도형 안 코드와 소개 문구, 다음 표의 문자 및 이전 병합을 대조한다. |
| compose-verify-head | 세 판본의 Verify 명령 비트 표에서 오른쪽 머리 칸 하나가 누락 | 설명 머리와 원래 다섯 칸을 읽고 철자와 주위 요소를 보존한다. | 원래 겹친 배경과 셀 문자, 별도 그림과 표제·이웃 머리행 및 근거 부족 시 보류를 대조한다. |
| compose-storage-head | 실제 인쇄 폭보다 양쪽으로 넓은 후보와 누락된 Bits 칸 | 표제·00과 설명을 유지하고 해당 칸을 읽는다. | 좁은 겹선 배치와 주변 표·절 제목을 대조하고 다른 비트 및 선 누락 시 보류한다. |
| compose-base-corner | 이중 음영이 있는 Bits·Code·Bytes 한 칸만 빠진 표 | 원래 격자와 글자를 사용해 판독 | 표제와 각 칸의 인용, 반복 머리 및 바로 앞쪽 표와의 경계·절 소속, 다른 표와의 구분을 대조한다. |
| compose-objective | 본문 첫 열과 마지막 열에서 같은 위치에 세로 병합 둘이 있는 5열 표 | 오른쪽 머리의 Objective와 끝 공백을 원문으로 읽는다. | 위의 가는 띠 유무 및 머리 순서, 주변 쪽과 본문 병합 칸·원문 번호·판독 상태 및 다른 표에서의 영향이 없는지 대조한다. |
| compose-request | PCIe 명령 요청 설명의 다음 쪽 머리에서 Bytes 한 칸만 미검출 | 반복 머리와 앞뒤 모든 선이 맞으면 첫 칸의 원문을 확인한다. | 이름과 번호, 설명 및 각 열 위치와 원문 근거, 인접 표와 표의 연결 여부, 앞쪽 누락 및 다른 요청·응답 표를 대조한다. |
| compose-logging | 기록 동작 표와 한 설명에 속한 값 표 | Bits가 복원되고 4행 2열과 마지막 작은 공백은 원래 위치를 유지한다. | 겹친 다른 표나 그림, 불확실한 칸, 바뀐 값 순서와 원래 두 표의 칸·문자 번호를 비교한다. |
| compose-spdm-reference | 인접한 안내문과 번호 표제, 다음 쪽의 첫 표, 다른 참조가 남은 경우와 여백·획·행 오류 | 유일한 원문 대응만 표제로 연결하고 머리글·다른 지적 및 원문을 보존 | 조합과 보관 후 표제 매핑·지적·요소 및 각 쪽의 모든 문자 번호를 비교한다. |
| compose-mi-fixed | NVMe-MI 고정 길이 세 행 및 바이트 표기 | 전체 그림에 번호 표제 한 줄을 연결하고 오른쪽 위치 표기를 본문에 중복해서 남기지 않는다. | 단독·가변·혼합·누락·접촉·기존 다른 도해를 비교하고 원래 칸 경계와 종류 근거·저장 결과를 대조한다. |
| compose-power-limit | 양옆의 표와 세로로 합친 설명 및 화살표가 있는 전력 제한 예시 | 온전한 원문에서만 10행 8열 41칸을 복원하고 종류 확인과 일곱 획을 보존한다. | 세 사례의 값과 빈 칸·주석·겹침·근거를 확인하고 쪽을 넘긴 첫 사례와 뒤의 주석 및 다음 절을 대조한다. |
| log-note-tail | 로그 식별자 주석의 다음 쪽에 주 6 또는 주 5·6과 별도 공백 | 안쪽 주석만 앞 행에 잇고 실제 바깥 밑선과 공백을 구분한다. | 2.0~2.0c의 원문·표제·열·인용·두 쪽의 공백과 다음 절을 대조한다. 같은 위치의 5·6열 표, 주 중복·누락, 모서리와 절 소속 불일치를 확인한다. |
| log-header-tip | NVM 명령 집합별 로그 표와 표제 없는 짧은 선 | 별도 그림을 만들지 않고 표의 근거에 끝 조각의 범위를 더한다. | 1.4~1.4c의 표제·원문 ID·열·전폭 범례·전후 표와 별도 공백을 확인한다. 다른 표제, 이미지, 끊어진 모서리, 2.0 이후의 통합 표와 대조한다. |
| buffer-list-frame | 호스트 메모리 기술자 목록 양쪽에 남은 세로선 | 원래 13칸과 두 인용을 보존하고 양쪽 선과 인쇄 범위를 표에 더한다. | 1.4~2.0e의 인용·행 순서·생략 행과 다음 기술자 표의 연결을 확인한다. 2.1~2.4의 6행 목록과 세로선 일부가 빠진 예를 대조한다. |
| buffer-attribute-marks | 15:12의 연속 두 줄에 밑줄과 취소선이 각각 있는 두 인용 | 두 줄과 함께 있는 원래 변경선 하나와 설명의 네 획을 보존한다. | 실제 인쇄선에 맞춘 뒤 나머지 두 주소의 표시, 글자 ID·설명·예약 및 앞뒤 표를 확인한다. 단일 인용과 경계 불일치도 대조한다. |
| compose-corner-command | 기록 동작과 패브릭 조닝 표의 Bits가 누락 | 원래 위치의 머리 한 칸을 판독 | LACT의 하위 표, ZDK의 두 명령, 글자·공백과 반복 표제 및 종류·행 연결이 유지되는지 대조한다. |
| compose-storage | 회수 그룹 4개의 이름 두 줄과 겹선이 충돌한 임시 표 | 원문과 근거가 보존된 단일 그림으로 표제 연결 | 번호·위치·겹선·문자와 여덟 줄의 불일치, 다른 영역 간섭, 임시 표 지적 및 그림 자료의 외곽을 비교한다. |
| compose-utf | 도해 안 네 줄의 양쪽 설명과 두 텍스트 표 | 두 표와 도형은 하나의 그림이고 다른 지적은 보존 | 표제·원문·획·확인 지적의 누락, 이웃한 내용, 실제 그림 영역과 반복된 이름의 위치를 대조한다. |
| compose-writes | 같은 줄에 나란히 놓인 두 설명과 열일곱 이미지 | 원래 선과 이미지, 설명과 번호 표제를 같은 그림으로 보존 | 두 판면의 위치와 시점·방향·처리 범위 및 주변 절과 그림, 표의 원문과 해당 확인 지적을 대조한다. |
| compose-migration | 이동 화살표와 위쪽 설명이 원래 도형 밖이고 서브시스템 이름 두 쌍은 텍스트 표다. | 표제와 그림을 연결하고 실제 곡선과 문자를 보존한다. | 네 판의 영역과 원문을 대조하고 주위 다른 표·글자·이미지, 연결선과 이름의 누락 때 보류를 확인한다. |
| compose-discovery-name | 메시지 두 줄과 옆 설명 두 줄이 표로 잡힌 경우 | 원래 이중선과 번호를 그림에 포함하고 뒤의 실제 표를 유지한다. | 네 판의 표기 차이, 주변 표의 위치와 글자 및 선 손실, 출력 그림과 다른 지적의 변화를 대조한다. |
| compose-exported | 내보낸 하위 시스템에서 이름공간 세 개가 표로 읽힘 | 세로 설정 이름을 그대로 두고 그림에 표제를 연결한다. | 두 컨트롤러 방식의 인쇄 영역·포트·선·세로 표기와 여섯 줄을 비교하고 이웃 글자, 표와 절 및 그림 종류 검토가 유지되는지 확인한다. |
| compose-personality | 두 칸으로 검출된 두 부분이 한 그림 안에 있고 그 아래 두 줄씩 범례가 나열된 경우 | 범례까지 포함하고 다음 본문과 표제를 분리해 보존한다. | 세 그룹의 실제 그림 영역과 각 글자의 소속, 칸의 합친 외곽과 원문 격자의 일치 여부 및 이미지의 간섭과 표제 확정 여부를 대조한다. |
| compose-creation | 큐 생성 그림의 양쪽 굵은 이름을 표제 후보로 잡은 쪽 | 이름 둘을 그림에 포함하고 위쪽 그림 표제를 한 번 연결한다. | 테두리 유무와 부호·표제 글자·첫 문단·별개의 그림·다른 판본의 유사한 표제를 대조하고 영역 저장 후 양쪽 설명과 두 이름을 확인한다. |
| compose-namespace-inset | 화살표 사이의 빈 공간을 표로 읽은 겹선 NSID 도해 | 원문 겹선과 그림 표제, 네 종류의 눈금과 두 상태도의 이름을 한 그림에 둔다. | 두 칸 후보의 엇갈림, 제목 줄, 옆 공백과 다음 절, 겹선만 있고 격자 후보는 없는 그림 및 겹선 없는 기존 세 도형의 결과를 대조한다. |
| compose-placement-grid | 세 가로 막대의 화살표 위에 17칸이 겹쳐 검출된 그림 | 확인된 도해 한 개와 원래 한 줄 표제 | 겹선 위치와 원문 칸·주변 절과 글자·아래 문단·번호 표제 및 격자 없는 앞선 그림의 판정을 대조한다. |
| compose-timing-example | 전원 두 이름과 범례가 각기 표와 표제로 보이는 그림 | 위쪽의 번호 표제 아래 전원 표시와 범례를 한 그림에 포함한다. | 실제 세 그림의 위아래 표기, 131획, 설명 세 줄과 Key의 출처·중복, 바로 뒤의 독립 공백과 다음 절을 대조한다. |
| compose-aem-examples | 시간축 위에 한 행의 격자가 생긴 두 알림 예시 | 아래 지연 구간과 그림 바깥에 놓였던 설명까지 함께 저장 | 시점 번호와 실제 인쇄 외곽·오른쪽 설명·쪽 끝 공백 및 이전과 다음 문단과의 간섭을 대조한다. |
| compose-udid-bits | UDID 앞부분의 설명 세 곳에 있는 비트 표 | 바깥 8행 3열과 세 하위 표의 4·4·7행을 별도로 판독 | 판본별 독립 표와 원문·하위 소속을 대조하고 원래 후보와 주변 영역의 간섭을 살핀다. |
| compose-udid-vendor | UDID 뒷부분의 22칸 한 후보 | 31:00에 비트 표, 31:30에 값 표 소속 | 앞쪽부터 연결한 결과와 공백·29:00·다음 절 및 재개봉 결과를 대조한다. |
| compose-event-info | 00h만 시작하는 쪽과 00h~07h가 있는 쪽 | 표제와 본문 참조 분리, 04h·05h 이외에만 해당 하위 표 연결 | 한 단어가 두 줄로 나뉜 머리와 원문 번호, 3·4쪽의 반복 머리와 병합, 이웃 표 및 저장 후 재개봉을 대조한다. |
| compose-frequency | 2-Wire 주파수 응답 한 후보에 겹친 두 표 | 03:00 설명과 0h~3h, 4h to Fh의 값 표 분리 | 분리된 대조판과 원문·마지막 공백·옆 표·후속 절, 저장 후 재개봉 결과를 대조한다. |
| compose-atomic | 경계선 도해와 같은 자리의 하위 범위 여섯 줄 | 한 그림에 원문 이름을 보존하고 표제와 아래 절·비트 표를 구분한다. | 세 판의 표제 위치와 여섯 칸 지적 해제 범위 및 원래 후보, 자산과 문자 귀속, 다른 표·절 간섭을 대조한다. |
| compose-base-queue | 큐의 그림자를 표로 잘못 읽은 영역과 번호 표제 | 그림과 표제 하나에 원래 획과 글자, 형식 확인을 유지한다. | 제목과 상태가 같은지, 다른 표의 칸과 인접 제목에 변화가 없는지, 각 원본 글자와 PDF 및 PNG 경계를 대조한다. |
| compose-round-robin | 중재 도해의 네 큐와 원래 범위 왼쪽의 네 이름 | ASQ·SQ와 RR을 모두 포함한 그림 | 표제·큐·타원과 화살표, 본문 및 다음 절과 겹치지 않는지 확인하고 확대된 영역 PDF와 PNG를 대조한다. |
| compose-admin | 단일 관리 컨트롤러와 Port, 두 줄의 내부 장치명 | 네 줄을 포함하는 단일 그림과 위쪽 번호 표제 | 외곽과 원문 문자, 그림 추출 범위, 같은 이름이 있는 별도 본문과 주변 도형을 비교한다. |
| compose-sgl-read | 표로 겹친 네 묶음과 떨어진 화살표 또는 단독 그림 | SGL 읽기 예시를 하나로 보존 | 위쪽 설명과 양옆 이름, 3개 구간·논리 블록과 다음 절, 모든 원문 문자·후보·추출 영역·검토 항목을 대조한다. |
| compose-sgl-shadow | 그림자 때문에 일반 그림으로 분리된 SGL 본체와 위 및 오른쪽의 표기 | 한 도해로 연결하고 내부의 설명·번호와 원래 근거를 유지한다. | 2.0c·d·e와 배경 없는 판본에서 다음 절과 전체 범위, 그림자·화살표·실제 저장 영역과 다른 쪽 그림의 간섭을 대조한다. |
| compose-namespace-settings | 읽기와 쓰기의 이름공간 정렬 예시가 본체와 범례로 분리 | 두 범위의 원문과 이미지·선·기존 후보 및 그림 표제를 한 번 보존 | 여섯 쪽에서 글자 연결, 따로 남은 공백, 표와의 겹침·잘림 및 인접 문단과 절의 귀속을 대조한다. |
| compose-timing-power | 시간 매개변수 표에 높은 지수와 설명 열의 별도 작은 후보 | 지수와 각 설명을 원래 열에 두고 확인한 작은 후보는 위치 근거만 남긴다. | 두 쪽에서 CT와 RDT, 코드 배경 격자와 표제·이웃 쪽 처리, 실제 중첩 표 간섭을 대조한다. |
| compose-transcript-column | 한두 행의 대입식 첫 배경이 셋으로 나뉘고 행의 왼쪽에 작은 표가 겹침 | 모든 선과 글자가 맞는 경우만 임시 칸을 채택 | SPDM 요청 순서 표의 실제 원문과 세 칸, 작은 후보·실제 내포 표의 위치 및 식의 글자를 대조한다. |
| compose-algorithm-continues | 앞 표 끝에 들어가지 않는 다음 쪽 첫 바이트 행 | 같은 절의 협상 요청 표만 이어서 판독 | 두 표의 이름과 위치 및 앞뒤 칸의 원문을 대조하고 별도 표와 분리 여부 및 반복 머리글을 확인한다. |
| compose-timing-title | 앞쪽 제목과 다음 절 사이 네 쪽에 나뉜 표 | 머리 한 행과 데이터 아홉 행을 가진 표 한 개 | 반복 근거와 표제 인용·셀별 원문을 확인하고 두 번째 쪽, 마지막 번호와 다음 절이 빠지면 제목을 옮기지 않는지 대조한다. |
| compose-chart | 호스트와 컨트롤러 사이 큐 또는 열 관리 예시 | 내부의 큐 문구와 왼쪽 온도 눈금을 각 그림에 연결한다. | Base 그림 6·455의 권장 조회 범위와 회전 미확정 글자, 인접 내용 및 원래 후보를 대조한다. |
| compose-chart-fail | 제목과 그림 종류가 다르거나 이웃과 겹침 | 원래 미확정 후보를 유지한다. | 축과 화살촉 불일치, 외부 제목과 경쟁 조건을 주입한다. |
| compose-telemetry | 테두리 안의 표제와 블록 축, 아래쪽 범례 | 주석까지 그림에 담고 표제를 한 번만 연결한다. | Base 그림 475·476의 좌표, 주석 기호·숫자·원문 글자와 아래 절을 대조한다. |
| compose-telemetry-hold | 주석 범위 단절, 화살촉과 주석 중 일부 누락, 이웃 본문과 간섭 | 자동 전환이나 부분 병합 없이 기존 근거를 유지한다. | 입력의 각 조건을 바꾸고 주변 그림과 표를 대조한다. |
| compose-section-next | 괄호 안의 절 참조가 쪽 경계에서 분리됨 | 실제 번호와 다음 쪽 본문이 대응하는 경우만 이어진다. | Base 88~89쪽과 기존 용어 연결 두 건의 원문 문자·공백·매핑 및 중복 절 경우를 대조한다. |
| compose-list-figure | 여러 이름을 설명하는 목록과 예고한 번호의 그림 | 이름·개수와 실제 그림 표기가 맞으면 쪽 연결 지적만 생략한다. | Base 350~351쪽과 다른 그림 번호·표식·순번·중간에 다른 글자가 있는 예를 대조한다. |
| compose-protocol-layers | 본체와 독립된 양방향 화살표 네 개, 전송 경로 세 열 | 표제와 원문 글자 및 원래 두 후보를 한 그림에 보존한다. | MI 2.2 그림 2의 오른쪽 끝과 2.0·2.1판 그림을 대조한다. |
| compose-packet-format | MCTP 본체와 세 범례, 주변에 들어온 글자·다른 표 사례 | 온전할 때만 한 그림으로 저장하고 원문과 캡션을 유지한다. | NVMe-MI 1.2의 40쪽 등에서 외곽과 351자, 1.2a의 실제 격자, 제목·다음 문장 보호를 확인한다. |
| compose-packet-grid | 판독한 열두 칸, 왼쪽 첫 눈금과 범례 | 실제 표를 보존하고 표제를 연결한다. | NVMe-MI 1.2a 40쪽에서 격자와 외부 글자, 다른 그림과 표제·두 위치 근거를 대조한다. |
| compose-protocol-skip | 두 전송 경로, 다른 표제 또는 그림 사이의 장애물 | 기존 연결을 유지한다. | MI 1.2의 기존 그림과 제목 아래의 추가 후보가 있는 경우를 확인한다. |
| compose-framed-ports | 번호 있는 도메인 및 그룹 그림과 이중 외곽선 | 위쪽 제목과 포트 이름을 구분하고 안쪽의 범례까지 연결한다. | Base 2.4에서 112·113·607쪽의 이름·전체 도형·주변 본문·하단 공백을 대조한다. |
| compose-queue-vector | 자체 셀이 없는 단일 벡터의 큐 대응도 | 일대일 연결이 확인될 때만 미확정 상태를 유지해 표제를 연결한다. | 제목과 큐 배열이 서로 맞지 않는 경우와 다른 문서의 선 및 온도 그래프를 대조한다. |
| compose-discovery | 두 이름이 위로 떨어진 요청·응답 순서도 | 참여자 이름과 화살표를 한 그림에 보존하고 실제 표제 하나만 연결한다. | Base 2.1·2.2·2.4의 원문·도형·같은 쪽 다음 제목·변경 표시와 다른 후보·가림·실패 시의 보류를 대조한다. |
| compose-message-grid | 온전한 요청 표와 떨어진 눈금, 오른쪽 바이트 표기 | 표에 캡션이 연결되고 기존 17칸 및 격자 밖 표시 문자가 보존된다. | MI 1.2a의 그림 127과 아래 설명 표 128의 원문 및 매핑·선과 분리된 끝 공백을 대조한다. |
| compose-message-neighbor | 이웃 제목이나 표가 걸치거나 요청이 아닌 판독 표 | 원래 구성 유지 | 번호가 같아도 제목과 내용이 다르거나 경쟁 관계인 경우를 확인한다. |
| compose-shared-queues | 관리 큐와 완료 큐를 공유하는 입출력 큐 | 실제 이름과 방향이 맞을 때만 캡션과 도해를 한 그림으로 보존한다. | Base 그림 7과 앞 그림의 원문 문자·외곽선 및 저장 영역을 대조한다. |
| compose-placement | 단위가 열을 이루며 핸들이 연결된 배치도 | 원문 테두리와 문자를 담은 그림을 보존한다. | Base 2.4의 그림 70에서 제목·여백·화살촉·연결선과 뒤 절을 대조한다. |
| compose-placement-hold | 일부 선이 없거나 판독한 표와 같은 위치 | 자동 전환을 보류한다. | 입력 획과 셀을 변경하고 인접 표를 비교한다. |
| compose-number-gap | 북마크 제목과 같은 기준선의 번호가 두 줄로 나뉨 | 번호를 앞 절 문장에서 분리해 실제 제목과 함께 제외한다. | Core 81쪽 3.3.10의 ID·경로·원문 범위, 앞 절 마지막 공백과 제목 단서를 대조한다. |
| compose-tiled-image | 하나의 번호 캡션 아래 좌우로 분리된 원본 이미지 두 장 | 한 절에 속한 그림 하나와 원본 두 조각이 모두 담긴 영역 한 벌 | Core 90쪽 그림 9의 두 하단과 위쪽 문자, 캡션·본문·외곽의 공백, PDF·PNG와 독립 이미지 반례를 대조한다. |
| compose-contents-pair | 한 장에 목차 행과 실제 본문 북마크가 각각 있음 | 장 하나와 본문 근거를 보존하고 목차 북마크는 해당 쪽의 보조 단서로 둔다. | Core 목차에서 여섯 북마크를 대조하고 본문과 인쇄 번호가 다른 경우 위치 미확인 지적과 소속을 유지하는지 본다. |
| compose-number-image | 번호 이미지와 제목을 함께 확인한 절 | 절의 마지막 보조 근거에 원래 이미지가 있고 별도 그림·캡션 누락 지적은 없다. | 세 규격의 절·텍스트·표·다른 그림·저장 좌표와 ID를 비교하고 표 실패·반복 부족 및 원문 간섭을 대조한다. |
| compose-number-confirmed | 같은 판의 확정 제목에 인쇄된 위쪽 번호, 긴 번호와 두 단계 번호 | 번호가 있는 기존 절에 출처를 연결하며 독립된 그림·캡션 누락만 줄어든다. | 기존 배치·전용 눈금 절·전송 절을 보존하고 대상 및 대조 쪽에서 본문·셀·자산과 검수 지적의 차이를 확인한다. |
| compose-letter | 숫자 항목 한가운데 있는 이탤릭 변수와 작은 대문자, 다음 행의 인자명 및 다음 순번 | 첨자가 본문에 한 번만 나타나고 원래 위치를 보존하며 다음 순번은 나눈다. | Core 218쪽 목록 1~5의 문자와 소속·참조, 표 및 다른 여섯 규격의 첨자를 대조한다. |
| compose-spdm-fields | 공통 필드·측정 요청·속성과 기능 표 및 서명 | 공통 필드 7×5, 요청 7×4, 속성 4×3, 응답자 기능 18×4와 서명 포함 응답 12×4 | 여백 번호·앞 설명·인접 표제·행 순서·반복 머리 ID·다른 역할 표 분리를 원본과 대조한다. |
| spdm-timing | 시간표의 CT·WTMax 및 알고리즘 요청의 BaseAsymAlgo | 반복 머리 근거와 식을 보존한 10행 5열 및 17행 4열 | 원문 전체 ID와 열 순서·설명 경계·표제·인접 요소를 저장 후 재개봉해 대조한다. |
| spdm-exchange | 무번호 상호 인증 쌍, 세션 도해와 요청·응답 표, Key schedule 그림과 동명 표 | 각각 한 표제와 별도 원문 | 여러 판의 원문 ID·그림 범위·자산 및 표별 머리 검토를 재개봉해 확인한다. |
| spdm-oid | 확장 정의와 인접 OID 예제 두 판 | 쪽마다 대응하는 표제와 독립 문단, 배경 근거 보존 | OID 숫자열과 실제 공백 차이, 배경 밖의 글자와 쪽을 넘는 인접 설명 및 재개봉 결과를 대조한다. |
| base-fields | 두 열의 전체 누락, 예약 키 한 열 누락과 정상·인접 표 | 원문 범위와 필드가 일치하는 경우에만 두 열을 복원하고 반복 표제·머리를 한 번 출력한다. | 표제·행·열의 ID와 연결, HMB 목록과 뒤 문단, 쪽 전체 그림과 재개봉 결과를 대조한다. |
| base-fields-boundary | Dword 11·12·13과 예약 획득·예약 형식의 쪽 전환 | 두 표의 원문은 각자 유지하며 독립 표 사이에 연결 지적이 없다. | 반복 표제의 실제 연결, 열린 경계와 번호 변경 반례를 확인한다. |
| base-speed | 회전식 매체 정보 로그의 바이트 5:4 값 표와 다음 쪽 | 여섯 행의 설명과 다섯 행의 값 표를 분리하고 11:8의 줄 끝 공백도 보존한다. | 원문 ID·열 위치·연속 표제, 24칸과 별도 격자 대조판, 저장·재개봉을 확인한다. |
| base-power-turn | 첫 전력 제한 예시가 상태 2에서 나뉜 두 쪽과 이어지는 예시 | 10행 8열 41칸, 네 열의 세로 병합과 표제 한 번, 일곱 획과 별도 주석 보존 | 상태 0~6과 위치·문자 ID를 온전한 원문과 대조하고 이웃·자산·재개봉·회귀를 확인한다. |
| base-inset | 안표 경계가 하나로 겹친 표와 쪽 경계에서 갈라진 Connect 응답 | 계층별 필드·비트·값 표 분리, 페이지 사이에 머리 한 번과 각 상태 보존 | 판본별 안팎 문자 ID와 열 순서, 각 주위 문단·표제 및 재개봉 결과를 비교한다. |
| base-identify | OAES·CTRATT·OACS·LPA·SGLS의 겹친 표, 쪽으로 나뉜 비트와 무제 행 | 다섯 열과 값 표, 반복 머리, 설명 연결 보존. 잘린 칸은 근거와 안표를 유지한다. | 안쪽·바깥쪽 문자 ID와 겹친 인쇄선, 자식 참조·계보, 재개봉과 대조판 회귀를 확인한다. |
| base-controller-notes | 위첨자를 한 줄 아래 쓴 열 이름·약호와 RRLS의 주, CRCAP 안표의 변경선 | 분류명은 본문에 한 번 남고 다음 쪽 열 이름은 반복 근거가 된다. 약호 및 설명 뒤의 번호와 변경선도 소속을 유지한다. | 이전 판의 열과 머리, 다른 번호·격자 및 이웃 쪽의 연결과 대조한다. |
| controller-support | 줄을 바꾼 번호와 같은 줄에 올린 번호, 글꼴이나 크기가 다른 공백, 복구 수준의 두 순서 | 각 주는 원래 열과 끝 글자 뒤에 남고 일반 약호와 다른 행은 그대로다. | 14판의 필드·양쪽 머리·안표·인접 쪽을 원문 문자 ID와 대조한다. |
| controller-bytes | 네 자리 바이트 범위의 마지막 숫자만 내려간 첫 칸 | 같은 번호로 읽되 두 줄의 원문과 직접 인쇄된 공백은 남는다. | 원문 ID, 판본별 지원 약호, 끝 숫자 위치와 다른 줄바꿈을 대조한다. |
| sanitize-status | SPROG·SSTAT와 반복된 머리, 빈 바이트·비트·상태값 칸 또는 새 값 | 상태의 조건과 새 값의 경계를 다르게 보존하고 이전 판의 문단형 설명은 그대로 둔다. | 각 층의 원문 문자 ID와 순서·후속 바이트·변경선과 이웃·재개봉을 확인한다. |
| sanitize-info | 바이트 36의 두 비트 인용, 3:0 안의 세 열 표와 여백 수정선 | 상태의 참조 칸과 설명에 속한 공백을 보존하고 실제 변경 표시는 비트 표에 속한다. | 세 열 표와 겹치는 반례, 인접 쪽과 원문 글자·인쇄선·재개봉을 확인한다. |
| cns-support | CNS의 O·M·Y에 붙은 주와 설명 끝 주 6·7, 3열 Identify Controller의 전체 폭 분류 | 원문 문자 순서와 약호·주 번호 및 공백을 유지하고 반복 머리에서 분류를 제외한다. | 7열·6열 대조판과 이전 판의 3열 표에서 값과 이어지는 필드·표제·매핑 및 인접 쪽을 확인한다. |
| controller-fields | 3열·5열의 계속 행, 표제 생략, OAES·CTRATT·OACS·SANICAP·ONCS의 머리·비트·문장 경계 | 인쇄된 열과 번호에 따라 같은 필드만 연결하고 바깥 주석과 내부 값 표를 보존한다. | 14판 원문 ID와 실제 접점·설명·주석·표제·변경선·안표 참조·계보 및 이웃과 재개봉을 대조한다. |
| controller-oacs | 처음 세 안표의 너비로 추정된 네 번째 격자 | 실제로 더 좁은 OACS의 비트 15:12와 다음 쪽 11을 잇는다. | 세 판본에서 인접 안표와 바깥 분류명, 각 쪽의 세로선 중심과 문자 ID를 대조한다. |
| controller-note | TRATTR 576의 메모, 2의 이중 참조, 여백 변경 표시와 다음 쪽 1023:768 | 인용과 변경 표시는 안표 근거에, 잘린 문구는 별도 메모에 남긴다. | 화살촉·격자·원문 ID와 쪽 경계, 메모가 어긋난 반례를 확인한다. |
| controller-psd | 31번 설명의 밑줄이 검출 경계 아래, 인쇄선 위에 있음 | 전력 상태 네 곳의 참조와 변경선이 한 쌍씩 남는다. | 바깥 지원 열·DCTYPE 안표·주석 뒤 공백, 다음 표제와 회귀를 확인한다. |
| controller-endsfs | 바이트 405의 본문, 직접 안표와 인용 두 쌍 및 바로 뒤의 전압 감지기 | 바깥 설명에 네 인용 획, 표 근거에 여백 표시, 비트 머리와 나머지는 각각 자기 표에 둔다. | 표시를 누락한 반례와 원문의 모든 문자 ID, 다음 네 변경 표시와 이웃을 비교한다. |
| controller-voltage | 컨트롤러의 전폭 주석 뒤에 전압 센서 표제와 세 비트 행이 이어진다. | 두 표를 독립적으로 유지한다. | 전력 상태 표시를 분리했던 경계와 인접 세 쪽의 원문 및 반례를 대조한다. |
| log-grids | 첫 쪽에 분리되어 있고 다음 쪽에서 합쳐진 바이트와 비트·값 표 | 원문에 인쇄된 두 열의 안표만 같은 바이트 아래 둔다. | 첫 쪽 설명의 직접 공백과 끝쪽 작은 공백, 다음 바이트와 이웃 표제·원문 ID·자산을 대조한다. |
| log-child | 로그 안표에서 첫 값의 빈 번호 또는 다음 비트 | 별도 앞선 값 표는 남기고 같은 바이트의 마지막 안표만 연결한다. | 병합 전 ID·계보·반복 머리와 앞뒤 설명의 문자 매핑을 확인한다. |
| data-header | Header 아래의 첫 필드와 다음 쪽 바이트, 앞의 명령·뒤의 다른 표 | 첫 분류 행을 보존하고 각 쪽의 반복 열 이름은 한 번만 남긴다. | 2.1~2.4의 분할 위치별 원문 문자 소속·열·안표·반복 머리 및 앞뒤 절의 연결을 확인한다. |
| ana-columns | 1.4~1.4c의 한 쪽, 2.0~2.0e의 두 쪽, 두 구획을 가진 2.1~2.4의 ANA Group Descriptor | 세 격자와 두 끝 공백, 구획·예약값·반복 제목이 원문의 위치에 대응한다. | 2.4의 31:17과 다음 쪽 35:32 사이의 구획·18자 머리와 앞뒤 다른 표도 확인한다. |
| power-log-bits | 3:2의 PMT·47:44의 MIPWRS 및 7:4의 PWRS에 붙은 변경 표시 | 비트 표가 근거를 가지고 모표는 같은 표제의 다음 쪽과 이어진다. | 2.4의 329~332쪽과 양옆 및 2.3의 313~316쪽에서 전체 열·직접 공백·존재하지 않는 표시와 별도 표제의 독립성을 대조한다. |
| base-reference | 목록의 번호·글머리표와 다음 줄 도입부, 본문 괄호, 다음 쪽 인용과 동일한 번호의 실제 표제 | 지시문과 인용은 같은 항목 또는 문단에 남고 표와 표제는 구분된다. | 닫지 않은 괄호·겹친 괄호를 포함한 구두점, 양쪽 문자 근거·열·표제와 다른 절·그림·표의 불변성을 확인한다. |
| event-tail | 초기화 항목 12의 the host와 다음 쪽 should submit | 알림 요청의 395자를 목록 하나에 두고 다음 문단을 분리한다. | 2.0~2.0c 양쪽 ID·항목 및 후속 문단과 같은 쪽에서 완료되는 2.0d 이후 판본을 대조한다. |
| register-bits | 레지스터에서 31:8 또는 7:4, 비트 4까지 나온 뒤 다음 쪽의 단위 표와 새 레지스터 | 마지막 3:0 설명만 값 표를 소유한다. | 2.0~2.0d와 2.1·2.2의 인쇄 세로선·열과 이웃 표제, 다른 쪽에 있거나 한 쪽에서 끝나는 대응 표를 확인한다. |
| device-self-test | 같은 예시의 1~3 및 4~9 구간과 세로로 적힌 Extended only | 구간 3 다음에 4가 오며 6만 네 칸이다. | 양쪽 세 열 이름·회전한 한 칸의 원문과 마지막 공통 칸 및 다음 절의 독립 표를 대조한다. |
| lba-examples | 범위 2개와 상태 3개·1개를 표시한 예시 및 앞뒤 페이지 | 각 안표의 주소와 길이, 바깥 바이트와 표제·공백이 한 번씩 남는다. | 1.4~1.4b의 두 쪽 연결과 1.4c의 같은 쪽 및 인용 번호 차이를 대조한다. |
| telemetry-382 | 382에서 0h와 1h를 설명한 뒤 다음 쪽에 번호 없이 한 문장만 남은 원격 측정 표 | 다음 383을 독립 필드로 유지하고 382의 원문을 보존한다. | 2.0~2.0e의 직접 ID·머리·빈칸·이웃 표제와 해당 문장이 이미 끝난 형식을 대조한다. |
| voltage-log | 전압 측정 로그의 네 쪽 경계와 뒤의 별도 측정값 표 | Header 및 Overvoltage and Undervoltage를 보존하고 안표와 직접 바이트의 변경 근거를 구분한다. | 2.4의 333~337쪽과 이웃에서 비트 원문·바깥 공백·인용·변경선·단위와 개별 표제·머리의 순서를 대조한다. |
| port-comment | 포트 생성의 좁은 빈칸 및 본문 인용에 겹친 편집 막대 | 실제 열만 남고 본문과 여백 메모에 속한 원문·표시를 구분한다. | 2.4의 435·575쪽 및 인접 쪽과 2.1~2.3의 대응 표, 기존 메모를 대조하고 변경선이 아닌 선은 유지하는지 확인한다. |
| descriptor-changes | 전력 상태 기술자의 한 줄과 두 줄 인용, 다른 하위 표와 별도 시간 척도 표 | 본표의 인용만 변경 막대와 연결한다. | 2.4의 410~412쪽과 이웃, 구판과 신판에서 격자·주 번호·안표·표제·직접 공백·절 연결을 대조한다. |
| transition-change | 자동 전원 상태 목록의 두 행에 걸친 한 여백 막대와 마지막 상태의 별도 막대 | 두 행에 각 세 획과 한 막대가 대응하고 아래쪽의 별도 변경 표시는 유지된다. | 원문 ID와 바이트, 2.3의 단일 인용과 2.4의 두 벌 인용, 같은 쪽 다른 표와 인용의 소속, 한쪽 획 누락을 확인한다. |
| log-note-changes | 로그 식별자 표의 병합 주석·끝 공백과 다음 문단 | 주석 인용 세 곳의 여백선만 추가로 표에 속한다. | 2.4의 241~242쪽과 이웃, 구판과 앞선 신판에서 표제·직접 문자와 열·인쇄선·반복 머리·쪽 연결 및 다음 본문의 근거를 대조한다. |
| support-heading | Fabrics·Common I/O 명령 지원의 위첨자·배경·머리와 분할 | 실제 두 행의 머리를 보존하고 표제의 배경 두 개를 별도 그림으로 보지 않는다. | 신판 4판의 실제 열·주 번호와 구판의 다른 지원 표, 반복 머리와 명령별 별도 표의 경계를 대조한다. |
| base-notes | 속성 정의와 메모리 기반 속성, 버퍼 오프셋의 두 줄 머리, 안표와 기능 값의 주 번호 | 앞서 읽은 주 번호가 글자 뒤에 붙고 직접 공백은 원문대로 남는다. | 구판과 신판의 머리·명령별 열·격자와 Notes·인접 표의 불변성을 대조하고 6포인트 공백과 단일·복수 주 번호의 원문 ID를 확인한다. |
| field-refs | 비트 설명 안팎의 두 벌 인용과 그 뒤의 목록 또는 문단 | 세로 변경선은 그림이 되지 않고 직접 인용과 같은 부분에 연결된다. | 2.4의 172·212·264·282·322·357·363·483쪽 및 양옆에서 열과 문자 ID·뒤쪽 별도 표제·문단의 근거를 확인하고 이전 판의 원문과 대조한다. |
| log-values | 구판의 비트 한 열만 검출한 로그와 신판의 두 단계 안표, 쪽이 바뀌는 값 표 | 공백·빈 번호·구획·마지막 예약 행과 같은 칸에서 계속되는 설명을 보존한다. | 두 형식의 바이트·설명·비트·값과 이웃 표제, 반복 머리 및 새 번호의 문자 소속을 원문 ID로 대조한다. |
| nested-change | 세 단계 표에서 각 단계의 설명과 아래 값 표 또는 인접한 비트 설명 | 해당 설명만 인용 획을 갖고 실제 표의 근거에 막대가 남는다. | 다른 행·다른 표제 및 잘못된 하위 격자를 비교하고 중첩 순서, 제목, 두 벌 인용과 작은 공백 전체를 검증한다. |
| nidt | 4h부터 예약한 구판, CSI가 있는 한 쪽·두 쪽 표, 변경 인용이 있는 신판 | 00의 하위 값 표, 길이 열 공백, 00 설명 끝의 작은 공백과 이웃 본문 보존 | 14판의 실제 바이트·열·표제·격자 경계와 ID, 두 쪽의 3h·4h 연결과 저장·재개봉을 대조한다. |
| distinct-titles | 두 필드가 독립된 이웃 두 쪽과 목록·기술자, 배치·세부 값, LBA의 두 예시 | 인쇄 표제와 각각의 격자를 보존하며 별개의 두 표 사이만 연결 지적에서 제외한다. | 신·구판의 연결되는 행과 인용, 이어지는 식별자와 반복 머리 및 이웃 원문 ID를 대조한다. FCTYPE의 막대와 인용을 따로 확인한다. |
| nvm-bit-tables | 명령 필드·포인터·CETYPE·보호 예시와 연속되는 표 | 독립된 두 표 사이의 연결 확인만 생략하고 머리행과 이웃 내용은 유지한다. | 아홉 판의 실제 경계와 같은 번호·불완전 범위·열린 선·상위 절·부분 범위·다른 규격의 보류 입력을 대조한다. 저장·재개봉에서 표제, 칸, 지적과 원문 ID를 비교한다. |
| nvm-controller-table | 머리가 한 번만 인쇄되는 Identify Controller 표 | 최초 표제와 안표·마지막 O/M 주석을 보존하며 각 판에 바깥 표 하나 | 실물 아홉 판의 15곳을 조립해 저장·재개봉한 칸별 표시, 원문, 매핑과 병합 ID를 대조한다. 중간과 마지막 쪽의 유실·부정확한 절·안표·한 글자 변조·판본·실패·일부 범위도 확인한다. |
| nvm-field-tables | 상태 값과 범위 정의의 연속된 번호 | 새 번호와 별도 정의가 완전한 표에서만 연결 확인을 생략 | 실제 4곳의 원문과 재개봉 결과, 같은 두 제목·코드·병합·누락·절과 부분 추출 반례를 대조한다. |
| nvm-cns-header | 1.0a 54·55쪽의 O/M과 각주 1 | 위 첨자 두 곳이 원래 순서로 이어지고 본문 6개 행·주석과 반복 머리의 근거 보존 | 다른 판과 머리·각주·글꼴·원문 손상, 원본과 저장본의 각 ID·공백·기존 지적을 비교한다. |
| nvm-descriptor-list | 첫 쪽의 Header와 뒤의 완료 조건·목록 | 131·139번 표 각각에 머리 한 행과 전체 본문 보존 | 1.2·1.3의 원문과 저장·재개봉 결과에서 전체 원문과 각 안표 ID를 비교한다. 번호·인용·범위·반복 행과 한쪽 테두리가 틀리면 보류한다. |
| nvm-namespace-end | 1.1~1.3의 9·10쪽짜리 표와 다른 제목·열의 표 | 두 표를 유지하고 경계의 연결 지적만 생략 | 세 판의 전체 쪽 순서와 보존한 원문 및 저장·재개봉 값을 비교한다. 원표·제목 옆 공백·마지막 바이트나 정렬 값 손상을 보류한다. |
| nvm-lba-examples | 아홉 판·두 쪽씩의 LBA 예시 | 세 열 바깥 표 27개와 안표 54개를 남기고 1.1의 안표와 본표를 함께 연결 | 격자 원문·공백·계보와 안표 ID·기존 지적·실제 판본별 값·세 판의 쪽 연결 및 저장·재개봉을 비교한다. 표제·행·안표와 중간 글자 훼손 및 일부 범위는 제외한다. |
| nvm-paragraphs | 아홉 판의 마침표와 다음 쪽 본문 | 실제 다른 문단은 그대로 두고 같은 문단의 두 문장만 이어 읽음 | 판본별 끝줄의 여백과 용어, 두 쪽 글자와 대응·계보, 기존 자동 연결·목록 및 보류 지적, 부분 범위와 재개봉을 비교한다. |
| nvm-words | 네 판의 문단과 목록의 붙임표 | non-read/write, message-based, No-Deallocate 및 쪽 경계의 non-zero 안에 공백 미삽입 | 실제 글자와 출력, 삽입 매핑, 기존 항목·검토 자격·부분 범위·다른 판, 후속 쪽 경계 및 재개봉을 대조한다. |
| nvm-sentence-turn | 명령어·약어·절 인용 또는 제어기 이름·확장 LBA 형식에서 쪽을 넘기는 일곱 판 본문 열네 곳 | 두 쪽에 걸친 문장을 하나의 문단으로 읽음 | 쪽별 원문, 앞뒤 문구·원래 매핑, 공백·절과 판, 관련 요소 및 저장 후 재개봉을 비교하고 이미 연결된 본문을 확인한다. |
| nvm-copy-end | 1.2의 37쪽 마지막 절 인용 및 그림 41 도입 | 별개 문단 | 1.0b의 SDLBA로 이어지는 한 문단과 구분하여 원래 문자 순서와 조립·저장을 대조한다. |
| nvm-front-turn | 여덟 판의 표지와 규격 소개, 1.3판의 별도 공지 | 연락처 다음의 독립된 문단 유지 | 표지의 기울임, 우편 주소, 규격 소개의 반복 주소와 별도 제목을 대조하고 두 쪽 문자·위치·근거, 다른 판·부분 범위·변형 문구 및 저장 결과를 확인한다. |
| nvm-footer-space | 이름공간 관리의 문단 끝 공백과 꼬리선 아래의 다른 공백 | 끝 공백과 한 줄 공백을 모두 살리고 원래의 분리된 문장 보존 | 1.0a판 93~94쪽과 1.0b판 원래 문자·위치, 절·매핑과 공백 근거, 간섭·반례와 주변 경계와 재개봉, 구분선의 제외 근거·그림 자산 및 실제 문단 비교 경유을 확인한다. |
| nvm-tag-items | Write Zeroes의 두 조건, 참조 태그 확인 절의 목록과 이어진 작은 원 한 항목 | 공백과 원문 기호 보존, 첫 네모·주석과 본문은 별도의 내용으로 유지 | 1.0a의 원 일곱 개와 다음 줄에 걸친 다섯 쌍, 실제 다른 단의 차단, 같은 문단에 합쳐졌던 두 원, 큰 점과 네모·줄바꿈·글자 순서, 다른 절 및 앞뒤 쪽의 원래 표시·매핑·계보·부분 범위와 재개봉을 대조한다. |
| nvm-dword | 명령 더블워드 14를 나누어 인쇄한 다섯 판 및 한 쪽에 둔 1.3 | 506자와 237자를 한 문단으로 읽고 별도 항목을 만들지 않음 | 번호·제목·배경·절과 두 쪽의 여백, 주변 지적 및 원문 조각·표시·이음 계보·재개봉, 실제 목록과 부분 범위를 대조한다. |
| nvm-rings | 작은 원 139개, 쪽을 넘긴 같은 설명과 다음 원 또는 상하 단계 | 39쪽 원문 232줄의 실제 항목, 별개 6곳과 426자 이음 2곳 | 각 판의 기호 위치와 서체·마지막 공백·계보, 독립 표식과 주석·주변 요소와 1.1의 149쪽 및 1.2의 150쪽에서 앞 네모와 구분한 참조 4곳, 겹침·다단·부분 범위·원문 손상·재개봉을 대조한다. |
| nvm-early | 초기 여섯 판 조건, 목록 중간의 접속어와 다음 쪽 번호 표 | 18쪽의 57항목·16문단, 별개 경계 34곳과 512자 목록 이음 한 곳 | 항목과 설명의 순서, 독립 or, 기호·끝 공백, 왼쪽 조건과 다음 쪽 설명·표·다음 번호 및 차단을 판별 원문으로 확인한다. |
| nvm-indent | 한 줄 목록과 바로 뒤로 갈라진 문단 | 원문 387곳, 독립된 주석·접속사 및 상하 단계 보존 | 9판의 원문 순번, 1,015줄과 기호, 두 판의 붙임표·세 판의 굵은 정의, 참조·다단·배경·부분 범위와 기존 이음을 대조한다. |
| nvm-recent | 최근 세 판 53곳의 목록 및 쪽 끝 설명 | 48곳이 독립, 저장·기본 속성, 복사 한도와 추적되지 않은 LBA의 다섯 항목은 뒤쪽 두 줄까지 연결 | 들여쓴 뒷줄·기호와 절, 두 쪽 및 이어지는 설명의 실제 인쇄·접속사·도입, 훼손·차단 및 재개봉을 대조한다. |
| nvm-list-lead | 목록 앞 접속사와 앞 항목의 설명 및 쪽을 넘긴 주석 | 65곳의 잘못된 도입 참조만 제외 | 1.3의 67→68·122→123쪽 접속사, Type 1 주석과 Type 2의 두 곳, 감지 차단과 기존 도입·쪽 경계, 항목 ID·문구·지적·근거와 저장·재개봉을 대조한다. |
| nvm-front-underlines | 공지의 밑줄, 소제목과 귀속 및 도입·상표·주소 | 40개 밑줄과 13~14문단, 예고의 두 항목 | 초기 링크, 1.0b의 주소, 여덟 판의 회원 안내·면책, 1.3의 전자우편과 별도 공백, 더해진 획과 다른 소유·실패 조건을 확인한다. |
| event-notes | 네 필드의 그림 번호가 한 벌 또는 두 벌이고 뒤에 올려 찍은 1이 있음 | 인용 숫자에 1이 합쳐지지 않으며 같은 설명에 주가 남는다. | 10판 50곳에서 원문 숫자의 ID와 삽입 매핑, ANA 그룹 두 인용·주변 줄·실제 변경 표시를 확인한다. |
| reference-bar | CC.EN 바로 뒤의 구분선, 목록 인용 두 벌의 변경선과 여백 막대 | 인용은 원문 위치의 항목으로 돌아가고 꼬리선 및 변경선 근거를 보존한다. | 실제 다른 그림과 표제·인접 원문, 숫자 순번, 닫는 괄호의 유무와 2.4의 양쪽 이웃을 대조한다. |
| buffer-reply | 같은 응답 도입 문장 뒤에 두 목록 항목과 실제 표제가 있는 쪽 | 두 항목의 다음 줄과 해당 변경 표시를 각 항목에 보존한다. | 두 벌 인용의 2획과 3획, 두 항목의 원문 ID, 실제 표제·인쇄선과 이웃 쪽 및 다른 판본의 한 문단을 대조한다. |
| base-drawing | 두 큐 대응도, NSID와 앞쪽 표, 전송 그림의 숫자·해설·범례, 스트림, 여섯 비트 격자 | 내부 표식과 바깥 설명을 한 그림에 보존하며 표제는 원문 그대로 한 번만 사용한다. | 판본별 도형 및 문자 ID, 인접 표·연결·제목, 그림 자산과 재개봉, 잘못된 표제·선 반례를 확인한다. |
| base-drawing-ends | 비트 눈금 절의 위로 이동한 번호, 큐·서브시스템 그림 전후 문단·목록과 외부 공백 | 표제·외부 문자를 중복 소비하지 않고 새 절·문단·목록의 경계를 유지한다. | 원문 문자 ID와 절 근거·인접 두 쪽 및 저장 결과를 대조한다. |
| transport-numbers | 신판의 Identify 아래 전송 방식 두 제목과 번호 이미지, 구판의 본문 절 번호 | 두 이미지의 소속만 절로 옮긴다. | 제목·도입부 ID와 옆 표의 칸·열 및 연결, 바뀐 그림 요청과 저장·재개봉, 한쪽만 맞거나 절을 제한한 반례를 확인한다. |
