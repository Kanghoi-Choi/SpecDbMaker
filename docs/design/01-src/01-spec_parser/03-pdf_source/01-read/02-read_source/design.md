# spec_parser.pdf_source.read.read_source 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.pdf_source.read.read_source`
- 구현 위치: [../../../../../../../src/spec_parser/pdf_source/read.py](../../../../../../../src/spec_parser/pdf_source/read.py)
- 동작: PDF 한 개의 문자·좌표·선·이미지 위치·표 후보·북마크를 추출한다.
- 호출 형태: 일반 함수.
- 실행 형태: 동기 일반 호출; 제너레이터가 아니다.
- 분해 검토: 문서 전체 실패·북마크 복구·페이지 복구의 경계와 PDF 수명을 하나의 추출 호출에서 유지한다. 자료형·예외 선언은 분리했다. 직접 작성 코드가 40줄을 넘을 가능성을 검토했으며, 이 설계에서는 단계별 지역 수집값과 실패 회복 순서를 한 함수에 유지한다.

## 범위·전제·실행 환경

- [../../../../../design.md](../../../../../design.md#범위전제실행-환경): Python 3.12 가상환경과 고정 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/04-issue/design.md](../../../01-types/04-issue/design.md): 확인이 필요한 항목
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md): PDF에서 직접 추출한 문자
- [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md): 픽셀을 담지 않는 이미지 위치
- [../../../01-types/09-headinghint/design.md](../../../01-types/09-headinghint/design.md): 북마크의 섹션 단서
- [../../../01-types/10-page/design.md](../../../01-types/10-page/design.md): 한 페이지의 추출 결과
- [../../../01-types/11-sourcedocument/design.md](../../../01-types/11-sourcedocument/design.md): PDF 한 개의 닫힌 값 결과
- [../01-sourceerror/design.md](../01-sourceerror/design.md): code·details로 전달하는 SourceError 예외
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md): 가시 페이지 위치의 네 좌표
- [../../../01-types/design.md](../../../01-types/design.md): 공통 자료형·예외 선언 및 직렬화 계산 계약
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md): 선·도형의 선 조각
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md): 해석 전의 표·셀 후보

- [../03-is_table_object/design.md](../03-is_table_object/design.md): 표 탐지용 객체 선택.
- [../04-page_transform/design.md](../04-page_transform/design.md)의 원문 표시 크기 및 변환 계산

## 사용 조건과 보장

- 사용 전 조건: Python 3.12 가상환경과 지정 PDF 도구, 읽을 원문 파일이 준비되어야 한다.
- 정상 완료 시 보장: 닫힌 값·바이트만 반환한다. 부분 추출 실패는 정상 자료와 Issue를 함께 보존한다.
- 실패 시 보장: 문서 전체 실패는 SourceError이고 원본을 변경하지 않는다. 지적 ID 충돌의 다른 내용은 ValueError다.
- 호출자 책임: 반환값을 구조 구성 또는 저장에 전달한다. 열린 핸들의 정리 책임은 전달받지 않는다.

## 호출 정의

```python
def read_source(source_path: Path) -> SourceDocument:
    ...
```

암묵적인 수신 객체는 없다. 모든 인자는 선언 순서의 위치 또는 이름으로 전달하며 기본값·가변 인자는 없다. None 허용 인자도 반드시 제공한다.

## 매개변수

### 필수 매개변수

- `source_path`
  - 타입: `Path`.
  - 전달 방식: 위치 또는 이름. 선언 순서대로 제공하는 필수 인자다.
  - 의미·제약: 읽을 수 있는 일반 PDF 파일의 절대경로. 참조 자료형의 필드·관계 제약을 함께 적용한다.

## 반환값

- 정확한 타입: `SourceDocument`.
- 닫힌 값·바이트만 반환한다. 부분 추출 실패는 정상 자료와 Issue를 함께 보존한다.
- 문서 전체 실패는 SourceError이고 원본을 변경하지 않는다. 지적 ID 충돌의 다른 내용은 ValueError다.

## 상태·외부 변화

