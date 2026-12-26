# base_figures.py 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 소스 파일
- 이름: `base_figures.py` (`spec_parser.structure.base_figures`)
- 구현 위치: [../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../src/spec_parser/structure/base_figures.py)
- 역할: NVMe Base 도해에 속하는 글자·선·표제의 관계를 확인한다.
- 직접 구현하는 범위: 표준 라이브러리와 원문 자료형 import 및 판독 함수 선언
- 하위가 담당하는 범위: 중복 인쇄한 상자와 화살표의 위치, 큐 상태·머리·꼬리 표기와 표제 대조, 네 큐와 라운드 로빈 중재 표시 확인, SGL 구간·메모리·설명 및 화살표 대조, 단일 관리 컨트롤러의 포트와 내부 글자 대조, 저장 계층의 겹선과 두 줄로 배열된 그룹 이름 대조, UTF-8 입력 처리 도해의 정렬된 설명과 네 번호·화살표 대조, 연속 쓰기 통신 순서 및 진행 구간과 배경·문장의 관계, 이동 전후의 두 서브시스템과 관리 호스트·컨트롤러의 이름 확인, SGL 읽기 그림의 배경 35개와 같은 위치의 테두리, 설명의 관계, 검색 서비스 이름 조회 그림의 왼쪽 순번과 가운데 두 열 및 오른쪽 설명을 대조하는 처리, 내보낸 하위 시스템의 두 방식과 구성 상자·연결·세로 표기 확인, 세 설정 사례에서 글자 상자와 타원 및 범례 확인, 큐 생성 순서도의 두 축·화살표 및 축 양쪽의 설명 확인, 배치 그림의 세 가로 막대에서 이어지는 열두 화살표와 격자의 관계 확인

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경과 가시 쪽의 포인트 좌표계를 적용한다.

## 참조 계약

- [../../01-types/design.md](../../01-types/design.md)의 원문 위치·문자·그림 선·원문 조각을 사용한다.

## 사용 조건과 보장

- 사용 전 조건: 해당 문서의 배치와 원래 그림 후보를 읽을 수 있어야 한다.
- 정상 완료 시 보장: 원문 좌표와 표제에 맞는 그림의 문자를 구하는 함수를 제공한다.
- 실패 시 보장: import 실패를 호출자에게 알린다. 입력 자료를 변경하지 않는다.
- 호출자 책임: 규격 종류·대상 절과 이웃 후보를 점검하고 원래 근거 및 종류 확인을 보존한다.

## 공개 인터페이스

| 공개 이름 | 종류·역할 | 정의 위치·계약 | 공개 방식 |
| --- | --- | --- | --- |
| `queue_definition` | 빈 큐와 가득 찬 큐의 인쇄 범위를 확인하는 함수 | [05-queue_definition/design.md](05-queue_definition/design.md) | 직접 정의하고 패키지에서 재공개하지 않는다. |
| `round_robin` | 네 제출 큐와 중재자의 이름·순환 표시를 확인하는 함수 | [09-round_robin/design.md](09-round_robin/design.md) | 직접 정의하고 패키지에서 재공개하지 않는다. |
| `sgl_read` | SGL 읽기 예시의 문자와 인쇄 범위를 확인하는 함수 | [14-sgl_read/design.md](14-sgl_read/design.md) | 직접 정의하고 패키지에서 재공개하지 않는다. |
| `admin_controller` | 관리 컨트롤러 한 개를 그린 도해의 포트와 내부 이름을 확인하는 함수 | [18-admin_controller/design.md](18-admin_controller/design.md) | 직접 정의하고 패키지에서 재공개하지 않는다. |
| `storage_hierarchy` | 여러 회수 그룹과 이름공간의 배치를 대조하는 함수 | [22-storage_hierarchy/design.md](22-storage_hierarchy/design.md) | 직접 정의하고 패키지에서 재공개하지 않는다. |
| `utf_processing` | UTF-8 입력 처리의 정렬된 문구와 인쇄 위치를 확인하는 함수 | [28-utf_processing/design.md](28-utf_processing/design.md) | 직접 정의하고 패키지에서 재공개하지 않는다. |
| `write_after_write` | 연속 쓰기의 통신 경로와 설명 배경을 확인하는 함수 | [33-write_after_write/design.md](33-write_after_write/design.md) | 직접 정의하고 패키지에서 재공개하지 않는다. |
| `migration_naming` | 컨트롤러 이동 그림의 역할과 이름 및 두 서브시스템 설명을 확인하는 함수 | [38-migration_naming/design.md](38-migration_naming/design.md) | 직접 정의하고 패키지에서 재공개하지 않는다. |
| `shadow_read` | SGL 읽기 예시의 배경 이미지와 상자·연결선·설명을 대조하는 함수 | [44-shadow_read/design.md](44-shadow_read/design.md) | 직접 정의하고 패키지에서 재공개하지 않는다. |
| `discovery_sequence` | 검색 서비스 이름 조회 순서도와 네 줄의 표 근거를 대조하는 함수 | [54-discovery_sequence/design.md](54-discovery_sequence/design.md) | 직접 정의하고 패키지에서 재공개하지 않는다. |
| `exported_subsystem` | 내보낸 하위 시스템의 두 컨트롤러 방식과 하단 이름공간 여섯 줄 대조 | [60-exported_subsystem/design.md](60-exported_subsystem/design.md) | 직접 정의하고 패키지에서 재공개하지 않는다. |
| `personality_example` | 단일·복수 설정과 제조 기본값의 범례를 포함한 설정 예시 판별 | [65-personality_example/design.md](65-personality_example/design.md) | 직접 정의하고 패키지에서 재공개하지 않는다. |
| `queue_creation` | 큐 생성 그림 양쪽의 표기와 완료 상자 및 화살표 판별 | [70-queue_creation/design.md](70-queue_creation/design.md) | 직접 정의하고 패키지에서 재공개하지 않는다. |
| `placement_model` | 배치 그림에서 핸들 연결선이 만든 격자와 원문 대조 | [77-placement_model/design.md](77-placement_model/design.md) | 직접 정의하고 패키지에서 재공개하지 않는다. |

