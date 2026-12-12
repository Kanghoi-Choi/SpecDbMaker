# 규격 PDF 파서

NVMe·SPDM·TCG의 영어 규격 PDF에서 문단·목록·각주·수식·그림·표와 섹션 구조를 추출하고, 원문 위치를 보존하며 검수·사람 수정·승인하기 위한 Python 파서 프로젝트다. 구조화된 결과를 JSON 파일로 출력하도록 설계한다.

## 현재 상태

첫 구현 작업인 Windows Python 3.12 환경 준비와 최소 패키지 구성을 완료했다. 직접 의존성은 pyproject.toml, 실행 의존성 lock 파일은 requirements-win-py312.lock으로 관리한다.

원문·구조 자료 선언은 [src/spec_parser/types.py](src/spec_parser/types.py)에 있다. [src/spec_parser/pdf_source/read.py](src/spec_parser/pdf_source/read.py)는 원본 바이트·메타데이터·북마크와 페이지별 문자·선·이미지 위치·표 후보를 반환하며, 부분 실패는 페이지 결과와 Issue에 보존한다. [src/spec_parser/pdf_source/__init__.py](src/spec_parser/pdf_source/__init__.py)의 read_pdf와 render_regions를 통해 원문 추출과 영역 PDF·PNG 생성을 호출할 수 있다.

방향별 줄·원문 매핑, 배치·문서 구성·무결성 검사와 7종 규격 파서를 [src/spec_parser/structure](src/spec_parser/structure)에 구현했다. resolve_profile은 등록된 56개 규격·버전 조합의 규칙·범위를 조회하고, parse_document는 그 범위로 구조를 구성하며, validate_document는 구조 무결성과 현재 미확정 상태를 검사한다. 별도 에이전트가 하위 계약과 대표 7종 1,303쪽의 공개 파싱·무결성을 검증했다. 원문 상세 대조·영역 생성 결과와 미확정 항목은 `.work/`의 로컬 검토 자료에 기록한다. 이 검증은 모든 지원판이나 전체 페이지의 의미 정확성을 보증하지 않는다.

구조 출력은 문단·표·그림·섹션과 원문 근거다. requirement 선별·분리·ID, 최상위 parse_pdf, 저장·검수·사람 수정·승인 기능은 이번 구현 범위에 포함하지 않는다. 후속 후보는 사용자 검토 뒤 필요한 Snapshot·Outcome·Error 등의 선언, bundle_store의 저장과 review.state_of의 상태 계산을 준비하고 parse_pdf를 연결하는 작업이다. 착수에는 각 계약·선언을, 실제 연결 검증에는 호출 대상의 구현·검증 통과를 요구한다. types.py와 전체 프로젝트의 설계가 모두 구현된 상태는 아니다.

## 하위 패키지 사용

원문 파일에 맞는 규격 종류와 등록 버전을 지정한다. 다음 예시의 파일 경로는 실제 원문 경로로 바꾼다.

```python
from pathlib import Path

from spec_parser.pdf_source import read_pdf, render_regions
from spec_parser.structure import parse_document, resolve_profile
from spec_parser.types import DocumentSpec

spec = DocumentSpec(kind="tcg_opal", name="TCG Opal", version="2.01-r1.00")
_, scope = resolve_profile(spec)
source = read_pdf(Path(".sources/opal.pdf"))
document = parse_document(source, spec, scope)
assets = render_regions(source.source_bytes, document.asset_requests)
```

`parse_document`는 규격별 구성과 무결성 검사를 포함한다. 반환된 `document.issues`와 요소·셀의 상태를 함께 확인한다. 영역 생성의 부분 실패는 각 `AssetResult`의 `data`·`issue`에 남으며, 이 호출은 결과를 파일로 저장하지 않는다.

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