입력은 불변이다. 원본 파일은 한 번 읽고 PDF·페이지·메모리 스트림은 호출 중 생성해 반환·예외 전에 닫는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| `spec_parser.types.Issue`: [../../../01-types/04-issue/design.md](../../../01-types/04-issue/design.md) | 확인이 필요한 항목 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.Char`: [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | PDF에서 직접 추출한 문자 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.ImageBox`: [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md) | 픽셀을 담지 않는 이미지 위치 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.HeadingHint`: [../../../01-types/09-headinghint/design.md](../../../01-types/09-headinghint/design.md) | 북마크의 섹션 단서 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.Page`: [../../../01-types/10-page/design.md](../../../01-types/10-page/design.md) | 한 페이지의 추출 결과 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.SourceDocument`: [../../../01-types/11-sourcedocument/design.md](../../../01-types/11-sourcedocument/design.md) | PDF 한 개의 닫힌 값 결과 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `SourceError`: [../01-sourceerror/design.md](../01-sourceerror/design.md) | code·details로 전달하는 SourceError 예외 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.Box`: [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | 가시 페이지 위치의 네 좌표 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `types.py`: [../../../01-types/design.md](../../../01-types/design.md) | 공통 자료형·예외 선언 및 직렬화 계산 계약 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.Edge`: [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | 선·도형의 선 조각 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.TableCandidate`: [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md) | 해석 전의 표·셀 후보 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |

구현 착수를 위해 사용 대상 전체의 구현 완료를 기다리지 않는다. 계약·선언으로 독립 구현하고 실제 연결 검증 시 필요한 구현만 준비한다. 문서 번호는 착수·호출 순서가 아니다.

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../03-is_table_object/design.md](../03-is_table_object/design.md) | 표 탐지용 객체 선택 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../03-is_table_object/design.md](../03-is_table_object/design.md) | 실제 호출 결과 대조 | 해당 구현 완료·검증 통과 | 실제 연결 검증 전 |
| [../04-page_transform/design.md](../04-page_transform/design.md) | 가시 영역의 폭과 높이 및 내용 변환 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../04-page_transform/design.md](../04-page_transform/design.md) | 가시 영역의 폭과 높이 및 내용 변환 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

- 1~4단계: 문서당 한 번 실행한다.
- 5~11단계: 물리 페이지 `1..n` 순서로 반복한다.
- 12단계: 모든 페이지 처리가 끝나면 한 번 실행한다.
- 아래 각 단계의 번호는 실행 순서다.

### 1. 입력 파일 읽기

1. `source_path`가 `Path` 타입이고 절대경로인지 검사한다.
   - 위반: `SourceError("INVALID_INPUT", {})`.
2. `source_path.is_file()`로 일반 파일인지 확인한다.
   - 일반 파일이 아님: `INVALID_INPUT`.
   - 파일 접근 예외: `SOURCE_OPEN`.
3. `source_path.read_bytes()`를 한 번 호출해 `source_bytes`에 저장한다.
   - 읽기 예외: `SOURCE_OPEN`.
4. `hashlib.sha256(source_bytes).hexdigest()`를 계산해 `sha256`에 저장한다.

### 2. PDF 열기

1. `pypdf.PdfReader(BytesIO(source_bytes), strict=False)`로 연다.
2. 암호화 문서이면 `reader.decrypt("")`로 빈 암호를 시도한다.
3. 페이지 목록을 읽고 페이지 수를 `n`으로 고정한다.

다음 경우에는 `SOURCE_FORMAT`으로 종료한다.

- PDF를 열 수 없음.
- 빈 암호로 해제할 수 없음.
- 페이지 목록에 접근할 수 없음.
- 페이지 수가 `0`.

### 3. 메타데이터 읽기

1. `metadata`를 빈 사전으로 시작한다.
2. `reader.metadata`가 있으면 키의 사전식 순서로 읽는다. 없으면 빈 사전을 유지한다.
3. 각 값에 `get_object()`가 있으면 호출해 간접 참조를 해제하고 다음 방식으로 변환한다.
   - null 값: `None`.
   - 단일 값: `str(value)`.
   - 배열·사전: `write_to_stream`으로 쓴 PDF 문법 바이트를 Latin-1 문자열로 변환.
