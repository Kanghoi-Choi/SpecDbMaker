# spec_parser.structure.layout.layout_source 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.layout.layout_source`
- 구현 위치: [../../../../../../../src/spec_parser/structure/layout.py](../../../../../../../src/spec_parser/structure/layout.py)
- 동작: 원문 문자에서 줄·캡션 후보·제외 근거·제목 단서를 구성한다.
- 호출 형태: 일반 함수.
- 실행 형태: 동기 일반 호출; 제너레이터가 아니다.
- 분해 검토: 검사·계산의 우선순위와 부분 실패의 경계가 동일 결과를 정하므로 현재 단계 순서를 한 함수에 유지한다. 자료 정의와 외부 작업 프로세스는 별도 소유 대상으로 분리했다. 40줄 초과 가능성을 검토했으며 이 함수의 한 결과를 확정하는 지역 상태를 여러 보조 호출로 전달하지 않도록 유지한다.

## 범위·전제·실행 환경

- [../../../../../design.md](../../../../../design.md#범위전제실행-환경): Python 3.12 가상환경과 고정 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md): PDF에서 직접 추출한 문자
- [../../../01-types/11-sourcedocument/design.md](../../../01-types/11-sourcedocument/design.md): PDF 한 개의 닫힌 값 결과
- [../../../01-types/14-documentspec/design.md](../../../01-types/14-documentspec/design.md): 호출자가 선언한 규격 정보
- [../../../01-types/28-hint/design.md](../../../01-types/28-hint/design.md): 배치 분석의 제목 단서
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md): 배치 분석의 줄
- [../../../01-types/31-layout/design.md](../../../01-types/31-layout/design.md): 구조 구성에 전달하는 배치 자료
- [../../../01-types/51-structureerror/design.md](../../../01-types/51-structureerror/design.md): code·details로 전달하는 StructureError 예외
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md): 가시 페이지 위치의 네 좌표
- [../../../01-types/design.md](../../../01-types/design.md): 공통 자료형·예외 선언 및 직렬화 계산 계약
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md): 한 페이지의 배치 분석 결과
- [../../../01-types/17-excluded/design.md](../../../01-types/17-excluded/design.md): 본문 제외의 원문 근거
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md): 출력과 연결하는 원문 조각
- [../../../01-types/18-textmap/design.md](../../../01-types/18-textmap/design.md): 출력 문자와 원문의 대응

- [../../../01-types/56-parsingrules/design.md](../../../01-types/56-parsingrules/design.md): 규격별 판독 설정.

- [../../05-text/01-build_lines/design.md](../../05-text/01-build_lines/design.md): 방향별 줄·읽기 좌표.

- [../../../01-types/04-issue/design.md](../../../01-types/04-issue/design.md): 필수 지적 값·대상 정렬·ID 계산.

## 사용 조건과 보장

- 사용 전 조건: 매개변수의 자료 계약과 지정 실행 환경을 준비한다. 위반 검사는 아래 순서로 수행한다.
- 정상 완료 시 보장: 원문 문자에서 줄·캡션 후보·제외 근거·제목 단서를 구성한다. 반환은 아래 경로별 계약을 따른다.
- 실패 시 보장: 아래 상세 동작의 오류를 전달한다. 유효하다고 확정하지 않은 부분 결과를 정상 반환하지 않고 입력은 유지한다.
- 호출자 책임: 자료 계약에 맞는 입력과 필요한 외부 환경을 준비하고 반환값·지적·오류를 구분한다.

## 호출 정의

```python
def layout_source(source: SourceDocument, spec: DocumentSpec, rules: ParsingRules) -> Layout:
    ...
```

암묵적인 수신 객체는 없다. 모든 인자는 선언 순서의 위치 또는 이름으로 전달하며 기본값·가변 인자는 없다. None 허용 인자도 반드시 제공한다.

## 매개변수

### 필수 매개변수

- `source`
  - 타입: `SourceDocument`.
  - 전달 방식: 위치 또는 이름. 선언 순서대로 제공하는 필수 인자다.
  - 의미·제약: 해시·순서·좌표 계약을 만족하는 추출 결과. 참조 자료형의 필드·관계 제약을 함께 적용한다.
