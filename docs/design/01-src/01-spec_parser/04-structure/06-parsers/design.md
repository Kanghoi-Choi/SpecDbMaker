# spec_parser.structure.parsers 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 소스 파일
- 이름: `spec_parser.structure.parsers`
- 구현 위치: [../../../../../../src/spec_parser/structure/parsers.py](../../../../../../src/spec_parser/structure/parsers.py)
- 역할: 7종 규격별 파서 클래스·규칙·선택

- 직접 구현하는 범위: import·선언·불변 상수 연결.
- 하위가 담당하는 범위: 함수·클래스·메서드 처리.

## 참조 계약

- [../../01-types/56-parsingrules/design.md](../../01-types/56-parsingrules/design.md): 설정 값.
- [../../01-types/14-documentspec/design.md](../../01-types/14-documentspec/design.md): 규격.
- [../../01-types/15-scopepolicy/design.md](../../01-types/15-scopepolicy/design.md): 범위.
- [../01-layout/01-layout_source/design.md](../01-layout/01-layout_source/design.md): 배치.
- [../02-compose/01-compose_document/design.md](../02-compose/01-compose_document/design.md): 구성.
- [../03-validate/01-check_document/design.md](../03-validate/01-check_document/design.md): 검사.

## 사용 조건과 보장

- 사용 전 조건: Python 3.12와 참조 선언을 준비한다.
- 정상 완료 시 보장: 아래 공개 선언을 제공한다.
- 실패 시 보장: 파일·API 상태를 변경하지 않는다.
- 사용자 책임: 각 하위의 호출·검증 계약을 따른다.

## 공개 인터페이스

| 공개 이름 | 종류·역할 | 정의 위치·계약 | 공개 방식 |
| --- | --- | --- | --- |
| `NvmeBaseParser` | nvme_base의 등록 버전별 공통 처리 연결·규칙 선택 | [01-nvmebaseparser/design.md](01-nvmebaseparser/design.md) | 직접 정의 |
| `NvmCommandParser` | nvm_command의 등록 버전별 공통 처리 연결·규칙 선택 | [02-nvmcommandparser/design.md](02-nvmcommandparser/design.md) | 직접 정의 |
| `NvmeMiParser` | nvme_mi의 등록 버전별 공통 처리 연결·규칙 선택 | [03-nvmemiparser/design.md](03-nvmemiparser/design.md) | 직접 정의 |
| `SpdmParser` | spdm의 등록 버전별 공통 처리 연결·규칙 선택 | [04-spdmparser/design.md](04-spdmparser/design.md) | 직접 정의 |
| `TcgCoreParser` | tcg_core의 등록 버전별 공통 처리 연결·규칙 선택 | [05-tcgcoreparser/design.md](05-tcgcoreparser/design.md) | 직접 정의 |
| `TcgOpalParser` | tcg_opal의 등록 버전별 공통 처리 연결·규칙 선택 | [06-tcgopalparser/design.md](06-tcgopalparser/design.md) | 직접 정의 |
| `TcgSiisParser` | tcg_siis의 등록 버전별 공통 처리 연결·규칙 선택 | [07-tcgsiisparser/design.md](07-tcgsiisparser/design.md) | 직접 정의 |
| `select_parser` | 명시된 규격·버전에 맞는 새 파서 인스턴스를 반환한다. | [08-select_parser/design.md](08-select_parser/design.md) | 직접 정의 |
| `resolve_profile` | 등록된 규격·버전의 불변 판독 규칙과 처리 범위를 반환한다. | [09-resolve_profile/design.md](09-resolve_profile/design.md) | 직접 정의 |

## import·참조

