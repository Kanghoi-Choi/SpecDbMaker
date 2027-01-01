# spec_parser.structure.nvm_boundaries._title_source 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.structure.nvm_boundaries._title_source`이고 구현 위치는 [../../../../../../../src/spec_parser/structure/nvm_boundaries.py](../../../../../../../src/spec_parser/structure/nvm_boundaries.py)이다.
- 표제 한 줄의 인쇄 문자와 매핑을 첫 머리칸까지 대조한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)에서 쪽 번호·크기, 추출 상태와 표제의 원래 줄 계약을 따른다.
- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md)에서 표 요소와 직접 원문 근거·표제·소속 계약을 따른다.
- [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md)에서 머리행 및 표 칸의 순서 계약을 따른다.
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)에서 쪽과 원문 ID, 역할별 원문 조각 계약을 따른다.
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)에서 글꼴, 줄의 문자와 캡션 후보 표시 계약을 따른다.
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)에서 문자별 인쇄 위치와 방향·식별자 계약을 따른다.
- [../../../01-types/18-textmap/design.md](../../../01-types/18-textmap/design.md)에서 원문 조각별 문자와 표시의 매핑 계약을 따른다.
- [../28-_caption_letters/design.md](../28-_caption_letters/design.md)에서 끝 공백을 포함한 두 매핑과 한 줄의 연속된 ID 계약을 따른다.

## 사용 조건과 보장

같은 쪽의 표와 해당 표에서 일치 여부를 확인할 줄을 넘긴다. 계약을 지킨 입력의 판정 근거가 부족하면 보류한다. 입력 계약 위반 등에 따른 예기치 않은 오류는 전파한다.

## 호출 정의

```python
def _title_source(item: Element, page: LayoutPage, line: Line) -> bool:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `item` | `Element` | 위치 또는 이름 | 판독한 한 쪽의 바깥 표 |
| `page` | `LayoutPage` | 위치 또는 이름 | 표가 인쇄된 물리 쪽 |
| `line` | `Line` | 위치 또는 이름 | 같은 번호의 단일 인쇄 캡션 후보 |

## 반환값

반환 타입은 `bool`이다. 표제의 두 종류 매핑과 표제·첫 칸 문자 연결이 일치하면 참이다.

## 상태·외부 변화

입력과 문자·표시·위치·근거를 수정하지 않는다. 외부 자료를 열지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | 쪽 번호·크기, 추출 상태와 표제의 원래 줄 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md) | 표 요소와 직접 원문 근거·표제·소속 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md) | 머리행 및 표 칸의 순서 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | 쪽과 원문 ID, 역할별 원문 조각 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | 글꼴, 줄의 문자와 캡션 후보 표시 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | 문자별 인쇄 위치와 방향·식별자 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/18-textmap/design.md](../../../01-types/18-textmap/design.md) | 원문 조각별 문자와 표시의 매핑 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../28-_caption_letters/design.md](../28-_caption_letters/design.md) | 끝 공백을 포함한 두 매핑과 한 줄의 연속된 ID | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 제목과 머리를 모두 가진 표여야 한다. 먼저 번호 표제와 실제 인쇄 한 줄에서 글자와 각 매핑을 대조한다. 첫 머리칸은 한 개의 원문 조각에 표시와 같은 글자를 가져야 한다.
2. 표제의 각 문자 ID는 해당 물리 쪽의 `p쪽:c번호` 형식이다. 첫 번호를 1~15자리 ASCII 숫자로 읽어 제목과 첫 칸까지 연속한 번호와 대응하는지 확인한다. 원문 한 글자마다 회전과 문자 값을 대조한다.
3. 표시 매핑은 인쇄 줄과 조립한 표 모두 끝 공백까지 한 글자에 하나다. 앞은 `text`와 조각 0이고 뒤는 `caption.text`와 해당 표의 실제 캡션 조각 번호다. 0부터 센 각 위치 i에서 표시와 원문 구간이 모두 [i,i+1)이고 삽입이 없어야 한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 제목 조각 | 원래 제목 위치와 문자별 매핑이 있는 표 | 참 | 줄의 첫 매핑과 표의 캡션 조각 번호가 다른 경우를 대조한다. |
| 02 손상 | 표시만 동일하고 제목 또는 줄의 매핑에 일부 누락·삽입·위치 교환 | 거짓 | 시작·끝·원문 위치·필드와 실제 첫 머리칸을 바꿔 확인한다. |