- `spec`
  - 타입: `DocumentSpec`.
  - 전달 방식: 위치 또는 이름. 선언 순서대로 제공하는 필수 인자다.
  - 의미·제약: 선언 규격; SPDM 여백 번호 분기에 사용. 참조 자료형의 필드·관계 제약을 함께 적용한다.

- `rules`
  - 타입: `ParsingRules`.
  - 전달 방식: 마지막 필수 인자; 위치 또는 이름.
  - 의미·제약: 선택된 파서의 불변 판독 설정. 기본값·전역 설정 대체·파일명 추론은 없다.

## 반환값

- 정확한 타입: `Layout`.
- 원문 문자에서 줄·캡션 후보·제외 근거·제목 단서를 구성한다. 반환은 아래 경로별 계약을 따른다.
- 아래 상세 동작의 오류를 전달한다. 유효하다고 확정하지 않은 부분 결과를 정상 반환하지 않고 입력은 유지한다.

## 상태·외부 변화

입력과 이전 기록은 불변이며 호출 지역의 메모리 값만 만든다. 파일·네트워크·전역 캐시를 변경하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| `spec_parser.types.Char`: [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | PDF에서 직접 추출한 문자 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.SourceDocument`: [../../../01-types/11-sourcedocument/design.md](../../../01-types/11-sourcedocument/design.md) | PDF 한 개의 닫힌 값 결과 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.DocumentSpec`: [../../../01-types/14-documentspec/design.md](../../../01-types/14-documentspec/design.md) | 호출자가 선언한 규격 정보 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.Hint`: [../../../01-types/28-hint/design.md](../../../01-types/28-hint/design.md) | 배치 분석의 제목 단서 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.Line`: [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | 배치 분석의 줄 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.Layout`: [../../../01-types/31-layout/design.md](../../../01-types/31-layout/design.md) | 구조 구성에 전달하는 배치 자료 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `StructureError`: [../../../01-types/51-structureerror/design.md](../../../01-types/51-structureerror/design.md) | code·details로 전달하는 StructureError 예외 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.Box`: [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | 가시 페이지 위치의 네 좌표 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `types.py`: [../../../01-types/design.md](../../../01-types/design.md) | 공통 자료형·예외 선언 및 직렬화 계산 계약 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.LayoutPage`: [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | 한 페이지의 배치 분석 결과 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.Excluded`: [../../../01-types/17-excluded/design.md](../../../01-types/17-excluded/design.md) | 본문 제외의 원문 근거 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.Fragment`: [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | 출력과 연결하는 원문 조각 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.TextMap`: [../../../01-types/18-textmap/design.md](../../../01-types/18-textmap/design.md) | 출력 문자와 원문의 대응 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |

구현 착수를 위해 사용 대상 전체의 구현 완료를 기다리지 않는다. 계약·선언으로 독립 구현하고 실제 연결 검증 시 필요한 구현만 준비한다. 문서 번호는 착수·호출 순서가 아니다.

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/56-parsingrules/design.md](../../../01-types/56-parsingrules/design.md) | 규격별 판독 설정 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../05-text/01-build_lines/design.md](../../05-text/01-build_lines/design.md) | 방향별 줄·읽기 좌표 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../05-text/01-build_lines/design.md](../../05-text/01-build_lines/design.md) | 실제 호출 결과 대조 | 해당 구현 완료·검증 통과 | 실제 연결 검증 전 |
| [../../../01-types/04-issue/design.md](../../../01-types/04-issue/design.md) | 필수 지적 값·대상 정렬·ID 계산 | 계약 확정·선언 준비 | 구현 착수 전 |

## 상세 동작

### 캡션 표기 판독

- 비교 계산식 N은 Unicode NFC→strip→연속 공백 하나로 변환한다. 출력 원문에는 적용하지 않는다.
- 번호가 있는 표기는 N(text)에 rules.caption_pattern을 re.IGNORECASE로 fullmatch한다. 아래 식은 현재 규격별 설정이 공유하는 값이며 소유 정의는 parsers의 상수다. 첫 그룹은 표기명, 둘째는 번호, 셋째는 구분자 또는 null, 넷째는 제목이다. 명칭·번호를 새로 붙이지 않는다.

