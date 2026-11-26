# NvmCommandParser.parse 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 메서드
- 이름: `NvmCommandParser.parse`
- 구현 위치: [../../../../../../../../src/spec_parser/structure/parsers.py](../../../../../../../../src/spec_parser/structure/parsers.py)
- 역할: 선택한 규격 규칙으로 배치·구성·검증을 연결한다.

- 호출 형태: 인스턴스 메서드; self는 수신 객체다.
- 실행 형태: 동기 호출; 제너레이터가 아니다.

## 참조 계약

- [../design.md](../design.md): 규격·버전·공유 설정.
- [../../../../01-types/56-parsingrules/design.md](../../../../01-types/56-parsingrules/design.md): 판독 설정.
- [../../../../01-types/11-sourcedocument/design.md](../../../../01-types/11-sourcedocument/design.md): 원문.
- [../../../../01-types/14-documentspec/design.md](../../../../01-types/14-documentspec/design.md): 규격.
- [../../../../01-types/15-scopepolicy/design.md](../../../../01-types/15-scopepolicy/design.md): 범위.
- [../../../../01-types/27-documentdata/design.md](../../../../01-types/27-documentdata/design.md): 결과.
- [../../../01-layout/01-layout_source/design.md](../../../01-layout/01-layout_source/design.md): 배치.
- [../../../02-compose/01-compose_document/design.md](../../../02-compose/01-compose_document/design.md): 구성.
- [../../../03-validate/01-check_document/design.md](../../../03-validate/01-check_document/design.md): 무결성.
- [../../../../01-types/51-structureerror/design.md](../../../../01-types/51-structureerror/design.md): 오류.

- [../../09-resolve_profile/design.md](../../09-resolve_profile/design.md): 등록 규칙·범위 조회.

## 사용 조건과 보장

- 사용 전 조건: 아래 매개변수와 참조 자료형의 제약을 만족한다.
- 정상 완료 시 보장: 선택한 규격 규칙으로 배치·구성·검증을 연결한다.
- 실패 시 보장: 입력·공유 설정을 바꾸지 않고 StructureError를 전달한다.
- 호출자 책임: 반환값을 후속 처리에 전달하고 구현 계약 오류를 정상 결과로 취급하지 않는다.

## 호출 정의

```python
def parse(self, source: SourceDocument, spec: DocumentSpec, scope: ScopePolicy) -> DocumentData:
    ...
```

모든 인자는 선언 순서의 위치 또는 이름으로 전달한다. 기본값·가변 인자는 없고 None 허용도 생략 허용이 아니다.

## 매개변수

### 필수 매개변수

- `source`: `SourceDocument`. 원본 추출 결과; 해시·페이지 순서 계약.
- `spec`: `DocumentSpec`. kind="nvm_command", version은 해당 종류의 등록된 정식 버전 식별자.
- `scope`: `ScopePolicy`. 이 규격에 확정된 범위 값.

## 반환값

- 정확한 타입: `DocumentData`.
- 상세 동작에서 정한 순서·값을 반환하며 파일이나 열린 자원을 포함하지 않는다.

## 상태·외부 변화

호출 지역 값만 생성한다. 파일·네트워크·시각·난수·전역 캐시를 사용하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../design.md](../design.md) | 규격·버전·공유 설정 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../../01-types/56-parsingrules/design.md](../../../../01-types/56-parsingrules/design.md) | 판독 설정 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../../01-types/11-sourcedocument/design.md](../../../../01-types/11-sourcedocument/design.md) | 원문 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../../01-types/14-documentspec/design.md](../../../../01-types/14-documentspec/design.md) | 규격 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../../01-types/15-scopepolicy/design.md](../../../../01-types/15-scopepolicy/design.md) | 범위 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../../01-types/27-documentdata/design.md](../../../../01-types/27-documentdata/design.md) | 결과 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-layout/01-layout_source/design.md](../../../01-layout/01-layout_source/design.md) | 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../02-compose/01-compose_document/design.md](../../../02-compose/01-compose_document/design.md) | 구성 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../03-validate/01-check_document/design.md](../../../03-validate/01-check_document/design.md) | 무결성 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../../01-types/51-structureerror/design.md](../../../../01-types/51-structureerror/design.md) | 오류 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-layout/01-layout_source/design.md](../../../01-layout/01-layout_source/design.md) | 실제 호출 결과·오류 대조 | 해당 구현 완료·검증 통과 | 실제 연결 검증 전 |
| [../../../02-compose/01-compose_document/design.md](../../../02-compose/01-compose_document/design.md) | 실제 호출 결과·오류 대조 | 해당 구현 완료·검증 통과 | 실제 연결 검증 전 |
| [../../../03-validate/01-check_document/design.md](../../../03-validate/01-check_document/design.md) | 실제 호출 결과·오류 대조 | 해당 구현 완료·검증 통과 | 실제 연결 검증 전 |
| [../../09-resolve_profile/design.md](../../09-resolve_profile/design.md) | 버전별 규칙·범위 조회 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../09-resolve_profile/design.md](../../09-resolve_profile/design.md) | 실제 조회 반환·오류 대조 | 구현 완료·검증 통과 | 실제 연결 검증 전 |

## 상세 동작

1. resolve_profile(spec)를 한 번 호출해 rules와 expected_scope를 얻는다. spec.kind==self.kind이고 scope의 정확한 타입이 ScopePolicy이며 값이 expected_scope와 같은지 검사한다. 위반은 StructureError("INVALID_INPUT",{path:"spec",reason:"PARSER_SPEC"})이며 layout·compose·check를 호출하지 않는다. 조회 오류도 그대로 전달한다.
2. layout_source(source,spec,rules)를 한 번 호출한다. 문자 방향 판독·텍스트 정렬은 공통 text 처리에 맡긴다. 조회한 불변 rules를 수정하지 않는다.
3. compose_document(layout,spec,scope,rules)를 한 번 호출한다. 클래스에서 같은 좌표·캡션·표 알고리즘을 복제하지 않는다.
4. check_document(document)를 한 번 호출한다. 반환 지적과 document.issues를 ID순으로 합친 새 DocumentData를 반환한다. 같은 ID·같은 내용만 중복 제거하고 다른 내용은 StructureError("INTEGRITY",{path:"issues",reason:"ISSUE"})다.
5. 각 단계의 StructureError는 그대로 전달하고 일부 문서를 정상 반환하지 않는다. 원문 불확실성은 지적·uncertain으로 보존한다. 다른 규격 파서로 재시도하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| parse-01 | nvm_command의 모든 등록 버전과 각 버전의 source/scope | resolve_profile→layout→compose→check 각 1회; 조회한 rules 동일 객체 전달 | 고정값·고정 하위 반환·오류를 주입해 대조한다. |
| parse-02 | 다른 kind 또는 미등록 버전 | INVALID_INPUT; 다른 파서로 대체하지 않음 | 고정값·고정 하위 반환·오류를 주입해 대조한다. |
| parse-03 | 같은 인스턴스에 두 문서 순차 호출 | 앞 문서 상태 누적 없음; 독립 결과 | 고정값·고정 하위 반환·오류를 주입해 대조한다. |
| parse-04 | 중복 지적의 ID 같고 내용 다름 | INTEGRITY; 결과 반환 없음 | 고정값·고정 하위 반환·오류를 주입해 대조한다. |
| parse-version | 같은 kind의 서로 다른 등록판·미등록판·다른 버전의 scope | 버전별 rules·scope 선택, scope 불일치와 미등록판은 배치 호출 전 거부 | 등록표별 사례와 서로 다른 가짜 규칙·범위를 사용해 선택 경로를 확인한다. |
