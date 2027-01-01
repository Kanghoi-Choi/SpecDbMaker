# spec_parser.structure.nvm_paragraphs.front_underlines 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.structure.nvm_paragraphs.front_underlines`이고 구현 위치는 [../../../../../../../src/spec_parser/structure/nvm_paragraphs.py](../../../../../../../src/spec_parser/structure/nvm_paragraphs.py)이다.
- 개정판 공지의 실제 밑줄과 그 위의 원문 문자 번호를 함께 구한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)에서 한 페이지의 배치 분석 결과 계약을 따른다.
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)에서 가시 페이지 위치의 네 좌표 계약을 따른다.
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)에서 선·도형의 선 조각 계약을 따른다.
- [../28-_notice_source/design.md](../28-_notice_source/design.md)에서 공지면의 실제 줄·글자와 밑줄·꼬리선의 원래 인쇄를 대조한다. 계약을 따른다.
- [../29-_notice_words/design.md](../29-_notice_words/design.md)에서 밑줄로 표시한 공지 문구를 판과 쪽에 따라 인쇄 순서로 구한다. 계약을 따른다.
- [../30-_notice_characters/design.md](../30-_notice_characters/design.md)에서 밑줄의 네 변과 맞닿은 문자들의 원문 번호와 서체를 확인한다. 계약을 따른다.

## 사용 조건과 보장

조립에서 전체 범위인지와 표 추출 성공, 다른 절·영역·번호 표제 부재를 먼저 확인한다. 계약을 지킨 입력의 판정 근거가 부족하면 보류한다. 입력 계약 위반 등에 따른 예기치 않은 오류는 전파한다.

## 호출 정의

```python
def front_underlines(version: str, page: LayoutPage, marks: tuple[tuple[Box, tuple[Edge, ...]], ...], excluded_ids: set[str]) -> tuple[tuple[Box, set[str]], ...]:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `version` | `str` | 위치 또는 이름 | NVM 명령 집합의 판본 |
| `page` | `LayoutPage` | 위치 또는 이름 | 원래 한 쪽의 배치 |
| `marks` | `tuple[tuple[Box, tuple[Edge, ...]], ...]` | 위치 또는 이름 | 얇은 도형 후보별 위치와 테두리 선분들 |
| `excluded_ids` | `set[str]` | 위치 또는 이름 | 조립 중 다른 목적으로 이미 사용한 원문 문자 번호 |

## 반환값

반환 타입은 `tuple[tuple[Box, set[str]], ...]`이다. 위에서 아래 순서의 밑줄 위치와 각 밑줄이 강조하는 글자 ID 집합이다. 하나라도 맞지 않으면 빈 튜플이다.

## 상태·외부 변화

입력과 문자·표시·위치·근거를 수정하지 않는다. 외부 자료를 열지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | 한 페이지의 배치 분석 결과 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | 가시 페이지 위치의 네 좌표 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | 선·도형의 선 조각 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../28-_notice_source/design.md](../28-_notice_source/design.md) | 공지면의 실제 줄·글자와 밑줄·꼬리선의 원래 인쇄를 대조한다. | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../29-_notice_words/design.md](../29-_notice_words/design.md) | 밑줄로 표시한 공지 문구를 판과 쪽에 따라 인쇄 순서로 구한다. | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../30-_notice_characters/design.md](../30-_notice_characters/design.md) | 밑줄의 네 변과 맞닿은 문자들의 원문 번호와 서체를 확인한다. | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 인쇄 글자와 표시에 대응하는 원문, 그림 후보로 잡힌 얇은 선분의 수가 모두 맞아야 한다. 1.0a~1.3까지 여덟 판의 2쪽에서 판별 링크와 네 제목을 확인한다. 1.3의 3쪽은 안내문의 전자우편 주소가 대상이다.
2. 선의 위치를 위에서부터 정렬하고 각각의 문자 번호를 모은다. 줄에 같은 주소가 두 개 있어도 실제 밑줄이 있는 쪽만 고른다. 다른 밑줄에 같은 문자 번호를 중복 배정하지 않는다. 다른 후보·분리된 획의 간섭을 조립에서 확인한 뒤에만 원문 근거를 연결한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 아홉 쪽 | 두 개 또는 한 개의 변경 주소, 제목만, 기능 종료 예고의 주소 | 40개 밑줄의 원문 번호 | 기존 연결 한 개와 새 39개 및 해당 글자 1,312자를 확인한다. |
| 02 이상 | 표시 누락·중복·겹침과 표·다른 원문·판·숫자 변경 | 빈 튜플 | 기존 1.0 판정의 범위를 침범하지 않는지 확인한다. |
