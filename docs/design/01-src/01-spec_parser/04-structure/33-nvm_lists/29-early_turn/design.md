# spec_parser.structure.nvm_lists.early_turn 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.structure.nvm_lists.early_turn`이고 구현 위치는 [../../../../../../../src/spec_parser/structure/nvm_lists.py](../../../../../../../src/spec_parser/structure/nvm_lists.py)이다.
- 초기 여섯 판에서 새 조건과 앞 항목이 다음 쪽으로 이어지는 경우를 구분한다.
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
- [../26-_write_edges/design.md](../26-_write_edges/design.md)에서 논리 블록의 할당과 비휘발성 쓰기 조건 및 Write Zeroes 한도의 판별 경계 양쪽 인쇄 근거를 구한다. 계약을 따른다.
- [../27-_command_edges/design.md](../27-_command_edges/design.md)에서 복사·데이터셋 관리와 보호 정보 명령의 판별 경계 양쪽 인쇄 근거를 구한다. 계약을 따른다.
- [../28-_status_edges/design.md](../28-_status_edges/design.md)에서 LBA 범위와 상태 경보 및 상태 기록의 판별 경계 양쪽 인쇄 근거를 구한다. 계약을 따른다.

## 사용 조건과 보장

같은 확정 절의 문단 또는 목록이다. 앞뒤의 인쇄 위치와 소속이 겹치지 않으며 다단·표 실패·배경 등의 차단은 호출자가 먼저 확인한다. 두 줄을 이어야 할 때에만 그 바로 다음의 번호 항목도 전달한다. 계약을 지킨 입력의 판정 근거가 부족하면 보류한다. 입력 계약 위반 등에 따른 예기치 않은 오류는 전파한다.

## 호출 정의

```python
def early_turn(version: str, section: str, previous: LayoutPage, following: LayoutPage, left: Element, right: Element, sibling: Element | None, rules: set[tuple[int, Box]]) -> str | None:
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

반환 타입은 `str | None`이다. 앞뒤가 각각의 문단이나 항목일 때 separate, 첫 번째 항목의 설명 두 줄로 이어질 때 join, 원문이 불확실하거나 다른 곳일 때 None이다.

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
| [../26-_write_edges/design.md](../26-_write_edges/design.md) | 논리 블록의 할당과 비휘발성 쓰기 조건 및 Write Zeroes 한도의 판별 경계 양쪽 인쇄 근거를 구한다. | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../27-_command_edges/design.md](../27-_command_edges/design.md) | 복사·데이터셋 관리와 보호 정보 명령의 판별 경계 양쪽 인쇄 근거를 구한다. | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../28-_status_edges/design.md](../28-_status_edges/design.md) | LBA 범위와 상태 경보 및 상태 기록의 판별 경계 양쪽 인쇄 근거를 구한다. | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 이름공간과 쓰기, 명령, 상태 설명의 원래 경계 34곳에서 판과 절·쪽을 대조한다. 실제 문단과 목록의 조립 조각 및 기호, 전체 인쇄 문자와 매핑, 두 쪽 여백이 모두 해당 판의 근거와 일치해야 한다. 앞쪽 본문과 꼬리선의 여백은 44포인트 이내다.
2. 서로 다른 항목·도입·결론·접속어 등 33곳을 구별한다. 14~15쪽의 기호와 조건, a)~e)와 점 기호, 다음 문단, 단독 or는 모두 기존 표시 또는 원래 인쇄 그대로 남겨야 한다.
3. 1.0b 86~87쪽 5.2.2.1절의 1. 항목은 네 줄 390자 끝 단어 logical 뒤의 공백에 다음 쪽 첫 두 줄 122자가 이어진다. 이어지는 2.의 일곱 줄 609자는 뒤쪽 설명과 분리된 다음 항목이다. 두 항목의 실제 번호, 원문·매핑과 절을 대조해야 한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 독립 경계 | 도입 뒤 첫 항목, 조건과 다음 조건, 접속어 뒤 목록, 결론 문단 | separate | 세 종류 33곳의 쪽·절·목록 및 한 문단을 한꺼번에 확인한다. |
| 02 같은 번호 | 1.0b 86~87쪽의 설명 및 다음 번호 | join | 원래 512자 대응과 다음 항목의 두 끝 공백, 이음 계보를 대조한다. |
| 03 변형 | 기호·문장·원문·소속·여백·다른 쪽·중복 위치·번호 손상 | None | 뒤에 이어진 항목의 문자 하나와 끝 공백까지 바꾸어 보류를 확인한다. |