4. `metadata[str(key)]`에 변환한 값을 담는다.

- 객체의 메모리 주소가 들어갈 수 있는 `repr`는 사용하지 않는다.
- 읽기·변환 실패는 `SOURCE_FORMAT`이다.

### 4. 북마크 읽기

1. `outline`과 확인 항목 수집용 목록을 비운 상태로 시작한다.
2. `reader.outline`을 깊이 우선의 원래 순서로 방문한다.
3. 각 북마크의 `order`를 `0`부터 부여한다.
4. `reader.get_destination_page_number(북마크)`를 호출한다.
   - 목적지가 있음: 반환 인덱스에 `1`을 더해 `page`로 저장.
   - 목적지가 없음: `page=None`으로 저장하고 `OUTLINE_TARGET` 기록.
5. 라이브러리의 제목 값을 일반 `str`로 변환한 뒤 아래 정규식을 적용한다. 문자열 내용은 보존하며 라이브러리 문자열 객체를 반환 자료나 지적에 남기지 않는다.
   - 일치: 첫 그룹을 `number`, 둘째 그룹을 `title`로 사용.
   - 불일치: `number=None`, `title=원래 제목`.
6. 각 항목을 `HeadingHint`로 만들어 순서대로 모은다.

```text
^(?:(?:Annex|Appendix)\s+)?((?:[A-Z]|\d+)(?:\.\d+)*)[.)]?\s+(.+)$
```

- 부록의 문자 번호도 위 식으로 보존한다.
- 북마크 읽기 전체가 실패하면 부분 북마크 결과와 그 확인 항목을 버린다.
- 이때 `outline=()`과 `OUTLINE_READ`를 남기고 페이지 처리는 계속한다.

### 5. 페이지 사본 만들기와 회전 반영

1. 현재 페이지의 `width=height=0`으로 시작한다.
2. 회전 값이 유한한 90도 배수인지 확인한다. 위반하면 11단계의 페이지 실패 처리로 이동한다.
3. `copy.copy(원문 페이지)`로 얕은 사본을 만들고 `/Annots`를 제외한다.
   - 주석의 페이지 링크를 따라 다른 페이지까지 재귀 복제되는 것을 막는다.
   - 원문 페이지와 `source_bytes`의 주석은 유지한다.
4. 새 `PdfWriter`를 만들고 `page = writer.add_page(사본)`으로 반환된 Writer 소유 페이지를 받는다.
5. 내용과 박스에 적용할 변환은 다음 단계에서 함께 구한다.

### 6. 가시 영역과 크기 계산

1. Writer가 반환한 페이지에서 변환 전 MediaBox와 CropBox를 읽는다.
2. 같은 페이지의 UserUnit을 읽고, 없으면 1을 사용한다.
3. [../04-page_transform/design.md](../04-page_transform/design.md)에 두 박스, 단위와 회전 각도를 전달한다.
4. 반환한 폭과 높이를 W, H로 정한다.
5. 유효한 결과를 받으면 `width=W`, `height=H`로 저장한다.

- 배율·폭·높이가 유한한 양수가 아니면 11단계로 이동한다.
- 이 단계의 `H`는 페이지 높이 변수이며, 공통 계약의 해시 계산식 `H(x)`와 구분한다.

### 7. 추출용 좌표 통일

1. 페이지 내용에 6단계의 변환을 한 번 적용한다.
   - 원문 추출용 사본은 회전 값이 0이고 원점과 배율이 같아도 동일한 명령 직렬화를 거쳐 추출 좌표의 기존 정밀도를 유지한다.
2. 페이지 속성을 설정한다.
   - `MediaBox=CropBox=(0,0,W,H)`.
   - `Rotate=0`.
   - `UserUnit=1`.
3. 한 페이지를 `PdfWriter`로 메모리 바이트에 쓴다.

이 바이트는 추출용 사본이다. 반환할 `source_bytes`는 처음 읽은 그대로 유지한다.

