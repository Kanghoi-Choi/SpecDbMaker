# structure 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 폴더
- 이름: `structure`
- 구현 위치: [../../../../../src/spec_parser/structure](../../../../../src/spec_parser/structure)
- 역할: 문서 배치·섹션·요소 구성과 무결성 검사
- 책임 경계: 소스의 포함 범위·담당 위치·연결만 정의한다. 실행 처리는 소유 소스 파일과 함수가 담당한다.

## 범위·전제·실행 환경

[../../../design.md](../../../design.md#범위전제실행-환경)의 범위·Python 3.12 가상환경·도구 버전을 적용한다.

## 참조 계약

- [../01-types/design.md](../01-types/design.md): 자료형·정규 JSON·해시.
- [../02-api/design.md](../02-api/design.md): 공개 호출·오류 반환 연결.

- [05-text/design.md](05-text/design.md): 공통 텍스트 또는 규격별 파서 연결.

- [06-parsers/design.md](06-parsers/design.md): 공통 텍스트 또는 규격별 파서 연결.
- [07-grid/design.md](07-grid/design.md)의 원문 테두리 판정을 배치와 문서 구성이 공유한다.
- [08-headings/design.md](08-headings/design.md)는 북마크의 절 번호가 들어갈 자리에 놓인 이미지의 위치를 판독한다.
- [09-bus/design.md](09-bus/design.md)는 버스 전송 그림 안의 신호와 명칭·획을 대조한다.
- [10-spdm_figures/design.md](10-spdm_figures/design.md)는 SPDM 도해의 표제·외곽·상자와 선의 위치를 확인한다.
- [11-nvm_figures/design.md](11-nvm_figures/design.md)는 NVM 명령 집합 도해의 실제 인쇄 범위와 표식의 관계를 확인한다.
- [12-base_figures/design.md](12-base_figures/design.md)는 NVMe Base 도해 안에 겹친 선과 문자 및 표제의 일치를 확인한다.
- [13-mi_figures/design.md](13-mi_figures/design.md)는 NVMe-MI 도해의 전원 표시와 범례·시간 구간을 대조한다.
- [14-mi_tables/design.md](14-mi_tables/design.md)는 NVMe-MI 중첩 표의 인쇄 경계와 원문을 대조한다.
- [15-spdm_tables/design.md](15-spdm_tables/design.md)는 SPDM의 인쇄 열과 원문 필드, 쪽 경계를 확인한다.
- [16-base_tables/design.md](16-base_tables/design.md)는 NVMe Base의 인쇄 경계와 표제, 필드 순서를 대조한다.
- [17-base_drawings/design.md](17-base_drawings/design.md)는 NVMe Base의 격자 조각과 도해의 인쇄 범위, 전송 방식의 절 번호 이미지를 대조한다.
- [18-base_identify/design.md](18-base_identify/design.md)는 NVMe Base Identify Controller의 바깥 필드·비트·값 격자와 쪽 경계를 대조한다.
- [19-base_sanitize/design.md](19-base_sanitize/design.md)는 NVMe Base에서 Sanitize Status의 쪽을 넘는 상태값·비트·바이트와 안표 소속을 확인한다.
- [20-base_fields/design.md](20-base_fields/design.md)는 NVMe Base Identify Controller의 반복 열과 필드 안에서 이어지는 비트 표·주석을 대조한다.
- [21-base_logs/design.md](21-base_logs/design.md)는 NVMe Base 로그의 바이트 설명 안에서 쪽을 넘는 비트 및 값의 실제 인쇄 격자를 대조한다.
- [22-base_references/design.md](22-base_references/design.md)는 NVMe Base의 본문 인용과 독립된 표제를 구분한다.
- [23-base_boundaries/design.md](23-base_boundaries/design.md)는 NVMe Base에서 쪽 경계의 실제 열과 필드 순서, 표제의 관계를 확인한다.
- [24-base_examples/design.md](24-base_examples/design.md)는 NVMe Base의 LBA 상태 예시에서 번호와 값 표를 대조한다.
- [25-base_support/design.md](25-base_support/design.md)는 NVMe Base의 Fabrics와 Common I/O 지원 표의 머리·배경·서로 다른 명령 집합을 구분한다.
- [26-base_notes/design.md](26-base_notes/design.md)는 NVMe Base의 속성과 기능, 명령별 안표, 오프셋 머리의 주 번호와 공백을 구분한다.
- [27-base_changes/design.md](27-base_changes/design.md)는 NVMe Base의 안표와 그 밖의 같은 설명 안에 놓인 변경 표시를 인용에 대응시킨다.
- [28-base_descriptors/design.md](28-base_descriptors/design.md)는 NVMe Base에서 네임스페이스 식별 기술자의 본체와 식별자 종류·길이·정의를 구별한다.
- [29-base_titles/design.md](29-base_titles/design.md)는 NVMe Base의 인접한 두 표제와 표의 경계에 놓인 행·비트 범위를 확인한다.
- [30-nvm_boundaries/design.md](30-nvm_boundaries/design.md)는 NVM Command의 쪽 경계에서 여러 쪽의 필드가 따로 끝나거나 한 표로 계속되는 근거를 확인한다.
- [31-nvm_examples/design.md](31-nvm_examples/design.md)는 NVM Command의 범위·상태 예시에서 바깥 세 열과 각 값의 안표를 대조한다.
- [32-nvm_paragraphs/design.md](32-nvm_paragraphs/design.md)는 NVM Command의 표지·공지를 나누고 쪽을 넘기는 문단·문장과 줄 끝 붙임표의 근거를 확인한다.
- [33-nvm_lists/design.md](33-nvm_lists/design.md)는 NVM Command의 글머리표와 들여쓴 원문 줄 및 쪽을 넘긴 항목을 확인한다.

## 사용 조건과 보장

- 사용 전 조건: 소속 기능의 자료·환경 계약을 준비하고 각 함수의 입력 조건을 지킨다.
- 보장: 하나의 선언은 실제 소유 소스에서 한 번만 정의하며 소유 구조와 호출 의존 관계를 구분한다.
- 사용자 책임: 진입·호출·저장·자원 정리는 해당 소스·함수 계약을 따른다.
- 완료 조건: 모든 직속 하위의 담당 부분과 그 하위 구현·필수 검증이 끝나고 이 폴더의 구성·연결 검증을 통과해야 한다. 폴더 완료 전에도 준비된 개별 결과는 자신의 사용 조건으로 사용할 수 있다.

## 구성

```text
structure/
├─ layout.py
├─ compose.py
├─ validate.py
├─ __init__.py
├─ text.py
├─ parsers.py
├─ grid.py
├─ headings.py
├─ bus.py
├─ spdm_figures.py
├─ nvm_figures.py
├─ base_figures.py
├─ mi_figures.py
├─ mi_tables.py
├─ spdm_tables.py
├─ base_tables.py
├─ base_drawings.py
├─ base_identify.py
├─ base_sanitize.py
├─ base_fields.py
├─ base_logs.py
├─ base_references.py
├─ base_boundaries.py
├─ base_examples.py
├─ base_support.py
├─ base_notes.py
├─ base_changes.py
├─ base_descriptors.py
├─ base_titles.py
├─ nvm_boundaries.py
├─ nvm_examples.py
├─ nvm_paragraphs.py
└─ nvm_lists.py
```

파일 위치가 선언 소유자를 정한다. 다른 폴더의 호출·재공개·자료형 사용은 소유 관계를 변경하지 않는다.

## 공개 대상·연결 계약

| 공개·연결 대상 | 역할·사용법 | 담당 설계서 |
| --- | --- | --- |
| `spec_parser.structure.validate_document` | check_document의 패키지 공개 호출 경계를 제공한다. | [04-__init__/01-validate_document/design.md](04-__init__/01-validate_document/design.md) |
| `spec_parser.structure.resolve_profile` | 등록된 규격·버전의 판독 규칙과 처리 범위를 조회한다. | [06-parsers/09-resolve_profile/design.md](06-parsers/09-resolve_profile/design.md) |
| `spec_parser.structure.parse_document` | 배치·구성·무결성 검사를 연결해 유효 문서를 반환한다. | [04-__init__/02-parse_document/design.md](04-__init__/02-parse_document/design.md) |

초기화·선언 연결은 [04-__init__/design.md](04-__init__/design.md)가 담당한다. 이 폴더 자체에 함수 처리 단계를 부여하지 않는다.

공개 parse_pdf는 resolve_profile로 버전별 범위를 먼저 얻는다. parse_document → [06-parsers/08-select_parser/design.md](06-parsers/08-select_parser/design.md) → 규격 클래스의 parse → layout_source → compose_document → check_document로 연결한다. layout·compose는 [05-text/design.md](05-text/design.md)의 방향별 줄·매핑 기능을 공유한다. 공통 함수는 parsers를 역참조하지 않고 ParsingRules 값만 받는다. 저장·검수는 규격별 클래스가 아닌 공통 DocumentData를 사용한다.

## 하위 설계

| 번호·이름 | 종류 | 담당 범위 | 설계서 | 구현 위치 |
| --- | --- | --- | --- | --- |
| 01 `layout.py` | 소스 파일 | layout 소스의 선언·import·파일 상태 | [01-layout/design.md](01-layout/design.md) | [../../../../../src/spec_parser/structure/layout.py](../../../../../src/spec_parser/structure/layout.py) |
| 02 `compose.py` | 소스 파일 | compose 소스의 선언·import·파일 상태 | [02-compose/design.md](02-compose/design.md) | [../../../../../src/spec_parser/structure/compose.py](../../../../../src/spec_parser/structure/compose.py) |
| 03 `validate.py` | 소스 파일 | validate 소스의 선언·import·파일 상태 | [03-validate/design.md](03-validate/design.md) | [../../../../../src/spec_parser/structure/validate.py](../../../../../src/spec_parser/structure/validate.py) |
| 04 `__init__.py` | 소스 파일 | __init__ 소스의 선언·import·파일 상태 | [04-__init__/design.md](04-__init__/design.md) | [../../../../../src/spec_parser/structure/__init__.py](../../../../../src/spec_parser/structure/__init__.py) |
| 05 `spec_parser.structure.text` | 소스 파일 | 방향별 줄 구성과 원문 매핑을 가진 줄 연결 | [05-text/design.md](05-text/design.md) | [../../../../../src/spec_parser/structure/text.py](../../../../../src/spec_parser/structure/text.py) |
| 06 `spec_parser.structure.parsers` | 소스 파일 | 규격·버전에 대응하는 파서 선택과 불변 판독 설정 | [06-parsers/design.md](06-parsers/design.md) | [../../../../../src/spec_parser/structure/parsers.py](../../../../../src/spec_parser/structure/parsers.py) |
| 07 `spec_parser.structure.grid` | 소스 파일 | 원문 표의 독립된 칸 테두리 확인 | [07-grid/design.md](07-grid/design.md) | [../../../../../src/spec_parser/structure/grid.py](../../../../../src/spec_parser/structure/grid.py) |
| 08 `spec_parser.structure.headings` | 소스 파일 | 제목의 번호 자리와 이미지 위치 대조 | [08-headings/design.md](08-headings/design.md) | [../../../../../src/spec_parser/structure/headings.py](../../../../../src/spec_parser/structure/headings.py) |
| 09 `spec_parser.structure.bus` | 소스 파일 | 버스 전송 그림의 신호와 범위 확인 | [09-bus/design.md](09-bus/design.md) | [../../../../../src/spec_parser/structure/bus.py](../../../../../src/spec_parser/structure/bus.py) |
| 10 `spec_parser.structure.spdm_figures` | 소스 파일 | SPDM의 그림과 표제 및 내부 인쇄 근거 | [10-spdm_figures/design.md](10-spdm_figures/design.md) | [../../../../../src/spec_parser/structure/spdm_figures.py](../../../../../src/spec_parser/structure/spdm_figures.py) |
| 11 `spec_parser.structure.nvm_figures` | 소스 파일 | NVM 명령 집합 그림의 경계와 표식 판정 | [11-nvm_figures/design.md](11-nvm_figures/design.md) | [../../../../../src/spec_parser/structure/nvm_figures.py](../../../../../src/spec_parser/structure/nvm_figures.py) |
| 12 `spec_parser.structure.base_figures` | 소스 파일 | NVMe Base 도해 안의 표기와 선 판정 | [12-base_figures/design.md](12-base_figures/design.md) | [../../../../../src/spec_parser/structure/base_figures.py](../../../../../src/spec_parser/structure/base_figures.py) |
| 13 `spec_parser.structure.mi_figures` | 소스 파일 | NVMe-MI 도해의 문자·획·표기 확인 | [13-mi_figures/design.md](13-mi_figures/design.md) | [../../../../../src/spec_parser/structure/mi_figures.py](../../../../../src/spec_parser/structure/mi_figures.py) |
| 14 `spec_parser.structure.mi_tables` | 소스 파일 | NVMe-MI의 중첩 표와 칸 판정 | [14-mi_tables/design.md](14-mi_tables/design.md) | [../../../../../src/spec_parser/structure/mi_tables.py](../../../../../src/spec_parser/structure/mi_tables.py) |
| 15 `spec_parser.structure.spdm_tables` | 소스 파일 | SPDM 표의 인쇄 칸과 쪽 연결 | [15-spdm_tables/design.md](15-spdm_tables/design.md) | [../../../../../src/spec_parser/structure/spdm_tables.py](../../../../../src/spec_parser/structure/spdm_tables.py) |
| 16 `spec_parser.structure.base_tables` | 소스 파일 | NVMe Base 표의 격자·필드 대조 | [16-base_tables/design.md](16-base_tables/design.md) | [../../../../../src/spec_parser/structure/base_tables.py](../../../../../src/spec_parser/structure/base_tables.py) |
| 17 `spec_parser.structure.base_drawings` | 소스 파일 | NVMe Base 도해의 격자 조각·범위 및 절 번호 이미지 대조 | [17-base_drawings/design.md](17-base_drawings/design.md) | [../../../../../src/spec_parser/structure/base_drawings.py](../../../../../src/spec_parser/structure/base_drawings.py) |
| 18 `spec_parser.structure.base_identify` | 소스 파일 | NVMe Base Identify Controller의 안표·행 연결 | [18-base_identify/design.md](18-base_identify/design.md) | [../../../../../src/spec_parser/structure/base_identify.py](../../../../../src/spec_parser/structure/base_identify.py) |
| 19 `spec_parser.structure.base_sanitize` | 소스 파일 | NVMe Base Sanitize Status의 쪽 연결 | [19-base_sanitize/design.md](19-base_sanitize/design.md) | [../../../../../src/spec_parser/structure/base_sanitize.py](../../../../../src/spec_parser/structure/base_sanitize.py) |
| 20 `spec_parser.structure.base_fields` | 소스 파일 | NVMe Base Identify Controller의 계속 행 판독 | [20-base_fields/design.md](20-base_fields/design.md) | [../../../../../src/spec_parser/structure/base_fields.py](../../../../../src/spec_parser/structure/base_fields.py) |
| 21 `spec_parser.structure.base_logs` | 소스 파일 | NVMe Base 로그의 비트와 값 표 경계 | [21-base_logs/design.md](21-base_logs/design.md) | [../../../../../src/spec_parser/structure/base_logs.py](../../../../../src/spec_parser/structure/base_logs.py) |
| 22 `spec_parser.structure.base_references` | 소스 파일 | NVMe Base의 줄 첫머리 Figure 인용 | [22-base_references/design.md](22-base_references/design.md) | [../../../../../src/spec_parser/structure/base_references.py](../../../../../src/spec_parser/structure/base_references.py) |
| 23 `spec_parser.structure.base_boundaries` | 소스 파일 | NVMe Base의 쪽 경계와 필드 순서 | [23-base_boundaries/design.md](23-base_boundaries/design.md) | [../../../../../src/spec_parser/structure/base_boundaries.py](../../../../../src/spec_parser/structure/base_boundaries.py) |
| 24 `spec_parser.structure.base_examples` | 소스 파일 | NVMe Base의 LBA 예시와 안표 | [24-base_examples/design.md](24-base_examples/design.md) | [../../../../../src/spec_parser/structure/base_examples.py](../../../../../src/spec_parser/structure/base_examples.py) |
| 25 `spec_parser.structure.base_support` | 소스 파일 | NVMe Base의 명령 지원 표와 표제 배경 | [25-base_support/design.md](25-base_support/design.md) | [../../../../../src/spec_parser/structure/base_support.py](../../../../../src/spec_parser/structure/base_support.py) |
| 26 `spec_parser.structure.base_notes` | 소스 파일 | NVMe Base 표 주 번호의 원문 순서 | [26-base_notes/design.md](26-base_notes/design.md) | [../../../../../src/spec_parser/structure/base_notes.py](../../../../../src/spec_parser/structure/base_notes.py) |
| 27 `spec_parser.structure.base_changes` | 소스 파일 | NVMe Base 안표와 설명의 변경 표시 | [27-base_changes/design.md](27-base_changes/design.md) | [../../../../../src/spec_parser/structure/base_changes.py](../../../../../src/spec_parser/structure/base_changes.py) |
| 28 `spec_parser.structure.base_descriptors` | 소스 파일 | 식별자 종류 값 표와 바이트 00의 쪽 경계 | [28-base_descriptors/design.md](28-base_descriptors/design.md) | [../../../../../src/spec_parser/structure/base_descriptors.py](../../../../../src/spec_parser/structure/base_descriptors.py) |
| 29 `spec_parser.structure.base_titles` | 소스 파일 | 두 쪽에서 독립된 표제와 필드의 구별 | [29-base_titles/design.md](29-base_titles/design.md) | [../../../../../src/spec_parser/structure/base_titles.py](../../../../../src/spec_parser/structure/base_titles.py) |
| 30 `spec_parser.structure.nvm_boundaries` | 소스 파일 | NVM Command의 쪽 경계에서 독립된 표와 이어진 표 구분 | [30-nvm_boundaries/design.md](30-nvm_boundaries/design.md) | [../../../../../src/spec_parser/structure/nvm_boundaries.py](../../../../../src/spec_parser/structure/nvm_boundaries.py) |
| 31 `spec_parser.structure.nvm_examples` | 소스 파일 | LBA 상태 예시의 세 열과 값 칸의 안표 확인 | [31-nvm_examples/design.md](31-nvm_examples/design.md) | [../../../../../src/spec_parser/structure/nvm_examples.py](../../../../../src/spec_parser/structure/nvm_examples.py) |
| 32 `spec_parser.structure.nvm_paragraphs` | 소스 파일 | NVM 명령 집합의 표지·공지와 본문 경계 및 붙임표 구별 | [32-nvm_paragraphs/design.md](32-nvm_paragraphs/design.md) | [../../../../../src/spec_parser/structure/nvm_paragraphs.py](../../../../../src/spec_parser/structure/nvm_paragraphs.py) |
| 33 `spec_parser.structure.nvm_lists` | 소스 파일 | NVM 명령 집합의 글머리표·하위 항목과 쪽을 넘긴 목록 구별 | [33-nvm_lists/design.md](33-nvm_lists/design.md) | [../../../../../src/spec_parser/structure/nvm_lists.py](../../../../../src/spec_parser/structure/nvm_lists.py) |

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| `types.py`: [../01-types/design.md](../01-types/design.md) | 공통 자료형·예외 선언 및 직렬화 계산 계약 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `__init__.py`: [04-__init__/design.md](04-__init__/design.md) | __init__ 소스의 선언·import·파일 상태 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |

구현 착수를 위해 사용 대상 전체의 구현 완료를 기다리지 않는다. 계약·선언으로 독립 구현하고 실제 연결 검증 시 필요한 구현만 준비한다. 문서 번호는 착수·호출 순서가 아니다.

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [05-text/design.md](05-text/design.md) | 공통 텍스트 또는 규격별 파서 연결 | 계약 확정·선언 준비 | 구현 착수 전 |
| [06-parsers/design.md](06-parsers/design.md) | 공통 텍스트 또는 규격별 파서 연결 | 계약 확정·선언 준비 | 구현 착수 전 |
| [07-grid/design.md](07-grid/design.md) | 공통 테두리 판정 | 계약 확정·선언 준비 | 구현 착수 전 |
| [08-headings/design.md](08-headings/design.md) | 절 번호 자리 이미지 후보 | 계약 확정·선언 준비 | 구현 착수 전 |
| [09-bus/design.md](09-bus/design.md) | 전송 그림의 신호와 외곽 | 계약 확정·선언 준비 | 구현 착수 전 |
| [10-spdm_figures/design.md](10-spdm_figures/design.md) | SPDM 그림의 인쇄 범위와 위치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [11-nvm_figures/design.md](11-nvm_figures/design.md) | NVM 명령 집합 그림의 원문 범위 | 계약 확정·선언 준비 | 구현 착수 전 |
| [12-base_figures/design.md](12-base_figures/design.md) | NVMe Base 도해의 인쇄 근거 | 계약 확정·선언 준비 | 구현 착수 전 |
| [13-mi_figures/design.md](13-mi_figures/design.md) | NVMe-MI 도해의 원문 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [14-mi_tables/design.md](14-mi_tables/design.md) | NVMe-MI 중첩 표와 인쇄 근거 | 계약 확정·선언 준비 | 구현 착수 전 |
| [15-spdm_tables/design.md](15-spdm_tables/design.md) | SPDM의 열 복원 및 쪽 경계 대조 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [16-base_tables/design.md](16-base_tables/design.md) | NVMe Base의 인쇄 격자 판정 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [17-base_drawings/design.md](17-base_drawings/design.md) | NVMe Base의 도해 범위 및 번호 이미지 판정 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [18-base_identify/design.md](18-base_identify/design.md) | NVMe Base Identify Controller의 계층별 원문과 비트 경계 대조 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [19-base_sanitize/design.md](19-base_sanitize/design.md) | 단독 바이트와 상태값 안표의 원문 경계 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [20-base_fields/design.md](20-base_fields/design.md) | 계속 행과 주석의 소속 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [21-base_logs/design.md](21-base_logs/design.md) | 두 쪽의 표제·직접 공백·격자와 행 순서 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [22-base_references/design.md](22-base_references/design.md) | 들여쓰기·문장과 표제 원문 대조 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [23-base_boundaries/design.md](23-base_boundaries/design.md) | 이웃 쪽의 인쇄선·필드와 안표 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [24-base_examples/design.md](24-base_examples/design.md) | 두 줄 표제와 각 값의 범위 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [25-base_support/design.md](25-base_support/design.md) | 명령 지원 표의 머리와 독립 표제 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [26-base_notes/design.md](26-base_notes/design.md) | 명칭과 주 번호의 인쇄 위치 및 순서 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [27-base_changes/design.md](27-base_changes/design.md) | 설명·인용·값 표의 위치 대조 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [28-base_descriptors/design.md](28-base_descriptors/design.md) | 식별 기술자의 예약 행과 설명·인용·안표의 쪽 연결 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [29-base_titles/design.md](29-base_titles/design.md) | 인쇄 표제·머리·끝 행과 첫 필드의 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [30-nvm_boundaries/design.md](30-nvm_boundaries/design.md) | NVM 명령 집합의 독립된 표와 이어진 표를 구분하는 표제와 필드 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [31-nvm_examples/design.md](31-nvm_examples/design.md) | NVM 명령 집합의 범위 및 상태 예시와 값 칸의 안표 근거 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [32-nvm_paragraphs/design.md](32-nvm_paragraphs/design.md) | NVM 명령 집합의 표지·공지 및 쪽을 넘긴 문장·문단과 나뉜 합성어 구분 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [33-nvm_lists/design.md](33-nvm_lists/design.md) | NVM 명령 집합의 원문 글머리표·들여쓰기와 나머지 줄의 연결 | 계약 확정·선언 준비 | 호출부 작성 전 |

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| DIR-01 구성·소유 | 실제 소스 경로·직속 하위 목록 | 하위의 상위는 이 문서 하나; 경로와 선언 소유 일치 | 경로·하위 표·상위 링크 대조 |
| DIR-02 공개·연결 | 공개 함수·파일 import와 계약 | 공개 위치 일치·순환 import 및 구현 선행 조건 순환 없음 | 실행용·타입 검사·동적 사용을 포함한 소스 파일 그래프 검사 |
| DIR-03 완료 조건 | 하위 결과물·검증 기록 | 모든 직속 하위와 폴더 구성·연결이 기준 충족 | 실적은 설계서 밖에서 확인; 하위 내부 알고리즘 검증을 반복하지 않음 |
