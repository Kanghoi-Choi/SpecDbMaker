# spec_parser.review.correction_io.decode_corrections 설계

상위 [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.review.correction_io.decode_corrections`
- 구현 위치: [../../../../../../../src/spec_parser/review/correction_io.py](../../../../../../../src/spec_parser/review/correction_io.py)
- 동작: 파일 전체를 엄격하게 복원한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 실행 환경을 따른다. 호출할 때 필요한 값은 아래 매개변수로 받는다.

## 참조 계약

- [../design.md](../design.md) · 수정안 JSON 복원과 재생성할 영역 선택
- [../../../01-types/42-correctionset/design.md](../../../01-types/42-correctionset/design.md) · 수정 파일과 중첩 값의 제약
- [../../../01-types/design.md](../../../01-types/design.md) · 변경·요소·영역·스냅숏과 오류의 선언
- [../02-_object/design.md](../02-_object/design.md) · 중복 키를 허용하지 않는 JSON 객체를 구성한다.
- [../04-_restore/design.md](../04-_restore/design.md) · 선언에 맞춘 한 값의 전체 하위 트리를 복원한다.

## 사용 조건과 보장

- 사용 전 조건: 수정 파일 하나의 원래 바이트를 준비한다.
- 정상 완료 시 보장: 누락·추가 필드가 없는 수정안 하나를 반환한다. 아직 현재 버전과 의미를 대조하지 않은 상태다.
- 실패 시 보장: 읽기·복원 실패는 공개 경계에서 `CorrectionError`의 `INVALID_CORRECTION`과 `path=corrections`, `reason=SCHEMA`로 전달한다. 파일·저장본은 그대로다.
- 호출자 책임: 문서 버전과 변경 의미를 검사한 뒤에만 재생성 요청을 선택한다.

## 호출 정의

```python
def decode_corrections(data: bytes) -> CorrectionSet:
```

암묵적으로 전달되는 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `data` | `bytes` | 위치 또는 이름 | 한 파일에서 한 번 읽었거나 작성자가 구성한 UTF-8 바이트 전체 |

## 반환값

`CorrectionSet` · 누락·추가 필드가 없는 수정안 하나를 반환한다. 아직 현재 버전과 의미를 대조하지 않은 상태다.

## 외부 형식

상위 문서의 UTF-8 수정 JSON 한 개를 사용한다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/42-correctionset/design.md](../../../01-types/42-correctionset/design.md) | 수정 파일과 중첩 값의 제약 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../../../01-types/design.md](../../../01-types/design.md) | 변경·요소·영역·스냅숏과 오류의 선언 | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../02-_object/design.md](../02-_object/design.md) | 중복 키를 허용하지 않는 JSON 객체를 구성한다. | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |
| [../04-_restore/design.md](../04-_restore/design.md) | 선언에 맞춘 한 값의 전체 하위 트리를 복원한다. | 계약과 선언 준비, 실제 연결에는 해당 구현 검증 통과 | 구현 착수 전, 연결 검증 전 |

## 상세 동작

1. 정확한 bytes만 허용한다. UTF-8로 해석하고 모든 객체에 중복 키 검사를 적용한다.
2. JSON 값을 비유한 수 금지·유니코드 직접 표기로 다시 인코딩해 깊은 메타데이터의 비유한 수와 단독 서로게이트까지 거절한다.
3. 빈 선언 캐시에서 CorrectionSet을 기준으로 재귀 복원한다. 구조·키·타입·유니코드·범위·재귀 오류는 공통 수정 오류로 변환한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| decode_corrections-1 정상 | 변경·처리가 모두 빈 요청 | 빈 튜플 두 개를 보존한다. | 복원 필드를 대조한다. |
| decode_corrections-2 오류 | 잘못된 UTF-8, 중복 키, 초과 지수, 잘못된 중첩 값 | 모두 INVALID_CORRECTION | 개별 바이트를 주입해 오류 세부 정보를 대조한다. |