[../../06-parsers/design.md](../../06-parsers/design.md#상수파일-수준-상태)의 CAPTION_PATTERN을 참조한다.

- K(text)는 일치하면 (첫 그룹.casefold(), 둘째 그룹), 아니면 null이다. 번호의 선행 0·구두점은 바꾸지 않는다. K는 연결된 캡션의 병합 비교에도 사용한다. 이 식에 맞는 본문 참조가 있을 수 있으므로 일치만으로 캡션을 확정하지 않는다.

### 줄·단서 구성 순서

1. 페이지 번호가 연속 1..n, 각 Char.id가 유일하고 좌표·크기가 유한하며 bbox의 폭·높이가 양수인지 검사한다. 실패 페이지 외의 폭·높이는 양수다. 위반은 StructureError("INVALID_INPUT",details). source.issues로 지적 배열을 시작한다. 원문 추출 단계의 ZERO_AREA_CHAR는 지적과 근거 그대로 전달하며 Line으로 만들지 않는다.
2. 각 페이지에 build_lines(page.number,page.chars)를 한 번 호출해 방향별 Line을 얻는다. 줄 묶기·간격·공백·매핑·ID 계산은 해당 계약을 따른다.
3. 아래 머리말·꼬리말·인쇄 페이지·여백 번호·목차·제목·캡션 판독에는 rotation=0인 줄만 사용한다. 다른 방향의 줄은 삭제하지 않고 원래 위치·방향으로 표 셀 또는 본문 구성에 전달한다.
4. 규칙 비교용 text는 원문 보존값을 바꾸지 않는다.
5. Line.fragment.rotation을 포함한 모든 원문 필드를 유지한다.
6. 머리말·꼬리말 후보는 top≤0.07H 또는 bottom≥0.93H인 줄이다. 정규화 키는 숫자 연속을 #으로 바꾸고 공백을 하나로 줄인 text와 x중점/W를 0.05단위로 내림한 값이다. 서로 다른 max(3,ceil(0.6n))개 이상 페이지에 나타나는 같은 키의 위쪽 줄은 header, 아래쪽 줄은 footer로 제외한다. 같은 줄이 둘 다면 top 기준 header다. 반복성이 없는 줄은 이 규칙으로 제외하지 않는다.
7. 아래쪽 5%에 완전히 포함되는 줄 중 text.strip()이 `\d+|[ivxlcdmIVXLCDM]+`인 후보가 정확히 하나면 printed_label로 보존하고 footer 제외한다. 여러 개면 printed_label=null과 PAGE_LABEL_AMBIGUOUS 지적이다. 제외가 중복되면 같은 fragment는 한 번만 기록한다.
8. rules.detect_margin_numbers가 true일 때만: 왼쪽 15%에 있는 숫자 단독 Line 중 그 오른쪽 같은 세로 구간의 일반 줄과 12포인트 이상 떨어진 후보를 찾는다. top순으로 값이 정확히 1씩 증가하는 길이 3 이상의 최대 연속 구간을 margin_numbers로 분리한다. 구간 밖 숫자는 본문에 남기고 MARGIN_NUMBER_AMBIGUOUS 지적으로 기록한다. 여백 번호는 섹션 번호로 쓰지 않는다.
9. 위쪽 25%의 줄을 N(text).casefold()로 비교한다. contents/table of contents는 섹션 목차, table of figures/list of figures/figures 또는 table of tables/list of tables/tables는 표·그림 목록이다. 다음 쪽은 직전 쪽이 이 분류이고, 아래 항목식에 맞는 줄이 3개 이상일 때 같은 분류를 잇는다. 섹션 항목식은 `^(\d+(?:\.\d+)*)\s+(.+?)\s+(?:\.\s*){2,}(\d+|[ivxlcdm]+)\s*$`, 목록 항목식은 `^(Figure|Table)\s+\S+.*?(?:\.\s*){2,}(\d+|[ivxlcdm]+)\s*$`이며 대소문자를 구분하지 않는다. 섹션 목차의 섹션 항목만 Hint(source="toc")로 만든다. 그 밖의 목록 항목에서 섹션 번호를 만들지 않는다. 해당 페이지의 줄은 reason=toc로 보존하고 lines·table_candidates·image_boxes·edges는 빈 배열로 반환한다. 인쇄 페이지를 물리 페이지로 간주하지 않는다.
10. 남은 rotation=0 줄에서 rules.heading_pattern과 일치하고 bold=true 또는 size≥페이지의 rotation=0 문자 size 중앙값+1이면 body Hint다. 같은 페이지의 outline 번호·제목과 N(text)가 일치하는 줄도 Hint다. 제목 비교는 대소문자·구두점을 유지한다.
11. 이미지 번호 때문에 제목만 남은 경우, number가 null이 아닌 같은 페이지 outline.title과 N(line.text)가 같으면 그 outline.number를 가진 Hint를 만든다. 한 북마크에 줄 여러 개 또는 한 줄에 번호 여러 개면 후보를 모두 남기고 HEADING_AMBIGUOUS 지적이다. 번호 없는 북마크는 섹션 Hint로 바꾸지 않는다. 이미지를 인식하지 않는다.
12. 남은 줄 중 heading_hints가 참조하거나 문자 중심이 표 후보·image_box 안에 하나라도 있는 줄은 캡션 후보에서 제외한다. 나머지는 (a) 번호 표기식에 맞고 구분자가 있거나 bold=true, 또는 (b) rules.allow_unnumbered_caption=true이고 번호 표기식에 맞지 않고 bold=true이며 N(text)가 비어 있지 않으면 caption=true다. 번호 없는 제목도 (b)에 포함된다. 후보여도 원문 조각·줄을 소비하지 않으며 연결되지 않으면 본문으로 남는다.
13. lines는 (top,left,id), heading_hints는 (line 위치,source,number 또는 빈 문자열), excluded는 (page,top,left,reason)순으로 반환한다. 목차·목록 페이지 이외의 표 후보·이미지·도형은 원래 정규 좌표로 전달한다. 실패 페이지는 lines=()이며 실패 지적을 유지한다.

### 공통 오류 처리·자원 정리

메모리 배열 외 자원·파일·API가 없다. 반복은 페이지·문자·줄의 유한 배열로 종료한다. 입력 계약 위반만 StructureError이며 식별 불확실성은 Issue다. 예측하지 못한 예외는 상위에 전달하고 일부 Layout을 반환하지 않는다.

ParsingRules의 타입·정규식 그룹 수·bool 필드를 첫 입력 검사에서 함께 검증한다. 위반은 StructureError("INVALID_INPUT",{path:"rules",reason:"RULES"})다. 규격명에 따른 추가 숨은 분기를 두지 않는다.

rotation=0 문자가 없는 페이지는 본문 제목·페이지 번호·여백 번호 판독을 건너뛰며 빈 집합의 중앙값을 계산하지 않는다. 표 셀과 방향별 본문에 사용할 줄은 계속 반환한다.

### 지적 생성표

아래 evidence에는 표의 키만 넣고 message는 고정 문자열을 사용한다. 대상 위치는 후보 Line.fragment의 page·bbox다. candidates의 Line은 text·fragment만 {text,fragment}로 직렬화해 (fragment.page, bbox.top, bbox.left, 원래 Line.id)순으로 둔다. hints는 Hint 전체를 C 바이트순으로 정렬하고 같은 값은 제거한다. 공통 Issue 계약으로 targets 정렬·중복 제거·ID를 계산한다.

| 코드 | 생성 단위·targets | evidence | 고정 message |
| --- | --- | --- | --- |
| PAGE_LABEL_AMBIGUOUS | 한 페이지에서 중복된 모든 페이지 번호 후보 위치; 페이지당 하나 | {stage:"layout",candidates:해당 페이지 번호 후보 목록} | 인쇄 페이지 번호 후보를 하나로 정할 수 없습니다. |
| MARGIN_NUMBER_AMBIGUOUS | 연속 번호로 채택되지 않은 여백 숫자 후보 위치; 페이지당 하나 | {stage:"layout",candidates:채택되지 않은 여백 숫자 후보 목록} | 여백 숫자를 연속 줄 번호로 확정할 수 없습니다. |
| HEADING_AMBIGUOUS | 11단계의 북마크↔줄 대응을 이분 그래프로 구성한 충돌 연결 성분의 모든 줄 위치; 성분당 하나 | {stage:"layout",hints:성분의 전체 Hint,candidates:성분의 줄 목록} | 북마크와 본문 제목의 대응을 하나로 정할 수 없습니다. |

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| layout_source-01 4단계 간격 경계 | A=(10,10,15,20), B=(17,10,22,20), size=10 | raw_text="AB", text="AB"; 간격 2≤2.5 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| layout_source-02 4단계 삽입 공백 | B.left=18 | raw_text="AB",text="A B"; [1,2)는 inserted=true | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| layout_source-03 3단계 열 분리 | 같은 줄에서 간격 30, size=10 | Line 두 개; 서로 다른 칼럼 후보 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| layout_source-04 1단계 지적 전달 | 정상 Char와 ZERO_AREA_CHAR 지적 | 정상 문자만 줄 구성, 지적·원문 근거 유지, 0 크기 Fragment 없음 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| layout_source-05 1단계 문자 검사 | chars 안에 높이 0인 Char를 직접 전달 | INVALID_INPUT; 원문 추출의 지적 표현과 구분 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| layout_source-06 6단계 반복 머리말 | 5쪽 중 3쪽에 같은 상단 제목 | header 제외; 2쪽뿐이면 본문 유지 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| layout_source-07 8단계 여백 번호 | SPDM 여백 21·22·23과 본문 | margin_numbers 3개, 본문 줄·섹션 번호와 분리 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| layout_source-08 11단계 이미지 번호 | 본문 "Read command" + 33쪽 북마크 3.2.4 | 번호 3.2.4의 outline Hint, 그림 문자 추출 없음 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| layout_source-09 11단계 다중 대응 | 북마크 한 개에 같은 제목 줄 2개 | HEADING_AMBIGUOUS, 단일 위치로 임의 확정하지 않음 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| layout_source-10 12단계 번호 캡션 | 굵은 "Figure 2: Acronym definitions"·"Table 01 Global Terminology" | caption=true, K=(figure,2)·(table,01), 원문 표기 유지 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| layout_source-11 12단계 본문 참조 | 보통 글씨 "Table 31 specifies the interactions ..." | K는 있어도 caption=false, 본문 유지 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| layout_source-12 12단계 번호 없는 캡션 | 섹션 제목이 아닌 굵은 "Generic SPDM message field definitions" | caption=true, K=null, 아직 role=content이며 번호 생성 없음 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| layout_source-13 9단계 목록 제외 | Table of Figures와 뒤쪽 목록 연속 페이지 | reason=toc, 본문·캡션·영역 후보 없음, 섹션 Hint 생성 없음 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| layout_source-14 12단계 제목·셀 제외 | 번호 있는 섹션 제목·표 셀 안의 굵은 글자 | caption=false, 섹션·셀 처리 대상 유지 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |

라인 text·raw_text·각 매핑·제외 근거를 정답 값과 비교하고 실제 규격의 머리말·목차·SPDM 여백 번호 페이지로 추가 대조한다.

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| layout-direction | 한 페이지의 가로 본문·90도 제목 및 rotation=0 문자 없는 페이지 | 방향별 줄 분리·빈 중앙값 호출 없음; 세로 표 제목을 본문 제목으로 소비하지 않음 | 고정 자료·실패 주입으로 값·순서·입력 불변을 대조한다. |
| issue-contract-01 코드별 정확한 값 | 각 코드의 최소 발생 입력 및 후보 배열 순서 변경 | 지적 생성표의 targets·message·evidence·H가 정확히 일치; 시각·난수 영향 없음 | 고정 자료·실패 주입으로 값·순서·입력 불변을 대조한다. |
