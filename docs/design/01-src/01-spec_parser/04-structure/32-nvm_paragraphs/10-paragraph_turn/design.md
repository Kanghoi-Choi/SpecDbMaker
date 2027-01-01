# spec_parser.structure.nvm_paragraphs.paragraph_turn 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.structure.nvm_paragraphs.paragraph_turn`이고 구현 위치는 [../../../../../../../src/spec_parser/structure/nvm_paragraphs.py](../../../../../../../src/spec_parser/structure/nvm_paragraphs.py)이다.
- 마침표에서 쪽이 바뀐 본문이 별개의 문단인지 계속되는 문단인지 확인한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)에서 한 페이지의 배치 분석 결과 계약을 따른다.
- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md)에서 파싱한 문단·그림·표 등 요소 계약을 따른다.
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)에서 배치 분석의 줄 계약을 따른다.
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)에서 가시 페이지 위치의 네 좌표 계약을 따른다.
- [../../../01-types/19-textcontent/design.md](../../../01-types/19-textcontent/design.md)에서 출력 텍스트 계약을 따른다.
- [../01-_body_rule/design.md](../01-_body_rule/design.md)에서 판본별 쪽의 반복 꼬리선 계약을 따른다.
- [../04-_body_block/design.md](../04-_body_block/design.md)에서 원래 문단과 양쪽 맞춤 상태 계약을 따른다.
- [../06-_open_end/design.md](../06-_open_end/design.md)에서 마지막 줄의 여유와 다음 첫 단어의 폭 계약을 따른다.
- [../07-_tight_break/design.md](../07-_tight_break/design.md)에서 끝까지 차 있는 줄의 문구와 인쇄 간격 계약을 따른다.
- [../08-_printed_join/design.md](../08-_printed_join/design.md)에서 마침표가 있어도 같은 문단인 문장 쌍의 근거 계약을 따른다.
- [../09-_body_sentences/design.md](../09-_body_sentences/design.md)에서 영문 설명과 새 문장의 도입 계약을 따른다.
- [../11-_page_end/design.md](../11-_page_end/design.md)에서 끝줄과 첫 줄 사이의 여백과 장애물 계약을 따른다.
- [../25-_namespace_break/design.md](../25-_namespace_break/design.md)에서 문단 마지막 글자 아래와 반복 구분선 윗변의 겹침 계약을 따른다.
- [../../05-text/01-build_lines/design.md](../../05-text/01-build_lines/design.md)에서 번호 표제의 실제 글자와 조각·위치·매핑 복원 계약을 따른다.

## 사용 조건과 보장

호출자는 NVM Command 전체 범위의 같은 절에서 차단·실패·다른 배경의 영향이 없고 쪽 양끝에 있던 원문과 줄을 전달한다. 계약을 지킨 입력의 판정 근거가 부족하면 보류한다. 입력 계약 위반 등에 따른 예기치 않은 오류는 전파한다.

## 호출 정의

