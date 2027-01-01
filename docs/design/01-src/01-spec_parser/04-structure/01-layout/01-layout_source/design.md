# spec_parser.structure.layout.layout_source 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.layout.layout_source`
- 구현 위치: [../../../../../../../src/spec_parser/structure/layout.py](../../../../../../../src/spec_parser/structure/layout.py)
- 동작: 원문 문자에서 줄·캡션 후보·제외 근거·제목 단서를 구성한다.
- 호출 형태: 일반 함수.
- 실행 형태: 동기 일반 호출; 제너레이터가 아니다.
- 분해 검토: 표와 문장 안에서만 제목과 일치하는 후보의 위치 검사를 별도 함수로 분리했다. 40줄 초과를 검토했고, 제외·제목·목차·캡션 처리는 앞 단계의 판정이 다음 단계의 입력을 정하므로 한 함수에서 페이지별 순서와 근거를 관리한다.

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
- [../02-_embedded_title/design.md](../02-_embedded_title/design.md)에서 같은 문자열이 표나 문장 안에 놓였는지 판정한다.
- [../23-_numbered_titles/design.md](../23-_numbered_titles/design.md)에서 같은 이름을 공유하는 북마크와 인쇄 번호의 유일성을 확인한다.
- [../32-_plain_table_title/design.md](../32-_plain_table_title/design.md)에서 표와 대응한 보통체 번호 제목의 별도 근거를 확인한다.
- [../03-_shifted_margins/design.md](../03-_shifted_margins/design.md)에서 본문과 가로 위치가 다른 반복 여백을 찾는다.
- [../04-_margin_chain/design.md](../04-_margin_chain/design.md)에서 앞뒤 쪽의 기존 번호와 이어지는 여백 숫자를 대조한다.
- [../69-_copyright_folio/design.md](../69-_copyright_folio/design.md)에서 저작권과 한 줄로 묶인 인쇄 번호를 확인한다.
- [../73-_number_in_prose/design.md](../73-_number_in_prose/design.md)에서 NVMe 줄 앞의 숫자가 윗줄 문장의 일부인지 확인한다.
- [../76-_operation_steps/design.md](../76-_operation_steps/design.md)에서 두 쪽의 처리 순서와 실제 제목을 구분한다.
- [../84-_event_conditions/design.md](../84-_event_conditions/design.md)에서 장치 설정 조건과 실제 장 제목을 구분한다.
- [../67-_sparse_numbers/design.md](../67-_sparse_numbers/design.md)에서 두 확정 쪽 사이에 인쇄된 표제 옆 번호를 대조한다.
- [../06-_article_clause/design.md](../06-_article_clause/design.md)에서 크기만으로 제목처럼 보이는 영문 요청자·응답자 문장과 용어 정의를 식별한다.
- [../07-_inset_number/design.md](../07-_inset_number/design.md)에서 목록과 함께 들여쓴 세 자리 숫자의 본문 위치를 대조한다.
- [../08-_inset_columns/design.md](../08-_inset_columns/design.md)에서 표식이 붙은 줄과 단독 숫자 줄이 함께 반복되는 열을 확인한다.
- [../09-_margin_tail/design.md](../09-_margin_tail/design.md)에서 마지막 쪽에서 제목과 첫 문단에 대응하는 두 숫자를 확인한다.
- [../11-_margin_series/design.md](../11-_margin_series/design.md)에서 문서 전반의 반복 번호에서 확정한 구간 사이의 누락을 찾는다.
- [../13-_axis_ticks/design.md](../13-_axis_ticks/design.md)에서 도해의 연속한 두 눈금과 양쪽 윗변·모서리·세로선을 함께 확인한다.
- [../14-_boxed_indices/design.md](../14-_boxed_indices/design.md)에서 같은 기호와 연속한 아래첨자가 각각 별도 상자 안에 있는지 확인한다.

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
| [../02-_embedded_title/design.md](../02-_embedded_title/design.md) | 같은 제목의 표 셀·본문 위치 판정 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../02-_embedded_title/design.md](../02-_embedded_title/design.md) | 동일 페이지의 실제 후보 대조 | 구현·개별 검증 | 연결 검증 전 |
| [../03-_shifted_margins/design.md](../03-_shifted_margins/design.md) | 로마 번호 쪽과 그 뒤의 반복 위치를 대조한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../03-_shifted_margins/design.md](../03-_shifted_margins/design.md) | 제목·고지문과 여백 근거를 확인한다. | 구현·개별 검증 | 연결 검증 전 |
| [../62-_raised_folios/design.md](../62-_raised_folios/design.md) | 일반 꼬리말보다 조금 높은 중앙에서 구분선과 함께 반복되는 인쇄 쪽 번호를 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../62-_raised_folios/design.md](../62-_raised_folios/design.md) | 실제 인쇄 번호 및 구분선과 반복·실패 처리 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../69-_copyright_folio/design.md](../69-_copyright_folio/design.md) | 쪽 번호와 저작권이 한 줄로 합쳐진 SIIS·Opal 꼬리말을 이전 두 쪽 원문과 대조한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../69-_copyright_folio/design.md](../69-_copyright_folio/design.md) | 두 쪽 번호와 저작권이 이어진 합성 줄 및 실물 원문 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../04-_margin_chain/design.md](../04-_margin_chain/design.md) | 여러 쪽에 걸친 두 확정 구간 사이의 여백 번호를 대조한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../04-_margin_chain/design.md](../04-_margin_chain/design.md) | 새 여백 번호와 기존 본문 및 미확정 근거를 대조한다. | 구현·개별 검증 | 연결 검증 전 |
| [../67-_sparse_numbers/design.md](../67-_sparse_numbers/design.md) | 긴 표 구간에서 한 쪽에만 있는 표제 옆의 번호를 양쪽 세 번호와 대조한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../67-_sparse_numbers/design.md](../67-_sparse_numbers/design.md) | 긴 표 앞뒤의 여백 번호와 가운데 제목 및 문서 보존 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../64-_closing_numbers/design.md](../64-_closing_numbers/design.md) | 개정 이력의 세 확정 번호에서 마지막 참고문헌에 이르는 줄 번호의 연속성을 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../64-_closing_numbers/design.md](../64-_closing_numbers/design.md) | 개정 이력과 참고문헌에 대응하는 끝 번호와 나머지 본문 보존 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../06-_article_clause/design.md](../06-_article_clause/design.md) | 크기만으로 제목처럼 보이는 영문 요청자·응답자 문장과 용어 정의를 식별한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../06-_article_clause/design.md](../06-_article_clause/design.md) | 관사와 목차·북마크가 뒷받침하는 제목을 대조한다. | 구현·개별 검증 | 연결 검증 전 |
| [../07-_inset_number/design.md](../07-_inset_number/design.md) | 목록과 함께 들여쓴 세 자리 숫자의 본문 위치를 대조한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../07-_inset_number/design.md](../07-_inset_number/design.md) | 들여쓴 번호와 실제 목록 표식의 원문 위치를 대조한다. | 구현·개별 검증 | 연결 검증 전 |
| [../08-_inset_columns/design.md](../08-_inset_columns/design.md) | 표식이 붙은 줄과 단독 숫자 줄이 함께 반복되는 열을 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../08-_inset_columns/design.md](../08-_inset_columns/design.md) | 번호 단독 줄과 표식이 함께 있는 줄이 겹치는 열을 대조한다. | 구현·개별 검증 | 연결 검증 전 |
| [../09-_margin_tail/design.md](../09-_margin_tail/design.md) | 마지막 쪽에서 제목과 첫 문단에 대응하는 두 숫자를 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../09-_margin_tail/design.md](../09-_margin_tail/design.md) | 마지막 쪽에서 떨어진 번호와 실제 제목·본문 조판을 대조한다. | 구현·개별 검증 | 연결 검증 전 |
| [../11-_margin_series/design.md](../11-_margin_series/design.md) | 문서 전반의 반복 번호에서 확정한 구간 사이의 누락을 찾는다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../11-_margin_series/design.md](../11-_margin_series/design.md) | 문서 전체의 번호 순서와 확인 비율, 추가 귀속을 대조한다. | 구현·개별 검증 | 연결 검증 전 |
| [../13-_axis_ticks/design.md](../13-_axis_ticks/design.md) | 도해의 연속한 두 눈금과 양쪽 윗변·모서리·세로선을 함께 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../13-_axis_ticks/design.md](../13-_axis_ticks/design.md) | 양쪽 윗변과 모서리가 있는 숫자 쌍의 단서 확인 | 구현·개별 검증 | 연결 검증 전 |
| [../14-_boxed_indices/design.md](../14-_boxed_indices/design.md) | 같은 기호와 연속한 아래첨자가 각각 별도 상자 안에 있는지 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../14-_boxed_indices/design.md](../14-_boxed_indices/design.md) | 상자와 기호, 연속한 아래첨자 간의 대응 검사 | 구현·개별 검증 | 연결 검증 전 |
| [../../../01-types/04-issue/design.md](../../../01-types/04-issue/design.md) | 필수 지적 값·대상 정렬·ID 계산 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../23-_numbered_titles/design.md](../23-_numbered_titles/design.md) | 같은 제목의 각 북마크에 고유한 인쇄 번호가 있고 나머지 줄은 공유하는 이름인지 확인한다. | 계약·선언 | 호출부 작성 전 |
| [../23-_numbered_titles/design.md](../23-_numbered_titles/design.md) | 같은 제목의 각 북마크에 고유한 인쇄 번호가 있고 나머지 줄은 공유하는 이름인지 확인한다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../32-_plain_table_title/design.md](../32-_plain_table_title/design.md) | 반복된 보통체 번호 제목과 그 위의 표에만 놓인 이름을 구별한다. | 계약·선언 | 호출부 작성 전 |
| [../32-_plain_table_title/design.md](../32-_plain_table_title/design.md) | 반복된 보통체 번호 제목과 그 위의 표에만 놓인 이름을 구별한다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../33-_table_caption_title/design.md](../33-_table_caption_title/design.md) | 굵은 번호 제목과 동명인 작은 표 제목을 본문의 참조 문장과 바로 아래 격자로 확인한다. | 계약·선언 | 호출부 작성 전 |
| [../33-_table_caption_title/design.md](../33-_table_caption_title/design.md) | 굵은 번호 제목과 동명인 작은 표 제목을 본문의 참조 문장과 바로 아래 격자로 확인한다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../80-_type_cells/design.md](../80-_type_cells/design.md) | 다음 쪽 첫 표의 원문 머리·자료형·해설을 두 열 네 행의 배치와 대조한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../80-_type_cells/design.md](../80-_type_cells/design.md) | 다음 쪽 첫 표의 자료형 원문과 셀 배치 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../81-_type_label/design.md](../81-_type_label/design.md) | 자료형 절 다음 두 줄의 표 참조와 여백 번호로 쪽 끝의 동명 표제를 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../81-_type_label/design.md](../81-_type_label/design.md) | 절과 쪽 끝의 표제 및 인용·여백 단서 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../35-_packet_title/design.md](../35-_packet_title/design.md) | 패킷 형식 그림의 오른쪽 머리부 표식과 본문에 인쇄된 같은 이름의 절 제목을 구분한다. | 계약·선언 | 호출부 작성 전 |
| [../35-_packet_title/design.md](../35-_packet_title/design.md) | 패킷 형식 그림의 오른쪽 머리부 표식과 본문에 인쇄된 같은 이름의 절 제목을 구분한다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../37-_twin_titles/design.md](../37-_twin_titles/design.md) | 직속 상위 제목을 사이에 둔 같은 이름의 두 하위 절과 각 북마크를 일대일로 대응시킨다. | 계약·선언 | 호출부 작성 전 |
| [../37-_twin_titles/design.md](../37-_twin_titles/design.md) | 직속 상위 제목을 사이에 둔 같은 이름의 두 하위 절과 각 북마크를 일대일로 대응시킨다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../38-_image_table_title/design.md](../38-_image_table_title/design.md) | 이미지 형태의 절 번호 옆 제목과 표의 첫 행에 반복된 같은 문구를 구분한다. | 계약·선언 | 호출부 작성 전 |
| [../38-_image_table_title/design.md](../38-_image_table_title/design.md) | 이미지 형태의 절 번호 옆 제목과 표의 첫 행에 반복된 같은 문구를 구분한다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../41-_mixed_contents/design.md](../41-_mixed_contents/design.md) | 직전 절 목차에 이어지는 혼합 번호나 부록 목차의 모든 행을 대조한다. | 계약·선언 | 호출부 작성 전 |
| [../41-_mixed_contents/design.md](../41-_mixed_contents/design.md) | 직전 절 목차에 이어지는 혼합 번호나 부록 목차의 모든 행을 대조한다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../65-_appendix_contents/design.md](../65-_appendix_contents/design.md) | 앞쪽 목차 맨 끝 두 부록에서 다음 쪽의 독립된 부록 제목 전체가 이어지는지 대조한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../65-_appendix_contents/design.md](../65-_appendix_contents/design.md) | 앞쪽의 마지막 부록 번호와 이어지는 항목 전체의 인쇄 쪽 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../43-_phase_label/design.md](../43-_phase_label/design.md) | 세션 단계 그림 안의 두 줄 표식과 같은 문구의 절 제목을 구분한다. | 계약·선언 | 호출부 작성 전 |
| [../43-_phase_label/design.md](../43-_phase_label/design.md) | 세션 단계 그림 안의 두 줄 표식과 같은 문구의 절 제목을 구분한다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../44-_appendix_marker/design.md](../44-_appendix_marker/design.md) | 같은 번호의 본문 문장과 구별할 수 있도록 부록 A의 실제 큰 글자 제목을 대조한다. | 계약·선언 | 호출부 작성 전 |
| [../44-_appendix_marker/design.md](../44-_appendix_marker/design.md) | 같은 번호의 본문 문장과 구별할 수 있도록 부록 A의 실제 큰 글자 제목을 대조한다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../45-_annex_article/design.md](../45-_annex_article/design.md) | 실제 부록 A 앞에 있는 보통체 문장의 관사와 목록 도입을 인쇄 제목에서 구별한다. | 계약·선언 | 호출부 작성 전 |
| [../45-_annex_article/design.md](../45-_annex_article/design.md) | 실제 부록 A 앞에 있는 보통체 문장의 관사와 목록 도입을 인쇄 제목에서 구별한다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../48-_byte_example/design.md](../48-_byte_example/design.md) | Example 아래의 비트 배치 설명이 새 부록 제목으로 읽히는 것을 막는다. | 계약·선언 | 호출부 작성 전 |
| [../48-_byte_example/design.md](../48-_byte_example/design.md) | Example 아래의 비트 배치 설명이 새 부록 제목으로 읽히는 것을 막는다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../49-_byte_reference/design.md](../49-_byte_reference/design.md) | 실제 비트 지도 캡션이 별도로 있는 쪽에서 같은 번호로 시작한 참조문을 본문에 둔다. | 계약·선언 | 호출부 작성 전 |
| [../49-_byte_reference/design.md](../49-_byte_reference/design.md) | 실제 비트 지도 캡션이 별도로 있는 쪽에서 같은 번호로 시작한 참조문을 본문에 둔다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../50-_caption_sentence/design.md](../50-_caption_sentence/design.md) | 거듭 인용한 번호 제목과 설명 동사가 한 문장을 이룰 때 본문을 구분한다. | 계약·선언 | 호출부 작성 전 |
| [../50-_caption_sentence/design.md](../50-_caption_sentence/design.md) | 거듭 인용한 번호 제목과 설명 동사가 한 문장을 이룰 때 본문을 구분한다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../82-_cited_label/design.md](../82-_cited_label/design.md) | 다른 위치의 같은 번호 제목을 그대로 인용한 SPDM 설명문을 확인한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../82-_cited_label/design.md](../82-_cited_label/design.md) | 다른 쪽까지 포함한 제목의 유일성과 본문 원문·매핑 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../51-_event_list/design.md](../51-_event_list/design.md) | 동일 들여쓰기의 사건 목록에서 긴 C 항목을 부록 제목과 구별한다. | 계약·선언 | 호출부 작성 전 |
| [../51-_event_list/design.md](../51-_event_list/design.md) | 동일 들여쓰기의 사건 목록에서 긴 C 항목을 부록 제목과 구별한다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../52-_wrapped_reference/design.md](../52-_wrapped_reference/design.md) | 윗줄에서 시작한 표·그림 참조를 독립된 번호 제목과 구분한다. | 계약·선언 | 호출부 작성 전 |
| [../52-_wrapped_reference/design.md](../52-_wrapped_reference/design.md) | 윗줄에서 시작한 표·그림 참조를 독립된 번호 제목과 구분한다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../55-_procedure_item/design.md](../55-_procedure_item/design.md) | 번호를 붙인 절차와 서명 목록의 항목을 절 제목과 구별한다. | 계약·선언 | 호출부 작성 전 |
| [../55-_procedure_item/design.md](../55-_procedure_item/design.md) | 번호를 붙인 절차와 서명 목록의 항목을 절 제목과 구별한다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |
| [../73-_number_in_prose/design.md](../73-_number_in_prose/design.md) | 절 단서로 오인한 NVMe 보통체 줄에서 앞줄과 문구·인쇄가 이어진 숫자를 구분한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../73-_number_in_prose/design.md](../73-_number_in_prose/design.md) | 앞줄·숫자·현재 단서 및 문서 책갈피 관계 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../76-_operation_steps/design.md](../76-_operation_steps/design.md) | NVMe Base에서 두 쪽에 걸친 재설정 다섯 단계와 실제 절 제목을 구분한다. | 계약 확정·선언 준비 | 구현 착수 전 |
| [../76-_operation_steps/design.md](../76-_operation_steps/design.md) | 두 쪽 전체의 확인 및 모든 단계의 보류 단위 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../84-_event_conditions/design.md](../84-_event_conditions/design.md) | NVMe Base의 장치 설정 변경 조건 두 개와 하위 항목을 실제 절 번호와 구분한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../84-_event_conditions/design.md](../84-_event_conditions/design.md) | NVMe Base의 장치 설정 변경 조건 두 개와 하위 항목을 실제 절 번호와 구분한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../57-_offset_number/design.md](../57-_offset_number/design.md) | 목록의 세 자리 숫자와 본문 서체별 간격을 대조해 추가 여백 번호 후보를 찾는다. | 계약·선언 | 호출부 작성 전 |
| [../57-_offset_number/design.md](../57-_offset_number/design.md) | 목록의 세 자리 숫자와 본문 서체별 간격을 대조해 추가 여백 번호 후보를 찾는다. | 구현 완료·개별 검증 통과 | 실제 연결 검증 전 |

