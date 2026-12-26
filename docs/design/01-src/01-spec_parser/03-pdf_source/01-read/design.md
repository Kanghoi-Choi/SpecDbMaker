# read.py 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 소스 파일
- 이름: `read.py`
- 구현 위치: [../../../../../../src/spec_parser/pdf_source/read.py](../../../../../../src/spec_parser/pdf_source/read.py)
- 역할: read 소스의 선언·import·파일 상태
- 모듈: `spec_parser.pdf_source.read`.
- 직접 구현하는 범위: 하위 선언의 배치·import·파일 계약.
- 하위가 담당하는 범위: 아래 함수·자료형·클래스의 계약과 내부 처리.

## 범위·전제·실행 환경

[../../../../design.md](../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 지정 도구 버전을 따른다. 구현 경로는 예정 위치이며 소스·실행 검증 실적은 이 설계서에서 판정하지 않는다.

## 참조 계약

- [../../../../design.md](../../../../design.md): 전체 범위·실행 환경.
- [../../01-types/design.md](../../01-types/design.md): 자료 선언·정규 JSON·해시·불변 취급.

## 사용 조건과 보장

- 사용 전 조건: 참조 모듈의 계약·선언과 적용 라이브러리를 준비한다.
- 정상 완료 시 보장: 아래 공개 선언을 한 곳에서 제공한다. import만으로 PDF·저장·API 작업을 시작하지 않는다.
- 실패 시 보장: import 실패를 전파하며 입력 원문·게시 파일·외부 API를 변경하지 않는다.
- 사용자 책임: 실제 호출·자원 정리의 담당 계약은 각 하위 설계서를 따른다.

## 공개 인터페이스

| 공개 이름 | 종류·역할 | 정의 위치·계약 | 공개 방식 |
| --- | --- | --- | --- |
| `SourceError` | code·details로 전달하는 SourceError 예외 | [01-sourceerror/design.md](01-sourceerror/design.md) | 직접 정의 |
| `read_source` | PDF 한 개의 문자·좌표·선·이미지 위치·표 후보·북마크를 추출한다. | [02-read_source/design.md](02-read_source/design.md) | 직접 정의 |
| is_table_object | 표 탐지용 내부 콜백; 패키지에서 재공개하지 않음 | [03-is_table_object/design.md](03-is_table_object/design.md) | 직접 정의 |
| `page_transform` | 원문 추출과 영역 생성에 공통으로 쓰는 좌표 변환으로 패키지에서 재공개하지 않는다. | [04-page_transform/design.md](04-page_transform/design.md) | 직접 정의 |

read_source는 정규화 페이지 문자에서 matrix·rotation·회전 제거 size를 보존한다. 방향을 읽기 순서로 사용하는 책임은 structure.text에 있다.

## import·참조

| 가져오는 대상 | 원본·경로 | 가져오는 조건·시점 | 용도 |
| --- | --- | --- | --- |
| pathlib.Path; io.BytesIO; copy; hashlib; re; math | Python 표준 라이브러리 | 항상·실행용 | 파일·메모리·해시·좌표 |
| pdfplumber; pypdf | 고정 PDF 도구 버전 | 항상·실행용 | 원문 추출 |
| pathlib.Path | Python 3.12 표준 라이브러리 | 항상·실행용 | 경로 타입·입력 검사 |
| json; hashlib; dataclasses.fields, is_dataclass, replace | Python 표준 라이브러리 | C·H 계산 또는 불변 값 구성에 사용하는 실행용 선언 | 해당 함수의 정규 JSON·해시·새 값 구성 |
| Issue, Char, ImageBox, HeadingHint, Page, SourceDocument, Box, Edge, TableCandidate, JsonValue | `spec_parser.types`: [../../01-types/design.md](../../01-types/design.md) | 항상·실행용 | 계약·선언 또는 실제 하위 호출 |

표의 프로젝트 선언은 원본 모듈에서 같은 이름으로 가져온다. 별칭·TYPE_CHECKING 전용·함수 내부 지연 import로 순환을 숨기지 않는다. 타입 표기는 `from __future__ import annotations`로 지연 평가하되 의존 검사에는 포함한다.

| 가져오는 대상 | 원본·경로 | 가져오는 조건·시점 | 용도 |
| --- | --- | --- | --- |
| atan2, degrees, hypot, radians, sin | math | 항상·실행용 | 문자 행렬의 방향·기울임 판독 |

## 하위 설계

| 번호·이름 | 종류 | 담당 범위 | 설계서 | 구현 위치 |
| --- | --- | --- | --- | --- |
| 01 `SourceError` | 클래스 | code·details로 전달하는 SourceError 예외 | [01-sourceerror/design.md](01-sourceerror/design.md) | [../../../../../../src/spec_parser/pdf_source/read.py](../../../../../../src/spec_parser/pdf_source/read.py) |
| 02 `spec_parser.pdf_source.read.read_source` | 함수 | PDF 한 개의 문자·좌표·선·이미지 위치·표 후보·북마크를 추출한다. | [02-read_source/design.md](02-read_source/design.md) | [../../../../../../src/spec_parser/pdf_source/read.py](../../../../../../src/spec_parser/pdf_source/read.py) |
| 03 `is_table_object` | 함수 | 표 후보 탐지에 사용할 선·테두리 객체를 선택한다. | [03-is_table_object/design.md](03-is_table_object/design.md) | [../../../../../../src/spec_parser/pdf_source/read.py](../../../../../../src/spec_parser/pdf_source/read.py) |
| 04 `page_transform` | 함수 | 가시 영역의 폭과 높이, 시계 방향 회전과 배율 및 원점 이동을 반영한 PDF 변환을 계산한다. | [04-page_transform/design.md](04-page_transform/design.md) | [../../../../../../src/spec_parser/pdf_source/read.py](../../../../../../src/spec_parser/pdf_source/read.py) |

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| `spec_parser.types.Issue`: [../../01-types/04-issue/design.md](../../01-types/04-issue/design.md) | 확인이 필요한 항목 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.Char`: [../../01-types/05-char/design.md](../../01-types/05-char/design.md) | PDF에서 직접 추출한 문자 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.ImageBox`: [../../01-types/07-imagebox/design.md](../../01-types/07-imagebox/design.md) | 픽셀을 담지 않는 이미지 위치 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.HeadingHint`: [../../01-types/09-headinghint/design.md](../../01-types/09-headinghint/design.md) | 북마크의 섹션 단서 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.Page`: [../../01-types/10-page/design.md](../../01-types/10-page/design.md) | 한 페이지의 추출 결과 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.SourceDocument`: [../../01-types/11-sourcedocument/design.md](../../01-types/11-sourcedocument/design.md) | PDF 한 개의 닫힌 값 결과 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.Box`: [../../01-types/02-box/design.md](../../01-types/02-box/design.md) | 가시 페이지 위치의 네 좌표 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `types.py`: [../../01-types/design.md](../../01-types/design.md) | 공통 자료형·예외 선언 및 직렬화 계산 계약 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.Edge`: [../../01-types/06-edge/design.md](../../01-types/06-edge/design.md) | 선·도형의 선 조각 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.TableCandidate`: [../../01-types/08-tablecandidate/design.md](../../01-types/08-tablecandidate/design.md) | 해석 전의 표·셀 후보 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.JsonValue`: [../../01-types/01-jsonvalue/design.md](../../01-types/01-jsonvalue/design.md) | JSON으로 표현할 수 있는 재귀 값 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |

구현 착수를 위해 사용 대상 전체의 구현 완료를 기다리지 않는다. 계약·선언으로 독립 구현하고 실제 연결 검증 시 필요한 구현만 준비한다. 문서 번호는 착수·호출 순서가 아니다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| FILE-01 공개·소유 | 파일 선언과 하위 설계 | 직접 선언은 직속 하위 한 곳에 대응 | AST 선언·경로·문서 목록을 대조한다. |
| FILE-02 import·부작용 | 새 프로세스에서 import | 선언 준비; PDF·결과 저장·외부 API 호출 0회 | 자원 접근 관찰과 실제 소스 import 그래프 검사 |
| FILE-03 완료 조건 | 직속 하위 결과와 파일 연결 | 모든 하위와 파일 자체 구성·연결 검증 충족 | 실적은 설계서 밖에서 확인하며 하위 내부 검증을 중복 작성하지 않는다. |
