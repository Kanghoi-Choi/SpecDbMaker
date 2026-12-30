# spec_parser.review.correction_io.read_correction_bytes 설계

상위 [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.correction_io.read_correction_bytes`
- 구현 위치: [../../../../../../../src/spec_parser/review/correction_io.py](../../../../../../../src/spec_parser/review/correction_io.py)
- 동작: 지정한 수정 파일을 한 번 읽는다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 실행 환경을 따른다. 호출할 때 필요한 값은 아래 매개변수로 받는다.

## 참조 계약

- [../design.md](../design.md) · 수정안 JSON 복원과 재생성할 영역 선택
- [../../../01-types/42-correctionset/design.md](../../../01-types/42-correctionset/design.md) · 수정 파일과 중첩 값의 제약
- [../../../01-types/design.md](../../../01-types/design.md) · 변경·요소·영역·스냅숏과 오류의 선언

## 사용 조건과 보장

- 사용 전 조건: 읽을 수 있는 파일의 경로를 직접 지정한다.
- 정상 완료 시 보장: 지정한 파일의 전체 바이트를 그대로 반환한다.
- 실패 시 보장: 읽기·복원 실패는 공개 경계에서 `CorrectionError`의 `INVALID_CORRECTION`과 `path=corrections`, `reason=SCHEMA`로 전달한다. 파일·저장본은 그대로다.
- 호출자 책임: 문서 버전과 변경 의미를 검사한 뒤에만 재생성 요청을 선택한다.

## 호출 정의

```python
def read_correction_bytes(path: Path) -> bytes:
```

암묵적으로 전달되는 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `path` | `Path` | 위치 또는 이름 | 호출자가 선택하고 확인한 수정 파일 경로 |

## 반환값

`bytes` · 지정한 파일의 전체 바이트를 그대로 반환한다.

## 상태·외부 변화

표준 경로 읽기에서 임시로 연 핸들은 성공·예외 모두 호출 내부에서 닫는다.

## 외부 형식

문자열로 변환하기 전의 수정 JSON 바이트다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/42-correctionset/design.md](../../../01-types/42-correctionset/design.md) | 수정 파일과 중첩 값의 제약 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../../01-types/design.md](../../../01-types/design.md) | 변경·요소·영역·스냅숏과 오류의 선언 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |

## 상세 동작

1. `Path.read_bytes`를 한 번 호출하고 파일을 닫은 뒤 결과를 반환한다.
2. 경로·읽기 관련 `ValueError`, `OSError`, `OverflowError`는 공통 수정 오류로 변환한다. 재시도하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| read_correction_bytes-1 원본 | 공백이 섞인 UTF-8 | 원래 바이트와 같다. | 읽기 횟수와 바이트를 대조한다. |
| read_correction_bytes-2 오류 | 없는 파일 | SCHEMA 오류 | 파일 부재와 예외를 확인한다. |
