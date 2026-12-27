# spec_parser.structure.compose._timing_run 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._timing_run`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 시간표 값의 밑과 위첨자, 식의 실제 공백 및 설명 안의 아래첨자를 인쇄 순서로 보존한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md)의 Python 3.12 가상환경을 사용한다. 가시 쪽의 길이와 좌표 단위는 포인트다.

## 참조 계약

- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char`의 원문 위치와 자료 구조를 참조한다.
- [../../../01-types/57-textrun/design.md](../../../01-types/57-textrun/design.md)의 `TextRun`의 원문 위치와 자료 구조를 참조한다.
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 표현식의 원문 문자와 한 줄의 위치를 참조한다.
- [../../../01-types/18-textmap/design.md](../../../01-types/18-textmap/design.md)의 표시 글자와 원문 위치의 대응을 참조한다.
- [../55-_script_cell/design.md](../55-_script_cell/design.md)에 따라 같은 셀에서 원문 순서와 행 위치가 맞으면 밑과 첨자를 각각 별도 조각으로 읽는다.
- [../54-_script_text/design.md](../54-_script_text/design.md)에 따라 글자 위치를 조각마다 보존하며 지수와 밑을 연속된 십진수로 붙이지 않는다.
- [../14-_source_sequence/design.md](../14-_source_sequence/design.md)에 따라 같은 페이지에서 원문 문자 번호가 끊김 없이 순서대로 이어지는지 확인한다.

## 사용 조건과 보장

- 사용 전 조건: 확인한 시간표 안의 단일 칸에서 열 번호와 원문 문자를 전달한다.
- 정상 완료 시 보장: 확인한 시간식의 원문 순서와 위치, 첨자를 보존한 표시 및 매핑을 반환한다.
- 실패 시 보장: 식·위치가 불분명하면 None을 반환하고 기존 칸 판독을 유지한다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 판정 범위 밖의 원래 후보와 검수 근거를 유지한다.

## 호출 정의

```python
def _timing_run(number: int, column: int, chars: tuple[Char, ...]) -> TextRun | None:
    ...
```

암묵적인 수신 객체가 없다. 인자는 선언한 순서에 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `number`
  - 타입: `int`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 문자가 속한 실제 쪽 번호
- `column`
  - 타입: `int`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 0부터 센 칸의 열 번호
- `chars`
  - 타입: `tuple[Char, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 원문 번호와 위치를 가진 문자. 공백도 포함한다.

## 반환값

- 정확한 타입: `TextRun | None`
- 확인한 시간식의 원문 순서와 위치, 첨자를 보존한 표시 및 매핑을 반환한다.
- 식·위치가 불분명하면 None을 반환하고 기존 칸 판독을 유지한다.

## 상태·외부 변화

입력과 그 내부 객체를 변경하지 않는다. 호출별 지역 자료만 만들며 파일·네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char`의 원문 위치와 자료 구조 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/57-textrun/design.md](../../../01-types/57-textrun/design.md) | `TextRun`의 원문 위치와 자료 구조 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | 표현식의 원문 문자와 한 줄의 위치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/18-textmap/design.md](../../../01-types/18-textmap/design.md) | 표시 글자와 원문 위치의 대응 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../55-_script_cell/design.md](../55-_script_cell/design.md) | 같은 셀에서 원문 순서와 행 위치가 맞으면 밑과 첨자를 각각 별도 조각으로 읽는다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../55-_script_cell/design.md](../55-_script_cell/design.md) | 같은 셀에서 원문 순서와 행 위치가 맞으면 밑과 첨자를 각각 별도 조각으로 읽는다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../54-_script_text/design.md](../54-_script_text/design.md) | 글자 위치를 조각마다 보존하며 지수와 밑을 연속된 십진수로 붙이지 않는다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../54-_script_text/design.md](../54-_script_text/design.md) | 글자 위치를 조각마다 보존하며 지수와 밑을 연속된 십진수로 붙이지 않는다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 같은 페이지에서 원문 문자 번호가 끊김 없이 순서대로 이어지는지 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 같은 페이지에서 원문 문자 번호가 끊김 없이 순서대로 이어지는지 확인한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 쪽 내부 원문 ID 순으로 정렬해 인자에 지정한 쪽과의 일치, 연속성, 회전 없음과 한 글자씩임을 확인한다. 매개변수·설명에서 WTMax가 있으면 아래첨자의 실제 위치를 대조한다.
2. 세 번째 열은 글자 왼끝이 증가해야 한다. 2 뒤 CTExponent 또는 RDTExponent는 ArialMT 7.5의 밑과 간격 2~2.2, 일관된 작은 글자 줄이 필요하다. ArialMT 6.225의 상승 2.3~2.5 또는 Consolas 5.2912의 상승 1.3~1.5를 확인한다.
3. 밑과 지수는 두 조각으로 나누고 사이에 합성 공백을 둔다. RTT+ST1, RTT+CT와 WTMax의 (RDT*RDTM)-RTT는 세로 차이 1.5 이내에서 원문 공백을 그대로 사용한다. 각 글자를 원문 위치에 대응시킨다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| _timing_run-01 정상 | 두 글꼴의 지수, WTMax와 공백이 다른 식 | 밑 다음 지수, 실제 아래첨자와 공백 | 위치와 조각 ID, 합성 공백의 매핑을 확인한다. |
| _timing_run-02 보류 | 다른 열, 어긋난 기준선, 불연속 문자 | None | 한 글자 위치와 ID를 바꾼다. |
