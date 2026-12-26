# spec_parser.pdf_source.render.render_assets 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.pdf_source.render.render_assets`
- 구현 위치: [../../../../../../../src/spec_parser/pdf_source/render.py](../../../../../../../src/spec_parser/pdf_source/render.py)
- 동작: 요청 순서의 영역 PDF·PNG를 메모리로 생성한다.
- 호출 형태: 일반 함수.
- 실행 형태: 동기 일반 호출; 제너레이터가 아니다.
- 분해 검토: 검사·계산의 우선순위와 부분 실패의 경계가 동일 결과를 정하므로 현재 단계 순서를 한 함수에 유지한다. 자료 정의와 외부 작업 프로세스는 별도 소유 대상으로 분리했다. 40줄 초과 가능성을 검토했으며 이 함수의 한 결과를 확정하는 지역 상태를 여러 보조 호출로 전달하지 않도록 유지한다.

## 범위·전제·실행 환경

- [../../../../../design.md](../../../../../design.md#범위전제실행-환경): Python 3.12 가상환경과 고정 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/12-regionrequest/design.md](../../../01-types/12-regionrequest/design.md): 영역 PDF·PNG 생성 요청
- [../../../01-types/13-assetresult/design.md](../../../01-types/13-assetresult/design.md): 영역 한 형식의 생성 결과
- [../../01-read/01-sourceerror/design.md](../../01-read/01-sourceerror/design.md): code·details로 전달하는 SourceError 예외
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md): 가시 페이지 위치의 네 좌표
- [../02-_pdf_window/design.md](../02-_pdf_window/design.md)의 영역 PDF 경계와 가로·세로 이동량 계산
- [../../01-read/04-page_transform/design.md](../../01-read/04-page_transform/design.md)의 원문 표시 크기 및 변환 계산
- [../03-_transform_content/design.md](../03-_transform_content/design.md)의 내용 스트림 변환
- [../../../01-types/design.md](../../../01-types/design.md): 공통 자료형·예외 선언 및 직렬화 계산 계약

## 사용 조건과 보장

- 사용 전 조건: 매개변수의 자료 계약과 지정 실행 환경을 준비한다. 위반 검사는 아래 순서로 수행한다.
- 정상 완료 시 보장: 요청 순서의 영역 PDF·PNG를 메모리로 생성한다. 반환은 아래 경로별 계약을 따른다.
- 실패 시 보장: 아래 상세 동작의 오류를 전달한다. 유효하다고 확정하지 않은 부분 결과를 정상 반환하지 않고 입력은 유지한다.
- 호출자 책임: 자료 계약에 맞는 입력과 필요한 외부 환경을 준비하고 반환값·지적·오류를 구분한다.

## 호출 정의

```python
def render_assets(source_bytes: bytes, regions: tuple[RegionRequest, ...]) -> tuple[AssetResult, ...]:
    ...
```

암묵적인 수신 객체는 없다. 모든 인자는 선언 순서의 위치 또는 이름으로 전달하며 기본값·가변 인자는 없다. None 허용 인자도 반드시 제공한다.

## 매개변수

### 필수 매개변수

- `source_bytes`
  - 타입: `bytes`.
  - 전달 방식: 위치 또는 이름. 선언 순서대로 제공하는 필수 인자다.
  - 의미·제약: 원본 PDF 바이트. 참조 자료형의 필드·관계 제약을 함께 적용한다.
- `regions`
  - 타입: `tuple[RegionRequest, ...]`.
  - 전달 방식: 위치 또는 이름. 선언 순서대로 제공하는 필수 인자다.
  - 의미·제약: 중복 ID 없는 요청; 빈 튜플 허용. 참조 자료형의 필드·관계 제약을 함께 적용한다.

## 반환값

- 정확한 타입: `tuple[AssetResult, ...]`.
- 요청 순서의 영역 PDF·PNG를 메모리로 생성한다. 반환은 아래 경로별 계약을 따른다.
- 아래 상세 동작의 오류를 전달한다. 유효하다고 확정하지 않은 부분 결과를 정상 반환하지 않고 입력은 유지한다.

## 상태·외부 변화

입력 바이트·요청은 불변이다. 파일에 저장하지 않으며 PDFium 전역 잠금은 이 소스 파일이 소유한다. 생성한 PDF·이미지·스트림은 정상·오류 모두 닫는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| `spec_parser.types.RegionRequest`: [../../../01-types/12-regionrequest/design.md](../../../01-types/12-regionrequest/design.md) | 영역 PDF·PNG 생성 요청 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.AssetResult`: [../../../01-types/13-assetresult/design.md](../../../01-types/13-assetresult/design.md) | 영역 한 형식의 생성 결과 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `SourceError`: [../../01-read/01-sourceerror/design.md](../../01-read/01-sourceerror/design.md) | code·details로 전달하는 SourceError 예외 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.Box`: [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | 가시 페이지 위치의 네 좌표 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| [../02-_pdf_window/design.md](../02-_pdf_window/design.md) | 경계와 가로·세로 이동량 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../02-_pdf_window/design.md](../02-_pdf_window/design.md) | 경계와 가로·세로 이동량 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../../01-read/04-page_transform/design.md](../../01-read/04-page_transform/design.md) | 가시 영역의 폭과 높이 및 내용 변환 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../../01-read/04-page_transform/design.md](../../01-read/04-page_transform/design.md) | 가시 영역의 폭과 높이 및 내용 변환 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../03-_transform_content/design.md](../03-_transform_content/design.md) | 원문 명령을 보존하는 변환 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../03-_transform_content/design.md](../03-_transform_content/design.md) | 원문 명령을 보존하는 변환 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| `types.py`: [../../../01-types/design.md](../../../01-types/design.md) | 공통 자료형·예외 선언 및 직렬화 계산 계약 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |

구현 착수를 위해 사용 대상 전체의 구현 완료를 기다리지 않는다. 계약·선언으로 독립 구현하고 실제 연결 검증 시 필요한 구현만 준비한다. 문서 번호는 착수·호출 순서가 아니다.

## 상세 동작

1. bytes·tuple·필드 타입을 검사한다. bool을 정수로 인정하지 않는다. regions=()이면 빈 튜플로 종료하고 PDF를 열지 않는다.
2. PdfReader(BytesIO(source_bytes),strict=False)를 연다. 빈 암호 해제 실패·페이지 목록 실패는 SOURCE_FORMAT이다.
3. 모든 요청을 순서대로 검증한다. 쪽 사본의 원래 MediaBox, CropBox, UserUnit과 유한한 90도 배수의 회전 각도를 [../../01-read/04-page_transform/design.md](../../01-read/04-page_transform/design.md)에 전달한다. 반환된 표시 폭 W와 높이 H를 영역 검사에 사용하고 내용 변환을 함께 보관한다.
4. bbox의 모든 값이 유한하고 0≤left<right≤W,0≤top<bottom≤H인지 검사한다. 타입·ID·형식·페이지·영역 위반은 INVALID_INPUT이며 어떤 항목도 생성하지 않는다. 페이지 형상을 읽지 못하면 해당 요청의 모든 형식에 ASSET_FAILED를 예약하고 다음 요청을 검증한다.
5. 요청별로 원문 페이지를 다시 사본으로 만든다. 3단계에서 구한 변환이 항등 변환이 아닐 때만 [../03-_transform_content/design.md](../03-_transform_content/design.md)에 쪽 사본과 변환 행렬을 전달해 내용에 한 번 적용한다. 항등 변환이면 원문 명령 스트림을 그대로 두어 좌표가 다시 반올림되지 않게 한다. MediaBox=CropBox=(0,0,W,H),Rotate=0,UserUnit=1을 적용해 메모리의 한 페이지 PDF를 만든다.
6. formats 순서로 처리한다. pdf는 [../02-_pdf_window/design.md](../02-_pdf_window/design.md)에 요청의 가시 영역과 정규화 쪽 높이를 전달한다. 가로·세로 중 하나라도 이동량이 있으면 해당 출력 Writer에 복제한 정규화 페이지에만 [../03-_transform_content/design.md](../03-_transform_content/design.md)로 내용의 평행 이동을 적용한다. 반환한 경계를 CropBox와 MediaBox에 똑같이 설정하고 PdfWriter.write(BytesIO)에 저장한다. 단정밀도에서 위치 차이가 사라지는 가는 선의 크기와 방향을 유지하고, 이 단계의 예외는 해당 pdf 형식의 실패로만 기록한다. 원래 벡터·이미지·문자 명령을 보존하며 래스터 이미지로 바꾸지 않는다. 정규화·영역 바이트는 원본 파일의 대체물이 아니다.
7. png는 프로세스 전역 threading.Lock 안에서 PdfDocument(정규화 바이트)→get_page(0)→render(scale=2.0,rotation=0)→bitmap.to_pil() 순서로 호출한다. 전체 미리보기에서 (floor(2left),floor(2top),ceil(2right),ceil(2bottom))를 잘라 RGB 이미지로 만든다. save(format="PNG",optimize=False,compress_level=9)로 BytesIO에 저장하고 메타데이터를 추가하지 않는다. 표준 반올림 오차로 경계를 벗어나는 픽셀은 이미지 크기로 제한한다.
8. 형식 하나의 실패는 해당 AssetResult.issue로 기록한다. targets=({id:asset_id},{page,bbox}),evidence={format,reason:예외 클래스 이름},message="영역 자료 생성에 실패했습니다."로 고정한다. 다른 형식·요청을 계속 처리하고 자동 재시도하지 않는다. 메모리 부족은 현재 형식 실패이며 자원을 닫은 뒤 다음 요청을 처리한다.
9. 요청·형식 순서의 결과 튜플을 반환한다. 파일 저장은 호출자가 수행한다.

### 공통 오류 처리·자원 정리