## 상세 동작

### 캡션 표기 판독

- 비교 계산식 N은 Unicode NFC→strip→연속 공백 하나로 변환한다. 출력 원문에는 적용하지 않는다.
- 번호가 있는 표기는 N(text)에 rules.caption_pattern을 re.IGNORECASE로 fullmatch한다. 아래 식은 현재 규격별 설정이 공유하는 값이며 소유 정의는 parsers의 상수다. 첫 그룹은 표기명, 둘째는 번호, 셋째는 구분자 또는 null, 넷째는 제목이다. 명칭·번호를 새로 붙이지 않는다.

[../../06-parsers/design.md](../../06-parsers/design.md#상수파일-수준-상태)의 CAPTION_PATTERN을 참조한다.

- K(text)는 일치하면 (첫 그룹.casefold(), 둘째 그룹), 아니면 null이다. 번호의 선행 0·구두점은 바꾸지 않는다. K는 연결된 캡션의 병합 비교에도 사용한다. 이 식에 맞는 본문 참조가 있을 수 있으므로 일치만으로 캡션을 확정하지 않는다.

### 줄·단서 구성 순서

1. 페이지 번호가 연속 1..n, 각 Char.id가 유일하고 좌표·크기가 유한하며 bbox의 폭·높이가 양수인지 검사한다. 실패 페이지 외의 폭·높이는 양수다. 위반은 StructureError("INVALID_INPUT",details). source.issues로 지적 배열을 시작한다. 원문 추출 단계의 ZERO_AREA_CHAR는 지적과 근거 그대로 전달하며 Line으로 만들지 않는다.
2. 각 페이지의 초기 줄 구성에서 build_lines(page.number,page.chars)를 한 번 호출해 방향별 Line을 얻는다. 줄 묶기·간격·공백·매핑·ID 계산은 해당 계약을 따른다.
3. 아래 머리말·꼬리말·인쇄 페이지·여백 번호·목차·제목·캡션 판독에는 rotation=0인 줄만 사용한다. 다른 방향의 줄은 삭제하지 않고 원래 위치·방향으로 표 셀 또는 본문 구성에 전달한다.
4. 규칙 비교용 text는 원문 보존값을 바꾸지 않는다.
5. Line.fragment.rotation을 포함한 모든 원문 필드를 유지한다.
6. 머리말·꼬리말 후보는 top≤0.07H 또는 bottom≥0.93H인 줄이다. 정규화 키는 숫자 연속을 #으로 바꾸고 공백을 하나로 줄인 text와 x중점/W를 0.05단위로 내림한 값이다. 서로 다른 max(3,ceil(0.6n))개 이상 페이지에 나타나는 같은 키의 위쪽 줄은 header, 아래쪽 줄은 footer로 제외한다. 전체 문서 기준을 충족하지 않더라도 같은 홀짝 페이지 집합에서 max(3,ceil(0.6×그 집합의 전체 페이지 수))회 이상 나타나면 그 홀짝 페이지의 줄을 같은 이유로 제외한다. 양면 문서의 교대 위치·문구에 대응하며 숫자/x 키와 60%·최소3 조건은 유지한다. 같은 줄이 둘 다면 top 기준 header다. 두 모집단 기준을 모두 충족하지 않는 줄은 이 규칙으로 제외하지 않는다.
   - 별도로 [../03-_shifted_margins/design.md](../03-_shifted_margins/design.md)에 전체 쪽과 제외 전 줄, 전체 기준의 최소 쪽 수를 전달한다. 로마 번호가 있는 앞부분에서 함께 이동한 것으로 확인한 줄 ID는 위와 동일한 위치 기준으로 header 또는 footer에 넣는다. 일반 판정과 겹쳐도 원문 조각은 한 번만 기록한다.
   - 이와 별도로 [../62-_raised_folios/design.md](../62-_raised_folios/design.md)에 전체 쪽과 제외 전 줄, 전체 반복 하한, 표 추출 실패 쪽을 전달한다. 구분선 아래의 중앙 인쇄 번호가 원문 순서와 맞고 반복되면 해당 줄만 footer로 추가한다. 일반 머리말과 꼬리말의 범위는 유지한다. 인쇄 값은 다음 단계에서 원문으로 읽고 구분선 자체의 분류는 조합 단계에서 별도로 판단한다.
7. 공백을 하나로 정리한 text가 `\d+|[ivxlcdmIVXLCDM]+` 전체에 해당하며 bbox.bottom≥0.95H인 줄, 또는 6단계에서 footer로 확정한 같은 형식의 줄을 인쇄 페이지 후보로 삼는다. 6단계의 확정 footer에 대해서는 끝부분의 대소문자 무관 `(?:^|\s)Page\s+(\d+|[ivxlcdmIVXLCDM]+)$`도 허용하고 캡처한 원래 문자열을 값으로 쓴다. 아직 반복 footer로 확정되지 않은 경우에도 bbox.bottom≥0.93H이고 정리한 text 전체가 대소문자 무관 `Page\s+(\d+|[ivxlcdmIVXLCDM]+)`이면 명시적 인쇄 번호로 허용한다. 숫자만 있는 줄의 영역은 이 예외로 넓히지 않는다. 날짜·개정·저작권 문구와 Page 뒤의 추가 문구, 반복 footer가 아닌 일반 문장의 끝에 Page 번호가 있는 경우는 이 형식이 아니다. 후보 줄의 문자 중심이 표 후보나 이미지 bbox 안에 하나라도 있으면 제외한다. 후보가 정확히 하나면 printed_label로 보존하고 원래 전체 줄을 footer 제외한다. 물리 페이지에서 번호를 계산하거나 누락한 인쇄 값을 발명하지 않는다. 여러 개면 printed_label=null과 PAGE_LABEL_AMBIGUOUS 지적이다. 제외가 중복되면 같은 fragment는 한 번만 기록한다.
   - SIIS와 Opal의 일반 판정에서 번호를 못 찾은 Page 줄에 © TCG가 있고 표·이미지·선이 닿지 않으면 이전 두 쪽과 대조한다. 세 쪽 모두 판독과 표 추출이 성공하고 선행 인쇄 번호는 각 물리 쪽보다 1 작아야 한다. [../69-_copyright_folio/design.md](../69-_copyright_folio/design.md)에 현재 줄과 원본 쪽, 이미 확정한 비공백 꼬리말 조각, 두 쪽 앞과 직전 쪽의 비공백 꼬리말을 쪽별로 왼쪽부터 정렬해 전달한다. Opal의 경우 opal에 문서 판본을 넘기고 SIIS에는 None을 준다. 반환한 쪽 번호만 같은 후보 판정에 넣는다. 후보가 하나일 때 원래 저작권 문구까지 그 줄 전체를 꼬리말로 보존한다.
8. rules.detect_margin_numbers가 true일 때만: 표 후보·이미지 bbox 내부에 중심이 있는 원문 문자는 여백 번호 후보에서 제외한다. 이 문자가 포함된 숫자 접두부를 분리하지 않으며 숫자 단독 Line도 여백 후보로 사용하지 않는다. 표·이미지 내부 숫자는 후속 구성에서 원래 영역 내용으로 처리한다. 먼저 rotation=0 Line의 원문 문자에서 왼쪽 15% 안의 숫자 접두부와 오른쪽 일반 본문 사이에 12포인트 이상 간격이 있으면 조건을 만족하는 가장 긴 접두부를 선택하고 접두부·나머지 문자 집합 각각에 build_lines를 호출해 다시 구성한다. 숫자 접두부는 원문 문자열의 앞쪽 숫자와 주변 공백만 포함하며, 원문 문자 ID·문자열·위치를 새로 만들거나 버리지 않는다. 전역 build_lines의 줄 분리 기준은 바꾸지 않는다. 이후 왼쪽 15%에 있는 숫자 단독 Line 중 그 오른쪽 같은 세로 구간의 일반 줄과 12포인트 이상 떨어진 후보를 찾는다. top순으로 값이 정확히 1씩 증가하는 길이 3 이상의 최대 연속 구간을 margin_numbers로 분리한다. 길이 3 이상으로 확정한 두 인접 구간 사이에서는 오른쪽 일반 줄이 없는 독립 숫자도 제한적으로 연결한다. 양쪽 끝 번호의 left 차이는 3포인트 이하여야 한다. 두 끝 사이에 세로로 완전히 들어가고 두 끝 left 각각과 3포인트 이내인 숫자 단독 줄을 top순으로 모았을 때, 앞 끝 값+1부터 뒤 끝 값-1까지 모든 값이 정확히 한 번씩 증가하며 줄 bbox가 세로로 겹치지 않아야 한다. 이 숫자에도 rotation=0·왼쪽15%·표/이미지 문자 보호를 적용한다. 한쪽 구간만 있거나 중간 값 누락·중복·역순·다른 열·세로 겹침이면 연결하지 않으며 확정 구간 바깥으로 확장하지 않는다. 기존 후보 중 구간 밖 숫자는 본문에 남기고 MARGIN_NUMBER_AMBIGUOUS 지적으로 기록한다. 여백 번호는 섹션 번호로 쓰지 않는다.
   - 위의 쪽별 판정을 모두 마친 뒤 목차를 검사하기 전에 쪽을 넘는 두 확정 구간 사이를 대조한다. 여백 번호 판정이 켜져 있을 때만 같은 쪽의 세로 겹침 검사에 앞서 모은 숫자 단독 줄 중 오른쪽 끝이 쪽 너비의 10% 이내인 것을 쪽·위·왼쪽·줄 ID 순으로 모은다. [../04-_margin_chain/design.md](../04-_margin_chain/design.md)에 이 줄들과 쪽별 확정 번호 ID·실패 쪽 목록을 준다. 쪽 판독 실패와 TABLE_CANDIDATE_FAILED에 쪽이 명시된 경우를 모두 실패로 본다.
   - 두 확정 쪽이 멀리 떨어져 있어도 같은 번호 열이 계속되면 여백 번호 대조 결과를 쓴다. 이어지는 문서 전체의 목록 번호 대조에는 이 구간에서 확인한 번호도 포함한다.
   - 위의 왼쪽 열 후보, 쪽별·쪽 사이 확정 번호, 전체 쪽 및 기존 여백을 제외한 쪽별 나머지 줄, 실패 쪽을 [../67-_sparse_numbers/design.md](../67-_sparse_numbers/design.md)에 전달한다. 긴 표 구간에서 표제·표 외곽을 확인한 번호만 확정에 추가한다. 둘 사이의 다른 구간에는 기존 쪽 간격과 개수 조건을 그대로 적용한다.
   - 같은 바깥 열의 숫자 단독 줄과 앞 단계까지 확인한 번호, 전체 쪽과 각 쪽에서 숫자 접두부를 분리하고 쪽별 확정 번호를 제외한 나머지 줄, 실패 쪽을 [../64-_closing_numbers/design.md](../64-_closing_numbers/design.md)에 전달한다. 개정 이력의 항 번호와 제목에서 마지막 참고문헌까지 연속성이 확인된 번호를 추가로 사용한다. 문서 끝의 여백 번호가 분리되어도 판본 제목과 날짜, 절 번호, 첫 인용 및 주소는 원래 위치에 보존한다.
   - 새로 확인된 줄의 조각을 해당 쪽의 margin_numbers에 포함하고 위·왼쪽·문자 ID 순으로 정렬한다. 해당 줄은 본문 및 MARGIN_NUMBER_AMBIGUOUS 후보에서 뺀다. 나머지 모호한 후보의 원문과 지적은 유지한다.
   - 여백 번호 판정을 켰을 때 머리말·꼬리말·인쇄 번호와 표·이미지의 문자를 제외한 수평 본문 문자 색인을 만든다. [../07-_inset_number/design.md](../07-_inset_number/design.md)로 원래 줄 ID와 들여쓴 번호 후보를 연결한다. 마지막 쪽은 왼쪽 10% 안의 숫자 단독 줄을 위·왼쪽·줄 ID 순으로 [../09-_margin_tail/design.md](../09-_margin_tail/design.md)에 전달한다.
   - 판독 실패와 표 후보 추출 실패가 없고 들여쓴 후보가 있으면 [../08-_inset_columns/design.md](../08-_inset_columns/design.md)로 들여쓴 열의 표식 종류와 순번의 반복을 확인하고 [../11-_margin_series/design.md](../11-_margin_series/design.md)에 앞서 확정한 번호 ID와 문서 전체의 왼쪽 10% 후보·들여쓴 후보 및 마지막 쪽의 대응을 준다. 전체 번호가 이어질 때만 별도로 확인한 구간의 번호를 추가한다.
   - 쪽마다 여백으로 확정한 숫자 중 오른쪽이 쪽 너비 10%를 넘는 독립 줄을 추가 대조용으로 남긴다. 기본 들여쓰기 판정이 실패했고 이미 여백으로 확정한 줄이 아니면 [../57-_offset_number/design.md](../57-_offset_number/design.md)에 원래 줄과 쪽 및 같은 본문 색인을 전달한다. 결과가 있으면 원래 줄 ID로 연결하고 네 번째 글자가 있으면 그 글자를 숫자 줄 ID에 대응하는 표식으로 기록한다.
   - 실패한 쪽이 없고 추가 들여쓰기 후보가 있으면 기본 들여쓰기 후보와 합쳐 반복 열을 다시 확인한다. 왼쪽 10% 후보와 10% 밖의 확정 줄 및 두 종류의 들여쓰기 후보를 함께 _margin_series에 넘긴다. 기본 판정에서 복원한 번호와 모든 확정 번호 및 끝 구간도 넘긴다. 전체 번호가 연속하고 조건을 통과한 구간만 기존 복원 결과에 추가한다. 기존에 확인한 번호는 유지한다.
   - 왼쪽의 숫자는 기존처럼 줄 조각을 그대로 보존한다. 들여쓴 번호이면 첫 세 숫자로 만든 조각만 여백에 남기고 그 뒤의 원래 문자에 build_lines를 호출한다. 이때 1~9와 점 또는 ◦ 뒤 공백이나 줄 끝이 이어지는 줄 ID를 목록 표식으로 기록한다. 추가로 확인한 후보도 모호성 지적에 넣지 않는다.
9. 위쪽 25%의 줄을 N(text).casefold()로 비교한다. contents/table of contents는 섹션 목차, table of figures/list of figures/figures 또는 table of tables/list of tables/tables는 표·그림 목록이다. 위 명시적 표식이 없더라도 printed_label이 로마숫자 문자열이고, 남은 비공백 rotation=0 줄 중 같은 종류의 목차 항목식에 맞는 줄이3개 이상이면서80% 이상이면 그 종류의 목차 시작으로 분류한다. 섹션 항목과 그림·표 목록 항목의 비율은 따로 계산하고, 목록에서 섹션 Hint를 만들지 않는다. 인쇄 번호가 없거나 아라비아 숫자, 항목3개 미만·80% 미만·점 리더가 없는 일반 순번 본문은 이 시작 조건에 해당하지 않는다. 다음 쪽은 직전 쪽이 이 분류이고, 아래 항목식에 맞는 줄이 3개 이상일 때 같은 분류를 잇는다. 섹션 항목식은 `^(\d+(?:\.\d+)*)\s+(.+?)\s*(?:\.\s*){2,}(\d+|[ivxlcdm]+)\s*$`, 목록 항목식은 `^(Figure|Table)\s+\S+.*?(?:\.\s*){2,}(\d+|[ivxlcdm]+)\s*$`이며 대소문자를 구분하지 않는다. 섹션 목차의 섹션 항목만 Hint(source="toc")로 만든다. 그 밖의 목록 항목에서 섹션 번호를 만들지 않는다. 해당 페이지의 줄은 reason=toc로 보존하고 lines·table_candidates·image_boxes·edges는 빈 배열로 반환한다. 인쇄 페이지를 물리 페이지로 간주하지 않는다.
   - 직전 쪽이 절 목차이고 위의 형식만으로 분류할 수 없는 쪽에서는 표 추출 실패가 없을 때 [../41-_mixed_contents/design.md](../41-_mixed_contents/design.md)에 현재 원문 쪽과 남은 줄 전체, 원래 북마크 목록과 인쇄 번호별 쪽 목록을 전달한다. 문서 전체에서 printed_label이 있는 모든 쪽을 해당 인쇄 번호로 모으며 중복을 지우지 않는다. 문자와 번호 이미지가 혼합된 쪽은 두 단계와 세 단계 번호의 배경 치수를 구별하고, 이미지가 없는 쪽은 고유한 로마 인쇄 번호가 있는 부록 목차 전체가 맞아야 한다. 참이면 이 쪽 전체를 절 목차로 잇는다. 새로 모은 행은 보조 자료 여부의 근거로만 쓰고 새로운 번호나 제목 단서는 만들지 않는다. 기존 단일 줄 항목식에 맞는 경우는 아래 규칙을 그대로 따른다.
   - 위 판정이 실패하고 이전 쪽과 현재 쪽 모두 표 추출에 성공한 경우 앞 절 목차의 마지막 두 줄과 이어지는 부록 제목만으로 이루어진 쪽도 확인한다. 절 목차를 제외할 때 그 쪽의 제외 직전 줄 전체를 바로 다음 쪽까지만 따로 보관한다. [../65-_appendix_contents/design.md](../65-_appendix_contents/design.md)에 두 쪽의 원문과 그 줄들, 전체 북마크, 인쇄 번호별 쪽 목록을 보낸다. 실제 목차가 이어지면 이전 조건과 동일한 절 목차로 분류한다. 다른 쪽에서 새로 절 목차를 시작하는 조건으로는 사용하지 않는다.
   목차 항목의 인쇄 페이지 문자열은 문서의 printed_label과 정확히 비교한다. 유일하게 대응하는 물리 페이지의 동일 번호·N(제목) 본문 줄이 하나일 때만 그 page·line_id를 가진 source="toc" Hint를 만든다. 본문 줄은 번호·제목 정규식 또는 해당 줄의 body/outline 단서로 대응한다. 인쇄 페이지나 본문 줄의 대응이 없거나 여러 개면 목차 제외 원문만 보존하고 Hint를 만들지 않는다. 본문·outline 단서 구성 뒤 이 대응을 계산하고 캡션 후보 판독 전에 반영한다.
10. 남은 rotation=0 줄에서 rules.heading_pattern과 일치하고 bold=true 또는 size≥페이지의 rotation=0 문자 size 중앙값+1이면 body Hint다. 단, N(text)가 대소문자 무관하게 `\d+\s+(?:bits?|bytes?)` 전체와 일치하는 단순 길이·용량 표기는 자동 body Hint에서 제외한다. 같은 페이지의 명시적 outline 번호·제목과 N(text)가 일치하는 줄은 이 표기 여부와 관계없이 outline Hint다. 제목 비교는 대소문자·구두점을 유지한다.
   - 번호 A가 [../06-_article_clause/design.md](../06-_article_clause/design.md)에서 확인한 요청자·응답자 문장이나 용어 정의의 관사이면 크기만으로 body 단서를 만들지 않는다. 섹션 목차에서 N을 적용한 수평 줄이 A와 한 칸으로 시작하면 전체 문구와, 끝의 점·말줄임표·공백 뒤 아라비아 또는 로마 숫자 쪽 번호를 뺀 문구를 모두 비교한다. 둘 중 하나가 같으면 기존 단서를 보존한다. 해당 쪽에서 기존 조건으로 번호가 있는 북마크 단서가 만들어지는 경우에도 보존한다. 기존 목차·북마크 단서와 캡션의 판정 조건은 바꾸지 않는다.
   - 목차를 본문에서 분리한 직후 번호 A의 북마크가 전체에 하나이면 그 쪽에서 표 판독에 실패하지 않았는지 확인하고 [../44-_appendix_marker/design.md](../44-_appendix_marker/design.md)에 북마크, 쪽과 남은 줄을 전달한다. 실제로 인쇄된 부록 문구가 맞을 때만 부록 첫 줄을 기준으로 둔다.
   - 크기만 두드러진 A 문장이 앞선 영문 문장 판정에 해당하지 않고 목차가 지시하지 않으며 실제 부록이 확인됐을 때 표 판독에 실패하지 않은 쪽에서 [../45-_annex_article/design.md](../45-_annex_article/design.md)로 본문 후보와 해당 쪽, 수평 크기 중앙값, 부록 첫 줄과 모든 방향의 줄을 검사한다. 통과하면 본문 제목 단서만 보류한다. 같은 쪽의 번호 있는 북마크와 일치하면 이 판정을 취소한다.
   - 영문 대문자 하나 또는 아라비아 숫자들에 한 칸이 따르는 섹션 목차 항목도 위와 같이 보호한다. 수평 보통체에서 글자 크기로만 얻은 제목 후보는 [../13-_axis_ticks/design.md](../13-_axis_ticks/design.md)의 눈금 또는 [../14-_boxed_indices/design.md](../14-_boxed_indices/design.md)의 도해 기호이면 body 단서 생성을 보류한다. 해당 쪽 표 추출이 실패하거나 그 줄에 목차나 북마크 근거가 있으면 적용하지 않는다. 원래 줄과 문자는 그대로 둔다.
   - 대문자와 점, 한 칸이 이어지는 목차 제목도 위와 같이 보호한다. C 후보는 본문에서 처음 나오는 C와 점·공백을 C와 공백으로 바꾼 표시도 보호 대상인지 확인한다. 본문 단서만 있는 C 후보가 표를 읽지 못한 쪽이나 관사·도해 예시에 해당하지 않으면 [../51-_event_list/design.md](../51-_event_list/design.md)에 후보와 수평 줄, 원문 쪽을 전달한다. 참이면 사건 목록 첫 줄의 ID를 해당 쪽에 기록하고 body 단서를 만들지 않는다. 이 ID는 번호 없는 캡션 후보에서도 제외한다. 명시된 캡션 패턴은 그대로 확인한다.
   - 여백 번호를 판독하는 규격에서 위처럼 목차·북마크의 근거가 없고 쪽의 표 추출 실패가 없을 때, 관사·도해·사건 목록에 해당하지 않는 보통체 숫자 제목에 [../52-_wrapped_reference/design.md](../52-_wrapped_reference/design.md)를 적용한다. 후보와 수평 줄 전체, 원문 쪽을 전달하고 참이면 참조의 뒷줄에서 body 단서를 만들지 않는다.
   - NVMe Base와 NVMe-MI의 경우 목차나 같은 쪽의 북마크가 지지하지 않고 표 추출에 실패하지 않은 보통체 후보를 확인한다. 관사·도해·사건·참조·목록 제외 조건의 대상이 아니며 번호가 십진수로 시작해야 한다. 번호 뒤의 구두점과 끝 마침표를 뺀 제목도 목차에 있으면 보호한다. [../73-_number_in_prose/design.md](../73-_number_in_prose/design.md)에 후보·번호·쪽·모든 방향의 남은 줄·전체 북마크·MI 여부를 넘긴다. 같은 번호를 가진 책갈피가 전혀 없을 때는 두 줄의 필드·판본·수량·그림 문구도 확인한다. 참인 경우 별도 절을 만들지 않고 본문과 여백 등 나머지 판정을 그대로 진행한다.
   - NVMe Base에서 Cross-Controller Reset Operation Processing 책갈피의 대상과 그 다음 쪽이 모두 목차가 아니고 표 판독이 성공했으면 번호 단서 생성 전에 [../76-_operation_steps/design.md](../76-_operation_steps/design.md)에 두 원문 쪽과 각각 남은 줄, 전체 책갈피와 보호 목차 문구를 전달한다. 반환된 단계의 줄은 body 단서 및 번호 없는 캡션에서 제외한다. 문구와 원문은 유지해 목록·본문 후보로 전달한다.
   - 같은 전제에서 장치 설정 변경 이벤트의 책갈피는 [../84-_event_conditions/design.md](../84-_event_conditions/design.md)에 원문 두 쪽과 각각 남은 줄, 전체 책갈피와 보호할 목차 제목을 전달한다. 조건 번호와 하위 항목이 두 쪽에 걸쳐 일치하면 반환된 두 줄을 처리 단계와 같은 방식으로 보호한다. 둘 중 한 쪽만으로는 판단하지 않는다.
   - 목차의 한 글자 대문자와 마찬가지로 정수 번호와 점·한 칸이 이어지는 제목도 보호한다. 앞과 같은 조건에서 참조문이 아닌 1~4번 후보를 확인한다. 목차의 채움 점에 끝 마침표까지 포함될 수 있어 번호 뒤 점을 남기거나 뺀 두 표시와 각각에서 끝 마침표 하나를 뺀 경우까지 모두 목차의 보호 대상이 아니면 [../55-_procedure_item/design.md](../55-_procedure_item/design.md)에 후보와 수평 줄, 원문 쪽을 전달한다. 참이면 목록 항목으로 남겨 body 단서를 만들지 않는다.
   - 같은 보호 조건으로 [../48-_byte_example/design.md](../48-_byte_example/design.md)에 제목 후보, 수평 줄 전체와 원문 쪽을 전달한다. 참이면 예시 위쪽의 A가 새 절을 만들지 않도록 body 단서만 보류한다. 비트 격자와 실제 표제는 그대로 둔다.
   - 8단계에서 들여쓴 번호를 분리한 뒤 남은 목록 표식 줄의 크기나 굵기로 body 단서를 생성하지 않는다. 목차와 명시적 북마크는 기존대로 대응한다.
11. 번호가 이미지로만 남아 있는 경우도 찾기 위해 같은 페이지의 번호 있는 북마크와 N(줄 내용)이 N(제목)만으로 일치해도 outline 단서를 만든다. 번호 없는 북마크로는 단서를 만들지 않으며 이미지에서 문자나 번호를 읽지 않는다.
   - 북마크와 줄의 대응을 연결 성분별로 확인한다. 표 판독에 실패하지 않은 쪽에서 북마크 둘과 줄 둘이 연결되면 [../37-_twin_titles/design.md](../37-_twin_titles/design.md)에 해당 성분, 쪽, 원문, 현재 단서, 모든 방향의 줄을 전달한다. 두 쌍이 확인되면 해당 두 쌍 이외의 교차 outline 단서만 성분 순서로 제거하고 다음 성분으로 간다. 목차 단서 추가는 그대로 수행한다. 결과가 비면 기존 후보를 모두 유지한다.
   - 줄 수가 북마크 수보다 큰 경우 이 성분, 원문, 현재 쪽의 단서와 페이지, 수평 줄, 번호 제목과 캡션 패턴으로 [../23-_numbered_titles/design.md](../23-_numbered_titles/design.md)를 호출한다.
   - 각 번호의 북마크가 문서 전체에 하나씩 있고 같은 쪽에 해당 번호 제목이 하나씩 있는 경우만 허용한다. 제목이 같아도 번호가 다르면 각 번호의 실제 제목을 모두 남긴다. 굵은 번호 제목으로 확인된 줄이 없을 때에는 같은 성분, 원문, 단서 배열, 페이지와 수평 줄로 [../32-_plain_table_title/design.md](../32-_plain_table_title/design.md)을 호출한다. 이 경로는 북마크가 하나뿐이고 다른 후보가 모두 앞선 표에 있을 때의 보통체 제목만 대상으로 한다. 번호를 따로 추정하거나 body 단서를 새로 생성하지 않는다. 두 경로 모두 근거가 부족하면 이 성분의 단서를 모두 보존한다.
   - 위 두 번호 판독이 모두 실패했고 표 판독이 실패하지 않았으면 [../38-_image_table_title/design.md](../38-_image_table_title/design.md)에 같은 성분, 쪽, 원문, 현재 단서 및 모든 방향의 줄을 전달한다. NVM Command 1.0a의 11쪽에서만 fused를 참으로 전달해 2.1.3의 원래 번호와 표제를 추가로 대조한다. 이미지 자리와 뒤 표의 머리글 위치가 확인되면 반환된 한 줄을 번호 제목 후보로 사용한다. 뒤 표의 머리글도 아래의 나머지 줄 판정을 통과해야 한다.
   - 나머지 모든 줄은 성분의 모든 북마크에 연결되어야 하며 비어 있지 않은 공통 N(제목)만으로 일치해야 한다. 제목 문자열 자체가 번호 제목식 또는 캡션식에 맞으면 보류한다. 원래의 모든 outline 후보 줄, 번호 제목식 또는 캡션식에 맞는 모든 수평 줄의 ID를 보호한다. 목차로 나중에 확인되는 보통체 제목도 보호하며 다른 성분의 판정 순서에 영향을 받지 않는다.
   - [../02-_embedded_title/design.md](../02-_embedded_title/design.md)에서 나머지 줄을 수평 줄의 순서로 확인한다. 모든 줄이 각각 표 한 칸의 이름(같은 행 오른쪽 빈칸에 기록한 끝 공백 포함)이거나 문장 안의 고정폭 식별자로 확인되는지 본다.
   - 위 확인이 되지 않고 번호 제목과 나머지 줄이 각각 하나이며 TABLE_CANDIDATE_FAILED가 없을 때는 표 참조와 도해 표식을 살핀다. 두 줄의 위쪽 좌표 사이에 다른 제목 단서 줄의 위쪽이 없어야 한다. 번호 없는 캡션을 허용할 때만 [../33-_table_caption_title/design.md](../33-_table_caption_title/design.md)에 번호 제목과 나머지 한 줄, 원문 쪽 및 그 쪽에 남은 모든 방향의 줄을 전달한다. 참일 때만 작은 제목을 표 제목으로 구분한다.
   - 같은 쪽의 격자로 결정하지 못한 SPDM에서 무번호 캡션과 여백 번호를 모두 사용하며 두 쪽의 인쇄 번호가 실제 번호와 같고 후속 쪽이 목차·표 추출 실패가 아니면 쪽을 넘긴 자료형 표를 확인한다. [../81-_type_label/design.md](../81-_type_label/design.md)에 제목·후보·현재 쪽과 모든 본문 줄·여백 번호를 준다. 참이면 [../80-_type_cells/design.md](../80-_type_cells/design.md)에 바로 다음 쪽과 해당 쪽의 본문 줄을 준다. 두 조건이 모두 맞으면 번호 제목의 단서를 유지하며 쪽 끝 표제와 연결된 북마크 단서만 제외한다.
   - 같은 검사의 spdm에는 SPDM 규격 여부를 전달한다. SPDM 요청·응답 코드 표의 실제 네 열이 확인되면 별도 제목 서체와 간격을 쓸 수 있으며, 기존 격자 및 참조문·장애물 검사는 유지한다.
   - 두 제목 사이에 다른 절이 없고 표 제목으로 확인하지 못했다면 [../35-_packet_title/design.md](../35-_packet_title/design.md)에 같은 네 인수를 넘겨 패킷 그림의 오른쪽 머리부 표식인지 확인한다.
   - 앞 방법에서 확인하지 못한 동명 한 줄이 있고 번호 없는 캡션을 허용하면 같은 조건과 인수로 [../43-_phase_label/design.md](../43-_phase_label/design.md)에서 세션 단계 그림의 표식인지 확인한다.
   - 위의 방법 중 하나로 모든 동명 줄을 확인한 경우에만 연결 성분의 순서로 번호 제목 이외의 해당 outline 단서를 모두 제외한다. 한 줄이라도 불일치하면 어떤 단서도 제외하지 않는다. 줄과 그 원문 문자는 그대로 남긴다. 나머지 경우에 북마크 하나에 줄 여러 개 또는 줄 하나에 번호 여러 개가 대응하면 후보 전부를 보존하고 HEADING_AMBIGUOUS를 남긴다. 목차의 유일성은 이 판정 후 확인한다.
12. 남은 줄 중 heading_hints가 참조하거나 문자 중심이 표 후보·image_box 안에 하나라도 있는 줄은 캡션 후보에서 제외한다. 나머지는 (a) 번호 표기식에 맞고 구분자가 있거나 bold=true, 또는 (b) rules.allow_unnumbered_caption=true이고 번호 표기식에 맞지 않고 bold=true이며 N(text)에 공백도 Unicode 일반 범주 P(구두점)도 아닌 문자가 하나 이상 있으면 caption=true다. 번호 없는 제목도 (b)에 포함되지만 `...`·`…`·괄호·대시처럼 구두점과 공백만 있는 줄은 포함되지 않는다. 문자·숫자·수학 기호가 포함된 기존 후보에는 이 제한을 확대하지 않는다. 후보 여부와 무관하게 원문 조각·줄을 소비하지 않으며 연결되지 않으면 본문으로 남는다.
   - 위에서 제목 후보와 아래 비트 격자가 같은 예시로 판정된 줄이 있을 때만 예시 설명을 따로 모은다. 모든 줄의 기본 캡션 판정을 마친 뒤 [../49-_byte_reference/design.md](../49-_byte_reference/design.md)에 각 후보와 모든 줄, 확인된 예시 설명을 전달한다. 참인 소개 문장은 본문에서 다음 그림을 참조하므로 caption을 거짓으로 바꾼다. 원문 위치와 매핑은 그대로 둔다.
   - 여백 번호를 판독하는 규격에서 추출에 실패하지 않은 쪽은 앞 검사를 마친 뒤 남은 후보·현재 줄 전체·여백 번호를 [../50-_caption_sentence/design.md](../50-_caption_sentence/design.md)에 전달한다. 참인 줄은 바로 앞의 표에 연결하지 않고 본문으로 남긴다. 실제 캡션과 다른 참조는 그대로 둔다.
   - 여백 번호를 판독하는 SPDM은 전 쪽의 앞 검사가 끝나면 목차 밖에서 본문과 표 후보 추출이 성공한 쪽의 굵은 번호 캡션을 종류·번호 문자열별로 모은다. 같은 쪽 범위의 후보마다 [../82-_cited_label/design.md](../82-_cited_label/design.md)에 해당 줄과 모은 목록을 준다. 참이면 그 줄의 캡션 표시만 내린다. 줄 ID·매핑·절 힌트·실제 표제는 유지한다.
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
| layout-shift | 반복 영역의 좌우 위치가 달라지는 앞부분과 동일한 판본 표기가 있는 표지 | 해당 앞부분의 머리말·꼬리말 원문만 제외하고 표지·고지문·목차 본문·인쇄 번호는 유지한다. | Opal 1~9쪽의 모든 줄과 번호·근거 종류, 표·이미지 충돌 및 부분 이동을 대조한다. |
| layout-raised-folio | 독립 구분선 아래의 중앙 쪽 번호와 바로 주변에 다른 숫자가 있는 경우 | 반복한 실제 번호만 꼬리말로 분리하고 표·그림과 본문 숫자, 일반 번호 판정을 보존한다. | MI 2.0~2.2의 원문과 목차·인쇄 번호·제외 근거를 대조하고 기존 위치, 회전, 판독 실패와 간섭을 확인한다. |
| layout-copyright-folio | SIIS와 Opal 저작권 앞에 인쇄된 세 자리 번호, 판본·이전 쪽·번호·표 추출 실패 반례 | 직전 두 쪽을 그대로 잇는 꼬리말만 번호로 인정한다. | SIIS 1.20 물리 101~105쪽의 100~104 및 Opal 2.30 물리 101쪽의 100과 목차·절·영역·원문을 비교하고 타 판본과 이전 번호 및 겹침·복수 후보를 대조한다. |
| layout-code-columns | 동명인 SPDM 요청·응답 코드 절과 표 | 절 제목과 책갈피는 본문에, 작은 제목은 캡션 후보에 남긴다. | 실제 코드 표 네 곳의 제목·원문·표·이웃 절과 기존 판본을 대조한다. 다른 규격·표 판독 실패·머리글 변형·캡션 설정을 바꾼다. |
| layout-number-in-prose | 줄 바꿈 직후 절 번호와 같은 NVMe 숫자 | 본문·열거 항목이 절로 추가되지 않고 기존 절과 근거를 보존한다. | MI 1.2a 및 Base 1.4c·2.0a·2.3에서 문자와 절·소속을 대조하고 동일 쪽 책갈피, 목차, 표·도형·단절 반례와 다른 규격을 확인한다. |
| layout-operation-steps | 다섯 단계가 굵은 제목처럼 보이는 NVMe Base의 두 쪽 | 1~5장 단서가 생기지 않고 문구와 번호는 기존 절의 본문에 남는다. | Base 2.3 731~732쪽, 2.4 817~818쪽, 인접 쪽과 1~5장 전후의 절·표·목록·소속·지적을 대조한다. 책갈피·목차·실패·규격·순서를 바꿔 보류를 확인한다. |
| layout-condition-steps | 장치 설정 변경 이벤트의 두 조건과 a·b 하위 항목 | 상위 번호가 장 제목 후보로 중복되지 않으며 기존 서론의 절·하위 경로와 조건의 원문을 유지한다. | Base 2.3의 해당 두 쪽과 서론·앞뒤 절, 2.4의 변경된 본문과 기존 재설정 목록, 목차·버전·원문 근거를 대조한다. |
| layout_source-07 8단계 여백 번호 | SPDM 여백 21·22·23과 본문 | margin_numbers 3개, 본문 줄·섹션 번호와 분리 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| layout_source-08 11단계 이미지 번호 | 본문 "Read command" + 33쪽 북마크 3.2.4 | 번호 3.2.4의 outline Hint, 그림 문자 추출 없음 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| layout_source-09 11단계 다중 대응 | 북마크 한 개에 같은 제목 줄 2개가 대응하지만 유일한 번호 제목은 없음 | HEADING_AMBIGUOUS, 단일 위치로 임의 확정하지 않음 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| layout-caption-title | 절 제목과 같은 이름의 표를 가리키는 문장과 바로 밑 격자 | 작은 제목은 캡션 후보로 남기고 해당 북마크만 번호 제목에 연결한다. | SPDM 23·81쪽에서 표·절·본문 소속과 캡션의 문자 순서를 대조하고 다른 절이 사이에 개입한 경우도 확인한다. |
| layout-type-label | 같은 이름의 SPDM 자료형 절과 쪽 끝 표제 | 북마크는 실제 제목과 연결하고 쪽 끝의 줄은 표제 후보로 남긴다. | 1.1.2의 7~8쪽, 인접 판본과 표 추출 실패·목차·번호 불일치·캡션과 여백 설정을 바꾼 경우를 대조한다. |
| layout-packet-title | 유일한 번호 제목이 패킷 그림 옆에 반복됨 | 표식은 원래 줄로 남기고 번호 제목에만 북마크를 연결한다. | MI 40쪽의 패킷 이름·머리부 두 줄과 41쪽 하위 제목, 불충분한 도해 근거를 대조한다. |
| layout-twin | 같은 이름을 가진 두 하위 제목의 앞뒤에 각각 다른 상위 절이 존재 | 직속 상위를 넘은 교차 연결만 제거한다. | Base 171·289쪽에서 북마크와 번호·상위·본문·문단 소속을 대조하고 근거가 모자랄 때 네 쌍 전부 보류하는지 확인한다. |
| layout-image-table | 절 번호가 이미지이며 같은 이름이 표 머리글에도 나옴 | 머리글을 절 제목으로 추가하지 않는다. | NVM Command 11쪽의 번호·표·머리글과 반례를 대조한다. |
| layout-outline-context | 같은 쪽의 굵은 번호 제목과 단일 표 셀·문장 중간의 동명 식별자 | 번호 제목에만 outline 유지. 실제 표와 문장에는 모든 문자를 보존한다. | Opal 10·36·66·78쪽의 셀·문장·소속과 변경 전후의 원문 문자 ID를 대조한다. |
| layout-outline-repeated | 같은 북마크가 유일한 굵은 번호 제목과 같은 쪽 문장 여러 곳에 대응 | 본문 동명 단어는 남기고 번호 제목에만 outline 단서를 둔다. | Core 169쪽 ClockEnd의 번호 제목과 본문 세 곳, 절 및 문자 연결을 대조한다. |
| layout-outline-mixed | 번호 제목 외에 셀·본문과 단독 줄이 혼재하거나 번호 또는 북마크 중복 | 일부만 제외하지 않고 다중 대응을 유지한다. | 한 후보의 위치나 보호 조건을 바꾸고 후보 순서·모든 단서와 지적을 대조한다. |
| layout-outline-shared | 같은 이름의 번호가 서로 다르고 그 이름이 표나 문장에도 등장 | 각 번호의 인쇄 제목과 단서를 모두 유지하고 공유 줄의 outline 단서만 제외 | Core Key·Hash·MethodID·Size·Accumulator의 인쇄 번호를 확인하고, 불명확한 줄 하나를 섞어 전체 보류도 대조한다. |
| layout-plain-cell | 보통체 하위 제목, 그 위 표의 동명 칸과 같은 깊이의 보통체 형제들 | 번호 제목만 유지하고 실제 표 셀·절·본문 그대로 | Core 44~45쪽의 제목과 셀 여섯 쌍 및 47쪽의 같은 형식 제목 세 개를 대조한다. |
| layout-outline-guard | 서로 다른 번호 중 하나라도 별도 인쇄 제목이 없는 경우, 반복 북마크, 같은 번호의 본문 제목 둘, 반복 서식과 상위 절 근거가 없는 보통체, 이미지·영역 충돌, 문맥 미확인 후보를 포함한 세 줄, 캡션·단독 문자열·이후 목차로 지지되는 보통체 이웃 제목 | 기존 후보와 충돌 지적을 모두 유지한다. | 후보의 순서·글꼴·위치·개수와 번호의 유일성을 각각 바꿔 비교한다. |
| layout-article | 크기 차이가 큰 표의 전후에 이어지는 영문 요청·응답 문단과 같은 문구의 제목 | 명시적인 제목과 부록을 보존하고 관사로 시작하는 문장만 본문에 둔다. | SPDM의 35·40·82·83·87쪽 제목 단서와 나머지 6종 및 목차·북마크·서체 반례를 대조한다. |
| layout-annex-article | 실제 부록과 문장 첫 글자 A·목록 도입, 북마크가 없는 다른 문서 | 오인한 문장만 원래 본문으로 남는다. | Base 1.4c·2.0a·2.3과 MI 1.2a의 일반 문장, 첫 목록, 인쇄 부록과 격자·목차 보호를 대조한다. |
| layout-axis | 도해의 경계에 걸친 두 수와 다른 상자 속의 기호·아래첨자, 제목·목차·북마크·실패 반례 | 명시적인 제목 근거를 보호하고 확인된 도해 표식만 본문 제목에서 제외한다. | Base 33·83·94·95·97쪽과 SPDM 108쪽의 제목·소속·그림·문자와 다른 5종의 결과를 대조한다. |
| layout-byte | 크기가 큰 예시, 같은 단어를 포함한 절·표제·목차 | 예시에만 본문 제목 단서가 생기지 않는다. | SPDM 5판, 각 두 그림의 비트 칸·설명·표제와 실제 제목을 대조한다. |
| layout-events | 세 항목 중 마지막 이름만 긴 줄과 실제 부록 | 원문 목록에만 본문 제목 단서와 번호 없는 캡션이 생기지 않는다. | Base 1.4~1.4c 97쪽의 A·B·C 항목, 점이 있거나 없는 목차, 실제 부록 C와 교차 참조를 대조한다. |
| layout-wrapped-ref | 줄 끝의 Table과 이어지는 번호·제목·설명 및 명시적 제목 단서가 있는 경우 | 본문의 표 번호가 절을 만들지 않는다. 명시적 제목을 유지한다. | SPDM 1.3.0의 118쪽 54와 119~120쪽의 표 소속, 유사한 원문과 목차·북마크를 대조한다. |
| layout-procedure | 서명 목록의 해시 설명, 응답 절차 첫 줄·네 동작과 목차·북마크 제목 | 본문 절차를 목록으로 남기고 명시적 제목을 보존 | SPDM 1.3.0의 151쪽 3번 뒤 소속과 1.2.0의 122쪽 네 번호를 같은 표시의 목차·다른 들여쓰기와 대조한다. |
| layout-procedure-toc | 끝 마침표가 있는 동작과 같은 목차에 채움 점 또는 말줄임표와 쪽 번호 | 명시된 제목에 관한 단서를 그대로 둔다. | 번호 뒤 마침표의 유무와 본문 끝 마침표, 십진수와 로마 숫자 쪽 번호를 조합해 확인한다. |
| layout-byte-ref | 한·두 바이트 표와 두 번째 그림을 소개하는 보통체 문장 | 본문 참조가 앞 표의 캡션으로 붙지 않는다. | SPDM 1.2.3·1.3.1·1.3.2·1.4.0·1.4.1의 두 표 및 실제 굵은 캡션과 본문 참조를 확인한다. |
| layout-caption-sentence | 번호·명칭과 설명 동사의 한 줄 참조, 실제 굵은 제목과 앞 표 | 참조문만 캡션 후보에서 제외 | SPDM 그림 25·표 114의 앞뒤 제목과 이전 판본의 원문 문자·매핑·표를 대조한다. |
| layout-cited-label | 앞뒤 쪽에 있는 같은 이름의 굵은 표제와 설명 동사로 이어지는 본문 | 본문만 캡션 후보에서 제외한다. | SPDM 전 판본의 원문 글자·줄·소속·표제·지적을 확인하고 중복·추출 실패·타 규격은 유지되는지 대조한다. |
| layout-series | 문서 내내 증가하는 번호에 목록 들여쓰기와 마지막 제목 및 첫 문단이 섞인 경우 | 확인한 번호만 분리한다. 목록 표식과 문장 순서·위치 및 명시적 제목 단서를 보존한다. | SPDM의 646개 번호와 27개 표식, 73쪽 첫 항목, 7종 원문·소속·표·그림·지적과 단계별 반례를 대조한다. |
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

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| layout-margin-prefix | 여백 숫자와 제목 간격12이상이나 초기 줄 분리 임계값이하, 연속3개/불연속 및 규칙false | 규칙true에서만 원문 문자별 분리·재구성, 연속 번호만 margin_numbers, 본문 제목 번호 보존, 불연속 숫자는본문과지적에보존 | 합성경계와 실제SPDM원문을별도대조하고 원문ID·매핑·호출수 확인 |
| layout-margin-region | 왼쪽15% 안 표·이미지의 연속 숫자와 영역 밖 여백 숫자, 숫자 접두부 혼합 | 내부 숫자는 원문 줄에 남고 margin_numbers/모호성 지적의 후보에서 제외, 영역 밖 적격 연속 번호는 기존대로 분리 | 원문 문자 중심과 영역 bbox 경계의 합성 사례 및 SPDM23쪽 Byte열을 대조 |
| layout-alternating-margin | 홀짝에위치/문구가다른반복머리말·꼬리말,각모집단60%/최소3의경계 | 해당홀짝의적격줄만제외하고비반복·다른홀짝의부족한후보는유지 | 전체문서합성경계와MI/NVM/SPDM실제교대헤더대조 |
| layout-quantity-label | 2 Bytes/1 Bit 단순용량표기,2 Byte order/2.1 Bytes,명시적outline | 단순표기는body제목아님; 실제다른제목조건및outline근거는유지 | MI87 Figure81의길이표기와정상2 Physical Layer·33/34표소속,합성경계대조 |
| layout-margin-bounded-gap | 양쪽 확정3개 이상 구간 사이의 오른쪽본문없는연속숫자,한쪽/누락/중복/역순/다른열/세로겹침/표이미지/방향 반례 | 완전한같은열의빈구간만margin_numbers에추가하고원래문자·매핑보존,반례는기존본문/지적유지 | SPDM표지1~14와합성경계,detect_margin_numbers=false인나머지규칙영향대조 |
| layout-margin-pages | 같은 열에서 전후 쪽의 세 번호와 이어지는 원문 및 판독 실패·비연속·다른 글꼴·규칙 해제 | 양쪽의 번호를 모두 대조할 수 있을 때만 빈 구간을 잇는다. | SPDM 87쪽의 422·423과 다음 쪽 424 및 7종 전체 여백·본문·문자 순서·자산을 비교한다. |
| layout-offset | 목록 사이로 들어간 여백 숫자와 기존에 확정된 바깥쪽 기준 번호, 끊긴 번호 및 판독 실패 | 연속한 규격에서 검증한 번호만 분리 | SPDM 1.3.0의 436~439와 995 및 1.3.1의 끝부분 목록을 실제 제목, 원문 문자 순서, 모호성 항목과 대조한다. |
| layout-offset-variable | 표식이 높은 고정폭 이름과 기울임 변수 때문에 끊긴 여백 숫자 열 | 동일한 문서 번호가 모두 이어질 때만 분리한다. | SPDM 1.1.2의 66~67·77~79쪽에서 숫자, 문장과 원 표식·코드 근거, 앞뒤 구간의 번호를 대조한다. |
| layout-printed-footer | 하단5%와겹치는단독아라비아/로마번호,반복확정footer의단독번호와끝의Page번호,날짜/개정/연도/추가문구/다중후보/영역내문자 | 원래인쇄문자열과전체footer근거보존,비후보는거부하고다중후보는기존null/모호성,물리번호추정없음 | 대표19쪽기대인쇄번호와footer전체문맥·합성경계/목차Hint영향대조 |
| layout-unheaded-toc | 로마인쇄번호·3항목이상/80%이상 무표식목차,부족한항목/밀도·아라비아/null·일반순번·그림표목록·리더앞공백없음 | 강한형식의로마목차만시작하고원문을toc로보존,본문제목충돌없음,목록은sectionHint없음 | Core4~7실제원문과19/22소속·목차Hint/전체문자소유,합성경계·본문보호 |
| layout-appendix-continuation | 앞쪽 A·B 다음에 부록 C·D·E만 적힌 쪽과 같은 모양의 본문 | 두 쪽의 인쇄 번호와 각 부록의 북마크·쪽·제목이 모두 맞으면 목차로 제외한다. | MI 2.2의 6~8쪽과 부록 실제 쪽을 대조하고 다른 목차나 본문 숫자에 영향이 없는지 확인한다. |
| layout-mixed-contents | 직전 절 목차 뒤의 소형 대문자와 문자·이미지 번호가 갈라진 쪽 | 물리 행 전체가 대상 쪽·북마크와 맞을 때만 목차로 보존 | MI 3~6쪽의 제외 근거·본문·그림·인쇄 번호와 다른 여섯 규격의 변화, 중복 번호·추출 실패·다른 종류의 목차를 확인한다. |
| layout-margin-long | 큰 표가 이어져 몇 쪽에 걸쳐 번호가 드문 열 | 확정 번호 양쪽에서 위치와 순번이 계속되는 구간만 여백으로 옮긴다. | SPDM 1.2.2의 109~115쪽과 1.3.0의 130~135쪽에서 본문 문단·표제·번호와 실패 쪽을 비교한다. |
| layout-margin-closing | 개정 이력 세 항 이후부터 마지막 참고문헌까지의 왼쪽 숫자 | 여백 번호만 추가하며 실제 제목 번호와 문헌 인용은 유지한다. | SPDM 16판의 마지막 쪽과 개정 이력, 실패·연속성·표·다른 줄 및 여백 탐지 해제 반례를 대조한다. |
| layout-margin-tables | 멀리 떨어진 두 확정 구간 사이 한 쪽에 놓인 표제와 같은 높이의 번호 | 원문 표제와 표를 유지하며 해당 번호만 여백으로 분리한다. | SPDM 1.2.4의 207, 1.4.1의 608·609와 다른 14판 및 한쪽 기준·표·방향·연속성·탐지 해제 반례를 대조한다. |
| layout-annex-contents | 로마 쪽의 세 단계 번호와 부록 목록, 본문 시작과 그림 목록 | 북마크에 모두 대응하는 절 목차만 제외하고 본문 제목과 그림 목록을 보존한다. | Base 2.1~2.4의 절·부록 목록, MI 기존 번호 이미지와 일반 본문의 지적·문자 소속을 비교한다. |
| layout-phase | 세션 단계 그림과 같은 이름의 번호 제목 | 실제 절 후보 하나와 도해 캡션 및 원문 표식을 유지한다. | SPDM 118쪽에서 원문과 제목 지적, 실제 그림·소속·문자 및 다른 규격의 동명 제목을 대조한다. |
| layout-punctuation-caption | 굵은 점·말줄임표·괄호·대시·공백 조합과 문자/숫자/수학기호 혼합, 규칙 false·정상 번호 캡션 | 구두점과 공백만 있는 번호 없는 줄은 caption=false, 원문/매핑 유지; 기존 다른 후보·보호 조건 유지 | Base35 그림 내부 생략점과 Figure12 연결, SPDM 번호 없는 캡션, Unicode 범주·경계 합성 대조 |
| layout-fused | 1.0a의 쪽 11에서 2.1.3과 같은 이름의 머리칸 | 원래 절 제목만 북마크에 대응 | 추출부터 검증·저장까지 제목 단서와 표의 머리글과 내용, 조립 후 절 근거·다른 판 및 격자 손상 보류를 확인한다. |
