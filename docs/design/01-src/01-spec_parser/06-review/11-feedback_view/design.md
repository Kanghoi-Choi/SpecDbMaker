# feedback_view.html 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 소스 파일
- 이름: `spec_parser.review`의 패키지 자료 `feedback_view.html`
- 구현 위치: [../../../../../../src/spec_parser/review/feedback_view.html](../../../../../../src/spec_parser/review/feedback_view.html)
- 역할: 한국어 보고서에서 파일 문제·원문 위치·발행 해석·현재 근거·의견을 함께 읽고 탐색하도록 한다.
- 직접 구현하는 범위: HTML 구조와 반응형 CSS, 고정 표시 문구, 탐색 상태, 최초 실행과 이벤트 연결
- 하위가 담당하는 범위: 집계·출처·의견 표시, 검색·조건 선택과 쪽 이동·관련 항목 이동

## 범위·전제·실행 환경

Python 3.12가 만든 한 파일을 로컬의 JavaScript 사용 가능 브라우저에서 연다. ES2022와 HTML의 `details`, CSS Grid를 사용한다. 외부 라이브러리나 서버는 사용하지 않는다. 프로그램의 판정·집계는 Python이 완료한다. 브라우저는 제공된 값을 표시하고 탐색 범위만 바꾼다.

## 참조 계약

- [../10-feedback_html/design.md](../10-feedback_html/design.md)의 ‘표시 데이터’와 ‘문서 조립’에 지정한 JSON과 세 표식만 사용한다.
- [../09-feedback_report/design.md](../09-feedback_report/design.md)의 의견 종류와 관계 키·수치를 표시한다. [../08-feedback/design.md](../08-feedback/design.md)의 파일 제외·현재 사유를 구분한다.
- [../08-feedback/01-publisheditem/design.md](../08-feedback/01-publisheditem/design.md)의 범위별 참조·문구·좌표·비교 위치를 사용한다.

## 사용 조건과 보장

- 사용 전 조건: 지정된 생성 함수가 틀을 완성하고 올바른 자료 블록을 제공한 문서를 연다. 작성용 원본 틀은 직접 사용하는 문서가 아니다.
- 정상 완료 시 보장: 원래 수치와 파일 출처, 해당 조건에 맞는 항목을 표시한다. 같은 칸의 여러 의견은 나란히 유지한다.
- 실패 시 보장: 초기 실행 오류는 정적 안내를 남긴다. 파일·저장본에 쓰거나 기존 화면 또는 외부 서비스로 전송하는 경로가 없다.
- 사용자 책임: 검토자는 원래 의견과 판정 사유를 확인한다. 보고서에는 답변·메모가 포함되므로 보관과 공유 범위를 직접 관리한다.

## 공개 인터페이스

| 공개 이름 | 종류·역할 | 정의 위치·계약 | 공개 방식 |
| --- | --- | --- | --- |
| 검수 답변 대조 보고서 | 요약, 입력 파일, 대상별 탐색, 원문·의견·현재 근거 열람 | 아래 문서 구조와 하위 동작 | 로컬 HTML 문서 |

외부에서 호출할 스크립트 API를 제공하지 않는다. 화면 코드는 일반 스크립트 하나이며 import와 동적 코드 실행을 사용하지 않는다.

## 상수·파일 수준 상태

문서 아래의 스크립트에서 엄격 모드로 실행한다. 모든 상태는 현재 문서의 수명에만 속한다.