### 8. 문자 추출

1. `pdfplumber.open(BytesIO(정규화 페이지))`로 열고 `pages[0]`을 얻는다.
2. `page.chars`의 원래 배열 순서로 각 항목을 읽는다. 인덱스 `i`는 `0`부터 시작한다.
3. 필드를 다음과 같이 가져온다.
   - `id`: `f"p{number}:c{i}"`.
   - `text`: `char["text"]`.
   - `bbox`: `(char["x0"], char["top"], char["x1"], char["bottom"])`.
   - `font`: `char["fontname"]`.
   - `matrix`: `tuple(float(v) for v in char["matrix"])`; 원소는 정확히 6개다.
   - `rotation`과 `size`: 아래 문자 방향 계산 계약을 적용한다.
4. 문자 값과 좌표를 검사한다.
   - `text`·`font`가 문자열이 아니거나 `size`가 유한하지 않음: 페이지 실패.
   - 좌표가 유한하지 않거나 `left>right` 또는 `top>bottom`: 페이지 실패.
   - `left=right` 또는 `top=bottom`: `ZERO_AREA_CHAR`에 원문 값을 보존하고 다음 문자로 이동.
5. 나머지 `bbox`와 가시 영역 `[0,W]×[0,H]`의 교집합을 구한다.
   - 교집합의 넓이가 양수: 잘린 좌표로 `Char`를 만들고 목록에 추가.
   - 교집합이 없거나 넓이가 0: 문자 목록에서 제외.
   - `Char`로 남긴 영역이 원래와 다름: `CHAR_CLIPPED`와 원래 좌표 기록.

- 항목을 제외해도 뒤 문자의 원래 인덱스는 바꾸지 않는다.
- 원문 문자열을 정규화하거나 중복 제거하지 않는다.
- 페이지 실패는 11단계로 이동한다.

### 9. 선과 이미지 위치 추출

1. `page.edges`를 원래 순서로 읽는다.
   - 두 끝점: `(x0,top)`과 `(x1,bottom)`.
   - 두 끝점의 좌표는 모두 유한해야 한다.
   - 각 축의 `min`·`max`로 `bbox`를 만든다. 미세하게 역전된 끝점도 포괄한다.
   - `orientation`이 `"h"` 또는 `"v"`이면 유지하고, 그 밖에는 `"other"`로 기록한다.
   - 가시 영역으로 자른 뒤 두 축 길이가 모두 0인 선이나 가시 영역 밖의 선은 제외한다.
   - 한 축의 길이만 0인 수평·수직 선은 유지한다.
2. `page.images`를 원래 배열 순서로 읽는다.
   - 원래 인덱스 `i`로 `id=f"p{number}:i{i}"`를 만든다.
   - `(x0,top,x1,bottom)`으로 `bbox`를 읽고 가시 영역으로 자른다.
   - 가시 영역 밖이거나 넓이가 0인 이미지는 제외한다.
   - 나머지를 `ImageBox`로 만든다.

선·이미지를 읽거나 좌표를 처리하는 중 예외가 발생하면 11단계로 이동한다.

### 10. 표 후보 추출

1. `table_page = page.filter(is_table_object)`로 표 탐지용 뷰를 만든 뒤 `table_page.find_tables`를 아래 설정으로 한 번 호출한다. 문자 추출·원문 edge/image 수집에는 원래 page를 사용한다. 배경 채움 사각형이 셀을 잘게 나누지 않게 하며 실제 테두리는 유지한다.
2. 각 표 후보의 `Table.bbox`와 `cells` 좌표만 읽는다.
3. 각 좌표와 가시 영역의 교집합을 구한다.
   - 전체 후보 영역이 없거나 넓이가 0: 후보 제외.
   - 셀 영역이 없거나 넓이가 0: 해당 셀 자리에 `None` 유지.
   - 나머지: 가시 영역으로 자른 좌표 유지.
4. 후보들을 `(top,left,bottom,right)`순으로 정렬한다.

