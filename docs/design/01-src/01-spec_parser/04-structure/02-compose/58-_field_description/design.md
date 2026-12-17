# _field_description 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._field_description`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 고정 값을 지정하는 설명이 같은 쪽의 인접한 한 줄과 이어지는지 확인한다.
- 호출 형태: 모듈 내부 일반 함수
- 실행 형태: 동기 일반 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다.

## 참조 계약

- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 표식·크기·굵기·방향·영역 계약을 따른다.
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 문자와 좌표 계약을 따른다.
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 원문 쪽과 문자 순서 계약을 따른다.
- [../14-_source_sequence/design.md](../14-_source_sequence/design.md)의 같은 쪽 연속 문자 번호 확인 계약을 따른다.
- [../57-_field_example/design.md](../57-_field_example/design.md)의 문장 안의 고정 값 형식 대조 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 동일한 확정 섹션에서 이웃한 본문과 등호 줄을 골랐다.
- 정상 완료 시 보장: 고정 값 표기가 문장에 들어 있고 두 줄의 원문이 이어지는 경우에만 참이다.
- 실패 시 보장: 입력을 수정하지 않는다. 계약 위반 등 예기치 않은 예외는 호출자에게 전달한다.
- 호출자 책임: 도형·배경 경계와 단 분리 여부를 확인한다.

## 호출 정의

```python
def _field_description(line: Line, neighbor: Line, width: float) -> bool:
    ...
```

## 매개변수

### 필수 매개변수

- `line`
  - 타입: `Line`
  - 전달 방식: 위치 또는 이름
  - 의미: 수식으로 분류한 등호 줄
  - 제약: 수평 조판의 본문 후보다.
- `neighbor`
  - 타입: `Line`
  - 전달 방식: 위치 또는 이름
  - 의미: 바로 앞 또는 뒤의 문단 줄
  - 제약: 같은 쪽 같은 소속이다.
- `width`
  - 타입: `float`
  - 전달 방식: 위치 또는 이름
  - 의미: 해당 쪽의 가로 길이
  - 제약: 양수다.

## 반환값

문단으로 복원할 수 있는지를 나타내는 `bool`이다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | 표식·크기·굵기·방향·영역 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | 문자와 좌표 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | 원문 쪽과 문자 순서 | 계약·선언 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 같은 쪽 연속 문자 번호 확인 | 계약·선언 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 호출 결과 대조 | 구현 완료·개별 검증 통과 | 연결 검증 전 |
| [../57-_field_example/design.md](../57-_field_example/design.md) | 문장 안의 고정 값 형식 대조 | 계약·선언 | 구현 착수 전 |
| [../57-_field_example/design.md](../57-_field_example/design.md) | 호출 결과 대조 | 구현 완료·개별 검증 통과 | 연결 검증 전 |

## 상세 동작

1. 위쪽 좌표순으로 두 줄을 놓는다. 크기는 모두 양수이고 차이가 0.5포인트 이내다. 왼쪽 차이는 1포인트 이하이며 두 줄 사이의 간격은 0 이상 작은 크기의 절반 이하다. 등호 줄은 쪽 너비의 75% 이상이고 앞줄은 65% 이상이다.
2. 두 줄 모두 비공백이고 앞줄 마지막이 문장 종결 부호·쌍반점·쌍점이 아니며 뒤는 영문자로 시작해야 한다. 같은 쪽이고 두 줄의 원문 번호 전체가 순서대로 이어져야 한다.
3. 양쪽 모두 수평 0도·보통체이고 캡션이 아니며 원문자가 있다. 비공백 문자는 방향 0도, 줄 크기와 차이 0.5포인트 이내다. 글꼴 이름에 대소문자 무관하게 math나 symbol이 있으면 보류한다.
4. 필드 값 표기와 설명 형식을 대조한다. 등호 줄이 뒤에 있을 때만 앞줄을 추가 단서로 전달한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| field-before | 쪽의 마지막 줄 또는 두 줄에 걸친 값 지정 | 앞 문장과 원문이 이어지면 참이다. | NVMe Base 418·419쪽에서 등호와 쪽 경계의 양쪽 원문을 대조한다. |
| field-after | 이어지는 설명, 다른 소속·첨자·수식 글꼴·위치 조건의 경계 | 수식이나 분리된 줄은 보류한다. | 일반 문장과 머리말·첨자·수식 글꼴을 비교하고 줄 위치와 연속성을 바꾼다. |
