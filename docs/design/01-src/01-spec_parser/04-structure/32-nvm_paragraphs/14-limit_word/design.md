# spec_parser.structure.nvm_paragraphs.limit_word 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.structure.nvm_paragraphs.limit_word`이고 구현 위치는 [../../../../../../../src/spec_parser/structure/nvm_paragraphs.py](../../../../../../../src/spec_parser/structure/nvm_paragraphs.py)이다.
- 두 쪽에 걸쳐 이미 연결한 한도 항목의 non-zero 안에 합성 공백이 들어가지 않도록 판별한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md)에서 파싱한 문단·그림·표 등 요소 계약을 따른다.
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)에서 한 페이지의 배치 분석 결과 계약을 따른다.
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)에서 배치 분석의 줄 계약을 따른다.
- [../../../01-types/19-textcontent/design.md](../../../01-types/19-textcontent/design.md)에서 출력 텍스트 계약을 따른다.
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)에서 가시 페이지 위치의 네 좌표 계약을 따른다.
- [../01-_body_rule/design.md](../01-_body_rule/design.md)에서 판본별 쪽의 반복 꼬리선 계약을 따른다.
- [../11-_page_end/design.md](../11-_page_end/design.md)에서 끝줄과 첫 줄 사이의 여백과 장애물 계약을 따른다.
- [../15-_limit_side/design.md](../15-_limit_side/design.md)에서 문단·항목의 직접 표시와 연속 원문 매핑 계약을 따른다.

## 사용 조건과 보장

이미 일반적인 목록 판정에서 이어지는 항목으로 확인됐다. 이 판정으로 새로운 목록을 연결하지 않는다. 계약을 지킨 입력의 판정 근거가 부족하면 보류한다. 입력 계약 위반 등에 따른 예기치 않은 오류는 전파한다.

## 호출 정의

```python
def limit_word(version: str, previous: LayoutPage, following: LayoutPage, left: Element, right: Element, before: tuple[Line, ...], after: tuple[Line, ...], rules: set[tuple[int, Box]]) -> bool:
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
| `left` | `Element` | 위치 또는 이름 | 앞쪽의 b) 한도 목록 |
| `right` | `Element` | 위치 또는 이름 | 뒤쪽의 표식 없는 계속 문단 |
| `before` | `tuple[Line, ...]` | 위치 또는 이름 | 한도 목록의 두 줄 |
| `after` | `tuple[Line, ...]` | 위치 또는 이름 | 계속 문단의 세 줄 |
| `rules` | `set[tuple[int, Box]]` | 위치 또는 이름 | 전체 문서에서 반복을 확인한 쪽 번호와 꼬리 구분선 외곽의 쌍 |

## 반환값

반환 타입은 `bool`이다. 해당 항목 마지막과 다음 쪽 처음이 인쇄된 한 단어를 이룬 경우만 참이다.

## 상태·외부 변화

입력과 문자·표시·위치·근거를 수정하지 않는다. 외부 자료를 열지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md) | 파싱한 문단·그림·표 등 요소 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | 한 페이지의 배치 분석 결과 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | 배치 분석의 줄 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/19-textcontent/design.md](../../../01-types/19-textcontent/design.md) | 출력 텍스트 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | 가시 페이지 위치의 네 좌표 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../01-_body_rule/design.md](../01-_body_rule/design.md) | 판본별 쪽의 반복 꼬리선 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../11-_page_end/design.md](../11-_page_end/design.md) | 끝줄과 첫 줄 사이의 여백과 장애물 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../15-_limit_side/design.md](../15-_limit_side/design.md) | 문단·항목의 직접 표시와 연속 원문 매핑 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 1.0c 29~30쪽의 확정된 같은 절에서 b)로 시작한 목록과 다음 쪽의 표식 없는 문단이다. DMRSL 항목에서 non-zero가 앞에도 뒤에도 인쇄돼 있다. 붙임표 앞은 단일 범위 처리에 대한 조건이고 뒤는 그 필드 값과 제어기 동작이다. 두 쪽에 걸친 한 항목의 원문 전체를 줄바꿈(LF)을 사이에 넣고 UTF-8로 인코딩하여 지문(SHA-256)을 비교한다.
2. 해당 쪽의 반복 구분선과 실제 줄·배치·첫 단어·끝 단어 및 표시를 확인한다. 앞쪽 마지막 줄과 뒤쪽 첫 줄은 크기 9.96, x=108에서 0.15포인트 이내이고 붙임표는 x=540에서 0.1포인트 이내에 끝난다. 두 경계 줄과 양쪽 문단의 원문과 매핑을 확인한다. 줄이 바뀌는 곳에 공백은 인쇄되지 않았다.
3. 이 한 단어 안에 공백을 새로 넣지 않도록 확인한 결과만 돌려준다. 본래 표식, 원래 두 벌의 non-zero, 중간의 줄 끝 붙임표와 zero, 각각의 근거를 바꾸지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 한 항목 | b)의 마지막 non-과 이어지는 zero | 참 | 전권의 같은 항목 첫머리와 끝, 용어와 원래 좌표·번호를 대조한다. |
| 02 근거 부족 | 다른 항목·표식·판본·줄·공백 및 다른 연결 상태 | 거짓 | 앞뒤 문자를 바꾸고 다른 항목의 판정을 그대로 유지하는지 확인한다. |
