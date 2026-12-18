# 규격 PDF 파서

NVMe·SPDM·TCG의 영어 규격 PDF에서 문단·목록·각주·수식·그림·표와 섹션 구조를 추출하는 Python 파서다. 원본 PDF, 원문 위치를 담은 JSON 스냅숏, 영역별 PDF·PNG를 한 묶음으로 저장한다.

## 현재 상태

첫 구현 작업인 Windows Python 3.12 환경 준비와 최소 패키지 구성을 완료했다. 직접 의존성은 pyproject.toml, 실행 의존성 lock 파일은 requirements-win-py312.lock으로 관리한다.

원문·구조 자료 선언은 [src/spec_parser/types.py](src/spec_parser/types.py)에 있다. [src/spec_parser/pdf_source/read.py](src/spec_parser/pdf_source/read.py)는 원본 바이트·메타데이터·북마크와 페이지별 문자·선·이미지 위치·표 후보를 반환하며, 부분 실패는 페이지 결과와 Issue에 보존한다. [src/spec_parser/pdf_source/__init__.py](src/spec_parser/pdf_source/__init__.py)의 read_pdf와 render_regions를 통해 원문 추출과 영역 PDF·PNG 생성을 호출할 수 있다.

방향별 줄·원문 매핑, 배치·문서 구성·무결성 검사와 7종 규격 파서를 [src/spec_parser/structure](src/spec_parser/structure)에 구현했다. resolve_profile은 등록된 56개 규격·버전 조합의 규칙·범위를 조회하고, parse_document는 그 범위로 구조를 구성하며, validate_document는 구조 무결성과 현재 미확정 상태를 검사한다. 별도 에이전트가 하위 계약과 대표 7종 1,303쪽의 공개 파싱·무결성을 검증했다. 원문 상세 대조·영역 생성 결과와 미확정 항목은 `.work/`의 로컬 검토 자료에 기록한다. 이 검증은 모든 지원판이나 전체 페이지의 의미 정확성을 보증하지 않는다.

[src/spec_parser/api.py](src/spec_parser/api.py)에서 문서를 파싱한 뒤 검수와 수정을 반복하고, 사람이 확인한 버전을 승인할 수 있다. [src/spec_parser/bundle_store](src/spec_parser/bundle_store)는 저장과 재읽기를, [src/spec_parser/review](src/spec_parser/review)는 검수·수정·승인과 상태 계산을 담당한다.

| 작업 | 공개 함수 | 저장 결과 |
| --- | --- | --- |
| 최초 파싱 | `parse_pdf` | 원본 PDF, 문서와 영역 자료, 첫 세대 |
| AI 검수 | `review_pdf` | 성공·실패 기록과 지적, 검수 정책 |
| 사람 수정 | `apply_corrections` | 변경된 문서, 필요한 영역 자료와 지적 처리 이력 |
| 최종 승인 | `approve_pdf` | 사람이 확인한 문서와 검수 근거의 해시, 승인자 |

requirement 선별·분리와 ID 부여는 후속 범위다.

## PDF 파싱과 저장

[docs/environment.md](docs/environment.md)에 따라 가상환경을 준비한다. 원본은 실제 PDF 경로로 바꾸고, 출력은 부모 폴더가 있고 아직 생성되지 않은 경로를 사용한다.

```python
from pathlib import Path

from spec_parser.api import parse_pdf
from spec_parser.bundle_store import read_bundle
from spec_parser.review import state_of
from spec_parser.types import DocumentSpec

source_path = Path(".sources/opal.pdf").resolve()
output_dir = Path(".work/opal-result").resolve()
spec = DocumentSpec(kind="tcg_opal", name="TCG Opal", version="2.01-r1.00")
result = parse_pdf(source_path, output_dir, spec)

if result.error is not None:
    print(result.error.stage, result.error.code, result.error.details)
else:
    print(result.outcome, result.snapshot_id, result.state)
    stored = read_bundle(output_dir)
    print(stored.generation, state_of(stored.snapshot), len(stored.snapshot.issues))
```

- `ok`와 `partial`은 저장 결과를 확인한 경우다. 최초 파싱에서 열린 지적이 있으면 `partial`과 `needs_correction`, 없으면 `ok`와 `needs_review`를 반환한다. 두 경우 모두 검수와 최종 승인이 남아 있다.
- `error`이면 반환된 버전·문서·상태는 비어 있다. 저장 실패 시 새 폴더가 남을 수 있다. `error.details.get("commit_state") == "unknown"`이면 게시 여부가 불확실하므로 해당 폴더의 `read_bundle` 결과를 먼저 확인한다.
- `CURRENT`는 현재 세대의 `snapshots/` 아래 JSON을 가리킨다. `read_bundle`은 이 포인터와 `source.pdf`, 스냅숏, `assets/` 자료의 경로와 해시를 검사한다. 읽기 실패는 `StoreError`로 전달한다.
- 기존 묶음에 추가 저장할 때는 `commit_snapshot`에 읽어 둔 버전 ID를 전달한다. 쓰기 잠금 경합은 `STORE_BUSY`, 기준 버전 불일치는 `STALE_SNAPSHOT`으로 구분한다. 이전 세대는 보존한다.

## AI 검수와 이어서 실행하기

`review_pdf`를 호출하면 **설정한 주소로 원문 페이지 전체 이미지와 해당 단위의 파싱 데이터가 전송**된다. 전송을 허용한 자료와 제공자만 사용한다. 호출 비용이 발생할 수 있다. 파싱과 수정은 이 작업을 자동으로 실행하지 않는다.

