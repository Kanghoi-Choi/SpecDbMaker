# spec_parser.structure.nvm_paragraphs.sentence_turn 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.structure.nvm_paragraphs.sentence_turn`이고 구현 위치는 [../../../../../../../src/spec_parser/structure/nvm_paragraphs.py](../../../../../../../src/spec_parser/structure/nvm_paragraphs.py)이다.
- 대문자나 번호로 이어지는 한 문장을 쪽 경계에서 연결할 근거를 확인한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)에서 한 페이지의 배치 분석 결과 계약을 따른다.
- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md)에서 파싱한 문단·그림·표 등 요소 계약을 따른다.
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)에서 배치 분석의 줄 계약을 따른다.
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)에서 가시 페이지 위치의 네 좌표 계약을 따른다.
- [../01-_body_rule/design.md](../01-_body_rule/design.md)에서 판본별 쪽의 반복 꼬리선 계약을 따른다.
- [../04-_body_block/design.md](../04-_body_block/design.md)에서 원래 문단과 양쪽 맞춤 상태 계약을 따른다.
- [../11-_page_end/design.md](../11-_page_end/design.md)에서 끝줄과 첫 줄 사이의 여백과 장애물 계약을 따른다.
- [../17-_sentence_parts/design.md](../17-_sentence_parts/design.md)에서 쪽에 걸친 문장의 접속과 참조·용어 계약을 따른다.

## 사용 조건과 보장

기존 본문 조립이 연결하지 않은 NVM Command의 동일한 절에서 표·배경·단 분리·목록 등 다른 흐름의 간섭이 없는 원래 두 문단과 줄을 전달한다. 계약을 지킨 입력의 판정 근거가 부족하면 보류한다. 입력 계약 위반 등에 따른 예기치 않은 오류는 전파한다.

## 호출 정의

```python
def sentence_turn(version: str, section: str, previous: LayoutPage, following: LayoutPage, left: Element, right: Element, before: tuple[Line, ...], after: tuple[Line, ...], rules: set[tuple[int, Box]]) -> bool:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `version` | `str` | 위치 또는 이름 | 원본 NVM Command 판본 |
| `section` | `str` | 위치 또는 이름 | 해당 원문의 확정된 절 번호 |
| `previous` | `LayoutPage` | 위치 또는 이름 | 앞쪽의 전체 배치 |
| `following` | `LayoutPage` | 위치 또는 이름 | 다음 쪽의 전체 배치 |
| `left` | `Element` | 위치 또는 이름 | 앞쪽 끝에서 고른 원래 문단 |
| `right` | `Element` | 위치 또는 이름 | 다음 쪽 처음에서 고른 원래 문단 |
| `before` | `tuple[Line, ...]` | 위치 또는 이름 | 앞쪽 끝의 문단을 이룬 원래 줄 |
| `after` | `tuple[Line, ...]` | 위치 또는 이름 | 뒤쪽 처음의 문단을 이룬 원래 줄 |
| `rules` | `set[tuple[int, Box]]` | 위치 또는 이름 | 전체 문서에서 반복을 확인한 쪽 번호와 꼬리 구분선 외곽의 쌍 |

## 반환값

반환 타입은 `bool`이다. 두 쪽의 한 문장을 원문에 따라 이어 읽을 수 있으면 참이다.

## 상태·외부 변화

입력과 문자·표시·위치·근거를 수정하지 않는다. 외부 자료를 열지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | 한 페이지의 배치 분석 결과 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md) | 파싱한 문단·그림·표 등 요소 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | 배치 분석의 줄 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | 가시 페이지 위치의 네 좌표 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../01-_body_rule/design.md](../01-_body_rule/design.md) | 판본별 쪽의 반복 꼬리선 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../04-_body_block/design.md](../04-_body_block/design.md) | 원래 문단과 양쪽 맞춤 상태 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../11-_page_end/design.md](../11-_page_end/design.md) | 끝줄과 첫 줄 사이의 여백과 장애물 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../17-_sentence_parts/design.md](../17-_sentence_parts/design.md) | 쪽에 걸친 문장의 접속과 참조·용어 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 연속한 두 쪽의 원래 문단이며 같은 확정 절에 속한다. 한 쪽 안에서는 문단의 모든 줄이 직접 이어져야 한다. 양쪽에 반복 꼬리선과 인쇄 번호가 있어야 한다. 원문 줄, 쪽 소속, 직접 조립한 원문 글자와 표시, 단어 사이의 공백과 원문 매핑을 확인한다.
2. 같은 왼쪽 여백에서 첫 쪽의 최종 줄은 x=542~543포인트에서 공백으로 끝난다. 다음 쪽 시작은 대문자 또는 숫자이고 두 문단 사이에 다른 글자·획·그림 또는 표가 없어야 한다.
3. 이 조건과 원래 접속 표현, 두 부분의 글자·행 구성이 확인된 열두 곳에서만 연결을 허용한다. 원문 끝의 한 칸을 보존한다. 호출자가 기존 병합을 사용하며 이미 이어진 문단에는 적용하지 않는다. 두 판에서 같은 인쇄가 확인된 경우에도 판본은 원본에 따라 호출자가 지정한다. 서로 다른 문서의 조각을 쓰지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 원문장의 연결 | 아홉 판의 절 안 문단·인용·조건 | 여섯 판 열두 경계의 추가 연결 | 변경 대상과 기존 연결을 나누어 저장 전후 표시·원문·매핑, 출처와 관련 요소를 확인한다. |
| 02 이어지지 않음 | 번호, 배치, 두 절, 이미 병합한 조각, 회전·변경된 원문 | 거짓 | 기존 지적·식별자와 부분 처리의 보류가 유지되는지 확인한다. |
