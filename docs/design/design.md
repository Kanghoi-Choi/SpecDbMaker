# 01_SpecDbMaker 설계

## 요약

- 종류: 폴더
- 이름: `01_SpecDbMaker`
- 구현 위치: [../..](../..)
- 역할: 규격 PDF 파서의 범위·실행 환경·소스 구성과 전체 연결을 정의한다.
- 책임 경계: 소스의 포함 범위·담당 위치·연결만 정의한다. 실행 처리는 소유 소스 파일과 함수가 담당한다.

## 범위·전제·실행 환경

### 기능 범위

- 영어 PDF 규격서의 문단·목록·각주·수식·그림·표와 소속 섹션의 전체 경로를 추출한다.
- 여러 페이지에 걸친 동일 문단·표·행·셀을 병합하고 표의 반복 머리글은 한 번만 남긴다.
- 원문 위치를 보존해 향후 요구사항과 spec-test script를 연결하는 DB의 입력으로 제공한다. 현재 범위는 파싱·파일 출력·검수·수정·승인까지다.
- 구현은 PDF 원문 추출과 구조 구성부터 진행한다. 저장·검수·수정·승인은 그 결과를 바탕으로 연결하며, 원문 추출의 선행 조건이 아니다.
- 검수는 파서가 판별할 수 있는 중복과 명확한 형식을 먼저 대조한다. 같은 표의 물리 쪽과 원문 근거를 모두 보존한다. 자동 해소가 가능한 대상과 직접 확인할 예외를 구분한다. 자동 해소는 지적의 현재 상태에만 적용하고 원문·파싱 내용과 사람의 결정은 바꾸지 않는다.
- 사람은 오류와 불확실한 판독, 다른 지적과의 충돌, 자동으로 처리하기 어려운 예외를 먼저 본다. 아직 원문 판독을 기다리는 지적과 검수 실패는 따로 센다. 자동 해소한 대상은 대조 근거를 보관하고 재현 가능한 표본을 별도로 점검한다. 이 점검을 최종 승인에 필요한 새 조건으로 추가하지 않는다.
- 검토 화면에서 내보낸 사람의 답변은 발행 당시의 항목과 현재 저장본에 대조한다. 이 조회는 원문·답변·저장본을 바꾸지 않으며 검수 성공, 수정 요청 또는 승인으로 처리하지 않는다.
- 한 판의 수정안을 메모리에서 미리 검사한다. 사람이 선택한 의견·처리 이유·근거와 변경할 전체 객체를 구분한다. 미리보기에서 바뀔 내용과 검수 영향을 제시하며 PDF·PNG 생성, 게시, 외부 검수, 승인은 실행하지 않는다.
- 자동 해소된 원문에 이의가 있으면 지적의 위치와 이유를 지정해 다시 검토한다. 원문을 변경하지 않고 이전 승인을 해제한다. 새 이의와 다시 열린 지적은 사람의 확인을 거친다.
- 사람이 확인한 한 판의 수정안을 동일한 기준과 입력으로 다시 검사하고 별도 작업 사본에 반영한다. 다시 열어 예상 세대와 모든 자료를 대조한다. 결과가 불확실하면 자동으로 재시도하지 않는다.
- 사본을 다시 열어 남은 지적과 재개된 지적, 검수가 필요한 단위와 승인 요건을 제시한다. 별도 원문 질문은 추적하되 지적과 합산하지 않는다. 인계 결과를 읽어도 재검수나 최종 승인을 실행하지 않는다.
- 요구사항 분리·requirement ID 부여와 다른 파일 형식 지원은 후속 범위다. 현재 요소 ID는 파싱 결과의 내부 참조용이다.
- 문서 전체의 읽기 순서는 출력 요건이 아니다. 요소 내부의 의미와 소속 섹션은 보존한다.
- 요소가 섹션 경계를 넘거나 배치·캡션·설명 사이에 소속 충돌이 없는 원문을 전제로 한다. 이 전제와 다른 사례는 불확실성으로 기록한다.
- 원문의 단어 분할 하이픈·오탈자·잘못된 표현은 없다고 전제하며 원문을 교정하지 않는다.
- 머리말·꼬리말은 본문에서 제외한다. 목차와 표·그림 목록은 보조 자료로 보존하고 본문 요소로 중복 출력하지 않는다. 섹션 대조에는 섹션 목차만 사용한다.
- 그림은 원본과 캡션을 보존한다. 이미지 및 그림 내부의 글자 추출은 수행하지 않는다.
- 캡션 명칭과 요소 종류는 구분한다. Figure라는 캡션의 표, Table이라는 캡션의 표, 명칭·번호 없이 제목만 있는 캡션을 처리하며 원문 표기를 유지한다. 캡션과 본문의 참조 문장·표/그림 목록을 구분하고, 연결한 캡션은 해당 요소에서 한 번만 출력한다.
- 표 탐지 실패나 도형의 격자 모양만으로 종류를 확정하지 않는다. 종류·캡션 연결이 불명확하면 원문 근거와 미확정 상태를 보존해 검수·사람 수정으로 넘긴다.
- 표는 시각적 배치보다 의미 보존을 기준으로 한다. 병합 셀과 셀 내부의 표를 표현하고, 빈 값과 읽지 못한 값을 구분한다.