| 가져오는 대상 | 원본·경로 | 가져오는 조건·시점 | 용도 |
| --- | --- | --- | --- |
| ParsingRules, SourceDocument, DocumentSpec, ScopePolicy, DocumentData, StructureError | [../../01-types/design.md](../../01-types/design.md) | 항상·실행용 | 공통 계약 |
| layout_source | [../01-layout/design.md](../01-layout/design.md) | 항상·실행용 | 배치 |
| compose_document | [../02-compose/design.md](../02-compose/design.md) | 항상·실행용 | 구성 |
| check_document | [../03-validate/design.md](../03-validate/design.md) | 항상·실행용 | 검사 |
| ClassVar / replace / MappingProxyType | typing / dataclasses / types | 항상·실행용 | 타입·불변 값·읽기 전용 등록 목록 |

실제 소스 모듈에서 원래 이름으로 가져온다. structure.__init__를 역참조하지 않는다. `from __future__ import annotations`를 사용한다.

## 상수·파일 수준 상태

다음 상수는 import 시 한 번 생성하고 이후 바꾸지 않는다. 이름은 이 소스의 클래스에서 사용하며 외부 설정 파일로 덮어쓰지 않는다.

```python
HEADING_PATTERN = '^(?:(?:Annex|Appendix)\\s+)?((?:[A-Z]|\\d+)(?:\\.\\d+)*)[.)]?\\s+(.+)$'
CAPTION_PATTERN = '^(Figure|Table)\\s+((?:[A-Z][.-])?\\d+(?:[.-]\\d+)*)(?:\\s*([:.)–—-])\\s*|\\s+|$)(.*)$'
NVME_RULES = ParsingRules(HEADING_PATTERN, CAPTION_PATTERN, False, True)
TCG_RULES = ParsingRules(HEADING_PATTERN, CAPTION_PATTERN, False, True)
SPDM_RULES = ParsingRules(HEADING_PATTERN, CAPTION_PATTERN, True, True)
```

HEADING_PATTERN·CAPTION_PATTERN은 str, 세 RULES는 ParsingRules다. 현재 합의된 제목·캡션 규칙이 같은 계열은 값을 공유한다. TCG 세로 글자 처리는 TCG 전용 설정이 아니라 공통 text 기능이다. Figure/Table 명칭으로 요소 kind를 강제하지 않는다. 실제 원문에서 다른 알고리즘이 확인되면 해당 parse 메서드가 선택하는 처리와 그 하위 설계를 명시적으로 변경한다. 빈 클래스 상속 계층·동적 플러그인 탐색·전역 파서 캐시는 두지 않는다.

### 정식 버전 등록과 버전별 규칙

아래 목록은 2026-11-27 기준 공식 발행 목록에 대응하는 등록값이다. 정확한 문자열을 키로 사용하며 원문의 버전 표기를 임의 추정하지 않는다. Revision이 명시된 TCG 문서는 `-r` 뒤에 두 자리 소수 표기를 쓴다. 예를 들어 Opal의 Revision 1.0은 `r1.00`으로 식별한다. Revision이 별도로 명시되지 않은 Opal 2.30과 SIIS 1.20에는 가상의 Revision을 붙이지 않는다.

