# spec_parser.structure.nvm_paragraphs._limit_side 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.structure.nvm_paragraphs._limit_side`이고 구현 위치는 [../../../../../../../src/spec_parser/structure/nvm_paragraphs.py](../../../../../../../src/spec_parser/structure/nvm_paragraphs.py)이다.
- 한도 항목의 한쪽 부분을 이루는 인쇄 줄과 표시 근거를 확인한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md)에서 파싱한 문단·그림·표 등 요소 계약을 따른다.
- [../../../01-types/19-textcontent/design.md](../../../01-types/19-textcontent/design.md)에서 출력 텍스트 계약을 따른다.
- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)에서 한 페이지의 배치 분석 결과 계약을 따른다.
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)에서 배치 분석의 줄 계약을 따른다.
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)에서 출력과 연결하는 원문 조각 계약을 따른다.
- [../../../01-types/18-textmap/design.md](../../../01-types/18-textmap/design.md)에서 출력 문자와 원문의 대응 계약을 따른다.
- [../03-_body_line/design.md](../03-_body_line/design.md)에서 수평 본문 줄의 인쇄 내용·표시와 좌표 계약을 따른다.

## 사용 조건과 보장

원래 두 줄과 세 줄의 쪽을 나누어 적용한다. 계약을 지킨 입력의 판정 근거가 부족하면 보류한다. 입력 계약 위반 등에 따른 예기치 않은 오류는 전파한다.

## 호출 정의

```python
def _limit_side(page: LayoutPage, item: Element, lines: tuple[Line, ...]) -> bool:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `page` | `LayoutPage` | 위치 또는 이름 | 원래 문단이 있는 쪽 |
| `item` | `Element` | 위치 또는 이름 | 해당 쪽에 인쇄된 문단 |
| `lines` | `tuple[Line, ...]` | 위치 또는 이름 | 한 문단의 인쇄 순서대로 놓인 원문 줄 |

## 반환값

반환 타입은 `bool`이다. 모든 인쇄 글자가 중복 없이 직접 표시되고 한도 항목의 들여쓰기와 글자 위치가 일치하면 참이다.

## 상태·외부 변화

입력과 문자·표시·위치·근거를 수정하지 않는다. 외부 자료를 열지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md) | 파싱한 문단·그림·표 등 요소 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/19-textcontent/design.md](../../../01-types/19-textcontent/design.md) | 출력 텍스트 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | 한 페이지의 배치 분석 결과 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | 배치 분석의 줄 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | 출력과 연결하는 원문 조각 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/18-textmap/design.md](../../../01-types/18-textmap/design.md) | 출력 문자와 원문의 대응 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../03-_body_line/design.md](../03-_body_line/design.md) | 수평 본문 줄의 인쇄 내용·표시와 좌표 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 해당 쪽의 원래 줄과 조각, 내용, 문자 ID의 연속성과 길이를 대조한다. 앞의 b) 행은 x=90의 0.15포인트 이내, 나머지는 모두 x=108에서 0.15포인트 이내다. 항목 첫 글자 A의 시작은 내용 줄의 왼쪽과 같다.
2. 9.96포인트의 수평 인쇄이며 각 쪽의 줄 간격은 11.35~11.85포인트다. 줄 사이의 원문 번호도 끊기지 않는다. 글자마다 하나씩인 본문 매핑은 해당 인쇄 줄의 같은 글자를 가리킨다. 어느 쪽에도 공백을 추가한 흔적이 없다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 한도 항목 | 표식 행과 들여 쓴 내용 행 | 참 | 원래 인쇄 글자와 문단 안의 직접 대응을 확인한다. |
| 02 다른 영역 | 첫 글자·줄 바뀜·다른 쪽 또는 매핑이 다름 | 거짓 | 모든 줄의 표식·들여쓰기, 번호와 삽입 여부를 비교한다. |
