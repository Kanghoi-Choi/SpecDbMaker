# spec_parser.structure.base_tables._event_columns 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.base_tables._event_columns`
- 구현 위치: [../../../../../../../src/spec_parser/structure/base_tables.py](../../../../../../../src/spec_parser/structure/base_tables.py)
- 동작: 전압 사건과 예측 지연 로그에서 안표에 닿는 경계와 설명 끝의 공백을 확인한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다. 가시 쪽의 좌표와 거리는 포인트 단위다.

## 참조 계약

- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` 계약을 따른다.
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 같은 원문에서 얻은 자료를 원래 순서와 좌표로 전달한다.
- 정상 완료 시 보장: 인용 밑줄과 안표의 밑변에서 끝난 후보가 실제 인쇄선의 셀·문자와 대응하면 참이다.
- 실패 시 보장: 칸 수·순서·내용 또는 공백의 소속이 어긋나면 거짓이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 근거가 부족하면 원래 자료와 지적을 유지한다.

## 호출 정의

```python
def _event_columns(
    name: str, original: tuple[TableCandidate, ...], grids: tuple[TableCandidate, ...], chars: tuple[Char, ...],
) -> bool:
    ...
```

암묵적인 수신 객체는 없다. 매개변수는 선언 순서대로 사용하며 생략할 수 없다.

## 매개변수

### 필수 매개변수

- `name`
  - 타입: `str`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: Figure 번호와 양끝 공백을 뺀 표제다.
- `original`
  - 타입: `tuple[TableCandidate, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 서로 겹친 검출 후보들이다.
- `grids`
  - 타입: `tuple[TableCandidate, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 인쇄선으로 분리한 격자들이다.
- `chars`
  - 타입: `tuple[Char, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 표제 다음에 연속한 원문 순서의 문자다.

## 반환값

- 정확한 타입: `bool`
- 인용 밑줄과 안표의 밑변에서 끝난 후보가 실제 인쇄선의 셀·문자와 대응하면 참이다.
- 칸 수·순서·내용 또는 공백의 소속이 어긋나면 거짓이다.

## 상태·외부 변화

입력과 하위 객체를 변경하지 않는다. 호출별 지역 자료만 사용하고 외부에 저장하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../26-framed_values/design.md](../26-framed_values/design.md) | 안쪽 원문까지 포함해 각 격자의 행·열 순서로 칸별 문자열을 대조한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../26-framed_values/design.md](../26-framed_values/design.md) | 안쪽 원문까지 포함해 각 격자의 행·열 순서로 칸별 문자열을 대조한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../40-_log_spaces/design.md](../40-_log_spaces/design.md) | 각 비트·값 표 바로 뒤의 작은 공백을 상위 설명별로 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../40-_log_spaces/design.md](../40-_log_spaces/design.md) | 각 비트·값 표 바로 뒤의 작은 공백을 상위 설명별로 확인한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../43-_event_values/design.md](../43-_event_values/design.md) | 전압 임계 사건과 예측 지연 로그의 상태·값·사건 표를 원문 순서로 구별한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../43-_event_values/design.md](../43-_event_values/design.md) | 전압 임계 사건과 예측 지연 로그의 상태·값·사건 표를 원문 순서로 구별한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. Voltage Threshold Event – Event Specific Parameter 또는 Predictable Latency Per NVM Set Log Page를 요구한다. 후보와 인쇄 격자를 각각 위에서부터 정렬한다.
2. 전압 사건은 8·8칸, 지연 로그는 바깥 19 또는 26칸과 안쪽 6·10·14칸이다. 양쪽 수가 같고 경계 누락·중복이 없어야 한다. 대응 위치의 좌표 차이는 각각 1.28과 0.57 이내다.
3. 전압 17:16 설명이 1.27 초과 1.28 미만 또는 지연 로그 00 행이 0.47 초과 0.53 미만 아래에서 끝나는지 확인한다.
4. 모든 칸에 공백 이외의 글자가 필요하다. 격자별 순서와 작은 공백 및 각 표의 명칭과 값 범위를 확인한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| event-columns-01 정상 | 두 줄 전압 인용의 밑줄과 상태 비트 표의 끝 | 각 인쇄 행이 대응한다. | 안쪽·바깥쪽 설명의 끝 공백과 다음 행 첫 글자를 비교한다. |
| event-columns-02 경계·실패 | 한 칸 누락이나 다른 여백 | 거짓이다. | 행과 열의 순서와 허용 경계 양끝을 바꿔 확인한다. |
