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
| 전송 전 점검 | `preview_review`, `render_preflight` | 검수 실행 없이 쪽·요청 수와 전송량을 확인하는 로컬 결과와 보고서 |
| AI 검수 | `review_pdf` | 성공·실패 기록과 지적, 선택한 검수 방식의 항목별 근거와 정책 |
| 수정 미리보기 | `spec_parser.review.preview.preview_file`, `spec_parser.review.draft.preview_feedback` | 저장 없이 내용·원문 근거·검수 영향 비교 |
| 그림별 직접 확인 | `figure_cases`, `draft_figures` | 같은 그림의 구조·종류·캡션과 내부 문자 지적을 함께 확인하는 수정안 |
| 주석 한 줄의 방향 확인 | `comment_lines`, `draft_comments` | 원문에서 직접 읽은 줄의 문자 방향 지적만 기각하는 수정안 |
| 확인 후 반영 | `spec_parser.confirmed.apply_confirmed` | 검증한 작업 사본에만 반영하고 다시 연 결과와 대조 |
| 검수 현황과 다음 작업 | `spec_parser.review.handoff.review_handoff` | 저장된 세대의 지적·미검수·원문 질문과 승인 조건 확인 |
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
- 아주 가는 선은 PDF 뷰어의 좌표 반올림으로 잘라낸 영역이 사라질 수 있다. 이런 영역 PDF는 잘라낸 위치의 왼쪽 아래를 원점으로 사용한다. JSON의 원문 위치와 PNG 자르기 기준은 그대로다.
- 회전·이동·확대가 필요 없는 쪽은 원문 명령을 그대로 사용해 이미지 위치의 반올림을 줄인다. 같은 영역을 새로 저장하면 이전 버전과 PDF 바이트 또는 PNG 픽셀이 달라질 수 있다. 기존 세대는 다시 쓰지 않는다.
- 기존 묶음에 추가 저장할 때는 `commit_snapshot`에 읽어 둔 버전 ID를 전달한다. 쓰기 잠금 경합은 `STORE_BUSY`, 기준 버전 불일치는 `STALE_SNAPSHOT`으로 구분한다. 이전 세대는 보존한다.

## 표 머리글 확인 대상 미리 보기

저장된 한 판에서 머리글로 추정한 곳을 원문 위치와 연결한다. 여러 쪽에서 반복된 머리글은 쪽별 표와 병합한 결과의 열·글자·위치가 맞는 경우에 함께 대조한다. 확인 요청마다 원래 지적 ID는 유지한다.

```python
from collections import Counter
from pathlib import Path

from spec_parser.bundle_store import read_bundle
from spec_parser.review.targets import header_checks

snapshot = read_bundle(Path(".work/opal-result").resolve()).snapshot
targets = header_checks(snapshot.document)
print("선별한 표", len(targets), "연결된 지적", sum(len(row.issue_ids) for row in targets))
print("판별 방법별 표", Counter(row.method for row in targets))
```

- `bit_ranges`와 `byte_ranges`는 비트·바이트 범위, `enum_values`는 열거값, `byte_offsets`는 필드 위치와 크기가 머리글과 맞는 경우다. 본문 수열을 끝까지 확인한다. `visual`은 이미지에서 머리행 수와 칸 이름을 읽어 확인할 대상이다.
- 이 조회는 이미 처리한 지적도 원래 문서 기준으로 선별한다. 선별 수는 자동 해소 건수와 구분한다. 원문 전송, 수정, 승인, 저장은 일어나지 않는다. 구조가 미확정이거나 출처가 모호한 지적은 선별에서 빠져도 원래 기록에 남는다.

## 직접 볼 지적과 자동 해소 표본 확인하기

검수를 시작하기 전에도 현재 원문 위치에서 무엇을 함께 확인할 수 있는지 조회할 수 있다. [src/spec_parser/review/audit.py](src/spec_parser/review/audit.py)는 같은 원문을 참조하는 지적을 묶고, [src/spec_parser/review/audit_view.py](src/spec_parser/review/audit_view.py)는 사람이 읽을 수 있는 보고서로 만든다. 외부 검수나 수정·승인을 요청하지 않는다.

```python
from pathlib import Path

from spec_parser.bundle_store import read_bundle
from spec_parser.review.audit import review_audit
from spec_parser.review.audit_view import render_audit


def open_audit(working: Path, destination: Path, *, include_pdf_samples: bool = False):
    base = read_bundle(working)
    audit = review_audit(base.snapshot, sample_size=5, seed=0)
    source = base.source_bytes if include_pdf_samples else None
    html = render_audit(audit, source_bytes=source)

    with destination.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(html)

    return audit
```

작업 사본과 그 바깥에 새로 만들 로컬 HTML 경로를 지정한다. 보고서에는 판본·원문·판독 사유가 포함될 수 있으므로 보관 위치를 확인한다.

여러 지적이 같은 원인으로 보류되면 보고서의 **충돌 확인 순서**부터 연다. [src/spec_parser/review/conflicts.py](src/spec_parser/review/conflicts.py)의 `conflict_batches(audit)`가 현재 직접 확인 목록에서 같은 지적에 연결된 범위를 찾는다. 제목의 위치를 누르면 원래 묶음으로 이동한다. 대조 상세의 **원인 보기**로 개별 지적을 찾을 수 있다.

- **먼저 확인**에 있는 원문과 현재 판단을 살펴본다.
- **함께 확인**에는 다른 사유가 섞이거나 서로의 원인이 되는 묶음이 있다. 직접 확인 목록 밖의 지적은 판독 기록도 확인한다.
- **처리 후 다시 계산**에 있는 묶음은 현재 충돌 사유만 남은 경우다. 앞의 항목을 처리한 뒤 새 보고서를 열어 결과를 다시 본다. 여러 묶음이 계속 남거나 새 판독이 필요할 수 있다.

확인 순서는 아래 `direct`의 일부를 다시 배치한 것이다. 지적에 대한 새로운 결정이나 자동 해소 기록을 만들지 않는다.

| 볼 곳 | 해석과 다음 작업 |
| --- | --- |
| `direct` | 각 묶음에 구조 미확정, 판독 오류·불일치, 재검토, 판단 보류·충돌, 개별 대조가 필요한 지적이 있다. 첫 사유로 묶음을 찾아 안의 지적을 함께 확인한다. 이후 파싱·판독·수정 결과에 따라 달라질 수 있다. |
| `waiting` | 자동 해소를 위해 원문 판독이 필요한 지적이다. 정책이 없거나 지침 1·2이면 머리글 대조 후보만 보여 준다. 지침 3·4·5이면 현재 정책의 대기 항목이다. 아직 열린 상태다. |
| `failures` | 현재 검수 실패와 사유다. 이미 미검수 단위에 포함되므로 미검수와 더하지 않는다. |
| `automatic` | 현재 유효한 일치 근거로 해소한 대상이다. 한 대상의 여러 쪽 중 자동으로 해소된 지적 ID만 `issues`에 있다. |
| `sample` | 자동 해소된 대상 중 대조 종류·방법·반복 위치 여부로 나누어 고른 별도 점검 목록이다. 원문 그림은 `include_pdf_samples=True`일 때 표본만 포함한다. |

`sample_size`는 표본 대상 수의 상한이며 0도 허용한다. 같은 원문과 자동 해소 대상, 같은 `seed`이면 같은 순서로 추출한다. 다른 표본을 보고 싶을 때는 0 이상 2⁶⁴ 미만의 다른 정수를 사용한다. 표본 점검은 선택 사항이며 전체 정확도를 보장하지 않는다. 원문이 맞지 않으면 **자동 해소에 이의가 있을 때** 절차로 해당 쪽의 지적 ID를 선택한다. 이 보고서의 수치와 별도 원문 질문은 합치지 않는다.

## AI 검수와 이어서 실행하기

기본 설정은 기존 검수인 **지침 2**다. 직접 확인할 항목을 줄이려면 아래 설정 중에서 선택한다. 지침을 바꾸면 이전 검수의 성공을 재사용할 수 없으므로 원문 전송량과 비용을 먼저 확인한다.

| 검수 설정 | 확인하는 항목 | 추가 전송 |
| --- | --- | --- |
| 세 옵션을 생략하거나 모두 `False` | 기존 쪽·병합 단위 검수 | 항목별 자동 해소를 사용하지 않는다. |
| `auto_resolve=True` | 지침 3에서 표 머리글을 대조한다. | 기존 검수 단위에 확인 목록을 추가한다. |
| `auto_resolve=True, extended_checks=True` | 지침 4에서 머리글과 함께 수식·각주 분류, 단 읽기 순서, 두 쪽의 문단·목록·표 경계를 대조한다. | 기존 검수에 추가 확인이 붙는다. 경계마다 두 쪽 이미지와 해당 내용의 별도 요청이 생길 수 있다. |
| `auto_resolve=True, extended_checks=True, linked_checks=True` | 지침 5에서 같은 쪽의 연결 문구까지 모두 읽을 수 있는 경계도 대조한다. | 해당 경계의 두 쪽과 연결 요소가 추가된다. 지침을 바꾸면 같은 문서도 새로 검수한다. |

`extended_checks`만 켠 설정은 거부한다. 아래 예시는 지침 3이다. 지침 4를 선택하려면 같은 설정에 `extended_checks=True`를 추가한다. 지침 5는 여기에 `linked_checks=True`를 추가한다. 이 값은 앞의 두 옵션을 모두 켜야 사용할 수 있다. 기존 지침으로 검수 중이면 변경 전 아래 미리보기에서 다시 보낼 범위를 확인한다.

1. 파서에 보존한 물리 표와 현재 표·칸·본문·머리글의 대응을 확인한다. 모든 원문 위치를 볼 수 있는 단위 한 곳에 대상별 확인 요청을 붙인다. 본문은 원문·파싱 결과·현재 위치의 문자와 순서가 맞아야 한다.
2. AI는 원문 이미지와 파싱 결과를 대조하고 각 위치에서 읽은 머리행 수와 모든 머리칸 표기, 판단과 근거를 돌려준다. 추가 대조에서는 종류와 내용, 순서대로 읽은 줄, 또는 두 쪽을 분리할 근거와 양쪽 값을 함께 확인한다. `match`에서 원문 판독값이 전부 일치해야 한다. 일치 여부를 따로 묻지 않은 옛 응답이나 빈 지적 목록만으로 처리하지 않는다.
3. 관련 단위에서 빠진 검수가 없고 다른 오류나 보류 사유가 없을 때만 해소한다. 같은 요소에 여러 확인이 연결되면 모두 일치해야 한다. 경계는 양쪽의 기본 검수와 별도의 경계 검수가 모두 필요하다. `error`, `uncertain`, 다른 판독값 또는 충돌이 있는 항목은 확인 대상으로 둔다. 불완전하거나 잘못된 응답은 단위 전체 실패로 기록한다.
4. 원래 지적, 확인 근거 및 사람의 처리 이력을 그대로 보존한다. 사람이 이미 다룬 ID는 자동으로 처리하지 않는다. 새 검수가 해당 지적에서 불일치나 판단 불가를 보고하면 과거 처리가 있어도 다시 확인한다. 정책·문서와 근거가 바뀌면 유효성을 다시 계산한다. 최종 승인에는 사람이 별도로 확인한 최신 버전이 필요하다.

지침 3·4·5의 서비스 응답은 [docs/design/01-src/01-spec_parser/06-review/20-protocol/02-validate_checks/design.md](docs/design/01-src/01-spec_parser/06-review/20-protocol/02-validate_checks/design.md)의 필드 계약을 따른다. 실제 요청 전에는 별도 작업 사본과 제공자, 모델, 전송 가능한 자료와 호출 한도를 지정한다.

### 외부 전송 전 확인하기

`preview_review`로 같은 작업 사본의 전송 범위를 먼저 확인한다. 아래 코드는 외부 연결·인증 키 조회·검수 기록 추가 없이 실행한다. 예시 주소·모델·한도는 실제로 사용할 설정으로 바꾼다. 주소·모델·옵션·출력 상한이 바뀌면 성공 기록을 재사용할 수 있는지도 달라진다. 원문을 전송하기 전에 바뀐 설정으로 다시 확인한다.

```python
from pathlib import Path

from spec_parser.bundle_store import read_bundle
from spec_parser.review.preflight import preview_review
from spec_parser.types import ReviewConfig

working = Path(".work/opal-working").resolve()
base = read_bundle(working)
config = ReviewConfig(
    provider="검토 중인 제공자",
    endpoint="https://example.invalid/v1/chat/completions",
    model="검토 중인 모델",
    api_key_env="SPEC_REVIEW_KEY",
    timeout_seconds=60.0,
    max_request_bytes=16_000_000,
    max_output_tokens=4096,
    max_calls=1,
    parameters={},
    auto_resolve=True,
    extended_checks=True,
)
plan = preview_review(base, config)
print("저장 세대와 정책 변경", plan.snapshot_id, plan.policy_changed)
print("전체 단위와 판독 대기 지적", len(plan.units), len(plan.waiting_issue_ids))
print("이번 요청 수와 본문 바이트", plan.ready_calls, plan.ready_bytes)
print("전송할 쪽", plan.ready_pages)
print("호출 및 응답 토큰 상한", plan.call_upper_bound, plan.output_token_upper_bound)

for row in plan.units:
    if row.status in ("ready", "RENDER", "REQUEST_SIZE"):
        print(row.unit_id, row.status, row.pages, row.checks, row.request_bytes)
```

