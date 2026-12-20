# spec_parser.structure.compose._band_edition 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._band_edition`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: SIIS와 Opal의 꼬리말에서 규격과 판본·개정 표기가 맞는 제목과 발행일 항목을 구한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 사용 조건과 보장

- 사용 전 조건: 수평 꼬리말에서 공백을 정리하고 인쇄 번호와 저작권을 분리했다.
- 정상 완료 시 보장: 머리말과 대조할 공식 제목 및 발행일 원문 항목을 반환한다.
- 실패 시 보장: 형식이 맞지 않으면 None이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _band_edition(prefix: str, version: str, opal: bool) -> tuple[str, str] | None:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `prefix`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 인쇄 번호 앞의 공통 꼬리말
- `version`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 문서 판본
- `opal`
  - 타입: `bool`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 참은 Opal, 거짓은 SIIS를 뜻한다.

## 반환값

- 정확한 타입: `tuple[str, str] | None`
- 머리말과 대조할 공식 제목 및 발행일 원문 항목을 반환한다.
- 형식이 맞지 않으면 None이다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 상세 동작

1. 버전과 선택적 -r 뒤의 개정 번호는 각각 0이 아닌 한 자리와 점 및 십진수 두 자리로 구성한다. 세로줄로 항목을 나누고 양끝 공백을 버린다.
2. Opal의 공통 제목은 TCG Storage Security Subsystem Class다. 개정 번호가 있을 때 제목 끝에 ‘: Opal’을 붙이며 Version과 판 번호, Revision과 소수 첫째 자리까지의 개정 번호, 날짜, Published가 이어진다. 이 양식은 판본의 개정 번호가 0으로 끝날 때만 쓴다. 개정 번호가 없을 때는 제목 끝에 ‘ (SSC): Opal’을 붙이며 Version과 판 번호, 날짜, PUBLISHED가 이어진다.
3. SIIS의 제목은 TCG Storage Interface Interactions Specification (SIIS)다. Version과 판 번호, Revision과 개정 번호, 날짜, PUBLISHED로 이어진다. 개정 번호가 없으면 셋째 항목이 비고 마지막이 Published다. 개정 번호가 있으면 Version·Revision을 공백 없는 V·R로 쓰고 마지막 항목을 <PUBLISHED >로 쓰는 축약형도 허용한다.
4. 제목과 끝에서 두 번째 항목을 반환한다. 날짜와 저작권 연도의 검증은 호출 측에서 수행한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _band_edition-01 정상 | 두 계열의 개정 유무와 축약 표기 | 해당 규격 제목과 발행일을 반환한다. | 원문과 호칭, 대소문자, 날짜 항목을 확인한다. |
| _band_edition-02 차단 | 다른 판, 종류, 개정 자릿수, 제목·발행 상태·항목 수 변경 | None이다. | 양식을 교차하고 각 필드를 바꾼다. |