```python
def paragraph_turn(version: str, previous: LayoutPage, following: LayoutPage, left: Element, right: Element, before: tuple[Line, ...], after: tuple[Line, ...], rules: set[tuple[int, Box]]) -> str:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `version` | `str` | 위치 또는 이름 | 원본 NVM Command 판본 |
| `previous` | `LayoutPage` | 위치 또는 이름 | 앞쪽의 전체 배치 |
| `following` | `LayoutPage` | 위치 또는 이름 | 다음 쪽의 전체 배치 |
| `left` | `Element` | 위치 또는 이름 | 앞쪽 끝에서 고른 원래 문단 |
| `right` | `Element` | 위치 또는 이름 | 다음 쪽 처음에서 고른 원래 문단 |
| `before` | `tuple[Line, ...]` | 위치 또는 이름 | 앞쪽 끝의 문단을 이룬 원래 줄 |
| `after` | `tuple[Line, ...]` | 위치 또는 이름 | 뒤쪽 처음의 문단을 이룬 원래 줄 |
| `rules` | `set[tuple[int, Box]]` | 위치 또는 이름 | 전체 문서에서 반복을 확인한 쪽 번호와 꼬리 구분선 외곽의 쌍 |

## 반환값

반환 타입은 `str`이다. 별개이면 separate, 같은 문단이면 join, 해당하지 않으면 빈 문자열이다.

## 상태·외부 변화

입력과 문자·표시·위치·근거를 수정하지 않는다. 외부 자료를 열지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | 한 페이지의 배치 분석 결과 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md) | 파싱한 문단·그림·표 등 요소 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | 배치 분석의 줄 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | 가시 페이지 위치의 네 좌표 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/19-textcontent/design.md](../../../01-types/19-textcontent/design.md) | 출력 텍스트 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../01-_body_rule/design.md](../01-_body_rule/design.md) | 판본별 쪽의 반복 꼬리선 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../04-_body_block/design.md](../04-_body_block/design.md) | 원래 문단과 양쪽 맞춤 상태 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../06-_open_end/design.md](../06-_open_end/design.md) | 마지막 줄의 여유와 다음 첫 단어의 폭 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../07-_tight_break/design.md](../07-_tight_break/design.md) | 끝까지 차 있는 줄의 문구와 인쇄 간격 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../08-_printed_join/design.md](../08-_printed_join/design.md) | 마침표가 있어도 같은 문단인 문장 쌍의 근거 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../09-_body_sentences/design.md](../09-_body_sentences/design.md) | 영문 설명과 새 문장의 도입 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../11-_page_end/design.md](../11-_page_end/design.md) | 끝줄과 첫 줄 사이의 여백과 장애물 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../25-_namespace_break/design.md](../25-_namespace_break/design.md) | 문단 마지막 글자 아래와 반복 구분선 윗변의 겹침 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../05-text/01-build_lines/design.md](../../05-text/01-build_lines/design.md) | 번호 표제의 실제 글자와 조각·위치·매핑 복원 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 연속한 두 쪽의 유일한 반복 구분선과 인쇄 번호를 대조한다. 표나 그림을 잘못 읽은 선, 다른 절, 잘못된 원문·글자·좌표·표시·줄은 보류한다. 두 문단 사이에서 실제로 인쇄된 다른 비공백 글자가 없어야 한다. 이 겹침으로 1.0a 93쪽에서만 일반 반복 구분선이 없을 때 92·94쪽의 동일한 반복선과 93쪽 실제 네 변을 확인한다. 이때 아래 문단 대조에 성공해야만 94쪽과 같은 오른쪽 위치를 단어 폭 비교에 쓴다. 일반 여백 판정에는 대입하지 않는다.
2. 앞 마지막 줄은 꼬리선 위에서 끝나며 74포인트 이내, 뒤 첫 줄은 y=73~75포인트다. 양쪽의 줄 시작 차이는 0.15포인트 이내다. 끝 공백을 빼고 마침표에서 끝난 문단을 비교한다. 1.0a의 93쪽에서 구분선 아래의 원래 공백을 분리한 뒤에는 이름공간 관리의 두 문단에 한해 끝 글자 상자와 꼬리선 윗변의 작은 겹침을 따로 대조한다.
3. 늘어난 공백으로 두 쪽에 걸쳐 이어지는 두 문단이면 join이다. 나머지에서 두 독립 문장 조건과 다음 단어가 들어갈 실제 여백, 또는 별도로 확인한 꽉 찬 줄의 종류가 모두 맞을 때 separate이다. 여백 이외의 장애물을 만나면 따로 끝난 것으로 확정하지 않는다.
4. 1.2의 37쪽 c3598~3762는 복사 중 읽을 때의 처리 설명이며 3.3.3.2.1절 인용 뒤에서 끝난다. 앞 문단 두 줄의 165자 및 38쪽 c62~158에 있는 다음 문단 한 줄의 97자, 바로 뒤의 c159~221에 있는 41번 표제를 확인한다. 독립된 새 설명과 번호 제목의 실제 간격은 15.18±0.001포인트다. 다음 단어가 들어갈 여백이 있고 같은 번호의 굵은 가로 표제가 하나일 때만 이 문장 쌍을 separate로 구별한다. 표제의 실제 글자는 159~221번이 순서대로 한 글자씩 있고 표제 지정 직전의 줄로 다시 만들었을 때 글자·위치·조각과 매핑이 모두 원래와 같아야 한다. 숫자 뒤의 마침표 판정을 다른 경계에 확대하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 아홉 판 | 마침표 뒤의 별개 문단과 한 문단에 든 예시·설명 | separate 또는 join | 인쇄 맞춤과 다른 판의 행간, 기존 원문 번호를 비교한다. |
| 02 제외 | 실패, 다른 판·절, 표·열거·기울기, 다단·지적이 남는 경계 | 빈 문자열 | 원래 연결 여부를 유지하는지 함께 확인한다. |
| 03 꼬리선 | 본문 끝 공백 아래의 원래 꼬리선과 한 글자 | separate | 마지막 본문 문장과 다음 첫 단어를 비교한다. |
| 04 복사 설명 | 1.2의 37~38쪽 두 문단과 41번 그림 제목 | separate | 절 번호와 마침표, 다른 제목·중복 표제·판본·여백·문자 대응 손상에서 여전히 보류하는지 확인한다. |
| 05 번호 표제 | 표제 표시만 남은 다른 원문 또는 매핑 손상 | 빈 문자열 | 첫 글자와 마지막 글자 사이의 번호, 원래 조각의 쪽과 표시를 따로 바꾼다. |
