# spec_parser.structure.nvm_boundaries._controller_title 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.structure.nvm_boundaries._controller_title`이고 구현 위치는 [../../../../../../../src/spec_parser/structure/nvm_boundaries.py](../../../../../../../src/spec_parser/structure/nvm_boundaries.py)이다.
- 컨트롤러 정보 표의 인쇄된 제목과 왼쪽 머리칸의 연속성을 확인한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md)에서 쪽 번호·크기, 추출 상태와 표제의 원래 줄 계약을 따른다.
- [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md)에서 표 요소와 직접 원문 근거·표제·소속 계약을 따른다.
- [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md)에서 머리행 및 표 칸의 순서 계약을 따른다.
- [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md)에서 글꼴, 줄의 문자와 캡션 후보 표시 계약을 따른다.
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)에서 문자별 인쇄 위치와 방향·식별자 계약을 따른다.
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)에서 쪽과 원문 ID, 역할별 원문 조각 계약을 따른다.
- [../09-_title_source/design.md](../09-_title_source/design.md)에서 번호 표제와 직접 인쇄된 표기·매핑 계약을 따른다.

## 사용 조건과 보장

호출자는 NVM Command 1.0~1.3의 해당 첫 쪽과 세 열의 단일 표를 넘긴다. 계약을 지킨 입력의 판정 근거가 부족하면 보류한다. 입력 계약 위반 등에 따른 예기치 않은 오류는 전파한다.

## 호출 정의

```python
def _controller_title(item: Element, page: LayoutPage, version: str) -> bool:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `item` | `Element` | 위치 또는 이름 | 판독한 한 쪽의 바깥 표 |
| `page` | `LayoutPage` | 위치 또는 이름 | 표가 인쇄된 물리 쪽 |
| `version` | `str` | 위치 또는 이름 | 판본 식별자 |

## 반환값

반환 타입은 `bool`이다. 인쇄된 철자와 필드 머리 바로 앞의 실제 제목이 일치하면 참이다.

## 상태·외부 변화

입력과 문자·표시·위치·근거를 수정하지 않는다. 외부 자료를 열지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/30-layoutpage/design.md](../../../01-types/30-layoutpage/design.md) | 쪽 번호·크기, 추출 상태와 표제의 원래 줄 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/25-element/design.md](../../../01-types/25-element/design.md) | 표 요소와 직접 원문 근거·표제·소속 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/22-tablecontent/design.md](../../../01-types/22-tablecontent/design.md) | 머리행 및 표 칸의 순서 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/29-line/design.md](../../../01-types/29-line/design.md) | 글꼴, 줄의 문자와 캡션 후보 표시 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | 문자별 인쇄 위치와 방향·식별자 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | 쪽과 원문 ID, 역할별 원문 조각 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |
| [../09-_title_source/design.md](../09-_title_source/design.md) | 번호 표제와 직접 인쇄된 표기·매핑 | 선언·계약 확정, 연결 시 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. 1.0·1.0a는 `Figure 102: Identify – Identify Controller Data Structure, NVM Command Set (CSI 00h) `, 1.0b~1.0e는 `Figure 102: I/O Command Set Specific Identity Controller Data Structure for the NVM Command Set `다. 1.1·1.2는 번호 120, 1.3은 129이고 뒤 제목에서 Identity가 Identify로 바뀐다. 콜론 뒤와 끝 공백까지 비교하고 글자를 바꾸지 않는다.
2. 표식 없는 해당 표제 하나와 같은 번호로 시작하는 한 줄짜리 원문 캡션 하나가 있어야 한다. 인쇄 줄은 정방향 굵은 표시, 9.95~10.03포인트 크기다. 제목의 가로 범위는 처음 두 판에서 101.46~508.78, 이후에는 70.88~543.88포인트이고 좌우에 각각 0.12포인트의 오차를 허용한다. 제목과 표의 간격은 6.40~6.65 또는 8.08~8.37포인트다. 닫힌 구간 경계는 부동소수점 오차 10⁻⁹포인트를 허용한다.
3. 표제의 실제 문자와 두 종류의 매핑 및 표제에서 첫 칸까지의 연속성을 확인한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 판본별 제목 | 세 가지 인쇄 문구와 머리 앞의 마지막 공백 | 참 | 원문 숫자와 글자 폭, 이름별 철자와 뒤 공백을 대조한다. |
| 02 오인 | 바꾼 제목, 같은 번호 경쟁, 중간 문자, 제목 외곽 이탈 | 거짓 | 번호와 이름, 간격·순서·기울기·문자 연결을 각각 바꾼다. |
