# _join_content 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.compose._join_content`
- 구현 위치: [../../../../../../../src/spec_parser/structure/compose.py](../../../../../../../src/spec_parser/structure/compose.py)
- 동작: 문장과 셀을 연결한 뒤 명칭·문헌 번호·정수 범위 내부의 합성 공백만 매핑과 함께 제거한다.
- 호출 형태: 모듈 내부 일반 함수
- 실행 형태: 동기 일반 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다.

## 참조 계약

- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)의 조립한 줄 계약을 따른다.
- [../../../01-types/57-textrun/design.md](../../../01-types/57-textrun/design.md)의 연결 결과 계약을 따른다.
- [../../../01-types/18-textmap/design.md](../../../01-types/18-textmap/design.md)의 문자 위치와 삽입 구간 계약을 따른다.
- [../../05-text/02-join_lines/design.md](../../05-text/02-join_lines/design.md)의 줄 연결과 입력 검사 계약을 따른다.
- [../23-_wrapped_token/design.md](../23-_wrapped_token/design.md)의 명칭·수치 경계 판정 계약을 따른다.
- [../61-_cut_spaces/design.md](../61-_cut_spaces/design.md)의 삽입 공백과 표시 위치 처리 계약을 따른다.
- [../80-_word_boundary/design.md](../80-_word_boundary/design.md)의 수평 줄 경계와 원문 글자 대조 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 입력은 같은 페이지에서 한 셀 또는 같은 본문 요소로 정한 줄이다.
- 정상 완료 시 보장: 원문 조각·구간은 그대로 두고 확정한 경계의 삽입 공백과 그 맵을 함께 제외한다.
- 실패 시 보장: 입력을 수정하지 않는다. 계약 위반 등 예기치 않은 예외는 호출자에게 전달한다.
- 호출자 책임: 셀 값 또는 요소의 본문과 원문 위치로 함께 사용한다.

## 호출 정의

```python
def _join_content(lines: tuple[Line, ...], forms: set[str], wrapped_ids: set[str] | None = None) -> TextRun:
    ...
```

## 매개변수

### 필수 매개변수

