# spec_parser.structure.spdm_tables.attribute_turn 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.spdm_tables.attribute_turn`
- 구현 위치: [../../../../../../../src/spec_parser/structure/spdm_tables.py](../../../../../../../src/spec_parser/structure/spdm_tables.py)
- 동작: 요청 뒤의 속성 표제가 바로 다음 쪽의 세 열과 비트 값에 대응하는지 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md)의 Python 3.12 가상환경을 사용한다. 가시 쪽의 길이와 좌표 단위는 포인트다.

## 참조 계약

- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md)의 `Element`의 원문 위치와 자료 구조를 참조한다.
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)의 `LayoutPage`의 원문 위치와 자료 구조를 참조한다.
- [../06-_fields/design.md](../06-_fields/design.md)에 따라 병합이나 미판독이 없는 표의 원문과 표시 문자열을 공백 외의 순서까지 대조한다.
- [../07-_page_columns/design.md](../07-_page_columns/design.md)에 따라 반복 머리글과 셀별 인용이 인쇄 격자 안의 원문과 같은 경우에만 실제 가로 위치를 돌려준다.

## 사용 조건과 보장

- 사용 전 조건: 앞 표의 끝에 붙은 표제 한 줄과 여백 번호를 확인한 뒤 호출한다.
- 정상 완료 시 보장: 측정 요청 속성 표제와 다음 쪽 첫 표가 대응하면 참이다.
- 실패 시 보장: 별도 표제나 중간 문구 등 충돌이 있으면 거짓이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 판정 범위 밖의 원래 후보와 검수 근거를 유지한다.

## 호출 정의

```python
def attribute_turn(source: Element, target: Element, first: LayoutPage, last: LayoutPage) -> bool:
    ...
```

암묵적인 수신 객체가 없다. 인자는 선언한 순서에 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `source`
  - 타입: `Element`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 바로 앞에 있는 원래 표
- `target`
  - 타입: `Element`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 표제를 받을 수 있는 다음 표
- `first`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 연결 경계의 앞쪽 배치
- `last`
  - 타입: `LayoutPage`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 바로 이어지는 뒷쪽 배치

## 반환값

- 정확한 타입: `bool`
- 측정 요청 속성 표제와 다음 쪽 첫 표가 대응하면 참이다.
- 별도 표제나 중간 문구 등 충돌이 있으면 거짓이다.

## 상태·외부 변화

입력과 그 내부 객체를 변경하지 않는다. 호출별 지역 자료만 만들며 파일·네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md) | `Element`의 원문 위치와 자료 구조 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | `LayoutPage`의 원문 위치와 자료 구조 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../06-_fields/design.md](../06-_fields/design.md) | 병합이나 미판독이 없는 표의 원문과 표시 문자열을 공백 외의 순서까지 대조한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../06-_fields/design.md](../06-_fields/design.md) | 병합이나 미판독이 없는 표의 원문과 표시 문자열을 공백 외의 순서까지 대조한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../07-_page_columns/design.md](../07-_page_columns/design.md) | 반복 머리글과 셀별 인용이 인쇄 격자 안의 원문과 같은 경우에만 실제 가로 위치를 돌려준다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../07-_page_columns/design.md](../07-_page_columns/design.md) | 반복 머리글과 셀별 인용이 인쇄 격자 안의 원문과 같은 경우에만 실제 가로 위치를 돌려준다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 연속된 두 쪽과 동일한 확정 대상 절에서 GET_MEASUREMENTS request attributes가 앞에만 있어야 한다. 병합·참조·미확정 또는 뒤쪽 텍스트 매핑이 있으면 거부한다.
2. 앞 표는 요청의 Param2·Nonce·SlotIDParam 행, 뒤쪽은 Bits·Value·Description과 0/1, 0/0, [7:1]/Reserved 순서다. 첫 설명은 응답자의 서명 생성 가능 조건이다.
3. 앞쪽 끝의 세 자리 여백 번호 다음에 뒤쪽 첫 번호가 이어지고 앞 표제는 쪽 높이의 60% 이후, 다음 표는 20% 이내에서 시작해 첫 여백 번호 전에 끝나야 한다. 사이 본문을 허용하지 않는다.
4. 두 쪽 인쇄 열과 칸별 원문을 확인하고 뒷표 머리의 시작 문자가 그 쪽의 0번인지 본다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| attribute_turn-01 정상 | 요청 표 아래 제목과 다음 쪽 서명 속성 | 참 | 4열에서 3열로 바뀌는 지점과 0번 문자를 확인한다. |
| attribute_turn-02 보류 | 중간 문단, 별도 표제, 속성 순서 바꿈 | 거짓 | 요소 소속·표제·여백 번호를 바꾼다. |