가상환경에 프로젝트를 설치한 뒤 이미지 입력을 지원하는 모델과 [docs/design/01-src/01-spec_parser/06-review/02-inspect/01-inspect_units/design.md](docs/design/01-src/01-spec_parser/06-review/02-inspect/01-inspect_units/design.md)의 요청·응답 형식에 맞는 HTTPS 주소를 지정한다. 아래 예시는 주소와 모델 이름을 별도 환경변수에서 읽어 한 번만 요청한다. 인증 키는 `SPEC_REVIEW_KEY` 환경변수에만 설정한다.

```python
import os
from pathlib import Path

from spec_parser.api import review_pdf
from spec_parser.bundle_store import read_bundle
from spec_parser.review.state import evaluate
from spec_parser.types import ReviewConfig

bundle = Path(".work/opal-result").resolve()
config = ReviewConfig(
    provider="지정한 제공자",
    endpoint=os.environ["SPEC_REVIEW_ENDPOINT"],
    model=os.environ["SPEC_REVIEW_MODEL"],
    api_key_env="SPEC_REVIEW_KEY",
    timeout_seconds=60.0,
    max_request_bytes=16_000_000,
    max_output_tokens=4096,
    max_calls=1,
    parameters={},
)
result = review_pdf(bundle, config)

if result.error is not None:
    print(result.error.stage, result.error.code)
else:
    stored = read_bundle(bundle)
    assessment = evaluate(stored.snapshot)
    print(result.outcome, assessment.state)
    print(len(assessment.missing_unit_ids), len(assessment.open_issue_ids))
```

- 각 요청에는 한 검수 단위에 필요한 모든 페이지가 들어간다. 크기를 넘으면 자르지 않고 `REQUEST_SIZE`로 기록한다. 시간 초과나 서버 오류 때에는 같은 실행에서 자동으로 재전송하지 않는다. 시간 초과 전에 서버가 요청을 받았을 수 있다.
- 미검수 단위·실패·미해결 지적이 있으면 `partial`이다. 다시 호출하면 같은 내용·정책의 성공은 건너뛰고 미검수 단위를 처리한다. 실행 한도만 바꿔도 기존 성공을 재사용한다. 제공자·주소·모델·모델 옵션·출력 토큰 상한·검수 지침·렌더 배율은 정책에 포함된다.
- 새 지적은 `stored.snapshot.issues`에 `AI_FINDING`으로, 단위별 결과와 실패 코드는 `stored.snapshot.review_records`에 남는다. 원문과 파싱 결과는 보존한다. 지적을 해소하려면 아래 수정 파일을 사용한다.

## 사람의 수정 반영

저장 묶음의 `snapshot_id`를 기준으로 [docs/design/01-src/01-spec_parser/01-types/42-correctionset/design.md](docs/design/01-src/01-spec_parser/01-types/42-correctionset/design.md)에 맞춘 UTF-8 JSON 파일을 작성한다. 아래 예시는 사람이 원문과 대조한 첫 쪽의 인쇄 번호를 변경한다. 실제 값과 작업자 이름을 확인한 뒤 실행한다.

```python
import json
from dataclasses import asdict, replace
from pathlib import Path

from spec_parser.api import apply_corrections
from spec_parser.bundle_store import read_bundle
from spec_parser.types import Change, CorrectionSet

bundle = Path(".work/opal-result").resolve()
base = read_bundle(bundle)
page = replace(base.snapshot.document.pages[0], printed_label="i")
change = Change("pages", "put", page.number, page)
request = CorrectionSet(1, base.snapshot_id, "검토자 이름", (change,), ())
path = Path(".work/page-correction.json").resolve()

with path.open("x", encoding="utf-8") as file:
    json.dump(asdict(request), file, ensure_ascii=False, allow_nan=False, indent=2)

result = apply_corrections(bundle, path)
print(result.outcome, result.snapshot_id, result.state, result.error)
```

- `put`은 전체 객체를 받고 `delete`의 값은 `null`이다. 페이지·섹션·요소·영역 요청과 지적 처리 중 하나라도 잘못되면 파일 전체를 반영하지 않는다. 새 ID와 그림·표 전환, 병합·분리 예시는 [docs/design/01-src/01-spec_parser/06-review/03-correct/01-apply_changes/design.md](docs/design/01-src/01-spec_parser/06-review/03-correct/01-apply_changes/design.md)에 따른다.
- `STALE_SNAPSHOT`이면 현재 버전과 수정 파일을 다시 대조한다. 같은 영역 요청의 `put`은 PDF·PNG를 다시 만들며, 그 밖의 변경 없는 요청은 기존 세대를 유지한다. 자료 재생성만으로 지적이 해결되지는 않는다.
- 지적을 처리할 때는 `resolutions`에 지적 ID·처리 방식·이유와 원문 근거를 넣는다. `partial`은 미해결 지적이 남은 상태다. 내용이나 사람 처리 기록을 변경하면 기존 승인이 해제된다.

## 최종 승인

`outcome`은 호출 결과이고 `state`는 문서의 현재 상태다. 검수와 수정을 마친 뒤 사람이 실제로 확인한 버전 ID로 승인을 요청한다. 호출한 프로그램이 승인자의 신원과 의사를 확인해야 한다.

