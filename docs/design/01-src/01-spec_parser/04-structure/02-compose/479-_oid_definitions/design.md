# spec_parser.structure.compose._oid_definitions 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._oid_definitions`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 인증서 OID 예제의 표제와 인쇄 줄별 정의·필드·괄호의 순서를 대조한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md)의 Python 3.12 가상환경을 사용한다. 가시 쪽의 길이와 좌표 단위는 포인트다.

## 참조 계약

- [../design.md](../design.md)의 모듈 범위와 입력 불변 조건을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 굵은 제목 한 줄과 같은 높이의 조각을 합쳐 공백을 정리한 비교용 줄을 전달한다.
- 정상 완료 시 보장: 제목에 대응하는 정의와 필드·닫는 기호가 원문 양식에 맞으면 참이다.
- 실패 시 보장: 줄 일부가 없거나 다른 정의와 섞인 경우 거짓이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 판정 범위 밖의 원래 후보와 검수 근거를 유지한다.

## 호출 정의

```python
def _oid_definitions(title: str, rows: tuple[str, ...]) -> bool:
    ...
```

암묵적인 수신 객체가 없다. 인자는 선언한 순서에 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `title`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 원문에서 읽은 표제 문자열
- `rows`
  - 타입: `tuple[str, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 같은 인쇄 줄의 조각을 합치고 비교할 때만 공백을 한 칸으로 정리한 줄

## 반환값

- 정확한 타입: `bool`
- 제목에 대응하는 정의와 필드·닫는 기호가 원문 양식에 맞으면 참이다.
- 줄 일부가 없거나 다른 정의와 섞인 경우 거짓이다.

## 상태·외부 변화

입력과 그 내부 객체를 변경하지 않는다. 호출별 지역 자료만 만들며 파일·네트워크에 접근하지 않는다.

## 상세 동작

1. Definition of DMTF SPDM Extension Format은 12줄이다. 확장 선언, extnID의 id-DMTF-spdm 6, critical FALSE, extnValue를 확인하고 SEQUENCE SIZE와 선택 필드를 포함한 spdmOID 및 spdmOIDdefinition 선언을 대조한다.
2. Definition of otherName using the DMTF OID는 19줄이다. 루트와 하위 번호, DMTFOtherName 선언과 여섯 주석, 장치 정보·문자열과 제조사·제품·일련번호를 차례로 확인한다. 장치 정보 번호는 412 뒤에 바로 1이 오거나 274 뒤에 1이 올 수 있다. 마지막 UTF8String의 닫는 기호까지 필요하다.
3. Hardware identity OID format과 Mutable certificate OID format은 네 줄이며 ID의 끝은 각각 2와 5다. ABSENT와 닫는 괄호를 확인한다. 비교할 때만 두 콜론 다음의 공백 유무를 허용한다. 결과 문구를 이 함수에서 만들어 주지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _oid_definitions-01 정상 | 같은 확장 정의와 장치 번호가 서로 다른 두 판 | 참 | 선언과 참조, 괄호 순서 및 숫자열을 판마다 비교한다. |
| _oid_definitions-02 보류 | 잘린 마지막 식·틀린 OID·다른 제목 | 거짓 | 한 필드나 닫는 기호를 바꾼다. |
