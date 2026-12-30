# spec_parser.review.preview_evidence._page_chars 설계

상위 [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.preview_evidence._page_chars`
- 구현 위치: [../../../../../../../src/spec_parser/review/preview_evidence.py](../../../../../../../src/spec_parser/review/preview_evidence.py)
- 동작: 기준 PDF의 한 물리 쪽에서 문자와 좌표를 다시 읽는다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 실행 환경을 따른다. 호출할 때 필요한 값은 아래 매개변수로 받는다.

## 참조 계약

- [../design.md](../design.md) · 수정 전 원문 조각과 지적별 근거 대조
- [../../../03-pdf_source/01-read/04-page_transform/design.md](../../../03-pdf_source/01-read/04-page_transform/design.md) · 물리 쪽의 표시 좌표 변환
- [../../../03-pdf_source/01-read/02-read_source/design.md](../../../03-pdf_source/01-read/02-read_source/design.md) · 원문 문자 ID와 회전 판정
- [../16-_rotation/design.md](../16-_rotation/design.md) · 문자 행렬에서 직각 회전 여부를 계산한다.

## 사용 조건과 보장

- 사용 전 조건: 아래 매개변수에 지정한 값과 참조 계약을 따른다.
- 정상 완료 시 보장: 정규화한 표시 범위 안의 양의 면적 문자만 원래 추출 순번으로 색인한다.
- 실패 시 보장: 정규화나 문자 대조에 실패하면 호출자에게 오류를 전달한다. 원본은 변경하지 않는다.
- 호출자 책임: 검사에 실패한 중간 값을 결과에 포함하지 않는다.

## 호출 정의

```python
def _page_chars(original: pypdf.PageObject, page: PageData) -> dict[str, tuple[str, Box, int | None]]:
```

암묵적으로 전달되는 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `original` | `pypdf.PageObject` | 위치 또는 이름 | 기준 원문에서 읽은 물리 쪽 |
| `page` | `PageData` | 위치 또는 이름 | 같은 번호의 저장 쪽과 표시 크기 |

## 반환값

`dict[str, tuple[str, Box, int | None]]` · 정규화한 표시 범위 안의 양의 면적 문자만 원래 추출 순번으로 색인한다.

## 상태·외부 변화

쪽을 메모리에 복사해 검사하는 동안에만 PDF 리더와 writer를 사용한다. 파일을 만들지 않는다.

## 외부 형식

상위 문서의 문자 ID와 표시 좌표를 사용한다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../03-pdf_source/01-read/04-page_transform/design.md](../../../03-pdf_source/01-read/04-page_transform/design.md) | 물리 쪽의 표시 좌표 변환 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../../03-pdf_source/01-read/02-read_source/design.md](../../../03-pdf_source/01-read/02-read_source/design.md) | 원문 문자 ID와 회전 판정 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../16-_rotation/design.md](../16-_rotation/design.md) | 문자 행렬에서 직각 회전 여부를 계산한다. | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |

## 상세 동작

1. 쪽의 주석을 제외한 사본을 writer에 복사하고 표시 범위·크기·회전·배율에 공통 변환을 적용한다. 저장 크기가 다르면 실패한다.
2. 변환한 사본에서 media와 crop을 표시 범위로, 회전을 0, 단위를 1로 바꾸고 메모리 스트림에 쓴다.
3. pdfplumber의 첫 쪽 글자를 추출 순번대로 읽고 경계를 쪽 안으로 자른다. 면적이 없으면 번호를 당기지 않고 제외한다. 문자 ID에 쪽 번호와 원래 순번을 쓴다. 문자 행렬을 원문 추출과 같은 기준으로 해석해 각 글자의 방향을 보관한다.
4. 성공·실패 모두 PDF 도구·메모리 스트림·writer를 닫는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _page_chars-1 원문 대조 | 회전 또는 잘린 쪽 | 표시 범위와 원문 문자 좌표가 일치한다. | 원본 추출 결과와 대조하고 도구 종료를 확인한다. |
