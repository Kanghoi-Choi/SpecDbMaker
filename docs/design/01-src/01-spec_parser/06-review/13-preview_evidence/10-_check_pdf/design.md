# spec_parser.review.preview_evidence._check_pdf 설계

상위 [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.preview_evidence._check_pdf`
- 구현 위치: [../../../../../../../src/spec_parser/review/preview_evidence.py](../../../../../../../src/spec_parser/review/preview_evidence.py)
- 동작: 수정 근거가 있는 쪽을 한 번씩 읽어 대조한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 실행 환경을 따른다. 호출할 때 필요한 값은 아래 매개변수로 받는다.

## 참조 계약

- [../design.md](../design.md) · 수정 전 원문 조각과 지적별 근거 대조
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) · 원문 쪽·위치·문자 ID·전사·역할·회전
- [../../../01-types/45-storedsnapshot/design.md](../../../01-types/45-storedsnapshot/design.md) · 동일 버전의 저장 내용과 원본 바이트
- [../../../03-pdf_source/01-read/04-page_transform/design.md](../../../03-pdf_source/01-read/04-page_transform/design.md) · 물리 쪽의 표시 좌표 변환
- [../08-_page_chars/design.md](../08-_page_chars/design.md) · 기준 PDF의 한 물리 쪽에서 문자와 좌표를 다시 읽는다.
- [../09-_check_fragment/design.md](../09-_check_fragment/design.md) · 선택한 조각의 문자와 빈칸 영역을 실제 원문과 대조한다.

## 사용 조건과 보장

- 사용 전 조건: 아래 매개변수에 지정한 값과 참조 계약을 따른다.
- 정상 완료 시 보장: 필요한 모든 조각을 검사하고 대조한 쪽의 글자 색인을 반환한다. 처리 근거가 없으면 빈 사전이다.
- 실패 시 보장: 확인할 수 없는 근거는 `CorrectionError`의 `INVALID_CORRECTION`과 해당 위치·사유로 거부한다. 검사 중 일부만 채택하지 않는다.
- 호출자 책임: 검사에 실패한 중간 값을 결과에 포함하지 않는다.

## 호출 정의

```python
def _check_pdf(
    base: StoredSnapshot,
    selected: set[Fragment],
    empty: set[Fragment],
) -> dict[str, tuple[str, Box, int | None]]:
```

암묵적으로 전달되는 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `base` | `StoredSnapshot` | 위치 또는 이름 | 현재 버전의 스냅숏과 검증된 PDF |
| `selected` | `set[Fragment]` | 위치 또는 이름 | 사용자가 지정한 모든 처리 근거 |
| `empty` | `set[Fragment]` | 위치 또는 이름 | 새로 빈칸이 되는 셀의 기존 조각 |

## 반환값

`dict[str, tuple[str, Box, int | None]]` · 필요한 모든 조각을 검사하고 대조한 쪽의 글자 색인을 반환한다. 처리 근거가 없으면 빈 사전이다.

## 상태·외부 변화

현재 저장본의 바이트만 읽고 리더와 원본 스트림을 호출 안에서 닫는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | 원문 쪽·위치·문자 ID·전사·역할·회전 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../../01-types/45-storedsnapshot/design.md](../../../01-types/45-storedsnapshot/design.md) | 동일 버전의 저장 내용과 원본 바이트 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../../03-pdf_source/01-read/04-page_transform/design.md](../../../03-pdf_source/01-read/04-page_transform/design.md) | 물리 쪽의 표시 좌표 변환 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../08-_page_chars/design.md](../08-_page_chars/design.md) | 기준 PDF의 한 물리 쪽에서 문자와 좌표를 다시 읽는다. | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../09-_check_fragment/design.md](../09-_check_fragment/design.md) | 선택한 조각의 문자와 빈칸 영역을 실제 원문과 대조한다. | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |

## 상세 동작

1. 두 조각 집합이 모두 비면 빈 사전을 반환한다. 원본 바이트의 SHA-256과 문서 ID가 일치해야 한다.
2. 조각을 물리 쪽에 따라 모으고 메모리의 읽기 전용 원본으로 PDF 리더를 만든다. 필요한 쪽만 번호순으로 문자 색인을 만들고 각 조각을 검사한다. 같은 쪽에서는 사각형·문자 ID·전사·역할·회전 순서로 대조한다. 회전 미지정은 -1로 정렬한다. 쪽 번호가 포함된 문자 ID를 키로 문자 색인을 합쳐 실제 전사 범위 비교에 전달한다.
3. 리더와 스트림을 닫고 해석 실패와 불일치는 `SOURCE_EVIDENCE` 사유의 수정 오류로 전달한다. PDF 내부 예외에 포함된 내용을 화면에 내보내지 않는다. 위치를 확인할 수 있으면 `page`와 `bbox`를 오류 세부 값에 넣는다. 원문·개인 경로 대신 첫 실패 위치만 표시한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _check_pdf-1 격리 | 다른 PDF의 바이트, 같은 글자를 다른 쪽에 둔 문서 | 모두 거부 | ID와 대상 쪽별로 조각의 일치를 확인한다. |
| _check_pdf-2 자원 | 한 쪽 근거 두 개 | 한 쪽 한 번만 추출 | 문자 추출 횟수와 열린 자원을 대조한다. |
| _check_pdf-3 다중 오류 | 두 쪽에 대조되지 않는 조각이 있음 | 원문 전사와 파일 경로 없이 앞쪽 실패 위치를 반환한다. | 선택 순서를 바꿔 세부 위치를 대조한다. |
