# spec_parser.structure.compose._split_state 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._split_state`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 쪽 경계에서 하이픈과 대문자로 나뉜 상태 이름의 원문과 전환 문맥을 대조한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 배치 분석의 줄
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 추출한 문자
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 출력과 연결하는 원문 조각
- [../154-_paragraph_pair/design.md](../154-_paragraph_pair/design.md)의 쪽 경계 두 문단의 줄·글꼴·문자 순서와 비교용 텍스트

## 사용 조건과 보장

- 사용 전 조건: 같은 확정 절에서 두 쪽의 일반 문단이 직접 이어지며 캡션·표 추출 실패·목록·다단 경계를 제외했다.
- 정상 완료 시 보장: 문서 안의 한 줄 표기와 쪽 경계의 상태 이름, 문장 양쪽의 전환 설명이 일치하면 참이다.
- 실패 시 보장: 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.
- 호출자 책임: 입력 계약을 지키고 결과와 입력의 내부 자료를 불변으로 취급한다.

## 호출 정의

```python
def _split_state(
    left: tuple[Line, ...], right: tuple[Line, ...], width: float, forms: set[str],
) -> bool:
    ...
```

암묵적인 수신 객체와 기본값·가변 인자가 없다. 모든 인자는 위치 또는 이름으로 제공한다.

## 매개변수

### 필수 매개변수

- `left`
  - 타입: `tuple[Line, ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 앞쪽 마지막 일반 문단의 줄이다.
- `right`
  - 타입: `tuple[Line, ...]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 뒤쪽 첫 일반 문단의 줄이다.
- `width`
  - 타입: `float`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 앞쪽 너비다.
- `forms`
  - 타입: `set[str]`
  - 전달 방식: 위치 또는 이름. 선언 순서를 따른다.
  - 의미·제약: 문서 안에서 한 줄로 인쇄된 복합어나 식별자다.

## 반환값

- 정확한 타입: `bool`
- 문서 안의 한 줄 표기와 쪽 경계의 상태 이름, 문장 양쪽의 전환 설명이 일치하면 참이다.
- 근거가 하나라도 맞지 않으면 거짓이다. 예상하지 않은 내부 예외는 전달한다.

## 상태·외부 변화

입력의 내부 값까지 보존하고 지역 자료만 만든다. 파일·네트워크와 전역 상태에 영향을 주지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | `Line` 배치 분석의 줄 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 추출한 문자 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 출력과 연결하는 원문 조각 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../154-_paragraph_pair/design.md](../154-_paragraph_pair/design.md) | 쪽 경계 두 문단의 줄·글꼴·문자 순서와 비교용 텍스트 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../154-_paragraph_pair/design.md](../154-_paragraph_pair/design.md) | 호출 결과와 보류 조건 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 양쪽에 줄이 있고 `Manufactured-Inactive`가 forms에 있어야 한다. 앞쪽 맨 끝 줄은 공백과 `Manufactured-`로 끝나고 뒤쪽 맨 앞 줄은 `Inactive`와 일반 공백으로 시작한다.
2. _paragraph_pair에 양쪽 줄과 너비를 전달한다. 반환된 앞 문단은 ` transition from Manufactured to either Manufactured-`로 끝나고 뒤쪽은 `Inactive or Manufactured is Mandatory, `로 시작한다. 두 문단 모두 `Locking SP`를 포함한다.
3. 경계 두 줄의 표시와 원문 조각 문자열 및 문자 ID 나열 전체가 각각 일치해야 한다. 앞쪽 끝과 뒤쪽 시작에서 두 부분의 길이만큼 취한 문자 수와 이어 붙인 문자열은 각각 `Manufactured-`, `Inactive`의 길이와 문자열이다.
4. 두 부분의 각 문자는 수평 0도, 해당 쪽 ID, 한 글자이고 하이픈과 글꼴이 같고 크기는 0.01포인트 차이 이내여야 한다. 부분 안에서 왼쪽 좌표가 증가하고 글자 사이 간격의 절댓값은 하이픈 크기의 10% 이하다. 포함 경계 계산 오차 10⁻⁹포인트를 허용하며 모두 일치하면 참이다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _split_state-01 1~2단계 문맥 | Opal 상태 이름과 연결 문장, 독립된 문장이나 미확인 복합어 | 같은 문서의 실제 상태 이름과 전환 문구만 참 | 참조용 표기·문장 앞뒤·대소문자·쪽 순서를 각각 바꾼다. |
| _split_state-02 3~4단계 원문 | 하이픈, 여분 공백, 누락된 글자 또는 다른 쪽의 ID·서체 | 보이는 표기와 위치가 같을 때만 인정 | 글자 간격 한계, 두 쪽의 원문 표시와 조각 순서를 비교한다. |
