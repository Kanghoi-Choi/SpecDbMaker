# spec_parser.review.preview.preview_file 설계

상위 [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.preview.preview_file`
- 구현 위치: [../../../../../../../src/spec_parser/review/preview.py](../../../../../../../src/spec_parser/review/preview.py)
- 동작: 직접 지정한 현재 저장 묶음과 수정 파일로 미리 본다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 실행 환경을 따른다. 호출할 때 필요한 값은 아래 매개변수로 받는다.

## 참조 계약

- [../design.md](../design.md) · 한 판의 수정 전후와 검수 영향 계산
- [../../../05-bundle_store/03-__init__/01-read_bundle/design.md](../../../05-bundle_store/03-__init__/01-read_bundle/design.md) · 현재 저장본·원본의 검증된 읽기
- [../../12-correction_io/design.md](../../12-correction_io/design.md) · 수정안 읽기·복원과 자료 재생성 요청 선택
- [../08-preview_corrections/design.md](../08-preview_corrections/design.md) · 한 판에 대한 수정안을 바이트에서 전체 검사하고 상태 변화를 예측한다.

## 사용 조건과 보장

- 사용 전 조건: 직접 지정한 현재 묶음과 한 판의 수정안을 준비한다. 경로로 조회할 때는 두 절대경로를 제공한다.
- 정상 완료 시 보장: 파일을 읽은 한 시점의 미리보기다. 반환 뒤 현재 버전은 달라질 수 있다.
- 실패 시 보장: 형식·변경·근거 불일치는 CorrectionError, 저장 묶음 읽기 실패는 StoreError, 상태 무결성 오류는 ReviewError로 전달한다. 일부 성공이나 저장은 없다.
- 호출자 책임: 현재 결과를 확정으로 간주하지 않는다. 재확인할 때 처음 본 입력 지문을 넘기고 최신 묶음에서 다시 계산한다.

## 호출 정의

```python
def preview_file(
    bundle_dir: Path,
    correction_path: Path,
    *,
    expected_sha256: str | None = None,
) -> CorrectionPreview:
```

암묵적으로 전달되는 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `bundle_dir` | `Path` | 위치 또는 이름 | 현재 저장 묶음의 절대경로 |
| `correction_path` | `Path` | 위치 또는 이름 | 읽을 수정 JSON의 절대경로 |

### 기본값이 있는 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약·기본값 |
| --- | --- | --- | --- |
| `expected_sha256` | `str \| None` | 이름 전용 | 기본값 None이면 입력 지문 대조를 생략한다. 지정하면 이전 결과와 같은 소문자 64자리여야 한다. |

## 반환값

`CorrectionPreview` · 파일을 읽은 한 시점의 미리보기다. 반환 뒤 현재 버전은 달라질 수 있다.

## 상태·외부 변화

파일과 저장 묶음의 핸들은 읽기 담당 함수가 닫는다. 취소는 호출 생략 또는 결과 폐기이며 실제 반영 동작이 없다.

## 외부 형식

현재 묶음과 수정 JSON을 지정한다. 읽기 시점 바이트만 입력 지문 계산과 복원에 사용한다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../05-bundle_store/03-__init__/01-read_bundle/design.md](../../../05-bundle_store/03-__init__/01-read_bundle/design.md) | 현재 저장본·원본의 검증된 읽기 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../12-correction_io/design.md](../../12-correction_io/design.md) | 수정안 읽기·복원과 자료 재생성 요청 선택 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../08-preview_corrections/design.md](../08-preview_corrections/design.md) | 한 판에 대한 수정안을 바이트에서 전체 검사하고 상태 변화를 예측한다. | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |

## 상세 동작

1. 두 인자가 Path이며 절대경로이고 NUL이 없는지 확인한다. 아니면 INVALID_CORRECTION의 PATH로 거절한다.
2. 현재 묶음을 한 번 읽고 수정 파일을 한 번 읽는다. 이전 지문을 지정하지 않았으면 None을 전달한다. 두 값을 preview_corrections에 넘긴 결과를 반환한다.
3. 임의의 저장 위치를 찾거나 다시 읽지 않는다. 서로 다른 요청 사이에 버전이 바뀌면 재계산이 필요하다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| preview_file-1 재확인 | 이전 파일 지문과 교체된 입력 | FILE_CHANGED로 거부 | 파일 읽기 횟수와 미게시를 확인한다. |
| preview_file-2 세대 | 같은 내용의 다른 현재 세대 | STALE_SNAPSHOT | 재확인 결과와 CURRENT를 대조한다. |
| preview_file-3 입력 | 상대경로 | 경로 오류, 조회 0회 | 하위 호출 대역을 확인한다. |
