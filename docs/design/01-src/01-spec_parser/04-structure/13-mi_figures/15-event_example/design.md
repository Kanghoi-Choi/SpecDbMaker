# spec_parser.structure.mi_figures.event_example 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.mi_figures.event_example`
- 구현 위치: [../../../../../../../src/spec_parser/structure/mi_figures.py](../../../../../../../src/spec_parser/structure/mi_figures.py)
- 동작: 두 알림 시간축에서 사건 번호를 잇는 한 줄의 표 후보와 실제 구간·설명의 관계를 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 읽은 문자와 배치
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선 조각과 방향
- [../07-_event_braces/design.md](../07-_event_braces/design.md)의 시간 구간의 괄호
- [../08-_event_marks/design.md](../08-_event_marks/design.md)의 시점별 사건 번호를 감싼 표시
- [../09-_event_lines/design.md](../09-_event_lines/design.md)의 설명과 시점의 연결 및 상태 경계선
- [../10-_event_arrows/design.md](../10-_event_arrows/design.md)의 마지막 상태 및 지연 구간의 화살촉
- [../11-_event_bar/design.md](../11-_event_bar/design.md)의 가로축과 표 후보가 겹친 영역
- [../14-_event_words/design.md](../14-_event_words/design.md)의 주변 표기와 모든 글자의 실제 원문 위치 확인

## 사용 조건과 보장

- 사용 전 조건: 모든 원문 자료는 한 문서에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: 한 도해에 속한 인쇄 문자만 원문 순서로 반환한다.
- 실패 시 보장: 하나라도 다르면 빈 튜플이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 입력 자료를 보존하고 보류 시 기존 후보를 사용한다.

## 호출 정의

```python
def event_example(
    box: Box, title: str, chars: tuple[Char, ...], edges: tuple[Edge, ...], cells: tuple[Box | None, ...],
) -> tuple[Char, ...]:
    ...
```

모듈 함수이므로 암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `box`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 현재 쪽의 닫힌 도해 외곽
- `title`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 공백을 보존한 한 줄 표제
- `chars`
  - 타입: `tuple[Char, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 쪽의 가용 문자
- `edges`
  - 타입: `tuple[Edge, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 중복과 원문 순서를 보존한 쪽의 모든 획
- `cells`
  - 타입: `tuple[Box | None, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 표로 검출한 원래 후보의 모든 칸

## 반환값

- 정확한 타입: `tuple[Char, ...]`
- 한 도해에 속한 인쇄 문자만 원문 순서로 반환한다.
- 하나라도 다르면 빈 튜플이다.

## 상태·외부 변화

입력과 그 내부 자료를 변경하지 않는다. 파일이나 네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 원문 좌표 네 개로 나타낸 영역 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 읽은 문자와 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge` 선 조각과 방향 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../07-_event_braces/design.md](../07-_event_braces/design.md) | 시간 구간의 괄호 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../07-_event_braces/design.md](../07-_event_braces/design.md) | 시간 구간의 괄호 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../08-_event_marks/design.md](../08-_event_marks/design.md) | 시점별 사건 번호를 감싼 표시 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../08-_event_marks/design.md](../08-_event_marks/design.md) | 시점별 사건 번호를 감싼 표시 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../09-_event_lines/design.md](../09-_event_lines/design.md) | 설명과 시점의 연결 및 상태 경계선 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../09-_event_lines/design.md](../09-_event_lines/design.md) | 설명과 시점의 연결 및 상태 경계선 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../10-_event_arrows/design.md](../10-_event_arrows/design.md) | 마지막 상태 및 지연 구간의 화살촉 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../10-_event_arrows/design.md](../10-_event_arrows/design.md) | 마지막 상태 및 지연 구간의 화살촉 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../11-_event_bar/design.md](../11-_event_bar/design.md) | 가로축과 표 후보가 겹친 영역 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../11-_event_bar/design.md](../11-_event_bar/design.md) | 가로축과 표 후보가 겹친 영역 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../14-_event_words/design.md](../14-_event_words/design.md) | 주변 표기와 모든 글자의 실제 원문 위치 확인 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../14-_event_words/design.md](../14-_event_words/design.md) | 주변 표기와 모든 글자의 실제 원문 위치 확인 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 한 줄 표제는 Figure와 공백, 0으로 시작하지 않는 1~4자리 번호, 콜론과 공백 뒤 AEM Example과 공백, 숫자 1 또는 2 및 끝 공백 한 자다. 첫 예시의 너비·높이는 443.091·395.307포인트, 둘째 예시는 450.229·332.331포인트이며 0.001포인트 및 계산 오차 10억분의 1포인트 이내여야 한다.
2. 도해 본체에서 왼쪽 2, 오른쪽 21, 위 35, 아래 10포인트까지 넓힌 범위와 만나는 모든 획과 원문 칸을 그림 왼쪽 위 기준으로 옮긴다. [../11-_event_bar/design.md](../11-_event_bar/design.md)에서 한 행의 모든 칸과 시간축을, [../09-_event_lines/design.md](../09-_event_lines/design.md)에서 각 사건을 잇는 선을 확인한다.
3. [../07-_event_braces/design.md](../07-_event_braces/design.md)의 상태와 지연 간격, [../08-_event_marks/design.md](../08-_event_marks/design.md)의 시점 표시 및 [../10-_event_arrows/design.md](../10-_event_arrows/design.md)의 끝 상태와 화살촉을 대조한다.
4. 같은 범위에 중심이 들어오는 글자만 원문 번호 길이와 문자열순으로 모아 [../14-_event_words/design.md](../14-_event_words/design.md)에서 전부 일치해야 반환한다. 실제 글자의 연속성과 표제 및 주변 영역의 간섭은 호출자가 확인한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| event-example | AEM의 두 예시에서 시간축이 표로 검출된 경우 | 첫 예시는 399자, 둘째는 287자 | 상태 위치와 축의 두께, 번호와 설명을 바꾸거나 이미지·격자를 끼워 비교한다. |
