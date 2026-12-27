# spec_parser.structure.base_support.separate_support 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.base_support.separate_support`
- 구현 위치: [../../../../../../../src/spec_parser/structure/base_support.py](../../../../../../../src/spec_parser/structure/base_support.py)
- 동작: 연속 번호의 서로 다른 두 지원 표와 그 끝의 주석을 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다. 가시 쪽의 좌표와 거리는 포인트 단위다.

## 참조 계약

- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md)의 `Element` 계약을 따른다.
- [../02-_support_labels/design.md](../02-_support_labels/design.md)에 따라 양옆의 세로 병합과 세 열의 지원 머리를 대조한다.

## 사용 조건과 보장

- 사용 전 조건: 같은 원문에서 얻은 자료를 원래 순서와 좌표로 전달한다.
- 정상 완료 시 보장: Fabrics와 Common I/O 지원 표가 각각 주석을 포함해 완결된 경우에만 참이다.
- 실패 시 보장: 같은 쪽이나 끊긴 표, 중복 번호 등은 거짓이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 근거가 부족하면 원래 자료와 지적을 유지한다.

## 호출 정의

```python
def separate_support(left: Element, right: Element, page: int) -> bool:
    ...
```

암묵적인 수신 객체는 없다. 매개변수는 선언 순서대로 사용하며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `left`
  - 타입: `Element`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 앞쪽의 완결된 명령 지원 표.
- `right`
  - 타입: `Element`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 다음 쪽의 완결된 다른 명령 지원 표.
- `page`
  - 타입: `int`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 앞쪽 물리 쪽 번호.

## 반환값

- 정확한 타입: `bool`
- Fabrics와 Common I/O 지원 표가 각각 주석을 포함해 완결된 경우에만 참이다.
- 같은 쪽이나 끊긴 표, 중복 번호 등은 거짓이다.

## 상태·외부 변화

입력과 하위 객체를 변경하지 않는다. 호출별 지역 자료만 사용하고 외부에 저장하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../02-_support_labels/design.md](../02-_support_labels/design.md) | 양옆의 세로 병합과 세 열의 지원 머리를 대조한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../02-_support_labels/design.md](../02-_support_labels/design.md) | 양옆의 세로 병합과 세 열의 지원 머리를 대조한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |

## 상세 동작

1. 같은 절에 속하는 서로 다른 쪽의 확인된 두 표에서 번호가 하나씩 늘어나는 표제를 대조한다.
2. 11행과 13행, 두 층의 머리와 명령별 첫 데이터, 전폭 Vendor Specific 구획과 끝의 주석을 확인한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| separate-support-01 정상 | Fabrics 뒤에 Common I/O가 다음 쪽에서 시작 | 참 | 각 쪽의 표제·행 수·주석과 지원 구분을 확인한다. |
| separate-support-02 경계·실패 | 첫 표의 마지막 명령 뒤에 반복 머리 | 거짓 | 실제 분할인 2.1·2.3·2.4의 양쪽을 대조한다. |
