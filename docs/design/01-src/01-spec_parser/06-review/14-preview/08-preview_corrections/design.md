# spec_parser.review.preview.preview_corrections 설계

상위 [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.preview.preview_corrections`
- 구현 위치: [../../../../../../../src/spec_parser/review/preview.py](../../../../../../../src/spec_parser/review/preview.py)
- 동작: 한 판에 대한 수정안을 바이트에서 전체 검사하고 상태 변화를 예측한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 실행 환경을 따른다. 호출할 때 필요한 값은 아래 매개변수로 받는다.

## 참조 계약

- [../design.md](../design.md) · 한 판의 수정 전후와 검수 영향 계산
- [../10-_preview_candidate/design.md](../10-_preview_candidate/design.md) · 미리보기와 확인 후 반영이 공유하는 후보 및 영향
- [../03-correctionpreview/design.md](../03-correctionpreview/design.md) · 공개하는 예상 결과

## 사용 조건과 보장

- 사용 전 조건: 직접 지정한 현재 묶음과 한 판의 수정안을 준비한다. 경로로 조회할 때는 두 절대경로를 제공한다.
- 정상 완료 시 보장: 기준 버전과 입력 지문, 실제 변경·재생성 대상과 지적·검수·승인의 예상 영향이다.
- 실패 시 보장: 형식·변경·근거 불일치는 CorrectionError, 저장 묶음 읽기 실패는 StoreError, 상태 무결성 오류는 ReviewError로 전달한다. 일부 성공이나 저장은 없다.
- 호출자 책임: 현재 결과를 확정으로 간주하지 않는다. 재확인할 때 처음 본 입력 지문을 넘기고 최신 묶음에서 다시 계산한다.

## 호출 정의

```python
def preview_corrections(
    base: StoredSnapshot,
    data: bytes,
    *,
    expected_sha256: str | None = None,
) -> CorrectionPreview:
```

암묵적으로 전달되는 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `base` | `StoredSnapshot` | 위치 또는 이름 | read_bundle로 확인한 현재 저장본과 원문 |
| `data` | `bytes` | 위치 또는 이름 | 수정 파일의 원래 UTF-8 바이트 또는 사람이 작성한 같은 형식의 전체 바이트 |

### 기본값이 있는 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약·기본값 |
| --- | --- | --- | --- |
| `expected_sha256` | `str \| None` | 이름 전용 | 기본값 None이면 입력 지문 대조를 생략한다. 지정하면 이전 결과와 같은 소문자 64자리여야 한다. |

## 반환값

`CorrectionPreview` · 기준 버전과 입력 지문, 실제 변경·재생성 대상과 지적·검수·승인의 예상 영향이다.

## 상태·외부 변화

호출이 소유한 메모리만 사용한다. 실제 PDF·PNG 생성, 검수, 저장, 승인과 잠금은 수행하지 않는다.

## 외부 형식

상위 문서의 원본 수정 파일 바이트·지문을 사용한다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../10-_preview_candidate/design.md](../10-_preview_candidate/design.md) | 같은 바이트와 지문으로 계산한 예상 결과·후보 | 선언과 계약 준비, 연결 시 구현과 검증 완료 | 구현 착수 전·연결 검증 전 |

## 상세 동작

1. 전달받은 기준과 수정 바이트 및 선택적인 기대 지문을 `_preview_candidate`에 전달한다. 오류는 변환하지 않고 전파한다.
2. 결과 쌍에서 미리보기만 반환한다. 후보는 외부로 내보내지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| preview_corrections-1 승인 | 유효한 승인·검수와 관련 단위가 있는 변경 | 승인 해제·미검수·재개 지적만 정확히 보고한다. | 독립 상태 계산과 대조한다. |
| preview_corrections-2 지문 | 같은 JSON의 공백만 변경하고 이전 지문 지정 | FILE_CHANGED | 후보 호출 전 실패를 확인한다. |
| preview_corrections-3 무변경 | 빈 요청과 기존 버전 | 게시 예정이 없고 이전·이후가 같다. | 세대·상태와 저장 횟수를 확인한다. |
| preview_corrections-4 표현 차이 | 내용 지문은 다른데 동등 비교로 게시되지 않는 300.0과 300 | UNPUBLISHED_DIFFERENCE, 저장 없음 | 승인 없는 합성본과 승인 해제가 발생하는 기준을 나눠 비교한다. |