- `lines`
  - 타입: `tuple[Line, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미: 셀·문단·목록을 구성하는 줄
  - 제약: join_lines의 입력 규칙을 따른다. 빈 튜플을 허용한다.
- `forms`
  - 타입: `set[str]`
  - 전달 방식: 위치 또는 이름
  - 의미: 다른 줄에서 확인한 온전한 명칭
  - 제약: 방향이 확정된 원문에서 추린 복합어와 식별자를 포함한다.

### 기본값이 있는 매개변수

- `wrapped_ids`
  - 타입: `set[str] | None`
  - 전달 방식: 위치 또는 이름
  - 의미: 한 쪽에서 짝과 위치를 확인한 두 줄 배경의 비공백 문자 ID 집합
  - 기본값: 함수 정의 때 정한 불변 값 `None`
  - 제약: 생략하거나 None 또는 빈 집합을 주면 추가 확인을 하지 않는다. 한 줄의 마지막과 다음 줄의 처음이며 ID가 연속된 두 조각만 대조한다.

## 반환값

`TextRun`이다. 해당 경계가 없으면 일반 줄 연결 결과를 그대로 반환한다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | 조립한 줄 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/57-textrun/design.md](../../../01-types/57-textrun/design.md) | 연결 결과 | 계약·선언 | 구현 착수 전 |
| [../../../01-types/18-textmap/design.md](../../../01-types/18-textmap/design.md) | 문자 위치와 삽입 구간 | 계약·선언 | 구현 착수 전 |
| [../../05-text/02-join_lines/design.md](../../05-text/02-join_lines/design.md) | 줄 연결과 입력 검사 | 계약·선언 | 구현 착수 전 |
| [../../05-text/02-join_lines/design.md](../../05-text/02-join_lines/design.md) | 호출 결과 대조 | 구현 완료·개별 검증 통과 | 연결 검증 전 |
| [../23-_wrapped_token/design.md](../23-_wrapped_token/design.md) | 명칭·수치 경계 판정 | 계약·선언 | 구현 착수 전 |
| [../23-_wrapped_token/design.md](../23-_wrapped_token/design.md) | 호출 결과 대조 | 구현 완료·개별 검증 통과 | 연결 검증 전 |
| [../61-_cut_spaces/design.md](../61-_cut_spaces/design.md) | 삽입 공백과 매핑에서의 위치 제거 | 계약·선언 | 구현 착수 전 |
| [../61-_cut_spaces/design.md](../61-_cut_spaces/design.md) | 표시와 원문 위치 대조 | 구현 완료·개별 검증 통과 | 연결 검증 전 |
| [../80-_word_boundary/design.md](../80-_word_boundary/design.md) | 두 조각 사이의 실제 글자와 수평 서체·원문 순서 대조 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../80-_word_boundary/design.md](../80-_word_boundary/design.md) | 다른 필드의 글자나 실제 공백 보존 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. join_lines(lines, "content", "text")를 먼저 호출한다. StructureError 등 실패를 그대로 전한다. 두 줄 미만이거나 첫 줄이 수평 0도가 아니면 기존 결과를 반환한다.
2. 원문 줄을 문자 ID 튜플로 색인한다. 연결된 매핑을 순서대로 보며 양옆에 매핑이 있고 삽입한 한 칸인 경우만 검사한다. 앞뒤가 연속한 두 원문 조각을 가리켜야 한다. 같은 조각 내부의 삽입은 보존한다.
3. 두 원문 조각의 문자 ID 튜플에 대응하는 줄, forms와 변경 전 전체 문자열을 _wrapped_token에 전달한다. 참이면 해당 매핑 시작 위치를 제거 집합에 넣는다. 거짓이면 다음 조건을 순서대로 대조한다.
   - wrapped_ids가 비어 있지 않고 앞줄 끝이 붙임표 또는 빗금인 경우만 본다. 처음은 ASCII 대문자인 영숫자 단어와 붙임표 또는 밑줄로 이어진 둘 이상의 대문자 단어와 빗금이어야 한다. 바로 앞에 유니코드 낱말 문자·빗금·붙임표가 없어야 한다. 뒷줄은 ASCII 대문자로 시작하는 영숫자·밑줄 단어이며 그 뒤에 낱말 문자·빗금·붙임표가 없어야 한다.
   - 양쪽 줄과 두 부분을 _word_boundary에 전달해 참이고, 해당 길이만큼의 앞줄 끝·뒷줄 처음 글자 ID가 전부 wrapped_ids에 있어야 한다.
   - 붙임표의 경우 두 부분을 붙인 이름이 forms에 있어야 한다. 빗금의 경우 빗금 앞 이름과 뒷부분이 각각 forms에 있고 뒷부분은 그 이름에 `_RSP`를 붙인 값이어야 한다. 조건에 맞는 경계에서만 매핑 시작을 제거 집합에 넣는다. 전체 검사 후 집합이 비면 기존 결과를 반환한다.
4. [../61-_cut_spaces/design.md](../61-_cut_spaces/design.md)에 표시 문자열과 매핑, 앞에서 모은 제거 위치를 전달한다. 반환한 문자열과 매핑에 원래 조각을 그대로 써서 새 연결 결과를 반환한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 조립-1 | 이름 중간의 삽입 공백 두 개와 줄 안의 삽입 공백 | 줄 경계 두 곳만 제거하고 뒤 매핑을 순차 이동 | 실제 원문·출력 구간을 한 글자씩 대조한다. |
| 조립-2 | 실제 공백, 회전, 빈 입력, 구성 오류 | 기존 결과 또는 동일한 오류 전달 | join_lines와 대조하고 입력 불변을 검사한다. |
| 조립-3 | 표 안의 두 줄 필드에서 붙임표나 빗금으로 끊긴 이름과 공백이 필요한 일반 이름 | 배경·원문·형식이 맞는 두 이름에서만 삽입을 제외 | SPDM의 Pre-Shared, 요청명·응답명 쌍, Vendor ID 및 다른 응답명·누락 ID·실제 공백·다른 배경을 대조한다. |
