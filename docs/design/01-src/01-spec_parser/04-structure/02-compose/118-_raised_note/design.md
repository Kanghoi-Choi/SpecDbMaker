# _raised_note 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._raised_note`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 표 본문의 명칭 끝에 올라간 번호를 원문 순서로 복원한다.
- 호출 형태: 모듈 내부 일반 함수
- 실행 형태: 동기 일반 호출
- 분해 검토: 명칭 판정은 별도 함수로 분리했다. 나머지는 같은 문자 순서에서 정한 번호 경계와 줄 배치를 위치 검사·매핑·원문 대조에 함께 쓰므로 한 곳에 둔다.

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다.

## 참조 계약

- [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md)의 칸의 범위와 문자·원문 조각 계약을 따른다.
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 줄의 글자 크기·본문·방향과 위치 계약을 따른다.
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 문자의 번호·영역·방향·크기와 글꼴 계약을 따른다.
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 원문 쪽·위치와 문자 순서 계약을 따른다.
- [../../../01-types/57-textrun/design.md](../../../01-types/57-textrun/design.md)의 본문 조각과 문자 매핑 계약을 따른다.
- [../14-_source_sequence/design.md](../14-_source_sequence/design.md)의 같은 쪽의 연속된 문자 번호 확인 계약을 따른다.
- [../24-_join_content/design.md](../24-_join_content/design.md)의 본문의 줄 경계와 합성 공백 확인 계약을 따른다.
- [../54-_script_text/design.md](../54-_script_text/design.md)의 다른 높이의 번호와 원문 매핑 구성 계약을 따른다.
- [../117-_note_label/design.md](../117-_note_label/design.md)의 영문 명칭 및 짧은 표기의 열 대조 계약을 따른다.
- [../488-_cns_sentence/design.md](../488-_cns_sentence/design.md)의 CNS 값과 설명의 대조 조건을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 표 후보를 읽은 쪽이며 바깥 표에 머리행이 있다.
- 정상 완료 시 보장: 본문과 위첨자 원문이 맞을 때만 글자 순서와 원문 조각·매핑을 바꾼다. 불확실하면 원래 칸을 돌려준다.
- 실패 시 보장: 입력을 수정하지 않는다. 계약 위반 등 예기치 않은 예외는 호출자에게 전달한다.
- 호출자 책임: 셀 위치와 머리행은 유지한다. 번호의 의미나 관련 각주는 별도 검토에 남긴다.

## 호출 정의

```python
def _raised_note(
    cell: Cell, lines: tuple[Line, ...], forms: set[str], headers: tuple[Cell, ...], *, cns: str = "",
) -> Cell:
    ...
```

## 매개변수

### 필수 매개변수

- `cell`
  - 타입: `Cell`
  - 전달 방식: 위치 또는 이름
  - 의미: 표의 본문 칸
  - 제약: 머리행에 속하지 않는 칸이다.
