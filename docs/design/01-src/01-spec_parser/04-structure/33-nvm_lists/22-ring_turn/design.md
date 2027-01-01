# spec_parser.structure.nvm_lists.ring_turn 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.structure.nvm_lists.ring_turn`이고 구현 위치는 [../../../../../../../src/spec_parser/structure/nvm_lists.py](../../../../../../../src/spec_parser/structure/nvm_lists.py)이다.
- 작은 원이 걸린 쪽 경계에서 앞 항목이 끝나는지 나머지 두 줄이 이어지는지 판별한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)에서 한 페이지의 배치 분석 결과 계약을 따른다.
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)에서 배치 분석의 줄 계약을 따른다.
- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md)에서 파싱한 문단·그림·표 등 요소 계약을 따른다.
- [../../../01-types/19-textcontent/design.md](../../../01-types/19-textcontent/design.md)에서 출력 텍스트 계약을 따른다.
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)에서 가시 페이지 위치의 네 좌표 계약을 따른다.
- [../03-_item_rows/design.md](../03-_item_rows/design.md)에서 원문 구간의 모든 글자를 번호순으로 모으고 주변의 다른 인쇄와 겹치지 않는지 확인 계약을 따른다.
- [../09-_tag_entry/design.md](../09-_tag_entry/design.md)에서 조립된 항목과 쪽을 넘어 이어진 설명의 표시 및 원문 근거를 확인 계약을 따른다.
- [../12-_item_space/design.md](../12-_item_space/design.md)에서 앞쪽 끝과 뒤쪽 첫 줄의 반복 꼬리선 및 쪽 사이 여백을 확인 계약을 따른다.
- [../20-ring_items/design.md](../20-ring_items/design.md)에서 배치 핸들 두 쪽의 원문 하위 항목 계약을 따른다.
- [../21-_ring_case/design.md](../21-_ring_case/design.md)에서 여덟 경계의 쪽과 절별 인쇄 근거 계약을 따른다.

## 사용 조건과 보장

같은 대상 절의 확정 요소다. 다른 배경·다단·목록 차단·표 추출 실패가 없어야 한다. 배치 핸들의 이어지는 두 줄 뒤에는 바로 다음 작은 원도 함께 전달한다. 계약을 지킨 입력의 판정 근거가 부족하면 보류한다. 입력 계약 위반 등에 따른 예기치 않은 오류는 전파한다.

## 호출 정의

```python
def ring_turn(version: str, section: str, previous: LayoutPage, following: LayoutPage, left: Element, right: Element, sibling: Element | None, rules: set[tuple[int, Box]]) -> str | None:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `version` | `str` | 위치 또는 이름 | NVM 명령 집합의 판본 |
| `section` | `str` | 위치 또는 이름 | 범위 적용 후 확정된 대상 절의 번호 |
| `previous` | `LayoutPage` | 위치 또는 이름 | 앞쪽의 원래 쪽 배치 |
| `following` | `LayoutPage` | 위치 또는 이름 | 뒤쪽의 원래 쪽 배치 |
| `left` | `Element` | 위치 또는 이름 | 앞쪽 끝에서 조립한 요소 |
| `right` | `Element` | 위치 또는 이름 | 뒤쪽 맨 위에서 조립한 요소 |
| `sibling` | `Element | None` | 위치 또는 이름 | 설명 끝 바로 다음의 새 항목. 양쪽이 독립이면 None |
| `rules` | `set[tuple[int, Box]]` | 위치 또는 이름 | 검출된 반복 구분선의 쪽 번호와 외곽 |

## 반환값

반환 타입은 `str | None`이다. 서로 독립이면 separate, 앞 항목의 설명이 이어지면 join, 확인하지 못하면 None이다.

## 상태·외부 변화

입력과 문자·표시·위치·근거를 수정하지 않는다. 외부 자료를 열지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | 한 페이지의 배치 분석 결과 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | 배치 분석의 줄 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md) | 파싱한 문단·그림·표 등 요소 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/19-textcontent/design.md](../../../01-types/19-textcontent/design.md) | 출력 텍스트 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | 가시 페이지 위치의 네 좌표 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../03-_item_rows/design.md](../03-_item_rows/design.md) | 원문 구간의 모든 글자를 번호순으로 모으고 주변의 다른 인쇄와 겹치지 않는지 확인 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../09-_tag_entry/design.md](../09-_tag_entry/design.md) | 조립된 항목과 쪽을 넘어 이어진 설명의 표시 및 원문 근거를 확인 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../12-_item_space/design.md](../12-_item_space/design.md) | 앞쪽 끝과 뒤쪽 첫 줄의 반복 꼬리선 및 쪽 사이 여백을 확인 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../20-ring_items/design.md](../20-ring_items/design.md) | 배치 핸들 두 쪽의 원문 하위 항목 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../21-_ring_case/design.md](../21-_ring_case/design.md) | 여덟 경계의 쪽과 절별 인쇄 근거 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 앞뒤 요소의 종류·원래 기호, 절 소속과 각 인쇄 구간의 위치·직접 표시·글자 대응을 확인한다. 앞쪽 마지막 줄에서 꼬리선까지 36포인트 이내여야 한다. 뒤쪽 맨 위의 원문은 같은 항목의 이어지는 설명, 작은 원 또는 새 문단이다.
2. 1.1의 41쪽 작은 원은 42쪽의 다른 작은 원과 다른 항목이다. 세 판의 42쪽에서는 원 항목의 중단 조건이 마침표로 끝나고 별도 조건 문단이 시작한다. 1.1의 106쪽 끝 큰 점과 다음 작은 원, 1.3의 151쪽 끝 네모와 다음 작은 원도 각각 별도 항목이다.
3. 1.2의 107쪽과 1.3의 110쪽에서 배치 핸들의 첫 세 줄 256자에 뒤쪽 맨 위의 들여쓴 두 줄 170자만 이어진다. RUH 뒤에는 공백이 있고 다음 줄은 field로 시작한다. 뒤에는 다른 여섯 줄로 된 새 작은 원이 있다. 첫 세 줄부터 뒤의 새 항목까지 근거가 있어야 한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 별개 | 앞뒤 여섯 경계의 새 항목 또는 문단 | separate | 판·쪽과 직접 대응, 인용·마침표와 앞뒤 기호를 대조한다. |
| 02 나머지 | 원래 256자, 이어지는 170자, 또 다른 작은 원 | join | 426자와 기호·표시·계보·매핑을 대조한다. |
| 03 다른 원문 | 다른 절이나 앞뒤 문구·표식·글꼴·위치, 이미 병합된 조각 | None | 이음 구간에서 문자·겹침과 방해물, 다음 항목을 바꿔 본다. |
