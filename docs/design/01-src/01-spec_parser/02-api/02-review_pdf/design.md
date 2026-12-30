# spec_parser.api.review_pdf 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.api.review_pdf`
- 구현 위치: [../../../../../../src/spec_parser/api.py](../../../../../../src/spec_parser/api.py)
- 동작: review_pdf 공개 작업의 검사·하위 호출·저장·반환을 조정한다.
- 호출 형태: 일반 함수.
- 실행 형태: 동기 일반 호출; 제너레이터가 아니다.
- 분해 검토: 원문·구조·저장·검수 처리는 이미 하위 함수로 분리했다. 이 함수에는 작업의 호출 순서·오류 변환·게시 여부만 유지한다.

## 범위·전제·실행 환경

- [../../../../design.md](../../../../design.md#범위전제실행-환경): Python 3.12 가상환경과 고정 도구 버전을 적용한다.

## 참조 계약

- [../../01-types/32-reviewconfig/design.md](../../01-types/32-reviewconfig/design.md): 호출자가 지정한 AI 검수 설정
- [../../01-types/47-outcome/design.md](../../01-types/47-outcome/design.md): 공개 작업의 구조화된 반환값
- [../../05-bundle_store/03-__init__/01-read_bundle/design.md](../../05-bundle_store/03-__init__/01-read_bundle/design.md): load_bundle의 패키지 공개 호출 경계를 제공한다.
- [../../06-review/06-__init__/02-inspect/design.md](../../06-review/06-__init__/02-inspect/design.md): inspect_units의 패키지 공개 호출 경계를 제공한다.
- [../../06-review/06-__init__/01-state_of/design.md](../../06-review/06-__init__/01-state_of/design.md): evaluate의 패키지 공개 호출 경계를 제공한다.
- [../../05-bundle_store/03-__init__/02-commit_snapshot/design.md](../../05-bundle_store/03-__init__/02-commit_snapshot/design.md): publish_bundle의 패키지 공개 호출 경계를 제공한다.
- [../design.md](../design.md): 파싱·검수·수정·승인 공개 함수 연결
- [../../01-types/46-error/design.md](../../01-types/46-error/design.md): 공개 작업 실패 정보
- [../../01-types/design.md](../../01-types/design.md): 공통 자료형·예외 선언 및 직렬화 계산 계약

## 사용 조건과 보장

- 사용 전 조건: 지정 Python 가상환경·입력 경로·자료 계약을 준비한다. 검수는 모델·endpoint의 이미지 입력 호환성이 필요하다.
- 정상 완료 시 보장: Outcome이 나타내는 메모리·저장 완료 범위를 보장한다. ok를 최종 approved와 혼동하지 않는다.
- 실패 시 보장: 읽은 base가 있으면 반환할 수 있으나 최신 보장은 하지 않는다. 저장 결과 확인 불가이면 버전·상태·문서는 None이다.
- 호출자 책임: 사람의 수정·승인과 재검수는 각각 명시적으로 요청한다. 공개 오류와 partial의 남은 항목을 확인한다.

## 호출 정의

```python
def review_pdf(bundle_dir: Path, config: ReviewConfig) -> Outcome:
    ...
```

암묵적인 수신 객체는 없다. 모든 인자는 선언 순서의 위치 또는 이름으로 전달하며 기본값·가변 인자는 없다. None 허용 인자도 반드시 제공한다.

## 매개변수

### 필수 매개변수

- `bundle_dir`
  - 타입: `Path`.
  - 전달 방식: 위치 또는 이름. 선언 순서대로 제공하는 필수 인자다.
  - 의미·제약: 검증 가능한 저장 묶음의 절대경로. 참조 자료형의 필드·관계 제약을 함께 적용한다.
- `config`
  - 타입: `ReviewConfig`.
  - 전달 방식: 위치 또는 이름. 선언 순서대로 제공하는 필수 인자다.
  - 의미·제약: 이미지 API와 호출 한도. 참조 자료형의 필드·관계 제약을 함께 적용한다.

## 반환값

- 정확한 타입: `Outcome`.
- Outcome이 나타내는 메모리·저장 완료 범위를 보장한다. ok를 최종 approved와 혼동하지 않는다.
- 읽은 base가 있으면 반환할 수 있으나 최신 보장은 하지 않는다. 저장 결과 확인 불가이면 버전·상태·문서는 None이다.

## 상태·외부 변화

원본과 이전 게시 버전은 불변이다. 지역 후보·바이트만 보유하고 열린 자원은 소유한 하위 함수가 정리한다. 외부 저장·API 효과는 호출한 하위 계약에 따른다.

## 외부 형식

JSON·파일·요청·반환은 참조한 자료형과 담당 저장·검수 계약을 따른다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| `spec_parser.types.ReviewConfig`: [../../01-types/32-reviewconfig/design.md](../../01-types/32-reviewconfig/design.md) | 호출자가 지정한 AI 검수 설정 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.Outcome`: [../../01-types/47-outcome/design.md](../../01-types/47-outcome/design.md) | 공개 작업의 구조화된 반환값 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.bundle_store.read_bundle`: [../../05-bundle_store/03-__init__/01-read_bundle/design.md](../../05-bundle_store/03-__init__/01-read_bundle/design.md) | load_bundle의 패키지 공개 호출 경계를 제공한다. | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.bundle_store.read_bundle`: [../../05-bundle_store/03-__init__/01-read_bundle/design.md](../../05-bundle_store/03-__init__/01-read_bundle/design.md) | 실제 호출의 반환·오류·외부 변화 대조 | 해당 대상 구현 완료·검증 통과 | 실제 대상을 연결한 검증 전 |
| `spec_parser.review.inspect`: [../../06-review/06-__init__/02-inspect/design.md](../../06-review/06-__init__/02-inspect/design.md) | inspect_units의 패키지 공개 호출 경계를 제공한다. | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.review.inspect`: [../../06-review/06-__init__/02-inspect/design.md](../../06-review/06-__init__/02-inspect/design.md) | 실제 호출의 반환·오류·외부 변화 대조 | 해당 대상 구현 완료·검증 통과 | 실제 대상을 연결한 검증 전 |
| `spec_parser.review.state_of`: [../../06-review/06-__init__/01-state_of/design.md](../../06-review/06-__init__/01-state_of/design.md) | evaluate의 패키지 공개 호출 경계를 제공한다. | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.review.state_of`: [../../06-review/06-__init__/01-state_of/design.md](../../06-review/06-__init__/01-state_of/design.md) | 실제 호출의 반환·오류·외부 변화 대조 | 해당 대상 구현 완료·검증 통과 | 실제 대상을 연결한 검증 전 |
| `spec_parser.bundle_store.commit_snapshot`: [../../05-bundle_store/03-__init__/02-commit_snapshot/design.md](../../05-bundle_store/03-__init__/02-commit_snapshot/design.md) | publish_bundle의 패키지 공개 호출 경계를 제공한다. | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.bundle_store.commit_snapshot`: [../../05-bundle_store/03-__init__/02-commit_snapshot/design.md](../../05-bundle_store/03-__init__/02-commit_snapshot/design.md) | 실제 호출의 반환·오류·외부 변화 대조 | 해당 대상 구현 완료·검증 통과 | 실제 대상을 연결한 검증 전 |
| `api.py`: [../design.md](../design.md) | 파싱·검수·수정·승인 공개 함수 연결 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.Error`: [../../01-types/46-error/design.md](../../01-types/46-error/design.md) | 공개 작업 실패 정보 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `types.py`: [../../01-types/design.md](../../01-types/design.md) | 공통 자료형·예외 선언 및 직렬화 계산 계약 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| [../05-_error_outcome/design.md](../05-_error_outcome/design.md) | 하위 예외를 공개 실패 결과로 변환 | 계약과 선언 | 구현 착수 전 |
| [../05-_error_outcome/design.md](../05-_error_outcome/design.md) | 오류 단계·공개 코드·저장 불명 표시 대조 | 구현 완료·검증 통과 | 실제 연결 검증 전 |

구현 착수를 위해 사용 대상 전체의 구현 완료를 기다리지 않는다. 계약·선언으로 독립 구현하고 실제 연결 검증 시 필요한 구현만 준비한다. 문서 번호는 착수·호출 순서가 아니다.

## 상세 동작

### 진입·오류 변환

1. 인자 타입·절대경로와 해당 spec·approval 필드를 검사한다. 계약 위반은 stage=input·INVALID_INPUT의 Outcome으로 반환한다.
2. 아래 작업 순서를 실행하며 하위 호출 직전 stage를 설정한다. 실패 시 이 소스 파일의 공개 오류 변환 계약에 따라 Outcome을 만들고 추가 저장을 하지 않는다.

### 작업 순서

1. bundle_store.read_bundle(bundle_dir)로 base를 읽는다. config의 필수 값·인증 환경변수는 다음 검수 호출의 진입 시 원문 렌더링·전송보다 먼저 검사한다.
2. review.inspect(base.snapshot, base.source_bytes, config)를 호출해 delta를 얻는다.
3. 정책의 정규 JSON이 같고 재사용만 수행했으며 새 기록·지적·실패가 없으면 base를 그대로 반환한다. 정규 JSON에서 구별하는 정수·실수·논리형은 정책 해시와 동일하게 구분한다.
4. delta.policy를 review_policy에 설정하고 새 기록을 순서대로 추가한다. 지적은 ID로 합친다. 검수 정책 또는 유효 근거 해시가 바뀌면 approval=null로 만든다. 새 상태를 저장 전에 계산한다. 지침 3에서 자동 해소가 있더라도 원래 지적과 사람의 처리 기록은 보존하고 별도 승인 호출 없이 승인 상태를 만들지 않는다.
5. bundle_store.commit_snapshot(bundle_dir, base.snapshot_id, 새 snapshot, ())을 호출한다.
6. 새 기록에 실패 또는 미검수 단위가 남거나 새 상태가 needs_correction이면 partial, 아니면 ok로 반환한다.
7. max_calls를 소진하면 나머지 단위는 미검수 상태로 남긴다. 이를 성공 대조로 기록하지 않는다. unit_scope를 사용해도 범위 밖의 미검수를 포함해 판본 전체의 상태를 반환한다. 선택이 현재 자료·대상·정책과 맞지 않으면 검수 설정 오류로 처리하고 기록을 게시하지 않는다.

### 공통 오류 처리·자원 정리

- PDF·페이지·비트맵·파일·HTTP 연결은 소유한 하위 작업의 finally에서 닫는다. 부모는 열린 자원 대신 값과 바이트를 전달한다.
- 부모의 base·source·document·delta·candidate는 호출 지역 상태이며 다른 호출과 공유하지 않는다.
- 프로세스 강제 종료 후에는 마지막으로 완료된 CURRENT만 유효하다. CURRENT 교체 후의 실패는 다시 읽어 커밋 여부를 판정한다. 저장되지 않은 외부 API 응답의 성공 여부를 추정하지 않으며 사용자가 검수를 다시 요청한다.
- 시각·난수·파일 열거 순서를 식별자나 처리 순서의 숨은 입력으로 사용하지 않는다. 같은 입력·기존 저장 상태·외부 응답에서 같은 호출·저장·반환을 만들도록 하위 계약을 고정한다.

원본 읽기·해시 검사는 read_bundle의 store 단계에 포함한다. API에서 source.pdf를 따로 열지 않는다. 원본 누락은 STORE_IO, 해시 불일치는 STORE_INTEGRITY이며 기존 공개 변환으로 stage=store·STORE_FAILED가 된다. 이 실패 뒤 inspect·외부 API·commit은 호출하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| review_pdf-01 작업 순서 1~6 | 새 검수 기록·지적이 있는 delta | 기록 추가·정책 설정·승인 근거 갱신 후 commit_snapshot 1회 | 고정 하위 반환·실패를 주입하고 호출 순서·인자·게시 여부·최종 값을 대조한다. |
| review_pdf-02 작업 순서 3 | 같은 정책·재사용만·새 지적/실패 없음 | 기존 버전 반환·게시 0회 | 고정 하위 반환·실패를 주입하고 호출 순서·인자·게시 여부·최종 값을 대조한다. |
| review_pdf-03 작업 순서 4~7 | 첫 단위 실패·둘째 성공 또는 호출 상한 소진 | 실패·미검수 보존·partial; 문서 해시 불변 | 고정 하위 반환·실패를 주입하고 호출 순서·인자·게시 여부·최종 값을 대조한다. |
| review_pdf-04 진입·오류 변환 | 검수 설정·인증 실패 | REVIEW_CONFIG_ERROR; 외부 요청·게시 0회 | 고정 하위 반환·실패를 주입하고 호출 순서·인자·게시 여부·최종 값을 대조한다. |
| review_pdf-scope | 선택 범위만 처리한 뒤 이어서 실행 | 나머지는 미검수이며 같은 정책의 유효한 성공을 재사용한다. | 선택한 단위·전체 실행의 호출 순서와 최종 상태를 대조한다. |
| review_pdf-05 작업 순서 5 | 읽은 뒤 다른 호출이 현재 버전 게시 | STALE_SNAPSHOT; 새 CURRENT 유지 | 고정 하위 반환·실패를 주입하고 호출 순서·인자·게시 여부·최종 값을 대조한다. |
| review_pdf-06 작업 순서 3~5 | 매개변수의 1과 1.0 또는 true만 다르고 예전 정책의 성공을 모두 재사용 | 전송 0회, 정책 변경과 승인 해제는 한 세대로 게시 | 과거 성공·현행 정책·승인 값을 읽고 되돌리기 전후의 해시를 비교한다. |
| source-bytes-01 원본 전달 | read_bundle의 source_bytes가 B인 고정 base | 하위 작업에 정확히 B 전달; 원본 재읽기 없음; 읽기 실패 뒤 후속 호출 0회 | 고정 자료·실패 주입으로 값·순서·입력 불변을 대조한다. |
