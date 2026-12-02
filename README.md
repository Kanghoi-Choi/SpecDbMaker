# 규격 PDF 파서

NVMe·SPDM·TCG의 영어 규격 PDF에서 문단·목록·각주·수식·그림·표와 섹션 구조를 추출하고, 원문 위치를 보존하며 검수·사람 수정·승인하기 위한 Python 파서 프로젝트다. 구조화된 결과를 JSON 파일로 출력하도록 설계한다.

## 현재 상태

첫 구현 작업인 Windows Python 3.12 환경 준비와 최소 패키지 구성을 완료했다. 직접 의존성은 pyproject.toml, 실행 의존성 lock 파일은 requirements-win-py312.lock으로 관리한다.

원문 추출에 필요한 최소 자료형 10개를 [src/spec_parser/types.py](src/spec_parser/types.py)에, SourceError·표 객체 판정 is_table_object·원문 추출 read_source를 [src/spec_parser/pdf_source/read.py](src/spec_parser/pdf_source/read.py)에 구현했다. read_source는 원본 바이트·메타데이터·북마크와 페이지별 문자·선·이미지 위치·표 후보를 반환하며, 부분 실패는 페이지 결과와 Issue에 보존한다. [src/spec_parser/pdf_source/__init__.py](src/spec_parser/pdf_source/__init__.py)는 모듈을 가져오기 위한 최소 패키지 골격이다.

현재 구현 범위는 위 자료형 선언과 read.py의 원문 추출·예외·표 판정 동작이다. read_pdf 공개 연결·영역 렌더링·구조 파싱·저장·검수·승인 기능과 types.py·pdf_source의 전체 설계는 아직 완료되지 않았다. 다음 구현 후보는 read_pdf 패키지 공개 연결이며, 이번 변경의 사용자 검토 후 별도 작업으로 진행한다.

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
