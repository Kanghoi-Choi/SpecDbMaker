# spec_parser.structure.spdm_tables._measurement_rows 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.spdm_tables._measurement_rows`
- 구현 위치: [../../../../../../../src/spec_parser/structure/spdm_tables.py](../../../../../../../src/spec_parser/structure/spdm_tables.py)
- 동작: 측정 요청의 고정 오프셋과 응답의 가변 길이 뒤 서명 위치를 식별한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md)의 Python 3.12 가상환경을 사용한다. 가시 쪽의 길이와 좌표 단위는 포인트다.

## 참조 계약

- [../design.md](../design.md)의 모듈 범위와 입력 불변 조건을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 두 쪽의 머리가 같고 행마다 칸이 모두 있는 표를 제공한다.
- 정상 완료 시 보장: 측정 요청 또는 서명으로 이어지는 측정 응답 순서일 때 참이다.
- 실패 시 보장: 코드·길이·위치가 다르면 거짓이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 판정 범위 밖의 원래 후보와 검수 근거를 유지한다.

## 호출 정의

```python
def _measurement_rows(title: str, before: tuple[tuple[str, ...], ...], after: tuple[tuple[str, ...], ...]) -> bool:
    ...
```

암묵적인 수신 객체가 없다. 인자는 선언한 순서에 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `title`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 원문에서 읽은 표제 문자열
- `before`
  - 타입: `tuple[tuple[str, ...], ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 앞쪽 표의 비어 있지 않은 비교 행
- `after`
  - 타입: `tuple[tuple[str, ...], ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 뒤쪽 표의 비어 있지 않은 비교 행

## 반환값

- 정확한 타입: `bool`
- 측정 요청 또는 서명으로 이어지는 측정 응답 순서일 때 참이다.
- 코드·길이·위치가 다르면 거짓이다.

## 상태·외부 변화

입력과 그 내부 객체를 변경하지 않는다. 호출별 지역 자료만 만들며 파일·네트워크에 접근하지 않는다.

## 상세 동작

1. Offset, Field, Size(bytes), Value를 머리로 요구한다. 양쪽 모두 비교 전에 공백을 제외한다.
2. GET_MEASUREMENTS request message format은 두 쪽 각각 4행이다. SPDMVersion, RequestResponseCode, Param1, Param2, Nonce, SlotIDParam의 위치는 0,1,2,3,4,36이며 크기는 1,1,1,1,32,1이다. 0xE0 요청 코드와 속성 및 동작 설명의 시작도 확인한다.
3. Successful MEASUREMENTS response message format은 0x60 응답 코드와 11행 뒤의 2행을 확인한다. Nonce(8+L,32), OpaqueLength(40+L,2), OpaqueData(42+L,OpaqueLength)를 지나 42+L+OpaqueLength의 Signature, 크기 S와 요청 서명 설명으로 이어진다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _measurement_rows-01 정상 | Param1 다음 Param2 또는 OpaqueData 다음 Signature | 참 | 두 판의 요청과 서명 위치를 비교한다. |
| _measurement_rows-02 보류 | 요청·응답 코드 교환 또는 가변 길이 누락 | 거짓 | 표제나 필드 한 개씩 바꾼다. |
