# spec_parser.structure.nvm_lists._item_space 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.structure.nvm_lists._item_space`이고 구현 위치는 [../../../../../../../src/spec_parser/structure/nvm_lists.py](../../../../../../../src/spec_parser/structure/nvm_lists.py)이다.
- 앞쪽 끝과 뒤쪽 첫 줄의 반복 꼬리선 및 쪽 사이 여백을 확인한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)에서 한 페이지의 배치 분석 결과 계약을 따른다.
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)에서 배치 분석의 줄 계약을 따른다.
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)에서 원래 글자의 위치·서체·회전과 원문 ID 계약을 따른다.
- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)에서 가시 페이지 위치의 네 좌표 계약을 따른다.
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)에서 선·도형의 선 조각 계약을 따른다.
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)에서 해석 전의 표·셀 후보 계약을 따른다.
- [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md)에서 픽셀을 담지 않는 이미지 위치 계약을 따른다.
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)에서 출력과 연결하는 원문 조각 계약을 따른다.
- [../../../01-types/17-excluded/design.md](../../../01-types/17-excluded/design.md)에서 쪽의 머리글 등 본문에서 제외한 원문과 위치 계약을 따른다.

## 사용 조건과 보장

두 줄은 각 쪽의 해당 본문에서 나온 것이다. 앞쪽 반복 구분선은 조립에서 실제 검출한 값이며 최대 여백은 양수다. 계약을 지킨 입력의 판정 근거가 부족하면 보류한다. 입력 계약 위반 등에 따른 예기치 않은 오류는 전파한다.

## 호출 정의

```python
def _item_space(version: str, previous: LayoutPage, following: LayoutPage, last: Line, first: Line, rules: set[tuple[int, Box]], max_gap: float) -> bool:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `version` | `str` | 위치 또는 이름 | NVM 명령 집합의 판본 |
| `previous` | `LayoutPage` | 위치 또는 이름 | 앞쪽의 원래 쪽 배치 |
| `following` | `LayoutPage` | 위치 또는 이름 | 뒤쪽의 원래 쪽 배치 |
| `last` | `Line` | 위치 또는 이름 | 앞쪽에서 끝나는 원래 줄 |
| `first` | `Line` | 위치 또는 이름 | 뒤쪽 첫 본문 줄 |
| `rules` | `set[tuple[int, Box]]` | 위치 또는 이름 | 검출된 반복 구분선의 쪽 번호와 외곽 |
| `max_gap` | `float` | 위치 또는 이름 | 앞쪽 본문과 꼬리선 사이에 허용할 최대 여백 |

## 반환값

반환 타입은 `bool`이다. 연속한 두 쪽과 원래 인쇄 번호가 맞고 쪽 사이에 방해물이 없으면 참이다.

## 상태·외부 변화

입력과 문자·표시·위치·근거를 수정하지 않는다. 외부 자료를 열지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | 한 페이지의 배치 분석 결과 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | 배치 분석의 줄 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | 원래 글자의 위치·서체·회전과 원문 ID | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | 가시 페이지 위치의 네 좌표 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | 선·도형의 선 조각 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md) | 해석 전의 표·셀 후보 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/07-imagebox/design.md](../../../01-types/07-imagebox/design.md) | 픽셀을 담지 않는 이미지 위치 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | 출력과 연결하는 원문 조각 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/17-excluded/design.md](../../../01-types/17-excluded/design.md) | 쪽의 머리글 등 본문에서 제외한 원문과 위치 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 두 쪽 모두 분석에 성공한 612×792포인트이며 여백의 줄 번호가 없고 원래 물리 번호와 인쇄 번호가 같다. 두 줄은 각 쪽에서 한 번만 나온다. 앞쪽의 구분선 하나를 확인한다.
2. 꼬리선 좌우 70.5와 541.5포인트, 윗변 703.7포인트를 확인한다. 1.1 이후 짝수 쪽의 윗변은 704.66포인트다. 각 허용차는 0.1포인트, 높이 1.47포인트에는 0.04포인트를 허용한다. 앞줄 끝과 선 사이 여백은 양수이고 지정한 최대 여백 이내다. 뒤쪽 본문 시작은 위에서 73~75포인트다. 허용하는 경계에는 1e-9포인트를 더한다.
3. 앞쪽 마지막 줄 아래와 꼬리선 사이, 뒤쪽 상단 70포인트부터 첫 본문 줄 사이에 다른 비공백 문자·표·그림·선분·제외한 조각의 겹침이 없어야 한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 실제 두 쪽 | 확인한 본문의 양쪽 끝과 반복 꼬리선 | 참 | 구분선·여백과 페이지 번호를 본다. |
| 02 차단 | 가로로 떨어진 그림, 중간에 끼어든 남은 문자, 다른 제외 영역, 누락된 선 | 거짓 | 두 쪽의 방해물과 선 좌표, 여백 한계값을 바꾼다. |
