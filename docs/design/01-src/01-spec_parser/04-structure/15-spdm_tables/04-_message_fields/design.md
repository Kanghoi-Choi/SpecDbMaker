# spec_parser.structure.spdm_tables._message_fields 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.spdm_tables._message_fields`
- 구현 위치: [../../../../../../../src/spec_parser/structure/spdm_tables.py](../../../../../../../src/spec_parser/structure/spdm_tables.py)
- 동작: 요청 뒷부분, 서명 속성 또는 공통 필드의 머리와 각 행의 필드 순서를 대조한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md)의 Python 3.12 가상환경을 사용한다. 가시 쪽의 길이와 좌표 단위는 포인트다.

## 참조 계약

- [../design.md](../design.md)의 모듈 범위와 입력 불변 조건을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 칸별 공백·문자를 원문 순으로 이어서 전달한다.
- 정상 완료 시 보장: 열 순서와 내용이 허용한 메시지 구획 중 하나와 일치하면 참이다.
- 실패 시 보장: 다른 머리나 항목은 거짓이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 판정 범위 밖의 원래 후보와 검수 근거를 유지한다.

## 호출 정의

```python
def _message_fields(words: tuple[str, ...], columns: int) -> bool:
    ...
```

암묵적인 수신 객체가 없다. 인자는 선언한 순서에 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `words`
  - 타입: `tuple[str, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 한 칸의 원문은 인쇄 줄 사이에 공백을 넣지 않는다. 모든 행은 같은 열 수로 채운다.
- `columns`
  - 타입: `int`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 3, 4 또는 5인 머리행의 칸 수

## 반환값

- 정확한 타입: `bool`
- 열 순서와 내용이 허용한 메시지 구획 중 하나와 일치하면 참이다.
- 다른 머리나 항목은 거짓이다.

## 상태·외부 변화

입력과 그 내부 객체를 변경하지 않는다. 호출별 지역 자료만 만들며 파일·네트워크에 접근하지 않는다.

## 상세 동작

1. 각 행 마지막 설명을 제외한 값을 순서대로 묶는다. 세 열은 Bits·Value·Description이며 0/1, 0/0, [7:1]/Reserved와 서명 설명 두 개 및 마지막 Reserved를 대조한다.
2. 네 열은 Offset·Field·Size(bytes)·Value다. 3·Param2·1, 4·Nonce·32, 36·SlotIDParam·1을 요구한다. 첫 설명은 Measurement operation.으로 시작하고 다음 설명에는 GET_MEASUREMENTS가 있다.
3. 다섯 열은 Byte·Bits·Length(bits)·Field·Description이다. 앞부분은 0·[7:4]·4·SPDMMajorVersion, 뒷부분은 0·[3:0]·4·SPDMMinorVersion부터 1~3의 [7:0]·8과 RequestResponseCode, Param1, Param2를 거쳐 4·See thedescription.·Variable·SPDMmessagepayload로 끝난다. 시작 설명의 The major version과 The minor version을 구별한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _message_fields-01 정상 | 공통 필드 두 조각과 측정 요청·속성 표 | 참 | 각기 첫 필드와 끝 필드를 대조한다. |
| _message_fields-02 보류 | 열 바꿈, 다른 이름 또는 예약값 누락 | 거짓 | 같은 열 수의 이웃 표를 넣는다. |