| 구분 | 해석 |
| --- | --- |
| `reused` | 선택한 설정으로 그대로 쓸 수 있는 검수다. |
| `ready` | 로컬에서 요청을 구성했고 크기 제한 안에 든다. 실제 요청 여부는 별도로 정한다. |
| `RENDER`, `REQUEST_SIZE` | 이미지 생성 실패 또는 요청 크기 초과다. 실행하면 실패가 기록되고 다음 단위로 넘어간다. 호출 수는 차감하지 않는다. |
| `limit` | 이번 설정의 호출 한도에 도달한 뒤에 남은 미검수 단위다. |
| `unmeasured` | 미리보기에서만 지정한 측정 한도에 걸린 미검수 단위다. 전송 가능 여부를 아직 모른다. |
| `outside` | 선택한 검수 범위에 속하지 않는다. 이 실행에서 측정하거나 원문을 전송하지 않는다. |

- 기본값은 호출 한도에 닿거나 미검수 단위가 끝날 때까지 크기를 잰다. `max_units=0`으로 호출하면 그림을 만들지 않고 전체 구성과 상한만 확인한다. 양의 정수를 주면 렌더 실패와 크기 초과를 포함해 그 수만큼만 측정한다.
- `ready_pages`는 준비한 요청의 이미지 쪽을 한 번씩만 표시한다. 같은 쪽을 여러 번 보낼 때는 각 요청에 이미지가 들어간다. `ready_bytes`는 준비한 요청들의 JSON 본문 바이트 합계다. `byte_upper_bound`는 미측정 단위와 남은 호출 한도까지 고려한 최대치다. 실제 입력 토큰 수·응답 길이·요금·모델의 이미지 판독 여부는 제공자의 처리 방식에 따라 달라진다.
- `row.section_anchor_pages`는 해당 단위에 포함되는 절 제목의 원래 쪽이다. 같은 쪽의 여러 제목은 한 번만 세고, 절이 없으면 빈 튜플이다. 위치가 제공되지 않은 이전 형식은 `None`이다. 요약은 준비한 이미지 전체에 없는 절 제목의 쪽을, 단위별 표는 해당 단위의 이미지에 없는 절 제목의 쪽을 따로 표시한다. 미측정 단위도 개별 표에서 확인할 수 있다. 이 값은 절 제목의 기준 위치만 나타낸다. 전송 가능 범위를 결정할 때는 관련 절과 근거 정보까지 확인한다.
- `before`는 현재 상태이고 `selected`는 선택한 설정과 기존 기록만 적용했을 때의 상태다. 새 성공은 가정하지 않는다. 대기 수는 선택한 지침에서 추가 판독을 기다리는 지적 수다. 최종 자동 해소 수는 실제 응답에 따라 달라진다.

단위별 지문과 상태를 오프라인으로 확인할 때는 같은 `plan`에서 보고서를 만들 수 있다. 원문·요청 본문·제공자 설정 문자열을 포함하지 않는다. 아래 예시는 같은 이름의 파일이 있으면 덮어쓰지 않고 중단한다. 예시 제공자를 실제 설정으로 바꿨다면 `example=True`를 생략한다.

```python
from spec_parser.review.preflight_view import render_preflight

with Path(".work/검수전송-미리보기.html").open("x", encoding="utf-8") as stream:
    stream.write(render_preflight(plan, example=True))
```

### 대기 지적을 골라 일부 단위만 검수하기

호출 한도는 처음부터 보낼 수 있는 요청 횟수만 제한한다. 뒤쪽의 특정 대조를 먼저 확인하려면 [src/spec_parser/review/preflight.py](src/spec_parser/review/preflight.py)의 `select_review_units`로 필요한 단위를 구한다. 앞에서 읽은 작업 사본과 전송 설정을 사용한다. 다음 코드는 네트워크에 연결하지 않는다.

```python
from dataclasses import replace

from spec_parser.review.preflight import select_review_units


def preview_chosen_issues(base, config, issue_ids):
    overview = preview_review(base, config, max_units=0)
    scope = select_review_units(overview, issue_ids)
    limited = replace(config, unit_scope=scope)
    report = preview_review(base, limited)

    for row in report.units:
        if row.status != "outside":
            print(row.unit_id, row.pages, row.status, row.request_bytes)

    return limited, report


overview = preview_review(base, config, max_units=0)
for issue_id, units in overview.pending_by_issue[:5]:
    print(issue_id, units)
```

- 위의 `issue_id` 또는 대조 보고서에서 고른 **같은 사본·지침의 대기 지적 ID**로 `limited, report = preview_chosen_issues(base, config, (issue_id,))`를 실행한다. 대기 지적이 없는 경우 먼저 판독·보류·미배정 상태를 확인한다. 여러 지적도 각각 ID를 명시한다. 일부 ID가 없거나 비었거나 중복되면 선택에 실패한다.
- 필요한 쪽·병합·경계 검수를 함께 선택한다. 예를 들어 독립된 두 쪽과 그 사이 경계를 검수하려면 최대 세 요청에 쪽 이미지 네 장이 필요할 수 있다. 같은 단위의 다른 지적, 문맥에 필요한 추가 쪽과 절 정보도 전송될 수 있다. 원문에서 해당 문장만 잘라서 보내지 않는다. 실제 필요한 쪽과 요청 수를 `report.units`에서 확인한다.
- `report.waiting_issue_ids`는 판본 전체의 대기 목록이다. `report.pending_by_issue`에는 아직 필요한 모든 단위가 포함된다. `ready`만으로 필요한 단위가 갖춰진 지적도 실제 판독과 결과 검증이 끝나야 해소될 수 있다. 일부만 준비되었거나 요청 한도에 걸리면 해당 지적은 남을 수 있다. 선택한 단위가 많아도 지정한 호출 한도를 늘리지 않는다.
- **실제 검수**는 원문 전송 범위·서비스·요금을 확인한 후 같은 작업 사본에 `review_pdf(working, limited)`를 따로 호출한다. 아래의 별도 전체 검수 예제로 바꾸면 선택 제한을 사용하지 않는다. 현재 단위 ID·정책·내용·대조 지문이 선택과 다르면 검수 설정 오류가 발생한다. 선택 키는 인증·승인이나 요청 바이트의 확인을 대신하지 않는다.
- 단위 선택은 이번 실행에만 적용한다. 사본이나 설정이 바뀌면 새로 읽고 선택한다. 다시 전체를 확인하려면 `unit_scope=None`을 사용한다. 같은 정책에서 유효한 성공을 재사용하며, 범위 밖의 미검수와 남은 지적까지 모두 판본의 최종 승인 조건에 들어간다.

### 검수 실행하기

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
    auto_resolve=True,
)
result = review_pdf(bundle, config)

if result.error is not None:
    print(result.error.stage, result.error.code)
else:
    stored = read_bundle(bundle)
    assessment = evaluate(stored.snapshot)
    print(result.outcome, assessment.state)
    print(len(assessment.missing_unit_ids), len(assessment.open_issue_ids))
    print("자동 해소", len(assessment.automatic_issue_ids))
```

- 각 요청에는 한 검수 단위에 필요한 모든 페이지가 들어간다. 크기를 넘으면 자르지 않고 `REQUEST_SIZE`로 기록한다. 시간 초과나 서버 오류 때에는 같은 실행에서 자동으로 재전송하지 않는다. 시간 초과 전에 서버가 요청을 받았을 수 있다.
- 미검수 단위·실패·미해결 지적이 있으면 `partial`이다. 다시 호출하면 현재 유효한 성공만 재사용하고 미검수 단위를 처리한다. 지침 3·4·5에서는 같은 단위·내용·정책 조합의 마지막 결과와 현재 확인 요청의 범위·지문(`check_set`)까지 대조한다. 실행 한도나 단위 선택만 바꾸면 기존의 유효한 성공을 재사용한다. 제공자·주소·모델·모델 옵션·출력 토큰 상한·검수 지침·렌더 배율은 정책에 포함된다.
- 새 지적은 `stored.snapshot.issues`에 `AI_FINDING`으로, 단위별 결과와 실패 코드는 `stored.snapshot.review_records`에 남는다. 원문과 파싱 결과는 보존한다. 남은 지적을 사람이 처리하려면 아래 수정 파일을 사용한다.

## 열린 지적을 대상별로 확인하기

같은 표의 머리글과 셀처럼 한 화면에서 대조할 수 있는 지적을 함께 읽는다. 현재 열린 지적에는 사람이 처리한 뒤 관련 원문이나 구조가 달라져 다시 열린 지적과 검수 실패도 포함된다. 검수 서비스 호출 없이 저장된 결과로 실행할 수 있다.

```python
from pathlib import Path

from spec_parser.bundle_store import read_bundle
from spec_parser.review.triage import review_cases

bundle = Path(".work/opal-result").resolve()
snapshot = read_bundle(bundle).snapshot
cases = review_cases(snapshot)
print("열린 항목", sum(len(case.issue_ids) for case in cases), "검토 묶음", len(cases))

for case in cases[:10]:
    print(case.pages, case.topics, case.object_ids, case.issue_ids)
```

선택한 지적만 보고 싶으면 검증된 한 문서와 중복 없는 지적 튜플을 `spec_parser.review.triage.group_issues(document, issues)`에 전달한다. 이 호출에서는 처리 여부를 자동으로 걸러내지 않는다.

- 섹션·요소의 전체 대상이 같을 때만 묶는다. 정확한 원문 위치나 글자의 소유자가 모호하면 해당 지적을 따로 남긴다. 페이지를 알 수 없으면 `pages`가 빈 튜플이다.
- 묶음은 열람 단위다. 각 지적의 판단과 수정은 원래 지적 ID와 현재 검수 근거를 사용한다. 묶음 ID로 여러 지적을 한꺼번에 처리할 수 없다.
- 열린 지적이 없어도 미검수 단위나 최종 승인이 남아 있을 수 있다. `spec_parser.review.state_of(snapshot)`으로 상태를, `spec_parser.review.state.evaluate(snapshot).missing_unit_ids`로 미검수 단위를 확인한다.

## 내보낸 검수 답변을 원문별로 대조하기

여러 검토자가 내보낸 `spec-review-feedback-2` JSON 파일을 선택해 같은 원문에 남긴 의견을 비교할 수 있다. 대조에 필요한 것은 신뢰하는 **발행 당시의 항목 목록**, **직접 지정한 답변 파일**, **판본별 현재 저장 묶음**이다. 브라우저 임시 저장소를 읽지 않는다.

1. 발행할 때 확인한 판본별 지적·미판독 칸·별도 원문 질문을 `PublishedItem`으로, 한 화면의 항목을 발행 순서대로 `PublishedList`로 준비한다. 화면과 원본·판독 문서·저장 버전의 지문을 확인한다. 구체적인 필드와 목록 ID 계산식은 [docs/design/01-src/01-spec_parser/06-review/08-feedback/design.md](docs/design/01-src/01-spec_parser/06-review/08-feedback/design.md)에 있다. 답변 파일에는 이 정보를 모두 입증할 자료가 없다.
2. `match_feedback`에 지정한 파일의 절대경로, 발행 목록, 판본 식별자별 현재 묶음 경로를 전달한다. 같은 판은 한 번만 읽는다. 현재 묶음이 없는 판은 사전에 넣지 않는다.
3. 한 번에 받은 결과 전체를 `summarize_feedback`에 넘긴다. `render_feedback`으로 만든 문자열을 새 UTF-8 HTML 파일에 저장하면 웹 서버 없이 브라우저에서 열 수 있다.

```python
from pathlib import Path

from spec_parser.review.feedback import PublishedList, match_feedback
from spec_parser.review.feedback_html import render_feedback
from spec_parser.review.feedback_report import summarize_feedback


def write_report(
    files: tuple[Path, ...],
    publications: tuple[PublishedList, ...],
    current_dirs: dict[str, Path],
    output: Path,
) -> None:
    matched = match_feedback(files, publications, current_dirs)
    report = summarize_feedback(matched)
    html = render_feedback(report)

    with output.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(html)

    print("유효 행", report.counts["rows"], "대상", report.counts["targets"])
    print("의견 충돌", report.counts["conflict"], "제외 파일", report.counts["excluded_files"])
```

| 보고서에서 볼 항목 | 해석 방법 |
| --- | --- |
| 제외 파일 | 발행 근거나 파일 형식을 입증하지 못한 입력이다. 파일명·행·필드와 사유를 확인한다. 해당 파일의 앞선 정상 행도 집계에서 빠진다. |
| 대조 차단·재확인·기처리 | 발행 때의 의견은 유효하다. 현재 묶음을 읽었는지, 원본·버전·지적 지문·칸 상태가 달라졌는지 확인한다. 기처리된 지적은 다시 닫지 않는다. |
| 중복·의견 충돌 | 같은 판·같은 항목의 선택과 답변, 메모가 모두 같으면 한 의견으로 세고 모든 출처를 남긴다. 메모만 다른 충돌도 따로 찾을 수 있다. |
| 수정 검토 | 현재 근거와 일치하고 의견 충돌이 없는 지적이나 칸에서 구체적인 선택·직접 답변이 있는 경우다. 원래 의견의 의도와 수정 필요성은 사람이 확인한다. |

출처를 선택하면 그 파일의 의견이 있는 항목을 모아 보여 준다. 같은 항목의 다른 의견도 함께 보인다. 표시되는 항목 수는 제출된 유효 답변의 범위다. 미제출·보류·메모만 있는 항목과 원문 질문은 자동 처리하지 않는다. 전체 입력 경로는 보고서에 넣지 않지만 원문 근거, 파일명과 메모를 포함하므로 로컬에서 보관한다.

이 과정은 저장 묶음과 입력 파일을 바꾸지 않는다. 외부 검수나 수정·승인을 실행하지 않으며, 필수 검수와 사람의 최종 승인 조건은 그대로다.

## 저장 전에 수정안 미리 보기

한 번에 한 판의 변경 전체를 검사한다. 실제 저장본이나 사람의 승인 기록을 바꾸지 않고, PDF·PNG 생성이나 외부 검수도 시작하지 않는다. [src/spec_parser/review/preview.py](src/spec_parser/review/preview.py)의 미리보기와 기존 수정 호출은 수정 파일 복원·후보 계산·재생성 영역 선택을 공유한다.

### 이미 작성한 수정 파일 확인

```python
from pathlib import Path

