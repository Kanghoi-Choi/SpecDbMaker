# spec_parser.structure.mi_figures._message_labels 설계

상위 문서는 [../design.md](../design.md)이다.

## 요약

- 종류는 일반 함수이다.
- 이름은 `spec_parser.structure.mi_figures._message_labels`이고 구현 위치는 [../../../../../../../src/spec_parser/structure/mi_figures.py](../../../../../../../src/spec_parser/structure/mi_figures.py)이다.
- 정식 제목에서 세 행의 원문 문자 순서와 각 표기의 중심 위치를 정한다.
- 수신 객체 없이 동기적으로 호출한다. 중간 값을 산출하지 않는다.

## 범위·전제·실행 환경

Python 3.12 가상환경에서 [../design.md](../design.md)의 경계를 따른다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)에서 가시 좌표의 사각형 계약을 따른다.

## 사용 조건과 보장

- 사용 전 같은 쪽의 도형 경계와 원래 글자·획을 사용한다. 인쇄 위치는 포인트 단위다.
- 비트 눈금 뒤에 나오는 문자열과 가로·세로 중심의 예상 위치다. 정해지지 않은 제목에는 빈 튜플을 반환한다.
- 근거가 맞지 않으면 해당 판독을 보류한다. 내부 예외는 호출자에게 전파한다.
- 호출자는 해당 판과 영역을 검사하고 원래 근거와 미확정 상태를 보존한다.

## 호출 정의

```python
def _message_labels(name: str) -> tuple[tuple[str, float, float], ...]:
    ...
```

암묵적으로 전달하는 인자와 가변 인자는 없다.

## 매개변수

### 필수 매개변수

| 이름 | 타입 | 전달 방식 | 의미·제약 |
| --- | --- | --- | --- |
| `name` | `str` | 위치 또는 이름 | 번호와 구분 기호를 뺀 원문 제목 |

## 반환값

반환 타입은 `tuple[tuple[str, float, float], ...]`이다. 비트 눈금 뒤에 나오는 문자열과 가로·세로 중심의 예상 위치다. 정해지지 않은 제목에는 빈 튜플을 반환한다.

## 상태·외부 변화

모든 계산은 호출 안에서 끝낸다. 위치와 글자, 외부 파일과 판독 기록을 바꾸지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | 가시 좌표의 사각형 | 선언·계약 확정, 실행을 연결할 때는 해당 구현 검증 | 구현 착수 전, 연결 시험 전 |

## 상세 동작

1. Generic Error Response와 Invalid Parameter Error Response는 가운데 왼쪽 24비트가 각각 Reserved 또는 Parameter Error Location (PEL)이다. 둘 다 오른쪽은 Status다.
2. More Processing Required Response, Control Primitive Request Message Format, Control Primitive Success Response Format은 각각 추가 처리 시간과 예약, 명령과 인자·태그, 응답과 태그를 확인한다. 왼쪽이 같더라도 오른쪽 필드와 실제 인쇄 순서가 다르다.
3. 양식을 혼동하지 않도록 공통 머리말·맨 아래 확인 필드와 바이트 위치 세 개를 포함한다. 쪽의 원래 문자 번호 순서로 나열하고 가운데 행의 세로로 갈라진 문구는 각각 나눈다. 숫자는 32등분한 그림 폭을 한 칸으로 본 위치다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| 01 표제 | 고정 길이 다섯 개의 제목 | 해당 칸의 문구와 세 바이트 위치 포함 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
| 02 다른 종류 | 가변 본문이나 다른 명칭 | 빈 튜플 | 격리한 합성 자료에서 순서·값과 전후 상태를 대조한다. |