## import·참조

| 가져오는 대상 | 원본·경로 | 가져오는 조건·시점 | 용도 |
| --- | --- | --- | --- |
| annotations | Python 표준 `__future__` | 항상·컴파일 시 | 타입 표기 평가 연기 |
| re | Python 표준 `re` | 항상·실행용 | 그림 번호 및 제목 비교 |
| Box, Char, Edge, Fragment | [../../01-types/design.md](../../01-types/design.md) | 항상·실행용 | 도해의 인쇄 범위와 글자 및 선의 위치, 원문 줄 근거 |

`from __future__ import annotations`, `import re`, `from spec_parser.types import Box, Char, Edge, Fragment` 순서로 가져온다.

## 초기화·진입점

모듈 함수만 정의한다. 단독 실행 시 별도 처리가 없고 반복 import에는 Python의 모듈 캐시를 사용한다.

## 하위 설계

| 번호·이름 | 종류 | 담당 범위 | 설계서 | 구현 위치 |
| --- | --- | --- | --- | --- |
| 01 `spec_parser.structure.base_figures._outlines` | 함수 | 원문과 대조할 직사각형의 네 변을 계산한다. | [01-_outlines/design.md](01-_outlines/design.md) | [../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../src/spec_parser/structure/base_figures.py) |
| 02 `spec_parser.structure.base_figures._same_ink` | 함수 | 원문 선의 방향·끝점·중복 수를 예상한 선과 대조한다. | [02-_same_ink/design.md](02-_same_ink/design.md) | [../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../src/spec_parser/structure/base_figures.py) |
| 03 `spec_parser.structure.base_figures._queue_ink` | 함수 | 빈 큐와 가득 찬 큐의 겹친 상자, 세 화살표와 인쇄 횟수를 대조한다. | [03-_queue_ink/design.md](03-_queue_ink/design.md) | [../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../src/spec_parser/structure/base_figures.py) |
| 04 `spec_parser.structure.base_figures._queue_print` | 함수 | 큐의 두 인쇄본에 동일한 글자가 놓이고 이름과 각 칸의 상태가 표제와 맞는지 확인한다. | [04-_queue_print/design.md](04-_queue_print/design.md) | [../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../src/spec_parser/structure/base_figures.py) |
| 05 `spec_parser.structure.base_figures.queue_definition` | 함수 | 두 가지 큐 정의의 표제와 상태·선이 일치할 때 그림 안의 원문 문자를 정렬해 제공한다. | [05-queue_definition/design.md](05-queue_definition/design.md) | [../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../src/spec_parser/structure/base_figures.py) |
| 06 `spec_parser.structure.base_figures._arbitration_rows` | 함수 | 라운드 로빈 그림에 나란히 놓인 큐 네 줄의 여덟 칸과 외곽을 대조한다. | [06-_arbitration_rows/design.md](06-_arbitration_rows/design.md) | [../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../src/spec_parser/structure/base_figures.py) |
| 07 `spec_parser.structure.base_figures._arbitration_arrows` | 함수 | 중재 표시 타원으로 이어지는 네 선과 화살촉 및 순환 화살표를 인쇄 위치로 대조한다. | [07-_arbitration_arrows/design.md](07-_arbitration_arrows/design.md) | [../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../src/spec_parser/structure/base_figures.py) |
| 08 `spec_parser.structure.base_figures._arbitration_labels` | 함수 | 왼쪽 네 큐의 이름과 오른쪽 타원의 RR이 같은 도해에 속하는지 확인한다. | [08-_arbitration_labels/design.md](08-_arbitration_labels/design.md) | [../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../src/spec_parser/structure/base_figures.py) |
| 09 `spec_parser.structure.base_figures.round_robin` | 함수 | 라운드 로빈 중재의 네 큐와 화살표, 왼쪽 이름을 모두 담는 문자 집합을 얻는다. | [09-round_robin/design.md](09-round_robin/design.md) | [../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../src/spec_parser/structure/base_figures.py) |
| 10 `spec_parser.structure.base_figures._sgl_frames` | 함수 | SGL 읽기 예시의 메모리와 세 구간에 겹쳐 인쇄한 35개 사각형의 경계를 얻는다. | [10-_sgl_frames/design.md](10-_sgl_frames/design.md) | [../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../src/spec_parser/structure/base_figures.py) |
| 11 `spec_parser.structure.base_figures._sgl_fields` | 함수 | 메모리와 세 SGL 구간에서 외곽별 이름, 내부 주소·길이와 빈 칸을 원문 순서로 확인한다. | [11-_sgl_fields/design.md](11-_sgl_fields/design.md) | [../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../src/spec_parser/structure/base_figures.py) |
| 12 `spec_parser.structure.base_figures._sgl_labels` | 함수 | SGL의 구간 설명 여섯 개와 논리 블록 위 네 이름을 원문 순서와 위치로 대조한다. | [12-_sgl_labels/design.md](12-_sgl_labels/design.md) | [../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../src/spec_parser/structure/base_figures.py) |
| 13 `spec_parser.structure.base_figures._sgl_arrows` | 함수 | 논리 블록과 SGL 구간 사이의 화살촉 열다섯 곳과 위쪽 사선을 확인한다. | [13-_sgl_arrows/design.md](13-_sgl_arrows/design.md) | [../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../src/spec_parser/structure/base_figures.py) |
| 14 `spec_parser.structure.base_figures.sgl_read` | 함수 | SGL 읽기 예시의 인쇄 표제와 모든 상자·주변 이름·연결선이 대응하면 원문 문자를 돌려준다. | [14-sgl_read/design.md](14-sgl_read/design.md) | [../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../src/spec_parser/structure/base_figures.py) |
| 15 `spec_parser.structure.base_figures._sgl_links` | 함수 | 화살촉 사이에 있는 39개 연결선의 위치와 꺾이는 경로를 원문 순서로 확인한다. | [15-_sgl_links/design.md](15-_sgl_links/design.md) | [../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../src/spec_parser/structure/base_figures.py) |
| 16 `spec_parser.structure.base_figures._admin_links` | 함수 | 관리 컨트롤러의 단일 연결선과 둥근 상자 세 개, 양방향 화살표를 확인한다. | [16-_admin_links/design.md](16-_admin_links/design.md) | [../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../src/spec_parser/structure/base_figures.py) |
| 17 `spec_parser.structure.base_figures._admin_names` | 함수 | 관리 컨트롤러와 서브시스템 및 위에 떨어진 포트의 글자 배치를 대조한다. | [17-_admin_names/design.md](17-_admin_names/design.md) | [../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../src/spec_parser/structure/base_figures.py) |
| 18 `spec_parser.structure.base_figures.admin_controller` | 함수 | 단일 관리 컨트롤러 표제와 연결선에 맞는 원문 글자를 포트부터 모은다. | [18-admin_controller/design.md](18-admin_controller/design.md) | [../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../src/spec_parser/structure/base_figures.py) |
| 19 `spec_parser.structure.base_figures._storage_boxes` | 함수 | 저장 계층 그림의 바깥 세 사각형·네 회수 그룹과 하나의 이름공간을 겹선으로 확인한다. | [19-_storage_boxes/design.md](19-_storage_boxes/design.md) | [../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../src/spec_parser/structure/base_figures.py) |
| 20 `spec_parser.structure.base_figures._printed_label` | 함수 | 텍스트 표로 잡힌 줄의 원문 위치와 번호·역할 및 내용을 그림의 실제 문자와 대조한다. | [20-_printed_label/design.md](20-_printed_label/design.md) | [../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../src/spec_parser/structure/base_figures.py) |
| 21 `spec_parser.structure.base_figures._storage_names` | 함수 | 계층과 이름공간의 표기를 확인하고 두 행으로 검출된 네 회수 그룹의 이름을 실제 위치와 연결한다. | [21-_storage_names/design.md](21-_storage_names/design.md) | [../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../src/spec_parser/structure/base_figures.py) |
| 22 `spec_parser.structure.base_figures.storage_hierarchy` | 함수 | 여러 회수 그룹을 나타내는 저장 계층의 겹선과 모든 이름이 맞으면 도해의 원문을 구한다. | [22-storage_hierarchy/design.md](22-storage_hierarchy/design.md) | [../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../src/spec_parser/structure/base_figures.py) |
| 23 `spec_parser.structure.base_figures._utf_scale` | 함수 | UTF-8 처리 예시 도해에서 두 번 인쇄한 외곽의 이동량과 내부 도형의 배율을 구한다. | [23-_utf_scale/design.md](23-_utf_scale/design.md) | [../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../src/spec_parser/structure/base_figures.py) |
| 24 `spec_parser.structure.base_figures._utf_mark` | 함수 | 화살표 사이의 벡터 표기에서 다섯 윤곽의 외곽 위치와 이웃한 획의 연결을 확인한다. | [24-_utf_mark/design.md](24-_utf_mark/design.md) | [../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../src/spec_parser/structure/base_figures.py) |
| 25 `spec_parser.structure.base_figures._utf_links` | 함수 | UTF-8 처리의 가름선과 화살표, 양쪽 번호 둘레의 원형 테두리 및 가운데 표기 테두리를 대조한다. | [25-_utf_links/design.md](25-_utf_links/design.md) | [../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../src/spec_parser/structure/base_figures.py) |
| 26 `spec_parser.structure.base_figures._utf_shapes` | 함수 | UTF-8 도해의 외곽과 내부 획을 한 배율로 맞추고 상자와 화살표 및 표기의 경로를 확인한다. | [26-_utf_shapes/design.md](26-_utf_shapes/design.md) | [../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../src/spec_parser/structure/base_figures.py) |
| 27 `spec_parser.structure.base_figures._utf_names` | 함수 | UTF-8 입력 처리의 양쪽 이름, 네 번호와 안내 문구를 두 텍스트 표의 원문 근거와 대조한다. | [27-_utf_names/design.md](27-_utf_names/design.md) | [../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../src/spec_parser/structure/base_figures.py) |
| 28 `spec_parser.structure.base_figures.utf_processing` | 함수 | UTF-8 입력 처리에서 표로 잡힌 두 설명과 내부 표기가 실제 인쇄한 그림에 속하면 글자를 돌려준다. | [28-utf_processing/design.md](28-utf_processing/design.md) | [../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../src/spec_parser/structure/base_figures.py) |
| 29 `spec_parser.structure.base_figures._write_images` | 함수 | 연속 쓰기 예시의 글자 배경 열일곱 개가 도해의 원문 순서와 배치에 맞는지 확인한다. | [29-_write_images/design.md](29-_write_images/design.md) | [../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../src/spec_parser/structure/base_figures.py) |
| 30 `spec_parser.structure.base_figures._write_paths` | 함수 | 연속 쓰기의 시간축, 통신 순서와 처리 시점을 나타내는 닫힌 경로 19개를 인쇄 순서로 확인한다. | [30-_write_paths/design.md](30-_write_paths/design.md) | [../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../src/spec_parser/structure/base_figures.py) |
| 31 `spec_parser.structure.base_figures._write_strokes` | 함수 | 연속 쓰기 그림에 인쇄한 시간축과 진행 구간의 사각형 및 연결선 전체를 대조한다. | [31-_write_strokes/design.md](31-_write_strokes/design.md) | [../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../src/spec_parser/structure/base_figures.py) |
| 32 `spec_parser.structure.base_figures._write_notes` | 함수 | 연속 쓰기 예시의 명령과 결과 및 설명 인쇄를 배경별로 대조하고 두 문장이 표로 읽힌 근거와 연결한다. | [32-_write_notes/design.md](32-_write_notes/design.md) | [../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../src/spec_parser/structure/base_figures.py) |
| 33 `spec_parser.structure.base_figures.write_after_write` | 함수 | 연속 쓰기 그림의 이름과 장치 사이의 명령 순서, 텍스트 표의 줄을 대조해 그림 문자를 구한다. | [33-write_after_write/design.md](33-write_after_write/design.md) | [../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../src/spec_parser/structure/base_figures.py) |
| 34 `spec_parser.structure.base_figures._migration_ring` | 함수 | 양쪽 컨트롤러 열을 각각 감싼 타원의 안팎 윤곽이 한 바퀴 이어지는지 확인한다. | [34-_migration_ring/design.md](34-_migration_ring/design.md) | [../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../src/spec_parser/structure/base_figures.py) |
| 35 `spec_parser.structure.base_figures._migration_boxes` | 함수 | 이동 전후에 인쇄된 서브시스템 두 개와 관리 호스트·장치·이름공간 상자 열다섯 개를 확인한다. | [35-_migration_boxes/design.md](35-_migration_boxes/design.md) | [../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../src/spec_parser/structure/base_figures.py) |
| 36 `spec_parser.structure.base_figures._migration_strokes` | 함수 | 컨트롤러 이동 그림의 인쇄 크기를 맞춘 뒤 두 열의 연결선·상자·타원과 이동 화살표를 대조한다. | [36-_migration_strokes/design.md](36-_migration_strokes/design.md) | [../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../src/spec_parser/structure/base_figures.py) |
| 37 `spec_parser.structure.base_figures._migration_names` | 함수 | 두 서브시스템의 원문 이름과 이동 전후의 역할 및 화살표 위 문구를 정해진 위치·서체와 대조한다. | [37-_migration_names/design.md](37-_migration_names/design.md) | [../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../src/spec_parser/structure/base_figures.py) |
| 38 `spec_parser.structure.base_figures.migration_naming` | 함수 | 컨트롤러 이동 예시에서 두 서브시스템 이름 및 설명과 그림의 원문 획을 확인해 소속 문자를 결정한다. | [38-migration_naming/design.md](38-migration_naming/design.md) | [../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../src/spec_parser/structure/base_figures.py) |
| 39 `spec_parser.structure.base_figures._shadow_frame` | 함수 | 그림자 이미지가 깔린 SGL 상자의 겹선과 테두리 및 모서리의 위치를 확인한다. | [39-_shadow_frame/design.md](39-_shadow_frame/design.md) | [../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../src/spec_parser/structure/base_figures.py) |
| 40 `spec_parser.structure.base_figures._sgl_shadows` | 함수 | 그림자가 붙은 SGL 읽기 그림에서 35개 상자의 인쇄 순서와 개별 위치·테두리·이미지를 확인한다. | [40-_sgl_shadows/design.md](40-_sgl_shadows/design.md) | [../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../src/spec_parser/structure/base_figures.py) |
| 41 `spec_parser.structure.base_figures._shadow_arrows` | 함수 | 그림자 배경의 SGL 연결선에서 화살촉 열다섯 개의 꼭짓점·방향·순서를 확인한다. | [41-_shadow_arrows/design.md](41-_shadow_arrows/design.md) | [../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../src/spec_parser/structure/base_figures.py) |
| 42 `spec_parser.structure.base_figures._shadow_links` | 함수 | 그림자 배경의 SGL 그림에서 화살대와 메모리·구간을 잇는 일곱 경로를 대조한다. | [42-_shadow_links/design.md](42-_shadow_links/design.md) | [../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../src/spec_parser/structure/base_figures.py) |
| 43 `spec_parser.structure.base_figures._shadow_notes` | 함수 | 그림자가 있는 SGL 그림의 48개 인쇄 줄과 양쪽 경계 밖의 표기를 확인한다. | [43-_shadow_notes/design.md](43-_shadow_notes/design.md) | [../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../src/spec_parser/structure/base_figures.py) |
| 44 `spec_parser.structure.base_figures.shadow_read` | 함수 | 그림자 35개가 겹친 SGL 읽기 예시에서 상자와 화살표, 필드 및 설명의 원문을 구한다. | [44-shadow_read/design.md](44-shadow_read/design.md) | [../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../src/spec_parser/structure/base_figures.py) |
| 45 `spec_parser.structure.base_figures._sequence_panel` | 함수 | 순서도에서 이름과 메시지를 감싼 사각형의 네 경계를 원문 순서대로 구한다. | [45-_sequence_panel/design.md](45-_sequence_panel/design.md) | [../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../src/spec_parser/structure/base_figures.py) |
| 46 `spec_parser.structure.base_figures._sequence_heads` | 함수 | 한 가로선에 표시한 화살촉과 시작점의 호를 위치와 방향에 맞게 구한다. | [46-_sequence_heads/design.md](46-_sequence_heads/design.md) | [../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../src/spec_parser/structure/base_figures.py) |
| 47 `spec_parser.structure.base_figures._sequence_lanes` | 함수 | 검색 서비스 순서도에 있는 두 세로축, 스무 메시지 위치 및 화살표와 이중 외곽의 원래 순서를 구한다. | [47-_sequence_lanes/design.md](47-_sequence_lanes/design.md) | [../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../src/spec_parser/structure/base_figures.py) |
| 48 `spec_parser.structure.base_figures._sequence_brace` | 함수 | 순서도의 설명 상자 또는 순번과 연결되는 중괄호 여섯 획을 원문 위치로 구한다. | [48-_sequence_brace/design.md](48-_sequence_brace/design.md) | [../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../src/spec_parser/structure/base_figures.py) |
| 49 `spec_parser.structure.base_figures._sequence_marks` | 함수 | 순서도 왼쪽 일곱 순번과 오른쪽 두 설명 상자의 위치 및 연결을 구한다. | [49-_sequence_marks/design.md](49-_sequence_marks/design.md) | [../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../src/spec_parser/structure/base_figures.py) |
| 50 `spec_parser.structure.base_figures._sequence_ink` | 함수 | 검색 서비스 순서도에 있는 357개 획의 종류와 좌표를 순서대로 확인한다. | [50-_sequence_ink/design.md](50-_sequence_ink/design.md) | [../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../src/spec_parser/structure/base_figures.py) |
| 51 `spec_parser.structure.base_figures._sequence_notes` | 함수 | 참여자와 순번, 오른쪽 설명의 표기 및 좌우 위치와 윗변을 원문 순서대로 정한다. | [51-_sequence_notes/design.md](51-_sequence_notes/design.md) | [../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../src/spec_parser/structure/base_figures.py) |
| 52 `spec_parser.structure.base_figures._sequence_messages` | 함수 | 검색 흐름도 메시지 스무 줄의 원래 인쇄 문자열을 판면별로 구한다. | [52-_sequence_messages/design.md](52-_sequence_messages/design.md) | [../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../src/spec_parser/structure/base_figures.py) |
| 53 `spec_parser.structure.base_figures._sequence_letters` | 함수 | 검색 순서도 두 열의 이름과 설명, 스무 메시지의 인쇄 위치와 표 근거를 대조한다. | [53-_sequence_letters/design.md](53-_sequence_letters/design.md) | [../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../src/spec_parser/structure/base_figures.py) |
| 54 `spec_parser.structure.base_figures.discovery_sequence` | 함수 | 검색 서비스 이름 조회 그림의 표제와 두 열, 순번 및 오른쪽 설명을 대조해 그림 문자를 얻는다. | [54-discovery_sequence/design.md](54-discovery_sequence/design.md) | [../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../src/spec_parser/structure/base_figures.py) |
| 55 `spec_parser.structure.base_figures._export_frames` | 함수 | 내보낸 하위 시스템의 메모리 방식과 메시지 방식별로 바깥 경계와 각 역할의 상자를 구분한다. | [55-_export_frames/design.md](55-_export_frames/design.md) | [../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../src/spec_parser/structure/base_figures.py) |
| 56 `spec_parser.structure.base_figures._export_paths` | 함수 | 호스트부터 원래 장치까지의 직선과 이름공간 쪽으로 꺾인 연결을 방식별로 구분한다. | [56-_export_paths/design.md](56-_export_paths/design.md) | [../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../src/spec_parser/structure/base_figures.py) |
| 57 `spec_parser.structure.base_figures._export_ink` | 함수 | 내보내기 그림의 겹친 상자와 연결선을 원문에서 누락과 추가 없이 대조한다. | [57-_export_ink/design.md](57-_export_ink/design.md) | [../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../src/spec_parser/structure/base_figures.py) |
| 58 `spec_parser.structure.base_figures._export_line` | 함수 | 내보내기 그림에서 한 줄의 방향과 글꼴, 크기 및 상자 안의 위치를 확인한다. | [58-_export_line/design.md](58-_export_line/design.md) | [../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../src/spec_parser/structure/base_figures.py) |
| 59 `spec_parser.structure.base_figures._export_names` | 함수 | 하위 시스템의 모든 표기 위치와 문자를 대조하고 표에서 온 여섯 줄을 세 이름공간에 연결한다. | [59-_export_names/design.md](59-_export_names/design.md) | [../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../src/spec_parser/structure/base_figures.py) |
| 60 `spec_parser.structure.base_figures.exported_subsystem` | 함수 | 내보낸 하위 시스템의 컨트롤러 방식과 이름공간, 세로 설정 이름과 선이 맞는 경우 그림 문자를 반환한다. | [60-exported_subsystem/design.md](60-exported_subsystem/design.md) | [../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../src/spec_parser/structure/base_figures.py) |
| 61 `spec_parser.structure.base_figures._setting_frames` | 함수 | 설정과 성격을 함께 보인 세 사례에서 원문 순서에 따라 글자 상자 위치를 구한다. | [61-_setting_frames/design.md](61-_setting_frames/design.md) | [../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../src/spec_parser/structure/base_figures.py) |
| 62 `spec_parser.structure.base_figures._setting_ink` | 함수 | 세 가지 설정 예시의 글자 상자와 안쪽 이미지들, 둥근 윤곽 다섯 개를 대조한다. | [62-_setting_ink/design.md](62-_setting_ink/design.md) | [../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../src/spec_parser/structure/base_figures.py) |
| 63 `spec_parser.structure.base_figures._setting_names` | 함수 | 인쇄한 Setting과 Personality 표시를 이미지와 한 줄씩 맞춘다. | [63-_setting_names/design.md](63-_setting_names/design.md) | [../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../src/spec_parser/structure/base_figures.py) |
| 64 `spec_parser.structure.base_figures._setting_legend` | 함수 | 설정 예시 아래의 두 줄을 세 그룹에 맞춰 읽고 배치 공백을 포함한 원문을 대조한다. | [64-_setting_legend/design.md](64-_setting_legend/design.md) | [../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../src/spec_parser/structure/base_figures.py) |
| 65 `spec_parser.structure.base_figures.personality_example` | 함수 | 세 설정 예시에서 표로 검출된 네 칸과 이미지·설명·범례가 모두 맞으면 한 그림의 원문을 반환한다. | [65-personality_example/design.md](65-personality_example/design.md) | [../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../src/spec_parser/structure/base_figures.py) |
| 66 `spec_parser.structure.base_figures._creation_axes` | 함수 | 큐 생성 그림의 두 세로축과 그림자, 선택적인 바깥 이중선의 실제 범위를 대조한다. | [66-_creation_axes/design.md](66-_creation_axes/design.md) | [../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../src/spec_parser/structure/base_figures.py) |
| 67 `spec_parser.structure.base_figures._creation_links` | 함수 | 큐 생성 그림의 양쪽 축과 빗선 및 완료 상자, 괄호의 배치를 확인한다. | [67-_creation_links/design.md](67-_creation_links/design.md) | [../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../src/spec_parser/structure/base_figures.py) |
| 68 `spec_parser.structure.base_figures._creation_messages` | 함수 | 큐 생성 그림의 여덟 빗선과 화살촉 및 그 위의 윤곽선 묶음을 대조한다. | [68-_creation_messages/design.md](68-_creation_messages/design.md) | [../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../src/spec_parser/structure/base_figures.py) |
| 69 `spec_parser.structure.base_figures._creation_labels` | 함수 | 큐 생성 그림의 왼쪽 두 줄과 오른쪽 조건, 두 축 이름 및 중앙 표기를 확인한다. | [69-_creation_labels/design.md](69-_creation_labels/design.md) | [../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../src/spec_parser/structure/base_figures.py) |
| 70 `spec_parser.structure.base_figures.queue_creation` | 함수 | 큐 생성 순서도의 양쪽 이름과 설명이 여덟 연결선과 함께 인쇄된 경우 전체 그림 문자를 반환한다. | [70-queue_creation/design.md](70-queue_creation/design.md) | [../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../src/spec_parser/structure/base_figures.py) |
| 71 `spec_parser.structure.base_figures._placement_frames` | 함수 | 쓰기 명령에서 내구성 그룹과 개별 회수 단위까지 같은 외곽이 반복되는 위치를 확인한다. | [71-_placement_frames/design.md](71-_placement_frames/design.md) | [../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../src/spec_parser/structure/base_figures.py) |
| 72 `spec_parser.structure.base_figures._placement_links` | 함수 | 명령과 이름공간, 세 핸들에서 회수 단위로 이어지는 연결선과 아래의 설명 괄호를 확인한다. | [72-_placement_links/design.md](72-_placement_links/design.md) | [../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../src/spec_parser/structure/base_figures.py) |
| 73 `spec_parser.structure.base_figures._placement_heads` | 함수 | 세 핸들과 회수 단위 사이, 명령과 이름공간 사이에서 각 화살촉의 세 변을 대조한다. | [73-_placement_heads/design.md](73-_placement_heads/design.md) | [../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../src/spec_parser/structure/base_figures.py) |
| 74 `spec_parser.structure.base_figures._placement_grid` | 함수 | 도형 안에서 검출한 열일곱 칸이 핸들 및 화살표의 교차점과 일치하는지 확인한다. | [74-_placement_grid/design.md](74-_placement_grid/design.md) | [../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../src/spec_parser/structure/base_figures.py) |
| 75 `spec_parser.structure.base_figures._placement_labels` | 함수 | 각 회수 단위와 그룹 이름, 쓰기 명령, 세 핸들의 표기와 상대 위치를 구한다. | [75-_placement_labels/design.md](75-_placement_labels/design.md) | [../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../src/spec_parser/structure/base_figures.py) |
| 76 `spec_parser.structure.base_figures._placement_names` | 함수 | 원문 663자의 위치와 글꼴, 69개 표기 및 아래쪽 네 줄의 독립 설명 배치를 대조한다. | [76-_placement_names/design.md](76-_placement_names/design.md) | [../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../src/spec_parser/structure/base_figures.py) |
| 77 `spec_parser.structure.base_figures.placement_model` | 함수 | 배치 그림에서 명령과 세 핸들, 네 회수 그룹 및 17개 격자 후보의 대응을 확인한다. | [77-placement_model/design.md](77-placement_model/design.md) | [../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../src/spec_parser/structure/base_figures.py) |

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../01-types/design.md](../../01-types/design.md) | 원문 문자·사각형·선·원문 조각 | 계약·선언 준비 | 구현 착수 전 |

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| base-figures-import | 단독 실행 및 반복 import | 같은 함수 제공과 외부 변화 없음 | 파일 경로와 공개 이름, 의존 방향과 순환을 대조한다. |
| base-figures-queue | 큐 상태가 서로 다른 두 표제와 겹친 사각형 | 상태·선·두 인쇄본이 맞을 때만 원문 문자 전체를 얻는다. | 두 원문과 서로 바꾼 표제, 한 획 및 한 글자가 부족한 경우를 대조한다. |
| base-figures-rr | 네 큐와 떨어진 이름 및 RR | 왼쪽 이름까지 모두 포함한 문자 | 원문 전체와 내부 화살표 또는 이름 하나가 달라진 경우를 비교한다. |
| base-figures-sgl | 메모리와 세 구간이 네 격자로도 읽힌 그림 | 위 화살표와 설명까지 같은 읽기 예시로 판독 | 연결선과 상자 한 변의 손실, 설명 위치와 제목 불일치 및 단독 그림을 대조한다. |
| base-figures-admin | 포트가 위로 떨어져 있는 관리 컨트롤러 그림 | 장치명과 포트를 모두 포함한 원문 | 서로 다른 글꼴 표기와 경계, 상자와 화살촉의 누락 및 낱글자 추가를 대조한다. |
| base-figures-hierarchy | 두 행으로 추정한 네 그룹의 이름과 여덟 겹선 상자 | 105자의 그림 원문 | 겹선 유무·문자 위치·텍스트 표 추정의 줄 근거와 표제를 대조한다. |
| base-figures-utf | 도해의 네 줄이 두 텍스트 표가 된 입력 | 양쪽 이름과 번호·화살표, 각 원문 설명을 그림으로 보존 | 외곽의 배율과 이동량, 안쪽 표기·윤곽 및 표로 잡힌 줄을 비교한다. |
| base-figures-write | 동일한 두 줄로 추정된 네 칸과 열일곱 이미지 | 시간축과 화살촉 및 모든 배경의 문자를 파악해 한 그림으로 확인 | 그림 밖의 공백과 후속 도해, 원문과 중첩된 설명, 경로 누락을 대조한다. |
| base-figures-migration | 두 서브시스템 이름이 네 칸처럼 잡힌 컨트롤러 이동 그림 | 곡선과 호스트 위의 설명도 같은 그림으로 판독 | 양쪽의 타원·화살표와 이름, 인쇄 크기 및 각 배경의 불일치를 확인한다. |
| base-figures-shadows | 메모리와 구간마다 이미지가 뒤에 깔린 SGL 읽기 도해 | 세 구간과 왼쪽 설명, 양끝 주소 대응 | 구간 수와 필드, 화살대와 전후 좌표, 모서리 인쇄와 원문 순서를 대조한다. |
| base-figures-discovery | 두 표시와 설명 끝 두 줄이 표처럼 정렬된 도해 | 두 인쇄본의 원문 철자, 순번과 상자 전체를 한 그림으로 유지 | 가로선·화살촉 방향과 설명 및 화면 끝 이중선의 배치를 바꿔 대조한다. |
| base-figures-exported | 세로 설정과 가로 이름공간이 함께 놓인 두 그림 | 장치·상자·연결·원문이 모두 맞을 때만 여섯 줄을 그림에 포함 | 메시지 방식 포트와 컨트롤러, 메모리 방식 컨트롤러와 직선 모양 및 세로 표시의 위치를 바꿔 확인한다. |
| base-figures-personality | 나란한 상자 두 곳이 별도 표로 잡힌 설정 예시 | 설정과 성격 표기와 세 사례의 범례를 한 그림으로 보존 | 실제 외곽, 상자와 이미지, 다섯 타원 및 범례와 표기 순서를 대조한다. |
| base-figures-creation | 양쪽 이름과 설명이 두 세로선 밖에 놓인 큐 생성 순서도 | 원래 표제에 맞는 두 축의 표기와 일곱 줄 확인 | 바깥 이중선과 기호 유무, 그림자 위치, 빗선과 윤곽 획, 글자 순서와 공백을 대조한다. |
| base-figures-placement | 화살표와 세 핸들 사이에 검출된 17칸 | 네 그룹에 들어가는 선·상자·문구가 맞을 때만 그림 문자 확인 | 격자와 화살촉의 위치, 그룹 및 단위의 글자와 생략 기호, 이름공간 설명의 간섭을 확인한다. |
