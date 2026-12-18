# _header_cell 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._header_cell`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 머리행의 다른 줄로 빠진 위첨자 숫자를 원래 글자 사이로 되돌린다.
- 호출 형태: 모듈 내부 일반 함수
- 실행 형태: 동기 일반 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다.

## 참조 계약

- [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md)의 표의 머리글과 원문 조각 계약을 따른다.
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 줄의 글자 크기·본문·방향과 위치 계약을 따른다.
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 문자의 번호·영역·방향·크기와 글꼴 계약을 따른다.
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 원문 쪽·위치와 문자 순서 계약을 따른다.
- [../../../01-types/57-textrun/design.md](../../../01-types/57-textrun/design.md)의 본문과 조각·문자 매핑 계약을 따른다.
- [../14-_source_sequence/design.md](../14-_source_sequence/design.md)의 같은 쪽의 연속된 원문 번호 확인 계약을 따른다.
- [../109-_raised_digit/design.md](../109-_raised_digit/design.md)의 위첨자와 앞뒤 문자 대조 계약을 따른다.
- [../110-_header_text/design.md](../110-_header_text/design.md)의 머리글 조각·매핑 작성 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 표의 머리행 판정을 끝냈다.
- 정상 완료 시 보장: 숫자 위치가 원문과 맞는 경우에만 텍스트·조각·매핑을 함께 복원한다.
- 실패 시 보장: 입력을 수정하지 않는다. 계약 위반 등 예기치 않은 예외는 호출자에게 전달한다.
- 호출자 책임: 머리행에만 적용하고 이후 반복 머리행의 원문도 확인한다.

## 호출 정의

```python
def _header_cell(cell: Cell, lines: tuple[Line, ...]) -> Cell:
    ...
```

## 매개변수

### 필수 매개변수

- `cell`
  - 타입: `Cell`
  - 전달 방식: 위치 또는 이름
  - 의미: 머리행의 칸
  - 제약: 기존 방식으로 판독한 결과다.
- `lines`
  - 타입: `tuple[Line, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미: 같은 칸의 줄
  - 제약: 문자 배정 직후 해당 칸에 만든 줄을 순서대로 준다.

## 반환값

복원한 Cell이며 조건을 충족하지 못하면 전달받은 칸을 그대로 반환한다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md) | 표의 머리글과 원문 조각 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | 줄의 글자 크기·본문·방향과 위치 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | 문자의 번호·영역·방향·크기와 글꼴 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | 원문 쪽·위치와 문자 순서 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/57-textrun/design.md](../../../01-types/57-textrun/design.md) | 본문과 조각·문자 매핑 | 계약·선언 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 같은 쪽의 연속된 원문 번호 확인 | 계약·선언 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 호출 결과 대조 | 구현 완료·개별 검증 통과 | 연결 검증 전 |
| [../109-_raised_digit/design.md](../109-_raised_digit/design.md) | 위첨자와 앞뒤 문자 대조 | 계약·선언 | 구현 착수 전 |
| [../109-_raised_digit/design.md](../109-_raised_digit/design.md) | 호출 결과 대조 | 구현 완료·개별 검증 통과 | 연결 검증 전 |
| [../110-_header_text/design.md](../110-_header_text/design.md) | 머리글 조각·매핑 작성 | 계약·선언 | 구현 착수 전 |
| [../110-_header_text/design.md](../110-_header_text/design.md) | 호출 결과 대조 | 구현 완료·개별 검증 통과 | 연결 검증 전 |

## 상세 동작

1. 읽힌 칸으로 하위 표가 없고 두 줄 이상이어야 한다. 조각이 처음 추출한 줄과 같고 모든 줄이 같은 방향이어야 한다. 줄 안에는 합성 문자가 없어야 한다. 모든 조각이 같은 쪽의 본문이며 문자 번호와 실제 글자, 방향, 쪽이 줄과 일치해야 한다.
2. 1~9 한 글자만 있는 줄이 하나여야 한다. 나머지 줄은 모두 비공백 글자를 포함한다. 각 문자는 낱글자이고 여섯 대문자와 더하기표로 된 선택적 접두부를 제외하고 Arial-BoldMT다. 실제 공백 한 자에 한해서 같은 접두부 형식의 ArialMT도 허용한다.
3. 한 원래 줄의 문자와 그다음 공백 사이에서 원문 번호와 높이가 맞는 위첨자를 찾는다. 앞의 공백들을 제외한 마지막 글자는 영문자 또는 닫는 괄호다. 뒤 공백만 작으면 해당 공백은 칸의 마지막 문자여야 한다. 작은 공백 앞 숫자가 공백 대신 대문자 바로 뒤에 있으면 숫자를 제외한 줄은 하나이고 ASCII 대문자 1~4자와 공백 하나만 있어야 한다.
4. 숫자를 넣은 전체 칸의 문자가 연속해야 한다. 본문·원문 조각·매핑만 바꾸고 표의 구조와 상태는 유지한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| cell | 머리행 0·1·2행과 유사한 본문 번호, 불확실한 숫자 위치 | 원문 근거가 충분한 머리 칸만 복원한다. | 일반·세로·반복 머리와 본문 칸, 임의의 원문 단절 및 인접 숫자 반례를 대조한다. |
| cell-letter | 대문자와 별도 위첨자 및 작은 공백만 있는 칸, 비슷한 긴 머리글 | 첫 경우에만 모든 문자를 원문 위치순으로 복원한다. | Base 2.4의 Figure 109 첫 칸과 CSI⁸, NVM Command 1.3의 NSID², 반복 조각과 다른 칸의 순서 및 문자 범위를 확인한다. |