| `state` | 다음 작업 |
| --- | --- |
| `needs_correction` | 미해결 지적을 확인한다. 단위 검수 실패는 원인을 해소한 뒤 검수를 다시 실행한다. |
| `needs_review` | 유효한 정책과 성공 기록이 없는 단위를 검수한다. |
| `ready_for_approval` | 검수 근거와 문서를 사람이 확인한다. |
| `approved` | 현재 문서와 근거에 유효한 승인이 있다. |

```python
from pathlib import Path

from spec_parser.api import approve_pdf
from spec_parser.types import ApprovalRequest

bundle = Path(".work/opal-result").resolve()
reviewed_id = input("직접 검토한 버전 ID를 입력하세요. ").strip()
actor = input("승인자 이름을 입력하세요. ").strip()

if input("이 버전을 최종 승인하려면 승인이라고 입력하세요. ") == "승인":
    result = approve_pdf(bundle, ApprovalRequest(reviewed_id, actor))
    print(result.outcome, result.snapshot_id, result.state, result.error)
```

- `NOT_READY`이면 `result.error.details["details"]`의 `open_issue_ids`와 `missing_unit_ids`에서 남은 작업을 확인한다.
- `STALE_SNAPSHOT`이면 다른 버전이 게시된 상태다. 새 버전을 확인한 뒤 다시 요청한다. 이미 승인한 현재 버전에 대한 재요청은 기존 승인자와 세대를 유지한다.
- 내용·지적 처리·검수 정책이나 유효 근거가 달라지면 이전 승인을 사용할 수 없다. 변경에 영향을 받는 단위를 다시 검수하고 사람이 승인한다.

## 하위 패키지 사용

원문 파일에 맞는 규격 종류와 등록 버전을 지정한다. 다음 예시의 파일 경로는 실제 원문 경로로 바꾼다.

```python
from pathlib import Path

from spec_parser.pdf_source import read_pdf, render_regions
from spec_parser.structure import parse_document, resolve_profile
from spec_parser.types import DocumentSpec

spec = DocumentSpec(kind="tcg_opal", name="TCG Opal", version="2.01-r1.00")
_, scope = resolve_profile(spec)
source = read_pdf(Path(".sources/opal.pdf").resolve())
document = parse_document(source, spec, scope)
assets = render_regions(source.source_bytes, document.asset_requests)
```

`parse_document`는 규격별 구성과 무결성 검사를 포함한다. 반환된 `document.issues`와 요소·셀의 상태를 함께 확인한다. 영역 생성의 부분 실패는 각 `AssetResult`의 `data`·`issue`에 남으며, 이 호출은 결과를 파일로 저장하지 않는다.

## 표와 그림 검토

