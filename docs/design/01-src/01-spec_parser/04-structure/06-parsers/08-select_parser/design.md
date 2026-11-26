# select_parser 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `select_parser`
- 구현 위치: [../../../../../../../src/spec_parser/structure/parsers.py](../../../../../../../src/spec_parser/structure/parsers.py)
- 역할: 명시된 규격·버전에 맞는 새 파서 인스턴스를 반환한다.

- 호출 형태: 일반 함수; 암묵적 수신 객체는 없다.
- 실행 형태: 동기 호출; 제너레이터가 아니다.

## 참조 계약

- [../01-nvmebaseparser/design.md](../01-nvmebaseparser/design.md): NvmeBaseParser 생성 계약.
- [../02-nvmcommandparser/design.md](../02-nvmcommandparser/design.md): NvmCommandParser 생성 계약.
- [../03-nvmemiparser/design.md](../03-nvmemiparser/design.md): NvmeMiParser 생성 계약.
- [../04-spdmparser/design.md](../04-spdmparser/design.md): SpdmParser 생성 계약.
- [../05-tcgcoreparser/design.md](../05-tcgcoreparser/design.md): TcgCoreParser 생성 계약.
- [../06-tcgopalparser/design.md](../06-tcgopalparser/design.md): TcgOpalParser 생성 계약.
- [../07-tcgsiisparser/design.md](../07-tcgsiisparser/design.md): TcgSiisParser 생성 계약.
- [../../../01-types/14-documentspec/design.md](../../../01-types/14-documentspec/design.md): 규격.
- [../../../01-types/51-structureerror/design.md](../../../01-types/51-structureerror/design.md): 오류.

- [../09-resolve_profile/design.md](../09-resolve_profile/design.md): 입력과 등록 버전 검사.

## 사용 조건과 보장

- 사용 전 조건: 아래 매개변수와 참조 자료형의 제약을 만족한다.
- 정상 완료 시 보장: 명시된 규격·버전에 맞는 새 파서 인스턴스를 반환한다.
- 실패 시 보장: 입력·공유 설정을 바꾸지 않고 StructureError를 전달한다.
- 호출자 책임: 반환값을 후속 처리에 전달하고 구현 계약 오류를 정상 결과로 취급하지 않는다.

## 호출 정의

```python
def select_parser(spec: DocumentSpec) -> NvmeBaseParser | NvmCommandParser | NvmeMiParser | SpdmParser | TcgCoreParser | TcgOpalParser | TcgSiisParser:
    ...
```

모든 인자는 선언 순서의 위치 또는 이름으로 전달한다. 기본값·가변 인자는 없고 None 허용도 생략 허용이 아니다.

## 매개변수

### 필수 매개변수

- `spec`: `DocumentSpec`. 지원 kind·version·비어 있지 않은 name.

## 반환값

- 정확한 타입: `NvmeBaseParser | NvmCommandParser | NvmeMiParser | SpdmParser | TcgCoreParser | TcgOpalParser | TcgSiisParser`.
- 상세 동작에서 정한 순서·값을 반환하며 파일이나 열린 자원을 포함하지 않는다.

## 상태·외부 변화

호출 지역 값만 생성한다. 파일·네트워크·시각·난수·전역 캐시를 사용하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../01-nvmebaseparser/design.md](../01-nvmebaseparser/design.md) | NvmeBaseParser 생성 계약 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../02-nvmcommandparser/design.md](../02-nvmcommandparser/design.md) | NvmCommandParser 생성 계약 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../03-nvmemiparser/design.md](../03-nvmemiparser/design.md) | NvmeMiParser 생성 계약 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../04-spdmparser/design.md](../04-spdmparser/design.md) | SpdmParser 생성 계약 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../05-tcgcoreparser/design.md](../05-tcgcoreparser/design.md) | TcgCoreParser 생성 계약 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../06-tcgopalparser/design.md](../06-tcgopalparser/design.md) | TcgOpalParser 생성 계약 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../07-tcgsiisparser/design.md](../07-tcgsiisparser/design.md) | TcgSiisParser 생성 계약 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/14-documentspec/design.md](../../../01-types/14-documentspec/design.md) | 규격 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/51-structureerror/design.md](../../../01-types/51-structureerror/design.md) | 오류 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../09-resolve_profile/design.md](../09-resolve_profile/design.md) | 등록 여부 검사 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../09-resolve_profile/design.md](../09-resolve_profile/design.md) | 실제 반환·오류 대조 | 구현 완료·검증 통과 | 실제 연결 검증 전 |

## 상세 동작

1. resolve_profile(spec)를 한 번 호출해 입력과 등록 버전을 검사한다. 오류는 그대로 전달하며 파서 인스턴스를 생성하지 않는다.
2. 아래 kind 표를 위에서부터 완전 일치로 대조한다. 일치하는 클래스의 인자 없는 생성자를 한 번 호출하고 새 인스턴스를 반환한다. 같은 규격의 여러 버전은 같은 클래스 종류를 사용한다.

| kind | 반환 클래스 |
| --- | --- |
| nvme_base | NvmeBaseParser |
| nvm_command | NvmCommandParser |
| nvme_mi | NvmeMiParser |
| spdm | SpdmParser |
| tcg_core | TcgCoreParser |
| tcg_opal | TcgOpalParser |
| tcg_siis | TcgSiisParser |

3. 일치가 없으면 StructureError("INVALID_INPUT",{path:"spec",reason:"PARSER_SPEC"})로 종료한다. 파일명·표 모양·페이지 문구로 종류나 버전을 자동 추측하거나 다른 값으로 대체하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| select_parser-01 | 7개 규격 종류의 모든 등록 버전 | 정확한 클래스와 새 인스턴스, resolve_profile 1회 | 등록 목록 전체와 호출 순서를 대조한다. |
| select_parser-02 | NVMe 1.3d·미등록 버전·알 수 없는 kind·초안 | INVALID_INPUT; 파서 생성 없음 | 실패 입력과 호출 관찰을 사용한다. |
| select_parser-03 | NVMe 1.4와 2.0 이후 등록판 | 모두 NvmeBaseParser, 개별 spec.version 보존 | 다른 버전을 번갈아 선택해 종류·입력 불변을 확인한다. |
