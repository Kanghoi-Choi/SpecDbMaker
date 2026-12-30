# 설계서 안내

- 최상위 폴더 설계: [design.md](design.md).
- 범위: 영어 규격 PDF의 구조 파싱·파일 출력·AI 검수·사람 수정·최종 승인.
- 문서는 실제 소유 관계인 폴더 → 소스 파일 → 함수·자료형·클래스 → 직접 작성 메서드 순으로 배치한다. dataclass·TypedDict·타입 별칭은 각 전용 자료형 계약에서 설명한다.
- 각 폴더의 01부터 시작하는 번호는 문서 정렬 번호다. 구현 착수 순서·실행 순서를 뜻하지 않는다.
- 구현 시 해당 문서의 `사용 대상과 선행 조건`에서 계약·선언 준비와 연결 검증 전 구현 완료를 구분한다.
- 하위 상세 동작은 담당 문서에서 한 번만 정의하며 상위는 직속 하위와 연결 계약을 제공한다.

## 주요 경로

| 대상 | 설계서 |
| --- | --- |
| 공개 API·공통 자료·원문·구조·저장·검수 패키지를 연결한다. | [01-src/01-spec_parser/design.md](01-src/01-spec_parser/design.md) |
| 공통 자료형·예외 선언 및 직렬화 계산 계약 | [01-src/01-spec_parser/01-types/design.md](01-src/01-spec_parser/01-types/design.md) |
| 파싱·검수·수정·승인 공개 함수 연결 | [01-src/01-spec_parser/02-api/design.md](01-src/01-spec_parser/02-api/design.md) |
| PDF 값 추출과 영역 자료 생성 | [01-src/01-spec_parser/03-pdf_source/design.md](01-src/01-spec_parser/03-pdf_source/design.md) |
| 문서 배치·섹션·요소 구성과 무결성 검사 | [01-src/01-spec_parser/04-structure/design.md](01-src/01-spec_parser/04-structure/design.md) |
| 불변 원본·자료·스냅숏 저장과 읽기 | [01-src/01-spec_parser/05-bundle_store/design.md](01-src/01-spec_parser/05-bundle_store/design.md) |
| 검수 근거·답변 대조·사람 수정·승인 상태 계산 | [01-src/01-spec_parser/06-review/design.md](01-src/01-spec_parser/06-review/design.md) |
| 발행 항목과 검수 답변의 연결, 현재 저장본과의 읽기 전용 대조 | [01-src/01-spec_parser/06-review/08-feedback/design.md](01-src/01-spec_parser/06-review/08-feedback/design.md) |
| 중복·충돌·보류 구분과 의견별 출처·관련 항목 | [01-src/01-spec_parser/06-review/09-feedback_report/design.md](01-src/01-spec_parser/06-review/09-feedback_report/design.md) |
| 오프라인 보고서 생성과 표시 데이터 | [01-src/01-spec_parser/06-review/10-feedback_html/design.md](01-src/01-spec_parser/06-review/10-feedback_html/design.md) |
| 보고서의 원문·의견 비교와 출처별 탐색 | [01-src/01-spec_parser/06-review/11-feedback_view/design.md](01-src/01-spec_parser/06-review/11-feedback_view/design.md) |
| 7종 규격별 파서·다중 버전 등록·불변 규칙 | [01-src/01-spec_parser/04-structure/06-parsers/design.md](01-src/01-spec_parser/04-structure/06-parsers/design.md) |
| 방향별 줄·셀 텍스트·원문 매핑 | [01-src/01-spec_parser/04-structure/05-text/design.md](01-src/01-spec_parser/04-structure/05-text/design.md) |

## 구현 시작점

현재 구현 상태와 지원 시작 버전은 [../../README.md](../../README.md)에서 확인한다. 설계서에는 검증 계획을 두며 실제 실행 결과는 프로젝트 루트 `.work/`에 로컬로 기록하고 Git에 커밋하지 않는다. 보관 경로와 관리 범위는 [design.md](design.md#구성)를 따른다.

1. Python 3.12 독립 가상환경과 의존성 lock 파일을 먼저 준비한다. 환경 계약은 [design.md](design.md#python-312-환경과-의존성-관리)를 따른다.
2. 필요한 자료형·예외 선언을 준비하고, 원문 추출 [01-src/01-spec_parser/03-pdf_source/01-read/02-read_source/design.md](01-src/01-spec_parser/03-pdf_source/01-read/02-read_source/design.md)부터 결과를 확인한다. 저장·검수·승인 전체 구현을 기다리지 않는다.
3. 첫 원문 추출에서 문자 matrix·rotation과 페이지 변환 객체를 확인한다. 이후 공통 방향별 텍스트 처리 → 규격별 파서 연결 → 원문별 정답 대조 순으로 진행한다. 규격 선택 클래스·공통 자료 선언은 실제 모든 파서의 구현 완료를 기다리지 않고 준비할 수 있다.

요구사항 분리·requirement ID·다른 파일 형식·Feature Set은 후속 범위다.

규격별 파서 연결 시 모든 등록 버전의 선택·처리 범위와 기준 버전 미만·초안·미등록판의 거부를 함께 확인한다. 새 정식판은 등록 목록·규칙·범위·검증 사례를 함께 갱신한다.
