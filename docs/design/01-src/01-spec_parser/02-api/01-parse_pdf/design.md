# spec_parser.api.parse_pdf 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.api.parse_pdf`
- 구현 위치: [../../../../../../src/spec_parser/api.py](../../../../../../src/spec_parser/api.py)
- 동작: parse_pdf 공개 작업의 검사·하위 호출·저장·반환을 조정한다.
- 호출 형태: 일반 함수.
- 실행 형태: 동기 일반 호출; 제너레이터가 아니다.
- 분해 검토: 원문·구조·저장·검수 처리는 이미 하위 함수로 분리했다. 이 함수에는 작업의 호출 순서·오류 변환·게시 여부만 유지한다.

## 범위·전제·실행 환경

- [../../../../design.md](../../../../design.md#범위전제실행-환경): Python 3.12 가상환경과 고정 도구 버전을 적용한다.

## 참조 계약

- [../../01-types/14-documentspec/design.md](../../01-types/14-documentspec/design.md): 호출자가 선언한 규격 정보
- [../../01-types/44-snapshot/design.md](../../01-types/44-snapshot/design.md): 한 버전의 문서와 검수 근거
- [../../01-types/47-outcome/design.md](../../01-types/47-outcome/design.md): 공개 작업의 구조화된 반환값
- [../../03-pdf_source/03-__init__/01-read_pdf/design.md](../../03-pdf_source/03-__init__/01-read_pdf/design.md): read_source의 패키지 공개 호출 경계를 제공한다.
- [../../04-structure/04-__init__/02-parse_document/design.md](../../04-structure/04-__init__/02-parse_document/design.md): 배치·구성·무결성 검사를 연결해 유효 문서를 반환한다.
- [../../03-pdf_source/03-__init__/02-render_regions/design.md](../../03-pdf_source/03-__init__/02-render_regions/design.md): render_assets의 패키지 공개 호출 경계를 제공한다.
- [../../06-review/06-__init__/01-state_of/design.md](../../06-review/06-__init__/01-state_of/design.md): evaluate의 패키지 공개 호출 경계를 제공한다.
- [../../05-bundle_store/03-__init__/03-create_bundle/design.md](../../05-bundle_store/03-__init__/03-create_bundle/design.md): 원본 일치 여부를 확인하고 첫 저장을 연결한다.
- [../design.md](../design.md): 파싱·검수·수정·승인 공개 함수 연결
- [../../01-types/46-error/design.md](../../01-types/46-error/design.md): 공개 작업 실패 정보
- [../../01-types/design.md](../../01-types/design.md): 공통 자료형·예외 선언 및 직렬화 계산 계약

- [../../04-structure/06-parsers/09-resolve_profile/design.md](../../04-structure/06-parsers/09-resolve_profile/design.md): 등록된 규칙·처리 범위 조회.

## 사용 조건과 보장

- 사용 전 조건: 지정 Python 가상환경·입력 경로·자료 계약을 준비한다.
- 정상 완료 시 보장: Outcome이 나타내는 메모리·저장 완료 범위를 보장한다. ok를 최종 approved와 혼동하지 않는다.
- 실패 시 보장: 저장 성공을 확인하지 못하면 버전·상태·문서는 None이다. 저장 결과 확인 불가이면 버전·상태·문서는 None이다.
- 호출자 책임: 사람의 수정·승인과 재검수는 각각 명시적으로 요청한다. 공개 오류와 partial의 남은 항목을 확인한다.

## 호출 정의

```python
def parse_pdf(source_path: Path, output_dir: Path, spec: DocumentSpec) -> Outcome:
    ...
```

암묵적인 수신 객체는 없다. 모든 인자는 선언 순서의 위치 또는 이름으로 전달하며 기본값·가변 인자는 없다. None 허용 인자도 반드시 제공한다.

## 매개변수

### 필수 매개변수

- `source_path`
  - 타입: `Path`.
  - 전달 방식: 위치 또는 이름. 선언 순서대로 제공하는 필수 인자다.
  - 의미·제약: 일반 원본 PDF의 절대경로. 참조 자료형의 필드·관계 제약을 함께 적용한다.
- `output_dir`
  - 타입: `Path`.
  - 전달 방식: 위치 또는 이름. 선언 순서대로 제공하는 필수 인자다.
  - 의미·제약: 부모가 존재하는 새 절대경로. 참조 자료형의 필드·관계 제약을 함께 적용한다.
- `spec`
  - 타입: `DocumentSpec`.
  - 전달 방식: 위치 또는 이름. 선언 순서대로 제공하는 필수 인자다.
  - 의미·제약: 종류·이름·버전. 참조 자료형의 필드·관계 제약을 함께 적용한다.

## 반환값

- 정확한 타입: `Outcome`.
- Outcome이 나타내는 메모리·저장 완료 범위를 보장한다. ok를 최종 approved와 혼동하지 않는다.
- 저장 성공을 확인하지 못하면 버전·상태·문서는 None이다. 저장 결과 확인 불가이면 버전·상태·문서는 None이다.

## 상태·외부 변화

원본과 이전 게시 버전은 불변이다. 지역 후보·바이트만 보유하고 열린 자원은 소유한 하위 함수가 정리한다. 외부 저장·API 효과는 호출한 하위 계약에 따른다.

## 외부 형식

JSON·파일·요청·반환은 참조한 자료형과 담당 저장·검수 계약을 따른다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| `spec_parser.types.DocumentSpec`: [../../01-types/14-documentspec/design.md](../../01-types/14-documentspec/design.md) | 호출자가 선언한 규격 정보 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.Snapshot`: [../../01-types/44-snapshot/design.md](../../01-types/44-snapshot/design.md) | 한 버전의 문서와 검수 근거 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.Outcome`: [../../01-types/47-outcome/design.md](../../01-types/47-outcome/design.md) | 공개 작업의 구조화된 반환값 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.pdf_source.read_pdf`: [../../03-pdf_source/03-__init__/01-read_pdf/design.md](../../03-pdf_source/03-__init__/01-read_pdf/design.md) | read_source의 패키지 공개 호출 경계를 제공한다. | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.pdf_source.read_pdf`: [../../03-pdf_source/03-__init__/01-read_pdf/design.md](../../03-pdf_source/03-__init__/01-read_pdf/design.md) | 실제 호출의 반환·오류·외부 변화 대조 | 해당 대상 구현 완료·검증 통과 | 실제 대상을 연결한 검증 전 |
| `spec_parser.structure.parse_document`: [../../04-structure/04-__init__/02-parse_document/design.md](../../04-structure/04-__init__/02-parse_document/design.md) | 배치·구성·무결성 검사를 연결해 유효 문서를 반환한다. | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.structure.parse_document`: [../../04-structure/04-__init__/02-parse_document/design.md](../../04-structure/04-__init__/02-parse_document/design.md) | 실제 호출의 반환·오류·외부 변화 대조 | 해당 대상 구현 완료·검증 통과 | 실제 대상을 연결한 검증 전 |
| `spec_parser.pdf_source.render_regions`: [../../03-pdf_source/03-__init__/02-render_regions/design.md](../../03-pdf_source/03-__init__/02-render_regions/design.md) | render_assets의 패키지 공개 호출 경계를 제공한다. | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.pdf_source.render_regions`: [../../03-pdf_source/03-__init__/02-render_regions/design.md](../../03-pdf_source/03-__init__/02-render_regions/design.md) | 실제 호출의 반환·오류·외부 변화 대조 | 해당 대상 구현 완료·검증 통과 | 실제 대상을 연결한 검증 전 |
| `spec_parser.review.state_of`: [../../06-review/06-__init__/01-state_of/design.md](../../06-review/06-__init__/01-state_of/design.md) | evaluate의 패키지 공개 호출 경계를 제공한다. | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.review.state_of`: [../../06-review/06-__init__/01-state_of/design.md](../../06-review/06-__init__/01-state_of/design.md) | 실제 호출의 반환·오류·외부 변화 대조 | 해당 대상 구현 완료·검증 통과 | 실제 대상을 연결한 검증 전 |
| `spec_parser.bundle_store.create_bundle`: [../../05-bundle_store/03-__init__/03-create_bundle/design.md](../../05-bundle_store/03-__init__/03-create_bundle/design.md) | 원본 일치 여부를 확인하고 첫 저장을 연결한다. | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.bundle_store.create_bundle`: [../../05-bundle_store/03-__init__/03-create_bundle/design.md](../../05-bundle_store/03-__init__/03-create_bundle/design.md) | 실제 호출의 반환·오류·외부 변화 대조 | 해당 대상 구현 완료·검증 통과 | 실제 대상을 연결한 검증 전 |
| `api.py`: [../design.md](../design.md) | 파싱·검수·수정·승인 공개 함수 연결 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.Error`: [../../01-types/46-error/design.md](../../01-types/46-error/design.md) | 공개 작업 실패 정보 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `types.py`: [../../01-types/design.md](../../01-types/design.md) | 공통 자료형·예외 선언 및 직렬화 계산 계약 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| [../05-_error_outcome/design.md](../05-_error_outcome/design.md) | 하위 예외를 공개 실패 결과로 변환 | 계약과 선언 | 구현 착수 전 |
| [../05-_error_outcome/design.md](../05-_error_outcome/design.md) | 오류 단계·공개 코드·저장 불명 표시 대조 | 구현 완료·검증 통과 | 실제 연결 검증 전 |
| `spec_parser.structure.resolve_profile`: [../../04-structure/06-parsers/09-resolve_profile/design.md](../../04-structure/06-parsers/09-resolve_profile/design.md) | 등록된 처리 범위 조회 | 계약 확정·선언 준비 | 구현 착수 전 |
| `spec_parser.structure.resolve_profile`: [../../04-structure/06-parsers/09-resolve_profile/design.md](../../04-structure/06-parsers/09-resolve_profile/design.md) | 실제 조회 반환·오류 대조 | 구현 완료·검증 통과 | 실제 연결 검증 전 |

구현 착수를 위해 사용 대상 전체의 구현 완료를 기다리지 않는다. 계약·선언으로 독립 구현하고 실제 연결 검증 시 필요한 구현만 준비한다. 문서 번호는 착수·호출 순서가 아니다.

## 상세 동작

### 진입·오류 변환

1. 인자 타입·절대경로와 해당 spec·approval 필드를 검사한다. 계약 위반은 stage=input·INVALID_INPUT의 Outcome으로 반환한다.
2. 아래 작업 순서를 실행하며 하위 호출 직전 stage를 설정한다. 실패 시 이 소스 파일의 공개 오류 변환 계약에 따라 Outcome을 만들고 추가 저장을 하지 않는다.

### 작업 순서

1. 인자 타입·절대경로·DocumentSpec·새 출력 경로 조건을 검사한다. 실패하면 INVALID_INPUT으로 반환한다.
2. stage=input에서 structure.resolve_profile(spec)를 호출하고 반환 튜플의 두 번째 값인 scope를 사용한다. 미등록 버전이면 PDF를 읽기 전에 INVALID_INPUT으로 반환한다.
3. pdf_source.read_pdf(source_path)를 호출해 source에 저장한다.
4. structure.parse_document(source, spec, scope)를 호출해 document에 저장한다.
5. document.asset_requests를 pdf_source.render_regions(source.source_bytes, ...)에 전달한다. document.issues와 자료 실패의 issue를 최초 Snapshot.issues에 ID순으로 결합한다. 같은 ID와 내용은 한 번만 남긴다. 같은 ID에 다른 내용이 있으면 assets 단계에서 STRUCTURE_FAILED로 반환하고 저장하지 않는다.
6. document와 지적, 빈 검수·사람 처리 기록, approval=null, review_policy=null로 최초 Snapshot을 만든다. review.state_of(snapshot)를 저장 전에 계산한다.
7. bundle_store.create_bundle(output_dir, source, snapshot, assets)를 호출한다.
8. 미리 계산한 상태와 저장 후 다시 읽은 버전 ID·문서·묶음 경로를 반환한다. 최초 상태가 needs_correction이면 partial, needs_review이면 ok다. 검수 전이므로 최종 approved가 아니다.
9. 메모리의 source·렌더링 자료 참조를 해제하고 종료한다.

### 공통 오류 처리·자원 정리

- 하위 계약의 예외는 Error.details의 code와 details에 하위 코드·세부 정보를 담는다. 게시 여부가 불명확하면 Error.details의 commit_state에도 unknown을 기록한다. 예상 밖의 예외는 예외 문자열을 노출하지 않고 INTERNAL_ERROR와 빈 세부 정보로 반환한다.

- PDF·페이지·비트맵·파일·HTTP 연결은 소유한 하위 작업의 finally에서 닫는다. 부모는 열린 자원 대신 값과 바이트를 전달한다.
- 부모의 base·source·document·delta·candidate는 호출 지역 상태이며 다른 호출과 공유하지 않는다.
- 프로세스 강제 종료 후에는 마지막으로 완료된 CURRENT만 유효하다. CURRENT 교체 후의 실패는 다시 읽어 커밋 여부를 판정한다. 저장되지 않은 외부 API 응답의 성공 여부를 추정하지 않으며 사용자가 검수를 다시 요청한다.
- 시각·난수·파일 열거 순서를 식별자나 처리 순서의 숨은 입력으로 사용하지 않는다. 같은 입력·기존 저장 상태·외부 응답에서 같은 호출·저장·반환을 만들도록 하위 계약을 고정한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| parse_pdf-01 작업 순서 2~8 | 고정 source·document·assets와 저장 결과 | resolve_profile→read_pdf→parse_document→render_regions→state_of→create_bundle; 저장 결과의 Outcome | 고정 하위 반환·실패를 주입하고 호출 순서·인자·게시 여부·최종 값을 대조한다. |
| parse_pdf-02 작업 순서 2~4 | SIIS 모든 등록판과 나머지 여섯 종류, 미등록판 | 버전별 ScopePolicy 전달; 미등록판은 PDF 읽기 전 거부 | 고정 하위 반환·실패를 주입하고 호출 순서·인자·게시 여부·최종 값을 대조한다. |
| parse_pdf-03 작업 순서 5~8 | 문서 지적과 영역 실패 Issue | ID순 합집합의 최초 Snapshot·partial; 정상 자료 보존 | 고정 하위 반환·실패를 주입하고 호출 순서·인자·게시 여부·최종 값을 대조한다. |
| parse_pdf-04 진입·오류 변환 | 잘못된 경로·문서 전체 읽기 실패·구조 위반 | INVALID_INPUT·SOURCE_FAILED·STRUCTURE_FAILED; 저장 호출 없음 | 고정 하위 반환·실패를 주입하고 호출 순서·인자·게시 여부·최종 값을 대조한다. |
| parse_pdf-05 작업 순서 7·공개 오류 변환 | 최초 저장의 I/O 실패·결과 확인 불가 | STORE_FAILED; 확인 불가는 버전·상태·문서=None | 고정 하위 반환·실패를 주입하고 호출 순서·인자·게시 여부·최종 값을 대조한다. |