### 대상 원문

아래 시작 버전부터 최신 정식 버전까지의 모든 정식 발행판·Revision·정오표 반영판을 지원 대상으로 한다. 앞으로 발행되는 정식 버전도 계속 추가한다. 공개 초안·개발 중 버전과 별도 규격 종류인 Feature Set·바인딩·전송 규격은 이 범위 확장에 포함하지 않는다.

| 종류 키 | 규격·지원 시작 버전 | 공식 원문 목록 |
| --- | --- | --- |
| nvme_base | NVMe Base 1.4 | [NVMe Base](https://nvmexpress.org/specification/nvm-express-base-specification/) |
| nvm_command | NVM Command Set 1.0 | [NVM Command Set](https://nvmexpress.org/specification/nvm-command-set-specification/) |
| nvme_mi | NVMe-MI 1.2 | [NVMe 공식 규격](https://nvmexpress.org/specifications/) |
| spdm | SPDM 1.1.1 | [DSP0274 전체 정식 발행판](https://www.dmtf.org/dsp/DSP0274) |
| tcg_core | TCG Core 2.01 Revision 1.00 | [TCG Core](https://www.trustedcomputinggroup.org/resources/documents/tcg-storage-architecture-core-specification) |
| tcg_opal | TCG Opal 2.01 Revision 1.00 | [TCG Opal](https://www.trustedcomputinggroup.org/resources/documents/storage-work-group-storage-security-subsystem-class-opal) |
| tcg_siis | TCG SIIS 1.09 Revision 1.19 | [TCG SIIS](https://www.trustedcomputinggroup.org/resources/documents/storage-work-group-storage-interface-interactions-specification) |

- 실행 시 허용하는 정확한 버전 문자열·버전별 판독 규칙·범위는 [01-src/01-spec_parser/04-structure/06-parsers/design.md](01-src/01-spec_parser/04-structure/06-parsers/design.md)의 등록 목록으로 관리한다. 최신 버전이라는 별칭이나 숫자 크기만으로 미등록 문서를 허용하지 않는다.
- 새 정식 발행판이 나오면 공식 원문·문서 정체성·목차·표기 차이를 확인하고, 버전 등록·규칙·처리 범위·검증 사례를 함께 추가한다. 호출 중 네트워크에서 목록을 갱신하지 않으며, 지원 목표와 현재 등록 목록의 누락을 릴리스 준비 시 대조한다.
- NVMe 1.4 계열은 명령 집합을 포함한 원문 전체를 nvme_base로 처리한다. NVMe 2.0 이후 Base와 별도 NVM Command Set 문서는 각각의 kind와 버전으로 처리한다. 서로의 버전 번호를 대입하거나 같은 문서를 두 종류로 중복 처리하지 않는다.
- SIIS는 NVMe 인터페이스의 이벤트·명령과 TCG 보안 기능의 관계, NVMe 명령별 잠금 및 Key Per I/O SP 상호작용을 주 대상으로 한다. 용어·규범 표현·공통 정의는 보조 내용으로 보존한다. 버전별 장·절 번호는 등록된 ScopePolicy를 따른다.
- SIIS의 SCSI·ATA·eMMC·NVDIMM-N·SD 전용 설명과 해당 부록은 제외한다. 다른 여섯 규격 종류는 원문 전체를 대상으로 한다.
- SPDM 본문 여백의 연속 번호는 본문에서 분리해 원문 위치 정보로 보존한다.
- 번호 없는 문서 앞부분은 문서에 소속된 부속 내용으로 보존하며 섹션 번호를 만들지 않는다.
- Feature Set은 후속 범위다. 추가 문서의 구체적인 범위는 추후 정한다.
- 대표 검증 원문은 NVMe Base 2.0과 나머지 여섯 종류의 시작 버전이다. 이 원문들에는 북마크가 있으며, 다른 발행판의 북마크·목차 대응도 검증한다.
- NVM Command Set 1.0의 33쪽 3.2.4 번호는 이미지지만 내장 북마크에는 번호·제목·페이지가 있다.
- NVMe-MI 1.2의 33~34쪽 Figure 16은 셀 내부의 표를 포함한 다중 페이지 표이며 검증 사례로 사용한다.
- 대표 원문에서 NVMe 3종은 Figure 표기를 사용하고, TCG Core·Opal·SIIS는 Table과 Figure를 구분한다. SPDM 1.1.1의 물리 21~22쪽은 명칭·번호 없는 제목을 사용한다. 이 차이는 파싱 사례이며 문서 종류만으로 요소의 kind를 정하는 규칙이 아니다.

### 실행 환경과 기술 결정

| 결정 | 적용 |
| --- | --- |
| 실행 환경 | Python 3.12, 가상환경. 현재 Windows PC, 향후 Windows·Linux 서버 |
| PDF 도구 | pdfplumber: 문자·좌표·도형·표 후보. pypdf: 메타데이터·북마크·영역 PDF. pypdfium2: 렌더링. Pillow: PNG 자르기·저장. 지정 버전은 아래 환경·의존성 표를 따른다. |
| 섹션 | 북마크의 번호·제목·위치를 본문 제목·목차와 대조. 충돌·다중 대응은 사람 확인 |
| 텍스트 | 배치상 줄바꿈은 공백으로 연결. 원문 조각과 최종 텍스트의 대응 유지 |
| 그림 | 원본 PDF 사본·영역 좌표·영역 PDF·PNG 미리보기. PNG는 원본 대체물이 아님 |
| 결과 | 라이브러리 호출의 구조화된 반환값과 JSON 파일 |
| 수정 | 사람이 작성한 수정 파일을 검증한 후 새 버전 생성. 이전 버전 유지 |
| 수정 미리보기 | 현재 판의 기준 버전과 수정 파일 전체를 검사하고 변경·잔존 지적·검수·승인 영향을 계산한다. 실제 수정과 같은 복원·후보 계산·영역 선택을 사용한다. |
| 확인 후 반영 | [01-src/01-spec_parser/08-confirmed/design.md](01-src/01-spec_parser/08-confirmed/design.md)에서 검증본과 작업 사본을 구분한다. 미리보기와 수정 바이트가 같을 때만 저장하고 다시 연다. |
| 검수·승인 인계 | [01-src/01-spec_parser/06-review/17-handoff/design.md](01-src/01-spec_parser/06-review/17-handoff/design.md)에서 실제로 열린 현재 세대와 앞선 세대를 대조한다. 저장·전송 없이 다음 작업과 조건을 안내한다. |
| 예외 및 표본 | [01-src/01-spec_parser/06-review/22-audit/design.md](01-src/01-spec_parser/06-review/22-audit/design.md)에서 사람에게 남는 지적·대조 대기·표본을 구분한다. [01-src/01-spec_parser/06-review/23-audit_view/design.md](01-src/01-spec_parser/06-review/23-audit_view/design.md)에서 필요한 표본의 원문을 같은 판의 PDF와 대조한다. |
| AI | 원문과 결과를 대조해 오류·수정안을 제시한다. 자동 해소를 요청한 경우 명시한 확인 항목마다 일치 여부와 원문 근거도 받는다. 최종 승인은 사람이 별도로 한다. |
| 자동 해소 | 선택한 검수 지침에서만 실행한다. 현재 근거를 대조한 항목별 명시적 일치, 판독값 재검사, 영향 단위 전부의 유효 성공과 충돌 부재가 필요하다. 원래 지적과 응답을 보존하고 누락·실패·변경·이의는 재확인한다. |
| 실행 제어 | PDF 한 개씩 순차 처리. 파싱·검수·수정·승인은 각각 호출 |
| 외부 API | 제공자 이름을 제한하지 않는다. 제공자·모델·접속 주소·인증·호출 제한은 실행 설정이며 검수 호출의 요청·응답 계약에 맞아야 한다. |
| 재시도 | 자동 재시도 없음. 사용자가 실패 부분의 검수를 다시 요청 |
| 검증 | 사람이 확인한 정답 사례, 고정 AI 응답으로 동작 검증, 실제 모델 품질 검증을 구분 |

pypdfium2의 PDFium 호출은 동시에 여러 스레드에서 실행하지 않는다.

### 규격별 파서와 회전 문자

- 규격·버전별 파서는 [01-src/01-spec_parser/04-structure/06-parsers/design.md](01-src/01-spec_parser/04-structure/06-parsers/design.md)에 둔다. 규격 종류별 클래스 7개는 유지한다. 명시된 kind·version으로 불변 규칙·처리 범위를 조회하고, kind에 맞는 클래스가 공통 배치·구성·검사 함수를 조합한다. 등록된 버전끼리 같은 규칙을 공유할 수 있으며 차이가 있는 버전의 값은 별도로 정의한다. 공개 parse_pdf와 저장·검수의 DocumentData 형식은 공통이다.
- 페이지 전체의 Rotate와 페이지 내부 문자의 방향은 별개다. 문자 matrix·rotation을 보존하고, 방향별 줄 구성·셀 읽기·원문 매핑은 [01-src/01-spec_parser/04-structure/05-text/design.md](01-src/01-spec_parser/04-structure/05-text/design.md)가 담당한다. 회전된 표 제목을 TCG 전용 기능으로 제한하지 않는다.
- 0/90/180/270도 문자를 처리한다. 미러링·큰 기울임·방향 판정 불가는 원문과 지적으로 보존한다. 한 셀의 혼합 방향을 자동 연결하지 않고 미독 상태로 넘긴다. 페이지·표·셀의 저장 좌표는 원문 가시 좌표를 유지한다.
- 회전 표 제목 검증 사례: TCG Core 2.01-r1.00 물리 284쪽 Table 230(인쇄 267쪽), Opal 2.01-r1.00 물리 24쪽 Table 13·14(인쇄 16쪽). 가로 본문·가로 표·세로 제목을 함께 대조한다. 전체 규격 품질의 통과 여부는 구현 후 별도 기록한다.

### Python 3.12 환경과 의존성 관리

| 패키지 | 지정 버전 |
| --- | --- |
| [pdfplumber](https://pypi.org/project/pdfplumber/0.11.11/) | 0.11.11 |
| [pypdf](https://pypi.org/project/pypdf/7.2.0/) | 7.2.0 |
| [pypdfium2](https://pypi.org/project/pypdfium2/5.15.2/) | 5.15.2 |
| [Pillow](https://pypi.org/project/pillow/13.0.0/) | 13.0.0 |

- 프로젝트 Python 범위는 `>=3.12,<3.13`이다. `pyproject.toml`의 requires-python도 이 값으로 설정한다. 실제 검증에 사용한 패치 버전·운영체제·아키텍처와 실행 결과는 `.work/` 아래의 로컬 검증 기록에 남기고 Git에 커밋하지 않는다.
- 프로젝트 외부에 독립적으로 관리되는 Python 3.12 설치를 기반으로 프로젝트 `.venv`를 생성한다. 앱 내부 캐시나 다른 가상환경을 기반 설치로 사용하지 않는다. `--system-site-packages`를 사용하지 않으며 pyvenv.cfg의 include-system-site-packages는 false여야 한다.
- `pyproject.toml`을 직접 의존성·프로젝트 패키지 정의의 단일 원본으로 둔다. 버전 갱신 시 Python 3.12를 지원하는 최신 정식 버전 중 배포 철회되지 않은 버전을 검증해 적용하고, 명세·설계·lock 파일을 함께 갱신한다.
- 깨끗한 검증용 3.12 환경에 지정 버전을 설치하고 `python -m pip check`, 설계에서 사용하는 API와 대표 PDF 동작을 검증한다. 프로젝트 자체와 개발 도구를 설치하기 전에 `python -m pip freeze` 결과로 간접 의존성까지 정확히 고정한 설치 목록을 생성한다. Windows는 `requirements-win-py312.lock`, Linux는 해당 플랫폼 검증 후 `requirements-linux-py312.lock`을 사용한다. 두 파일은 생성물이며 직접 의존성 변경은 pyproject.toml에서 시작한다.
- .venv 자체는 Git에 넣지 않고 명세·lock 파일·설치 절차를 관리한다. 새 환경을 기존 환경과 별도 경로에서 검증할 수 있지만 가상환경 폴더를 이름만 바꾸거나 이동해 최종 .venv로 삼지 않는다. 최종 경로에서 재생성해 검증된 lock 파일로 설치한다. 기존 환경의 교체·삭제는 실제 환경 구성 작업에서 대상 경로를 확인한 뒤 수행한다.
- 제품 소스가 준비되면 같은 가상환경에 프로젝트를 설치해 부모 실행과 `python -m spec_parser.review.http_worker`가 동일 패키지·Python을 사용하게 한다. 실행·설치 명령은 그 환경의 python을 명시적으로 사용한다.
- 환경 준비 완료 조건은 Python 3.12·외부 site-packages 비공유·lock 파일의 버전과 설치 버전 일치·pip check 통과 및 PDF 열기/회전/CropBox/UserUnit/혼합 방향 문자/영역 PNG 확인이다.

## 참조 계약

- [01-src/01-spec_parser/01-types/design.md](01-src/01-spec_parser/01-types/design.md): 자료형·정규 JSON·해시.
- [01-src/01-spec_parser/02-api/design.md](01-src/01-spec_parser/02-api/design.md): 공개 호출·오류 반환 연결.

## 사용 조건과 보장

- 사용 전 조건: 소속 기능의 자료·환경 계약을 준비하고 각 함수의 입력 조건을 지킨다.
- 보장: 하나의 선언은 실제 소유 소스에서 한 번만 정의하며 소유 구조와 호출 의존 관계를 구분한다.
- 사용자 책임: 진입·호출·저장·자원 정리는 해당 소스·함수 계약을 따른다.
- 완료 조건: 모든 직속 하위의 담당 부분과 그 하위 구현·필수 검증이 끝나고 이 폴더의 구성·연결 검증을 통과해야 한다. 폴더 완료 전에도 준비된 개별 결과는 자신의 사용 조건으로 사용할 수 있다.

## 구성

```text
01_SpecDbMaker/
├─ src/
│  └─ spec_parser/
├─ docs/
│  ├─ design/
│  └─ environment.md
├─ .sources/
├─ .work/
└─ .venv/
```

`하위 설계`에는 제품 소스 루트 `src`를 연결한다. `docs`의 설계·설치 문서, `.sources`의 원본 자료, `.work`의 작업 자료와 `.venv`의 설치 환경은 제품 Python 소유 대상으로 추가하지 않는다.

자료 보관 규칙은 [../../AGENTS.md](../../AGENTS.md)를 따르며, Git 제외 경로는 [../../.gitignore](../../.gitignore)에서 확인한다.

| 로컬 경로 | 보관 대상 | Git 관리 |
| --- | --- | --- |
| `.sources/` | 개발·검증에 사용하는 원본 PDF와 원문 목록 | 커밋 제외 |
| `.work/` | 개발 작업의 검증·검토 기록, 상세 JSON·로그, 백업·임시 자료 | 커밋 제외 |
| `.venv/` | 프로젝트 가상환경과 설치된 패키지 | 커밋 제외 |

설계서에는 검증 계획·기대값을 두고 실제 실행 결과는 `.work/`에 보관한다. 제품이 생성하는 저장 묶음과 검수 자료의 위치·형식은 아래 `외부 형식` 및 연결된 하위 계약을 따른다.

## 공개 대상·연결 계약

| 공개·연결 대상 | 역할·사용법 | 담당 설계서 |
| --- | --- | --- |
| `spec_parser.api.parse_pdf` | parse_pdf 공개 작업의 검사·하위 호출·저장·반환을 조정한다. | [01-src/01-spec_parser/02-api/01-parse_pdf/design.md](01-src/01-spec_parser/02-api/01-parse_pdf/design.md) |
| `spec_parser.api.review_pdf` | review_pdf 공개 작업의 검사·하위 호출·저장·반환을 조정한다. | [01-src/01-spec_parser/02-api/02-review_pdf/design.md](01-src/01-spec_parser/02-api/02-review_pdf/design.md) |
| `spec_parser.api.apply_corrections` | apply_corrections 공개 작업의 검사·하위 호출·저장·반환을 조정한다. | [01-src/01-spec_parser/02-api/03-apply_corrections/design.md](01-src/01-spec_parser/02-api/03-apply_corrections/design.md) |
| `spec_parser.api.approve_pdf` | approve_pdf 공개 작업의 검사·하위 호출·저장·반환을 조정한다. | [01-src/01-spec_parser/02-api/04-approve_pdf/design.md](01-src/01-spec_parser/02-api/04-approve_pdf/design.md) |

초기화·선언 연결은 [01-src/01-spec_parser/02-api/design.md](01-src/01-spec_parser/02-api/design.md)가 담당한다. 이 폴더 자체에 함수 처리 단계를 부여하지 않는다.

## 외부 형식

검토 화면의 답변 파일은 저장 묶음과 별도로 주어진다. [01-src/01-spec_parser/06-review/08-feedback/design.md](01-src/01-spec_parser/06-review/08-feedback/design.md)에서 발행 목록과 답변의 형식, 현재 저장본과의 대조 결과를 정의한다. 기존 공개 네 작업의 입력과 반환 형식은 유지한다.

[01-src/01-spec_parser/06-review/09-feedback_report/design.md](01-src/01-spec_parser/06-review/09-feedback_report/design.md)에서 한 번의 대조 결과에 포함된 서로 다른 의견과 출처를 집계하고 [01-src/01-spec_parser/06-review/10-feedback_html/design.md](01-src/01-spec_parser/06-review/10-feedback_html/design.md)에서 읽기 전용 HTML을 생성한다. 표시 틀은 [01-src/01-spec_parser/06-review/11-feedback_view/design.md](01-src/01-spec_parser/06-review/11-feedback_view/design.md)를 따른다. [../../pyproject.toml](../../pyproject.toml)의 패키지 자료에 [../../src/spec_parser/review/feedback_view.html](../../src/spec_parser/review/feedback_view.html)을 포함한다. 보고서 저장은 호출자가 담당하며 검수·수정·승인 상태에는 영향을 주지 않는다.

저장 묶음은 source.pdf·CURRENT·snapshots/·assets/로 구성한다. 정확한 포인터·스냅숏·자료 manifest는 [01-src/01-spec_parser/01-types/50-current/design.md](01-src/01-spec_parser/01-types/50-current/design.md), [01-src/01-spec_parser/01-types/49-envelope/design.md](01-src/01-spec_parser/01-types/49-envelope/design.md), [01-src/01-spec_parser/01-types/48-assetentry/design.md](01-src/01-spec_parser/01-types/48-assetentry/design.md)에 정의한다. 잠금·임시 파일은 [01-src/01-spec_parser/05-bundle_store/02-publish/01-publish_bundle/design.md](01-src/01-spec_parser/05-bundle_store/02-publish/01-publish_bundle/design.md)가 소유한다.

## 하위 설계

| 번호·이름 | 종류 | 담당 범위 | 설계서 | 구현 위치 |
| --- | --- | --- | --- | --- |
| 01 `src` | 폴더 | Python 소스 루트를 제공한다. | [01-src/design.md](01-src/design.md) | [../../src](../../src) |

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| `types.py`: [01-src/01-spec_parser/01-types/design.md](01-src/01-spec_parser/01-types/design.md) | 공통 자료형·예외 선언 및 직렬화 계산 계약 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `api.py`: [01-src/01-spec_parser/02-api/design.md](01-src/01-spec_parser/02-api/design.md) | 파싱·검수·수정·승인 공개 함수 연결 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |

구현 착수를 위해 사용 대상 전체의 구현 완료를 기다리지 않는다. 계약·선언으로 독립 구현하고 실제 연결 검증 시 필요한 구현만 준비한다. 문서 번호는 착수·호출 순서가 아니다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| DIR-01 구성·소유 | 실제 소스 경로·직속 하위 목록 | 하위의 상위는 이 문서 하나; 경로와 선언 소유 일치 | 경로·하위 표·상위 링크 대조 |
| DIR-02 공개·연결 | 공개 함수·파일 import와 계약 | 공개 위치 일치·순환 import 및 구현 선행 조건 순환 없음 | 실행용·타입 검사·동적 사용을 포함한 소스 파일 그래프 검사 |
| DIR-03 완료 조건 | 하위 결과물·검증 기록 | 모든 직속 하위와 폴더 구성·연결이 기준 충족 | 실적은 설계서 밖에서 확인; 하위 내부 알고리즘 검증을 반복하지 않음 |
| DIR-04 전체 결과 | 원문·고정 검수 응답·사람 수정·최종 승인 | 원문 근거 보존, 수정 후 재검수, 사람 승인 때만 approved | [01-src/01-spec_parser/02-api/01-parse_pdf/design.md](01-src/01-spec_parser/02-api/01-parse_pdf/design.md)부터 공개 네 작업을 연결하고 상태·저장 버전을 대조한다. |
| DIR-05 실패 연결 | 저장 경합·검수 실패·오래된 승인 기준 | 이전 불변 버전 보존·오류와 미검수 구분 | 고정 실패를 주입하고 각 공개 결과와 CURRENT를 대조한다. |
| DIR-06 로컬 자료 보관 | 프로젝트 폴더·보관 규칙·Git 제외 설정 | 원본은 `.sources/`, 개발 검증·검토 기록은 `.work/`에 위치하며 해당 자료와 `.venv/`는 Git 추적 대상이 아님 | 경로·문서 참조를 대조하고 `git check-ignore`와 `git ls-files`로 제외 설정·추적 여부를 확인한다. |
| DIR-07 자동 해소 | 자동 해소를 선택한 검수, 일치·불일치·불완전 응답과 내용 변경 | 일치한 근거만 현재 평가에 반영하고 사람이 요청한 버전만 승인한다. | 저장과 재개봉 뒤 원래 지적·사람 기록의 보존과 승인 조건을 대조한다. |
| ENV-01 독립 환경 | 새 3.12 환경·직접 명세·플랫폼 lock 파일 | Python 3.12, site 공유 false, 동일 버전 재설치, pip check 및 대표 PDF 확인 통과 | 고정 자료·실패 주입으로 값·순서·입력 불변을 대조한다. |
| DIR-08 예외 및 표본 | 미실행·실패·이의·자동 해소가 있는 판본 | 지적 분류가 빠짐없이 맞고 동일한 고정값으로 표본이 재현된다. | 서로 다른 PDF 지문을 거부하고 표본과 원문 쪽·지적 ID를 대조한다. |
| PARSER-01 규격 선택·회전 표 | 7개 규격 종류의 모든 등록 버전과 TCG 가로/세로 제목 정답 사례 | 선택 클래스·공통 출력·셀 텍스트·원문 좌표 일치; 미확정은 승인 불가 | 고정 자료·실패 주입으로 값·순서·입력 불변을 대조한다. |
