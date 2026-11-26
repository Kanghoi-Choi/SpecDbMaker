# SourceError.__init__ 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 메서드
- 이름: `SourceError.__init__`
- 구현 위치: [../../../../../../../../src/spec_parser/pdf_source/read.py](../../../../../../../../src/spec_parser/pdf_source/read.py)
- 동작: 예외 메시지와 인스턴스 속성 초기화
- 호출 형태: 인스턴스 메서드; self는 Python이 전달한다.
- 실행 형태: 동기 일반 호출.

## 참조 계약

- [../design.md](../design.md): 허용 코드·details와 상속 계약.

## 사용 조건과 보장

- 사용 전 조건: 발생 동작이 유효 code·details를 준비한다.
- 정상 완료 시 보장: 인스턴스와 Exception 메시지 초기화 완료.
- 실패 시 보장: 외부 변화 없이 생성 실패를 전파한다.
- 호출자 책임: 생성 이후 details를 변경하지 않는다.

## 호출 정의

```python
def __init__(self, code: str, details: dict[str, JsonValue]) -> None:
    ...
```

self는 생성 중인 SourceError 인스턴스다.

## 매개변수

### 필수 매개변수

- `code`: str, 위치 또는 이름, 상위 허용 오류 코드.
- `details`: dict[str, JsonValue], 위치 또는 이름, 원인·근거; 빈 사전 허용.

기본값·가변 인자는 없다. 동작 설명의 `Error(코드)` 약기는 실제 호출에서 details를 생략하라는 뜻이 아니며 추가 근거가 없으면 {}를 전달한다.

## 반환값

None. 생성 식은 Python의 객체 생성 절차에 따라 초기화된 예외 인스턴스를 돌려준다.

## 상태·외부 변화

self.code·self.details·Exception.args만 초기화한다. 파일·네트워크를 사용하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| `SourceError`: [../design.md](../design.md) | code·details로 전달하는 SourceError 예외 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |
| `spec_parser.types.JsonValue`: [../../../../01-types/01-jsonvalue/design.md](../../../../01-types/01-jsonvalue/design.md) | JSON으로 표현할 수 있는 재귀 값 | 계약 확정·선언 준비 | 이 대상의 구현 착수 전 |

구현 착수를 위해 사용 대상 전체의 구현 완료를 기다리지 않는다. 계약·선언으로 독립 구현하고 실제 연결 검증 시 필요한 구현만 준비한다. 문서 번호는 착수·호출 순서가 아니다.

## 상세 동작

1. self.code=code로 저장한다.
2. self.details=details로 저장한다.
3. super().__init__(code)를 호출한다. 인자 값을 별도로 정규화하거나 검사하지 않는다.
4. None을 반환한다. 초기화 오류는 그대로 전파한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| INIT-01 상세 동작 1~4 | 코드 한 개·details 사전 | 두 속성 동일, args=(code,), str=code | 생성·속성 관찰 |
| INIT-02 호출 정의 | details 인자 생략 | TypeError | 호출 바인딩 확인 |