from spec_parser.review.preview import preview_file
from spec_parser.review.preview_html import preview_sections, render_preview
from spec_parser.types import CorrectionError, StoreError

bundle = Path(".work/opal-result").resolve()
correction = Path(".work/page-correction.json").resolve()

try:
    result = preview_file(bundle, correction)
    print("기준 버전", result.snapshot_id, "수정안 지문", result.sha256)
    print("해결 예정", len(result.resolved), "다시 열림", len(result.reopened))

    for section in preview_sections(result):
        print(section.title, section.hint)

        for row in section.rows:
            print(*row, sep=" | ")

    html = render_preview(result)
except (CorrectionError, StoreError) as error:
    print(error.code, error.details)
```

- `render_preview`는 외부 파일과 스크립트를 요구하지 않는 HTML 문자열을 반환한다. `preview_sections`는 같은 내용을 표 제목·열 이름·행으로 제공한다. 결과를 버리면 미리보기를 취소할 수 있다.
- `preview_file(bundle, correction, expected_sha256=result.sha256)`로 원래 바이트와 현재 판을 다시 검사한다. 공백만 달라도 입력이 바뀌면 `FILE_CHANGED`, 현재 버전이 다르면 `STALE_SNAPSHOT`으로 멈춘다. 처음 한 번의 조회 이후에는 파일과 저장본이 달라질 수 있다.
- 메모리의 요청은 `preview_corrections(base, data)`로 확인한다. `base`는 `read_bundle`로 연 현재 묶음이며 `data`는 표준 수정 파일의 UTF-8 바이트다. 한 요청이라도 틀리면 전체 미리보기가 실패한다.

### 대조한 검수 의견에서 작성

[위 대조 절차](#내보낸-검수-답변을-원문별로-대조하기)에서 사용하는 답변 경로 `files`, 발행 목록 `publications`, 현재 저장본 경로 `current_dirs`를 준비한다. `write_report` 안에서 만든 보고서는 지역 변수이므로 별도로 호출할 때는 다음과 같이 같은 입력으로 대조한다.

```python
from spec_parser.review.feedback import match_feedback
from spec_parser.review.feedback_report import summarize_feedback

report = summarize_feedback(match_feedback(files, publications, current_dirs))
```

화면에서 고른 항목, 채택할 의견, 실제 원문에서 확인한 조각과 이유를 각각 명시한다. 다음 함수의 번호는 1부터 센다. 이 예는 미판독 칸을 빈칸으로 직접 확인한 경우에만 쓴다.

```python
from spec_parser.bundle_store import read_bundle
from spec_parser.review.draft import DraftChoice, preview_feedback
from spec_parser.review.preview_evidence import evidence_options
from spec_parser.review.preview_html import render_preview


def preview_empty(report, current_dirs, target_no, opinion_no, proof_no, actor, reason):
    if min(target_no, opinion_no, proof_no) < 1:
        raise ValueError("대상·의견·근거 번호는 1부터 셉니다.")

    target = report.targets[target_no - 1]
    ref = target.item.ref
    base = read_bundle(current_dirs[ref["slug"]])
    parts = evidence_options(base.snapshot, ref["id"])
    choice = DraftChoice(
        target.scope, ref["id"], target.opinions[opinion_no - 1],
        "empty", reason, (parts[proof_no - 1],),
    )
    result = preview_feedback(base, report, ref["slug"], actor, (choice,))

    return render_preview(result)
```

| 사람이 확인한 내용 | 요청 방법 |
| --- | --- |
| 미판독 칸이 실제로 비어 있음 | `empty`를 지정한다. 같은 표의 여러 칸을 한 번에 선택하면 표 객체 하나를 교체하고 지적은 각각 처리한다. 다른 칸과 기존 원문 조각을 유지한다. |
| 일반 지적이 오판임 | `rejected`와 직접 확인한 이유·근거를 제공한다. 현재 구조가 미확정이거나 자료 생성 실패가 남아 있으면 기각할 수 없다. |
| 원래 내용을 수정해야 함 | `fixed`와 전체 객체의 `changes`를 함께 전달한다. 같은 표를 직접 변경할 때는 그 표의 모든 수정 사항을 해당 요소 한 개에 합친다. |
| 충돌·보류·별도 질문 | 충돌은 채택할 의견을 직접 고른다. 보류·추가 대조·메모만 있는 의견과 별도 원문 질문은 처리로 바꾸지 않는다. |

[src/spec_parser/review/draft.py](src/spec_parser/review/draft.py)의 `draft_corrections`는 형식과 의견 선택을 확인한 초안을 구성한다. `preview_feedback`은 후보 전체와 원문 근거까지 검사하고, `preview`에 결과를, `origins`에 선택한 문구·파일명·행·지문을 남긴다. 수정 파일에는 다섯 필드만 들어간다. 출처와 메모는 처리 이유로 자동 복사하지 않는다.

### 결과를 읽는 방법

- **현재와 예상**에서 처리할 지적, 계속 열린 지적, 다시 열리거나 새로 생긴 지적을 구분한다. 그림을 다시 만들어야 해결되는 처리와 과거 검수 실패 표시의 만료는 일반 해결 건수에서 제외한다.
- **검수 영향**에서 관련된 다른 쪽과 검수 기록 재사용 여부를 확인한다. 기존 승인이 해제되는지와 새 세대가 필요한지도 따로 보여 준다. 실제로 자료가 생성됐거나 승인됐다는 의미는 없다.
- **내용과 근거**에서 표 좌표·객체의 변경 전후와 지적별 지문을 확인한다. 해당 지적의 원문 조각을 기준 PDF와 대조한다. 근거가 부족하면 보류하고, 근거가 판단을 뒷받침하는지는 사람이 확인한다.
- **입력 확인**에서 원래 숫자의 타입을 보존한다. 예를 들어 `300.0`을 `300`으로만 바꿔 지문은 달라져도 기존 저장 절차가 게시를 생략할 경우 `UNPUBLISHED_DIFFERENCE`로 알린다.

미리보기 자체에는 저장 동작이 없다. 사람이 확인한 결과를 그대로 저장하려면 다음 절의 작업 사본 절차를 사용한다.

## 확인한 수정안을 작업 사본에 반영하기

[src/spec_parser/confirmed.py](src/spec_parser/confirmed.py)는 원본을 보존한다. 원본을 처음 복제할 때만 `create_working_copy`를 호출한다. 대상 폴더의 부모가 있어야 하며 이미 있는 폴더는 덮어쓰지 않는다. 원본과 연결된 과거 세대, 그때의 영역 자료까지 복사한다. 복사에 실패하면 새 경로에 일부 파일이 남을 수 있다. 실패한 폴더를 작업용으로 재사용하지 않는다.

```python
from pathlib import Path

from spec_parser.confirmed import apply_confirmed, correction_bytes, create_working_copy, recheck_application
from spec_parser.review.preview import preview_file
from spec_parser.review.preview_html import render_preview


def prepare_copy(original: Path, working: Path, correction: Path):
    create_working_copy(original, working)
    preview = preview_file(working, correction)

    return preview, render_preview(preview)


def save_confirmed(original: Path, working: Path, correction: Path | bytes, preview, *, confirmed: bool):
    return apply_confirmed(working, correction, preview, original_dir=original, confirmed=confirmed)
```

1. 절대경로인 원본, 새 작업 사본, 수정 JSON을 `prepare_copy`에 전달한다. 기존 사본을 계속 사용한다면 사본에서 `preview_file`만 새로 호출한다.
2. 작업 사본의 **경로·판본·세대·버전**과 입력 파일의 내용·지문, 수정자, 변경할 위치, 처리 이유와 원문 근거, 다시 검수할 범위를 함께 확인한다. 의견으로 작성했다면 사본의 현재 버전으로 `preview_feedback`을 호출하고 `render_preview(result)`로 선택한 의견과 출처도 확인한다.
3. 이 요청을 명시적으로 확인한 경우에만 `save_confirmed`에 같은 대상과 결과, `confirmed=True`를 전달한다. 직접 지정한 JSON은 **같은 파일 경로**를 전달한다. 의견에서 만든 결과는 `correction_bytes(result.preview)`와 `result.preview`를 전달한다. `confirmed=False`이면 파일을 열기 전에 취소된다.
4. 반영 시점에 사본이 원본에서 이어졌는지와 기준 버전·수정안 전체를 다시 검사한다. 파일은 한 번 읽은 바이트로 대조하고 후보를 만든다. 공백 하나라도 달라진 파일과 오래된 요청은 다시 미리 본다. 재생성이 필요한 PDF·PNG 중 하나라도 실패하면 새 세대를 게시하지 않는다.

| 반환값의 `status` | 의미와 다음 행동 |
| --- | --- |
| `cancelled` | 사용자가 취소했다. 사본을 읽거나 쓰지 않았다. |
| `not_published` | 미반영이다. `outcome.error`에서 입력·근거·버전·잠금·자료 생성 오류 등을 확인하고 새 요청을 준비한다. |
| `unchanged` | 내용과 생성 요청에 변화가 없어 기존 세대를 확인했다. |
| `published` | 다시 연 현재 세대의 ID·원본·내용·자료·검수 상태가 예상과 일치했다. 같은 영역의 명시적 재생성도 한 세대를 만든다. |
| `unknown` | 현재 상태를 확정할 수 없다. `recheck_application(result.receipt)`로 읽기만 한다. 예상한 결과나 직전 기준을 확인할 때까지 다시 제출하지 않는다. |

`receipt`에는 사본 경로, 이전·예상 ID와 예상 세대, 원본과 수정안 지문, 예상 상태가 있다. 예상 ID에는 부모 세대, 전체 문서와 지적·처리·검수·승인, 자료 목록과 파일 지문이 반영된다. 확인 시점에 후속 세대만 보이면 이번 요청의 결과는 미확인으로 남긴다. 예상 내용이 일치해도 어느 프로세스가 저장했는지까지 식별할 수는 없다. 실제 재검수나 승인을 실행하지 않는다. `outcome.outcome`이 `partial`이면 지적이 남아 있으며 `ok`여도 미검수 단위가 남을 수 있다.

## 같은 그림의 지적을 함께 확인하기

`figure_cases`는 한 그림에 종류·미확정 구조·캡션 누락·문자 방향 지적이 함께 있을 때 직접 확인할 후보를 보여 준다. 다른 본문이나 표와 원문을 함께 쓰거나 근거가 충돌하는 사례, 사람이 이미 처리한 항목, 작은 장식과 코드 상자는 별도로 검토한다. 독립된 주석 표식이 한 줄에 있거나 제목 없는 상자에 표의 열 이름이 있으면 원래 표와 그림의 관계를 먼저 본다. 서로 다른 원문 번호의 글자가 반복해서 겹친 경우에도 개별 줄의 내용을 먼저 확인한다. 후보에 포함돼도 지적은 모두 열린 상태다.

1. 현재 작업 사본에서 `base = read_bundle(working)`과 `rows = figure_cases(base.snapshot)`을 실행한다. 각 후보의 `region`과 `captions`에 적힌 원문 위치, 앞뒤 쪽, 그림 안의 `interior`와 `orientations`를 함께 확인한다. `case.issue_ids`에는 이번 선택으로 처리할 모든 지적이 들어 있다.
2. 독립된 그림 하나이고 내부 글자가 별도 본문이 아닐 때만 해당 그림을 선택한다. 같은 판의 여러 그림을 함께 처리할 수 있다. 글자를 따로 옮겨야 하거나 표·코드·정의문이 따로 읽혀야 하면 보류한다. 같은 쪽에서 확인한 그림은 가능하면 한 번에 반영한다. 나중에 그 쪽의 다른 내용을 바꾸면 앞서 처리한 지적이 다시 열릴 수 있다.
3. 원문의 캡션과 같으면 `"printed"`, 연결된 캡션이 없고 실제로도 인쇄된 캡션이 없다고 확인했으면 `"absent"`로 지정한다. `grid_count`가 양수인 경우에는 내부 격자가 전부 그림의 일부인지 별도로 확인한다. 기존 선택을 다른 후보나 다른 판에 재사용하지 않는다.

```python
from spec_parser.bundle_store import read_bundle
from spec_parser.review.figure_cases import figure_cases
from spec_parser.review.figure_draft import FigureChoice, draft_figures
from spec_parser.review.preview import preview_corrections
from spec_parser.review.preview_html import render_preview


