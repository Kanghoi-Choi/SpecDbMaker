# spec_parser.structure.spdm_tables.responder_start 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.spdm_tables.responder_start`
- 구현 위치: [../../../../../../../src/spec_parser/structure/spdm_tables.py](../../../../../../../src/spec_parser/structure/spdm_tables.py)
- 동작: Responder 기능 표가 바이트 0의 처음 세 비트와 해당 역할의 설명으로 시작하는지 본다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md)의 Python 3.12 가상환경을 사용한다. 가시 쪽의 길이와 좌표 단위는 포인트다.

## 참조 계약

- [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md)의 `TableContent`의 원문 위치와 자료 구조를 참조한다.
- [../06-_fields/design.md](../06-_fields/design.md)에 따라 병합이나 미판독이 없는 표의 원문과 표시 문자열을 공백 외의 순서까지 대조한다.

## 사용 조건과 보장

- 사용 전 조건: 기능 표의 첫 구획을 전달한다.
- 정상 완료 시 보장: 응답자 기능의 첫 세 비트와 설명이 맞을 때 참이다.
- 실패 시 보장: 요청자 표나 다른 행은 거짓이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 판정 범위 밖의 원래 후보와 검수 근거를 유지한다.

## 호출 정의

```python
def responder_start(table: TableContent) -> bool:
    ...
```

암묵적인 수신 객체가 없다. 인자는 선언한 순서에 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `table`
  - 타입: `TableContent`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 머리행과 칸별 원문을 포함하는 표

## 반환값

- 정확한 타입: `bool`
- 응답자 기능의 첫 세 비트와 설명이 맞을 때 참이다.
- 요청자 표나 다른 행은 거짓이다.

## 상태·외부 변화

입력과 그 내부 객체를 변경하지 않는다. 호출별 지역 자료만 만들며 파일·네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md) | `TableContent`의 원문 위치와 자료 구조 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../06-_fields/design.md](../06-_fields/design.md) | 병합이나 미판독이 없는 표의 원문과 표시 문자열을 공백 외의 순서까지 대조한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../06-_fields/design.md](../06-_fields/design.md) | 병합이나 미판독이 없는 표의 원문과 표시 문자열을 공백 외의 순서까지 대조한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. Byte, Bit, Field, Value 아래 세 행이 바이트 0의 비트 0, 1, 2인지 확인한다.
2. 필드가 CACHE_CAP, CERT_CAP, CHAL_CAP 순이고 각 설명이 If set, 다음 the 유무와 상관없이 Responder shall로 시작해야 한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| responder_start-01 정상 | 응답자 바이트 0 비트 0~2 | 참 | 세 설명과 초기 비트 번호를 대조한다. |
| responder_start-02 보류 | Requester로 바뀐 설명 또는 직전 표의 끝 행 | 거짓 | 첫 열과 역할을 바꾼다. |