```python
{
    "vertical_strategy": "lines",
    "horizontal_strategy": "lines",
    "snap_tolerance": 3,
    "join_tolerance": 3,
    "edge_min_length": 3,
    "min_words_vertical": 3,
    "min_words_horizontal": 1,
    "intersection_tolerance": 3,
    "text_tolerance": 3,
}
```

이 단계만 실패한 경우:

- `tables=()`으로 둔다.
- `TABLE_CANDIDATE_FAILED`를 기록한다.
- 앞서 얻은 문자·선·이미지는 유지한다.
- `Page.failed`는 `False`로 둔다.

### 11. 페이지 결과 확정

- 5~9단계에서 페이지 실패가 발생한 경우:
  - 해당 페이지의 부분 `chars`·`edges`·`images`·`tables`를 버리고 모두 `()`으로 둔다.
  - `failed=True`와 `SOURCE_PAGE`를 기록한다.
  - 크기를 얻었으면 유지하고, 얻지 못했으면 `width=height=0`으로 둔다.
  - 앞서 기록한 문자 관련 `Issue`는 유지한다.
- 페이지 전체 실패가 아닌 경우:
  - 수집한 배열을 튜플로 바꾼다.
  - `failed=False`로 둔다.
- 위 값으로 `Page`를 만들어 페이지 결과 목록에 추가한다.
- 다음 페이지가 있으면 5단계부터 반복한다. 없으면 12단계로 이동한다.

### 12. 문서 결과 반환

1. 확인 항목을 `id` 오름차순으로 정렬하고 같은 ID·같은 내용만 중복 제거한다.
   - 같은 ID의 다른 내용은 공통 계약 위반이다. `ValueError`로 종료한다.
2. 아래 값으로 `SourceDocument`를 만든다.
   - `source_bytes`·`sha256`: 1단계 결과.
   - `pages`: 11단계까지 모은 페이지 번호순 튜플.
   - `outline`: 4단계에서 얻은 북마크 순서의 튜플.
   - `metadata`: 3단계 결과.
   - `issues`: 중복 제거·정렬한 튜플.
3. PDF 객체와 메모리 스트림을 닫고 결과를 반환한다.

### 확인 항목 생성

