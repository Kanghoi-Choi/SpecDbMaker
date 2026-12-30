# types.py 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 소스 파일
- 이름: `types.py`
- 구현 위치: [../../../../../src/spec_parser/types.py](../../../../../src/spec_parser/types.py)
- 역할: 공통 자료형·예외 선언 및 직렬화 계산 계약
- 모듈: `spec_parser.types`.
- 직접 구현하는 범위: 자료형과 공통 기록 검사 함수의 배치·import·파일 계약.
- 하위가 담당하는 범위: 아래 함수·자료형·클래스의 계약과 내부 처리.

## 범위·전제·실행 환경

[../../../design.md](../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 지정 도구 버전을 따른다. 구현 경로는 예정 위치이며 소스·실행 검증 실적은 이 설계서에서 판정하지 않는다.

## 참조 계약

- [../../../design.md](../../../design.md): 전체 범위·실행 환경.

## 사용 조건과 보장

- 사용 전 조건: 참조 모듈의 계약·선언과 적용 라이브러리를 준비한다.
- 정상 완료 시 보장: 아래 공개 선언을 한 곳에서 제공한다. import만으로 PDF·저장·API 작업을 시작하지 않는다.
- 실패 시 보장: import 실패를 전파하며 입력 원문·게시 파일·외부 API를 변경하지 않는다.
- 사용자 책임: 실제 호출·자원 정리의 담당 계약은 각 하위 설계서를 따른다.

### 공통 값 취급

모든 dataclass의 frozen은 얕은 재대입 금지다. 포함된 dict·list도 전달 후 불변으로 취급한다. 동작 문서의 '필드에 설정·합친다'는 지역 빌더 또는 깊은 복사·dataclasses.replace로 새 값을 구성한다는 뜻이며 frozen 속성에 직접 재대입하지 않는다.

C·H·N·K는 설계의 계산식 표기이며 그 이름의 함수 선언을 추가로 요구하지 않는다. 직접 함수로 구현하도록 설계를 바꾸는 경우 해당 소스 파일의 하위 설계로 분리한다.

## 공개 인터페이스

| 공개 이름 | 종류·역할 | 정의 위치·계약 | 공개 방식 |
| --- | --- | --- | --- |
| `JsonValue` | JSON으로 표현할 수 있는 재귀 값 | [01-jsonvalue/design.md](01-jsonvalue/design.md) | 직접 정의 |
| `Box` | 가시 페이지 위치의 네 좌표 | [02-box/design.md](02-box/design.md) | 직접 정의 |
| `DocumentState` | 검수와 사람 승인에 따른 현재 상태 | [03-documentstate/design.md](03-documentstate/design.md) | 직접 정의 |
| `Issue` | 확인이 필요한 항목 | [04-issue/design.md](04-issue/design.md) | 직접 정의 |
| `Char` | PDF에서 직접 추출한 문자 | [05-char/design.md](05-char/design.md) | 직접 정의 |
| `Edge` | 선·도형의 선 조각 | [06-edge/design.md](06-edge/design.md) | 직접 정의 |
| `ImageBox` | 픽셀을 담지 않는 이미지 위치 | [07-imagebox/design.md](07-imagebox/design.md) | 직접 정의 |
| `TableCandidate` | 해석 전의 표·셀 후보 | [08-tablecandidate/design.md](08-tablecandidate/design.md) | 직접 정의 |
| `HeadingHint` | 북마크의 섹션 단서 | [09-headinghint/design.md](09-headinghint/design.md) | 직접 정의 |
| `Page` | 한 페이지의 추출 결과 | [10-page/design.md](10-page/design.md) | 직접 정의 |
| `SourceDocument` | PDF 한 개의 닫힌 값 결과 | [11-sourcedocument/design.md](11-sourcedocument/design.md) | 직접 정의 |
| `RegionRequest` | 영역 PDF·PNG 생성 요청 | [12-regionrequest/design.md](12-regionrequest/design.md) | 직접 정의 |
| `AssetResult` | 영역 한 형식의 생성 결과 | [13-assetresult/design.md](13-assetresult/design.md) | 직접 정의 |
| `DocumentSpec` | 호출자가 선언한 규격 정보 | [14-documentspec/design.md](14-documentspec/design.md) | 직접 정의 |
| `ScopePolicy` | 규격 파싱 범위 | [15-scopepolicy/design.md](15-scopepolicy/design.md) | 직접 정의 |
| `Fragment` | 출력과 연결하는 원문 조각 | [16-fragment/design.md](16-fragment/design.md) | 직접 정의 |
| `Excluded` | 본문 제외의 원문 근거 | [17-excluded/design.md](17-excluded/design.md) | 직접 정의 |
| `TextMap` | 출력 문자와 원문의 대응 | [18-textmap/design.md](18-textmap/design.md) | 직접 정의 |
| `TextContent` | 출력 텍스트 | [19-textcontent/design.md](19-textcontent/design.md) | 직접 정의 |
| `FigureContent` | 그림의 원본 영역 자료 참조 | [20-figurecontent/design.md](20-figurecontent/design.md) | 직접 정의 |
| `Cell` | 병합·중첩을 표현하는 표 셀 | [21-cell/design.md](21-cell/design.md) | 직접 정의 |
| `TableContent` | 표의 의미 구조 | [22-tablecontent/design.md](22-tablecontent/design.md) | 직접 정의 |
| `Merge` | 페이지·사람 병합의 계보 | [23-merge/design.md](23-merge/design.md) | 직접 정의 |
| `Section` | 문서 섹션과 전체 경로 | [24-section/design.md](24-section/design.md) | 직접 정의 |
| `Element` | 파싱한 문단·그림·표 등 요소 | [25-element/design.md](25-element/design.md) | 직접 정의 |
| `PageData` | 구조화한 페이지 근거 | [26-pagedata/design.md](26-pagedata/design.md) | 직접 정의 |
| `DocumentData` | 원문 대응을 가진 파싱 문서 | [27-documentdata/design.md](27-documentdata/design.md) | 직접 정의 |
| `Hint` | 배치 분석의 제목 단서 | [28-hint/design.md](28-hint/design.md) | 직접 정의 |
| `Line` | 배치 분석의 줄 | [29-line/design.md](29-line/design.md) | 직접 정의 |
| `LayoutPage` | 한 페이지의 배치 분석 결과 | [30-layoutpage/design.md](30-layoutpage/design.md) | 직접 정의 |
| `Layout` | 구조 구성에 전달하는 배치 자료 | [31-layout/design.md](31-layout/design.md) | 직접 정의 |
| `ReviewConfig` | 호출자가 지정한 AI 검수 설정 | [32-reviewconfig/design.md](32-reviewconfig/design.md) | 직접 정의 |
| `ReviewPolicy` | 재사용을 판정하는 검수 정책 | [33-reviewpolicy/design.md](33-reviewpolicy/design.md) | 직접 정의 |
| `Unit` | 원문과 결과를 대조할 단위 | [34-unit/design.md](34-unit/design.md) | 직접 정의 |
| `ReviewRecord` | 검수 한 번의 근거 | [35-reviewrecord/design.md](35-reviewrecord/design.md) | 직접 정의 |
| `HumanDecision` | 사람의 지적 처리 | [36-humandecision/design.md](36-humandecision/design.md) | 직접 정의 |
| `Approval` | 사람의 최종 승인 근거 | [37-approval/design.md](37-approval/design.md) | 직접 정의 |
| `ReviewDelta` | 문서를 변경하지 않은 검수 증분 | [38-reviewdelta/design.md](38-reviewdelta/design.md) | 직접 정의 |
| `Assessment` | 현재 상태와 승인 근거 계산 결과 | [39-assessment/design.md](39-assessment/design.md) | 직접 정의 |
| `Change` | 사람의 변경 한 건 | [40-change/design.md](40-change/design.md) | 직접 정의 |
| `Resolution` | 수정 파일의 지적 처리 요청 | [41-resolution/design.md](41-resolution/design.md) | 직접 정의 |
| `CorrectionSet` | 사람이 제출하는 수정 파일 | [42-correctionset/design.md](42-correctionset/design.md) | 직접 정의 |
| `ApprovalRequest` | 실제 사람이 전달한 승인 요청 | [43-approvalrequest/design.md](43-approvalrequest/design.md) | 직접 정의 |
| `Snapshot` | 한 버전의 문서와 검수 근거 | [44-snapshot/design.md](44-snapshot/design.md) | 직접 정의 |
| `StoredSnapshot` | 저장 계층이 읽거나 게시한 버전 | [45-storedsnapshot/design.md](45-storedsnapshot/design.md) | 직접 정의 |
| `Error` | 공개 작업 실패 정보 | [46-error/design.md](46-error/design.md) | 직접 정의 |
| `Outcome` | 공개 작업의 구조화된 반환값 | [47-outcome/design.md](47-outcome/design.md) | 직접 정의 |
| `AssetEntry` | 저장 manifest의 형식별 자료 항목 | [48-assetentry/design.md](48-assetentry/design.md) | 직접 정의 |
| `Envelope` | 자기 해시를 포함하지 않는 저장 객체 | [49-envelope/design.md](49-envelope/design.md) | 직접 정의 |
| `Current` | CURRENT 파일의 현재 버전 포인터 | [50-current/design.md](50-current/design.md) | 직접 정의 |
| `StructureError` | code·details로 전달하는 StructureError 예외 | [51-structureerror/design.md](51-structureerror/design.md) | 직접 정의 |
| `StoreError` | code·details로 전달하는 StoreError 예외 | [52-storeerror/design.md](52-storeerror/design.md) | 직접 정의 |
| `ReviewError` | code·details로 전달하는 ReviewError 예외 | [53-reviewerror/design.md](53-reviewerror/design.md) | 직접 정의 |
| `CorrectionError` | code·details로 전달하는 CorrectionError 예외 | [54-correctionerror/design.md](54-correctionerror/design.md) | 직접 정의 |
| `ApprovalError` | code·details로 전달하는 ApprovalError 예외 | [55-approvalerror/design.md](55-approvalerror/design.md) | 직접 정의 |
| `ParsingRules` | 규격별 파서가 공통 구조 처리에 전달하는 불변 판독 설정 | [56-parsingrules/design.md](56-parsingrules/design.md) | 직접 정의 |
| `TextRun` | 공통 줄 연결이 생성하는 문자열·원문 조각·매핑 | [57-textrun/design.md](57-textrun/design.md) | 직접 정의 |
| `check_snapshot_records` | 스냅숏의 지적·검수·사람 처리 기록 형식 검사 | [58-check_snapshot_records/design.md](58-check_snapshot_records/design.md) | 직접 정의 |
| `recheck_text` | 재검토의 요청자·사유에 판독 가능한 글자가 있는지 검사 | [59-recheck_text/design.md](59-recheck_text/design.md) | 직접 정의 |

## import·참조

| 가져오는 대상 | 원본·경로 | 가져오는 조건·시점 | 용도 |
| --- | --- | --- | --- |
| dataclasses.dataclass; pathlib.Path; typing.Literal, TypedDict, NotRequired | Python 3.12 표준 라이브러리 | 항상·실행용 | 자료 선언 |
| hashlib, json, math, re, unicodedata.category, urllib.parse.urlsplit | Python 3.12 표준 라이브러리 | 항상·실행용 | 지적 해시·유한수·재검토 글자·정책 형식 검사 |

표의 프로젝트 선언은 원본 모듈에서 같은 이름으로 가져온다. 별칭·TYPE_CHECKING 전용·함수 내부 지연 import로 순환을 숨기지 않는다. 타입 표기는 `from __future__ import annotations`로 지연 평가하되 의존 검사에는 포함한다.

## 외부 형식

### C: 정규 JSON 직렬화

- 목적: 같은 값을 항상 같은 UTF-8 바이트로 바꾼다.
- 입력 준비:
  - 자료형 객체는 선언된 필드를 키로 갖는 JSON 객체로 변환한다.
  - 튜플은 JSON 배열로 변환한다.
  - 문자열 내용과 배열 순서는 추가로 정규화하지 않는다.
- 계산식: 다음 표현식의 결과를 `C(x)`라고 부른다.

  ```python
  json.dumps(
      x,
      ensure_ascii=False,
      sort_keys=True,
      separators=(",", ":"),
      allow_nan=False,
  ).encode("utf-8")
  ```

`C`와 아래 `H`는 설계서에서 사용하는 계산식의 이름이다.

### H: 값의 해시

- JSON으로 표현하는 값: `H(x) = hashlib.sha256(C(x)).hexdigest()`.
- 원본 PDF·영역 자료·저장 파일의 바이트: `hashlib.sha256(data).hexdigest()`.
  - 이미 바이트인 자료에는 `C`를 적용하지 않는다.
- 결과: 64자리 소문자 16진수 문자열.

### JSON 읽기와 자료형 복원

- JSON 객체의 키는 문자열이다.
- 중복 키·`NaN`·`Infinity`를 거부한다.
- 자료형 객체로 복원할 때:
  - 튜플로 선언된 필드의 JSON 배열은 튜플로 바꾼다.
  - 자유 JSON 객체의 내부 배열은 리스트로 유지한다. 예: `evidence`의 좌표 배열.
- JSON 읽기 실패의 오류 변환은 해당 동작의 처리 흐름에서 정한다.

bytes·Path는 JSON 값이 아니므로 직접 직렬화하지 않는다. 원본·영역 bytes는 별도 파일·Base64 프로토콜로 전달하고 Path는 공개 반환에서 문자열로 바꾼다. 각 담당 동작이 변환 시점을 정한다.

## 하위 설계

| 번호·이름 | 종류 | 담당 범위 | 설계서 | 구현 위치 |
| --- | --- | --- | --- | --- |
| 01 `spec_parser.types.JsonValue` | 자료형(타입 별칭) | JSON으로 표현할 수 있는 재귀 값 | [01-jsonvalue/design.md](01-jsonvalue/design.md) | [../../../../../src/spec_parser/types.py](../../../../../src/spec_parser/types.py) |
| 02 `spec_parser.types.Box` | 자료형(타입 별칭) | 가시 페이지 위치의 네 좌표 | [02-box/design.md](02-box/design.md) | [../../../../../src/spec_parser/types.py](../../../../../src/spec_parser/types.py) |
| 03 `spec_parser.types.DocumentState` | 자료형(타입 별칭) | 검수와 사람 승인에 따른 현재 상태 | [03-documentstate/design.md](03-documentstate/design.md) | [../../../../../src/spec_parser/types.py](../../../../../src/spec_parser/types.py) |
| 04 `spec_parser.types.Issue` | 자료형(dataclass) | 확인이 필요한 항목 | [04-issue/design.md](04-issue/design.md) | [../../../../../src/spec_parser/types.py](../../../../../src/spec_parser/types.py) |
| 05 `spec_parser.types.Char` | 자료형(dataclass) | PDF에서 직접 추출한 문자 | [05-char/design.md](05-char/design.md) | [../../../../../src/spec_parser/types.py](../../../../../src/spec_parser/types.py) |
| 06 `spec_parser.types.Edge` | 자료형(dataclass) | 선·도형의 선 조각 | [06-edge/design.md](06-edge/design.md) | [../../../../../src/spec_parser/types.py](../../../../../src/spec_parser/types.py) |
| 07 `spec_parser.types.ImageBox` | 자료형(dataclass) | 픽셀을 담지 않는 이미지 위치 | [07-imagebox/design.md](07-imagebox/design.md) | [../../../../../src/spec_parser/types.py](../../../../../src/spec_parser/types.py) |
| 08 `spec_parser.types.TableCandidate` | 자료형(dataclass) | 해석 전의 표·셀 후보 | [08-tablecandidate/design.md](08-tablecandidate/design.md) | [../../../../../src/spec_parser/types.py](../../../../../src/spec_parser/types.py) |
| 09 `spec_parser.types.HeadingHint` | 자료형(dataclass) | 북마크의 섹션 단서 | [09-headinghint/design.md](09-headinghint/design.md) | [../../../../../src/spec_parser/types.py](../../../../../src/spec_parser/types.py) |
| 10 `spec_parser.types.Page` | 자료형(dataclass) | 한 페이지의 추출 결과 | [10-page/design.md](10-page/design.md) | [../../../../../src/spec_parser/types.py](../../../../../src/spec_parser/types.py) |
| 11 `spec_parser.types.SourceDocument` | 자료형(dataclass) | PDF 한 개의 닫힌 값 결과 | [11-sourcedocument/design.md](11-sourcedocument/design.md) | [../../../../../src/spec_parser/types.py](../../../../../src/spec_parser/types.py) |
| 12 `spec_parser.types.RegionRequest` | 자료형(dataclass) | 영역 PDF·PNG 생성 요청 | [12-regionrequest/design.md](12-regionrequest/design.md) | [../../../../../src/spec_parser/types.py](../../../../../src/spec_parser/types.py) |
| 13 `spec_parser.types.AssetResult` | 자료형(dataclass) | 영역 한 형식의 생성 결과 | [13-assetresult/design.md](13-assetresult/design.md) | [../../../../../src/spec_parser/types.py](../../../../../src/spec_parser/types.py) |
| 14 `spec_parser.types.DocumentSpec` | 자료형(dataclass) | 호출자가 선언한 규격 정보 | [14-documentspec/design.md](14-documentspec/design.md) | [../../../../../src/spec_parser/types.py](../../../../../src/spec_parser/types.py) |
| 15 `spec_parser.types.ScopePolicy` | 자료형(dataclass) | 규격 파싱 범위 | [15-scopepolicy/design.md](15-scopepolicy/design.md) | [../../../../../src/spec_parser/types.py](../../../../../src/spec_parser/types.py) |
| 16 `spec_parser.types.Fragment` | 자료형(dataclass) | 출력과 연결하는 원문 조각 | [16-fragment/design.md](16-fragment/design.md) | [../../../../../src/spec_parser/types.py](../../../../../src/spec_parser/types.py) |
| 17 `spec_parser.types.Excluded` | 자료형(dataclass) | 본문 제외의 원문 근거 | [17-excluded/design.md](17-excluded/design.md) | [../../../../../src/spec_parser/types.py](../../../../../src/spec_parser/types.py) |
| 18 `spec_parser.types.TextMap` | 자료형(dataclass) | 출력 문자와 원문의 대응 | [18-textmap/design.md](18-textmap/design.md) | [../../../../../src/spec_parser/types.py](../../../../../src/spec_parser/types.py) |
| 19 `spec_parser.types.TextContent` | 자료형(dataclass) | 출력 텍스트 | [19-textcontent/design.md](19-textcontent/design.md) | [../../../../../src/spec_parser/types.py](../../../../../src/spec_parser/types.py) |
| 20 `spec_parser.types.FigureContent` | 자료형(dataclass) | 그림의 원본 영역 자료 참조 | [20-figurecontent/design.md](20-figurecontent/design.md) | [../../../../../src/spec_parser/types.py](../../../../../src/spec_parser/types.py) |
| 21 `spec_parser.types.Cell` | 자료형(dataclass) | 병합·중첩을 표현하는 표 셀 | [21-cell/design.md](21-cell/design.md) | [../../../../../src/spec_parser/types.py](../../../../../src/spec_parser/types.py) |
| 22 `spec_parser.types.TableContent` | 자료형(dataclass) | 표의 의미 구조 | [22-tablecontent/design.md](22-tablecontent/design.md) | [../../../../../src/spec_parser/types.py](../../../../../src/spec_parser/types.py) |
| 23 `spec_parser.types.Merge` | 자료형(dataclass) | 페이지·사람 병합의 계보 | [23-merge/design.md](23-merge/design.md) | [../../../../../src/spec_parser/types.py](../../../../../src/spec_parser/types.py) |
| 24 `spec_parser.types.Section` | 자료형(dataclass) | 문서 섹션과 전체 경로 | [24-section/design.md](24-section/design.md) | [../../../../../src/spec_parser/types.py](../../../../../src/spec_parser/types.py) |
| 25 `spec_parser.types.Element` | 자료형(dataclass) | 파싱한 문단·그림·표 등 요소 | [25-element/design.md](25-element/design.md) | [../../../../../src/spec_parser/types.py](../../../../../src/spec_parser/types.py) |
| 26 `spec_parser.types.PageData` | 자료형(dataclass) | 구조화한 페이지 근거 | [26-pagedata/design.md](26-pagedata/design.md) | [../../../../../src/spec_parser/types.py](../../../../../src/spec_parser/types.py) |
| 27 `spec_parser.types.DocumentData` | 자료형(dataclass) | 원문 대응을 가진 파싱 문서 | [27-documentdata/design.md](27-documentdata/design.md) | [../../../../../src/spec_parser/types.py](../../../../../src/spec_parser/types.py) |
| 28 `spec_parser.types.Hint` | 자료형(dataclass) | 배치 분석의 제목 단서 | [28-hint/design.md](28-hint/design.md) | [../../../../../src/spec_parser/types.py](../../../../../src/spec_parser/types.py) |
| 29 `spec_parser.types.Line` | 자료형(dataclass) | 배치 분석의 줄 | [29-line/design.md](29-line/design.md) | [../../../../../src/spec_parser/types.py](../../../../../src/spec_parser/types.py) |
| 30 `spec_parser.types.LayoutPage` | 자료형(dataclass) | 한 페이지의 배치 분석 결과 | [30-layoutpage/design.md](30-layoutpage/design.md) | [../../../../../src/spec_parser/types.py](../../../../../src/spec_parser/types.py) |
| 31 `spec_parser.types.Layout` | 자료형(dataclass) | 구조 구성에 전달하는 배치 자료 | [31-layout/design.md](31-layout/design.md) | [../../../../../src/spec_parser/types.py](../../../../../src/spec_parser/types.py) |
| 32 `spec_parser.types.ReviewConfig` | 자료형(dataclass) | 호출자가 지정한 AI 검수 설정 | [32-reviewconfig/design.md](32-reviewconfig/design.md) | [../../../../../src/spec_parser/types.py](../../../../../src/spec_parser/types.py) |
| 33 `spec_parser.types.ReviewPolicy` | 자료형(dataclass) | 재사용을 판정하는 검수 정책 | [33-reviewpolicy/design.md](33-reviewpolicy/design.md) | [../../../../../src/spec_parser/types.py](../../../../../src/spec_parser/types.py) |
| 34 `spec_parser.types.Unit` | 자료형(dataclass) | 원문과 결과를 대조할 단위 | [34-unit/design.md](34-unit/design.md) | [../../../../../src/spec_parser/types.py](../../../../../src/spec_parser/types.py) |
| 35 `spec_parser.types.ReviewRecord` | 자료형(dataclass) | 검수 한 번의 근거 | [35-reviewrecord/design.md](35-reviewrecord/design.md) | [../../../../../src/spec_parser/types.py](../../../../../src/spec_parser/types.py) |
| 36 `spec_parser.types.HumanDecision` | 자료형(dataclass) | 사람의 지적 처리 | [36-humandecision/design.md](36-humandecision/design.md) | [../../../../../src/spec_parser/types.py](../../../../../src/spec_parser/types.py) |
| 37 `spec_parser.types.Approval` | 자료형(dataclass) | 사람의 최종 승인 근거 | [37-approval/design.md](37-approval/design.md) | [../../../../../src/spec_parser/types.py](../../../../../src/spec_parser/types.py) |
| 38 `spec_parser.types.ReviewDelta` | 자료형(dataclass) | 문서를 변경하지 않은 검수 증분 | [38-reviewdelta/design.md](38-reviewdelta/design.md) | [../../../../../src/spec_parser/types.py](../../../../../src/spec_parser/types.py) |
| 39 `spec_parser.types.Assessment` | 자료형(dataclass) | 현재 상태와 승인 근거 계산 결과 | [39-assessment/design.md](39-assessment/design.md) | [../../../../../src/spec_parser/types.py](../../../../../src/spec_parser/types.py) |
| 40 `spec_parser.types.Change` | 자료형(dataclass) | 사람의 변경 한 건 | [40-change/design.md](40-change/design.md) | [../../../../../src/spec_parser/types.py](../../../../../src/spec_parser/types.py) |
| 41 `spec_parser.types.Resolution` | 자료형(dataclass) | 수정 파일의 지적 처리 요청 | [41-resolution/design.md](41-resolution/design.md) | [../../../../../src/spec_parser/types.py](../../../../../src/spec_parser/types.py) |
| 42 `spec_parser.types.CorrectionSet` | 자료형(dataclass) | 사람이 제출하는 수정 파일 | [42-correctionset/design.md](42-correctionset/design.md) | [../../../../../src/spec_parser/types.py](../../../../../src/spec_parser/types.py) |
| 43 `spec_parser.types.ApprovalRequest` | 자료형(dataclass) | 실제 사람이 전달한 승인 요청 | [43-approvalrequest/design.md](43-approvalrequest/design.md) | [../../../../../src/spec_parser/types.py](../../../../../src/spec_parser/types.py) |
| 44 `spec_parser.types.Snapshot` | 자료형(dataclass) | 한 버전의 문서와 검수 근거 | [44-snapshot/design.md](44-snapshot/design.md) | [../../../../../src/spec_parser/types.py](../../../../../src/spec_parser/types.py) |
| 45 `spec_parser.types.StoredSnapshot` | 자료형(dataclass) | 저장 계층이 읽거나 게시한 버전 | [45-storedsnapshot/design.md](45-storedsnapshot/design.md) | [../../../../../src/spec_parser/types.py](../../../../../src/spec_parser/types.py) |
| 46 `spec_parser.types.Error` | 자료형(dataclass) | 공개 작업 실패 정보 | [46-error/design.md](46-error/design.md) | [../../../../../src/spec_parser/types.py](../../../../../src/spec_parser/types.py) |
| 47 `spec_parser.types.Outcome` | 자료형(dataclass) | 공개 작업의 구조화된 반환값 | [47-outcome/design.md](47-outcome/design.md) | [../../../../../src/spec_parser/types.py](../../../../../src/spec_parser/types.py) |
| 48 `spec_parser.types.AssetEntry` | 자료형(TypedDict) | 저장 manifest의 형식별 자료 항목 | [48-assetentry/design.md](48-assetentry/design.md) | [../../../../../src/spec_parser/types.py](../../../../../src/spec_parser/types.py) |
| 49 `spec_parser.types.Envelope` | 자료형(TypedDict) | 자기 해시를 포함하지 않는 저장 객체 | [49-envelope/design.md](49-envelope/design.md) | [../../../../../src/spec_parser/types.py](../../../../../src/spec_parser/types.py) |
| 50 `spec_parser.types.Current` | 자료형(TypedDict) | CURRENT 파일의 현재 버전 포인터 | [50-current/design.md](50-current/design.md) | [../../../../../src/spec_parser/types.py](../../../../../src/spec_parser/types.py) |
| 51 `StructureError` | 클래스 | code·details로 전달하는 StructureError 예외 | [51-structureerror/design.md](51-structureerror/design.md) | [../../../../../src/spec_parser/types.py](../../../../../src/spec_parser/types.py) |
| 52 `StoreError` | 클래스 | code·details로 전달하는 StoreError 예외 | [52-storeerror/design.md](52-storeerror/design.md) | [../../../../../src/spec_parser/types.py](../../../../../src/spec_parser/types.py) |
| 53 `ReviewError` | 클래스 | code·details로 전달하는 ReviewError 예외 | [53-reviewerror/design.md](53-reviewerror/design.md) | [../../../../../src/spec_parser/types.py](../../../../../src/spec_parser/types.py) |
| 54 `CorrectionError` | 클래스 | code·details로 전달하는 CorrectionError 예외 | [54-correctionerror/design.md](54-correctionerror/design.md) | [../../../../../src/spec_parser/types.py](../../../../../src/spec_parser/types.py) |
| 55 `ApprovalError` | 클래스 | code·details로 전달하는 ApprovalError 예외 | [55-approvalerror/design.md](55-approvalerror/design.md) | [../../../../../src/spec_parser/types.py](../../../../../src/spec_parser/types.py) |
| 56 `ParsingRules` | 자료형(dataclass) | 규격별 파서가 공통 구조 처리에 전달하는 불변 판독 설정 | [56-parsingrules/design.md](56-parsingrules/design.md) | [../../../../../src/spec_parser/types.py](../../../../../src/spec_parser/types.py) |
| 57 `TextRun` | 자료형(dataclass) | 공통 줄 연결이 생성하는 문자열·원문 조각·매핑 | [57-textrun/design.md](57-textrun/design.md) | [../../../../../src/spec_parser/types.py](../../../../../src/spec_parser/types.py) |
| 58 `check_snapshot_records` | 함수 | 저장과 상태 계산이 공유하는 기록 형식 검사 | [58-check_snapshot_records/design.md](58-check_snapshot_records/design.md) | [../../../../../src/spec_parser/types.py](../../../../../src/spec_parser/types.py) |
| 59 `recheck_text` | 함수 | 재검토에 쓰는 요청자와 사유의 글자 검사 | [59-recheck_text/design.md](59-recheck_text/design.md) | [../../../../../src/spec_parser/types.py](../../../../../src/spec_parser/types.py) |

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| FILE-01 공개·소유 | 파일 선언과 하위 설계 | 직접 선언은 직속 하위 한 곳에 대응 | AST 선언·경로·문서 목록을 대조한다. |
| FILE-02 import·부작용 | 새 프로세스에서 import | 선언 준비; PDF·결과 저장·외부 API 호출 0회 | 자원 접근 관찰과 실제 소스 import 그래프 검사 |
| FILE-03 완료 조건 | 직속 하위 결과와 파일 연결 | 모든 하위와 파일 자체 구성·연결 검증 충족 | 실적은 설계서 밖에서 확인하며 하위 내부 검증을 중복 작성하지 않는다. |
