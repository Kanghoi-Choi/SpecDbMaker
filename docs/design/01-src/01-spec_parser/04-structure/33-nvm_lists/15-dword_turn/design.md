# spec_parser.structure.nvm_lists.dword_turn 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.structure.nvm_lists.dword_turn`이고 구현 위치는 [../../../../../../../src/spec_parser/structure/nvm_lists.py](../../../../../../../src/spec_parser/structure/nvm_lists.py)이다.
- 명령 더블워드 본문의 다섯 줄과 세 줄이 하나의 문단으로 이어지는지 확인한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)에서 한 페이지의 배치 분석 결과 계약을 따른다.
- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md)에서 파싱한 문단·그림·표 등 요소 계약을 따른다.
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)에서 가시 페이지 위치의 네 좌표 계약을 따른다.
- [../09-_tag_entry/design.md](../09-_tag_entry/design.md)에서 조립된 항목과 쪽을 넘어 이어진 설명의 표시 및 원문 근거를 확인 계약을 따른다.
- [../14-dword_lines/design.md](../14-dword_lines/design.md)에서 명령 더블워드 14를 목록으로 오인할 수 있는 두 쪽의 원문을 확인 계약을 따른다.

## 사용 조건과 보장

앞뒤의 실제 조립 요소, 그 원문 쪽과 최종 범위에서 확인한 절 번호를 받는다. 계약을 지킨 입력의 판정 근거가 부족하면 보류한다. 입력 계약 위반 등에 따른 예기치 않은 오류는 전파한다.

## 호출 정의

```python
def dword_turn(version: str, section: str, previous: LayoutPage, following: LayoutPage, left: Element, right: Element, rules: set[tuple[int, Box]]) -> bool:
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
| `rules` | `set[tuple[int, Box]]` | 위치 또는 이름 | 검출된 반복 구분선의 쪽 번호와 외곽 |

## 반환값

반환 타입은 `bool`이다. 두 쪽의 실제 여덟 줄이 같은 절에 구분되어 있고 모두 원문에 대응하면 참이다.

## 상태·외부 변화

입력과 문자·표시·위치·근거를 수정하지 않는다. 외부 자료를 열지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | 한 페이지의 배치 분석 결과 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md) | 파싱한 문단·그림·표 등 요소 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | 가시 페이지 위치의 네 좌표 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../09-_tag_entry/design.md](../09-_tag_entry/design.md) | 조립된 항목과 쪽을 넘어 이어진 설명의 표시 및 원문 근거를 확인 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../14-dword_lines/design.md](../14-dword_lines/design.md) | 명령 더블워드 14를 목록으로 오인할 수 있는 두 쪽의 원문을 확인 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 서로 다른 두 문단이 같은 대상 절에 속하고 기호가 없어야 한다. 확인한 여덟 줄은 각 문단의 모든 줄과 같아야 한다.
2. 각 문단의 표시와 원문 대응·내용 조각이 온전한 경우에만 연결한다. 사용자가 확인한 결과, 기호·표, 쪽 아래의 별도 공백은 변경하지 않는다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 원본 | 앞 문단 506자와 뒤 문단 237자 | 참 | 인쇄된 공백 포함 743자의 직접 대응을 대조한다. |
| 02 원본 아님 | 기호나 소속·직접 대응의 변경, 기존 병합과 표제 | 거짓 | 각 요소의 문자·조각·위치·소속을 바꿔 본다. |