```python
SUPPORTED_VERSIONS = MappingProxyType({
    "nvme_base": ('1.4', '1.4a', '1.4b', '1.4c', '2.0', '2.0a', '2.0b', '2.0c', '2.0d', '2.0e', '2.1', '2.2', '2.3', '2.4'),
    "nvm_command": ('1.0', '1.0a', '1.0b', '1.0c', '1.0d', '1.0e', '1.1', '1.2', '1.3'),
    "nvme_mi": ('1.2', '1.2a', '1.2b', '1.2c', '1.2d', '1.2e', '2.0', '2.1', '2.2'),
    "spdm": ('1.1.1', '1.1.2', '1.1.3', '1.1.4', '1.1.5', '1.2.0', '1.2.1', '1.2.2', '1.2.3', '1.2.4', '1.3.0', '1.3.1', '1.3.2', '1.3.3', '1.4.0', '1.4.1'),
    "tcg_core": ('2.01-r1.00',),
    "tcg_opal": ('2.01-r1.00', '2.02-r1.00', '2.30'),
    "tcg_siis": ('1.09-r1.19', '1.10-r1.29', '1.11-r1.18', '1.20'),
})
RULES_BY_KIND = MappingProxyType({
    "nvme_base": NVME_RULES,
    "nvm_command": NVME_RULES,
    "nvme_mi": NVME_RULES,
    "spdm": SPDM_RULES,
    "tcg_core": TCG_RULES,
    "tcg_opal": TCG_RULES,
    "tcg_siis": TCG_RULES,
})
FULL_SCOPE = ScopePolicy(None, (), True)
SIIS_SCOPES = MappingProxyType({
    "1.09-r1.19": ScopePolicy(("5", "7.3"), ("1", "2"), True),
    "1.10-r1.29": ScopePolicy(("5", "7.3"), ("1", "2"), True),
    "1.11-r1.18": ScopePolicy(("5", "9.3"), ("1", "2"), True),
    "1.20": ScopePolicy(("6", "10.3", "11"), ("1", "2", "3"), True),
})
RULE_OVERRIDES = MappingProxyType({})
PROFILE_BY_SPEC = MappingProxyType({
    (kind, version): (
        RULE_OVERRIDES.get((kind, version), RULES_BY_KIND[kind]),
        SIIS_SCOPES[version] if kind == "tcg_siis" else FULL_SCOPE,
    )
    for kind, versions in SUPPORTED_VERSIONS.items()
    for version in versions
})
```

- SUPPORTED_VERSIONS는 kind별 버전 튜플의 읽기 전용 매핑이다. PROFILE_BY_SPEC은 `(kind, version)`을 `(ParsingRules, ScopePolicy)` 튜플로 연결하는 읽기 전용 매핑이다. 내부 튜플과 두 frozen 자료형까지 불변으로 취급한다. 나머지 매핑의 값 타입은 위 생성식에서 정한 값과 같으며 키·값·등록 순서를 실행 중 변경하지 않는다.
- 현재 등록 목록은 7개 규격 종류의 56개 발행판이다. 상한은 영구 제한이 아니다. 새 정식판을 확인하면 목록과 해당 규칙·범위·검증 사례를 함께 갱신하고 기존 등록값은 유지한다. 초안, 기준 버전 미만, 등록되지 않은 값은 resolve_profile에서 거부한다.
- RULE_OVERRIDES에는 공통 판독 규칙과 다른 버전의 ParsingRules만 명시한다. 현재 선언값은 비어 있으며 모든 등록판에 계열 기본 규칙을 적용한다. 다른 처리 알고리즘이 필요하면 해당 규격 parse 메서드의 분기와 하위 계약을 변경한다. 단순 규칙 공유를 원문별 파싱 품질 검증의 대체로 취급하지 않는다.
- SIIS 1.20의 11장은 NVMe Key Per I/O SP 명령과 잠금·리셋 상호작용을 포함한다. 같은 번호의 절을 다른 버전에 그대로 적용하지 않는다. 등록판마다 주 대상·보조 대상·상위 경로와 제외 절을 대조한다.
- 공식 목록의 출처는 [../../../../design.md](../../../../design.md)의 대상 원문 표를 따른다. 문서별 원본 식별은 source_hash로 구분한다. 별도 발행되지 않은 작업 중 버전 번호를 개정 이력에서 추출해 등록하지 않는다.

## 초기화·진입점

import 시 선언과 불변 상수만 준비한다. 파일 직접 실행의 별도 진입 동작은 없다.

## 하위 설계

