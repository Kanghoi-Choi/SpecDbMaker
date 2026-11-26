# resolve_profile 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `resolve_profile`
- 구현 위치: [../../../../../../../src/spec_parser/structure/parsers.py](../../../../../../../src/spec_parser/structure/parsers.py)
- 동작: 호출자가 명시한 규격·버전을 검사하고 등록된 판독 규칙과 처리 범위를 조회한다.
- 호출 형태: 일반 함수; 암묵적 수신 객체는 없다.
- 실행 형태: 동기 일반 호출; 제너레이터가 아니다.

## 참조 계약

- [../design.md](../design.md): PROFILE_BY_SPEC과 정식 버전 등록값.
- [../../../01-types/14-documentspec/design.md](../../../01-types/14-documentspec/design.md): 규격 종류·버전·표시 이름.
- [../../../01-types/56-parsingrules/design.md](../../../01-types/56-parsingrules/design.md): 불변 판독 규칙.
- [../../../01-types/15-scopepolicy/design.md](../../../01-types/15-scopepolicy/design.md): 불변 처리 범위.
- [../../../01-types/51-structureerror/design.md](../../../01-types/51-structureerror/design.md): 입력 오류.

## 사용 조건과 보장

- 사용 전 조건: 호출자가 DocumentSpec을 제공하고 파서 모듈의 등록 목록이 준비되어 있다.
- 정상 완료 시 보장: 해당 `(kind, version)`에 등록된 두 불변 객체를 순서대로 반환한다.
- 실패 시 보장: 입력·등록 목록·외부 상태를 바꾸지 않고 StructureError를 발생시킨다.
- 호출자 책임: 반환값을 수정하지 않고 원문 정체성은 별도의 source_hash와 검수로 확인한다.

## 호출 정의

```python
def resolve_profile(spec: DocumentSpec) -> tuple[ParsingRules, ScopePolicy]:
    ...
```

spec은 위치 또는 이름으로 전달한다. 기본값·가변 인자는 없다.

## 매개변수

### 필수 매개변수

- `spec`: DocumentSpec. kind·version은 등록된 정확한 문자열이며 name은 공백 제거 후 비어 있지 않은 문자열이다. 원본 문자열을 변경하거나 자동 보정하지 않는다.

## 반환값

- 정확한 타입: `tuple[ParsingRules, ScopePolicy]`.
- 첫 요소는 판독 규칙, 둘째 요소는 처리 범위다. PROFILE_BY_SPEC에 저장된 튜플을 그대로 반환한다.

## 상태·외부 변화

PROFILE_BY_SPEC을 읽기만 한다. 파일·네트워크·시각·난수·전역 캐시를 사용하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../design.md](../design.md) | 불변 등록 목록 조회 | 상수 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/14-documentspec/design.md](../../../01-types/14-documentspec/design.md) | 입력 필드 검사 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/56-parsingrules/design.md](../../../01-types/56-parsingrules/design.md) | 첫 반환값 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/15-scopepolicy/design.md](../../../01-types/15-scopepolicy/design.md) | 둘째 반환값 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/51-structureerror/design.md](../../../01-types/51-structureerror/design.md) | 입력 오류 발생 | 계약 확정·선언 준비 | 구현 착수 전 |

## 상세 동작

1. spec의 정확한 타입이 DocumentSpec인지 검사한다. kind·version·name이 str이고 name.strip()이 비어 있지 않은지 검사한다. 위반은 StructureError("INVALID_INPUT", {path:"spec", reason:"PARSER_SPEC"})다.
2. key=(spec.kind,spec.version)을 만든다. key가 PROFILE_BY_SPEC에 없으면 같은 INVALID_INPUT으로 종료한다. 최신·숫자 범위·비슷한 버전·파일명을 이용한 대체를 하지 않는다.
3. PROFILE_BY_SPEC[key]를 그대로 반환한다. 입력 및 반환 객체의 문자열·규칙·범위를 바꾸지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| resolve_profile-01 등록 전체 | 56개 등록 조합 각각 | 정확한 규칙·범위, 등록 튜플과 같은 객체 | 등록표 전체를 순회해 값·객체 동일성·입력 불변을 확인한다. |
| resolve_profile-02 NVMe 경계 | nvme_base 1.4·1.4c·2.0·2.4, 범위 밖 1.3d·미등록 9.9 | 등록판만 성공; 나머지는 INVALID_INPUT | 경계값과 미등록값을 대조한다. |
| resolve_profile-03 잘못된 선언 | 잘못된 타입·빈 이름·알 수 없는 kind·초안 표기·다른 대소문자 | INVALID_INPUT; 외부 I/O 없음 | 실패 입력과 외부 접근 관찰을 사용한다. |
| resolve_profile-04 SIIS 범위 | 1.09-r1.19·1.10-r1.29·1.11-r1.18·1.20 | 각각 등록된 주·보조 접두어; 구버전 절 번호 재사용 없음 | 원문 목차와 범위 기대값을 대조한다. |
| resolve_profile-05 후속 등록 | 새 정식판과 별도 규칙을 추가한 테스트용 등록표 | 새 규칙 선택·기존 버전 결과 유지 | 기본 규칙과 다른 값을 주입해 버전 키 선택을 확인한다. 운영 등록표는 수정하지 않는다. |
