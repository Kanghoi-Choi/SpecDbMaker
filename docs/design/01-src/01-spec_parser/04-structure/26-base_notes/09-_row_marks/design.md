# spec_parser.structure.base_notes._row_marks 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.base_notes._row_marks`
- 구현 위치: [../../../../../../../src/spec_parser/structure/base_notes.py](../../../../../../../src/spec_parser/structure/base_notes.py)
- 동작: 명령·로그·지원 요건의 같은 행을 대조해 주가 붙은 원문 구간을 찾는다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다. 가시 쪽의 좌표와 거리는 포인트 단위다.

## 참조 계약

[../design.md](../design.md)의 원문 문자열·위치 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 같은 원문에서 얻은 자료를 원래 순서와 좌표로 전달한다.
- 정상 완료 시 보장: 문구 안에서 주 번호와 함께 올려 찍은 구분자를 포함한 반열린 구간들을 반환한다.
- 실패 시 보장: 행·열과 원문이 대응하지 않으면 빈 튜플이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 근거가 부족하면 원래 자료와 지적을 유지한다.

## 호출 정의

```python
def _row_marks(label: str, column: int, row: tuple[str, ...], raw: str) -> tuple[tuple[int, int], ...]:
    ...
```

암묵적인 수신 객체는 없다. 매개변수는 선언 순서대로 사용하며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `label`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: Figure 번호를 뺀 표제 본문이다.
- `column`
  - 타입: `int`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 0부터 센 읽는 열이다.
- `row`
  - 타입: `tuple[str, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 같은 행의 열별 문구로, 차지하지 않은 열은 비워 둔다.
- `raw`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 대상 칸의 실제 공백을 포함한 원문이다.

## 반환값

- 정확한 타입: `tuple[tuple[int, int], ...]`
- 문구 안에서 주 번호와 함께 올려 찍은 구분자를 포함한 반열린 구간들을 반환한다.
- 행·열과 원문이 대응하지 않으면 빈 튜플이다.

## 상태·외부 변화

입력과 하위 객체를 변경하지 않는다. 호출별 지역 자료만 사용하고 외부에 저장하지 않는다.

## 상세 동작

1. I/O 명령 opcode 여섯 열에서 0b·111 11b·11b·7Fh 뒤 Fabrics Commands의 5를 찾는다. 다섯 열에서는 0001 10b·00b·18h 뒤 Cancel의 4와 0111 11b 및 7Fh 사이 11b의 5를 찾는다.
2. Log Page Identifiers는 다섯 또는 여섯 열이며 두 번째 값이 N이다. Scope에서 02h의 Controller 뒤 1과 Namespace 뒤 2는 분리한다. 06h의 Controller / Domain / NVM subsystem 뒤 3, 4, 6은 한 구간이며 07h의 Controller / NVM subsystem은 7을 확인한다. 81h는 Sanitize Status인 행에서 NVM subsystem 뒤 1과 Namespace 뒤 2만 따로 본다.
3. Extended Discovery의 세 열에서 SUBTYPE·TREQ·PORTID·CNTLID·ASQSZ·TRSVCID 설명이 있고 오른쪽이 Used이면 가운데 Ignored 뒤 1을 확인한다.
4. 여섯 열의 지원 표에서 Keep Alive 18h의 열 2는 M 뒤 공백 및 2다. 로그 12h의 열 3은 M3,9이며 13h의 열 2·3은 M3,7이다. 1Ah의 열 2는 M6 또는 O6이다. 인쇄된 필수 여부는 그대로 둔다. 각 로그 명칭과 열의 일치도 요구한다. 번호와 쉼표의 범위를 반환한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| row-marks-01 정상 | 02h, 06h와 07h에서 Scope가 다른 세 행 | 1·2는 두 구간, 3과 4와 6은 한 구간, 7은 한 글자다. | 슬래시와 공백의 포함 여부를 대조한다. |
| row-marks-02 경계·실패 | 표시가 같아도 다른 로그 이름·식별자·지원 열 | 빈 튜플이다. | 한 행의 열 및 명칭을 교환해 거절을 확인한다. |
