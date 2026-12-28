# spec_parser.structure.base_tables._fabrics_columns 설계

상위: [../design.md](../design.md)

## 요약

- 종류: 함수
- 이름: `spec_parser.structure.base_tables._fabrics_columns`
- 구현 위치: [../../../../../../../src/spec_parser/structure/base_tables.py](../../../../../../../src/spec_parser/structure/base_tables.py)
- 동작: 다른 열이나 행에 들어간 Fabrics 명령의 설명 끝 공백을 원문 격자와 대조한다.
- 호출 형태: 일반 함수
- 실행 형태: 동기 호출

## 범위·전제·실행 환경

[../design.md](../design.md)의 Python 3.12 가상환경을 사용한다. 가시 쪽의 좌표와 거리는 포인트 단위다.

## 참조 계약

- [../../../01-types/05-char/design.md](../../../01-types/05-char/design.md)의 `Char` 계약을 따른다.
- [../../../01-types/08-tablecandidate/design.md](../../../01-types/08-tablecandidate/design.md)의 `TableCandidate` 계약을 따른다.

## 사용 조건과 보장

- 사용 전 조건: 같은 원문에서 얻은 자료를 원래 순서와 좌표로 전달한다.
- 정상 완료 시 보장: 잘못 판정된 마지막 공백이 원래 설명에 속하고 각 열과 인쇄 근거가 모두 맞으면 참이다.
- 실패 시 보장: 이미 올바르거나 열·위치·공백이 어긋나면 거짓이다. 예기치 않은 내부 예외는 호출자에게 전달한다.
- 호출자 책임: 근거가 부족하면 원래 자료와 지적을 유지한다.

## 호출 정의

```python
def _fabrics_columns(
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
  - 의미·제약: Figure 번호와 바깥 공백을 제거한 표제다.
- `original`
  - 타입: `tuple[TableCandidate, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 처음 검출된 바깥·비트·값 순서의 격자다.
- `grids`
  - 타입: `tuple[TableCandidate, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 인쇄선에서 얻은 동일한 순서의 격자다.
- `chars`
  - 타입: `tuple[Char, ...]`
  - 전달 방식: 위치 또는 이름
  - 의미·제약: 표제 바로 뒤에 연속한 원문이다.

## 반환값

- 정확한 타입: `bool`
- 잘못 판정된 마지막 공백이 원래 설명에 속하고 각 열과 인쇄 근거가 모두 맞으면 참이다.
- 이미 올바르거나 열·위치·공백이 어긋나면 거짓이다.

## 상태·외부 변화

입력과 하위 객체를 변경하지 않는다. 호출별 지역 자료만 사용하고 외부에 저장하지 않는다.

## 사용 대상과 선행 조건

| 사용 대상·계약 | 사용법 요약 | 필요한 결과물·준비 상태 | 필요한 시점 |
| --- | --- | --- | --- |
| [../26-framed_values/design.md](../26-framed_values/design.md) | 안쪽 원문까지 포함해 각 격자의 행·열 순서로 칸별 문자열을 대조한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../26-framed_values/design.md](../26-framed_values/design.md) | 안쪽 원문까지 포함해 각 격자의 행·열 순서로 칸별 문자열을 대조한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../40-_log_spaces/design.md](../40-_log_spaces/design.md) | 각 비트·값 표 바로 뒤의 작은 공백을 상위 설명별로 확인한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../40-_log_spaces/design.md](../40-_log_spaces/design.md) | 각 비트·값 표 바로 뒤의 작은 공백을 상위 설명별로 확인한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |
| [../46-_fabrics_fields/design.md](../46-_fabrics_fields/design.md) | 제출 큐의 전송 방향과 Dword 0의 전송 방식을 각 열과 값 설명으로 구별한다. | 계약 확정·선언 준비 | 호출부 작성 전 |
| [../46-_fabrics_fields/design.md](../46-_fabrics_fields/design.md) | 제출 큐의 전송 방향과 Dword 0의 전송 방식을 각 열과 값 설명으로 구별한다. | 구현 완료·필수 검증 통과 | 해당 대상과의 연결 검증 전 |

## 상세 동작

1. Fabrics Command의 Submission Queue Entry Format은 바깥 10 또는 12칸에 비트 6칸과 값 10칸, Command Dword 0은 비트 12칸과 값 10칸이다. 누락·중복 없이 양쪽이 대응해야 한다.
2. 대응하는 위치의 각 좌표 차이는 비트 명령에서 1.33 이내, 제출 큐에서 0.57 이내다. 바깥 10칸과 굵은 선이 있는 제출 큐에서는 비트 표만 2.84, 나머지는 0.93 이내다.
3. 1포인트 미만 글자는 제출 큐에서 두 개이며 둘째의 중심이 이전 04 행 밑변을 넘어야 한다. 비트 명령에서는 한 개이며 중심이 처음 검출한 값 표 안에 있어야 한다.
4. 인쇄된 셀 순서가 연속하고 전부 공백이 아닌 내용이 있어야 한다. 안표 직후의 작은 공백과 명칭·값 열을 대조한다.

## 검증

| ID·확인 조건 | 입력·초기 상태·외부 응답 | 기대값 | 검증 방법 |
| --- | --- | --- | --- |
| fabrics-columns-01 정상 | 04 뒤 공백이 23:05로 넘어가거나 15:14 뒤 공백이 11b 안에 포함됨 | 해당 인쇄 격자에서 끝 공백의 소속이 확인된다. | 원문 연속성과 설명의 경계를 대조한다. |
| fabrics-columns-02 경계·실패 | 인쇄 글자와 공백이 원래부터 올바른 칸에 있음 | 거짓이다. | 같은 문구를 가진 정상판에서 불변을 확인한다. |