def choose_figure(row, *, as_figure, caption, grids_checked, reason):
    return FigureChoice(row.case.id, row.binding, as_figure, caption, grids_checked, reason)


def prepare_figures(base, choices, *, actor):
    data = draft_figures(
        base, tuple(choices), expected_snapshot_id=base.snapshot_id, expected_generation=base.generation, actor=actor,
    )
    preview = preview_corrections(base, data)

    return data, preview, render_preview(preview)
```

- `as_figure`는 그림으로 직접 확인한 경우에만 참이다. `grids_checked`는 내부 격자가 있고 모두 확인했을 때 참이며 격자가 없으면 거짓이다. 판단 근거인 `reason`과 수정자 `actor`를 직접 지정한다.
- 후보의 `row.region`, `row.caption`, `row.asset_id`를 `preview.changes`의 요소와 대조한다. 바뀌지 않은 자산 ID는 변경 필드 표에 표시되지 않는다. 미리보기에서 내부 문자 근거와 쪽의 제외 영역, 처리 이유 및 재검수 범위를 확인한다. 방향을 읽을 수 없던 글자를 그림 내부로 분리하고 원래 문자와 위치를 근거에 보존한다. 없는 캡션의 지적만 기각한다. `preview.reopened`에 지적이 있으면 원문과 이전 처리 근거를 다시 대조한다. 이미 확정한 그림의 오래된 판단을 이번 선택으로 이어 쓰지 않는다.
- 일부 선택이 어긋나면 전체 작성을 중단한다. 사본이 바뀌면 현재 후보를 다시 읽고 선택한다. 확인 후에만 위의 `save_confirmed(original, working, data, preview, confirmed=True)`를 호출한다. 이 절차로 검수 실행이나 최종 승인이 이뤄지지 않는다.

## 주석 한 줄의 문자 방향 확인

SPDM의 otherName 정의 예시에는 한 줄 안의 기울인 글자가 각각 방향 지적을 가질 수 있다. 아래 함수는 현재 확인할 수 있는 주석 줄을 구해 사람이 원문과 일치한다고 명시한 줄만 수정안에 담는다.

1. `comment_lines(base.snapshot)`으로 줄을 찾는다. `row.region`과 `row.caption`으로 원래 쪽에서 예시 전체를 확인하고 `row.bbox`에 해당하는 한 줄을 왼쪽부터 읽는다.
2. `row.text`와 원래 주석의 글자·순서·공백이 일치하고 방향 수정이 필요 없을 때만 그 줄을 선택한다. 줄의 일부라도 모호하면 보류한다. `row.letters`에 각 문자의 지적 ID와 원래 위치가 있다.
3. 직접 확인한 줄들만 같은 사본에 묶어 미리 본다. 기존 결정을 덮어쓰거나 다른 판에 복제하지 않는다.

```python
from spec_parser.review.comment_draft import CommentChoice, draft_comments
from spec_parser.review.comment_lines import comment_lines
from spec_parser.review.preview import preview_corrections
from spec_parser.review.preview_html import render_preview


def choose_comment(row, *, matches_left_to_right, reason):
    return CommentChoice(row.letters[0][0], row.binding, matches_left_to_right, reason)


def prepare_comments(base, choices, *, actor):
    data = draft_comments(
        base, tuple(choices), expected_snapshot_id=base.snapshot_id, expected_generation=base.generation, actor=actor,
    )
    preview = preview_corrections(base, data)

    return data, preview, render_preview(preview)
```

기각 대상은 선택한 줄의 문자 방향 지적이다. 각 글자의 원문 조각과 방향 미상 기록을 보존한다. 예시 상자의 미확정 종류와 구조, 본문·코드 표기는 따로 확인한다. 수정안과 영향을 보고 명시적으로 확인한 경우에만 위의 `save_confirmed(original, working, data, preview, confirmed=True)`를 사용한다.

## 자동 해소에 이의가 있을 때

표본이나 검수 내역에서 원문과 맞지 않는 판독을 발견하면 지적 ID 한 건을 선택해 다시 검토하도록 요청할 수 있다. 현재 작업 사본의 저장 ID와 원문 근거를 확인한다. 아래 함수는 수정안과 미리보기를 만들며 저장하지 않는다.

```python
from pathlib import Path

from spec_parser.bundle_store import read_bundle
from spec_parser.review.draft import draft_recheck
from spec_parser.review.preview import preview_corrections
from spec_parser.review.preview_html import render_preview


def prepare_recheck(working: Path, issue_id: str, *, actor: str, reason: str):
    base = read_bundle(working)
    data = draft_recheck(base, issue_id, actor=actor, reason=reason)
    preview = preview_corrections(base, data)

    return data, preview, render_preview(preview)
```

- 요청자와 사유를 직접 입력한다. 각각 문자나 숫자가 필요하다. 보이지 않는 채움 문자만 입력하거나 표시 방향을 바꾸는 문자를 포함하면 거부한다.
- 미리보기에서 대상·근거·이유와 승인 해제를 확인한 뒤 반영을 결정했을 때만 위의 `save_confirmed(original, working, data, preview, confirmed=True)`를 호출한다. 원문 변경이나 다른 종류의 처리와 섞지 않는다.
- 반영하면 해당 지적은 사람이 다시 확인할 목록에 남는다. 다른 지적의 유효한 대조 응답은 유지된다. 단, 연결된 상·하위 표처럼 다시 열린 지적과 충돌하는 대상은 자동 해소가 함께 보류될 수 있다. 미리보기에서 영향을 받는 지적을 모두 확인한다. 자동 해소에 대한 기존 검수 의견은 `AUTOMATIC_RECHECK`로 구별하므로 그대로 기각이나 수정으로 반영하지 않는다.

## 사람의 수정 반영

기존 `apply_corrections`는 수정 파일을 바로 반영한다. 위의 미리보기 대조와 원본·사본 분리는 이 호출에 자동으로 적용되지 않는다.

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

## 작업 사본의 검수 현황과 다음 작업

[src/spec_parser/review/handoff.py](src/spec_parser/review/handoff.py)는 작업 사본을 다시 열어 현재 상태와 바로 앞 세대를 대조한다. 원본과 같은 세대이거나 변경 없는 반영의 확인 정보를 넘기면 같은 세대를 기준으로 삼는다. 조회와 [src/spec_parser/review/handoff_view.py](src/spec_parser/review/handoff_view.py)의 HTML 생성은 파일을 쓰거나 외부 검수·승인을 요청하지 않는다.

```python
from pathlib import Path

from spec_parser.review.handoff import review_handoff
from spec_parser.review.handoff_view import handoff_sections, render_handoff


def read_next(original: Path, working: Path, *, receipt=None, slug=None, publications=()):
    report = review_handoff(original, working, receipt=receipt, slug=slug, publications=publications)

    return report, handoff_sections(report), render_handoff(report)