- 종류: 공통 자료형 클래스. 예외가 아니다.
- 전체 필드·타입: [../../../01-types/04-issue/design.md](../../../01-types/04-issue/design.md#필드).
- 용도: 일부 추출에 문제가 있어도 읽은 자료를 반환하면서 확인할 위치와 근거를 남긴다.
- 이 함수에서 만드는 값:
  - `id = H({"code": code, "targets": targets, "evidence": evidence})`.
  - `message = "원문 확인이 필요합니다. (" + code + ")"`.
  - `code`·`targets`·`evidence`: 아래 표를 따른다.

Issue의 targets는 문제 위치, evidence는 확인에 필요한 원문 값이다. 이 함수에서 만드는 항목은 다음과 같다.

| code | targets | evidence |
| --- | --- | --- |
| OUTLINE_TARGET | ({id:sha256},) | {title,order}: 목적지를 찾지 못한 북마크 |
| OUTLINE_READ | ({id:sha256},) | {reason:예외 클래스 이름} |
| SOURCE_PAGE | ({page,bbox:null},) | {reason:예외 클래스 이름} |
| TABLE_CANDIDATE_FAILED | ({page,bbox:null},) | {reason:예외 클래스 이름} |
| CHAR_CLIPPED | ({page,bbox:잘린 뒤의 유효 영역},) | {original_bbox}: 자르기 전의 좌표 |
| ZERO_AREA_CHAR | ({page,bbox:null},) | {char_id,text,original_bbox,font,size}: 크기가 0인 문자의 원문 값 |

- `ZERO_AREA_CHAR.char_id`: 원래 문자 배열의 인덱스로 만든다.
- 크기가 0인 문자: `chars`에 넣지 않고 `Issue.evidence`에 원문 값을 보존한다.
- `bbox=null`: 확인할 페이지는 있지만 유효한 사각형 위치는 지정하지 않았다는 뜻이다.

### 공통 오류 처리·자원 정리

#### 함수가 관리하는 자원

- `source_bytes`와 추출 목록: 함수 호출 안에서만 관리한다.
- `BytesIO`·`pdfplumber`·`PdfWriter`·`pypdf` reader: `with` 또는 `finally`로 정리한다.
- 정리 시점: 정상 반환과 예외 종료 모두.
- 반환 대상: 자료형 객체와 값. 열린 PDF 객체나 파일 핸들은 반환하지 않는다.

#### 실패 후 계속할 범위

- 인자·파일 접근·문서 전체 실패: `SourceError`로 호출 종료.
- 북마크 실패: 확인 항목을 남기고 페이지 추출 계속.
- 페이지 실패: 실패한 `Page`도 `pages`에 남기고 다음 페이지 처리.
- 표 후보 탐지만 실패: 같은 페이지의 문자·선·이미지 보존.
- 모든 페이지가 추출 실패: 문서를 열고 페이지 목록·메타데이터를 읽었다면 실패 페이지들과 확인 항목 반환.
- 같은 페이지를 자동 재시도하지 않는다.

### 변환 객체의 일관성

5절의 `page`를 6절의 박스·배율 읽기, 7절의 내용 변환·박스 설정·Rotate/UserUnit 설정, Writer 직렬화까지 동일하게 사용한다. 입력 사본은 add_page 뒤 다시 변환하지 않는다. PDF 원문 객체와 source_bytes는 불변이다. 페이지 형상 조건 위반으로 11절에 직접 이동할 때 reason은 `InvalidPageGeometry`로 고정하고, 실제 도구 예외는 기존 예외 클래스 이름을 사용한다.

### 문자 방향 계산

8절에서 클리핑하기 전의 문자 bbox와 matrix=(a,b,c,d,e,f)를 사용한다. 행렬·원시 size가 비유한수면 페이지 실패다. r=hypot(a,b), s=hypot(c,d)가 양수이고 a*d-b*c>0이며 abs(a*c+b*d)/(r*s)≤sin(radians(0.1))일 때 theta=degrees(atan2(b,a)) mod 360을 계산한다. {0,90,180,270} 중 원형 각도 차이가 최소인 값과의 차이가 0.1도 이하이면 그 정수 rotation을 사용하고, 그 밖에는 None이다. 미러링·퇴화·큰 기울임을 임의로 직각에 맞추지 않는다.

rotation=90/270이면 size는 클리핑 전 bbox의 폭, 0/180이면 높이다. None이면 도구의 원래 size를 보존한다. size는 유한 양수여야 한다. width/height는 원래 bbox에서 계산하고 Clip 이후 감소한 폭을 글꼴 크기로 쓰지 않는다. 문자 방향의 불확실성은 아래 지적으로 보존하고 문자 자체는 버리지 않는다.

| 코드 | 발생 단위·targets | evidence의 정확한 키와 값 | 고정 message |
| --- | --- | --- | --- |
| TEXT_ORIENTATION | rotation=None 문자마다 하나; {page,bbox:보존 Char.bbox} | {stage:"source",char_id:Char.id,matrix:6개 실수 배열,fragments:[{page,bbox,char_ids:[Char.id],raw_text:Char.text,role:"evidence",rotation:null}]} | 문자 방향을 직각 읽기 방향으로 확정할 수 없습니다. |

Issue 공통 계약의 대상 정렬·ID 계산을 적용한다. 클리핑되어 실제 Char로 남긴 문자에만 이 지적을 만든다. 페이지 실패로 해당 Char들이 폐기되면 이 단계의 지적도 폐기하고 기존 SOURCE_PAGE 지적만 남긴다.

문자 bbox의 0면적 판정·ZERO_AREA_CHAR 처리는 방향에 따른 size 양수 검사보다 먼저 한다. 0면적 문자는 기존 지적으로 넘기고 해당 문자 때문에 페이지 전체를 실패시키지 않는다. 실제 Char로 생성할 문자에만 회전 제거 size의 양수 조건을 적용한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| read_source-01 8단계 문자 추출 | 100×200 페이지, 문자 A의 bbox=(10,20,15,30) | number=1, Char.id="p1:c0", text="A", 좌표 동일 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| read_source-02 8단계 0 높이 | 첫 문자 A의 bbox=(10,20,15,20), 다음 문자 B는 정상 | chars에는 p1:c1인 B만 있음. ZERO_AREA_CHAR에 A의 char_id=p1:c0·text·original_bbox·font·size 보존, targets의 bbox=null, failed=false | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| read_source-03 8단계 0 폭 | 문자 bbox의 폭 0 또는 폭·높이 모두 0 | ZERO_AREA_CHAR로 보존, 크기나 위치를 임의 보정하지 않음 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| read_source-04 6~7단계 좌표 | CropBox=(10,20,110,220), 회전 0, u=2 | width=200,height=400; PDF 점 (15,210)은 가시 좌표 (10,20) | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| read_source-05 5~7단계 회전 | 90도 회전 페이지 | 정규화 PDF 렌더링의 폭·높이와 Page 크기 일치, 문자 박스를 겹쳐 확인 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| read_source-rotate-bound | 회전 값이 음수인 쪽 및 90·180·270도인 쪽의 양 끝에 놓인 문자와 선 | 각도에 맞게 회전하며 표시 크기가 원문 교집합 길이와 단위에 일치한다. | 모든 방향의 꼭짓점과 문자 위치를 원문과 대조하고 같은 크기의 영역 전체를 요청한다. |
| read_source-06 11단계 실패 복구 | 2쪽 중 둘째 문자 추출 예외 | pages 길이 2, 첫 자료 유지, 둘째 failed=true·배열 빈 값·SOURCE_PAGE | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| read_source-07 4단계 북마크 | 북마크 "3.2.4 Read command"의 라이브러리 페이지 인덱스가 32 | number="3.2.4",title="Read command",page=33; OCR 호출 없음 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| read_source-08 3단계 메타데이터 | 메타데이터의 배열·사전에 간접 참조가 있음 | 재실행해도 같은 문자열, Python 객체 메모리 주소 없음 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| read_source-09 9단계 방향 | 선의 orientation이 None | Edge.orientation="other", bbox 보존 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| read_source-10 5단계 사본 | 페이지 링크가 긴 사슬로 연결된 PDF | 추출용 복제에서 링크를 따라 다른 페이지를 복제하지 않음. 전체 페이지의 본문 추출, 원문 주석 유지 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| read_source-11 9단계 min·max | 수평 선의 top=529.6000000000001, bottom=529.6 | 두 값을 min·max로 포괄한 bbox, orientation="h", 페이지 실패 없음 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| read_source-12 2단계 PDF 실패 | 0쪽 PDF·암호 해제 실패·비PDF | SOURCE_FORMAT, SourceDocument 없음 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |

정규화 전후 페이지의 렌더링을 대조하고, 추출한 문자 박스를 겹쳐 위치가 일치하는지 확인한다. 원본 파일의 SHA-256도 전후에 비교해 파일이 변경되지 않았음을 확인한다.

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| rotation-owner-01 Writer 소유 객체 | 100×200 페이지에 0/90/180/270도 회전, CropBox 오프셋, UserUnit=2 | 회전된 반환 페이지의 크기·좌표와 저장 PDF 렌더링 일치; 원본 페이지 불변 | 고정 자료·실패 주입으로 값·순서·입력 불변을 대조한다. |
| read_source-rotation-text | Rotate=0 페이지에 가로 본문과 반시계 90도 표 제목 혼재 | 페이지 크기 유지; 문자별 matrix·rotation·회전 제거 size 보존; 같은 source hash | 고정 자료·실패 주입으로 값·순서·입력 불변을 대조한다. |
| read_source-table-background | Opal 물리 24쪽 배경 채움 사각형이 겹친 Table 13·14 | 문자·렌더링은 보존; 후보 첫 행 열 수 각각 7·4; 배경에 의한 22열 과분할 없음 | 고정 자료·실패 주입으로 값·순서·입력 불변을 대조한다. |
