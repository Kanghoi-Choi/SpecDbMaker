# spec_parser.structure.parse_document 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.parse_document`
- 구현 위치: [../../../../../../../src/spec_parser/structure/__init__.py](../../../../../../../src/spec_parser/structure/__init__.py)
- 동작: 배치·구성·무결성 검사를 연결해 유효 문서를 반환한다.
- 호출 형태: 일반 함수.
- 실행 형태: 동기 일반 호출; 제너레이터가 아니다.
- 분해 검토: 입력 자료의 중첩 필드·관계 검사는 40줄을 넘을 수 있으나 공개 호출 전 유효 입력을 확정하는 단일 경계이므로 이 함수에 둔다. 파서 선택·배치·구성·무결성 처리의 소유 경계는 유지하며 검사를 위한 새 제품 helper는 추가하지 않는다.

## 범위·전제·실행 환경

- [../../../../../design.md](../../../../../design.md#범위전제실행-환경): Python 3.12 가상환경과 고정 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/11-sourcedocument/design.md](../../../01-types/11-sourcedocument/design.md): PDF 한 개의 닫힌 값 결과
- [../../../01-types/14-documentspec/design.md](../../../01-types/14-documentspec/design.md): 호출자가 선언한 규격 정보
- [../../../01-types/15-scopepolicy/design.md](../../../01-types/15-scopepolicy/design.md): 규격 파싱 범위
- [../../../01-types/27-documentdata/design.md](../../../01-types/27-documentdata/design.md): 원문 대응을 가진 파싱 문서
- [../../03-validate/01-check_document/design.md](../../03-validate/01-check_document/design.md): 구조 무결성을 검사하고 현재 미확정 지적을 반환한다.
- [../../../01-types/51-structureerror/design.md](../../../01-types/51-structureerror/design.md): code·details로 전달하는 StructureError 예외

- [../../06-parsers/08-select_parser/design.md](../../06-parsers/08-select_parser/design.md): 규격별 파서 선택.

## 사용 조건과 보장

- 사용 전 조건: 규격·범위·원문 해시·페이지 순서 계약이 필요하다.
- 정상 완료 시 보장: check_document까지 통과한 문서와 ID순 지적을 반환한다.
- 실패 시 보장: 입력을 유지하고 StructureError를 전달한다.
- 호출자 책임: 반환 asset_requests를 렌더링하고 전체 결과를 게시한다.

## 호출 정의

```python
def parse_document(source: SourceDocument, spec: DocumentSpec, scope: ScopePolicy) -> DocumentData:
    ...
```

암묵적인 수신 객체는 없다. 모든 인자는 선언 순서의 위치 또는 이름으로 전달하며 기본값·가변 인자는 없다. None 허용 인자도 반드시 제공한다.

## 매개변수

### 필수 매개변수

- `source`
  - 타입: `SourceDocument`.
  - 전달 방식: 위치 또는 이름. 선언 순서대로 제공하는 필수 인자다.
  - 의미·제약: 원문 추출 결과. 참조 자료형의 필드·관계 제약을 함께 적용한다.
- `spec`
  - 타입: `DocumentSpec`.
  - 전달 방식: 위치 또는 이름. 선언 순서대로 제공하는 필수 인자다.
  - 의미·제약: 규격 정보. 참조 자료형의 필드·관계 제약을 함께 적용한다.
- `scope`
  - 타입: `ScopePolicy`.
  - 전달 방식: 위치 또는 이름. 선언 순서대로 제공하는 필수 인자다.
  - 의미·제약: 파싱 범위. 참조 자료형의 필드·관계 제약을 함께 적용한다.

## 반환값

- 정확한 타입: `DocumentData`.
- check_document까지 통과한 문서와 ID순 지적을 반환한다.
- 입력을 유지하고 StructureError를 전달한다.

## 상태·외부 변화

지역 Layout·DocumentData만 생성하며 파일·API·캐시를 사용하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| `spec_parser.types.SourceDocument`: [../../../01-types/11-sourcedocument/design.md](../../../01-types/11-sourcedocument/design.md) | PDF 한 개의 닫힌 값 결과 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.DocumentSpec`: [../../../01-types/14-documentspec/design.md](../../../01-types/14-documentspec/design.md) | 호출자가 선언한 규격 정보 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.ScopePolicy`: [../../../01-types/15-scopepolicy/design.md](../../../01-types/15-scopepolicy/design.md) | 규격 파싱 범위 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.DocumentData`: [../../../01-types/27-documentdata/design.md](../../../01-types/27-documentdata/design.md) | 원문 대응을 가진 파싱 문서 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.structure.validate.check_document`: [../../03-validate/01-check_document/design.md](../../03-validate/01-check_document/design.md) | 구조 무결성을 검사하고 현재 미확정 지적을 반환한다. | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.structure.validate.check_document`: [../../03-validate/01-check_document/design.md](../../03-validate/01-check_document/design.md) | 실제 호출의 반환·오류·외부 변화 대조 | 해당 대상 구현 완료·검증 통과 | 실제 대상을 연결한 검증 전 |
| `StructureError`: [../../../01-types/51-structureerror/design.md](../../../01-types/51-structureerror/design.md) | code·details로 전달하는 StructureError 예외 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |

구현 착수를 위해 사용 대상 전체의 구현 완료를 기다리지 않는다. 계약·선언으로 독립 구현하고 실제 연결 검증 시 필요한 구현만 준비한다. 문서 번호는 착수·호출 순서가 아니다.

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../06-parsers/08-select_parser/design.md](../../06-parsers/08-select_parser/design.md) | 규격별 파서 선택 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../06-parsers/08-select_parser/design.md](../../06-parsers/08-select_parser/design.md) | 실제 호출 결과 대조 | 해당 구현 완료·검증 통과 | 실제 연결 검증 전 |

## 상세 동작

1. spec·scope·source의 타입, 원문 해시·연속 페이지 번호·자료 계약을 검사한다. 위반은 StructureError("INVALID_INPUT",details)다.
2. select_parser(spec)를 한 번 호출해 규격·버전에 맞는 새 파서를 얻는다. 지원하지 않는 조합의 오류는 그대로 전달한다.
3. parser.parse(source,spec,scope)를 한 번 호출해 반환 DocumentData를 그대로 반환한다. 배치·구성·check_document 호출과 지적 결합은 선택된 메서드가 소유한다. 이 함수에서 중복 검사·결합하지 않는다.
4. 선택 또는 파싱 실패 시 다른 파서를 시도하지 않고 예외를 전달한다. 파서는 호출 지역 객체이며 파일·캐시를 소유하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| parse_document-01 상세 동작 1 | 종류·버전·범위·해시·페이지 순서 위반 | INVALID_INPUT; layout·compose·check 호출 없음 | 고정 하위 반환·실패를 주입하고 호출 순서·인자·게시 여부·최종 값을 대조한다. |
| parse_document-02 상세 동작 2~3 | 고정 Layout·DocumentData·검사 지적 | select_parser→parser.parse 각 한 번; 결과 그대로 반환 | 고정 하위 반환·실패를 주입하고 호출 순서·인자·게시 여부·최종 값을 대조한다. |
| parse_document-03 상세 동작 3 | 선택된 parser.parse가 결합한 지적을 반환 | 상위의 추가 지적 결합 없음; 반환값 동일 | 고정 하위 반환·실패를 주입하고 호출 순서·인자·게시 여부·최종 값을 대조한다. |
| parse_document-04 상세 동작 3~4 | parser.parse가 무결성 오류 또는 유효 미확정 문서를 반환 | 오류는 문서 반환 없음; 지적이면 유효 문서와 결합 | 고정 하위 반환·실패를 주입하고 호출 순서·인자·게시 여부·최종 값을 대조한다. |
| parse_document-selector | 7개 kind의 모든 등록 version 및 미지원 조합 | 정확한 클래스 선택; 미지원 조합은 하위 파싱 전 실패 | 고정 자료·실패 주입으로 값·순서·입력 불변을 대조한다. |
