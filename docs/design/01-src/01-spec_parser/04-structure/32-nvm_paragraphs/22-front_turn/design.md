# spec_parser.structure.nvm_paragraphs.front_turn 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.structure.nvm_paragraphs.front_turn`이고 구현 위치는 [../../../../../../../src/spec_parser/structure/nvm_paragraphs.py](../../../../../../../src/spec_parser/structure/nvm_paragraphs.py)이다.
- 표지와 규격 소개, 우편 주소와 다음 쪽 공지가 별개의 문단인지 확인한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)에서 한 페이지의 배치 분석 결과 계약을 따른다.
- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md)에서 파싱한 문단·그림·표 등 요소 계약을 따른다.
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)에서 배치 분석의 줄 계약을 따른다.
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)에서 가시 페이지 위치의 네 좌표 계약을 따른다.
- [../01-_body_rule/design.md](../01-_body_rule/design.md)에서 판본별 쪽의 반복 꼬리선 계약을 따른다.
- [../20-_front_block/design.md](../20-_front_block/design.md)에서 표지·주소·소개·공지 문단의 원문 직접 대응 계약을 따른다.
- [../21-_front_space/design.md](../21-_front_space/design.md)에서 표지와 주소에서 다음 쪽으로 넘어가는 마지막 인쇄 여백 계약을 따른다.
- [../23-_front_words/design.md](../23-_front_words/design.md)에서 표지와 공지 문구의 판본별 지문·접속 근거 계약을 따른다.

## 사용 조건과 보장

NVM Command 전체 범위에서 표 실패나 배경 경계, 단 또는 목록 차단이 없고 기존 조립이 연결하지 않은 앞부분 문단 두 개를 전달한다. 계약을 지킨 입력의 판정 근거가 부족하면 보류한다. 입력 계약 위반 등에 따른 예기치 않은 오류는 전파한다.

## 호출 정의

```python
def front_turn(version: str, previous: LayoutPage, following: LayoutPage, left: Element, right: Element, before: tuple[Line, ...], after: tuple[Line, ...], rules: set[tuple[int, Box]]) -> bool:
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
| `before` | `tuple[Line, ...]` | 위치 또는 이름 | 앞쪽 끝의 보조 문단을 이룬 원래 줄 |
| `after` | `tuple[Line, ...]` | 위치 또는 이름 | 뒤쪽 처음의 보조 문단을 이룬 원래 줄 |
| `rules` | `set[tuple[int, Box]]` | 위치 또는 이름 | 전체 문서에서 반복을 확인한 쪽 번호와 꼬리 구분선 외곽의 쌍 |

## 반환값

반환 타입은 `bool`이다. 두 원문을 그대로 유지하고 연결에 대한 지적만 생략할 근거가 있으면 참이다.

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
| [../20-_front_block/design.md](../20-_front_block/design.md) | 표지·주소·소개·공지 문단의 원문 직접 대응 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../21-_front_space/design.md](../21-_front_space/design.md) | 표지와 주소에서 다음 쪽으로 넘어가는 마지막 인쇄 여백 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../23-_front_words/design.md](../23-_front_words/design.md) | 표지와 공지 문구의 판본별 지문·접속 근거 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 판본에 맞는 위치와 실제 인쇄 번호, 반복 꼬리선이 있는 연속 두 쪽이다. 1.0a~1.3의 1~2쪽과 1.3의 2~3쪽으로 한정한다. 보조 문단은 서로 다른 식별자를 가져야 하며 각 쪽의 원문 순서와 표시 근거가 맞아야 한다.
2. 앞쪽의 연락처와 뒤쪽 첫 문구의 위치, 중간의 실제 여백을 확인한다. 판별 원문과 두 쪽의 용도가 일치하는 경우만 참을 반환한다. 표지 바로 뒤의 소개에 이어지는 공지의 구조나 표지 외의 다른 문단을 조립하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 두 시작 | 8개 판의 표지 및 규격 소개와 한 판의 별도 공지 | 문단 유지 | 앞에서 끝난 URL, 표지 연락처와 고지의 첫머리를 원문 및 재개봉 결과와 비교한다. |
| 02 보류 | 표나 다른 대상, 변형한 원문, 지적·절·부분 범위 | 거짓 | 이전 판·부분 처리·기타 규격과 원문 손상 입력에서 변경이 없는지 본다. |