- 표 후보에서 빠진 칸은 같은 행·열의 단일 셀, 닫힌 테두리, 원문 문자가 함께 확인될 때 복원한다. PDF에 공백 문자만 있는 칸도 `present`가 될 수 있다. 추출 문자가 없는 정상 칸은 `empty`, 판독 근거가 부족한 칸은 `unread`다.
- 표와 선 도형이 겹쳐 격자를 정할 수 없는 경우에는 캡션과 원문 배치를 함께 본다. 요청·응답 흐름도와 숫자 눈금 그림의 근거가 있으면 그림으로 저장하고, `ELEMENT_KIND_CONFIRM`을 남긴다. 그림의 영역 PDF·PNG와 `role="evidence"`인 원문 조각을 대조할 수 있다.
- SPDM의 요청자·응답자 사이에 이름이 대응하는 메시지와 양쪽 화살촉이 있으면 캡션이 없어도 흐름도를 보존할 수 있다. 세션 단계는 범례와 양방향 화살표를 별도로 확인한다. 원문의 회전 주석을 보존하고 캡션이 모호하면 판정을 보류한다.
- 본문에 삽입된 고정폭 식별자 때문에 갈라진 행은 양쪽 공백·글꼴·좌표가 맞을 때 다시 연결한다. 공백만 있는 줄도 보존하며, 읽기 순서를 비교할 비공백 줄이 두 개 이상인 경우에 다단 검토 지적을 남긴다. 고정폭 이름에 붙은 공백이 다른 글꼴로 찍히거나 글자 끝을 조금 덮는 경우는 같은 행의 일반 어절 여섯 곳 이상에서 같은 간격을 확인한다.
- 북마크와 같은 단어가 같은 쪽에 여러 번 나올 때 번호별로 하나뿐인 인쇄 제목과 표·문장 속 이름을 구분한다. 번호가 달라도 같은 제목을 쓸 수 있다. 나머지 이름의 위치가 모두 확인된 경우에만 각 번호 제목에 해당 북마크를 연결하고 다른 원문은 그대로 남긴다. 한 행에 이름이 여러 개 있거나 양쪽 맞춤으로 단어가 떨어진 경우에도 실제 인쇄 기준선과 문자 번호, 이름 양옆 문구를 대조한다. 이름이 줄 끝이나 다음 줄 처음에 있으면 앞뒤 행의 폭·들여쓰기와 문장의 흐름도 확인한다. 표 안의 이름 뒤 공백만 옆 빈칸에 찍힌 경우에도 두 칸의 원문을 보존한다. 셀 후보가 빠졌을 때는 다른 행과 열의 좌표 및 실제 원문 네 변이 한 칸을 뒷받침하는지 확인한다. 굵지 않은 번호 제목은 같은 쪽 상위 절과 같은 단계의 다른 제목들이 일관되게 정렬되고 동명 후보가 모두 앞선 표 안에 있을 때 구분한다.
- 같은 장을 가리키는 두 북마크 중 하나가 목차 행에 연결되어 있으면 점선과 끝의 인쇄 쪽 번호를 실제 본문 제목과 대조한다. 대응이 유일하면 목차 쪽의 보조 단서에 그 북마크를 보존한다.
- 절 제목과 바로 아래 표의 이름이 같으면 두 제목 사이의 표 참조, 글꼴 크기, 실제 격자와의 간격을 대조한다. 둘의 역할이 확인되면 원래 번호 제목에 절을 연결하고 표 제목은 캡션 후보로 보존한다.
- 패킷 그림 옆의 이름이 절 제목과 같아도 번호와 그림 제목, 두 줄로 나뉜 머리부 표식과 격자 경계를 함께 대조한다. 도해 표식 자체는 그림 판독에 남긴다.
- 이름과 같은 글꼴로 인쇄한 구분 공백도 원문 위치에 보존한다. 문장 사이의 연속 공백이나 글꼴이 바뀌면서 생긴 넓은 간격은 같은 행의 일반 문구 세 곳 이상에서 같은 간격을 확인한다.
- 이름이 문단의 첫 주어이거나 쉼표·마침표·논릿값·덧셈 기호와 붙은 경우에는 문장 전체의 원문을 확인한다. 두 줄에 걸쳐 괄호 안에 이름을 열거한 경우는 쉼표, 괄호와 글꼴을 함께 확인한다.
- 본문 코드 배경에 괄호나 문장부호가 맞닿으면 글꼴과 원문 순서까지 확인해 배경의 여백 때문에 생긴 공백을 뺀다. 원문에 있는 공백은 유지한다.
- 표의 한 열 안에서 코드 배경과 문장부호가 나란히 있는 경우에도 삽입 공백과 실제 공백을 구분한다. 세로로 합친 칸을 포함하며 머리행과 주석·첨자의 별도 판독은 유지한다.
- 이어지는 문장의 다음 줄이 코드로 시작하면 코드 배경의 왼쪽과 앞줄 시작을 대조한다. 앞줄이 코드로 시작하면 그 배경과 뒷줄 시작도 대조한다. 두 줄에 나뉜 고정폭 복합 명칭은 다른 곳의 온전한 표기와 비교해 이음표 다음의 공백을 결정한다. 문장이 끝났거나 줄 사이에 경계가 있으면 분리한다.
- 일반 문장과 영문·숫자 순번 목록에 들어간 고정폭 16진수도 문자 위치와 실제 공백을 확인한다. Core 61쪽의 `0xFFFF`처럼 다른 글자보다 아래에 찍힌 수가 문장 뒤로 밀리는 경우를 구분한다.
- 숫자 순번 뒤에 고정폭 이름이 있는 문장은 순번의 내어쓰기와 일반 단어 사이 간격을 따로 확인하고, 행을 복원할 때 원래 목록 표식을 유지한다.
- 문장 중 매개변수나 입력 이름 하나만 굵게 인쇄한 곳은 같은 서체와 기준선, 이름 앞뒤 표현을 대조해 고정폭 식별자와 함께 읽는다.
- 기호가 바로 이어지는 본문 이름, 쉼표나 마침표까지 같은 글꼴로 찍힌 열거값, 밑줄로 두 묶음을 이은 16진수가 있는 행은 원문 글자 순서로 복원한다. 열거 안의 넓은 공백은 같은 간격의 일반 어절까지 대조한다.
- 별표로 끝나는 이름과 논릿값 표기, 고정폭으로 찍힌 문장 끝 마침표와 공백은 주변 본문과 원문 번호를 대조한다. 고정폭 공백만 분리된 경우는 다른 문구가 한 줄뿐이고 본문과 공백의 기준선이 맞을 때에만 다시 묶는다.
- 이름 사이의 마침표·붙임표만 본문 글꼴이거나 별표와 소유격이 이름에 붙은 문장에서도 실제 글자가 이어지는지 대조한다. 별표가 붙은 짧은 표 참조와 다음 문장에 같은 이름이 다시 나오는 경우에도 구두점과 공백을 보존한다.
- 따옴표 속 바이트 값, 중괄호 안 바이트 집합과 8바이트 UID가 문장 중간에 놓이면 시작·끝 부호와 주변 설명을 함께 확인한다.
- 두 바이트 값 사이의 범위와 네 자리씩 밑줄로 묶은 16진수는 숫자·구분자·앞뒤 문장의 원문을 확인해 읽는다.
- 본문의 고정폭 이름 두 개가 마침표나 빗금으로 이어지면 괄호와 쉼표, 뒤따르는 논릿값과 주변 문장을 대조해 원래 위치에 둔다.
- 문장이나 표 안에 절 제목과 같은 용어가 있어도 실제 번호 제목과 위치를 대조해 중복을 구분한다. 항목명과 값, 주석에 포함된 등호는 주변 줄의 모양과 실제 공백을 함께 확인한다. 같은 행의 굵은 절 번호와 제목이 큰 여백 때문에 나뉘어도 북마크·글꼴과 원문 순서가 맞으면 절 번호를 제목 근거에 포함한다.
- 여백 번호가 끼인 목록에서 이전 항목의 설명이 끝나면 그 문단을 다음 항목의 도입으로 연결하지 않는다. 같은 머리행을 가진 알고리즘 구조 표는 표제와 첫 번째 종류 필드가 각각 다른지도 확인한다.
- 여백 번호가 있는 서식에서 한 줄에 담지 못한 목록은 표식 뒤에 시작한 본문과 다음 줄의 위치를 맞춰 읽는다. 참고문헌의 PDF 주소가 경로 구분자 다음에서 나뉘면 합성 공백 없이 이어 읽는다. 항목 수를 명시한 목록 뒤에 같은 메시지의 예시가 나오면 번호와 도해의 요청·응답을 대조해 쪽 연결 여부를 판단한다.
- 작은 글자가 많은 표 옆에서 요청자나 응답자를 가리키는 영문 문장이 A로 시작할 때 관사와 부록 번호를 구별한다. 글꼴과 원문, 목차와 북마크를 함께 확인한다.
- 두 눈금 사이에 양쪽 모서리와 세로선이 있는 도해와 연속한 아래첨자를 각각 상자에 담은 도해를 구분한다. 배치 때문에 생긴 공백과 크기만으로 절을 만들지 않으며 목차·북마크가 뒷받침하는 제목을 보존한다.
- 명령·응답 캡슐에서 도해와 떨어진 바이트 눈금과 치수선을 확인한다. 구간의 이름·외곽선·숫자와 설명이 일치할 때 한 그림으로 묶고, 두 도해를 함께 설명하는 경우에는 오프셋 식과 화살표까지 대조한다.
- NSID 유형 도해의 유효 구간과 할당·활성 상태가 별도 그림으로 나뉘면 중괄호·확대선·화살표와 표기를 대조한다. 모두 맞으면 한 그림으로 묶고 테두리 바깥에 2포인트를 남긴다.
- 설명에 포함된 필드 이름과 설정 값은 등호가 있어도 이웃한 본문의 글자 순서와 위치가 맞으면 문장으로 읽는다. 수식 글꼴이나 첨자가 섞인 경우는 이 판정을 보류한다. 문장 안의 작은 코드 배경에 필드 이름이 있고 그 값을 설명하는 구절이 확인되면 해당 줄을 일반 문단으로 읽는다.
- 둥근 배경의 고정폭 글꼴에 함수 호출이나 대입식만 있으면 검색할 수 있는 수식으로 읽고, 원래 부호와 공백·배경 위치를 보존한다. 독립 식의 유형 확인은 남긴다.
- 수식과 목록의 `related_ids`는 같은 페이지에서 바로 앞에 있는 같은 섹션의 문단을 가리킬 수 있다. 표시 내용과 원문이 모두 공백뿐인 문단은 그대로 저장하지만 설명으로 연결하지 않는다. 더 앞의 문단을 대신 연결하지도 않는다. 열 이름 사이의 설명이 직전 열에 해당하면 다음 열의 설명으로 쓰지 않는다. 독립 식이 번호가 붙은 지시문과 변수 설명 사이에 놓이면 쪽이 바뀌어도 같은 절에서 도입 항목을 가리킬 수 있다.
- 여러 줄에 걸친 목록·참고문헌은 표식 뒤 첫 글자와 다음 줄의 들여쓰기, 원문 문자 번호와 줄 간격을 대조한다. 항목이 쪽을 넘기면 앞뒤의 연속된 글자 순번이나 같은 글머리표 사이의 접속사와 본문 위치까지 확인한다. 서로 다른 참고문헌 번호와 별표 주석의 시작은 별도 문단으로 둔다.
- 소문자 로마 숫자 목록은 첫 항목부터 표식과 본문 위치가 맞는지를 확인한다. 다음 쪽에서 이어진 도입부와 그 아래 실제 순번을 구분하며 표와 그림은 별도 영역으로 유지한다.
- 쪽 경계에서 다음 순번 앞에 걸친 UID 예시는 총 여덟 바이트와 문장 흐름을 확인한다. 줄 끝의 별도 공백과 등호로 시작하는 선택 값은 실제 순서와 위치를 보존한다.
- 표·그림 번호가 줄 첫머리에 홀로 남아도 앞 문장의 참조 문구와 구두점, 원문 배치가 이어지면 본문으로 읽는다. 연결 가능한 도해가 있거나 실제 두 줄 캡션이면 캡션 처리를 유지한다.
- 참고문헌 절에서 마침표 없이 대괄호로 번호를 매긴 문헌은 번호와 내어쓰기를 함께 대조한다. 판 번호와 주소, RFC 번호가 다음 줄로 이어져도 각 문헌 아래에서 읽을 수 있다.
- 글머리표 중간에서 쪽이 바뀌어 절 번호가 끊긴 경우, 이웃 항목의 같은 절 참조와 배치를 확인한다. 완결된 항목 뒤 번호가 있는 별도 도해나 다음 순번이 확인되면 연결 확인을 생략한다. 원문의 도해와 미확정 영역은 유지한다.
- 두 쪽으로 나뉜 괄호 안의 절 참조는 실제 본문에서 같은 번호의 절이 한 곳에만 있는지 확인한다. 목록에서 예고한 그림은 항목에 등장한 네임스페이스 이름과 수가 그림 속 표기와 일치하는지도 대조한다.
- 표지의 발행 표기·연락처와 저작권 고지, 개정 이력 제목은 문구와 위치를 확인해 구분한다. 쪽을 넘긴 문장도 같은 문서에 동일한 문단 경계가 있거나 목록이 끝나고 본래 들여쓰기로 돌아오면 독립 문단으로 볼 수 있다. 근거가 부족한 경계에는 확인 요청을 남긴다.
- 연속된 쪽에서 양쪽 정렬 문단이 각각 마침표와 짧은 줄로 끝나면 구분선으로 본문 너비를 대조한다. 앞 문단 끝에 다음 첫 단어가 충분히 들어가고 장애물이 없을 때만 문단 연결 검토를 줄인다.
- 숫자와 마침표가 줄 맨 앞에 와도 이전 줄에 끊긴 표·그림 참조나 필드 번호의 나열, 발행 월이 있으면 실제 숫자 목록과 구분한다. 원문의 글자 순서와 줄 간격을 확인하고 섹션 소속이 불분명한 곳은 계속 확인 대상으로 남긴다.
- 닫는 괄호가 다음 줄의 도해 번호와 이어지거나 정수 범위가 이음표에서 끊긴 경우도 대조한다. 정수 상한이나 앞뒤 항목이 확인되는 문헌 번호에는 줄바꿈으로 생긴 공백을 넣지 않는다.
- 쪽 끝 약어 뒤에 대문자로 시작하는 단어가 와도 NVM Set이나 NVMe-MI Messages처럼 같은 문단에서 온전한 표현과 쓰임새가 확인되고 조판이 이어지면 한 문장으로 읽는다.
- 한 칸에 배정된 글자 안에서 고정폭 이름의 순서가 뒤바뀌면 문자 번호와 가로 위치를 확인해 복원한다. 첫 행, 굵은 글자, 병합·중첩·회전된 셀에는 이 보정을 적용하지 않는다.
- 바이트 설명 칸에 오른쪽과 아래쪽 경계를 공유하는 비트 표가 있으면 두 열의 머리행·네 변·원문 순서와 7부터 0까지의 배정을 확인한다. 확인한 표는 설명과 분리하고 그 칸의 하위 표로 연결한다.
- 두 바이트의 회전 속도 필드 안에서 값 표와 바깥 표의 오른쪽 끝이 한 위치로 잡히면 행별 원문 테두리를 대조해 각 표의 경계를 복원한다.
- 바이트 범위 안에 비트 번호 열만 따로 추출되면 각 행의 가로선과 오른쪽 이중선을 찾는다. 모든 비트가 높은 번호부터 0까지 빈틈없이 한 번씩 설명될 때만 설명 열을 안쪽 표로 옮긴다.
- 시간 매개변수 표의 대기 시간과 최대 대기 시간이 쪽 경계에서 나뉘면 두 행의 관계와 남은 공간을 대조한다. 최대 대기 시간 행이 들어가지 못한 경우에만 해당 표를 잇고 반복 머리행의 원문을 보존한다.
- 셀 값에 붙은 위첨자 번호는 글자 위치와 열별 표기를 대조한다. 숫자의 경우 표 아래의 번호 주석에 열 이름과 상한 또는 하한이 일치해야 한다. 분리된 번호는 해당 셀의 `fragments`에 `role="evidence"`로 보존한다.
- 머리행의 위첨자 숫자가 다른 줄로 분리되면 90도 회전까지 읽기 방향을 맞춰 원문 번호와 글자 사이 위치를 확인한다. 숫자와 실제 공백을 머리글에 보존하고 위첨자의 좌표를 별도 조각에 남긴다. 번호가 가리키는 주석은 추정해 연결하지 않는다.
- 표 머리글이 영문 대문자 1~4자일 때 위첨자 번호 뒤 공백만 더 작게 인쇄된 경우도 확인한다. 숫자를 앞에 잘못 놓지 않고 원래 위치와 글자를 각각 보존한다.
- 여러 쪽에 걸친 표에서 첫 칸이 두 행 이상을 차지하면 반복 머리글의 아래쪽 열 이름까지 대조한다. 양쪽의 열 묶음과 이름이 모두 같고 뒤에 본문 행이 남았을 때만 행 범위를 늘린다. 일부만 잘라내지 않고 이어진 쪽의 원문도 보존한다.
- 열 이름 아래의 굵은 분류 행이 표 전체 폭을 차지하면 열과 첫 데이터의 관계를 확인한다. 분류명은 그 자리에 한 번만 남기고 다음 쪽에서 반복된 열 이름은 별도 원문 근거로 보존한다.
- 비트 표에서 왼쪽 위 Bits 한 칸이 빠진 경우, 같은 높이로 포개진 두 배경과 실제 글자 위치를 대조해 표 내부의 경계와 구별한다.
- 표 본문에서 영문 명칭 뒤에 붙은 위첨자 번호가 앞으로 밀리면 원문 순서와 높이, 짧은 약호의 열 이름을 확인해 번호를 제자리로 옮긴다.
- 예약별 명령 처리 표에서 세로 제목의 끝 공백이 바로 아래 행에 들어가면 원문 번호와 위치로 배정을 복원한다. 두 머리행과 복사·읽기·쓰기 명령의 분류 행은 따로 둔다.
- PDF의 작은 배경이나 같은 쪽의 다른 표 때문에 열 경계가 어긋나면 원문에서 표 전체를 지나는 선을 대조한다. 모든 모서리와 선이 짝을 이루고 문자를 가르지 않을 때만 내부 열을 보정한다.
- 양끝 테두리가 따로 떨어진 표는 각 행을 잇는 세로선과 끝 칸의 위아래 가로선을 확인한다. TCG Core 164~165쪽 표 177처럼 격자가 온전하면 테두리를 표의 일부로 취급해 다음 쪽 행을 이어 읽는다.
- TCG Core의 Short Atom과 Medium Atom 표는 칸마다 두 겹인 테두리를 대조한다. 아래쪽 비트와 위쪽 필드의 열 범위가 맞으면 필드별 병합과 비트별 값을 따로 보존한다.
- 표 안의 밑과 첨자에 각각 둥근 배경이 있으면 글자 크기와 위치, 닫힌 테두리, 격자를 대조한다. 확인한 지수와 아래첨자는 본문에 유지하고 밑과 다른 원문 조각으로 남긴다. 예를 들어 두 글자가 붙어 28로 읽히지 않도록 2의 8제곱은 본문에 `2 8`로 표시한다. 위아래 위치는 각 조각에서 확인할 수 있다.
- 글머리표 항목 끝의 괄호 안에서 S와 아래첨자 숫자가 따로 읽히면 글꼴·위치·원문 순서를 확인한다. 숫자를 항목 본문에 넣고 원래 위치를 별도로 남긴다.
- 쪽 경계 양쪽 문단이 줄마다 별도 배경을 가지면 닫힌 네 변과 문자 순서를 확인한다. 조건절과 다음 쪽 첫 문장의 주어가 같고 서체·간격·소속이 이어지면 문단 하나로 저장하며 배경 위치를 보존한다.
- 쪽 경계에서 테두리가 닫혀도 반복 머리행 다음에 한 칸만 이어질 수 있다. UID는 합친 값이 8바이트일 때, Columns 목록은 같은 열에 일치하는 전체 목록이 앞서 나왔을 때만 다른 셀의 상태와 함께 판정한다.
- 표 첫 행의 글자가 굵지 않아도 비트 위치와 바이트 순번이 맞으면 머리행으로 추정하고 검수 지적을 남긴다. 다음 쪽에서 같은 세로 머리행이 반복되면 첫 데이터 행의 높이와 앞쪽의 남은 공간도 비교한다. 반복한 열 이름은 원문 조각에 보존한다.
- 로마 숫자를 쓰는 앞부분에서 머리말과 꼬리말이 함께 옆으로 이동해도 본문 쪽의 위치와 문구를 대조해 제외 근거에 남긴다. 개정 이력은 제목과 표의 경계가 맞고 판본과 발행일이 함께 증가하는 경우에 이어서 읽을 수 있다.
- 쪽에 한두 개만 인쇄된 줄 번호는 같은 왼쪽 여백을 따라 앞뒤 쪽의 번호와 빠짐없이 이어지는지 확인한다. 확인한 번호는 해당 쪽의 `margin_numbers`에 원문 위치와 함께 남긴다.
- 여백 번호에 Arial과 PDF 부분 글꼴 등 서로 다른 글꼴 이름이 섞이면 구간 전체의 숫자 너비를 확인한다. 좌표나 크기 차이가 허용 범위에 정확히 맞을 때는 실수 표현 오차로 번호를 놓치지 않게 한다.
- 문서 전체의 줄 번호가 순서대로 이어지고 대다수가 이미 확인된 경우에는 목록과 함께 들여쓴 번호도 별도로 확인한다. 원문 표식과 번호, 다음 글자의 실제 순서를 비교해 번호만 분리하며 복원한 목록을 새 절로 올리지 않는다.
- 인쇄 쪽 번호 위의 얇은 구분선은 같은 위치에서 반복되고 실제 표·그림·본문과 구분될 때 꼬리말로 처리한다. 좌표는 해당 쪽의 `excluded`에 남기며, 그 선을 넘어서 공백 문단을 합치지 않는다.
- 표 아래로 조금 더 길게 그어진 선이 마지막 칸의 닫힌 테두리와 같은 두께로 맞닿으면 그 위치를 표의 근거에 남긴다. 실제 셀 위치와 머리행을 유지하고 다른 내용이 끼면 기존 검토를 남긴다.
- 줄을 넘기는 이름은 원문의 문자 번호와 위치가 이어지고 같은 문서의 표기나 상태명 열거, 약어·웹 주소 또는 복합어의 형태가 뒷받침할 때 합성 공백을 뺀다. 방향이 확인된 세로 표기도 대조에 사용한다. 실제로 잇는 두 줄은 수평이어야 한다. 원문에 있는 공백은 밑줄이나 하이픈 옆에서도 유지한다.
- 본문 밑줄이나 설명 배경은 해당 글자와 함께 확인한다. 그림으로 저장된 단순한 테두리 안에서도 같은 고정폭 이름이 여러 줄에 반복되면 원문 근거의 글자 순서를 확인한다. 그림 자체와 캡션, 검토가 필요한 상태는 유지한다.
- 하나의 그림이 나란한 두 이미지로 나뉜 경우 두 조각이 맞닿는 위치와 하단, 양쪽에 걸친 제목 및 본문의 같은 그림 번호를 확인한다. 조건이 맞으면 두 조각을 한 영역으로 저장한다.
- 그림 오른쪽에 범례가 있는 경우 제목과 선 표본, 각 표본에 대응하는 한 줄 설명을 확인한다. 대응이 확실하면 범례를 그림 영역 PDF·PNG에 포함한다. 선 표본 좌표는 빈 원문 조각으로, 설명 글자는 그림 본체와 나누어 보존한다. Opal 2.01의 75쪽 그림 3에서 확인할 수 있다.
- 숫자 눈금과 구간 이름을 두 줄로 표시한 그림은 오른쪽 테두리의 안팎 선이 모두 맞는지 대조한다. Opal 2.01의 80쪽 그림 10처럼 격자 밖에 남은 오른쪽 선도 저장 영역 PDF·PNG에 포함한다.
- NVMe-MI 명령 요청·응답 도해에서는 바이트별로 반복되는 32비트 눈금과 세로선, 메시지 방향, 가변 데이터 구간을 대조한다. 위쪽 오프셋과 오른쪽 `N-1`을 포함해 그림으로 저장하고 아래 설명 표와 구별한다. PCIe 요청에 이미 판독한 17칸이 있으면 원래 표와 바깥 문자를 유지하고 눈금까지 포함한 범위를 기준으로 제목을 연결한다.
- NVMe-MI의 세 전송 경로와 각 계층 이름이 따로 잡히면 다섯 눈금, 양방향 화살표와 네 층의 이름을 대조한다. 모두 대응하면 오른쪽의 Application부터 Physical까지 같은 그림에 담는다.
- 관리 인터페이스 계층이나 확장 커넥터, 인클로저 구성도에서는 표제와 모서리 획, 장치·슬롯·프로세스의 관계를 확인한다. 같은 문구가 PDF에 여러 번 기록된 경우에도 원문 문자별로 근거를 남긴다.
- 컨트롤러와 네임스페이스 구성도는 포트 이름 아래의 화살촉, 컨트롤러 수와 식별자, 캡션을 대조한다. 도메인 그림의 굵은 연결선과 통신 경계 범례도 저장 영역에 포함한다. 포트까지 감싼 두 겹의 테두리가 있으면 그 안에서 화살촉을 찾고 제목은 그림에서 제외한다.
- 제출·완료 큐의 이름 아래에 서로 반대 방향의 화살촉이 있거나 열 관리 그래프의 두 축과 눈금이 일치하는지 확인한다. 여러 제출 큐가 완료 큐 하나를 공유하는 예시는 두 코어의 위치와 여덟 화살촉을 따로 대조한다. 열 관리 그림은 왼쪽의 TMT1·TMT2와 제조사별 온도 표기까지 저장한다.
- 데이터 배치도에서 단위 이름과 말줄임표가 표처럼 정렬된 경우에는 네 그룹과 세 핸들을 연결하는 화살표 12개를 대조한다. 각 핸들이 그룹마다 서로 다른 단위에 연결되면 테두리를 포함해 그림으로 저장한다.
- 텔레메트리 로그 예시는 바깥 테두리 안의 캡션과 도해의 머리글을 구별한다. 세로 화살표와 블록 구간, 별표·더하기 주석의 숫자가 일치하면 주석까지 한 그림으로 저장한다.

