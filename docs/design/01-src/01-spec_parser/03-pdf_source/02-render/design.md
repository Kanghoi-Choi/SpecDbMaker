# render.py 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 소스 파일
- 이름: `render.py`
- 구현 위치: [../../../../../../src/spec_parser/pdf_source/render.py](../../../../../../src/spec_parser/pdf_source/render.py)
- 역할: render 소스의 선언·import·파일 상태
- 모듈: `spec_parser.pdf_source.render`.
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
| `render_assets` | 요청 순서의 영역 PDF·PNG를 메모리로 생성한다. | [01-render_assets/design.md](01-render_assets/design.md) | 직접 정의 |

## import·참조

| 가져오는 대상 | 원본·경로 | 가져오는 조건·시점 | 용도 |
| --- | --- | --- | --- |
| io.BytesIO; decimal.Decimal; math; copy; threading | Python 표준 라이브러리 | 항상·실행용 | 메모리·좌표·PDFium 잠금 |
| pypdf; pypdfium2; PIL.Image | 고정 PDF·Pillow 버전 | 항상·실행용 | 영역 생성 |
| json; hashlib | Python 표준 라이브러리 | 항상·실행용 | 해당 함수의 정규 JSON·해시 계산 |
| SourceError, page_transform | `spec_parser.pdf_source.read`: [../01-read/design.md](../01-read/design.md) | 항상·실행용 | 계약·선언 또는 실제 하위 호출 |
| RegionRequest, AssetResult, Box | `spec_parser.types`: [../../01-types/design.md](../../01-types/design.md) | 항상·실행용 | 계약·선언 또는 실제 하위 호출 |

표의 프로젝트 선언은 원본 모듈에서 같은 이름으로 가져온다. 별칭·TYPE_CHECKING 전용·함수 내부 지연 import로 순환을 숨기지 않는다. 타입 표기는 `from __future__ import annotations`로 지연 평가하되 의존 검사에는 포함한다.

## 상수·파일 수준 상태

- `_pdfium_lock: threading.Lock`: 모듈을 처음 불러올 때 threading.Lock() 하나를 만들며 비잠금으로 시작한다. 같은 프로세스의 모든 render_assets 호출이 공유한다. 획득·해제는 함수의 PDFium 구간에서 수행하며 예외에도 해제한다. 호출별 재생성·외부 공개·임의 교체를 허용하지 않는다. 수명은 모듈 수명이다.

## 하위 설계

| 번호·이름 | 종류 | 담당 범위 | 설계서 | 구현 위치 |
| --- | --- | --- | --- | --- |
| 01 `spec_parser.pdf_source.render.render_assets` | 함수 | 요청 순서의 영역 PDF·PNG를 메모리로 생성한다. | [01-render_assets/design.md](01-render_assets/design.md) | [../../../../../../src/spec_parser/pdf_source/render.py](../../../../../../src/spec_parser/pdf_source/render.py) |
| 02 `spec_parser.pdf_source.render._pdf_window` | 함수 | 영역 PDF의 표시 범위를 계산하고 경계가 단정밀도에서 겹칠 수 있으면 좌표를 평행 이동한다. | [02-_pdf_window/design.md](02-_pdf_window/design.md) | [../../../../../../src/spec_parser/pdf_source/render.py](../../../../../../src/spec_parser/pdf_source/render.py) |
| 03 `spec_parser.pdf_source.render._transform_content` | 함수 | 변환 행렬을 원문 내용 앞에 놓고 끝에서 그래픽 상태를 복원해 명령 안 숫자의 정밀도를 유지한다. | [03-_transform_content/design.md](03-_transform_content/design.md) | [../../../../../../src/spec_parser/pdf_source/render.py](../../../../../../src/spec_parser/pdf_source/render.py) |

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| `spec_parser.types.RegionRequest`: [../../01-types/12-regionrequest/design.md](../../01-types/12-regionrequest/design.md) | 영역 PDF·PNG 생성 요청 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.AssetResult`: [../../01-types/13-assetresult/design.md](../../01-types/13-assetresult/design.md) | 영역 한 형식의 생성 결과 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `SourceError`: [../01-read/01-sourceerror/design.md](../01-read/01-sourceerror/design.md) | code·details로 전달하는 SourceError 예외 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| [../01-read/04-page_transform/design.md](../01-read/04-page_transform/design.md) | 공통 좌표 변환 | 계약 확정·선언 준비 | 구현 착수 전 |
| `spec_parser.types.Box`: [../../01-types/02-box/design.md](../../01-types/02-box/design.md) | 가시 페이지 위치의 네 좌표 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `types.py`: [../../01-types/design.md](../../01-types/design.md) | 공통 자료형·예외 선언 및 직렬화 계산 계약 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |

구현 착수를 위해 사용 대상 전체의 구현 완료를 기다리지 않는다. 계약·선언으로 독립 구현하고 실제 연결 검증 시 필요한 구현만 준비한다. 문서 번호는 착수·호출 순서가 아니다.

## 상세 동작

1. 선언에 필요한 모듈을 불러온다.
2. _pdfium_lock을 비잠금 상태로 한 번 생성한다.
3. 함수 선언을 준비하고 import를 완료한다. 렌더링은 함수가 호출된 때만 수행한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| FILE-01 공개·소유 | 파일 선언과 하위 설계 | 직접 선언은 직속 하위 한 곳에 대응 | AST 선언·경로·문서 목록을 대조한다. |
| FILE-02 import·부작용 | 새 프로세스에서 import | 선언 준비; PDF·결과 저장·외부 API 호출 0회 | 자원 접근 관찰과 실제 소스 import 그래프 검사 |
| FILE-03 완료 조건 | 직속 하위 결과와 파일 연결 | 모든 하위와 파일 자체 구성·연결 검증 충족 | 실적은 설계서 밖에서 확인하며 하위 내부 검증을 중복 작성하지 않는다. |
