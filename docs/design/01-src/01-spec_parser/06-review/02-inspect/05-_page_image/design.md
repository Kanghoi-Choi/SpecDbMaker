# spec_parser.review.inspect._page_image 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.review.inspect._page_image`이고 구현 위치는 [../../../../../../../src/spec_parser/review/inspect.py](../../../../../../../src/spec_parser/review/inspect.py)이다.
- 공통 페이지 렌더러의 결과가 요청과 일치할 때만 검수용 PNG의 Base64 표기를 준비한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/26-pagedata/design.md](../../../01-types/26-pagedata/design.md)에서 물리 쪽의 번호·크기 계약을 따른다.
- [../../../01-types/12-regionrequest/design.md](../../../01-types/12-regionrequest/design.md)에서 원문 위치와 PNG 출력 계약을 따른다.
- [../../../01-types/13-assetresult/design.md](../../../01-types/13-assetresult/design.md)에서 이미지와 오류 정보 계약을 따른다.
- [../../../03-pdf_source/03-__init__/02-render_regions/design.md](../../../03-pdf_source/03-__init__/02-render_regions/design.md)에서 공통 PDF 영역 렌더링 계약을 따른다.

## 사용 조건과 보장

- 사용 전 검수 실행이나 읽기 전용 예상 산출을 맡은 호출자가 현재 검수 입력을 준비한다.
- 비어 있지 않은 PNG 바이트를 ASCII Base64로 인코딩한 값 또는 렌더 실패 시 None이다.
- SourceError 또는 유효하지 않은 렌더 결과이면 None이다. 계약 밖의 예기치 않은 예외는 전파한다.
- 호출자가 빈 값과 실패 사유를 구분한다. 정책과 본문은 현재 호출에만 사용하고 자료·인증 정보가 포함된 상태로 기록하거나 외부에 내보내지 않는다.

## 호출 정의

```python
def _page_image(doc_id: str, page: PageData, source_bytes: bytes) -> str | None:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `doc_id` | `str` | 위치 또는 이름 | 앞에서 확인한 문서의 원본 해시 |
| `page` | `PageData` | 위치 또는 이름 | 실제 쪽 번호와 가시 영역 |
| `source_bytes` | `bytes` | 위치 또는 이름 | 해시가 맞는 원본 PDF 바이트 |

## 반환값

반환 타입은 `str | None`이다. 비어 있지 않은 PNG 바이트를 ASCII Base64로 인코딩한 값 또는 렌더 실패 시 None이다.

## 상태·외부 변화

원래 설정과 문서·검수 이력을 변경하지 않는다. 파일을 기록하거나 네트워크를 사용하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/26-pagedata/design.md](../../../01-types/26-pagedata/design.md) | 물리 쪽의 번호·크기 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/12-regionrequest/design.md](../../../01-types/12-regionrequest/design.md) | 원문 위치와 PNG 출력 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/13-assetresult/design.md](../../../01-types/13-assetresult/design.md) | 이미지와 오류 정보 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../03-pdf_source/03-__init__/02-render_regions/design.md](../../../03-pdf_source/03-__init__/02-render_regions/design.md) | 공통 PDF 영역 렌더링 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 양의 가로·세로 크기를 가진 한 쪽의 전체 영역과 문서 ID·쪽 번호를 정규화하여 영역 요청 ID를 생성한다.
2. 원본과 단일 PNG 요청을 전달한다. 결과가 하나이고 ID·형식이 같고 지적 없이 비어 있지 않은 bytes를 반환할 때만 인코딩한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 정상 | 한 쪽과 해당 ID의 PNG | 기존 전송과 같은 영역·형식·Base64 값 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 02 실패 | 비정상 크기, 렌더 오류, 비어 있거나 다른 ID·형식인 응답 | None이며 일부 그림이나 다른 쪽 결과를 쓰지 않는다. | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