- 입력 원문과 요청은 불변이다. 메모리 PDF·bitmap·PIL·BytesIO만 생성하며 디스크·네트워크를 사용하지 않는다.
- PDFium 페이지→문서, bitmap·PIL·스트림을 finally에서 닫고 잠금을 해제한다. close 중 예외가 앞선 실패를 덮어쓰지 않도록 ASSET_FAILED의 evidence.cleanup에 예외 클래스명을 발생 순서의 배열로 보존한다. 앞선 실패가 있으면 reason을 유지하며, 앞선 실패가 없으면 첫 정리 오류의 예외 클래스명을 reason에도 사용한다. 정리 오류가 없으면 cleanup 키를 넣지 않는다.
- INVALID_INPUT·SOURCE_FORMAT은 SourceError. 유효 요청의 자료 생성 실패만 AssetResult로 반환한다. 한 요청의 모든 형식이 실패해도 그 결과 수를 보존한다.

### 페이지 변환 대상

검증용·출력용 페이지마다 새 Writer를 만들고 `/Annots`를 제거한 얕은 입력 사본을 `page=writer.add_page(사본)`으로 복제한다. MediaBox/CropBox 읽기·회전/배율/이동·박스/Rotate/UserUnit 설정은 전부 이 반환 page에 적용한다. 직렬화도 그 Writer에서 수행한다. 입력 사본과 원본 reader 페이지는 변환하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| render_assets-01 1단계 빈 요청 | 빈 요청 | (), PDFium 호출 0회 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| render_assets-02 7단계 PNG | 100×200 페이지의 bbox=(10,20,30,50), png | 40×60픽셀, 원문에서 같은 영역을 잘라 픽셀 비교 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| render_assets-03 6단계 영역 PDF | 같은 영역 pdf | 가시 크기 20×30포인트, 원문 벡터·이미지 유지, 렌더링 내용 일치 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| render_assets-identity | 0도, 단위 1, 원점 (0,0)인 쪽의 긴 소수 이미지 위치, 다른 원점·배율을 가진 쪽 | 첫 쪽의 내용 명령은 동일하고 뒤의 두 변환은 적용한다. | 원문에서 자른 PNG의 픽셀과 PDF 안 이미지의 위치를 비교하고 주석·원본·크기와 실패 시 자원 해제를 대조한다. |
| render_assets-quarter | 90·180·270도와 동치인 음수와 한 바퀴를 넘는 각도의 전체 쪽 요청 | 표시 범위와 같은 요청은 허용하되 한 단계라도 크면 거부한다. | 두 축의 크기, 한계값과 그 다음 수, 원점이 다른 두 상자의 교집합과 비대칭 그림의 회전 방향을 대조한다. |
| render_assets-digits | 긴 소수로 위치를 기록한 이미지의 회전, 원점 이동, 배율 변경, 가는 선 자료 | 정규화부터 영역 PDF까지 원문 명령이 유지된다. | 원문 명령 바이트, 이미지 픽셀과 외곽 및 형식별 오류와 정리 상태를 대조한다. |
| render_assets-thin | 양 끝이 같은 단정밀도 값이 되는 가로·세로 선 및 일반 영역 | 다시 연 PDF가 요청한 크기이고 원문 위치와 PNG는 그대로이다. | 실제 두 방향의 선과 회전·원점·단위 변형 사례에서 PDFium과 pypdf로 경계, 움직인 내용, PNG 바이트, 원본과 다음 요청을 대조한다. |
| render_assets-small | 단정밀도에서 양수로 표현하지 못하는 크기, 평행 이동 실패 | pdf 형식만 실패한다. | 형식의 순서를 바꾸고 뒤따르는 정상 요청과 자원 해제 및 실패 정보를 비교한다. |
| render_assets-04 8~9단계 부분 실패·순서 | A(pdf,png), B(png), A/png 실패 | 결과 순서 A/pdf,A/png,B/png, 가운데 data=null·ASSET_FAILED | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| render_assets-05 3~4단계 사전 검사 | page=0·음수 좌표·NaN·중복 asset_id | INVALID_INPUT, 생성 결과 없음 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |
| render_assets-06 7단계 전역 잠금 | 서로 다른 스레드의 두 호출 | PDFium 임계 구간 동시 진입 0, 각각 원래 요청 순서 유지 | 고정 입력·외부 응답·실패 주입으로 호출 순서·반환·오류·입력 불변과 자원 정리를 대조한다. |

좌표 정확도는 회전 0/90/180/270, 비영점 CropBox, UserUnit=2의 원문 렌더링을 함께 대조한다. PNG 바이트 해시는 설치된 같은 버전에서 비교하며 원문 식별자에 PNG 바이트를 사용하지 않는다.

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| rotation-owner-01 Writer 소유 객체 | 100×200 페이지에 0/90/180/270도 회전, CropBox 오프셋, UserUnit=2 | 회전된 반환 페이지의 크기·좌표와 저장 PDF 렌더링 일치; 원본 페이지 불변 | 고정 자료·실패 주입으로 값·순서·입력 불변을 대조한다. |