| 이름 | 타입·값 | 의미와 유지 조건 |
| --- | --- | --- |
| `data` | JSON 객체 | 고정된 자료 블록에서 한 번 읽고 수정하지 않는다. |
| `size` | 정수 20 | 한 화면의 최대 항목 수다. |
| `labels` | 문자열 사전 | 아래 표시 이름과 사유표다. 알 수 없는 사유는 원래 코드를 보여 준다. |
| `controls` | DOM 요소 사전 | 아래 탐색 요소를 ID로 찾아 연결한다. |
| `links` | 번호 배열의 배열 | 대상마다 관계 배열을 가리키는 0 기반 인덱스를 담는다. 최초 구성 후 유지한다. |
| `visible` | 1 기반 대상 번호 배열 | 최초 빈 배열이며 탐색 조건을 적용할 때 전체를 교체한다. |
| `page` | 정수, 초기 1 | 선택한 결과의 쪽 번호다. 결과가 없어도 내부 값은 1이다. |
| `relation` | 정수, 초기 -1 | -1이면 전체 범위, 그 밖에는 선택한 관계의 0 기반 인덱스다. |
| `timer` | 숫자, 초기 0 | 검색 지연 실행을 취소하는 데 쓴다. |

화면 구분은 판본 지적·미판독 칸·원문 질문, 상태는 현재 일치·재확인·기처리·대조 차단으로 표시한다. 표시는 중복·의견 충돌·메모 차이·보류·추가 대조·메모만·직접 답변·수정 검토다. 같은 해석과 구체적인 다른 해석은 발행 선택 문구도 함께 표시한다. 자동 해소 후 새 의견은 현재 상태에 자동 해소라고 표시하고 재확인 안내와 함께 보여 준다.

## 초기화·진입점

문서 끝에서 자료를 읽고 하위 06을 한 번 호출한다. 검색 입력과 선택 변경, 클릭을 고정된 이벤트 처리기에 연결한다. 새로 열 때 브라우저 개인 저장소에서 이전 탐색 상태나 의견을 읽지 않는다.

## 상태·외부 변화

검색·펼치기·쪽 이동·관련 항목 탐색은 DOM과 메모리 상태만 바꾼다. 탐색 중 파일·클립보드·저장소·네트워크 접근이 없고 다운로드·게시·승인 기능도 없다. 경로·질문·의견·지적 ID로 실행 문자열·태그·스타일·외부 URL을 만들지 않는다. 표시는 `textContent`와 DOM 요소 추가만 사용한다.

## 외부 형식

### 문서 구조

1. UTF-8 HTML 한 문서에 한국어 언어 표시, 기기 폭과 보고서 제목을 설정한다. 내용 보안 정책에서 기본 로딩·폼 전송·기준 URL은 차단하고 고정된 스크립트와 서식만 각각의 SHA-256으로 허용한다. `@@STYLE@@`, `@@SCRIPT@@`가 해당 지문의 자리다.
2. 제목과 읽기 전용 안내, `metrics`의 전체 수치, `totals`의 단위별 합, `notes`의 추가 안내, `files` 펼침 영역의 `fileList`를 둔다. 제외한 파일과 원인을 출처에서 바로 찾을 수 있다.
3. `filters` 영역은 `search, scope, edition, status, flag, file`을 조합한다. 빈 선택은 해당 조건을 제한하지 않는다. `reset`으로 모두 해제하고 `related`에서 현재 관계의 종류와 해제를 안내한다.
4. `result`는 현재 선택 수와 표시 구간, `list`는 항목별 펼침 내용이다. `page`와 이전·다음 버튼은 한 번에 최대 20개를 표시한다. 현재 쪽을 바꾸면 탐색 영역으로 이동한다.
5. `data`의 실행되지 않는 JSON 블록 안에 `@@DATA@@` 한 곳을 둔다. 그 뒤에 속성 없는 고정 스크립트 블록 하나가 온다. 스크립트를 사용할 수 없으면 안내를 보여 준다.

### 보기와 탐색

