# spec_parser.api._error_outcome 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.api._error_outcome`
- 구현 위치: [../../../../../../src/spec_parser/api.py](../../../../../../src/spec_parser/api.py)
- 동작: 호출 단계와 하위 예외에서 공개 실패 결과 하나를 만든다.
- 호출 형태: 모듈 내부 일반 함수
- 실행 형태: 동기 일반 호출

## 참조 계약

- [../design.md](../design.md#공개-오류-변환-계약)에서 공개 코드와 단계의 대응을 정한다.
- [../../01-types/46-error/design.md](../../01-types/46-error/design.md)와 [../../01-types/47-outcome/design.md](../../01-types/47-outcome/design.md)에서 오류와 결과 필드를 정한다.

## 사용 조건과 보장

- 사용 전 조건: 호출자는 하위 호출 전에 작업 단계와 유효한 묶음 경로를 기록한다.
- 정상 완료 시 보장: 추가 입출력 없이 실패를 나타내는 Outcome을 반환한다.
- 실패 시 보장: 입력 예외와 저장 폴더를 변경하지 않는다.
- 호출자 책임: 반환된 오류 코드를 사용한다. 이전 저장본이나 게시 성공을 추정하지 않는다.

## 호출 정의

```python
def _error_outcome(operation: str, stage: str, bundle_dir: str | None, exc: Exception) -> Outcome:
    ...
```

## 매개변수

### 필수 매개변수

- `operation`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름
  - 의미: 현재 작업
  - 제약: Outcome.operation 중 하나다.
- `stage`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름
  - 의미: 실패 지점
  - 제약: Error.stage 중 하나다.
- `bundle_dir`
  - 타입: `str | None`
  - 전달 방식: 위치 또는 이름
  - 의미: 묶음 절대경로
  - 제약: 경로를 확인하지 못했으면 None이다.
- `exc`
  - 타입: `Exception`
  - 전달 방식: 위치 또는 이름
  - 의미: 현재 단계에서 잡은 하위 예외
  - 제약: 알려진 하위 예외는 각 오류 계약에 맞는 code와 비밀값이 없는 details를 갖는다.

## 반환값

`Outcome`의 outcome은 error이며 snapshot_id·state·document는 모두 None이다. error에는 공개 코드·단계·고정 문구와 상세 정보가 있다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../01-types/design.md](../../01-types/design.md) | 공개 오류·반환과 구조·저장·검수·수정·승인 예외의 타입과 필드 | 사용하는 계약과 선언 | 해당 오류 변환 구현 전 |
| [../../03-pdf_source/01-read/01-sourceerror/design.md](../../03-pdf_source/01-read/01-sourceerror/design.md) | 원문·영역 오류 구분 | 계약과 선언 | 원문 오류 변환 구현 전 |

## 상세 동작

1. 공개 오류 변환 계약에 따라 예외 타입과 단계로 공개 코드를 정한다. 알려진 예외의 code·details를 오류 상세에 담고 저장 결과가 불명확하면 commit_state도 같은 값으로 전달한다.
2. 그 외 예외는 INTERNAL_ERROR와 빈 상세로 바꾼다. 예외 문자열, 요청 헤더와 원문은 넣지 않는다.
3. 전달받은 작업·경로·단계와 오류를 넣은 실패 결과를 만든다. 하위 호출을 반복하거나 저장 상태를 조회하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| ERROR-01 하위 연결 | 하위 예외 및 단계 조합 | 공개 계약의 코드·단계와 상세를 반환 | 공개 호출에 실패를 주입해 반환값을 대조한다. |
| ERROR-02 저장 불명 | commit_state가 unknown인 저장 예외 | 상세 표시와 버전·상태·문서 None | 추가 저장과 재시도가 없는지 관찰한다. |
| ERROR-03 예외 은닉 | 비밀값이 든 예상 밖의 예외 | INTERNAL_ERROR와 빈 상세 | 전체 반환값에서 예외 문자열 노출 여부를 확인한다. |
| ERROR-04 승인 차단 | NOT_READY·INTEGRITY·오래된 버전 | 미완료 목록 유지, 무결성은 STRUCTURE_FAILED, 버전 충돌은 STALE_SNAPSHOT | 하위 승인 예외별 공개 코드와 상세를 대조한다. |
