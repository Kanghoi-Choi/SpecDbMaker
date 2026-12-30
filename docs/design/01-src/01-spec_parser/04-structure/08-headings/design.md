# headings.py 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 소스 파일
- 이름: `headings.py` (`spec_parser.structure.headings`)
- 구현 위치: [../../../../../../src/spec_parser/structure/headings.py](../../../../../../src/spec_parser/structure/headings.py)
- 역할: 배치와 문서 구성에서 공유하는 제목 앞의 작은 이미지 위치 근거를 제공한다.
- 직접 구현하는 범위: 표준 라이브러리·자료형 import와 함수 선언
- 하위가 담당하는 범위: 번호를 포함할 수 있는 이미지와 절 제목의 정렬 확인

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경과 가시 페이지의 포인트 좌표계를 사용한다.

## 참조 계약

- [../../01-types/29-line/design.md](../../01-types/29-line/design.md)의 제목 줄과 문자 좌표를 사용한다.
- [../../01-types/07-imagebox/design.md](../../01-types/07-imagebox/design.md)의 원래 이미지 ID·외곽을 보존한다.
- [../../01-types/06-edge/design.md](../../01-types/06-edge/design.md)와 [../../01-types/08-tablecandidate/design.md](../../01-types/08-tablecandidate/design.md)의 선과 후보 영역을 사용한다.

## 사용 조건과 보장

- 사용 전 조건: 프로젝트 소스와 자료형 모듈을 불러올 수 있어야 한다.
- 정상 완료 시 보장: 좌표 검사 함수를 가져올 수 있으며 파일을 읽거나 판독 결과를 바꾸지 않는다.
- 실패 시 보장: import 실패를 호출자에게 전달한다. 외부 상태를 변경하지 않는다.
- 호출자 책임: 북마크·인쇄 제목과의 대조, 이미지 보존과 소속 결정을 호출자가 처리한다.

## 공개 인터페이스

| 공개 이름 | 종류·역할 | 정의 위치·계약 | 공개 방식 |
| --- | --- | --- | --- |
| `number_image` | 절 번호 자리의 이미지 후보 한 개를 확인하는 함수 | [01-number_image/design.md](01-number_image/design.md) | 모듈에서 직접 정의하며 패키지 진입점에서는 재공개하지 않는다. |

## import·참조

| 가져오는 대상 | 원본·경로 | 가져오는 조건·시점 | 용도 |
| --- | --- | --- | --- |
| annotations | Python 표준 `__future__` | 항상·컴파일 시 | 타입 표기 평가 연기 |
| re | Python 표준 `re` | 항상·실행용 | 숫자로 된 절 번호와 원문 ID의 형식 확인 |
| Edge, ImageBox, Line, TableCandidate | [../../01-types/design.md](../../01-types/design.md) | 항상·실행용 | 제목 줄과 원래 이미지·선·표의 위치 |

`from __future__ import annotations`, `import re`, `from spec_parser.types import Edge, ImageBox, Line, TableCandidate` 순으로 가져온다. 자료형 정의가 없으면 import에 실패한다.

## 초기화·진입점

import하면 자료형을 참조하고 함수를 선언한다. 단독 실행에 따른 추가 처리는 없으며 반복 import는 Python 모듈 캐시를 따른다.

## 하위 설계

| 대상 | 종류 | 역할 | 설계 | 구현 위치 |
| --- | --- | --- | --- | --- |
| 01 `spec_parser.structure.headings.number_image` | 함수 | 인쇄 제목 앞의 이미지 후보 확인 | [01-number_image/design.md](01-number_image/design.md) | [../../../../../../src/spec_parser/structure/headings.py](../../../../../../src/spec_parser/structure/headings.py) |
| 02 `spec_parser.structure.headings._number_position` | 함수 | 절 번호 너비·간격과 두 동명 완료 절의 인쇄 정렬을 확인한다. | [02-_number_position/design.md](02-_number_position/design.md) | [../../../../../../src/spec_parser/structure/headings.py](../../../../../../src/spec_parser/structure/headings.py) |
| 03 `spec_parser.structure.headings._confirmed_position` | 함수 | 확정된 절에서만 추가로 사용할 번호의 반복 인쇄 위치를 확인한다. | [03-_confirmed_position/design.md](03-_confirmed_position/design.md) | [../../../../../../src/spec_parser/structure/headings.py](../../../../../../src/spec_parser/structure/headings.py) |
| 04 `spec_parser.structure.headings._title_chars` | 함수 | 원래 제목의 연속된 글자와 크기·높이를 대조하고 확정된 규격 계열 제목의 위첨자 하나를 구분한다. | [04-_title_chars/design.md](04-_title_chars/design.md) | [../../../../../../src/spec_parser/structure/headings.py](../../../../../../src/spec_parser/structure/headings.py) |

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../01-types/design.md](../../01-types/design.md) | 원문 줄·이미지·선·표 | 계약·선언 | 구현 착수 전 |

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| heading-import | 새 프로세스와 두 번째 import | 외부 자원 접근 없이 같은 함수를 제공 | import와 순환 의존, 실제 선언과 하위 문서 링크를 확인한다. |
| heading-call | 배치와 문서 구성에서 같은 제목의 번호 후보 확인 | 기본 확인은 동일하고 확정 절의 추가 위치는 문서 구성에서만 사용 | 양쪽 호출 시 원문 이미지와 인접 영역, 줄 배열을 대조한다. |
| heading-confirmed | 북마크와 제목을 확정하고 규격 종류를 지정한 조립 | 확인한 서식만 추가 후보로 반환한다. | 같은 입력의 배치 호출과 조립 호출 및 다른 규격을 대조한다. |
