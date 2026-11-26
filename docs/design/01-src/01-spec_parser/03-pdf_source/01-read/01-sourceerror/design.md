# SourceError 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 클래스
- 이름: `SourceError`
- 구현 위치: [../../../../../../../src/spec_parser/pdf_source/read.py](../../../../../../../src/spec_parser/pdf_source/read.py)
- 역할: code·details로 전달하는 SourceError 예외
- 직접 구현하는 범위: Exception 상속 선언과 code·details 속성 계약.
- 하위가 담당하는 범위: __init__의 초기화.

## 참조 계약

- [../../../01-types/01-jsonvalue/design.md](../../../01-types/01-jsonvalue/design.md): details의 JSON 값.

## 사용 조건과 보장

- 사용 전 조건: code와 비밀값 없는 details를 제공한다.
- 정상 완료 시 보장: Exception 메시지는 code이며 공개 속성에서 원인을 읽을 수 있다.
- 실패 시 보장: 외부 상태를 변경하지 않는다.
- 사용자 책임: 발생 동작의 오류 코드·상세 계약에 따라 생성하고 message 문자열로 분기하지 않는다.

## 선언·상속

```python
class SourceError(Exception):
    code: str
    details: dict[str, JsonValue]
```

Exception의 전파·args·문자열 표현을 상속하고 __init__만 직접 구현한다.

## 속성·공유 상태

- `code: str`: 인스턴스별 실패 코드. 허용 코드: `INVALID_INPUT / SOURCE_OPEN / SOURCE_FORMAT`.
- `details: dict[str, JsonValue]`: 인스턴스별 원인·경로·근거. 인증 값·비밀 헤더를 넣지 않는다.
- 두 속성은 [01-__init__/design.md](01-__init__/design.md)에서 인자를 그대로 저장한다. 생성 이후 호출자는 읽기만 하며 생성자가 복사하지 않은 details도 변경하지 않는다. 클래스 공유 상태·파일 자원은 없다.

인자 조건 위반의 details는 `{}`이고 파일 접근·PDF 처리 예외는 `{"reason": type(exc).__name__}`다. 원문 읽기의 코드 허용 목록과 렌더링의 개별 실패 Issue는 구분한다.

## 생성·사용·종료

- 생성자: [01-__init__/design.md](01-__init__/design.md). code·details를 모두 제공한다.
- 준비 완료 조건: 두 속성과 Exception.args=(code,) 초기화.
- 상태 변화: 생성 후 원인을 변경하지 않고 발생·전달한다.
- 종료·실패 시 보장: 열린 자원 없이 값으로 관리한다.

## 공개 인터페이스

| 이름 | 형태 | 역할·사용법 요약 | 계약을 정의한 설계서 |
| --- | --- | --- | --- |
| __init__ | 인스턴스 메서드 | 오류 코드·상세 초기화 | [01-__init__/design.md](01-__init__/design.md) |
| code·details | 인스턴스 속성 | 원인 확인·공개 오류 변환 | [design.md](design.md) |

## 하위 설계

| 번호·이름 | 종류 | 담당 범위 | 설계서 | 구현 위치 |
| --- | --- | --- | --- | --- |
| 01 `SourceError.__init__` | 메서드 | 예외 메시지와 인스턴스 속성 초기화 | [01-__init__/design.md](01-__init__/design.md) | [../../../../../../../src/spec_parser/pdf_source/read.py](../../../../../../../src/spec_parser/pdf_source/read.py) |

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| `spec_parser.types.JsonValue`: [../../../01-types/01-jsonvalue/design.md](../../../01-types/01-jsonvalue/design.md) | JSON으로 표현할 수 있는 재귀 값 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |

구현 착수를 위해 사용 대상 전체의 구현 완료를 기다리지 않는다. 계약·선언으로 독립 구현하고 실제 연결 검증 시 필요한 구현만 준비한다. 문서 번호는 착수·호출 순서가 아니다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| EX-01 상속·속성 | 유효 code·details | Exception으로 포착·속성 동일·str=code | 상속 및 생성·포착 결과 대조 |
| EX-02 인스턴스 독립 | 서로 다른 두 오류 | code·details를 클래스 상태로 공유하지 않음 | 인스턴스 속성 대조 |