위 파싱 예시에서 저장에 성공했다면 다음과 같이 Opal 2.01의 그림 속 글자를 읽을 수 있다. 쪽 번호는 PDF의 첫 쪽부터 센다. 69쪽의 그림 1·2는 정렬 조건이고, 78·79쪽의 그림 4~6은 메서드에 따라 적용되는 조건이다.

```python
for element in stored.snapshot.document.elements:
    if element.kind != "figure" or element.caption is None:
        continue

    if element.fragments[0].page not in (69, 78, 79):
        continue

    print(element.caption.text.strip())

    for fragment in element.fragments:
        if fragment.role == "evidence" and fragment.char_ids:
            print(fragment.raw_text)
```

직접 추출한 문자가 있는 근거 조각만 출력한다. 글자가 이미지에만 있거나 그림 내부 문자가 제외된 경우에는 저장된 영역 PDF·PNG를 확인한다. 의사코드의 실행 결과나 해석은 제공하지 않는다.

자세한 판정 기준은 [docs/design/01-src/01-spec_parser/04-structure/02-compose/01-compose_document/design.md](docs/design/01-src/01-spec_parser/04-structure/02-compose/01-compose_document/design.md)에 있다.

## 대상 규격

| 규격 | 지원 시작 버전 |
| --- | --- |
| NVMe Base | 1.4 |
| NVM Command Set | 1.0 |
| NVMe-MI | 1.2 |
| SPDM | 1.1.1 |
| TCG Core | 2.01 Revision 1.00 |
| TCG Opal | 2.01 Revision 1.00 |
| TCG SIIS | 1.09 Revision 1.19 |

각 시작 버전부터 최신 정식 버전까지의 모든 정식 발행판·Revision·정오표 반영판을 지원 대상으로 하며, 앞으로 발행되는 정식 버전도 계속 추가한다. 공개 초안·개발 중 버전은 제외한다.

NVMe 1.4 계열에 포함된 명령 집합은 해당 문서에서 처리하고, 2.0 이후 분리된 NVM Command Set은 별도 규격으로 처리한다. TCG SIIS는 각 버전의 NVMe 관련 범위를 대상으로 한다. 세부 범위와 공식 원문 출처는 [docs/design/design.md](docs/design/design.md)에서 확인한다.

## 문서 안내

- 설계 목차와 구현 시작점: [docs/design/README.md](docs/design/README.md)
- 전체 범위·규격별 파서·회전 문자 처리·환경 구성 기준: [docs/design/design.md](docs/design/design.md)
- 설치·lock 파일 갱신 절차: [docs/environment.md](docs/environment.md)
- 프로젝트 규칙: [AGENTS.md](AGENTS.md)
