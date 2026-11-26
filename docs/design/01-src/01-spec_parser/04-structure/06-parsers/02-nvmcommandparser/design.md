# NvmCommandParser 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 클래스
- 이름: `NvmCommandParser`
- 구현 위치: [../../../../../../../src/spec_parser/structure/parsers.py](../../../../../../../src/spec_parser/structure/parsers.py)
- 역할: nvm_command의 등록된 정식 버전별 판독·호출 계약

- 직접 구현하는 범위: 규격 식별·공유 설정·무상태 클래스 선언.
- 하위가 담당하는 범위: parse 메서드의 처리 연결.

## 참조 계약

- [../../../01-types/56-parsingrules/design.md](../../../01-types/56-parsingrules/design.md): 불변 설정.
- [../design.md](../design.md): 계열별 상수.
- [../../../01-types/27-documentdata/design.md](../../../01-types/27-documentdata/design.md): 공통 반환값.

- [../09-resolve_profile/design.md](../09-resolve_profile/design.md): 버전별 불변 규칙·범위 조회.

## 사용 조건과 보장

- 사용 전 조건: 해당 kind·version 및 ScopePolicy 계약을 사용한다.
- 정상 완료 시 보장: 공통 DocumentData와 오류 계약을 유지한다.
- 실패 시 보장: 인스턴스·상수·원문을 변경하지 않는다.
- 사용자 책임: 파일 읽기·렌더링·저장은 공개 API의 소유 계층에서 수행한다.

## 선언·상속

```python
class NvmCommandParser:
    __slots__ = ()
    kind: ClassVar[str] = "nvm_command"
```

object만 상속한다. 공통 부모 파서의 실행 동작을 상속하지 않고 공통 함수를 조합한다. parse는 직접 선언한다.

## 속성·공유 상태

kind는 선언 시 고정한 클래스 공유 값이며 재대입하지 않는다. 인스턴스 필드는 없다. 버전·규칙·처리 범위는 parse가 resolve_profile로 조회해 지역 변수로 사용한다. 버전별 불변 규칙은 등록 목록이 소유하고, 호출 사이에 문서 상태를 저장하지 않는다.

## 생성·사용·종료

`NvmCommandParser()`로 인자 없이 생성한다. object의 기본 생성·초기화를 사용하며 직접 작성하는 __new__·__init__는 없다. 생성 즉시 사용 가능하고 종료 메서드·외부 자원은 없다. parse는 반복 호출 가능하며 호출 간 상태를 공유하지 않는다.

## 공개 인터페이스

| 이름 | 형태 | 역할·사용법 요약 | 계약을 정의한 설계서 |
| --- | --- | --- | --- |
| parse | 인스턴스 메서드 | SourceDocument·DocumentSpec·ScopePolicy → DocumentData | [01-parse/design.md](01-parse/design.md) |

## 하위 설계

| 번호·이름 | 종류 | 담당 범위 | 설계서 | 구현 위치 |
| --- | --- | --- | --- | --- |
| 01 `NvmCommandParser.parse` | 메서드 | 선택한 규격 규칙으로 배치·구성·검증을 연결한다. | [01-parse/design.md](01-parse/design.md) | [../../../../../../../src/spec_parser/structure/parsers.py](../../../../../../../src/spec_parser/structure/parsers.py) |

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/56-parsingrules/design.md](../../../01-types/56-parsingrules/design.md) | 설정 선언 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../design.md](../design.md) | 상수 선언 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/27-documentdata/design.md](../../../01-types/27-documentdata/design.md) | 결과 선언 | 계약 확정·선언 준비 | 구현 착수 전 |

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| parser-class-01 상태 | 두 인스턴스·두 문서 | kind 고정·등록 규칙 불변·다른 버전 호출 사이 문서 상태 누적 없음 | 선언과 메서드 전후 상태를 대조한다. |