- `lines`
  - 타입: `tuple[Line, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미: 최초 판독한 줄
  - 제약: 해당 칸에 배정한 문자만으로 구성했다.
- `forms`
  - 타입: `set[str]`
  - 전달 방식: 위치 또는 이름
  - 의미: 원문 전체의 이름 표기 집합
  - 제약: 일반 셀의 줄을 연결할 때 쓴 집합과 같다.
- `headers`
  - 타입: `tuple[Cell, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미: 이 표의 머리 칸들
  - 제약: 분류 행을 구분한 뒤 머리행의 모든 칸을 전달한다.

### 선택 매개변수

- `cns`
  - 타입: `str`
  - 전달 방식: 이름 전용
  - 기본값: `""`
  - 의미·제약: NVMe Base 전체 범위에서 CNS Values 표제·열 순서를 확인한 행의 첫 칸 값이다. 나머지는 빈 문자열이다.

## 반환값

원래 칸 또는 원문 순서로 표기를 복원한 Cell이다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/21-cell/design.md](../../../01-types/21-cell/design.md) | 칸의 범위와 문자·원문 조각 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | 줄의 글자 크기·본문·방향과 위치 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | 문자의 번호·영역·방향·크기와 글꼴 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | 원문 쪽·위치와 문자 순서 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/57-textrun/design.md](../../../01-types/57-textrun/design.md) | 본문 조각과 문자 매핑 | 계약·선언 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 같은 쪽의 연속된 문자 번호 확인 | 계약·선언 | 구현 착수 전 |
| [../14-_source_sequence/design.md](../14-_source_sequence/design.md) | 호출 결과 대조 | 구현 완료·개별 검증 통과 | 연결 검증 전 |
| [../24-_join_content/design.md](../24-_join_content/design.md) | 본문의 줄 경계와 합성 공백 확인 | 계약·선언 | 구현 착수 전 |
| [../24-_join_content/design.md](../24-_join_content/design.md) | 호출 결과 대조 | 구현 완료·개별 검증 통과 | 연결 검증 전 |
| [../54-_script_text/design.md](../54-_script_text/design.md) | 다른 높이의 번호와 원문 매핑 구성 | 계약·선언 | 구현 착수 전 |
| [../54-_script_text/design.md](../54-_script_text/design.md) | 호출 결과 대조 | 구현 완료·개별 검증 통과 | 연결 검증 전 |
| [../117-_note_label/design.md](../117-_note_label/design.md) | 영문 명칭 및 짧은 표기의 열 대조 | 계약·선언 | 구현 착수 전 |
| [../117-_note_label/design.md](../117-_note_label/design.md) | 호출 결과 대조 | 구현 완료·개별 검증 통과 | 연결 검증 전 |
| [../488-_cns_sentence/design.md](../488-_cns_sentence/design.md) | CNS 값과 주 번호 대조 | 계약·선언 | 구현 착수 전 |
| [../488-_cns_sentence/design.md](../488-_cns_sentence/design.md) | CNS 설명의 원문 대조 | 구현 완료·개별 검증 통과 | 연결 검증 전 |

## 상세 동작

1. 읽을 수 있고 하위 표가 없는 칸에서 전달한 줄과 원래 내용 조각의 쪽·방향·문자 번호·문자열이 맞는지 확인한다. 비어 있는 줄과 세로 글자는 보류한다.
2. 1~99 한 개나 쉼표와 공백으로 구분한 두 개만 별도 줄 한 곳에서 찾는다. 원문 순서에서 번호가 마지막 본문 줄의 명칭 뒤에 있고 전체 문자 번호와 번호를 뺀 본문이 그대로 이어져야 한다. 번호 전 공백은 최대 한 개, 마지막 공백은 한 개다.
3. 영문 표기와 머리 칸을 대조한다. 일반 명칭이 아니어도 CNS 값이 주어진 단일 Definition 칸이면 [../488-_cns_sentence/design.md](../488-_cns_sentence/design.md)로 완전한 설명 끝의 주 번호를 확인한다. 한 문자씩 같은 크기의 ArialMT여야 한다. 여섯 대문자와 더하기표 접두부를 허용한다.
4. 마지막 본문 줄보다 번호가 글자 크기의 35~60% 높아야 한다. 크기와 같은 줄의 위 좌표는 0.01포인트, 번호와 앞뒤 글자의 간격·겹침은 0.3포인트 이내로 본다. 같은 줄 안에서 본문 글자끼리의 겹침은 0.35포인트까지 허용하고 실수 오차는 10⁻⁹포인트까지 허용한다. CNS 값과 문장 양끝을 대조한 Definition의 마지막 본문 줄에 한해 공백 다음 영문 글자의 상자가 공백과 겹치는 길이는 글자 크기의 8%까지 허용한다. 주 번호의 양옆과 실제 글자 사이의 허용치는 유지한다.
5. 본문 줄, 위첨자 묶음의 시작과 끝에서 원문 조각을 나눠 위치를 남긴다. 묶음을 제외한 표시가 일반 본문 연결 결과와 완전히 같을 때만 칸을 바꾼다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| body-note | Base 188쪽의 번호 한 개 및 두 개와 다른 표의 위첨자·수식 | 원문 위치와 번호, 본문 공백과 매핑을 보존한다. | 7종 전후 원문 및 열별 차이를 대조하고 높이·간격·글꼴·문자 순서·수식 반례를 확인한다. |