- 항목은 보고서 순서를 유지한다. 판본·원문 쪽·질문·상태·검토 표시를 제목에서 확인한다. 펼치면 발행 당시 해석과 설명, 현재 판정·사유, 의견별 선택·답변·메모·출처, 원문 위치와 양쪽 근거의 전체 값을 읽을 수 있다.
- 지적의 실제 대상과 별도 질문을 한 의견으로 결합하지 않는다. 공통 지적이나 객체가 있으면 그 구성원만 모아 보도록 이동할 수 있다. 출처로 이동하면 원래의 파일 순번·이름·지문·행 수를 확인할 수 있다.
- 직접 입력한 값은 화면 크기에 맞게 줄바꿈하고 공백을 유지한다. 좁은 화면에서 긴 ID와 URL·표 내용이 페이지 폭을 밀어내지 않는다. 제목과 입력은 한국어로 제공하고, 색상과 함께 문구를 표시한다. 키보드 포커스를 드러내며 결과 수를 보조기기에 알린다.
- 검색은 입력 양끝의 공백을 제거하고 대소문자를 구별하지 않는다. 원문, 판단 사유, 위치, 선택·서술·메모, 포함된 출처를 찾는다. 화면의 검색 변환이 의견 비교와 집계에 영향을 주지 않는다.

### 사유 표기

[../08-feedback/design.md](../08-feedback/design.md)의 파일 제외 코드 14개와 현재 사유 각각에 해당 원인과 함께 코드를 보인다. 알 수 없는 저장·검수 오류는 원래 코드를 유지한다. 확인하지 못한 행 수는 미확인으로 표시한다. 미제출 항목은 수치에 포함하지 않고, 정상 빈 파일은 0행으로 표시한다.

## 하위 설계

아래 함수들은 모두 표시 틀의 고정 스크립트 최상위에 선언한다. 외부 스크립트를 가져오지 않는다.

| 번호·이름 | 종류 | 담당 범위 | 설계서 | 구현 위치 |
| --- | --- | --- | --- | --- |
| 01 `element` | 함수 | DOM 요소 생성과 일반 텍스트 삽입 | [01-element/design.md](01-element/design.md) | `feedback_view.html` |
| 02 `action` | 함수 | 식별값이 있는 버튼 생성 | [02-action/design.md](02-action/design.md) | `feedback_view.html` |
| 03 `tag` | 함수 | 상태와 수치를 구분하는 문구 생성 | [03-tag/design.md](03-tag/design.md) | `feedback_view.html` |
| 04 `fold` | 함수 | 제목과 내용을 가진 펼침 영역 생성 | [04-fold/design.md](04-fold/design.md) | `feedback_view.html` |
| 05 `fileCard` | 함수 | 한 파일의 대조 상태와 출처 표시 | [05-filecard/design.md](05-filecard/design.md) | `feedback_view.html` |
| 06 `start` | 함수 | 전체 개수·출처와 탐색 조건 준비 | [06-start/design.md](06-start/design.md) | `feedback_view.html` |
| 07 `pages` | 함수 | 항목의 원문 쪽과 미판독 좌표 안내 | [07-pages/design.md](07-pages/design.md) | `feedback_view.html` |
| 08 `matches` | 함수 | 탐색 조건과 원문 검색 일치 확인 | [08-matches/design.md](08-matches/design.md) | `feedback_view.html` |
| 09 `selectRows` | 함수 | 검색·필터에 맞는 항목 번호 결정 | [09-selectrows/design.md](09-selectrows/design.md) | `feedback_view.html` |
| 10 `opinionCard` | 함수 | 의견 원문과 모든 출처 표시 | [10-opinioncard/design.md](10-opinioncard/design.md) | `feedback_view.html` |
| 11 `evidence` | 함수 | 발행 당시 값·현재 확인 결과와 근거 비교 | [11-evidence/design.md](11-evidence/design.md) | `feedback_view.html` |
| 12 `places` | 함수 | 발행 화면별 원문 위치와 대조 위치 구분 | [12-places/design.md](12-places/design.md) | `feedback_view.html` |
| 13 `targetCard` | 함수 | 항목 하나의 원문·판정·의견·관련 대상 조합 | [13-targetcard/design.md](13-targetcard/design.md) | `feedback_view.html` |
| 14 `showPage` | 함수 | 선택 결과의 일부를 순서대로 표시 | [14-showpage/design.md](14-showpage/design.md) | `feedback_view.html` |
| 15 `resetFilters` | 함수 | 기존 조건과 관계 선택 해제 | [15-resetfilters/design.md](15-resetfilters/design.md) | `feedback_view.html` |
| 16 `onClick` | 함수 | 분류·이동·관계·출처 등 버튼 동작 연결 | [16-onclick/design.md](16-onclick/design.md) | `feedback_view.html` |
| 17 `onChange` | 함수 | 드롭다운과 쪽 번호 변경 처리 | [17-onchange/design.md](17-onchange/design.md) | `feedback_view.html` |
| 18 `onSearch` | 함수 | 검색 입력 연속 변경의 처리 시점 조절 | [18-onsearch/design.md](18-onsearch/design.md) | `feedback_view.html` |
| 19 `filtersForFiles` | 함수 | 판본과 입력 파일 선택지·출처 정리 | [19-filtersforfiles/design.md](19-filtersforfiles/design.md) | `feedback_view.html` |
| 20 `locationLine` | 함수 | 쪽·경계·근거 문구 한 곳 표시 | [20-locationline/design.md](20-locationline/design.md) | `feedback_view.html` |
| 21 `navigate` | 함수 | 같은 근거의 의견이나 출처로 이동 | [21-navigate/design.md](21-navigate/design.md) | `feedback_view.html` |
| 22 `statusText` | 함수 | 현재 근거와 차이 사유의 한글 안내 | [22-statustext/design.md](22-statustext/design.md) | `feedback_view.html` |

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../10-feedback_html/design.md](../10-feedback_html/design.md) | 자료 블록과 세 표식 위치 | 표시 데이터·치환 계약만 확정, 실제 파일을 열 때 생성 구현 준비 | 표시 코드 작성 전, 연결 검증 전 |
| 하위 01~22 | 표시 요소 구성, 탐색 상태 변경과 화면 갱신 | 호출 계약 확정, 연결 시 해당 동작 구현 검증 | 호출부 작성 전, 화면 전체 검증 전 |

