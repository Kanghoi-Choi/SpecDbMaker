# spec_parser.structure.compose._controller_note 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._controller_note`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: Identify Controller의 지원 약호와 복구 수준에 붙은 주 번호를 원문 순서로 보존한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다. 가시 쪽의 좌표와 거리는 포인트 단위다.

## 참조 계약

- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 `Line` 계약을 따른다.
- [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md)의 `Cell` 계약을 따른다.
- [../14-_source_sequence/design.md](../14-_source_sequence/design.md)에 따라 같은 쪽의 원문 문자 ID가 연속적인지 확인한다.
- [../109-_raised_digit/design.md](../109-_raised_digit/design.md)에 따라 앞글자와 공백 사이에서 위로 올라간 숫자를 확인한다.
- [../110-_header_text/design.md](../110-_header_text/design.md)에 따라 숫자와 앞뒤 원문을 나누고 문자 매핑을 작성한다.

## 사용 조건과 보장

- 사용 전 조건: Identify Controller의 다섯 열과 Disc 머리 또는 같은 표의 복구 수준 안표를 확인했다.
- 정상 완료 시 보장: 약호나 복구 수준 설명의 주 번호와 공백을 원래 순서로 놓은 칸을 반환한다.
- 실패 시 보장: 문자나 글꼴·간격 및 위치가 맞지 않으면 원래 칸을 반환한다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 근거가 부족하면 원래 자료와 지적을 유지한다.

## 호출 정의

```python
def _controller_note(cell: Cell, lines: tuple[Line, ...], levels: bool) -> Cell:
    ...
```

암묵적인 수신 객체는 없다. 매개변수는 선언 순서대로 사용하며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `cell`
  - 타입: `Cell`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: Disc 열 또는 복구 수준 안표의 설명 한 칸이다.
- `lines`
  - 타입: `tuple[Line, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 칸에 최초로 배정된 두 줄을 읽은 순서대로 전달한다.
- `levels`
  - 타입: `bool`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: Read Recovery Levels Supported 비트 설명이면 참, 바깥 Disc 열이면 거짓이다.

## 반환값

- 정확한 타입: `Cell`
- 약호나 복구 수준 설명의 주 번호와 공백을 원래 순서로 놓은 칸을 반환한다.
- 문자나 글꼴·간격 및 위치가 맞지 않으면 원래 칸을 반환한다.

## 상태·외부 변화

입력과 하위 객체를 변경하지 않는다. 호출별 지역 자료만 사용하고 외부에 저장하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 같은 쪽의 원문 문자 ID가 연속적인지 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 같은 쪽의 원문 문자 ID가 연속적인지 확인한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |
| [../109-_raised_digit/design.md](../109-_raised_digit/design.md) | 앞글자와 공백 사이에서 위로 올라간 숫자를 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../109-_raised_digit/design.md](../109-_raised_digit/design.md) | 앞글자와 공백 사이에서 위로 올라간 숫자를 확인한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |
| [../110-_header_text/design.md](../110-_header_text/design.md) | 숫자와 앞뒤 원문을 나누고 문자 매핑을 작성한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../110-_header_text/design.md](../110-_header_text/design.md) | 숫자와 앞뒤 원문을 나누고 문자 매핑을 작성한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |

## 상세 동작

1. 머리행이나 병합·중첩 칸을 제외한다. Disc 열의 O·M과 3~5번 주 또는 RRL15·RRL4 설명과 1번 주가 별개 수평 줄 두 개로 나온 경우만 본다.
2. 같은 쪽의 문자 번호, 서체, 원문 조각과 대응하는지 확인한다. 끝 글자와 공백 사이에서 솟은 숫자 하나를 원래 문자 순서에 넣어 전체 연속 여부를 확인한다.
3. 정확한 번호 위치와 마지막 공백을 서로 다른 조각으로 구성하고 본문과 문자 매핑을 함께 바꾼다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| controller-note-01 정상 | O 뒤의 4, M 뒤의 3과 Read Recovery Level 15 뒤의 주 1 | 문자 번호와 같은 순서로 마지막 공백 앞에 숫자를 놓는다. | 원문 좌표·문자 ID·본문과 매핑을 대조한다. |
| controller-note-02 경계·실패 | 다른 열·비정상 크기·누락된 문자·일반 숫자 | 기존 칸을 반환한다. | 표시 방향·번호·거리를 각각 바꿔 확인한다. |
