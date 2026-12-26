# spec_parser.structure.base_figures._sequence_letters 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.base_figures._sequence_letters`
- 구현 위치: [../../../../../../../src/spec_parser/structure/base_figures.py](../../../../../../../src/spec_parser/structure/base_figures.py)
- 동작: 검색 순서도 두 열의 이름과 설명, 스무 메시지의 인쇄 위치와 표 근거를 대조한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출. 제너레이터가 아니다.
- 분해 검토: 메시지·순번·설명은 하나의 연속된 문자 열이다. 한 번의 위치 검사에서 표시 범위와 원문 조각을 동시에 얻으며 뒤쪽 표 근거 네 줄의 범위도 이 지점에서 정해진다.

## 범위·전제·실행 환경

[../../../../../design.md](../../../../../design.md#범위전제실행-환경)의 Python 3.12 가상환경과 도구 버전을 적용한다.

## 참조 계약

- [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md)의 `Box` 원문 좌표 네 개로 나타낸 영역
- [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md)의 `Edge` 선 조각과 방향
- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` PDF에서 직접 읽은 문자와 배치
- [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md)의 `Fragment` 원문 조각과 문자 ID
- [../20-_printed_label/design.md](../20-_printed_label/design.md)의 텍스트 표 원문 조각 대조
- [../51-_sequence_notes/design.md](../51-_sequence_notes/design.md)의 참여자와 설명의 위치
- [../52-_sequence_messages/design.md](../52-_sequence_messages/design.md)의 판면별 문자열 목록

## 사용 조건과 보장

- 사용 전 조건: 모든 원문 자료는 한 문서에서 읽은 가시 좌표와 식별자를 유지한다.
- 정상 완료 시 보장: 지정한 모든 조건을 만족할 때에만 참이다.
- 실패 시 보장: 근거가 모자라거나 충돌하면 거짓이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 입력 자료를 보존하고 보류 시 기존 후보를 사용한다.

## 호출 정의

```python
def _sequence_letters(
    box: Box, edges: tuple[Edge, ...], chars: tuple[Char, ...], labels: tuple[Fragment, ...],
) -> bool:
    ...
```

모듈 함수이므로 암묵적인 수신 객체가 없다. 모든 인자는 선언 순서를 따르며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `box`
  - 타입: `Box`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 현재 쪽의 닫힌 도해 외곽
- `edges`
  - 타입: `tuple[Edge, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 외곽 안에 있는 모든 원문 획. 중복과 방향을 유지한다.
- `chars`
  - 타입: `tuple[Char, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 두 참여자 이름부터 마지막 설명까지 원래 순서의 글자
- `labels`
  - 타입: `tuple[Fragment, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 텍스트 표로 잡힌 네 줄의 원문 조각

## 반환값

- 정확한 타입: `bool`
- 지정한 모든 조건을 만족할 때에만 참이다.
- 근거가 모자라거나 충돌하면 거짓이다.

## 상태·외부 변화

입력과 그 내부 자료를 변경하지 않는다. 파일이나 네트워크에 접근하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../../../01-types/02-box/design.md](../../../01-types/02-box/design.md) | `Box` 원문 좌표 네 개로 나타낸 영역 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/06-edge/design.md](../../../01-types/06-edge/design.md) | `Edge` 선 조각과 방향 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md) | `Char` PDF에서 직접 읽은 문자와 배치 | 계약 확정·선언 준비 | 구현 착수 전 |
| [../../../01-types/16-fragment/design.md](../../../01-types/16-fragment/design.md) | `Fragment` 원문 조각과 문자 ID | 계약 확정·선언 준비 | 구현 착수 전 |
| [../20-_printed_label/design.md](../20-_printed_label/design.md) | 텍스트 표 원문 조각 대조 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../20-_printed_label/design.md](../20-_printed_label/design.md) | 텍스트 표 원문 조각 대조 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../51-_sequence_notes/design.md](../51-_sequence_notes/design.md) | 참여자와 설명의 위치 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../51-_sequence_notes/design.md](../51-_sequence_notes/design.md) | 참여자와 설명의 위치 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../52-_sequence_messages/design.md](../52-_sequence_messages/design.md) | 판면별 문자열 목록 | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../52-_sequence_messages/design.md](../52-_sequence_messages/design.md) | 판면별 문자열 목록 | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. 영역 안에 가로 468.16과 세로 403.01의 비례 좌표를 쓴다. [../51-_sequence_notes/design.md](../51-_sequence_notes/design.md)에서 얻은 참여자 네 줄 뒤에 [../52-_sequence_messages/design.md](../52-_sequence_messages/design.md)의 스무 줄, 이어서 순번과 설명을 둔다. 804자면 짧은 방식, 807자면 긴 방식이다. 크기와 좌표의 허용 범위에는 10억분의 1의 계산 오차를 더 허용한다.
2. 선 순서를 0부터 세어 55·66·77·81·85·89·93·104·115·126·137·148·159·170·181·192·203·214·225·236번의 밑변을 사용한다. 시작 가로 위치에서 0.11, 밑변 높이에서 9.28을 뺀 값과 오른쪽 위치가 기준이다. 왼쪽과 위, 오른쪽 차이는 각각 0.06과 0.25 및 0.42까지 허용한다. 다른 묶음은 각각 0.65와 0.13 및 0.65까지 허용한다.
3. 글머리표와 그 뒤 공백은 SymbolMT이며 다른 곳은 BCDFEE+Calibri다. 회전은 0이고 한 글자씩 폭이 양수이며 원래 크기와 높이의 차이는 0.001포인트 이하다. 환산한 크기는 일곱 번호 7.19~7.22, 그 외 8.85~8.88이고 한 묶음 안의 글자 사이 틈과 겹침은 0.8 이하다.
4. 0부터 세어 21번과 23번 묶음 및 52~55번을 합친 줄과 56번 줄이 [../20-_printed_label/design.md](../20-_printed_label/design.md)로 각각 원래 텍스트 표 조각과 대응되어야 한다. 모든 문자를 원문 순서로 소진한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| sequence-letters | 간격이 큰 네 단어와 두 표시가 네 칸으로 잡힌 순서도 | 근거 조각의 순서와 무관하게 모든 글자와 위치가 대응될 때만 참 | 기호, 한 글자 추가 여부와 글꼴, 화살표 위치 및 근거 번호를 바꾼다. |