## 상세 동작

1. 문서의 고정 제목·필터·초기 안내를 표시한다. 자료 블록을 `JSON.parse`로 해석하고 위 상태를 초기화한다. 실패하면 이후 표시 코드가 실행되지 않고 초기 안내가 남는다.
2. 하위 06에서 요약·입력과 관계·선택 목록을 준비하고 첫 결과를 표시한다. 성공하면 초기 안내를 숨긴다.
3. 문서 클릭을 하위 16에, 선택 변경을 17에, 검색 입력을 18에 연결한다. 현재 문서를 닫으면 상태와 이벤트가 함께 해제된다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| FV-1 표시 | 충돌·중복·보류와 기처리·제외·빈 파일 | 전체, 조회 결과와 파일별 수가 원본에 대응한다. | 합성 자료의 독립 정답표와 화면 문구를 비교한다. |
| FV-2 탐색 | 두 판의 같은 ID, 같은 칸의 두 출처와 동일 객체 관계, 21개 이상 대상 | 복합 조건, 관계 이동, 쪽 이동과 초기화가 일관된다. | 키보드와 포인터로 순서대로 조작한다. |
| FV-3 격리 | 태그·따옴표·제어 문자·긴 영문·한글 메모 | 문자로만 표시한다. 외부 요청과 브라우저 오류가 없다. | 개인 자료 없는 격리 환경에서 요청과 DOM을 관찰한다. |
| FV-4 크기 | 넓은 창과 390·320픽셀 폭, 다수의 합성 의견 | 가로 넘침 없이 탐색할 수 있고 동시에 표시한 대상은 20개 이하다. | 창 폭별 요소·본문 크기와 표시 수를 확인한다. |