```

- 방금 확인한 `published` 또는 `unchanged` 결과는 `receipt=result.receipt`로 조회한다. 그 뒤 세대가 바뀌면 이전 요청과 연결하지 않는다. 현재 현황만 새로 보려면 확인 정보를 생략한다. `unknown`은 먼저 `recheck_application`으로 확인한다.
- `report.current`에 문서 상태와 지문, 열린 지적과 미검수 단위가 있다. `report.issues`는 일반 지적을 계속 열림·다시 열림·새로 열림·더 이상 열려 있지 않음·자동 해소로 나눈다. 자동 해소 목록은 `report.current.automatic_issue_ids`로도 볼 수 있다. 검수 실패는 열린 지적과 미검수에 함께 포함되며 `report.units`에서 실패 코드를 확인한다. 이전 실패가 사라져도 새 성공이 보장되지는 않는다.
- 단위 ID·내용·검수 정책이 일치하는 성공만 유효하다. 수정이나 재검수로 승인 근거가 바뀌면 현재 세대의 상태를 다시 확인한다. 원문을 외부에 전송하는 검수와 사람의 최종 승인은 각각 별도로 요청한다.
- 발행 당시의 판본 식별자 `slug`와 출처를 확인한 `PublishedList` 튜플 `publications`를 함께 넘기면 발행한 원문 질문과 관련 지적의 현재 상태도 표시한다. 원문 질문 목록을 포함해야 한다. 둘 다 생략한 경우 `report.questions`는 `None`이고, 대조한 판본의 질문이 0건이면 빈 튜플이다. 질문을 답변으로 간주하거나 승인 조건에 더하지 않는다.
- 두 번째 반환값은 화면에 쓸 표이고 세 번째는 오프라인 HTML 문자열이다. 보고서에는 판본의 원문·지적·질문과 승인자 이름이 포함될 수 있어 로컬에서 보관한다. 보고서에 표시된 저장 ID가 지금 검토하는 버전과 일치하는지 확인한다.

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
- SPDM의 요청자·응답자 사이에 이름이 대응하는 메시지와 양쪽 화살촉이 있으면 캡션이 없어도 흐름도를 보존할 수 있다. 세션 단계는 범례와 양방향 화살표를 별도로 확인한다. 원문의 회전 주석을 보존하고 캡션이 모호하면 판정을 보류한다. 분할 전송 예제에서는 각 상자와 화살촉 위치, 핸들, 요청과 응답의 순서 번호를 대조한다. 분할 전송 표제가 따로 남으면 앞 문단의 그림 번호와 원문 여백 번호, 바로 이어진 흐름도의 이름을 확인해 같은 쪽 또는 다음 쪽 그림에 붙인다. 확인 응답의 가변 길이 필드가 다음 쪽에 혼자 놓이면 반복 머리글과 바이트 위치, 앞뒤 필드 설명까지 확인한다. 분할 수신 요청·응답 표는 코드값과 바이트 필드 전체가 대응하는 경우에만 별도의 제목과 연결한다.
- 본문에 삽입된 고정폭 식별자 때문에 갈라진 행은 양쪽 공백·글꼴·좌표가 맞을 때 다시 연결한다. 공백만 있는 줄도 보존하며, 읽기 순서를 비교할 비공백 줄이 두 개 이상인 경우에 다단 검토 지적을 남긴다. 고정폭 이름에 붙은 공백이 다른 글꼴로 찍히거나 글자 끝을 조금 덮는 경우는 같은 행의 일반 어절 여섯 곳 이상에서 같은 간격을 확인한다.
- 북마크와 같은 단어가 같은 쪽에 여러 번 나올 때 번호별로 하나뿐인 인쇄 제목과 표·문장 속 이름을 구분한다. 번호가 달라도 같은 제목을 쓸 수 있다. 나머지 이름의 위치가 모두 확인된 경우에만 각 번호 제목에 해당 북마크를 연결하고 다른 원문은 그대로 남긴다. 한 행에 이름이 여러 개 있거나 양쪽 맞춤으로 단어가 떨어진 경우에도 실제 인쇄 기준선과 문자 번호, 이름 양옆 문구를 대조한다. 이름이 줄 끝이나 다음 줄 처음에 있으면 앞뒤 행의 폭·들여쓰기와 문장의 흐름도 확인한다. 표 안의 이름 뒤 공백만 옆 빈칸에 찍힌 경우에도 두 칸의 원문을 보존한다. 셀 후보가 빠졌을 때는 다른 행과 열의 좌표 및 실제 원문 네 변이 한 칸을 뒷받침하는지 확인한다. 굵지 않은 번호 제목은 같은 쪽 상위 절과 같은 단계의 다른 제목들이 일관되게 정렬되고 동명 후보가 모두 앞선 표 안에 있을 때 구분한다.
- 같은 장을 가리키는 두 북마크 중 하나가 목차 행에 연결되어 있으면 점선과 끝의 인쇄 쪽 번호를 실제 본문 제목과 대조한다. 대응이 유일하면 목차 쪽의 보조 단서에 그 북마크를 보존한다.
- 목차가 다음 쪽까지 이어지면서 작은 대문자와 절 번호 이미지가 여러 줄로 나뉘면 가로 위치를 원문 순서와 대조한다. 모든 행이 실제 인쇄 쪽 번호·북마크와 맞고 번호 이미지가 하나씩 대응할 때만 원래 줄을 목차에 보존한다.
- 절 제목과 바로 아래 표의 이름이 같으면 두 제목 사이의 표 참조, 글꼴 크기, 실제 격자와의 간격을 대조한다. 둘의 역할이 확인되면 원래 번호 제목에 절을 연결하고 표 제목은 캡션 후보로 보존한다.
- 세션 단계 그림에서 두 줄로 적힌 Secure Session의 마지막 단어가 절 제목과 같아도 실제 캡션과 참여자, 범례와 표식의 좌표가 일치하면 절을 하나로 유지한다.
- 패킷 그림 옆의 이름이 절 제목과 같아도 번호와 그림 제목, 두 줄로 나뉜 머리부 표식과 격자 경계를 함께 대조한다. 도해 표식 자체는 그림 판독에 남긴다.
- 부록 제목의 마지막 단어가 다음 줄로 넘어간 경우 같은 쪽의 북마크와 두 줄의 서체·좌표·원문 순서를 확인한다. 모두 맞으면 둘째 줄까지 한 제목에 담고 그 다음 본문과 구별한다.
- 사건 이름만 굵게 인쇄한 A·B·C 목록은 세 항목의 순서와 뒤에 이어지는 설명의 들여쓰기를 확인한다. 마지막 이름이 길더라도 부록 C나 그림 캡션으로 분류하지 않는다.
- 표나 그림을 인용하면서 번호가 다음 줄로 넘어가면 양쪽 행의 원문 문자 순서와 설명 동사 앞의 간격을 확인한다. 참조문의 번호가 새 절이 되어 뒤의 표까지 잘못 묶이는 것을 막는다.
- 서명 계산의 해시 설명과 응답자의 순서 있는 동작은 번호·점의 간격과 위아래 줄의 원문 순서를 대조한다. 명시적 제목을 보호하고 절차에 속한 번호는 그 절의 목록으로 남긴다.
- NVMe Base의 장치 설정 변경 조건이 쪽을 넘어가면 두 조건과 하위 항목의 들여쓰기·문자 순서, 실제 제목과 목차를 대조한다. 목록 번호가 서론의 장 번호와 겹쳐도 각각의 소속 절을 유지한다.
- NVMe Base에서 표 바깥의 변경 막대가 한 셀 안의 밑줄·취소선과 같은 범위를 가리키면 표에 해당 좌표를 보존한다. 원래 참조 문구와 두 표시도 셀에 남기며 새 문구를 임의로 고르지 않는다.
- 같은 표의 다른 행에 안쪽 표가 있어도 변경 표시의 소속을 대조한다. 안쪽 표를 포함하는 셀과 세로 범위가 닿거나 안쪽 표가 미확정이면 여백 표시를 별도 검토 대상으로 남긴다.
- NVMe Base의 마지막 줄 밑줄이 추출된 셀 경계를 넘어가면 인쇄된 표 밑변과 여백 막대의 끝을 대조한다. 일치할 때만 변경 근거를 보존하고 기존 셀의 내용과 표 위치를 유지한다.
- 같은 그림을 두 번 가리키는 변경 표시가 한 셀에서 두 줄에 걸치면 밑줄과 취소선이 나뉜 세 위치를 원문과 대조한다. 번호가 다르거나 한 줄의 일부만 확인된 경우에는 여백 막대를 따로 남긴다.
- NVMe Base의 PRP 항목·목록 표에 딸린 세 눈금과 비트 위치를 두 열의 머리행으로 복원한다. 머리행 확인은 검토 목록에 남기고 원래 표제·본문·목록 가운데의 병합 칸을 유지한다.
- 전력 제한을 설정·변경·해제하는 예시에서는 두 표 사이의 호스트 설정 설명을 원래의 세로 병합 칸으로 보존한다. 바뀐 전력값을 나타내는 화살표와 종류 확인은 검토 대상으로 남긴다. 인쇄된 빈 칸에 값을 넣거나, 사례가 쪽을 넘겼을 때 양쪽을 임의로 잇지 않는다.
- NVMe Base의 완료 큐 레이아웃에서 분리된 비트 번호와 다섯 눈금을 표 머리행으로 읽는다. 마지막 명령 식별자 칸이 검출되지 않으면 나뉜 인쇄 선과 본체 전체 문구를 확인한다.
- SPDM의 측정 로그 항목 표가 긴 행 앞에서 다음 쪽으로 넘어가면 인쇄된 구분선까지 남은 높이와 실제 행 높이를 비교한다. 표제·바이트 위치·여백 번호와 모든 칸의 인쇄 순서가 이어질 때 두 쪽을 한 표로 보존한다.
- SPDM 협상 요청의 큰 필드가 다음 쪽으로 넘어가면 두 쪽의 실제 열 위치와 표제, 열 개 필드의 이름·바이트 수·위치를 확인한다. 행 높이가 앞쪽의 남은 높이를 넘고 원문이 이어지면 한 표에 보존한다.
- NVM Command Set의 이름공간 식별 표에서 설명 칸의 비트 표가 한 격자로 잡히면 바깥 네 열과 안쪽 두 열을 분리한다. 원문 겹선·바이트 위치·비트 범위와 포함된 값 표가 함께 확인될 때만 적용한다.
- NVMe Base의 컨트롤러 식별 표에서 펌웨어 갱신 능력 설명에 비트 표가 들어 있으면 각 표의 아래 겹선과 필드 배정을 확인한다. 바깥 설명과 7번부터 0번까지의 비트 표를 나누고 설명 끝 공백의 위치를 유지한다.
- NVMe Base의 Format NVM 완료 사건과 Set Controller State 설명 안에서 표 경계가 붙어 보이면 실제 선과 글자 순서를 대조한다. 상태 비트와 순서 값이 각각 어떤 설명에 속하는지 유지한다.
- Format NVM 완료 사건 표의 뒤쪽에서 상태 정보 설명에 비트 이름이 섞인 경우 겹선과 문자 위치를 대조한다. 설명만 세 칸으로 잡힌 곳에서 15:1과 0을 각각 상태와 단계 태그 옆의 원래 비트 열에 배정한다.
- NVMe Base의 설정 표와 NVMe-MI의 관리 명령 응답 설명 표가 쪽을 넘길 때 열 경계가 쪽 번호 구분선과 한 도형으로 묶이는 경우가 있다. 두 쪽의 같은 표제와 머리, 양쪽 표의 모든 인쇄선 및 각 칸의 원문 배치가 맞을 때만 열 위치를 되찾고 반복 머리는 원문 근거로 남긴다.
- 마지막 열의 본문이 모두 세로 병합된 5열 표에서 Objective 머리만 검출되지 않으면 양쪽의 세로 병합과 다섯 머리, 배경과 테두리를 확인해 원래 글자를 읽는다.
- NVMe-MI에서 PCIe 명령 요청 설명 표가 이어질 때 첫 열의 Bytes가 빠지면 앞뒤의 표제와 머리 위치, 두 쪽의 인쇄 격자와 바이트 범위를 확인한다. 인쇄된 글자가 분명하면 뒤쪽 표의 빠진 한 칸을 원문에서 읽는다.
- NVMe Base의 `Command Dword 0`에서 설명과 값 표가 섞인 경우 실제 테두리와 비트 범위를 대조해 PSDT와 FUSE의 두 표를 각각 설명 칸에 연결한다. 두 줄로 갈린 비트 번호는 원문 숫자를 이어 읽고 맨 아래의 작은 공백은 위치 근거로 남긴다.
- SPDM의 한 바이트와 두 바이트 표기 예시에서는 `Example`과 설명, 실제로 인쇄된 모든 바이트·비트 번호를 함께 확인한다. 글씨가 커도 부록 A로 구분하지 않는다. 뒤의 그림을 소개하는 문장이 앞 표에 붙지 않도록 같은 쪽의 실제 굵은 캡션과 반복된 참조 문구를 대조한다.
- 제목을 인용한 뒤 shows, describes, illustrates, defines로 설명을 잇는 줄은 실제 여백 숫자 또는 같은 쪽의 굵은 제목과 대조한다. 인용의 끝과 동사 사이에서 표시용 공백과 글꼴도 확인해 문장이 앞 표에 캡션으로 붙지 않게 한다.
- SPDM 그림에서 두 기호 S의 아래첨자 2와 3이 각각 한 글자짜리 줄로 나뉘어도 각 기호의 테두리와 실제 문자 순서를 대조한다. 서로 다른 기호가 새 절을 만들지 않도록 한다.
- SPDM 인증서 모델의 연결도는 세 열의 상자·화살표와 표제 위치가 일치할 때 한 그림으로 저장한다. 직전 쪽 끝의 굵은 표제와 본문에서 그림을 소개하는 문장을 구별하고, 아래에 표제가 인쇄된 판본도 원래 위치로 추적할 수 있다.
- SPDM 측정 로그 예시에서 두 응답과 열한 항목을 잇는 선을 그림에 함께 남긴다. 표로 인식된 두 영역과 각 칸의 원래 좌표도 그림의 근거에서 확인할 수 있다.
- 측정 로그의 검증 예시는 두 열의 큰 상자들과 안쪽 상자로 향하는 화살표, 아래 비교 문구·설명을 대조한다. 이들을 한 그림 안에서 원문 위치에 보존한다.
- SPDM 이벤트 흐름도는 참여자와 메시지, 화살촉이 맞는지 확인한다. 한 글자씩 기울어진 띠와 세로 말줄임표는 위치와 순서를 대조하고 원래 방향으로 그림에 남긴다.
- 부록 A가 실제로 인쇄된 쪽과 제목을 대조해 앞쪽의 일반 문장을 구별한다. 대문자 A로 시작해도 서술어가 있는 본문이나 다음 항목을 소개하는 문장이면 기존 절에 둔다. 목차와 북마크가 지시하는 제목은 유지한다.
- 절 번호가 작은 이미지로 인쇄되어 있으면 제목 앞의 위치와 폭을 북마크의 번호 길이와 대조한다. 같은 쪽에 이름이 같은 하위 절 두 개가 나올 때는 실제 상위 제목과 북마크 순서도 맞아야 각각 연결한다. 표 머리글에 이름이 반복되어도 번호 이미지와 표 칸의 근거를 모두 확인한다. 이미지 속 글자를 읽거나 원문에 새 문자를 넣지 않는다.
- NVM Command 1.0a 11쪽의 Fused Operation은 절 제목과 표 안에 모두 인쇄됐다. 2.1.3 번호는 본문 제목에 연결하고 그림 3 오른쪽의 같은 문구는 머리칸으로 유지한다.
- 이미지로 인쇄된 번호는 실제 제목과 북마크가 일치하고 다른 두 쪽에서도 같은 정렬을 확인했을 때 절의 `support`에 `number_image`로 남긴다. `page`와 `bbox`, `image_id`로 원본 PDF의 위치를 찾을 수 있다. 이 번호 이미지에는 별도 그림 파일을 만들지 않는다.
- 이름과 같은 글꼴로 인쇄한 구분 공백도 원문 위치에 보존한다. 문장 사이의 연속 공백이나 글꼴이 바뀌면서 생긴 넓은 간격은 같은 행의 일반 문구 세 곳 이상에서 같은 간격을 확인한다.
- 이름이 문단의 첫 주어이거나 쉼표·마침표·논릿값·덧셈 기호와 붙은 경우에는 문장 전체의 원문을 확인한다. 두 줄에 걸쳐 괄호 안에 이름을 열거한 경우는 쉼표, 괄호와 글꼴을 함께 확인한다.
- 본문 코드 배경에 괄호나 문장부호가 맞닿으면 글꼴과 원문 순서까지 확인해 배경의 여백 때문에 생긴 공백을 뺀다. 원문에 있는 공백은 유지한다.
- 표의 한 열 안에서 코드 배경과 문장부호가 나란히 있는 경우에도 삽입 공백과 실제 공백을 구분한다. 세로로 합친 칸을 포함하며 머리행과 주석·첨자의 별도 판독은 유지한다. 높은 코드 배경에서는 글자 크기 비율과 실제 테두리에 맞닿은 부호를 확인한다.
- 일부 SPDM 판에서 코드 글꼴은 배경이 높게 인쇄된다. Menlo와 DejaVu의 문자 폭·위아래 여백·인쇄 순서와 네 모서리를 대조해 표 안의 필드명과 문장 속 코드를 구분한다. 표가 겹치거나 글자가 칸 경계를 넘거나 주변에 다른 그림이나 선이 있으면 배경 판정을 보류한다. 서명 검증 함수가 줄 끝과 다음 줄 처음에 나뉜 경우 양쪽 배경과 호출 인수 및 설명이 이어지면 한 문장으로 읽는다.
- SPDM 요청 순서 표의 오른쪽 열에서 여러 줄에 걸친 식의 첫 줄만 별도 행으로 잡히면 앞 두 열과 원래 테두리의 행을 확인한다. 같은 행의 요청명부터 마지막 괄호까지 근거가 있는 경우에만 칸을 합친다.
- SPDM 요청 순서 표의 설명에서 `null`의 끝 글자에 칸 경계가 걸려도 글자 중심이 원래 칸 안에 있고 네 줄의 배치와 문구가 확인되면 마지막 글자와 뒤의 쉼표를 보존한다.
- SPDM 요청 순서 표의 세 줄 대입식에는 원본에만 있는 철자와 괄호가 있다. 가운데 배경과 양끝이 같은 칸에서 이어지는지 확인한 뒤에도 인쇄된 표기를 그대로 둔다.
- SPDM 협상 요청의 `Offset` 열에서는 줄바꿈한 `32 + 4*A`와 `32 + 4*A + 4*E`의 숫자·연산자와 두세 줄의 배경을 대조한다. 식을 계산하지 않고 원래 글자와 위치를 유지한다.
- 같은 칸의 여러 줄에 있는 필드 이름이 또 하나의 표로 보이면 이름마다 둥근 테두리와 원문을 대조한다. 별도 격자선이나 코드 칸 안의 다른 설명이 없고 모든 후보가 확인되면 각 이름을 원래 칸에서 읽고 중첩 후보의 위치도 기록한다. 하위 표 후보가 상위 표 왼쪽에 맞거나 이웃 이름과 외곽만 겹친 경우에도 각 배경과 글자를 따로 확인한다. 해시 식이나 메시지 이름이 두 줄로 넘어가면 첫 줄 왼쪽과 끝 줄 오른쪽에 남은 둥근 모서리, 원문 순서와 두 줄의 식을 함께 확인한다. 같은 행에서 필드 사이의 or, 조건절 또는 점이 칸처럼 보일 때에도 이름과 연결어·순번을 대조한다.
- 고정폭 필드 이름과 계산식이 같은 칸에서 줄을 바꾸면 양끝 배경과 인쇄 문자를 확인한다. 가운데 낱말이 더 긴 세 줄짜리 이름도 같은 셀 안의 닫힌 사각형과 원문 순서가 맞으면 표 안에 남긴다.
- SPDM의 `RESPOND_IF_READY` 흐름은 참여자·활동 구간과 네 화살표·시간 설명이 맞으면 한 그림에 담는다. 코드가 인쇄된 앞쪽 제목과 같은 쪽의 백틱이 있는 제목을 구별한다. 그림과 표를 소개하는 문장의 번호와 실제 표제의 번호는 각각 인쇄된 대로 유지한다.
- 문장 안의 코드 두 개와 그 사이 연결어가 가로 세 칸으로 추출되면 코드명·앞뒤 문장·배경선을 확인한다. 실제 격자가 없고 표현이 일치하면 문단에서 이어 읽고 원래 표 후보의 위치를 기록한다.
- 긴 명령어가 다음 줄에서 시작할 때 코드 안쪽 여백 때문에 문단이 나뉘지 않도록 본문과 배경의 왼쪽 끝을 대조한다. 앞줄 끝이 열거라면 두 이름의 배경도 확인한다.
- 표와 그림을 소개하는 문장, 목록을 시작하는 굵은 문구와 번호가 붙은 실제 제목에 코드가 섞이면 여백 번호·서체·원문 순서를 대조한다. 코드가 제목 한가운데 있어도 별도 그림으로 떼지 않는다. 목록은 첫 항목의 들여쓰기와 인쇄 순서를 확인하고 굵은 도입 문구를 독립된 문단으로 보존한다. 도입구가 쪽 아래에서 끝나면 바로 뒤쪽 첫 문자부터 확인하고 표나 이미지 안의 문구는 제외한다. 서명 계산 목록에서 코드 배경이 없는 굵은 문구도 여백 번호와 원문 및 첫 항목이 일치하면 앞 참조문과 분리한다. 굵은 Consolas 이름은 해당 이름의 자폭과 낮은 배경의 네 변·모서리, 인증 방법과 VCA가 모두 맞을 때 표시한다.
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
- NVM Command 1.0 본문에서 전용 글꼴의 검은 점·빈 원·사각형은 들여쓰기와 원문 글자를 확인해 항목마다 나눈다. 표식은 PDF에 기록된 문자를 그대로 쓴다. 항목 안의 긴 문장은 본문 시작점과 원문 순번·간격이 이어질 때 연결한다. 표 안의 기호와 하위 목록 뒤 상위 절차의 지시문은 원래 위치에 남긴다.
- NVM Command 1.0에서 세미콜론 뒤에 독립된 굵은 주석과 조건 목록의 도입문은 서체와 행간·문구로 구별한다. NVM Command 1.0~1.3의 보호 유형 열거 중 줄을 바꾼 `3)`은 앞뒤 문장이 이어지면 하나의 문단으로 유지한다.
- NVM Command 1.0의 논리 블록 초기 상태 표에서 왼쪽 첫 칸에 겹쳐 인쇄된 두 공백의 글꼴이 다르면 여덟 열 제목과 바로 아래 상태의 글자·배치를 확인한다. 두 공백과 아래쪽 빈칸을 그대로 보존하고 머리글 확인 지적을 남긴다.
- NVM Command 1.0 공지면에서 두 링크와 네 소제목의 밑줄을 원문 글자와 대조해 해당 문단에 위치를 남긴다. 회원용 안내의 첫 줄을 본문에 포함하고 비회원 안내와 면책·상표 문단은 인쇄 간격에 따라 분리한다.
- NVM Command 1.0a~1.3 공지의 링크와 제목 밑줄을 실제 글자에 연결한다. 우편 주소는 다섯 줄을 한 문단으로 두고 1.3의 별도 안내문에서 두 항목을 나눠 읽는다.
- NVM Command 1.0~1.0e의 로그 지원 표와 기능 식별자 표 윗변에서 오른쪽으로 조금 더 그어진 끝 획은 원문의 가로선·모서리와 세로선까지 맞으면 해당 표에 위치 근거를 남긴다.
- NVM Command 1.0~1.3의 16·32·64비트 보호 정보 배치도 36개에서 바이트 번호, 비트 눈금, 각 필드의 양끝과 인쇄선을 대조한다. 안쪽 격자와 눈금, 두 줄로 나뉜 그림 제목을 함께 보존하고 그림 종류 확인을 남긴다.
- NVM Command 1.0~1.3의 32·64비트 검사 표와 1.0c 이후 64비트 매개변수 표에서 제목 뒤에 겹친 두 사각형의 여덟 변을 확인해 표의 위치 근거로 보존한다. 표 머리글 확인은 남긴다.
- NVM Command 1.3의 상태 참조 표에서 다음 쪽에 반복된 제목도 각 쪽의 배경을 원래 표에 연결한다. 그림 189와 190의 제목 문구가 같아도 두 번호를 유지한다. 189번의 안표에서는 쪽을 넘어가는 비트 3 설명을 붙이고 190번은 다음 쪽의 새 비트 행을 잇는다. 두 표의 반복 머리와 표제는 각각 원래 위치에 남긴다.
- NVM Command 1.0과 1.0b~1.3의 양쪽에 분수가 인쇄된 수식에서 가운데 등호와 덧셈 기호, 분자와 분모, 양쪽 선을 대조한다. 글자는 원문 순서로, 분수선은 같은 수식의 위치 근거로 보존한다. 수식 종류 확인을 남긴다. 1.0a의 80쪽에서는 네 식의 작은 윗글자와 다음 문장에 섞인 분모를 원문 순서에 맞춰 분리한다. 깨지거나 중복된 추출 문자는 바꾸지 않는다. 함께 남긴 인쇄 위치에서 원본을 확인할 수 있다.
- NVM Command 1.0·1.0a·1.0b에서 쪽을 나눠 인쇄한 여덟 매개변수는 이름·콜론·값의 정렬과 판본마다 다른 행 간격을 확인해 행마다 한 문단에 보존한다. 공백이 넓은 두 행도 각 이름을 같은 행의 값과 연결한다. 1.0c 이후에는 테두리가 있는 한 표로 인쇄된다.
- NVM Command 1.0~1.3에서 저장 태그와 참조 태그를 구분한 그림은 위쪽의 크기 표시까지 포함해 원본 영역과 두 줄 제목을 연결한다. 그림 안의 이름을 별도 본문으로 출력하지 않는다.
- NVM Command 1.0과 1.0a의 메타데이터 전달 그림에서 여러 번 그린 버퍼 이름과 화살표, 그림 안의 Host 표지를 함께 보존한다. 겹친 글자는 원문의 위치 근거에 남기고 판마다 두 그림에 대한 종류 확인은 유지한다.
- NVM Command 1.0의 복사 명령 예시에서 왼쪽 범위명과 아래쪽 설명을 원래 그림의 근거에 포함한다. 그림 안의 NVM과 CTLR은 표제 후보에서 분리하고, 인쇄된 기호와 PDF 문자 값의 차이는 원문대로 남긴다.
- NVM Command 1.0b~1.0e와 1.1~1.3에서 메타데이터 버퍼 칸을 미세하게 기울어진 선으로 그린 경우도 각 버퍼와 호스트의 위치를 한 그림에 모은다. 한 쪽에 두 그림이 있으면 서로 다른 제목에 연결하며 종류 확인을 유지한다.
- NVM Command 1.1~1.3의 LBA 형식 목록은 가운데 도형과 양쪽 중괄호 및 설명이 한 그림을 이룬다. 1.2에서만 격자로 읽힌 아홉 칸의 위치와 판마다 표시된 제목을 보존한다.
- NVM Command 1.3에서 포트 연결, 이중 포트, 토큰 버킷 예제의 선과 양옆 설명을 같은 그림으로 보존한다. 다음 표의 제목은 별도로 대조한다.
- NVM Command에서 쪽이 바뀔 때 두 비트 표에 각각 다른 번호가 있고 필드의 시작과 끝이 확인되면 따로 읽는다. 포인터의 폭, 같은 번호의 서로 다른 명령 조건, 명령과 완료 큐의 역할도 대조한다. 표 머리행 검토는 유지한다.
- NVM Command의 Identify Controller 정보 표는 첫 쪽에만 열 이름이 있다. 바이트 00부터 4095까지의 필드와 선택·필수 구분, 설명 속 안표 및 마지막 주석이 모두 이어지는 경우 두 쪽 또는 네 쪽을 한 표로 읽는다.
- NVM Command의 명령별 상태 값과 미디어 오류는 같은 숫자도 의미가 다르다. 표제와 전체 코드가 맞으면 각각 별도 표로 읽는다. 이름공간 원소의 목록이 끝난 뒤 범위 기술자 한 개를 새로 정의하는 경우도 두 표를 구분한다.
- NVM Command 1.0a의 CNS 값 표에서는 O/M 오른쪽 위의 1을 원래 순서로 읽는다. 다음 쪽에서 반복된 열 이름은 근거로 남기고 여섯 주석을 표에 연결한다.
- NVM Command 1.2의 그림 131과 1.3의 그림 139에 있는 LBA 상태 기술자 목록에서 뒤쪽에 반복된 두 열 이름을 확인한다. 첫 쪽의 Header 구분과 뒤쪽의 완료 조건 표 및 항목 목록을 한 표 안에 보존한다.
- NVM Command 1.1~1.3에서 한 쪽에 들어가는 목록과 예약 표의 열 이름을 구분한다. 폭 전체를 차지한 Header와 Read Command Group은 아래 필드나 명령을 나누는 줄로 표 안에 남긴다.
- NVM Command 1.1~1.3에서 여러 쪽의 이름공간 정보가 끝나고 별도의 정렬·세분도 표가 시작하는 경계를 구분한다. 앞 표의 반복된 열 이름과 두 주석, 뒤 표의 지원 필드 일곱 개를 대조한다.
- NVM Command의 LBA 상태 예시는 바깥의 Bytes·Description·Value 세 열과 각 값에 인쇄된 작은 표를 나누어 읽는다. 1.1판에서 한쪽에 열 이름만 있고 다음 쪽에 값이 있는 55:40 안표는 같은 항목 안에 연결한다.
- NVM Command에서 마침표 뒤로 쪽이 바뀌면 끝줄에 남은 폭과 단어 간격, 다음 문장의 인쇄 상태를 함께 확인한다. 같은 문단이 쪽 경계에서 나뉜 1.0e의 원자 경계 설명과 1.3의 LBA Migration 게시 예를 한 문단으로 읽는다.
- NVM Command의 세 본문 용어와 한도 목록의 non-zero가 붙임표에서 줄이나 쪽을 넘으면 인쇄된 양쪽 글자가 연속하는지 대조한다. 원래 붙임표와 공백은 유지하고 합성어 안에 추가된 공백만 제외한다.
- NVM Command에서 쪽이 바뀌며 대문자나 인용 번호로 계속되는 문장을 대조한다. Copy Descriptor Format이나 Extended LBA Formats Supported 같은 용어와 5.10.1.3절 번호가 나뉜 경우에도 두 쪽의 원문과 공백을 이어 읽는다. 복사 명령에서는 1.0b의 SDLBA 필드 앞에서 나뉜 설명을 연결하고, 1.2의 37쪽 마지막 절 인용과 38쪽의 그림 41 소개는 따로 둔다.
- NVM Command의 표지 연락처와 다음 쪽의 규격 소개를 구분한다. 1.3판의 고지면 우편 주소와 다음 쪽의 별도 공지도 각각 보존한다.
- NVM Command 1.0a 93쪽의 이름공간 관리 설명과 꼬리선 아래 한 글자 공백을 구분한다. 인쇄된 공백과 본문 끝의 공백은 각각 원래 위치에 보존한다. 글자 아래와 살짝 겹치는 선은 쪽 번호와 반복된 네 변을 확인해 꼬리선 근거로 남긴다.
- NVM Command의 복사 관계 그림에서 왼쪽 두 범위명과 네 화살표를 실제 목적 범위와 함께 보존한다. 1.0~1.0e의 복사 보호 그림은 두 내부 장치 이름과 아래 설명까지 포함하고 설명 중 기호와 원문 공백의 차이는 해당 판 그대로 둔다.
- NVM Command 1.1~1.3의 복사 보호 처리 그림은 같은 쪽 두 제목에 대응하는 모든 선과 이름을 대조해 각각 아래 설명까지 포함한다. 그림 안의 NVM과 CTLR을 별도 제목으로 세지 않는다. 앞쪽에서 끝난 두 항목과 첫 그림을 구분하고 그림 종류 확인은 남긴다.
- NVM Command 1.0~1.0e의 참조 태그 확인 절은 원문에 인쇄된 큰 점·작은 원·네모를 구분하고 쪽을 넘어 이어진 작은 원 항목을 한데 읽는다. 1.0a·1.0b의 Write Zeroes 설명도 조건 안에 있는 두 작은 원을 별개 항목으로 보존한다.
- NVM Command 1.0c~1.2에서 Command Dword와 다음 쪽의 14를 이어 읽는다. 설명에 인용된 표와 실제 제목까지 대조하고 14와 마침표는 본문에 그대로 둔다.
- NVM Command 1.1~1.3에서 작은 원으로 시작하는 하위 항목을 들여쓰기와 원문 기호로 구분한다. 복사 중단의 두 조건은 따로 두고, 배치 핸들의 조건이 다음 쪽으로 이어지면 그 설명까지 한 항목으로 읽는다.
- NVM Command 1.0~1.0e에서 쓰기와 LBA 상태 설명의 조건을 원래 순서와 들여쓰기에 맞춰 구분한다. 1.0b의 86쪽 끝에서 끊긴 첫 번째 항목은 87쪽 첫 두 줄과 함께 읽는다.
- NVM Command의 기호 뒤 본문과 다음 줄이 같은 위치에서 시작하고 줄 간격도 이어지면 긴 설명을 한 항목으로 읽는다. 중간의 주석이나 다른 항목은 분리한다.
- NVM Command 1.1~1.3에서 조건 사이에 쪽이 바뀌면 하위 항목과 그 뒤의 본문을 구분한다. 성능 속성의 기본값·저장값, 복사 한도와 추적되지 않은 LBA 설명은 다음 쪽의 첫 두 줄이 같은 항목에 속하는지도 확인한다.
- NVM Command에서 앞 항목을 마무리하는 설명과 단독 접속사는 다음 항목의 도입으로 연결하지 않는다. 1.1과 1.2에서 Type 1 주석이 다음 쪽까지 이어져도 Type 2 항목은 별도로 둔다.
- 작은 글자가 많은 표 옆에서 요청자·응답자를 가리키는 문장이나 측정 명세·큰 메시지의 정의이 A로 시작할 때 관사와 부록 번호를 구별한다. 글꼴과 원문, 목차와 북마크를 함께 확인한다.
- 두 눈금 사이에 양쪽 모서리와 세로선이 있는 도해와 연속한 아래첨자를 각각 상자에 담은 도해를 구분한다. 배치 때문에 생긴 공백과 크기만으로 절을 만들지 않으며 목차·북마크가 뒷받침하는 제목을 보존한다.
- 명령·응답 캡슐에서 도해와 떨어진 바이트 눈금과 치수선을 확인한다. 구간의 이름·외곽선·숫자와 설명이 일치할 때 한 그림으로 묶고, 두 도해를 함께 설명하는 경우에는 오프셋 식과 화살표까지 대조한다.
- NSID 유형 도해의 유효 구간과 할당·활성 상태가 별도 그림으로 나뉘면 중괄호·확대선·화살표와 표기를 대조한다. 모두 맞으면 한 그림으로 묶고 테두리 바깥에 2포인트를 남긴다.
- 설명에 포함된 필드 이름과 설정 값은 등호가 있어도 이웃한 본문의 글자 순서와 위치가 맞으면 문장으로 읽는다. 수식 글꼴이나 첨자가 섞인 경우는 이 판정을 보류한다. 문장 안의 작은 코드 배경에 필드 이름이 있고 그 값을 설명하는 구절이 확인되면 해당 줄을 일반 문단으로 읽는다. 측정 설명이 줄을 바꿔 비트 범위부터 시작하면 값의 범위와 실제 코드 배경을 대조하고 앞의 표 참조와 이어지는 요청 설명까지 같은 문단으로 읽는다.
- 둥근 배경의 고정폭 글꼴에 함수 호출이나 대입식만 있으면 검색할 수 있는 수식으로 읽고, 원래 부호와 공백·배경 위치를 보존한다. 독립 식의 유형 확인은 남긴다. 높은 배경의 서명 식은 호출 이름과 메시지 로그·서명 문구가 대응하고 글자 폭과 행 간격이 같은지 확인한다.
- 수식과 목록의 `related_ids`는 같은 페이지에서 바로 앞에 있는 같은 섹션의 문단을 가리킬 수 있다. 표시 내용과 원문이 모두 공백뿐인 문단은 그대로 저장하지만 설명으로 연결하지 않는다. 더 앞의 문단을 대신 연결하지도 않는다. 열 이름 사이의 설명이 직전 열에 해당하면 다음 열의 설명으로 쓰지 않는다. 독립 식이 번호가 붙은 지시문과 변수 설명 사이에 놓이면 쪽이 바뀌어도 같은 절에서 도입 항목을 가리킬 수 있다.
- 여러 줄에 걸친 목록·참고문헌은 표식 뒤 첫 글자와 다음 줄의 들여쓰기, 원문 문자 번호와 줄 간격을 대조한다. 항목이 쪽을 넘기면 앞뒤의 연속된 글자 순번이나 같은 글머리표 사이의 접속사와 본문 위치까지 확인한다. 서로 다른 참고문헌 번호와 별표 주석의 시작은 별도 문단으로 둔다. 응답자와 요청자의 절차 및 인증서 해시 목록도 이어진 행의 문구와 인쇄 위치가 맞으면 한 항목으로 읽는다. 측정 응답의 끝이 다음 쪽 맨 위로 넘어가면 요청과 응답 이름, 연속한 여백 번호와 첫 글자 위치를 확인한다. 응답자와 요청자의 인증 설명이 쪽을 넘겨 이어지면 다음 여백 번호의 위치와 두 쪽의 내어쓰기를 함께 살핀다.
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
- SPDM 상호 인증 지원 설명에서 요청과 응답 이름 네 개 중 세 개가 작은 표로 잡히면 두 줄의 글자와 코드 배경을 대조한다. 마지막 응답 이름의 첫 글자에 걸친 경계까지 확인되면 원래 설명 칸에 이름과 문장을 함께 둔다.
- SPDM 기능 표에서 `Pre-Shared`와 `Key`가 두 줄로 인쇄된 경우 같은 설명 칸의 배경 모서리, 고정폭 서체와 원문 순서를 확인해 하나의 이름으로 읽는다. 다른 명칭이나 산식에는 이 조건을 적용하지 않는다.
- 바이트 설명 칸에 오른쪽과 아래쪽 경계를 공유하는 비트 표가 있으면 두 열의 머리행·네 변·원문 순서와 7부터 0까지의 배정을 확인한다. 확인한 표는 설명과 분리하고 그 칸의 하위 표로 연결한다.
- NVM Command Set의 Verify 명령 표에서 겹쳐 인쇄된 배경 때문에 설명 머리 칸이 빠지면 표제와 두 열의 경계, 31~0번 비트를 확인한다. 판본별로 다른 표기와 원문 위치를 보존한다.
- Storage Tag Check 표의 양 끝보다 넓은 후보에서는 실제 세로선 세 쌍과 00번 비트, 설명을 대조해 빠진 `Bits` 칸을 확인한다.
- NVMe Base의 장치 상태·이벤트 데이터 형식·컨트롤러 목록에서 첫 머리글을 검출하지 못한 경우 실제 겹친 배경과 각 열의 문자를 대조한다. 표제부터 마지막 칸까지 이어지면 원문에 있는 `Bits`·`Code`·`Bytes`를 읽는다.
- 두 바이트의 회전 속도 필드 안에서 값 표와 바깥 표의 오른쪽 끝이 한 위치로 잡히면 행별 원문 테두리를 대조해 각 표의 경계를 복원한다.
- 바이트 범위 안에 비트 번호 열만 따로 추출되면 각 행의 가로선과 오른쪽 이중선을 찾는다. 모든 비트가 높은 번호부터 0까지 빈틈없이 한 번씩 설명될 때만 설명 열을 안쪽 표로 옮긴다.
- 시간 매개변수 표의 대기 시간과 최대 대기 시간이 쪽 경계에서 나뉘면 두 행의 관계와 남은 공간을 대조한다. 최대 대기 시간 행이 들어가지 못한 경우에만 해당 표를 잇고 반복 머리행의 원문을 보존한다.
- SPDM 시간 표의 제목만 앞쪽에 남고 표가 네 쪽을 차지할 때는 안내 문장부터 다음 절 머리까지 함께 확인한다. 아홉 매개변수와 단위, 표의 열, 여백 번호, 각 칸의 원문이 모두 이어지면 머리행 하나와 표제 하나를 남긴다.
- 셀 값에 붙은 위첨자 번호는 글자 위치와 열별 표기를 대조한다. 숫자의 경우 표 아래의 번호 주석에 열 이름과 상한 또는 하한이 일치해야 한다. 분리된 번호는 해당 셀의 `fragments`에 `role="evidence"`로 보존한다.
- 머리행의 위첨자 숫자가 다른 줄로 분리되면 90도 회전까지 읽기 방향을 맞춰 원문 번호와 글자 사이 위치를 확인한다. 숫자와 실제 공백을 머리글에 보존하고 위첨자의 좌표를 별도 조각에 남긴다. 번호가 가리키는 주석은 추정해 연결하지 않는다.
- 표 머리글이 영문 대문자 1~4자일 때 위첨자 번호 뒤 공백만 더 작게 인쇄된 경우도 확인한다. 숫자를 앞에 잘못 놓지 않고 원래 위치와 글자를 각각 보존한다.
- 여러 쪽에 걸친 표에서 첫 칸이 두 행 이상을 차지하면 반복 머리글의 아래쪽 열 이름까지 대조한다. 양쪽의 열 묶음과 이름이 모두 같고 뒤에 본문 행이 남았을 때만 행 범위를 늘린다. 일부만 잘라내지 않고 이어진 쪽의 원문도 보존한다.
- 열 이름 아래의 굵은 분류 행이 표 전체 폭을 차지하면 열과 첫 데이터의 관계를 확인한다. 분류명은 그 자리에 한 번만 남기고 다음 쪽에서 반복된 열 이름은 별도 원문 근거로 보존한다.
- 비트 표에서 왼쪽 위 Bits 한 칸이 빠진 경우, 같은 높이로 포개진 두 배경과 실제 글자 위치를 대조해 표 내부의 경계와 구별한다.
- NVMe Base에서 기록 동작과 패브릭 조닝 명령의 `Bits`가 왼쪽 위에서 빠진 경우에는 두 음영 사이의 여백을 양쪽으로 나누어 확인한다. 설명의 명령 약어나 비트 범위가 다르면 검수를 유지한다.
- 표 본문에서 영문 명칭 뒤에 붙은 위첨자 번호가 앞으로 밀리면 원문 순서와 높이, 짧은 약호의 열 이름을 확인해 번호를 제자리로 옮긴다.
- 예약별 명령 처리 표에서 세로 제목의 끝 공백이 바로 아래 행에 들어가면 원문 번호와 위치로 배정을 복원한다. 두 머리행과 복사·읽기·쓰기 명령의 분류 행은 따로 둔다.
- 읽기와 쓰기 분류가 쪽을 나눠 시작하는 NVMe Base 예약 표는 각 쪽의 번호가 있는 표제와 세로 제목, 명령 이름과 각주 순서를 대조한다. 같은 절과 표제, 열 구성과 반복 머리글의 병합 조건이 맞으면 두 쪽을 한 표로 잇는다. 읽기·쓰기·예약·기타 명령의 분류와 괄호, 각주는 본문에 남긴다.
- PDF의 작은 배경이나 같은 쪽의 다른 표 때문에 열 경계가 어긋나면 원문에서 표 전체를 지나는 선을 대조한다. 모든 모서리와 선이 짝을 이루고 문자를 가르지 않을 때만 내부 열을 보정한다. 차이가 3포인트 이하인 경우에는 기존 경계가 실제 글자를 가로질러 옆 칸으로 보낸 증거도 필요하다.
- 양끝 테두리가 따로 떨어진 표는 각 행을 잇는 세로선과 끝 칸의 위아래 가로선을 확인한다. TCG Core 164~165쪽 표 177처럼 격자가 온전하면 테두리를 표의 일부로 취급해 다음 쪽 행을 이어 읽는다.
- TCG Core의 Short Atom과 Medium Atom 표는 칸마다 두 겹인 테두리를 대조한다. 아래쪽 비트와 위쪽 필드의 열 범위가 맞으면 필드별 병합과 비트별 값을 따로 보존한다.
- 표 안의 밑과 첨자에 각각 둥근 배경이 있으면 글자 크기와 위치, 닫힌 테두리, 격자를 대조한다. 확인한 지수와 아래첨자는 본문에 유지하고 밑과 다른 원문 조각으로 남긴다. 예를 들어 두 글자가 붙어 28로 읽히지 않도록 2의 8제곱은 본문에 `2 8`로 표시한다. 위아래 위치는 각 조각에서 확인할 수 있다. 높은 고정폭 배경 안의 2의 거듭제곱과 µs가 붙은 계산 예는 지수와 결과를 대조한다. 두세 개의 칸으로 겹쳐 읽힌 배경도 확인한 후 원래 표 안에 남긴다.
- SPDM 시간 매개변수 표의 `Value` 열에 CT나 RDT 지수가 있으면 `Description` 열의 코드 이름과 위치를 따로 확인한다. 실제 테두리·격자와 글자가 온전할 때만 설명 칸의 중복된 작은 표를 구별한다.
- 글머리표 항목 끝의 괄호 안에서 S와 아래첨자 숫자가 따로 읽히면 글꼴·위치·원문 순서를 확인한다. 숫자를 항목 본문에 넣고 원래 위치를 별도로 남긴다.
- 번호 목록의 값 설명에서 이탤릭 변수와 대문자 아래첨자가 따로 읽히면 원문 문자 순서, 글꼴과 기준선, 앞뒤 간격을 확인한다. 원래 위치를 근거로 남기고 변수 뒤에 첨자를 한 번만 넣는다.
- 쪽 경계 양쪽 문단이 줄마다 별도 배경을 가지면 닫힌 네 변과 문자 순서를 확인한다. 조건절과 다음 쪽 첫 문장의 주어가 같고 서체·간격·소속이 이어지면 문단 하나로 저장하며 배경 위치를 보존한다.
- 쪽 경계에서 테두리가 닫혀도 반복 머리행 다음에 한 칸만 이어질 수 있다. UID는 합친 값이 8바이트일 때, Columns 목록은 같은 열에 일치하는 전체 목록이 앞서 나왔을 때만 다른 셀의 상태와 함께 판정한다.
- 표 첫 행의 글자가 굵지 않아도 비트 위치와 바이트 순번이 맞으면 머리행으로 추정하고 검수 지적을 남긴다. 다음 쪽에서 같은 세로 머리행이 반복되면 첫 데이터 행의 높이와 앞쪽의 남은 공간도 비교한다. 반복한 열 이름은 원문 조각에 보존한다.
- 로마 숫자를 쓰는 앞부분에서 머리말과 꼬리말이 함께 옆으로 이동해도 본문 쪽의 위치와 문구를 대조해 제외 근거에 남긴다. 개정 이력은 제목과 표의 경계가 맞고 판본과 발행일이 함께 증가하는 경우에 이어서 읽을 수 있다.
- 쪽에 한두 개만 인쇄된 줄 번호는 같은 왼쪽 여백을 따라 앞뒤 쪽의 번호와 빠짐없이 이어지는지 확인한다. 확인한 번호는 해당 쪽의 `margin_numbers`에 원문 위치와 함께 남긴다.
- 여백 번호에 Arial과 PDF 부분 글꼴 등 서로 다른 글꼴 이름이 섞이면 구간 전체의 숫자 너비를 확인한다. 좌표나 크기 차이가 허용 범위에 정확히 맞을 때는 실수 표현 오차로 번호를 놓치지 않게 한다.
- 목록 사이에 들여쓴 여백 번호는 글꼴에 따른 숫자·표식의 위치와 원문 순서를 대조한다. 왼쪽 10% 밖에서 이미 확인한 번호도 포함해 문서 전체의 순서가 맞을 때만 목록 표식에서 번호를 분리한다. 첫 단어가 높은 코드 배경에 있으면 모서리와 네 변까지 확인한다. 여백 번호를 떼면서 오류 응답 설명이 중앙에 맞춰져도 배경의 필드값과 다음 문장이 확인되면 본문으로 둔다.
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
- MCTP 패킷 형식 그림에서 본체와 범례가 따로 추출되면 32비트 눈금과 머리부의 아홉 필드, 좌우 표기와 세 범례를 확인한다. 일치할 때만 원문 글자와 위치를 보존하며 한 영역으로 저장한다. 이미 읽은 열두 칸이 있는 경우에는 그 표와 외부 글자를 유지하고 첫 눈금과 범례까지 포함해 표제를 연결한다.
- NVMe-MI의 SMBus/I2C 또는 2-Wire 다중화기 그림은 쓰기와 읽기 양쪽의 신호와 바이트 값, 세로선과 이름을 확인한다. 두 조각이 맞으면 왼쪽에 떨어진 Write와 Read까지 원래 그림 하나로 담는다. 모서리를 짧게 끊은 전송표는 긴 변의 양끝과 실제 모서리 수를 대조한다.
- 전송 예제는 굵은 예제 번호와 설명, 한 행 또는 세 행에 걸친 바이트 수·응답과 마지막 정지 신호를 확인한다. 모두 일치하면 예제별 원래 제목과 그림 하나를 저장한다. 신호들을 다시 묶은 그림은 검토 대상으로 남기고 내부 글자도 그림 근거에서 추적할 수 있다. 첫 번째 읽기 예제에 38칸의 표 후보가 겹치는 판에서는 각 칸과 이중 실선, 25개 바탕 그림이 맞을 때만 도해로 처리한다.
- 관리 인터페이스 계층이나 확장 커넥터, 인클로저 구성도에서는 표제와 모서리 획, 장치·슬롯·프로세스의 관계를 확인한다. 같은 문구가 PDF에 여러 번 기록된 경우에도 원문 문자별로 근거를 남긴다.
- 컨트롤러와 네임스페이스 구성도는 포트 이름 아래의 화살촉, 컨트롤러 수와 식별자, 캡션을 대조한다. 도메인 그림의 굵은 연결선과 통신 경계 범례도 저장 영역에 포함한다. 포트까지 감싼 두 겹의 테두리가 있으면 그 안에서 화살촉을 찾고 제목은 그림에서 제외한다.
- 제출·완료 큐의 이름 아래에 서로 반대 방향의 화살촉이 있거나 열 관리 그래프의 두 축과 눈금이 일치하는지 확인한다. 여러 제출 큐가 완료 큐 하나를 공유하는 예시는 두 코어의 위치와 여덟 화살촉을 따로 대조한다. 열 관리 그림은 왼쪽의 TMT1·TMT2와 제조사별 온도 표기까지 저장한다. 표 후보가 세로축에서 잘리면 축 바로 앞에서 끝나는 세 눈금의 양쪽 끝과 높이를 확인한다. 이 그래프는 그림에 포함할 위 여백을 고려해 캡션을 찾고 최종 거리를 다시 확인한다. 선이 거의 수평인데 세로로 분류됐거나 그래프를 테두리 두 개가 감싼 경우에도 눈금과 축을 대조한 뒤 원래 선과 외곽을 저장한다.
- NVMe Base의 빈 큐와 가득 찬 큐 그림은 겹쳐 인쇄한 칸과 그림자, 시작 주소·머리·꼬리 화살표와 각 칸의 상태를 확인한다. 표제와 두 벌의 인쇄 근거가 맞으면 그림 하나로 저장하고 원본 후보와 종류 검토를 유지한다.
- 라운드 로빈 중재 그림의 왼쪽에 떨어진 `ASQ`와 `SQ`도 함께 보존한다. 네 큐의 칸과 화살표·회전 표시 및 `RR`의 위치, 원문 순서를 확인해 그림에 담는다.
- NVMe Base의 SGL 읽기 예시는 메모리와 세 구간에 연결한 화살표, 논리 블록, 양옆과 위의 설명을 대조한다. 내부 칸의 수치와 설명의 표기가 서로 달라도 그림에 있는 그대로 남긴다.
- SGL 그림에 그림자 이미지가 있는 판본은 35개 배경의 테두리와 구간별 주소, 설명과 화살표를 대조한다. 대응이 맞으면 위쪽 설명과 오른쪽 끝 주소까지 같은 그림에 넣는다. 배경만으로 도형의 종류를 확정하지 않고 원문 근거를 남긴다.
- NVMe Base의 단일 관리 컨트롤러 그림은 화살표와 세 상자의 배치, 안쪽 두 줄의 장치명과 서브시스템 이름을 확인해 위쪽의 `Port`까지 그림에 포함한다.
- NVMe Base의 단순 저장 계층도에서 네 회수 그룹의 이름이 텍스트 표로 추정되면 여덟 상자의 겹선과 이름, 가로로 놓인 이름공간과 실제 줄을 대조해 하나의 그림으로 보존한다.
- NVMe Base의 UTF-8 입력 처리 그림은 좌우 안내문이 두 표로 잡혀도 겹선과 네 화살촉, 번호와 실제 문구를 확인해 하나의 그림으로 보존한다. 선으로 그린 내부 표기는 그림에 남긴다.
- NVMe Base의 `Write after Write` 그림에서 두 문장이 네 칸으로 검출된 경우 시간축과 진행 구간, 통신 화살표, 배경 이미지와 글자가 모두 맞을 때만 한 그림으로 연결한다.
- NVMe Base의 호스트 관리 실시간 이동 그림은 출발지와 목적지 이름 두 쌍이 표처럼 잡혀도 컨트롤러와 호스트의 연결, 타원 두 개와 역할 이름이 모두 맞으면 한 그림으로 읽는다. 그림 위쪽의 이동 화살표와 설명도 같은 영역에 담고 종류 확인은 남긴다.
- NVMe Base의 검색 서비스 이름 조회 순서도에서 오른쪽 설명과 왼쪽 메시지가 표로 잡히면 일곱 번호와 선, 양쪽 설명을 대조한다. 원문 철자는 판본마다 그대로 두고 그림 아래의 실제 표는 따로 읽는다.
- NVMe Base의 내보낸 하위 시스템 그림에서 나란히 놓인 이름공간 세 개는 역할 상자, 연결선과 설정 이름이 맞으면 그림 안에 둔다. 설정 이름만 세로로 쓰인 두 가지 컨트롤러 방식을 구분한다.
- NVMe Base의 단일 설정·복수 설정·제조 기본값 예시에서 글자 상자와 다섯 타원, 열다섯 이미지가 맞으면 아래의 두 줄 범례까지 한 그림으로 읽는다. 그림 아래 설명 문단은 따로 둔다.
- 큐 생성 순서도에서는 두 축과 화살표, 중앙 상자, 그림자 및 양쪽 설명의 위치를 확인한다. 축 아래의 HOST와 CONTROLLER를 그림에 포함하고 위의 표제를 연결한다. 바깥 테두리가 없는 판본은 양옆의 설명까지 저장하며 테두리가 있는 판본은 원래 외곽을 유지한다.
- NSID 유형 그림의 겹선 안에 있는 상태도와 세 화살표가 두 칸 표처럼 검출되거나 안쪽 이름 때문에 그림 표제가 분리될 때, 실제 막대와 괄호 및 안쪽 이름과 눈금을 대조한다. 확인한 안쪽 이름을 그림에 포함하고 바로 아래 절의 제목은 따로 보존한다.
- 배치 모델의 세 가로 막대와 화살표가 표처럼 보이면 회수 그룹 네 개와 개별 단위, 제목과 설명, 연결선과 칸의 위치를 대조한다. 그림에서 교차한 선만 확인되면 입력 명령부터 네 그룹과 설명까지 한 그림에 보존한다.
- NVMe-MI의 가동 시간 그림에서는 Power On과 Power Off가 나란히 두 줄로 놓였을 때 시간 구간 여덟 곳의 괄호와 시점·범례를 대조한다. 확인된 범례는 약어 세 줄까지 그림에 포함하고 다음 절과 구분한다.
- NVMe-MI의 두 AEM 예시에서 가로 시간축이 표로 검출되면 각 사건의 번호와 설명 및 전송 간격·재시도 구간을 대조한다. 시간축 위아래의 상태와 오른쪽 끝 설명을 같은 그림에 보존한다.
- NVMe-MI의 UDID 표에서 설명에 들어 있는 세 비트 표와 본표의 경계가 합쳐지면 인쇄된 선과 글자를 대조한다. 바깥 표와 세 비트 표를 다시 합쳤을 때 기존 후보의 모든 칸이 그대로 재현되는 경우에만 분리한다.
- UDID의 `31:00` 업체별 ID에는 비트 표가 있고, 그 안의 `31:30` 설명에는 `0h`부터 `3h`까지의 형식 값 표가 있다. 세 격자와 원문 순서가 확인되고 오른쪽 여백에 글자가 없을 때만 값 표를 설명 칸 안에 맞춘다.
- NVMe-MI의 비동기 사건 정보 표에서 열 경계가 이웃 표와 합쳐지면 쪽 전체의 세로선과 사건별 설명을 대조한다. `00h`~`03h`에는 비트 표, `06h`·`07h`에는 바이트 표를 연결하고 `04h`·`05h`에는 원문 설명만 남긴다. 두 줄로 갈라진 `Asynchronous Event ID`는 원문이 연속이면 한 단어 중간에 생긴 합성 공백만 제거한다.
- 2-Wire 주파수 응답에서는 `03:00`의 설명과 값 표를 서로 다른 인쇄선으로 구분한다. `0h`의 폐기 설명과 `4h to Fh`의 예약 범위를 원문 그대로 읽고, 값 표 바깥의 끝 공백은 상위 설명에 둔다.
- NVM Command Set의 쓰기 원자성 예시는 경계선 네 개와 위아래 괄호, 네 쓰기 막대와 인쇄 문구를 확인한다. 정렬된 세 하위 범위의 이름까지 한 그림에 담고 별도의 비트 표와 아래 절은 그대로 둔다.
- 이름공간의 읽기·쓰기 정렬 설정 도해는 세 층의 확대선과 여덟 논리 블록, 약어와 실선·점선 예시를 대조한다. 본체와 범례를 한 그림으로 저장하고 확대도 안쪽의 표 후보와 두 원본 범위도 검토 근거로 남긴다.
- 데이터 배치도에서 단위 이름과 말줄임표가 표처럼 정렬된 경우에는 네 그룹과 세 핸들을 연결하는 화살표 12개를 대조한다. 각 핸들이 그룹마다 서로 다른 단위에 연결되면 테두리를 포함해 그림으로 저장한다.
- 텔레메트리 로그 예시는 바깥 테두리 안의 캡션과 도해의 머리글을 구별한다. 세로 화살표와 블록 구간, 별표·더하기 주석의 숫자가 일치하면 주석까지 한 그림으로 저장한다.
- NVMe Base 구판에 있는 별표 뒤의 작은 공백과 표제 오른쪽 세로선 한 쌍은 실제 크기와 위치를 확인한다. 그림의 블록 번호와 각주를 한 번씩 유지하고 주석이 잘리거나 다른 선이 걸리면 검토 대상으로 남긴다.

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
