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
- [../485-_controller_digit/design.md](../485-_controller_digit/design.md)에 따라 주 번호와 뒤따르는 공백의 기준선을 서체 및 크기에 따라 확인한다.
- [../54-_script_text/design.md](../54-_script_text/design.md)에 따라 주 번호와 끝 공백을 분리한 원문 조각과 문자 매핑을 작성한다.

## 사용 조건과 보장

- 사용 전 조건: Identify Controller의 실제 열 이름과 해당 바이트 또는 표제 없는 단일 CTRATT 행, 복구 수준 안표를 구별했다.
- 정상 완료 시 보장: 약호나 복구 수준 설명의 주 번호와 공백을 원래 순서로 놓은 칸을 반환한다.
- 실패 시 보장: 문자나 글꼴·간격 및 위치가 맞지 않으면 원래 칸을 반환한다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 근거가 부족하면 원래 자료와 지적을 유지한다.

## 호출 정의

```python
def _controller_note(cell: Cell, lines: tuple[Line, ...], levels: bool, field: str) -> Cell:
    ...
```

암묵적인 수신 객체는 없다. 매개변수는 선언 순서대로 사용하며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `cell`
  - 타입: `Cell`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 지원 열 이름이나 약호 또는 복구 수준 안표의 설명 한 칸이다.
- `lines`
  - 타입: `tuple[Line, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 숫자가 별도 줄로 검출된 최초 두세 줄이다.
- `levels`
  - 타입: `bool`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: Read Recovery Levels Supported 비트 설명이면 참, 지원 열이면 거짓이다.
- `field`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 해당 행 첫 칸의 양끝 공백을 뺀 열 이름·바이트 또는 비트 번호다. 찾지 못하면 빈 문자열이다.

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
| [../485-_controller_digit/design.md](../485-_controller_digit/design.md) | 주 번호와 뒤따르는 공백의 기준선을 서체 및 크기에 따라 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../485-_controller_digit/design.md](../485-_controller_digit/design.md) | 주 번호와 뒤따르는 공백의 기준선을 서체 및 크기에 따라 확인한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |
| [../54-_script_text/design.md](../54-_script_text/design.md) | 주 번호와 끝 공백을 분리한 원문 조각과 문자 매핑을 작성한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../54-_script_text/design.md](../54-_script_text/design.md) | 주 번호와 끝 공백을 분리한 원문 조각과 문자 매핑을 작성한다. | 구현 완료·필수 검증 통과 | 연결 검증 전 |

## 상세 동작

1. 병합·중첩 칸을 제외한다. 수평 줄의 문자 ID·서체·위치·원문 조각이 서로 대응하고 번호만 첫 줄, 본문과 공백은 한 줄 또는 따로여야 한다.
2. ID 순서가 연속되고 끝 글자와 공백 사이의 숫자가 위첨자일 때만 열별 표시를 확인한다. Bytes의 Disc에는 주 1, 23:04·63:24에는 Disc의 O와 주 5, 99:96에는 O와 주 4, 259에는 M과 주 3을 확인한다. 99:96 단독 행이면 작은 끝 공백까지 요구한다. 1795:1792·1799:1796·1801:1800·1802·1803·1805:1804에는 I/O·Admin의 M과 주 2, 1807에는 Disc까지 같은 조합을 허용한다.
3. 복구 수준 안표의 실제 비트 번호와 대조해 15의 Fast Fail과 4의 Default 뒤 주 1만 허용한다. 수준 번호 다음에 대시가 있는 문구와 괄호 속 약호가 있는 문구를 구분한다.
4. 숫자와 공백을 별도 조각으로 두고 입력한 문자 그대로의 텍스트와 매핑을 돌려준다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| controller-note-01 정상 | Disc 머리, O 뒤의 주 4·5, M 뒤의 주 2·3, 두 형태의 Read Recovery Level 주 1 | 번호가 본문과 마지막 공백 사이에 놓인다. | 서체가 다른 공백·작은 공백·실제 열별로 원문 ID와 매핑을 확인한다. |
| controller-note-02 경계·실패 | 다른 열·비정상 크기·누락된 문자·일반 숫자 | 기존 칸을 반환한다. | 표시 방향·번호·거리를 각각 바꿔 확인한다. |