| 번호·이름 | 종류 | 담당 범위 | 설계서 | 구현 위치 |
| --- | --- | --- | --- | --- |
| 01 `NvmeBaseParser` | 클래스 | nvme_base의 등록 버전별 공통 처리 연결·규칙 선택 | [01-nvmebaseparser/design.md](01-nvmebaseparser/design.md) | [../../../../../../src/spec_parser/structure/parsers.py](../../../../../../src/spec_parser/structure/parsers.py) |
| 02 `NvmCommandParser` | 클래스 | nvm_command의 등록 버전별 공통 처리 연결·규칙 선택 | [02-nvmcommandparser/design.md](02-nvmcommandparser/design.md) | [../../../../../../src/spec_parser/structure/parsers.py](../../../../../../src/spec_parser/structure/parsers.py) |
| 03 `NvmeMiParser` | 클래스 | nvme_mi의 등록 버전별 공통 처리 연결·규칙 선택 | [03-nvmemiparser/design.md](03-nvmemiparser/design.md) | [../../../../../../src/spec_parser/structure/parsers.py](../../../../../../src/spec_parser/structure/parsers.py) |
| 04 `SpdmParser` | 클래스 | spdm의 등록 버전별 공통 처리 연결·규칙 선택 | [04-spdmparser/design.md](04-spdmparser/design.md) | [../../../../../../src/spec_parser/structure/parsers.py](../../../../../../src/spec_parser/structure/parsers.py) |
| 05 `TcgCoreParser` | 클래스 | tcg_core의 등록 버전별 공통 처리 연결·규칙 선택 | [05-tcgcoreparser/design.md](05-tcgcoreparser/design.md) | [../../../../../../src/spec_parser/structure/parsers.py](../../../../../../src/spec_parser/structure/parsers.py) |
| 06 `TcgOpalParser` | 클래스 | tcg_opal의 등록 버전별 공통 처리 연결·규칙 선택 | [06-tcgopalparser/design.md](06-tcgopalparser/design.md) | [../../../../../../src/spec_parser/structure/parsers.py](../../../../../../src/spec_parser/structure/parsers.py) |
| 07 `TcgSiisParser` | 클래스 | tcg_siis의 등록 버전별 공통 처리 연결·규칙 선택 | [07-tcgsiisparser/design.md](07-tcgsiisparser/design.md) | [../../../../../../src/spec_parser/structure/parsers.py](../../../../../../src/spec_parser/structure/parsers.py) |
| 08 `select_parser` | 함수 | 명시된 규격·버전에 맞는 새 파서 인스턴스를 반환한다. | [08-select_parser/design.md](08-select_parser/design.md) | [../../../../../../src/spec_parser/structure/parsers.py](../../../../../../src/spec_parser/structure/parsers.py) |
| 09 `resolve_profile` | 함수 | 등록된 규격·버전의 불변 규칙·범위 조회 | [09-resolve_profile/design.md](09-resolve_profile/design.md) | [../../../../../../src/spec_parser/structure/parsers.py](../../../../../../src/spec_parser/structure/parsers.py) |

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../01-types/56-parsingrules/design.md](../../01-types/56-parsingrules/design.md) | 설정 값 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../01-types/14-documentspec/design.md](../../01-types/14-documentspec/design.md) | 규격 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../01-types/15-scopepolicy/design.md](../../01-types/15-scopepolicy/design.md) | 범위 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../01-layout/01-layout_source/design.md](../01-layout/01-layout_source/design.md) | 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../02-compose/01-compose_document/design.md](../02-compose/01-compose_document/design.md) | 구성 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../03-validate/01-check_document/design.md](../03-validate/01-check_document/design.md) | 검사 | 계약 확정·선언 준비 | 구현 착수 전 |

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| source-01 선언·참조 | 공개 선언과 import 경로 | 선언 소유 일치·순환 import 없음·import 시 외부 I/O 없음 | 선언·연결·실제 import를 검사한다. |
| source-02 등록 목록 | 공식 발행 목록·PROFILE_BY_SPEC·RULE_OVERRIDES·SIIS_SCOPES | 56개 조합 일치·중복 없음·모든 override는 등록 키에 포함·SIIS 범위 누락 없음 | 공식 목록과 원문 표지·목차, 생성된 불변 매핑을 대조한다. |
